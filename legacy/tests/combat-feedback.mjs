import {createRequire} from 'node:module';
import fs from 'node:fs';
const require=createRequire(import.meta.url);
let chromium;try{({chromium}=require('playwright'));}catch{({chromium}=require('../../project-food-animals/node_modules/playwright'));}
const source=fs.readFileSync('src/game.js','utf8');
const body=source.replace(/function loop\(now\)\{[\s\S]*?\}requestAnimationFrame\(loop\);render\(\);/,'render();').replace(/\}\)\(\);\s*$/,'window.test={state,resetRun,startBattle,advanceCombatBeat,update,render,strikeEnemy,resolveEnemy,endTurn,mechPose,isFinishing,saveRun,resumeRun,addItem,fireWeapon,performFrame,triggerMech,ventHeat,FRAMES};})();');
const browser=await chromium.launch({headless:true});
try{
 const page=await browser.newPage({viewport:{width:2560,height:1600}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.route('**/src/game.js',r=>r.fulfill({body,contentType:'text/javascript'}));await page.goto(process.env.GAME_URL||'http://localhost:8174/');
 await page.waitForFunction(()=>Object.values(JSON.parse(window.render_game_to_text()).artLoaded).every(Boolean));
 const check=(ok,msg)=>{if(!ok)throw Error(msg);},canvas=page.locator('canvas');fs.mkdirSync('output/combat-feedback',{recursive:true});
 const setup=()=>page.evaluate(()=>{const t=window.test;t.state.frame=0;t.state.pilot=0;t.state.guideEnabled=false;t.state.speed=1;t.state.settings.reducedMotion=false;t.resetRun(123);t.startBattle();});
 await setup();
 const pulse=await page.evaluate(()=>{const t=window.test;t.advanceCombatBeat();t.update(60);t.render();return t.state.combat.actionFx.filter(f=>f.kind==='attack');});
 check(pulse.some(f=>f.uid&&f.age/f.duration<.30),'Missing item activation stage');await canvas.screenshot({path:'output/combat-feedback/activation.png'});
 await setup();
 const impact=await page.evaluate(()=>{const t=window.test,b=t.state.combat;b.intent={key:'jab',name:'TEST HIT',hits:[22]};b.shield=3;const hp=b.playerHp;t.resolveEnemy();const fx=structuredClone(b.impactFx);t.update(240);t.render();return {fx,lost:hp-b.playerHp,shield:b.shield};});
 check(['shield','armor','hull'].every(kind=>impact.fx.some(f=>f.kind===kind&&f.age===-.20)),'Missing delayed impact channels');
 check(impact.fx.find(f=>f.kind==='hull').amount===impact.lost&&impact.shield===0,'Impact numbers differ from actual damage');
 check(impact.fx.reduce((n,f)=>n+f.amount,0)===22,'Shield/armor/hull do not account for hit');await canvas.screenshot({path:'output/combat-feedback/impact.png'});
 await setup();
 const shield=await page.evaluate(()=>{const t=window.test,b=t.state.combat;b.shield=100;t.resolveEnemy();return b.impactFx;});check(!shield.some(f=>f.kind==='hull')&&shield.some(f=>f.kind==='shield'),'Fully shielded hit emits hull damage');
 await setup();
 const guarded=await page.evaluate(()=>{const t=window.test,b=t.state.combat;b.enemy={...b.enemy,armor:2};b.guardLeft=100;t.strikeEnemy('Guard check',10);return b.impactFx;});check(!guarded.some(f=>f.kind==='hull')&&guarded.find(f=>f.kind==='armor')?.amount===10,'Guard/armor feedback wrong');
 await setup();
 await page.evaluate(()=>{const t=window.test,b=t.state.combat;b.playerStress[t.state.items[0].uid]=1;b.playerOffline[t.state.items[1].uid]=b.turn;b.moduleStrain[b.enemy.loadout[0].uid]=3;b.moduleBroken[b.enemy.loadout[1].uid]={armorTurns:1};t.render();});await canvas.screenshot({path:'output/combat-feedback/module-damage.png'});
 const restarts=await page.evaluate(()=>{const t=window.test,b=t.state.combat;t.endTurn();t.render();return b.moduleRestarts;});check(Object.keys(restarts).some(k=>k.startsWith('player:'))&&Object.keys(restarts).some(k=>k.startsWith('enemy:')),'No module reconnection cues');await canvas.screenshot({path:'output/combat-feedback/module-restart.png'});
 await setup();
 const weaponRestart=await page.evaluate(()=>{const t=window.test,b=t.state.combat;const uid=b.enemy.loadout.find(i=>i.actions?.includes(b.intent.key)).uid;b.moduleBroken[uid]={pending:true};const hp=b.playerHp;t.resolveEnemy();return {cue:b.moduleRestarts['enemy:'+uid],hp:hp===b.playerHp,recovery:b.moduleRecovery[uid]};});check(weaponRestart.cue===.5&&weaponRestart.hp&&weaponRestart.recovery===3,'Breached weapon recovery changed its skipped attack');
 for(const scenario of ['win','loss','boss']){
   await setup();
   const begin=await page.evaluate(scenario=>{const t=window.test;if(scenario==='boss'){t.state.wave=7;t.startBattle();}const b=t.state.combat,scrap=t.state.scrap;
     if(scenario==='loss'){b.playerHp=1;b.shield=0;b.intent={key:'jab',name:'FINAL HIT',hits:[100]};t.resolveEnemy();}else{b.enemyHp=1;t.strikeEnemy('Final strike',100,{unblockable:true});}
     t.render();return {pending:t.isFinishing(),fx:b.actionFx.length,mode:JSON.parse(window.render_game_to_text()).mode,scrap:t.state.scrap-scrap,hp:[b.playerHp,b.enemyHp],index:b.actionIndex};},scenario);
   check(begin.pending&&begin.mode==='finishing'&&begin.fx>0,'Final action disappears: '+scenario);check(begin.scrap===(scenario==='win'?2:0),'Wrong reward: '+scenario);
   const held=await page.evaluate(()=>{const t=window.test,b=t.state.combat;t.state.paused=true;const before=JSON.stringify(b);t.update(500);t.advanceCombatBeat();return JSON.stringify(b)===before;});check(held,'Paused final action changed or extra combat beat fired');
   await page.evaluate(()=>{const t=window.test;t.state.paused=false;t.update(240);t.render();});await canvas.screenshot({path:`output/combat-feedback/${scenario}-impact.png`});
   const settled=await page.evaluate(()=>{const t=window.test;t.update(450);t.render();return t.mechPose(t.state.combat.finish.side,'bulwark');});check(settled.kind==='disabled'&&settled.bodyY>0,'No mechanical shutdown');await canvas.screenshot({path:`output/combat-feedback/${scenario}-shutdown.png`});
   const end=await page.evaluate(()=>{const t=window.test,b=t.state.combat,old=t.state.scrap;t.update(400);t.update(2000);t.render();return {pending:t.isFinishing(),mode:JSON.parse(window.render_game_to_text()).mode,scrap:t.state.scrap-old,index:b.actionIndex};});check(!end.pending&&end.mode===(scenario==='win'?'reward':'end')&&end.scrap===0&&end.index===begin.index,'Finish did not transition exactly once: '+scenario);
 }
 await setup();
 const saved=await page.evaluate(()=>{const t=window.test,b=t.state.combat;b.enemyHp=1;t.strikeEnemy('Final strike',100,{unblockable:true});t.update(100);t.saveRun();const scrap=t.state.scrap;t.resumeRun();const paused=t.state.paused;t.state.paused=false;t.state.speed=2;t.update(480);t.render();return {paused,done:!t.isFinishing(),scrap:scrap===t.state.scrap};});check(saved.paused&&saved.done&&saved.scrap,'Finishing save or 2x speed failed');
 await setup();
 const links=await page.evaluate(()=>{const t=window.test;t.state.items=[];const gun=t.addItem('cannon',0,0),battery=t.addItem('battery',2,0),target=t.addItem('targeting',0,1),coolant=t.addItem('coolant',0,2);coolant.feedMode='column';t.startBattle();t.fireWeapon(gun,5,2);t.update(100);t.render();return {links:t.state.combat.linkFx,ids:{gun:gun.uid,battery:battery.uid,target:target.uid,coolant:coolant.uid}};});
 check(['power','target','cooling'].every(kind=>links.links.some(l=>l.kind===kind&&l.to===links.ids.gun)),'Actual support routes missing');await canvas.screenshot({path:'output/combat-feedback/support-links.png'});
 const disconnected=await page.evaluate(()=>{const t=window.test;t.state.items.find(i=>i.type==='battery').x=5;t.state.items.find(i=>i.type==='targeting').x=5;t.state.items.find(i=>i.type==='coolant').x=5;t.state.combat.linkFx=[];t.fireWeapon(t.state.items[0],5,2);return t.state.combat.linkFx.length;});check(disconnected===0,'Disconnected helpers emitted support routes');
 const weaponPoses=[];
 for(const type of ['cannon','drill_lance','saw','spore_canister']){
   await setup();weaponPoses.push(await page.evaluate(type=>{const t=window.test;t.state.items=[];const gun=t.addItem(type,0,0);t.startBattle();t.fireWeapon(gun,5,2);t.update(65);t.render();return t.mechPose('player','bulwark');},type));
 }
 check(new Set(weaponPoses.map(p=>p.kind)).size===4&&weaponPoses[0].bodyX<0&&weaponPoses[1].bodyX>0,'Weapons share a motion or drill/cannon direction is wrong');
 const signatures=[];
 for(let frame=0;frame<9;frame++){
   signatures.push(await page.evaluate(frame=>{const t=window.test;t.state.frame=frame;t.state.pilot=Math.floor(frame/3);t.resetRun(123);t.startBattle();t.performFrame();t.update(90);t.render();return {id:t.state.combat.signatureFx.id,pose:t.mechPose('player',t.FRAMES[frame].family)};},frame));
   await canvas.screenshot({path:`output/combat-feedback/signature-${frame}.png`});
 }
 check(new Set(signatures.map(s=>s.id)).size===9&&new Set(signatures.map(s=>s.pose.kind)).size===9,'Frame actions lack individual choreography');
 await setup();
 const contact=await page.evaluate(()=>{const t=window.test,b=t.state.combat;t.triggerMech('player','hit',1);t.update(60);b.contacts={player:.39};const upper=t.mechPose('player','bulwark');b.contacts.player=.64;const lower=t.mechPose('player','bulwark');return {upper,lower};});check(contact.lower.bodyY>contact.upper.bodyY&&contact.upper.tilt>contact.lower.tilt,'Upper/lower hits have identical reactions');
 const hot=await page.evaluate(()=>{const t=window.test,b=t.state.combat;b.mechMotion={};b.heat=10;const warm=t.mechPose('player','bulwark');t.ventHeat(6,'Cooling test');t.render();return {warm,heat:b.heat,pulse:b.ventPulse};});check(hot.warm.glow==='#ff9456'&&hot.heat===4&&hot.pulse>0,'Heat/vent feedback missing');await canvas.screenshot({path:'output/combat-feedback/venting.png'});
 const pilot=await page.evaluate(()=>{const t=window.test,b=t.state.combat;b.turn=3;t.performFrame();t.render();return b.pilotSignal;});check(pilot>0,'Pilot ability activation missing');await canvas.screenshot({path:'output/combat-feedback/pilot-ability.png'});
 await setup();
 const reduced=await page.evaluate(()=>{const t=window.test,b=t.state.combat;t.state.settings.reducedMotion=true;b.enemyHp=1;t.strikeEnemy('Final strike',100,{unblockable:true});t.update(240);t.render();return t.mechPose('enemy','bulwark');});check(reduced.bodyX===0&&reduced.bodyY===0&&reduced.tilt===0,'Reduced motion shutdown moves chassis');await canvas.screenshot({path:'output/combat-feedback/reduced.png'});
 for(const [width,height] of [[1280,800],[700,900]]){await page.setViewportSize({width,height});await canvas.screenshot({path:`output/combat-feedback/layout-${width}.png`});}
 check(!errors.length,errors.join('\n'));console.log('PASS: activation, impacts, module recovery, win/loss/boss finish, pause/speed/save, no duplicate rewards, actual support links, four weapon motions, nine frame signatures, hit location, heat/venting, pilot ability, reduced motion, viewport rendering');
}finally{await browser.close();}
