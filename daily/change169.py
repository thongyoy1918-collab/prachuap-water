# -*- coding: utf-8 -*-
"""อินโฟกราฟิก 16:9 การเปลี่ยนแปลงปริมาณน้ำในอ่างเก็บน้ำ ย้อนหลัง 1 เดือน (9 อ่าง)
ข้อมูลจาก daily/hist (ผ่าน monthly.collect: แก้ค่ากระโดด/หน่วยน้ำไหลลงแล้ว) + เกณฑ์ URC/LRC จาก kit/rc
ผลลัพธ์ prm/pres/change1m.jpg (3840x2160) และ change1m_t.jpg   ใช้: python daily/change169.py [YYYY-MM-DD]"""
import os,sys,json,glob,base64,asyncio,datetime as dt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import monthly as M
HERE=M.HERE;ROOT=M.ROOT;OUT=os.path.join(ROOT,'prm','month')  # อยู่โฟลเดอร์เดียวกับรายงานรายเดือน เพื่อให้รอบอัปเดตประจำวันเก็บไฟล์ไปด้วย
SHORT={'pranburi':'เขื่อนปราณบุรี','saingam':'ห้วยไทรงาม','mongkhon':'ห้วยมงคล','yangchum':'ยางชุม','wangten':'ห้วยวังเต็น','khlongbueng':'คลองบึง','anghin':'ห้วยอ่างหิน','chonglom':'คลองช่องลม','chakra':'คลองจะกระ'}
lvC=lambda p:'#C99A06' if p<=30 else '#1F8F4E' if p<=50 else '#1E8FD8' if p<=80 else '#E03A3A'
def sgn(v,d=3): return ('+' if v>0.0005 else '−' if v<-0.0005 else '±')+('{:,.%df}'%d).format(abs(v))
def build(end=None):
  have=sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(M.HIST,'*.json')))
  if end: have=[h for h in have if h<=end]
  e=dt.date.fromisoformat(have[-1]);s0=(e-dt.timedelta(days=30)).isoformat();isos=[h for h in have if h>=s0]
  D=[]
  for res in M.RES:
    rows,est,same,fixes=M.collect(res,isos);a,b=rows[0],rows[-1];cap=res[3]
    D.append(dict(k=res[0],n=SHORT[res[0]],amp=res[2],cap=cap,rows=rows,a=a,b=b,dE=b['E']-a['E'],dP=b['F']-a['F'],
      sumI=sum(x['I'] for x in rows[1:]),sumO=sum(x['out'] for x in rows[1:]),rain=sum(x['rain'] for x in rows[1:]),st=M.stat(b)))
  cap=sum(d['cap'] for d in D);A=sum(d['a']['E'] for d in D);B=sum(d['b']['E'] for d in D)
  F=json.load(open(os.path.join(HERE,'assets','sarabun.json')))
  fonts=''.join("@font-face{font-family:'Sarabun';font-weight:%s;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s;}"%(o['w'],o['b64'],o['r']) for o in F)
  logo=base64.b64encode(open(os.path.join(HERE,'assets','rid_logo_w.png'),'rb').read()).decode()
  rng='%s – %s'%(M.th(isos[0]),M.th(isos[-1],True));N=len(isos)
  # ---- diverging bar: change in % of capacity
  lo_=min(0,min(d['dP'] for d in D));hi_=max(0,max(d['dP'] for d in D));sp=(hi_-lo_) or 1
  bw,bh=552,52;bx0,bx1=138,410;cx0=bx0+(-lo_)/sp*(bx1-bx0);half=1
  bars=''
  for i,d in enumerate(sorted(D,key=lambda d:d['dP'])):
    y=i*bh+16;w=abs(d['dP'])/sp*(bx1-bx0);col='#E0751C' if d['dP']<-0.005 else '#1E8FD8' if d['dP']>0.005 else '#9AA6B2'
    x=cx0 if d['dP']>=0 else cx0-w
    bars+=f'<text x="0" y="{y+19}" class="bn">{d["n"]}</text>'
    bars+=f'<rect x="{x:.1f}" y="{y+2}" width="{max(w,2):.1f}" height="24" rx="5" fill="{col}"/>'
    bars+=f'<text x="{bx1+66}" y="{y+20}" class="bv" text-anchor="end" fill="{col}">{sgn(d["dP"],2)}%</text>'
    bars+=f'<text x="{bw}" y="{y+20}" class="ba" text-anchor="end">{sgn(d["dE"])}</text>'
  bars=f'<svg width="{bw}" height="{len(D)*bh+20}"><line x1="{cx0}" y1="8" x2="{cx0}" y2="{len(D)*bh+14}" stroke="#9FB1C4" stroke-width="1.5"/>{bars}</svg>'
  # ---- cards
  cards=''
  for d in D:
    R=d['rows'];n=len(R);cw,ch=372,118;pl,pr,pt,pb=4,4,10,6
    vals=[x['F'] for x in R]+[x['urc']/d['cap']*100 for x in R if x['urc'] is not None]
    lo=min(vals);hi=max(vals);pad=max(1.5,(hi-lo)*.15);lo-=pad;hi+=pad
    X=lambda j:pl+j*(cw-pl-pr)/max(n-1,1);Y=lambda v:pt+(hi-v)/(hi-lo)*(ch-pt-pb)
    col=lvC(d['b']['F']);pts=' '.join(f'{X(j):.1f},{Y(x["F"]):.1f}' for j,x in enumerate(R))
    urc=' '.join(f'{X(j):.1f},{Y(x["urc"]/d["cap"]*100):.1f}' for j,x in enumerate(R) if x['urc'] is not None)
    area=f'M{X(0):.1f},{ch} L'+pts.replace(' ',' L')+f' L{X(n-1):.1f},{ch} Z'
    up=d['dE']>0.0005;dn=d['dE']<-0.0005;cc='#1E8FD8' if up else '#E0751C' if dn else '#7A8898';ar='▲' if up else '▼' if dn else '■'
    svg=f'''<svg width="{cw}" height="{ch}"><defs><linearGradient id="g{d["k"]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity=".28"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs>
<path d="{area}" fill="url(#g{d["k"]})"/>{f'<polyline points="{urc}" fill="none" stroke="#C8901A" stroke-width="1.6" stroke-dasharray="5 4"/>' if urc else ''}
<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round"/>
<circle cx="{X(0):.1f}" cy="{Y(R[0]["F"]):.1f}" r="4" fill="#fff" stroke="{col}" stroke-width="2"/><circle cx="{X(n-1):.1f}" cy="{Y(R[-1]["F"]):.1f}" r="5.5" fill="{col}" stroke="#fff" stroke-width="2"/></svg>'''
    cards+=f'''<div class="cd"><div class="ch"><div><b>{d["n"]}</b><span>อ.{d["amp"]} · ความจุ {d["cap"]:g}</span></div><div class="pc" style="color:{col}">{d["b"]["F"]:.1f}<small>%</small></div></div>
<div class="sp">{svg}<div class="ax"><span>{M.th(isos[0])}</span><span>{M.th(isos[-1])}</span></div></div>
<div class="cf"><div class="ab"><span>{d["a"]["E"]:,.3f}</span><i>→</i><b>{d["b"]["E"]:,.3f}</b></div><div class="chg" style="background:{cc}1A;color:{cc}">{ar} {sgn(d["dE"])}<small>{sgn(d["dP"],1)}%</small></div></div>
<div class="st"><span>เฉลี่ย {sgn(d["dE"]/max(n-1,1))} /วัน</span><span>ต่ำสุด {min(x["E"] for x in R):,.3f} · สูงสุด {max(x["E"] for x in R):,.3f}</span><span style="color:{d["st"][1]}">● {d["st"][0]}</span></div></div>'''
  dT=B-A;nd=sum(1 for d in D if d['dE']<-0.0005);nu=sum(1 for d in D if d['dE']>0.0005)
  big=max(D,key=lambda d:-d['dP']);
  html=f'''<!doctype html><html><head><meta charset=utf-8><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1920px;height:1080px;font-family:Sarabun;color:#0F2A44;background:#EEF2F7;overflow:hidden;position:relative}}
.hd{{height:118px;background:#0F2C4F;display:flex;align-items:center;padding:0 48px;gap:22px;color:#fff}}.hd img{{height:78px}}
.hd .o b{{font-size:30px;display:block;line-height:1.1}}.hd .o span{{font-size:13px;color:#C9D8EA;letter-spacing:.5px}}.hd .vr{{width:1.6px;height:66px;background:rgba(255,255,255,.35)}}
.hd .t{{flex:1}}.hd h1{{font-size:38px;font-weight:800;line-height:1.15}}.hd h1 em{{font-style:normal;color:#F5C518}}.hd p{{font-size:18px;color:#C9D8EA}}
.pill{{border:2.5px solid #22B3A4;border-radius:30px;padding:10px 26px;font-size:21px;font-weight:700;background:#123A63}}
.L{{position:absolute;left:24px;top:138px;width:600px;bottom:48px;display:flex;flex-direction:column;gap:16px}}
.box{{background:#fff;border-radius:18px;box-shadow:0 3px 16px rgba(16,40,70,.1);padding:20px 24px}}
.h2{{font-size:22px;font-weight:700;color:#0F2C4F;display:flex;align-items:center;gap:10px;margin-bottom:10px}}.h2:before{{content:"";width:5px;height:24px;background:#17A398;border-radius:2px}}.h2 small{{margin-left:auto;font-size:14px;font-weight:400;color:#5B6B7A}}
.kp{{background:linear-gradient(160deg,#163C66,#0C2443);color:#fff}}.kp .r{{display:flex;align-items:flex-end;gap:14px}}.kp .v{{font-size:58px;font-weight:800;line-height:1}}.kp .u{{font-size:18px;color:#C9D8EA;padding-bottom:6px}}
.kp .l{{font-size:18px;font-weight:700;color:#DBE7F5;margin-bottom:6px}}.kp .g{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-top:16px}}.kp .g div{{background:rgba(255,255,255,.08);border-radius:10px;padding:8px 12px}}
.kp .g span{{display:block;font-size:13.5px;color:#A9BDD4}}.kp .g b{{font-size:24px}}
.bn{{font:600 17px Sarabun;fill:#1D2433}}.bv{{font:700 16px Sarabun}}.ba{{font:600 14px Sarabun;fill:#5B6B7A}}
.G{{position:absolute;left:644px;top:138px;right:24px;bottom:48px;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(3,1fr);gap:14px}}
.cd{{background:#fff;border-radius:16px;box-shadow:0 3px 14px rgba(16,40,70,.09);padding:14px 18px 10px;display:flex;flex-direction:column}}
.ch{{display:flex;justify-content:space-between;align-items:flex-start}}.ch b{{font-size:22px;display:block;line-height:1.15}}.ch span{{font-size:13px;color:#5B6B7A}}
.pc{{font-size:34px;font-weight:800;line-height:1}}.pc small{{font-size:17px;margin-left:2px}}
.sp{{margin-top:4px;position:relative}}.ax{{display:flex;justify-content:space-between;font-size:11.5px;color:#8392A3;margin-top:-2px}}
.cf{{display:flex;justify-content:space-between;align-items:center;margin-top:4px}}.ab{{font-size:16px;color:#5B6B7A}}.ab i{{font-style:normal;margin:0 6px}}.ab b{{font-size:21px;color:#0F2A44}}
.chg{{border-radius:20px;padding:4px 12px;font-size:19px;font-weight:800}}.chg small{{font-size:13px;font-weight:700;margin-left:6px;opacity:.85}}
.st{{display:flex;gap:14px;font-size:13px;color:#5B6B7A;margin-top:6px;border-top:1px solid #E3E9F0;padding-top:6px}}.st span:last-child{{margin-left:auto;font-weight:700}}
.lg{{display:flex;gap:16px;font-size:14px;color:#5B6B7A;margin-top:4px}}.lg i{{display:inline-block;width:20px;height:4px;vertical-align:4px;margin-right:6px;border-radius:2px}}
.ft{{position:absolute;left:24px;right:24px;bottom:14px;display:flex;justify-content:space-between;font-size:14.5px;color:#5B6B7A}}
</style></head><body>
<div class=hd><img src="data:image/png;base64,{logo}"><div class=o><b>กรมชลประทาน</b><span>ROYAL IRRIGATION DEPARTMENT</span></div><div class=vr></div>
<div class=t><h1>การเปลี่ยนแปลงปริมาณน้ำในอ่างเก็บน้ำ <em>ย้อนหลัง 1 เดือน</em></h1><p>เขื่อนปราณบุรี และอ่างเก็บน้ำขนาดกลาง 8 แห่ง จ.ประจวบคีรีขันธ์ · {rng} ({N} วัน) · หน่วย ล้าน ลบ.ม.</p></div><div class=pill>ข้อมูล ณ {M.th(isos[-1],True)}</div></div>
<div class=L><div class="box kp"><div class=l>ปริมาณน้ำรวม 9 อ่าง · ความจุ {cap:,.0f} ล้าน ลบ.ม.</div>
<div class=r><div class=v>{B:,.3f}</div><div class=u>ล้าน ลบ.ม. · {B/cap*100:.1f}%</div></div>
<div class=g><div><span>{M.th(isos[0])}</span><b>{A:,.3f}</b></div><div><span>เปลี่ยนแปลง 1 เดือน</span><b style="color:{'#7CC4FF' if dT>0 else '#FFB36B'}">{sgn(dT)}</b></div><div><span>เฉลี่ยต่อวัน</span><b>{sgn(dT/max(N-1,1))}</b></div></div></div>
<div class="box" style="flex:1"><div class=h2>เปลี่ยนแปลงเทียบความจุ<small>% ความจุ · ล้าน ลบ.ม.</small></div>{bars}
<p style="font-size:14.5px;color:#3E5A7A;margin-top:4px">ลดลง {nd} อ่าง · เพิ่มขึ้น {nu} อ่าง · ลดลงมากสุด {big["n"]} {sgn(big["dP"],1)}% ของความจุ</p>
<div class=lg><span><i style="background:#1E8FD8"></i>เส้นปริมาณน้ำ (% ความจุ)</span><span><i style="background:repeating-linear-gradient(90deg,#C8901A 0 6px,transparent 6px 10px)"></i>เกณฑ์ควบคุมบน (URC)</span></div></div></div>
<div class=G>{cards}</div>
<div class=ft><span>โครงการชลประทานประจวบคีรีขันธ์ · สำนักงานชลประทานที่ 14</span><span>ที่มา: รายงานสถานการณ์น้ำประจำวัน (07.00 น.) และกราฟ Rule Curve ปี 2569</span></div>
</body></html>'''
  os.makedirs(OUT,exist_ok=True)
  async def r():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
      b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1920,'height':1080},device_scale_factor=2)
      await pg.set_content(html);await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(300)
      await pg.screenshot(path=os.path.join(OUT,'change1m.png'));await b.close()
  asyncio.run(r())
  from PIL import Image
  im=Image.open(os.path.join(OUT,'change1m.png')).convert('RGB');im.save(os.path.join(OUT,'change1m.jpg'),quality=92);os.remove(os.path.join(OUT,'change1m.png'))
  t=im.copy();t.thumbnail((1280,720));t.save(os.path.join(OUT,'change1m_t.jpg'),quality=85)
  json.dump(dict(start=isos[0],end=isos[-1],label=rng,total=[round(A,3),round(B,3)]),open(os.path.join(OUT,'change1m.json'),'w'),ensure_ascii=False)
  print('change1m',rng,round(A,3),'->',round(B,3))
if __name__=='__main__': build(sys.argv[1] if len(sys.argv)>1 else None)
