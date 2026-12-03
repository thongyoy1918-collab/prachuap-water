import json,math,sys,os
from matplotlib.path import Path
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data.json'))); TB=json.load(open('tambon_77.json')); SA=json.load(open('small_all.json'))
KX,KY=108.9,110.6
def dist(a,b): return math.hypot((a[0]-b[0])*KX,(a[1]-b[1])*KY)
AMP={a['n']:[Path(r) for r in a['r']] for a in D['amp'] if a['p']=='77'}
def inside(paths,p): return any(P.contains_point(p) for P in paths)
SEA=Path(D['sea']); SEAV=D['sea']
COAST=[]
for a in D['amp']:
  if a['p']!='77': continue
  for r in a['r']:
    for i in range(len(r)-1):
      a0,a1=r[i],r[i+1]; n=max(1,int(dist(a0,a1)/0.3))
      for k in range(n): COAST.append((a0[0]+(a1[0]-a0[0])*k/n,a0[1]+(a1[1]-a0[1])*k/n))
ALLP=[Path(r) for a in D['amp'] for r in a['r']]
COAST=[p for p in COAST if all(not any(P.contains_point((p[0]+d,p[1])) for P in ALLP) for d in (0.006,0.02,0.04))]
# keep only boundary points not shared with other amphoe polygons (true coast): point not near other amphoe boundary interior
import numpy as np
CA=np.array(COAST)
def coastd(pts):
  P=np.array(pts); dx=(P[:,None,0]-CA[None,:,0])*KX; dy=(P[:,None,1]-CA[None,:,1])*KY
  return np.sqrt(dx*dx+dy*dy).min(1)
def near_sea(p): return SEA.contains_point(p) or coastd([p])[0]<0.8
TAM=[(t['t'],t['a'],[Path(r) for r in t['rings']]) for t in TB]
ACODE={'เมืองประจวบคีรีขันธ์':'7701','กุยบุรี':'7702','ทับสะแก':'7703','บางสะพาน':'7704','บางสะพานน้อย':'7705','ปราณบุรี':'7706','หัวหิน':'7707','สามร้อยยอด':'7708'}
def tambon_of(p,code=None):
  for t,a,ps in TAM:
    if (code is None or a==code) and inside(ps,p): return t
  best=None
  for t,a,ps in TAM:
    if code and a!=code: continue
    for P in ps:
      d=min(dist(p,q) for q in P.vertices[::3])
      if best is None or d<best[0]: best=(d,t)
  return best[1] if best else ''
def amp_of(p):
  for n,ps in AMP.items():
    if inside(ps,p): return n
  return None
# ---- stream components
segs=[]
for k in ('main','sec'):
  for s in D['riv'][k]:
    if s['n'] and len(s['c'])>1: segs.append((s['n'],s['c'],k))
