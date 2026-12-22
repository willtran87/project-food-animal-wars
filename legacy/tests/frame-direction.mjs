import fs from 'node:fs';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);let chromium;try{({chromium}=require('playwright'));}catch{({chromium}=require('../../project-food-animals/node_modules/playwright'));}
const source=fs.readFileSync('src/game.js','utf8'),body=source.replace(/function loop\(now\)\{[\s\S]*?\}requestAnimationFrame\(loop\);render\(\);/,'render();').replace(/\}\)\(\);\s*$/,'window.test={state,resetRun,startBattle,render,triggerMech,battleFramePoint,frameOrientation,FRAMES};})();');
const browser=await chromium.launch({headless:true});
try{
 const page=await browser.newPage({viewport:{width:2560,height:1600}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.route('**/src/game.js',r=>r.fulfill({body,contentType:'text/javascript'}));await page.goto(process.env.GAME_URL||'http://localhost:8174/');await page.waitForFunction(()=>Object.values(JSON.parse(window.render_game_to_text()).artLoaded).every(Boolean));
 fs.mkdirSync('output/direction',{recursive:true});
 const cases=[];
 for(let frame=0;frame<10;frame++){
  cases.push(...await page.evaluate(frame=>{
   const t=window.test;t.state.frame=Math.min(frame,8);t.state.pilot=frame<9?Math.floor(frame/3):0;t.state.guideEnabled=false;t.resetRun(123);if(frame===9)t.state.wave=7;t.startBattle();const b=t.state.combat;
   b.enemy=structuredClone(b.enemy);if(frame<9){b.enemy.frame=t.FRAMES[frame].id;delete b.enemy.image;b.enemy.name=t.FRAMES[frame].name+' rival';}
   const results=[];
   for(const side of ['player','enemy']){
    const facing=side==='player'?1:-1;b.mechMotion={};b.timer=0;b.mechClock=0;const rest=t.battleFramePoint(side);
    for(const kind of ['strike','slash','fire','hit','brace']){
     t.triggerMech(side,kind,1);b.mechMotion[side].age=.035;const point=t.battleFramePoint(side),toward=(point.x-rest.x)*facing;
     if((kind==='strike'||kind==='slash')?toward<=0:toward>=0)throw Error(`Wrong ${kind} direction: frame ${frame}, ${side}, delta ${toward}`);
     results.push({frame,side,kind,toward});
    }
    b.mechMotion={};const muzzle=t.battleFramePoint(side,true),target=t.battleFramePoint(side==='player'?'enemy':'player');
    if((target.x-muzzle.x)*facing<=0)throw Error('Projectile travels away from opponent');
   }
   b.mechMotion={};t.render();return results;
  },frame));
  if([0,3,6,7,8,9].includes(frame))await page.locator('canvas').screenshot({path:`output/direction/frame-${frame}.png`});
 }
 const orientations=await page.evaluate(()=>{const t=window.test;return t.FRAMES.map(f=>({id:f.id,player:t.frameOrientation(f,'player'),enemy:t.frameOrientation(f,'enemy')}));});
 if(!orientations.every(o=>o.player.flip!==o.enemy.flip))throw Error('Opposing sides do not mirror consistently');
 if(!orientations.filter(o=>['tidewalker-mender','tidewalker-condenser'].includes(o.id)).every(o=>o.player.flip&&!o.enemy.flip))throw Error('Left-facing hull art not corrected');
 if(errors.length)throw Error(errors.join('\n'));fs.writeFileSync('output/direction/results.json',JSON.stringify({cases,orientations},null,2));
 console.log(`PASS: ${cases.length} world-space lunge/recoil/hit/brace checks, all firing points toward opponent, mirrored art, Tidewalker exceptions, boss`);
}finally{await browser.close();}
