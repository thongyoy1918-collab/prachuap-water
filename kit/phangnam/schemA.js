// ผังน้ำ อ.เมืองประจวบคีรีขันธ์ — แบบวิชาการ A4 แนวนอน
async function schemA(DATA, W, H, S) {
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
  const L = IN + 150, SEA = PX - 170, TOP = IN + 150, BOT = H - IN - 230;
  const lo0 = S.lo0, lo1 = S.lo1; const X = lo => L + 60 + (lo - lo0) / (lo1 - lo0) * (SEA - 80 - L - 60);
  const rows = S.systems, n = rows.length, gap = n > 1 ? (BOT - TOP) / (n - 1) : (BOT - TOP) / 2;
  rows.forEach((r, i) => r.y = n > 1 ? TOP + i * gap : (TOP + BOT) / 2);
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
  if (S.mtn) { c.save(); c.fillStyle = '#2E8757'; c.beginPath(); c.moveTo(L - 46, TOP - 50); c.quadraticCurveTo(L + 6, (TOP + BOT) / 2, L - 46, BOT + 40); c.lineTo(L - 62, BOT + 40); c.quadraticCurveTo(L - 12, (TOP + BOT) / 2, L - 62, TOP - 50); c.closePath(); c.fill(); c.restore();
  }
  // sea
  { const sx = SEA + 40; c.fillStyle = '#E6F1F8'; c.fillRect(sx, IN + 1, PX - sx, H - 2 * IN - 72); line(SEA + 4, IN + 1, SEA + 4, H - IN - 70, HYD, 3, [16, 9]);
    { const nx = sx + (PX - sx) / 2, ny = IN + 90; c.save(); c.beginPath(); c.moveTo(nx, ny - 44); c.lineTo(nx - 20, ny + 16); c.lineTo(nx, ny); c.closePath(); c.fillStyle = NAVY; c.fill(); c.beginPath(); c.moveTo(nx, ny - 44); c.lineTo(nx + 20, ny + 16); c.lineTo(nx, ny); c.closePath(); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = NAVY; c.lineWidth = 2.5; c.stroke(); c.restore();
      T('N', nx, ny + 50, { s: 30, w: 700, c: NAVY, a: 'center' }); T('ทิศเหนือ', nx, ny + 80, { s: 20, c: MUTE, a: 'center' }); T('โดยประมาณ', nx, ny + 106, { s: 20, c: MUTE, a: 'center' }); }
    T('อ่าวไทย', sx + (PX - sx) / 2, (TOP + BOT) / 2, { s: 52, w: 700, c: WTR, a: 'center', rot: Math.PI / 2, i: true }); }
  // longitude axis (approx.)
  { const yA = H - IN - 70; c.fillStyle = '#fff'; c.fillRect(IN + 1, yA, PX - IN - 1, 69); line(IN + 1, yA, PX, yA, INK, 1.5);
    const stp = (lo1 - lo0) > 0.45 ? 0.1 : 0.05; for (let lo = Math.ceil((lo0 + 0.01) / stp) * stp; lo <= lo1 - 0.01; lo += stp) { const x = X(lo); if (x < IN + 300) continue; line(x, yA, x, yA + 14, INK, 2); T(lo.toFixed(2) + '°E', x, yA + 42, { s: 24, c: MUTE, a: 'center' }); }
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

  // ---------- collision-aware text placement
  const BX = []; const hit = (b) => BX.some(o => !(b[2] < o[0] || b[0] > o[2] || b[3] < o[1] || b[1] > o[3]));
  const boxOf = (s, x, y, sz, w, a) => { const wd = tw(s, Math.max(sz, 24), w) + 8; const x0 = a === 'center' ? x - wd / 2 : a === 'right' ? x - wd : x; return [x0, y - sz * .95, x0 + wd, y + sz * .3]; };
  const occ = (b) => BX.push(b);
  const place = (items, cands) => { for (const dx of cands) { const bs = items.map(it => boxOf(it.s, it.x + dx, it.y, it.o.s, it.o.w || 400, it.o.a || 'center')); if (bs.every(b => !hit(b) && b[0] > L - 10 && b[2] < SEA - 20 && b[1] > IN + 8 && b[3] < H - IN - 76)) { bs.forEach(occ); items.forEach(it => T(it.s, it.x + dx, it.y, it.o)); return dx; } }
    const dx = cands[0]; items.forEach(it => { occ(boxOf(it.s, it.x + dx, it.y, it.o.s, it.o.w || 400, it.o.a || 'center')); T(it.s, it.x + dx, it.y, it.o); }); return dx; };
  const place2 = (opts) => { for (const items of opts) { const bs = items.map(it => boxOf(it.s, it.x, it.y, it.o.s, it.o.w || 400, it.o.a || 'center')); if (bs.every(b => !hit(b) && b[0] > L - 10 && b[2] < SEA - 20 && b[1] > IN + 8 && b[3] < H - IN - 76)) { bs.forEach(occ); items.forEach(it => T(it.s, it.x, it.y, it.o)); return true; } }
    const items = opts[0]; items.forEach(it => { occ(boxOf(it.s, it.x, it.y, it.o.s, it.o.w || 400, it.o.a || 'center')); T(it.s, it.x, it.y, it.o); }); return false; };
  const lblOpts = (nm, ln, a, b, y, sz) => { const o = [], w = b - a; [0, .2, -.2, .35, -.35, .1, -.1].forEach(f => { const m = (a + b) / 2 + f * w; o.push([{ s: nm, x: m, y: y - (sz > 28 ? 16 : 12), o: LBL(sz) }, { s: ln, x: m, y: y + (sz > 28 ? 36 : 30), o: SUB }]); });
    o.push([{ s: nm, x: a - 16, y: y - 2, o: Object.assign(LBL(sz), { a: 'right' }) }, { s: ln, x: a - 16, y: y + 28, o: Object.assign({}, SUB, { a: 'right' }) }]);
    o.push([{ s: nm + '  ' + ln, x: a - 16, y: y + 9, o: Object.assign(LBL(Math.min(sz, 26)), { a: 'right' }) }]);
    [-120, 120, -220, 220, -320, 320].forEach(d => { const m = (a + b) / 2 + d; o.push([{ s: nm, x: m, y: y - (sz > 28 ? 16 : 12), o: LBL(sz) }, { s: ln, x: m, y: y + (sz > 28 ? 36 : 30), o: SUB }]); }); return o; };
  const LBL = (s, sz) => ({ s: sz || 30, w: 600, c: WTR, a: 'center', halo: '#fff', hw: 8, i: true });
  const SUB = { s: 24, c: MUTE, a: 'center', halo: '#fff', hw: 6 };
  const spanC = (a, b) => { const w = b - a, r = []; [0, .2, -.2, .35, -.35, .1, -.1, .28, -.28].forEach(f => r.push(f * w)); [-120, 120, -220, 220, -320, 320, -440, -560].forEach(d => r.push(d)); return r; };
  const resA = (o, x, y) => { const kind = o.kind || (o.col === '#1F2933' ? 'm' : 's'); const id = reg(o, kind); triR(x, y, kind === 'm' ? 50 : 40, kind === 'm' ? NAVY : RED); occ([x - 30, y - 30, x + 34, y + 30]);
    const nm = o.n.replace('อ่างฯ ', '').replace('เขื่อน', 'เขื่อน');
    for (const [dx, dy] of [[0, 0], [0, -20], [0, 22]]) { const b1 = boxOf(id, x - 36, y + 9 + dy, 26, 700, 'right'), b2 = boxOf(nm, x - 36, y - 24 + dy, 24, 600, 'right'); if (!hit(b1) && !hit(b2) || dy === 22) { occ(b1); occ(b2); T(id, x - 36, y + 9 + dy, { s: 26, w: 700, c: TX, a: 'right', halo: '#fff', hw: 6 }); T(nm, x - 36, y - 24 + dy, { s: 24, w: 600, c: TX2, a: 'right', halo: '#fff', hw: 6 }); break; } } };
  const smallA = (o, x00, y, k) => { let x = x00; const kind = o.kind || 's'; const pref = [k % 2 ? 'down' : 'up', k % 2 ? 'up' : 'down'];
    let done = false;
    const tries = []; [62, 96].forEach(off => [0, 40, -40, 80, -80].forEach(sx => pref.forEach(side => tries.push([off, sx, side, 0]))));
    [62, 96, 130].forEach(off => [0, 30, -30, 60, -60, 100, -100, 150, -150].forEach(sx => pref.forEach(side => tries.push([off, sx, side, 1]))));
    for (const [off, sx, side, short] of tries) { if (done) break; const dir = side === 'down' ? 1 : -1, ty = y + dir * off; x = x00 + sx; const id = reg.peek(kind); const t = short ? id : id + ' ' + o.n.replace('อ่างฯ ', '');
      for (const al of ['left', 'right']) { const lx = al === 'left' ? x + 22 : x - 22; const b = boxOf(t, lx, ty + 9, 24, 600, al), tb = [x - 18, ty - 18, x + 18, ty + 18], cb = [x - 3, Math.min(ty, y) + 12, x + 3, Math.max(ty, y) - 12];
        if (!hit(b) && !hit(tb) && !hit(cb) && tb[1] > IN + 8 && b[3] < H - IN - 76 && b[2] < SEA - 10) { reg(o, kind); occ(b); occ(tb); occ(cb); const col = kind === 'm' ? NAVY : RED; line(x, ty - dir * 14, x, y + dir * 10, col, 2.5, [6, 5]); if (x !== x00) line(x00, y + dir * 10, x, y + dir * 10, col, 2.5, [6, 5]); triV(x, ty, kind === 'm' ? 40 : 32, col, dir > 0); T(t, lx, ty + 9, { s: 24, w: 700, c: TX, a: al, halo: '#fff', hw: 6 }); done = true; break; } } }
    if (!done) { x = x00; const ty = y - 62; const id = reg(o, kind); line(x, ty + 14, x, y - 10, RED, 2.5, [6, 5]); triV(x, ty, 32, kind === 'm' ? NAVY : RED, false); T(id + ' ' + o.n.replace('อ่างฯ ', ''), x + 22, ty + 9, { s: 24, w: 600, c: TX, a: 'left', halo: '#fff', hw: 6 }); } };
  reg.peek = (kind) => (kind === 'm' ? 'M' : 'S') + (REG.filter(x => x.kind === kind).length + 1);
  // pass 1: lines + fixed symbols
  rows.forEach(r => { const y = r.y, x1 = X(r.x0), x2 = r.toSea ? SEA : X(r.x1);
    if (r.toSea) { line(x1, y, SEA - 20, y, HYD, 7); head(SEA, y, 0, 16, HYD); bridge(SEA - 70, y); occ([SEA - 90, y - 30, SEA, y + 30]); }
    else { line(x1, y, x2, y, HYD, 6); cap(x2, y); occ([x2 - 12, y - 12, x2 + 12, y + 12]); }
    occ([x1, y - 5, x2, y + 5]);
    (r.trib || []).forEach(t => { const dir = t.side === 'up' ? -1 : 1, ty = y + dir * Math.max(70, Math.min(0.42 * gap, 95)), a = X(t.x0), b = X(t.xj); t.ty = ty;
      line(a, ty, b, ty, HYD2, 4); line(b, ty, b, y + (y > ty ? -14 : 14), HYD2, 4); head(b, y + (y > ty ? -6 : 6), y > ty ? Math.PI / 2 : -Math.PI / 2, 11, HYD2); occ([a, ty - 4, b, ty + 4]); occ([b - 4, Math.min(ty, y), b + 4, Math.max(ty, y)]); });
  });
  // pass 2: reservoirs at heads
  rows.forEach(r => { if (r.res) resA(r.res, X(r.x0) - 28, r.y); (r.trib || []).forEach(t => { if (t.res) resA(t.res, X(t.x0) - 24, t.ty); }); });
  // pass 3: labels
  rows.forEach(r => { const y = r.y, x1 = X(r.x0), x2 = r.toSea ? SEA - 110 : X(r.x1);
    if (r.toSea) {} 
    else if (r.endNote) place([{ s: r.endNote, x: X(r.x1) + 18, y: y + 9, o: { s: 22, w: 600, c: TX2, a: 'left', halo: '#fff', hw: 5 } }], [0, 0]);
    place2(lblOpts(r.n, r.li + ' กม.', x1, x2, y, 32));
    if (r.toSea) { const mb = boxOf('ปาก' + r.n, SEA - 90, y - 26, 24, 400, 'right'); if (!hit(mb)) { occ(mb); T('ปาก' + r.n, SEA - 90, y - 26, { s: 24, c: INK, a: 'right', halo: '#fff', hw: 6 }); } }
    (r.trib || []).forEach(t => { const a = X(t.x0), b = X(t.xj); place2(lblOpts(t.n, t.li + ' กม.', a, b, t.ty, 26)); });
  });
  // pass 4: small reservoirs along lines
  let kk = 0; (S.extra || []).forEach(o => reg(o, o.kind || 's')); rows.forEach(r => { (r.smalls || []).forEach(sm => smallA(sm, X(sm.x), r.y, kk++)); (r.trib || []).forEach(t => (t.smalls || []).forEach(sm => smallA(sm, X(sm.x), t.ty, kk++))); });

  // ---------- right panel
  let y = IN + 20; const x0 = PX + 30, pw = W - IN - x0 - 24;
  { const g = c.createLinearGradient(0, IN, 0, IN + 400); g.addColorStop(0, NAVY); g.addColorStop(1, NAVY2); c.fillStyle = g; c.fillRect(PX + 1, IN + 1, W - IN - PX - 2, 398); c.fillStyle = GOLD; c.fillRect(PX + 1, IN + 399, W - IN - PX - 2, 6); }
  if (DATA.logo) { const lg = new Image(); lg.src = DATA.logo; await lg.decode(); const lh = 120; c.save(); c.drawImage(lg, x0, y, lh * lg.naturalWidth / lg.naturalHeight, lh); c.restore(); }
  T('กรมชลประทาน', x0 + 140, y + 46, { s: 30, w: 700, c: '#fff' }); T('สำนักงานชลประทานที่ 14', x0 + 140, y + 82, { s: 26, c: SIDEMU }); T('โครงการชลประทานประจวบคีรีขันธ์', x0 + 140, y + 114, { s: 26, c: SIDEMU });
  y += 150; line(x0, y, x0 + pw, y, 'rgba(216,228,239,.25)', 1.5); y += 62;
  T(S.title, x0, y, { s: 46, w: 700, c: '#fff' }); y += 46;
  T(S.titleEn, x0, y, { s: 26, c: GOLD, i: true }); y += 40;
  T(S.sub || 'แผนผังโครงข่ายทางน้ำและแหล่งเก็บกักน้ำ จ.ประจวบคีรีขันธ์', x0, y, { s: 26, c: SIDEINK }); y += 26;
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
  T(S.mNote || 'M = อ่างเก็บน้ำขนาดกลาง   S = อ่างเก็บน้ำขนาดเล็ก', x0, y, { s: 22, c: MUTE }); y += 34;
  // notes
  T('หมายเหตุ', x0, y + 14, { s: 28, w: 700, c: NAVY }); y += 20;
  S.notes.forEach((t, i) => { const words = t; T((i + 1) + '. ' + words, x0, y + 30 + i * 32, { s: 22, c: INK }); });
  y += 30 + S.notes.length * 32;
  // location map
  { const tbY0 = H - IN - 190, top = y + 18; line(x0, top - 14, x0 + pw, top - 14, INK, 1.5);
    T('แผนที่แสดงที่ตั้ง', x0, top + 26, { s: 28, w: 700, c: NAVY });
    const bx = x0, by = top + 42, bh = tbY0 - 24 - by; let bw = 300;
    const LB = S.locBox || [10.85, 13.05, 99.55], la0 = LB[0], la1 = LB[1], lc = Math.cos(12 * Math.PI / 180); let sc = bh / (la1 - la0); if (LB[3]) { sc = Math.min(sc, 430 / (LB[3] * lc)); bw = LB[3] * sc * lc; } const lo0 = LB[2] - bw / 2 / (sc * lc);
    const PXm = lo => bx + (lo - lo0) * sc * lc, PYm = la => by + bh / 2 - (la - (la0 + la1) / 2) * sc;
    c.save(); c.beginPath(); c.rect(bx, by, bw, bh); c.clip(); c.fillStyle = '#DCEBF5'; c.fillRect(bx, by, bw, bh); c.fillStyle = '#F6F7F9'; c.fillRect(bx, by, PXm(99.9) - bx, bh);
    const poly = (ring) => { c.beginPath(); ring.forEach((p, i) => i ? c.lineTo(PXm(p[0]), PYm(p[1])) : c.moveTo(PXm(p[0]), PYm(p[1]))); c.closePath(); };
    poly(DATA.sea); c.fillStyle = '#DCEBF5'; c.fill();
    DATA.amp.forEach(a => { const me = a.n === S.ampName, pv = a.p === '77'; a.r.forEach(rg => { poly(rg); c.fillStyle = me ? (S.hiRings ? '#FFFFFF' : GOLD) : pv ? '#FFFFFF' : '#E4E9EE'; c.fill(); c.strokeStyle = pv ? '#7F93A6' : '#C3CDD6'; c.lineWidth = pv ? 1.4 : 1; c.stroke(); }); });
    DATA.amp.filter(a => a.n === S.ampName).forEach(a => a.r.forEach(rg => { poly(rg); c.strokeStyle = NAVY; c.lineWidth = S.hiRings ? 1.6 : 3; c.stroke(); }));
    (S.ampTam || []).forEach(o => o.r.forEach(rg => { poly(rg); c.fillStyle = '#F3E2B3'; c.fill(); c.strokeStyle = '#B9A06A'; c.lineWidth = 1.2; c.stroke(); }));
    (S.hiRings || []).forEach(rg => { poly(rg); c.fillStyle = GOLD; c.fill(); c.strokeStyle = NAVY; c.lineWidth = 2.5; c.stroke(); });
    (S.ampTam || []).forEach(o => { let sx = 0, sy = 0, n = 0; o.r.forEach(rg => rg.forEach(p => { sx += p[0]; sy += p[1]; n++; })); T(o.t, PXm(sx / n), PYm(sy / n) + 6, { s: 18, w: o.t === S.tamName ? 700 : 600, c: o.t === S.tamName ? '#fff' : TX2, a: 'center', halo: o.t === S.tamName ? NAVY : '#fff', hw: 4 }); });
    c.restore(); c.strokeStyle = INK; c.lineWidth = 1.5; c.strokeRect(bx, by, bw, bh);
    T('อ่าวไทย', bx + bw - 40, by + bh * .55, { s: 22, c: WTR, a: 'center', i: true, rot: Math.PI / 2 });
    T('เมียนมา', bx + 30, by + bh * .62, { s: 22, c: MUTE, a: 'center', rot: -Math.PI / 2 });
    // north arrow
    { const nx = bx + bw - 34, ny = by + 50; c.save(); c.beginPath(); c.moveTo(nx, ny - 30); c.lineTo(nx - 13, ny + 10); c.lineTo(nx, ny); c.closePath(); c.fillStyle = NAVY; c.fill(); c.beginPath(); c.moveTo(nx, ny - 30); c.lineTo(nx + 13, ny + 10); c.lineTo(nx, ny); c.closePath(); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = NAVY; c.lineWidth = 2; c.stroke(); c.restore(); T('N', nx, ny + 34, { s: 22, w: 700, c: NAVY, a: 'center' }); }
    // legend + facts
    const kx = bx + bw + 30; let ky = by + 34;
    T('จังหวัดประจวบคีรีขันธ์', kx, ky, { s: 25, w: 700, c: TX }); ky += 44;
    (S.hiRings ? [[GOLD, 'ต.' + S.tamName, 'พื้นที่ของผังน้ำแผ่นนี้'], ['#F3E2B3', 'อ.' + S.ampName, '']] : [[GOLD, 'อ.' + S.ampName, 'พื้นที่ของผังน้ำแผ่นนี้'], ['#FFFFFF', 'อำเภออื่นใน จ.ประจวบฯ', '7 อำเภอ']]).concat([['#E4E9EE', 'จังหวัดข้างเคียง', 'เพชรบุรี · ชุมพร'], ['#DCEBF5', 'อ่าวไทย', '']]).forEach(([cl, t, t2]) => { c.fillStyle = cl; c.fillRect(kx, ky - 22, 40, 26); c.strokeStyle = '#7F93A6'; c.lineWidth = 1.4; c.strokeRect(kx, ky - 22, 40, 26); T(t, kx + 54, ky, { s: 22, w: 600, c: TX }); if (t2) T(t2, kx + 54, ky + 28, { s: 20, c: MUTE }); ky += t2 ? 62 : 44; });
  }
  // title block bottom
  const tbY = H - IN - 190; line(x0 - 30, tbY, W - IN, tbY, INK, 1.5);
  const tb = [['แหล่งข้อมูล', S.src], ['ระบบพิกัด', 'WGS 84 · ผังแบบแผนภาพ ไม่ใช้มาตราส่วน'], ['จัดทำ', S.made], ['แผ่นที่', '1/1 · ฉบับปรับปรุง ' + S.dateM]];
  tb.forEach(([k, v], i) => { T(k, x0, tbY + 40 + i * 38, { s: 22, w: 700, c: MUTE }); T(v, x0 + 150, tbY + 40 + i * 38, { s: 22 }); });
  return REG.map(r => r.id + ' ' + r.n);
}