byname={}
for i,(n,c,k) in enumerate(segs): byname.setdefault(n,[]).append(i)
comps=[]
for n,idx in byname.items():
  par={i:i for i in idx}
  def f(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
  for a in idx:
    for b in idx:
      if a<b and f(a)!=f(b):
        ea=[segs[a][1][0],segs[a][1][-1]]; eb=[segs[b][1][0],segs[b][1][-1]]
        if min(dist(x,y) for x in ea for y in eb)<0.25: par[f(a)]=f(b)
  g={}
  for i in idx: g.setdefault(f(i),[]).append(i)
  for v in g.values(): comps.append({'n':n,'segs':[segs[i][1] for i in v],'main':any(segs[i][2]=='main' for i in v)})
for c in comps:
  c['pts']=[p for s in c['segs'] for p in s]
  ends=[]
  for s in c['segs']:
    for e in (s[0],s[-1]):
      cnt=sum(1 for s2 in c['segs'] for e2 in (s2[0],s2[-1]) if dist(e,e2)<0.05)
      if cnt==1: ends.append(e)
  c['ends']=ends or [c['pts'][0],c['pts'][-1]]
  c['len']=sum(dist(s[i],s[i+1]) for s in c['segs'] for i in range(len(s)-1))
def build(an,ps=None,code=None,rmin=3.0,tmin=2.5,lvl='amp'):
  ps=ps or AMP[an]; code=code or ACODE[an]
  cs=[]
  for c in comps:
    ins=[p for p in c['pts'] if inside(ps,p)]
    if not ins: continue
    li=sum(dist(s[i],s[i+1]) for s in c['segs'] for i in range(len(s)-1) if inside(ps,((s[i][0]+s[i+1][0])/2,(s[i][1]+s[i+1][1])/2)))
    if li<min(1.0,tmin): continue
    d=dict(c); d['li']=li; d['ins']=ins; d['x0']=min(p[0] for p in ins); d['x1']=max(p[0] for p in ins); cs.append(d)
  merged=True
  while merged:
    merged=False
    for a in cs:
      for b in cs:
        if a is not b and a['n']==b['n']:
          lim=15 if a['main'] and b['main'] else 6 if a['n'].startswith(('แม่น้ำ','คลอง')) else 1.5
          if min(dist(x,y) for x in a['ends'] for y in b['ends'])<lim:
            a['segs']=a['segs']+b['segs']; a['pts']=a['pts']+b['pts']; a['ins']=a['ins']+b['ins']; a['li']+=b['li']; a['len']+=b['len']
            a['x0']=min(a['x0'],b['x0']); a['x1']=max(a['x1'],b['x1'])
            ea=a['ends']+b['ends']; a['ends']=[max(ea,key=lambda e:e[0]),min(ea,key=lambda e:e[0])]+[e for e in ea if near_sea(e)]
            cs.remove(b); merged=True; break
      if merged: break
  for i,c in enumerate(cs): c['i']=i
  # downstream classification
  for c in cs:
    c['sea']=None; c['join']=None
    cd=coastd(c['pts']); k=int(cd.argmin())
    if cd[k]<0.8: c['sea']=c['pts'][k]
    cand=[] if c['sea'] else sorted(c['ends']+[max(c['pts'],key=lambda p:p[0])],key=lambda e:-e[0])
    for e in cand:
      best=None
      for o in cs:
        if o is c: continue
        dd=min(dist(e,q) for q in o['pts'])
        if dd<0.6 and (best is None or o['len']>best[1]['len']): best=(dd,o)
      if best: c['join']=(best[1]['i'],e); break
    c['dn']=c['sea'] or (c['join'][1] if c['join'] else max(c['ends']+[max(c['pts'],key=lambda p:p[0])],key=lambda e:e[0]))
  MR=[(r['lon'],r['lat']) for r in D['lm'] if inside(ps,(r['lon'],r['lat']))]
  for c in cs:
    if c['sea'] or c['join']: continue
    for m in MR:
      if dist(c['dn'],m)<4:
        for o in cs:
          if o is c: continue
          w=min(o['pts'],key=lambda p:p[0])
          if dist(w,m)<3 and o['li']>c['li']*0.3:
            c['join']=(o['i'],w); c['dn']=w; c['viaRes']=True; break
      if c['join']: break
  # cycles guard: a joins b and b joins a -> longer is row
  for c in cs:
    if c['join']:
      o=cs[c['join'][0]]
      if o['join'] and o['join'][0]==c['i']:
        (c if c['len']<o['len'] else o)['join']; 
        if c['len']>=o['len']: c['join']=None
  rows=[c for c in cs if not c['join'] and c['li']>=rmin]
  rows=sorted(rows,key=lambda c:-c['li'])[:13]
  for c in rows: c['tbn']=tambon_of(c['dn'] if inside(ps,c['dn']) else min(c['ins'],key=lambda p:dist(p,c['dn'])),code)
  tlat={}
  for c in rows: tlat.setdefault(c['tbn'],[]).append(c['dn'][1])
  rows.sort(key=lambda c:(-max(tlat[c['tbn']]),-c['dn'][1]))
  rowi={c['i'] for c in rows}
  # tributaries
  out=[]
  for r in rows:
    tr=[c for c in cs if c['join'] and c['join'][0]==r['i'] and c['li']>=tmin]
    tr.sort(key=lambda c:-c['li'])
    R={'n':r['n'],'x0':round(r['x0'],4),'li':round(r['li'],1),'lat':r['dn'][1],'cid':r['i']}
    if r['sea'] and min(dist(r['sea'],q) for q in r['ins'])>2.5:
      far=max(r['ins'],key=lambda p:p[0]); outp=[p for p in r['pts'] if not inside(ps,p)]
      nxt=min(outp,key=lambda p:dist(p,far)) if outp else None; a2=amp_of(nxt) if nxt else None
      r['sea']=None; r['dn']=far; R['x1']=round(r['x1'],4)
      if lvl=='tam':
        t2=tambon_of(nxt) if nxt else ''; R['endNote']='ไหลต่อเขต ต.'+t2 if t2 and t2!=an else 'ไหลออกนอกเขตตำบล'
      else: R['endNote']='ไหลต่อเขต อ.'+a2 if a2 else 'ไหลออกนอกเขตอำเภอ'
    elif r['sea']: R['toSea']=True
    elif 'endNote' not in R:
      e=r['dn']; a2=amp_of(e)
      lr=[x for x in D['lm'] if dist(e,(x['lon'],x['lat']))<(14 if x['size']=='l' else 3) and x['lon']>=e[0]-0.01]
      if lr: R['x1']=round(max(r['x1'],r['x0']+0.02),4); R['endNote']='ไหลลง'+lr[0]['name'].replace('อ่างเก็บน้ำ','อ่างฯ '); a2=None
      R['x1']=round(max(r['x1'],r['x0']+0.02),4)
      if 'endNote' in R: pass
      elif lvl=='tam' and not inside(ps,e):
        t2=tambon_of(e); R['endNote']='ไหลต่อเขต ต.'+t2 if t2 and t2!=an else 'ไหลออกนอกเขตตำบล'
      elif lvl!='tam' and a2 and a2!=an: R['endNote']='ไหลต่อเขต อ.'+a2.replace('เมืองประจวบคีรีขันธ์','เมืองฯ')
      elif not inside(ps,e): R['endNote']='ไหลออกนอกเขตอำเภอ'
      else:
        dsea=float(coastd([e])[0]); R['endNote']='ปลายห่างฝั่ง ~%.1f กม.'%dsea if dsea<6 else ''
    R['tb']=tambon_of(r['dn'] if inside(ps,r['dn']) else min(r['ins'],key=lambda p:dist(p,r['dn'])),code)
    sides={'up':[],'down':[]}; T=[]
    for t in tr:
      jx=t['join'][1][0]
      if not inside(ps,t['join'][1]): continue
      side='up' if (sum(p[1] for p in t['ins'])/len(t['ins']))>t['join'][1][1] else 'down'
      x0=t['x0']; rng=(min(x0,jx),max(x0,jx))
      if rng[1]-rng[0]<0.008: continue
      ok=lambda s: len(sides[s])<2 and all(rng[1]<a-0.004 or rng[0]>b+0.004 for a,b in sides[s])
      if not ok(side):
        side='down' if side=='up' else 'up'
        if not ok(side): continue
      sides[side].append(rng); T.append({'n':t['n'],'x0':round(x0,4),'xj':round(jx,4),'side':side,'li':round(t['li'],1),'cid':t['i']})
      if len(T)>=4: break
    R['trib']=T; out.append(R)
  # reservoirs
  res=[]
  for r in D['lm']:
    if inside(ps,(r['lon'],r['lat'])): res.append(dict(n=r['name'].replace('อ่างเก็บน้ำ','อ่างฯ '),cap=r['cap'],lon=r['lon'],lat=r['lat'],kind='m'))
  pool=[dict(n=s['name'],cap=s['cap'],lon=s['lon'],lat=s['lat']) for s in D['small']]+[dict(n=s['name'],cap=s['cap'],lon=s['lon'],lat=s['lat']) for s in SA['rid']]+[dict(n=s['name'],cap=s['cap'],lon=s['lon'],lat=s['lat']) for s in SA['fsb']]
  for s in pool:
    p=(s['lon'],s['lat'])
    if not inside(ps,p) or s['cap'] is None: continue
    s=dict(s); s['cap']=CAPFIX.get(s['n'].replace('อ่างเก็บน้ำ','').replace('อ่างฯ','').strip(),s['cap'])
    nm=s['n'].replace('อ่างเก็บน้ำ','อ่างฯ ').replace('อ่างฯ  ','อ่างฯ ').strip()
    if any(dist(p,(q['lon'],q['lat']))<0.6 for q in res): continue
    res.append(dict(n=nm,cap=float(s['cap']),lon=s['lon'],lat=s['lat'],kind='s'))
  # attach
  global EXTRA
  EXTRA=[]
  drawn=[]
  for R in out:
    drawn.append((R,None,cs[R['cid']]))
    for t in R['trib']: drawn.append((R,t,cs[t['cid']]))
  for v in res:
    p=(v['lon'],v['lat']); v['tb']=tambon_of(p,code)
    best=min(drawn,key=lambda d:min(dist(p,q) for q in d[2]['pts']))
    R,t,c=best; dd=min(dist(p,q) for q in c['pts']); v['d']=round(dd,2); v['on']=(t or R)['n']
    tgt=t or R; x0=tgt['x0']
    if dd>3:
      EXTRA.append({'n':v['n']+' †','cap':'%.3f'%v['cap'] if v['cap']<10 else '%.2f'%v['cap'],'tb':v['tb'],'kind':v['kind']}); continue
    o={'n':v['n'],'cap':'%.3f'%v['cap'] if v['cap']<10 else '%.2f'%v['cap'],'tb':v['tb'],'col':'#1F2933' if v['kind']=='m' else '#E23B3B'}
    if abs(v['lon']-x0)<0.012 and 'res' not in tgt: tgt['res']=o
    else:
      o.update(x=round(min(max(v['lon'],x0+0.004),(tgt.get('xj') or tgt.get('x1') or 999)-0.004),4),kind=v['kind'])
      tgt.setdefault('smalls',[]).append(o)
  return out,res
CAPFIX={'หุบผึ้ง':0.184,'เขาคันหอก':0.85}
EN={'กุยบุรี':'Kui Buri','ทับสะแก':'Thap Sakae','บางสะพาน':'Bang Saphan','บางสะพานน้อย':'Bang Saphan Noi','ปราณบุรี':'Pran Buri','หัวหิน':'Hua Hin','สามร้อยยอด':'Sam Roi Yot'}
MTN={'กุยบุรี','ทับสะแก','บางสะพาน','บางสะพานน้อย','หัวหิน'}
def spec(an):
  out,res=build(an)
  for R in out:
    for o in [R]+R['trib']:
      for k in ('cid','lat'): o.pop(k,None)
  far=bool(EXTRA)
  xs=[R['x0'] for R in out]+[t['x0'] for R in out for t in R['trib']]
  allv=[p for P in AMP[an] for p in P.vertices]
  lo0=min(xs)-0.012; lo1=max(p[0] for p in allv)+0.004
  st=[]
  for i,R in enumerate(out):
    if st and st[-1]['t']=='ต.'+R['tb']: st[-1]['j']=i
    else: st.append({'t':'ต.'+R['tb'],'i':i,'j':i})
  n=len(out)
  stripes=[{'t':z['t'],'a':'top' if z['i']==0 else z['i']-0.5,'b':'bot' if z['j']==n-1 else z['j']+0.5} for z in st]
  notes=['แสดงลำน้ำยาว ≥ 3 กม. และสาขา ≥ 2.5 กม. ในเขตอำเภอ (ชั้นข้อมูล สชป.14)',
         'เชื่อมต่อเมื่อปลายลำน้ำห่างกันไม่เกิน 0.6 กม.',
         'ความยาวลำน้ำคิดเฉพาะช่วงในเขตอำเภอ (โดยประมาณ)',
         'อ่างฯ แสดงบนลำน้ำในผังที่ใกล้ที่สุด'+(' · † ห่างลำน้ำเกิน 3 กม. ไม่แสดงในผัง' if far else ''),
         'ตำบลของลำน้ำระบุตามตำแหน่งปลายน้ำ',
         'แกนล่างแสดงลองจิจูดโดยประมาณ ผังเป็นแผนภาพ ไม่ใช้มาตราส่วน']
  return {'extra':EXTRA,'systems':out,'stripes':stripes,'lo0':round(lo0,3),'lo1':round(lo1,3),'mtn':an in MTN,'ampName':an,
    'title':'ผังน้ำอำเภอ'+an,'titleEn':'Schematic Drainage Diagram, '+EN[an],'mNote':'M = อ่างเก็บน้ำขนาดใหญ่/กลาง   S = อ่างเก็บน้ำขนาดเล็ก',
    'dateM':'3 ธ.ค. 69','src':'ชั้นข้อมูลลำน้ำ สชป.14 · ขอบเขตตำบล · บัญชีอ่างเก็บน้ำ ชป./อปท.','made':'ฝ่ายจัดสรรน้ำฯ โครงการชลประทานประจวบคีรีขันธ์ · ธ.ค. 2569','notes':notes}
def LOCBOX(an):
  v=[p for t,a,pp in TAM if a==ACODE[an] for P in pp for p in P.vertices]; la=[p[1] for p in v]; lo=[p[0] for p in v]
  return [min(la)-0.04,max(la)+0.04,(min(lo)+max(lo))/2+0.02,max(lo)-min(lo)+0.12]
def spec_tam(tn,acode):
  T=[t for t in TAM if t[0]==tn and t[1]==acode][0]; ps=T[2]
  an=[k for k,v in ACODE.items() if v==acode][0]
  out,res=build(tn,ps,acode,rmin=0.8,tmin=0.5,lvl='tam')
  for R in out:
    for o in [R]+R['trib']:
      for k in ('cid','lat'): o.pop(k,None)
  xs=[R['x0'] for R in out]+[t['x0'] for R in out for t in R['trib']]
  allv=[p for P in ps for p in P.vertices]
  coastal=any(R.get('toSea') for R in out)
  lo0=min(xs)-0.006; lo1=max(p[0] for p in allv)+0.003
  rings=[[list(map(float,v)) for v in P.vertices] for P in ps]
  notes=['แสดงลำน้ำยาว ≥ 0.8 กม. และสาขา ≥ 0.5 กม. ในเขตตำบล (ชั้นข้อมูล สชป.14)',
         'เชื่อมต่อเมื่อปลายลำน้ำห่างกันไม่เกิน 0.6 กม.',
         'ความยาวลำน้ำคิดเฉพาะช่วงในเขตตำบล (โดยประมาณ)',
         'อ่างฯ แสดงบนลำน้ำในผังที่ใกล้ที่สุด'+(' · † ห่างลำน้ำเกิน 3 กม. ไม่แสดงในผัง' if EXTRA else ''),
         'แกนล่างแสดงลองจิจูดโดยประมาณ ผังเป็นแผนภาพ ไม่ใช้มาตราส่วน']
  return {'extra':EXTRA,'systems':out,'stripes':[{'t':'ต.'+tn,'a':'top','b':'bot'}],'lo0':round(lo0,3),'lo1':round(lo1,3),'mtn':False,'ampName':an,'hiRings':rings,'tamName':tn,
    'title':'ผังน้ำตำบล'+tn,'titleEn':'Schematic Drainage Diagram, Tambon level','sub':'อำเภอ'+an+' จังหวัดประจวบคีรีขันธ์','locBox':LOCBOX(an),'ampTam':[{'t':t,'r':[[[round(x,4),round(y,4)] for x,y in P.vertices[::2]] for P in pp]} for t,a,pp in TAM if a==acode],'mNote':'M = อ่างเก็บน้ำขนาดใหญ่/กลาง   S = อ่างเก็บน้ำขนาดเล็ก',
    'dateM':'3 ธ.ค. 69','src':'ชั้นข้อมูลลำน้ำ สชป.14 · ขอบเขตตำบล · บัญชีอ่างเก็บน้ำ ชป./อปท.','made':'ฝ่ายจัดสรรน้ำฯ โครงการชลประทานประจวบคีรีขันธ์ · ธ.ค. 2569','notes':notes}
if __name__=='__main__' and len(sys.argv)>2 and sys.argv[1]=='tam':
  sp=spec_tam(sys.argv[2],sys.argv[3]); json.dump(sp,open('all/tam_%s.json'%sys.argv[2],'w'),ensure_ascii=False)
  for R in sp['systems']: print(R['n'],R['li'],R.get('toSea'),R.get('endNote'),[t['n'] for t in R['trib']],[x['n'] for x in R.get('smalls',[])],R.get('res',{}).get('n'))
  print('extra',[x['n'] for x in sp['extra']]); sys.exit()
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='spec':
  for an in EN:
    json.dump(spec(an),open('all/spec_%s.json'%an,'w'),ensure_ascii=False); print('ok',an)
  sys.exit()
if __name__=='__main__':
  for an in sys.argv[1:] or ACODE:
    if an.startswith('เมือง'): continue
    out,res=build(an)
    print('==',an,len(out),'rows',sum(len(r['trib']) for r in out),'tribs',len(res),'res')
    for R in out: print('  ',R['tb'],R['n'],R['li'],'sea' if R.get('toSea') else R.get('endNote'),[t['n'] for t in R['trib']],[s['n'] for s in R.get('smalls',[])],R.get('res',{}).get('n'))
    for v in res: print('    res',v['n'],v['kind'],v['cap'],'->',v['on'],v['d'])
