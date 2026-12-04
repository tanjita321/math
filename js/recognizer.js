/* 手寫辨識：$P 點雲辨識法（Vatavu, Anthony & Wobbrock 2012）
 * 辨識 0-9 與 + - × ÷ = 。內建一組標準字形，另外會加入孩子自己的筆跡樣本（教電腦認字），
 * 樣本越多越準。全部在平板上計算，不需要網路。
 */
(function () {
  const N = 32;

  function resample(pts, n) {
    if (pts.length === 1) return Array.from({ length: n }, () => ({ ...pts[0] }));
    let len = 0;
    for (let i = 1; i < pts.length; i++) if (pts[i].id === pts[i - 1].id) len += dist(pts[i - 1], pts[i]);
    const I = len / (n - 1);
    if (I === 0) return Array.from({ length: n }, (_, k) => ({ ...pts[Math.min(k, pts.length - 1)] }));
    let D = 0;
    const src = pts.map(p => ({ ...p }));
    const out = [{ ...src[0] }];
    for (let i = 1; i < src.length; i++) {
      if (src[i].id !== src[i - 1].id) continue;
      const d = dist(src[i - 1], src[i]);
      if (D + d >= I && d > 0) {
        const t = (I - D) / d;
        const q = { x: src[i - 1].x + t * (src[i].x - src[i - 1].x), y: src[i - 1].y + t * (src[i].y - src[i - 1].y), id: src[i].id };
        out.push(q);
        src.splice(i, 0, q);
        D = 0;
      } else D += d;
    }
    while (out.length < n) out.push({ ...src[src.length - 1] });
    return out.slice(0, n);
  }
  function dist(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }
  function scale(pts) {
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const p of pts) { minX = Math.min(minX, p.x); minY = Math.min(minY, p.y); maxX = Math.max(maxX, p.x); maxY = Math.max(maxY, p.y); }
    const s = Math.max(maxX - minX, maxY - minY) || 1;
    return pts.map(p => ({ x: (p.x - minX) / s, y: (p.y - minY) / s, id: p.id }));
  }
  function translate(pts) {
    let cx = 0, cy = 0;
    for (const p of pts) { cx += p.x; cy += p.y; }
    cx /= pts.length; cy /= pts.length;
    return pts.map(p => ({ x: p.x - cx, y: p.y - cy, id: p.id }));
  }
  function strokesToPoints(strokes) {
    const pts = [];
    strokes.forEach((s, i) => s.forEach(p => pts.push({ x: p.x, y: p.y, id: i })));
    return pts;
  }
  function normalize(strokes) { return translate(scale(resample(strokesToPoints(strokes), N))); }
  function cloudDistance(a, b, start) {
    const matched = new Array(a.length).fill(false);
    let sum = 0, i = start;
    do {
      let idx = -1, min = Infinity;
      for (let j = 0; j < matched.length; j++) {
        if (matched[j]) continue;
        const d = dist(a[i], b[j]);
        if (d < min) { min = d; idx = j; }
      }
      matched[idx] = true;
      const w = 1 - ((i - start + a.length) % a.length) / a.length;
      sum += w * min;
      i = (i + 1) % a.length;
    } while (i !== start);
    return sum;
  }
  function greedy(a, b) {
    const step = Math.floor(Math.pow(a.length, 0.5));
    let min = Infinity;
    for (let i = 0; i < a.length; i += step) min = Math.min(min, cloudDistance(a, b, i), cloudDistance(b, a, i));
    return min;
  }

  // ---- 內建字形（0~100 方格，y 向下）----
  function ellipse(cx, cy, rx, ry, from = -90, sweep = -370) {
    const pts = [];
    for (let k = 0; k <= 36; k++) { const t = (from + sweep * k / 36) * Math.PI / 180; pts.push([cx + rx * Math.cos(t), cy + ry * Math.sin(t)]); }
    return pts;
  }
  const P = arr => arr.map(([x, y]) => ({ x, y }));
  const RAW = {
    '0': [[ellipse(50, 50, 28, 45)], [ellipse(50, 50, 40, 45)], [ellipse(50, 50, 18, 45, -80, -380)]],
    '1': [[[[50, 5], [50, 95]]], [[[30, 25], [55, 5], [55, 95]]], [[[30, 25], [55, 5], [55, 95]], [[30, 95], [80, 95]]], [[[45, 5], [52, 95]]]],
    '2': [[[[20, 28], [32, 10], [52, 5], [72, 13], [78, 32], [68, 52], [20, 95], [85, 95]]],
          [[[18, 20], [50, 5], [80, 20], [80, 38], [18, 95], [85, 95]]],
          [[[22, 30], [40, 8], [65, 8], [75, 30], [55, 60], [25, 90], [40, 82], [60, 90], [85, 92]]]],
    '3': [[[[20, 15], [45, 4], [70, 12], [75, 30], [60, 45], [40, 48], [60, 52], [78, 66], [76, 86], [50, 96], [20, 88]]],
          [[[20, 8], [80, 8], [45, 45], [72, 58], [76, 82], [50, 96], [20, 88]]],
          [[[25, 20], [50, 5], [72, 22], [48, 48], [75, 70], [50, 95], [25, 82]]]],
    '4': [[[[60, 5], [15, 65], [88, 65]], [[66, 32], [66, 96]]],
          [[[25, 5], [18, 60], [82, 60]], [[66, 5], [66, 96]]],
          [[[70, 96], [70, 5], [15, 65], [88, 65]]],
          [[[30, 5], [20, 55], [80, 55], [70, 5], [70, 96]]],
          [[[45, 5], [18, 62], [82, 62]], [[60, 28], [60, 96]]],
          [[[30, 5], [24, 58], [82, 58]], [[68, 8], [68, 96]]]],
    '5': [[[[72, 5], [28, 5], [22, 45], [45, 38], [70, 48], [76, 70], [62, 92], [32, 96], [15, 85]]],
          [[[28, 5], [22, 45], [45, 38], [70, 48], [76, 70], [62, 92], [32, 96], [15, 85]], [[28, 5], [76, 5]]],
          [[[25, 5], [25, 45], [70, 45], [75, 75], [55, 95], [20, 90]], [[25, 5], [75, 5]]]],
    '6': [[[[70, 5], [40, 25], [22, 55], [25, 85], [50, 96], [72, 83], [72, 60], [50, 50], [25, 62]]],
          [[[60, 5], [30, 50], [28, 80], [48, 96], [70, 82], [65, 60], [42, 58], [30, 70]]]],
    '7': [[[[15, 8], [85, 8], [40, 96]]], [[[15, 8], [85, 8], [45, 96]], [[35, 50], [75, 50]]],
          [[[15, 15], [15, 8], [85, 8], [60, 45], [50, 96]]]],
    '8': [[[[70, 15], [50, 4], [28, 15], [30, 35], [50, 48], [72, 62], [75, 85], [50, 96], [25, 85], [28, 62], [50, 48], [70, 35], [70, 15]]],
          [ellipse(50, 26, 20, 22, 90, 360), ellipse(50, 72, 25, 24, -90, 360)],
          [[[65, 10], [35, 10], [35, 40], [65, 60], [65, 92], [35, 92], [35, 60], [65, 40], [65, 10]]]],
    '9': [[[[70, 25], [50, 8], [30, 20], [34, 42], [58, 44], [70, 25], [68, 96]]],
          [ellipse(48, 28, 22, 22, 0, 360), [[70, 28], [68, 96]]],
          [[[75, 25], [55, 6], [30, 12], [25, 35], [45, 48], [72, 35], [75, 20], [72, 60], [65, 96]]],
          [[[72, 15], [50, 5], [28, 18], [32, 42], [55, 45], [72, 30]], [[72, 10], [72, 96]]],
          [[[72, 20], [50, 5], [28, 20], [35, 45], [60, 42], [72, 20], [72, 96]]]],
    '+': [[[[50, 15], [50, 85]], [[15, 50], [85, 50]]], [[[15, 50], [85, 50]], [[50, 15], [50, 85]]]],
    '-': [[[[10, 50], [90, 50]]], [[[10, 52], [90, 48]]]],
    '=': [[[[15, 35], [85, 35]], [[15, 65], [85, 65]]], [[[15, 40], [85, 38]], [[15, 62], [85, 64]]]],
    '×': [[[[20, 20], [80, 80]], [[80, 20], [20, 80]]], [[[80, 20], [20, 80]], [[20, 20], [80, 80]]],
          [[[25, 15], [75, 85]], [[75, 15], [25, 85]]]],
    // ÷ 的兩個點在點雲裡幾乎沒有長度，主要靠下面 divideSign() 判斷；這組字形是給把點畫成短線的寫法
    '÷': [[[[45, 15], [55, 15]], [[10, 50], [90, 50]], [[45, 85], [55, 85]]]],
  };
  const DEFAULTS = [];
  for (const [name, variants] of Object.entries(RAW)) {
    for (const v of variants) DEFAULTS.push({ name, n: v.length, pts: normalize(v.map(P)) });
  }

  let personal = []; // {name, pts}
  function setPersonal(tpls) {
    personal = [];
    for (const [name, list] of Object.entries(tpls || {})) {
      for (const strokes of list) { try { personal.push({ name, n: strokes.length, pts: normalize(strokes), mine: true }); } catch (e) { } }
    }
  }

  // 依水平位置把筆畫分成一個一個字
  function segment(strokes) {
    const ss = strokes.filter(s => s.length).map(s => {
      let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
      for (const p of s) { minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x); minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y); }
      return { s, minX, maxX, minY, maxY };
    });
    if (!ss.length) return [];
    let H = 0;
    for (const b of ss) H = Math.max(H, b.maxY - b.minY);
    const tol = Math.max(8, H * 0.12);
    ss.sort((a, b) => a.minX - b.minX);
    const groups = [];
    for (const b of ss) {
      let best = null, bestOv = -Infinity;
      for (const g of groups) {
        const ov = Math.min(g.maxX, b.maxX) - Math.max(g.minX, b.minX);
        const narrow = Math.min(g.maxX - g.minX, b.maxX - b.minX);
        const ok = narrow < tol ? ov > -tol * 0.5 : ov >= narrow * 0.3;
        if (ok && ov > bestOv) { best = g; bestOv = ov; }
      }
      if (best) { best.strokes.push(b.s); best.minX = Math.min(best.minX, b.minX); best.maxX = Math.max(best.maxX, b.maxX); best.minY = Math.min(best.minY, b.minY); best.maxY = Math.max(best.maxY, b.maxY); }
      else groups.push({ strokes: [b.s], minX: b.minX, maxX: b.maxX, minY: b.minY, maxY: b.maxY });
    }
    groups.sort((a, b) => a.minX - b.minX);
    return groups;
  }

  function classify(strokes, charset) {
    const pts = normalize(strokes);
    let best = null, bestD = Infinity;
    for (const t of personal.concat(DEFAULTS)) {
      if (!charset.includes(t.name)) continue;
      // 筆畫數不同稍微扣分；自己的筆跡樣本稍微加分
      let d = greedy(pts, t.pts) * (1 + 0.12 * Math.min(2, Math.abs(t.n - strokes.length)));
      if (t.mine) d *= 0.92;
      if (d < bestD) { bestD = d; best = t.name; }
    }
    return { ch: best, score: bestD };
  }

  // ---- 符號的幾何判斷（比點雲穩定，尤其是 × 和 +、÷ 和 -）----
  function info(s) {
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity, len = 0;
    s.forEach((p, i) => {
      minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x); minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y);
      if (i) len += dist(s[i - 1], p);
    });
    const a = s[0], b = s[s.length - 1];
    const chord = dist(a, b);
    let ang = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI;
    ang = ((ang % 180) + 180) % 180; // 0~180，跟筆畫方向無關
    return { a, b, len, chord, ang, w: maxX - minX, h: maxY - minY, size: Math.max(maxX - minX, maxY - minY), cx: (minX + maxX) / 2, cy: (minY + maxY) / 2, minX, maxX };
  }
  // 兩條線段的交點分別落在各自的第幾成（0~1），不相交回傳 null
  function crossAt(p, q) {
    const rx = p.b.x - p.a.x, ry = p.b.y - p.a.y, sx = q.b.x - q.a.x, sy = q.b.y - q.a.y;
    const den = rx * sy - ry * sx;
    if (Math.abs(den) < 1e-9) return null;
    const t = ((q.a.x - p.a.x) * sy - (q.a.y - p.a.y) * sx) / den;
    const u = ((q.a.x - p.a.x) * ry - (q.a.y - p.a.y) * rx) / den;
    return { t, u };
  }
  // 兩筆直線交叉：回傳 '+' 或 '×'；不像就回傳 null
  function crossSign(strokes) {
    if (strokes.length !== 2) return null;
    const [p, q] = strokes.map(info);
    const straight = x => x.len > 0 && x.chord / x.len > 0.8;
    if (!straight(p) || !straight(q)) return null;
    if (Math.min(p.chord, q.chord) < Math.max(p.chord, q.chord) * 0.35) return null;
    const c = crossAt(p, q);
    if (!c || c.t < 0.12 || c.t > 0.88 || c.u < 0.12 || c.u > 0.88) return null;
    let diff = Math.abs(p.ang - q.ang); diff = Math.min(diff, 180 - diff);
    if (diff < 50) return null;
    const dev = (a, targets) => Math.min(...targets.map(t => { const d = Math.abs(a - t); return Math.min(d, 180 - d); }));
    const axis = dev(p.ang, [0, 90]) + dev(q.ang, [0, 90]);
    const diag = dev(p.ang, [45, 135]) + dev(q.ang, [45, 135]);
    return diag < axis ? '×' : '+';
  }
  // 一條橫線 + 上下各一個點：÷
  function divideSign(strokes) {
    if (strokes.length !== 3) return null;
    const ii = strokes.map(info);
    const k = ii.reduce((m, x, i) => (x.w > ii[m].w ? i : m), 0);
    const line = ii[k], dots = ii.filter((_, i) => i !== k);
    if (!(line.w > 0 && line.h < line.w * 0.35)) return null;
    const ly = (line.a.y + line.b.y) / 2;
    const margin = line.w * 0.15;
    for (const d of dots) {
      if (d.size > line.w * 0.45) return null;
      if (d.cx < line.minX - margin || d.cx > line.maxX + margin) return null;
    }
    const up = dots.filter(d => d.cy < ly).length;
    return up === 1 ? '÷' : null;
  }

  // 辨識整串：回傳文字（例如 "12" 或 "3+4=7"）
  function recognize(strokes, charset = '0123456789') {
    const groups = segment(strokes);
    let H = 0;
    for (const g of groups) H = Math.max(H, g.maxY - g.minY);
    let text = '';
    for (const g of groups) {
      const w = g.maxX - g.minX, h = g.maxY - g.minY;
      // 很扁的單一筆畫：在算式裡是減號
      if (charset.includes('-') && g.strokes.length === 1 && h < w * 0.35 && h < H * 0.4) { text += '-'; continue; }
      if (charset.includes('=') && g.strokes.length === 2 && h < w * 0.9 && h < H * 0.7) {
        const flat = g.strokes.every(s => { const ys = s.map(p => p.y), xs = s.map(p => p.x); return (Math.max(...ys) - Math.min(...ys)) < (Math.max(...xs) - Math.min(...xs)) * 0.4; });
        if (flat) { text += '='; continue; }
      }
      if (charset.includes('÷')) {
        const d = divideSign(g.strokes);
        if (d) { text += d; continue; }
      }
      if (charset.includes('×')) {
        const c = crossSign(g.strokes);
        if (c && charset.includes(c)) { text += c; continue; }
      }
      let cs = charset;
      if (charset.includes('-') && !(g.strokes.length === 1 && h < w * 0.35)) cs = cs.replace('-', '');
      // × 至少兩筆、÷ 至少三筆，避免把一筆寫完的數字認成符號
      if (g.strokes.length < 2) cs = cs.replace('×', '');
      if (g.strokes.length < 3) cs = cs.replace('÷', '');
      const r = classify(g.strokes, cs);
      if (r.ch) text += r.ch;
    }
    return { text, groups };
  }

  window.HandRec = { recognize, segment, setPersonal, normalize };
})();
