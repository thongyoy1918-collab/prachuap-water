# -*- coding: utf-8 -*-
"""เติมภาพจากเว็บ (5, 6, 7, 8, 11–13) ที่ขาดในชุดรายงานของวันที่ระบุ แล้วสร้างหน้าเว็บ/zip ใหม่ (ไม่ส่ง LINE)
ใช้: python daily/fix_web.py 2026-11-30"""
import sys, os, json, datetime
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline as P
iso = sys.argv[1]; d = datetime.date.fromisoformat(iso)
out = os.path.join(P.ROOT, 'line', 'daily', iso)
st = json.load(open(os.path.join(out, 'status.json'), encoding='utf-8'))
tmp = os.path.join(P.ROOT, '.tmp_fix'); os.makedirs(tmp, exist_ok=True)
err = P.web_images(d, tmp)
got = []
for f in os.listdir(tmp):
    if f in st.get('errors', {}) or not os.path.exists(os.path.join(out, f)):
        os.replace(os.path.join(tmp, f), os.path.join(out, f)); got.append(f)
        pv = Image.open(os.path.join(out, f)).convert('RGB'); pv.thumbnail((1024, 1024)); pv.save(os.path.join(out, f.split('.')[0] + '_pv.jpg'), quality=85)
        st.get('errors', {}).pop(f, None)
order = ['1.jpg', '2.jpg', '3.jpg', '4.jpg', '5.png', '6.png', '7.jpg', '8.jpg', '9.jpg', '11.jpg', '12.jpg', '13.jpg', '14.jpg', '15.jpg']
P.write_page(out, iso, d, open(os.path.join(out, 'line_text.txt'), encoding='utf-8').read(), order)
st['images'] = sum(os.path.exists(os.path.join(out, f)) for f in order)
json.dump(st, open(os.path.join(out, 'status.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('เติมแล้ว', got, '| ยังขาด', st.get('errors'))
