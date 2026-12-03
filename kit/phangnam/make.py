#!/usr/bin/env python3
"""ผังน้ำ (Schematic Drainage Diagram) A4 300dpi — ใช้: cd kit/phangnam
  python3 make.py amp                 -> 7 อำเภอ (อ.เมืองใช้ spec4.json ที่ปรับมือ + schem4.js)
  python3 make.py tam <ตำบล> <รหัสอำเภอ> -> เช่น tam เกาะหลัก 7701
ผลลัพธ์: out/ผังน้ำ_อ.<ชื่อ>.jpg/.pdf หรือ out/ผังน้ำ_ต.<ชื่อ>.jpg/.pdf
"""
import sys,os,json,asyncio,base64,subprocess
from PIL import Image
from playwright.async_api import async_playwright
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H);os.makedirs('out',exist_ok=True);os.makedirs('all',exist_ok=True)
W,Hh=3508,2480
async def render(js,fn,spec,png):
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page();pg.on('pageerror',lambda e:print('ERR',e))
    await pg.set_content('<html><body style="margin:0"></body></html>');await pg.add_script_tag(path=js)
    await pg.evaluate('async ([d,s,w,h])=>{await %s(JSON.parse(d),w,h,JSON.parse(s))}'%fn,[open('data.json').read(),open(spec).read(),W,Hh])
    u=await pg.evaluate('()=>document.querySelector("canvas").toDataURL("image/png")');open(png,'wb').write(base64.b64decode(u.split(',')[1]));await b.close()
def save(png,name):
  im=Image.open(png).convert('RGB');im.save('out/%s.jpg'%name,quality=85,dpi=(300,300));im.save('out/%s.pdf'%name,resolution=300);print('out/%s'%name)
if sys.argv[1]=='amp':
  subprocess.run([sys.executable,'gen_spec.py','spec'],check=True)
  asyncio.run(render('schem4.js','schem4','spec4.json','all/เมืองประจวบคีรีขันธ์.png'));save('all/เมืองประจวบคีรีขันธ์.png','ผังน้ำ_อ.เมืองประจวบคีรีขันธ์')
  for an in ['หัวหิน','ปราณบุรี','สามร้อยยอด','กุยบุรี','ทับสะแก','บางสะพาน','บางสะพานน้อย']:
    asyncio.run(render('schemA.js','schemA','all/spec_%s.json'%an,'all/%s.png'%an));save('all/%s.png'%an,'ผังน้ำ_อ.'+an)
elif sys.argv[1]=='tam':
  tn,code=sys.argv[2],sys.argv[3]
  subprocess.run([sys.executable,'gen_spec.py','tam',tn,code],check=True)
  asyncio.run(render('schemA.js','schemA','all/tam_%s.json'%tn,'all/tam_%s.png'%tn));save('all/tam_%s.png'%tn,'ผังน้ำ_ต.'+tn)
