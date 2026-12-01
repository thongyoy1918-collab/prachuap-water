"""Fast replacement for the LibreOffice recalc of the 'Table' sheet (seconds instead of ~80 s).
Evaluates the simple formulas used in the RC workbooks (refs, SUM, IF, + - * /, comparisons);
refs to other sheets use their cached values. Writes a values-only copy (sheet 'Table') per file.
If any formula is not understood it raises Unsupported and the caller falls back to soffice."""
import openpyxl, re, os, glob, sys
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl

class Unsupported(Exception): pass
class External(Exception): pass  # link to another workbook: keep the cached value

def f2(v):
    if v is None or isinstance(v, bool): return float(bool(v)) if isinstance(v, bool) else 0.0
    if isinstance(v, (int, float)): return float(v)
    try: return float(str(v).strip())
    except Exception: return 0.0

class E:
    __slots__ = ('v',)
    def __init__(s, v): s.v = v.v if isinstance(v, E) else v
    def _b(s, o, f): return E(f(f2(s.v), f2(o.v if isinstance(o, E) else o)))
    def __add__(s, o): return s._b(o, lambda a, b: a + b)
    def __radd__(s, o): return E(o) + s
    def __sub__(s, o): return s._b(o, lambda a, b: a - b)
    def __rsub__(s, o): return E(o) - s
    def __mul__(s, o): return s._b(o, lambda a, b: a * b)
    def __rmul__(s, o): return E(o) * s
    def __truediv__(s, o): return s._b(o, lambda a, b: a / b)
    def __rtruediv__(s, o): return E(o) / s
    def __neg__(s): return E(-f2(s.v))
    def __pos__(s): return s
    def _c(s, o, f):
        a, b = s.v, (o.v if isinstance(o, E) else o)
        if isinstance(a, str) or isinstance(b, str) or a is None or b is None:
            if (a in (None, '') and b == '') or (b in (None, '') and a == ''): return E(f(0, 0))
            if isinstance(a, str) and isinstance(b, str): return E(f(a, b))
            if isinstance(a, str) != isinstance(b, str) and not (a is None or b is None):
                return E(f(1, 0) if isinstance(a, str) else f(0, 1))  # text > number in Excel
        return E(f(f2(a), f2(b)))
    def __eq__(s, o): return s._c(o, lambda a, b: a == b)
    def __ne__(s, o): return s._c(o, lambda a, b: a != b)
    def __gt__(s, o): return s._c(o, lambda a, b: a > b)
    def __lt__(s, o): return s._c(o, lambda a, b: a < b)
    def __ge__(s, o): return s._c(o, lambda a, b: a >= b)
    def __le__(s, o): return s._c(o, lambda a, b: a <= b)
    def __bool__(s): return bool(f2(s.v)) if not isinstance(s.v, str) else bool(s.v)

TOK = re.compile(r"""\s*(?:(?P<sref>(?:\[\d+\])?(?:'[^']+'|[^\s!'"(),+\-*/=<>&]+)!\$?[A-Z]{1,3}\$?\d+)|(?P<rng>\$?[A-Z]{1,3}\$?\d+:\$?[A-Z]{1,3}\$?\d+)|(?P<ref>\$?[A-Z]{1,3}\$?\d+)(?![\w(])|(?P<fn>SUM|IF|ABS|TODAY)\s*\(|(?P<num>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|(?P<str>"[^"]*")|(?P<op><>|>=|<=|[-+*/(),<>=&%^]))""")

def translate(f):
    out = []; pos = 0; f = f[1:]
    while pos < len(f):
        m = TOK.match(f, pos)
        if not m or m.end() == pos:
            if f[pos:].strip() == '': break
            raise Unsupported(f)
        pos = m.end(); k = m.lastgroup; t = m.group(k)
        if k == 'sref':
            sh, c = t.rsplit('!', 1)
            if sh.lstrip("'").startswith('['): raise External(f)
            out.append(f'X({sh.strip(chr(39))!r},{c.replace("$","")!r})')
        elif k == 'rng':
            a, b = t.replace('$', '').split(':'); out.append(f'R({a!r},{b!r})')
        elif k == 'ref': out.append(f'V({t.replace("$","")!r})')
        elif k == 'fn': out.append(f'F_{t.split("(")[0].strip()}(')
        elif k == 'num': out.append(t)
        elif k == 'str': out.append(repr(t[1:-1]))
        else:
            if t in '&%^': raise Unsupported(f)
            out.append({'=': '==', '<>': '!='}.get(t, t))
    return ''.join(out)

def split_ref(c):
    m = re.match(r'([A-Z]+)(\d+)$', c); return ci(m.group(1)), int(m.group(2))

def calc_file(src, dst):
    wf = openpyxl.load_workbook(src)              # formulas
    wv = openpyxl.load_workbook(src, data_only=True)  # cached values (patched cells are plain values)
    ws, wsv = wf['Table'], wv['Table']
    memo = {}; busy = set(); code = {}
    def raw(r, c):
        v = ws.cell(r, c).value
        if isinstance(v, str) and v.startswith('='): return None
        return v
    def V(ref):
        c, r = split_ref(ref); return E(cell(r, c))
    def cell(r, c):
        k = (r, c)
        if k in memo: return memo[k]
        v = ws.cell(r, c).value
        if not (isinstance(v, str) and v.startswith('=')): return v
        if k in busy: raise Unsupported('circular')
        busy.add(k)
        if v not in code:
            try: code[v] = compile(translate(v), 'f', 'eval')
            except External: code[v] = None
        res = eval(code[v], G) if code[v] is not None else wsv.cell(r, c).value
        res = res.v if isinstance(res, E) else res
        if res is None: res = 0
        if isinstance(res, bool): res = res
        busy.discard(k); memo[k] = res; return res
    def X(sh, ref):
        c, r = split_ref(ref)
        if sh == 'Table': return E(cell(r, c))
        return E(wv[sh].cell(r, c).value)
    def R(a, b):
        c1, r1 = split_ref(a); c2, r2 = split_ref(b)
        return [cell(r, c) for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]
    def F_SUM(*a):
        t = 0.0
        for x in a:
            for y in (x if isinstance(x, list) else [x.v if isinstance(x, E) else x]):
                if isinstance(y, (int, float)) and not isinstance(y, bool): t += y
        return E(t)
    def F_IF(c, a, b=False): return a if c else b
    def F_TODAY(): import datetime; return E(datetime.datetime.combine(datetime.date.today(),datetime.time()))
    def F_ABS(x): return E(abs(f2(x.v if isinstance(x, E) else x)))
    G = dict(V=V, X=X, R=R, F_SUM=F_SUM, F_IF=F_IF, F_ABS=F_ABS, F_TODAY=F_TODAY, E=E)
    sys.setrecursionlimit(20000)
    out = openpyxl.Workbook(); o = out.active; o.title = 'Table'
    maxr = min(ws.max_row, 400); maxc = min(ws.max_column, 30)  # build_site/rc_pipeline read columns A..AD only
    for r in range(1, maxr + 1):
        for c in range(1, maxc + 1):
            v = ws.cell(r, c).value
            if v is None: continue
            o.cell(r, c).value = cell(r, c) if (isinstance(v, str) and v.startswith('=')) else v
    out.save(dst)

def recalc(xdir, rdir):
    os.makedirs(rdir, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(xdir, '*.xlsx'))):
        calc_file(f, os.path.join(rdir, os.path.basename(f)))
