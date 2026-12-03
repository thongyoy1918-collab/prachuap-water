// ผังน้ำ อ.เมืองประจวบคีรีขันธ์ — แบบวิชาการ A4 แนวนอน
async function schem4(DATA, W, H, S) {
  for (const f of DATA.fonts) { const ff = new FontFace('Sarabun', 'url(data:font/woff2;base64,' + f.b64 + ')', { weight: f.w, unicodeRange: f.r }); await ff.load(); document.fonts.add(ff); }
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; document.body.appendChild(cv);
  const c = cv.getContext('2d'), F = 'Sarabun';
  const TX = '#0F2A44', TX2 = '#16365A', WTR = '#123A66';
  const INK = '#132B3F', HYD = '#1D4ED8', HYD2 = '#3B6FE0', MUTE = '#3E5A7A', RED = '#E07B39', BRN = '#9A6B12', NAVY = '#0F2A44', NAVY2 = '#16365A', GOLD = '#C9901F', SIDEINK = '#D8E4EF', SIDEMU = '#8FA6BD';
  const T = (s, x, y, o = {}) => { const sz = Math.max(o.s || 26, 24); c.save(); c.font = (o.i ? 'italic ' : '') + (o.w || 400) + ' ' + sz + 'px ' + F; c.textAlign = o.a || 'left'; c.textBaseline = o.b || 'alphabetic'; if (o.rot) { c.translate(x, y); c.rotate(o.rot); x = 0; y = 0; } if (o.halo) { c.lineJoin = 'round'; c.strokeStyle = o.halo; c.lineWidth = o.hw || 7; c.strokeText(s, x, y); } c.fillStyle = o.c || INK; c.fillText(s, x, y); c.restore(); };
  const tw = (s, sz, w) => { c.save(); c.font = (w || 400) + ' ' + sz + 'px ' + F; const v = c.measureText(s).width; c.restore(); return v; };
  const line = (x1, y1, x2, y2, col, lw, dash) => { c.save(); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; if (dash) c.setLineDash(dash); c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); c.restore(); };
  const head = (x, y, ang, s, col) => { c.save(); c.translate(x, y); c.rotate(ang); c.fillStyle = col; c.beginPath(); c.moveTo(0, 0); c.lineTo(-s * 1.5, -s * .62); c.lineTo(-s * 1.1, 0); c.lineTo(-s * 1.5, s * .62); c.closePath(); c.fill(); c.restore(); };
  const cap = (x, y) => { c.save(); c.beginPath(); c.arc(x, y, 9, 0, 7); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = HYD; c.lineWidth = 3.5; c.stroke(); c.restore(); };
  const triR = (x, y, s, col) => { c.save(); c.beginPath(); c.moveTo(x + s * .6, y); c.lineTo(x - s * .45, y - s * .55); c.lineTo(x - s * .45, y + s * .55); c.closePath(); c.fillStyle = col; c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 2.5; c.stroke(); c.restore(); };
  const triV = (x, y, s, col, down) => { c.save(); c.beginPath(); const d = down ? 1 : -1; c.moveTo(x, y + d * s * .6); c.lineTo(x - s * .55, y - d * s * .45); c.lineTo(x + s * .55, y - d * s * .45); c.closePath(); c.fillStyle = col; c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 2.5; c.stroke(); c.restore(); };

  // ---------- page + frame
  c.fillStyle = '#fff'; c.fillRect(0, 0, W, H);
  const M = 56; c.strokeStyle = INK; c.lineWidth = 6; c.strokeRect(M, M, W - 2 * M, H - 2 * M); c.lineWidth = 1.5; c.strokeRect(M + 14, M + 14, W - 2 * M - 28, H - 2 * M - 28);
  const PX = W - 900, IN = M + 14;          // right panel x
  line(PX, IN, PX, H - IN, INK, 1.5);
  // ---------- diagram geometry
  const L = IN + 150, SEA = PX - 170, TOP = IN + 90, BOT = H - IN - 120;
  const lo0 = 99.585, lo1 = 99.905; const X = lo => L + 60 + (lo - lo0) / (lo1 - lo0) * (SEA - 80 - L - 60);
  const rows = S.systems, n = rows.length, gap = (BOT - TOP) / (n - 1);
  rows.forEach((r, i) => r.y = TOP + i * gap);
  const ry = v => { const i = Math.min(Math.floor(v), n - 1), f = v - i; return rows[i].y + f * gap; };
  // tambon bands
  (S.stripes || []).forEach((z, k) => { const y0 = z.a === 'top' ? IN + 1 : ry(z.a), y1 = z.b === 'bot' ? H - IN - 70 : ry(z.b);
    c.fillStyle = k % 2 ? '#F3F6F9' : '#FFFFFF'; c.fillRect(IN + 1, y0, SEA - IN - 1, y1 - y0);
    if (k) line(IN + 1, y0, SEA, y0, '#B7C2CC', 2, [18, 8, 4, 8]);
    T(z.t, IN + 34, (y0 + y1) / 2, { s: 30, w: 700, c: TX, a: 'center', rot: -Math.PI / 2 }); });
  line(IN + 60, IN + 1, IN + 60, H - IN - 70, '#B7C2CC', 1.5);
  // mountains (left)
  const peak = (x, y, w, h) => { c.save(); c.beginPath(); c.moveTo(x - w / 2, y); c.lineTo(x, y - h); c.lineTo(x + w / 2, y); c.closePath(); c.fillStyle = '#A9C3A0'; c.fill();
    c.beginPath(); c.moveTo(x, y - h); c.lineTo(x + w / 2, y); c.lineTo(x + w * .08, y); c.closePath(); c.fillStyle = '#6E8F6A'; c.fill();
    c.beginPath(); c.moveTo(x - w / 2, y); c.lineTo(x, y - h); c.lineTo(x + w / 2, y); c.strokeStyle = '#4C6B4E'; c.lineWidth = 1.8; c.lineJoin = 'round'; c.stroke(); c.restore(); };
  { c.save(); c.fillStyle = '#2E8757'; c.beginPath(); c.moveTo(L - 46, TOP - 50); c.quadraticCurveTo(L + 6, (TOP + BOT) / 2, L - 46, BOT + 40); c.lineTo(L - 62, BOT + 40); c.quadraticCurveTo(L - 12, (TOP + BOT) / 2, L - 62, TOP - 50); c.closePath(); c.fill(); c.restore();
  }
  // sea
  { const sx = SEA + 40; c.fillStyle = '#E6F1F8'; c.fillRect(sx, IN + 1, PX - sx, H - 2 * IN - 72); line(SEA + 4, IN + 1, SEA + 4, H - IN - 70, HYD, 3, [16, 9]);
    { const nx = sx + (PX - sx) / 2, ny = IN + 90; c.save(); c.beginPath(); c.moveTo(nx, ny - 44); c.lineTo(nx - 20, ny + 16); c.lineTo(nx, ny); c.closePath(); c.fillStyle = NAVY; c.fill(); c.beginPath(); c.moveTo(nx, ny - 44); c.lineTo(nx + 20, ny + 16); c.lineTo(nx, ny); c.closePath(); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = NAVY; c.lineWidth = 2.5; c.stroke(); c.restore();
      T('N', nx, ny + 50, { s: 30, w: 700, c: NAVY, a: 'center' }); T('ทิศเหนือ', nx, ny + 80, { s: 20, c: MUTE, a: 'center' }); T('โดยประมาณ', nx, ny + 106, { s: 20, c: MUTE, a: 'center' }); }
    T('อ่าวไทย', sx + (PX - sx) / 2, (TOP + BOT) / 2, { s: 52, w: 700, c: WTR, a: 'center', rot: Math.PI / 2, i: true }); }
  // longitude axis (approx.)
  { const yA = H - IN - 70; c.fillStyle = '#fff'; c.fillRect(IN + 1, yA, PX - IN - 1, 69); line(IN + 1, yA, PX, yA, INK, 1.5);
    for (let lo = 99.65; lo <= 99.90001; lo += 0.05) { const x = X(lo); line(x, yA, x, yA + 14, INK, 2); T(lo.toFixed(2) + '°E', x, yA + 42, { s: 24, c: MUTE, a: 'center' }); }
    T('ลองจิจูด (ประมาณ)', IN + 80, yA + 42, { s: 22, c: MUTE }); }

  // ---------- reservoir register (codes)
  const REG = []; const reg = (o, kind) => { if (!o || !o.n) return ''; const id = (kind === 'm' ? 'M' : 'S') + (REG.filter(x => x.kind === kind).length + 1); REG.push(Object.assign({ id, kind }, o)); return id; };
  // ---------- drawing primitives for systems
  const label = (s, x, y, o = {}) => T(s, x, y, Object.assign({ s: 30, w: 600, c: WTR, a: 'center', halo: '#fff', hw: 8, i: true }, o));
  const sub = (s, x, y, a) => T(s, x, y, { s: 24, c: MUTE, a: a || 'center', halo: '#fff', hw: 6 });
  const resAt = (o, x, y, kind, side) => { const id = reg(o, kind); const col = kind === 'm' ? NAVY : RED; triR(x, y, kind === 'm' ? 50 : 40, col);
    T(id, x - 36, y + 9, { s: 26, w: 700, c: TX, a: 'right', halo: '#fff', hw: 6 }); T(o.n.replace('อ่างฯ ', '').replace(' (ชป.)', ''), x - 36, y - 24, { s: 24, w: 600, c: TX2, a: 'right', halo: '#fff', hw: 6 }); };
  const smallAt = (o, x, y, side) => { const dir = side === 'down' ? 1 : -1, ty = y + dir * (o.off || 60); const id = reg(o, 's');
    line(x, ty - dir * 14, x, y + dir * 10, RED, 2.5, [6, 5]); triV(x, ty, 32, RED, dir < 0 ? false : true);
    const al = o.al || 'left', lx = al === 'left' ? x + 22 : x - 22; T(id + ' ' + o.n.replace('อ่างฯ ', ''), lx, ty + 9, { s: 24, w: 600, c: TX, a: al, halo: '#fff', hw: 6 }); };
  const bridge = (x, y) => { c.save(); c.strokeStyle = INK; c.lineWidth = 3; [-1, 1].forEach(sg => { c.beginPath(); c.moveTo(x - 12, y + sg * 22); c.lineTo(x - 5, y + sg * 13); c.lineTo(x + 5, y + sg * 13); c.lineTo(x + 12, y + sg * 22); c.stroke(); }); c.restore(); };

  rows.forEach((r, i) => {
    const y = r.y;
    const mainTo = (x1, x2, lw, toSea, bd) => { if (bd) { line(x1, y, x2 - 30, y, HYD, 16); line(x1, y, x2 - 30, y, GOLD, 3, [12, 9]); } else line(x1, y, x2 - (toSea ? 20 : 0), y, HYD, lw); if (toSea) head(x2, y, 0, bd ? 26 : 16, HYD); };
    if (r.segs) {
      r.segs.forEach(sg => { const a = X(sg.x0), toSea = sg.x1 === 'sea', b = toSea ? SEA : X(sg.x1); mainTo(a, b, 6, toSea); if (!toSea) cap(b, y);
        const mx = sg.lx ? X(sg.lx) : (a + b) / 2; label(sg.n, mx, y - 16); if (sg.len) sub(sg.len.replace(' · ปลายห่างฝั่ง ~1.6 กม.', ''), mx, y + 36); });
    } else if (r.join) {
      const x1 = X(r.x0), jx = X(r.join.x); line(x1, y, jx, y, HYD, 6); cap(jx, y);
    } else {
      const x1 = r.src === 'mt' ? L - 20 : X(r.x0); mainTo(x1, SEA, r.boundary ? 16 : 7, true, r.boundary);
      const nx = r.labelX ? X(r.labelX) : (x1 + SEA) / 2;
      label(r.n, nx, y - (r.boundary ? 24 : 16), { s: 32 }); if (r.n2) label(r.n2, X(r.n2x), y - 16, { s: 32 });
      if (r.len) sub(r.len.replace(' · ออกทะเลทางคลองบ่อนอก', ''), nx, y + (r.boundary ? 44 : 36));
      if (r.res) resAt(r.res, x1 - 28, y, r.res.col === '#1F2933' ? 'm' : 's');
    }
    if (r.join) { const nx = X(r.labelX || r.x0); label(r.n, nx, y - 16, { s: 32 }); }
    if (r.segs && r.res) resAt(r.res, X(r.segs[0].x0) - 28, y, 's');
    if (r.mouth) { bridge(SEA - 70, y); T(r.mouth, SEA - 90, y - 26, { s: 24, c: INK, a: 'right', halo: '#fff', hw: 6 }); }
    (r.smalls || []).forEach(sm => smallAt(sm, X(sm.x), y, sm.side));
    (r.trib || []).forEach(t => {
      const dir = t.side === 'up' ? -1 : 1, ty = y + dir * (t.off || 0.42) * gap, tx0 = t.src === 'mt' ? L - 20 : X(t.x0), tx1 = X(t.xj);
      line(tx0, ty, tx1, ty, HYD2, 4); if (t.gap) { const ey = y + dir * 40; line(tx1, ty, tx1, ey, HYD2, 4); cap(tx1, ey); T(t.gap.replace('ปลาย', '').replace('ไม่ต่อกับคลองห้วยทราย ', ''), tx1 + 16, dir > 0 ? ey + 28 : ey + 12, { s: 22, c: TX2, w: 600, halo: '#fff', hw: 5 }); }
      else { line(tx1, ty, tx1, y - dir * -1 * 0 + (y > ty ? -14 : 14), HYD2, 4); head(tx1, y + (y > ty ? -6 : 6), y > ty ? Math.PI / 2 : -Math.PI / 2, 11, HYD2); }
      const lx = (tx0 + tx1) / 2; label(t.n, lx, ty - 12, { s: 26 }); if (t.len) sub(t.len.replace(' · ลงสระหนองไม้แก่น', ''), lx, ty + 30);
      if (t.res) resAt(t.res, tx0 - 24, ty, t.res.col === '#1F2933' ? 'm' : 's');
      (t.smalls || []).forEach(sm => smallAt(sm, X(sm.x), ty, sm.side));
      (t.sub || []).forEach(sb => { const sy = ty - 0.2 * gap, sx0 = X(sb.x0), sx1 = X(sb.xj); line(sx0, sy, sx1, sy, HYD2, 3); line(sx1, sy, sx1, ty - 12, HYD2, 3); head(sx1, ty - 4, Math.PI / 2, 9, HYD2); label(sb.n, (sx0 + sx1) / 2, sy - 10, { s: 24 }); });
    });
  });
  // town label
  { const y = (rows[4].y + rows[5].y) / 2, x = X(99.858); c.save(); c.strokeStyle = TX2; c.lineWidth = 2; c.setLineDash([8, 6]); c.beginPath(); c.roundRect(x - 200, y - 30, 400, 60, 8); c.stroke(); c.restore(); T('ต.ประจวบคีรีขันธ์ (ชุมชนเมือง)', x, y + 9, { s: 26, w: 700, c: TX2, a: 'center' }); }
  // tambon boundary notes on boundary streams
  (S.blines || []).forEach(b => T('แนวเขต ' + b.t, X(b.x), rows[b.row].y + 38, { s: 22, w: 600, c: TX2, a: 'center', halo: '#fff', hw: 5 }));

  // ---------- right panel
  let y = IN + 20; const x0 = PX + 30, pw = W - IN - x0 - 24;
  { const g = c.createLinearGradient(0, IN, 0, IN + 400); g.addColorStop(0, NAVY); g.addColorStop(1, NAVY2); c.fillStyle = g; c.fillRect(PX + 1, IN + 1, W - IN - PX - 2, 398); c.fillStyle = GOLD; c.fillRect(PX + 1, IN + 399, W - IN - PX - 2, 6); }
  if (DATA.logo) { const lg = new Image(); lg.src = DATA.logo; await lg.decode(); const lh = 120; c.save(); c.drawImage(lg, x0, y, lh * lg.naturalWidth / lg.naturalHeight, lh); c.restore(); }
  T('กรมชลประทาน', x0 + 140, y + 46, { s: 30, w: 700, c: '#fff' }); T('สำนักงานชลประทานที่ 14', x0 + 140, y + 82, { s: 26, c: SIDEMU }); T('โครงการชลประทานประจวบคีรีขันธ์', x0 + 140, y + 114, { s: 26, c: SIDEMU });
  y += 150; line(x0, y, x0 + pw, y, 'rgba(216,228,239,.25)', 1.5); y += 62;
  T('ผังน้ำอำเภอเมืองประจวบคีรีขันธ์', x0, y, { s: 46, w: 700, c: '#fff' }); y += 46;
  T('Schematic Drainage Diagram, Mueang Prachuap Khiri Khan', x0, y, { s: 26, c: GOLD, i: true }); y += 40;
  T('แผนผังโครงข่ายทางน้ำและแหล่งเก็บกักน้ำ จ.ประจวบคีรีขันธ์', x0, y, { s: 26, c: SIDEINK }); y += 26;
  y = IN + 405 + 60;
  // legend
  T('สัญลักษณ์', x0, y, { s: 30, w: 700, c: NAVY }); y += 18;
  const LG = [['bd', 'ลำน้ำแนวเขตอำเภอ'], ['m', 'ทางน้ำสายหลัก (ไหลลงทะเล)'], ['t', 'ลำน้ำสาขา'], ['e', 'ปลายลำน้ำ (ไม่พบการเชื่อมต่อ)'], ['rm', 'อ่างเก็บน้ำขนาดกลาง (M)'], ['rs', 'อ่างเก็บน้ำขนาดเล็ก (S)'], ['br', 'ปากน้ำ / สะพาน'], ['tb', 'แนวเขตตำบล'], ['mt', 'เทือกเขาตะนาวศรี'], ['sea', 'ทะเล (อ่าวไทย)']];
  LG.forEach(([k, t], i) => { const col = i % 2, rr = Math.floor(i / 2), lx = x0 + col * (pw / 2), ly = y + 40 + rr * 44;
    if (k === 'bd') { line(lx, ly - 8, lx + 70, ly - 8, HYD, 14); line(lx, ly - 8, lx + 70, ly - 8, GOLD, 3, [10, 7]); }
    if (k === 'm') line(lx, ly - 8, lx + 70, ly - 8, HYD, 7); if (k === 't') line(lx, ly - 8, lx + 70, ly - 8, HYD2, 4);
    if (k === 'e') { line(lx, ly - 8, lx + 58, ly - 8, HYD, 5); cap(lx + 64, ly - 8); }
    if (k === 'rm') triR(lx + 35, ly - 8, 40, NAVY); if (k === 'rs') triR(lx + 35, ly - 8, 34, RED); if (k === 'br') bridge(lx + 35, ly - 8); if (k === 'mt') { c.fillStyle = '#2E8757'; c.fillRect(lx, ly - 20, 70, 16); } if (k === 'sea') { c.fillStyle = '#E6F1F8'; c.fillRect(lx, ly - 26, 70, 30); } if (k === 'tb') line(lx, ly - 8, lx + 70, ly - 8, '#B7C2CC', 2.5, [14, 6, 4, 6]);
    T(t, lx + 88, ly, { s: 23 }); });
  y += 40 + Math.ceil(LG.length / 2) * 44 + 4; line(x0, y, x0 + pw, y, INK, 1.5); y += 44;
  // register table
  T('ตารางที่ 1  บัญชีอ่างเก็บน้ำในผัง', x0, y, { s: 30, w: 700, c: NAVY }); y += 16;
  const PC = v => v >= 80 ? '#1FA3DC' : v >= 50 ? '#2E9960' : v >= 30 ? '#D9A400' : '#D93A3A';
  const cx = [8, 70, 360, 740]; const hdr = ['รหัส', 'ชื่ออ่างเก็บน้ำ', 'ตำบล', 'ความจุ (ล้าน ลบ.ม.)'];
  c.fillStyle = NAVY2; c.fillRect(x0, y, pw, 40); hdr.forEach((h, i) => T(h, x0 + cx[i], y + 30, { s: 23, w: 700, c: '#fff', a: i === 3 ? 'right' : 'left' })); y += 40;
  REG.sort((a, b) => (a.kind === b.kind ? 0 : a.kind === 'm' ? -1 : 1)); REG.forEach((r, i) => { const yy = y + i * 37; if (i % 2) { c.fillStyle = '#EEF4F8'; c.fillRect(x0, yy, pw, 37); }
    const cap = parseFloat(r.cap), st = parseFloat(String(r.stor || '').split(' ')[0]); const pct = cap && st ? st / cap * 100 : null;
    const v = [r.id, r.n.replace('อ่างฯ ', ''), (r.tb || '').replace('*', ' ¹'), cap.toFixed(3)];
    v.forEach((t, k) => T(t, x0 + cx[k], yy + 28, { s: 23, w: k === 0 ? 700 : 400, c: k === 0 ? TX : INK, a: k === 3 ? 'right' : 'left' }));
  });
  y += REG.length * 37; line(x0, y, x0 + pw, y, INK, 1.5); y += 30;
  T('M = อ่างเก็บน้ำขนาดกลาง   S = อ่างเก็บน้ำขนาดเล็ก', x0, y, { s: 22, c: MUTE }); y += 34;
  // notes
  T('หมายเหตุ', x0, y + 14, { s: 28, w: 700, c: NAVY }); y += 20;
  S.notes.forEach((t, i) => { const words = t; T((i + 1) + '. ' + words, x0, y + 30 + i * 32, { s: 22, c: INK }); });
  y += 30 + S.notes.length * 32;
  // location map
  { const tbY0 = H - IN - 190, top = y + 18; line(x0, top - 14, x0 + pw, top - 14, INK, 1.5);
    T('แผนที่แสดงที่ตั้ง', x0, top + 26, { s: 28, w: 700, c: NAVY });
    const bx = x0, by = top + 42, bh = tbY0 - 24 - by, bw = 300;
    const la0 = 10.85, la1 = 13.05, lc = Math.cos(12 * Math.PI / 180), sc = bh / (la1 - la0), lo0 = 99.55 - bw / 2 / (sc * lc);
    const PXm = lo => bx + (lo - lo0) * sc * lc, PYm = la => by + (la1 - la) * sc;
    c.save(); c.beginPath(); c.rect(bx, by, bw, bh); c.clip(); c.fillStyle = '#DCEBF5'; c.fillRect(bx, by, bw, bh); c.fillStyle = '#F6F7F9'; c.fillRect(bx, by, PXm(99.9) - bx, bh);
    const poly = (ring) => { c.beginPath(); ring.forEach((p, i) => i ? c.lineTo(PXm(p[0]), PYm(p[1])) : c.moveTo(PXm(p[0]), PYm(p[1]))); c.closePath(); };
    poly(DATA.sea); c.fillStyle = '#DCEBF5'; c.fill();
    DATA.amp.forEach(a => { const me = a.n === 'เมืองประจวบคีรีขันธ์', pv = a.p === '77'; a.r.forEach(rg => { poly(rg); c.fillStyle = me ? GOLD : pv ? '#FFFFFF' : '#E4E9EE'; c.fill(); c.strokeStyle = pv ? '#7F93A6' : '#C3CDD6'; c.lineWidth = pv ? 1.4 : 1; c.stroke(); }); });
    DATA.amp.filter(a => a.n === 'เมืองประจวบคีรีขันธ์').forEach(a => a.r.forEach(rg => { poly(rg); c.strokeStyle = NAVY; c.lineWidth = 3; c.stroke(); }));
    c.restore(); c.strokeStyle = INK; c.lineWidth = 1.5; c.strokeRect(bx, by, bw, bh);
    T('อ่าวไทย', bx + bw - 40, by + bh * .55, { s: 22, c: WTR, a: 'center', i: true, rot: Math.PI / 2 });
    T('เมียนมา', bx + 30, by + bh * .62, { s: 22, c: MUTE, a: 'center', rot: -Math.PI / 2 });
    // north arrow
    { const nx = bx + bw - 34, ny = by + 50; c.save(); c.beginPath(); c.moveTo(nx, ny - 30); c.lineTo(nx - 13, ny + 10); c.lineTo(nx, ny); c.closePath(); c.fillStyle = NAVY; c.fill(); c.beginPath(); c.moveTo(nx, ny - 30); c.lineTo(nx + 13, ny + 10); c.lineTo(nx, ny); c.closePath(); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = NAVY; c.lineWidth = 2; c.stroke(); c.restore(); T('N', nx, ny + 34, { s: 22, w: 700, c: NAVY, a: 'center' }); }
    // legend + facts
    const kx = bx + bw + 30; let ky = by + 34;
    T('จังหวัดประจวบคีรีขันธ์', kx, ky, { s: 25, w: 700, c: TX }); ky += 44;
    [[GOLD, 'อ.เมืองประจวบคีรีขันธ์', 'พื้นที่ของผังน้ำแผ่นนี้'], ['#FFFFFF', 'อำเภออื่นใน จ.ประจวบฯ', '7 อำเภอ'], ['#E4E9EE', 'จังหวัดข้างเคียง', 'เพชรบุรี · ชุมพร'], ['#DCEBF5', 'อ่าวไทย', '']].forEach(([cl, t, t2]) => { c.fillStyle = cl; c.fillRect(kx, ky - 22, 40, 26); c.strokeStyle = '#7F93A6'; c.lineWidth = 1.4; c.strokeRect(kx, ky - 22, 40, 26); T(t, kx + 54, ky, { s: 22, w: 600, c: TX }); if (t2) T(t2, kx + 54, ky + 28, { s: 20, c: MUTE }); ky += t2 ? 62 : 44; });
  }
  // title block bottom
  const tbY = H - IN - 190; line(x0 - 30, tbY, W - IN, tbY, INK, 1.5);
  const tb = [['แหล่งข้อมูล', S.src], ['ระบบพิกัด', 'WGS 84 · ผังแบบแผนภาพ ไม่ใช้มาตราส่วน'], ['จัดทำ', S.made], ['แผ่นที่', '1/1 · ฉบับปรับปรุง ' + S.dateM]];
  tb.forEach(([k, v], i) => { T(k, x0, tbY + 40 + i * 38, { s: 22, w: 700, c: MUTE }); T(v, x0 + 150, tbY + 40 + i * 38, { s: 22 }); });
  return REG.map(r => r.id + ' ' + r.n);
}
