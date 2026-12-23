"""Build a mech from its script, save the .blend, and optionally render a look at it.

blender -b --factory-startup -P tools/blender/mech/build.py -- toast [--look out [--views hero,back]] [--size 1200x800] [--samples 48]
    --export [--texture 4096] writes the game model; add --lite --as toast-battle for the lighter one used in battles
    armoury:saber --export --lite --texture 1024 writes one weapon to assets/mechs/gear; plain armoury saves a file with all of them
"""
import importlib
import math
import os
import sys
import time

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import hs  # noqa: E402
import mats  # noqa: E402

V = Vector
ARGS = sys.argv[sys.argv.index('--') + 1:]
HIDE = ARGS[ARGS.index('--hide') + 1].split(',') if '--hide' in ARGS else []
opt = lambda k, d=None: ARGS[ARGS.index(k) + 1] if k in ARGS else d
NAME, _, ITEM = ARGS[0].partition(':')
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

VIEWS = {  # camera position, target, lens
    'hero': ((-7.5, -17.5, 1.5), (-.1, 0, 5.15), 36), 'front': ((0, -26, 5), (0, 0, 5), 50), 'back': ((9, 21, 8), (0, 0, 5), 42),
    'side': ((-26, -3, 5), (0, 0, 5), 45), 'chest': ((-2.6, -11, 6.4), (.2, 0, 7.0), 42), 'leg': ((1.5, -9.5, 2.6), (3.6, 0, 2.6), 42), 'left': ((13, -17, 4), (0, 0, 5), 40), 'top': ((-9, -14, 15), (0, 0, 5.5), 42),
    'blade': ((8, -7, 5.4), (3, -3.6, 4.6), 34), 'berry': ((-3.2, -15.5, 1.3), (0, 0, 5.5), 30), 'arms': ((0, -14, 5), (0, -2, 5.2), 38), 'guard': ((6, -11, 6), (4.5, -1, 5.8), 40), 'hold': ((13, -2.5, 6.4), (4.4, -2.4, 4.6), 40), 'held': ((9.5, 6.5, 7), (4.4, -2, 4.6), 40), 'bust': ((-2.2, -8, 8.2), (0, 0, 8.1), 42), 'wing': ((8, -11, 8), (5, 1, 7.6), 40), 'cage': ((3.8, -7.5, 4.6), (1.7, -.4, 4.6), 42), 'shank': ((4.5, -6.5, 2.2), (2.4, -.3, 2), 42), 'claw': ((4.8, -6.5, 6), (2.9, -.6, 5.9), 45), 'disc': ((5.5, -13, 5.6), (3.4, -2, 5), 45), 'grip': ((9, 3.5, 6.6), (3.8, -1.6, 5), 42), 'gauntlet': ((10.5, -7.5, 7.5), (5.4, -3.4, 6.2), 40), 'saber': ((-9, -10, 6.5), (-5.2, -4, 6), 40), 'sole': ((-1, -9, 2.2), (-3.6, -2.9, .9), 42), 'visor': ((-1.6, -6.5, 8.9), (0, -.9, 8.4), 42), 'flank': ((-5.5, -6.5, 6.6), (-1, -.5, 7.1), 42), 'haunch': ((-1.2, -8.5, 4.2), (-2.6, -2, 3.6), 42), 'nozzle': ((8.5, -9.5, 6), (4.6, -2.6, 6.2), 40), 'pods': ((-5.5, -7, 9.8), (-2.6, 0, 8.8), 45), 'rear': ((6, 12, 8.6), (0, 0, 7.2), 42),
    'tail': ((8, 17, 9), (0, 0, 6), 36),
    'gatling': ((-7, -9.5, 3.4), (0, -1.6, .3), 40), 'drill': ((3.2, -9.5, 3.2), (9, -1.8, 0), 45), 'baguette': ((11, -9.5, 4), (18, -2.6, 0), 42),
}


def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('CUDA', 'OPTIX'):
        try:
            p.compute_device_type = kind
            p.get_devices()
            if any(d.type == kind for d in p.devices):
                for d in p.devices:
                    d.use = d.type == kind
                bpy.context.scene.cycles.device = 'GPU'
                return
        except TypeError:
            pass


def light(kind, at, to, energy, size, color):
    d = bpy.data.lights.new('l', kind)
    d.energy, d.color = energy, color
    if kind == 'AREA':
        d.shape, d.size, d.size_y = 'RECTANGLE', *size
    o = bpy.data.objects.new('l', d)
    o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)


