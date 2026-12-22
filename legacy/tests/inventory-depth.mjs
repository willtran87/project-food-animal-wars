import {createRequire} from 'node:module';
import fs from 'node:fs';
const require=createRequire(import.meta.url);let chromium;try{({chromium}=require('playwright'));}catch{({chromium}=require('../../project-food-animals/node_modules/playwright'));}
const source=fs.readFileSync('src/game.js','utf8');
const body=source.replace(/function loop\(now\)\{[\s\S]*?\}requestAnimationFrame\(loop\);render\(\);/,'render();').replace(/\}\)\(\);\s*$/,'window.test={state,resetRun,startBattle,advanceCombatBeat,update,render,addItem,canPlace,equipped,frameBlocked,influenceCells,clearMuzzle,powerSupply,performItem,performFrame,endTurn,fireWeapon,chooseMutation,upgradeSupport,evolveWeapon,salvagePool,tacticBonus,startRange,leaveRange,saveRun,resumeRun,buildStats,FRAMES,ITEMS,claimService,claimReward,continueSalvage,stripForScrap,expandBay};})();');
const browser=await chromium.launch({headless:true});
try{
 const page=await browser.newPage({viewport:{width:2560,height:1600}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.route('**/src/game.js',r=>r.fulfill({body,contentType:'text/javascript'}));await page.goto('http://localhost:8174/');await page.waitForFunction(()=>Object.values(JSON.parse(window.render_game_to_text()).artLoaded).every(Boolean));
 const check=(ok,msg)=>{if(!ok)throw Error(msg);},canvas=page.locator('canvas');fs.mkdirSync('output/inventory-depth',{recursive:true});
 const read=()=>page.evaluate(()=>JSON.parse(window.render_game_to_text()));
 const setup=()=>page.evaluate(()=>{const t=window.test;t.state.frame=0;t.state.pilot=0;t.state.guideEnabled=false;t.resetRun(123);t.state.speed=1;t.render();});
 const click=async(x,y)=>{const r=await canvas.boundingBox();await page.mouse.click(r.x+x*r.width/1400,r.y+y*r.height/900);};
 const starters=await page.evaluate(()=>{const t=window.test,result=[];t.state.guideEnabled=false;for(let frame=0;frame<9;frame++){t.state.frame=frame;t.state.pilot=Math.floor(frame/3);t.resetRun(123);const legal=t.state.items.every(i=>t.canPlace(i,i.x,i.y));t.startBattle();let count=0;while(t.state.mode==='battle'&&count++<500)t.advanceCombatBeat();result.push({frame,legal,mode:t.state.mode,hp:t.state.combat.playerHp});}return result;});
 check(starters.every(s=>s.legal&&s.mode==='reward'),'Starter layout or opening fight failed: '+JSON.stringify(starters));
 await setup();
 const lanes=await page.evaluate(()=>{const t=window.test;t.state.items=[];const gun=t.addItem('cannon',0,0),block=t.addItem('battery',2,0);const blocked=!t.clearMuzzle(gun);block.x=4;const clear=t.clearMuzzle(gun);gun.rot=true;return {blocked,clear,zone:t.influenceCells(gun)};});check(lanes.blocked&&lanes.clear&&JSON.stringify(lanes.zone)==='[[0,2]]','Rotated firing lanes are incorrect');
 const sequences=[];
 for(const correct of [true,false]){
   await setup();sequences.push(await page.evaluate(correct=>{const t=window.test;t.state.items=[];const marker=t.addItem('targeting',correct?0:3,0),drill=t.addItem('drill_lance',correct?1:0,0),siphon=t.addItem('siphon_probe',4,0);t.addItem('battery',5,0);t.startBattle();const b=t.state.combat;b.playerHp-=10;const hp=b.playerHp;for(const item of t.equipped())if(['targeting','drill_lance','siphon_probe'].includes(item.type))t.performItem({kind:'item',uid:item.uid,phase:'pre'});return {healed:b.playerHp-hp,evidence:b.evidence,combo:b.comboTotals};},correct));
 }check(sequences[0].healed===5&&sequences[1].healed===2&&sequences[0].combo.wound,'Reordering does not change Mark → Drill → Siphon payoff: '+JSON.stringify(sequences));
 await setup();
 const power=await page.evaluate(()=>{const t=window.test;t.state.items=[];for(const [x,y] of [[0,0],[2,0],[0,1]])t.addItem('cannon',x,y);t.startBattle();for(const i of t.equipped())t.performItem({uid:i.uid,phase:'pre'});return {power:t.state.combat.power,fired:t.state.combat.weaponsFired,c:t.state.combat.contributions};});check(power.power===0&&power.fired===2&&Object.values(power.c).some(c=>c.powerStarved===1),'Shared power did not limit later weapons');
 await setup();
 const costs=await page.evaluate(()=>{const t=window.test;t.state.items=[];const kiln=t.addItem('kiln_core',2,0),gun=t.addItem('cannon',0,0);t.startBattle();t.performItem({uid:gun.uid,phase:'pre'});const b=t.state.combat;return {heat:b.heat,e:b.evidence};});check(costs.heat===3&&costs.e.some(e=>e.related),'Kiln cross tradeoff missing');
 await setup();
 const mortar=await page.evaluate(()=>{const t=window.test;t.state.items=[];const gun=t.addItem('bone_mortar',0,0);t.addItem('battery',2,0);t.startBattle();t.performItem({uid:gun.uid,phase:'pre'});return t.state.combat.contributions[gun.uid];});check(mortar.obstructed===1,'Mortar obstruction not applied');
 await setup();
 const coral=await page.evaluate(()=>{const t=window.test;t.state.items=[];const graft=t.addItem('coral_graft',1,0);t.addItem('blood_pump',2,2);t.startBattle();const b=t.state.combat;b.playerHp-=10;b.shield=2;const hp=b.playerHp;t.performItem({uid:graft.uid,phase:'post'});return {healed:b.playerHp-hp,shield:b.shield};});check(coral.healed===4&&coral.shield===0,'Diagonal repair did not spend shield');
 await setup();
 const upgrades=await page.evaluate(()=>{const t=window.test;t.state.items=[];const battery=t.addItem('battery',0,0),coolant=t.addItem('coolant',1,0);t.state.scrap=9;t.upgradeSupport(battery,'reservoir');const supply=t.powerSupply();t.upgradeSupport(battery,'amplifier');t.upgradeSupport(coolant,'recycler');t.startBattle();const b=t.state.combat;b.power=1;b.heat=3;t.performItem({uid:coolant.uid,phase:'pre'});return {supply,scrap:t.state.scrap,upgrade:battery.upgrade,power:b.power,heat:b.heat};});check(upgrades.supply===7&&upgrades.scrap===3&&upgrades.upgrade==='reservoir'&&upgrades.power===2&&upgrades.heat===1,'Support specializations failed: '+JSON.stringify(upgrades));
 await setup();
 const mutation=await page.evaluate(()=>{const t=window.test;t.state.wave=2;t.chooseMutation('conductive');t.chooseMutation('shieldfuel');t.state.items=[];t.addItem('spore_canister',0,0);t.addItem('blood_pump',2,0);t.addItem('coral_graft',3,0);return {chosen:t.state.mutation,power:t.powerSupply(),armor:t.buildStats().baseArmor};});check(mutation.chosen==='conductive'&&mutation.power===7&&mutation.armor===4,'Mutation choice is not permanent or tradeoff missing');
 await setup();
 const shieldFuel=await page.evaluate(()=>{const t=window.test;t.state.wave=2;t.chooseMutation('shieldfuel');t.state.items=[];const drill=t.addItem('drill_lance',0,0);t.startBattle();const b=t.state.combat;b.power=1;b.shield=4;t.performItem({uid:drill.uid,phase:'pre'});return {power:b.power,shield:b.shield,fired:b.weaponsFired};});check(shieldFuel.power===0&&shieldFuel.shield===0&&shieldFuel.fired===1,'Shield fuel conversion failed');
 await setup();
 const carrion=await page.evaluate(()=>{const t=window.test;t.state.items=[];const gun=t.addItem('carrion_engine',0,0);t.startBattle();const b=t.state.combat;b.power=0;const hp=b.playerHp;t.performItem({uid:gun.uid,phase:'pre'});return hp===b.playerHp;});check(carrion,'Starved Carrion Engine consumed hull without firing');
 const salvage=await page.evaluate(()=>{const t=window.test,rows=[];for(let wave=0;wave<7;wave++){t.state.wave=wave;t.state.routeChoice=0;t.startBattle();const gear=t.state.combat.enemy.loadout.map(i=>i.type);rows.push(t.salvagePool(0).every(type=>gear.includes(type))&&t.salvagePool(1).every(type=>gear.includes(type)));}return rows;});check(salvage.every(Boolean),'Rival equipment is not the source of offense/defense salvage');
 await setup();
 const tactics=await page.evaluate(()=>{const t=window.test;t.state.wave=4;t.startBattle();const b=t.state.combat;b.heat=8;const hot=t.tacticBonus(b);b.heat=0;const cold=t.tacticBonus(b);t.state.wave=3;b.turn=1;b.weaponsFired=0;const slow=t.tacticBonus(b);b.weaponsFired=2;const fast=t.tacticBonus(b);return {hot,cold,slow,fast};});check(tactics.hot===3&&tactics.cold===0&&tactics.slow===3&&tactics.fast===0,'Enemy counterplay thresholds wrong');
 for(const kind of ['armor','shield']){
   await setup();const original=await page.evaluate(()=>{window.test.saveRun();return localStorage.getItem('ark-pilots-run-v1');});
   await page.evaluate(kind=>{window.test.startRange(kind);window.advanceTime(45000);},kind);check((await read()).mode==='rangeReport'&&(await read()).combat.turn===3,'Range failed to finish after three cycles');
   check(await page.evaluate(old=>localStorage.getItem('ark-pilots-run-v1')===old,original),'Range changed campaign save');await canvas.screenshot({path:`output/inventory-depth/range-${kind}.png`});
   await click(200,469);check((await read()).reportFocus,'Report row did not open evidence');await canvas.screenshot({path:`output/inventory-depth/evidence-${kind}.png`});await page.keyboard.press('Escape');
   await click(1160,238);check((await read()).mode==='prep'&&!(await read()).practice,'Range did not restore loadout');check(await page.evaluate(old=>localStorage.getItem('ark-pilots-run-v1')===old,original),'Leaving range changed campaign save');
 }
 await setup();await click(1100,789);check((await read()).workshop==='BUILD','Workshop button missing');await canvas.screenshot({path:'output/inventory-depth/workshop-build.png'});
 const items=(await read()).items;await click(500,380);await page.keyboard.press('r');const bounds=await canvas.boundingBox();await page.mouse.click(bounds.x+450*bounds.width/1400,bounds.y+534*bounds.height/900,{button:'right'});check(JSON.stringify((await read()).items)===JSON.stringify(items),'Workshop allowed underlying inventory edits');
 await click(1090,198);await canvas.screenshot({path:'output/inventory-depth/encounter.png'});await click(890,198);await canvas.screenshot({path:'output/inventory-depth/mutation-locked.png'});await page.keyboard.press('Escape');
 await page.evaluate(()=>{const t=window.test;t.state.wave=2;t.state.scrap=6;t.render();});await click(1100,789);await click(900,432);check((await read()).mutation==='conductive','Mutation card click failed');await canvas.screenshot({path:'output/inventory-depth/mutation-chosen.png'});
 await click(490,198);await canvas.screenshot({path:'output/inventory-depth/upgrades.png'});await click(690,198);await canvas.screenshot({path:'output/inventory-depth/test-range-menu.png'});await page.keyboard.press('Escape');
 await page.evaluate(()=>{window.test.state.hover=[450,534];window.test.render();});await canvas.screenshot({path:'output/inventory-depth/loadout.png'});
 await setup();await page.evaluate(()=>{const t=window.test;t.state.items=[];t.addItem('cannon',0,0);t.addItem('cannon');t.state.scrap=2;t.render();});await click(1100,789);await click(490,198);await canvas.screenshot({path:'output/inventory-depth/weapon-upgrades.png'});await click(975,614);
 check((await read()).items.length===1&&(await read()).items[0].evolution==='siege'&&(await read()).scrap===0,'Siege upgrade did not consume exactly one donor and two Scrap');await page.keyboard.press('Escape');
 const siege=await page.evaluate(()=>{const t=window.test;t.startBattle();t.state.combat.heat=9;t.performItem({uid:t.state.items[0].uid,phase:'pre'});return {power:t.state.combat.power,heat:t.state.combat.heat,damage:t.state.combat.lastDamage};});check(siege.power===1&&siege.heat===13&&siege.damage>=10,'Siege heat specialization failed');
 await setup();await page.evaluate(()=>{const t=window.test;t.state.wave=2;t.state.mutation='breathing';t.startBattle();t.state.combat.heat=10;t.endTurn();});check((await read()).combat.heat<=6,'Open circulation did not improve radiator venting');
 await setup();
 for(const [width,height] of [[1280,800],[700,900]]){await page.setViewportSize({width,height});await click(1100,789);await canvas.screenshot({path:`output/inventory-depth/workshop-${width}.png`});await page.keyboard.press('Escape');}
 check(!errors.length,errors.join('\n'));console.log('PASS: all nine legal/winning starters, lanes, sequencing, shared power, item drawbacks, support upgrades, mutations, salvage, enemy counterplay, isolated range, report evidence, workshop inputs and layouts');
 fs.writeFileSync('output/inventory-depth/starters.json',JSON.stringify(starters,null,2));
}finally{await browser.close();}
