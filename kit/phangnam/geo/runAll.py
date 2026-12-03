import asyncio,base64,sys,json,glob,os
from playwright.async_api import async_playwright
W,H=3508,2480
D=open('/home/claude/wm/data.json').read()
async def main(keys):
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for k in keys:
      pg=await b.new_page();pg.on('pageerror',lambda e:print('ERR',k,e))
      await pg.set_content('<html><body style="margin:0"></body></html>');await pg.add_script_tag(path='/home/claude/wm/geo/tmap.js')
      S=open('/home/claude/wm/geo/specs/%s.json'%k).read()
      await pg.evaluate('async ([d,s,w,h])=>{await tmap(JSON.parse(d),w,h,JSON.parse(s))}',[D,S,W,H])
      u=await pg.evaluate('()=>document.querySelector("canvas").toDataURL("image/png")');open('/home/claude/wm/geo/png/%s.png'%k,'wb').write(base64.b64decode(u.split(',')[1]));await pg.close(); print('ok',k,flush=True)
    await b.close()
os.makedirs('/home/claude/wm/geo/png',exist_ok=True)
keys=sys.argv[1:] or [os.path.basename(f)[:-5] for f in sorted(glob.glob('/home/claude/wm/geo/specs/*.json'))]
asyncio.run(main(keys))
