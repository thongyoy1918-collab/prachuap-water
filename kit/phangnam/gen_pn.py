#!/usr/bin/env python3
"""สร้างส่วน 'ผังน้ำ' (โฟลเดอร์รายอำเภอ + ผังน้ำรายตำบล) ใส่ index.html / kit/site_template.html และหน้าคลังผังน้ำแยก (lib)
ใช้: python3 kit/phangnam/gen_pn.py [LIB_URL]   (รันจาก root repo)"""
import json,sys,os,re,html
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
META=json.load(open(os.path.join(R,'kit/phangnam/tb_meta.json'),encoding='utf-8'))
LIB=sys.argv[1] if len(sys.argv)>1 else ''
V='20261203f'
AMP=[('mueang','เมืองประจวบคีรีขันธ์','7701'),('huahin','หัวหิน','7707'),('pranburi','ปราณบุรี','7706'),('samroiyot','สามร้อยยอด','7708'),('kuiburi','กุยบุรี','7702'),('thapsakae','ทับสะแก','7703'),('bangsaphan','บางสะพาน','7704'),('bangsaphannoi','บางสะพานน้อย','7705')]
def card(path,title,fname,ey,desc,cls=''):
  return ('<button type="button" class="fm-c pn-c %s" data-k="%s" data-t="%s" data-f="%s"><img src="prm/pn/%s.jpg?v=%s" data-th="1" alt="%s" loading="lazy"><div class="fm-b"><div class="ey">%s</div><h3>%s</h3><p>%s</p><div class="ac"><span>ดูเต็มจอ</span><a href="prm/pn/%s.jpg?v=%s" download="%s.jpg" onclick="event.stopPropagation()">บันทึกรูปภาพ</a><a href="prm/pn/%s.pdf?v=%s" download="%s.pdf" onclick="event.stopPropagation()">บันทึก PDF</a></div></div></button>'
          %(cls,path,html.escape(title),fname,(os.path.dirname(path)+'/' if '/' in path else '')+'t_'+os.path.basename(path),V,html.escape(title),ey,title,desc,path,V,fname,path,V,fname))