def plant(legs):
    """Bend legs so that their feet stand at the given spots: side -> (ankle, turn of the foot in degrees). Knees bend the way they were built."""
    def world(o):
        bpy.context.view_layer.update()
        return o.matrix_world.copy()

    def turn(o, rest, now):
        m = world(o)
        q = rest.normalized().rotation_difference(now.normalized()).to_matrix().to_4x4()
        m = Matrix.Translation(m.translation) @ q
        o.matrix_world = m
    for s, (spot, yaw) in legs.items():
        a, b, c = (V(hs.S.nodes[k + s]['at']) for k in ('thigh', 'shin', 'foot'))
        hip = world(hs.S.nodes['thigh' + s]).translation
        l1, l2, d = (b - a).length, (c - b).length, V(spot) - hip
        L = min(d.length, l1 + l2 - .02)
        d.normalize()
        pole = (b - a) - d * (b - a).dot(d)
        pole.normalize()
        k = max(-1, min(1, (l1 ** 2 + L * L - l2 ** 2) / (2 * l1 * L)))
        knee = hip + d * l1 * k + pole * l1 * math.sqrt(1 - k * k)
        turn(hs.S.nodes['thigh' + s], b - a, knee - hip)
        turn(hs.S.nodes['shin' + s], c - b, hip + d * L - knee)
        o = hs.S.nodes['foot' + s]
        o.matrix_world = Matrix.Translation(world(o).translation) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')


def studio():
    """Hangar lighting: cold rim light from behind, a warm key, and a wet floor."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.028, .034, .042, 1)
    light('AREA', (-9, -12, 13), (0, 0, 5), 3000, (6, 4), (1, .93, .84))
    light('AREA', (12, 9, 14), (0, 0, 6), 4200, (3, 9), (.72, .85, 1))
    light('AREA', (-13, 10, 10), (0, 0, 6), 3200, (3, 8), (.75, .87, 1))
    light('AREA', (0, -16, 3), (0, 0, 4), 500, (14, 3), (.8, .88, 1))
    bpy.ops.mesh.primitive_plane_add(size=120)
    f = bpy.context.object
    m = bpy.data.materials.new('floor')
    g = mats.Base(m)
    n = g.node('TexNoise', {'Scale': 28, 'Detail': 6, 'Roughness': .6, 'Vector': g.node('TexCoord').outputs['Generated']}).outputs[0]
    g.finish((.03, .032, .036, 1), g.step(n, .35, .68), 0, n, .02)
    f.data.materials.append(m)


def shoot(path, view, w, h, samples):
    sc = bpy.context.scene
    at, to, lens = VIEWS[view]
    c = bpy.data.cameras.new('c')
    c.lens = lens
    o = bpy.data.objects.new('c', c)
    o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(o)
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.engine = 'CYCLES'
    gpu()
    sc.cycles.samples, sc.cycles.use_denoising = samples, True
    sc.cycles.max_bounces = 6
    try:
        sc.cycles.denoising_use_gpu = True
    except AttributeError:
        pass
    sc.view_settings.view_transform = 'Filmic'
    sc.view_settings.look = 'High Contrast'
    sc.view_settings.exposure = .55
    sc.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


hs.S.lite = '--lite' in ARGS
t = time.time()
MOD = importlib.import_module(NAME)
MOD.build(*filter(None, [ITEM]))
VIEWS.update(getattr(MOD, 'VIEWS', {}))
if hs.S.lite and NAME != 'armoury':
    import armoury
    armoury.disarm()
tris = hs.finish(mats.get)
print('MECH', NAME, 'triangles', sum(tris.values()), 'seconds', round(time.time() - t, 1), tris, flush=True)
STANCE = {'toast': {'cannon': (4, 0, -38), 'barrel': (0, 0, 0), 'head': (0, 0, -8), 'foreR': (-8, 0, 0)},
          'berry': {'armR': (8, 20, 0), 'foreR': (12, 6, 0), 'blaster': (62, 0, -30), 'armL': (-6, -24, 0), 'foreL': (-14, -10, 0), 'bramble': (58, 0, 26), 'head': (0, 0, -6), 'wingUL': (0, 0, 10), 'wingUR': (0, 0, -10)},
          'sushi': {'shield': None, 'armR': (-8, 26, 0), 'foreR': (-14, 10, 0), 'swordfish': (56, 0, -34), 'armL': (-8, -30, 0), 'foreL': (-26, -6, 14), 'cryo': (43, 0, 25), 'head': (0, 0, -6)}}  # each approved concept's stance
POSE = STANCE.get(NAME) or getattr(MOD, 'STANCE', {})  # the later frames keep theirs, and their own camera views, in their own file
if '--look' in ARGS:
    studio()
    for k, r in POSE.items() if '--neutral' not in ARGS else ():
        if r is None:  # left off
            for o in hs.S.nodes[k].children_recursive:
                o.hide_render = True
        else:
            hs.S.nodes[k].rotation_euler = [math.radians(a) for a in r]
    if '--neutral' not in ARGS:
        plant(getattr(MOD, 'PLANT', {}))
    for k in HIDE:
        for o in hs.S.nodes[k].children_recursive:
            o.hide_render = True
    w, h = map(int, opt('--size', '1200x800').split('x'))
    for v in opt('--views', 'hero').split(','):
        t = time.time()
        shoot(opt('--look') + '-' + v + '.png', v, w, h, int(opt('--samples', 48)))
        print('SHOT', v, round(time.time() - t, 1), flush=True)
elif '--export' in ARGS:
    gpu()
    import export
    export.run(NAME, ROOT, hs, int(opt('--texture', 4096)), 'gear/' + ITEM if ITEM else opt('--as'), bare=bool(ITEM))
else:
    p = os.path.join(ROOT, 'art', 'mechs', NAME + '.blend')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)
