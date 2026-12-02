/* 題目圖示、手寫畫布、語音朗讀、音效 */
(function () {
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  function clockSVG(h, m, size = 130) {
    h = +h; m = +m;
    let s = `<svg class="clock" width="${size}" height="${size}" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="#fff" stroke="#555" stroke-width="3"/>`;
    for (let i = 1; i <= 12; i++) {
      const t = (i * 30 - 90) * Math.PI / 180;
      s += `<text x="${50 + 36 * Math.cos(t)}" y="${50 + 36 * Math.sin(t) + 4.5}" font-size="12" text-anchor="middle" fill="#333" font-weight="700">${i}</text>`;
    }
    for (let i = 0; i < 60; i++) {
      const t = (i * 6) * Math.PI / 180, r1 = i % 5 ? 44 : 42;
      s += `<line x1="${50 + r1 * Math.cos(t)}" y1="${50 + r1 * Math.sin(t)}" x2="${50 + 46 * Math.cos(t)}" y2="${50 + 46 * Math.sin(t)}" stroke="#999" stroke-width="${i % 5 ? .6 : 1.4}"/>`;
    }
    const ha = ((h % 12) * 30 + m * 0.5 - 90) * Math.PI / 180, ma = (m * 6 - 90) * Math.PI / 180;
    s += `<line x1="50" y1="50" x2="${50 + 22 * Math.cos(ha)}" y2="${50 + 22 * Math.sin(ha)}" stroke="#e8710a" stroke-width="5" stroke-linecap="round"/>`;
    s += `<line x1="50" y1="50" x2="${50 + 34 * Math.cos(ma)}" y2="${50 + 34 * Math.sin(ma)}" stroke="#1a73e8" stroke-width="3" stroke-linecap="round"/>`;
    s += `<circle cx="50" cy="50" r="3.5" fill="#333"/></svg>`;
    return s;
  }
  function shapeSVG(k, size = 80) {
    const c = { triangle: '#f28b82', circle: '#8ab4f8', square: '#81c995', rect: '#fdd663' }[k] || '#ccc';
    const inner = {
      triangle: `<polygon points="50,8 94,88 6,88" fill="${c}" stroke="#555" stroke-width="3"/>`,
      circle: `<circle cx="50" cy="50" r="42" fill="${c}" stroke="#555" stroke-width="3"/>`,
      square: `<rect x="12" y="12" width="76" height="76" fill="${c}" stroke="#555" stroke-width="3"/>`,
      rect: `<rect x="4" y="26" width="92" height="48" fill="${c}" stroke="#555" stroke-width="3"/>`,
    }[k] || '';
    return `<svg class="shape" width="${size}" height="${size}" viewBox="0 0 100 100">${inner}</svg>`;
  }
  function barSVG(len, color) {
    const u = 26, w = len * u + 30;
    return `<svg class="bar" width="${w}" height="34" viewBox="0 0 ${w} 34"><line x1="2" y1="0" x2="2" y2="34" stroke="#999" stroke-dasharray="3 3"/><rect x="2" y="7" width="${len * u}" height="20" rx="4" fill="${esc(color)}" stroke="#555" stroke-width="1.5"/><polygon points="${len * u + 2},7 ${len * u + 26},17 ${len * u + 2},27" fill="#f7d7a8" stroke="#555" stroke-width="1.5"/></svg>`;
  }
  function measureSVG(n) {
    const u = 34, w = n * u + 40;
    let s = `<svg class="measure" width="${w}" height="70" viewBox="0 0 ${w} 70">`;
    s += `<rect x="2" y="6" width="${n * u - 18}" height="18" rx="3" fill="#fdd663" stroke="#555"/><polygon points="${n * u - 16},6 ${n * u + 2},15 ${n * u - 16},24" fill="#f7d7a8" stroke="#555"/>`;
    for (let i = 0; i < n; i++) s += `<rect x="${2 + i * u + 2}" y="38" width="${u - 4}" height="16" rx="8" fill="none" stroke="#5f6368" stroke-width="2.5"/><rect x="${2 + i * u + 7}" y="42" width="${u - 14}" height="8" rx="4" fill="none" stroke="#5f6368" stroke-width="2"/>`;
    return s + '</svg>';
  }
  function tensSVG(t, o) {
    t = +t; o = +o;
    const W = t * 34 + o * 26 + 10;
    let s = `<svg class="tens" width="${W}" height="190" viewBox="0 0 ${W} 190">`;
    for (let i = 0; i < t; i++) for (let j = 0; j < 10; j++) s += `<rect x="${4 + i * 34}" y="${4 + j * 18}" width="24" height="17" fill="#8ab4f8" stroke="#1a73e8"/>`;
    for (let k = 0; k < o; k++) s += `<rect x="${4 + t * 34 + k * 26}" y="${166}" width="20" height="17" fill="#f28b82" stroke="#c5221f"/>`;
    return s + '</svg>';
  }
  function pics(e, n) {
    n = +n;
    let s = '<span class="pics">';
    for (let i = 0; i < n; i++) s += `<span class="pic">${esc(e)}</span>` + ((i + 1) % 5 === 0 && i + 1 < n ? '<span class="gap"></span>' : '');
    return s + '</span>';
  }

  /* ---------- 注音：國字右邊直排注音（課本樣式）。字典在 data/zhuyin.js ---------- */
  const zy = { on: false };
  let ZD = null;
  function zyDict() {
    if (ZD) return ZD;
    ZD = {};
    if (window.ZHUYIN) ZHUYIN.chars.split(' ').forEach(t => { const c = Array.from(t)[0]; ZD[c] = t.slice(c.length); });
    return ZD;
  }
  const isHan = c => /[\u4e00-\u9fff]/.test(c);
  function zyCell(c, r) {
    if (c === '\n') return '<br>';
    if (!r || !isHan(c)) return esc(c);
    const neutral = r[0] === '˙';
    const body = neutral ? r.slice(1) : r;
    const tone = /[ˊˇˋ]$/.test(body) ? body.slice(-1) : '';
    const syms = Array.from(tone ? body.slice(0, -1) : body);
    return `<span class="zy"><span class="zc">${c}</span><span class="zp">${neutral ? '<i class="zn">˙</i>' : ''}<span class="zs">${syms.map(x => `<b>${x}</b>`).join('')}${tone ? `<i class="zt">${tone}</i>` : ''}</span></span></span>`;
  }
  // 把一段文字加上注音（破音字依 phrases 詞語判斷，最長的詞優先）
  // 聲調：1～4；輕聲字用它原本的聲調（變調要看原調）
  const BASE = { '個': 4, '子': 3, '了': 3, '的': 1, '著': 2, '麼': 2, '嗎': 1, '們': 2 };
  function toneOf(c, r) {
    if (!r) return 0;
    if (r[0] === '˙') return BASE[c] || 1;
    return { 'ˊ': 2, 'ˇ': 3, 'ˋ': 4 }[r.slice(-1)] || 1;
  }
  // 讀音：先查詞語（破音字、輕聲），再查單字；最後處理「一」「不」的變調
  function zyReadings(cs) {
    const D = zyDict(), P = (window.ZHUYIN && ZHUYIN.phrases) || {};
    const rd = new Array(cs.length);
    for (let i = 0; i < cs.length;) {
      let used = 0;
      for (let L = Math.min(4, cs.length - i); L >= 2 && !used; L--) {
        const w = cs.slice(i, i + L).join('');
        if (P[w]) { const rs = P[w].split(' '); for (let k = 0; k < L; k++) rd[i + k] = rs[k] || D[cs[i + k]]; used = L; }
      }
      if (!used) { rd[i] = D[cs[i]]; used = 1; }
      i += used;
    }
    const base = rd.slice();
    for (let i = 0; i < cs.length; i++) {
      const next = cs[i + 1], prev = cs[i - 1];
      const nt = next && isHan(next) ? toneOf(next, base[i + 1]) : 0;
      if (cs[i] === '一') {
        // 單獨唸、在詞尾、序數、數字裡（第一、十一、4個一、一年級）唸本調 ㄧ
        if (!nt || prev === '第' || prev === '十' || next === '十' || prev === '個' || (next === '年' && cs[i + 2] === '級')) rd[i] = 'ㄧ';
        else rd[i] = nt === 4 ? 'ㄧˊ' : 'ㄧˋ';   // 後面是四聲唸二聲，其他唸四聲
      } else if (cs[i] === '不') {
        rd[i] = nt === 4 ? 'ㄅㄨˊ' : 'ㄅㄨˋ';
      }
    }
    return rd;
  }
  // 把一段文字加上注音
  function zyText(text) {
    const cs = Array.from(String(text)), rd = zyReadings(cs);
    return cs.map((c, i) => zyCell(c, rd[i])).join('');
  }
  // 純文字轉 HTML：有開注音就加注音
  const txt = p => zy.on ? zyText(p) : esc(p).replace(/\n/g, '<br>');

  // 把題目裡的 {{...}} 轉成圖；blankFn 用來產生填空格
  function rich(text, blankFn) {
    let bi = 0;
    const parts = String(text).split(/(\{\{[^}]*\}\}|\{\})/);
    return parts.map(p => {
      if (p === '{}') return blankFn ? blankFn(bi++) : '（　）';
      const m = p.match(/^\{\{([a-z]+):?(.*)\}\}$/);
      if (!m) return txt(p);
      const [, kind, arg] = m, a = arg.split(':');
      switch (kind) {
        case 'pics': return pics(a[0], a[1]);
        case 'clock': return clockSVG(a[0], a[1]);
        case 'bar': return `<div>${barSVG(+a[0], a[1] || '#8ab4f8')}</div>`;
        case 'shape': return shapeSVG(a[0]);
        case 'shapes': return '<div class="shapes">' + arg.split(',').map(k => shapeSVG(k, 56)).join('') + '</div>';
        case 'row': return `<div class="rowline"><span class="lr">${txt('左')}</span>` + arg.split(',').map(x => `<span class="pic">${esc(x)}</span>`).join('') + `<span class="lr">${txt('右')}</span></div>`;
        case 'tens': return `<div>${tensSVG(a[0], a[1])}</div>`;
        case 'measure': return `<div>${measureSVG(+a[0])}</div>`;
        default: return esc(p);
      }
    }).join('');
  }
  // 朗讀用的純文字
  function plain(text) {
    return String(text).replace(/\{\{[^}]*\}\}/g, '，').replace(/\{\}/g, '括號').replace(/\+/g, '加').replace(/(\d)\s*-\s*(\d)/g, '$1減$2').replace(/=/g, '等於').replace(/○/g, '圈圈').replace(/>/g, '大於').replace(/</g, '小於');
  }

  let voice = null;
  function pickVoice() {
    const vs = speechSynthesis.getVoices();
    voice = vs.find(v => /zh[-_]TW/i.test(v.lang)) || vs.find(v => /zh/i.test(v.lang)) || null;
  }
  if ('speechSynthesis' in window) { pickVoice(); speechSynthesis.onvoiceschanged = pickVoice; }
  function speak(text) {
    if (!('speechSynthesis' in window)) return;
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(plain(text));
    u.lang = 'zh-TW'; u.rate = 0.9;
    if (voice) u.voice = voice;
    speechSynthesis.speak(u);
  }

  let actx = null;
  function beep(ok) {
    try {
      actx = actx || new (window.AudioContext || window.webkitAudioContext)();
      const notes = ok ? [660, 880] : [300, 220];
      notes.forEach((f, i) => {
        const o = actx.createOscillator(), g = actx.createGain();
        o.frequency.value = f; o.type = 'sine';
        g.gain.setValueAtTime(0.18, actx.currentTime + i * 0.13);
        g.gain.exponentialRampToValueAtTime(0.001, actx.currentTime + i * 0.13 + 0.25);
        o.connect(g); g.connect(actx.destination);
        o.start(actx.currentTime + i * 0.13); o.stop(actx.currentTime + i * 0.13 + 0.26);
      });
    } catch (e) { }
  }

  /* 手寫畫布：支援手指、Apple Pencil / 觸控筆、滑鼠。偵測到觸控筆後會忽略手掌觸碰。 */
  class HandCanvas {
    constructor(canvas, opts = {}) {
      this.c = canvas; this.ctx = canvas.getContext('2d');
      this.strokes = []; this.cur = null; this.penSeen = false;
      this.onChange = opts.onChange || (() => { });
      this.lineWidth = opts.lineWidth || 5;
      this.guides = opts.guides !== false;
      const down = e => {
        if (e.pointerType === 'pen') this.penSeen = true;
        if (this.penSeen && e.pointerType === 'touch') return;
        if (this.cur) return;
        e.preventDefault();
        try { canvas.setPointerCapture(e.pointerId); } catch (_) { }
        this.pid = e.pointerId;
        this.cur = [this.pt(e)];
        this.strokes.push(this.cur);
        this.draw();
      };
      const move = e => {
        if (!this.cur || e.pointerId !== this.pid) return;
        e.preventDefault();
        const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [e];
        for (const ev of (evs.length ? evs : [e])) this.cur.push(this.pt(ev));
        this.drawTail();
      };
      const up = e => {
        if (!this.cur || e.pointerId !== this.pid) return;
        this.cur = null;
        clearTimeout(this.tmr);
        this.tmr = setTimeout(() => this.onChange(), 250);
      };
      canvas.addEventListener('pointerdown', down);
      canvas.addEventListener('pointermove', move);
      canvas.addEventListener('pointerup', up);
      canvas.addEventListener('pointercancel', up);
      canvas.addEventListener('touchstart', e => e.preventDefault(), { passive: false });
      canvas.addEventListener('touchmove', e => e.preventDefault(), { passive: false });
      this.ro = new ResizeObserver(() => this.resize());
      this.ro.observe(canvas);
      this.resize();
    }
    pt(e) { const r = this.c.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
    resize() {
      const r = this.c.getBoundingClientRect(), d = window.devicePixelRatio || 1;
      if (!r.width) return;
      this.c.width = Math.round(r.width * d); this.c.height = Math.round(r.height * d);
      this.ctx.setTransform(d, 0, 0, d, 0, 0);
      this.w = r.width; this.h = r.height;
      this.draw();
    }
    draw() {
      const x = this.ctx;
      x.clearRect(0, 0, this.w, this.h);
      if (this.guides) {
        x.strokeStyle = '#d7e3f4'; x.lineWidth = 1; x.setLineDash([6, 6]);
        x.beginPath(); x.moveTo(0, this.h / 2); x.lineTo(this.w, this.h / 2); x.stroke(); x.setLineDash([]);
      }
      for (const s of this.strokes) this.path(s);
    }
    path(s, from = 0) {
      const x = this.ctx;
      x.strokeStyle = '#1f2d5a'; x.lineWidth = this.lineWidth; x.lineCap = 'round'; x.lineJoin = 'round';
      x.beginPath();
      if (s.length === 1) { x.arc(s[0].x, s[0].y, this.lineWidth / 2, 0, 7); x.fillStyle = '#1f2d5a'; x.fill(); return; }
      x.moveTo(s[from].x, s[from].y);
      for (let i = from + 1; i < s.length; i++) x.lineTo(s[i].x, s[i].y);
      x.stroke();
    }
    drawTail() { const s = this.cur; this.path(s, Math.max(0, s.length - 6)); }
    undo() { this.strokes.pop(); this.draw(); this.onChange(); }
    clear() { this.strokes = []; this.draw(); this.onChange(); }
    isEmpty() { return !this.strokes.length; }
    toPNG() {
      const c = document.createElement('canvas'), s = Math.min(1, 700 / (this.w || 1));
      c.width = Math.round(this.w * s); c.height = Math.round(this.h * s);
      const x = c.getContext('2d');
      x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
      x.scale(s, s); x.strokeStyle = '#1f2d5a'; x.lineWidth = this.lineWidth; x.lineCap = 'round'; x.lineJoin = 'round';
      for (const st of this.strokes) { x.beginPath(); x.moveTo(st[0].x, st[0].y); st.forEach(p => x.lineTo(p.x, p.y)); if (st.length === 1) x.lineTo(st[0].x + .1, st[0].y); x.stroke(); }
      return c.toDataURL('image/png');
    }
    destroy() { this.ro.disconnect(); }
  }

  window.R = { esc, rich, zy, zyText, plain, speak, beep, clockSVG, shapeSVG, HandCanvas };
})();
