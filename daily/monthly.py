# -*- coding: utf-8 -*-
"""ปริมาณน้ำในอ่างย้อนหลัง 1 เดือน (รายวัน) — 9 อ่าง จาก daily/hist/*.json + kit/rc/*.xlsx (URC/LRC/LBC)
ผลลัพธ์ prm/month/<key>.jpg .pdf .xlsx _t.jpg และ index.json   ใช้: python daily/monthly.py [YYYY-MM-DD วันสุดท้าย]"""
import json,base64,os,sys,glob,datetime as dt,asyncio,warnings
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
HIST=os.path.join(HERE,'hist');OUT=os.path.join(ROOT,'prm','month');RCD=os.path.join(ROOT,'kit','rc')
RES=[# key, ชื่อ, อำเภอ, ความจุ, แถว s1, แถว sr, เลขไฟล์ RC, ข้อความรอง
 ('pranburi','เขื่อนปราณบุรี','ปราณบุรี',391,10,7,0,'อ่างเก็บน้ำขนาดใหญ่'),
 ('saingam','อ่างเก็บน้ำห้วยไทรงาม','หัวหิน',9.75,11,9,1,'โครงการพระราชดำริ'),
 ('mongkhon','อ่างเก็บน้ำห้วยมงคล','หัวหิน',5.85,12,10,2,'โครงการพระราชดำริ'),
 ('yangchum','อ่างเก็บน้ำยางชุม','กุยบุรี',41.1,13,11,3,'อ่างเก็บน้ำขนาดกลาง'),
 ('wangten','อ่างเก็บน้ำห้วยวังเต็น','กุยบุรี',11.4,14,12,4,'อ่างเก็บน้ำขนาดกลาง'),
 ('khlongbueng','อ่างเก็บน้ำคลองบึง','เมืองฯ',22.2,15,13,5,'อ่างเก็บน้ำขนาดกลาง'),
 ('anghin','อ่างเก็บน้ำห้วยอ่างหิน','เมืองฯ',2.8,16,14,6,'อ่างเก็บน้ำขนาดกลาง'),
 ('chonglom','อ่างเก็บน้ำคลองช่องลม','ทับสะแก',5.5,17,15,7,'อ่างเก็บน้ำขนาดกลาง'),
 ('chakra','อ่างเก็บน้ำคลองจะกระ','ทับสะแก',10.4,18,16,8,'อ่างเก็บน้ำขนาดกลาง')]
TM=['','ม.ค.','ก.พ.','มี.ค.','เม.ย.','พ.ค.','มิ.ย.','ก.ค.','ส.ค.','ก.ย.','ต.ค.','พ.ย.','ธ.ค.']
th=lambda d,y=False:'%d %s'%(int(d[8:]),TM[int(d[5:7])])+(' %d'%(int(d[:4])+543) if y else '')
f3=lambda v:'{:,.3f}'.format(v)
def sg(v): return '–' if v is None else (('+' if v>0.0005 else '−' if v<-0.0005 else '±')+'{:,.3f}'.format(abs(v)))
def rc_table(i):
  import openpyxl
  f=[x for x in glob.glob(os.path.join(RCD,'*.xlsx')) if os.path.basename(x).startswith('%d.'%i)][0]
  ws=openpyxl.load_workbook(f,data_only=True,read_only=True)['Table'];R={}
  for r in ws.iter_rows(min_row=1,max_row=400,max_col=7,values_only=True):
    if isinstance(r[0],dt.datetime) and all(isinstance(v,(int,float)) for v in r[4:7]): R['%02d-%02d'%(r[0].month,r[0].day)]=dict(urc=r[4],lrc=r[5],lbc=r[6])
  return R
