const {chromium}=require('playwright');
// usage: node render.js stills OUTDIR t1 t2 ...   |   node render.js full OUTDIR
(async()=>{const [mode,out,...ts]=process.argv.slice(2);require('fs').mkdirSync(out,{recursive:true});
const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
await pg.goto('file://'+__dirname+'/index.html?render=0');await pg.evaluate(()=>document.fonts.ready);
if(mode==='stills'){for(const t of ts){await pg.evaluate(t=>render(t),+t);await pg.screenshot({path:out+'/s_'+t+'.jpg',type:'jpeg',quality:70});}}
else{const n=73*30;for(let i=0;i<n;i++){await pg.evaluate(t=>render(t),i/30);await pg.screenshot({path:out+'/f'+String(i).padStart(5,'0')+'.png'});}}
await b.close();})();
