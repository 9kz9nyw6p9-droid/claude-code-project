// Renders titles, the bottom gradient and the end card as transparent PNGs.
// usage: node titles.js report.json outDir
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const [cfgPath, out] = process.argv.slice(2);
const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
const th = {accent: '#f0cf86', bg1: '#6d1730', bg2: '#2c0813', ...(cfg.theme || {})};
const font = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(__dirname, 'fonts', f)).toString('base64');
const esc = s => String(s || '').replace(/[&<>]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;'}[c]));
const css = `
@font-face{font-family:P;src:url(${font('ibm-plex-sans-arabic-arabic-600-normal.woff2')})}
@font-face{font-family:L;src:url(${font('ibm-plex-sans-arabic-latin-600-normal.woff2')})}
@font-face{font-family:R;src:url(${font('aref-ruqaa-arabic-700-normal.woff2')})}
*{margin:0}body{width:1080px;height:1920px;direction:rtl;font-family:P,L;color:#fff;position:relative;text-align:center}
.t{position:absolute;left:90px;right:90px;top:1370px;line-height:1.55;text-shadow:0 3px 14px #000c,0 0 3px #000a;text-wrap:balance}
.title .s{font-size:46px}.title .b{font:700 120px/1.4 R;color:${th.accent}}
.name .s{font-size:44px}.name .b{font-size:66px;color:${th.accent}}
.label .s{font-size:40px}
.end{position:absolute;inset:0;background:radial-gradient(circle at 50% 42%,${th.bg1},${th.bg2} 75%)}
.box{position:absolute;top:640px;left:60px;right:60px}.box h1{font:700 170px/1.5 R;color:${th.accent};white-space:nowrap}
.bar{width:220px;height:3px;background:${th.accent};margin:36px auto}`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1080, height: 1920}});
  const shot = async (name, html) => {
    await p.setContent(`<style>${css}</style>${html}`);
    await p.evaluate(async () => {
      await document.fonts.ready;
      const h = document.querySelector('h1');           // shrink long event names to fit
      if (h) for (let s = 170; h.scrollWidth > h.clientWidth && s > 60; s -= 5) h.style.fontSize = s + 'px';
    });
    await p.screenshot({path: path.join(out, name), omitBackground: true});
  };
  for (const [i, t] of (cfg.titles || []).entries())
    await shot(`t${i}.png`, `<div class="t ${t.style || 'title'}"><div class=s>${esc(t.small)}</div>${t.big ? `<div class=b>${esc(t.big)}</div>` : ''}</div>`);
  await shot('grad.png', '<div style="position:absolute;inset:0;background:linear-gradient(#0000 60%,#0009 74%,#000b 100%)"></div>');
  const e = cfg.end;
  await shot('end.png', `<div class=end></div><div class=box><h1>${esc(e.title)}</h1><div class=bar></div>
    <div style="font-size:50px;line-height:1.8">${esc(e.line1)}</div><div style="font-size:62px;line-height:1.5">${esc(e.line2)}</div>
    <div style="font-size:42px;margin-top:34px;opacity:.85">${esc(e.line3)}</div></div>`);
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
