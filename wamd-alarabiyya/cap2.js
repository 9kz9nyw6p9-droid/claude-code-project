const {chromium}=require('playwright');const fs=require('fs');
const f=(p)=>'data:font/woff2;base64,'+fs.readFileSync(p).toString('base64');
const P='fonts/fontsource-ibm-plex-sans-arabic-6.0.0/package/files/ibm-plex-sans-arabic-arabic-600-normal.woff2',A='fonts/fontsource-aref-ruqaa-6.0.0/package/files/aref-ruqaa-arabic-700-normal.woff2';
const caps=JSON.parse(fs.readFileSync('v2/caps.json'));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const css=`@font-face{font-family:P;src:url(${f(P)})}@font-face{font-family:R;src:url(${f(A)})}*{margin:0}body{width:1080px;height:1920px;direction:rtl;font-family:P;color:#fff;position:relative;text-align:center}
.c{position:absolute;left:90px;right:90px;top:1370px;font-size:62px;line-height:1.55;text-shadow:0 3px 14px #000c,0 0 3px #000a;text-wrap:balance}b{color:#f0cf86;font-weight:600}`;
const shot=async(n,h,x='')=>{await p.setContent(`<style>${css}${x}</style>${h}`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:n,omitBackground:true})};
for(let i=0;i<caps.length;i++)await shot(`v2/cap/${i}.png`,`<div class=c>${caps[i][2]}</div>`);
await shot('v2/cap/grad.png','<div style="position:absolute;inset:0;background:linear-gradient(#0000 60%,#0009 74%,#000b 100%)"></div>');
await shot('v2/cap/end.png',`<div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 42%,#6d1730,#2c0813 75%)"></div><div style="position:absolute;top:640px;width:100%"><div style="font:700 170px/1.5 R;color:#f0cf86">ومض العربية</div><div style="width:220px;height:3px;background:#f0cf86;margin:36px auto"></div><div style="font-size:50px;line-height:1.8">ديوان الأمير الشاعر الراحل<br><span style="font-size:62px">بدر بن عبدالمحسن</span></div><div style="font-size:42px;margin-top:34px;color:#e8cfd4">شعره الفصيح ولوحاته</div></div>`);
await b.close()})()
