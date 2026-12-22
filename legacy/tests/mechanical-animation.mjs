import {createRequire} from 'node:module';
import fs from 'node:fs';
const require=createRequire(import.meta.url);
let chromium;try{({chromium}=require('playwright'));}catch{({chromium}=require('../../project-food-animals/node_modules/playwright'));}
const source=fs.readFileSync('src/game.js','utf8');
const body=source.replace(/function loop\(now\)\{[\s\S]*?\}requestAnimationFrame\(loop\);render\(\);/,'render();').replace(/\}\)\(\);\s*$/,'window.test={state,resetRun,startBattle,advanceCombatBeat,update,render,triggerMech,mechPose,FRAMES};})();');
const browser=await chromium.launch({headless:true});
try{
 const page=await browser.newPage({viewport:{width:2560,height:1600}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.route('**/src/game.js',r=>r.fulfill({body,contentType:'text/javascript'}));await page.goto(process.env.GAME_URL||'http://localhost:8174/');
 await page.waitForFunction(()=>Object.values(JSON.parse(window.render_game_to_text()).artLoaded).every(Boolean));
 const check=(ok,msg)=>{if(!ok)throw Error(msg);},canvas=page.locator('canvas');
 fs.mkdirSync('output/mechanical',{recursive:true});
 const poses=[];
 for(let frame=0;frame<9;frame++){
   const result=await page.evaluate(frame=>{const t=window.test;t.state.frame=frame;t.state.pilot=Math.floor(frame/3);t.state.guideEnabled=false;t.resetRun(123);t.startBattle();t.state.combat.timer=-1000;t.render();const before=document.querySelector('canvas').toDataURL();t.update(200);t.render();const changed=before!==document.querySelector('canvas').toDataURL();t.triggerMech('player',frame<3?'fire':frame<6?'slash':'strike');t.triggerMech('enemy','hit',.8);t.update(80);t.render();return {changed,pose:t.mechPose('player',t.FRAMES[frame].family)};},frame);
   check(result.changed,'No visible idle motion for frame '+frame);poses.push(result.pose);
   await canvas.screenshot({path:`output/mechanical/frame-${frame}.png`});
 }
 check(new Set(poses.map(p=>p.bodyX)).size>=3,'Families share one generic motion');
 const timing=await page.evaluate(()=>{
   const t=window.test;t.state.frame=0;t.resetRun(123);t.startBattle();const b=t.state.combat;
   b.mechMotion={};b.timer=500;const windup=t.mechPose('player','bulwark');
   b.timer=0;t.advanceCombatBeat();const initial=t.mechPose('enemy','bulwark');t.update(210);const impact=t.mechPose('enemy','bulwark');
   const duration=Math.max(...b.actionFx.map(f=>f.duration));t.update(290);const cleared=b.actionFx.length===0;
   b.mechMotion={player:{kind:'strike',age:.06,strength:1}};
   const bastion=t.mechPose('player','bulwark','bulwark-bastion'),breacher=t.mechPose('player','bulwark','bulwark-breacher');
   return {windup,initial,impact,duration,cleared,distinct:bastion.bodyX!==breacher.bodyX};
 });
 check(timing.windup.kind==='windup'&&timing.windup.windup>0,'Upcoming attack has no anticipation');
 check(timing.initial.kind!=='hit'&&timing.impact.kind==='hit','Impact is not aligned to projectile arrival');
 check(timing.duration<.56&&timing.cleared,'Effects overrun the next combat beat');check(timing.distinct,'Variants share identical strike motion');
 const controls=await page.evaluate(()=>{
   const t=window.test;t.resetRun(123);t.startBattle();t.state.combat.timer=-1000;t.triggerMech('player','fire');t.update(80);t.state.paused=true;t.render();const image=document.querySelector('canvas').toDataURL(),clock=t.state.combat.mechClock;t.update(500);t.render();const frozen=image===document.querySelector('canvas').toDataURL()&&clock===t.state.combat.mechClock;
   t.state.paused=false;t.state.settings.reducedMotion=true;t.render();const reduced=document.querySelector('canvas').toDataURL();t.update(100);t.render();const still=reduced===document.querySelector('canvas').toDataURL();const pose=t.mechPose('player','tide');
   t.state.settings.reducedMotion=false;t.state.speed=1;let before=t.state.combat.mechClock;t.update(50);const normal=t.state.combat.mechClock-before;t.state.speed=2;before=t.state.combat.mechClock;t.update(50);const fast=t.state.combat.mechClock-before;t.state.speed=1;
   delete t.state.combat.mechClock;delete t.state.combat.mechMotion;t.update(10);t.render();return {frozen,still,pose,normal,fast};
 });
 check(controls.frozen,'Pause did not freeze rendered frame motion');check(controls.still&&controls.pose.bodyX===0&&controls.pose.limb===0,'Reduced motion still animates frames');check(Math.abs(controls.fast-controls.normal*2)<1e-6,'Speed does not scale the mechanical clock');
 // Presentation must not alter damage, choices, or the outcome.
 const outcomes=await page.evaluate(()=>{const t=window.test,rows=[];for(let frame=0;frame<9;frame++){const pair=[];for(const reduced of [false,true]){t.state.frame=frame;t.state.pilot=Math.floor(frame/3);t.resetRun(123);t.state.settings.reducedMotion=reduced;t.startBattle();let count=0;while(t.state.mode==='battle'&&count++<400)t.advanceCombatBeat();const b=t.state.combat;pair.push([t.state.mode,b.playerHp,b.enemyHp,b.turn,JSON.stringify(b.contributions)]);}rows.push(JSON.stringify(pair[0])===JSON.stringify(pair[1]));}return rows;});check(outcomes.every(Boolean),'Animation setting changed combat results');
 await page.evaluate(()=>{const t=window.test;t.state.frame=0;t.state.settings.reducedMotion=false;t.resetRun(123);t.state.wave=7;t.startBattle();t.state.combat.timer=-1000;t.triggerMech('enemy','fire');t.update(90);t.render();});await canvas.screenshot({path:'output/mechanical/boss.png'});
 for(const [width,height] of [[1280,800],[700,900]]){await page.setViewportSize({width,height});await canvas.screenshot({path:`output/mechanical/boss-${width}.png`});}
 check(!errors.length,errors.join('\n'));console.log('PASS: nine visibly animated frames, family-specific poses, frozen pause, stationary reduced motion, 2x clock, old-save compatibility, unchanged outcomes, boss rendering');
}finally{await browser.close();}
