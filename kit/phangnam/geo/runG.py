import asyncio,base64,sys,json
from playwright.async_api import async_playwright
W,H=3508,2480
async def main(tn,en):
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page();pg.on('pageerror',lambda e:print('ERR',e))
    await pg.set_content('<html><body style="margin:0"></body></html>');await pg.add_script_tag(path='/home/claude/wm/geo/tmap.js')
    S=json.load(open('/home/claude/wm/geo/tg_%s.json'%tn));S['en']=en
    await pg.evaluate('async ([d,s,w,h])=>{await tmap(JSON.parse(d),w,h,JSON.parse(s))}',[open('/home/claude/wm/data.json').read(),json.dumps(S,ensure_ascii=False),W,H])
    u=await pg.evaluate('()=>document.querySelector("canvas").toDataURL("image/png")');open('/home/claude/wm/geo/tg_%s.png'%tn,'wb').write(base64.b64decode(u.split(',')[1]));await b.close()
asyncio.run(main(sys.argv[1],sys.argv[2]))