def block(lib=False):
  css=('<style>#maps .pn-c .fm-b .ey{color:#93C5FD}#maps .pn-c .fm-b .ey::before{background:#1674A8}#maps .pn-c .fm-b .ac span{background:#1674A8}#maps .pn-c .fm-b .ac{flex-wrap:wrap}#maps .pn-c:hover{box-shadow:inset 0 0 0 1px rgba(75,169,221,.6),0 18px 40px -18px rgba(22,116,168,.6)}'
       '#pnVw{position:fixed;inset:0;z-index:300;background:rgba(5,6,8,.94);display:none;flex-direction:column}#pnVw.on{display:flex}#pnVw .bar{display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:12px 16px;color:#fff;font:600 15px Kanit,sans-serif}#pnVw .bar .sp{flex:1}#pnVw .bar button,#pnVw .bar a{all:unset;cursor:pointer;padding:8px 14px;border-radius:999px;background:rgba(255,255,255,.1);font:600 13px "IBM Plex Sans Thai",sans-serif;color:#fff}#pnVw .bar a.pr{background:#1674A8}#pnVw .sc{flex:1;overflow:auto;display:flex;align-items:flex-start;justify-content:center;touch-action:pan-x pan-y pinch-zoom}#pnVw .sc img{max-width:100%;height:auto;cursor:zoom-in;background:#fff}#pnVw .sc.z img{max-width:none;width:220%;cursor:zoom-out}'
       '.pn-fd{display:flex;flex-direction:column;text-align:left;border:0;border-radius:18px;overflow:hidden;cursor:pointer;background:#0F2A44;color:#fff;padding:0;font:inherit;box-shadow:inset 0 0 0 1px rgba(255,255,255,.08);transition:transform .2s}.pn-fd:hover{transform:translateY(-3px)}.pn-fd img{width:100%;aspect-ratio:1.414;object-fit:cover;object-position:left top;display:block;background:#fff}.pn-fd .fb{padding:12px 16px 14px;display:flex;gap:12px;align-items:center}.pn-fd .ic{flex:0 0 auto;width:42px;height:34px;border-radius:6px;background:#C9901F;position:relative}.pn-fd .ic::before{content:"";position:absolute;left:0;top:-6px;width:18px;height:8px;border-radius:4px 4px 0 0;background:#C9901F}.pn-fd b{display:block;font:600 18px Kanit,sans-serif}.pn-fd small{color:rgba(255,255,255,.65);font-size:13px}'
       '.pn-back{all:unset;cursor:pointer;display:inline-flex;align-items:center;gap:6px;padding:8px 16px;border-radius:999px;background:rgba(22,116,168,.15);color:#4BA9DD;font:600 14px "IBM Plex Sans Thai",sans-serif;margin:0 0 12px}.pn-note{padding:16px 18px;border-radius:14px;background:rgba(22,116,168,.12);color:inherit;font-size:14px;line-height:1.6}.pn-note a{color:#4BA9DD;font-weight:600}</style>')
  head=('<div class="sec-h" style="margin:4px 0 10px"><div><h2 style="font-size:20px">ผังน้ำ</h2><p>แยกโฟลเดอร์รายอำเภอ · ผังน้ำระดับอำเภอ และแผนที่ทางน้ำและหมู่บ้านรายตำบล · A4 แนวนอน 300 dpi · บันทึกเป็นรูปภาพ (JPG) หรือ PDF ได้</p></div>'
        '<a class="btn-sec" href="prm/pn/all.pdf?v=%s" download="ผังน้ำ_8อำเภอ_จ.ประจวบคีรีขันธ์.pdf" style="background:#1674A8;color:#fff;border-color:#1674A8;text-decoration:none">บันทึก PDF ผังน้ำทุกอำเภอ (8 แผ่น)</a></div>'%V)
  fol='<div class="fm-grid pn-root">'
  for k,n,code in AMP:
    tb=[m for m in META if m['an']==n]
    fol+='<button type="button" class="pn-fd" data-amp="%s"><img src="prm/pn/t_%s.jpg?v=%s" alt="" loading="lazy"><div class="fb"><span class="ic"></span><div><b>อ.%s</b><small>ผังน้ำอำเภอ 1 แผ่น · แผนที่รายตำบล %d ตำบล</small></div></div></button>'%(k,k,V,n,len(tb))
  fol+='</div>'
  subs=''
  for k,n,code in AMP:
    tb=[m for m in META if m['an']==n]
    sub='<div class="pn-sub" data-amp="%s" hidden><button type="button" class="pn-back">← ทุกอำเภอ</button><div class="sec-h" style="margin:0 0 10px"><div><h2 style="font-size:19px">อ.%s</h2><p>ผังน้ำระดับอำเภอ และแผนที่ทางน้ำและหมู่บ้าน %d ตำบล</p></div></div><div class="fm-grid">'%(k,n,len(tb))
    sub+=card(k,'ผังน้ำอำเภอ'+n,'ผังน้ำ_อ.'+n,'อ.%s · ผังระดับอำเภอ · A4'%n,'ผังโครงข่ายทางน้ำและอ่างเก็บน้ำทั้งอำเภอ')
    for m in tb:
      d='ลำน้ำตามแนวจริง %d สาย · หมู่บ้าน %d · อ่างฯ %d แห่ง · %.1f ตร.กม.'%(m['ns'],m['nv'],m['nr'],m['area'])
      sub+=card('tb/'+m['k'],'แผนที่ทางน้ำและหมู่บ้าน ตำบล'+m['tn'],'แผนที่ทางน้ำและหมู่บ้าน_ต.'+m['tn'],'ต.%s อ.%s · ระดับตำบล · A4'%(m['tn'],n),d,'pn-tb')
    sub+='</div>'
    if not lib and LIB: sub+='<div class="pn-note pn-lk" hidden>แผนที่ระดับตำบลของ อ.%s เปิดดูและบันทึกได้ที่ <a href="%s" target="_blank" rel="noopener">คลังผังน้ำ จ.ประจวบคีรีขันธ์</a></div>'%(n,LIB)
    sub+='</div>'
    subs+=sub
  view='<div id="pnVw" role="dialog" aria-modal="true" aria-label="ผังน้ำ"><div class="bar"><span id="pnT"></span><span class="sp"></span><a id="pnJ" class="pr" download>บันทึกรูปภาพ</a><a id="pnP" class="pr" download>บันทึก PDF</a><button type="button" id="pnX">ปิด ✕</button></div><div class="sc" id="pnSc"><img id="pnI" alt=""></div></div>'
  js=('<script>(()=>{const R=document.querySelector(".prm-lv[data-sec=pn]")||document;const LIBOK=%s||/github\\.io$|^localhost$|^127\\./.test(location.hostname);'
      'if(!LIBOK){R.querySelectorAll(".pn-tb").forEach(e=>e.remove());R.querySelectorAll(".pn-lk").forEach(e=>e.hidden=false)}'
      'const root=R.querySelector(".pn-root"),subs=R.querySelectorAll(".pn-sub");R.querySelectorAll(".pn-fd").forEach(b=>b.onclick=e=>{e.stopPropagation();root.hidden=true;subs.forEach(s=>s.hidden=s.dataset.amp!==b.dataset.amp);(R.scrollIntoView?R:document.body).scrollIntoView({behavior:"smooth",block:"start"})});'
      'R.querySelectorAll(".pn-back").forEach(b=>b.onclick=e=>{e.stopPropagation();subs.forEach(s=>s.hidden=true);root.hidden=false});'
      'const v=document.getElementById("pnVw"),sc=document.getElementById("pnSc"),im=document.getElementById("pnI"),V="?v=%s";'
      'R.querySelectorAll(".pn-c").forEach(b=>b.onclick=e=>{e.stopPropagation();const k=b.dataset.k;im.src="prm/pn/"+k+".jpg"+V;document.getElementById("pnT").textContent=b.dataset.t;const j=document.getElementById("pnJ"),p=document.getElementById("pnP");j.href="prm/pn/"+k+".jpg"+V;j.download=b.dataset.f+".jpg";p.href="prm/pn/"+k+".pdf"+V;p.download=b.dataset.f+".pdf";sc.classList.remove("z");v.classList.add("on");document.body.style.overflow="hidden"});'
      'const dlh=async(e,a)=>{e.preventDefault();e.stopPropagation();try{const d=window.claude&&window.claude.use?await window.claude.use("downloads"):null;const bl=await (await fetch(a.getAttribute("href"))).blob();if(d&&d.save){await d.save({filename:a.download,data:bl});return}const u=URL.createObjectURL(bl),t=document.createElement("a");t.href=u;t.download=a.download;document.body.appendChild(t);t.click();t.remove();setTimeout(()=>URL.revokeObjectURL(u),4000)}catch(err){location.href=a.getAttribute("href")}};'
      'document.querySelectorAll("a[download]").forEach(a=>{if(a.closest(".prm-lv[data-sec=pn]")||a.closest("#pnVw")||%s)a.onclick=e=>dlh(e,a)});'
      'const x=()=>{v.classList.remove("on");document.body.style.overflow=""};document.getElementById("pnX").onclick=x;addEventListener("keydown",e=>{if(e.key==="Escape"&&v.classList.contains("on"))x()});im.onclick=()=>sc.classList.toggle("z")})();</script>')%('true' if lib else 'false',V,'true' if lib else 'false')
  return '<!--pnlv-->'+css+head+fol+subs+view+js
