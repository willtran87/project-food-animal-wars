"""Pictures of the packed items in the mechs' own look, for the shop and the racks in battle. Three steps, each a Blender run:

    blender -b art/items.blend -P tools/blender/mech/pack_art.py -- items --out <folder>
    blender -b --factory-startup -P tools/blender/mech/pack_art.py -- weapons --out <folder>
    blender -b --factory-startup -P tools/blender/mech/pack_art.py -- finish --out <folder>

items: the small gear, from the models in art/items.blend, with grime and hangar light and no pixel reduction.
weapons: what a mech can carry, from the mech's own models, so the picture in the rack is the thing on its arm.
room: the shop room, its signs and its moving parts, straight to assets/backdrops/. Needs only the first line's -P part, on --factory-startup.
    --only walls renders just what a window sees beside the stage, --only room everything else.
finish: writes assets/mechs/pack/<item>-<quarter turns>.webp and icon-<name>.webp. LOOSE lists pictures that leave a slot nearly empty,
stay short of the edges, or stick out into a slot that is not theirs.
Every picture is lit again for each quarter turn, so the light always comes from the top left.
fitting.py stretches every item to the slots it takes. Racks keep their size.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import pixel  # noqa: E402
import fitting  # noqa: E402

ARGS = sys.argv[sys.argv.index('--') + 1:]
opt = lambda k, d=None: ARGS[ARGS.index(k) + 1] if k in ARGS else d
OUT, PX, IPX, TURNS = opt('--out'), int(opt('--px', 128)), 64, int(opt('--turns', 4))
ONLY = opt('--only')  # a few names, to add pictures to a folder that already has the others
RACKS = ['geardrawer', 'chargingdock', 'rootcrate', 'cellarvault', 'goodwill', 'repaircase', 'bbqpit', 'offertray', 'shellrack', 'quiver', 'bento', 'crate', 'bandolier', 'sling', 'ribcage', 'flaskrack', 'tin', 'pantry', 'belfry', 'icebox', 'jubakocare', 'jubakoplenty', 'jubakospoil', 'jubakothrift', 'jubakopatience']
GEAR = """patcheel lemoncell clockgear fusewire coppercoil arcsplitter pangenerator floodlight breakfast feedingmachine stinkbomb springrack potatoslice potatocrisp electricpeaches poweredshell wiredcolander arcboots
    potatodumpling sparkling clockmoth scrounger thundercock autochef beefcube fishcube goldcube vegcube cubeblock testkitchen citrine arctower juicersuit highvoltage freeenergy heatexchange spinwheel
    patchboar toad toadking shroomling blacktruffle crow fatcock frozencock badluck weepjar inklotus deathcap hexflask hexflask2 consomme2 brothflask2 marinade2 tonic2 orderrail ttable trush tsteak tsentback twellington tsambuca tsurprise trisotto covenkettle grinjar midnightsnack trufflesnake headpass rottenbanquet mushcellar toxicprecision badbroth
