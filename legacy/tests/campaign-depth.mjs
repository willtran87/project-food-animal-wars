import {createRequire} from 'node:module';import fs from 'node:fs';
const require=createRequire(import.meta.url);let chromium;try{({chromium}=require('playwright'));}catch{({chromium}=require('../../project-food-animals/node_modules/playwright'));}
const source=fs.readFileSync('src/game.js','utf8');
const body=source.replace(/function loop\(now\)\{[\s\S]*?\}requestAnimationFrame\(loop\);render\(\);/,'render();').replace(/\}\)\(\);\s*$/,'window.test={state,resetRun,startBattle,advanceCombatBeat,update,addItem,canPlace,buildStats,claimService,claimReward,continueSalvage,stripForScrap,expandBay,chooseMutation,dismantleSelected,FRAMES,ITEMS};render=()=>{};saveRun=()=>{};})();');
const browser=await chromium.launch({headless:true});
try{
 const page=await browser.newPage(),errors=[];page.on('pageerror',e=>errors.push(String(e)));await page.route('**/src/game.js',r=>r.fulfill({body,contentType:'text/javascript'}));await page.goto('http://localhost:8174/');
 const rows=await page.evaluate(()=>{
   const t=window.test,results=[];t.state.guideEnabled=false;
   for(let frame=0;frame<9;frame++)for(const seed of [1,2,123]){
     t.state.frame=frame;t.state.pilot=Math.floor(frame/3);t.resetRun(seed);const stages=[];
     const fit=item=>{for(let y=0;y<4;y++)for(let x=0;x<6;x++)if(t.canPlace(item,x,y))return [x,y];return null;};
     for(let sector=0;sector<8;sector++){
       if(t.state.wave>=2&&!t.state.mutationChosen)t.chooseMutation('breathing');
       for(const item of [...t.state.items].filter(i=>i.x==null)){const spot=fit(item);if(spot)[item.x,item.y]=spot;else{t.state.selected=item.uid;t.dismantleSelected();}}
       if(!t.state.items.every(i=>i.x==null||t.canPlace(i,i.x,i.y)))throw Error('Illegal campaign arrangement');
       t.startBattle();let beats=0;while(t.state.mode==='battle'&&beats++<800)t.advanceCombatBeat();if(beats>=800)throw Error('Combat did not terminate');t.update(1100);
       stages.push({sector:t.state.wave+1,hp:t.state.combat.playerHp,enemy:t.state.combat.enemyHp,turns:t.state.combat.turn});if(t.state.mode==='end')break;
       const max=t.buildStats().hp;
       if(t.state.runHull<max*.68){t.claimService();continue;}
       if(!t.state.bayOpen&&t.state.scrap>=4&&t.state.items.length>=7)t.expandBay();
       const count=type=>t.state.items.filter(i=>i.type===type).length;
       const weapons=t.state.items.filter(i=>t.ITEMS[i.type].weapon).length;
       const ranked=t.state.reward.map((type,role)=>{
         const score=type==='repair'?count(type)<2?100:0:type==='coolant'?count(type)<1?95:count(type)<2?65:0:type==='plating'?count(type)<2?85:0:type==='battery'?count(type)<2?75:0:t.ITEMS[type].weapon&&weapons<3?70:type==='field_stitcher'&&!count(type)?60:type==='coral_graft'&&!count(type)?60:0;
         return {type,role,score:fit({type,uid:-1,x:null,y:null,rot:false})?score:0};
       }).sort((a,b)=>b.score-a.score);
       if(ranked[0].score){t.claimReward(ranked[0].type,false,null,ranked[0].role);t.continueSalvage();}
       else if(t.state.runHull<max)t.claimService();else t.stripForScrap();
     }
     results.push({frame:t.FRAMES[frame].name,seed,win:t.state.wave===7&&t.state.combat?.enemyHp===0,stages});
   }return results;
 });
 if(errors.length)throw Error(errors.join('\n'));if(!rows.some(r=>r.win))throw Error('No complete campaign under the repair/salvage policy');
 fs.mkdirSync('output/inventory-depth',{recursive:true});fs.writeFileSync('output/inventory-depth/campaigns.json',JSON.stringify(rows,null,2));
 console.log(JSON.stringify({runs:rows.length,wins:rows.filter(r=>r.win).length,byFrame:Object.fromEntries([...new Set(rows.map(r=>r.frame))].map(frame=>[frame,rows.filter(r=>r.frame===frame&&r.win).length])),note:'A simple deterministic repair/salvage policy; not a player win-rate estimate.'}));
}finally{await browser.close();}
