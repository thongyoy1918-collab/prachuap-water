# -*- coding: utf-8 -*-
"""รายงานสรุปสถานการณ์น้ำประจำสัปดาห์ (7 วันล่าสุด) จาก daily/hist/<YYYY-MM-DD>.json
ผลลัพธ์: prm/weekly/latest.jpg, latest.pdf, latest.json และสำเนารายสัปดาห์ prm/weekly/<วันสุดท้าย>.jpg/.pdf
ใช้: python daily/weekly.py [YYYY-MM-DD วันสุดท้าย]"""
import json,base64,os,sys,glob,datetime,asyncio
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
HIST=os.path.join(HERE,'hist');OUT=os.path.join(ROOT,'prm','weekly')
NM=['เขื่อนปราณบุรี','อ่างฯ ห้วยไทรงาม','อ่างฯ ห้วยมงคล','อ่างฯ ยางชุม','อ่างฯ ห้วยวังเต็น','อ่างฯ คลองบึง','อ่างฯ ห้วยอ่างหิน','อ่างฯ คลองช่องลม','อ่างฯ คลองจะกระ']
AMP=['ปราณบุรี','หัวหิน','หัวหิน','กุยบุรี','กุยบุรี','เมืองฯ','เมืองฯ','ทับสะแก','ทับสะแก']
CAP=[391,9.75,5.85,41.1,11.4,22.2,2.8,5.5,10.4]
GS={'Gt.7':22,'Gt.20':24,'Ky.3':21,'Gt.9':25,'Gt.10':26}
BANK={'Gt.7':7.50,'Gt.20':6.00,'Ky.3':4.40,'Gt.9':4.00,'Gt.10':3.50}
RIV={'Gt.7':'คลองบางสะพาน','Gt.20':'คลองบางสะพาน','Ky.3':'แม่น้ำกุยบุรี','Gt.9':'คลองทับสะแก','Gt.10':'คลองกรูด'}
FIXES=[]
def load(iso):
  P=json.load(open(os.path.join(HIST,iso+'.json'),encoding='utf-8'));a=P['s1'];r=P['sr']
  E=[float(a.get('E%d'%i) or 0) for i in range(10,19)];I=[float(a.get('I%d'%i) or 0) for i in range(10,19)];T=[float(a.get('T%d'%i) or 0) for i in range(10,19)]
  for i in range(9):  # ค่าผิดปกติ (เช่น ตกจุดทศนิยม) — ไหลลง/ระบายเกินครึ่งหนึ่งของความจุในวันเดียว
    for arr,nm in ((I,'น้ำไหลลง'),(T,'การระบาย')):
      if arr[i]>CAP[i]*0.5:
        v=arr[i];arr[i]=v/1000;FIXES.append('%s%s วันที่ %s ในรายงานประจำวันบันทึกเป็น %g จึงใช้ค่า %.3f ล้าน ลบ.ม.'%(nm,NM[i].replace('อ่างฯ ','อ่างฯ'),th(iso),v,arr[i]))
  g={k:(r.get('B%d'%j),r.get('C%d'%j) or 0) for k,j in GS.items()}
  rain={'สามร้อยยอด':r.get('L17') or 0,'บางสะพาน':r.get('L18') or 0,'บางสะพานน้อย':r.get('L19') or 0,'หัวงานอ่างฯ':max((r.get('L%d'%i) or 0) for i in [7,9,10,11,12,13,14,15,16])}
  return dict(d=iso,E=E,I=I,T=T,g=g,rain=rain)
TM=['','ม.ค.','ก.พ.','มี.ค.','เม.ย.','พ.ค.','มิ.ย.','ก.ค.','ส.ค.','ก.ย.','ต.ค.','พ.ย.','ธ.ค.']
def th(d,y=False):
  Y,M,Dd=map(int,d.split('-'));return '%d %s'%(Dd,TM[M])+(' %d'%(Y+543) if y else '')
