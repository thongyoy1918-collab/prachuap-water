#!/usr/bin/env python3
"""อัปเดตแดชบอร์ดข้อมูลน้ำประจวบฯ ประจำวัน
ใช้: python3 kit/run_daily.py <โฟลเดอร์รายงานประจำวัน .xlsx (ชื่อไฟล์จริง เช่น 'รายงานประจำวันที่  30 พ.ย. 69.xlsx')>
- รันใน root ของ repo prachuap-water
- ผลลัพธ์: index.html (PWA), flood-monitor/reservoirs.json, kit/rc/*.xlsx, kit/site_template.html (SPD), kit/rain.json, kit/hw_hist.json
  และ /tmp/dash/index.html สำหรับ publish ขึ้น artifact, /tmp/dash/summary.txt ตารางเทียบวันก่อน
"""
import sys,os,re,json,glob,shutil,subprocess,datetime
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));K=os.path.join(REPO,'kit')
os.environ.setdefault('HIST_DIR',os.path.join(REPO,'daily','hist'))
rep=os.path.abspath(sys.argv[1]);W='/tmp/dash';shutil.rmtree(W,ignore_errors=True);os.makedirs(W+'/in/rc')
for f in os.listdir(K):
    if os.path.isfile(os.path.join(K,f)): shutil.copy(os.path.join(K,f),W)
for f in glob.glob(K+'/rc/*.xlsx'): shutil.copy(f,W+'/in/rc')
TM={'ม.ค.':1,'ก.พ.':2,'มี.ค.':3,'เม.ย.':4,'พ.ค.':5,'มิ.ย.':6,'ก.ค.':7,'ส.ค.':8,'ก.ย.':9,'ต.ค.':10,'พ.ย.':11,'ธ.ค.':12}
def fdate(f):
    m=re.search(r'(\d{1,2})\s*(\S+?\.\S*?\.)\s*(\d{2})',os.path.basename(f));return datetime.date(int(m.group(3))+1957,TM[m.group(2)],int(m.group(1)))
reps=sorted(glob.glob(rep+'/*.xlsx'),key=lambda f:(fdate(f),os.path.getmtime(f)))
newest=reps[-1];print('newest report',os.path.basename(newest))
def run(*a):
    r=subprocess.run(a,cwd=W,capture_output=True,text=True)
    if r.returncode: print(r.stdout[-3000:],r.stderr[-3000:]);sys.exit('FAILED: '+' '.join(a))
    return r
r=run('timeout','900','python3','rc_pipeline.py','in/rc',rep,'out');print('\n'.join(l for l in r.stdout.splitlines() if 'stale' in l))
print(run('python3','rain_update.py','rain.json',rep).stdout.strip()[-300:])
r=run('python3','build_site.py','out/_recalc',newest,'site_template.html','site.html',rep);print(r.stderr[-1500:])
s=open(W+'/site.html',encoding='utf-8').read()
assert not re.search(r'__[A-Z0-9]+__',s.replace('___','')),'unreplaced token'
dec=json.JSONDecoder()
def g(h,mk): return dec.raw_decode(h,h.index(mk)+len(mk))[0]
# PWA
p=REPO+'/index.html';h=open(p,encoding='utf-8').read();old=h;i=h.index('<title>ข้อมูลน้ำประจวบฯ</title>')
open(p,'w',encoding='utf-8').write(h[:i]+s);shutil.copy(W+'/site.html',W+'/index.html')
# summary vs previous
O={r['id']:r for r in g(old,'const RES = ')};N=g(s,'const RES = ');lines=[]
for r in N:
    o=O.get(r['id'],{}).get('cur');d='' if o is None else f"{r['cur']-o:+.3f}"
    lines.append(f"{r['name']}|{o if o is not None else ''}|{r['cur']:.3f}|{d}|{r['pct']:.2f}|inf {r.get('inf')}|rel {r.get('rel')}")
lines.append(f"รวม|{sum(O[k]['cur'] for k in O):.3f}|{sum(r['cur'] for r in N):.3f}")
open(W+'/summary.txt','w').write('\n'.join(lines));print('\n'.join(lines))
# flood-monitor
RES={r['id']:r for r in N};RC=g(s,'const RC = ');today=g(s,'const TODAY = ') if 'const TODAY = ' in s else None
fp=REPO+'/flood-monitor/reservoirs.json';d=json.load(open(fp))
n=(fdate(newest)-datetime.date(fdate(newest).year,1,1)).days+1
for e in d['large_medium']:
    r=RES[e['id']];e.update(stor=r['cur'],pct=round(r['pct'],1),lvl=r['lvl'],inf=r['inf'],rel=r['rel'])
    a=RC[r['rc']]['act'];e['rc']['act']=[(a[i] if i<len(a) else None) for i in range(0,n,3)];e['rc']['n']=n
json.dump(d,open(fp,'w'),ensure_ascii=False)
# keep state: filled RC files, rain/hw, SPD back into template
for f in glob.glob(W+'/out/xlsx/*.xlsx'): shutil.copy(f,K+'/rc/')
for f in ('rain.json','hw_hist.json'): shutil.copy(W+'/'+f,K+'/'+f)
t=open(K+'/site_template.html',encoding='utf-8').read();ki=t.index('const SPD=')+10;_,te=dec.raw_decode(t[ki:])
si=s.index('const SPD=')+10;_,se=dec.raw_decode(s[si:]);open(K+'/site_template.html','w',encoding='utf-8').write(t[:ki]+s[si:si+se]+t[ki+te:])
stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).strftime('%Y%m%d%H%M')
for f,pat in ((REPO+'/sw.js','wp-'),(REPO+'/flood-monitor/sw.js','fm-')):
    x=open(f).read();open(f,'w').write(re.sub(r'const C="'+pat+r'\d+"','const C="'+pat+stamp+'"',x))
print('DATE',fdate(newest).isoformat(),'OK')