def collect(res,isos):
  key,nm,amp,cap,r1,r2,ri,_=res;rows=[];fixes=[]
  for iso in isos:
    a=json.load(open(os.path.join(HIST,iso+'.json'),encoding='utf-8'));s=a['s1'];r=a['sr'];g=lambda k:float(s.get('%s%d'%(k,r1)) or 0)
    E=s.get('E%d'%r1)
    if not isinstance(E,(int,float)): continue
    comp=any(('%s%d'%(c,r1)) in s for c in 'JLPR')
    x=dict(d=iso,E=float(E),lv=r.get('B%d'%r2),I=g('I'),J=g('J'),L=g('L'),N=g('N'),PR=g('P')+g('R'),T=g('T'),rain=float(r.get('L%d'%r2) or g('X') or 0),comp=comp)
    if x['I']>cap*0.5: v=x['I'];x['I']=v/1000;fixes.append('น้ำไหลลงวันที่ %s ในรายงานบันทึกเป็น %g จึงใช้ %.3f ล้าน ลบ.ม.'%(th(iso),v,x['I']))
    x['out']=x['J']+x['L']+x['PR'] if comp else x['T']
    rows.append(x)
  for i in range(1,len(rows)-1):  # ค่ากระโดดวันเดียว (กรอกผิด) → เฉลี่ยวันก่อน-หลัง
    p_,x,n_=rows[i-1],rows[i],rows[i+1]
    if abs(x['E']-(p_['E']+n_['E'])/2)>0.02*cap and abs(p_['E']-n_['E'])<0.01*cap:
      v=x['E'];x['E']=round((p_['E']+n_['E'])/2,3);fixes.append('ปริมาณน้ำวันที่ %s ในรายงานบันทึกเป็น %g ผิดปกติ จึงใช้ค่าเฉลี่ยวันก่อน-หลัง %.3f'%(th(x['d']),v,x['E']))
  if len(rows)>2:  # วันแรกกระโดด (เช่น ปราณบุรี 23 พ.ย. = 391) → ต่อแนวจาก 2 วันถัดไป
    x,n1,n2=rows[0],rows[1],rows[2]
    if abs(x['E']-n1['E'])>0.02*cap and abs(n1['E']-n2['E'])<0.01*cap:
      v=x['E'];x['E']=round(2*n1['E']-n2['E'],3);fixes.append('ปริมาณน้ำวันที่ %s ในรายงานบันทึกเป็น %g ผิดปกติ จึงประมาณจากแนวโน้มวันถัดไป %.3f'%(th(x['d']),v,x['E']))
  est=set()
  for i,x in enumerate(rows):
    if not isinstance(x['lv'],(int,float)):
      A=[y for y in rows[:i] if isinstance(y['lv'],(int,float))];B=[y for y in rows[i+1:] if isinstance(y['lv'],(int,float))]
      if A and B and B[0]['E']!=A[-1]['E']: x['lv']=A[-1]['lv']+(x['E']-A[-1]['E'])/(B[0]['E']-A[-1]['E'])*(B[0]['lv']-A[-1]['lv'])
      elif A: x['lv']=A[-1]['lv']
      est.add(x['d'])
    x['F']=x['E']/cap*100;x['H']=cap-x['E']
  for i,x in enumerate(rows): x['dE']=x['E']-rows[i-1]['E'] if i else None
  if key=='mongkhon':  # ห้วยมงคล ตั้งแต่ 1 ธ.ค.: ระบายรวม = ปริมาณน้ำที่หายไปจากวันก่อน + น้ำไหลลง (ตามที่ผู้ใช้กำหนด)
    for i,x in enumerate(rows):
      if i and x['d'][5:7]=='12' and x['dE'] is not None: x['out']=max(0.0,-x['dE']+x['I'])
  same=[x['d'] for i,x in enumerate(rows) if i and x['E']==rows[i-1]['E'] and x['lv']==rows[i-1]['lv']]
  RC=rc_table(ri)
  for x in rows: x.update(RC.get(x['d'][5:],dict(urc=None,lrc=None,lbc=None)))
  return rows,est,same,fixes
def stat(x):
  if x['urc'] is None: return ('–','#5B7089')
  return ('เหนือ URC','#B42318') if x['E']>x['urc'] else (('ต่ำกว่า LRC','#B7791F') if x['E']<x['lrc'] else ('ในเกณฑ์','#2E7D4F'))