if __name__=='__main__':
  for f in ['index.html','kit/site_template.html']:
    p=os.path.join(R,f); s=open(p,encoding='utf-8').read()
    a=s.index('<!--pnlv-->'); b=s.index('<!--/pnlv-->')
    s=s[:a]+block(False)+s[b:]; open(p,'w',encoding='utf-8').write(s); print('ok',f)
  # library page
  idx=open(os.path.join(R,'index.html'),encoding='utf-8').read()
  css=[]
  i=0
  for m in re.finditer(r'(#maps \.fm-[^{]*|#maps \.sec-h[^{]*|\.sec-h[^{]*|\.fm-grid[^{]*|\.btn-sec[^{]*)\{[^}]*\}',idx[:400000]):
    css.append(m.group(0))
  lib=('<title>คลังผังน้ำ จ.ประจวบคีรีขันธ์</title><meta name="claude:viewport-fit-sides" content="cover">'
       '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Kanit:wght@500;600&family=IBM+Plex+Sans+Thai:wght@400;600&display=swap">'
       '<style>:root{color-scheme:dark}body{background:#0B1622;color:#E4ECF3;font-family:"IBM Plex Sans Thai",sans-serif;padding:24px max(16px,env(safe-area-inset-right,0px)) 40px max(16px,env(safe-area-inset-left,0px))}h1{font:600 26px Kanit,sans-serif;margin:0 0 4px}.sub{color:#8A9DB0;margin:0 0 18px}#maps{max-width:1280px;margin:0 auto}#maps .fm-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:16px}'
       '#maps .fm-c{display:flex;flex-direction:column;text-align:left;border:0;border-radius:18px;overflow:hidden;cursor:pointer;background:#122232;color:#fff;padding:0;font:inherit}#maps .fm-c img{display:block;width:100%;aspect-ratio:1.414;object-fit:cover;background:#fff}#maps .fm-b{padding:14px 18px 16px}#maps .fm-b .ey{display:flex;gap:8px;align-items:center;font:600 12px "IBM Plex Sans Thai",sans-serif}#maps .fm-b .ey::before{content:"";width:8px;height:8px;border-radius:50%}#maps .fm-b h3{margin:6px 0 4px;font:600 18px/1.3 Kanit,sans-serif}#maps .fm-b p{margin:0;font-size:13px;line-height:1.5;color:rgba(255,255,255,.6)}#maps .fm-b .ac{display:flex;gap:10px;margin-top:12px}#maps .fm-b .ac a,#maps .fm-b .ac span{display:inline-flex;align-items:center;padding:7px 14px;border-radius:999px;font:600 12.5px "IBM Plex Sans Thai",sans-serif;text-decoration:none;color:#fff}#maps .fm-b .ac a{background:rgba(255,255,255,.09)}'
       '.sec-h{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end;justify-content:space-between}.sec-h h2{font:600 20px Kanit,sans-serif;margin:0}.sec-h p{margin:4px 0 0;color:#8A9DB0;font-size:13.5px}.btn-sec{padding:9px 16px;border-radius:999px;font:600 13px "IBM Plex Sans Thai",sans-serif}</style>'
       '<h1>คลังผังน้ำ จังหวัดประจวบคีรีขันธ์</h1><p class="sub">โครงการชลประทานประจวบคีรีขันธ์ · ผังน้ำระดับอำเภอ 8 แผ่น และแผนที่ทางน้ำและหมู่บ้านรายตำบล 48 แผ่น</p>'
       '<div id="maps"><div class="prm-lv" data-sec="pn">'+block(True)+'</div></div>')
  open(os.path.join(R,'kit/phangnam/lib_index.html'),'w',encoding='utf-8').write(lib); print('lib ok')