hardtack colander coil kiln wishbone spore whetstone chip butter peaches mitts battery pepper jam urchin coolant marrow crouton optic sprig hotsauce goggles elder roe wasabi
    kelp phase miso urchinshield plating ossuary gauntlets boots censer tipjar coral aegis capacitor pump stitcher echo bell heart blackbox leechpod messrat scrambler dumpling paste
    kimchi mystery honey thermos stock ironbroth marinade blood1 blood2 blood3 rime1 rime2 rime3 adrenal1 adrenal2 adrenal3 venom1 venom2 venom3 mirror veil bulkhead lattice kingham
    bastion furnace razor signal shade mender condenser
    warhelm reactive carapace thrusters brinicle fermenter dice fusion timer mother punchcard mealpass cooler magnet slop coupons stew sealed patchtoast patchberry patchsushi fleetpass
    straytag ratking queen pudding smoked truffle cobbler firewater marrowbroth phoenix crunch nighteye hotroe proofer anchor brood spur cistern riptide
    frame3 frame10 envelope hotline ironstomach prickly knifework longreach coldchain overtime rackdeal tasting lastorders doublecrust nightshift slowsimmer
    boil frostlid iceplate bloodplate stompers butchers bloodling ironling mochi fondue tonic bloomsight gunner
    prizecrate mysterydrop cactus moonlit spoiledshell pressurehelm crownroast caddy crook brothcore whistle flourgolem brass samovar stockpot lens spoiledheart sugar second slowcooker
    cookie fflasks fshadows fhaste fplenty fchance flife fskies firon fbeasts loosescrap snowcone contract servicestar dumplet popimp devilegg cockatrice larder hermit magpie jackalope
    feastbird potato jelly thing steamling kingling pricklypear alaska biscuit brothflask consomme storm briquette livecoal rancid gus
    blood4 blood5 rime4 rime5 adrenal4 adrenal5 venom4 venom5 nerve1 nerve2 nerve3 nerve4 nerve5
    fullload redkitchen freshdaily deepscrounge seconds encore seasoned comfort chefskiss fullkit basicissue openbar dumplingweek organdonor stockmaster smashjar graveyard haggler
    shielddrill stalebread sharpening whisperer cando longsimmer
    scorchplate scorchmitts scorchboots ryehound pretzelhound briochehound platedrye platedpretzel platedbrioche goldencrust armoredcock honedstone masteredge
    oxbrand rambrand kestrelbrand sharkbrand hedgehog roasthog beet moth beetling wildberry firefly orchardcock luckyjar blueberrysight
    itamae otter koi heron deepsea mochicock booksoup bookseaweed bookink chopsticks crossedsticks mastersticks sachetstock sachetgarlic sachetice mirrorice pearl lotus lanternfish
    kaiten tamago ebi hotate ikura uni otoro kappa saba tako unagi fugu maguro secondwind scorchedearth quietfocus beltmaster omakase
    spark centuryegg teaegg brineegg centurycock teacock brinecock charcoalcock rotisserie ragingrotisserie rocketcrab chililing firecracker embereye bookcold sachetchips
    smokebanner pilotlight cocknest backdraft freezerburn patchgecko keepburning highnoon hotcrust sunbulkhead suncarapace
    cord braidcord quartershield heartwall quartercoat greensling travellersum ridercock onionring goldring richesjar supplydrop greens giantgreens
    marketscale banjo prospecthat aspic snapper bothhands promotion sleight patchhare""".split()
# weapon: cells, camera direction, how far it is turned: 0 points right, 90 points up
SIDE, FLAT = (-1, -.12, .28), (-1, 0, .10)
WEAPONS = {
    'cannon': ((3, 2), (-1, -.12, .30), 0), 'gatling': ((3, 2), (-1, -.12, .22), 0), 'cryocannon': ((3, 2), SIDE, 0), 'siege': ((4, 2), SIDE, 0), 'mortar': ((2, 3), SIDE, 42),
    'sporelob': ((2, 2), SIDE, 40), 'toaster': ((2, 2), (-1, -.3, .34), 0), 'shriek': ((2, 2), (-1, -.4, .28), 40),
    'blaster': ((2, 1), (-1, -.10, .28), 0), 'peashooter': ((2, 1), (-1, -.10, .28), 0), 'shockrail': ((4, 1), (-1, -.10, .28), 0), 'cryo': ((2, 2), (-1, -.10, .34), 0),
    'drill': ((1, 4), (-.5, 0, 1), 90), 'baguette': ((1, 3), (.75, 0, 1), 90), 'bramble': ((1, 3), (1, 0, .12), 90), 'swordfish': ((1, 4), FLAT, 90),
    'fork': ((1, 2), FLAT, 90), 'knife': ((1, 2), FLAT, 90), 'siphon': ((1, 2), FLAT, 90), 'saber': ((1, 3), FLAT, 90), 'brand': ((1, 3), (-1, -.2, .10), 90), 'skewer': ((1, 4), FLAT, 90),
    'cleaver': ((2, 3), FLAT, 76), 'thunder': ((2, 3), FLAT, 76), 'crustmaul': ((3, 3), FLAT, 90), 'carrion': ((3, 3), FLAT, 90), 'breacher': ((2, 3), (-1, 0, .5), 90),
    'skillet': ((1, 3), FLAT, 90), 'flambe': ((1, 3), FLAT, 90), 'saw': ((2, 2), FLAT, 45), 'splicer': ((2, 2), (-1, 0, .35), 45), 'talons': ((2, 2), (-1, 0, .35), 135),
    'glaive': ((1, 3), FLAT, 90), 'carvers': ((1, 3), FLAT, 90), 'filleter': ((1, 4), FLAT, 90), 'crackers': ((2, 1), (-1, -.1, .3), 0), 'rotbore': ((1, 4), (-.5, 0, 1), 90),
    'spiker': ((2, 1), (-1, -.10, .28), 0), 'fourleaf': ((2, 1), (-1, -.10, .28), 0), 'nightshade': ((2, 1), (-1, -.10, .28), 0),
    'mop': ((1, 4), FLAT, 90), 'lighter': ((1, 2), FLAT, 90), 'conch': ((1, 2), FLAT, 90), 'lash': ((1, 4), FLAT, 90), 'bloodletter': ((1, 3), FLAT, 90), 'freezerfang': ((1, 3), FLAT, 90),
    'brothdrinker': ((1, 3), FLAT, 90), 'blackthorn': ((1, 3), FLAT, 90), 'ladle': ((1, 4), FLAT, 90), 'venomladle': ((1, 4), FLAT, 90), 'everflame': ((1, 3), FLAT, 90),
    'ghostshiv': ((1, 2), FLAT, 90), 'arccutter': ((1, 4), FLAT, 90), 'blackout': ((1, 4), FLAT, 90), 'oyster': ((1, 4), FLAT, 90),
    'cathedral': ((1, 4), FLAT, 90), 'layersaber': ((1, 3), FLAT, 90), 'artichoke': ((2, 3), FLAT, 90), 'carvingstation': ((3, 3), FLAT, 90), 'mutineer': ((1, 2), FLAT, 90),
    'gourd': ((2, 2), (-1, -.3, .2), 45), 'liondance': ((2, 3), FLAT, 80), **{k: ((1, 1), (-1, -.45, .3), 45) for k in ('can', 'peabomb', 'expired', 'flashfry')},
    'breadhammer': ((1, 2), FLAT, 90), 'nullknife': ((1, 3), FLAT, 90), 'splitter': ((3, 3), FLAT, 90), **{k: ((1, 4), FLAT, 90) for k in ('sausagechain', 'halberd', 'spikedladle', 'brambleladle', 'mochiladle')},
    **{k: ((2, 3), FLAT, 180) for k in fitting.BOWS},
    'moltenshiv': ((1, 2), FLAT, 90), 'flamesaber': ((1, 3), FLAT, 90), 'infernosaber': ((1, 3), FLAT, 90), 'firelash': ((1, 4), FLAT, 90), 'fireladle': ((1, 4), FLAT, 90),
    'moltendrill': ((1, 4), (-.5, 0, 1), 90), 'blazingdrill': ((1, 4), (-.5, 0, 1), 90), 'moltenmortar': ((2, 3), (-1, -.62, .3), 42),
    'longdrill': ((1, 5), (-.5, 0, 1), 90), 'shears': ((2, 3), FLAT, 90), 'magpieladle': ((1, 4), (-1, 0, .8), 90), 'returnrib': ((2, 2), FLAT, 90), 'returnshiv': ((2, 2), FLAT, 90), 'thorncannon': ((4, 2), SIDE, 0),
    'hexknife': ((1, 2), FLAT, 90), 'sickle': ((2, 3), FLAT, 90), 'warsickle': ((2, 3), FLAT, 90), 'illladle': ((1, 4), (-1, 0, .85), 90),
    'wrench': ((1, 2), FLAT, 90), 'chainsaw': ((2, 2), FLAT, 45), 'stormladle': ((1, 4), FLAT, 90), 'leftovers': ((3, 2), SIDE, 0),
    'buckler': ((2, 2), None, 40),
}
if ONLY:
    RACKS, GEAR = [[k for k in ks if k in ONLY.split(',')] for ks in (RACKS, GEAR)]
    WEAPONS = {k: v for k, v in WEAPONS.items() if k in ONLY.split(',')}
SUNS = (('key', 4.2, (1, .86, .70), 4, (-.66, .60, .50)), ('rim', 2.4, (.58, .78, 1), 10, (.82, -.30, .22)), ('kick', .25, (1, .55, .3), 20, (-.4, -.85, .3)))


def look(ambient, exposure):
    """Hangar light: one strong warm key, a cold rim and little fill, so shapes read by their shadows like the mechs do."""
    sc = bpy.context.scene
    for name, e, col, soft, frm in SUNS:
        o = bpy.data.objects['stage.' + name]
        o.data.energy, o.data.color, o.data.angle = e, col, math.radians(soft)
        o.rotation_euler = Vector(frm).to_track_quat('Z', 'Y').to_euler()
    for n in sc.world.node_tree.nodes:
        if n.type == 'BACKGROUND':
            n.inputs[1].default_value = ambient
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
    sc.view_settings.exposure = exposure


METAL = 'brass chrome copper dark gun steel'.split()
PAINT = 'cream navy red redD teal tealD pAmber pButter pCream pRed pRedD white ink'.split()
CLOTH = 'cloth leather leatherD suede wood woodD rubber'.split()


def weather(m, rusty=(.54, .64), clean=(), dim={}):
    """Dirt in the corners, rust on metal and paint, everything a little darker and less clean. Less rust with a higher rusty;
    none on the kinds in clean. dim darkens a kind further."""
    t = m.node_tree
    b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    kind = m.name.split('.')[-1]
    if not b or kind in ('glass', 'gelatine', 'ice'):
        return
    new, link = t.nodes.new, t.links.new

    def noise(scale, lo, hi):
        n = new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = scale, 6, .68
        link(new('ShaderNodeTexCoord').outputs['Object'], n.inputs['Vector'])
        r = new('ShaderNodeMapRange')
        r.interpolation_type = 'SMOOTHSTEP'
        r.inputs[1].default_value, r.inputs[2].default_value = lo, hi
        link(n.outputs[0], r.inputs[0])
        return r.outputs[0]

    def blend(mode, f, a, c):
        n = new('ShaderNodeMix')
        n.data_type, n.blend_type = 'RGBA', mode
        for k, v in ((0, f), (6, a), (7, c)):
            link(v, n.inputs[k]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[k], 'default_value', v)
        return n.outputs[2]

    base = b.inputs['Base Color']
    col = base.links[0].from_socket if base.is_linked else tuple(base.default_value)
    hard = kind in METAL or kind in PAINT
    tone = .50 if kind in CLOTH else .60 if kind in METAL else .74 if kind in PAINT else .80
    tone *= dim.get(kind, 1)
    col = blend('MULTIPLY', 1., col, (tone, tone * .97, tone * .92, 1))
    if hard and kind not in clean:
        rust = blend('MIX', noise(9, .35, .65), (.16, .045, .015, 1), (.36, .12, .03, 1))
        mask = noise(3.1, *rusty)
        col = blend('MIX', mask, col, rust)
        rough = b.inputs['Roughness']
        k = new('ShaderNodeMix')
        link(mask, k.inputs[0])
        link(rough.links[0].from_socket, k.inputs[2]) if rough.is_linked else setattr(k.inputs[2], 'default_value', rough.default_value)
        k.inputs[3].default_value = .85
        link(k.outputs[0], rough)
    ao = new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = .16
    ao.samples = 8
    dirt = new('ShaderNodeMapRange')
    dirt.inputs[1].default_value, dirt.inputs[2].default_value, dirt.inputs[3].default_value, dirt.inputs[4].default_value = .35, .95, .85 if hard else .55, 0
    link(ao.outputs['AO'], dirt.inputs[0])
    col = blend('MIX', dirt.outputs[0], col, (.030, .018, .012, 1))
    link(col, base)


def shoot(cam, w, h, px, samples, name):
    cam.data.ortho_scale = max(w, h)
    bpy.context.scene['samples'] = samples
    return pixel.shoot(os.path.join(OUT, name + '.png'), round(w * px), round(h * px), 'beauty')


def items():
    cam = pixel.stage()
    look(.30, .55)
    roots = {o.name: o for o in bpy.data.objects if o.name.startswith(('item.', 'icon.'))}
    gear = ['item.' + k for k in RACKS + GEAR]
    icons = [k for k in roots if k.startswith('icon.')]
    seen = set()
    for k in gear:
        for o in roots[k].children_recursive:
            for s in o.material_slots:
                if s.material and s.material.name not in seen:
                    seen.add(s.material.name)
                    s.material.use_nodes = True
    # icons are tiny and have to stay bright, so they keep clean copies of the materials
    clean = {n: bpy.data.materials[n].copy() for n in seen}
    for k in icons:
        for o in roots[k].children_recursive:
            for s in o.material_slots:
                if s.material and s.material.name in clean:
                    m = clean[s.material.name]
                    s.link = 'OBJECT'
                    s.material = m
    for n in seen:
        weather(bpy.data.materials[n])

    bpy.context.view_layer.update()
    for k in gear:
        fitting.straighten(roots[k], k[5:])
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    fits = {k: fitting.scale_for(roots[k], k[5:], *[int(v) for v in roots[k].get('cells', (1, 1))], deps) for k in gear if k[5:] not in RACKS}

    def sheet(names, q, px, width, gap, samples):
        x = y = rowh = 0
        spots = []
        for k in names:
            w, h = [int(v) for v in roots[k].get('cells', (1, 1))]
            W, H = (h, w) if q % 2 else (w, h)
            if x + W + gap > width:
                x, y, rowh = 0, y + rowh + gap, 0
            spots.append((k, x + gap / 2, y + gap / 2, W, H))
            x += W + gap
            rowh = max(rowh, H)
        rows = math.ceil(y + rowh + gap)
        for k, x, y, W, H in spots:
            (sx, sy), mid = fits.get(k, ((1, 1), (0, 0)))
            turn = Matrix.Rotation(-math.pi / 2 * q, 3, 'Z')
            roots[k].location = Vector((-width / 2 + x + W / 2, rows / 2 - y - H / 2, 0)) - turn @ Vector((mid[0] * sx, mid[1] * sy, 0))
            roots[k].rotation_euler = (0, 0, -math.pi / 2 * q)
            roots[k].scale = sx, sy, math.sqrt(sx * sy)
        for k, r in roots.items():
            for o in r.children_recursive:
                if o.type == 'MESH' and not o.get('cut'):
                    o.hide_render = k not in names
        im = shoot(cam, width, rows, px, samples, 'sheet')
        for k, x, y, W, H in spots:
            a, b, W, H = (round(v * px) for v in (x, y, W, H))
            pixel.save(im[b:b + H, a:a + W], os.path.join(OUT, '%s-%d.png' % (k if k.startswith('icon.') else k[5:], q)))

    for q in range(TURNS):
        sheet(gear, q, PX, 14, .5, 64)
        print('SHOT items', q, flush=True)
    look(.75, .35)
    if icons:
        sheet(icons, 0, IPX, 8, .25, 64)
    print('SHOT icons', len(icons), flush=True)


def weapons():
    import armoury
    import hs
    import mats
    import toast
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    cam = pixel.stage()
    look(.55, 1.0)
    suns = [(bpy.data.objects['stage.' + s[0]], Vector(s[4]).to_track_quat('Z', 'Y').to_matrix()) for s in SUNS]
    stage = set(bpy.data.objects)
    for k, ((w, h), eye, roll) in WEAPONS.items():
        for o in set(bpy.data.objects) - stage:
            bpy.data.objects.remove(o)
        if k == 'buckler':  # a shield is part of its mech
            hs.S.nodes, hs.S.meshes = {}, {}
            toast.build()
            hs.finish(mats.get)
            root = hs.S.nodes['shield']
        else:
            root = armoury.alone(k)
        for g in mats.GLOW:  # as bright as on the mech, these would bleach to white
            if g in bpy.data.materials:
                next(n for n in bpy.data.materials[g].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = .42
        for g in ('heat', 'chilioil'):  # and these have to stay orange, whatever light falls on them
            if g in bpy.data.materials:
                b = next(n for n in bpy.data.materials[g].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
                b.inputs['Base Color'].default_value, b.inputs['Coat Weight'].default_value, b.inputs['Emission Strength'].default_value = (.12, .012, .002, 1), .15, .85
        if 'pulp' in bpy.data.materials:  # and citrus flesh yellow
            t = bpy.data.materials['pulp'].node_tree
            b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
            q, old = t.nodes.new('ShaderNodeHueSaturation'), b.inputs['Base Color'].links[0].from_socket
            q.inputs['Saturation'].default_value, q.inputs['Value'].default_value = 1.25, .5
            t.links.new(old, q.inputs['Color']), t.links.new(q.outputs[0], b.inputs['Base Color'])
            b.inputs['Emission Strength'].default_value = .16
        if 'flame' in bpy.data.materials:
            next(n for n in bpy.data.materials['flame'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = .95
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        keep = [o for o in root.children_recursive if o.type == 'MESH' and not (k in fitting.BOWS and o.parent.name == 'barrel')]
        for o in set(bpy.data.objects) - stage:
            o.hide_render = o not in keep
        right = (0, -1, 0)
        if eye is None:  # the shield: seen square on, along its thinnest direction
            P = np.array([o.matrix_world @ v.co for o in keep for v in o.data.vertices])
            _, _, ax = np.linalg.svd(P - P.mean(0), full_matrices=False)
            eye = Vector(ax[2])
            eye = eye if eye.y < 0 else -eye  # the painted side faces forwards
            up = Vector(ax[0]) if ax[0][2] > 0 else -Vector(ax[0])
            right = up.cross(eye)
        z = Vector(eye).normalized()
        x = (Vector(right) - z * z.dot(Vector(right))).normalized()
        flat = Matrix((x, z.cross(x), z)).transposed() @ Matrix.Rotation(-math.radians(fitting.TURN.get(k, roll)), 3, 'Z')
        fitted, unit = fitting.refit(k, keep, flat, w, h, deps)
        for o in keep:
            o.hide_render = True
        for q in range(TURNS):
            m = flat @ Matrix.Rotation(math.radians(90 * q), 3, 'Z')
            W, H = (h, w) if q % 2 else (w, h)
            cam.matrix_world = Matrix.Translation(flat @ Vector((w / 2 * unit, h / 2 * unit, 20))) @ m.to_4x4()
            for o, r in suns:
                o.matrix_world = (m @ r).to_4x4()
            bpy.context.scene['samples'] = 64
            cam.data.ortho_scale = max(W, H) * unit
            im = pixel.shoot(os.path.join(OUT, 'sheet-%s.png' % k), W * PX, H * PX, 'beauty')
            pixel.save(im, os.path.join(OUT, '%s-%d.png' % (k, q)))
        os.remove(os.path.join(OUT, 'sheet-%s.png' % k))
        print('SHOT', k, flush=True)


def blur(a, r):
    for ax in (0, 1):
        for _ in range(2):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)]), ax)
            a = (np.take(c, range(2 * r + 1, c.shape[ax]), ax) - np.take(c, range(c.shape[ax] - 2 * r - 1), ax)) / (2 * r + 1)
    return a


def finish():
    """Every picture becomes a small file of its own. Gear is brightened and gets a soft shadow, so it lifts off the rack."""
    to = os.path.join(ROOT, 'assets', 'mechs', 'pack')
    os.makedirs(to, exist_ok=True)
    names, size, loose = sorted(f[:-4] for f in os.listdir(OUT) if f.endswith('.png') and '-' in f), 0, []
    foot = json.load(open(os.path.join(ROOT, 'art', 'footprints.json'), encoding='utf8'))
    for n in names:
        im = pixel.load(os.path.join(OUT, n + '.png'))
        if n.endswith('-0') and foot.get(n[:-2], {'bag': True})['bag'] is False:
            loose += fitting.check(n[:-2], im[..., 3], foot[n[:-2]])
        if not n.startswith('icon.') and n.split('-')[0] not in RACKS:
            c = im[..., :3] * 1.45
            grey = (c @ np.array((.2126, .7152, .0722), np.float32))[..., None]
            c = np.clip(grey + (c - grey) * 1.12, 0, 1)
            a = im[..., 3]
            s = np.pad(blur(a, 5), ((6, 0), (4, 0)))[:a.shape[0], :a.shape[1]] * .7
            out = a + s * (1 - a)
            im = np.dstack((c * (a / np.maximum(out, 1e-4))[..., None], out)).astype(np.float32)
        pic = bpy.data.images.new(n, im.shape[1], im.shape[0], alpha=True)
        pic.alpha_mode = 'STRAIGHT'
        pic.pixels.foreach_set(im[::-1].ravel())
        name = 'icon-' + n[5:-2] if n.startswith('icon.') else n
        pic.filepath_raw, pic.file_format = os.path.join(to, name + '.webp'), 'WEBP'
        pic.save(quality=86)
        size += os.path.getsize(pic.filepath_raw)
        bpy.data.images.remove(pic)
    print('PICTURES', len(names), size // 1024, 'KB')
    print('LOOSE', ', '.join(loose) or 'none')


def room():
    global OUT
    import tempfile
    import kit
    import room as rm
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT = OUT or tempfile.mkdtemp()  # the raw renders
    parts = {}
    mill = [f'mill{i}' for i in range(rm.TURNS)]
    for name, fn in [('room', rm.room)] + [(k, lambda i=i: rm.mill(i / rm.TURNS)) for i, k in enumerate(mill)] + [('walls', rm.sides)]:
        parts[name] = kit.begin(name)
        fn()
    cam = pixel.stage()
    look(.42, .62)
    for m in [m for m in bpy.data.materials if m.use_nodes and not m.name.startswith('stage')]:
        weather(m, (.63, .74), rm.CLEAN, rm.DIM)
    a = math.radians(rm.TILT)
    k = float(opt('--scale', 2))
    to = os.path.join(ROOT, 'assets', 'backdrops')

    def take(name, w, h, samples, *also):
        for n, root in parts.items():
            for o in root.children_recursive:
                if o.type == 'MESH' and not o.get('cut'):
                    o.hide_render = n != name and n not in also
        return shoot(cam, w / 100, h / 100, 100 * k, samples, name)

    def aim(x0, y0, x1, y1):
        """Look at these pixels of the room."""
        x, y = ((x0 + x1) / 2 - 800) / 100, (450 - (y0 + y1) / 2) / 100
        cam.location = (x, 40 * math.sin(a) + y * math.cos(a), 40 * math.cos(a) - y * math.sin(a))

    def save(name, im):
        pic = bpy.data.images.new(name, im.shape[1], im.shape[0], alpha=True)
        pic.alpha_mode = 'STRAIGHT'
        pic.pixels.foreach_set(im[::-1].ravel())
        pic.filepath_raw, pic.file_format = os.path.join(to, ('shop' if name == 'room' else 'shop-' + name) + '.webp'), 'WEBP'
        pic.save(quality=84)
        print('SHOT', name, os.path.getsize(pic.filepath_raw) // 1024, 'KB', flush=True)

    cam.location, cam.rotation_euler = (0, 40 * math.sin(a), 40 * math.cos(a)), (-a, 0, 0)
    rm.lights()
    n = int(opt('--samples', 96))
    if ONLY != 'walls':
        save('room', take('room', 1600, 900, n, 'mill0'))
        x0, y0, x1, y1 = rm.MILL
        aim(*rm.MILL)
        save('mill', np.hstack([take('room', x1 - x0, y1 - y0, n, m) for m in mill]))
    if ONLY != 'room':  # dim and out of the way, so a smaller size will do. One picture for each side of the stage: a single one would be mostly empty, and slow to unpack
        x0, y0, x1, y1 = rm.WIDE
        aim(*rm.WIDE)
        k *= .625
        im = take('walls', x1 - x0, y1 - y0, n, 'room', 'mill0')
        im[..., :3] = im[..., :3] * im[..., 3:] + np.array([22, 32, 31]) / 255 * (1 - im[..., 3:])  # the dark of the page between the plates
        im[..., 3] = 1
        for name, (a, b, c, d) in {'left': (x0, y0, 0, y1), 'right': (1600, y0, x1, y1), 'above': (0, y0, 1600, 0), 'below': (0, 900, 1600, y1)}.items():
            save(name, im[round((b - y0) * k):round((d - y0) * k), round((a - x0) * k):round((c - x0) * k)].copy())


def rat():
    """The mess rat and its pipe, for the floor of the shop room: shop-rat.webp has one picture per pose, side by side. --only rat or pipe makes one of the two."""
    global OUT
    import tempfile
    import kit
    import rat as r
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT = OUT or tempfile.mkdtemp()
    parts = {}
    for name, fn in [(f'rat{i}', lambda i=i: r.rat(i)) for i in range(len(r.FRAMES))] + [('pipe', r.pipe)]:
        parts[name] = kit.begin(name)
        fn()
    cam = pixel.stage()
    look(.5, .9)
    for m in [m for m in bpy.data.materials if m.use_nodes and not m.name.startswith('stage')]:
        weather(m, (.7, .8), ('furAsh', 'furCream', 'fleshL', 'red', 'feltR', 'ink'))
    k, a = 3, math.radians(8)

    def take(name, size):
        w, h = size
        for n, root in parts.items():
            for o in root.children_recursive:
                if o.type == 'MESH' and not o.get('cut'):
                    o.hide_render = n != name
        y = h / 2 / r.SCALE - 4 / r.SCALE  # four pixels below the floor
        cam.location, cam.rotation_euler = (.12 if name != 'pipe' else .0, 40 * math.sin(a) + y * math.cos(a), 40 * math.cos(a) - y * math.sin(a)), (-a, 0, 0)
        return shoot(cam, w / r.SCALE, h / r.SCALE, r.SCALE * k, int(opt('--samples', 64)), name)

    todo = {'rat': lambda: np.hstack([take(f'rat{i}', r.SIZE) for i in range(len(r.FRAMES))]), 'pipe': lambda: take('pipe', r.PIPE)}
    for name in [ONLY] if ONLY else todo:
        im = todo[name]()
        pic = bpy.data.images.new(name, im.shape[1], im.shape[0], alpha=True)
        pic.alpha_mode = 'STRAIGHT'
        pic.pixels.foreach_set(im[::-1].astype(np.float32).ravel())
        pic.filepath_raw, pic.file_format = os.path.join(ROOT, 'assets', 'backdrops', f'shop-{name}.webp'), 'WEBP'
        pic.save(quality=86)
        print('SHOT', name, im.shape, os.path.getsize(pic.filepath_raw) // 1024, 'KB', flush=True)


{'items': items, 'weapons': weapons, 'room': room, 'rat': rat, 'finish': finish}[ARGS[0]]()