def make_html(res,rows,est,same,fixes,fonts,logo):
  key,nm,amp,cap,r1,r2,ri,sub=res;a,b=rows[0],rows[-1];N=len(rows)
  dE=b['E']-a['E'];sumO=sum(x['out'] for x in rows[1:]);sumJ=sum(x['J'] for x in rows[1:]);sumL=sum(x['L'] for x in rows[1:]);sumPR=sum(x['PR'] for x in rows[1:])
  sumI=sum(x['I'] for x in rows[1:]);sumRain=sum(x['rain'] for x in rows)
  loss=-(dE+sumO-sumI)/max(N-1,1)
  vals=[x['E'] for x in rows]+[v for x in rows for v in (x['urc'],x['lrc']) if v is not None]+[cap]
  import math
  rg=max(vals)-min(vals);stp=[q for q in (0.5,1,2,5,10,20,25,50,100) if rg/q<=7][0]
  lo=math.floor(min(vals)/stp)*stp;hi=math.ceil((max(vals)+rg*0.05)/stp)*stp
  cw,ch=700,190;pl,pr,pt,pb=34,62,12,22
  X=lambda j:pl+j*(cw-pl-pr)/max(N-1,1);Y=lambda v:pt+(hi-v)/(hi-lo)*(ch-pt-pb)
  def ln(k,col,w,dash=''):
    p=[f'{X(j):.1f},{Y(x[k]):.1f}' for j,x in enumerate(rows) if x[k] is not None]
    return f'<polyline points="{" ".join(p)}" fill="none" stroke="{col}" stroke-width="{w}" {dash}/>' if len(p)>1 else ''
  svg=f'<svg viewBox="0 0 {cw} {ch}" width="100%">'
  band=[(j,x) for j,x in enumerate(rows) if x['urc'] is not None]
  if band: svg+=f'<polygon points="{" ".join(f"{X(j):.1f},{Y(x["urc"]):.1f}" for j,x in band)} {" ".join(f"{X(j):.1f},{Y(x["lrc"]):.1f}" for j,x in reversed(band))}" fill="#F6F1E3"/>'
  v=lo
  while v<=hi+1e-9:
    svg+=f'<line x1="{pl}" x2="{cw-pr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#E3E8EF"/><text x="{pl-5}" y="{Y(v)+3:.1f}" text-anchor="end" class="ax">{v:g}</text>';v+=stp
  svg+=f'<line x1="{pl}" x2="{cw-pr}" y1="{Y(cap):.1f}" y2="{Y(cap):.1f}" stroke="#5B7089" stroke-dasharray="3 3"/><text x="{pl+4}" y="{Y(cap)-4:.1f}" class="ax">ความจุ {cap:g}</text>'
  svg+=ln('urc','#C8901A',1.8)+ln('lrc','#7D8A99',1.8)+ln('lbc','#AAB4C0',1.3,'stroke-dasharray="2 3"')+ln('E','#1565C0',2.6)
  if band:
    l=band[-1][1];ys=[]
    for k,c in (('urc','#C8901A'),('lrc','#5B7089'),('lbc','#8A97A6')):
      y=Y(l[k])+3
      while any(abs(y-q)<9 for q in ys): y+=9
      ys.append(y);svg+=f'<text x="{cw-pr+4}" y="{y:.1f}" class="ax" fill="{c}">{k.upper()} {l[k]:.2f}</text>'
  for j,x in enumerate(rows):
    if j%5==0 or j==N-1: svg+=f'<text x="{X(j):.1f}" y="{ch-7}" text-anchor="middle" class="ax">{th(x["d"])}</text>'
  for j in (0,N-1):
    x=rows[j];svg+=f'<circle cx="{X(j):.1f}" cy="{Y(x["E"]):.1f}" r="3.2" fill="#fff" stroke="#1565C0" stroke-width="1.8"/><text x="{X(j)+(5 if j==0 else -5):.1f}" y="{Y(x["E"])+14:.1f}" text-anchor="{"start" if j==0 else "end"}" class="vl">{x["E"]:,.3f}</text>'
  svg+='</svg>'
  big=cap>100;fm=(lambda v:'{:,.3f}'.format(v))
  tr=''
  for x in rows:
    fl=('*' if x['d'] in est else '')+('†' if x['d'] in same else '');st,sc=stat(x)
    c=lambda v:(f3(v) if x['comp'] else '–')
    tr+=f'<tr><td class="l">{th(x["d"])}{fl}</td><td>{("+%.3f"%x["lv"]) if isinstance(x["lv"],(int,float)) else "–"}</td><td><b>{fm(x["E"])}</b></td><td>{x["F"]:.2f}</td><td class="{"dn" if (x["dE"] or 0)<-0.0005 else "up" if (x["dE"] or 0)>0.0005 else ""}">{sg(x["dE"])}</td><td>{x["I"]:.3f}</td><td>{c(x["J"])}</td><td>{c(x["L"])}</td><td>{c(x["PR"])}</td><td>{f3(x["out"])}</td><td>{x["rain"]:g}</td><td>{"%.2f"%x["urc"] if x["urc"] is not None else "–"}</td><td style="color:{sc};font-weight:600">{st}</td></tr>'
  cnt={};[cnt.__setitem__(stat(x)[0],cnt.get(stat(x)[0],0)+1) for x in rows]
  w=lambda v:'เพิ่มขึ้น' if v>0.0005 else 'ลดลง' if v<-0.0005 else 'ทรงตัว'
  rel=[]
  if sumJ>0.0005: rel.append(f'ส่งเข้าระบบ {f3(sumJ)}')
  if sumL>0.0005: rel.append(f'ประปา {f3(sumL)}')
  if sumPR>0.0005: rel.append(f'ลงลำน้ำเดิม/ล้น Spillway {f3(sumPR)}')
  notes=[f'ปริมาณน้ำ{w(dE)}จาก {fm(a["E"])} เป็น {fm(b["E"])} ล้าน ลบ.ม. ({a["F"]:.2f}% → {b["F"]:.2f}%) · ฝนที่หัวงานรวม {sumRain:.1f} มม. · น้ำไหลลงรวม {f3(sumI)} · ระบายรวม {f3(sumO)} ล้าน ลบ.ม.'+(f' ({" · ".join(rel)})' if rel else ' (ไม่มีการระบาย)'),
   ('เทียบเกณฑ์ Rule Curve: '+' · '.join(f'{k} {v} วัน' for k,v in cnt.items()))+(' · ตั้งแต่ 1 ธ.ค. ระบายรวมของห้วยมงคล = ปริมาณน้ำที่ลดลงจากวันก่อน + น้ำไหลลง' if res[0]=='mongkhon' else '')+(f' · ปริมาณน้ำลดลงมากกว่าส่วนที่ระบาย เฉลี่ยวันละ {loss:.3f} ล้าน ลบ.ม. (ระเหย/รั่วซึม/ใช้น้ำที่ไม่ได้บันทึก)' if loss>0.002 else '')]
  fl=[]
  if est: fl.append('* ระดับน้ำประมาณจากวันก่อน-หลัง (รายงานวันนั้นไม่มีระดับน้ำ)')
  if same: fl.append('† ค่าเท่ากับวันก่อนหน้า ควรตรวจสอบว่ากรอกข้อมูลใหม่แล้ว')
  if any(not x['comp'] for x in rows): fl.append('– ไม่มีรายละเอียดการระบายแยกประเภทในวันนั้น')
  fl+=fixes
  ru=th(b['d']);uc,_=stat(b)
  html=f'''<!doctype html><html><head><meta charset=utf-8><style>{fonts}
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:794px;height:1123px;font-family:Sarabun;color:#0F2A44;background:#fff;position:relative;overflow:hidden}}
.hd{{background:linear-gradient(100deg,#0B2545,#13315C 70%,#1B4F8C);color:#fff;padding:13px 28px 11px;display:flex;align-items:center;gap:14px;border-bottom:4px solid #C9A227}}
.hd img{{width:52px}}.hd .t{{flex:1}}.hd h1{{font-size:20px;font-weight:700;line-height:1.15}}.hd p{{font-size:11px;opacity:.85;margin-top:2px}}
.hd .dt{{text-align:right;border:1.5px solid #C9A227;border-radius:8px;padding:5px 11px}}.hd .dt b{{display:block;font-size:14px;color:#F2D06B}}.hd .dt span{{font-size:10px;opacity:.85}}
.wrap{{padding:9px 28px 0}}.kp{{display:grid;grid-template-columns:repeat(5,1fr);gap:7px}}
.k{{border:1px solid #DCE3EC;border-radius:7px;padding:6px 9px;border-top:3px solid var(--c)}}.k span{{font-size:9.6px;color:#3E5A7A;font-weight:600}}.k b{{display:block;font-size:17px;font-weight:700;line-height:1.15;color:var(--c)}}.k small{{font-size:8.6px;color:#3E5A7A}}
h2{{font-size:12.5px;font-weight:700;color:#0B2545;margin:8px 0 4px;display:flex;align-items:center;gap:7px}}h2:before{{content:"";width:4px;height:13px;background:#C9A227;border-radius:2px}}h2 small{{font-weight:400;font-size:9.5px;color:#3E5A7A;margin-left:auto}}
.box{{border:1px solid #DCE3EC;border-radius:7px;padding:3px 6px 0}}.ax{{font-size:7.6px;fill:#5B7089;font-family:Sarabun}}.vl{{font-size:9px;font-weight:700;fill:#1565C0;font-family:Sarabun}}
.lg{{font-size:8.8px;color:#3E5A7A;display:flex;gap:12px;justify-content:flex-end;margin:1px 4px -3px}}.lg i{{display:inline-block;width:14px;height:3px;margin-right:4px;vertical-align:2px}}
table{{width:100%;border-collapse:collapse;font-size:8.9px}}th{{background:#0B2545;color:#fff;font-weight:600;padding:3px 3px;font-size:8.3px;line-height:1.15;text-align:right}}th.l{{text-align:left}}
td{{padding:1.5px 3px;text-align:right;border-bottom:1px solid #E6EBF2;font-variant-numeric:tabular-nums;white-space:nowrap}}td.l{{text-align:left}}tr:nth-child(even) td{{background:#F8FAFC}}.dn{{color:#C2410C}}.up{{color:#15803D}}
.note{{font-size:8.6px;color:#3E5A7A;margin-top:4px;line-height:1.4}}
.ft{{position:absolute;bottom:0;left:0;right:0;padding:6px 28px;border-top:1px solid #DCE3EC;font-size:8.6px;color:#3E5A7A;display:flex;justify-content:space-between}}
</style></head><body>
<div class=hd><img src="data:image/png;base64,{logo}"><div class=t><h1>ปริมาณน้ำรายวันย้อนหลัง 1 เดือน {nm}</h1><p>{sub} · อ.{amp} จ.ประจวบคีรีขันธ์ · ความจุ {cap:g} ล้าน ลบ.ม. · ข้อมูลเวลา 07.00 น.</p></div>
<div class=dt><span>ย้อนหลัง 1 เดือน</span><b>{th(a["d"])} – {th(b["d"],True)}</b><span>รวม {N} วัน</span></div></div>
<div class=wrap><div class=kp>
<div class=k style="--c:#13315C"><span>ปริมาณน้ำล่าสุด</span><b>{fm(b["E"])}</b><small>ล้าน ลบ.ม. · {b["F"]:.2f}%</small></div>
<div class=k style="--c:#1565C0"><span>ระดับน้ำ</span><b>{("+%.2f"%b["lv"]) if isinstance(b["lv"],(int,float)) else "–"}</b><small>ม.รทก.{(" · เปลี่ยน %+.2f ม."%(b["lv"]-a["lv"])) if isinstance(b["lv"],(int,float)) and isinstance(a["lv"],(int,float)) else ""}</small></div>
<div class=k style="--c:{"#C2410C" if dE<0 else "#15803D"}"><span>เปลี่ยนแปลง 1 เดือน</span><b>{sg(dE)}</b><small>ล้าน ลบ.ม. · เฉลี่ย {dE/max(N-1,1):+.3f}/วัน</small></div>
<div class=k style="--c:#B7791F"><span>ระบายรวม</span><b>{f3(sumO)}</b><small>ล้าน ลบ.ม. · ไหลลง {f3(sumI)}</small></div>
<div class=k style="--c:{stat(b)[1]}"><span>เทียบเกณฑ์ Rule Curve</span><b>{uc}</b><small>{("URC %.2f · LRC %.2f"%(b["urc"],b["lrc"])) if b["urc"] is not None else "ไม่มีข้อมูลเกณฑ์"}</small></div></div>
<h2>ปริมาณน้ำเทียบเกณฑ์ควบคุม (Rule Curve)<small>ล้าน ลบ.ม.</small></h2>
<div class=box><div class=lg><span><i style="background:#1565C0"></i>ปริมาณน้ำจริง</span><span><i style="background:#C8901A"></i>URC</span><span><i style="background:#7D8A99"></i>LRC</span><span><i style="background:#AAB4C0"></i>LBC</span></div>{svg}</div>
<h2>ข้อมูลรายวัน<small>ปริมาณ/การไหล ล้าน ลบ.ม. · ระดับ ม.รทก. · ฝน มม.</small></h2>
<table><tr><th class=l>วันที่</th><th>ระดับน้ำ</th><th>ปริมาณน้ำ</th><th>% ความจุ</th><th>เปลี่ยนแปลง</th><th>น้ำไหลลง</th><th>ส่งเข้า<br>ระบบ</th><th>ประปา</th><th>ลำน้ำเดิม<br>/ล้น</th><th>ระบาย<br>รวม</th><th>ฝน</th><th>URC</th><th>เกณฑ์</th></tr>{tr}</table>
<p class=note>{"".join("• "+n+"<br>" for n in notes)}{" · ".join(fl)}</p></div>
<div class=ft><span>ที่มา : โครงการชลประทานประจวบคีรีขันธ์ สำนักงานชลประทานที่ 14 (รายงานสถานการณ์น้ำประจำวัน และกราฟ Rule Curve ปี 2569)</span><span>ข้อมูลถึง {ru}</span></div>
</body></html>'''
  meta=dict(key=key,name=nm,amp=amp,cap=cap,start=a['d'],end=b['d'],E=round(b['E'],3),F=round(b['F'],2),dE=round(dE,3),st=uc,label=f'{th(a["d"])} – {th(b["d"],True)}')
  return html,meta
