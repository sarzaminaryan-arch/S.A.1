/* ساخت ریل اینستاگرام در مرورگر گوشی — بدون سرور، بدون نصب برنامه.
 * عکس‌ها روی گوشی پردازش می‌شوند؛ خروجی یک فایل ویدیویی است که کاربر ذخیره می‌کند.
 * منطق حرکت و کراس‌فید با tools/instagram/ai_video/make_reel.py یکسان است.
 */
(() => {
  'use strict';

  const W = 1080, H = 1920, FPS = 30;
  const XFADE = 0.6;              // ثانیه کراس‌فید
  const FG_W = 1080, FG_H = 810;  // کادر عکس اصلی (۴:۳)
  const FG_Y = Math.round((H - FG_H) / 2) + 40;
  const CAP_Y = 1170;             // بالای جعبهٔ زیرنویس
  const PROG_Y = H - 60;
  const MIN_N = 3, MAX_N = 10, MIN_T = 15, MAX_T = 30;
  const BG_W = 270, BG_H = 480;   // اندازهٔ کوچک پس‌زمینهٔ تار (بزرگ‌نمایی می‌شود)

  const $ = (sel) => document.querySelector(sel);
  const els = {
    pick: $('#pick'), list: $('#list'), title: $('#title'), subtitle: $('#subtitle'),
    style: $('#style'), secs: $('#secs'), secsOut: $('#secsOut'), total: $('#total'),
    go: $('#go'), note: $('#note'), status: $('#status'), bar: $('#bar'),
    result: $('#result'), vid: $('#vid'), dl: $('#dl'),
  };

  let items = [];     // {file, url, img, caption}
  let fontsReady = false;

  /* ---------- مدت زمان ---------- */
  const totalSeconds = (n, s) => (n <= 0 ? 0 : n * s - (n - 1) * XFADE);

  function refresh() {
    const n = items.length;
    const s = parseFloat(els.secs.value);
    els.secsOut.textContent = s.toFixed(1) + ' ثانیه';
    const t = totalSeconds(n, s);
    els.total.textContent = n ? `مدت ریل: ${t.toFixed(1)} ثانیه` : 'هنوز عکسی انتخاب نشده';
    let msg = '';
    if (n < MIN_N) msg = `حداقل ${MIN_N} عکس لازم است.`;
    else if (n > MAX_N) msg = `حداکثر ${MAX_N} عکس مجاز است.`;
    else if (t < MIN_T) msg = `ریل کوتاه است. مدت هر عکس را بیشتر کنید (حداقل ${MIN_T} ثانیه).`;
    else if (t > MAX_T) msg = `ریل بلند است. مدت هر عکس را کمتر کنید (حداکثر ${MAX_T} ثانیه).`;
    els.note.textContent = msg;
    els.go.disabled = !!msg || n === 0;
  }

  /* ---------- انتخاب عکس ---------- */
  els.pick.addEventListener('change', async (e) => {
    const files = Array.from(e.target.files || []);
    for (const f of files) {
      if (items.length >= MAX_N) break;
      const url = URL.createObjectURL(f);
      const img = new Image();
      img.src = url;
      try { await img.decode(); } catch (_) { /* عکس خراب یا فرمت ناسازگار */ }
      items.push({ file: f, url, img, caption: '' });
    }
    e.target.value = '';
    renderList();
    refresh();
  });

  function renderList() {
    els.list.textContent = '';
    items.forEach((it, i) => {
      const li = document.createElement('li');
      li.className = 'item';

      const img = document.createElement('img');
      img.src = it.url;
      img.alt = '';
      li.appendChild(img);

      const box = document.createElement('div');
      const row = document.createElement('div');
      row.className = 'row';

      const num = document.createElement('span');
      num.className = 'num';
      num.textContent = `عکس ${i + 1}`;
      row.appendChild(num);

      const txt = document.createElement('input');
      txt.type = 'text';
      txt.placeholder = 'توضیح فارسی این عکس';
      txt.maxLength = 90;
      txt.value = it.caption;
      txt.addEventListener('input', () => { it.caption = txt.value; });
      row.appendChild(txt);
      box.appendChild(row);

      const tools = document.createElement('div');
      tools.className = 'row';
      tools.style.marginTop = '6px';
      tools.appendChild(miniBtn('▲', () => move(i, -1)));
      tools.appendChild(miniBtn('▼', () => move(i, 1)));
      tools.appendChild(miniBtn('حذف', () => remove(i), true));
      box.appendChild(tools);

      li.appendChild(box);
      els.list.appendChild(li);
    });
  }

  function miniBtn(label, onClick, danger) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'mini' + (danger ? ' del' : '');
    b.textContent = label;
    b.addEventListener('click', onClick);
    return b;
  }

  function move(i, dir) {
    const j = i + dir;
    if (j < 0 || j >= items.length) return;
    [items[i], items[j]] = [items[j], items[i]];
    renderList();
  }

  function remove(i) {
    URL.revokeObjectURL(items[i].url);
    items.splice(i, 1);
    renderList();
    refresh();
  }

  els.secs.addEventListener('input', refresh);

  /* ---------- فونت فارسی ---------- */
  async function loadFonts() {
    if (!('FontFace' in window)) return;
    try {
      const reg = new FontFace('VazirApp', 'url(../assets/fonts/Vazirmatn-Regular.woff)', { weight: '400' });
      const bold = new FontFace('VazirApp', 'url(../assets/fonts/Vazirmatn-Bold.woff)', { weight: '700' });
      const latin = new FontFace('VazirLatin', 'url(../assets/fonts/Vazirmatn-Latin-Bold.woff)', { weight: '700' });
      await Promise.all([reg.load(), bold.load(), latin.load()]);
      document.fonts.add(reg);
      document.fonts.add(bold);
      document.fonts.add(latin);
      fontsReady = true;
    } catch (_) {
      fontsReady = false; // در این صورت فونت سیستم استفاده می‌شود
    }
  }

  const FONT_BOLD = () => `700 %PX VazirApp, Tahoma, sans-serif`;
  const FONT_REG = () => `400 %PX VazirApp, Tahoma, sans-serif`;
  const fontOf = (tpl, px) => tpl.replace('%PX', px + 'px');

  /* ---------- کمک‌های متن و شکل ---------- */
  function wrap(g, text, maxW) {
    const words = text.split(/\s+/).filter(Boolean);
    const lines = [];
    let cur = '';
    for (const w of words) {
      const test = cur ? cur + ' ' + w : w;
      if (!cur || g.measureText(test).width <= maxW) cur = test;
      else { lines.push(cur); cur = w; }
    }
    if (cur) lines.push(cur);
    return lines;
  }

  function roundRect(g, x, y, w, h, r) {
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }

  const easeInOutSine = (p) => 0.5 * (1 - Math.cos(Math.PI * Math.min(1, Math.max(0, p))));

  /* ---------- آماده‌سازی اسلایدها ---------- */
  const scratch = document.createElement('canvas').getContext('2d');

  function makeBackground(img) {
    // پس‌زمینهٔ تار: کوچک‌سازی و بزرگ‌نمایی نرم
    const c = document.createElement('canvas');
    c.width = BG_W; c.height = BG_H;
    const g = c.getContext('2d');
    const iw = img.naturalWidth, ih = img.naturalHeight;
    const s = Math.max(BG_W / iw, BG_H / ih);
    const dw = iw * s, dh = ih * s;
    g.drawImage(img, (BG_W - dw) / 2, (BG_H - dh) / 2, dw, dh);
    g.fillStyle = 'rgba(0,0,0,0.55)';
    g.fillRect(0, 0, BG_W, BG_H);
    return c;
  }

  function captionLines(text) {
    const t = (text || '').trim();
    if (!t) return [];
    scratch.font = fontOf(FONT_BOLD(), 56);
    return wrap(scratch, t, 860).slice(0, 2);
  }

  function titleLines(text, px, maxW) {
    const t = (text || '').trim();
    if (!t) return [];
    scratch.font = fontOf(FONT_BOLD(), px);
    return wrap(scratch, t, maxW).slice(0, 2);
  }

  /* ---------- رسم یک فریم ---------- */
  function drawFg(g, img, style, p, idx) {
    const iw = img.naturalWidth, ih = img.naturalHeight;
    const e = easeInOutSine(p);
    // بزرگ‌ترین کادر ۴:۳ که در عکس جا می‌شود
    const baseW = Math.min(iw, ih * FG_W / FG_H);
    const baseH = baseW * FG_H / FG_W;
    let cropW, cropH, x, y;
    const x0 = (iw - baseW) / 2, y0 = (ih - baseH) / 2;

    if (style === 'pan') {
      const zoom = 1.14;
      cropW = baseW / zoom; cropH = baseH / zoom;
      const range = baseW - cropW;
      const dir = idx % 2 === 0 ? 1 : -1;
      x = x0 + range / 2 + (dir > 0 ? (e - 0.5) : (0.5 - e)) * range;
      y = y0 + (baseH - cropH) / 2;
    } else {
      const zoom = style === 'parallax' ? 1.16 - 0.14 * e : 1 + 0.10 * e;
      cropW = baseW / zoom; cropH = baseH / zoom;
      x = x0 + (baseW - cropW) / 2;
      y = y0 + (baseH - cropH) / 2;
    }
    x = Math.min(Math.max(x, 0), iw - cropW);
    y = Math.min(Math.max(y, 0), ih - cropH);
    g.drawImage(img, x, y, cropW, cropH, 0, FG_Y, FG_W, FG_H);
  }

  function drawCaption(g, lines, alpha, rise) {
    if (!lines.length) return;
    g.save();
    g.globalAlpha *= alpha;
    g.direction = 'rtl';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.font = fontOf(FONT_BOLD(), 56);
    const lh = 72, padX = 44, padY = 24;
    const wMax = Math.max(...lines.map((l) => g.measureText(l).width));
    const bw = Math.min(W - 80, wMax + padX * 2);
    const bh = lines.length * lh + padY * 2;
    const x = (W - bw) / 2, y = CAP_Y + rise;
    g.fillStyle = 'rgba(0,0,0,0.6)';
    roundRect(g, x, y, bw, bh, 24);
    g.fill();
    g.fillStyle = '#ffffff';
    lines.forEach((l, i) => g.fillText(l, W / 2, y + padY + lh * i + lh / 2));
    g.restore();
  }

  function drawHeader(g, title, subtitle) {
    // نوار تیرهٔ بالا برای خوانایی
    const grad = g.createLinearGradient(0, 0, 0, 430);
    grad.addColorStop(0, 'rgba(0,0,0,0.65)');
    grad.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = grad;
    g.fillRect(0, 0, W, 430);

    g.save();
    g.direction = 'rtl';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillStyle = '#ffffff';
    g.font = fontOf(FONT_BOLD(), 84);
    title.forEach((l, i) => g.fillText(l, W / 2, 150 + i * 100));
    const y0 = 150 + Math.max(1, title.length) * 100 + 10;
    if (subtitle.length) {
      g.fillStyle = '#f0d28c';
      g.font = fontOf(FONT_REG(), 46);
      subtitle.forEach((l, i) => g.fillText(l, W / 2, y0 + i * 60));
    }
    g.restore();
  }

  function drawFooter(g, t, total) {
    const grad = g.createLinearGradient(0, H - 380, 0, H);
    grad.addColorStop(0, 'rgba(0,0,0,0)');
    grad.addColorStop(1, 'rgba(0,0,0,0.6)');
    g.fillStyle = grad;
    g.fillRect(0, H - 380, W, 380);

    g.save();
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillStyle = '#ffffff';
    g.font = '700 50px VazirLatin, Tahoma, sans-serif'; // نام دامنه لاتین است
    g.fillText('sarzaminaryan.ir', W / 2, 1790);
    g.restore();

    // نوار پیشرفت: سفید تا جایی که پیش رفته، خاکستری برای باقی‌مانده
    g.fillStyle = 'rgba(255,255,255,0.25)';
    g.fillRect(0, PROG_Y, W, 10);
    g.fillStyle = '#ffffff';
    g.fillRect(0, PROG_Y, W * Math.min(1, t / total), 10);
  }

  function renderFrame(g, state, t) {
    const { slides, secs, style, total, title, subtitle } = state;
    g.fillStyle = '#000';
    g.fillRect(0, 0, W, H);

    const step = secs - XFADE;
    for (let i = 0; i < slides.length; i++) {
      const start = i * step;
      const local = t - start;
      if (local < 0 || local >= secs) continue;
      let alpha = 1;
      if (i > 0 && local < XFADE) alpha = local / XFADE; // ورود نرم اسلاید جدید
      const s = slides[i];
      const p = local / secs;

      g.globalAlpha = alpha;
      g.drawImage(s.bg, 0, 0, W, H);
      drawFg(g, s.img, style, p, i);
      // زیرنویس: محو شدن و بالا آمدن در ۰٫۴ ثانیهٔ اول
      const capA = Math.min(1, local / 0.4);
      drawCaption(g, s.caption, capA, (1 - capA) * 24); // globalAlpha هنوز = alpha اسلاید
      g.globalAlpha = 1;
    }
    drawHeader(g, title, subtitle);
    drawFooter(g, t, total);
  }

  /* ---------- ضبط ویدیو ---------- */
  function pickMime() {
    if (!window.MediaRecorder) return null;
    const list = [
      'video/mp4;codecs=avc1.42E01E',
      'video/mp4',
      'video/webm;codecs=vp9',
      'video/webm;codecs=vp8',
      'video/webm',
    ];
    return list.find((m) => MediaRecorder.isTypeSupported(m)) || null;
  }

  function setStatus(msg) { els.status.textContent = msg; }

  async function render() {
    els.go.disabled = true;
    els.result.hidden = true;
    els.bar.style.width = '0%';

    if (!window.MediaRecorder || !HTMLCanvasElement.prototype.captureStream) {
      setStatus('این مرورگر ضبط ویدیو از کانواس را پشتیبانی نمی‌کند. Chrome یا Safari را به‌روز کنید.');
      refresh();
      return;
    }

    const secs = parseFloat(els.secs.value);
    const total = totalSeconds(items.length, secs);
    const title = titleLines(els.title.value, 84, 900);
    const subtitle = titleLines(els.subtitle.value, 46, 900);

    setStatus('در حال آماده‌سازی عکس‌ها…');
    const slides = items.map((it) => ({
      img: it.img,
      bg: makeBackground(it.img),
      caption: captionLines(it.caption),
    }));

    const canvas = document.createElement('canvas');
    canvas.width = W; canvas.height = H;
    const g = canvas.getContext('2d');
    g.imageSmoothingEnabled = true;
    g.imageSmoothingQuality = 'high';

    const stream = canvas.captureStream(FPS);
    const mime = pickMime();
    const rec = new MediaRecorder(stream, { ...(mime ? { mimeType: mime } : {}), videoBitsPerSecond: 8000000 });
    const chunks = [];
    rec.ondataavailable = (ev) => { if (ev.data && ev.data.size) chunks.push(ev.data); };
    const stopped = new Promise((res) => { rec.onstop = res; });

    const state = { slides, secs, style: els.style.value, total, title, subtitle };
    setStatus('در حال ساخت ریل… صفحه را باز نگه دارید.');
    rec.start(250);
    const t0 = performance.now();

    await new Promise((resolve) => {
      const tick = () => {
        const t = Math.min((performance.now() - t0) / 1000, total);
        renderFrame(g, state, t);
        els.bar.style.width = (t / total * 100).toFixed(1) + '%';
        setStatus(`در حال ساخت… ${t.toFixed(0)} از ${total.toFixed(0)} ثانیه`);
        if (t < total) requestAnimationFrame(tick);
        else resolve();
      };
      tick();
    });

    // یک فریم پایانی تا آخرین صحنه ثبت شود
    renderFrame(g, state, total);
    await new Promise((r) => setTimeout(r, 300));
    rec.stop();
    await stopped;

    const type = rec.mimeType || mime || 'video/webm';
    const ext = type.includes('mp4') ? 'mp4' : 'webm';
    const blob = new Blob(chunks, { type });
    const url = URL.createObjectURL(blob);
    els.vid.src = url;
    els.dl.href = url;
    els.dl.download = `reel-${Date.now()}.${ext}`;
    els.dl.textContent = `ذخیرهٔ ویدیو (${ext.toUpperCase()}، ${(blob.size / 1048576).toFixed(1)} مگابایت)`;
    els.result.hidden = false;
    els.bar.style.width = '100%';
    setStatus(ext === 'mp4'
      ? 'ریل آماده است. ویدیو را ذخیره کنید و در اینستاگرام بارگذاری کنید.'
      : 'ریل آماده است، اما مرورگر این گوشی فرمت WEBM ساخته است. اینستاگرام ممکن است آن را نپذیرد؛ مرورگر Safari در iPhone یا نسخهٔ جدید Chrome را امتحان کنید.');
    refresh();
  }

  els.go.addEventListener('click', () => {
    render().catch((err) => {
      setStatus('خطا در ساخت ریل: ' + (err && err.message ? err.message : err));
      refresh();
    });
  });

  /* ---------- شروع ---------- */
  loadFonts().finally(refresh);
})();
