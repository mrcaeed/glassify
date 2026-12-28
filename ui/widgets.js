// Glassy desktop widgets. widgets.html?w=<kind>&s=<skin>&id=<id> draws one widget (its own window on the desktop);
// widgets.html?gallery=1 draws every kind in every skin, for choosing (and for the previews).
const Q = new URLSearchParams(location.search);
const $ = s => document.querySelector(s);
let FA = (Q.get('lang') || 'fa') === 'fa';
// glass slider: 0 = almost clear, 100 = the look's full colour
window.setGlass = v => { v = Math.max(0, Math.min(100, +v)); const r = document.documentElement.style;
  r.setProperty('--tint', (.08 + .92 * v / 100).toFixed(2)); r.setProperty('--blur', (1 + 25 * v / 100).toFixed(1) + 'px'); };
if (Q.get('glass')) setGlass(Q.get('glass'));
let LOC = FA ? 'fa-IR' : 'en-US';
// in the shared widgets window each widget is an iframe: its API comes from the page around it, with its id filled in
const HOSTED = !!new URLSearchParams(location.search).get('host');
const API = () => HOSTED ? ((parent.pywebview && parent.pywebview.api && parent.hostApi) ? parent.hostApi(new URLSearchParams(location.search).get('id')) : null)
  : (window.pywebview && pywebview.api) || null;
