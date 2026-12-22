(() => {
  "use strict";
  const canvas = document.getElementById("game");
  const ctx = canvas.getContext("2d");
  const W = 1400, H = 900;
  const C = { bg: "#101d22", panel: "#182b30", panel2: "#20383d", edge: "#45646a", cream: "#f2ead6", muted: "#a9c0bf", mint: "#94dfc0", gold: "#f5bd69", red: "#f08075", blue: "#8fcbea" };
  const PILOTS = [
    { id: "toast", name: "Toast Tortoise", call: "THE GUARDIAN", skill: "Shell Protocol", desc: "Gain 2 armor. Every third turn, gain 4 shield.", hp: 7, armor: 2, power: 0, image: "assets/pilots/toast-tortoise-fused-v1.png", color: "#d8ad69" },
    { id: "berry", name: "Berry Bat", call: "THE SKIRMISHER", skill: "Night Dive", desc: "Every third frame strike deals double damage.", hp: -2, armor: 0, power: 2, image: "assets/pilots/berry-bat-fused-v1.png", color: "#cc89bd" },
    { id: "sushi", name: "Sushi Seal", call: "THE MEDIC", skill: "Tidal Mend", desc: "Heal 4 HP after every third turn.", hp: 2, armor: 0, power: 0, image: "assets/pilots/sushi-seal-fused-v1.png", color: "#94cade" }
  ];
  const FRAMES = [
    { id:"bulwark-bastion", family:"bulwark", name:"Bastion", call:"BULWARK / FORTRESS", desc:"Plating circuits generate recurring shield.", ability:"Fortress Circuit", hp:57, armor:3, power:1, tempo:0, color:"#81d9dd", symbol:"▣", image:"assets/frames/variants/bulwark-bastion-v1.png", signature:"barrier_coil", starter:[["plating",0,0],["battery",2,0],["barrier_coil",0,1],["cannon",0,2]] },
    { id:"bulwark-furnace", family:"bulwark", name:"Furnace", call:"BULWARK / REDLINE", desc:"Heat feeds damage, but high heat burns hull.", ability:"Redline Reactor", hp:52, armor:2, power:2, tempo:0, color:"#f2a05a", symbol:"▣", image:"assets/frames/variants/bulwark-furnace-v1.png", signature:"kiln_core", starter:[["cannon",0,0],["battery",2,0],["kiln_core",3,0],["coolant",4,0]] },
    { id:"bulwark-breacher", family:"bulwark", name:"Breacher", call:"BULWARK / SIEGE", desc:"Drill attacks punch through enemy armor.", ability:"Armor Bore", hp:50, armor:2, power:3, tempo:0, color:"#e9b578", symbol:"▣", image:"assets/frames/variants/bulwark-breacher-v1.png", signature:"drill_lance", starter:[["drill_lance",0,0],["battery",2,0],["cannon",3,0],["plating",0,2]] },
    { id:"nightwing-razor", family:"wing", name:"Razor", call:"NIGHTWING / STRIKER", desc:"Linked blades strengthen the frame strike on even cycles.", ability:"Twin Slash", hp:38, armor:0, power:3, tempo:2, color:"#ed838c", symbol:"✦", image:"assets/frames/variants/nightwing-razor-v1.png", signature:"razor_talons", starter:[["razor_talons",0,0],["saw",1,0],["battery",2,0],["coolant",3,0]] },
    { id:"nightwing-signal", family:"wing", name:"Signal", call:"NIGHTWING / LOCK-ON", desc:"Targeting circuits mark enemies for amplified hits.", ability:"Signal Lock", hp:40, armor:0, power:2, tempo:1, color:"#c8a4ef", symbol:"✦", image:"assets/frames/variants/nightwing-signal-v1.png", signature:"relay_optic", starter:[["relay_optic",0,0],["targeting",1,0],["battery",2,0],["cannon",1,1],["coolant",4,1]] },
    { id:"nightwing-shade", family:"wing", name:"Shade", call:"NIGHTWING / AMBUSH", desc:"The first strike erupts from the signal veil.", ability:"Veil Ambush", hp:36, armor:0, power:3, tempo:2, color:"#a79bcf", symbol:"✦", image:"assets/frames/variants/nightwing-shade-v1.png", signature:"veil_drive", starter:[["saw",0,0],["battery",1,0],["veil_drive",2,0],["coolant",3,0],["capacitor",4,0]] },
    { id:"tidewalker-mender", family:"tide", name:"Mender", call:"TIDEWALKER / REPAIR", desc:"Living grafts repair hull through sustained fire.", ability:"Reconstruction", hp:45, armor:1, power:1, tempo:1, color:"#9bd7bb", symbol:"◈", image:"assets/frames/variants/tidewalker-mender-v1.png", signature:"coral_graft", starter:[["cannon",0,0],["battery",2,0],["repair",3,0],["coral_graft",4,0]] },
    { id:"tidewalker-condenser", family:"tide", name:"Condenser", call:"TIDEWALKER / CRYO", desc:"Cooling reservoirs crystallize into shield.", ability:"Cold Shield", hp:46, armor:1, power:2, tempo:1, color:"#84d5ed", symbol:"◈", image:"assets/frames/variants/tidewalker-condenser-v1.png", signature:"cryo_tank", starter:[["cannon",0,0],["battery",2,0],["cryo_tank",3,0],["coolant",4,0]] },
    { id:"tidewalker-splicer", family:"tide", name:"Splicer", call:"TIDEWALKER / SIPHON", desc:"The grafted probe steals life with each hit.", ability:"Siphon Strike", hp:43, armor:1, power:2, tempo:1, color:"#db8bc5", symbol:"◈", image:"assets/frames/variants/tidewalker-splicer-v1.png", signature:"siphon_probe", starter:[["saw",0,0],["battery",1,0],["repair",2,0],["siphon_probe",3,0]] }
  ];
  const FAMILIES = [{id:"bulwark",name:"BULWARK",desc:"Heavy armor"},{id:"wing",name:"NIGHTWING",desc:"Weapon-fed evasion"},{id:"tide",name:"TIDEWALKER",desc:"Living support"}];
  const COCKPITS = {
    bulwark: { x: .451, y: .263, w: .112, h: .167 },
    wing: { x: .533, y: .382, w: .083, h: .190 },
    tide: { x: .408, y: .216, w: .112, h: .225 }
  };
  const PILOT_FACE_CROPS = {
    toast: { x: .105, y: .22, w: .33, h: .43 },
    berry: { x: .445, y: .36, w: .32, h: .43 },
    sushi: { x: .10, y: .27, w: .36, h: .46 },
    cinder: { x: .18, y: .14, w: .39, h: .58 },
    maki: { x: .20, y: .18, w: .40, h: .59 },
    butterback: { x: .20, y: .12, w: .43, h: .59 },
    bramble: { x: .20, y: .16, w: .40, h: .58 },
    ration: { x: .34, y: .13, w: .39, h: .60 }
  };
  const ENEMY_PILOTS = {
    cinder: "assets/pilots/enemies/cinder-rat-v1.png",
    maki: "assets/pilots/enemies/maki-pup-v1.png",
    butterback: "assets/pilots/enemies/butterback-v1.png",
    bramble: "assets/pilots/enemies/bramble-bat-v1.png",
    ration: "assets/pilots/enemies/ration-hare-v1.png"
  };
  const ITEMS = {
    cannon: { name: "Pulse Cannon", short: "CANNON", shape: [2,1], color: "#ee997a", desc: "Fires for 5 each cycle; +2 heat. Battery route +3, adjacent Targeting +2.", attack: 5, heat: 2, weapon: true, image:"assets/items/cannon-v1.png" },
    saw: { name: "Arc Saw", short: "ARC SAW", shape: [1,2], color: "#dc8bc2", desc: "Cuts for 4 each cycle; +1 heat. Battery route +3, adjacent Targeting +2.", attack: 4, heat: 1, weapon: true, image:"assets/items/saw-v1.png" },
    battery: { name: "Battery", short: "BATTERY", shape: [1,1], color: "#e9c771", desc: "Powers one receiver +3, or SPLIT feeds two adjacent receivers at lower output.", image:"assets/items/battery-v1.png" },
    targeting: { name: "Targeting Chip", short: "TARGET", shape: [1,1], color: "#a8bbf2", desc: "LOCAL guides adjacent weapons +2. ROW/COLUMN feeds aligned weapons +1.", image:"assets/items/targeting-v1.png" },
    plating: { name: "Hull Plating", short: "PLATING", shape: [2,1], color: "#8ec5ba", desc: "Reactive: blocks 2 per enemy hit; 4 when powered by Battery.", armor: 2, image:"assets/items/plating-v1.png" },
    coolant: { name: "Coolant", short: "COOL", shape: [1,1], color: "#8ed9e7", desc: "LOCAL vents 3. ROW/COLUMN vents 1 plus 1 after each aligned weapon shot, twice per cycle.", cooling: 3, image:"assets/items/coolant-v1.png" },
    repair: { name: "Repair Kit", short: "REPAIR", shape: [1,1], color: "#b9df8d", desc: "Restores 2 hull after the enemy acts each cycle.", repair: 2, image:"assets/items/repair-v1.png" },
    capacitor: { name: "Capacitor", short: "CAPACITOR", shape: [1,2], color: "#f2bb8d", desc: "Arcs for 3 every other cycle; +1 heat.", attack: 3, heat: 1, image:"assets/items/capacitor-v1.png" },
    barrier_coil: {name:"Barrier Coil",short:"BARRIER",shape:[1,1],color:"#81d9dd",desc:"Every third cycle grants 4 shield; 6 beside Hull Plating.",image:"assets/items/barrier-coil-v1.png"},
    kiln_core: {name:"Kiln Core",short:"KILN",shape:[1,2],color:"#f2a05a",desc:"Burns for 3 every other cycle; +4 heat. Furnace feeds on heat.",attack:3,heat:4,image:"assets/items/kiln-core-v1.png"},
    drill_lance: {name:"Drill Lance",short:"DRILL",shape:[2,1],color:"#e9b578",desc:"Fires for 5 each cycle, pierces 2 armor; +2 heat.",attack:5,heat:2,weapon:true,image:"assets/items/drill-lance-v1.png"},
    razor_talons: {name:"Razor Talons",short:"TALONS",shape:[1,2],color:"#ed838c",desc:"Cuts for 4 each cycle; +1 heat. Razor frame strikes harder.",attack:4,heat:1,weapon:true,image:"assets/items/razor-talons-v1.png"},
    relay_optic: {name:"Relay Optic",short:"RELAY",shape:[1,1],color:"#c8a4ef",desc:"Bursts for 3 every third cycle. Beside Targeting: 8 damage and the next weapon gains 2 pierce.",image:"assets/items/relay-optic-v1.png"},
    veil_drive: {name:"Veil Drive",short:"VEIL",shape:[1,1],color:"#a79bcf",desc:"Opening ambush deals 9. Shade frame gains an opening strike bonus.",attack:2,image:"assets/items/veil-drive-v1.png"},
    coral_graft: {name:"Coral Graft",short:"GRAFT",shape:[1,2],color:"#9bd7bb",desc:"Restores 2 hull after the enemy acts each cycle.",repair:2,image:"assets/items/coral-graft-v1.png"},
    cryo_tank: {name:"Cryo Tank",short:"CRYO",shape:[1,2],color:"#84d5ed",desc:"Vents 3 heat, turning heat actually removed into shield (max 3). Place after hot weapons.",cooling:3,image:"assets/items/cryo-tank-v1.png"},
    siphon_probe: {name:"Siphon Probe",short:"SIPHON",shape:[1,2],color:"#db8bc5",desc:"Fires for 3 each cycle; +1 heat and heals 2 on hit.",attack:3,heat:1,weapon:true,image:"assets/items/siphon-probe-v1.png"},
    bone_mortar: {name:"Bone Mortar",short:"MORTAR",shape:[2,2],color:"#e2b789",desc:"Fires for 6 every other cycle; +4 heat. Third shell +5.",attack:6,heat:4,weapon:true,thirdBurst:5,image:"assets/items/bone-mortar-v1.png"},
    shock_rail: {name:"Shock Rail",short:"SHOCK",shape:[2,1],color:"#b7a7f1",desc:"Fires for 4 each cycle; +2 heat. Battery route adds 3, plus 3 on even cycles.",attack:4,heat:2,weapon:true,evenBurst:3,image:"assets/items/shock-rail-v1.png"},
    spore_canister: {name:"Spore Canister",short:"SPORES",shape:[1,2],color:"#b7d17e",desc:"Corrodes for 3 each cycle, bypassing armor, guard, and evasion.",corrosion:3,image:"assets/items/spore-canister-v1.png"},
    adrenal_gland: {name:"Adrenal Gland",short:"ADRENAL",shape:[1,1],color:"#ef8b87",desc:"Opening burst deals 5 on its own action; +1 heat.",openingDamage:5,heat:1,image:"assets/items/adrenal-gland-v1.png"},
    bone_plating: {name:"Ossuary Plate",short:"OSSUARY",shape:[2,1],color:"#d8c6ab",desc:"Reactive: blocks 3 per enemy hit; adds 1 heat when it blocks.",armor:3,heat:1,image:"assets/items/bone-plating-v1.png"},
    cryo_nozzle: {name:"Cryo Nozzle",short:"NOZZLE",shape:[1,1],color:"#84d5ed",desc:"Vents 2 heat each cycle. Beside Coolant, weakens enemy hits by 1.",cooling:2,slow:1,image:"assets/items/cryo-nozzle-v1.png"},
    phase_capacitor: {name:"Phase Capacitor",short:"PHASE",shape:[1,1],color:"#acc3f5",desc:"Starts battle with 1 shield; 4 when powered by Battery.",openingShield:1,image:"assets/items/phase-capacitor-v1.png"},
    field_stitcher: {name:"Field Stitcher",short:"STITCH",shape:[1,2],color:"#a6d9b2",desc:"Weaves 1 shield before enemy, heals 1 after; plating link gives 2 shield.",repair:1,recurringShield:1,image:"assets/items/field-stitcher-v1.png"},
    leech_pod: {name:"Leech Pod",short:"LEECH",shape:[1,1],color:"#e593b7",desc:"Reactive: heals 2 on adjacent weapon hits, up to 4 per cycle.",leech:2,image:"assets/items/leech-pod-v1.png"},
    blood_pump: {name:"Blood Pump",short:"PUMP",shape:[1,1],color:"#e87e84",desc:"Stores actual healing from adjacent modules (max 6). Next pulse deals 1 + stored healing; drains 1 hull after attacks.",attack:1,hullDrain:1,image:"assets/items/blood-pump-v1.png"},
    echo_spindle: {name:"Echo Spindle",short:"ECHO",shape:[1,2],color:"#f0b261",desc:"Every third cycle from cycle 2, repeats the first adjacent weapon at half base power. Carrion costs 2 hull.",image:"assets/items/echo-spindle-v1.png"},
    scrambler_parasite: {name:"Scrambler Parasite",short:"SCRAM",shape:[1,1],color:"#da73e4",desc:"Every third cycle from cycle 1, cancels the rival module's announced move. Earlier guard still counts until this acts.",image:"assets/items/scrambler-parasite-v1.png"},
    carrion_engine: {name:"Carrion Engine",short:"CARRION",shape:[2,2],color:"#e16a6d",desc:"Every third cycle, spends 4 hull to fire for 16, pierce 2 armor, and add 4 heat. Needs at least 5 hull.",attack:16,heat:4,weapon:true,image:"assets/items/carrion-engine-v1.png"},
    mirror_carapace: {name:"Mirror Carapace",short:"MIRROR",shape:[2,1],color:"#a9dce8",desc:"Blocks up to 4 from its first enemy hit each cycle, then counters for blocked damage +2, ignoring armor.",image:"assets/items/mirror-carapace-v1.png"}
  };
  const REWARD_POOLS = [
    ["carrion_engine","bone_mortar","shock_rail","spore_canister","adrenal_gland","cannon","saw"],
    ["bone_plating","mirror_carapace","cryo_nozzle","phase_capacitor","field_stitcher","plating","coolant"],
    ["battery","targeting","echo_spindle","scrambler_parasite","leech_pod","blood_pump","repair","capacitor"]
  ];
  const REWARD_ROLES = ["RIVAL ATK","RIVAL DEF","ROUTE CACHE"];
  const PORTS = ["auto","up","right","down","left","split"];
  const PORT_GLYPHS = {auto:"A",up:"↑",right:"→",down:"↓",left:"←",split:"S"};
  const FEED_MODES = ["local","row","column"];
  const FEED_GLYPHS = {local:"L",row:"R",column:"C"};
  const SECTORS = [
    {name:"Ash Canteen",rule:"Stable circuits. Build your opening loadout.",id:"stable"},
    {name:"Flooded Protein Docks",rule:"AUTO Battery routes add 1 heat to powered weapon shots. Aim the outlet to insulate it.",id:"flood"},
    {name:"Blackout Carnival",rule:"Unpowered weapon shots lose 1 damage. Route Battery output to your main gun.",id:"blackout"},
    {name:"Cryo Nursery",rule:"Cooling modules vent 1 less heat. Build spare cooling or use Cryo grafts.",id:"cryo"},
    {name:"Lattice Scar",rule:"Fused and scarred weapon shots add 1 heat. Manage your grafts.",id:"scar"}
  ];
  const FRAME_SOCKETS = {
    "bulwark-bastion":[[0,0,"armor"],[0,2,"weapon"]],"bulwark-furnace":[[0,0,"weapon"],[4,0,"cooling"]],"bulwark-breacher":[[0,0,"weapon"],[0,2,"armor"]],
    "nightwing-razor":[[0,0,"weapon"],[3,0,"cooling"]],"nightwing-signal":[[1,1,"weapon"],[1,0,"targeting"]],"nightwing-shade":[[0,0,"weapon"],[3,0,"cooling"]],
    "tidewalker-mender":[[0,0,"weapon"],[4,0,"repair"]],"tidewalker-condenser":[[0,0,"weapon"],[4,0,"cooling"]],"tidewalker-splicer":[[0,0,"weapon"],[2,0,"repair"]]
  };
  const SOCKET_LABELS = {armor:"ARMOR +1 BLOCK",weapon:"WEAPON +1 HIT",cooling:"COOLING +1 VENT",repair:"REPAIR +1 HULL",targeting:"TARGET +1 HIT"};
  const SOCKET_SHORT = {armor:"ARM",weapon:"WPN",cooling:"VENT",repair:"MED",targeting:"AIM"};
  const FUSION_MODS = {
    septic:{prefix:"Septic",donor:"spore_canister",label:"SEPTIC · 3",effect:"After firing, deals 2 corrosion through armor and guard; +1 heat."},
    cryo:{prefix:"Cryo",donor:"coolant",label:"CRYO · 3",effect:"Vents 3 heat before firing but loses 1 base damage."}
  };
  // The backpack is read from top-left to bottom-right. Passive modules react to a linked action.
  const MODULE_RHYTHM = {
    cannon:[1,1],saw:[1,1],targeting:[1,1],coolant:[1,1],capacitor:[2,1],barrier_coil:[3,3],kiln_core:[2,1],
    drill_lance:[1,1],razor_talons:[1,1],relay_optic:[3,3],veil_drive:[0,1],cryo_tank:[1,1],
    siphon_probe:[1,1],bone_mortar:[2,1],shock_rail:[1,1],spore_canister:[1,1],adrenal_gland:[0,1],
    cryo_nozzle:[1,1],field_stitcher:[1,1],blood_pump:[1,1],echo_spindle:[3,2],scrambler_parasite:[3,1],carrion_engine:[3,1]
  };
  const ATTACK_MODULES = new Set(["cannon","saw","capacitor","kiln_core","drill_lance","razor_talons","relay_optic","veil_drive","siphon_probe","bone_mortar","shock_rail","spore_canister","adrenal_gland","blood_pump","carrion_engine"]);
  // Alpha-threshold bounds keep each generated object legible at backpack scale.
  const ITEM_CROPS = {
    adrenal_gland:[53,36,1227,1199],barrier_coil:[31,62,1226,1198],battery:[106,115,1150,1155],blood_pump:[68,19,1197,1219],
    bone_mortar:[13,85,1238,1190],bone_plating:[19,219,1237,1078],cannon:[21,251,1239,1004],capacitor:[338,24,907,1230],
    coolant:[296,9,977,1247],coral_graft:[343,14,973,1246],cryo_nozzle:[150,84,1168,1194],cryo_tank:[287,17,983,1243],
    drill_lance:[5,201,1247,1038],field_stitcher:[202,13,1091,1239],kiln_core:[348,20,911,1204],leech_pod:[84,14,1224,1235],
    phase_capacitor:[79,55,1175,1200],plating:[20,250,1237,1097],razor_talons:[108,66,1213,1205],relay_optic:[27,7,1227,1227],
    repair:[67,68,1210,1176],saw:[265,30,1064,1225],shock_rail:[28,337,1236,935],siphon_probe:[6,7,1239,1240],
    spore_canister:[373,0,916,1229],targeting:[170,115,1081,1147],veil_drive:[50,99,1206,1142],
    echo_spindle:[63,13,1010,1514],scrambler_parasite:[0,21,1239,1254],carrion_engine:[0,0,1253,1254],mirror_carapace:[0,8,1768,887]
  };
  const ENEMIES = [
    { name: "Stray Collector", pilot:"cinder", pilotName:"Cinder Rat", subtitle:"ASH COLLECTOR", threat:"Hook, brace, then an armor-piercing slam", hp:52, attack:7, armor:0, color:"#c89479", frame:"bulwark-breacher", pattern:["jab","windup","slam"], loadout:[{uid:"hook",type:"saw",x:0,y:0,actions:["jab"]},{uid:"guard",type:"barrier_coil",x:2,y:0,actions:["windup"]},{uid:"breach",type:"drill_lance",x:3,y:0,actions:["slam"]}], outcome:"Cinder Rat cuts loose from the collector harness." },
    { name: "Maki Pup Corsair", pilot:"maki", pilotName:"Maki Pup", subtitle:"SIGNAL-BOUND CORSAIR", threat:"Twin strikes and a weapon-jamming pulse", hp:66, attack:8, armor:1, color:"#94cade", frame:"tidewalker-splicer", pattern:["jab","double","jam"], loadout:[{uid:"hook",type:"cannon",x:0,y:0,actions:["jab"]},{uid:"twin",type:"saw",x:2,y:0,actions:["double"]},{uid:"signal",type:"relay_optic",x:4,y:0,actions:["jam"]},{uid:"hull",type:"plating",x:0,y:2,armor:true}], outcome:"Maki Pup's signal leash breaks." },
    { name: "Butterback Warden", pilot:"butterback", pilotName:"Butterback", subtitle:"HEAVY WAR FRAME", threat:"Braces, breaches armor, then repairs", hp:78, attack:10, armor:2, color:"#d8ad69", frame:"bulwark-bastion", pattern:["brace","slam","repair"], loadout:[{uid:"guard",type:"barrier_coil",x:0,y:0,actions:["brace"]},{uid:"breach",type:"drill_lance",x:1,y:0,actions:["slam"]},{uid:"graft",type:"coral_graft",x:4,y:0,actions:["repair"]},{uid:"hull",type:"plating",x:0,y:2,armor:true}], outcome:"Butterback's emergency cradle opens." },
    { name: "Bramble Bat Ace", pilot:"bramble", pilotName:"Bramble Bat", subtitle:"SIGNAL-BOUND INTERCEPTOR", threat:"Evades, dives, then leaves a bleeding wound", hp:86, attack:11, armor:1, color:"#c5a2cc", frame:"nightwing-razor", pattern:["evade","slash","rake"], loadout:[{uid:"veil",type:"veil_drive",x:0,y:0,actions:["evade"]},{uid:"dive",type:"razor_talons",x:2,y:0,actions:["slash"]},{uid:"rend",type:"spore_canister",x:3,y:0,actions:["rake"]},{uid:"hull",type:"plating",x:0,y:2,armor:true}], outcome:"Bramble Bat escapes the interceptor shell." },
    { name: "Signal Warden", pilot:"ration", pilotName:"Ration Hare", subtitle:"LAST COMMAND NODE", threat:"Shield-breaking pulses; overload below half hull", hp:114, attack:13, armor:2, color:"#ef927e", image:"assets/frames/signal-warden-v1.png", pattern:["pulse","brace","siphon"], phasePattern:["pulse","overload","siphon"], loadout:[{uid:"pulse",type:"shock_rail",x:0,y:0,actions:["pulse"]},{uid:"guard",type:"barrier_coil",x:2,y:0,actions:["brace"]},{uid:"siphon",type:"siphon_probe",x:3,y:0,actions:["siphon"]},{uid:"overload",type:"kiln_core",x:4,y:0,actions:["overload"]},{uid:"hull",type:"bone_plating",x:0,y:2,armor:true}], outcome:"Ration Hare is severed from the command lattice." }
  ];
  const BASE_ROUTES = [
    [{sector:SECTORS[0],enemy:ENEMIES[0],label:"ASH CANTEEN"}],
    [
      {sector:SECTORS[1],enemy:ENEMIES[1],label:"FLOODED DOCKS",boon:"COLD GEAR SALVAGE",rewardFocus:{role:1,items:["cryo_nozzle","coolant","field_stitcher","phase_capacitor"]}},
      {sector:{name:"Blackout Causeway",id:"blackout",rule:"Unpowered weapon shots lose 1 damage. Aim Battery output before the signal dies."},enemy:{...ENEMIES[1],name:"Maki Pup Blockade",frame:"nightwing-signal",threat:"Signal jam, twin strike, then a hook",hp:61,attack:9,armor:0,pattern:["jam","double","jab"],outcome:"Maki Pup slips out of the blackout checkpoint."},label:"BLACKOUT CAUSEWAY",boon:"SIGNAL GEAR SALVAGE",rewardFocus:{role:2,items:["targeting","scrambler_parasite","battery","echo_spindle"]}}
    ],
    [
      {sector:SECTORS[2],enemy:ENEMIES[2],label:"BLACKOUT CARNIVAL",boon:"POWER GEAR SALVAGE",rewardFocus:{role:2,items:["battery","targeting","scrambler_parasite","capacitor"]}},
      {sector:{name:"Cryo-Dairy Vault",id:"cryo",rule:"Cooling modules vent 1 less heat. Shield and armor can cover the lost cooling."},enemy:{...ENEMIES[2],name:"Butterback Ice Warden",frame:"tidewalker-condenser",threat:"Armor breach, frozen brace, then field repair",hp:72,attack:11,armor:1,pattern:["slam","brace","repair"],outcome:"Butterback's cryo harness releases."},label:"CRYO-DAIRY VAULT",boon:"SHIELD GEAR SALVAGE",rewardFocus:{role:1,items:["phase_capacitor","field_stitcher","coolant","mirror_carapace"]}}
    ],
    [
      {sector:SECTORS[3],enemy:ENEMIES[3],label:"CRYO NURSERY",boon:"CRYO GEAR SALVAGE",rewardFocus:{role:1,items:["coolant","cryo_nozzle","phase_capacitor","field_stitcher"]}},
      {sector:{name:"Overflowed Quay",id:"flood",rule:"AUTO Battery routes add 1 heat to powered weapon shots. An aimed outlet stays insulated."},enemy:{...ENEMIES[3],name:"Bramble Bat Smuggler",frame:"nightwing-shade",threat:"Bleeding rake, veil step, then dive slash",hp:81,attack:12,armor:0,pattern:["rake","evade","slash"],outcome:"Bramble Bat cuts the flooded cargo tether."},label:"OVERFLOWED QUAY",boon:"HEAVY WEAPON SALVAGE",rewardFocus:{role:0,items:["shock_rail","spore_canister","bone_mortar","carrion_engine"]}}
    ],
    [{sector:SECTORS[4],enemy:ENEMIES[4],label:"LATTICE SCAR"}]
  ];
  const ROUTES = [
    BASE_ROUTES[0],
    [
      {sector:{name:"Ash Foundry",id:"flood",rule:"AUTO Battery routes add 1 heat to powered shots. Direct an outlet to insulate it."},enemy:{...ENEMIES[0],name:"Cinder Rat Foundry Crew",frame:"bulwark-furnace",threat:"Brace, burning hook, then a breaching slam",hp:61,attack:8,armor:1,pattern:["windup","jab","slam"],outcome:"Cinder Rat escapes the foundry's control rig."},label:"ASH FOUNDRY",boon:"ARMOR SALVAGE",rewardFocus:{role:1,items:["plating","bone_plating","mirror_carapace","phase_capacitor"]}},
      {sector:{name:"Signal Drain",id:"blackout",rule:"Unpowered weapon shots lose 1 damage. Route power through the dark."},enemy:{...ENEMIES[0],name:"Cinder Rat Interceptor",frame:"nightwing-signal",threat:"Hook, breaching slam, then guard",hp:57,attack:9,armor:0,pattern:["jab","slam","windup"],outcome:"Cinder Rat tears free of the interceptor harness."},label:"SIGNAL DRAIN",boon:"POWER SALVAGE",rewardFocus:{role:2,items:["battery","targeting","echo_spindle","capacitor"]}}
    ],
    BASE_ROUTES[1].map(route=>({...route,enemy:{...route.enemy,hp:route.enemy.hp+12,attack:route.enemy.attack+1}})),
    [
      {sector:{name:"Signal Kennel",id:"blackout",rule:"Unpowered weapon shots lose 1 damage. Aim the Battery before the jam."},enemy:{...ENEMIES[1],name:"Maki Pup Jammer",frame:"nightwing-signal",threat:"Jam, twin strike, then hook",hp:78,attack:10,armor:1,pattern:["jam","double","jab"],outcome:"Maki Pup severs the kennel signal."},label:"SIGNAL KENNEL",boon:"CONTROL SALVAGE",rewardFocus:{role:2,items:["targeting","scrambler_parasite","echo_spindle","battery"]}},
      {sector:{name:"Brine Spillway",id:"flood",rule:"AUTO Battery routes add 1 heat to powered shots. An aimed outlet stays insulated."},enemy:{...ENEMIES[1],name:"Maki Pup Spillway Raider",frame:"tidewalker-condenser",threat:"Twin strike, hook, then a jam",hp:75,attack:10,armor:2,pattern:["double","jab","jam"],outcome:"Maki Pup abandons the spillway frame."},label:"BRINE SPILLWAY",boon:"COOLING SALVAGE",rewardFocus:{role:1,items:["coolant","cryo_nozzle","phase_capacitor","field_stitcher"]}}
    ],
    BASE_ROUTES[2].map(route=>({...route,enemy:{...route.enemy,hp:route.enemy.hp+20,attack:route.enemy.attack+1}})),
    [
      {sector:{name:"Butterback Barracks",id:"scar",rule:"Grafted and scarred weapon shots add 1 heat. Keep their fever controlled."},enemy:{...ENEMIES[2],name:"Butterback Siege Marshal",frame:"bulwark-breacher",threat:"Armor breach, repair, then brace",hp:102,attack:12,armor:2,pattern:["slam","repair","brace"],outcome:"Butterback's siege cradle unlocks."},label:"SIEGE BARRACKS",boon:"HEAVY WEAPON SALVAGE",rewardFocus:{role:0,items:["shock_rail","bone_mortar","carrion_engine","drill_lance"]}},
      {sector:{name:"Cryo Silo",id:"cryo",rule:"Cooling modules vent 1 less heat. Armor can buy time for cold support."},enemy:{...ENEMIES[2],name:"Butterback Cryo Marshal",frame:"tidewalker-condenser",threat:"Frozen brace, armor breach, then repair",hp:98,attack:12,armor:2,pattern:["brace","slam","repair"],outcome:"Butterback is released from the cryo silo."},label:"CRYO SILO",boon:"REPAIR SALVAGE",rewardFocus:{role:1,items:["coolant","field_stitcher","phase_capacitor","mirror_carapace"]}}
    ],
    BASE_ROUTES[3].map(route=>({...route,enemy:{...route.enemy,hp:route.enemy.hp+26,attack:route.enemy.attack+1}})),
    BASE_ROUTES[4].map(route=>({...route,enemy:{...route.enemy,hp:route.enemy.hp+35,attack:route.enemy.attack+2}}))
  ];
  function currentRoute(){return ROUTES[state.wave]?.[state.routeChoice]||ROUTES[state.wave]?.[0]||ROUTES[0][0];}
  const encounterCache=new Map();
  const FORMATIONS=[
    {id:"screened",name:"SCREENED",desc:"Plating protects nearby modules from strain. Breach it first."},
    {id:"raider",name:"RAIDERS",desc:"Heavy attack opens; rear gear is hunted. Lower hull, +1 attack."},
    {id:"regenerator",name:"REPAIR WING",desc:"The graft restores 7 hull on repair moves. Focus it or burst."}
  ];
  function encounterFor(wave,routeIndex,seed=state.runSeed){
    const base=(ROUTES[wave]?.[routeIndex]||ROUTES[wave]?.[0]||ROUTES[0][0]).enemy;
    if(wave===0||wave===ROUTES.length-1)return base;
    const key=`${seed}:${wave}:${routeIndex}`;if(encounterCache.has(key))return encounterCache.get(key);
    const formation=FORMATIONS[seedHash("formation:"+key)%FORMATIONS.length];
    const enemy={...base,formation,pattern:[...base.pattern],loadout:base.loadout.map(item=>({...item,actions:item.actions?[...item.actions]:undefined})),threat:formation.desc};
    if(formation.id==="screened"){
      if(!enemy.loadout.some(item=>item.armor)){enemy.loadout.push({uid:"screen",type:"plating",armor:true});enemy.armor=Math.max(1,enemy.armor);}
      enemy.hp=Math.max(1,enemy.hp-4);
      const guard=enemy.pattern.findIndex(key=>["brace","windup"].includes(key));if(guard>0)enemy.pattern=[...enemy.pattern.slice(guard),...enemy.pattern.slice(0,guard)];
    }else if(formation.id==="raider"){
      enemy.hp=Math.max(1,enemy.hp-6);enemy.attack++;enemy.pressure={kind:"flank",label:"RAIDERS HUNT REAR GEAR"};
      const heavy=enemy.pattern.findIndex(key=>["slam","double","rake","slash"].includes(key));if(heavy>0)enemy.pattern=[...enemy.pattern.slice(heavy),...enemy.pattern.slice(0,heavy)];
    }else{
      enemy.hp+=4;enemy.attack=Math.max(1,enemy.attack-1);
      if(!enemy.pattern.includes("repair")){const replace=enemy.pattern.find(key=>["brace","windup","evade"].includes(key))||enemy.pattern.at(-1);enemy.pattern=enemy.pattern.map(key=>key===replace?"repair":key);enemy.loadout=enemy.loadout.map(item=>({...item,actions:item.actions?.filter(key=>key!==replace)})).filter(item=>item.armor||item.actions?.length);enemy.loadout.push({uid:"medic",type:"coral_graft",actions:["repair"]});}
    }
    const used=new Set(),ordered=[...enemy.loadout].sort((a,b)=>formation.id==="screened"?Number(!!b.armor)-Number(!!a.armor):formation.id==="regenerator"?Number(b.type==="coral_graft")-Number(a.type==="coral_graft"):0);
    for(const item of ordered){const [w,h]=ITEMS[item.type].shape,spots=[];for(let y=0;y<=4-h;y++)for(let x=0;x<=6-w;x++)spots.push({x,y,score:formation.id==="screened"?Math.abs(x+w/2-3)+Math.abs(y+h/2-2):formation.id==="raider"?-(Math.abs(x+w/2-3)+Math.abs(y+h/2-2)):y*6+(5-x)});spots.sort((a,b)=>a.score-b.score||a.y-b.y||a.x-b.x);const spot=spots.find(({x,y})=>{for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++)if(used.has(xx+","+yy))return false;return true;});if(!spot)throw Error("Enemy formation does not fit");item.x=spot.x;item.y=spot.y;for(let y=item.y;y<item.y+h;y++)for(let x=item.x;x<item.x+w;x++)used.add(x+","+y);}
    encounterCache.set(key,enemy);return enemy;
  }
  function currentEnemy(){return state.practice&&state.combat?.enemy?.practice?state.combat.enemy:encounterFor(state.wave,state.routeChoice);}
  function enemyCover(b,item){return b.enemy.formation?.id==="screened"&&!item.armor?b.enemy.loadout.find(other=>other.armor&&!moduleOffline(b,other)&&adjacent(other,item)):null;}
  function currentSector(){return currentRoute().sector;}
  const SABOTAGE = {
    cinder:{kind:"edge",label:"HUNTS EXPOSED EDGE GEAR"},
    maki:{kind:"power",label:"HUNTS POWERED MODULES"},
    butterback:{kind:"armor",label:"CRACKS ARMOR AND COVER"},
    bramble:{kind:"flank",label:"RAIDS THE REAR ROW"},
    ration:{kind:"core",label:"TARGETS THE STRONGEST WEAPON"}
  };
  function sabotageFor(enemy){return enemy.pressure||SABOTAGE[enemy.pilot]||SABOTAGE.cinder;}
  function chooseRoute(index){if(state.mode!=="prep"||!ROUTES[state.wave]?.[index])return;state.routeChoice=index;state.targetProtocol="intent";state.message=`Route: ${currentRoute().label}. ${currentEnemy().threat} ${currentRoute().boon||"Mixed salvage"}.`;render();}
  const BEAT_MS = 560;
  // Facing is defined by the leading weapon or forward hull, not screen position.
  const FRAME_ORIENTATION = {
    "bulwark-bastion":{facing:1,muzzle:[.98,.45]},
    "bulwark-furnace":{facing:1,muzzle:[.98,.45]},
    "bulwark-breacher":{facing:1,muzzle:[.97,.43]},
    "nightwing-razor":{facing:1,muzzle:[.89,.56]},
    "nightwing-signal":{facing:1,muzzle:[.98,.54]},
    "nightwing-shade":{facing:1,muzzle:[.86,.56]},
    "tidewalker-mender":{facing:-1,muzzle:[.18,.39]},
    "tidewalker-condenser":{facing:-1,muzzle:[.19,.39]},
    "tidewalker-splicer":{facing:1,muzzle:[.97,.78]},
    boss:{facing:-1,muzzle:[.04,.51]}
  };
  const MECH_PROFILES = {
    "bulwark-bastion":{travel:.75,recoil:1.25,rate:.85,glow:"#81d9dd"},
    "bulwark-furnace":{travel:.9,recoil:1.1,rate:.95,glow:"#ffa15a"},
    "bulwark-breacher":{travel:1.25,recoil:.8,rate:.9,glow:"#e9b578"},
    "nightwing-razor":{travel:1.15,recoil:.6,rate:1.4,glow:"#ed838c"},
    "nightwing-signal":{travel:.65,recoil:.75,rate:1.15,glow:"#c8a4ef"},
    "nightwing-shade":{travel:1.45,recoil:.5,rate:1.6,glow:"#a79bcf"},
    "tidewalker-mender":{travel:.65,recoil:.6,rate:.8,glow:"#9bd7bb"},
    "tidewalker-condenser":{travel:.75,recoil:1,rate:.9,glow:"#84d5ed"},
    "tidewalker-splicer":{travel:1.1,recoil:.9,rate:1.1,glow:"#db8bc5"},
    boss:{travel:.7,recoil:1.4,rate:.7,glow:"#ff887e"}
  };
  const BREACH_STRAIN = 5;
  const DIRECTIVES = {
    standard:{name:"Standard",short:"BASELINE",effect:"Normal item damage, heat, frame strike, and strain."},
    redline:{name:"Redline",short:"+2 HIT · +1 HEAT",effect:"Each offensive item attack gains 2 damage and adds 1 heat."},
    fortify:{name:"Fortify",short:"BLOCK 3 · -2 FRAME",effect:"Absorb up to 3 from the first enemy hit each cycle; frame strike loses 2 damage."},
    hunter:{name:"Hunter",short:"-1 HIT · +1 STRAIN",effect:"Every player attack loses 1 damage but adds 1 extra strain when it connects."}
  };
  const BATTLE_GRID = {player:{x:109,y:665,cell:39},enemy:{x:1057,y:665,cell:39}};
  const portraits = new Map();
  for (const pilot of PILOTS) { const im = new Image(); im.src = pilot.image; im.onload = render; portraits.set(pilot.id, im); }
  for (const [id,path] of Object.entries(ENEMY_PILOTS)) { const im = new Image(); im.src = path; im.onload = render; portraits.set(id, im); }
  const frameImages = new Map();
  const animatedFrames=new Map();let animatedFramesReady=false,animatedFramesEnabled=true;
  fetch("assets/frames/animated/manifest.json").then(r=>{if(!r.ok)throw Error("Animation manifest unavailable");return r.json();}).then(async manifest=>{
    await Promise.all(Object.entries(manifest).map(([id,meta])=>new Promise(resolve=>{const art=new Image();art.onload=()=>{if(art.naturalWidth===meta.width*meta.columns&&art.naturalHeight===meta.height*2)animatedFrames.set(id,{...meta,art});resolve();};art.onerror=()=>resolve();art.src=meta.src;})));
  }).catch(()=>{}).finally(()=>{animatedFramesReady=true;render();});
  for (const frame of FRAMES) { const im = new Image(); im.src = frame.image; im.onload = render; frameImages.set(frame.id, im); }
  const itemImages = new Map();
  for (const [type,def] of Object.entries(ITEMS)) if(def.image) {const im=new Image();im.src=def.image;im.onload=render;itemImages.set(type,im);}
  const harvestScarImage=new Image();harvestScarImage.src="assets/items/harvest-scar-v1.png";harvestScarImage.onload=render;
  const bossImage = new Image(), bossCutout = document.createElement("canvas");
  bossImage.src = ENEMIES[4].image;
  bossImage.onload = () => {
    bossCutout.width=bossImage.naturalWidth;bossCutout.height=bossImage.naturalHeight;
    const mask=bossCutout.getContext("2d");mask.drawImage(bossImage,0,0);
    mask.globalCompositeOperation="destination-out";mask.beginPath();mask.ellipse(bossCutout.width*.50,bossCutout.height*.455,bossCutout.width*.057,bossCutout.height*.085,0,0,Math.PI*2);mask.fill();
    render();
  };
  const splashImage = new Image(); splashImage.src = "assets/backgrounds/splash-v1.png"; splashImage.onload = render;
  const arenaImage = new Image(); arenaImage.src = "assets/backgrounds/ash-canteen-arena-v1.png"; arenaImage.onload = render;
  const state = { mode: "splash", pilot: 0, frame: 0, wave: 0, routeChoice:0, items: [], selected: null, nextUid: 1, reward: null, salvagePicked:null, rewardRoll:0, rewardCopy:false, rerollsLeft:2, scrap:0, bayOpen:false, reserve:null, targetProtocol:"intent",surgePolicy:"off", reportOpen:false, reportPage:0, log: [], message: "", combat: null, elapsed: 0, hover: null, pointer: null, paused:false, speed:1, directive:"standard",runHull:null };
  const buttons = [];
  const GRID = { x: 391, y: 354, cell: 72, cols: 6, rows: 4 };
  const STORAGE = { x: 342, y: 760, w: 625, h: 100 };
  const STORAGE_LIMIT = 3;
  const mechSprites=new Map();
  let previewClock=0,previewDrawClock=0;
  const RUN_SAVE_KEY = "ark-pilots-run-v1";
  let layoutUndo=null,inspectUid=null,lastInspectedUid=null,lastSavedRun="",saveWarning="";
  let last = performance.now();

  state.runSeed=0;state.moveBaseline=null;state.layoutChange=null;
  state.guideEnabled=true;state.guide=null;
  try{state.guideEnabled=localStorage.getItem("ark-pilots-guide-seen")!=="1";}catch{}
  state.settings={sound:false,volume:.3,reducedMotion:false};
  try{const saved=JSON.parse(localStorage.getItem("ark-pilots-settings")||"null");if(saved){state.settings.sound=saved.sound===true;state.settings.reducedMotion=saved.reducedMotion===true;if([.15,.3,.5].includes(saved.volume))state.settings.volume=saved.volume;}}catch{}
  function saveSettings(){try{localStorage.setItem("ark-pilots-settings",JSON.stringify(state.settings));}catch{}}
  function closeGuide(){state.guideEnabled=false;if(state.guide)state.guide.enabled=false;try{localStorage.setItem("ark-pilots-guide-seen","1");}catch{}}
  function toggleGuide(){if(state.guide?.enabled||state.mode==="select"&&state.guideEnabled)closeGuide();else{state.guideEnabled=true;state.guide={enabled:true,moved:false,stage:state.mode==="battle"?2:state.mode==="reward"?3:0};}render();}
  function refreshGuide(){const guide=state.guide;if(!guide?.enabled)return;if(state.mode==="reward")guide.stage=3;else if(state.mode==="battle")guide.stage=2;else if(guide.moved)guide.stage=equipped().some(item=>ITEMS[item.type].weapon&&batteryFor(item))?2:1;}
  function drawGuide(){
    const guide=state.guide;if(!guide?.enabled||!["prep","battle","reward"].includes(state.mode))return;
    const lessons=[{title:"Move one module",body:"Pick up a module. Hover an open cell to see gains and losses, then place it. Green + adds a link; red − removes one."},{title:"Power a weapon",body:"Put a Battery beside a weapon. While holding the Battery, press R to aim its outlet. The gold route shows which item receives power."},{title:state.mode==="prep"?"Deploy your build":"Watch the item chain",body:"Each item acts separately, then the frame and rival act. The action card names the source, its helpers, and the result. Pause any time to inspect."},{title:"Learn from the fight",body:"Open Battle Report for Workshop Notes. Then take salvage, repair your frame, or strip parts. Your remaining hull carries forward."}];
    const lesson=lessons[guide.stage];
    if(state.mode==="prep"){
      round(40,147,252,341,12,"#123339",C.gold,2);txt(`FIELD GUIDE  ${guide.stage+1} / 4`,58,170,12,C.gold,800);wrap(lesson.title,58,205,217,28,22,C.cream,800);wrap(lesson.body,58,265,216,22,15,C.muted,600);txt("YOUR BUILD. AUTOMATIC COMBAT.",58,410,10,C.mint,800);smallButton("SKIP GUIDE",58,440,216,30,()=>{closeGuide();render();});
      if(guide.stage===2)round(1015,697,338,71,12,"#00000000",C.gold,3);
      else{const item=state.items.find(item=>item.type==="battery");if(item?.x!=null){const [w,h]=shape(item);round(GRID.x+item.x*GRID.cell,GRID.y+item.y*GRID.cell,w*GRID.cell,h*GRID.cell,9,"#00000000",C.gold,3);}}
    }else{round(52,866,1296,28,7,"#123339",C.gold);const hint=state.mode==="battle"?"Watch the active item: the action card shows its helpers and actual result. Pause to read.":"Open BATTLE REPORT, then choose salvage or repairs. Hull carries into the next encounter.";txt(`GUIDE ${guide.stage+1}/4  ·  ${hint}`,68,880,12,C.cream,650);}
  }
  function seedHash(value){let h=2166136261;for(const c of String(value)){h^=c.charCodeAt(0);h=Math.imul(h,16777619);}return h>>>0;}
  function chooseSeed(seed){if(seed!=null)return Number(seed)>>>0;const query=new URLSearchParams(location.search).get("seed");if(query)return /^[a-f\d]{8}$/i.test(query)?parseInt(query,16)>>>0:seedHash(query);return crypto.getRandomValues(new Uint32Array(1))[0];}
  function runCode(){return state.runSeed.toString(16).padStart(8,"0").toUpperCase();}
  function weaponFamily(type){if(["saw","razor_talons","drill_lance"].includes(type))return "slash";if(["shock_rail","capacitor","relay_optic"].includes(type))return "arc";if(["spore_canister","siphon_probe","blood_pump"].includes(type))return "bio";return type?"ballistic":"impact";}
  let soundContext=null,lastSoundAt=-1000;
  function unlockSound(){if(!state.settings.sound)return;try{const Audio=window.AudioContext||window.webkitAudioContext;if(Audio){soundContext??=new Audio();if(soundContext.state==="suspended")soundContext.resume().catch(()=>{});}}catch{}}
  function playSound(family){if(!state.settings.sound||!soundContext||soundContext.state!=="running")return;const now=soundContext.currentTime;if(now-lastSoundAt<.045)return;lastSoundAt=now;const tones={ballistic:["triangle",160,38,.16],slash:["sawtooth",310,75,.10],arc:["square",440,920,.12],bio:["sine",180,65,.22],impact:["triangle",85,28,.20],block:["sine",680,350,.13],place:["sine",360,560,.07]};const [type,from,to,duration]=tones[family]||tones.impact;const osc=soundContext.createOscillator(),gain=soundContext.createGain();osc.type=type;osc.frequency.setValueAtTime(from,now);osc.frequency.exponentialRampToValueAtTime(to,now+duration);gain.gain.setValueAtTime(.0001,now);gain.gain.exponentialRampToValueAtTime(.12*state.settings.volume,now+.008);gain.gain.exponentialRampToValueAtTime(.0001,now+duration);osc.connect(gain);gain.connect(soundContext.destination);osc.start(now);osc.stop(now+duration+.01);osc.onended=()=>{osc.disconnect();gain.disconnect();};
    if(["ballistic","slash","impact"].includes(family)){
      const motor=soundContext.createOscillator(),mount=soundContext.createGain();motor.type="triangle";
      motor.frequency.setValueAtTime(family==="slash"?180:75,now+.035);motor.frequency.exponentialRampToValueAtTime(32,now+.27);
      mount.gain.setValueAtTime(.0001,now);mount.gain.exponentialRampToValueAtTime(.06*state.settings.volume,now+.045);mount.gain.exponentialRampToValueAtTime(.0001,now+.29);
      motor.connect(mount);mount.connect(soundContext.destination);motor.start(now);motor.stop(now+.30);motor.onended=()=>{motor.disconnect();mount.disconnect();};
    }
  }

  const BIO_MODULES=new Set(["coral_graft","siphon_probe","blood_pump","spore_canister","leech_pod","adrenal_gland","scrambler_parasite"]);
  const MUTATIONS={
    standard:{name:"Stable genome",desc:"Keep the standard rules. No benefit or penalty."},
    conductive:{name:"Conductive tissue",desc:"Each installed biological module adds 1 shared power (maximum +3). Lose 1 frame armor."},
    shieldfuel:{name:"Capacitive blood",desc:"Open with +4 shield. Missing weapon power consumes 2 shield per charge. Base power falls from 4 to 3."},
    breathing:{name:"Open circulation",desc:"Each four empty usable cells add 1 radiator vent (maximum +3). Weapon shots lose 1 base damage."}
  };
  const SUPPORT_UPGRADES={
    battery:{reservoir:{name:"Reservoir",desc:"Adds 3 shared power instead of 2; routed damage bonus loses 1 (minimum 1)."},amplifier:{name:"Amplifier",desc:"Adds only 1 shared power; routed damage bonus gains 2."}},
    coolant:{sink:{name:"Deep sink",desc:"Own vent gains 2 but spends 1 shared power; cannot activate without it."},recycler:{name:"Recycler",desc:"Own vent loses 1; removing at least 2 heat restores 1 shared power."}},
    targeting:{focus:{name:"Focus lens",desc:"Marks add 4 damage instead of 2, but activates only on odd cycles."},broadcast:{name:"Broadcast",desc:"Marks the next two shots for +1 damage and +1 pierce each."}}
  };
  const TACTICS={
    crowd:{name:"Cluster breaker",desc:"+2 attack against a weapon touching two or more other modules. Spread gear or cover the damage."},
    rush:{name:"Opening rush",desc:"On cycle 1, +3 attack unless two weapons already fired. Fast weapons, shielding, or disruption can answer it."},
    thermal:{name:"Heat hunter",desc:"+3 attack while your heat is 7 or more. Vent before the rival acts, shield, or interrupt its weapon."},
    edge:{name:"Edge raider",desc:"+2 attack if an uncovered weapon touches the left or right edge. Move it inward or add plating."},
    exam:{name:"Command adaptation",desc:"Alternates cluster pressure and heat hunting each cycle; below half hull it also rushes slow batteries."}
  };
  let workshopTab=null,rangeBackup=null,reportFocus=null;
  const BAY_TYPES={rack:{name:"Weapon rack",cells:[1,2,3,4],desc:"Four contiguous bottom cells. Weapons wholly inside gain +2 damage and +1 heat."},insulated:{name:"Insulated chamber",cells:[2,3,4,5],desc:"Four right-side bottom cells. Weapons inside make 2 less heat. Links cannot cross the chamber boundary."},nursery:{name:"Biological nursery",cells:[0,1,3,4],desc:"Two pairs of bottom cells. Repair inside gains +2 hull. Occupied nursery costs 1 shared power each cycle."}};
  const FRAME_PATHS={
    "bulwark-bastion":[["reserve","Reserve fortress","After striking, spend up to 2 unused power for 2 shield each."],["ram","Shield ram","Frame spends 2 shield for +4 strike damage when available."]],
    "bulwark-furnace":[["quench","Quench reactor","Frame vents 2 before striking, reducing both heat and its heat damage bonus."],["meltdown","Meltdown core","Frame strikes gain +3 damage and add 2 heat."]],
    "bulwark-breacher":[["bore","Deep bore","Frame pierces 4 armor instead of 2, but loses 1 damage."],["driver","Powered driver","Drill shots cost 1 extra power for +3 damage."]],
    "nightwing-razor":[["riposte","Recoil riposte","Frame spends 2 evasion for +4 damage. Less evasion remains for defense."],["slip","Slipstream blades","Each distinct weapon earns 3 evasion, capped at 6. Frame loses 2 damage."]],
    "nightwing-signal":[["clock","Rapid relay","Relay Optic fires every second cycle, starting at cycle 2."],["screen","Signal screen","The first marked shot each cycle grants 3 shield and adds 1 heat."]],
    "nightwing-shade":[["stalker","Returning ambush","Veil Drive fires on cycles 1, 4, 7… Its repeat bursts deal 6 instead of 9."],["cloak","Armored veil","Veil Drive's opening burst loses 3 damage but grants 6 shield."]],
    "tidewalker-mender":[["triage","Triage graft","Repair modules gain +2 healing while hull is at or below half."],["membrane","Living membrane","Actual repair grants 1 shield, at most 3 each cycle."]],
    "tidewalker-condenser":[["glacier","Glacier shell","Cryo Tank doubles heat-to-shield conversion. Frame loses 2 damage."],["frost","Frost chamber","Cryo Tank stores converted heat as bonus damage for the next weapon (max 3), instead of its normal converted shield."]],
    "tidewalker-splicer":[["predator","Predator probe","Siphon Probe gains 2 damage but heals 1 less."],["donor","Donor probe","Siphon Probe heals 2 more but loses 2 damage."]]
  };
  const EDITIONS={
    missile:{name:"Breach missile pack",type:"cannon",tokens:1,scrap:1,desc:"Two shots per battle, each +6 damage. Uses the Cannon footprint and power cost; reloads between fights."},
    ablative:{name:"Ablative armor kit",type:"plating",tokens:1,scrap:1,desc:"Adds 4 block to Plating for its first three incoming hits. Exhausted afterward until the next battle."},
    injector:{name:"Surgical injector",type:"repair",tokens:1,scrap:1,desc:"Two 6-hull treatments per battle, triggered only at half hull or below. Reloads between fights."},
    alternator:{name:"Alternating reactor",type:"battery",tokens:2,scrap:3,rare:true,desc:"Adds 4 shared power instead of 2. Weapons in off-bank rows cost +1 power. Active rows alternate each cycle; multiple reactors do not stack the penalty."},
    aegis:{name:"Aegis cannon",type:"cannon",tokens:2,scrap:3,rare:true,desc:"Gains 5 damage per shot, but must spend 3 shield as well as power. Without shield, it cannot fire."},
    solitary:{name:"Solitary graft",type:"coral_graft",tokens:2,scrap:3,rare:true,desc:"Repairs only 1 hull when touching other modules, or 4 when isolated. Diagonal biological links still work."}
  };
  const CONTRACTS={cold:{name:"Cold operation",desc:"Win without ending any action above 6 heat. Reward: 1 requisition token."},blitz:{name:"Rapid extraction",desc:"Win within 5 cycles. Reward: 1 requisition token."},breach:{name:"Part collector",desc:"Win after breaching two distinct enemy modules. Reward: 2 Scrap."}};
  const ADVANCED_TABS=["FRAME","BAY","SUPPLY","CONTRACT","REFIT"];
  function initProgression(){state.tokens??=1;state.compartment??=null;state.frameUpgrade??=null;state.contract??=null;state.refitUsed??=[];}
  function frameSpec(id){return state.frameUpgrade===id&&equipped().some(i=>i.type===FRAMES[state.frame].signature&&!isPlayerOffline(i));}
  function inCompartment(item){return !!state.compartment&&item.x!=null&&cells(item).every(([,y])=>y===3);}
  function circuitBoundary(a,b){return state.compartment==="insulated"&&inCompartment(a)!==inCompartment(b);}
  function acquireFramePath(id){initProgression();if(state.mode!=="prep"||state.practice||state.wave<3||state.frameUpgrade||state.scrap<4||!FRAME_PATHS[FRAMES[state.frame].id].some(p=>p[0]===id))return;layoutUndo=null;state.scrap-=4;state.frameUpgrade=id;state.message="Frame specialization installed. Keep its signature module online.";render();}
  function fitCompartment(id){initProgression();if(state.mode!=="prep"||state.practice||!BAY_TYPES[id]||state.compartment||state.scrap<(state.bayOpen?2:6))return;layoutUndo=null;state.scrap-=state.bayOpen?2:6;state.bayOpen=true;state.compartment=id;for(const i of equipped())if(!canPlace(i,i.x,i.y)){i.x=null;i.y=null;}state.selected=null;state.message=BAY_TYPES[id].name+" fitted. Displaced modules are in storage.";render();}
  function requisition(id){initProgression();const edition=EDITIONS[id],type=edition?.type||id;if(state.mode!=="prep"||state.practice||!ITEMS[type]||storedItems().length>=STORAGE_LIMIT||state.tokens<(edition?.tokens||1)||state.scrap<(edition?.scrap||2)||edition?.rare&&state.wave<3)return;layoutUndo=null;state.tokens-=edition?.tokens||1;state.scrap-=edition?.scrap||2;const item=addItem(type);if(edition)item.edition=id;state.message=itemName(item)+" requisitioned into storage.";render();}
  function cycleOperatingMode(item){if(state.mode!=="prep"||!item||item.edition)return;layoutUndo=null;const modes=ITEMS[item.type].weapon?["standard","economy","barrage"]:["repair","coral_graft","field_stitcher"].includes(item.type)?["standard","emergency"]:[];if(!modes.length)return;item.operatingMode=modes[(modes.indexOf(item.operatingMode||"standard")+1)%modes.length];render();}
  function operatingDescription(item){return item.operatingMode==="economy"?"Economy: -2 damage, -1 heat and -1 power (minimum 1).":item.operatingMode==="barrage"?"Barrage: +3 damage, +2 heat and +1 power.":item.operatingMode==="emergency"?"Emergency: repair only at half hull or below, for +4 healing.":"Standard operation.";}
  function fieldRefit(id){initProgression();if(state.mode!=="prep"||state.practice||![2,4,6].includes(state.wave)||state.refitUsed.includes(state.wave))return;const item=state.items.find(i=>i.uid===lastInspectedUid)||state.items[0];
    if(id==="patch")state.runHull=Math.min(buildStats().hp,state.runHull+Math.ceil(buildStats().hp/2));
    else if(id==="retool"){if(!state.compartment&&!state.frameUpgrade)return;state.frameUpgrade=null;state.compartment=null;for(const i of equipped())if(!canPlace(i,i.x,i.y)){i.x=null;i.y=null;}state.scrap+=4;}
    else if(id==="exchange"){if(!item)return;state.items=state.items.filter(i=>i.uid!==item.uid);state.tokens+=2;}
    else if(id==="tune"){if(!item||item.upgrade||item.edition||!SUPPORT_UPGRADES[item.type])return;item.upgrade=({battery:"reservoir",coolant:"recycler",targeting:"broadcast"})[item.type];}
    else return;layoutUndo=null;state.selected=null;state.refitUsed.push(state.wave);state.message="Field refit used. The next stop is two sectors away.";render();
  }
  function settleContract(win){const b=state.combat;if(!b||b.contractSettled||state.practice)return;b.contractSettled=true;initProgression();if(win&&[1,3,5].includes(state.wave))state.tokens++;
    if(!b.contract)return;const passed=win&&(b.contract==="cold"?(b.peakHeat||0)<=6:b.contract==="blitz"?b.turn<=5:b.harvestCandidates.length>=2);b.contractResult=passed?"FULFILLED":"MISSED";if(passed){if(b.contract==="breach")state.scrap+=2;else state.tokens++;}combatLog(CONTRACTS[b.contract].name+": "+b.contractResult+(passed?". Reward secured.":". No penalty."));
  }
  function drawAdvancedWorkshop(){initProgression();const item=state.items.find(i=>i.uid===lastInspectedUid)||state.items[0];
    const cards=(choices,y=322)=>choices.forEach((c,n)=>{const x=205+(n%2)*490,cy=y+Math.floor(n/2)*158;round(x,cy,470,145,12,"#10272c",C.edge);txt(c.name,x+16,cy+26,19,C.cream,800);if(c.cells)for(let k=0;k<6;k++)round(x+322+k*21,cy+14,17,17,3,c.cells.includes(k)?C.gold:"#14252a",C.edge);wrap(c.desc,x+16,cy+55,434,21,14,C.muted);smallButton(c.label||"CHOOSE",x+16,cy+110,434,26,c.run,!!c.disabled);});
    if(workshopTab==="FRAME"){txt(FRAMES[state.frame].name.toUpperCase()+" / SIGNATURE SPECIALIZATION",205,260,23,C.mint,800);wrap("Choose one from sector 4 for 4 Scrap. Its signature module must remain online. A refit can clear the choice.",205,296,950,23,16,C.cream);cards(FRAME_PATHS[FRAMES[state.frame].id].map(([id,name,desc])=>({name,desc,label:state.frameUpgrade===id?"INSTALLED":"INSTALL · 4 SCRAP",run:()=>acquireFramePath(id),disabled:state.wave<3||!!state.frameUpgrade||state.scrap<4})),354);}
    if(workshopTab==="BAY"){txt("SPECIALIZED EXPANSION",205,260,23,C.mint,800);wrap("Fit a compartment for "+(state.bayOpen?2:6)+" Scrap (includes opening the bay). Items crossing its new outline move safely to storage. Refit to change it.",205,296,950,23,16,C.cream);cards(Object.entries(BAY_TYPES).map(([id,b])=>({...b,label:state.compartment===id?"FITTED":"FIT · "+(state.bayOpen?2:6)+" SCRAP",run:()=>fitCompartment(id),disabled:!!state.compartment||state.scrap<(state.bayOpen?2:6)})),346);}
    if(workshopTab==="SUPPLY"){txt(`REQUISITIONS: ${state.tokens} TOKENS / ${state.scrap} SCRAP`,205,259,23,C.mint,800);txt("Start with 1 token; earn one after sectors 2, 4, 6 or fulfill a contract. Storage must have room.",205,292,14,C.cream,650);const catalogs=[["cannon","saw","battery","targeting","coolant","repair"],["missile","ablative","injector"],["alternator","aegis","solitary"]],page=state.supplyPage||0;smallButton(["BASIC PARTS →","FIELD KITS →","RARE EQUIPMENT →"][page],205,312,950,30,()=>{state.supplyPage=(page+1)%3;render();});
      catalogs[page].forEach((id,n)=>{const e=EDITIONS[id],type=e?.type||id,x=205+(n%3)*325,y=360+Math.floor(n/3)*166;round(x,y,305,page?250:155,10,"#10272c",C.edge);itemImage(type,x+10,y+9,40,40);txt(e?.name||ITEMS[type].name,x+60,y+30,15,C.cream,800);wrap(e?.desc||ITEMS[type].desc,x+14,y+65,277,page?23:17,page?16:12,C.muted);smallButton(`${e?.rare&&state.wave<3?"SECTOR 4 · ":""}${e?.tokens||1} TOKEN / ${e?.scrap||2} SCRAP`,x+14,y+(page?210:122),277,25,()=>requisition(id),state.tokens<(e?.tokens||1)||state.scrap<(e?.scrap||2)||!!e?.rare&&state.wave<3||storedItems().length>=STORAGE_LIMIT);});}
    if(workshopTab==="CONTRACT"){txt("OPTIONAL FIELD CONTRACT",205,260,23,C.mint,800);txt("Select before deploying. Failure has no extra penalty. One contract per encounter.",205,297,16,C.cream,650);cards(Object.entries(CONTRACTS).map(([id,c])=>({...c,label:state.contract===id?"ACCEPTED · CLICK TO DECLINE":"ACCEPT",run:()=>{state.contract=state.contract===id?null:id;render();}})),330);}
    if(workshopTab==="REFIT"){const ready=[2,4,6].includes(state.wave)&&!state.refitUsed.includes(state.wave);txt(ready?"FIELD REFIT / CHOOSE ONE SERVICE":"REFITS BEFORE SECTORS 3, 5 AND 7",205,260,23,C.mint,800);smallButton("MODULE: "+(item?itemName(item):"NONE")+" →",205,292,950,30,()=>{if(state.items.length)lastInspectedUid=state.items[(state.items.indexOf(item)+1)%state.items.length].uid;render();});cards([{name:"Hull service",desc:"Restore half your maximum hull, up to full.",run:()=>fieldRefit("patch")},{name:"Retool frame",desc:"Clear the signature path and compartment; gain 4 Scrap to rebuild. Bay remains open.",run:()=>fieldRefit("retool"),disabled:!state.frameUpgrade&&!state.compartment},{name:"Equipment exchange",desc:"Permanently trade the selected module for 2 requisition tokens.",run:()=>fieldRefit("exchange"),disabled:!item},{name:"Support tuning",desc:"Selected Battery → Reservoir, Coolant → Recycler, or Targeting → Broadcast. No Scrap cost.",run:()=>fieldRefit("tune"),disabled:!item||!!item.upgrade||!!item.edition||!SUPPORT_UPGRADES[item.type]}].map(c=>({...c,disabled:!ready||c.disabled})),344);}
  }
  const DRILLS={power:{name:"Power discipline",hint:"Fire all three weapons in cycle 1 without a brownout. Install both stored Batteries, or use Economy modes."},cryo:{name:"Cold forge",hint:"Generate at least 4 shield through Cryo Tank across three cycles. Move it ahead of ordinary cooling."},evasion:{name:"Nightwing survival",hint:"Absorb at least 12 damage with evasion across three cycles. Install the second weapon and keep heat low."}};
  function startDrill(id){if(state.mode!=="prep"||state.selected||rangeBackup||!DRILLS[id])return;const backup={state:JSON.parse(JSON.stringify(state)),undo:layoutUndo};state.frame=id==="evasion"?3:0;state.pilot=1;resetRun(123);rangeBackup=backup;state.practice={drill:id};state.guide={enabled:false};state.items=[];state.scrap=0;state.tokens=0;state.nextUid=1;
    if(id==="power"){addItem("drill_lance",0,0);addItem("drill_lance",2,0);addItem("cannon",0,1);addItem("battery");addItem("battery");}
    if(id==="cryo"){addItem("cannon",0,0);addItem("coolant",2,0);addItem("cryo_tank",3,0);addItem("battery",1,1);}
    if(id==="evasion"){addItem("saw",1,0);addItem("coolant",3,0);addItem("saw");}
    state.runHull=buildStats().hp;state.message=DRILLS[id].hint;render();
  }
  function runDrill(){const id=state.practice?.drill;if(!id||state.selected)return;const enemy={...ENEMIES[0],name:DRILLS[id].name,practice:id,hp:999,attack:0,armor:0,loadout:[{uid:"dummy",type:"cannon",x:0,y:0,actions:["dummy"]}],pattern:["dummy"]};startBattle(enemy);state.combat.playerHp=state.combat.playerMax;render();}
  function drillResult(){const b=state.combat,id=state.practice?.drill;if(!id||!b)return "";const c=Object.values(b.contributions),score=id==="evasion"?b.mobilityBlocked||0:id==="cryo"?equipped().filter(i=>i.type==="cryo_tank").reduce((n,i)=>n+(b.contributions[i.uid]?.shield||0),0):b.drillOpeningShots||0;const passed=id==="power"?score>=3&&!c.some(v=>v.powerStarved):score>=(id==="cryo"?4:12);return `${passed?"CHALLENGE COMPLETE":"TRY ANOTHER ARRANGEMENT"} · ${id==="power"?score+" opening shots":id==="cryo"?score+" Cryo shield":score+" evaded damage"}`;}
  function frameBlocked(x,y){if(y===3&&state.compartment&&BAY_TYPES[state.compartment])return !BAY_TYPES[state.compartment].cells.includes(x);const family=FRAMES[state.frame].family;return family==="bulwark"?x===5&&y>=2:family==="wing"?(x===0||x===5)&&y>=2:x<2&&y>=2;}
  function migrateFrameBay(){if(state.layoutVersion||state.mode!=="prep")return;let moved=0;for(const item of equipped())if(cells(item).some(([x,y])=>frameBlocked(x,y))){item.x=null;item.y=null;moved++;}layoutUndo=null;state.layoutVersion=1;if(moved)state.message+=` ${moved} legacy module(s) moved to storage to fit the new frame bay.`;}
  function usableCell(x,y){return x>=0&&x<6&&y>=0&&y<(state.bayOpen?4:3)&&!frameBlocked(x,y);}
  function emptyCells(){let n=0;for(let y=0;y<4;y++)for(let x=0;x<6;x++)if(usableCell(x,y)&&!occupied(x,y))n++;return n;}
  function influenceCells(item){
    if(item.x==null)return [];const [w,h]=shape(item),x=item.x,y=item.y;
    if(["cannon","bone_mortar"].includes(item.type))return item.rot?Array.from({length:w},(_,n)=>[x+n,y+h]):Array.from({length:h},(_,n)=>[x+w,y+n]);
    if(item.type==="coral_graft")return [[x-1,y-1],[x+w,y-1],[x-1,y+h],[x+w,y+h]];
    if(item.type==="kiln_core")return [...Array.from({length:w},(_,n)=>[[x+n,y-1],[x+n,y+h]]).flat(),...Array.from({length:h},(_,n)=>[[x-1,y+n],[x+w,y+n]]).flat()];
    return [];
  }
  function influences(source,target){return !circuitBoundary(source,target)&&influenceCells(source).some(([x,y])=>cells(target).some(([tx,ty])=>x===tx&&y===ty));}
  function clearMuzzle(item){const zone=influenceCells(item);return zone.length>0&&zone.every(([x,y])=>usableCell(x,y)&&!occupied(x,y,item.uid));}
  function powerCost(item){const extra=(item.operatingMode==="economy"?-1:item.operatingMode==="barrage"?1:0)+(item.type==="drill_lance"&&frameSpec("driver")?1:0)+(state.mode==="battle"&&equipped().some(i=>i.edition==="alternator"&&!isPlayerOffline(i))&&item.y%2!==(state.combat.turn-1)%2?1:0);return Math.max(1,extra+(({saw:1,siphon_probe:1,cannon:2,spore_canister:2,shock_rail:3,drill_lance:3,bone_mortar:3,carrion_engine:4})[item.type]||2));}
  function powerSupply(b=null){const live=equipped().filter(i=>!b||!isPlayerOffline(i,b));return (state.mutation==="shieldfuel"?3:4)-(state.compartment==="nursery"&&live.some(inCompartment)?1:0)+live.filter(i=>i.type==="battery").reduce((n,i)=>n+(i.edition==="alternator"?4:i.upgrade==="reservoir"?3:i.upgrade==="amplifier"?1:2),0)+(state.mutation==="conductive"?Math.min(3,live.filter(i=>BIO_MODULES.has(i.type)).length):0);}
  function evidence(item,reason,related=null,value=0){const b=state.combat;if(!b||!item)return;(b.evidence??=[]).push({uid:item.uid,related:related?.uid||null,reason,value,turn:b.turn});if(b.evidence.length>180)b.evidence.shift();}
  function spendPower(item){
    const b=state.combat;b.power??=powerSupply(b);b.powerMax??=powerSupply(b);const cost=powerCost(item)+(item.evolution==="siege"?1:0),missing=Math.max(0,cost-b.power);
    if(missing&&state.mutation==="shieldfuel"&&b.shield>=missing*2){b.shield-=missing*2;b.power+=missing;evidence(item,"Shield converted to weapon power",null,missing*2);}
    if(b.power<cost){recordContribution(item,"powerStarved",1);evidence(item,`Needs ${cost} power; only ${b.power} remained. Earlier weapons spent the supply.`,state.items.find(i=>i.uid===b.powerLedger?.at(-1)));combatLog(itemName(item)+" BROWNOUT: "+b.power+" / "+cost+" power.");return false;}
    b.power-=cost;(b.powerLedger??=[]).push(item.uid);b.weaponsFired=(b.weaponsFired||0)+1;recordContribution(item,"powerSpent",cost);return true;
  }
  function tacticFor(enemy=currentEnemy()){if(enemy.practice||state.wave===0)return null;if(state.wave===7)return TACTICS.exam;return TACTICS[["edge","crowd","rush","thermal","crowd","thermal"][state.wave-1]];}
  function tacticBonus(b){
    const tactic=tacticFor(b.enemy);if(!tactic)return 0;let key=Object.keys(TACTICS).find(k=>TACTICS[k]===tactic);
    if(key==="exam")key=b.turn%2?"crowd":"thermal";
    const weapons=equipped().filter(i=>ITEMS[i.type].weapon&&!isPlayerOffline(i,b));
    let bonus=key==="crowd"&&weapons.some(w=>equipped().filter(i=>i.uid!==w.uid&&adjacent(w,i)).length>=2)?2:key==="thermal"&&b.heat>=7?3:key==="rush"&&b.turn===1&&(b.weaponsFired||0)<2?3:key==="edge"&&weapons.some(w=>exposedEdge(w)&&!coverFor(w,b))?2:0;
    if(tactic===TACTICS.exam&&b.phase===2&&(b.weaponsFired||0)<2)bonus+=2;return bonus;
  }
  function depthBrief(item){return ({cannon:"2 power. Clear cells ahead add 2 damage. Rotate to turn the lane downward.",bone_mortar:"3 power. Blocked cells ahead cost 4 damage and add 2 heat. Rotate for clearance.",kiln_core:"Cross-neighbor weapons gain 2 damage and 1 heat per shot.",coral_graft:"A diagonal bio neighbor enables 2 extra repair for 2 shield when hull is missing.",targeting:"Marks a later weapon this cycle: +2 damage, +1 pierce. Put before a Drill."})[item.type]||"";}
  function depthDescription(item){
    if(item.edition)return EDITIONS[item.edition].desc;
    const extra=({cannon:"Clear the cell ahead for +2 damage. Rotation turns the firing lane downward.",bone_mortar:"Needs a clear cell ahead; obstruction costs 4 damage and adds 2 heat.",kiln_core:"Cross-shaped adjacent weapons gain +2 damage and +1 heat per shot.",coral_graft:"A diagonal biological neighbor enables +2 repair for 2 shield, when hull is missing.",targeting:"Acts in grid order: marks the next weapon this cycle for +2 damage and +1 pierce. A marked drill opens a wound; a later siphon consumes it for +3 healing."})[item.type]||"";
    return operatingDescription(item)+" "+(ITEMS[item.type].weapon?`Uses ${powerCost(item)+(item.evolution==="siege"?1:0)} shared power per shot. `:"")+(extra||ITEMS[item.type].desc);
  }
  function upgradeSupport(item,id){if(state.mode!=="prep"||!item||item.edition||item.upgrade||!SUPPORT_UPGRADES[item.type]?.[id]||state.scrap<3)return;layoutUndo=null;state.scrap-=3;item.upgrade=id;state.message=SUPPORT_UPGRADES[item.type][id].name+": "+SUPPORT_UPGRADES[item.type][id].desc;render();}
  function chooseMutation(id){if(state.mode!=="prep"||state.wave<2||state.mutationChosen||!MUTATIONS[id])return;state.mutation=id;state.mutationChosen=true;state.message=MUTATIONS[id].name+": "+MUTATIONS[id].desc;render();}
  function startRange(kind){
    if(state.mode!=="prep"||state.selected||rangeBackup)return;
    rangeBackup={state:JSON.parse(JSON.stringify(state)),undo:layoutUndo};workshopTab=null;state.practice=kind;state.guide={enabled:false};
    const enemy={...ENEMIES[0],name:kind==="armor"?"Armored test rig":"Shielded test rig",practice:kind,hp:999,attack:0,armor:kind==="armor"?4:0,threat:"Three cycles. No enemy damage. Your run is preserved.",loadout:[{uid:"dummy",type:kind==="armor"?"plating":"barrier_coil",x:0,y:0,actions:["dummy"],armor:kind==="armor"}],pattern:["dummy"]};
    startBattle(enemy);state.combat.playerHp=state.combat.playerMax;state.combat.power=powerSupply(state.combat);render();
  }
  function leaveRange(){if(!rangeBackup)return;const saved=rangeBackup;rangeBackup=null;for(const key of Object.keys(state))delete state[key];Object.assign(state,saved.state);layoutUndo=saved.undo;reportFocus=null;workshopTab=null;render();}
  function drawInfluence(){
    const held=state.items.find(i=>i.uid===state.selected),hover=hoveredModule();let item=held||hover;if(!item)return;
    if(held&&state.hover){const cell=gridAt(...state.hover);if(cell)item={...held,x:cell[0],y:cell[1]};}
    for(const [x,y] of influenceCells(item)){if(x<0||x>=6||y<0||y>=4)continue;const clear=usableCell(x,y)&&!occupied(x,y,item.uid),color=["cannon","bone_mortar"].includes(item.type)?clear?C.mint:C.red:C.gold;round(GRID.x+x*GRID.cell+5,GRID.y+y*GRID.cell+5,GRID.cell-10,GRID.cell-10,7,"#00000000",color,3);txt(["cannon","bone_mortar"].includes(item.type)?"LANE":"LINK",GRID.x+(x+.5)*GRID.cell,GRID.y+(y+.5)*GRID.cell,10,color,800,"center");}
  }
  function drawWorkshop(){
    buttons.length=0;ctx.fillStyle="#061216ec";ctx.fillRect(0,0,W,H);round(170,116,1060,670,18,C.panel,C.gold,2);
    txt("FIELD WORKSHOP",200,151,25,C.cream,850);txt(`SCRAP ${state.scrap}  /  ${FRAMES[state.frame].call}`,1200,151,14,C.gold,800,"right");
    (ADVANCED_TABS.includes(workshopTab)?ADVANCED_TABS:["BUILD","UPGRADES","TEST RANGE","MUTATION","ENCOUNTER"]).forEach((tab,n)=>smallButton(tab,200+n*200,182,188,35,()=>{workshopTab=tab;render();}));
    if(ADVANCED_TABS.includes(workshopTab))drawAdvancedWorkshop();
    else if(workshopTab==="BUILD"){
      txt(`SHARED POWER: ${powerSupply()} EACH CYCLE`,205,259,21,C.mint,800);
      wrap("Weapons spend power in grid order. A Battery adds shared supply even when its outlet is not connected; its routed damage bonus still needs a receiver. Empty supply skips that weapon's shot. Unused power does not carry over.",205,299,950,26,17,C.cream);
      const rules=["FIRING LANES — Cannon gains +2 from a clear cell ahead. A blocked Mortar loses 4 damage and adds 2 heat. Rotate to turn its lane downward.","SHAPED LINKS — Kiln cross-neighbors gain +2 weapon damage and +1 heat. Coral's diagonal biological neighbor enables +2 repair by spending 2 shield.","SEQUENCING — Targeting marks a later weapon this cycle. A marked Drill opens a wound; a later Siphon consumes it for 3 extra healing. Marks and wounds expire at cycle end.","FRAME BAYS — Bulwark keeps broad rows with a sealed rear column. Nightwing has a central spine. Tidewalker keeps its lower cells on the right. Gold hardpoints retain each variant's role."];
      rules.forEach((s,n)=>wrap(s,205,402+n*66,950,21,15,n%2?C.muted:C.cream));
      if(FRAMES[state.frame].family==="wing")wrap("NIGHTWING EVASION — Each distinct weapon fired earns 2 evasion, up to 4 per cycle. It absorbs incoming damage, then expires. At 9+ heat, only half survives the enemy's approach. Repeated shots from one weapon earn no extra evasion.",205,674,950,21,15,C.mint);
    }else if(workshopTab==="UPGRADES"){
      const items=state.items,item=items.find(i=>i.uid===lastInspectedUid)||items[0];
      if(item){
        smallButton("MODULE: "+itemName(item).toUpperCase()+"  →",205,242,740,36,()=>{lastInspectedUid=items[(items.indexOf(item)+1)%items.length].uid;render();});
        itemImage(item.type,975,235,115,90);wrap(depthDescription(item)||ITEMS[item.type].desc,205,306,720,22,15,C.muted);
        const choices=item.edition?[]:SUPPORT_UPGRADES[item.type]?Object.entries(SUPPORT_UPGRADES[item.type]).map(([id,d])=>({id,...d,cost:3,disabled:!!item.upgrade,apply:()=>upgradeSupport(item,id)})):ITEMS[item.type].weapon?[{id:"rapid",name:"Overclock",desc:"+2 damage and +2 heat each shot."},{id:"breach",name:"Borehead",desc:"+3 damage, 1 pierce, one extra cell wide. Fires on odd cycles."},{id:"siege",name:"Siege chamber",desc:"+1 damage per 3 current heat (maximum +4). Ignores heat throttling; costs 1 extra power and adds 2 heat."}].map(d=>({...d,cost:2,disabled:!!item.mod||!!item.evolution||!evolveDonor(item),apply:()=>evolveWeapon(item,d.id)})):[];
        if(!choices.length)wrap("This module has no branching upgrade. Weapons, Batteries, Coolant, and Targeting Chips can specialize.",205,414,900,28,20,C.cream);
        choices.forEach((choice,n)=>{const x=205+n*325;round(x,400,305,248,12,"#10272c",C.edge);txt(choice.name,x+18,432,20,C.cream,800);wrap(choice.desc,x+18,473,265,24,16,C.muted);smallButton(`UPGRADE · ${choice.cost} SCRAP`,x+18,598,269,32,choice.apply,choice.disabled||state.scrap<choice.cost);});
        if(!item.edition&&(ITEMS[item.type].weapon||["repair","coral_graft","field_stitcher"].includes(item.type)))smallButton("MODE: "+(item.operatingMode||"standard").toUpperCase()+" →",205,654,950,25,()=>cycleOperatingMode(item));
        txt(ITEMS[item.type].weapon?"Weapon evolution consumes a second unmodified copy. Each weapon takes one evolution or graft.":"Support specialization is permanent and costs 3 Scrap. It does not consume another item.",205,688,13,C.gold,750);
      }
    }else if(workshopTab==="TEST RANGE"){
      txt("THREE CYCLES. YOUR RUN IS PRESERVED.",205,269,24,C.mint,850);
      wrap("Watch the real combat sequence against a stationary test rig. Inspect the report to see power shortages, support contributions, and wasted cooling. Hull, items, Scrap, routes, mutation, salvage and your saved run return exactly as they were when you leave.",205,320,940,29,19,C.cream);
      button("ARMORED RIG · 4 ARMOR",205,467,460,65,()=>startRange("armor"),true,!!state.selected);button("SHIELDED RIG · 6 GUARD",695,467,460,65,()=>startRange("shield"),true,!!state.selected);
      wrap(state.selected?"Place or return the held module before testing.":"The rig does not attack. This demonstrates your sequence; it does not predict a campaign victory.",205,575,940,25,17,C.muted);
      Object.entries(DRILLS).forEach(([id,d],n)=>smallButton("DRILL: "+d.name.toUpperCase(),205+n*325,654,305,35,()=>startDrill(id),!!state.selected));
    }else if(workshopTab==="MUTATION"){
      txt(state.mutationChosen?"GENOME LOCKED: "+MUTATIONS[state.mutation].name.toUpperCase():state.wave<2?"UNLOCKS BEFORE SECTOR 3":"CHOOSE ONE PERMANENT RUN MUTATION",205,258,21,C.mint,800);
      Object.entries(MUTATIONS).forEach(([id,m],n)=>{const x=205+(n%2)*490,y=292+Math.floor(n/2)*182;round(x,y,470,166,12,"#10272c",state.mutation===id?C.gold:C.edge);txt(m.name,x+17,y+27,19,C.cream,800);wrap(m.desc,x+17,y+60,432,21,15,C.muted);smallButton(state.mutationChosen&&state.mutation===id?"SELECTED":"CHOOSE",x+17,y+124,435,28,()=>chooseMutation(id),state.wave<2||state.mutationChosen);});
    }else{
      const enemy=currentEnemy(),tactic=tacticFor(enemy);txt(`SECTOR ${state.wave+1} / 8 — ${enemy.name}`,205,259,24,C.cream,850);
      wrap(tactic?`${tactic.name}: ${tactic.desc}`:"Opening encounter: learn item order, power routes, and module targeting.",205,310,950,26,19,C.gold,700);
      wrap(`Formation: ${enemy.formation?.desc||enemy.threat}  Sector: ${currentSector().rule}`,205,404,950,24,17,C.cream);
      txt("SALVAGE FROM THIS RIVAL",205,498,16,C.mint,800);
      wrap(enemy.loadout.map(i=>ITEMS[i.type].name).join(" · "),205,532,930,27,19,C.cream);
      wrap("Route cache: "+salvagePool(2).map(type=>ITEMS[type].short).join(" / "),205,585,940,19,13,C.gold,750);
      wrap("Offense and defense offers come from the rival's fitted gear when available. Breach a chosen part to unlock its scarred extraction. The third offer follows the route's supply cache.",205,630,940,24,16,C.muted);
      txt(state.wave===7?"BREACH: guard → no guard / +2 attacks; siphon → no drain / +1 attacks; core → weaker overload; pulse → no shield break.":"Later sectors add crowding, opening-speed, and heat checks. Scout and rearrange before deployment.",205,690,13,C.gold,750);
    }
    smallButton(ADVANCED_TABS.includes(workshopTab)?"BUILD / ITEMS / TRAINING":"FRAME / BAY / SUPPLY / CONTRACTS",205,734,540,32,()=>{workshopTab=ADVANCED_TABS.includes(workshopTab)?"BUILD":"FRAME";render();});
    smallButton("BACK TO LOADOUT · ESC",950,734,250,32,()=>{workshopTab=null;render();});
  }
  function drawReportEvidence(){
    const b=state.combat,item=state.items.find(i=>i.uid===reportFocus);if(!item){reportFocus=null;return;}
    buttons.length=0;ctx.fillStyle="#061216ec";ctx.fillRect(0,0,W,H);round(240,170,920,570,18,C.panel,C.gold,2);
    txt(itemName(item),270,212,25,C.cream,850);const events=(b.evidence||[]).filter(e=>e.uid===item.uid||e.related===item.uid),related=new Set(events.flatMap(e=>[e.uid,e.related]));related.add(item.uid);
    for(let y=0;y<4;y++)for(let x=0;x<6;x++)round(270+x*46,275+y*46,43,43,5,"#10262b",frameBlocked(x,y)?C.red:C.edge);
    for(const i of equipped()){const [w,h]=shape(i),x=270+i.x*46,y=275+i.y*46;round(x+1,y+1,w*46-4,h*46-4,5,"#243c40",i.uid===item.uid?C.gold:related.has(i.uid)?C.mint:C.edge,related.has(i.uid)?3:1);itemImage(i.type,x+5,y+5,w*46-12,h*46-12);}
    txt("GOLD: SELECTED / MINT: RELATED",270,485,11,C.gold,800);
    const impact=b.contributions[item.uid]||{};wrap(`Power spent: ${impact.powerSpent||0}. Skipped shots: ${impact.powerStarved||0}. Offline cycles: ${impact.missedCycles||0}.`,270,524,280,25,16,C.cream);
    let y=276;for(const event of events.slice(-6)){const other=state.items.find(i=>i.uid===(event.uid===item.uid?event.related:event.uid));y=wrap(`Cycle ${event.turn}: ${event.reason}${other?" — "+itemName(other):""}${event.value?" ("+event.value+")":""}`,590,y,530,21,14,C.cream)+16;}
    if(!events.length)wrap("No additional causal events recorded for this module. Its damage, healing and protection totals remain in the report.",590,280,510,25,17,C.muted);
    smallButton("CLOSE · ESC",915,682,210,32,()=>{reportFocus=null;render();});
  }
  function addItem(type, x = null, y = null, rot = false, scarred = false, origin = null) { const item = { uid: state.nextUid++, type, x, y, rot, scarred, origin, mod:null, evolution:null, port:"auto", feedMode:"local" }; state.items.push(item); return item; }
  function itemName(item){if(item.edition)return EDITIONS[item.edition].name;return `${item.upgrade?(SUPPORT_UPGRADES[item.type]?.[item.upgrade]?.name||"")+" ":""}${item.scarred?"Scarred ":""}${item.mod?FUSION_MODS[item.mod].prefix+" ":""}${item.evolution?({rapid:"Overclocked ",breach:"Borehead ",siege:"Siege "}[item.evolution]||""):""}${ITEMS[item.type].name}`;}
  function cyclePort(item){if(!item||item.type!=="battery"||state.mode!=="prep")return;item.port=PORTS[(PORTS.indexOf(item.port||"auto")+1)%PORTS.length];state.message=`Battery outlet ${item.port.toUpperCase()}: ${batteryRoutes().filter(route=>route.from===item.uid).length} receiver(s) connected.`;render();}
  function cycleFeed(item){if(!item||!["targeting","coolant"].includes(item.type)||state.mode!=="prep")return;item.feedMode=FEED_MODES[(FEED_MODES.indexOf(item.feedMode||"local")+1)%FEED_MODES.length];state.message=`${ITEMS[item.type].name} feeds ${item.feedMode.toUpperCase()}: ${item.feedMode==="local"?"strong adjacent effect":"weaker support along one line"}.`;render();}
  function evolveDonor(item){return state.items.find(other=>other.uid!==item.uid&&other.type===item.type&&!other.mod&&!other.evolution&&!other.scarred&&!other.edition);}
  function evolveWeapon(item,evolution){
    if(state.mode!=="prep"||!item||item.edition||item.mod||item.evolution||!ITEMS[item.type].weapon||state.scrap<2||!["rapid","breach","siege"].includes(evolution))return;
    const donor=evolveDonor(item);if(!donor)return;
    layoutUndo=null;state.items=state.items.filter(other=>other.uid!==donor.uid);state.scrap-=2;item.evolution=evolution;
    if(item.x!=null&&!canPlace(item,item.x,item.y)){item.x=null;item.y=null;state.selected=item.uid;}
    state.message=`${itemName(item)} evolved from two copies. ${evolution==="rapid"?"+2 hit, +2 heat each shot.":evolution==="siege"?"Heat drives up to +4 hit; no heat throttling. +1 power cost, +2 heat.":"+3 hit and 1 pierce every other cycle; wider footprint."}`;render();
  }
  function fusionDonor(item,mod){return state.items.find(other=>other.uid!==item.uid&&other.type===FUSION_MODS[mod].donor&&!other.edition);}
  function fuseWeapon(item,mod){
    if(state.mode!=="prep"||!item||item.edition||item.mod||item.evolution||!ITEMS[item.type].weapon||state.scrap<3)return;
    const donor=fusionDonor(item,mod);if(!donor)return;
    layoutUndo=null;state.items=state.items.filter(other=>other.uid!==donor.uid);state.scrap-=3;item.mod=mod;
    state.message=`${itemName(item)} forged from ${ITEMS[donor.type].name}. ${FUSION_MODS[mod].effect}`;render();
  }
  function scarKind(type){if(type==="plating"||type==="bone_plating")return "armor";if(type==="barrier_coil")return "shield";if(type==="coral_graft")return "repair";return "attack";}
  function scarEffect(type){return ({attack:"Attacks gain 3 damage and add 1 heat.",armor:"Blocks 2 more per hit but adds 1 heat when it blocks.",shield:"Generates 2 more shield but consumes 1 hull per activation.",repair:"Restores 3 more hull but adds 2 heat when it repairs."})[scarKind(type)];}
  function originEffect(origin){return ({"Cinder Rat":"First activation each cycle charges +1 frame hit.","Maki Pup":"First activation marks the next item hit +1 damage and strain.","Butterback":"First activation each cycle grants 2 shield.","Bramble Bat":"First activation seeds 2 end-cycle corrosion."})[origin]||"";}
  function scarSummary(type){return ({attack:"+3 DAMAGE / +1 HEAT",armor:"+2 BLOCK / +1 HEAT",shield:"+2 SHIELD / -1 HULL",repair:"+3 HEAL / +2 HEAT"})[scarKind(type)];}
  function resetRun(seed=null) {
    layoutUndo=null;inspectUid=null;lastInspectedUid=null;workshopTab=null;reportFocus=null;rangeBackup=null;delete state.practice;state.mutation="standard";state.mutationChosen=false;state.layoutVersion=1;state.tokens=1;state.compartment=null;state.frameUpgrade=null;state.contract=null;state.refitUsed=[];state.supplyPage=0;
    state.runSeed=chooseSeed(seed);encounterCache.clear();state.moveBaseline=null;state.layoutChange=null;
    state.guide={enabled:state.guideEnabled,moved:false,stage:0};
    state.wave = 0; state.routeChoice=0;state.nextUid = 1; state.items = []; state.selected = null; state.reward = null;state.salvagePicked=null; state.rewardRoll=0;state.rewardCopy=false;state.rerollsLeft=2;state.scrap=0;state.bayOpen=false;state.reserve=null;state.targetProtocol="intent";state.surgePolicy="off";state.reportOpen=false;state.reportPage=0;state.combat=null; state.log = []; state.directive="standard"; state.message = "Arrange your loadout, power routes, and pilot protocols before deployment.";
    for(const [type,x,y] of FRAMES[state.frame].starter) addItem(type,x,y);
    state.runHull=buildStats().hp;
    state.mode = "prep";
  }
  function shape(item) { let [w,h] = ITEMS[item.type].shape; if(item.evolution==="breach")w++; return item.rot ? [h,w] : [w,h]; }
  function cells(item) { if (item.x == null) return []; const [w,h] = shape(item); const a = []; for (let yy=0; yy<h; yy++) for (let xx=0; xx<w; xx++) a.push([item.x+xx,item.y+yy]); return a; }
  function occupied(x,y,except) { return state.items.find(i => i.uid !== except && cells(i).some(([cx,cy]) => cx===x && cy===y)); }
  function canPlace(item,x,y) { const [w,h] = shape(item); if (x<0 || y<0 || x+w>GRID.cols || y+h>(state.bayOpen?GRID.rows:GRID.rows-1)||state.compartment==="insulated"&&y<3&&y+h>3) return false; for(let yy=0;yy<h;yy++) for(let xx=0;xx<w;xx++) if(frameBlocked(x+xx,y+yy)||occupied(x+xx,y+yy,item.uid)) return false; return true; }
  function adjacent(a,b) { if(circuitBoundary(a,b))return false;return cells(a).some(([ax,ay]) => cells(b).some(([bx,by]) => Math.abs(ax-bx)+Math.abs(ay-by)===1)); }
  function equipped() {
    return state.items.filter(item => item.x != null).sort((a,b) => a.y-b.y || a.x-b.x || a.uid-b.uid);
  }
  function isPlayerOffline(item,b=state.combat){return !!(item&&b&&state.mode==="battle"&&b.playerOffline[item.uid]===b.turn);}
  function coverFor(item,b=null){return equipped().find(other=>other.uid!==item.uid&&["plating","bone_plating"].includes(other.type)&&adjacent(other,item)&&!(b&&b.playerOffline[other.uid]===b.turn))||null;}
  function exposedEdge(item){return cells(item).some(([x])=>x===0||x===GRID.cols-1);}
  function threatenedPlayerItem(b){
    const items=equipped().filter(item=>!isPlayerOffline(item,b));if(!items.length)return null;
    const style=sabotageFor(b.enemy).kind;
    if(style==="edge"){const edge=items.filter(exposedEdge);return edge.find(item=>ITEMS[item.type].weapon)||edge.find(item=>item.type==="battery")||edge[0]||items[0];}
    if(style==="power"){const routes=batteryRoutes();return items.find(item=>routes.some(route=>route.to===item.uid))||items.find(item=>item.type==="battery")||items[0];}
    if(style==="armor")return items.find(item=>["plating","bone_plating","mirror_carapace"].includes(item.type))||items[0];
    if(style==="flank")return [...items].reverse().find(item=>cells(item).some(([x,y])=>y>=2||x===GRID.cols-1))||items.at(-1);
    return [...items].sort((a,b)=>(ITEMS[b.type].attack||0)-(ITEMS[a.type].attack||0))[0];
  }
  function storedItems(){return state.items.filter(item=>item.x==null);}
  function dismantleSelected(){
    if(state.mode!=="prep")return;
    const item=storedItems().find(value=>value.uid===state.selected);if(!item)return;
    layoutUndo=null;state.items=state.items.filter(value=>value.uid!==item.uid);state.selected=null;state.scrap++;
    state.message=`${itemName(item)} dismantled for 1 Scrap. ${storedItems().length}/${STORAGE_LIMIT} storage slots used.`;render();
  }
  function neighbor(item,predicate) {
    return equipped().find(other => other.uid !== item.uid && !isPlayerOffline(other) && predicate(other) && adjacent(item,other));
  }
  function feeds(provider,receiver){
    if(provider.x==null||receiver.x==null||circuitBoundary(provider,receiver))return false;
    const mode=provider.feedMode||"local";
    if(mode==="local")return adjacent(provider,receiver);
    return cells(provider).some(([px,py])=>cells(receiver).some(([rx,ry])=>mode==="row"?py===ry:px===rx));
  }
  function weaponGuide(weapon){return equipped().find(item=>item.type==="targeting"&&!isPlayerOffline(item)&&feeds(item,weapon))||null;}
  function pilotCircuit(){
    const items=equipped(),pilot=PILOTS[state.pilot].id;
    if(pilot==="toast"){
      for(const a of items.filter(item=>["plating","bone_plating"].includes(item.type)))for(const b of items.filter(item=>item.type==="barrier_coil"))if(adjacent(a,b)){const third=items.find(item=>["coolant","mirror_carapace"].includes(item.type)&&(adjacent(item,a)||adjacent(item,b)));const path=third?.type==="mirror_carapace"?"retaliate":third?"vent":null;return {name:"SHELL COUNTER",rank:third?3:2,path,first:a.uid,second:b.uid,third:third?.uid||null,desc:path==="vent"?"First plating block charges +2 frame hit and vents 2 heat.":path==="retaliate"?"First plating block charges +4 frame hit, but adds 1 heat.":"First plating block each cycle charges +2 to the next frame strike."};}
    }else if(pilot==="berry"){
      for(const a of items.filter(item=>ITEMS[item.type].weapon))for(const b of items.filter(item=>item.type==="targeting"))if(adjacent(a,b)){const third=items.find(item=>(item.type==="battery"&&batteryFor(a)?.uid===item.uid||item.type==="echo_spindle"&&adjacent(item,a)));const path=third?.type==="echo_spindle"?"echo":third?"guard":null;return {name:"NIGHT SIGNAL",rank:third?3:2,path,first:a.uid,second:b.uid,third:third?.uid||null,desc:path==="guard"?"First linked shot pierces 1 armor and burns 2 guard.":path==="echo"?"First linked shot pierces 1 armor and gains 3 damage, but adds 2 heat.":"First linked weapon shot each cycle pierces 1 armor."};}
    }else if(pilot==="sushi"){
      for(const a of items.filter(item=>["repair","coral_graft","field_stitcher"].includes(item.type)))for(const b of items.filter(item=>["coolant","cryo_tank","cryo_nozzle"].includes(item.type)))if(adjacent(a,b)){const third=items.find(item=>["phase_capacitor","blood_pump"].includes(item.type)&&(adjacent(item,a)||adjacent(item,b)));const path=third?.type==="blood_pump"?"sanguine":third?"shield":null;return {name:"TIDAL LOOP",rank:third?3:2,path,first:a.uid,second:b.uid,third:third?.uid||null,desc:path==="shield"?"Linked repair grants 2 shield and turns up to 3 overheal into shield.":path==="sanguine"?"Linked repair grants 2 shield and deals 3 corrosion, but adds 1 heat.":"Linked repair also grants 2 shield."};}
    }
    return null;
  }
  function circuitOnline(b){const circuit=b.stats.pilotCircuit;return !!(circuit&&[circuit.first,circuit.second,circuit.third].filter(Boolean).every(uid=>!isPlayerOffline(state.items.find(item=>item.uid===uid),b)));}
  function socketRole(item){
    if(ITEMS[item.type].weapon)return "weapon";
    if(["plating","bone_plating"].includes(item.type))return "armor";
    if(["coolant","cryo_tank","cryo_nozzle"].includes(item.type))return "cooling";
    if(["repair","coral_graft","field_stitcher"].includes(item.type))return "repair";
    if(item.type==="targeting")return "targeting";
    return null;
  }
  function socketFor(item){return item.x==null?null:FRAME_SOCKETS[FRAMES[state.frame].id].find(([x,y,role])=>role===socketRole(item)&&cells(item).some(([cx,cy])=>cx===x&&cy===y))||null;}
  function batteryRoutes(){
    const items=equipped(),claimed=new Set(),routes=[];
    for(const battery of items.filter(item=>item.type==="battery")){
      const direction=battery.port||"auto",delta={up:[0,-1],right:[1,0],down:[0,1],left:[-1,0]}[direction];
      const receivers=items.filter(item=>item.uid!==battery.uid&&!claimed.has(item.uid)&&(ITEMS[item.type].weapon||["plating","phase_capacitor"].includes(item.type))&&adjacent(battery,item)&&(!delta||cells(battery).some(([bx,by])=>cells(item).some(([ix,iy])=>ix-bx===delta[0]&&iy-by===delta[1]))));
      const chosen=receivers.slice(0,direction==="split"?2:1),shared=chosen.length===2;
      for(const receiver of chosen){routes.push({from:battery.uid,to:receiver.uid,shared});claimed.add(receiver.uid);}
    }
    return routes;
  }
  function batteryFor(item){const route=batteryRoutes().find(entry=>entry.to===item.uid);const battery=route?state.items.find(value=>value.uid===route.from):null;return isPlayerOffline(battery)?null:battery;}
  function batteryPower(item){const route=batteryRoutes().find(entry=>entry.to===item.uid),battery=batteryFor(item);return route&&battery?Math.max(1,(route.shared?1:3)+(battery.upgrade==="amplifier"?2:battery.upgrade==="reservoir"?-1:0)):0;}
  function connectionSnapshot(){
    const items=equipped(),routes=batteryRoutes(),result={items:{},circuit:pilotCircuit()};
    for(const item of items){const route=routes.find(r=>r.to===item.uid),guide=ITEMS[item.type].weapon?weaponGuide(item):null;
      result.items[item.uid]={name:itemName(item),power:route?(route.shared?1:3):0,cover:coverFor(item)?1:0,aim:guide?(guide.feedMode==="local"?2:1)+(socketFor(guide)?1:0):0,socket:socketFor(item)?.[2]||"",cooling:ITEMS[item.type].weapon?items.filter(other=>other.type==="coolant"&&other.feedMode!=="local"&&feeds(other,item)).length:0,healers:item.type==="blood_pump"?items.filter(other=>["repair","coral_graft","field_stitcher","leech_pod","siphon_probe"].includes(other.type)&&adjacent(other,item)).length:0,earlierShots:["coolant","cryo_tank","cryo_nozzle"].includes(item.type)?items.slice(0,items.indexOf(item)).filter(other=>ITEMS[other.type].weapon).length:0};
      Object.assign(result.items[item.uid],{lane:["cannon","bone_mortar"].includes(item.type)&&clearMuzzle(item)?1:0,reactors:ITEMS[item.type].weapon?items.filter(i=>i.type==="kiln_core"&&influences(i,item)).length:0,tissue:item.type==="coral_graft"&&items.some(i=>i.uid!==item.uid&&BIO_MODULES.has(i.type)&&influences(item,i))?1:0});
    }return result;
  }
  function compareConnections(before,after){
    const changes=[],labels={lane:"clear firing lane",reactors:"reactor links (+damage / +heat)",tissue:"diagonal tissue link (spends shield)",power:"power",cover:"cover",aim:"aim",socket:"socket",cooling:"coolant feeds",healers:"healing links",earlierShots:"weapons acting before cooling"};
    for(const uid of new Set([...Object.keys(before.items),...Object.keys(after.items)]))for(const key of Object.keys(labels)){const a=before.items[uid]?.[key]||0,b=after.items[uid]?.[key]||0;if(a===b)continue;changes.push({uid:Number(uid),name:(after.items[uid]||before.items[uid]).name,kind:key,before:a,after:b,gain:!!b&&(!a||typeof b==="number"&&b>a),text:`${labels[key]}: ${a||"none"} → ${b||"none"}`});}
    const circuitKey=c=>c?`${c.name} ${c.rank}${c.path?" / "+c.path:""}`:"none";
    if(circuitKey(before.circuit)!==circuitKey(after.circuit))changes.push({uid:null,name:"Pilot circuit",kind:"circuit",before:circuitKey(before.circuit),after:circuitKey(after.circuit),gain:(after.circuit?.rank||0)>(before.circuit?.rank||0),tradeoff:!!after.circuit&&after.circuit.rank===before.circuit?.rank,text:`${circuitKey(before.circuit)} → ${circuitKey(after.circuit)}`});
    const priority={circuit:0,lane:1,power:2,reactors:3,tissue:3,cover:4,socket:5,aim:6,cooling:7,healers:8,earlierShots:9};return changes.sort((a,b)=>priority[a.kind]-priority[b.kind]);
  }
  function placementPreview(){
    const item=state.items.find(i=>i.uid===state.selected),cell=state.hover&&gridAt(...state.hover);
    if(!item||!cell)return state.layoutChange;
    if(!canPlace(item,...cell))return {valid:false,title:"SPACE BLOCKED",changes:[],cell,uid:item.uid};
    const before=state.moveBaseline||connectionSnapshot(),old=[item.x,item.y];let after;
    try{[item.x,item.y]=cell;after=connectionSnapshot();}finally{[item.x,item.y]=old;}
    return {valid:true,title:"IF PLACED HERE",changes:compareConnections(before,after),cell,uid:item.uid};
  }
  function placeItem(item,x,y){item.x=x;item.y=y;const after=connectionSnapshot();state.layoutChange={valid:true,title:"PLACEMENT APPLIED",changes:compareConnections(state.moveBaseline||after,after)};state.moveBaseline=null;state.selected=null;state.message=`${itemName(item)} placed. ${state.layoutChange.changes.length} connection changes.`;if(state.guide?.enabled){state.guide.moved=true;refreshGuide();}playSound("place");}
  function signatureLink(frame,signature) {
    const partner=({
      "bulwark-bastion":"plating","nightwing-razor":"saw","nightwing-signal":"targeting",
      "tidewalker-mender":"repair","tidewalker-condenser":"coolant","tidewalker-splicer":"repair"
    })[frame.id];
    return !!(signature && partner && neighbor(signature,item => item.type===partner));
  }
  function buildStats() {
    const pilot=PILOTS[state.pilot],frame=FRAMES[state.frame],items=equipped();
    const signature=items.find(item => item.type===frame.signature);
    let armor=pilot.armor+frame.armor,vent=2,links=0,openingShield=0,slow=0;
    for(const item of items) {
      const def=ITEMS[item.type];
      vent+=((item.type==="coolant"&&item.feedMode!=="local")?1:(def.cooling||0))+(socketFor(item)?.[2]==="cooling"?1:0)-(currentSector().id==="cryo"&&def.cooling?1:0);
      if(item.type==="plating") {armor+=2+(item.scarred?2:0)+(socketFor(item)?.[2]==="armor"?1:0);if(batteryFor(item)){armor+=batteryPower(item)===1?1:2;links++;}}
      if(item.type==="bone_plating") armor+=3+(item.scarred?2:0)+(socketFor(item)?.[2]==="armor"?1:0);
      if(def.weapon) {
        if(batteryFor(item))links++;
        if(weaponGuide(item))links++;
        links+=items.filter(other=>other.type==="coolant"&&other.feedMode!=="local"&&feeds(other,item)).length;
      }
      if(item.type==="phase_capacitor") {
        const powered=!!batteryFor(item);
        openingShield+=powered?(batteryPower(item)===1?2:4):1;if(powered)links++;
      }
      if(item.type==="cryo_nozzle"&&neighbor(item,other=>other.type==="coolant")){slow++;links++;}
      if(item.type==="field_stitcher"&&neighbor(item,other=>other.type==="plating"||other.type==="bone_plating"))links++;
      if(item.type==="leech_pod"&&neighbor(item,other=>ITEMS[other.type].weapon))links++;
      if(item.type==="blood_pump")links+=items.filter(other=>other.uid!==item.uid&&["repair","coral_graft","field_stitcher"].includes(other.type)&&adjacent(item,other)).length;
    }
    return {
      hp:frame.hp+pilot.hp,frameDamage:5+pilot.power+frame.power-(state.directive==="fortify"?2:0),
      baseArmor:Math.max(0,pilot.armor+frame.armor-(state.mutation==="conductive"?1:0)),armor,vent,links:links+(signatureLink(frame,signature)?1:0),
      placed:items.length,signature:!!signature,linked:signatureLink(frame,signature),powerRoutes:batteryRoutes(),activeSockets:items.filter(item=>socketFor(item)).map(item=>({uid:item.uid,role:socketRole(item)})),
      ability:frame.ability,openingShield:openingShield+(state.mutation==="shieldfuel"?4:0),enemySlow:Math.min(3,slow),pilotCircuit:pilotCircuit(),sharedPower:powerSupply(),powerDemand:items.filter(i=>ITEMS[i.type].weapon).reduce((n,i)=>n+powerCost(i)+(i.evolution==="siege"?1:0),0)
    };
  }
  function moduleDue(item,turn) {
    if(item.type==="relay_optic"&&frameSpec("clock"))return turn%2===0;
    if(item.type==="veil_drive"&&frameSpec("stalker"))return (turn-1)%3===0;
    if(item.upgrade==="focus"&&turn%2===0)return false;
    if(item.evolution==="breach"&&turn%2===0)return false;
    const rhythm=MODULE_RHYTHM[item.type];
    if(!rhythm)return false;
    const [every,first]=rhythm;
    return every===0?turn===first:turn>=first&&(turn-first)%every===0;
  }
  function enemyIntent(b,turn=b.turn) {
    if(b.enemy.practice)return {key:"dummy",name:"TEST CYCLE",detail:b.enemy.practice==="evasion"?"8 incoming damage":"No incoming damage",hits:b.enemy.practice==="evasion"?[8]:[],guard:b.enemy.practice==="shield"?6:0};
    const e=b.enemy,pattern=b.phase===2&&e.phasePattern?e.phasePattern:e.pattern,key=pattern[(turn-1)%pattern.length],a=e.attack,repair=e.formation?.id==="regenerator"?7:5;
    const intents={
      jab:{name:"HOOK",detail:a+" damage",hits:[a]},
      windup:{name:"BRACE & CHARGE",detail:"Guard 4; no attack",guard:4,hits:[]},
      slam:{name:"BREACH SLAM",detail:(a+6)+" damage; pierces 2 armor",hits:[a+6],pierce:2},
      double:{name:"TWIN STRIKE",detail:"Two "+Math.ceil(a*.65)+"-damage hits",hits:[Math.ceil(a*.65),Math.ceil(a*.65)]},
      jam:{name:"SIGNAL JAM",detail:(a-2)+" damage; next action -3",hits:[a-2],jam:1},
      brace:{name:"ARMORED BRACE",detail:"Guard 4; "+(a-2)+" return",guard:4,hits:[a-2]},
      repair:{name:"FIELD REPAIR",detail:(a-4)+" damage; repairs "+repair+" hull",hits:[a-4],heal:repair},
      evade:{name:"VEIL STEP",detail:"Evades first hit; no attack",evade:.45,hits:[]},
      slash:{name:"DIVE SLASH",detail:(a+2)+" damage",hits:[a+2]},
      rake:{name:"RENDING RAKE",detail:(a-1)+" damage; 2-turn bleed",hits:[a-1],bleed:2},
      pulse:{name:"COMMAND PULSE",detail:"Breaks 4 shield; "+a+" damage",hits:[a],shieldBreak:4},
      siphon:{name:"LATTICE SIPHON",detail:(a-2)+" damage; heals on hit",hits:[a-2],siphon:true},
      overload:{name:"CORE OVERLOAD",detail:"Breaks 6 shield; "+(a+6)+" damage",hits:[a+6],shieldBreak:6,pierce:3}
    };
    const intent={key,...intents[key],hits:[...(intents[key].hits||[])]};
    if(e.phasePattern&&b.subsystems){const broken=b.subsystems;if(broken.guard){intent.guard=0;intent.hits=intent.hits.map(n=>n+2);}if(broken.siphon){intent.siphon=false;intent.hits=intent.hits.map(n=>n+1);}if(broken.pulse){intent.shieldBreak=0;if(key==="pulse")intent.hits=intent.hits.map(n=>n+2);}if(broken.overload&&key==="overload"){intent.hits=intent.hits.map(n=>Math.max(1,n-5));intent.shieldBreak=0;}}
    if(e.phasePattern&&Object.keys(b.subsystems||{}).length)intent.detail=intent.hits.join(" + ")+" damage"+(intent.guard?" · guard "+intent.guard:"")+(intent.shieldBreak?" · breaks "+intent.shieldBreak+" shield":"")+(key==="siphon"&&!intent.siphon?" · drain offline":"");
    return intent;
  }
  function combatLog(message) {
    state.log.push(message);
    if(state.combat?.recordingBeat)state.combat.beatEvents.push(message);
    if(state.log.length>30)state.log.splice(0,state.log.length-30);
  }
  function recordContribution(item,kind,amount){
    if(!item||!amount||!state.combat)return;
    const row=state.combat.contributions[item.uid]||{damage:0,healing:0,blocking:0,shield:0,venting:0};
    row[kind]=(row[kind]||0)+amount;state.combat.contributions[item.uid]=row;
  }
  function actionVisual(side,uid,kind,targetUid=null,frameId=null) {
    const b=state.combat;if(!b)return;
    const item=uid==null?null:(side==="player"?state.items:b.enemy.loadout).find(value=>value.uid===uid),family=weaponFamily(item?.type);
    b.actionFx.push({side,uid,kind,targetUid,family,age:0,duration:kind==="breach"?.48:.36});
    if(kind==="attack"){
      const signature={"bulwark-bastion":"lockdown","bulwark-furnace":"reactor","bulwark-breacher":"drill","nightwing-razor":"slash","nightwing-signal":"signal","nightwing-shade":"ambush","tidewalker-mender":"pump","tidewalker-condenser":"cryo","tidewalker-splicer":"siphon"};
      triggerMech(side,signature[frameId]||(item?.type==="drill_lance"?"drill":item?.type==="saw"?"saw":family==="bio"?"bio":family==="slash"?"slash":uid==null?"strike":"fire"),uid==null?1:.7);
      if(frameId)b.signatureFx={id:frameId,age:0,duration:.48};
    }
    else if(kind==="block")triggerMech(side,"brace",.5);
    else if(kind==="support"&&["coolant","cryo_tank","cryo_nozzle"].includes(item?.type))triggerMech(side,"vent",.6);
    else if(kind==="support"&&["repair","coral_graft","field_stitcher"].includes(item?.type))triggerMech(side,"service",.5);
    if(kind==="attack")playSound(family);else if(kind==="block")playSound("block");
    if(b.actionFx.length>12)b.actionFx.shift();
    if(side==="player"&&uid==null)b.frameFlash.player=.55;
    if(side==="enemy")b.frameFlash.enemy=.55;
  }
  function impactVisual(side,kind,amount,type=null){
    const b=state.combat;if(!b||amount<=0)return;
    const contact=type==="drill_lance"?.64:weaponFamily(type)==="slash"?.39:weaponFamily(type)==="bio"?.52:.45;
    (b.contacts??={})[side]=contact;
    const effects=b.impactFx??=[];
    const existing=effects.find(fx=>fx.side===side&&fx.kind===kind&&fx.age===-.20);
    if(existing)existing.amount+=amount;
    else effects.push({side,kind,amount,age:-.20,duration:.30});
    if(effects.length>12)effects.shift();
  }
  function moduleRestart(side,uid){
    const b=state.combat;(b.moduleRestarts??={})[side+":"+uid]=.5;
  }
  function supportVisual(from,to,kind,side="player"){
    const b=state.combat;if(!from||!to)return;
    (b.linkFx??=[]).push({side,from:from.uid,to:to.uid,kind,age:0,duration:.4});
    b.linkFx=b.linkFx.slice(-8);
    b.actionFx=b.actionFx.filter(fx=>!(fx.side===side&&fx.uid===from.uid&&fx.kind==="support"));
  }
  function isFinishing(){const f=state.combat?.finish;return !!(f&&f.age<f.duration);}
  function markItem(item,kind="support") {
    if(!item)return;
    const b=state.combat;b.itemFlash[item.uid]=.75;
    if(b.recordingBeat&&!b.beatSources.some(source=>source.side==="player"&&source.uid===item.uid))b.beatSources.push({side:"player",uid:item.uid,name:itemName(item)});
    if(item.scarred&&item.origin&&b.scarActivated[item.uid]!==b.turn){
      b.scarActivated[item.uid]=b.turn;
      if(item.origin==="Cinder Rat"){b.provenanceCharge=Math.min(3,b.provenanceCharge+1);combatLog("Cinder scar charges +1 frame hit.");}
      else if(item.origin==="Maki Pup"){b.makiMark=Math.min(3,b.makiMark+1);combatLog("Maki scar marks the next item strike +1 damage and strain.");}
      else if(item.origin==="Butterback"){b.shield+=2;recordContribution(item,"shield",2);combatLog("Butterback scar hardens into 2 shield.");}
      else if(item.origin==="Bramble Bat"){b.scarCorrosion=Math.min(4,b.scarCorrosion+2);combatLog("Bramble scar seeds 2 end-cycle corrosion.");}
    }
    if(kind)actionVisual("player",item.uid,kind);
  }
  function enemyModuleForIntent(enemy,key) {
    return enemy.loadout.find(item=>item.actions?.includes(key));
  }
  function focusedEnemyModule(b) {
    const target=b.enemy.loadout.find(item=>item.uid===b.focusUid);
    return target&&!moduleOffline(b,target)&&!(b.moduleRecovery[target.uid]>0)?target:enemyModuleForIntent(b.enemy,b.intent.key);
  }
  function moduleOffline(b,item) {return !!(item&&b.moduleBroken[item.uid]);}
  function strainEnemyModule(b,source,damage,options) {
    if(b.enemy.practice==="evasion")return;
    if(damage<=0)return;
    const target=focusedEnemyModule(b);
    if(!target||moduleOffline(b,target)||(b.moduleRecovery[target.uid]||0)>0)return;
    let strain=1+(((options.pierce||0)>=2||options.unblockable)?1:0)+(state.directive==="hunter"?1:0)+(options.markBonus||0);
    const cover=enemyCover(b,target);if(cover){strain=Math.max(0,strain-1);markEnemyModule(cover,"block");combatLog("Screening plate absorbs 1 strain for "+ITEMS[target.type].name+".");}
    b.moduleStrain[target.uid]=Math.min(BREACH_STRAIN,(b.moduleStrain[target.uid]||0)+strain);
    b.enemyItemFlash[target.uid]=.55;
    if(b.moduleStrain[target.uid]<BREACH_STRAIN)return;
    b.moduleStrain[target.uid]=0;
    if(b.enemy.phasePattern&&!target.armor){b.subsystems??={};b.subsystems[target.uid]=true;combatLog("Command subsystem breached: "+target.uid+". Its counter-response persists.");}
    b.moduleBroken[target.uid]=target.armor?{armorTurns:2}:{pending:true};
    if(!b.harvestCandidates.some(candidate=>candidate.uid===target.uid))b.harvestCandidates.push({uid:target.uid,type:target.type,pilot:b.enemy.pilotName});
    if(target===enemyModuleForIntent(b.enemy,b.intent.key)&&!b.enemyActed){b.guardLeft=0;b.evadeReady=false;}
    b.enemyItemFlash[target.uid]=1;
    actionVisual("player",source?.uid||null,"breach",target.uid);
    combatLog("BREACH! "+ITEMS[target.type].name+(target.armor?" armor offline for 2 cycles.":" will miss its next action.")+" Extractable.");
  }
  function markEnemyModule(item,kind="support") {
    if(!item)return;
    const b=state.combat;b.enemyItemFlash[item.uid]=.75;
    if(b.recordingBeat&&!b.beatSources.some(source=>source.side==="enemy"&&source.uid===item.uid))b.beatSources.push({side:"enemy",uid:item.uid,name:ITEMS[item.type].name});
    if(kind)actionVisual("enemy",item.uid,kind);
  }
  function restoreHull(amount,label,source=null) {
    const b=state.combat,restored=Math.min(amount,b.playerMax-b.playerHp);
    if(source&&restored&&frameSpec("membrane")&&(b.membraneShield||0)<3){b.membraneShield=(b.membraneShield||0)+1;b.shield++;recordContribution(source,"shield",1);}
    b.playerHp+=restored;
    recordContribution(source,"healing",restored);
    if(source&&restored)for(const pump of equipped().filter(item=>item.type==="blood_pump"&&!isPlayerOffline(item,b)&&adjacent(item,source))){const stored=Math.min(restored,6-(b.bioCharge[pump.uid]||0));if(stored){b.bioCharge[pump.uid]=(b.bioCharge[pump.uid]||0)+stored;recordContribution(pump,"chargeStored",stored);combatLog("Blood Pump stores "+stored+" healing from "+itemName(source)+".");}}
    if(restored)combatLog(label+" restores "+restored+" hull.");
    return restored;
  }
  function ventHeat(amount,label,source=null) {
    const b=state.combat,removed=Math.min(amount,b.heat);
    b.heat-=removed;
    if(source&&amount>removed){b.wastedCooling+=amount-removed;recordContribution(source,"wastedCooling",amount-removed);}
    if(removed){b.ventPulse=.45;if(source)recordContribution(source,"venting",removed);combatLog(label+" vents "+removed+" heat.");}
    return removed;
  }
  function startBattle(enemyOverride=null) {
    if(!enemyOverride&&state.practice?.drill){runDrill();return;}
    initProgression();
    if(!enemyOverride&&storedItems().length>STORAGE_LIMIT){state.message=`Storage overflow: install or dismantle ${storedItems().length-STORAGE_LIMIT} module(s) before deployment.`;render();return;}
    layoutUndo=null;inspectUid=null;state.layoutChange=null;state.moveBaseline=null;state.selected=null;
    const stats=buildStats(),enemy=enemyOverride||currentEnemy();
    const frame=FRAMES[state.frame];
    const frameShield=frame.id==="bulwark-bastion"&&stats.signature?3:frame.id==="tidewalker-condenser"&&stats.signature?3:0;
    const focus=enemy.loadout.find(item=>item.uid===state.targetProtocol);
    state.combat={
      contract:state.practice?null:state.contract,peakHeat:0,limitedUses:{},subsystems:{},
      playerHp:Math.min(stats.hp,state.runHull??stats.hp),playerMax:stats.hp,enemyHp:enemy.hp,enemyMax:enemy.hp,
      shield:stats.openingShield+frameShield,heat:0,turn:0,timer:0,queue:[],actionIndex:0,totalActions:0,
      flash:0,playerFlash:0,playerRumble:.22,enemyRumble:0,arenaRumble:.28,
      stats,enemy,phase:1,jam:0,bleed:0,scramble:0,scramblerUid:null,mirrorUsed:{},moduleUses:{},itemFlash:{},enemyItemFlash:{},actionFx:[],frameFlash:{player:0,enemy:0},lastAction:"READY",
      focusUid:focus?.uid||null,moduleStrain:{},moduleBroken:{},moduleRecovery:{},harvestCandidates:[],contributions:{},frameDamageDone:0,
      playerStress:{},playerOffline:{},offlineLogged:{},lastThreatUid:null,disruptionCount:0,coverAbsorbed:0,scarActivated:{},provenanceCharge:0,makiMark:0,scarCorrosion:0,bioCharge:{},relayMark:false,
      actionSummary:null,beatEvents:[],beatSources:[],recordingBeat:false,comboTotals:{},beatCombos:[],mechClock:0,mechMotion:{},
      lastActorUid:null,lastActorSide:null,lastIntent:null,lastDamage:0,lastIncoming:0,enemyActed:false,leechThisTurn:0,fortifyUsed:false,surgeUsed:false,surgeUid:null,pilotCharge:0,recipeUsed:false,recipeCharged:false,railUses:{},unpoweredShots:0,wastedCooling:0,supportTriggers:0
    };
    state.paused=false;state.mode="battle";
    refreshGuide();
    state.log=["Sector "+(state.wave+1)+": "+enemy.pilotName+" pilots the "+enemy.name+"."];
    combatLog(enemy.pilotName+" "+sabotageFor(enemy).label.toLowerCase()+". Adjacent plating covers one pressure per hit.");
    if(state.directive!=="standard")combatLog(PILOTS[state.pilot].name+" orders "+DIRECTIVES[state.directive].name+".");
    if(stats.pilotCircuit)combatLog(PILOTS[state.pilot].name+" connects "+stats.pilotCircuit.name+".");
    if(currentSector().id!=="stable")combatLog(currentSector().name+": "+currentSector().rule);
    if(focus)combatLog("Target protocol locks "+ITEMS[focus.type].name+".");
    if(stats.openingShield)combatLog("Phase Capacitor opens with "+stats.openingShield+" shield.");
    prepareTurn();
  }
  function prepareTurn() {
    const b=state.combat;if(!b||state.mode!=="battle")return;
    b.turn++;
    b.powerMax=powerSupply(b);b.power=b.powerMax;b.targetMark=null;b.openWound=false;b.weaponsFired=0;b.powerLedger=[];
    b.mobility=0;b.mobilitySources={};b.mobilityCharges=[];b.membraneShield=0;b.screenUsed=false;
    b.intent=enemyIntent(b,b.turn);
    const planned=enemyModuleForIntent(b.enemy,b.intent.key);
    b.guardLeft=moduleOffline(b,planned)?0:b.intent.guard||0;b.evadeReady=!moduleOffline(b,planned)&&!!b.intent.evade;
    b.enemyActed=false;b.leechThisTurn=0;b.scramble=0;b.scramblerUid=null;b.mirrorUsed={};b.fortifyUsed=false;b.recipeUsed=false;b.recipeCharged=false;b.railUses={};b.offlineLogged={};
    if((b.intent.guard||b.intent.evade)&&!moduleOffline(b,planned)){
      const source=planned;
      markEnemyModule(source,"support");
      if(source)combatLog(ITEMS[source.type].name+" readies "+b.intent.name+".");
    }
    if(b.bleed) {
      b.playerHp=Math.max(0,b.playerHp-2);b.bleed--;combatLog("Rending wound deals 2 hull damage.");
      if(b.playerHp<=0){finishBattle(false);return;}
    }
    const items=equipped();
    for(const item of items)if(isPlayerOffline(item,b))recordContribution(item,"missedCycles",1);
    const pre=items.filter(item=>moduleDue(item,b.turn)).map(item=>({kind:"item",uid:item.uid,phase:"pre"}));
    const post=items.filter(item=>["repair","coral_graft","field_stitcher"].includes(item.type)).map(item=>({kind:"item",uid:item.uid,phase:"post"}));
    b.queue=[...pre,{kind:"frame"},{kind:"enemy"},...post,{kind:"end"}];
    b.totalActions=b.queue.length;b.actionIndex=0;b.lastAction="TURN "+b.turn+" READY";
    if(b.turn===1&&state.surgePolicy==="opening")autoSurge();
    else if(state.surgePolicy==="emergency"&&b.playerHp<=b.playerMax*.5)autoSurge();
  }
  function strikeEnemy(label,raw,options={}) {
    const b=state.combat;if(!b||state.mode!=="battle")return 0;
    if(!options.skipModifiers&&state.directive==="redline"&&options.item&&ATTACK_MODULES.has(options.item.type)){
      raw+=2;b.heat=Math.min(15,b.heat+1);combatLog("Redline drives "+itemName(options.item)+" +2 damage, +1 heat.");
    }
    if(!options.skipModifiers&&state.directive==="hunter")raw=Math.max(1,raw-1);
    if(!options.skipModifiers&&options.item?.scarred&&scarKind(options.item.type)==="attack"){
      raw+=3;b.heat=Math.min(15,b.heat+1);
      combatLog(itemName(options.item)+" surges +3 damage, +1 heat.");
    }
    const armorItem=b.enemy.loadout.find(item=>item.armor),armor=moduleOffline(b,armorItem)?0:b.enemy.armor;
    const armorBlocked=options.unblockable?0:Math.min(Math.max(0,raw-1),Math.max(0,armor-(options.pierce||0)));
    impactVisual("enemy","armor",armorBlocked,options.item?.type);
    let damage=options.unblockable?raw:Math.max(1,raw-Math.max(0,armor-(options.pierce||0)));
    if(armorBlocked)markEnemyModule(armorItem,"block");
    if(options.heatSensitive&&b.heat>=7){damage=Math.max(1,Math.floor(damage/2));recordContribution(options.item,"overheated",1);combatLog("Overheat throttles "+label+".");}
    if(b.jam&&!options.unblockable){damage=Math.max(1,damage-3);b.jam=0;combatLog("Signal jam weakens "+label+" by 3.");}
    if(!options.unblockable&&b.guardLeft){const blocked=Math.min(damage,b.guardLeft);damage-=blocked;b.guardLeft-=blocked;if(blocked){impactVisual("enemy","armor",blocked);markEnemyModule(enemyModuleForIntent(b.enemy,b.intent.key),"block");combatLog(b.enemy.pilotName+" guards "+blocked+" from "+label+".");}}
    if(!options.unblockable&&b.evadeReady){damage=Math.floor(damage*b.intent.evade);b.evadeReady=false;markEnemyModule(enemyModuleForIntent(b.enemy,b.intent.key),"block");combatLog(b.enemy.pilotName+" evades the first hit.");}
    let markBonus=0;
    if(options.item&&b.makiMark){markBonus=b.makiMark;damage+=markBonus;b.makiMark=0;combatLog("Maki scar exploits the mark +"+markBonus+" damage and strain.");}
    damage=Math.max(0,damage);
    impactVisual("enemy","hull",Math.min(b.enemyHp,damage),options.item?.type);
    b.enemyHp=Math.max(0,b.enemyHp-damage);b.lastDamage=damage;b.lastActorUid=options.item?.uid||null;
    if(options.item)recordContribution(options.item,"damage",damage);else if(options.frame)b.frameDamageDone+=damage;
    b.flash=.40;b.enemyRumble=.38;b.arenaRumble=.30;triggerMech("enemy",damage>0?"hit":"brace",Math.min(1,damage/12),.20);
    actionVisual("player",options.item?.uid||null,"attack",null,options.frame?FRAMES[state.frame].id:null);
    combatLog(label+" deals "+damage+" damage.");
    if(options.item&&options.weapon&&damage>0){
      for(const pod of equipped().filter(item=>item.type==="leech_pod"&&!isPlayerOffline(item,b)&&adjacent(item,options.item))){
        const allowed=Math.min(2,4-b.leechThisTurn);if(!allowed)break;
        b.leechThisTurn+=allowed;markItem(pod);restoreHull(allowed,"Leech Pod",pod);
      }
    }
    if(b.enemyHp>0)strainEnemyModule(b,options.item,damage,{...options,markBonus});
    if(b.enemyHp<=0){finishBattle(true);return damage;}
    if(b.enemy.phasePattern&&b.phase===1&&b.enemyHp<=b.enemyMax*.5){b.phase=2;combatLog(b.enemy.pilotName+"'s command core overloads. Phase 2!");}
    return damage;
  }
  function gainManeuver(item){
    const b=state.combat;
    if(FRAMES[state.frame].family!=="wing"||b.enemyActed||b.mobilitySources?.[item.uid])return;
    b.mobilitySources??={};b.mobilityCharges??=[];b.mobilitySources[item.uid]=true;
    const cap=frameSpec("slip")?6:4,earned=Math.min(frameSpec("slip")?3:2,cap-(b.mobility||0));if(!earned)return;
    b.mobility=(b.mobility||0)+earned;b.mobilityCharges.push({uid:item.uid,amount:earned});
    recordContribution(item,"evasionEarned",earned);evidence(item,"Weapon recoil earned Nightwing evasion for this cycle",null,earned);
    combatLog(itemName(item)+" drives evasive thrust +"+earned+" ("+b.mobility+"/"+cap+").");
  }
  function spendManeuver(amount,blocked=false){
    const b=state.combat;let remaining=Math.min(amount,b.mobility||0),spent=remaining;
    for(const charge of b.mobilityCharges||[]){
      const used=Math.min(charge.amount,remaining);charge.amount-=used;remaining-=used;
      if(used&&blocked){const item=state.items.find(i=>i.uid===charge.uid);recordContribution(item,"blocking",used);recordContribution(item,"evasionBlocked",used);evidence(item,"Evasive thrust absorbed incoming damage",null,used);if(item)markItem(item,"block");}
      if(!remaining)break;
    }
    b.mobility=Math.max(0,(b.mobility||0)-spent);
    if(blocked&&spent){b.mobilityBlocked=(b.mobilityBlocked||0)+spent;combatLog("Nightwing evades "+spent+" incoming damage.");}
    return spent;
  }
  function fireWeapon(item,base,heat,pierce=0) {
    const b=state.combat,def=ITEMS[item.type];
    b.limitedUses??={};
    if(item.edition==="missile"&&(b.limitedUses[item.uid]||0)>=2){evidence(item,"Missile pack empty until next battle");return 0;}
    if(item.edition==="aegis"&&b.shield<3){evidence(item,"Aegis shot needs 3 shield");return 0;}
    if(!spendPower(item))return 0;
    if(item.edition==="aegis")b.shield-=3;
    if(item.edition==="missile")b.limitedUses[item.uid]=(b.limitedUses[item.uid]||0)+1;
    gainManeuver(item);
    if(item.type==="carrion_engine"){b.playerHp-=4;combatLog("Carrion Engine consumes 4 hull.");}
    let damage=base;
    if(item.operatingMode==="economy"){damage=Math.max(1,damage-2);heat=Math.max(0,heat-1);}
    if(item.operatingMode==="barrage"){damage+=3;heat+=2;}
    if(item.edition==="missile")damage+=6;if(item.edition==="aegis")damage+=5;
    if(inCompartment(item)){if(state.compartment==="rack"){damage+=2;heat++;}if(state.compartment==="insulated")heat=Math.max(0,heat-2);}
    if(item.type==="drill_lance"&&frameSpec("driver"))damage+=3;
    if(item.type==="siphon_probe"){if(frameSpec("predator"))damage+=2;if(frameSpec("donor"))damage=Math.max(1,damage-2);}
    if(b.frostCharge){damage+=b.frostCharge;combatLog("Frost chamber releases +"+b.frostCharge+" damage.");b.frostCharge=0;}
    if(state.mutation==="breathing")damage=Math.max(1,damage-1);
    if(item.type==="cannon"&&clearMuzzle(item)){damage+=2;recordContribution(item,"clearShots",1);evidence(item,"Clear firing lane added 2 damage",null,2);}
    if(item.type==="bone_mortar"&&!clearMuzzle(item)){damage=Math.max(1,damage-4);heat+=2;recordContribution(item,"obstructed",1);evidence(item,"Blocked firing lane lost 4 damage and added 2 heat");combatLog("Mortar obstruction: -4 damage, +2 heat.");}
    for(const kiln of equipped().filter(i=>i.type==="kiln_core"&&!isPlayerOffline(i,b)&&influences(i,item))){damage+=2;heat++;markItem(kiln);supportVisual(kiln,item,"power");evidence(item,"Kiln cross-feed added 2 damage and 1 heat",kiln,2);}
    let marked=false;
    if(b.targetMark?.charges>0){marked=true;const marker=state.items.find(i=>i.uid===b.targetMark.uid);damage+=b.targetMark.damage;pierce++;b.targetMark.charges--;evidence(item,"Consumed an earlier targeting mark",marker,b.targetMark.damage);if(marker)supportVisual(marker,item,"target");combatLog("Targeting sequence: +"+b.targetMark.damage+" damage, +1 pierce.");}
    if(marked&&frameSpec("screen")&&!b.screenUsed){b.screenUsed=true;b.shield+=3;heat++;}
    if(b.relayMark){pierce+=2;b.relayMark=false;combatLog("Relay Optic guides "+itemName(item)+" through 2 more armor.");recordContribution(item,"guidedShots",1);recordCombo("lock","LOCK & PIERCE",item,2,"pierce applied");}
    if(item.evolution==="rapid"){damage+=2;heat+=2;}
    if(item.evolution==="breach"){damage+=3;pierce++;}
    if(item.evolution==="siege"){damage+=Math.min(4,Math.floor(b.heat/3));heat+=2;}
    if(item.mod==="cryo"){ventHeat(3,itemName(item));damage=Math.max(1,damage-1);}
    const battery=batteryFor(item);
    const targeting=weaponGuide(item);
    if(currentSector().id==="blackout"&&!battery){damage=Math.max(1,damage-1);combatLog("Blackout weakens unpowered "+def.name+" -1.");}
    if(currentSector().id==="flood"&&battery&&(battery.port||"auto")==="auto"){heat++;combatLog("Flooded AUTO route leaks +1 heat.");}
    if(currentSector().id==="scar"&&(item.mod||item.scarred)){heat++;combatLog("Lattice Scar excites the graft +1 heat.");}
    if(b.stats.pilotCircuit?.name==="NIGHT SIGNAL"&&circuitOnline(b)&&b.stats.pilotCircuit.first===item.uid&&!b.recipeUsed){pierce++;b.recipeUsed=true;combatLog("Night Signal guides the first shot through 1 armor.");if(b.stats.pilotCircuit.path==="guard"&&b.guardLeft){const burned=Math.min(2,b.guardLeft);b.guardLeft-=burned;combatLog("Advanced Night Signal burns "+burned+" guard.");markItem(state.items.find(value=>value.uid===b.stats.pilotCircuit.third),"support");}else if(b.stats.pilotCircuit.path==="echo"){damage+=3;heat+=2;combatLog("Echo Lock amplifies the first shot +3, +2 heat.");markItem(state.items.find(value=>value.uid===b.stats.pilotCircuit.third),"support");}}
    if(battery){const power=batteryPower(item);damage+=power;markItem(battery);supportVisual(battery,item,"power");evidence(item,"Battery route added shot damage",battery,power);combatLog("Battery "+(power===1?"splits into ":"powers ")+def.name+" +"+power+".");}else{b.unpoweredShots++;recordContribution(item,"unpowered",1);}
    if(targeting){const guide=(targeting.feedMode==="local"?2:1)+(socketFor(targeting)?.[2]==="targeting"?1:0);damage+=guide;b.supportTriggers++;markItem(targeting);supportVisual(targeting,item,"target");combatLog("Targeting Chip "+(targeting.feedMode==="local"?"guides ":"feeds "+targeting.feedMode+" to ")+def.name+" +"+guide+".");}
    if(socketFor(item)?.[2]==="weapon"){damage++;combatLog("Frame hardpoint drives "+def.name+" +1.");}
    if(item.type==="shock_rail"&&battery&&b.turn%2===0){damage+=3;combatLog("Shock Rail discharges +3.");}
    if(item.type==="bone_mortar"){
      const uses=(b.moduleUses[item.uid]||0)+1;b.moduleUses[item.uid]=uses;
      if(uses%3===0){damage+=5;combatLog("Bone Mortar's third shell bursts +5.");}
    }
    const dealt=strikeEnemy(itemName(item),damage,{item,weapon:true,pierce,heatSensitive:item.evolution!=="siege"});
    if(item.type==="drill_lance"&&marked&&dealt>0){b.openWound=true;combatLog("Marked drill opens a siphon wound for this cycle.");evidence(item,"Marked drill opened a wound",null,1);}
    if(item.type==="siphon_probe"&&b.openWound&&dealt>0){b.openWound=false;const healed=restoreHull(3,"Wound siphon",item);recordCombo("wound","OPEN & DRAIN",item,healed,"wound healing");evidence(item,"Consumed the drill wound",null,healed);}
    b.heat=Math.min(15,b.heat+heat+(item.mod==="septic"?1:0));
    for(const rail of equipped().filter(other=>other.type==="coolant"&&!isPlayerOffline(other,b)&&other.feedMode!=="local"&&feeds(other,item)&&(b.railUses[other.uid]||0)<2)){
      b.railUses[rail.uid]=(b.railUses[rail.uid]||0)+1;b.supportTriggers++;markItem(rail,"support");if(ventHeat(1,"Coolant "+rail.feedMode+" feed",rail))supportVisual(rail,item,"cooling");
    }
    if(item.mod==="septic"&&state.mode==="battle")strikeEnemy(itemName(item)+" corrosion",2,{item,unblockable:true,skipModifiers:true});
    if(item.type==="siphon_probe"&&dealt>0){
      if(restoreHull((FRAMES[state.frame].id==="tidewalker-splicer"?(b.stats.linked?3:2):2)+(frameSpec("donor")?2:frameSpec("predator")?-1:0),"Siphon Probe",item))markItem(item,"support");
    }
  }
  function performItem(action) {
    const item=state.items.find(value=>value.uid===action.uid);
    if(!item||item.x==null)return;
    if(isPlayerOffline(item)){
      const b=state.combat;b.lastActorUid=item.uid;b.lastActorSide="player";b.lastAction=itemName(item)+" DISRUPTED";
      if(!b.offlineLogged[item.uid]){b.offlineLogged[item.uid]=true;b.itemFlash[item.uid]=.55;combatLog(itemName(item)+" misses this cycle while disrupted.");}
      return;
    }
    const b=state.combat,type=item.type;markItem(item,ATTACK_MODULES.has(type)&&action.phase!=="post"?null:"support");b.lastActorUid=item.uid;b.lastActorSide="player";b.lastAction=itemName(item);
    if(action.surge){b.lastAction="SURGE / "+itemName(item);b.surgeUid=null;combatLog("SURGE: "+itemName(item)+" acts again.");}
    if(action.phase==="post"){
      b.limitedUses??={};
      if((item.operatingMode==="emergency"||item.edition==="injector")&&b.playerHp>b.playerMax/2)return;
      if(item.edition==="injector"&&(b.limitedUses[item.uid]||0)>=2)return;
      let amount=(type==="repair"?2:type==="coral_graft"?2:1)+(item.scarred&&scarKind(type)==="repair"?3:0)+(socketFor(item)?.[2]==="repair"?1:0);
      if(item.edition==="injector"){amount=6;b.limitedUses[item.uid]=(b.limitedUses[item.uid]||0)+1;}
      if(item.edition==="solitary")amount=equipped().some(i=>i.uid!==item.uid&&adjacent(item,i))?1:4;
      if(item.operatingMode==="emergency")amount+=4;
      if(state.compartment==="nursery"&&inCompartment(item))amount+=2;
      if(frameSpec("triage")&&b.playerHp<=b.playerMax/2)amount+=2;
      if(type==="coral_graft"&&b.playerHp<b.playerMax&&b.shield>=2){const organ=equipped().find(i=>i.uid!==item.uid&&BIO_MODULES.has(i.type)&&!isPlayerOffline(i,b)&&influences(item,i));if(organ){b.shield-=2;amount+=2;supportVisual(organ,item,"cooling");evidence(item,"Diagonal tissue spent 2 shield for +2 repair",organ,2);}}
      if(item.scarred&&scarKind(type)==="repair"){b.heat=Math.min(15,b.heat+2);combatLog(itemName(item)+" bleeds 2 heat.");}
      const restored=restoreHull(amount,itemName(item),item);
      if(b.stats.pilotCircuit?.name==="TIDAL LOOP"&&circuitOnline(b)&&b.stats.pilotCircuit.first===item.uid){const path=b.stats.pilotCircuit.path,overflow=path==="shield"?Math.min(3,Math.max(0,amount-restored)):0;const shield=2+overflow;b.shield+=shield;recordContribution(item,"shield",shield);combatLog("Tidal Loop condenses "+shield+" shield"+(overflow?" from overheal":"")+".");if(path==="sanguine"){b.heat=Math.min(15,b.heat+1);const source=state.items.find(value=>value.uid===b.stats.pilotCircuit.third);markItem(source,"support");combatLog("Sanguine Loop spends 1 heat for a corrosion pulse.");strikeEnemy("Sanguine Loop",3,{item:source,unblockable:true,skipModifiers:true});}else if(overflow)markItem(state.items.find(value=>value.uid===b.stats.pilotCircuit.third),"support");}
      return;
    }
    switch(type){
      case "targeting":b.targetMark={uid:item.uid,charges:item.upgrade==="broadcast"?2:1,damage:item.upgrade==="focus"?4:item.upgrade==="broadcast"?1:2};combatLog(itemName(item)+" marks "+b.targetMark.charges+" later weapon(s) this cycle.");break;
      case "cannon":fireWeapon(item,5,2);break;
      case "saw":fireWeapon(item,4,1);break;
      case "drill_lance":fireWeapon(item,5,2,2);break;
      case "razor_talons":fireWeapon(item,4,1);break;
      case "siphon_probe":fireWeapon(item,3,1);break;
      case "bone_mortar":fireWeapon(item,6,4);break;
      case "shock_rail":fireWeapon(item,4,2);break;
      case "capacitor":strikeEnemy("Capacitor arc",3,{item,heatSensitive:true});b.heat=Math.min(15,b.heat+1);break;
      case "kiln_core":strikeEnemy("Kiln Core burn",3,{item,heatSensitive:true});b.heat=Math.min(15,b.heat+4);break;
      case "relay_optic":{
        const linked=!!neighbor(item,other=>other.type==="targeting");
        strikeEnemy("Relay Optic",linked?8:3,{item});if(linked&&state.mode==="battle"){b.relayMark=true;combatLog("Relay Optic primes the next weapon: +2 pierce.");}break;
      }
      case "veil_drive":if(frameSpec("cloak"))b.shield+=6;strikeEnemy("Veil Drive ambush",frameSpec("cloak")||b.turn>1?6:9,{item});break;
      case "spore_canister":strikeEnemy("Spore Canister corrosion",3,{item,unblockable:true});break;
      case "adrenal_gland":strikeEnemy("Adrenal Gland burst",5,{item});b.heat=Math.min(15,b.heat+1);break;
      case "blood_pump":{
        const charge=b.bioCharge[item.uid]||0;b.bioCharge[item.uid]=0;
        if(charge)combatLog("Blood Pump releases "+charge+" stored healing as damage.");
        const dealt=strikeEnemy("Blood Pump pulse",1+charge,{item});if(charge)recordCombo("blood","SANGUINE ENGINE",item,charge,"healing spent",dealt);break;
      }
      case "echo_spindle":{
        const weapon=neighbor(item,other=>ITEMS[other.type].weapon);
        if(!weapon){combatLog("Echo Spindle finds no adjacent weapon.");break;}
        if(weapon.type==="carrion_engine"){
          if(b.playerHp<=2){combatLog("Echo Spindle lacks hull for Carrion Engine.");break;}
          b.playerHp-=2;combatLog("Echo Spindle feeds 2 hull to Carrion Engine.");
        }
        markItem(weapon,null);
        combatLog("Echo Spindle repeats "+ITEMS[weapon.type].name+" at half base power.");
        const hpBefore=b.enemyHp;fireWeapon(weapon,Math.ceil((ITEMS[weapon.type].attack||0)/2),Math.ceil((ITEMS[weapon.type].heat||0)/2),weapon.type==="drill_lance"||weapon.type==="carrion_engine"?2:0);recordCombo("echo","ECHO CASCADE",item,hpBefore-b.enemyHp,"repeat damage");
        break;
      }
      case "scrambler_parasite":
        b.scramble=1;b.scramblerUid=item.uid;b.guardLeft=0;b.evadeReady=false;
        actionVisual("player",item.uid,"attack");
        combatLog("Scrambler Parasite locks onto "+b.intent.name+".");break;
      case "carrion_engine":
        if(b.playerHp<=4){combatLog("Carrion Engine starves below 5 hull.");break;}
        fireWeapon(item,16,4,2);break;
      case "coolant":{
        if(item.upgrade==="sink"){if((b.power||0)<1){evidence(item,"Deep sink lacked its 1 power activation cost");recordContribution(item,"powerStarved",1);break;}b.power--;}
        const removed=ventHeat(Math.max(0,(item.feedMode==="local"?3:1)+(socketFor(item)?.[2]==="cooling"?1:0)-(currentSector().id==="cryo"?1:0)+(item.upgrade==="sink"?2:item.upgrade==="recycler"?-1:0)),"Coolant",item);
        if(item.upgrade==="recycler"&&removed>=2){const restored=Math.min(1,b.powerMax-b.power);b.power+=restored;evidence(item,"Recycled cooling into shared power",null,restored);recordContribution(item,"powerRestored",restored);}break;
      }
      case "cryo_tank":{
        const converted=Math.min(3,ventHeat(3+(socketFor(item)?.[2]==="cooling"?1:0)-(currentSector().id==="cryo"?1:0),"Cryo Tank",item));
        if(converted){const shield=frameSpec("frost")?0:converted*(frameSpec("glacier")?2:1);if(frameSpec("frost"))b.frostCharge=Math.min(3,(b.frostCharge||0)+converted);b.shield+=shield;recordContribution(item,"shield",shield);combatLog("Cryo Tank turns "+converted+" heat into "+(frameSpec("frost")?"stored frost.":shield+" shield."));recordCombo("cryo","COLD FORGE",item,converted,"heat → shield");}
        if(FRAMES[state.frame].id==="tidewalker-condenser"&&b.turn%3===0){b.shield+=3;recordContribution(item,"shield",3);combatLog("Cryo Tank crystallizes 3 shield.");}
        break;}
      case "cryo_nozzle":ventHeat(2+(socketFor(item)?.[2]==="cooling"?1:0)-(currentSector().id==="cryo"?1:0),"Cryo Nozzle",item);break;
      case "field_stitcher":{
        const braced=!!neighbor(item,other=>other.type==="plating"||other.type==="bone_plating");
        const amount=braced?2:1;b.shield+=amount;recordContribution(item,"shield",amount);combatLog("Field Stitcher weaves "+amount+" shield.");break;
      }
      case "barrier_coil":{
        if(item.scarred){if(b.playerHp<=1){combatLog(itemName(item)+" cannot feed on the last hull.");break;}b.playerHp--;combatLog(itemName(item)+" consumes 1 hull.");}
        const linked=!!neighbor(item,other=>other.type==="plating");
        const amount=(linked?6:4)+(item.scarred?2:0);b.shield+=amount;recordContribution(item,"shield",amount);combatLog(itemName(item)+" generates "+amount+" shield.");break;
      }
    }
  }
  function performFrame() {
    const b=state.combat,frame=FRAMES[state.frame],pilot=PILOTS[state.pilot];
    b.lastActorUid=null;b.lastActorSide="player";b.lastAction=frame.name+" frame";b.lastActorKind="frame";
    let damage=b.stats.frameDamage,pierce=0;
    if(frameSpec("quench"))ventHeat(2,"Quench reactor");
    if(frameSpec("meltdown")){damage+=3;b.heat=Math.min(15,b.heat+2);}
    if(frameSpec("ram")&&b.shield>=2){b.shield-=2;damage+=4;}
    if(frameSpec("riposte")&&(b.mobility||0)>=2){spendManeuver(2);damage+=4;}
    if(frameSpec("slip")||frameSpec("glacier"))damage-=2;
    if(b.pilotCharge){damage+=b.pilotCharge;combatLog("Shell Counter releases +"+b.pilotCharge+" frame damage.");b.pilotCharge=0;}
    if(b.provenanceCharge){damage+=b.provenanceCharge;combatLog("Cinder scar releases +"+b.provenanceCharge+" frame damage.");b.provenanceCharge=0;}
    if(b.stats.signature){
      if(frame.id==="bulwark-furnace")damage+=Math.min(6,b.heat);
      if(frame.id==="bulwark-breacher")pierce=2;
      if(frame.id==="nightwing-razor"&&b.turn%2===0)damage+=b.stats.linked?4:2;
      if(frame.id==="nightwing-signal"&&b.turn%3===0)damage+=b.stats.linked?5:3;
      if(frame.id==="nightwing-shade"&&b.turn===1)damage+=4;
    }
    if(frameSpec("bore")){pierce=4;damage--;}
    if(frameSpec("reserve")){const spent=Math.min(2,b.power||0);b.power-=spent;b.shield+=spent*2;}
    if(pilot.id==="berry"&&b.turn%3===0){damage*=2;b.pilotSignal=.5;}
    const dealt=strikeEnemy(frame.name+" frame strike",damage,{pierce,frame:true});
    if(state.mode!=="battle")return;
    if(pilot.id==="toast"&&b.turn%3===0){b.shield+=4;b.pilotSignal=.5;combatLog("Shell Protocol raises 4 shield.");}
    if(frame.id==="bulwark-bastion"&&b.stats.signature&&b.turn%3===0){b.shield+=2;combatLog("Bastion frame raises 2 shield.");}
    if(frame.id==="tidewalker-condenser"&&b.stats.signature&&b.turn%3===0){b.shield+=2;combatLog("Condenser frame raises 2 shield.");}
    if(frame.id==="tidewalker-splicer"&&b.stats.signature&&dealt>0)restoreHull(1,"Splicer frame");
  }
  function pressurePlayerModule(b,intent,source){
    if(b.enemy.practice)return;
    if(!intent.hits.length)return;
    const target=threatenedPlayerItem(b);if(!target)return;
    const heavy=intent.pierce>=2||["rake","overload"].includes(intent.key);
    const incoming=heavy?2:1,cover=coverFor(target,b),absorbed=cover?1:0,stress=Math.max(0,incoming-absorbed);
    b.lastThreatUid=target.uid;b.coverAbsorbed+=absorbed;
    actionVisual("enemy",source?.uid||null,"sabotage",target.uid);
    if(cover){supportVisual(cover,target,"cover");evidence(target,"Plating absorbed module pressure",cover,1);combatLog(itemName(cover)+" covers "+itemName(target)+" from 1 module pressure.");}
    if(!stress)return;
    b.playerStress[target.uid]=(b.playerStress[target.uid]||0)+stress;
    combatLog(b.enemy.pilotName+" pressures "+itemName(target)+" +"+stress+".");
    if(b.playerStress[target.uid]>=2){b.playerStress[target.uid]=0;b.playerOffline[target.uid]=b.turn+1;b.disruptionCount++;evidence(target,`${b.enemy.pilotName} disrupted this module; it misses cycle ${b.turn+1}.`);combatLog(itemName(target)+" disrupted: misses its next cycle.");}
  }
  function resolveEnemy() {
    const b=state.combat,intent=b.intent,e=b.enemy;
    const source=enemyModuleForIntent(e,intent.key);
    b.lastActorUid=source?.uid||null;b.lastActorSide="enemy";b.lastAction=source?e.pilotName+" · "+ITEMS[source.type].name:e.pilotName+": "+intent.name;b.lastActorKind="enemy";
    if(moduleOffline(b,source)){
      markEnemyModule(source,"block");
      delete b.moduleBroken[source.uid];b.moduleRecovery[source.uid]=3;b.scramble=0;moduleRestart("enemy",source.uid);
      b.lastAction=ITEMS[source.type].name+" breached";b.lastIntent=intent.key;b.enemyActed=true;
      combatLog(ITEMS[source.type].name+" is breached. "+intent.name+" fails.");
      return;
    }
    if(b.scramble){
      const disruptor=state.items.find(item=>item.uid===b.scramblerUid);
      if(disruptor)markItem(disruptor,"attack");
      markEnemyModule(source,"block");
      b.lastActorUid=disruptor?.uid||null;b.lastActorSide="player";b.lastAction="Scrambler Parasite";
      b.lastIntent=intent.key;b.enemyActed=true;b.scramble=0;
      combatLog("Scrambler Parasite disables "+(source?ITEMS[source.type].name:intent.name)+".");
      return;
    }
    if(intent.hits.length||!(intent.guard||intent.evade))markEnemyModule(source,intent.hits.length?"attack":"support");
    if(source&&intent.hits.length)combatLog(ITEMS[source.type].name+" activates "+intent.name+".");
    b.lastIntent=intent.key;b.enemyActed=true;
    if(intent.shieldBreak&&b.shield){const broken=Math.min(b.shield,intent.shieldBreak);b.shield-=broken;impactVisual("player","shield",broken);combatLog(intent.name+" breaks "+broken+" shield.");}
    const nozzles=equipped().filter(item=>item.type==="cryo_nozzle"&&!isPlayerOffline(item,b)&&neighbor(item,other=>other.type==="coolant"&&!isPlayerOffline(other,b))).slice(0,3);
    if(nozzles.length){for(const item of nozzles)markItem(item);combatLog("Cryo Nozzle suppresses enemy attack by "+nozzles.length+".");}
    let total=0;const mirrorCounters=[];
    if(b.heat>=9&&(b.mobility||0)>0){const lost=spendManeuver(Math.ceil(b.mobility/2));combatLog("Overheated thrusters lose "+lost+" evasion.");}
    const tactic=tacticBonus(b);if(tactic&&intent.hits.length)combatLog(tacticFor(b.enemy).name+" adds "+tactic+" attack.");
    for(const original of intent.hits){
      const raw=original+tactic;
      let pierce=intent.pierce||0;
      const baseBlock=Math.max(0,b.stats.baseArmor-pierce);
      pierce=Math.max(0,pierce-b.stats.baseArmor);
      let incoming=Math.max(1,raw-nozzles.length-baseBlock);
      for(const item of equipped().filter(value=>!isPlayerOffline(value,b)&&(value.type==="plating"||value.type==="bone_plating"))){
        b.limitedUses??={};if(item.edition==="ablative"&&(b.limitedUses[item.uid]||0)>=3)continue;
        if(item.edition==="ablative")b.limitedUses[item.uid]=(b.limitedUses[item.uid]||0)+1;
        const rating=(item.edition==="ablative"?4:0)+(item.type==="plating"?(batteryFor(item)?(batteryPower(item)===1?3:4):2):3)+(item.scarred?2:0)+(socketFor(item)?.[2]==="armor"?1:0);
        const effective=Math.max(0,rating-pierce);pierce=Math.max(0,pierce-rating);
        const blocked=Math.min(Math.max(0,incoming-1),effective);incoming-=blocked;
        if(blocked){markItem(item,"block");recordContribution(item,"blocking",blocked);combatLog(itemName(item)+" blocks "+blocked+".");if(b.stats.pilotCircuit?.name==="SHELL COUNTER"&&circuitOnline(b)&&b.stats.pilotCircuit.first===item.uid&&!b.recipeCharged){const path=b.stats.pilotCircuit.path;b.pilotCharge+=path==="retaliate"?4:2;b.recipeCharged=true;combatLog("Shell Counter stores +"+(path==="retaliate"?4:2)+" for the next frame strike.");if(path==="vent"){const coolant=state.items.find(value=>value.uid===b.stats.pilotCircuit.third);ventHeat(2,"Advanced Shell Counter",coolant);markItem(coolant,"support");}else if(path==="retaliate"){b.heat=Math.min(15,b.heat+1);markItem(state.items.find(value=>value.uid===b.stats.pilotCircuit.third),"support");combatLog("Retaliation shell adds 1 heat.");}}if(item.type==="bone_plating"||item.scarred)b.heat=Math.min(15,b.heat+(item.type==="bone_plating"&&item.scarred?2:1));}
      }
      if(state.directive==="fortify"&&!b.fortifyUsed){const blocked=Math.min(3,incoming);incoming-=blocked;b.fortifyUsed=true;if(blocked){actionVisual("player",null,"block");combatLog("Fortify absorbs "+blocked+" from the first hit.");}}
      for(const item of equipped().filter(value=>value.type==="mirror_carapace"&&!isPlayerOffline(value,b)&&!b.mirrorUsed[value.uid])){
        const blocked=Math.min(4,incoming);if(!blocked)break;
        incoming-=blocked;b.mirrorUsed[item.uid]=true;mirrorCounters.push({item,damage:blocked+2});
        markItem(item,"block");recordContribution(item,"blocking",blocked);combatLog("Mirror Carapace catches "+blocked+" damage.");
      }
      incoming-=spendManeuver(incoming,true);
      const shielded=Math.min(b.shield,incoming);b.shield-=shielded;
      impactVisual("player","armor",Math.max(0,raw-nozzles.length-incoming),source?.type);
      impactVisual("player","shield",shielded,source?.type);
      impactVisual("player","hull",Math.min(b.playerHp,incoming-shielded),source?.type);
      const dealt=incoming-shielded;b.playerHp=Math.max(0,b.playerHp-dealt);total+=dealt;
      combatLog(e.pilotName+": "+intent.name+" deals "+dealt+(shielded?" ("+shielded+" shielded)":"")+".");
      if(b.playerHp<=0)break;
    }
    b.lastIncoming=total;
    if(intent.hits.length){b.playerFlash=.40;b.playerRumble=.32;triggerMech("player",b.lastIncoming>0?"hit":"brace",Math.min(1,Math.max(.35,b.lastIncoming/12)),.20);}
    else combatLog(e.pilotName+": "+intent.name+". No strike.");
    if(b.playerHp<=0){finishBattle(false);return;}
    pressurePlayerModule(b,intent,source);
    for(const counter of mirrorCounters){
      b.lastAction="Mirror Carapace counter";b.lastActorUid=counter.item.uid;b.lastActorSide="player";
      strikeEnemy("Mirror Carapace counter",counter.damage,{item:counter.item,unblockable:true});
      if(state.mode!=="battle")return;
    }
    if(intent.siphon&&total){const healed=Math.min(b.enemyMax-b.enemyHp,Math.ceil(total/2));b.enemyHp+=healed;if(healed)markEnemyModule(source,"support");combatLog("Lattice Siphon restores "+healed+" enemy hull.");}
    if(intent.heal){const healed=Math.min(b.enemyMax-b.enemyHp,intent.heal);b.enemyHp+=healed;if(healed)markEnemyModule(source,"support");combatLog(e.pilotName+" repairs "+healed+" hull.");}
    if(intent.jam){b.jam=intent.jam;combatLog("Next player attack is jammed.");}
    if(intent.bleed){b.bleed=intent.bleed;combatLog("Rending wound: 2 damage on the next two turns.");}
    if(intent.hits.length){
      for(const item of equipped().filter(value=>value.type==="blood_pump"&&!isPlayerOffline(value,b))){
        b.playerHp=Math.max(0,b.playerHp-1);markItem(item);combatLog("Blood Pump drains 1 hull.");
      }
    }
    if(b.playerHp<=0)finishBattle(false);
  }
  function endTurn() {
    const b=state.combat,frame=FRAMES[state.frame],pilot=PILOTS[state.pilot];
    if(b.targetMark?.charges){const marker=state.items.find(i=>i.uid===b.targetMark.uid);recordContribution(marker,"unusedMarks",b.targetMark.charges);evidence(marker,"Targeting mark expired without a later weapon. Move the marker earlier.",null,b.targetMark.charges);b.targetMark=null;}
    b.openWound=false;
    b.mobility=0;b.mobilityCharges=[];
    b.lastAction="CYCLE COMPLETE";b.lastActorUid=null;b.lastActorSide=null;b.lastActorKind="end";
    if(b.heat>=9){b.playerHp=Math.max(0,b.playerHp-2);combatLog("Emergency vent burns 2 hull.");}
    ventHeat(2+(state.mutation==="breathing"?Math.min(3,Math.floor(emptyCells()/4)):0),"Frame radiator");
    if(b.playerHp<=0){finishBattle(false);return;}
    if(frame.id==="tidewalker-mender"&&b.stats.signature&&b.turn%3===0)restoreHull(b.stats.linked?5:2,"Mender frame");
    if(pilot.id==="sushi"&&b.turn%3===0&&restoreHull(4,"Tidal Mend"))b.pilotSignal=.5;
    if(b.scarCorrosion){const amount=b.scarCorrosion;b.scarCorrosion=0;strikeEnemy("Bramble scar corrosion",amount,{unblockable:true,skipModifiers:true});if(state.mode!=="battle")return;}
    for(const [uid,expiry] of Object.entries(b.playerOffline))if(expiry<=b.turn){delete b.playerOffline[uid];moduleRestart("player",uid);combatLog((state.items.find(item=>item.uid===Number(uid))?.type?itemName(state.items.find(item=>item.uid===Number(uid))):"Module")+" reconnects.");}
    for(const item of b.enemy.loadout){
      const broken=b.moduleBroken[item.uid];
      if(broken?.armorTurns){broken.armorTurns--;if(!broken.armorTurns){delete b.moduleBroken[item.uid];b.moduleRecovery[item.uid]=3;moduleRestart("enemy",item.uid);combatLog(ITEMS[item.type].name+" armor reconnects.");}}
      if(b.moduleRecovery[item.uid]>0)b.moduleRecovery[item.uid]--;
    }
    if(state.practice&&b.turn>=3){state.mode="rangeReport";state.paused=false;}
  }
  function advanceCombatBeat() {
    const b=state.combat;if(!b||state.mode!=="battle")return;
    b.actionFx=[];b.impactFx=[];b.linkFx=[];b.itemFlash={};b.enemyItemFlash={};b.beatEvents=[];b.beatSources=[];b.beatCombos=[];b.recordingBeat=true;
    const before={enemyHp:b.enemyHp,playerHp:b.playerHp,shield:b.shield,heat:b.heat};
    if(!b.queue.length)prepareTurn();
    if(state.mode!=="battle"){b.recordingBeat=false;return;}
    const action=b.queue.shift();b.actionIndex++;
    const actor=action.kind==="item"?state.items.find(item=>item.uid===action.uid):action.kind==="enemy"?enemyModuleForIntent(b.enemy,b.intent.key):null;
    const name=action.kind==="item"?itemName(actor):action.kind==="enemy"?b.intent.name:action.kind==="frame"?FRAMES[state.frame].name+" frame":"Cycle recovery";
    if(action.kind==="item")performItem(action);
    else if(action.kind==="frame")performFrame();
    else if(action.kind==="enemy")resolveEnemy();
    else endTurn();
    if(state.mode==="battle"&&action.kind!=="end"&&state.surgePolicy==="emergency"&&b.playerHp<=b.playerMax*.5)autoSurge();
    b.peakHeat=Math.max(b.peakHeat||0,b.heat);if(b.turn===1)b.drillOpeningShots=b.weaponsFired||0;
    if(b.finish)settleContract(b.finish.win);
    b.recordingBeat=false;
    b.actionSummary={name,kind:action.kind,side:action.kind==="enemy"?"enemy":"player",uid:actor?.uid||null,type:actor?.type||null,turn:b.turn,index:b.actionIndex,damage:before.enemyHp-b.enemyHp,hull:b.playerHp-before.playerHp,shield:b.shield-before.shield,heat:b.heat-before.heat,sources:[...b.beatSources],events:[...b.beatEvents],combos:[...b.beatCombos]};
    saveRun();
  }
  function autoSurge(){
    const b=state.combat;if(!b||b.surgeUsed)return;
    const weapons=equipped().filter(item=>ITEMS[item.type].weapon);
    const support=equipped().filter(item=>["repair","coral_graft","field_stitcher","barrier_coil","coolant","cryo_tank","cryo_nozzle"].includes(item.type));
    const candidates=state.surgePolicy==="emergency"?[...support,...weapons]:weapons;
    const item=candidates.find(value=>!surgeBlockReason(value,b));
    if(item)surgeItem(item);
  }
  function surgeBlockReason(item,b) {
    if(b.surgeUsed)return "Surge Override has already been spent this fight.";
    if(isPlayerOffline(item,b))return itemName(item)+" is disrupted and cannot Surge.";
    if(!MODULE_RHYTHM[item.type]&&!['repair','coral_graft'].includes(item.type))return itemName(item)+" is passive and cannot be surged.";
    if(item.type==="echo_spindle"&&!neighbor(item,other=>ITEMS[other.type].weapon))return "Echo Spindle needs an adjacent weapon to surge.";
    if(item.type==="scrambler_parasite"&&b.enemyActed)return "The enemy has already acted this cycle.";
    if(b.playerHp<=3)return "Surge Override needs more than 3 hull.";
    if(item.type==="carrion_engine"&&b.playerHp<=7)return "Carrion Engine needs more hull after the surge cost.";
    if(item.type==="barrier_coil"&&item.scarred&&b.playerHp<=4)return "Scarred Barrier Coil needs more hull after the surge cost.";
    return null;
  }
  function surgeItem(item) {
    const b=state.combat;if(!b||state.mode!=="battle")return;
    const reason=surgeBlockReason(item,b);if(reason){combatLog(reason);return;}
    b.playerHp-=3;b.heat=Math.min(15,b.heat+2);b.surgeUsed=true;b.surgeUid=item.uid;
    const phase=['repair','coral_graft'].includes(item.type)?"post":"pre";
    b.queue.unshift({kind:"item",uid:item.uid,phase,surge:true});b.totalActions++;
    b.itemFlash[item.uid]=.5;actionVisual("player",item.uid,"support");combatLog("SURGE: -3 hull, +2 heat. "+itemName(item)+" queued.");
  }
  function finishBattle(win) {
    if(state.practice){state.mode="rangeReport";state.paused=false;return;}
    const b=state.combat;if(b.finish)return;
    // Resolve the result once; keep the final action on screen before exposing result controls.
    b.finish={win,side:win?"enemy":"player",age:0,duration:1.05};
    b.timer=0;
    if(!win) {state.runHull=0;state.mode="end";state.message="Your frame is down. The pilot escaped.";return;}
    state.runHull=state.combat.playerHp;
    if(state.wave===ROUTES.length-1) {state.mode="end";state.message="Ration Hare is free. The Ark is yours to rebuild.";return;}
    state.scrap+=2;state.reportOpen=false;state.reportPage=0;
    state.rewardRoll=0;state.rewardCopy=false;state.salvagePicked=null;
    state.reward=rollRewards();
    state.mode="reward";
    refreshGuide();
  }
  function salvagePool(role){const gear=[...new Set(currentEnemy().loadout.filter(i=>role===0?ATTACK_MODULES.has(i.type):!ATTACK_MODULES.has(i.type)).map(i=>i.type))];const focus=currentRoute().rewardFocus;return role<2&&gear.length?gear:focus?.items||REWARD_POOLS[role];}
  function rollRewards(){return REWARD_POOLS.map((base,n)=>{const pool=salvagePool(n);const key=`${state.runSeed}:${state.wave}:${state.routeChoice}:${state.frame}:${n}`;const shuffled=[...pool].sort((a,b)=>seedHash(key+":"+a)-seedHash(key+":"+b));return state.reserve?.dueWave===state.wave&&state.reserve.role===n?state.reserve.type:n===0&&state.rewardCopy?(equipped().find(item=>ITEMS[item.type].weapon)?.type||pool[0]):shuffled[state.rewardRoll%shuffled.length];});}
  function toggleWeaponCopy(){if(state.mode!=="reward"||state.salvagePicked||!equipped().some(item=>ITEMS[item.type].weapon)||state.reserve?.dueWave===state.wave&&state.reserve.role===0)return;state.rewardCopy=!state.rewardCopy;state.reward=rollRewards();render();}
  function reserveOffer(type,role){
    if(state.mode!=="reward"||state.salvagePicked||state.scrap<1||state.reserve?.dueWave===state.wave+1||state.wave>=ROUTES.length-2)return;
    state.scrap--;state.reserve={type,role,dueWave:state.wave+1};state.message=`${ITEMS[type].name} held for the next sector's ${REWARD_ROLES[role].toLowerCase()} salvage slot.`;render();
  }
  function refreshSalvage(){
    if(state.mode!=="reward"||state.salvagePicked||state.rerollsLeft<=0||state.scrap<1)return;
    state.scrap--;state.rerollsLeft--;state.rewardRoll++;state.rewardCopy=false;state.reward=rollRewards();render();
  }
  function expandBay(){if(state.mode!=="reward"||state.bayOpen||state.scrap<4)return;state.scrap-=4;state.bayOpen=true;render();}
  function update(ms) {
    if(["prep","select","reward"].includes(state.mode)&&!inspectUid)previewClock+=ms/1000;
    if((state.mode==="battle"||isFinishing()) && state.combat && !state.paused) {
      state.elapsed+=ms;
      const b=state.combat,dt=ms*state.speed/1000; b.timer+=ms*state.speed; for(const key of ["flash","playerFlash","playerRumble","enemyRumble","arenaRumble"])b[key]=Math.max(0,b[key]-dt);
      b.mechClock=(b.mechClock||0)+dt;
      for(const motion of Object.values(b.mechMotion||{}))motion.age+=dt;
      for(const side of ["player","enemy"])b.frameFlash[side]=Math.max(0,b.frameFlash[side]-dt);
      for(const flashes of [b.itemFlash,b.enemyItemFlash])for(const uid of Object.keys(flashes))flashes[uid]=Math.max(0,flashes[uid]-dt);
      for(const fx of b.actionFx)fx.age+=dt;
      b.actionFx=b.actionFx.filter(fx=>fx.age<fx.duration);
      for(const fx of b.impactFx||[])fx.age+=dt;
      b.impactFx=(b.impactFx||[]).filter(fx=>fx.age<fx.duration);
      for(const key of Object.keys(b.moduleRestarts||{}))b.moduleRestarts[key]=Math.max(0,b.moduleRestarts[key]-dt);
      b.ventPulse=Math.max(0,(b.ventPulse||0)-dt);b.pilotSignal=Math.max(0,(b.pilotSignal||0)-dt);
      if(b.signatureFx)b.signatureFx.age+=dt;
      for(const fx of b.linkFx||[])fx.age+=dt;b.linkFx=(b.linkFx||[]).filter(fx=>fx.age<fx.duration);
      if(b.finish){b.finish.age=Math.min(b.finish.duration,b.finish.age+dt);return;}
      while(b.timer>=BEAT_MS && state.mode==="battle") {b.timer-=BEAT_MS;advanceCombatBeat();}
    }
  }
  function round(x,y,w,h,r=12,fill=C.panel,stroke=null,lw=1) {ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fillStyle=fill;ctx.fill();if(stroke){ctx.lineWidth=lw;ctx.strokeStyle=stroke;ctx.stroke();}}
  function line(x1,y1,x2,y2,color=C.edge,width=1){ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();}
  function txt(s,x,y,size=18,color=C.cream,weight=500,align="left",family="Inter, Segoe UI, sans-serif") {ctx.fillStyle=color;ctx.font=`${weight} ${size}px ${family}`;ctx.textAlign=align;ctx.textBaseline="middle";ctx.fillText(String(s),x,y);}
  function wrap(s,x,y,maxWidth,lineHeight=25,size=17,color=C.muted,weight=400) {ctx.font=`${weight} ${size}px Inter, Segoe UI, sans-serif`;let words=s.split(" "), row="", yy=y;for(const word of words){let t=row?row+" "+word:word;if(ctx.measureText(t).width>maxWidth&&row){txt(row,x,yy,size,color,weight);yy+=lineHeight;row=word;}else row=t;}if(row)txt(row,x,yy,size,color,weight);return yy+lineHeight;}
  function imagePilot(id,x,y,w,h) {const im=portraits.get(id);if(im&&im.complete&&im.naturalWidth){const scale=Math.min(w/im.naturalWidth,h/im.naturalHeight),dw=im.naturalWidth*scale,dh=im.naturalHeight*scale;ctx.imageSmoothingEnabled=false;ctx.drawImage(im,x+(w-dw)/2,y+(h-dh)/2,dw,dh);ctx.imageSmoothingEnabled=true;}}
  function imageReady(im) {return im&&im.complete&&im.naturalWidth>0;}
  function imageContain(im,x,y,w,h,flip=false) {if(!imageReady(im))return false;const scale=Math.min(w/im.naturalWidth,h/im.naturalHeight),dw=im.naturalWidth*scale,dh=im.naturalHeight*scale;ctx.save();ctx.imageSmoothingEnabled=false;if(flip){ctx.translate(x+w,0);ctx.scale(-1,1);x=0;}ctx.drawImage(im,x+(w-dw)/2,y+(h-dh)/2,dw,dh);ctx.restore();return true;}
  function itemImage(type,x,y,w,h){const im=itemImages.get(type),crop=ITEM_CROPS[type];if(!imageReady(im)||!crop)return false;const [sx,sy,ex,ey]=crop,sw=ex-sx,sh=ey-sy,scale=Math.min(w/sw,h/sh),dw=sw*scale,dh=sh*scale;ctx.save();ctx.imageSmoothingEnabled=false;ctx.drawImage(im,sx,sy,sw,sh,x+(w-dw)/2,y+(h-dh)/2,dw,dh);ctx.restore();return true;}
  function scarMark(x,y,size){if(!imageReady(harvestScarImage))return;ctx.save();ctx.imageSmoothingEnabled=false;ctx.shadowColor="#f4505d";ctx.shadowBlur=8;ctx.drawImage(harvestScarImage,49,21,1169,1233,x,y,size,size);ctx.restore();}
  function imageCover(im,x,y,w,h) {if(!imageReady(im))return false;const scale=Math.max(w/im.naturalWidth,h/im.naturalHeight),sw=w/scale,sh=h/scale;ctx.save();ctx.imageSmoothingEnabled=false;ctx.drawImage(im,(im.naturalWidth-sw)/2,(im.naturalHeight-sh)/2,sw,sh,x,y,w,h);ctx.restore();return true;}
  function imageFrame(frame,x,y,w,h,flip=false) {if(!imageContain(frameImages.get(frame.id),x,y,w,h,flip))frameArt(frame,x+w/2,y+h/2,Math.min(w/180,h/180));}
  function drawCrewedFrame(frame,pilotId,x,y,w,h,flip=false,paint=ctx) {
    const ctx=paint;
    const art=frameImages.get(frame.id),pilot=portraits.get(pilotId),bay=COCKPITS[frame.family],face=PILOT_FACE_CROPS[pilotId];
    if(!imageReady(art)||!imageReady(pilot)){imageFrame(frame,x,y,w,h,flip);return;}
    const scale=Math.min(w/art.naturalWidth,h/art.naturalHeight),dw=art.naturalWidth*scale,dh=art.naturalHeight*scale;
    ctx.save();ctx.imageSmoothingEnabled=false;
    if(flip){ctx.translate(x+w,0);ctx.scale(-1,1);x=0;}
    const ox=x+(w-dw)/2,oy=y+(h-dh)/2,bx=ox+bay.x*dw,by=oy+bay.y*dh,bw=bay.w*dw,bh=bay.h*dh;
    ctx.save();ctx.beginPath();ctx.ellipse(bx+bw/2,by+bh/2,bw*.52,bh*.53,0,0,Math.PI*2);ctx.clip();
    ctx.fillStyle="#07151c";ctx.fillRect(bx-2,by-2,bw+4,bh+4);
    ctx.drawImage(pilot,face.x*pilot.naturalWidth,face.y*pilot.naturalHeight,face.w*pilot.naturalWidth,face.h*pilot.naturalHeight,bx-2,by-2,bw+4,bh+7);
    ctx.restore();ctx.drawImage(art,ox,oy,dw,dh);ctx.restore();
  }
  function drawPilotFace(id,x,y,w,h,paint=ctx){
    const ctx=paint;
    const pilot=portraits.get(id),face=PILOT_FACE_CROPS[id];if(!imageReady(pilot)||!face)return;
    ctx.save();ctx.beginPath();ctx.roundRect(x,y,w,h,8);ctx.clip();ctx.fillStyle="#0b1b22";ctx.fillRect(x,y,w,h);
    ctx.imageSmoothingEnabled=false;ctx.drawImage(pilot,face.x*pilot.naturalWidth,face.y*pilot.naturalHeight,face.w*pilot.naturalWidth,face.h*pilot.naturalHeight,x,y,w,h);ctx.restore();
  }
  function drawBossCrewedFrame(pilotId,x,y,w,h,paint=ctx){
    const ctx=paint;
    if(!bossCutout.width){imageContain(bossImage,x,y,w,h);return;}
    const scale=Math.min(w/bossCutout.width,h/bossCutout.height),dw=bossCutout.width*scale,dh=bossCutout.height*scale,ox=x+(w-dw)/2,oy=y+(h-dh)/2;
    const bx=ox+dw*.443,by=oy+dh*.37,bw=dw*.114,bh=dh*.17;
    drawPilotFace(pilotId,bx,by,bw,bh,ctx);
    ctx.save();ctx.imageSmoothingEnabled=false;ctx.drawImage(bossCutout,ox,oy,dw,dh);ctx.restore();
    ctx.beginPath();ctx.ellipse(bx+bw/2,by+bh/2,bw*.52,bh*.55,0,0,Math.PI*2);ctx.lineWidth=2.5;ctx.strokeStyle="#ff887e";ctx.stroke();
  }
  function rumbleOffset(seconds,phase=0){if(state.settings.reducedMotion)return {x:0,y:0};const force=Math.pow(Math.min(1,seconds/.32),2),time=state.combat?.mechClock||0;return {x:Math.sin(time*38+phase)*1.6*force,y:Math.cos(time*31+phase)*.8*force};}
  function triggerMech(side,kind,strength=1,delay=0){
    const b=state.combat;if(!b)return;b.mechMotion??={};
    const previous=b.mechMotion[side];
    if(!delay&&["brace","vent","service"].includes(kind)&&previous?.age>=0&&previous.age<.08&&!["brace","vent","service"].includes(previous.kind))return;
    b.mechMotion[side]={kind,age:-delay,strength};
  }
  function mechPose(side,family,frameId=null,authoredIdle=false){
    const b=state.combat,m=side?b?.mechMotion?.[side]:null,time=side?(b?.mechClock||0):previewClock;
    const id=frameId||(side==="enemy"?(b?.enemy?.frame||"boss"):FRAMES[state.frame].id),profile=MECH_PROFILES[id]||MECH_PROFILES.boss;
    if(b?.finish?.side===side&&b.finish.age>=.20){
      const settle=Math.min(1,(b.finish.age-.20)/.55),ease=1-Math.pow(1-settle,3),still=state.settings.reducedMotion;
      return {kind:"disabled",stage:"shutdown",bodyX:still?0:-3*ease,bodyY:still?0:9*ease,tilt:still?0:.055*ease,limb:still?0:.09*ease,recoil:0,kick:0,vent:still?0:1-settle,light:.55*(1-ease),windup:0,glow:profile.glow};
    }
    const active=m&&m.age>=0&&m.age<.46,age=Math.max(0,m?.age||0),strength=m?.strength||0;
    const next=b?.queue?.[0],item=next?.uid&&state.items.find(i=>i.uid===next.uid);
    const nextAttacks=side==="player"?(next?.kind==="frame"||(next?.kind==="item"&&next.phase!=="post"&&(ATTACK_MODULES.has(item?.type)||item?.type==="echo_spindle"))):side==="enemy"&&next?.kind==="enemy"&&b?.intent?.hits?.length>0;
    const windup=nextAttacks&&!active&&!b?.finish?Math.max(0,Math.min(1,((b?.timer||0)-(BEAT_MS-120))/120)):0,kind=windup?"windup":active?m.kind:"idle";
    if(state.settings.reducedMotion)return {kind,stage:kind,bodyX:0,bodyY:0,tilt:0,limb:0,recoil:0,kick:0,vent:0,light:.55,windup:0,glow:profile.glow};
    const agile=family==="wing",heavy=family==="bulwark",phase=time*(heavy?1.8:agile?3.6:2.6)*profile.rate+(side==="enemy"?1.7:0);
    const trim=authoredIdle?0:Math.sin(phase*.65),idle=authoredIdle?0:Math.sin(phase);
    // Pressure builds quickly, then releases through a damped return: no full-force first frame or reverse bounce.
    const rise=Math.min(1,age/.045),release=Math.min(1,Math.max(0,(age-.045)/.415));
    const envelope=active?(1-release)*(1-release)*(1+2*release):0;
    const drive=active?rise*rise*(3-2*rise)*envelope*strength:0,kick=drive*.65;
    const forward=["slash","strike","drill","saw","ambush","siphon"].includes(kind),hit=kind==="hit",firing=["fire","reactor"].includes(kind),travel=profile.travel;
    const low=(b?.contacts?.[side]||.45)>.58,hot=side==="player"&&(b?.heat||0)>=7;
    const pose={kind,stage:windup?"windup":active?(age<.1?"release":age<.23?"follow-through":"recovery"):"idle",bodyX:trim*(agile?.9:.4)-windup*2*travel+(forward?drive*(agile?8:5)*travel:hit?-kick*6:firing?-kick*3*profile.recoil:kind==="brace"?-drive*2:0),bodyY:idle*(heavy?.45:agile?.8:.7)+windup*(heavy?1.5:.6)+(hit?Math.abs(kick)*(low?4:1.5):forward?drive*1.4:kind==="service"?drive*2.5:0),tilt:trim*(agile?.008:.003)+windup*.013+(forward?-drive*.035*travel:hit?kick*(low?.012:.045):firing?kick*.012:0),limb:trim*(agile?.018:.006)-windup*.035+(forward?drive*.10*travel:firing?-kick*.04:0),recoil:firing?Math.max(0,kick)*6*profile.recoil:0,kick:active?Math.abs(kick):0,vent:active&&["fire","strike","slash","vent","reactor","bio"].includes(kind)?Math.max(0,1-age/.46):0,light:.45+.15*(idle+1)/2+windup*.35,windup,glow:hot?"#ff9456":profile.glow};
    if(kind==="drill"){pose.bodyX+=drive*3;pose.limb+=Math.sin(age*60)*envelope*.045;}
    if(kind==="saw"){pose.bodyX+=Math.sin(age*85)*envelope*.7;pose.limb+=Math.sin(age*55)*envelope*.035;}
    if(["bio","pump","siphon"].includes(kind)){pose.bodyY+=drive*3;pose.limb-=drive*.06;}
    if(["lockdown","cryo"].includes(kind)){pose.bodyY+=drive*3;pose.limb-=drive*.07;}
    if(kind==="signal")pose.limb+=drive*.13;
    if(kind==="ambush")pose.bodyX+=drive*3;
    if(hot)pose.bodyX+=Math.sin(time*44)*.32;
    return pose;
  }
  function mechSprite(frame,pilot,boss){
    const art=boss?bossCutout:frameImages.get(frame.id);if(!art?.width||!imageReady(portraits.get(pilot))||(!boss&&!imageReady(art)))return null;
    const key=`${boss?"boss":frame.id}:${pilot}`;if(mechSprites.has(key))return mechSprites.get(key);
    const nw=art.naturalWidth||art.width,nh=art.naturalHeight||art.height,s=Math.min(1,640/Math.max(nw,nh)),sprite=document.createElement("canvas");sprite.width=Math.round(nw*s);sprite.height=Math.round(nh*s);
    const paint=sprite.getContext("2d");paint.drawImage(art,0,0,sprite.width,sprite.height);
    if(mechSprites.size>=24)mechSprites.delete(mechSprites.keys().next().value);mechSprites.set(key,sprite);return sprite;
  }
  function frameOrientation(frame,side,boss=false){
    const art=FRAME_ORIENTATION[boss?"boss":frame.id]||{facing:1,muzzle:[.9,.5]},facing=side==="enemy"?-1:1;
    return {...art,sourceFacing:art.facing,facing,flip:art.facing!==facing};
  }
  function mechRig(frame,boss=false){
    const family=boss?"bulwark":frame.family;
    return {hip:family==="wing"?.68:family==="tide"?.66:.64,limbs:boss?[]:family==="bulwark"?[[.69,.23,1,.60,.70,.39]]:family==="wing"?[[0,0,.35,.56,.33,.36],[.74,.31,1,.68,.75,.46]]:[[.10,.02,.35,.29,.34,.22],[.79,.08,1,.55,.80,.35]]};
  }
  function orientMechPose(pose,orientation){
    return {...pose,bodyX:pose.bodyX*orientation.sourceFacing,tilt:pose.tilt*orientation.sourceFacing,limb:pose.limb*orientation.sourceFacing,recoil:pose.recoil*orientation.sourceFacing};
  }
  function animatedPoseIndex(frame,side){
    // Keep armor, aperture and scale identical. Continuous joints supply motion instead of swapping drawings.
    return 0;
  }
  function animatedGeometry(frame,side,x,y,w,h){
    const meta=animatedFrames.get(frame.id),index=animatedPoseIndex(frame,side),orientation=frameOrientation(frame,side),pose=orientMechPose(mechPose(side,frame.family,frame.id,true),orientation),scale=Math.min(w/meta.width,h/meta.height),dw=meta.width*scale,dh=meta.height*scale;
    const time=side?(state.combat?.mechClock||0):previewClock,phase=time*(frame.family==="bulwark"?1.6:frame.family==="wing"?2.1:1.8)*(MECH_PROFILES[frame.id]?.rate||1)+(side==="enemy"?1.7:0);
    const servo=state.settings.reducedMotion||pose.kind==="disabled"?0:Math.sin(phase);
    pose.bodyX*=.55;pose.bodyY*=.5;pose.tilt*=.5;pose.limb*=.35;pose.recoil*=.65;
    pose.bodyY+=servo*(frame.family==="wing"?.45:frame.family==="bulwark"?1.2:.8);
    return {meta,index,clip:meta.frames[index],orientation,pose,servo,family:frame.family,dw,dh,x:x+(w-dw)/2,y:y+(h-dh)/2};
  }
  function servoWeight(value){const t=Math.max(0,Math.min(1,value));return t*t*(3-2*t);}
  function animatedLocalPoint(g,px,py){
    const u=px/g.dw,v=py/g.dh;let x=px,y=py;
    if(g.family==="wing"){
      const left=servoWeight((.43-u)/.20),right=servoWeight((u-.69)/.20),weight=(left+right)*servoWeight((.76-v)/.22);
      const hingeX=g.dw*(left>.0?.39:.72),hingeY=g.dh*.43,angle=(g.servo*.022+g.pose.limb*.45)*(left>0?-1:1)*weight;
      x=hingeX+(px-hingeX)*Math.cos(angle)-(py-hingeY)*Math.sin(angle);y=hingeY+(px-hingeX)*Math.sin(angle)+(py-hingeY)*Math.cos(angle);
    }else if(g.family==="bulwark"){
      // Visible carriage travel and counter-moving shield pistons, with the cockpit outside both weights.
      x-=(g.pose.recoil+g.servo*4.2)*servoWeight((u-.68)/.18)*servoWeight((.69-v)/.15);
      y-=g.servo*2.4*servoWeight((.46-u)/.16)*servoWeight((.77-v)/.18);
    }else{
      y+=g.servo*5.2*Math.max(servoWeight((.30-u)/.12),servoWeight((u-.73)/.12))*servoWeight((.48-v)/.20);
    }
    const dx=x-g.dw*.5,dy=y-g.dh*.70,angle=g.pose.tilt;
    const rx=g.dw*.5+g.pose.bodyX+dx*Math.cos(angle)-dy*Math.sin(angle),ry=g.dh*.70+g.pose.bodyY+dx*Math.sin(angle)+dy*Math.cos(angle);
    const suspension=g.family==="wing"?1:servoWeight((1-v)/.30);
    return {x:x+(rx-x)*suspension,y:y+(ry-y)*suspension};
  }
  function animatedWorldPoint(g,px,py){
    const p=animatedLocalPoint(g,px,py);return {x:g.x+(g.orientation.flip?g.dw-p.x:p.x),y:g.y+p.y};
  }
  function drawMechSkin(g){
    const {meta,dw,dh}=g;
    if(!meta.skin){meta.skin=document.createElement("canvas");meta.skin.width=meta.width;meta.skin.height=meta.height;meta.skin.getContext("2d").drawImage(meta.art,0,0,meta.width,meta.height,0,0,meta.width,meta.height);}
    // Shared mesh vertices keep the armor connected while the feet, cockpit and hinge roots remain anchored.
    const cols=8,rows=6,points=[];
    for(let y=0;y<=rows;y++)for(let x=0;x<=cols;x++)points.push(animatedLocalPoint(g,x/cols*dw,y/rows*dh));
    const triangle=(a,b,c,sa,sb,sc)=>{
      const d=(sb[0]-sa[0])*(sc[1]-sa[1])-(sc[0]-sa[0])*(sb[1]-sa[1]);
      const ax=((b.x-a.x)*(sc[1]-sa[1])-(c.x-a.x)*(sb[1]-sa[1]))/d,ay=((b.y-a.y)*(sc[1]-sa[1])-(c.y-a.y)*(sb[1]-sa[1]))/d;
      const bx=((c.x-a.x)*(sb[0]-sa[0])-(b.x-a.x)*(sc[0]-sa[0]))/d,by=((c.y-a.y)*(sb[0]-sa[0])-(b.y-a.y)*(sc[0]-sa[0]))/d;
      ctx.save();ctx.beginPath();const cx=(a.x+b.x+c.x)/3,cy=(a.y+b.y+c.y)/3;
      for(const [i,p] of [a,b,c].entries()){const len=Math.hypot(p.x-cx,p.y-cy)||1,xx=p.x+(p.x-cx)/len*.22,yy=p.y+(p.y-cy)/len*.22;if(i===0)ctx.moveTo(xx,yy);else ctx.lineTo(xx,yy);}ctx.closePath();ctx.clip();
      ctx.transform(ax,ay,bx,by,a.x-ax*sa[0]-bx*sa[1],a.y-ay*sa[0]-by*sa[1]);ctx.drawImage(meta.skin,0,0);ctx.restore();
    };
    for(let y=0;y<rows;y++)for(let x=0;x<cols;x++){const a=points[y*(cols+1)+x],b=points[y*(cols+1)+x+1],c=points[(y+1)*(cols+1)+x],d=points[(y+1)*(cols+1)+x+1],x0=x/cols*meta.width,x1=(x+1)/cols*meta.width,y0=y/rows*meta.height,y1=(y+1)/rows*meta.height;triangle(a,b,c,[x0,y0],[x1,y0],[x0,y1]);triangle(b,d,c,[x1,y0],[x1,y1],[x0,y1]);}
  }
  function drawAnimatedMech(frame,pilot,x,y,w,h,side){
    const g=animatedGeometry(frame,side,x,y,w,h),{meta,index,clip,orientation,pose,dw,dh}=g;
    ctx.save();ctx.fillStyle="#020d12a0";ctx.beginPath();ctx.ellipse(x+w/2,y+h-3,dw*.40,7,0,0,Math.PI*2);ctx.fill();ctx.restore();
    ctx.save();ctx.translate(g.x,g.y);if(orientation.flip){ctx.translate(dw,0);ctx.scale(-1,1);}
    ctx.save();
    ctx.translate(dw*.5+pose.bodyX,dh*.70+pose.bodyY);ctx.rotate(pose.tilt);ctx.translate(-dw*.5,-dh*.70);
    const [cx,cy,cw,ch]=clip.cockpit,bx=cx*dw,by=cy*dh,bw=cw*dw,bh=ch*dh;
    const m=state.combat?.mechMotion?.[side],age=(m?.age||0)-.04,lag=!state.settings.reducedMotion&&age>0&&age<.42?Math.sin(age/.42*Math.PI)*Math.pow(1-age/.42,2)*(m?.strength||0)*.45:0;
    ctx.save();ctx.beginPath();ctx.rect(bx-1,by-1,bw+2,bh+2);ctx.clip();ctx.fillStyle="#07151c";ctx.fillRect(bx-1,by-1,bw+2,bh+2);drawPilotFace(pilot,bx-2+lag*1.5*orientation.sourceFacing,by-2+Math.abs(lag),bw+4,bh+4);ctx.restore();
    ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality="high";
    ctx.restore();drawMechSkin(g);ctx.save();ctx.translate(dw*.5+pose.bodyX,dh*.70+pose.bodyY);ctx.rotate(pose.tilt);ctx.translate(-dw*.5,-dh*.70);
    if(side==="player"&&state.combat?.pilotSignal>0){ctx.strokeStyle=frame.color;ctx.lineWidth=1.5;ctx.globalAlpha=Math.min(1,state.combat.pilotSignal*2);ctx.beginPath();ctx.ellipse(bx+bw/2,by+bh/2,bw*.52,bh*.53,0,0,Math.PI*2);ctx.stroke();ctx.globalAlpha=1;}
    const heat=side==="player"&&pose.kind!=="disabled"?(state.combat?.heat||0):0,venting=side==="player"&&pose.kind!=="disabled"?(state.combat?.ventPulse||0)/.45:0,steam=Math.max(pose.vent,heat>=7?Math.min(1,heat/12):0,venting);
    if(!state.settings.reducedMotion&&steam>.05){const time=side?(state.combat?.mechClock||0):previewClock;ctx.fillStyle=venting?C.blue:pose.glow;for(let n=0;n<4;n++){const t=(time*1.5+n*.23)%1;ctx.globalAlpha=(1-t)*steam*.22;ctx.beginPath();ctx.ellipse(dw*.3-orientation.sourceFacing*t*12,dh*.16-t*24,2+t*5,2+t*3,0,0,Math.PI*2);ctx.fill();}}
    ctx.restore();ctx.restore();
  }
  function drawMechanicalFrame(frame,pilot,x,y,w,h,side=null,boss=false){
    if(!boss&&animatedFramesEnabled&&animatedFrames.has(frame.id)){drawAnimatedMech(frame,pilot,x,y,w,h,side);return;}
    const orientation=frameOrientation(frame,side,boss),sprite=mechSprite(frame,pilot,boss);if(!sprite){if(boss)drawBossCrewedFrame(pilot,x,y,w,h);else drawCrewedFrame(frame,pilot,x,y,w,h,orientation.flip);return;}
    const family=boss?"bulwark":frame.family,pose=orientMechPose(mechPose(side,family,boss?"boss":frame.id),orientation),scale=Math.min(w/sprite.width,h/sprite.height),dw=sprite.width*scale,dh=sprite.height*scale;
    const {hip,limbs}=mechRig(frame,boss);
    ctx.save();ctx.translate(x+w/2,y+h-3);ctx.fillStyle="#020d12a0";ctx.beginPath();ctx.ellipse(0,0,dw*.40,7,0,0,Math.PI*2);ctx.fill();ctx.restore();
    ctx.save();ctx.translate(x+(w-dw)/2,y+(h-dh)/2);if(orientation.flip){ctx.translate(dw,0);ctx.scale(-1,1);}
    ctx.imageSmoothingEnabled=false;
    const pivot={x:dw*.50,y:dh*hip};
    const upper=(px,py)=>{const dx=px-pivot.x,dy=py-pivot.y;return [pivot.x+pose.bodyX+dx*Math.cos(pose.tilt)-dy*Math.sin(pose.tilt),pivot.y+pose.bodyY+dx*Math.sin(pose.tilt)+dy*Math.cos(pose.tilt)];};
    const transform=()=>{ctx.translate(pivot.x+pose.bodyX,pivot.y+pose.bodyY);ctx.rotate(pose.tilt);ctx.translate(-pivot.x,-pivot.y);};
    // Pilot inertia is confined to the cockpit and follows the chassis transform.
    const bay=boss?{x:.443,y:.37,w:.114,h:.17}:COCKPITS[family],bx=dw*bay.x,by=dh*bay.y,bw=dw*bay.w,bh=dh*bay.h;
    const motion=state.combat?.mechMotion?.[side],lagAge=(motion?.age||0)-.04;
    const lag=!state.settings.reducedMotion&&lagAge>0&&lagAge<.42?Math.sin(lagAge*24)*Math.pow(1-lagAge/.42,2)*(motion?.strength||0):0;
    ctx.save();transform();ctx.beginPath();ctx.ellipse(bx+bw/2,by+bh/2,bw*.52,bh*.53,0,0,Math.PI*2);ctx.clip();ctx.fillStyle="#07151c";ctx.fillRect(bx-3,by-3,bw+6,bh+8);
    drawPilotFace(pilot,bx-2+lag*1.7*orientation.sourceFacing,by-2+Math.abs(lag),bw+4,bh+7);ctx.restore();
    const holes=()=>{ctx.beginPath();ctx.rect(-20,-20,dw+40,dh+40);for(const [a,b,c,d] of limbs)ctx.roundRect(a*dw,b*dh,(c-a)*dw,(d-b)*dh,Math.min((c-a)*dw,(d-b)*dh)*.12);ctx.clip("evenodd");};
    // Lower supports stay planted. Small overlap conceals the hip seam beneath armor.
    ctx.save();if(family==="wing")ctx.translate(pose.bodyX*.55,pose.bodyY*.55);ctx.beginPath();ctx.rect(0,hip*dh,dw,dh*(1-hip));ctx.clip();holes();ctx.drawImage(sprite,0,0,dw,dh);ctx.restore();
    // Telescoping rods bridge the fixed supports and moving chassis.
    for(const anchor of (family==="wing"?[]:[[.31,.79,.38,.59],[.72,.80,.65,.60]])){
      const [ax,ay,bx,by]=anchor,[tx,ty]=upper(bx*dw,by*dh),sx=ax*dw,sy=ay*dh,mx=sx+(tx-sx)*.56,my=sy+(ty-sy)*.56;
      line(sx,sy,tx,ty,"#0b151b",6);line(sx,sy,tx,ty,"#8d9996",2.5);line(sx,sy,mx,my,"#34494e",5);line(sx-1,sy,mx-1,my,"#b8bdb0",1);
    }
    ctx.save();transform();ctx.beginPath();ctx.rect(0,0,dw,hip*dh+2);ctx.clip();holes();ctx.drawImage(sprite,0,0,dw,dh);ctx.restore();
    if(boss||(side==="player"&&state.combat?.pilotSignal>0)){ctx.save();transform();ctx.globalAlpha=boss?.7:Math.min(1,state.combat.pilotSignal*2);ctx.beginPath();ctx.ellipse(bx+bw/2,by+bh/2,bw*.52,bh*.55,0,0,Math.PI*2);ctx.strokeStyle=boss?"#ff887e":PILOTS[state.pilot].color;ctx.lineWidth=2;ctx.stroke();ctx.restore();}
    for(const [a,b,c,d,px,py] of limbs){
      ctx.save();transform();ctx.translate(px*dw-pose.recoil,py*dh);ctx.rotate(pose.limb*(a<.4?-1:1));ctx.translate(-px*dw,-py*dh);ctx.beginPath();ctx.roundRect(a*dw,b*dh,(c-a)*dw,(d-b)*dh,Math.min((c-a)*dw,(d-b)*dh)*.12);ctx.clip();ctx.drawImage(sprite,0,0,dw,dh);ctx.restore();
      ctx.save();transform();const sw=sprite.width*.08,sh=sprite.height*.09;ctx.drawImage(sprite,px*sprite.width-sw/2,py*sprite.height-sh/2,sw,sh,(px-.04)*dw,(py-.045)*dh,dw*.08,dh*.09);ctx.restore();
    }
    // Pressure lights and exhaust are attached to the chassis, not screen space.
    ctx.save();transform();const ventX=dw*(family==="wing"?.40:.25),ventY=dh*.18;
    const heat=side==="player"&&pose.kind!=="disabled"?(state.combat?.heat||0):0,venting=side==="player"&&pose.kind!=="disabled"?(state.combat?.ventPulse||0)/.45:0;
    ctx.globalAlpha=Math.min(1,pose.light+(heat>=7?.25:0));for(let n=0;n<3;n++)round(ventX+n*4,ventY,2,5,1,venting?C.blue:pose.glow);
    if(!state.settings.reducedMotion){
      const steam=Math.max(pose.vent,heat>=7?Math.min(1,heat/12):0,venting);
      for(let n=0;n<4&&steam>0;n++){const t=((side?state.combat?.mechClock||0:previewClock)*1.5+n*.23)%1;ctx.globalAlpha=(1-t)*steam*.26;ctx.fillStyle="#b6dbd4";ctx.beginPath();ctx.ellipse(ventX-orientation.sourceFacing*(4+t*12),ventY-4-t*26,2+t*7,2+t*4,-.6*orientation.sourceFacing,0,Math.PI*2);ctx.fill();}
    }
    ctx.restore();
    if(!state.settings.reducedMotion&&pose.kick>.05&&family!=="wing"){
      ctx.save();ctx.globalAlpha=pose.kick*.3;for(let n=0;n<6;n++){const foot=n<3?.28:.73;ctx.fillStyle="#b7ab86";ctx.beginPath();ctx.ellipse(dw*foot+(n%3-1)*(8+18*(1-pose.kick)),dh-2-(n%2)*3,3+4*(1-pose.kick),2,0,0,Math.PI*2);ctx.fill();}ctx.restore();
    }
    ctx.restore();
  }
  function button(label,x,y,w,h,fn,accent=false,disabled=false) {round(x,y,w,h,10,disabled?"#334248":accent?C.gold:"#2d4b50",accent?"#ffd39a":C.edge,1.5);txt(label,x+w/2,y+h/2,17,disabled?"#84969a":accent?"#182a2b":C.cream,750,"center");if(!disabled)buttons.push({x,y,w,h,fn});}
  function smallButton(label,x,y,w,h,fn,disabled=false){round(x,y,w,h,6,disabled?"#334248":"#345756",disabled?C.edge:C.gold,1.5);txt(label,x+w/2,y+h/2,12,disabled?C.muted:C.cream,800,"center");if(!disabled)buttons.push({x,y,w,h,fn});}
  function splash() {
    ctx.fillStyle="#101b1d";ctx.fillRect(0,0,W,H);imageCover(splashImage,0,0,W,H);
    const shade=ctx.createLinearGradient(0,0,920,0);shade.addColorStop(0,"#081516f2");shade.addColorStop(.55,"#0815169c");shade.addColorStop(1,"#08151600");ctx.fillStyle=shade;ctx.fillRect(0,0,W,H);
    round(60,65,41,41,7,C.gold);txt("A",80.5,85.5,25,"#192b2c",850,"center");txt("ARK PILOTS",119,86,21,C.cream,850);txt("BACKPACK WARS",61,208,21,C.mint,800);
    txt("THE LAST",56,306,76,C.cream,900);txt("LIVING",56,386,76,C.cream,900);txt("WAR MACHINES",56,466,64,C.gold,900);
    wrap("Bind a food animal to a war frame. Pack the gear. Survive the Ark.",61,533,610,34,23,C.cream,550);
    button("ENTER THE HANGAR  →",60,677,362,70,()=>{state.mode="select";render();},true);
    const saved=readSavedRun();if(saved){button(`RESUME · SECTOR ${saved.state.wave+1}`,445,677,360,70,resumeRun,true);txt(saved.state.mode==="battle"?"Combat saved · resumes paused":"Inventory and salvage choices saved",451,766,14,C.mint,700);}
    txt("ONE PILOT  /  ONE FRAME  /  EIGHT SECTORS",61,787,15,C.muted,800);
    txt("A BACKPACK AUTO BATTLER",61,821,14,C.muted,600);
  }
  function base() {
    ctx.fillStyle=C.bg;ctx.fillRect(0,0,W,H);
    ctx.fillStyle="#12262b";for(let y=0;y<H;y+=40)for(let x=0;x<W;x+=40){ctx.fillRect(x,y,1,1);}
    const glow=ctx.createRadialGradient(700,25,20,700,25,760);glow.addColorStop(0,"#29545a88");glow.addColorStop(1,"#101d2200");ctx.fillStyle=glow;ctx.fillRect(0,0,W,H);
    round(18,17,1364,62,12,"#172a2f","#3e5d62");
    round(35,31,35,35,7,C.gold);txt("A",52.5,48.5,21,"#1c2d30",850,"center");
    txt("ARK PILOTS",83,48,23,C.cream,850);txt("// BACKPACK WARS",250,49,15,C.mint,700);
    if(state.runSeed)txt(`RUN ${runCode()}`,466,49,11,C.muted,700);
    smallButton(state.settings.sound?"SOUND ON":"SOUND OFF",650,33,124,30,()=>{state.settings.sound=!state.settings.sound;saveSettings();unlockSound();playSound("place");render();});
    smallButton(`VOL ${Math.round(state.settings.volume*100)}%`,784,33,96,30,()=>{const levels=[.15,.3,.5];state.settings.volume=levels[(levels.indexOf(state.settings.volume)+1)%levels.length];saveSettings();playSound("place");render();});
    smallButton(state.settings.reducedMotion?"MOTION REDUCED":"MOTION FULL",890,33,153,30,()=>{state.settings.reducedMotion=!state.settings.reducedMotion;saveSettings();render();});
    smallButton(state.guide?.enabled||state.mode==="select"&&state.guideEnabled?"GUIDE ON":"GUIDE",1053,33,80,30,toggleGuide);
    const label=state.practice?"TEST RANGE / "+(state.mode==="rangeReport"?"REPORT":"COMBAT"):isFinishing()?`SECTOR ${state.wave+1} / FINAL HIT`:state.mode==="select"?"HANGAR / SELECT":state.mode==="prep"?`SECTOR ${state.wave+1} / LOADOUT`:state.mode==="battle"?`SECTOR ${state.wave+1} / COMBAT`:state.mode==="reward"?`SECTOR ${state.wave+1} / SALVAGE`:"RUN COMPLETE";
    txt(label,1347,49,15,C.muted,700,"right");
  }
  function frameArt(frame,x,y,scale=1) {
    ctx.save();ctx.translate(x,y);ctx.scale(scale,scale);ctx.shadowColor=frame.color;ctx.shadowBlur=25;
    round(-52,-33,104,80,18,"#31464a",frame.color,4);round(-34,-50,68,70,12,frame.color,"#e7e0c6",2);round(-24,-32,48,32,7,"#192b32");
    ctx.shadowBlur=0;txt(frame.symbol,0,-15,28,frame.color,800,"center");
    round(-71,2,21,64,8,frame.color);round(50,2,21,64,8,frame.color);round(-36,44,25,42,5,"#546a68");round(11,44,25,42,5,"#546a68");
    line(-61,12,-80,-15,frame.color,7);line(61,12,80,-15,frame.color,7);ctx.restore();
  }
  function selection() {
    txt("Choose your pilot",70,129,31,C.cream,800);txt("The pilot brings a signature combat rhythm. The frame determines the shell around it.",71,162,17,C.muted);
    PILOTS.forEach((p,i)=>{const x=70+i*430,y=195,selected=i===state.pilot;round(x,y,400,235,16,selected?"#284349":C.panel,selected?p.color:C.edge,selected?3:1);round(x+14,y+16,146,132,12,"#102329");imagePilot(p.id,x+14,y+16,146,132);txt(p.call,x+175,y+38,13,p.color,800);txt(p.name,x+175,y+70,23,C.cream,800);txt(p.skill,x+175,y+102,16,C.mint,700);wrap(p.desc,x+21,y+171,360,23,16,C.muted);buttons.push({x,y,w:400,h:235,fn:()=>{state.pilot=i;render();}});});
    txt("Choose a frame family and specialization",70,474,29,C.cream,800);
    const family=FRAMES[state.frame].family;
    FAMILIES.forEach((group,i)=>{const x=70+i*430,y=504,chosen=group.id===family;round(x,y,400,42,9,chosen?"#426168":C.panel,chosen?C.gold:C.edge,chosen?2:1);txt(`${group.name}   /   ${group.desc}`,x+200,y+21,15,chosen?C.cream:C.muted,800,"center");buttons.push({x,y,w:400,h:42,fn:()=>{state.frame=FRAMES.findIndex(f=>f.family===group.id);render();}});});
    FRAMES.forEach((f,i)=>{if(f.family!==family)return;const n=FRAMES.filter(v=>v.family===family).indexOf(f),x=70+n*430,y=556,selected=i===state.frame;round(x,y,400,206,16,selected?"#284349":C.panel,selected?f.color:C.edge,selected?3:1);round(x+12,y+13,145,179,10,"#102329");drawMechanicalFrame(f,PILOTS[state.pilot].id,x+15,y+23,140,160);txt(f.call,x+168,y+27,12,f.color,800);txt(f.name,x+168,y+57,25,C.cream,800);txt(`${f.hp} HULL  ·  ${f.armor} ARMOR  ·  ${f.power} POWER`,x+168,y+84,12,C.mint,700);txt(f.ability,x+168,y+113,17,f.color,800);wrap(f.desc,x+168,y+143,210,20,14,C.muted);buttons.push({x,y,w:400,h:206,fn:()=>{state.frame=i;render();}});});
    txt(`STARTER GEAR: ${FRAMES[state.frame].starter.map(([type])=>ITEMS[type].name).join("  ·  ")}`,71,805,14,C.muted,700);
    button("LAUNCH RUN  →",1082,787,246,59,()=>{resetRun();render();},true);
  }
  function itemDraw(item,x,y,cell=72,selected=false,showLabel=true) {const def=ITEMS[item.type], [w,h]=shape(item), pad=5;round(x+pad,y+pad,w*cell-pad*2,h*cell-pad*2,9,"#263b3f",selected?C.cream:item.scarred?C.red:def.color,selected?3:2);round(x+pad+5,y+pad+5,w*cell-pad*2-10,h*cell-pad*2-10,6,def.color+"33");
    if(!itemImage(item.type,x+pad+5,y+pad+2,w*cell-pad*2-10,h*cell-pad*2-(showLabel?8:6))) txt("◆",x+w*cell/2,y+h*cell/2-9,Math.min(30,cell*.42),def.color,800,"center");
    if(item.scarred)scarMark(x+w*cell-Math.min(32,cell*.44)-5,y+4,Math.min(32,cell*.44));
      if(item.edition||item.operatingMode&&item.operatingMode!=="standard"){const badge=item.edition?(EDITIONS[item.edition].rare?"RARE":"KIT"):item.operatingMode==="economy"?"ECO":item.operatingMode==="barrage"?"BURST":"SOS";round(x+8,y+8,39,17,3,"#543f29",C.gold);txt(badge,x+27,y+17,9,C.cream,850,"center");}
    if(item.mod){round(x+pad+3,y+pad+3,30,16,3,item.mod==="septic"?"#566d34":"#295f72",C.cream,1);txt(item.mod==="septic"?"BIO":"ICE",x+pad+18,y+pad+11,9,C.cream,850,"center");}
    if(item.evolution){round(x+pad+3,y+pad+21,31,16,3,"#6f4d35",C.gold,1);txt(item.evolution==="rapid"?"OC":item.evolution==="siege"?"SG":"BR",x+pad+18,y+pad+29,9,C.cream,850,"center");}
    if(item.type==="battery"){round(x+w*cell-26,y+pad+3,20,18,4,"#503f27",C.gold,1);txt(PORT_GLYPHS[item.port||"auto"],x+w*cell-16,y+pad+12,14,C.cream,850,"center");}
    if(["targeting","coolant"].includes(item.type)){round(x+w*cell-26,y+pad+3,20,18,4,"#244b5b",C.blue,1);txt(FEED_GLYPHS[item.feedMode||"local"],x+w*cell-16,y+pad+12,12,C.cream,850,"center");}
    if(showLabel){round(x+pad+2,y+h*cell-27,w*cell-pad*2-4,19,3,"#16282dcc");txt(def.short,x+w*cell/2,y+h*cell-17,Math.min(12,cell*.17),C.cream,800,"center");}}
  function storageItemDraw(item,x,y,selected=false){const def=ITEMS[item.type];round(x,y,58,56,8,"#263b3f",selected?C.cream:item.scarred?C.red:def.color,selected?3:2);if(!itemImage(item.type,x+4,y+3,50,40))txt("◆",x+29,y+24,25,def.color,800,"center");if(item.scarred)scarMark(x+37,y+3,18);if(item.mod)txt(item.mod==="septic"?"BIO":"ICE",x+4,y+10,9,C.gold,900);if(item.evolution)txt(item.evolution==="rapid"?"OC":item.evolution==="siege"?"SG":"BR",x+4,y+23,9,C.gold,900);if(item.type==="battery")txt(PORT_GLYPHS[item.port||"auto"],x+51,y+10,14,C.gold,900,"right");if(["targeting","coolant"].includes(item.type))txt(FEED_GLYPHS[item.feedMode||"local"],x+51,y+10,12,C.blue,900,"right");txt(def.short,x+29,y+48,9,C.cream,800,"center");}
  function gridAt(x,y) {const gx=Math.floor((x-GRID.x)/GRID.cell),gy=Math.floor((y-GRID.y)/GRID.cell);return gx>=0&&gy>=0&&gx<GRID.cols&&gy<GRID.rows?[gx,gy]:null;}
  function drawGrid() {
    round(326,306,650,418,16,C.panel,C.edge);
    txt(state.compartment?"BACKPACK / "+BAY_TYPES[state.compartment].name.toUpperCase():state.bayOpen?"BACKPACK  /  6 × 4":"BACKPACK  /  6 × 3 ACTIVE",352,333,17,C.cream,800);
    txt("Acts from top-left to bottom-right",951,333,14,C.muted,500,"right");
    for(let y=0;y<GRID.rows;y++)for(let x=0;x<GRID.cols;x++)round(GRID.x+x*GRID.cell+2,GRID.y+y*GRID.cell+2,GRID.cell-4,GRID.cell-4,7,!state.bayOpen&&y===3?"#263034":"#11282d",!state.bayOpen&&y===3?"#6a5e51":"#345259");
    if(!state.bayOpen)for(let x=0;x<GRID.cols;x++)txt("LOCK",GRID.x+(x+.5)*GRID.cell,GRID.y+3.5*GRID.cell,10,C.muted,800,"center");
    for(let y=0;y<4;y++)for(let x=0;x<6;x++)if(frameBlocked(x,y)){round(GRID.x+x*GRID.cell+2,GRID.y+y*GRID.cell+2,GRID.cell-4,GRID.cell-4,7,"#302b2c",C.red);txt("FRAME",GRID.x+(x+.5)*GRID.cell,GRID.y+(y+.5)*GRID.cell,10,C.muted,800,"center");}
    for(const [x,y] of FRAME_SOCKETS[FRAMES[state.frame].id])round(GRID.x+x*GRID.cell+2,GRID.y+y*GRID.cell+2,GRID.cell-4,GRID.cell-4,7,"#263d3d",C.gold,2);
    for(const [order,item] of equipped().entries()){itemDraw(item,GRID.x+item.x*GRID.cell,GRID.y+item.y*GRID.cell,GRID.cell,item.uid===state.selected);const [w]=shape(item);round(GRID.x+(item.x+w)*GRID.cell-19,GRID.y+item.y*GRID.cell+5,14,14,3,"#091b21");txt(order+1,GRID.x+(item.x+w)*GRID.cell-12,GRID.y+item.y*GRID.cell+12,9,C.cream,800,"center");}
    for(const route of batteryRoutes()){
      const from=state.items.find(item=>item.uid===route.from),to=state.items.find(item=>item.uid===route.to),center=item=>{const [w,h]=shape(item);return [GRID.x+(item.x+w/2)*GRID.cell,GRID.y+(item.y+h/2)*GRID.cell];};
      const [fx,fy]=center(from),[tx,ty]=center(to);ctx.save();ctx.globalAlpha=.9;ctx.setLineDash([5,5]);line(fx,fy,tx,ty,C.gold,3);ctx.restore();
    }
    for(const feed of equipped().filter(item=>["targeting","coolant"].includes(item.type)&&item.feedMode!=="local"))for(const weapon of equipped().filter(item=>ITEMS[item.type].weapon&&feeds(feed,item))){const center=item=>{const [w,h]=shape(item);return [GRID.x+(item.x+w/2)*GRID.cell,GRID.y+(item.y+h/2)*GRID.cell];};const [fx,fy]=center(feed),[tx,ty]=center(weapon);ctx.save();ctx.globalAlpha=.65;ctx.setLineDash([3,5]);line(fx,fy,tx,ty,C.blue,2);ctx.restore();}
    const recipe=pilotCircuit();if(recipe){const a=state.items.find(item=>item.uid===recipe.first),b=state.items.find(item=>item.uid===recipe.second),center=item=>{const [w,h]=shape(item);return [GRID.x+(item.x+w/2)*GRID.cell,GRID.y+(item.y+h/2)*GRID.cell];};const [ax,ay]=center(a),[bx,by]=center(b);ctx.save();ctx.globalAlpha=.8;ctx.setLineDash([3,5]);line(ax,ay,bx,by,PILOTS[state.pilot].color,2);if(recipe.third){const third=state.items.find(item=>item.uid===recipe.third),[cx,cy]=center(third);line(bx,by,cx,cy,PILOTS[state.pilot].color,2);}ctx.restore();}
    for(const [x,y,role] of FRAME_SOCKETS[FRAMES[state.frame].id]){round(GRID.x+x*GRID.cell+3,GRID.y+y*GRID.cell+3,38,16,3,"#3d4740",C.gold,1);txt(SOCKET_SHORT[role],GRID.x+x*GRID.cell+22,GRID.y+y*GRID.cell+11,9,C.cream,800,"center");}
    const preview=placementPreview();
    if(preview?.valid){for(const uid of new Set(preview.changes.map(change=>change.uid).filter(Boolean))){const item=state.items.find(value=>value.uid===uid);if(!item)continue;const changes=preview.changes.filter(change=>change.uid===uid),gain=changes.some(change=>change.gain),loss=changes.some(change=>!change.gain),color=gain&&loss?C.gold:gain?C.mint:C.red,cell=item.x==null&&uid===preview.uid?preview.cell:[item.x,item.y];if(cell?.[0]==null)continue;const [w,h]=shape(item),x=GRID.x+cell[0]*GRID.cell,y=GRID.y+cell[1]*GRID.cell;round(x+3,y+3,w*GRID.cell-6,h*GRID.cell-6,8,"#00000000",color,3);round(x+w*GRID.cell-22,y+h*GRID.cell-23,18,18,4,"#10272c",color);txt(gain&&loss?"±":gain?"+":"−",x+w*GRID.cell-13,y+h*GRID.cell-14,15,color,850,"center");}}
    txt(recipe?`${recipe.name} ${recipe.rank===3?"III / "+recipe.path.toUpperCase():"II"}: ${recipe.desc}`:`PILOT CIRCUIT: ${["PLATING + BARRIER","WEAPON + TARGET","REPAIR + COOLING"][state.pilot]}`,352,662,recipe?10.5:12,recipe?PILOTS[state.pilot].color:C.gold,750);
    const targetPart=currentEnemy().loadout.find(item=>item.uid===state.targetProtocol);
    smallButton(`TARGET: ${targetPart?ITEMS[targetPart.type].name.toUpperCase():"FOLLOW INTENT"}`,352,681,286,31,()=>{const choices=["intent",...currentEnemy().loadout.map(item=>item.uid)];state.targetProtocol=choices[(choices.indexOf(state.targetProtocol)+1)%choices.length];const part=currentEnemy().loadout.find(item=>item.uid===state.targetProtocol);state.message=part?`Auto focus: ${ITEMS[part.type].name}. Breaching it makes the part extractable.`:"Target protocol follows the rival's announced module.";render();});
    smallButton(`AUTO SURGE: ${state.surgePolicy.toUpperCase()}`,650,681,303,31,()=>{const choices=["off","opening","emergency"];state.surgePolicy=choices[(choices.indexOf(state.surgePolicy)+1)%choices.length];state.message=state.surgePolicy==="opening"?"Opening Surge repeats the first eligible weapon at battle start, costing 3 hull and 2 heat.":state.surgePolicy==="emergency"?"Emergency Surge repeats support below half hull, or a weapon if none is available.":"Auto Surge disabled.";render();});
    const sel=state.items.find(i=>i.uid===state.selected);if(sel&&state.hover){const g=gridAt(...state.hover);if(g){const [w,h]=shape(sel),valid=canPlace(sel,...g);ctx.globalAlpha=valid?.6:.27;if(valid)itemDraw(sel,GRID.x+g[0]*GRID.cell,GRID.y+g[1]*GRID.cell,GRID.cell,true);else round(GRID.x+g[0]*GRID.cell+5,GRID.y+g[1]*GRID.cell+5,w*GRID.cell-10,h*GRID.cell-10,7,C.red);ctx.globalAlpha=1;}}
  }
  function scoutItemAt(x,y,enemy=currentEnemy()){const col=Math.floor((x-825)/21),row=Math.floor((y-155)/21);if(col<0||col>=6||row<0||row>=4)return null;return enemy.loadout.find(item=>{const [w,h]=ITEMS[item.type].shape;return col>=item.x&&col<item.x+w&&row>=item.y&&row<item.y+h;})||null;}
  function drawEnemyScout(enemy){
    drawPilotFace(enemy.pilot,905,106,43,43);
    for(let y=0;y<4;y++)for(let x=0;x<6;x++)round(825+x*21,155+y*21,20,20,3,"#10262b","#345158");
    const focus=enemy.loadout.find(item=>item.uid===state.targetProtocol),hover=state.hover&&scoutItemAt(...state.hover,enemy);
    for(const item of enemy.loadout){const [w,h]=ITEMS[item.type].shape,x=825+item.x*21,y=155+item.y*21;round(x+1,y+1,w*21-2,h*21-2,3,"#2b4145",item===focus?C.gold:item===hover?C.cream:ITEMS[item.type].color,item===focus?2:1);itemImage(item.type,x+3,y+3,w*21-6,h*21-6);buttons.push({x,y,w:w*21,h:h*21,fn:()=>{state.targetProtocol=item.uid;state.message=`Focus ${ITEMS[item.type].name}. ${item.armor?"Breaching it removes armor and any formation cover.":"Breaching it cancels its next action."}`;render();}});}
    txt(enemy.formation?.name||"SCOUT / TARGET",888,254,10,enemy.formation?C.gold:C.muted,800,"center");
  }
  function prep() {
    const p=PILOTS[state.pilot],f=FRAMES[state.frame],stats=buildStats(),enemy=currentEnemy();
    round(25,100,282,770,16,C.panel,C.edge);txt("YOUR PILOT",48,130,14,C.mint,800);round(49,151,233,177,14,"#10272b");imagePilot(p.id,52,153,227,173);txt(p.name,49,359,25,C.cream,800);txt(p.skill,49,390,17,p.color,750);wrap(p.desc,49,421,230,25,16,C.muted);
    line(48,494,283,494);txt("ACTIVE FRAME",48,526,14,C.mint,800);round(49,545,233,152,12,"#102329");drawMechanicalFrame(f,p.id,52,550,227,141);txt(f.name,151,718,24,C.cream,800,"center");txt(f.call,151,750,13,f.color,800,"center");
    txt("PILOT DIRECTIVE",49,783,13,C.mint,800);
    Object.entries(DIRECTIVES).forEach(([id,d],n)=>{const x=49+(n%2)*119,y=798+Math.floor(n/2)*33,active=state.directive===id;round(x,y,113,29,6,active?"#3c5050":"#1b3338",active?C.gold:C.edge,active?2:1);txt(d.name.toUpperCase(),x+56.5,y+9,11,active?C.cream:C.muted,800,"center");txt(d.short,x+56.5,y+21,8.5,active?C.gold:C.muted,750,"center");buttons.push({x,y,w:113,h:29,fn:()=>{state.directive=id;state.message=`${d.name}: ${d.effect}`;render();}});});
    round(326,100,650,190,16,C.panel,C.edge);txt("NEXT ENCOUNTER",352,122,14,C.gold,800);txt(currentRoute().boon||"MIXED SALVAGE",820,122,11,C.mint,800,"right");
    if(ROUTES[state.wave].length>1)ROUTES[state.wave].forEach((route,n)=>{const x=352+n*237,active=state.routeChoice===n;round(x,139,226,27,6,active?"#3d5050":"#243b3e",active?C.gold:C.edge,active?2:1);txt(`${n+1}  /  ${route.label}`,x+113,152,11,active?C.cream:C.muted,800,"center");buttons.push({x,y:139,w:226,h:27,fn:()=>chooseRoute(n)});});
    else txt(currentSector().name.toUpperCase(),352,151,13,C.mint,800);
    txt(enemy.name,352,190,27,C.cream,800);
    txt(`PILOT / ${enemy.pilotName.toUpperCase()}`,352,218,12,enemy.color,800);txt(`HULL ${enemy.hp}  ATK ${enemy.attack}  ARM ${enemy.armor}`,805,218,12,C.red,800,"right");
    txt(tacticFor(enemy)?`${tacticFor(enemy).name.toUpperCase()} · WORKSHOP / ENCOUNTER FOR COUNTERS`:enemy.threat,352,240,11,C.gold,650);
    txt(sabotageFor(enemy).label+"  ·  ADJACENT PLATING COVERS",352,257,10,C.red,800);
    wrap(currentSector().rule,352,272,465,13,10,C.gold,750);
    drawEnemyScout(enemy);
    drawGrid();drawFocusedConnections();drawInfluence();
    const stored=storedItems(),overflow=stored.length>STORAGE_LIMIT,selectedStored=stored.some(item=>item.uid===state.selected);
    round(STORAGE.x-16,744,650,128,15,C.panel,overflow?C.red:C.edge);txt(`STORAGE  ${stored.length} / ${STORAGE_LIMIT}`,STORAGE.x+10,769,14,overflow?C.red:C.mint,800);
    smallButton("UNDO · Z",565,752,148,29,undoLayout,!layoutUndo);
    smallButton("DISMANTLE HELD · +1 SCRAP",730,752,230,29,dismantleSelected,!selectedStored);
    txt(overflow?"OVER CAPACITY: install gear or dismantle a stored module before deployment.":"Hover + I inspects · Z undoes · R rotates · right-click stores",STORAGE.x+10,846,overflow?12:14,overflow?C.red:C.muted);
    stored.forEach((item,n)=>{if(n>8)return;const x=STORAGE.x+10+n*67,y=782;storageItemDraw(item,x,y,item.uid===state.selected);});
    round(994,100,380,770,16,C.panel,C.edge);txt("BUILD TELEMETRY",1020,130,14,C.mint,800);txt(`${state.scrap} SCRAP · ${state.tokens||0} REQ`,1348,130,14,C.gold,800,"right");txt("01  /  LOADOUT",1020,161,26,C.cream,800);
    const preview=placementPreview();
    if(preview){
      txt(preview.title,1020,193,13,preview.valid?C.mint:C.red,800);
      if(!state.selected)smallButton("STATS",1269,145,79,29,()=>{state.layoutChange=null;render();});
      if(!preview.valid)wrap("This footprint overlaps gear or a sealed cell. Move to an open space.",1020,231,318,24,16,C.muted);
      else if(!preview.changes.length)wrap("No power, cover, support, or circuit links change here. Items still act in backpack order.",1020,231,318,24,16,C.muted);
      preview.changes.slice(0,5).forEach((change,n)=>{const y=224+n*54,color=change.tradeoff?C.gold:change.gain?C.mint:C.red;txt(`${change.tradeoff?"±":change.gain?"+":"−"} ${change.name}`,1020,y,13,color,800);const detail=change.kind==="power"?`power: ${change.before===3?"full":change.before===1?"split":"none"} → ${change.after===3?"full":change.after===1?"split":"none"}`:change.kind==="cover"?`cover: ${change.before?"protected":"exposed"} → ${change.after?"protected":"exposed"}`:change.text;wrap(detail,1034,y+19,310,14,11,C.cream,600);line(1020,y+39,1348,y+39,"#3a575b");});
      txt(preview.changes.length>5?`+ ${preview.changes.length-5} more changes · outlined on board`:"+ GAIN  /  − LOSS  /  ± TRADEOFF",1020,511,11,C.muted,750);
    }else{
      const rows=[["DEPLOY HULL",`${Math.min(state.runHull??stats.hp,stats.hp)} / ${stats.hp}`],["FRAME STRIKE",stats.frameDamage],["FRAME ARMOR",stats.baseArmor],["POWER / CYCLE",stats.sharedPower],["WEAPON POWER COST",stats.powerDemand],["ACTIVE LINKS",stats.links]];
      rows.forEach(([k,v],n)=>{const y=219+n*52;line(1020,y+25,1348,y+25,"#3a575b");txt(k,1020,y,15,C.muted,700);txt(v,1346,y,22,n===0&&state.runHull<stats.hp?C.gold:C.cream,800,"right");});
    }
    txt(stats.signature?`SIGNATURE ONLINE${stats.linked?"  ·  CIRCUIT LINKED":""}`:"SIGNATURE OFFLINE",1020,538,12,stats.signature?C.mint:C.red,800);
    const hoverCell=state.hover&&gridAt(...state.hover);
    const inspected=state.items.find(i=>i.uid===state.selected)||(hoverCell?occupied(...hoverCell):state.hover?storageItemAt(...state.hover):null);
    if(inspected&&!workshopTab)lastInspectedUid=inspected.uid;
    const rivalPart=state.hover&&scoutItemAt(...state.hover,enemy);
    round(1019,559,330,130,10,"#11272c");
    if(inspected){
      const def=ITEMS[inspected.type],dims=shape(inspected),fusionReady=inspected.uid===state.selected&&!inspected.mod&&!inspected.evolution&&def.weapon&&["septic","cryo"].some(mod=>fusionDonor(inspected,mod)),evolveReady=inspected.uid===state.selected&&!inspected.mod&&!inspected.evolution&&def.weapon&&!!evolveDonor(inspected);
      txt(itemName(inspected).toUpperCase(),1038,581,13,inspected.scarred?C.red:def.color,800);
      const description=inspected.edition||inspected.operatingMode&&inspected.operatingMode!=="standard"?depthDescription(inspected):inspected.mod?FUSION_MODS[inspected.mod].effect:inspected.evolution?inspected.evolution==="rapid"?"Each shot gains 2 damage and 2 heat.":inspected.evolution==="siege"?"Heat adds up to 4 damage; no heat throttling. +1 power cost, +2 heat.":"Every other cycle: +3 damage, +1 pierce, wider footprint.":inspected.scarred?def.desc+" SCAR: "+scarEffect(inspected.type)+" "+originEffect(inspected.origin):depthBrief(inspected)||def.desc;
      wrap(description,1038,607,290,fusionReady||evolveReady||["battery","targeting","coolant"].includes(inspected.type)?16:20,fusionReady||evolveReady||["battery","targeting","coolant"].includes(inspected.type)?12:inspected.scarred?12:14,C.cream,600);
      if(inspected.type==="battery"&&inspected.uid===state.selected){txt(`OUTLET: ${(inspected.port||"auto").toUpperCase()}  ·  SPLIT FEEDS TWO AT +1`,1038,639,10,C.gold,750);smallButton(`CYCLE OUTLET  ${PORT_GLYPHS[inspected.port||"auto"]}`,1038,655,290,30,()=>cyclePort(inspected));}
      else if(["targeting","coolant"].includes(inspected.type)&&inspected.uid===state.selected){txt(`FEED: ${(inspected.feedMode||"local").toUpperCase()}  ·  LOCAL / ROW / COLUMN`,1038,639,10,C.blue,750);smallButton(`CYCLE FEED  ${FEED_GLYPHS[inspected.feedMode||"local"]}`,1038,655,290,30,()=>cycleFeed(inspected));}
      else if(fusionReady||evolveReady){
        txt("FUSE 3 SCRAP  /  DUPLICATE EVOLVE 2 SCRAP",1038,640,10,C.gold,750);
        [["SEPTIC","septic"],["CRYO","cryo"],["OVERCLK","rapid"],["BORE","breach"]].forEach(([label,kind],n)=>smallButton(label,1038+n*73,655,68,30,()=>n<2?fuseWeapon(inspected,kind):evolveWeapon(inspected,kind),n<2?(!fusionDonor(inspected,kind)||state.scrap<3):(!evolveReady||state.scrap<2)));
      }else txt(`${dims[0]} × ${dims[1]} CELLS  ·  ${inspected.x!=null&&coverFor(inspected)?"COVERED BY "+ITEMS[coverFor(inspected).type].name.toUpperCase():socketFor(inspected)?SOCKET_LABELS[socketFor(inspected)[2]]:inspected.scarred?`TAKEN FROM ${inspected.origin?.toUpperCase()||"A RIVAL"}`:inspected.x==null?"STORAGE":"INSTALLED"}`,1038,682,11,C.muted,750);
    }
    else if(rivalPart){txt("RIVAL / "+ITEMS[rivalPart.type].name.toUpperCase(),1038,581,12,enemy.color,800);const covered=enemyCover({enemy,moduleBroken:{}},rivalPart);wrap(rivalPart.armor?`Provides ${enemy.armor} armor. Breach this plate to remove armor${enemy.formation?.id==="screened"?" and adjacent strain protection":""}.`:`Acts on: ${(rivalPart.actions||[]).join(" / ")}. ${covered?"Screened by adjacent plating: 1 less strain per hit.":"Breach it to cancel its next action."}`,1038,607,290,19,13,C.cream,600);txt("CLICK RIVAL GEAR TO SET AUTO FOCUS",1038,679,10,C.gold,800);}
    else{txt(f.ability.toUpperCase(),1038,581,13,f.color,800);wrap(f.desc,1038,610,285,22,15,C.cream,650);}
    button(overflow?"RESOLVE STORAGE OVERFLOW":state.practice?.drill?"RUN CHALLENGE →":"DEPLOY  →",1019,701,330,63,()=>{startBattle();render();},true,overflow);
    smallButton(state.practice?.drill?"EXIT CHALLENGE":state.wave>=2&&!state.mutationChosen?"WORKSHOP · MUTATION":"WORKSHOP",1019,775,173,30,()=>{if(state.practice?.drill){leaveRange();return;}workshopTab=state.wave>=2&&!state.mutationChosen?"MUTATION":"BUILD";render();});
    smallButton("INSPECT · I",1200,775,149,30,()=>{inspectUid=lastInspectedUid;render();},!state.items.some(i=>i.uid===lastInspectedUid));
    wrap(state.message,1020,818,327,18,12,C.muted);
  }
  function healthBar(x,y,w,value,max,color) {round(x,y,w,18,6,"#102429");round(x+2,y+2,Math.max(0,(w-4)*value/max),14,4,color);round(x+w/2-35,y-1,70,20,5,"#102429");txt(`${value} / ${max}`,x+w/2,y+9,13,C.cream,850,"center");}
  function battleItemCenter(side,item) {
    const grid=BATTLE_GRID[side],dims=side==="player"?shape(item):ITEMS[item.type].shape;
    return {x:grid.x+(item.x+dims[0]/2)*grid.cell,y:grid.y+(item.y+dims[1]/2)*grid.cell};
  }
  function drawBattleInventory(side) {
    const b=state.combat,player=side==="player",panelX=player?52:1000,grid=BATTLE_GRID[side],items=player?equipped():b.enemy.loadout;
    const accent=player?C.mint:b.enemy.color,flashes=player?b.itemFlash:b.enemyItemFlash;
    round(panelX,621,348,236,16,C.panel,accent);
    txt(player?"YOUR BACKPACK  /  6 × 4":"RIVAL BACKPACK  /  6 × 4",panelX+23,646,15,accent,800);
    for(let y=0;y<4;y++)for(let x=0;x<6;x++)round(grid.x+x*grid.cell+1,grid.y+y*grid.cell+1,grid.cell-3,grid.cell-3,5,player&&!state.bayOpen&&y===3?"#273034":"#11272c","#345158");
    if(player)for(let y=0;y<4;y++)for(let x=0;x<6;x++)if(frameBlocked(x,y)){round(grid.x+x*grid.cell+1,grid.y+y*grid.cell+1,grid.cell-3,grid.cell-3,5,"#302b2c",C.red);}
    for(const item of items){
      const def=ITEMS[item.type],[w,h]=player?shape(item):def.shape,x=grid.x+item.x*grid.cell+2,y=grid.y+item.y*grid.cell+2,iw=w*grid.cell-5,ih=h*grid.cell-5;
      const active=flashes[item.uid]||0,lit=active>.25,pulse=lit&&!state.settings.reducedMotion?1+.06*Math.sin((.75-active)*20):1;
      const focused=!player&&focusedEnemyModule(b)?.uid===item.uid,offline=player?b.playerOffline[item.uid]===b.turn:moduleOffline(b,item),pressure=player?b.playerStress[item.uid]||0:b.moduleStrain[item.uid]||0,recovery=player?0:b.moduleRecovery[item.uid]||0,covered=player&&!!coverFor(item,b);
      const primary=b.actionSummary?.side===side&&b.actionSummary?.uid===item.uid;
      const disrupted=offline||(player&&(b.playerOffline[item.uid]||0)>b.turn),restart=b.moduleRestarts?.[side+":"+item.uid]||0;
      ctx.save();ctx.translate(x+iw/2,y+ih/2);ctx.scale(pulse,pulse);ctx.translate(-iw/2,-ih/2);
      if(lit){ctx.shadowColor=def.color;ctx.shadowBlur=active*25;}
      round(0,0,iw,ih,6,offline?"#522e32":lit?"#3f5351":"#263b3f",offline?C.red:primary?C.cream:focused?C.gold:lit?C.gold:item.scarred?C.red:def.color,primary?3.5:offline||lit||b.focusUid===item.uid?3:focused?2:1.5);
      ctx.shadowBlur=0;
      ctx.save();if(disrupted){ctx.globalAlpha=.30;ctx.filter="grayscale(1)";}itemImage(item.type,4,3,iw-8,ih-14);ctx.restore();
      if(player&&item.scarred)scarMark(iw-19,3,16);
        if(player&&item.edition)txt(["missile","ablative","injector"].includes(item.edition)?Math.max(0,(item.edition==="ablative"?3:2)-(b.limitedUses?.[item.uid]||0))+" LEFT":"RARE",4,11,8,C.gold,850);
      if(player&&item.operatingMode&&item.operatingMode!=="standard")txt(item.operatingMode==="economy"?"ECO":item.operatingMode==="barrage"?"BURST":"SOS",iw-5,10,8,C.gold,850,"right");
        if(player&&item.mod)txt(item.mod==="septic"?"BIO":"ICE",iw-5,10,9,C.gold,850,"right");
      if(player&&item.evolution)txt(item.evolution==="rapid"?"OC":item.evolution==="siege"?"SG":"BR",iw-5,21,9,C.gold,850,"right");
      if(player&&item.type==="blood_pump"&&(b.bioCharge[item.uid]||0)>0)txt("+"+b.bioCharge[item.uid],iw-5,10,11,C.red,850,"right");
      if(player&&item.type==="battery")txt(PORT_GLYPHS[item.port||"auto"],iw-5,10,12,C.gold,850,"right");
      if(player&&["targeting","coolant"].includes(item.type))txt(FEED_GLYPHS[item.feedMode||"local"],iw-5,10,11,C.blue,850,"right");
      if(covered){round(2,2,12,11,3,"#28525c",C.blue);txt("C",8,10,8,C.cream,850,"center");}
      if(!player&&enemyCover(b,item)){round(2,2,12,11,3,"#28525c",C.blue);txt("C",8,10,8,C.cream,850,"center");}
      if(primary){round(2,2,24,11,3,"#efe4c6");txt("ACT",14,8,7,"#193238",850,"center");}
      if(disrupted){ctx.fillStyle="#401b2066";ctx.fillRect(3,3,iw-6,ih-18);ctx.strokeStyle=C.red;ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(5,5);ctx.lineTo(iw-5,ih-17);ctx.moveTo(iw-5,5);ctx.lineTo(5,ih-17);ctx.stroke();}
      else if(pressure){
        const severity=Math.min(1,pressure/(player?2:BREACH_STRAIN));round(3,3,(iw-6)*severity,4,2,C.gold);
        ctx.save();ctx.globalAlpha=state.settings.reducedMotion?.8:.65+.25*Math.sin((b.mechClock||0)*9);ctx.beginPath();ctx.moveTo(iw*.52,8);ctx.lineTo(iw*.42,ih*.32);ctx.lineTo(iw*.59,ih*.45);ctx.lineTo(iw*.46,ih-16);ctx.strokeStyle=C.gold;ctx.lineWidth=1+severity;ctx.stroke();ctx.restore();
      }
      else if(recovery){round(3,3,(iw-6)*Math.min(1,recovery/3),4,2,C.blue);}
      if(restart&&!disrupted){
        ctx.save();ctx.globalAlpha=.35+restart;round(1,1,iw-2,ih-2,5,"#00000000",C.mint,2);
        if(!state.settings.reducedMotion){const scan=5+(1-restart/.5)*(ih-22);line(4,scan,iw-4,scan,C.mint,2);}ctx.restore();
      }
      round(2,ih-14,iw-4,12,2,"#102429d9");
      const caption=disrupted?(offline?"OFFLINE":"DISRUPT"):restart?"ONLINE":def.short;
      txt(caption,iw/2,ih-8,Math.min(9,Math.max(6,(iw-8)/(caption.length*.66))),disrupted?C.red:restart?C.mint:C.cream,800,"center");
      if(lit){ctx.beginPath();ctx.arc(iw-7,7,3+active*2,0,Math.PI*2);ctx.fillStyle=C.gold;ctx.fill();}
      ctx.restore();
    }
    const focused=focusedEnemyModule(b);
    const recovery=focused?b.moduleRecovery[focused.uid]||0:0;
    if(player){
      txt(`${items.length} MODULES  ·  ${b.stats.pilotCircuit?b.stats.pilotCircuit.name+(b.stats.pilotCircuit.rank===3?" III":" II"):"FRAME STRIKE "+b.stats.frameDamage}`,panelX+23,829,11,C.muted,700);
      txt(state.surgePolicy==="off"?"AUTO SURGE OFF":b.surgeUsed?`AUTO SURGE SPENT  ·  ${state.surgePolicy.toUpperCase()}`:`AUTO SURGE ${state.surgePolicy.toUpperCase()}  ·  -3 HULL / +2 HEAT`,panelX+23,847,11,C.gold,750);
    }else txt(`AUTO FOCUS: ${ITEMS[focused.type].short}  ·  ${recovery?`RECOVERY ${recovery}`:`${BREACH_STRAIN} STRAIN TO BREACH`}`,panelX+23,841,11,C.muted,700);
  }
  function battleFramePoint(side,muzzle=false){
    const b=state.combat,boss=side==="enemy"&&!!b.enemy.image,frame=side==="player"?FRAMES[state.frame]:FRAMES.find(f=>f.id===b.enemy.frame)||{id:"boss",family:"bulwark"};
    if(!boss&&animatedFramesEnabled&&animatedFrames.has(frame.id)){const g=animatedGeometry(frame,side,side==="player"?158:956,337,286,211),point=muzzle?g.clip.muzzle:[g.orientation.sourceFacing===1?.65:.35,b.contacts?.[side]||.5];return animatedWorldPoint(g,point[0]*g.dw,point[1]*g.dh);}
    const art=boss?bossCutout:frameImages.get(frame.id),orientation=frameOrientation(frame,side,boss),pose=orientMechPose(mechPose(side,frame.family,boss?"boss":frame.id),orientation),{hip,limbs}=mechRig(frame,boss);
    const aw=art?.naturalWidth||art?.width||286,ah=art?.naturalHeight||art?.height||211,scale=Math.min(286/aw,211/ah),dw=aw*scale,dh=ah*scale;
    const point=muzzle?orientation.muzzle:[orientation.sourceFacing===1?.65:.35,b.contacts?.[side]||.5];let px=point[0]*dw,py=point[1]*dh;
    const limb=muzzle&&limbs.find(([a,b,c,d])=>point[0]>=a&&point[0]<=c&&point[1]>=b&&point[1]<=d);
    if(limb){const [a,,, ,x,y]=limb,angle=pose.limb*(a<.4?-1:1),dx=px-x*dw,dy=py-y*dh;px=x*dw-pose.recoil+dx*Math.cos(angle)-dy*Math.sin(angle);py=y*dh+dx*Math.sin(angle)+dy*Math.cos(angle);}
    const dx=px-dw*.5,dy=py-dh*hip;px=dw*.5+pose.bodyX+dx*Math.cos(pose.tilt)-dy*Math.sin(pose.tilt);py=dh*hip+pose.bodyY+dx*Math.sin(pose.tilt)+dy*Math.cos(pose.tilt);
    return {x:(side==="player"?158:956)+(286-dw)/2+(orientation.flip?dw-px:px),y:337+(211-dh)/2+py};
  }
  function drawActionFx() {
    const b=state.combat;
    const major=b.actionFx.some(fx=>fx.kind==="attack");
    ctx.save();ctx.beginPath();ctx.rect(0,0,W,H);ctx.roundRect(542,467,316,111,11);ctx.clip("evenodd");
    for(const fx of b.actionFx){
      const item=fx.uid==null?null:(fx.side==="player"?state.items.find(value=>value.uid===fx.uid):b.enemy.loadout.find(value=>value.uid===fx.uid));
      const attacking=fx.kind==="attack"||fx.kind==="breach"||fx.kind==="sabotage";
      const own=battleFramePoint(fx.side,attacking);
      const other=battleFramePoint(fx.side==="player"?"enemy":"player");
      const origin=item?battleItemCenter(fx.side,item):own;
      const breachTarget=b.enemy.loadout.find(value=>value.uid===fx.targetUid);
      const sabotageTarget=state.items.find(value=>value.uid===fx.targetUid);
      const target=fx.kind==="breach"&&breachTarget?battleItemCenter("enemy",breachTarget):fx.kind==="sabotage"&&sabotageTarget?battleItemCenter("player",sabotageTarget):attacking?other:own;
      const progress=Math.min(1,fx.age/fx.duration),color=fx.kind==="breach"?C.red:fx.kind==="block"?C.blue:fx.side==="player"?C.gold:C.red;
      if(state.settings.reducedMotion){ctx.save();ctx.globalAlpha=.55;round(own.x-12,own.y-12,24,24,7,"#00000000",color,2);if(item){round(origin.x-14,origin.y-14,28,28,5,"#00000000",color,2);}ctx.restore();continue;}
      const emphasis=major&&!attacking?.45:1;
      ctx.save();ctx.globalAlpha=emphasis*.55*(1-progress);ctx.strokeStyle=color;ctx.lineWidth=attacking?3:2;
      ctx.shadowColor=color;ctx.shadowBlur=18;
      const first=attacking?.30:1,arrival=.55;
      ctx.beginPath();ctx.moveTo(origin.x,origin.y);ctx.lineTo(own.x,own.y);if(attacking&&progress>=first)ctx.lineTo(target.x,target.y);ctx.stroke();
      const from=progress<first?origin:own,to=progress<first?own:target,t=progress<first?progress/first:Math.min(1,(progress-first)/(arrival-first));
      const x=from.x+(to.x-from.x)*t,y=from.y+(to.y-from.y)*t;
      ctx.globalAlpha=emphasis*Math.max(0,1-progress*.6);
      if(item&&progress<first){
        // A separate activation pulse reaches the mount before the weapon effect begins.
        ctx.beginPath();ctx.arc(x,y,7,0,Math.PI*2);ctx.fillStyle=C.cream;ctx.fill();
        ctx.beginPath();ctx.arc(origin.x,origin.y,12+progress*18,0,Math.PI*2);ctx.strokeStyle=color;ctx.lineWidth=2;ctx.stroke();
      }else if(attacking&&fx.family==="slash"){
        ctx.strokeStyle="#ef9dbd";ctx.lineWidth=4;for(let n=-1;n<=1;n++){ctx.beginPath();ctx.moveTo(x-15+n*7,y+19);ctx.quadraticCurveTo(x+4+n*7,y-8,x+19+n*7,y-22);ctx.stroke();}
      }else if(attacking&&fx.family==="arc"){
        ctx.strokeStyle=C.blue;ctx.lineWidth=3;ctx.beginPath();for(let n=0;n<7;n++){const px=x-25+n*8,py=y+(n%2?10:-10)*Math.sin(progress*25+n);if(n===0)ctx.moveTo(px,py);else ctx.lineTo(px,py);}ctx.stroke();
      }else if(attacking&&fx.family==="bio"){
        ctx.fillStyle="#c4df83";for(let n=0;n<4;n++){ctx.beginPath();ctx.arc(x+Math.cos(n*2+progress*4)*12,y+Math.sin(n*2+progress*4)*12,3+n,0,Math.PI*2);ctx.fill();}
      }else if(attacking&&fx.family==="ballistic"){
        ctx.strokeStyle=C.gold;ctx.lineWidth=5;const length=Math.hypot(to.x-from.x,to.y-from.y)||1,dx=(to.x-from.x)/length,dy=(to.y-from.y)/length;for(let n=0;n<3;n++){const offset=n*4-4;line(x-dx*(n*10+16)-dy*offset,y-dy*(n*10+16)+dx*offset,x-dx*n*10-dy*offset,y-dy*n*10+dx*offset,C.gold,5-n);}
      }else{ctx.beginPath();ctx.arc(x,y,attacking?11:6,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();}
      if(attacking&&progress>=first&&progress<.55){ctx.beginPath();ctx.arc(own.x,own.y,9,0,Math.PI*2);ctx.strokeStyle=C.cream;ctx.lineWidth=3;ctx.stroke();}
      if(attacking&&fx.kind!=="attack"&&progress>.55){
        const burst=(progress-.55)/.45;ctx.globalAlpha=(1-burst)*.8;ctx.strokeStyle=color;ctx.lineWidth=2;ctx.beginPath();ctx.arc(target.x,target.y,7+burst*24,0,Math.PI*2);ctx.stroke();
        for(let n=0;n<6;n++){const angle=n*Math.PI/3+.3,r=8+burst*32;line(target.x+Math.cos(angle)*r,target.y+Math.sin(angle)*r,target.x+Math.cos(angle)*(r+6*(1-burst)),target.y+Math.sin(angle)*(r+6*(1-burst)),n%2?C.cream:color,2);}
      }
      ctx.beginPath();ctx.arc(x,y,attacking?3:2,0,Math.PI*2);ctx.fillStyle=C.cream;ctx.fill();ctx.restore();
    }
    ctx.restore();
  }
  function drawSupportLinks(){
    const b=state.combat;
    for(const fx of b.linkFx||[]){
      const items=fx.side==="player"?state.items:b.enemy.loadout,from=items.find(i=>i.uid===fx.from),to=items.find(i=>i.uid===fx.to);if(!from||!to)continue;
      const a=battleItemCenter(fx.side,from),z=battleItemCenter(fx.side,to),t=fx.age/fx.duration,color=fx.kind==="power"?C.gold:fx.kind==="target"?"#c8a4ef":C.blue;
      ctx.save();ctx.globalAlpha=state.settings.reducedMotion?.8:1-t*.5;line(a.x,a.y,z.x,z.y,color,2);
      const dx=z.x-a.x,dy=z.y-a.y,length=Math.hypot(dx,dy)||1,nx=dx/length,ny=dy/length;
      const x=state.settings.reducedMotion?(a.x+z.x)/2:a.x+dx*t,y=state.settings.reducedMotion?(a.y+z.y)/2:a.y+dy*t;
      ctx.beginPath();ctx.moveTo(x+nx*5,y+ny*5);ctx.lineTo(x-nx*4-ny*4,y-ny*4+nx*4);ctx.lineTo(x-nx*4+ny*4,y-ny*4-nx*4);ctx.closePath();ctx.fillStyle=C.cream;ctx.fill();ctx.restore();
    }
  }
  function drawSignatureFx(){
    const b=state.combat,fx=b.signatureFx;if(!fx||fx.age>=fx.duration)return;
    const f=FRAMES.find(frame=>frame.id===fx.id),t=fx.age/fx.duration,p=battleFramePoint("player",true),x=300,y=450;
    ctx.save();ctx.globalAlpha=1-t*.7;ctx.strokeStyle=f.color;ctx.lineWidth=2;
    if(state.settings.reducedMotion){round(145,332,312,225,20,"#00000000",f.color,3);}
    else switch(fx.id){
      case "bulwark-bastion":for(const dir of [-1,1]){line(x+dir*124,y-48,x+dir*124,y+62,f.color,4);line(x+dir*124,y+62,x+dir*88,y+62,f.color,4);}break;
      case "bulwark-furnace":for(let n=0;n<5;n++)line(x-95+n*12,y-76,x-98+n*12,y-85-t*30,"#ffa15a",3);break;
      case "bulwark-breacher":for(let n=0;n<3;n++){ctx.beginPath();ctx.ellipse(p.x+10+t*15,p.y,4+n*4,12+n*5,t*8,0,Math.PI*2);ctx.stroke();}break;
      case "nightwing-razor":for(const dir of [-1,1]){ctx.beginPath();ctx.arc(p.x-15,p.y+dir*15,22+t*30,-.9,.9);ctx.stroke();}break;
      case "nightwing-signal":ctx.beginPath();ctx.arc(p.x,p.y,22,0,Math.PI*2);ctx.stroke();for(const dir of [-1,1]){line(p.x+dir*16,p.y,p.x+dir*30,p.y,f.color,2);line(p.x,p.y+dir*16,p.x,p.y+dir*30,f.color,2);}break;
      case "nightwing-shade":for(let n=0;n<3;n++){ctx.globalAlpha=(1-t)*(.4-n*.1);line(x-80-n*12,y-58,x-112-n*12-t*20,y+15,f.color,3);line(x-112-n*12-t*20,y+15,x-68-n*12,y+55,f.color,3);}break;
      case "tidewalker-mender":for(let n=0;n<4;n++){const xx=x-95+n*12,yy=y+32-t*65-n*8;ctx.beginPath();ctx.arc(xx,yy,4+n%2*2,0,Math.PI*2);ctx.stroke();}break;
      case "tidewalker-condenser":for(let n=0;n<6;n++){const a=n*Math.PI/3,xx=x+Math.cos(a)*105,yy=y+Math.sin(a)*75;line(xx-5,yy,xx+5,yy,C.blue,2);line(xx,yy-8,xx,yy+8,C.blue,2);}break;
      case "tidewalker-splicer":ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.quadraticCurveTo(p.x+35,p.y-40,x+42,y+20);ctx.stroke();ctx.beginPath();ctx.arc(p.x+(x+42-p.x)*t,p.y+(y+20-p.y)*t,4,0,Math.PI*2);ctx.fillStyle=f.color;ctx.fill();break;
    }
    txt("FRAME / "+f.name.toUpperCase(),300,568,12,f.color,800,"center");ctx.restore();
  }
  function drawImpactFx(){
    const b=state.combat;
    for(const fx of b.impactFx||[]){
      if(fx.age<0)continue;
      const p=battleFramePoint(fx.side),t=fx.age/fx.duration,dir=fx.side==="player"?-1:1,color=fx.kind==="shield"?C.blue:fx.kind==="armor"?C.gold:C.red;
      ctx.save();ctx.globalAlpha=1-t*.8;
      if(!state.settings.reducedMotion){
        if(fx.kind==="shield"){
          for(let n=0;n<2;n++){ctx.beginPath();ctx.ellipse(p.x,p.y,30+t*24+n*9,49+t*15+n*8,0,0,Math.PI*2);ctx.strokeStyle=color;ctx.lineWidth=3-n;ctx.stroke();}
        }else for(let n=0;n<(fx.kind==="armor"?8:5);n++){
          const angle=n*2.4+.3,distance=8+t*(fx.kind==="armor"?55:30),x=p.x+Math.cos(angle)*distance+dir*t*12,y=p.y+Math.sin(angle)*distance+(fx.kind==="hull"?t*t*28:0);
          if(fx.kind==="armor")line(x,y,x+Math.cos(angle)*9*(1-t),y+Math.sin(angle)*9*(1-t),n%2?C.cream:color,2);
          else {ctx.save();ctx.translate(x,y);ctx.rotate(angle+t*2);ctx.fillStyle=n%2?"#86958d":color;ctx.fillRect(-3,-2,6,4);ctx.restore();}
        }
      }
      const labelX=fx.side==="player"?156:954,labelY=365+["shield","armor","hull"].indexOf(fx.kind)*18;
      round(labelX,labelY-8,95,16,4,"#091b21e8",color,1);
      txt(`${fx.kind.toUpperCase()} ${Math.round(fx.amount)}`,labelX+7,labelY,10,color,800);
      ctx.restore();
    }
  }
  function battle() {
    const b=state.combat,p=PILOTS[state.pilot],f=FRAMES[state.frame],e=b.enemy;
    const intent=b.intent,breachedIntent=moduleOffline(b,enemyModuleForIntent(e,intent.key));
    txt(`SECTOR ${state.wave+1}  /  ${ROUTES.length}`,57,124,16,C.gold,800);txt("AUTO BATTLE",700,138,33,C.cream,850,"center");txt(`TURN ${b.turn}${state.paused?"  /  PAUSED":""}`,1343,124,16,C.muted,800,"right");txt(`DIRECTIVE / ${DIRECTIVES[state.directive].name.toUpperCase()}`,1343,151,12,C.gold,750,"right");
    const upcoming=b.queue.slice(0,3).map(action=>action.kind==="item"?ITEMS[state.items.find(item=>item.uid===action.uid).type].short:action.kind==="frame"?"FRAME":action.kind==="enemy"?"RIVAL":"RECOVERY");txt(isFinishing()?(b.finish.age<.20?"FINAL HIT":b.finish.win?"RIVAL FRAME DISABLED":"YOUR FRAME DISABLED"):"UP NEXT  /  "+(upcoming.join(" → ")||"NEXT CYCLE"),700,166,11,isFinishing()?C.gold:C.muted,750,"center");
    const playerImpactReady=!(b.mechMotion?.player?.age<0),enemyImpactReady=!(b.mechMotion?.enemy?.age<0);
    const ground=rumbleOffset(playerImpactReady&&enemyImpactReady?b.arenaRumble:0,1.3);
    round(52,180,1296,417,20,"#152d31",C.edge);ctx.save();ctx.beginPath();ctx.roundRect(54,182,1292,413,18);ctx.clip();imageCover(arenaImage,46+ground.x,174+ground.y,1308,429);ctx.fillStyle="#07191db8";ctx.fillRect(54,182,1292,413);ctx.restore();line(700,222,700,561,"#7b8e88a0",2);
    round(98,217,500,60,12,C.panel,C.edge);txt(p.name,120,237,22,C.cream,800);txt(f.name.toUpperCase()+" FRAME",120,261,12,f.color,800);healthBar(105,289,480,b.playerHp,b.playerMax,C.mint);
    round(802,217,500,60,12,C.panel,C.edge);txt(e.name,824,237,22,C.cream,800);txt(`${e.pilotName.toUpperCase()}  /  ${e.subtitle}`,824,261,12,e.color,800);drawPilotFace(e.pilot,1241,221,54,52);healthBar(809,289,480,b.enemyHp,b.enemyMax,C.red);
    round(145,332,312,225,20,"#0c2228b0",f.color,2);drawMechanicalFrame(f,p.id,158,337,286,211,"player");
    round(943,332,312,225,20,"#0c2228b0",e.color,2);const enemyFrame=FRAMES.find(frame=>frame.id===e.frame)||{id:"boss",family:"bulwark",color:e.color};drawMechanicalFrame(enemyFrame,e.pilot,956,337,286,211,"enemy",!!e.image);
    for(const [side,x,accent] of [["player",145,f.color],["enemy",943,e.color]])if(b.frameFlash[side]>0){ctx.save();ctx.globalAlpha=b.frameFlash[side]*1.25;ctx.shadowColor=accent;ctx.shadowBlur=24;round(x,332,312,225,20,"#00000000",accent,3);ctx.restore();}
    if(b.playerFlash>0&&playerImpactReady){ctx.globalAlpha=b.playerFlash*.35;round(145,332,312,225,20,C.red);ctx.globalAlpha=1;}
    if(b.flash>0&&enemyImpactReady&&b.lastDamage>0){ctx.globalAlpha=b.flash*.35;round(943,332,312,225,20,C.cream);ctx.globalAlpha=1;}
    txt("VS",700,424,35,C.gold,850,"center");
    round(542,467,316,111,11,"#12282de8",(breachedIntent||b.scramble)&&!b.enemyActed?C.mint:e.color,2);
    if(isFinishing()){
      txt("FINAL ACTION",700,487,13,C.gold,800,"center");txt(b.finish.age<.20?"IMPACT INBOUND":b.finish.win?"RIVAL DISABLED":"FRAME DISABLED",700,518,21,C.cream,850,"center");txt(b.finish.age<.20?"Resolving the last strike":b.finish.win?"Combat complete":"Pilot escape initiated",700,549,14,C.muted,650,"center");
    }else{
      txt(`${b.enemyActed?"ENEMY ACTED  /  RECOVERY":breachedIntent?"MODULE BREACHED":b.scramble?"ENEMY MODULE SCRAMBLED":"ENEMY INTENT"}${b.phase===2?"  /  PHASE 2":""}`,700,487,13,(breachedIntent||b.scramble)&&!b.enemyActed?C.mint:e.color,800,"center");txt(intent.name,700,518,21,C.cream,850,"center");txt(b.enemyActed?"Repair and cooling resolve":breachedIntent?"This action will fail":b.scramble?"Scrambler will cancel this move":intent.detail,700,549,14,C.muted,650,"center");
    }
    round(582,566,236,5,3,"#365057");round(582,566,Math.max(5,236*b.actionIndex/Math.max(1,b.totalActions)),5,3,e.color);
    if(b.flash>0&&enemyImpactReady&&b.lastDamage>0)txt(`-${b.impactFx?.find(fx=>fx.side==="enemy"&&fx.kind==="hull")?.amount??b.lastDamage}`,1098,342,29,C.gold,900,"center");
    if(b.playerFlash>0&&playerImpactReady&&b.lastIncoming)txt(`-${b.impactFx?.find(fx=>fx.side==="player"&&fx.kind==="hull")?.amount??b.lastIncoming}`,300,342,29,C.red,900,"center");
    txt(`PILOT  /  ${e.pilotName.toUpperCase()}`,1099,568,14,e.color,800,"center");
    drawBattleInventory("player");drawBattleInventory("enemy");
    drawSupportLinks();drawActionFx();drawSignatureFx();drawImpactFx();
    round(414,621,572,236,16,C.panel,C.edge);txt("COMBAT FEED",439,647,15,C.mint,800);
    txt(`${b.power??0}/${b.powerMax??powerSupply()} PWR · ${b.heat} HEAT · ${b.shield} SHIELD${f.family==="wing"?` · ${b.mobility||0} EVA`:""}`,959,647,12,(b.power||0)===0?C.gold:C.muted,700,"right");
    const summary=b.actionSummary;txt(`${summary?.side==="enemy"?"RIVAL":summary?.kind==="end"?"RECOVERY":"YOUR ACTION"}  /  ${summary?.name||"READY"}`,439,679,15,summary?.side==="enemy"?e.color:C.cream,750);
    line(439,697,961,697,"#3a575b");
    if(summary){
      round(438,708,63,63,9,"#11272c",summary.side==="enemy"?e.color:C.mint);if(summary.type)itemImage(summary.type,443,713,53,53);else txt(summary.kind==="frame"?"FRAME":"VENT",469,740,11,C.cream,800,"center");
      const numbers=[];if(summary.damage)numbers.push(`${summary.damage>0?"−":"+"}${Math.abs(summary.damage)} RIVAL HULL`);if(summary.hull)numbers.push(`${summary.hull>0?"+":"−"}${Math.abs(summary.hull)} YOUR HULL`);if(summary.shield)numbers.push(`${summary.shield>0?"+":"−"}${Math.abs(summary.shield)} SHIELD`);if(summary.heat)numbers.push(`${summary.heat>0?"+":"−"}${Math.abs(summary.heat)} HEAT`);
      wrap(numbers.join("  /  ")||"NO HULL OR RESOURCE CHANGE",516,719,440,18,13,C.gold,800);
      const helpers=summary.sources.filter(source=>source.uid!==summary.uid||source.side!==summary.side).map(source=>(source.side==="enemy"?"Rival ":"")+source.name),chain=helpers.length?"WITH: "+helpers.join(" · "):summary.kind==="frame"?"Independent frame action":"No linked reaction";txt(chain.length>64?chain.slice(0,61)+"…":chain,516,764,11,C.muted,650);
      const detail=summary.events.at(-1)||"Cycle continues.";txt(detail.length>73?detail.slice(0,70)+"…":detail,439,792,12,C.cream,650);
    }else wrap("Items act in backpack order. Watch the bright ACT label and this card to follow each result.",439,725,510,24,16,C.muted);
    button("NEXT ACTION",439,812,144,35,()=>{if(state.paused){advanceCombatBeat();b.timer=0;render();}},false,!state.paused||isFinishing());
    button(state.paused?"RESUME":"PAUSE",746,812,98,35,()=>{state.paused=!state.paused;render();},false);
    button(`${state.speed}× SPEED`,854,812,107,35,()=>{state.speed=state.speed===1?2:1;render();},false);
    if(state.practice)smallButton("EXIT TEST RANGE",580,115,240,30,leaveRange);
  }
  function finishReward(message){layoutUndo=null;inspectUid=null;reportFocus=null;if(state.guide?.enabled&&state.guide.stage===3)closeGuide();state.reward=null;state.salvagePicked=null;if(state.reserve?.dueWave===state.wave)state.reserve=null;state.wave++;state.contract=null;state.routeChoice=0;state.targetProtocol="intent";state.combat=null;state.message=message;state.mode="prep";migrateFrameBay();if(state.wave===2&&!state.mutationChosen)workshopTab="MUTATION";render();}
  function claimReward(type,scarred=false,pilot=null,role=-1){
    if(state.mode!=="reward"||state.salvagePicked&&(scarred||role===state.salvagePicked.role||state.scrap<3))return;
    const extra=!!state.salvagePicked;
    if(extra)state.scrap-=3;
    const claimed=addItem(type,null,null,false,scarred,pilot);
    const patched=extra?0:Math.min(6,Math.max(0,buildStats().hp-state.runHull));state.runHull+=patched;
    if(storedItems().length>STORAGE_LIMIT)state.selected=claimed.uid;
    const message=`${scarred?`Scarred ${ITEMS[type].name} extracted from ${pilot}`:`${ITEMS[type].name} added to storage`}. ${extra?"Extra salvage cost 3 Scrap.":`Routine patch restores ${patched} hull.`}${storedItems().length>STORAGE_LIMIT?" Install or dismantle gear to resolve storage overflow.":""}`;
    if(extra){finishReward(message);return;}
    state.salvagePicked={type,role};state.message=message+" Buy one more item for 3 Scrap or continue.";render();
  }
  function continueSalvage(){if(state.mode==="reward"&&state.salvagePicked)finishReward(state.message);}
  function claimService(){
    if(state.salvagePicked)return;
    const repaired=Math.max(0,buildStats().hp-state.runHull);if(!repaired)return;
    state.runHull+=repaired;finishReward(`Field service restores ${repaired} hull. You passed on salvage.`);
  }
  function stripForScrap(){
    if(state.salvagePicked)return;
    state.scrap+=3;
    const patched=Math.min(6,Math.max(0,buildStats().hp-state.runHull));state.runHull+=patched;
    finishReward(`Parts stripped for 3 Scrap. Routine patch restores ${patched} hull.`);
  }
  function battleAdvice(){
    const b=state.combat;if(!b)return [];const notes=[];
    for(const item of equipped()){const c=b.contributions[item.uid]||{},name=itemName(item);
      if(c.unusedMarks)notes.push({uid:item.uid,priority:110,title:name,text:`${c.unusedMarks} targeting marks expired unused. Move this module before the weapons meant to consume them. Click for the recorded cycles.`});
      if(c.powerStarved)notes.push({uid:item.uid,priority:120+c.powerStarved,title:name,text:`Skipped ${c.powerStarved} activation(s) for lack of shared power. Move it earlier, fit a Battery, or choose cheaper weapons. Click to inspect the evidence.`});
      if(c.obstructed)notes.push({uid:item.uid,priority:115,title:name,text:"Mortar fired into an obstructed lane. Rotate it or leave the cells ahead empty. Click to highlight its position."});
      if(c.missedCycles)notes.push({uid:item.uid,priority:100+c.missedCycles,title:name,text:`Offline for ${c.missedCycles} cycle(s). Add adjacent plating or move it away from this rival's preferred targets.`});
      if(c.overheated)notes.push({uid:item.uid,priority:90+c.overheated,title:name,text:`${c.overheated} attack(s) were throttled by heat. Put cooling before this weapon or reduce its heat cost.`});
      if(c.wastedCooling)notes.push({uid:item.uid,priority:60+c.wastedCooling,title:name,text:`Vented ${c.venting||0} heat; ${c.wastedCooling} cooling went unused. Move it after heat-producing weapons.`});
      if(c.unpowered)notes.push({uid:item.uid,priority:40+c.unpowered,title:name,text:`Fired ${c.unpowered} time(s) without Battery power. Aim an outlet at it or trade power for protection.`});
      if(item.type==="blood_pump"&&!c.chargeStored)notes.push({uid:item.uid,priority:70,title:name,text:"Stored no healing. Put it beside a healing module that restores damaged hull; overhealing provides no fuel."});
    }
    const chosen=[],seen=new Set();for(const note of notes.sort((a,b)=>b.priority-a.priority)){if(seen.has(note.uid))continue;chosen.push(note);seen.add(note.uid);if(chosen.length===3)break;}
    if(!chosen.length){const best=equipped().sort((a,c)=>(b.contributions[c.uid]?.damage||0)-(b.contributions[a.uid]?.damage||0))[0];chosen.push({uid:best?.uid,title:"CONNECTIONS HELD",text:best?`${itemName(best)} dealt ${b.contributions[best.uid]?.damage||0} damage. No disruption, overheating, or unused cooling was recorded.`:"No module issues were recorded."});}
    return chosen;
  }
  function drawBattleReport(){
    const b=state.combat,items=equipped();
    round(70,275,1260,410,17,C.panel,C.edge,2);
    txt("ITEM IMPACT  /  LAST FIGHT",96,311,20,C.cream,850);
    txt("The figures show what each installed module actually contributed.",96,338,14,C.muted,600);
    const pages=Math.max(1,Math.ceil(items.length/9));state.reportPage=Math.min(state.reportPage,pages-1);
    if(pages>1)smallButton(`PAGE ${state.reportPage+1} / ${pages}  →`,1100,295,200,30,()=>{state.reportPage=(state.reportPage+1)%pages;render();});
    const headings=[["MODULE",96],["DAMAGE",615],["REPAIR",750],["BLOCK",885],["SHIELD / VENT",1010],["OBSERVED",1145]];
    headings.forEach(([label,x])=>txt(label,x,370,12,C.gold,800));
    items.slice(state.reportPage*9,state.reportPage*9+9).forEach((item,n)=>{
      const y=397+n*24,impact=b.contributions[item.uid]||{damage:0,healing:0,blocking:0,shield:0,venting:0};
      if(n%2===0)round(91,y-12,1217,23,4,"#20383d");
      const route=b.stats.powerRoutes.find(entry=>entry.to===item.uid),feed=b.stats.powerRoutes.find(entry=>entry.from===item.uid),socket=b.stats.activeSockets.find(entry=>entry.uid===item.uid);
      const connection=impact.missedCycles?`${impact.missedCycles} CYCLES OFFLINE`:impact.overheated?`${impact.overheated} HOT ATTACKS`:impact.wastedCooling?`${impact.wastedCooling} COOLING UNUSED`:impact.chargeStored?`${impact.chargeStored} HEAL FUEL`:route?"POWERED":feed?"FEEDS "+ITEMS[state.items.find(value=>value.uid===feed.to).type].short:socket?"SOCKET "+SOCKET_SHORT[socket.role]:"—";
      txt(itemName(item),99,y,14,item.scarred?C.red:ITEMS[item.type].color,750);
      txt(impact.damage,615,y,14,C.cream,800);txt(impact.healing,750,y,14,C.cream,800);txt(impact.blocking,885,y,14,C.cream,800);txt(`${impact.shield} / ${impact.venting||0}`,1010,y,14,C.cream,800);txt(connection,1145,y,12,C.mint,750);
      buttons.push({x:91,y:y-12,w:1217,h:23,fn:()=>{reportFocus=item.uid;render();}});
    });
    const comboText=Object.values(b.comboTotals||{}).map(c=>`${c.name}: ${c.value} ${c.unit}`).join("  /  ");
    if(comboText)txt(comboText,97,610,11,C.mint,750);
    line(95,624,1305,624,"#3a575b");
    txt(`FRAME ${b.frameDamageDone} DAMAGE  ·  ${b.unpoweredShots} UNPOWERED SHOTS  ·  ${b.wastedCooling} WASTED COOLING  ·  ${b.supportTriggers} SUPPORT TRIGGERS`,97,650,14,C.gold,800);
    txt(`${b.disruptionCount} MODULE DISRUPTIONS  ·  ${b.coverAbsorbed} PRESSURE COVERED  ·  ${sabotageFor(b.enemy).label}`,97,674,12,C.muted,700);
    battleAdvice().forEach((note,n)=>{const x=70+n*425;round(x,705,410,153,12,"#21383c",C.gold);txt("CLICK FOR EVIDENCE  /  "+(n+1),x+18,729,11,C.gold,800);txt(note.title,x+18,754,16,C.cream,800);wrap(note.text,x+18,783,370,20,13,C.muted,650);if(note.uid)buttons.push({x,y:705,w:410,h:153,fn:()=>{reportFocus=note.uid;render();}});});
  }
  function reward() {
    const e=currentEnemy(),candidates=state.combat.harvestCandidates,missing=Math.max(0,state.combat.playerMax-state.combat.playerHp),picked=!!state.salvagePicked;txt(picked?"SALVAGE SECURED":"SECTOR CLEARED",700,145,38,C.cream,850,"center");txt(picked?`${ITEMS[state.salvagePicked.type].name} secured. Buy one more module for 3 Scrap or continue.`:`${e.outcome} Choose salvage or repair your frame.`,700,188,19,C.muted,500,"center");
    txt(`${state.scrap} SCRAP · ${state.tokens||0} REQ`,95,143,19,C.gold,850);
    smallButton(state.reportOpen?"BACK TO SALVAGE":"BATTLE REPORT",95,182,220,32,()=>{state.reportOpen=!state.reportOpen;render();});
    if(!state.reportOpen)smallButton(state.rewardCopy?"RESTORE ROLLED WEAPON":"COPY CURRENT WEAPON",95,226,220,31,toggleWeaponCopy,picked||!equipped().some(item=>ITEMS[item.type].weapon)||state.reserve?.dueWave===state.wave&&state.reserve.role===0);
    button(`REFRESH · 1 SCRAP · ${state.rerollsLeft} LEFT`,1091,111,253,43,refreshSalvage,false,picked||state.rerollsLeft===0||state.scrap<1);
    button(state.bayOpen?"BAY OPEN":"OPEN BAY · 4 SCRAP",1091,164,253,43,expandBay,false,state.bayOpen||state.scrap<4);
    txt(`${state.combat.turn} TURNS  ·  ${state.combat.playerHp}/${state.combat.playerMax} HULL${state.combat.contractResult?" · CONTRACT "+state.combat.contractResult:""}`,700,224,14,C.mint,800,"center");
    txt(picked?`PATCH APPLIED  /  EXTRA ITEM COSTS 3 SCRAP  /  STORAGE ${storedItems().length}/${STORAGE_LIMIT}`:`SALVAGE INCLUDES +${Math.min(6,missing)} HULL  /  FIELD SERVICE RESTORES ${missing}`,700,252,13,C.gold,750,"center");
    if(state.reportOpen){drawBattleReport();return;}
    state.reward.forEach((type,n)=>{const def=ITEMS[type],x=70+n*320,y=275,held=state.reserve?.dueWave===state.wave&&state.reserve.role===n,taken=picked&&state.salvagePicked.role===n;round(x,y,300,410,17,C.panel,taken?C.mint:def.color,2);txt(`0${n+1}  /  ${held?"HELD ":""}${REWARD_ROLES[n]}`,x+22,y+36,14,def.color,800);if(state.wave<ROUTES.length-2&&!picked)smallButton(state.reserve?.dueWave===state.wave+1&&state.reserve.role===n?"HELD":"HOLD · 1",x+193,y+18,85,27,()=>reserveOffer(type,n),state.scrap<1||state.reserve?.dueWave===state.wave+1);const item={type,rot:false},[iw,ih]=shape(item),cell=64;itemDraw(item,x+150-iw*cell/2,y+133-ih*cell/2,cell,false,false);txt(def.name,x+22,y+219,23,C.cream,800);wrap(def.desc,x+22,y+258,255,21,14,C.muted);button(picked?(taken?"TAKEN":"BUY EXTRA · 3 SCRAP"):"CLAIM ITEM",x+22,y+347,256,44,()=>claimReward(type,false,null,n),true,taken||picked&&state.scrap<3||state.reserve?.dueWave===state.wave+1&&state.reserve.role===n);});
    const x=1030,triageY=275;round(x,triageY,300,410,17,C.panel,missing?C.mint:C.edge,2);txt(picked?"04  /  LEAVE SALVAGE":"04  /  FIELD TRIAGE",x+22,triageY+36,14,C.mint,800);drawMechanicalFrame(FRAMES[state.frame],PILOTS[state.pilot].id,x+35,triageY+74,230,130);txt(picked?"Loadout Ready":"Field Service",x+22,triageY+219,23,C.cream,800);wrap(picked?"The first pick included a hull patch. Buy one other offer for 3 Scrap, or prepare for the next fight.":missing?`Restore ${missing} hull to full, or strip parts for Scrap and patch 6 hull.`:"Hull full. Strip parts to fund routing, fusion, or a bay expansion.",x+22,triageY+258,255,21,14,C.muted);if(picked)button("CONTINUE TO LOADOUT",x+22,triageY+361,256,40,continueSalvage,true);else{button("REPAIR FRAME",x+22,triageY+314,256,40,claimService,false,!missing);button("STRIP PARTS · +3 SCRAP",x+22,triageY+361,256,40,stripForScrap,false);}
    const reserveNote=picked?"ONE EXTRA OFFER COSTS 3 SCRAP; THE TAKEN OFFER AND HELD OFFER ARE UNAVAILABLE.":state.reserve?.dueWave===state.wave+1?`HELD FOR NEXT SECTOR: ${ITEMS[state.reserve.type].name} will replace its ${REWARD_ROLES[state.reserve.role].toLowerCase()} offer.`:state.reserve?.dueWave===state.wave?`HELD FROM LAST SECTOR: Claim ${ITEMS[state.reserve.type].name} now or let it go.`:state.wave<ROUTES.length-2?"HOLD ONE OFFER FOR THE NEXT SECTOR FOR 1 SCRAP; CLAIM A DIFFERENT REWARD NOW.":"FINAL SALVAGE BEFORE THE COMMAND NODE.";
    txt(reserveNote,95,708,12,C.gold,750);
    txt("HARVEST PROTOCOL  /  BREACHED PARTS",95,733,16,C.red,800);
    if(picked){txt("Extraction closes after your first salvage choice.",95,780,15,C.muted,600);return;}
    if(!candidates.length){txt("No parts were breached. Focus a rival module next fight to unlock extraction.",95,780,15,C.muted,600);return;}
    const gap=11,width=Math.min(248,(1210-(candidates.length-1)*gap)/candidates.length),rowWidth=candidates.length*width+(candidates.length-1)*gap,start=700-rowWidth/2,y=750;
    candidates.forEach((candidate,n)=>{
      const x=start+n*(width+gap),def=ITEMS[candidate.type];
      round(x,y,width,109,11,"#2a2027",C.red,2);
      storageItemDraw({type:candidate.type,scarred:true},x+12,y+23);
      txt(def.name,x+79,y+28,15,C.cream,800);
      txt(scarSummary(candidate.type),x+79,y+53,10,C.red,800);
      txt("EXTRACT INSTEAD  →",x+79,y+80,11,C.mint,800);
      buttons.push({x,y,w:width,h:109,fn:()=>claimReward(candidate.type,true,candidate.pilot)});
    });
  }
  function ending() {
    const win=state.combat?.enemyHp===0 && state.wave===ROUTES.length-1;txt(win?"ARK SECURED":"FRAME DISABLED",700,185,45,win?C.mint:C.red,850,"center");
    round(420,248,560,355,20,C.panel,C.edge);imagePilot(PILOTS[state.pilot].id,554,281,292,187);txt(state.message,700,515,19,C.cream,650,"center");txt(`${Math.min(state.wave+1,ROUTES.length)} / ${ROUTES.length} sectors reached`,700,552,16,C.muted,650,"center");
    button("NEW RUN",550,661,300,66,()=>{state.mode="select";state.combat=null;render();},true);
  }
  function recordCombo(id,name,item,value,unit,damage=null){
    const b=state.combat;if(!b)return;
    const combo={id,name,uid:item.uid,type:item.type,value,unit,damage};
    (b.beatCombos??=[]).push(combo);
    const total=(b.comboTotals??={})[id]??={name,count:0,value:0,unit};total.count++;total.value+=value;
    recordContribution(item,"comboTriggers",1);playSound(id==="cryo"?"block":id==="blood"?"bio":"arc");
  }
  function saveRun(){
    if(rangeBackup||state.practice)return;
    if(!["prep","battle","reward","end"].includes(state.mode))return;
    try{
      if(state.mode==="end"){localStorage.removeItem(RUN_SAVE_KEY);lastSavedRun="";return;}
      const snapshot={...state,pointer:null,hover:null,elapsed:0,layoutChange:null,settings:undefined,guideEnabled:undefined};
      const json=JSON.stringify({version:1,state:snapshot,undo:layoutUndo});
      if(json!==lastSavedRun){localStorage.setItem(RUN_SAVE_KEY,json);lastSavedRun=json;}saveWarning="";
    }catch{saveWarning="Run could not be saved in this browser.";}
  }
  function readSavedRun(){
    try{const data=JSON.parse(localStorage.getItem(RUN_SAVE_KEY)||"null"),s=data?.state;
      if(data?.version!==1||!s||!["prep","battle","reward"].includes(s.mode)||!Number.isInteger(s.wave)||s.wave<0||s.wave>=ROUTES.length||!FRAMES[s.frame]||!PILOTS[s.pilot]||!Array.isArray(s.items)||!s.items.every(i=>ITEMS[i.type])||!ROUTES[s.wave][s.routeChoice]||!Number.isFinite(s.runSeed))return null;
      if(s.mode!=="prep"&&(!s.combat||!Array.isArray(s.combat.queue)||!Array.isArray(s.combat.enemy?.loadout)))return null;
      return data;
    }catch{return null;}
  }
  function resumeRun(){
    const saved=readSavedRun();if(!saved)return;
    Object.assign(state,saved.state);layoutUndo=saved.undo||null;inspectUid=null;state.pointer=null;state.hover=null;
    state.mutation??="standard";state.mutationChosen??=false;initProgression();
    encounterCache.clear();if(state.mode==="battle"||isFinishing()){state.paused=true;state.combat.timer=0;}
    state.message="Run restored. Combat resumes paused; your items and choices are preserved.";migrateFrameBay();render();
  }
  function rememberLayout(){layoutUndo={items:JSON.parse(JSON.stringify(state.items)),guide:JSON.parse(JSON.stringify(state.guide))};}
  function undoLayout(){
    if(state.mode!=="prep"||!layoutUndo)return;
    state.items=layoutUndo.items;state.guide=layoutUndo.guide;layoutUndo=null;inspectUid=null;
    state.selected=null;state.pointer=null;state.moveBaseline=null;state.layoutChange=null;state.message="Last inventory arrangement restored.";render();
  }
  function hoveredModule(){
    if(!state.hover)return null;const g=gridAt(...state.hover);
    return state.mode==="prep"?(g?occupied(...g):storageItemAt(...state.hover)):state.mode==="battle"?playerItemAt(...state.hover):null;
  }
  function inspectModule(){const item=state.items.find(i=>i.uid===state.selected)||hoveredModule();if(item){inspectUid=item.uid;if(state.mode==="battle")state.paused=true;render();}}
  function drawInspector(){
    const item=state.items.find(i=>i.uid===inspectUid);if(!item){inspectUid=null;return;}
    ctx.fillStyle="#061216dc";ctx.fillRect(0,0,W,H);round(300,160,800,580,20,C.panel,C.gold,2);
    itemImage(item.type,335,210,180,180);txt("MODULE INSPECTION",550,198,13,C.gold,800);
    wrap(itemName(item),550,236,510,30,25,C.cream,800);wrap(depthDescription(item)||ITEMS[item.type].desc,550,303,495,20,14,C.cream,600);
    const [w,h]=shape(item),position=item.x==null?"IN STORAGE":`CELL ${item.x+1}, ${item.y+1} · ACTION ORDER ${equipped().findIndex(i=>i.uid===item.uid)+1}`;
    txt(`${w} × ${h} CELLS  /  ${position}`,335,426,14,C.mint,800);
    const battery=item.x!=null?batteryFor(item):null,cover=item.x!=null?coverFor(item):null,circuit=pilotCircuit();
    const receivers=item.type==="battery"?batteryRoutes().filter(r=>r.from===item.uid).map(r=>itemName(state.items.find(i=>i.uid===r.to))):[];
    const details=[item.type==="battery"?`Outlet ${(item.port||"auto").toUpperCase()}: ${receivers.length?receivers.join(" + "):"no connected receivers"}.`:battery?`Power: ${batteryPower(item)===1?"split":"full"} route from ${itemName(battery)}.`:ITEMS[item.type].weapon?"Power: no Battery connected.":"Power: this module does not receive weapon power.",cover?`Protection: adjacent ${itemName(cover)} absorbs pressure.`:"Protection: no adjacent plating.",circuit&&[circuit.first,circuit.second,circuit.third].includes(item.uid)?`Circuit: ${circuit.name}. ${circuit.desc}`:"Circuit: this module is outside the active pilot circuit."];
    if(item.mod)details.push(FUSION_MODS[item.mod].effect);
    if(item.evolution)details.push(item.evolution==="rapid"?"Overclock: +2 damage and +2 heat per shot.":item.evolution==="siege"?"Siege: +1 damage per 3 heat (cap +4), no throttling, +2 heat and +1 power cost.":"Borehead: +3 damage, 1 pierce, every other cycle.");
    if(item.upgrade)details.push(SUPPORT_UPGRADES[item.type]?.[item.upgrade]?.desc||"");
    if(item.scarred)details.push(`Scar: ${scarEffect(item.type)} ${originEffect(item.origin)}`);
    let y=465;for(const detail of details){wrap(detail,335,y,720,20,14,C.muted,600);y+=detail.length>90?44:27;}
    smallButton("CLOSE · ESC",875,688,190,32,()=>{inspectUid=null;render();});
  }
  function drawFocusedConnections(){
    const item=hoveredModule();if(!item||item.x==null||state.selected)return;
    const center=i=>{const [w,h]=shape(i);return [GRID.x+(i.x+w/2)*GRID.cell,GRID.y+(i.y+h/2)*GRID.cell];};
    const links=[];for(const route of batteryRoutes())if(route.from===item.uid||route.to===item.uid)links.push([state.items.find(i=>i.uid===(route.from===item.uid?route.to:route.from)),C.gold]);
    for(const other of equipped())if(other.uid!==item.uid){if(coverFor(item)?.uid===other.uid||coverFor(other)?.uid===item.uid)links.push([other,C.mint]);if((["targeting","coolant"].includes(item.type)&&feeds(item,other)&&ITEMS[other.type].weapon)||(["targeting","coolant"].includes(other.type)&&feeds(other,item)&&ITEMS[item.type].weapon))links.push([other,C.blue]);}
    const [x,y]=center(item);for(const [other,color] of links){const [tx,ty]=center(other),[w,h]=shape(other);line(x,y,tx,ty,"#07181b",7);line(x,y,tx,ty,color,3);round(GRID.x+other.x*GRID.cell+2,GRID.y+other.y*GRID.cell+2,w*GRID.cell-4,h*GRID.cell-4,9,"#00000000",color,3);}
    if(links.length)txt("GOLD: POWER   /   MINT: COVER   /   BLUE: SUPPORT",398,647,9,C.cream,750);
  }
  function drawComboPayoff(){
    const combos=state.combat?.actionSummary?.combos;if(!combos?.length)return;
    const c=combos.at(-1),color=c.id==="blood"?C.red:c.id==="cryo"?C.blue:C.gold;
    round(482,301,436,102,14,"#11272cf2",color,2);itemImage(c.type,496,317,64,64);
    txt(c.name,578,327,18,color,850);txt(`${c.value} ${c.unit}${c.damage!=null?` · ${c.damage} damage`:""}`,578,358,14,C.cream,750);
    txt("BUILD COMBINATION ACTIVATED",578,383,10,C.muted,750);
  }
  function render() {
    buttons.length=0;if(state.mode==="splash"){splash();return;}base();
    if(isFinishing())battle();else if(state.mode==="select")selection();else if(state.mode==="prep")prep();else if(state.mode==="battle")battle();else if(state.mode==="reward")reward();
    else if(state.mode==="rangeReport"){txt("TEST RANGE / OBSERVED RESULTS",700,147,30,C.cream,850,"center");txt(state.practice?.drill?drillResult():"Three cycles against a stationary rig. Your campaign has not advanced.",700,193,18,C.muted,650,"center");drawBattleReport();if(state.practice?.drill)smallButton("RETRY ARRANGEMENT",70,222,280,33,()=>{state.mode="prep";state.combat=null;state.message=DRILLS[state.practice.drill].hint;render();});smallButton("RETURN TO LOADOUT",1030,222,300,33,leaveRange);}else ending();
    if(!isFinishing()&&!state.practice)drawGuide();if(state.mode==="battle")drawComboPayoff();if(inspectUid)drawInspector();if(workshopTab)drawWorkshop();if(reportFocus)drawReportEvidence();
    if(state.mode!=="battle"&&!isFinishing())saveRun();if(saveWarning)txt(saveWarning,700,885,13,C.red,700,"center");
  }
  window.addEventListener("pagehide",saveRun);
  document.addEventListener("visibilitychange",()=>{if(document.hidden)saveRun();});
  function pos(event) {const r=canvas.getBoundingClientRect();return [(event.clientX-r.left)*W/r.width,(event.clientY-r.top)*H/r.height];}
  function storageItemAt(x,y) {if(x<STORAGE.x+10||x>STORAGE.x+10+9*67||y<782||y>838)return null;const n=Math.floor((x-STORAGE.x-10)/67);return state.items.filter(i=>i.x==null)[n]||null;}
  function enemyItemAt(x,y){
    const b=state.combat,grid=BATTLE_GRID.enemy;
    if(!b||x<grid.x||y<grid.y||x>=grid.x+6*grid.cell||y>=grid.y+4*grid.cell)return null;
    const cx=Math.floor((x-grid.x)/grid.cell),cy=Math.floor((y-grid.y)/grid.cell);
    return b.enemy.loadout.find(item=>{const [w,h]=ITEMS[item.type].shape;return cx>=item.x&&cx<item.x+w&&cy>=item.y&&cy<item.y+h;})||null;
  }
  function playerItemAt(x,y){
    const grid=BATTLE_GRID.player;
    if(x<grid.x||y<grid.y||x>=grid.x+6*grid.cell||y>=grid.y+4*grid.cell)return null;
    const cx=Math.floor((x-grid.x)/grid.cell),cy=Math.floor((y-grid.y)/grid.cell);
    return equipped().find(item=>{const [w,h]=shape(item);return cx>=item.x&&cx<item.x+w&&cy>=item.y&&cy<item.y+h;})||null;
  }
  function handlePrepDown(x,y) {
    const g=gridAt(x,y);if(g){const sel=state.items.find(i=>i.uid===state.selected);if(sel){if(canPlace(sel,...g))placeItem(sel,...g);else state.message="That item does not fit or the bay is sealed.";return true;}
      const hit=occupied(...g);if(hit){rememberLayout();state.moveBaseline=connectionSnapshot();state.layoutChange=null;hit.x=null;hit.y=null;state.selected=hit.uid;state.pointer={uid:hit.uid,start:[x,y]};state.message=`Holding ${itemName(hit)}. Hover an open cell to inspect link changes.`;return true;}
      if(g[1]===3&&!state.bayOpen)state.message="The bottom bay is sealed. Open it with 4 Scrap after a victory.";return true;}
    const item=storageItemAt(x,y);if(item){rememberLayout();state.moveBaseline=connectionSnapshot();state.layoutChange=null;state.selected=item.uid;state.pointer={uid:item.uid,start:[x,y]};state.message=`Holding ${itemName(item)}. ${item.scarred?scarEffect(item.type):ITEMS[item.type].desc}`;return true;}
    return false;
  }
  canvas.addEventListener("pointerdown",event=>{if(event.button!==0)return;unlockSound();const [x,y]=pos(event);if(!workshopTab&&!reportFocus)state.hover=[x,y];canvas.setPointerCapture(event.pointerId);if(workshopTab||reportFocus){const hit=[...buttons].reverse().find(b=>x>=b.x&&y>=b.y&&x<=b.x+b.w&&y<=b.y+b.h);if(hit)hit.fn();return;}if(inspectUid){const close=buttons.at(-1);if(close&&x>=close.x&&y>=close.y&&x<=close.x+close.w&&y<=close.y+close.h)close.fn();return;}if(state.mode==="prep"&&handlePrepDown(x,y)){render();return;}const hit=[...buttons].reverse().find(b=>x>=b.x&&y>=b.y&&x<=b.x+b.w&&y<=b.y+b.h);if(hit){hit.fn();render();}});
  canvas.addEventListener("pointerup",event=>{if(workshopTab||reportFocus||!state.pointer)return;const [x,y]=pos(event),g=gridAt(x,y),item=state.items.find(i=>i.uid===state.pointer.uid);if(item&&g&&canPlace(item,...g)&&Math.hypot(x-state.pointer.start[0],y-state.pointer.start[1])>12)placeItem(item,...g);state.pointer=null;render();});
  canvas.addEventListener("pointermove",event=>{if(workshopTab||reportFocus)return;state.hover=pos(event);if(state.mode==="prep")render();});
  canvas.addEventListener("pointerleave",()=>{if(workshopTab||reportFocus)return;state.hover=null;if(state.mode==="prep")render();});
  canvas.addEventListener("contextmenu",event=>{event.preventDefault();if(state.mode!=="prep"||inspectUid||workshopTab||reportFocus)return;const g=gridAt(...pos(event));if(!g)return;const item=occupied(...g);if(item){rememberLayout();const before=connectionSnapshot();item.x=null;item.y=null;state.selected=null;state.moveBaseline=null;state.layoutChange={valid:true,title:"MOVED TO STORAGE",changes:compareConnections(before,connectionSnapshot())};state.message=`${ITEMS[item.type].name} returned to storage.`;render();}});
  window.addEventListener("keydown",event=>{if(workshopTab||reportFocus){if(event.key==="Escape"){workshopTab=null;reportFocus=null;render();}return;}if(event.key==="Escape"&&inspectUid){inspectUid=null;render();return;}if(inspectUid)return;if(event.key.toLowerCase()==="i"){inspectModule();return;}if(event.key.toLowerCase()==="z"&&state.mode==="prep"){event.preventDefault();undoLayout();return;}if(event.key.toLowerCase()==="r"&&state.mode==="prep"){const item=state.items.find(i=>i.uid===state.selected);if(item){if(item.type==="battery")cyclePort(item);else if(["targeting","coolant"].includes(item.type))cycleFeed(item);else{item.rot=!item.rot;state.message=`${ITEMS[item.type].name} rotated.`;render();}}}
    if(event.key.toLowerCase()==="f"){if(document.fullscreenElement)document.exitFullscreen();else canvas.requestFullscreen?.();}
    if(event.key==="Escape"&&document.fullscreenElement)document.exitFullscreen();});
  window.render_game_to_text=()=>{
    const b=state.combat;
    return JSON.stringify({
      coordinateSystem:"Canvas 1400x900, origin top-left, x right, y down",mode:isFinishing()?"finishing":state.mode,
      progression:{tokens:state.tokens||0,compartment:state.compartment||null,frameUpgrade:state.frameUpgrade||null,contract:state.contract||null,refitUsed:state.refitUsed||[]},workshop:workshopTab,reportFocus,practice:state.practice||null,mutation:state.mutation||"standard",mutationChosen:!!state.mutationChosen,sharedPower:powerSupply(),enemyTactic:tacticFor(),layout:FRAMES[state.frame].family,influence:state.items.filter(i=>i.x!=null).map(i=>({uid:i.uid,cells:influenceCells(i),clear:clearMuzzle(i),power:ITEMS[i.type].weapon?powerCost(i)+(i.evolution==="siege"?1:0):0,upgrade:i.upgrade||null,edition:i.edition||null,operatingMode:i.operatingMode||"standard"})),
      runSeed:runCode(),canUndo:!!layoutUndo,inspecting:inspectUid,savedRun:!!readSavedRun(),settings:{...state.settings,audioState:soundContext?.state||"locked"},placement:state.mode==="prep"?placementPreview():null,workshopNotes:state.mode==="reward"?battleAdvice():[],
      guide:state.guide,beatDurationMs:BEAT_MS,
      pilot:PILOTS[state.pilot].name,frame:FRAMES[state.frame].name,frameId:FRAMES[state.frame].id,directive:state.directive,directiveEffect:DIRECTIVES[state.directive].effect,targetProtocol:state.targetProtocol,surgePolicy:state.surgePolicy,
      family:FRAMES[state.frame].family,ability:FRAMES[state.frame].ability,sector:state.wave+1,
      runHull:state.mode==="battle"?b.playerHp:state.runHull,maxHull:["splash","select"].includes(state.mode)?null:buildStats().hp,
      rewardRecovery:state.mode==="reward"?{withSalvage:Math.min(6,Math.max(0,b.playerMax-b.playerHp)),fieldService:Math.max(0,b.playerMax-b.playerHp)}:null,
      rerollsLeft:state.rerollsLeft,rewardRoll:state.rewardRoll,rewardCopy:state.rewardCopy,salvagePicked:state.salvagePicked,scrap:state.scrap,bayOpen:state.bayOpen,storage:{used:storedItems().length,capacity:STORAGE_LIMIT,overflow:Math.max(0,storedItems().length-STORAGE_LIMIT)},reserve:state.reserve,routeChoice:state.routeChoice,routeOptions:ROUTES[state.wave].map((route,index)=>({name:route.sector.name,enemy:encounterFor(state.wave,index).name,threat:encounterFor(state.wave,index).threat,formation:encounterFor(state.wave,index).formation||null,rule:route.sector.rule,rewardFocus:route.rewardFocus?{role:REWARD_ROLES[route.rewardFocus.role],items:route.rewardFocus.items}:null})),sectorRule:currentSector(),reportOpen:state.reportOpen,reportPage:state.reportPage,frameSockets:FRAME_SOCKETS[FRAMES[state.frame].id],powerRoutes:batteryRoutes(),pilotCircuit:pilotCircuit(),
      totalSectors:ROUTES.length,stats:["splash","select"].includes(state.mode)?null:buildStats(),
      items:state.items.map(i=>({id:i.uid,type:i.type,x:i.x,y:i.y,rotated:i.rot,port:i.type==="battery"?i.port||"auto":null,feedMode:["targeting","coolant"].includes(i.type)?i.feedMode||"local":null,evolution:i.evolution||null,scarred:!!i.scarred,origin:i.origin,mod:i.mod||null,scarEffect:i.scarred?scarEffect(i.type):null,originEffect:i.scarred?originEffect(i.origin):null,coveredBy:i.x!=null?coverFor(i)?.uid||null:null,edgeExposed:i.x!=null?exposedEdge(i):null,stress:b?.playerStress[i.uid]||0,offline:isPlayerOffline(i,b),socket:socketFor(i)?.[2]||null,poweredBy:batteryFor(i)?.uid||null})),selected:state.selected,
      enemy:["splash","select"].includes(state.mode)?null:{name:currentEnemy().name,pilot:currentEnemy().pilotName,threat:currentEnemy().threat,modulePressure:sabotageFor(currentEnemy()).label,formation:currentEnemy().formation||null,pattern:currentEnemy().pattern},
      enemyInventory:["splash","select"].includes(state.mode)?null:currentEnemy().loadout.map(i=>({id:i.uid,type:i.type,x:i.x,y:i.y,actions:i.actions||[],armor:!!i.armor,strain:b?.moduleStrain[i.uid]||0,offline:!!b?.moduleBroken[i.uid],recovery:b?.moduleRecovery[i.uid]||0})),
      combat:b?{
        turn:b.turn,playerHp:b.playerHp,playerMax:b.playerMax,enemyHp:b.enemyHp,enemyMax:b.enemyMax,shield:b.shield,
        actionSummary:b.actionSummary,
        power:b.power,powerMax:b.powerMax,evasion:b.mobility||0,evasionBlocked:b.mobilityBlocked||0,contractResult:b.contractResult||null,peakHeat:b.peakHeat||0,limitedUses:b.limitedUses||{},subsystems:b.subsystems||{},targetMark:b.targetMark,openWound:!!b.openWound,evidence:b.evidence||[],
        finish:b.finish?{...b.finish,pending:isFinishing()}:null,impacts:(b.impactFx||[]).map(fx=>({...fx,visible:fx.age>=0})),moduleRestarts:b.moduleRestarts||{},supportLinks:b.linkFx||[],signature:b.signatureFx&&b.signatureFx.age<b.signatureFx.duration?b.signatureFx.id:null,ventPulse:b.ventPulse||0,pilotSignal:b.pilotSignal||0,
        focusUid:b.focusUid,focusedModule:focusedEnemyModule(b)?.type||null,breachThreshold:BREACH_STRAIN,harvestCandidates:b.harvestCandidates,
        heat:b.heat,phase:b.phase,jam:b.jam,bleed:b.bleed,fortifyUsed:b.fortifyUsed,lastIntent:b.lastIntent,
        surgeUsed:b.surgeUsed,surgeQueuedUid:b.surgeUid,surgeCost:{hull:3,heat:2},contributions:b.contributions,frameDamageDone:b.frameDamageDone,unpoweredShots:b.unpoweredShots,wastedCooling:b.wastedCooling,supportTriggers:b.supportTriggers,pilotCharge:b.pilotCharge,recipeUsed:b.recipeUsed,
        comboTotals:b.comboTotals,playerStress:b.playerStress,playerOffline:b.playerOffline,lastThreatUid:b.lastThreatUid,disruptionCount:b.disruptionCount,coverAbsorbed:b.coverAbsorbed,provenanceCharge:b.provenanceCharge,makiMark:b.makiMark,scarCorrosion:b.scarCorrosion,bioCharge:b.bioCharge,relayMark:b.relayMark,
        lastDamage:b.lastDamage,lastIncoming:b.lastIncoming,lastAction:b.lastAction,
        lastActorUid:b.lastActorUid,lastActorSide:b.lastActorSide,actionIndex:b.actionIndex,totalActions:b.totalActions,
        nextAction:b.queue[0]?{kind:b.queue[0].kind,item:b.queue[0].uid?state.items.find(i=>i.uid===b.queue[0].uid)?.type:null,phase:b.queue[0].phase||null}:null,
        itemFlash:b.itemFlash,enemyItemFlash:b.enemyItemFlash,frameFlash:b.frameFlash,
        actionFx:b.actionFx.map(fx=>({side:fx.side,id:fx.uid,kind:fx.kind,family:fx.family,targetUid:fx.targetUid,progress:Math.round(fx.age/fx.duration*100)/100})),
        nextIntent:state.mode==="battle"&&!b.enemyActed?{...b.intent,module:enemyModuleForIntent(b.enemy,b.intent.key)?.type}:null,
        paused:state.paused,speed:state.speed,mechanics:{clock:b.mechClock||0,player:mechPose("player",FRAMES[state.frame].family),enemy:mechPose("enemy",FRAMES.find(f=>f.id===b.enemy.frame)?.family||"bulwark")},
        rumble:{player:b.playerRumble,enemy:b.enemyRumble,arena:b.arenaRumble}
      }:null,rewards:state.reward,harvestChoices:state.mode==="reward"?b?.harvestCandidates||[]:null,log:state.log.slice(-6),message:state.message,
      frameAnimation:{ready:animatedFramesReady,enabled:animatedFramesEnabled,variants:[...animatedFrames.keys()],player:state.combat&&animatedFrames.has(FRAMES[state.frame].id)?animatedPoseIndex(FRAMES[state.frame],"player"):null},artLoaded:{animations:animatedFramesReady,splash:imageReady(splashImage),arena:imageReady(arenaImage),frames:FRAMES.every(f=>imageReady(frameImages.get(f.id))),items:[...itemImages.values()].every(imageReady),harvestScar:imageReady(harvestScarImage),enemyPilots:Object.keys(ENEMY_PILOTS).every(id=>imageReady(portraits.get(id))),boss:imageReady(bossImage)&&bossCutout.width>0}
    });
  };
  window.advanceTime=(ms)=>{let remaining=Math.max(0,Math.min(ms,120000));while(remaining>0){const step=Math.min(remaining,50);update(step);remaining-=step;}render();};
  function loop(now){const dt=Math.min(100,now-last),wasBattle=state.mode==="battle"||isFinishing();last=now;update(dt);if(wasBattle||state.mode==="battle"||isFinishing())render();else if(["prep","select","reward"].includes(state.mode)&&!inspectUid&&previewClock-previewDrawClock>=1/30){previewDrawClock=previewClock;render();}requestAnimationFrame(loop);}requestAnimationFrame(loop);render();
})();
