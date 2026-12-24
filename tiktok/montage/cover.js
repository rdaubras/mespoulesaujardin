// Couverture TikTok 1080x1920 : fond = image de la caméra (bg.png) + textes
// Usage : node cover.js FONTS_DIR BG.png OUT.jpg
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const [FONTS, BG, OUT] = process.argv.slice(2);
const b64 = (f, mime) => `data:${mime};base64,` + fs.readFileSync(f).toString('base64');
const mont = b64(path.join(FONTS, 'fontsource-montserrat-5.3.1/files/montserrat-latin-900-normal.woff2'), 'font/woff2');
const anton = b64(path.join(FONTS, 'fontsource-anton-5.3.1/files/anton-latin-400-normal.woff2'), 'font/woff2');
const bg = b64(BG, 'image/png');

// position de la tête de la fouine sur le fond (px)
const HEAD = { x: 235, y: 1120, r: 165 };

const html = `<html><head><style>
@font-face{font-family:M;src:url(${mont}) format('woff2');unicode-range:U+0000-00FF,U+0152-0153,U+2000-206F,U+20AC}
@font-face{font-family:A;src:url(${anton}) format('woff2');unicode-range:U+0000-00FF,U+2000-206F}
html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#000}
.bg{position:absolute;inset:0;background:url(${bg}) center/cover}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.78) 0%,rgba(0,0,0,.35) 30%,rgba(0,0,0,0) 45%,rgba(0,0,0,0) 62%,rgba(0,0,0,.72) 82%,rgba(0,0,0,.97) 90%,#000 100%)}
.t{position:absolute;left:50px;right:50px;text-align:center;font-family:M,'Noto Color Emoji';color:#fff;
   paint-order:stroke fill;-webkit-text-stroke:20px #000;line-height:1.02;letter-spacing:-2px;text-shadow:0 10px 30px rgba(0,0,0,.6)}
.tag{position:absolute;top:300px;left:0;right:0;text-align:center}
.tag span{font-family:M;font-size:42px;color:#000;background:#FFD31A;padding:10px 28px;border-radius:12px;letter-spacing:2px}
.h1{top:385px;font-size:132px}
.y{color:#FFD31A}
.ring{position:absolute;left:${HEAD.x - HEAD.r}px;top:${HEAD.y - HEAD.r}px;width:${HEAD.r * 2}px;height:${HEAD.r * 2}px;
   border:14px solid #FF3B30;border-radius:50%;box-sizing:border-box;box-shadow:0 0 30px rgba(255,59,48,.7)}
.bottom{top:1330px}
.band{display:inline-block;background:#FF3B30;color:#fff;font-family:A;font-size:150px;letter-spacing:3px;
   padding:6px 36px 14px;transform:rotate(-3deg);-webkit-text-stroke:0;text-shadow:none;box-shadow:0 14px 40px rgba(0,0,0,.6)}
.sub{margin-top:30px;font-size:64px;-webkit-text-stroke:14px #000}
.wm{position:absolute;bottom:250px;left:0;right:0;text-align:center;font-family:M,'Noto Color Emoji';font-size:40px;color:#fff;
   paint-order:stroke fill;-webkit-text-stroke:8px #000;opacity:.95}
</style></head><body>
<div class="bg"></div><div class="shade"></div>
<div class="tag"><span>CAMÉRA DE NUIT · 1H18</span></div>
<div class="t h1">LE PIÈGE<br>A <span class="y">SAUTÉ</span>… 🪤</div>
<div class="ring"></div>
<div class="t bottom"><span class="band">MAIS ELLE…</span><div class="sub">s'échappe en <span class="y">0,2 s</span> 😱</div></div>
<div class="wm">🐔 Mes Poules au Jardin</div>
</body></html>`;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.setContent(html);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(200);
  await page.screenshot({ path: OUT, type: 'jpeg', quality: 92 });
  await browser.close();
  console.log('ok', OUT);
})();
