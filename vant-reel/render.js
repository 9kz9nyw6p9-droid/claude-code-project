// node render.js OUT_DIR [fps] [sub] [times,comma]  — 4 workers, sub-frames give motion blur
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const [,,o,fps=30,sub=4,times]=process.argv;fs.mkdirSync(o,{recursive:true});
const list=times?times.split(',').map(Number):Array.from({length:16*fps*sub},(_,i)=>i/(fps*sub));let k=0;const b=await chromium.launch();
await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.resolve(__dirname,'reel.html'));
await p.evaluate(async()=>{await Promise.all([...document.images].map(i=>i.decode()));await document.fonts.load('600 50px P','قصة');await document.fonts.ready});
while(k<list.length){const i=k++;await p.evaluate(t=>{draw(t);return new Promise(r=>requestAnimationFrame(()=>r()))},list[i]);await p.screenshot({path:`${o}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:93})}}));await b.close()})()
