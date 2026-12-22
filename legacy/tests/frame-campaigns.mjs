import {createRequire} from 'node:module';
import fs from 'node:fs';
const require=createRequire(import.meta.url);
let chromium;try{({chromium}=require('playwright'));}catch{({chromium}=require('../../project-food-animals/node_modules/playwright'));}
const source=fs.readFileSync(process.env.BALANCE_SOURCE||'src/game.js','utf8');
const names='state,resetRun,startBattle,advanceCombatBeat,update,addItem,canPlace,buildStats,claimService,claimReward,continueSalvage,stripForScrap,expandBay,chooseMutation,dismantleSelected,FRAMES,PILOTS,ITEMS,ROUTES,equipped,batteryPower,weaponGuide,clearMuzzle,adjacent,socketFor,pilotCircuit,signatureLink,shape,refreshSalvage'+(process.env.BALANCE_PROGRESS?',FRAME_PATHS,acquireFramePath,fitCompartment,requisition,fieldRefit':'');
const body=source.replace(/function loop\(now\)\{[\s\S]*?\}requestAnimationFrame\(loop\);render\(\);/,'render();').replace(/\}\)\(\);\s*$/,`window.test={${names}};render=()=>{};saveRun=()=>{};})();`);
const browser=await chromium.launch({headless:true});
const seeds=(process.env.BALANCE_SEEDS||'1,2,123,713').split(',').map(Number);
const all=[];
try{
 const page=await browser.newPage(),errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.route('**/src/game.js',r=>r.fulfill({body,contentType:'text/javascript'}));await page.goto('http://localhost:8174/');
 for(let frame=0;frame<9;frame++){
  const rows=await page.evaluate(({frame,seeds,progression})=>{
   const t=window.test,s=t.state,rows=[];s.guideEnabled=false;
   // Policies use visible inventory/offer rules only: no simulated-fight lookahead,
   // invented items, free repairs, rerolled seeds, or reset hull between sectors.
   for(let pilot=0;pilot<3;pilot++)for(const seed of seeds)for(const policy of ['assault','sustain']){
    s.frame=frame;s.pilot=pilot;t.resetRun(seed);const stages=[],decisions=[];
    const score=()=>{
     const items=t.equipped();let value=0;
     for(let index=0;index<items.length;index++){
      const i=items[index];value+=2*(t.socketFor(i)?1:0);
      if(t.ITEMS[i.type].weapon){value+=t.batteryPower(i)*1.2+(t.weaponGuide(i)?2:0);if(i.type==='cannon'||i.type==='bone_mortar')value+=t.clearMuzzle(i)?3:-2;}
      if(i.type==='targeting')value+=items.slice(index+1).some(j=>t.ITEMS[j.type].weapon)?3:-4;
      if(['coolant','cryo_tank','cryo_nozzle'].includes(i.type))value+=Math.min(2,items.slice(0,index).filter(j=>t.ITEMS[j.type].weapon).length);
      if(i.type==='cryo_tank'&&items.slice(0,index).some(j=>j.type==='coolant'))value-=3;
      if(i.type==='relay_optic')value+=items.some(j=>j.type==='targeting'&&t.adjacent(i,j))?4:0;
      if(i.type==='leech_pod')value+=items.some(j=>t.ITEMS[j.type].weapon&&t.adjacent(i,j))?4:0;
     }
     value+=t.pilotCircuit()?5:0;
     value+=t.signatureLink(t.FRAMES[frame],items.find(i=>i.type===t.FRAMES[frame].signature))?4:0;
     return value;
    };
    const fit=i=>{for(const rot of [false,true]){i.rot=rot;for(let y=0;y<4;y++)for(let x=0;x<6;x++)if(t.canPlace(i,x,y))return {x,y,rot};}return null;};
    const arrange=()=>{
     for(const i of s.items.filter(i=>i.x==null)){const spot=fit(i);if(spot)Object.assign(i,spot);}
     // A bounded, local rearrangement pass. Empty cells have opportunity cost.
     for(const i of t.equipped()){
      let best=score(),pose={x:i.x,y:i.y,rot:i.rot};
      for(const rot of [false,true]){i.rot=rot;for(let y=0;y<3;y++)for(let x=0;x<6;x++)if(t.canPlace(i,x,y)){i.x=x;i.y=y;const v=score();if(v>best){best=v;pose={x,y,rot};}}}
      Object.assign(i,pose);
     }
     for(const i of s.items.filter(i=>i.x==null)){s.selected=i.uid;t.dismantleSelected();}
    };
    const rank=type=>{
     const count=k=>s.items.filter(i=>i.type===k).length;
     const weapons=s.items.filter(i=>t.ITEMS[i.type].weapon).length;
     const armor=count('plating')+count('bone_plating')+count('mirror_carapace');
     const heals=count('repair')+count('coral_graft')+count('siphon_probe')+count('leech_pod')+count('field_stitcher');
     if(count(type)>=2)return 0;
     if(['plating','bone_plating','mirror_carapace'].includes(type))return armor===0?110:armor<2?(policy==='sustain'?85:65):0;
     if(['repair','coral_graft','leech_pod','field_stitcher'].includes(type))return heals===0?100:heals<2?(policy==='sustain'?82:50):0;
     if(type==='siphon_probe')return weapons<3?100:0;
     if(t.ITEMS[type].weapon)return weapons<2?95:weapons<3&&policy==='assault'?80:0;
     if(type==='battery')return count(type)<2&&weapons>=2?78:0;
     if(type==='targeting')return !count(type)?74:0;
     if(type==='coolant'||type==='cryo_nozzle')return count('coolant')+count('cryo_tank')+count('cryo_nozzle')<2?60:0;
     if(type==='scrambler_parasite')return !count(type)?75:0;
     if(type==='spore_canister')return !count(type)?70:0;
     return 0;
    };
    for(let sector=0;sector<8;sector++){
     s.routeChoice=t.ROUTES[s.wave].length===1?0:(s.wave+(policy==='assault'?0:1))%2;
     if(s.wave>=2&&!s.mutationChosen)t.chooseMutation('standard');
     if(progression){
      s.contract=policy==='assault'?'blitz':'breach';
      if(s.wave>=3&&!s.frameUpgrade&&s.scrap>=4){t.acquireFramePath(t.FRAME_PATHS[t.FRAMES[frame].id][policy==='assault'?0:1][0]);decisions.push('path:'+s.frameUpgrade);}
      if([2,4,6].includes(s.wave)){t.fieldRefit('patch');decisions.push('refit:patch');}
      if(s.wave>=4&&!s.compartment&&s.scrap>=(s.bayOpen?2:6)){t.fitCompartment(policy==='assault'?'rack':'insulated');decisions.push('bay:'+s.compartment);}
      const rare=policy==='assault'?'alternator':'solitary',rareType=policy==='assault'?'battery':'coral_graft';
      if(s.wave>=4&&!s.items.some(i=>i.edition===rare)&&s.tokens>=2&&s.scrap>=3&&fit({type:rareType,uid:-1,x:null,y:null})){t.requisition(rare);decisions.push('rare:'+rare);}
     }
     arrange();
     if(!s.items.every(i=>i.x==null||t.canPlace(i,i.x,i.y)))throw Error('Illegal layout');
     const loadout=s.items.map(i=>({type:i.type,x:i.x,y:i.y,rot:i.rot})),startHp=s.runHull;
     t.startBattle();let beats=0;while(s.mode==='battle'&&beats++<1000)t.advanceCombatBeat();if(beats>=1000)throw Error('Stalled fight');t.update(1100);
     const b=s.combat;
     stages.push({sector:s.wave+1,route:s.routeChoice,startHp,hp:b.playerHp,enemy:b.enemyHp,turns:b.turn,loadout,contributions:b.contributions,mobilityBlocked:b.mobilityBlocked||0});
     if(s.mode==='end')break;
     if(s.runHull<t.buildStats().hp*(policy==='sustain'?.60:.42)){decisions.push('repair');t.claimService();continue;}
     if(!s.bayOpen&&s.scrap>=4&&s.items.length>=7)t.expandBay();
     const offers=()=>s.reward.map((type,role)=>({type,role,score:fit({type,uid:-1,x:null,y:null})?rank(type):0})).sort((a,b)=>b.score-a.score);
     let ranked=offers();
     if(!ranked[0].score&&s.scrap>=1&&s.rerollsLeft){t.refreshSalvage();ranked=offers();}
     if(ranked[0].score){
      const first=ranked[0];decisions.push(first.type);t.claimReward(first.type,false,null,first.role);
      // Install the first pick before checking if the second actually fits.
      const fresh=s.items.at(-1),spot=fit(fresh);if(spot)Object.assign(fresh,spot);
      const next=offers().find(o=>o.role!==first.role&&o.score>=60);
      if(next&&s.scrap>=3&&!(progression&&s.wave>=2&&!s.frameUpgrade)){decisions.push('buy:'+next.type);t.claimReward(next.type,false,null,next.role);}else t.continueSalvage();
     }else if(s.runHull<t.buildStats().hp){decisions.push('repair');t.claimService();}else{decisions.push('strip');t.stripForScrap();}
    }
    rows.push({frame:t.FRAMES[frame].name,pilot:t.PILOTS[pilot].id,seed,policy,win:s.wave===7&&s.combat?.enemyHp===0,stages,decisions});
   }
   return rows;
  },{frame,seeds,progression:!!process.env.BALANCE_PROGRESS});
  all.push(...rows);console.log(JSON.stringify({frame:rows[0].frame,wins:rows.filter(r=>r.win).length,runs:rows.length,byPilot:Object.fromEntries(['toast','berry','sushi'].map(p=>[p,rows.filter(r=>r.pilot===p&&r.win).length]))}));
 }
 if(errors.length)throw Error(errors.join('\n'));
 fs.mkdirSync('output/family-balance',{recursive:true});fs.writeFileSync(`output/family-balance/${process.env.BALANCE_LABEL||'campaigns'}.json`,JSON.stringify(all));
 if(process.env.BALANCE_REQUIRE!=='0'){
  for(const frame of [...new Set(all.map(r=>r.frame))]){
   const group=all.filter(r=>r.frame===frame);
   if(group.filter(r=>r.win).length/group.length<.85)throw Error(`${frame}: fewer than 85% of campaign probes complete`);
  }
  for(const frame of [...new Set(all.map(r=>r.frame))])for(const pilot of ['toast','berry','sushi']){
   const group=all.filter(r=>r.frame===frame&&r.pilot===pilot);
   if(group.filter(r=>r.win).length/group.length<.7)throw Error(`${frame}/${pilot}: fewer than 70% of campaign probes complete`);
  }
 }
}finally{await browser.close();}