def write_xlsx(res,rows,est,same,fixes,path):
  import openpyxl
  from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
  key,nm,amp,cap=res[:4];wb=openpyxl.Workbook();ws=wb.active;ws.title='รายวัน'
  F_=lambda **k:Font(name='TH SarabunPSK',size=13,**k)
  ws['A1']=f'ปริมาณน้ำรายวันย้อนหลัง 1 เดือน {nm} อ.{amp} ({th(rows[0]["d"])} – {th(rows[-1]["d"],True)}) ข้อมูลเวลา 07.00 น.';ws['A1'].font=Font(name='TH SarabunPSK',size=15,bold=True)
  H=['วันที่','ระดับน้ำ (ม.รทก.)','ปริมาณน้ำ (ล้าน ลบ.ม.)',f'% ความจุ ({cap:g})','เปลี่ยนแปลง','น้ำไหลลง','ส่งเข้าระบบ','ประปา','ลงลำน้ำเดิม/ล้น','ระบายรวม','รับน้ำได้อีก','ฝน (มม.)','URC','LRC','LBC','เกณฑ์','หมายเหตุ']
  ws.append([]);ws.append(H);sd=Side(style='thin',color='C9D3DF')
  for c in ws[3]: c.font=Font(name='TH SarabunPSK',size=13,bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='0B2545');c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
  for x in rows:
    nt=[]
    if x['d'] in est: nt.append('ระดับน้ำประมาณ')
    if x['d'] in same: nt.append('ค่าเท่ากับวันก่อนหน้า')
    cp=lambda v:round(v,4) if x['comp'] else None
    ws.append([dt.date.fromisoformat(x['d']),round(x['lv'],3) if isinstance(x['lv'],(int,float)) else None,x['E'],round(x['F'],2),None if x['dE'] is None else round(x['dE'],3),round(x['I'],3),cp(x['J']),cp(x['L']),cp(x['PR']),round(x['out'],4),round(x['H'],3),x['rain'],x['urc'],x['lrc'],x['lbc'],stat(x)[0],', '.join(nt)])
  for row in ws.iter_rows(min_row=4):
    for c in row: c.font=F_();c.border=Border(bottom=sd)
    row[0].number_format='d mmm yyyy'
    for k in (1,2,4,5,6,7,8,9,10): row[k].number_format='#,##0.000'
    row[3].number_format='0.00'
  for i,wd in enumerate([13,12,13,10,12,11,11,10,12,11,12,8,8,8,8,11,26]): ws.column_dimensions[openpyxl.utils.get_column_letter(i+1)].width=wd
  ws.row_dimensions[3].height=40;ws.freeze_panes='B4';n=len(rows)+3
  ws.append([]);ws.append(['รวม/สุทธิ','','=C%d-C4'%n,'','','=SUM(F5:F%d)'%n,'=SUM(G5:G%d)'%n,'=SUM(H5:H%d)'%n,'=SUM(I5:I%d)'%n,'=SUM(J5:J%d)'%n,'','=SUM(L4:L%d)'%n])
  for c in ws[n+2]: c.font=F_(bold=True)
  for z in fixes: ws.append(['หมายเหตุ: '+z])
  ws.append(['ที่มา : โครงการชลประทานประจวบคีรีขันธ์ สำนักงานชลประทานที่ 14 (รายงานสถานการณ์น้ำประจำวัน และกราฟ Rule Curve ปี 2569)'])
  wb.save(path)
  import csv  # สำเนา CSV (เปิดด้วย Excel ได้) สำหรับหน้าเว็บที่ส่ง .xlsx ไม่ได้
  with open(path[:-5]+'.csv','w',encoding='utf-8-sig',newline='') as fo:
    w=csv.writer(fo);w.writerow([ws['A1'].value]);w.writerow(H)
    for row in ws.iter_rows(min_row=4,max_row=len(rows)+3,values_only=True): w.writerow([v.isoformat() if hasattr(v,'isoformat') else v for v in row])