def make_html(end=None):
  FIXES.clear()
  have=sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(HIST,'*.json')))
  if end: have=[h for h in have if h<=end]
  last_iso=have[-1];e=datetime.date.fromisoformat(last_iso)
  want=[(e-datetime.timedelta(days=k)).isoformat() for k in range(6,-1,-1)]
  isos=[w for w in want if w in have];miss=[w for w in want if w not in have]
  b_iso=(e-datetime.timedelta(days=7)).isoformat()
  days=[load(x) for x in isos]
  baseD=load(b_iso) if b_iso in have else days[0]
  b_lab=th(baseD['d'])
  W=dict(NM=NM,AMP=AMP,CAP=CAP,base=baseD['E'],BANK=BANK,RIV=RIV)
  F=json.load(open(os.path.join(HERE,'assets','sarabun.json')))
  fonts=''.join("@font-face{font-family:'Sarabun';font-weight:%s;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s;}"%(o['w'],o['b64'],o['r']) for o in F)
  logo=base64.b64encode(open(os.path.join(HERE,'assets','rid_logo_w.png'),'rb').read()).decode()
  N=len(days);base=W['base']
  last=days[-1]
  tot=[sum(x['E']) for x in days];tb=sum(base);capT=sum(CAP)
  sumI=sum(sum(x['I']) for x in days);sumT=sum(sum(x['T']) for x in days)
  def col(p): return '#C9A227' if p<=30 else '#2E8B57' if p<=50 else '#2B8FD6' if p<=80 else '#D64541'
  def lab(p): return 'น้ำน้อย' if p<=30 else 'น้ำพอใช้' if p<=50 else 'น้ำดี' if p<=80 else 'น้ำดีมาก'
  f3=lambda v:'{:,.3f}'.format(v)
  def sg(v): return ('+' if v>0.0005 else '−' if v<-0.0005 else '±')+'{:,.3f}'.format(abs(v))
  # reservoir rows
  rows=''
  for i,n in enumerate(NM):
    e=last['E'][i];p=e/CAP[i]*100;dv=e-base[i];si=sum(x['I'][i] for x in days);st=sum(x['T'][i] for x in days)
    rows+=f'<tr><td class=l>{i+1}. {n}<span class=am> อ.{W["AMP"][i]}</span></td><td>{CAP[i]:,.2f}</td><td>{f3(base[i])}</td><td><b>{f3(e)}</b></td><td><span class=bar><i style="width:{min(p,100):.1f}%;background:{col(p)}"></i></span><b style="color:{col(p)}">{p:.2f}</b></td><td class="{"dn" if dv<-0.0005 else "up" if dv>0.0005 else ""}">{sg(dv)}</td><td>{f3(si)}</td><td>{f3(st)}</td></tr>'
  pT=tot[-1]/capT*100
  rows+=f'<tr class=tot><td class=l>รวม 9 อ่าง</td><td>{capT:,.2f}</td><td>{f3(tb)}</td><td>{f3(tot[-1])}</td><td>{pT:.2f}</td><td>{sg(tot[-1]-tb)}</td><td>{f3(sumI)}</td><td>{f3(sumT)}</td></tr>'
  med=[sum(x['E'][1:]) for x in days]
  # gauges
  grows=''
  for k,bk in W['BANK'].items():
    s=[(x['g'][k][0] or 0,x['g'][k][1]) for x in days];mx=max(range(N),key=lambda j:s[j][0]);pm=s[mx][0]/bk*100
    st='ปกติ' if pm<80 else 'เฝ้าระวัง' if pm<=100 else 'ล้นตลิ่ง';c='#2E7D4F' if pm<80 else '#B7791F' if pm<=100 else '#C23A2B'
    grows+=f'<tr><td class=l><b>{k}</b><span class=am> {W["RIV"][k]}</span></td><td>+{bk:.2f}</td><td>+{s[0][0]:.2f}</td><td>+{s[-1][0]:.2f}</td><td><b>+{s[mx][0]:.2f}</b><span class=am> ({th(days[mx]["d"])})</span></td><td>{s[mx][1]:.2f}</td><td>{bk-s[-1][0]:.2f}</td><td><span class=pill style="background:{c}">{st}</span></td></tr>'
  # rain
  RK=['หัวงานอ่างฯ','สามร้อยยอด','บางสะพาน','บางสะพานน้อย']
  rsum={k:sum(x['rain'][k] for x in days) for k in RK}
  # storage chart svg
  cw,ch=330,112;pl,pr,pt,pb=40,10,14,22
  vals=[tb]+tot;lbls=[b_lab]+[th(x['d']) for x in days]
  import math
  rg=max(vals)-min(vals);stp=[0.5,1,2,5,10,20][min(range(6),key=lambda q:abs((max(rg,1)/[0.5,1,2,5,10,20][q])-4))]
  lo=math.floor((min(vals)-rg*0.15-0.01)/stp)*stp;hi=math.ceil((max(vals)+rg*0.25+0.01)/stp)*stp
  ticks=[lo+stp*q for q in range(int(round((hi-lo)/stp))+1)]
  X=lambda j:pl+j*(cw-pl-pr)/(len(vals)-1);Y=lambda v:pt+(hi-v)/(hi-lo)*(ch-pt-pb)
  svg=f'<svg viewBox="0 0 {cw} {ch}" width="100%">'
  for v in ticks[1:]:
    svg+=f'<line x1={pl} x2={cw-pr} y1={Y(v):.1f} y2={Y(v):.1f} stroke="#E3E8EF" /><text x={pl-5} y={Y(v)+3:.1f} text-anchor=end class=ax>{v:g}</text>'
  pts=' '.join(f'{X(j):.1f},{Y(v):.1f}' for j,v in enumerate(vals))
  svg+=f'<polygon points="{X(0):.1f},{Y(lo):.1f} {pts} {X(len(vals)-1):.1f},{Y(lo):.1f}" fill="rgba(29,78,216,.10)"/><polyline points="{pts}" fill=none stroke="#1D4ED8" stroke-width="2.2"/>'
  for j,v in enumerate(vals):
    svg+=f'<circle cx={X(j):.1f} cy={Y(v):.1f} r=2.8 fill="#fff" stroke="#1D4ED8" stroke-width="1.6"/><text x={X(j):.1f} y={ch-7} text-anchor=middle class=ax>{lbls[j]}</text>'
    if j in (0,len(vals)-1): svg+=f'<text x={X(j)+(6 if j==0 else -6):.1f} y={Y(v)+(-6 if j==0 else 12):.1f} text-anchor={"start" if j==0 else "end"} class=vl>{v:.3f}</text>'
  svg+='</svg>'
  # rain chart
  rw,rh=330,112;rpl=26
  RS=[('หัวงานอ่างฯ','#9DB4CC'),('สามร้อยยอด','#7FB8A4'),('บางสะพาน','#5B9BD5'),('บางสะพานน้อย','#1F4E9A')]
  mx0=max([x['rain'][k] for x in days for k,_ in RS]+[0]);rs=5 if mx0<=20 else 10 if mx0<=40 else 25 if mx0<=100 else 50
  st_=[q for q in [1,2,5,10,15,20,25,30,40,50,75,100,150] if q*4>=mx0*1.12][0];mxr=st_*4
  Yr=lambda v:pt+(mxr-v)/mxr*(rh-pt-pb);bw=(rw-rpl-pr)/N
  rsvg=f'<svg viewBox="0 0 {rw} {rh}" width="100%">'
  for v in range(0,int(mxr)+1,int(mxr/4)):
    rsvg+=f'<line x1={rpl} x2={rw-pr} y1={Yr(v):.1f} y2={Yr(v):.1f} stroke="#E3E8EF" /><text x={rpl-4} y={Yr(v)+3:.1f} text-anchor=end class=ax>{v}</text>'
  for j,x in enumerate(days):
    x0=rpl+j*bw
    for q,(k,c) in enumerate(RS):
      v=x['rain'][k];bx=x0+bw*.1+q*bw*.2
      rsvg+=f'<rect x={bx:.1f} y={Yr(v):.1f} width={bw*.19:.1f} height={Yr(0)-Yr(v):.1f} fill="{c}" rx="1"/>'
      if v>=mxr*.08: rsvg+=f'<text x={bx+bw*.095:.1f} y={Yr(v)-3:.1f} text-anchor=middle class=vl>{v:.0f}</text>'
    rsvg+=f'<text x={x0+bw/2:.1f} y={rh-7} text-anchor=middle class=ax>{th(x["d"])}</text>'
  rsvg+='</svg>'
  pri=last['E'][0];prp=pri/CAP[0]*100;dT=tot[-1]-tb;dP=pri-base[0]
  full=[(NM[i].replace('อ่างฯ ',''),last['E'][i]/CAP[i]*100) for i in range(1,9) if last['E'][i]/CAP[i]>0.8]
  low=[(NM[i].replace('อ่างฯ ',''),last['E'][i]/CAP[i]*100) for i in range(9) if last['E'][i]/CAP[i]<=0.3]
  word=lambda v:'เพิ่มขึ้น' if v>0.0005 else 'ลดลง' if v<-0.0005 else 'ทรงตัว'
  pts_=[f'ปริมาณน้ำรวม 9 อ่าง (ขนาดใหญ่ 1 กลาง 8) ณ {th(last["d"],1)} มี <b>{f3(tot[-1])} ล้าน ลบ.ม. ({pT:.2f}%)</b> {word(dT)} <b>{f3(abs(dT))} ล้าน ลบ.ม.</b> จาก {b_lab} ({tb/capT*100:.2f}%) เฉลี่ยวันละ {abs(dT)/len(days):.3f} ล้าน ลบ.ม.']
  sh=f' คิดเป็น {dP/dT*100:.0f}% ของปริมาณที่{word(dT)}ทั้งหมด' if abs(dT)>0.01 and dP*dT>0 else ''
  pts_.append(f'เขื่อนปราณบุรี{word(dP)} {f3(abs(dP))} ล้าน ลบ.ม.{sh} (ไหลลงรวม {f3(sum(x["I"][0] for x in days))} · ระบายรวม {f3(sum(x["T"][0] for x in days))} ล้าน ลบ.ม.) ปัจจุบัน {f3(pri)} ล้าน ลบ.ม. ({prp:.2f}%)')
  if full: pts_.append('อ่างฯ ขนาดกลางที่น้ำมากกว่า 80%: '+' · '.join(f'{a} {p:.1f}%' for a,p in sorted(full,key=lambda z:-z[1])))
  pts_.append(('อ่างฯ ที่น้ำน้อย (≤30%): '+' · '.join(f'<b>{a} {p:.2f}%</b>' for a,p in low)+' ควรติดตามการใช้น้ำต่อเนื่อง') if low else 'ไม่มีอ่างฯ ที่อยู่ในเกณฑ์น้ำน้อย (≤30%)')
  RN={'หัวงานอ่างฯ':'หัวงานอ่างฯ (สูงสุด)','สามร้อยยอด':'อ.สามร้อยยอด','บางสะพาน':'อ.บางสะพาน','บางสะพานน้อย':'อ.บางสะพานน้อย'}
  wet=sorted([k for k in RK if rsum[k]>0],key=lambda k:-rsum[k]);dry=[RN[k] for k in RK if rsum[k]<=0]
  if wet:
    k0=wet[0];mi=max(range(N),key=lambda j:days[j]['rain'][k0])
    t=f'ฝนสะสม 7 วัน: {RN[k0]} <b>{rsum[k0]:.1f} มม.</b> (สูงสุด {days[mi]["rain"][k0]:.1f} มม. วันที่ {th(days[mi]["d"])})'+''.join(f' · {RN[k]} {rsum[k]:.1f} มม.' for k in wet[1:])
    if dry: t+=' · '+' และ '.join(dry)+' ไม่มีฝน'
  else: t='ไม่มีฝนตกในพื้นที่ตลอดสัปดาห์'
  pts_.append(t)
  gm=[]
  for k,bk in BANK.items():
    ss=[x['g'][k] for x in days if x['g'][k][0] is not None]
    if ss: j=max(range(len(ss)),key=lambda q:ss[q][0]);gm.append((ss[j][0]/bk,k,ss[j][0],bk))
  gm.sort(reverse=True)
  if gm:
    r0,k,lv,bk=gm[0];dd=[x['d'] for x in days if x['g'][k][0]==lv][0]
    stt='ทุกสถานีอยู่ในเกณฑ์ปกติ' if r0<0.8 else 'มีสถานีอยู่ในเกณฑ์เฝ้าระวัง/ล้นตลิ่ง ควรติดตามใกล้ชิด'
    pts_.append(f'น้ำท่า: {k} {RIV[k]} ระดับสูงสุดของสัปดาห์ +{lv:.2f} ม. ({th(dd)}) {"ต่ำกว่าตลิ่ง %.2f ม." % (bk-lv) if lv<bk else "สูงกว่าตลิ่ง %.2f ม." % (lv-bk)} ({r0*100:.0f}% ของตลิ่ง) {stt}')
  lgd=''.join(f'<span><i style="background:{c}"></i>{RN[k]}</span>' for k,c in RS)
  kp=''.join(f'<li>{t}</li>' for t in pts_)
  rr=''.join(f'<div class=rc><span>{k}</span><b>{rsum[k]:.1f}</b><small>มม.</small></div>' for k in RK)
  html=f'''<!doctype html><html><head><meta charset=utf-8><style>{fonts}
  @page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}
  body{{width:794px;height:1123px;font-family:Sarabun;color:#0F2A44;background:#fff;position:relative;overflow:hidden}}
  .hd{{background:linear-gradient(100deg,#0B2545,#13315C 70%,#1B4F8C);color:#fff;padding:16px 30px 14px;display:flex;align-items:center;gap:16px;border-bottom:4px solid #C9A227}}
  .hd img{{width:58px}}.hd .t{{flex:1}}.hd h1{{font-size:23px;font-weight:700;line-height:1.15}}.hd p{{font-size:12px;opacity:.85;margin-top:2px}}
  .hd .dt{{text-align:right;border:1.5px solid #C9A227;border-radius:8px;padding:6px 12px}}.hd .dt b{{display:block;font-size:15px;color:#F2D06B}}.hd .dt span{{font-size:10.5px;opacity:.85}}
  .wrap{{padding:12px 30px 0}}
  .kp{{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}}
  .k{{border:1px solid #DCE3EC;border-radius:8px;padding:8px 11px;border-top:3px solid var(--c)}}.k span{{font-size:10.5px;color:#3E5A7A;font-weight:600}}.k b{{display:block;font-size:21px;font-weight:700;line-height:1.15;color:var(--c)}}.k small{{font-size:9.5px;color:#3E5A7A}}
  h2{{font-size:13.5px;font-weight:700;color:#0B2545;margin:11px 0 5px;display:flex;align-items:center;gap:7px}}h2:before{{content:"";width:4px;height:14px;background:#C9A227;border-radius:2px}}
  h2 small{{font-weight:400;font-size:10px;color:#3E5A7A;margin-left:auto}}
  .sum{{background:#F4F7FB;border:1px solid #DCE3EC;border-radius:8px;padding:7px 14px 7px 26px}}.sum li{{font-size:11.2px;line-height:1.55;margin:1.5px 0}}.sum li::marker{{color:#C9A227}}
  .two{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}.box{{border:1px solid #DCE3EC;border-radius:8px;padding:4px 8px 0}}
  .ax{{font-size:7.5px;fill:#5B7089;font-family:Sarabun}}.vl{{font-size:8.5px;font-weight:700;fill:#0F2A44;font-family:Sarabun}}
  .lg{{font-size:9px;color:#3E5A7A;display:flex;gap:10px;justify-content:flex-end;margin-bottom:-2px}}.lg i{{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:3px;vertical-align:-1px}}
  table{{width:100%;border-collapse:collapse;font-size:10.3px}}th{{background:#0B2545;color:#fff;font-weight:600;padding:4px 5px;font-size:9.6px;line-height:1.2;text-align:right}}th.l{{text-align:left}}
  td{{padding:3.6px 5px;text-align:right;border-bottom:1px solid #E6EBF2;font-variant-numeric:tabular-nums;white-space:nowrap}}td.l{{text-align:left}}td small{{display:block;font-size:8.3px;color:#5B7089;line-height:1}}
  tr:nth-child(even) td{{background:#F8FAFC}}tr.tot td{{background:#13315C!important;color:#fff;font-weight:700}}
  .am{{font-size:8.5px;color:#5B7089}}.bar{{display:inline-block;width:44px;height:6px;background:#E6EBF2;border-radius:3px;margin-right:5px;vertical-align:1px;overflow:hidden}}.bar i{{display:block;height:100%}}
  .dn{{color:#C2410C;font-weight:600}}.up{{color:#15803D;font-weight:600}}
  .pill{{color:#fff;font-size:9px;padding:1px 8px;border-radius:9px;font-weight:600}}
  .rr{{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:4px}}.rc{{background:#F4F7FB;border-radius:6px;padding:3px 7px;font-size:9.5px;color:#3E5A7A}}.rc b{{font-size:14px;color:#1F4E9A;margin:0 3px 0 6px}}
  .note{{font-size:9.3px;color:#3E5A7A;margin-top:6px;line-height:1.45}}
  .ft{{position:absolute;bottom:0;left:0;right:0;padding:7px 30px;border-top:1px solid #DCE3EC;font-size:9.3px;color:#3E5A7A;display:flex;justify-content:space-between}}
  </style></head><body>
  <div class=hd><img src="data:image/png;base64,{logo}"><div class=t><h1>รายงานสรุปสถานการณ์น้ำประจำสัปดาห์</h1><p>โครงการชลประทานประจวบคีรีขันธ์ · สำนักงานชลประทานที่ 14 · อ่างเก็บน้ำขนาดใหญ่ 1 แห่ง ขนาดกลาง 8 แห่ง และสถานีน้ำท่า 5 สถานี</p></div>
  <div class=dt><span>ระหว่างวันที่</span><b>{th(days[0]["d"])} – {th(last["d"],1)}</b><span>รวม {len(days)} วัน · ข้อมูลเวลา 07.00 น.</span></div></div>
  <div class=wrap>
  <div class=kp>
  <div class=k style="--c:#13315C"><span>ปริมาณน้ำรวม 9 อ่าง</span><b>{f3(tot[-1])}</b><small>ล้าน ลบ.ม. · {pT:.2f}% ของความจุ {capT:,.0f}</small></div>
  <div class=k style="--c:#C2410C"><span>เปลี่ยนแปลงในรอบสัปดาห์</span><b>{sg(tot[-1]-tb)}</b><small>ล้าน ลบ.ม. · {'−' if pT<tb/capT*100 else '+'}{abs(tb/capT*100-pT):.2f}% (จาก {tb/capT*100:.2f}%)</small></div>
  <div class=k style="--c:#2B8FD6"><span>น้ำไหลลงอ่างรวม {len(days)} วัน</span><b>{f3(sumI)}</b><small>ล้าน ลบ.ม. · เฉลี่ย {sumI/len(days):.3f} /วัน</small></div>
  <div class=k style="--c:#B7791F"><span>ระบายน้ำรวม {len(days)} วัน</span><b>{f3(sumT)}</b><small>ล้าน ลบ.ม. · เฉลี่ย {sumT/len(days):.3f} /วัน</small></div>
  </div>
  <h2>สรุปสาระสำคัญ</h2><ul class=sum>{kp}</ul>
  <div class=two>
  <div><h2>แนวโน้มปริมาณน้ำรวม 9 อ่าง<small>ล้าน ลบ.ม.</small></h2><div class=box>{svg}</div></div>
  <div><h2>ปริมาณฝนรายวัน<small>มม. (24 ชม. ถึง 07.00 น.)</small></h2><div class=box><div class=lg>{lgd}</div>{rsvg}</div></div>
  </div>
  
  <h2>สภาพน้ำในอ่างเก็บน้ำ<small>หน่วย ล้าน ลบ.ม. · เทียบ {b_lab} กับ {th(last["d"])}</small></h2>
  <table><tr><th class=l>อ่างเก็บน้ำ</th><th>ความจุ</th><th>{b_lab}</th><th>{th(last["d"])}</th><th>% ความจุ</th><th>เปลี่ยนแปลง</th><th>ไหลลงรวม</th><th>ระบายรวม</th></tr>{rows}</table>
  <h2>สถานการณ์น้ำท่า 5 สถานีหลัก<small>ระดับน้ำ ม. · Q ลบ.ม./วินาที</small></h2>
  <table><tr><th class=l>สถานี</th><th>ตลิ่ง</th><th>{th(days[0]["d"])}</th><th>{th(last["d"])}</th><th>สูงสุดในสัปดาห์</th><th>Q ขณะสูงสุด</th><th>ต่ำกว่าตลิ่ง (ม.)</th><th>สถานะ</th></tr>{grows}</table>
  <p class=note>การดำเนินการ: โครงการฯ บริหารจัดการน้ำในอ่างเก็บน้ำให้อยู่ในเกณฑ์เหมาะสมตาม Rule Curve และตามแผนการเพาะปลูกพืชฤดูแล้งปี 2568/69<br>เกณฑ์: ≤30% น้ำน้อย · 31–50% น้ำพอใช้ · 51–80% น้ำดี · &gt;80% น้ำดีมาก · น้ำท่า ปกติ &lt;80% ของตลิ่ง · เฝ้าระวัง 80–100% · ล้นตลิ่ง &gt;100%{''.join('<br>หมายเหตุ: '+z for z in FIXES)}{'<br>หมายเหตุ: ไม่มีข้อมูลวันที่ '+', '.join(th(m) for m in miss) if miss else ''}</p>
  </div>
  <div class=ft><span>ที่มา : โครงการชลประทานประจวบคีรีขันธ์ สำนักงานชลประทานที่ 14 (รายงานสถานการณ์น้ำประจำวัน {th(days[0]["d"])} – {th(last["d"],1)})</span><span>จัดทำ {th((datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)+datetime.timedelta(hours=7)).date().isoformat(),True)}</span></div>
  </body></html>'''
  
  
  return html,dict(start=isos[0],end=isos[-1],base=baseD['d'],missing=miss,total=round(tot[-1],3),pct=round(pT,2),change=round(tot[-1]-tb,3))
