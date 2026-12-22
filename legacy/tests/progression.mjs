import {createRequire} from 'node:module';import fs from 'node:fs';
const require=createRequire(import.meta.url);let chromium;try{({chromium}=require('playwright'));}catch{({chromium}=require('../../project-food-animals/node_modules/playwright'));}
const source=fs.readFileSync('src/game.js','utf8');
const names='state,resetRun,startBattle,advanceCombatBeat,performItem,performFrame,fireWeapon,resolveEnemy,endTurn,prepareTurn,enemyIntent,strainEnemyModule,restoreHull,addItem,equipped,canPlace,adjacent,feeds,powerCost,powerSupply,fitCompartment,acquireFramePath,requisition,cycleOperatingMode,fieldRefit,settleContract,startDrill,runDrill,drillResult,leaveRange,saveRun,resumeRun,render,moduleDue,frameSpec,FRAMES,FRAME_PATHS,ENEMIES,ITEMS';
const body=source.replace(/function loop\(now\)\{[\s\S]*?\}requestAnimationFrame\(loop\);render\(\);/,'render();').replace(/\}\)\(\);\s*$/,`window.test={${names},tab:(v)=>{workshopTab=v;render();},select:(uid)=>{lastInspectedUid=uid;}};})();`);
const browser=await chromium.launch({headless:true});
try{
 const page=await browser.newPage({viewport:{width:2560,height:1600}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.route('**/src/game.js',r=>r.fulfill({body,contentType:'text/javascript'}));await page.goto('http://localhost:8174/');await page.waitForFunction(()=>Object.values(JSON.parse(window.render_game_to_text()).artLoaded).every(Boolean));
 const checks=await page.evaluate(()=>{
  const t=window.test,s=t.state,out=[];const check=(ok,msg)=>{if(!ok)throw Error(msg);out.push(msg);};
  const setup=(frame=0)=>{s.frame=frame;s.pilot=1;s.guideEnabled=false;t.resetRun(321);s.items=[];s.wave=3;s.scrap=20;s.tokens=8;};
  const battle=()=>{t.startBattle({...t.ENEMIES[0],hp:999,armor:0,attack:0,practice:'unit'});return s.combat;};
  setup();s.scrap=6;t.fitCompartment('rack');check(s.compartment==='rack'&&s.scrap===0&&s.bayOpen,'Compartment includes paid expansion');check(!t.canPlace({type:'battery',uid:-1},0,3)&&t.canPlace({type:'battery',uid:-1},1,3),'Rack shape constrains fitting');t.fitCompartment('nursery');check(s.compartment==='rack','Cannot replace a specialization freely');
  setup();s.bayOpen=true;const displaced=t.addItem('battery',0,3);t.fitCompartment('rack');check(displaced.x==null&&s.scrap===18,'Displaced items survive compartment purchase');
  setup();t.fitCompartment('insulated');const battery=t.addItem('battery',2,2),gun=t.addItem('cannon',2,3);check(!t.adjacent(battery,gun)&&!t.feeds({...battery,feedMode:'column'},gun),'Insulation blocks crossing links');check(!t.canPlace({type:'saw',uid:-1},4,2),'Items cannot bridge insulation wall');let b=battle();t.fireWeapon(gun,5,2);check(b.heat===0,'Insulated weapon heat reduction');
  setup();t.fitCompartment('nursery');const repair=t.addItem('repair',0,3);check(t.powerSupply()===3,'Nursery costs shared power');b=battle();b.playerHp-=10;t.performItem({uid:repair.uid,phase:'post'});check(b.contributions[repair.uid].healing===4,'Nursery strengthens installed repair');
  setup();s.tokens=1;s.scrap=2;t.requisition('battery');check(s.tokens===0&&s.scrap===0&&s.items.length===1&&s.items[0].x==null,'Requisition pays both currencies and stores item');t.requisition('battery');check(s.items.length===1,'Cannot buy without funds');
  setup();s.wave=2;t.requisition('alternator');check(!s.items.length,'Rare requisitions locked before sector 4');s.wave=3;t.requisition('alternator');check(s.items[0].edition==='alternator'&&s.tokens===6&&s.scrap===17,'Rare requisition costs paid');
  setup();const missile=t.addItem('cannon',0,0);missile.edition='missile';b=battle();b.power=20;t.fireWeapon(missile,5,2);t.fireWeapon(missile,5,2);const hp=b.enemyHp,power=b.power;t.fireWeapon(missile,5,2);check(b.enemyHp===hp&&b.power===power&&b.limitedUses[missile.uid]===2,'Missile charges exhausted without spending more power');s.mode='prep';b=battle();check(!b.limitedUses[missile.uid],'Kits reload between battles');
  setup();const aegis=t.addItem('cannon',0,0);aegis.edition='aegis';b=battle();const supply=b.power;t.fireWeapon(aegis,5,2);check(b.power===supply&&!b.weaponsFired,'Aegis cannot consume power without shield');b.shield=3;t.fireWeapon(aegis,5,2);check(b.shield===0&&b.weaponsFired===1,'Aegis pays shield and fires');
  setup();const alt=t.addItem('battery',0,0),saw=t.addItem('saw',1,1);alt.edition='alternator';b=battle();check(b.powerMax===8&&t.powerCost(saw)===2,'Alternator supplies power with off-bank surcharge');b.turn=2;check(t.powerCost(saw)===1,'Alternator switches active rows');
  setup();const kit=t.addItem('plating',1,1);kit.edition='ablative';b=battle();b.intent={key:'jab',name:'Test',hits:[10,10,10,10]};b.playerHp=100;b.playerMax=100;b.stats.baseArmor=0;t.resolveEnemy();check(b.playerHp===78&&b.limitedUses[kit.uid]===3,'Ablative kit protects three hits then exhausts');
  setup();const injection=t.addItem('repair',1,1);injection.edition='injector';b=battle();t.performItem({uid:injection.uid,phase:'post'});check(!b.limitedUses[injection.uid],'Injector waits above half hull');b.playerHp=1;t.performItem({uid:injection.uid,phase:'post'});t.performItem({uid:injection.uid,phase:'post'});t.performItem({uid:injection.uid,phase:'post'});check(b.playerHp===13&&b.limitedUses[injection.uid]===2,'Injector limited to two treatments');
  setup();const graft=t.addItem('coral_graft',1,0);graft.edition='solitary';b=battle();b.playerHp-=10;t.performItem({uid:graft.uid,phase:'post'});check(b.contributions[graft.uid].healing===4,'Isolated rare graft heals four');t.addItem('battery',2,0);t.performItem({uid:graft.uid,phase:'post'});check(b.contributions[graft.uid].healing===5,'Crowded rare graft loses healing');
  setup();const modeGun=t.addItem('cannon',0,0);t.cycleOperatingMode(modeGun);check(t.powerCost(modeGun)===1,'Economy costs one less power');t.cycleOperatingMode(modeGun);check(t.powerCost(modeGun)===3,'Barrage costs one more power');b=battle();t.fireWeapon(modeGun,5,2);check(b.heat===4,'Barrage adds heat');
  setup();s.wave=2;t.fieldRefit('patch');const funds=s.scrap;t.fieldRefit('exchange');check(s.refitUsed.length===1&&s.scrap===funds,'Only one service per refit stop');
  setup();s.wave=4;t.addItem('battery',0,0);t.select(s.items[0].uid);t.fieldRefit('tune');check(s.items[0].upgrade==='reservoir'&&s.scrap===20,'Refit spends opportunity instead of Scrap');
  setup();s.wave=4;t.fitCompartment('rack');s.frameUpgrade='reserve';t.fieldRefit('retool');check(!s.frameUpgrade&&!s.compartment&&s.bayOpen&&s.scrap===18,'Retool clears paths, refunds four Scrap and keeps bay');
  setup();s.contract='cold';b=battle();b.peakHeat=7;const tokens=s.tokens;t.settleContract(true);check(b.contractResult==='MISSED'&&s.tokens===tokens+1,'Cold contract failure grants only scheduled token');t.settleContract(true);check(s.tokens===tokens+1,'Contract and scheduled reward idempotence');
  setup();s.contract='blitz';b=battle();b.turn=5;t.settleContract(true);check(b.contractResult==='FULFILLED'&&s.tokens===10,'Successful contract grants its reward');
  setup();b=battle();b.enemy={...t.ENEMIES[4]};b.subsystems={guard:true,siphon:true,pulse:true,overload:true};b.phase=2;b.turn=2;const intent=t.enemyIntent(b);check(intent.hits[0]===t.ENEMIES[4].attack+6+3-5&&!intent.shieldBreak,'Boss subsystem tradeoffs change phase-two attacks');
  setup();t.startBattle({...t.ENEMIES[4],hp:999});b=s.combat;b.focusUid="guard";for(let n=0;n<5;n++)t.strainEnemyModule(b,null,5,{pierce:2});check(b.subsystems.guard&&t.enemyIntent(b,2).guard===0,"Actual boss breach disables future guard");check(t.enemyIntent(b,2).detail.includes(String(t.enemyIntent(b,2).hits[0])),"Boss intent displays modified damage");
  // Every signature path's distinct rule; signature removed/offline must disable it.
  const path=(frame,id)=>{setup(frame);const sig=t.addItem(t.FRAMES[frame].signature,1,0);s.scrap=4;t.acquireFramePath(id);check(s.frameUpgrade===id&&s.scrap===0,'Install '+id);const combat=battle();return {sig,b:combat};};
  let q=path(0,'reserve');t.performFrame();check(q.b.power===2&&q.b.shield===7,'Reserve converts spare power');
  q=path(0,'ram');q.b.shield=4;t.performFrame();check(q.b.shield===2,'Ram spends shield');
  q=path(1,'quench');q.b.heat=6;t.performFrame();check(q.b.heat===4,'Quench vents before strike');
  q=path(1,'meltdown');t.performFrame();check(q.b.heat===2,'Meltdown adds heat');
  q=path(2,'bore');q.b.enemy.armor=4;const before=q.b.enemyHp;t.performFrame();check(before-q.b.enemyHp>=9,'Bore pierces armor');
  q=path(2,'driver');check(t.powerCost(q.sig)===4,'Driver costs extra power');
  q=path(3,'riposte');q.b.mobility=4;q.b.mobilityCharges=[{uid:q.sig.uid,amount:4}];t.performFrame();check(q.b.mobility===2,'Riposte consumes evasion');
  q=path(3,'slip');const second=t.addItem('saw',2,0);t.fireWeapon(q.sig,4,1);t.fireWeapon(second,4,1);check(q.b.mobility===6,'Slipstream expands earned evasion');
  q=path(4,'clock');check(t.moduleDue(q.sig,2)&&!t.moduleDue(q.sig,3),'Rapid relay rhythm');
  q=path(4,'screen');const mark=t.addItem('targeting',0,0),shot=t.addItem('cannon',2,1);t.performItem({uid:mark.uid,phase:'pre'});t.fireWeapon(shot,5,2);check(q.b.shield===3&&q.b.heat===3,'Marked shot creates signal screen');
  q=path(5,'stalker');check(t.moduleDue(q.sig,4)&&!t.moduleDue(q.sig,2),'Returning ambush rhythm');
  q=path(5,'cloak');t.performItem({uid:q.sig.uid,phase:'pre'});check(q.b.shield===6,'Armored veil opening shield');
  q=path(6,'triage');q.b.playerHp=1;t.performItem({uid:q.sig.uid,phase:'post'});check(q.b.playerHp===5,'Triage increases low-hull repair');
  q=path(6,'membrane');q.b.playerHp=1;for(let n=0;n<4;n++)t.restoreHull(1,'Test',q.sig);check(q.b.shield===3,'Membrane capped each cycle');
  q=path(7,'glacier');q.b.heat=3;const opening=q.b.shield;t.performItem({uid:q.sig.uid,phase:'pre'});check(q.b.shield===opening+6,'Glacier doubles actual heat conversion');
  q=path(7,'frost');q.b.heat=3;const opening2=q.b.shield;t.performItem({uid:q.sig.uid,phase:'pre'});check(q.b.frostCharge===3&&q.b.shield===opening2,'Frost trades converted shield for shot damage');
  q=path(8,'predator');q.b.playerHp=1;t.fireWeapon(q.sig,3,1);check(q.b.playerHp===2,'Predator sacrifices healing');
  q=path(8,'donor');q.b.playerHp=1;t.fireWeapon(q.sig,3,1);check(q.b.playerHp===5,'Donor increases healing');q.b.playerOffline[q.sig.uid]=q.b.turn;check(!t.frameSpec('donor'),'Disrupted signature disables path');
  return out;
 });
 fs.mkdirSync('output/progression',{recursive:true});
 // Train, rearrange, run, retry, and leave; serialized campaign and save must survive.
 const drills=await page.evaluate(()=>{
  const t=window.test,s=t.state;t.state.frame=0;t.resetRun(91);s.guideEnabled=false;t.saveRun();const before=JSON.stringify(s),saved=JSON.stringify(localStorage);const results=[];
  for(const kind of ['power','cryo','evasion']){
   t.startDrill(kind);
   if(kind==='power'){let x=3;for(const i of s.items.filter(i=>i.x==null)){i.x=x++;i.y=1;}}
   if(kind==='cryo'){const c=s.items.find(i=>i.type==='coolant');c.x=4;c.y=1;}
   if(kind==='evasion'){const i=s.items.find(i=>i.x==null);i.x=2;i.y=0;}
   if(!s.items.every(i=>i.x==null||t.canPlace(i,i.x,i.y)))throw Error('Illegal drill solution');
   t.runDrill();let beats=0;while(s.mode==='battle'&&beats++<300)t.advanceCombatBeat();if(!t.drillResult().includes('CHALLENGE COMPLETE'))throw Error(kind+': '+t.drillResult());results.push(t.drillResult());t.leaveRange();
   if(JSON.stringify(s)!==before||JSON.stringify(localStorage)!==saved)throw Error('Drill leaked into campaign');
  }return results;
 });
 await page.evaluate(()=>{const t=window.test;t.state.frame=3;t.resetRun(123);t.state.wave=3;t.state.scrap=12;t.state.tokens=4;t.state.guideEnabled=false;});
 for(const tab of ['FRAME','BAY','SUPPLY','CONTRACT','REFIT']){await page.evaluate(tab=>window.test.tab(tab),tab);await page.screenshot({path:`output/progression/${tab.toLowerCase()}-2560.png`});}
 await page.evaluate(()=>{window.test.state.supplyPage=2;window.test.tab('SUPPLY');});await page.screenshot({path:'output/progression/rares-2560.png'});
 for(const [width,height] of [[1280,800],[700,900]]){await page.setViewportSize({width,height});await page.evaluate(()=>window.test.render());await page.screenshot({path:`output/progression/rares-${width}.png`});}
 await page.setViewportSize({width:2560,height:1600});
 await page.evaluate(()=>{const t=window.test;t.state.frame=3;t.resetRun(123);t.state.wave=3;t.state.scrap=12;t.state.tokens=4;t.tab('FRAME');});
 const box=await page.locator('canvas').boundingBox(),click=(x,y)=>page.mouse.click(box.x+x*box.width/1400,box.y+y*box.height/900);
 await click(420,478);await click(494,199);await click(420,469);await click(694,199);await click(1000,495);
 const bought=await page.evaluate(()=>{const t=window.test;const okay=t.state.frameUpgrade==='riposte'&&t.state.compartment==='rack'&&t.state.scrap===0&&t.state.tokens===3&&t.state.items.at(-1).type==='battery';t.saveRun();t.state.mode='splash';t.resumeRun();return okay&&t.state.frameUpgrade==='riposte'&&t.state.compartment==='rack'&&t.state.tokens===3;});
 if(!bought)throw Error('Workshop purchase clicks or persistence failed');
 await page.evaluate(()=>{window.test.tab('CONTRACT');});await click(420,453);
 if(!await page.evaluate(()=>window.test.state.contract==='cold'))throw Error('Contract acceptance click failed');
 await page.screenshot({path:'output/progression/contract-accepted.png'});
 if(errors.length)throw Error(errors.join('\n'));console.log(JSON.stringify({checks:checks.length,drills,errors}));
}finally{await browser.close();}

