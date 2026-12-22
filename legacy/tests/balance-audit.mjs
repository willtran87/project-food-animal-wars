import {createRequire} from 'node:module';
import fs from 'node:fs';
const require=createRequire(import.meta.url);
let chromium;
try {({chromium}=require('playwright'));} catch {({chromium}=require('../../project-food-animals/node_modules/playwright'));}
const source=fs.readFileSync('src/game.js','utf8');
// Run the real combat rules without rendering or saving thousands of simulated actions.
const body=source.replace(/function loop\(now\)\{[\s\S]*?\}requestAnimationFrame\(loop\);render\(\);/,'render();').replace(/\}\)\(\);\s*$/,'window.audit={state,resetRun,startBattle,advanceCombatBeat,addItem,canPlace,buildStats,FRAMES};render=()=>{};saveRun=()=>{};})();');
const browser=await chromium.launch({headless:true});
try {
  const page=await browser.newPage(),errors=[];page.on('pageerror',e=>errors.push(String(e)));
  await page.route('**/src/game.js',r=>r.fulfill({body,contentType:'text/javascript'}));
  await page.goto(process.env.GAME_URL||'http://localhost:8174/');
  const results=[];
  for(let frame=0;frame<9;frame++)results.push(...await page.evaluate(frame=>{
    const t=window.audit,rows=[];
    const builds={
      echo:[['cannon',1,0],['battery',3,0],['targeting',2,1],['echo_spindle',0,0],['coolant',4,0],['plating',3,1],['phase_capacitor',5,0]],
      cryo:[['cannon',0,0],['battery',2,0],['shock_rail',0,1],['cryo_tank',3,0],['plating',4,0],['coolant',4,1]],
      blood:[['cannon',0,0],['battery',2,0],['blood_pump',3,0],['repair',4,0],['coral_graft',3,1],['plating',0,1],['coolant',5,0]],
      lock:[['relay_optic',0,0],['targeting',1,0],['cannon',1,1],['battery',3,1],['plating',4,1],['repair',4,0],['coolant',5,0],['phase_capacitor',3,0]]
    };
    for(let pilot=0;pilot<3;pilot++)for(let seed=1;seed<=4;seed++)for(const wave of [1,3,6])for(let route=0;route<2;route++)for(const [build,layout] of Object.entries(builds))for(const ablated of [false,true]){
      t.state.frame=frame;t.state.pilot=pilot;t.resetRun(seed);t.state.items=[];t.state.nextUid=1;t.state.wave=wave;t.state.routeChoice=route;
      for(const [type,x,y] of layout){const item=t.addItem(type);if(!t.canPlace(item,x,y))throw Error('Invalid audit layout '+build);item.x=x;item.y=y;}
      if(ablated)t.state.items=t.state.items.filter(i=>i.type!==({echo:'echo_spindle',cryo:'cryo_tank',blood:'blood_pump',lock:'relay_optic'})[build]);
      t.state.runHull=t.buildStats().hp;t.startBattle();let actions=0;while(t.state.mode==='battle'&&actions++<1200)t.advanceCombatBeat();
      const b=t.state.combat;rows.push({frame:t.FRAMES[frame].name,pilot,seed,sector:wave+1,route,formation:b.enemy.formation.id,build,ablated,win:t.state.mode==='reward',timeout:t.state.mode==='battle',turns:b.turn,hull:b.playerHp/b.playerMax,combos:b.comboTotals,contributions:b.contributions});
    }return rows;
  },frame));
  if(errors.length)throw Error(errors.join('\n'));
  const groups={};for(const r of results.filter(r=>!r.ablated)){const key=r.build;const g=groups[key]??={fights:0,wins:0,turns:0,hull:0,triggers:0};g.fights++;g.wins+=r.win?1:0;g.turns+=r.turns;g.hull+=r.hull;g.triggers+=Object.values(r.combos).reduce((n,c)=>n+c.count,0);}
  const report=['# Controlled build audit','', 'Four legal ten-cell inventories, all nine frames, all three pilots, four seeds, both routes in sectors 2, 4, and 7. Each fight starts at full hull with Standard directive and automatic intent targeting. These are isolated encounter probes, not campaign win rates or equal acquisition-cost builds. Results do not measure player enjoyment.','', '| Build | Wins / fights | Win rate | Mean cycles | Mean hull remaining | Combo activations |','| --- | --- | --- | --- | --- | --- |'];
  for(const [name,g] of Object.entries(groups))report.push(`| ${name} | ${g.wins} / ${g.fights} | ${(100*g.wins/g.fights).toFixed(1)}% | ${(g.turns/g.fights).toFixed(1)} | ${(100*g.hull/g.fights).toFixed(1)}% | ${g.triggers} |`);
  report.push('', '## By frame', '', '| Frame | Echo | Cryo | Blood | Lock |','| --- | --- | --- | --- | --- |');
  for(const frame of [...new Set(results.map(r=>r.frame))])report.push(`| ${frame} | ${Object.keys(groups).map(build=>{const rows=results.filter(r=>r.frame===frame&&r.build===build&&!r.ablated);return (100*rows.filter(r=>r.win).length/rows.length).toFixed(1)+'%';}).join(' | ')} |`);
  report.push('', '## Keystone removal check', '', 'Matched fights with only the named keystone removed, leaving its cells empty. This measures contribution within these layouts; it does not compare alternative purchases.', '', '| Removed module | Win-rate loss | Mean hull loss |', '| --- | --- | --- |');
  for(const build of Object.keys(groups)){const removed=results.filter(r=>r.build===build&&r.ablated),full=groups[build];report.push(`| ${{echo:'Echo Spindle',cryo:'Cryo Tank',blood:'Blood Pump',lock:'Relay Optic'}[build]} | ${(100*(full.wins/full.fights-removed.filter(r=>r.win).length/removed.length)).toFixed(1)} points | ${(100*(full.hull/full.fights-removed.reduce((n,r)=>n+r.hull,0)/removed.length)).toFixed(1)} points |`);}
  report.push('',`Unresolved fights after 1,200 actions: ${results.filter(r=>r.timeout).length}.`);
  report.push('', '## Interpretation', '', '- Updated for shared power, targeting order, frame bay masks, firing lanes, and campaign pressure traits. Layouts were repacked to be legal across all families; these results are not a direct before/after comparison with the earlier audit.', '- All fights use the Stable genome with no upgrades. The keystone-removal table measures each item within its particular arrangement, not the value of an alternative purchase.', '- Each probe starts at full hull and replaces the starter inventory. These are not campaign win rates, acquisition-cost comparisons, or independent player trials.', '- Use remaining hull, power shortages, and matched removal results alongside win rates. Validate campaign acquisition and carried damage before tuning a build from these probes alone.');
  fs.mkdirSync('output',{recursive:true});fs.writeFileSync('output/balance-audit.json',JSON.stringify(results));fs.writeFileSync('docs/BALANCE_AUDIT.md',report.join('\n')+'\n');console.log(JSON.stringify({fights:results.length,groups,timeouts:results.filter(r=>r.timeout).length}));
} finally {await browser.close();}
