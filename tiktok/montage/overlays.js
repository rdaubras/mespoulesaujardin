// Rend chaque texte du montage en PNG transparent 1080x1920 (Chromium + Noto Color Emoji)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const FONTS = process.argv[2];
const OUT = process.argv[3];
fs.mkdirSync(OUT, { recursive: true });

const b64 = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(FONTS, f)).toString('base64');
const mont = b64('fontsource-montserrat-5.3.1/files/montserrat-latin-900-normal.woff2');
const anton = b64('fontsource-anton-5.3.1/files/anton-latin-400-normal.woff2');

// y = position verticale du centre du bloc (px). Zone sûre TikTok : ~250 → ~1450
const overlays = {
  a1: { y: 420, html: `<div class="big">ELLE EST <span class="y">REVENUE</span> 😳</div><div class="sub">cette nuit, 1h18…</div>` },
  a2: { y: 420, html: `<div class="mid" style="font-size:78px">Le piège est tendu 🪤</div>` },
  a3: { y: 420, html: `<div class="mid">Allez… <span class="y">rentre</span> 🤞</div>` },
  b:  { y: 420, html: `<div class="big">ENCORE<br>UN PEU…</div>` },
  c:  { y: 900, html: `<div class="clac">CLAC&nbsp;!</div>` },
  d:  { y: 420, html: `<div class="tag">⏪ RALENTI ×0,3</div><div class="big">…ET ELLE<br><span class="r">S'ÉCHAPPE</span> 😱</div>` },
  e:  { y: 420, html: `<div class="big"><span class="y">0,2</span> SECONDE.</div><div class="sub">trop rapide 😤</div>` },
  f1: { y: 420, html: `<div class="mid">Piège déclenché…<br>cage <span class="y">vide</span> 😩</div>` },
  f2: { y: 420, html: `<div class="big">LA <span class="y">REVANCHE</span><br>CE SOIR ? 🥊</div><div class="sub">abonne-toi pour la suite 🐔</div>` },
  wm: { y: 1395, html: `<div class="wm">🐔 Mes Poules au Jardin</div>` },
};

const css = `
@font-face{font-family:M;src:url(${mont}) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC}
@font-face{font-family:A;src:url(${anton}) format('woff2');unicode-range:U+0000-00FF,U+2000-206F}
html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden}
.wrap{position:absolute;left:60px;right:60px;text-align:center;transform:translateY(-50%)}
.big,.mid,.sub,.clac,.tag,.wm{font-family:M,'Noto Color Emoji';color:#fff;line-height:1.08;
  paint-order:stroke fill;-webkit-text-stroke:18px #000;letter-spacing:-1px;
  text-shadow:0 8px 24px rgba(0,0,0,.55)}
.big{font-size:104px}
.mid{font-size:88px}
.sub{font-size:56px;margin-top:18px;-webkit-text-stroke:12px #000}
.y{color:#FFD31A}
.r{color:#FF3B30}
.clac{font-family:A,'Noto Color Emoji';font-size:260px;letter-spacing:4px;color:#FFD31A;
  -webkit-text-stroke:24px #000;transform:rotate(-7deg);display:inline-block}
.tag{display:inline-block;font-size:44px;-webkit-text-stroke:0;background:#FF3B30;color:#fff;
  padding:10px 26px;border-radius:14px;margin-bottom:26px;text-shadow:none;letter-spacing:1px}
.wm{font-size:38px;-webkit-text-stroke:8px #000;opacity:.9}
`;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [name, o] of Object.entries(overlays)) {
    await page.setContent(`<html><head><style>${css}</style></head><body>
      <div class="wrap" style="top:${o.y}px">${o.html}</div></body></html>`);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(150);
    await page.screenshot({ path: path.join(OUT, name + '.png'), omitBackground: true });
  }
  await browser.close();
  console.log('ok', Object.keys(overlays).length);
})();