async def render(html,jpg,pdf):
  from playwright.async_api import async_playwright
  async with async_playwright() as p:
    exe='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') and not os.environ.get('CI') else None
    b=await (p.chromium.launch(executable_path=exe) if exe else p.chromium.launch())
    pg=await b.new_page(viewport={'width':794,'height':1123},device_scale_factor=3.125)
    await pg.set_content(html);await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(500)
    await pg.screenshot(path=jpg+'.png');await pg.pdf(path=pdf,width='210mm',height='297mm',print_background=True);await b.close()
  from PIL import Image
  im=Image.open(jpg+'.png').convert('RGB');im.save(jpg,quality=92);os.remove(jpg+'.png')
  t=im.copy();t.thumbnail((700,1000));t.save(jpg.replace('.jpg','_t.jpg'),quality=85)
def build(end=None):
  import shutil
  os.makedirs(OUT,exist_ok=True)
  html,meta=make_html(end)
  j=os.path.join(OUT,meta['end']+'.jpg');p=os.path.join(OUT,meta['end']+'.pdf')
  asyncio.run(render(html,j,p))
  for x in ('.jpg','.pdf','_t.jpg'): shutil.copy(os.path.join(OUT,meta['end']+x),os.path.join(OUT,'latest'+x))
  meta['label']='%s – %s'%(th(meta['start']),th(meta['end'],True));meta['fixes']=list(FIXES)
  idx=os.path.join(OUT,'index.json');L=json.load(open(idx)) if os.path.exists(idx) else []
  L=[m for m in L if m['end']!=meta['end']]+[meta];L.sort(key=lambda m:m['end'])
  json.dump(L,open(idx,'w'),ensure_ascii=False,indent=1);json.dump(meta,open(os.path.join(OUT,'latest.json'),'w'),ensure_ascii=False,indent=1)
  print('weekly',meta);return meta
if __name__=='__main__': build(sys.argv[1] if len(sys.argv)>1 else None)