async def render(jobs):
  from playwright.async_api import async_playwright
  async with async_playwright() as p:
    exe='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') and not os.environ.get('CI') else None
    b=await (p.chromium.launch(executable_path=exe) if exe else p.chromium.launch())
    for html,base in jobs:
      pg=await b.new_page(viewport={'width':794,'height':1123},device_scale_factor=3.125)
      await pg.set_content(html);await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(300)
      bot=await pg.evaluate('document.querySelector(".note").getBoundingClientRect().bottom')
      if bot>1090: print('WARN overflow',base,bot)
      await pg.screenshot(path=base+'.png');await pg.pdf(path=base+'.pdf',width='210mm',height='297mm',print_background=True);await pg.close()
    await b.close()
  from PIL import Image
  for _,base in jobs:
    im=Image.open(base+'.png').convert('RGB');im.save(base+'.jpg',quality=92);os.remove(base+'.png')
    t=im.copy();t.thumbnail((640,905));t.save(base+'_t.jpg',quality=84)
def build(end=None):
  os.makedirs(OUT,exist_ok=True)
  have=sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(HIST,'*.json')))
  if end: have=[h for h in have if h<=end]
  e=dt.date.fromisoformat(have[-1]);s0=(e-dt.timedelta(days=30)).isoformat();isos=[h for h in have if h>=s0]
  F=json.load(open(os.path.join(HERE,'assets','sarabun.json')))
  fonts=''.join("@font-face{font-family:'Sarabun';font-weight:%s;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s;}"%(o['w'],o['b64'],o['r']) for o in F)
  logo=base64.b64encode(open(os.path.join(HERE,'assets','rid_logo_w.png'),'rb').read()).decode()
  jobs=[];metas=[]
  for res in RES:
    rows,est,same,fixes=collect(res,isos)
    html,meta=make_html(res,rows,est,same,fixes,fonts,logo);meta['fixes']=fixes;meta['same']=same
    base=os.path.join(OUT,res[0]);jobs.append((html,base));metas.append(meta)
    write_xlsx(res,rows,est,same,fixes,base+'.xlsx')
  asyncio.run(render(jobs))
  idx=dict(end=isos[-1],start=isos[0],label='%s – %s'%(th(isos[0]),th(isos[-1],True)),days=len(isos),items=metas)
  json.dump(idx,open(os.path.join(OUT,'index.json'),'w'),ensure_ascii=False,indent=1)
  print('monthly',idx['label'],len(metas))
  try:  # อินโฟกราฟิก 16:9 การเปลี่ยนแปลง 1 เดือน (หัวข้อ Present)
    import change169;change169.build(end)
  except Exception as e: print('change169 skip',e)
  return idx
if __name__=='__main__': build(sys.argv[1] if len(sys.argv)>1 else None)
