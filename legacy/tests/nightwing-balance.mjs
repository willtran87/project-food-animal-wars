import {createRequire} from 'node:module';import fs from 'node:fs';
const require=createRequire(import.meta.url);let chromium;try{({chromium}=require('playwright'));}catch{({chromium}=require('../../project-food-animals/node_modules/playwright'));}
const source=fs.readFileSync('src/game.js','utf8');
const body=source.replace(/function loop\(now\)\{[\s\S]*?\}requestAnimationFrame\(loop\);render\(\);/,'render();').replace(/\}\)\(\);\s*$/,'window.test={state,resetRun,startBattle,addItem,fireWeapon,performItem,resolveEnemy,prepareTurn,endTurn,advanceCombatBeat,canPlace,equipped,render,saveRun,resumeRun};})();');
const browser=await chromium.launch({headless:true});
try{
 const page=await browser.newPage({viewport:{width:2560,height:1600}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.route('**/src/game.js',r=>r.fulfill({body,contentType:'text/javascript'}));await page.goto('http://localhost:8174/');await page.waitForFunction(()=>Object.values(JSON.parse(window.render_game_to_text()).artLoaded).every(Boolean));
 const results=await page.evaluate(()=>{
  const t=window.test,s=t.state,checks=[];
  const check=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
  const setup=(frame=3)=>{s.frame=frame;s.pilot=1;s.guideEnabled=false;t.resetRun(123);s.items=[];const a=t.addItem('saw',1,0),b=t.addItem('saw',2,0);t.startBattle();s.combat.enemyHp=999;s.combat.enemyMax=999;return [a,b];};
  let [a,b]=setup();t.fireWeapon(a,4,1);check(s.combat.mobility===2,'A real weapon action earns evasion');t.fireWeapon(a,4,1);check(s.combat.mobility===2,'Repeats cannot farm evasion');t.fireWeapon(b,4,1);check(s.combat.mobility===4,'Distinct weapons reach the four-point cap');
  const c=t.addItem('saw',3,0);t.fireWeapon(c,4,1);check(s.combat.mobility===4,'Third weapon cannot exceed cap');
  const hp=s.combat.playerHp;s.combat.intent={key:'jab',name:'Test twin hit',hits:[1,5]};t.resolveEnemy();
  check(s.combat.playerHp===hp-2&&s.combat.mobility===0&&s.combat.mobilityBlocked===4,'Evasion is a shared budget across multiple hits');
  check(s.combat.contributions[a.uid].evasionBlocked===2&&s.combat.contributions[b.uid].evasionBlocked===2,'Actual absorption is credited to the earning items');
  t.endTurn();t.prepareTurn();check(s.combat.mobility===0,'No evasion carries into the next cycle');
  [a,b]=setup();s.combat.power=0;t.fireWeapon(a,4,1);check(!s.combat.mobility,'No evasion from a power-starved action');
  s.combat.power=4;s.combat.playerOffline[a.uid]=s.combat.turn;t.performItem({uid:a.uid,phase:'pre'});check(!s.combat.mobility,'Disrupted weapons earn no evasion');
  [a,b]=setup();t.fireWeapon(a,4,1);t.fireWeapon(b,4,1);s.combat.heat=9;s.combat.intent={key:'jab',name:'Hot approach',hits:[10]};const hotHp=s.combat.playerHp;t.resolveEnemy();check(s.combat.playerHp===hotHp-8&&s.combat.mobilityBlocked===2,'Nine heat halves evasion before damage');
  [a,b]=setup();t.fireWeapon(a,4,1);s.combat.intent={key:'windup',name:'No attack',hits:[]};t.resolveEnemy();t.endTurn();check(!s.combat.mobility,'Unused evasion expires on a guard-only cycle');
  for(const frame of [0,6]){[a,b]=setup(frame);t.fireWeapon(a,4,1);check(!s.combat.mobility,'No evasion granted to family '+frame);}
  [a,b]=setup();delete s.combat.mobility;delete s.combat.mobilityCharges;delete s.combat.mobilitySources;t.fireWeapon(a,4,1);check(s.combat.mobility===2,'Old combat states initialize evasion safely');t.saveRun();s.mode='splash';t.resumeRun();check(s.mode==='battle'&&s.paused&&s.combat.mobility===2&&s.combat.mobilityCharges[0].uid===a.uid,'Partial evasion survives save/resume');
  s.frame=4;s.pilot=1;t.resetRun(123);check(s.items.every(i=>t.canPlace(i,i.x,i.y)),'Signal starter is legal');t.startBattle();while(s.combat.turn===1&&!s.combat.enemyActed)t.advanceCombatBeat();check(!Object.values(s.combat.contributions).some(c=>c.unusedMarks),'Signal consumes its starter mark');check(s.combat.evidence.some(e=>e.reason==='Consumed an earlier targeting mark'),'Signal starter targeting precedes its cannon');
  s.frame=7;s.pilot=2;t.resetRun(123);check(s.items.every(i=>t.canPlace(i,i.x,i.y)),'Condenser starter is legal');t.startBattle();while(s.combat.turn===1&&!s.combat.enemyActed)t.advanceCombatBeat();const tank=s.items.find(i=>i.type==='cryo_tank');check(s.combat.contributions[tank.uid].shield>=2,'Condenser starter converts heat before coolant consumes it');
  return checks;
 });
 fs.mkdirSync('output/family-balance',{recursive:true});
 // Actual first-cycle Nightwing combat, including both item inventories and EVA telemetry.
 await page.evaluate(()=>{const t=window.test;t.state.frame=3;t.state.pilot=1;t.resetRun(123);t.startBattle();while(t.state.combat.actionIndex<2)t.advanceCombatBeat();t.state.paused=true;t.render();});
 await page.screenshot({path:'output/family-balance/nightwing-2560.png'});
 fs.writeFileSync('output/family-balance/nightwing-state.json',await page.evaluate(()=>window.render_game_to_text()));
 for(const [width,height] of [[1280,800],[700,900]]){await page.setViewportSize({width,height});await page.evaluate(()=>window.test.render());await page.screenshot({path:`output/family-balance/nightwing-${width}.png`});}
 await page.setViewportSize({width:2560,height:1600});await page.evaluate(()=>{window.test.resetRun(123);window.test.render();});
 const box=await page.locator('canvas').boundingBox();await page.mouse.click(box.x+1100*box.width/1400,box.y+790*box.height/900);
 const workshop=await page.evaluate(()=>JSON.parse(window.render_game_to_text()).workshop);
 if(workshop!=='BUILD')throw Error('Workshop button failed');
 await page.screenshot({path:'output/family-balance/nightwing-workshop.png'});
 if(errors.length)throw Error(errors.join('\n'));console.log(JSON.stringify({checks:results.length,results,errors}));
}finally{await browser.close();}
