// แผนที่ทางน้ำและขอบเขตหมู่บ้าน ระดับตำบล — A4 แนวนอน
async function tmap(DATA, W, H, S) {
  for (const f of DATA.fonts) { const ff = new FontFace('Sarabun', 'url(data:font/woff2;base64,' + f.b64 + ')', { weight: f.w, unicodeRange: f.r }); await ff.load(); document.fonts.add(ff); }
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; document.body.appendChild(cv); const c = cv.getContext('2d');
  const TX = '#0F2A44', TX2 = '#16365A', MUTE = '#3E5A7A', HYD = '#1D4ED8', HYD2 = '#3B6FE0', WTR = '#123A66', NAVY = '#0F2A44', NAVY2 = '#16365A', GOLD = '#C9901F', RED = '#E07B39', SIDEINK = '#D8E4EF', SIDEMU = '#8FA6BD', INK = '#132B3F', BND = '#C0392B', VIL = '#8A5A1A';
  const T = (s, x, y, o = {}) => { const sz = o.s || 26; c.save(); c.font = (o.i ? 'italic ' : '') + (o.w || 400) + ' ' + sz + 'px Sarabun'; c.textAlign = o.a || 'left'; c.textBaseline = o.b || 'alphabetic'; c.translate(x, y); if (o.rot) c.rotate(o.rot); if (o.halo) { c.lineJoin = 'round'; c.strokeStyle = o.halo; c.lineWidth = o.hw || 7; c.strokeText(s, 0, 0); } c.fillStyle = o.c || INK; c.fillText(s, 0, 0); c.restore(); };
  const tw = (s, sz, w, i) => { c.save(); c.font = (i ? 'italic ' : '') + (w || 400) + ' ' + sz + 'px Sarabun'; const v = c.measureText(s).width; c.restore(); return v; };
  const line = (x1, y1, x2, y2, col, lw, dash) => { c.save(); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; if (dash) c.setLineDash(dash); c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); c.restore(); };
  c.fillStyle = '#fff'; c.fillRect(0, 0, W, H);
  const M = 56, IN = M + 14, PX = W - 900;
  // ---- map frame & projection
  const fx0 = IN + 1, fy0 = IN + 1, fx1 = PX - 1, fy1 = H - IN - 1, fw = fx1 - fx0, fh = fy1 - fy0;
  const cs = Math.cos(((S.bbox[1] + S.bbox[3]) / 2) * Math.PI / 180);
  const bw = (S.bbox[2] - S.bbox[0]) * cs, bh = S.bbox[3] - S.bbox[1];
  const k = Math.min((fw - 260) / bw, (fh - 220) / bh);
  const cx = (S.bbox[0] + S.bbox[2]) / 2, cy = (S.bbox[1] + S.bbox[3]) / 2;
  const X = lo => fx0 + fw / 2 + (lo - cx) * cs * k, Y = la => fy0 + fh / 2 - (la - cy) * k;
  const lon0 = cx - fw / 2 / (cs * k), lon1 = cx + fw / 2 / (cs * k), lat1 = cy + fh / 2 / k, lat0 = cy - fh / 2 / k;
  const path = (rings) => { const p = new Path2D(); rings.forEach(r => { r.forEach((q, i) => i ? p.lineTo(X(q[0]), Y(q[1])) : p.moveTo(X(q[0]), Y(q[1]))); p.closePath(); }); return p; };
  c.save(); c.beginPath(); c.rect(fx0, fy0, fw, fh); c.clip();
  c.fillStyle = '#F3F3EF'; c.fillRect(fx0, fy0, fw, fh);
  const SEA = path([DATA.sea]); c.fillStyle = '#DCEBF5'; c.fill(SEA);
  // other land from amphoe polygons (to mask sea polygon slivers)
  const TP = path(S.rings);
  // neighbours
  S.nb.forEach(n => { const p = path(n.r); c.fillStyle = '#F7F6F1'; c.fill(p); c.strokeStyle = '#C3CAD2'; c.lineWidth = 2; c.stroke(p); });
  // terrain inside tambon
  c.save(); c.fillStyle = 'rgba(14,42,76,.18)'; c.filter = 'blur(12px)'; c.translate(8, 10); c.fill(TP); c.restore();
  c.fillStyle = '#FCFAF0'; c.fill(TP);
  { const img = new Image(); img.src = DATA.terr; await img.decode(); const x0 = 99.1, x1 = 100.08, y0 = 10.9, y1 = 12.72, cs0 = 0.979, k0 = Math.min(560 / ((x1 - x0) * cs0), 840 / (y1 - y0)), ox0 = (560 - (x1 - x0) * cs0 * k0) / 2, oy0 = (840 - (y1 - y0) * k0) / 2, SS = img.naturalWidth / 560;
    const sx = lo => SS * (ox0 + (lo - x0) * cs0 * k0), sy = la => SS * (oy0 + (y1 - la) * k0);
    c.save(); c.clip(TP); c.imageSmoothingQuality = 'high'; c.globalAlpha = 0.5; c.filter = 'grayscale(0.75) sepia(0.18) brightness(1.18) contrast(1.05) blur(2px)';
    c.drawImage(img, sx(lon0), sy(lat1), sx(lon1) - sx(lon0), sy(lat0) - sy(lat1), fx0, fy0, fw, fh); c.restore(); }
  // grid
  c.save(); c.strokeStyle = 'rgba(60,70,80,.13)'; c.lineWidth = 1.5; const gs = 0.02;
  for (let lo = Math.ceil(lon0 / gs) * gs; lo < lon1; lo += gs) { c.beginPath(); c.moveTo(X(lo), fy0); c.lineTo(X(lo), fy1); c.stroke(); }
  for (let la = Math.ceil(lat0 / gs) * gs; la < lat1; la += gs) { c.beginPath(); c.moveTo(fx0, Y(la)); c.lineTo(fx1, Y(la)); c.stroke(); } c.restore();
  // rivers: faded everywhere, strong inside tambon
  const drawRiv = (alpha) => S.riv.forEach(r => { c.save(); c.globalAlpha = alpha; c.strokeStyle = r.k === 'canal' ? '#B5409A' : HYD; c.lineWidth = r.k === 'main' ? 7 : r.k === 'canal' ? 3 : 3.6; c.lineJoin = 'round'; c.lineCap = 'round'; c.beginPath(); r.c.forEach((q, i) => i ? c.lineTo(X(q[0]), Y(q[1])) : c.moveTo(X(q[0]), Y(q[1]))); c.stroke(); c.restore(); });
  drawRiv(0.4); c.save(); c.clip(TP); drawRiv(1); c.restore();
  // village areas (Voronoi) clipped
  c.save(); c.clip(TP); S.edges.forEach(e => { line(X(e[0][0]), Y(e[0][1]), X(e[1][0]), Y(e[1][1]), '#fff', 7); line(X(e[0][0]), Y(e[0][1]), X(e[1][0]), Y(e[1][1]), VIL, 3.2, [16, 9]); }); c.restore();
  // tambon boundary
  c.save(); c.strokeStyle = '#fff'; c.lineWidth = 12; c.stroke(TP); c.strokeStyle = BND; c.lineWidth = 6; c.stroke(TP); c.restore();
  // neighbour labels
  const BX = []; const hit = b => BX.some(o => !(b[2] < o[0] || b[0] > o[2] || b[3] < o[1] || b[1] > o[3])); const occ = b => BX.push(b);
  S.nb.forEach(n => { let sx = 0, sy = 0, m = 0; n.r.forEach(r => r.forEach(q => { sx += q[0]; sy += q[1]; m++; })); const x = X(sx / m), y = Y(sy / m); if (x > fx0 + 80 && x < fx1 - 80 && y > fy0 + 40 && y < fy1 - 40) { T('ต.' + n.t, x, y, { s: 34, w: 700, c: '#8A96A3', a: 'center', halo: '#fff', hw: 6 }); occ([x - 90, y - 34, x + 90, y + 8]); } });
  { let best = null; for (let fx = 0.97; fx > 0.55; fx -= 0.03) for (let fyy = 0.3; fyy <= 0.75; fyy += 0.15) { const px = fx0 + fw * fx, py = fy0 + fh * fyy; let ok = c.isPointInPath(SEA, px, py) && !c.isPointInPath(TP, px, py); for (const d of [-170, 170]) ok = ok && c.isPointInPath(SEA, px, py + d); if (ok) { best = [px, py]; break; } if (best) break; } if (best) T('อ่าวไทย', best[0], best[1], { s: 48, w: 700, c: WTR, a: 'center', b: 'middle', i: true, rot: Math.PI / 2 }); }
  // reservoirs
  const REG = []; S.res.forEach((r, i) => { const id = 'S' + (i + 1); REG.push(Object.assign({ id }, r)); const x = X(r.lon), y = Y(r.lat); c.save(); c.beginPath(); c.moveTo(x, y - 22); c.lineTo(x - 20, y + 14); c.lineTo(x + 20, y + 14); c.closePath(); c.fillStyle = RED; c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 3; c.stroke(); c.restore(); occ([x - 22, y - 24, x + 22, y + 16]);
    for (const [dx, al] of [[28, 'left'], [-28, 'right']]) { const t = id + ' ' + r.n.replace('อ่างฯ ', ''); const w = tw(t, 26, 700); const b = al === 'left' ? [x + dx, y - 18, x + dx + w, y + 10] : [x + dx - w, y - 18, x + dx, y + 10]; if (!hit(b) || al === 'right') { occ(b); T(t, x + dx, y + 8, { s: 26, w: 700, c: '#9A3B0B', a: al, halo: '#fff', hw: 6 }); break; } } });
  // villages
  S.V.forEach(v => { const x = X(v.lon), y = Y(v.lat); c.save(); c.beginPath(); c.arc(x, y, 12, 0, 7); c.fillStyle = NAVY; c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 4; c.stroke(); c.restore(); occ([x - 14, y - 14, x + 14, y + 14]); });
  const DENSE = S.V.length > 18; S.V.forEach((v, i) => { v.no = DENSE ? String(i + 1) : String(v.m); });
  S.V.forEach(v => { const x = X(v.lon), y = Y(v.lat), t = DENSE ? v.no : (v.m !== '–' ? 'ม.' + v.m + ' ' : '') + v.n, fs = DENSE ? 24 : 30, w = tw(t, fs, 700);
    const opts = [[x + 20, y + 10, 'left'], [x - 20, y + 10, 'right'], [x, y - 22, 'center'], [x, y + 46, 'center'], [x + 20, y + 40, 'left'], [x - 20, y - 16, 'right']];
    let done = false; for (const [lx, ly, al] of opts) { const x0 = al === 'left' ? lx : al === 'right' ? lx - w : lx - w / 2, b = [x0 - 4, ly - 30, x0 + w + 4, ly + 8]; if (!hit(b)) { occ(b); T(t, lx, ly, { s: 30, w: 700, c: TX, a: al, halo: '#fff', hw: 8 }); done = true; break; } }
    if (!done) T(t, x + 20, y + 10, { s: 30, w: 700, c: TX, a: 'left', halo: '#fff', hw: 8 }); });
  // river labels along longest inside segment run
  const inside = (x, y) => c.isPointInPath(TP, x, y);
  const named = {}; S.riv.forEach(r => { if (!r.n) return; (named[r.n] = named[r.n] || []).push(r.c); });
  Object.entries(named).forEach(([n, segs]) => { if (!S.L.find(l => l[0] === n)) return; let best = null;
    segs.forEach(cc => { for (let i = 0; i < cc.length - 1; i++) { let j = i, len = 0; const x0 = X(cc[i][0]), y0 = Y(cc[i][1]); while (j < cc.length - 1 && len < 400) { len += Math.hypot(X(cc[j + 1][0]) - X(cc[j][0]), Y(cc[j + 1][1]) - Y(cc[j][1])); j++; } const x1 = X(cc[j][0]), y1 = Y(cc[j][1]); const mx = (x0 + x1) / 2, my = (y0 + y1) / 2; if (!inside(mx, my)) continue; const straight = Math.hypot(x1 - x0, y1 - y0); const sc = straight + len * 0.2; if (!best || sc > best.sc) best = { sc, mx, my, ang: Math.atan2(y1 - y0, x1 - x0) }; } });
    if (!best) return; let a = best.ang; if (a > Math.PI / 2) a -= Math.PI; if (a < -Math.PI / 2) a += Math.PI; const w = tw(n, 30, 600, true);
    for (const off of [-18, 30, -46]) { const ox = -Math.sin(a) * off, oy = Math.cos(a) * off; const px = best.mx + ox, py = best.my + oy; const hw = Math.abs(Math.cos(a)) * w / 2 + 16, hh = Math.abs(Math.sin(a)) * w / 2 + 16; const b = [px - hw, py - hh, px + hw, py + hh]; if (!hit(b)) { occ(b); T(n, px, py, { s: 30, w: 600, c: WTR, a: 'center', b: 'middle', i: true, rot: a, halo: '#fff', hw: 7 }); break; } } });
  // tambon name
  { const ct = S.V.reduce((s, v) => [s[0] + v.lon, s[1] + v.lat], [0, 0]); }
  c.restore();
  // frame + ticks
  c.strokeStyle = INK; c.lineWidth = 6; c.strokeRect(M, M, W - 2 * M, H - 2 * M); c.lineWidth = 1.5; c.strokeRect(IN, IN, W - 2 * IN, H - 2 * IN); line(PX, IN, PX, H - IN, INK, 1.5);
  for (let lo = Math.ceil(lon0 / gs) * gs; lo < lon1; lo += gs) { const x = X(lo); if (x < fx0 + 60 || x > fx1 - 60) continue; T(lo.toFixed(2) + '°E', x, fy1 - 14, { s: 20, c: MUTE, a: 'center', halo: '#fff', hw: 5 }); }
  for (let la = Math.ceil(lat0 / gs) * gs; la < lat1; la += gs) { const y = Y(la); if (y < fy0 + 40 || y > fy1 - 40) continue; T(la.toFixed(2) + '°N', fx0 + 12, y - 6, { s: 20, c: MUTE, halo: '#fff', hw: 5 }); }
  // north arrow + scale bar
  { const nx = fx0 + 90, ny = fy0 + 100; c.save(); c.beginPath(); c.arc(nx, ny + 6, 56, 0, 7); c.fillStyle = 'rgba(255,255,255,.9)'; c.fill(); c.strokeStyle = NAVY; c.lineWidth = 2.5; c.stroke(); c.beginPath(); c.moveTo(nx, ny - 40); c.lineTo(nx - 18, ny + 18); c.lineTo(nx, ny + 6); c.closePath(); c.fillStyle = NAVY; c.fill(); c.beginPath(); c.moveTo(nx, ny - 40); c.lineTo(nx + 18, ny + 18); c.lineTo(nx, ny + 6); c.closePath(); c.fillStyle = '#fff'; c.fill(); c.stroke(); c.restore(); T('N', nx, ny + 48, { s: 26, w: 700, c: NAVY, a: 'center' }); }
  { const kmPx = k / 110.6, sx = fx0 + 60, sy = fy1 - 70; const n = 4; c.save(); c.fillStyle = 'rgba(255,255,255,.9)'; c.fillRect(sx - 20, sy - 50, kmPx * n + 120, 80); c.restore(); for (let i = 0; i < n; i++) { c.fillStyle = i % 2 ? '#fff' : NAVY; c.fillRect(sx + i * kmPx, sy - 8, kmPx, 14); } c.strokeStyle = NAVY; c.lineWidth = 2; c.strokeRect(sx, sy - 8, kmPx * n, 14); for (let i = 0; i <= n; i++) T(String(i), sx + i * kmPx, sy - 18, { s: 22, c: TX, a: 'center' }); T('กิโลเมตร', sx + n * kmPx + 16, sy + 6, { s: 22, c: TX }); }
  // ---- right panel
  let y = IN + 20; const x0 = PX + 30, pw = W - IN - x0 - 24;
  { const g = c.createLinearGradient(0, IN, 0, IN + 330); g.addColorStop(0, NAVY); g.addColorStop(1, NAVY2); c.fillStyle = g; c.fillRect(PX + 1, IN + 1, W - IN - PX - 2, 328); c.fillStyle = GOLD; c.fillRect(PX + 1, IN + 329, W - IN - PX - 2, 6); }
  if (DATA.logo) { const lg = new Image(); lg.src = DATA.logo; await lg.decode(); c.drawImage(lg, x0, y, 110 * lg.naturalWidth / lg.naturalHeight, 110); }
  T('กรมชลประทาน', x0 + 130, y + 42, { s: 30, w: 700, c: '#fff' }); T('สำนักงานชลประทานที่ 14', x0 + 130, y + 76, { s: 24, c: SIDEMU }); T('โครงการชลประทานประจวบคีรีขันธ์', x0 + 130, y + 106, { s: 24, c: SIDEMU });
  y += 186; T('แผนที่ทางน้ำและหมู่บ้าน ตำบล' + S.tn, x0, y, { s: 40, w: 700, c: '#fff' }); y += 42;
  T('Waterways and Villages, Tambon ' + (S.en || ''), x0, y, { s: 24, c: GOLD, i: true }); y += 36;
  T('อำเภอ' + S.an + ' จังหวัดประจวบคีรีขันธ์ · พื้นที่ ' + S.area.toFixed(1) + ' ตร.กม.', x0, y, { s: 24, c: SIDEINK });
  y = IN + 380;
  T('สัญลักษณ์', x0, y, { s: 28, w: 700, c: NAVY }); y += 14;
  const LG = [['tb', 'ขอบเขตตำบล'], ['vb', 'ขอบเขตหมู่บ้าน (โดยประมาณ)'], ['m', 'ลำน้ำสายหลัก'], ['t', 'ลำน้ำสาขา / ห้วย'], ['v', 'ที่ตั้งหมู่บ้าน'], ['r', 'อ่างเก็บน้ำขนาดเล็ก'], ['nb', 'ตำบลข้างเคียง'], ['sea', 'ทะเล']];
  LG.forEach(([kk, t], i) => { const col = i % 2, rr = Math.floor(i / 2), lx = x0 + col * (pw / 2), ly = y + 36 + rr * 40;
    if (kk === 'tb') line(lx, ly - 8, lx + 64, ly - 8, BND, 6); if (kk === 'vb') line(lx, ly - 8, lx + 64, ly - 8, VIL, 3.2, [14, 8]); if (kk === 'm') line(lx, ly - 8, lx + 64, ly - 8, HYD, 7); if (kk === 't') line(lx, ly - 8, lx + 64, ly - 8, HYD, 3.6);
    if (kk === 'v') { c.beginPath(); c.arc(lx + 32, ly - 8, 11, 0, 7); c.fillStyle = NAVY; c.fill(); }
    if (kk === 'r') { c.beginPath(); c.moveTo(lx + 32, ly - 28); c.lineTo(lx + 14, ly + 4); c.lineTo(lx + 50, ly + 4); c.closePath(); c.fillStyle = RED; c.fill(); }
    if (kk === 'nb') { c.fillStyle = '#F7F6F1'; c.fillRect(lx, ly - 22, 64, 26); c.strokeStyle = '#C3CAD2'; c.strokeRect(lx, ly - 22, 64, 26); } if (kk === 'sea') { c.fillStyle = '#DCEBF5'; c.fillRect(lx, ly - 22, 64, 26); }
    T(t, lx + 80, ly, { s: 22 }); });
  y += 36 + 4 * 40; line(x0, y, x0 + pw, y, INK, 1.5); y += 42;
  T('ตารางที่ 1  หมู่บ้านและลำน้ำในพื้นที่', x0, y, { s: 28, w: 700, c: NAVY }); y += 14;
  const nV = S.V.length, two = nV > 14, rh = two ? 30 : 33;
  if (!two) { const c1 = [8, 70, 250, 380]; c.fillStyle = NAVY2; c.fillRect(x0, y, pw, 36); ['หมู่', 'ชื่อหมู่บ้าน', 'พื้นที่*', 'ลำน้ำในพื้นที่'].forEach((h, i) => T(h, x0 + c1[i], y + 27, { s: 22, w: 700, c: '#fff' })); y += 36;
    S.V.forEach((v, i) => { const yy = y + i * rh; if (i % 2) { c.fillStyle = '#EEF4F8'; c.fillRect(x0, yy, pw, rh); } T(String(v.m), x0 + c1[0] + 10, yy + 25, { s: 22, w: 700, c: TX }); T(v.n, x0 + c1[1], yy + 25, { s: 22 }); T(v.area.toFixed(1), x0 + c1[2], yy + 25, { s: 22 }); let st = v.st.join(', ') || '–'; while (tw(st, 21) > pw - c1[3] - 8) st = st.slice(0, -2); T(st, x0 + c1[3], yy + 25, { s: 21, c: WTR, i: true }); });
    y += nV * rh; }
  else { const half = Math.ceil(nV / 2), cw = pw / 2; c.fillStyle = NAVY2; c.fillRect(x0, y, pw, 34); [0, 1].forEach(k => [DENSE ? 'ลำดับ' : 'หมู่', 'ชื่อ', 'พื้นที่*'].forEach((h, i) => T(h, x0 + k * cw + [8, 60, cw - 90][i], y + 25, { s: 21, w: 700, c: '#fff' }))); y += 34;
    const rr = Math.min(rh, (H - IN - 560 - y) / half);
    S.V.forEach((v, i) => { const k = i < half ? 0 : 1, r = i % half, yy = y + r * rr, xx = x0 + k * cw; if (r % 2) { c.fillStyle = '#EEF4F8'; c.fillRect(xx, yy, cw, rr); } T(v.no, xx + 10, yy + rr - 8, { s: 20, w: 700, c: TX }); let nm = v.n; while (tw(nm, 20) > cw - 160) nm = nm.slice(0, -1); T(nm, xx + 60, yy + rr - 8, { s: 20 }); T(v.area.toFixed(1), xx + cw - 90, yy + rr - 8, { s: 20 }); });
    y += half * rr; }
  line(x0, y, x0 + pw, y, INK, 1.5); y += 26; T('* ตร.กม. โดยประมาณ จากการแบ่งพื้นที่ตามที่ตั้งหมู่บ้าน', x0, y, { s: 20, c: MUTE }); y += 40;
  T('ตารางที่ 2  ลำน้ำและอ่างเก็บน้ำ', x0, y, { s: 28, w: 700, c: NAVY }); y += 10;
  const Ls = S.L.slice(0, 10).map(l => l[0] + ' ' + l[1] + ' กม.'); let lx = x0, ly = y + 30; Ls.forEach(t => { const w = tw(t, 21) + 26; if (lx + w > x0 + pw) { lx = x0; ly += 30; } T(t, lx, ly, { s: 21, c: WTR }); lx += w; }); y = ly + 14;
  REG.slice(0, 8).forEach((r, i) => { const yy = y + 24 + i * 30; T(r.id, x0 + 8, yy, { s: 21, w: 700, c: '#9A3B0B' }); T(r.n.replace('อ่างฯ ', 'อ่างฯ '), x0 + 64, yy, { s: 21 }); T(r.v !== '–' ? 'ม.' + r.v : '', x0 + 380, yy, { s: 21 }); T('ความจุ ' + r.cap.toFixed(3) + ' ล้าน ลบ.ม.', x0 + pw - 8, yy, { s: 21, a: 'right' }); });
  y += 24 + REG.length * 30 + 10;
  const tbY = H - IN - 230; line(x0 - 30, tbY, W - IN, tbY, INK, 1.5);
  const nts = ['ขอบเขตหมู่บ้านเป็นค่าประมาณ (แบ่งพื้นที่ตามจุดที่ตั้งหมู่บ้านที่ใกล้ที่สุด) ไม่ใช่แนวเขตทางราชการ', 'ลำน้ำแสดงตามแนวจริงจากชั้นข้อมูลลำน้ำ สชป.14'];
  nts.forEach((t, i) => T((i + 1) + '. ' + t, x0, tbY - 60 + i * 28, { s: 19, c: MUTE }));
  const tb = [['แหล่งข้อมูล', 'ลำน้ำ สชป.14 · ที่ตั้งหมู่บ้าน กรมการปกครอง (2568) · ขอบเขตตำบล HDX'], ['ระบบพิกัด', 'WGS 84 (ละติจูด/ลองจิจูด)'], ['จัดทำ', 'ฝ่ายจัดสรรน้ำฯ โครงการชลประทานประจวบคีรีขันธ์ · ธ.ค. 2569'], ['แผ่นที่', '1/1 · ฉบับร่างเพื่อตรวจสอบ']];
  tb.forEach(([kk, v], i) => { T(kk, x0, tbY + 42 + i * 40, { s: 22, w: 700, c: MUTE }); T(v, x0 + 150, tbY + 42 + i * 40, { s: 21 }); });
  return 'ok';
}
