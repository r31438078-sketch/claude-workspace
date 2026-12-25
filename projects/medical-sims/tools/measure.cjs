(async () => {
// Measure text widths in the real fonts. stdin: JSON [[family, weight, size, text], ...]; stdout: JSON widths.
const { chromium } = require('playwright');
const { readFileSync } = require('fs');
const items = JSON.parse(readFileSync(0, 'utf8'));
const dir = require('path').join(__dirname, '../assets/fonts/');
const b64 = f => readFileSync(dir + f).toString('base64');
const css = `
@font-face{font-family:'Atkinson Hyperlegible Next';font-weight:400 800;src:url(data:font/woff2;base64,${b64('atkinson-latin.woff2')}) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Literata';font-weight:500 700;src:url(data:font/woff2;base64,${b64('literata-latin.woff2')}) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}`;
const browser = await chromium.launch();
const page = await browser.newPage();
await page.setContent(`<style>${css}</style><div style="font-family:'Atkinson Hyperlegible Next';font-weight:600">a</div><div style="font-family:Literata;font-weight:620">a</div>`);
await page.evaluate(async () => { await document.fonts.load("600 40px 'Atkinson Hyperlegible Next'"); await document.fonts.load("620 40px Literata"); await document.fonts.ready; });
const out = await page.evaluate((items) => {
  const c = document.createElement('canvas').getContext('2d');
  return items.map(([fam, w, s, t]) => { c.font = `${w} ${s}px '${fam}'`; return c.measureText(t).width; });
}, items);
console.log(JSON.stringify(out));
await browser.close();

})();