const esc = s => String(s ?? '').replace(/[<&"]/g, c => ({ '<': '&lt;', '&': '&amp;', '"': '&quot;' }[c]));

const SHAPES = ['round', 'square', 'circle', 'squircle', 'leaf', 'hexagon', 'diamond', 'triangle'];
const SKINS = ['glass', 'smoke', 'neon', 'aurora', 'sunset', 'ocean', 'paper', 'mono', 'hud', 'holo', 'matrix', 'cyber', 'carbon', 'chrome', 'circuit', 'plasma', 'stealth'];
// kind: [size, Persian name, English name]
const KINDS = {
  clock: ['m', 'ساعت', 'Clock'], analog: ['s', 'ساعت عقربه‌ای', 'Analog clock'], flip: ['m', 'ساعت ورقی', 'Flip clock'],
  date: ['s', 'تاریخ', 'Date'], calendar: ['l', 'تقویم', 'Calendar'], weather: ['m', 'آب‌وهوا', 'Weather'],
  music: ['m', 'موزیک', 'Music'], system: ['m', 'سیستم', 'System'], battery: ['s', 'باتری', 'Battery'],
  notes: ['m', 'یادداشت', 'Notes'], countdown: ['m', 'تا نوروز', 'Countdown'], world: ['m', 'ساعت دنیا', 'World clocks'],
  quote: ['m', 'جمله‌ی روز', 'Quote of the day'],
  orbit: ['s', 'ساعت مداری', 'Orbit clock'], binary: ['m', 'ساعت باینری', 'Binary clock'], cpugraph: ['m', 'نمودار پردازنده', 'CPU graph'],
  terminal: ['m', 'ترمینال سیستم', 'System terminal'], reactor: ['s', 'هسته‌ی انرژی', 'Power core'],
  rates: ['m', 'قیمت ارز و سکه', 'Currency'], news: ['l', 'اخبار', 'News'],
  radar: ['s', 'رادار', 'Radar'], speedo: ['m', 'کیلومترشمار سیستم', 'Speedometer'], pulse: ['m', 'نبض سیستم', 'System pulse'],
  hafez: ['l', 'فال حافظ', 'Hafez fortune'], football: ['l', 'فوتبال امروز', 'Football today'], prayer: ['m', 'اوقات شرعی', 'Prayer times'],
  moon: ['s', 'ماه امشب', 'Moon tonight'], timer: ['m', 'زمان‌سنج', 'Timer'], uptime: ['s', 'روشن بودن سیستم', 'Uptime'], year: ['s', 'پیشرفت سال', 'Year progress'],
  hexstats: ['m', 'کندوی سیستم', 'Hex stats'], spectrum: ['m', 'ساعت طیفی', 'Spectrum clock'], globe: ['s', 'کره‌ی زمین', 'Globe'],
};

const ring = (v, label, col) => { const r = 40, c = 2 * Math.PI * r;
  return `<div class="ring"><svg viewBox="0 0 92 92"><circle cx="46" cy="46" r="${r}" fill="none" stroke="var(--tr)" stroke-width="8"/>
    <circle cx="46" cy="46" r="${r}" fill="none" stroke="${col || 'var(--acc)'}" stroke-width="8" stroke-linecap="round" stroke-dasharray="${c}" stroke-dashoffset="${c * (1 - v / 100)}"/></svg>
    <b>${Math.round(v)}%</b><small>${label}</small></div>`; };
const num = n => n.toLocaleString(LOC);
// the Persian (solar) calendar: day, month and year of a date, as numbers
const JP = d => { const o = {}; new Intl.DateTimeFormat('en-u-ca-persian-nu-latn', { day: 'numeric', month: 'numeric', year: 'numeric' }).formatToParts(d).forEach(p => o[p.type] = +p.value); return o; };
const addDays = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
const two = n => n.toLocaleString(LOC, { minimumIntegerDigits: 2 });

const WX = { 0: '☀️', 1: '🌤️', 2: '⛅', 3: '☁️', 45: '🌫️', 48: '🌫️', 51: '🌦️', 53: '🌦️', 55: '🌧️', 61: '🌧️', 63: '🌧️', 65: '🌧️', 71: '🌨️', 73: '🌨️', 75: '❄️', 80: '🌦️', 81: '🌧️', 82: '⛈️', 95: '⛈️', 96: '⛈️', 99: '⛈️' };
const WXT = { 0: ['آفتابی', 'Sunny'], 1: ['کمی ابری', 'Mostly sunny'], 2: ['نیمه‌ابری', 'Partly cloudy'], 3: ['ابری', 'Cloudy'], 45: ['مه', 'Fog'], 61: ['بارانی', 'Rain'], 71: ['برفی', 'Snow'], 95: ['رعد و برق', 'Storm'] };
const wxText = c => { const k = Object.keys(WXT).map(Number).filter(x => x <= c).pop() ?? 0; return WXT[k][FA ? 0 : 1]; };

const QUOTES = [
  ['توانا بود هر که دانا بود', 'فردوسی'], ['بنی‌آدم اعضای یکدیگرند', 'سعدی'], ['هر کسی کو دور ماند از اصل خویش / باز جوید روزگار وصل خویش', 'مولوی'],
  ['یوسف گم‌گشته بازآید به کنعان غم مخور', 'حافظ'], ['از کوزه همان برون تراود که در اوست', 'مثل'], ['قطره قطره جمع گردد، وانگهی دریا شود', 'مثل'],
  ['هر که بامش بیش، برفش بیشتر', 'مثل'], ['کار نیکو کردن از پر کردن است', 'مثل'],
];

// demo data for the gallery; the real widget asks Glassy
const DEMO2 = {
  hafez: { title: 'غزل شمارهٔ ۱', url: 'https://ganjoor.net/hafez/ghazal/sh1', verses: ['اَلا یا اَیُّهَا السّاقی اَدِرْ کَأسَاً وَ ناوِلْها', 'که عشق آسان نمود اول ولی افتاد مشکل‌ها', 'به بوی نافه‌ای کآخر صبا زان طره بگشاید', 'ز تاب جعد مشکینش چه خون افتاد در دل‌ها'] },
  football: [{ league: 'لیگ برتر ایران', leagueEn: 'Iran Pro League', state: 'in', clock: "67'", home: 'Persepolis', away: 'Esteghlal', hs: '1', as: '1', date: '' },
    { league: 'لیگ برتر انگلیس', leagueEn: 'Premier League', state: 'pre', home: 'Arsenal', away: 'Liverpool', hs: '', as: '', date: new Date(Date.now() + 5 * 36e5).toISOString() },
    { league: 'لالیگا', leagueEn: 'LaLiga', state: 'post', home: 'Barcelona', away: 'Real Madrid', hs: '3', as: '2', date: '' }],
  prayer: { city: 'Tehran', times: { Fajr: '05:41', Sunrise: '07:10', Dhuhr: '12:08', Sunset: '17:06', Maghrib: '17:25', Isha: '18:14' } },
};
const DEMO = {
  weather: { city: FA ? 'تهران' : 'Tehran', t: 14, code: 1, hi: 17, lo: 6, days: [[1, 17, 6], [2, 15, 5], [61, 11, 4], [3, 13, 5]] },
  media: { title: 'Night drive', artist: 'Glassy radio', playing: true, thumb: '' },
  stats: { cpu: 23, ram: 61, disk: 48, battery: 76, charging: false },
  rates: [{ sym: 'usd', fa: 'دلار', en: 'Dollar', price: 0, change: 0.8 }, { sym: 'eur', fa: 'یورو', en: 'Euro', price: 0, change: -0.3 },
    { sym: 'gbp', fa: 'پوند', en: 'Pound', price: 0, change: 0.2 }, { sym: 'coin-emami', fa: 'سکه امامی', en: 'Emami coin', price: 0, change: 1.4 }],
  news: { source: FA ? 'زومیت (تکنولوژی)' : 'Tech news', items: (FA ? ['نسل جدید پردازنده‌ها با مصرف کمتر معرفی شد', 'ویندوز ۱۱ قابلیت تازه‌ای برای شخصی‌سازی گرفت', 'باتری‌های جامد یک قدم به بازار نزدیک‌تر شدند', 'بهترین گوشی‌های میان‌رده‌ی امسال', 'هوش مصنوعی در عکاسی موبایل چه می‌کند؟']
    : ['New chips arrive with lower power use', 'Windows 11 gets a new personalisation feature', 'Solid-state batteries move closer to market', 'The best mid-range phones this year', 'What AI does for phone cameras']).map(t => ({ title: t, link: '' })) },
};

function draw(kind, skin, data) {
  const [size] = KINDS[kind];
  const el = document.createElement('div'); el.className = `wg ${size} w-${kind} k-${skin}`; el.dataset.kind = kind;
  el.dir = FA ? 'rtl' : 'ltr';
  fill(el, kind, data || {});
  return el;
}

function fill(el, kind, d) {
  const now = new Date();
  if (kind === 'clock') {
    el.innerHTML = `<div class="big" dir="ltr">${two(now.getHours())}:${two(now.getMinutes())}<span class="sec">${two(now.getSeconds())}</span></div>
      <div class="sub">${now.toLocaleDateString(LOC, { weekday: 'long', day: 'numeric', month: 'long' })}</div>`;
  } else if (kind === 'analog') {
    const h = now.getHours() % 12 + now.getMinutes() / 60, m = now.getMinutes() + now.getSeconds() / 60, s = now.getSeconds();
    const ticks = [...Array(12)].map((_, i) => { const a = i * Math.PI / 6; return `<line x1="${50 + 40 * Math.sin(a)}" y1="${50 - 40 * Math.cos(a)}" x2="${50 + (i % 3 ? 43 : 45) * Math.sin(a)}" y2="${50 - (i % 3 ? 43 : 45) * Math.cos(a)}" stroke="var(--ink)" stroke-width="${i % 3 ? 1.2 : 2.4}" stroke-linecap="round" opacity=".8"/>`; }).join('');
    const hand = (deg, len, w, col) => `<line x1="50" y1="50" x2="${50 + len * Math.sin(deg * Math.PI / 180)}" y2="${50 - len * Math.cos(deg * Math.PI / 180)}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
    el.innerHTML = `<svg viewBox="0 0 100 100">${ticks}${hand(h * 30, 24, 3.6, 'var(--ink)')}${hand(m * 6, 34, 2.4, 'var(--ink)')}${hand(s * 6, 38, 1, 'var(--acc)')}<circle cx="50" cy="50" r="2.6" fill="var(--acc)"/></svg>`;
    if (el.classList.contains('k-neon') || el.classList.contains('k-sunset') || el.classList.contains('k-aurora')) el.querySelector('svg').innerHTML = el.querySelector('svg').innerHTML.replaceAll('stroke="var(--acc)"', 'stroke="#ff4f8b"');
  } else if (kind === 'flip') {
    el.innerHTML = `<div class="card">${two(now.getHours())}</div><div class="card">${two(now.getMinutes())}</div>`;
  } else if (kind === 'date') {
    el.innerHTML = `<div class="wd">${now.toLocaleDateString(LOC, { weekday: 'long' })}</div><div class="dn">${num(FA ? JP(now).day : now.getDate())}</div>
      <div class="sub">${now.toLocaleDateString(LOC, { month: 'long', year: 'numeric' })}</div>`;
  } else if (kind === 'calendar') {
    // Persian users get the solar month (Farvardin...), everyone else the Gregorian one; weeks start on Saturday / Monday
    let start, days, today;
    if (FA) { const j = JP(now); start = addDays(now, 1 - j.day); days = 29; while (JP(addDays(start, days)).month === j.month) days++; today = j.day; }
    else { start = new Date(now.getFullYear(), now.getMonth(), 1); days = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate(); today = now.getDate(); }
    const first = FA ? (start.getDay() + 1) % 7 : (start.getDay() + 6) % 7;
    const wd = [...Array(7)].map((_, i) => `<i>${new Date(2024, 0, (FA ? 6 : 1) + i).toLocaleDateString(LOC, { weekday: 'narrow' })}</i>`).join('');
    let g = wd + '<span></span>'.repeat(first);
    for (let i = 1; i <= days; i++) g += `<span class="${i === today ? 't' : ''}">${num(i)}</span>`;
    const other = FA ? now.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })
                     : now.toLocaleDateString('fa-IR-u-ca-persian', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
    el.innerHTML = `<div class="head"><b>${now.toLocaleDateString(LOC, { month: 'long' })}</b><span class="sub">${now.toLocaleDateString(LOC, { year: 'numeric' })}</span></div><div class="grid">${g}</div>
      <div class="pers sub">${other}</div>`;
  } else if (kind === 'weather') {
    const w = d.weather;
    if (!w) { el.innerHTML = `<div class="sub">${FA ? 'در حال گرفتن آب‌وهوا…' : 'Getting the weather…'}</div>`; return; }
    const dn = i => new Date(now.getTime() + (i + 1) * 864e5).toLocaleDateString(LOC, { weekday: 'short' });
    el.innerHTML = `<div class="row"><div class="ico">${WX[w.code] || '🌤️'}</div><div class="grow"><div class="big">${num(Math.round(w.t))}°</div></div>
      <div class="col" style="text-align:end"><b>${esc(w.city)}</b><span class="sub">${wxText(w.code)}</span><span class="sub">${num(w.hi)}° / ${num(w.lo)}°</span></div></div>`
      + (el.classList.contains('l') || true ? `<div class="days">${(w.days || []).slice(0, 4).map((x, i) => `<div><span class="sub">${dn(i)}</span><em>${WX[x[0]] || '🌤️'}</em>${num(x[1])}°</div>`).join('')}</div>` : '');
  } else if (kind === 'music') {
    const m = d.media;
    el.innerHTML = `<div class="row"><div class="art" style="${m && m.thumb ? `background-image:url('${m.thumb}')` : ''}">${m && m.thumb ? '' : '♪'}</div>
      <div class="grow"><div class="t ell">${esc(m ? m.title : (FA ? 'چیزی پخش نمیشه' : 'Nothing playing'))}</div><div class="sub ell">${esc(m ? m.artist : '')}</div>
      <div class="ctl" dir="ltr"><button data-c="prev">⏮</button><button class="pp" data-c="toggle">${m && m.playing ? '⏸' : '▶'}</button><button data-c="next">⏭</button></div></div></div>
      <div class="bar"><i></i></div>`;
    el.querySelectorAll('button').forEach(b => b.onclick = () => API() && API().media_cmd(b.dataset.c));
  } else if (kind === 'system') {
    const s = d.stats || {};
    el.innerHTML = ring(s.cpu ?? 0, FA ? 'پردازنده' : 'CPU') + ring(s.ram ?? 0, FA ? 'رم' : 'RAM', '#ff6fb1') + ring(s.disk ?? 0, FA ? 'دیسک' : 'Disk', '#ffd76a');
  } else if (kind === 'battery') {
    const s = d.stats || {}, b = s.battery;
    el.innerHTML = b == null ? `<b>🔌</b><div class="sub">${FA ? 'بدون باتری' : 'No battery'}</div>`
      : `<div class="cell"><i style="width:${b}%"></i></div><b>${num(b)}%</b><div class="sub">${s.charging ? (FA ? 'در حال شارژ ⚡' : 'Charging ⚡') : (FA ? 'باتری' : 'Battery')}</div>`;
  } else if (kind === 'notes') {
    if (!el.querySelector('textarea')) {
      el.innerHTML = `<div class="sub">✎ ${FA ? 'یادداشت' : 'Notes'}</div><textarea spellcheck="false" placeholder="${FA ? 'اینجا بنویس…' : 'Write here…'}"></textarea>`;
      const ta = el.querySelector('textarea'); ta.value = d.note ?? (FA ? 'خرید نون 🍞\nتماس با علی ساعت ۶\nآپدیت Glassy ✨' : '');
      let t; ta.oninput = () => { clearTimeout(t); t = setTimeout(() => API() && API().save_note(Q.get('id') || '', ta.value), 400); };
    }
  } else if (kind === 'countdown') {
    // Nowruz: 1 Farvardin. Close enough every year: March 20 or 21, take the 20th 
    let n = new Date(now.getFullYear(), 2, 21); if (n - now < -864e5) n = new Date(now.getFullYear() + 1, 2, 21);
    const days = Math.max(0, Math.ceil((n - now) / 864e5));
    el.innerHTML = `<div class="sub">🌱 ${FA ? 'تا نوروز' : 'Until Nowruz'}</div><div class="big">${num(days)} <span style="font-size:22px">${FA ? 'روز' : 'days'}</span></div>
      <div class="sub">${n.toLocaleDateString('fa-IR-u-ca-persian', { day: 'numeric', month: 'long', year: 'numeric' })}</div>`;
  } else if (kind === 'world') {
    const zones = [['Asia/Tehran', FA ? 'تهران' : 'Tehran'], ['Europe/London', FA ? 'لندن' : 'London'], ['America/New_York', FA ? 'نیویورک' : 'New York']];
    el.innerHTML = zones.map(([z, n]) => `<div><span class="sub">${n}</span><b dir="ltr">${now.toLocaleTimeString(LOC, { hour: '2-digit', minute: '2-digit', hour12: false, timeZone: z })}</b></div>`).join('');
  } else if (kind === 'orbit') {
    // three rings: hours, minutes, seconds, each with a glowing planet riding it
    const parts = [[now.getHours() % 12 / 12 + now.getMinutes() / 720, 18], [now.getMinutes() / 60 + now.getSeconds() / 3600, 30], [now.getSeconds() / 60 + now.getMilliseconds() / 60000, 42]];
    const dots = parts.map(([f, r], i) => { const a = f * 2 * Math.PI; return `<circle cx="50" cy="50" r="${r}" fill="none" stroke="var(--tr)" stroke-width="1.2"/>
      <path d="M50 ${50 - r} A${r} ${r} 0 ${f > .5 ? 1 : 0} 1 ${50 + r * Math.sin(a)} ${50 - r * Math.cos(a)}" fill="none" stroke="var(--acc)" stroke-width="${2.4 - i * .5}" stroke-linecap="round" opacity="${.5 + i * .2}"/>
      <circle cx="${50 + r * Math.sin(a)}" cy="${50 - r * Math.cos(a)}" r="${3.4 - i * .6}" fill="var(--acc)" style="filter:drop-shadow(0 0 3px var(--acc))"/>`; }).join('');
    el.innerHTML = `<svg viewBox="0 0 100 100">${dots}<text x="50" y="54" text-anchor="middle" font-size="11" fill="var(--ink)" font-weight="600">${two(now.getHours())}:${two(now.getMinutes())}</text></svg>`;
  } else if (kind === 'binary') {
    const cols = [now.getHours(), now.getMinutes(), now.getSeconds()].flatMap(v => [Math.floor(v / 10), v % 10]);
    const max = [2, 4, 3, 4, 3, 4];
    el.innerHTML = `<div class="bin" dir="ltr">${cols.map((v, c) => `<div class="bc">${[8, 4, 2, 1].map(b => `<i class="${b >= 2 ** max[c] ? 'x' : v & b ? 'on' : ''}"></i>`).join('')}<small>${v}</small></div>${c % 2 && c < 5 ? '<div class="gap"></div>' : ''}`).join('')}</div>`;
  } else if (kind === 'cpugraph') {
    const h = (fill.hist = fill.hist || []), s = d.stats;
    if (!h.length && !API()) for (let i = 0; i < 40; i++) h.push(Math.round(30 + 22 * Math.sin(i / 3) + 12 * Math.sin(i * 1.7)));
    if (s && s.cpu != null && d.fresh) { h.push(s.cpu); if (h.length > 40) h.shift(); }
    const pts = (h.length ? h : [0]).map((v, i, a) => `${(i / Math.max(1, a.length - 1)) * 320},${88 - v * .84}`).join(' ');
    el.innerHTML = `<div class="row"><b class="ttl">${FA ? 'پردازنده' : 'CPU'}</b><span class="grow"></span><b class="val">${num(h.length ? h[h.length - 1] : 0)}%</b></div>
      <svg class="graph" viewBox="0 0 320 90" preserveAspectRatio="none"><defs><linearGradient id="gf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--acc)" stop-opacity=".55"/><stop offset="1" stop-color="var(--acc)" stop-opacity="0"/></linearGradient></defs>
      ${[22, 44, 66].map(y => `<line x1="0" x2="320" y1="${y}" y2="${y}" stroke="var(--tr)" stroke-dasharray="3 5"/>`).join('')}
      <polygon points="0,90 ${pts} 320,90" fill="url(#gf)"/><polyline points="${pts}" fill="none" stroke="var(--acc)" stroke-width="2" style="filter:drop-shadow(0 0 4px var(--acc))"/></svg>
      <div class="sub" dir="ltr">RAM ${num(s ? s.ram : 0)}% · DISK ${num(s ? s.disk : 0)}%</div>`;
  } else if (kind === 'terminal') {
    const s = d.stats || fill.lastStats || {}; if (d.stats) fill.lastStats = d.stats;
    const bar = v => '█'.repeat(Math.round((v || 0) / 10)).padEnd(10, '░');
    const lines = [`glassy@desktop:~$ status`, `> time    ${now.toLocaleTimeString('en-GB')}`, `> cpu     ${bar(s.cpu)} ${s.cpu ?? 0}%`,
      `> memory  ${bar(s.ram)} ${s.ram ?? 0}%`, `> power   ${s.battery == null ? 'AC' : s.battery + '%' + (s.charging ? ' ⚡' : '')}`];
    el.innerHTML = `<pre dir="ltr">${lines.map(esc).join('\n')}<span class="cur">▋</span></pre>`;
  } else if (kind === 'reactor') {
    const s = d.stats || fill.lastStats || {}, v = s.battery ?? s.cpu ?? 0; if (d.stats) fill.lastStats = d.stats;
    el.innerHTML = `<div class="core" style="--v:${v}"><div class="r1"></div><div class="r2"></div><div class="r3"></div><b>${num(v)}%</b></div><div class="sub">${s.battery == null ? (FA ? 'پردازنده' : 'CPU') : (FA ? 'انرژی' : 'Power')}</div>`;
  } else if (kind === 'radar') {           // a sweeping radar screen with the time in the middle
    if (!el.querySelector('.radar')) el.innerHTML = `<div class="radar"><i class="sweep"></i><i class="blip" style="left:28%;top:34%"></i><i class="blip" style="left:66%;top:60%;animation-delay:1.3s"></i><i class="blip" style="left:58%;top:24%;animation-delay:2.4s"></i><b dir="ltr"></b></div>`;
    el.querySelector('.radar b').textContent = `${two(now.getHours())}:${two(now.getMinutes())}`;
  } else if (kind === 'speedo') {          // two car-dash dials: processor and memory
    const s = d.stats || fill.lastStats || {}; if (d.stats) fill.lastStats = d.stats;
    const dial = (v, label) => { const a = -120 + 240 * Math.max(0, Math.min(100, v || 0)) / 100;
      const ticks = [...Array(11)].map((_, i) => { const t = (-120 + 24 * i) * Math.PI / 180; return `<line x1="${50 + 36 * Math.sin(t)}" y1="${54 - 36 * Math.cos(t)}" x2="${50 + 42 * Math.sin(t)}" y2="${54 - 42 * Math.cos(t)}" stroke="${i > 7 ? '#ff4d5e' : 'var(--sub)'}" stroke-width="${i % 5 ? 1.2 : 2.4}"/>`; }).join('');
      return `<div class="dial"><svg viewBox="0 0 100 80"><path d="M ${50 + 44 * Math.sin(-2.094)} ${54 - 44 * Math.cos(-2.094)} A 44 44 0 1 1 ${50 + 44 * Math.sin(2.094)} ${54 - 44 * Math.cos(2.094)}" fill="none" stroke="var(--tr)" stroke-width="3"/>${ticks}
        <g style="transform:rotate(${a}deg);transform-origin:50px 54px;transition:transform .8s cubic-bezier(.3,1.6,.5,1)"><line x1="50" y1="58" x2="50" y2="18" stroke="var(--acc)" stroke-width="2.6" stroke-linecap="round"/></g><circle cx="50" cy="54" r="4" fill="var(--acc)"/></svg>
        <b>${num(Math.round(v || 0))}<small>%</small></b><span class="sub">${label}</span></div>`; };
    el.innerHTML = `<div class="dials">${dial(s.cpu, FA ? 'پردازنده' : 'CPU')}${dial(s.ram, FA ? 'حافظه' : 'RAM')}</div>`;
  } else if (kind === 'pulse') {           // a heartbeat line that beats faster when the computer works harder
    const s = d.stats || fill.lastStats || {}; if (d.stats) fill.lastStats = d.stats;
    const cpu = Math.round(s.cpu || 0), bpm = 50 + cpu;
    if (!el.querySelector('.ecg')) el.innerHTML = `<div class="row"><span class="sub">${FA ? 'نبض سیستم' : 'System pulse'}</span><b class="grow" dir="ltr" style="text-align:end"></b></div>
      <svg class="ecg" viewBox="0 0 300 80" preserveAspectRatio="none"><path d="M0 40 H60 L70 40 L78 14 L88 66 L96 32 L104 40 H160 L170 40 L178 14 L188 66 L196 32 L204 40 H260 L270 40 L278 14 L288 66 L296 32 L300 40" fill="none" stroke="var(--acc)" stroke-width="2.4" stroke-linejoin="round"/></svg>
      <div class="sub foot"></div>`;
    el.querySelector('b').innerHTML = `${num(bpm)} <small>BPM</small>`;
    el.querySelector('.ecg').style.animationDuration = (60 / bpm * 2.2).toFixed(2) + 's';
    el.querySelector('.foot').textContent = `${FA ? 'پردازنده' : 'CPU'} ${num(cpu)}% · ${FA ? 'حافظه' : 'RAM'} ${num(Math.round(s.ram || 0))}%`;
  } else if (kind === 'hexstats') {        // a honeycomb of numbers
    const s = d.stats || fill.lastStats || {}; if (d.stats) fill.lastStats = d.stats;
    const cells = [[FA ? 'پردازنده' : 'CPU', s.cpu], [FA ? 'حافظه' : 'RAM', s.ram], [FA ? 'دیسک' : 'Disk', s.disk], [FA ? 'باتری' : 'Battery', s.battery]];
    el.innerHTML = `<div class="hexes">${cells.map(([l, v], i) => `<div class="hx${i % 2 ? ' lo' : ''}" style="--v:${v == null ? 0 : v}"><b>${v == null ? '—' : num(Math.round(v)) + '%'}</b><small>${l}</small></div>`).join('')}</div>`;
  } else if (kind === 'spectrum') {        // the time over moving equaliser bars
    if (!el.querySelector('.bars')) el.innerHTML = `<div class="bars">${[...Array(28)].map((_, i) => `<i style="animation-delay:${(-(i * 37) % 900) / 1000}s;animation-duration:${0.7 + (i * 13 % 7) / 10}s"></i>`).join('')}</div><div class="big" dir="ltr"></div><div class="sub"></div>`;
    el.querySelector('.big').textContent = `${two(now.getHours())}:${two(now.getMinutes())}`;
    el.querySelector('.sub').textContent = now.toLocaleDateString(LOC, { weekday: 'long', day: 'numeric', month: 'long' });
  } else if (kind === 'globe') {           // a turning wire globe with the time
    if (!el.querySelector('.globe')) el.innerHTML = `<div class="globe"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" fill="none" stroke="var(--acc)" stroke-width="1.4"/>
      ${[-24, -12, 0, 12, 24].map(y => `<ellipse cx="50" cy="${50 + y * 1.3}" rx="${Math.sqrt(1600 - (y * 1.3) ** 2)}" ry="${3 + Math.abs(y) / 8}" fill="none" stroke="var(--sub)" stroke-width=".6"/>`).join('')}
      <g class="spin">${[0, 1, 2, 3, 4, 5].map(i => `<ellipse cx="50" cy="50" rx="${40 * Math.abs(Math.cos(i * Math.PI / 6))}" ry="40" fill="none" stroke="var(--sub)" stroke-width=".7"/>`).join('')}</g></svg><b dir="ltr"></b></div>`;
    el.querySelector('.globe b').textContent = `${two(now.getHours())}:${two(now.getMinutes())}`;
  } else if (kind === 'rates') {
    const rs = d.rates || fill.lastRates; if (d.rates) fill.lastRates = d.rates;
    if (!rs || !rs.length) { el.innerHTML = `<div class="sub">${FA ? 'در حال گرفتن قیمت‌ها…' : 'Getting prices…'}</div>`; return; }
    const demo = !API();
    el.innerHTML = `<div class="rates">${rs.slice(0, 4).map(r => { const c = r.change || 0;
      return `<div class="rt"><span class="sub">${FA ? r.fa : r.en}</span><b>${demo ? '—' : num(r.price)}</b><em class="${c > 0 ? 'up' : c < 0 ? 'dn' : ''}" dir="ltr">${c > 0 ? '▲' : c < 0 ? '▼' : '•'} ${Math.abs(c).toLocaleString(LOC, { maximumFractionDigits: 1 })}%</em></div>`; }).join('')}</div>
      <div class="sub foot">${FA ? 'تومان · بازار آزاد' : 'Toman · free market'}</div>`;
  } else if (kind === 'news') {
    const n = d.news || fill.lastNews; if (d.news) fill.lastNews = d.news;
    if (!n) { el.innerHTML = `<div class="sub">${FA ? 'در حال گرفتن اخبار…' : 'Getting the news…'}</div>`; return; }
    el.innerHTML = `<div class="head"><b>📰 ${FA ? 'اخبار' : 'News'}</b><span class="sub">${esc(n.source)}</span></div>
      <div class="items">${n.items.length ? n.items.slice(0, 7).map(i => `<a data-l="${esc(i.link)}">${esc(i.title)}</a>`).join('') : `<div class="sub">${FA ? 'خبری نرسید. اینترنت یا منبع خبر رو چک کن.' : 'No news came in.'}</div>`}</div>`;
    el.querySelectorAll('a[data-l]').forEach(a => a.onclick = () => a.dataset.l && API() && API().open_link(a.dataset.l));
  } else if (kind === 'hafez') {           // a fal: the ghazal, a new one on demand, its page (with the meaning) on Ganjoor
    const h = d.hafez || fill.lastHafez; if (d.hafez) fill.lastHafez = d.hafez;
    if (!h || !h.verses || !h.verses.length) { el.innerHTML = `<div class="hz-empty"><b>📜 ${FA ? 'فال حافظ' : 'Hafez'}</b><div class="sub">${h === null ? (FA ? 'به گنجور وصل نشد. اینترنت رو چک کن.' : 'Could not reach Ganjoor.') : (FA ? 'نیت کن…' : 'Make a wish…')}</div><button class="hz-new">${FA ? 'فال بگیر' : 'Take a fal'}</button></div>`; }
    else {
      const beyts = []; for (let i = 0; i < h.verses.length; i += 2) beyts.push([h.verses[i], h.verses[i + 1] || '']);
      el.innerHTML = `<div class="head"><b>📜 ${FA ? 'فال حافظ' : 'Hafez'}</b><span class="sub">${esc(h.title)}</span></div>
        <div class="hz" dir="rtl">${beyts.map(([a, b]) => `<p><span>${esc(a)}</span><span>${esc(b)}</span></p>`).join('')}</div>
        <div class="hz-foot"><button class="hz-new">${FA ? 'فال تازه' : 'New fal'}</button><button class="hz-mean">${FA ? 'معنی و شرح غزل' : 'Meaning'}</button></div>`;
      el.querySelector('.hz-mean').onclick = e => { e.stopPropagation(); API() && API().open_link(h.url); };
    }
    el.querySelector('.hz-new').onclick = async e => { e.stopPropagation(); el.querySelector('.hz-new').textContent = '…';
      fill(el, 'hafez', { hafez: API() ? await API().hafez(true).catch(() => null) : DEMO2.hafez }); };
  } else if (kind === 'football') {
    const ms = d.football || fill.lastFoot; if (d.football) fill.lastFoot = d.football;
    if (!ms) { el.innerHTML = `<div class="sub">${FA ? 'در حال گرفتن بازی‌ها…' : 'Getting the matches…'}</div>`; return; }
    const t = iso => new Date(iso).toLocaleString(LOC, { weekday: 'short', hour: '2-digit', minute: '2-digit' });
    el.innerHTML = `<div class="head"><b>⚽ ${FA ? 'فوتبال' : 'Football'}</b><span class="sub">${FA ? 'امروز و فردا' : 'Today & tomorrow'}</span></div>
      <div class="fb">${ms.length ? ms.slice(0, 8).map(m => `<div class="fm ${m.state}"><small>${esc(FA ? m.league : m.leagueEn)}</small>
        <span class="tm">${m.hl ? `<img src="${esc(m.hl)}">` : ''}${esc(m.home)}</span>
        <b dir="ltr">${m.state === 'pre' ? t(m.date) : `${esc(m.hs)} - ${esc(m.as)}`}${m.state === 'in' ? `<i>● ${esc(m.clock)}</i>` : ''}</b>
        <span class="tm aw">${esc(m.away)}${m.al ? `<img src="${esc(m.al)}">` : ''}</span></div>`).join('') : `<div class="sub">${FA ? 'امروز و فردا بازی مهمی نیست.' : 'No big matches today or tomorrow.'}</div>`}</div>`;
  } else if (kind === 'prayer') {
    const p = d.prayer || fill.lastPrayer; if (d.prayer) fill.lastPrayer = d.prayer;
    if (!p) { el.innerHTML = `<div class="sub">${FA ? 'در حال گرفتن اوقات شرعی…' : 'Getting prayer times…'}</div>`; return; }
    const names = { Fajr: ['اذان صبح', 'Fajr'], Sunrise: ['طلوع', 'Sunrise'], Dhuhr: ['اذان ظهر', 'Dhuhr'], Sunset: ['غروب', 'Sunset'], Maghrib: ['اذان مغرب', 'Maghrib'], Isha: ['عشا', 'Isha'] };
    const hm = now.getHours() * 60 + now.getMinutes(), next = Object.keys(p.times).find(k => { const [a, b] = p.times[k].split(':'); return +a * 60 + +b > hm; });
    el.innerHTML = `<div class="head"><b>🕌 ${FA ? 'اوقات شرعی' : 'Prayer times'}</b><span class="sub">${esc(p.city)}</span></div>
      <div class="pt">${Object.entries(p.times).map(([k, v]) => `<div class="${k === next ? 'nx' : ''}"><small>${names[k] ? names[k][FA ? 0 : 1] : k}</small><b dir="ltr">${num(+v.split(':')[0]).padStart(2, FA ? '۰' : '0')}:${num(+v.split(':')[1]).padStart(2, FA ? '۰' : '0')}</b></div>`).join('')}</div>`;
  } else if (kind === 'moon') {           // worked out here: no internet needed
    const days = ((now - Date.UTC(2000, 0, 6, 18, 14)) / 864e5) % 29.530588853, f = (days + 29.53) % 29.53 / 29.53;
    const lit = Math.round((1 - Math.cos(f * 2 * Math.PI)) / 2 * 100);
    const name = FA ? (f < .03 || f > .97 ? 'ماه نو' : f < .22 ? 'هلال' : f < .28 ? 'تربیع اول' : f < .47 ? 'رو به بدر' : f < .53 ? 'ماه کامل' : f < .72 ? 'رو به کاستی' : f < .78 ? 'تربیع آخر' : 'هلال آخر')
      : (f < .03 || f > .97 ? 'New moon' : f < .22 ? 'Crescent' : f < .28 ? 'First quarter' : f < .47 ? 'Waxing' : f < .53 ? 'Full moon' : f < .72 ? 'Waning' : f < .78 ? 'Last quarter' : 'Old crescent');
    const rx = Math.abs(Math.cos(f * 2 * Math.PI)) * 40, wax = f < .5, gib = lit > 50, L = '#f4efd8', D = 'rgba(10,14,30,.85)';
    el.innerHTML = `<div class="moon"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" fill="${D}"/>
      <path d="M50 10 A40 40 0 0 ${wax ? 1 : 0} 50 90 Z" fill="${L}"/><ellipse cx="50" cy="50" rx="${rx.toFixed(1)}" ry="40" fill="${gib ? L : D}"/>
      <circle cx="50" cy="50" r="40" fill="none" stroke="rgba(255,255,255,.25)" stroke-width="1"/></svg></div>
      <b>${name}</b><div class="sub">${num(lit)}% ${FA ? 'روشن' : 'lit'}</div>`;
  } else if (kind === 'timer') {          // stopwatch: start, pause, reset (kept while the widget is open)
    const T = fill.timer || (fill.timer = { run: false, acc: 0, at: 0 });
    const ms = T.acc + (T.run ? Date.now() - T.at : 0), s = Math.floor(ms / 1000);
    if (!el.querySelector('.tbig')) {
      el.innerHTML = `<div class="tbig big" dir="ltr"></div><div class="tbtn"><button data-t="go"></button><button data-t="reset">${FA ? 'صفر' : 'Reset'}</button></div>`;
      el.querySelector('[data-t=go]').onclick = e => { e.stopPropagation(); if (T.run) { T.acc += Date.now() - T.at; T.run = false; } else { T.at = Date.now(); T.run = true; } fill(el, 'timer', {}); };
      el.querySelector('[data-t=reset]').onclick = e => { e.stopPropagation(); T.run = false; T.acc = 0; fill(el, 'timer', {}); };
    }
    const p2 = n => String(n).padStart(2, '0');
    el.querySelector('.tbig').innerHTML = `${p2(Math.floor(s / 3600))}:${p2(Math.floor(s / 60) % 60)}:${p2(s % 60)}<span class="sec">.${Math.floor(ms / 100) % 10}</span>`;
    el.querySelector('[data-t=go]').textContent = T.run ? (FA ? 'مکث' : 'Pause') : (FA ? 'شروع' : 'Start');
  } else if (kind === 'uptime') {
    const u = d.uptime ?? fill.lastUp; if (d.uptime != null) { fill.lastUp = d.uptime; fill.upAt = Date.now(); }
    const s = (u || 0) + Math.floor((Date.now() - (fill.upAt || Date.now())) / 1000);
    const dd = Math.floor(s / 86400), hh = Math.floor(s / 3600) % 24, mm = Math.floor(s / 60) % 60;
    el.innerHTML = `<div class="up"><small class="sub">${FA ? 'روشن از' : 'Up for'}</small><b>${dd ? `${num(dd)}<i>${FA ? 'روز' : 'd'}</i> ` : ''}${num(hh)}<i>${FA ? 'ساعت' : 'h'}</i> ${num(mm)}<i>${FA ? 'دقیقه' : 'm'}</i></b></div>`;
  } else if (kind === 'year') {           // how much of the Persian year has gone
    const j = JP(now); let start = new Date(now); for (let i = 0; i < 370 && !(JP(start).month === 1 && JP(start).day === 1); i++) start = addDays(start, -1);
    const next = new Date(start.getFullYear() + 1, start.getMonth(), start.getDate()), f = (now - start) / (next - start);
    el.innerHTML = `${ring(f * 100, '')}<b class="yr">${FA ? `سال ${num(j.year)}` : `Year ${j.year}`}</b><div class="sub">${num(Math.ceil((next - now) / 864e5))} ${FA ? 'روز تا نوروز' : 'days to Nowruz'}</div>`;
  } else if (kind === 'quote') {
    const q = QUOTES[Math.floor(now / 864e5) % QUOTES.length];
    el.innerHTML = `<p>«${q[0]}»</p><div class="sub">— ${q[1]}</div>`;
  }
}

const LIVE = ['clock', 'analog', 'flip', 'world', 'date', 'calendar', 'countdown', 'orbit', 'binary', 'terminal', 'radar', 'spectrum', 'globe', 'timer', 'uptime'];
async function refresh(el, kind) {
  const api = API(), d = {};
  if (kind === 'weather') d.weather = api ? await api.weather().catch(() => null) : DEMO.weather;
  if (kind === 'music') d.media = api ? await api.media().catch(() => null) : DEMO.media;
  if (/^(system|battery|cpugraph|terminal|reactor|speedo|pulse|hexstats)$/.test(kind)) { d.stats = api ? await api.stats().catch(() => ({})) : { ...DEMO.stats, cpu: Math.round(15 + Math.random() * 50) }; d.fresh = true; }
  if (kind === 'rates') d.rates = api ? await api.rates().catch(() => null) : DEMO.rates;
  if (kind === 'news') d.news = api ? await api.news().catch(() => null) : DEMO.news;
  if (kind === 'hafez') d.hafez = api ? await api.hafez(false).catch(() => null) : DEMO2.hafez;
  if (kind === 'football') d.football = api ? await api.football().catch(() => null) : DEMO2.football;
  if (kind === 'prayer') d.prayer = api ? await api.prayer().catch(() => null) : DEMO2.prayer;
  if (kind === 'uptime') d.uptime = api ? await api.uptime().catch(() => 0) : 93784;
  if (kind === 'notes' && api) d.note = await api.note(Q.get('id') || '').catch(() => '');
  fill(el, kind, d);
}

// a widget sits in a frame: the frame is the glass and its shape; the widget is drawn on it (smaller in shapes
// that have less room, like a circle or a diamond)
function frame(el, shape) {
  const cell = document.createElement('div'); cell.className = 'cell sh-' + shape + ' ' + (el.className.match(/\b[sml]\b/) || ['m'])[0];
  const bd = document.createElement('div'); bd.className = 'bd ' + (el.className.match(/k-\w+/) || [''])[0];
  el.classList.add('has-bd'); if (!/^(round|square)$/.test(shape)) el.classList.add('shaped');
  cell.append(bd, el); return cell;
}
const GSHAPE = SHAPES.includes(Q.get('shape')) ? Q.get('shape') : 'round';
if (Q.get('gallery')) {
  document.body.classList.add('gallery');
  const root = $('#root'), only = (Q.get('skins') || '').split(',').filter(Boolean), kinds = (Q.get('kinds') || '').split(',').filter(Boolean);
  for (const skin of only.length ? only : SKINS) {
    if (!Q.get('pick')) { const h = document.createElement('h2'); h.textContent = skin; root.appendChild(h); }
    for (const k of kinds.length ? kinds : Object.keys(KINDS)) root.appendChild(frame(draw(k, skin, { weather: DEMO.weather, media: DEMO.media, stats: DEMO.stats, rates: DEMO.rates, news: DEMO.news, hafez: DEMO2.hafez, football: DEMO2.football, prayer: DEMO2.prayer, uptime: 93784 }), GSHAPE));
  }
  addEventListener('message', e => { if (e.data && e.data.glass != null) setGlass(e.data.glass); const u = e.data && e.data.wall; if (!u) return;
    document.documentElement.style.background = document.body.style.background = `url(${u}) center / cover fixed`; });
  if (Q.get('pick')) {           // inside Glassy: a click puts that widget, in that look, on the desktop
    document.body.classList.add('pick');
    root.querySelectorAll('.wg').forEach(w => { w.title = FA ? 'بزن تا روی دسکتاپ بیاد' : 'Click to add to the desktop';
      w.addEventListener('click', e => { if (e.target.closest('textarea, button')) return; parent.postMessage({ addWidget: [w.dataset.kind, (w.className.match(/k-(\w+)/) || [])[1], GSHAPE] }, '*');
        w.classList.add('added'); setTimeout(() => w.classList.remove('added'), 900); }); });
    setInterval(() => root.querySelectorAll('.wg').forEach(w => { if (LIVE.includes(w.dataset.kind)) fill(w, w.dataset.kind, {}); }), 1000);
  }
} else {
  // a widget window: Glassy loads the plain page and the page asks which widget it is (no URL parameters,
  // which some Windows paths break); a page opened with ?w=... in a browser works too
  const single = () => {
  const kind = KINDS[Q.get('w')] ? Q.get('w') : 'clock', skin = SKINS.includes(Q.get('s')) ? Q.get('s') : 'glass';
  if (Q.get('g')) setGlass(Q.get('g'));
  const shape = SHAPES.includes(Q.get('sh')) ? Q.get('sh') : 'round';
  const el = draw(kind, skin), cell = frame(el, shape); $('#root').appendChild(cell);
  API() && API().loaded && API().loaded(kind);
  // real glass: the blurred bit of the desktop picture right behind this widget, under the look's tint
  const bd = cell.querySelector('.bd');   // beside the widget: its own drawing replaces what is inside it
  let lastBd = '';
  const bimg = document.createElement('i'); bimg.className = 'bimg'; bd.prepend(bimg);
  window.bdRefresh = async () => { bd.className = 'bd ' + (el.className.match(/k-\w+/) || [''])[0] + (lastBd ? ' img' : ''); if (!API() || !API().backdrop) return;
    const r = await API().backdrop(); if (!r || !r.u || r.u === lastBd) return;
    lastBd = r.u; const k = devicePixelRatio * (+document.body.style.zoom || 1);       // window pixels -> page pixels
    Object.assign(bimg.style, { backgroundImage: `url(${r.u})`, left: -r.l / k + 'px', top: -r.t / k + 'px', right: -r.r / k + 'px', bottom: -r.b / k + 'px' });
    bd.classList.add('img'); };
  addEventListener('pywebviewready', () => setTimeout(bdRefresh, 600)); setTimeout(bdRefresh, 900); setInterval(bdRefresh, 20000);   // a moving background changes
  if (HOSTED) {                 // drag the widget around the desktop (the page around it moves it)
    document.body.classList.add('hosted');
    let drag = null;
    addEventListener('pointerdown', e => { if (e.button !== 0 || e.target.closest('button, a, textarea, input, select, #wmenu')) return;
      drag = { x: e.screenX, y: e.screenY, moved: false, pid: e.pointerId }; });
    addEventListener('pointermove', e => { if (!drag) return; const dx = e.screenX - drag.x, dy = e.screenY - drag.y;
      if (!drag.moved && Math.abs(dx) + Math.abs(dy) < 4) return;
      if (!drag.moved) { drag.moved = true; try { document.documentElement.setPointerCapture(drag.pid); } catch (er) {} }
      drag.x = e.screenX; drag.y = e.screenY; parent.hostDrag(Q.get('id'), dx, dy); });
    const end = () => { if (drag && drag.moved) parent.hostDrop(Q.get('id')); drag = null; };
    addEventListener('pointerup', end); addEventListener('pointercancel', end);
  }
  // a close button that shows when the mouse is over the widget
  const x = document.createElement('button'); x.className = 'wx'; x.textContent = '×'; x.title = FA ? 'برداشتن ویجت' : 'Remove widget';
  x.onclick = e => { e.stopPropagation(); API() && API().remove(Q.get('id') || ''); };
  document.body.appendChild(x);
  const go = () => refresh(el, kind);
  addEventListener('pywebviewready', go); go();
  setInterval(() => (LIVE.includes(kind) ? fill(el, kind, {}) : null), 1000);
  if (/^(system|battery|reactor|terminal|speedo|pulse|hexstats)$/.test(kind)) setInterval(go, 3000);
  if (kind === 'cpugraph') setInterval(go, 1500);
  if (kind === 'music') setInterval(go, 2000);
  if (kind === 'weather') setInterval(go, 30 * 60 * 1000);
  if (kind === 'rates' || kind === 'news') setInterval(go, 10 * 60 * 1000);
  if (kind === 'football') setInterval(go, 90 * 1000);
  if (kind === 'prayer' || kind === 'hafez') setInterval(go, 60 * 60 * 1000);
  if (kind === 'moon' || kind === 'year') setInterval(go, 60 * 60 * 1000);
  // size: the window grows with it (Glassy resizes it); Ctrl + mouse wheel, or the menu's − and +
  let zoom = Math.max(.6, Math.min(2.2, +Q.get('z') || 1));
  document.body.style.zoom = zoom;
  const setZoom = z => { zoom = Math.max(.6, Math.min(2.2, Math.round(z * 100) / 100)); document.body.style.zoom = zoom; API() && API().set_scale(Q.get('id') || '', zoom); };
  addEventListener('wheel', e => { if (!e.ctrlKey) return; e.preventDefault(); setZoom(zoom + (e.deltaY < 0 ? .1 : -.1)); }, { passive: false });
  // right click: change the look or remove the widget
  addEventListener('contextmenu', e => {
    e.preventDefault(); let m = $('#wmenu'); if (m) return m.remove();
    m = document.createElement('div'); m.id = 'wmenu';
    const sw = { glass: 'rgba(255,255,255,.5)', smoke: '#222', neon: '#00f0ff', aurora: 'linear-gradient(135deg,#12c2a0,#6a5cff)', sunset: 'linear-gradient(#ff7a45,#c2367a)', ocean: '#0e5aaa', paper: '#f4efe6', mono: 'transparent' };
    Object.assign(sw, { hud: '#06283d', holo: 'linear-gradient(135deg,#a8fff8,#ffb3f5,#b9a8ff)', matrix: '#031a06', cyber: 'linear-gradient(135deg,#fcee0a,#ff2a6d)', carbon: '#1a1a1a', chrome: 'linear-gradient(#fff,#8a929c)', circuit: '#062a2a', plasma: 'linear-gradient(135deg,#ff3cac,#784ba0,#2b86c5)', stealth: 'linear-gradient(#111,#ff7a00)' });
    m.innerHTML = SKINS.map(s => `<i data-s="${s}" title="${s}" style="background:${sw[s]}"></i>`).join('') + `<div class="shp">${SHAPES.map(h => `<u data-h="${h}" class="sh-${h}" title="${h}"><em></em></u>`).join('')}</div><div class="sz"><b data-z="-">−</b><span>${FA ? 'اندازه' : 'Size'}</span><b data-z="+">+</b></div><button data-x>${FA ? 'حذف ویجت' : 'Remove widget'}</button>`;
    document.body.appendChild(m);
    m.querySelectorAll('i').forEach(i => i.onclick = () => { el.className = el.className.replace(/k-\w+/, 'k-' + i.dataset.s); bdRefresh(); API() && API().set_skin(Q.get('id') || '', i.dataset.s); m.remove(); });
    m.querySelectorAll('[data-h]').forEach(u => u.onclick = e => { e.stopPropagation(); API() && API().set_shape(Q.get('id') || '', u.dataset.h); });
    m.querySelectorAll('[data-z]').forEach(b => b.onclick = e => { e.stopPropagation(); setZoom(zoom + (b.dataset.z === '+' ? .15 : -.15)); });
    m.querySelector('[data-x]').onclick = () => API() && API().remove(Q.get('id') || '');
  });
  addEventListener('click', e => { if (!e.target.closest('#wmenu')) { const m = $('#wmenu'); if (m) m.remove(); } });
  };
  if (Q.get('w')) single();
  else {
    let asked = false;
    const ask = async () => { if (asked || !API() || !API().config) return; asked = true;
      let c; try { c = await API().config(); } catch (e) { asked = false; return; }      // the bridge was not ready yet: ask again
      if (!c) { asked = false; return; } Object.entries(c || {}).forEach(([k, v]) => Q.set(k, v));
      FA = (Q.get('lang') || 'fa') === 'fa'; LOC = FA ? 'fa-IR' : 'en-US'; single(); };
    addEventListener('pywebviewready', ask); setInterval(ask, 200);
  }
}
