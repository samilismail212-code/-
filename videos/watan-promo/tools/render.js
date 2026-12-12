// node render.js <html> <outdir> [probe times comma-separated]
// Full mode: 60fps, 3 subframes per frame at t-1/240, t, t+1/240 -> f{index}.jpg (index = 3n+k)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const [html,out,probe]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1920,height:1080}});
pg.on('pageerror',e=>console.error('PAGEERR',e.message));
await pg.goto('file://'+path.resolve(html));await pg.waitForFunction(()=>window.READY);
const D=await pg.evaluate(()=>window.DUR);
if(probe){for(const s of probe.split(',')){const t=+s;await pg.evaluate(t=>seek(t),t);await pg.screenshot({path:`${out}/p_${t.toFixed(3)}.png`});}}
else{const N=Math.round(D*60);const start=+(process.env.START||0),end=+(process.env.END||N);
 for(let n=start;n<end;n++)for(let k=0;k<3;k++){const t=Math.max(0,n/60+(k-1)/240);
  await pg.evaluate(t=>seek(t),t);await pg.screenshot({path:`${out}/f${String(3*n+k).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});}}
await b.close()})();
