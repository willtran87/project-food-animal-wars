import {createRequire} from 'node:module';
import fs from 'node:fs';
const require=createRequire(import.meta.url);
let chromium;try{({chromium}=require('playwright'));}catch{({chromium}=require('../../project-food-animals/node_modules/playwright'));}
const source=fs.readFileSync('src/game.js','utf8');
const body=source.replace(/function loop\(now\)\{[\s\S]*?\}requestAnimationFrame\(loop\);render\(\);/,'render();').replace(/\}\)\(\);\s*$/,'window.test={state,render,resetRun,startBattle,advanceCombatBeat,addItem,buildStats,performItem,resumeRun,saveRun,readSavedRun,undoLayout,dismantleSelected};})();');
const browser=await chromium.launch({headless:true});
try{
  const page=await browser.newPage({viewport:{width:2560,height:1600}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
  await page.route('**/src/game.js',r=>r.fulfill({body,contentType:'text/javascript'}));await page.goto(process.env.GAME_URL||'http://localhost:8174/');
  const ready=()=>page.waitForFunction(()=>Object.values(JSON.parse(window.render_game_to_text()).artLoaded).every(Boolean));await ready();
  const read=()=>page.evaluate(()=>JSON.parse(window.render_game_to_text())),check=(ok,msg)=>{if(!ok)throw Error(msg);},canvas=page.locator('canvas');
  async function point(x,y,click=false){const b=await canvas.boundingBox();const args=[b.x+x*b.width/1400,b.y+y*b.height/900];if(click)await page.mouse.click(...args);else await page.mouse.move(...args);}
  await page.evaluate(()=>{const t=window.test;t.state.guideEnabled=false;t.resetRun(123);t.render();});const initial=(await read()).items;
  await point(571,390,true);await page.keyboard.press('r');await point(571,534,true);check((await read()).canUndo,'Move not undoable');
  await page.keyboard.press('z');check(JSON.stringify((await read()).items)===JSON.stringify(initial),'Undo failed to restore placement and rotation');
  await point(571,390,true);await point(571,534,true);await point(570,534);await page.keyboard.press('i');check((await read()).inspecting,'Inspector not opened');
  const before=(await read()).items;await point(420,390,true);check(JSON.stringify((await read()).items)===JSON.stringify(before),'Inspector click changed inventory');
  await canvas.screenshot({path:'output/module-inspector.png'});for(const [width,height] of [[1280,800],[700,900]]){await page.setViewportSize({width,height});await canvas.screenshot({path:`output/module-inspector-${width}.png`});}await page.setViewportSize({width:2560,height:1600});await page.keyboard.press('Escape');
  await point(570,534);await canvas.screenshot({path:'output/focused-connections.png'});
  await page.reload();await ready();check((await read()).mode==='splash'&&(await read()).savedRun,'Saved run missing');await canvas.screenshot({path:'output/resume-splash.png'});await point(620,713,true);
  check(JSON.stringify((await read()).items)===JSON.stringify(before),'Prep resume changed inventory');check((await read()).canUndo,'Undo lost across reload');await page.keyboard.press('z');check(JSON.stringify((await read()).items)===JSON.stringify(initial),'Resumed undo failed');
  // An economic action invalidates undo, preventing item duplication.
  await point(571,390,true);await page.evaluate(()=>{window.test.dismantleSelected();window.test.undoLayout();});check(!(await read()).items.some(i=>i.type==='battery')&&!(await read()).canUndo,'Undo duplicated dismantled gear');
  await page.evaluate(()=>{const t=window.test;t.resetRun(123);t.startBattle();t.advanceCombatBeat();t.state.paused=true;t.saveRun();t.render();});
  const combatBefore=(await read()).combat;await page.reload();await ready();await point(620,713,true);let s=await read();check(s.mode==='battle'&&s.combat.paused&&s.combat.enemyHp===combatBefore.enemyHp&&s.combat.actionIndex===combatBefore.actionIndex,'Battle did not resume at saved action');
  await point(510,829,true);check((await read()).combat.actionIndex===combatBefore.actionIndex+1,'Resumed step did not advance once');
  await page.evaluate(()=>{window.test.state.paused=false;window.advanceTime(90000);window.test.render();});check((await read()).mode==='reward','Reward setup failed');
  await point(220,645,true);const reward=await read();check(reward.salvagePicked,'Reward not claimed');await page.reload();await ready();await point(620,713,true);s=await read();check(s.salvagePicked?.type===reward.salvagePicked.type&&s.items.length===reward.items.length&&s.scrap===reward.scrap,'Partial salvage resume lost or duplicated reward');
  // The banner and report use actual conversion, including zero-resource cases.
  await page.evaluate(()=>{const t=window.test;t.resetRun(123);t.state.items=[];t.addItem('cannon',0,0);t.addItem('battery',2,0);t.addItem('cryo_tank',3,0);t.startBattle();t.advanceCombatBeat();t.advanceCombatBeat();t.state.paused=true;t.render();});s=await read();check(s.combat.actionSummary.combos[0]?.id==='cryo'&&s.combat.comboTotals.cryo.value===2,'Cryo payoff does not match removed heat');await canvas.screenshot({path:'output/combo-cold-forge.png'});
  await page.evaluate(()=>{const t=window.test,b=t.state.combat,item=t.state.items.find(i=>i.type==='cryo_tank');b.heat=0;t.performItem({uid:item.uid,phase:'pre'});});check((await read()).combat.comboTotals.cryo.value===2,'Zero heat created a combo reward');
  await page.evaluate(()=>{window.test.state.mode='end';window.test.saveRun();});check(!(await read()).savedRun,'Finished run still resumable');
  await page.evaluate(()=>{window.test.state.mode='splash';localStorage.setItem('ark-pilots-run-v1','{bad');window.test.render();});check(!(await read()).savedRun,'Corrupted save accepted');
  await page.evaluate(()=>{localStorage.setItem('ark-pilots-run-v1',JSON.stringify({version:99,state:{}}));window.test.render();});check(!(await read()).savedRun,'Unknown save version accepted');
  check(!errors.length,errors.join('\n'));console.log('PASS: inventory undo, modal isolation, prep/battle/partial-salvage resume, no dismantle duplication, actual combo totals, finished/corrupt saves');
}finally{await browser.close();}
