const {chromium}=require('playwright');
// [T0,T1] new real time  -> [a0,a1] original animation time
const K=[[0,0],[4,2.3],[8,4.7],[11.5,6.3],[15,8.1],[18.5,9.8],[22,11.5],[25.5,13.3],[30,15]];
const E=0.55; // seconds at 1x speed at each edge of a scene
function remap(T){for(let i=0;i<K.length-1;i++){const [T0,a0]=K[i],[T1,a1]=K[i+1];if(T<=T1||i===K.length-2){
 const dT=T1-T0,da=a1-a0;const e=Math.min(E,da/2.2);const midT=dT-2*e,mida=da-2*e;const x=T-T0;
 if(x<e)return a0+x; if(x>dT-e)return a1-(dT-x); return a0+e+(x-e)*mida/midT;}}return 15;}
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
await pg.goto(''file://'+__dirname+'/index.html?render=0');await pg.evaluate(()=>document.fonts.ready);
const out='/tmp/claude-0/s/632354235350/scratchpad/f30/';require('fs').mkdirSync(out,{recursive:true});
for(let i=0;i<900;i++){await pg.evaluate(t=>render(t),remap(i/30));await pg.screenshot({path:out+'f'+String(i).padStart(4,'0')+'.png'});}
await b.close();})();
