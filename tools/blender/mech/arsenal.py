"""Swappable weapons for the mechs. Each sits on its own pivot and points along -Y (forward).

gatling   shoulder mount, same pivot as the Toast frame's pulse cannon; built for the right shoulder, mirrored for the left
drill     sleeve that swallows the fist; the pivot is the wrist
baguette  club held in the fist; the pivot is the grip
They are modelled apart from each other so they do not shade one another when baked.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, TAU, FLAT, aim, at, bolt, box, cyl, emit, fbm, greeble, hose, hull, joint, lathe, loft, loom, node, part, piston, rect, slab, tube, vent, vnoise, _voxel
import math
import random

import bmesh
import bpy
import numpy as np

PIVOT = {'gatling': (0, 0, 0), 'drill': (9, 0, 0), 'baguette': (18, 0, 0)}


def octo(w, h, c, y, x=0, z=0):
    return [(x + a, y, z + b) for a, b in ((-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c))]


def popcorn(x, y, z, r, seed):
    """One burst kernel: a few swollen lobes around a dark hull."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(6):
        d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * r * .52
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * rnd.uniform(.42, .66), matrix=Matrix.Translation(d))
    with at(x, y, z, rx=rnd.uniform(0, 360), rz=rnd.uniform(0, 360)):
        _voxel(bm, r * .17, 1e3, lambda a, b, c: (a, b, c), 0, seed, .25, .5, 0, 0)


# ------------------------------------------------------------------ popcorn gatling
def gatling_mount():
    joint(.1, 0, -.35, .5, 1.3, 'x')
    loft([octo(.5, .5, .16, 1.55), octo(.66, .62, .2, 1.3), octo(.7, .66, .2, -.75), octo(.56, .54, .17, -1.0)], 'dark', .03, 2, trim='gun')
    greeble((-.7, -.7, -.9), (.6, 1.2, -.6), 26, 61)
    for s in (-1, 1):
        with at(s * .7, .2, 0, rz=90 * s):
            slab([(-.95, -.4), (.55, -.5), (1.05, -.12), (.95, .4), (.3, .54), (-.85, .48)], .18, 'patch' if s < 0 else 'teal', .07, .025, 2, seg=1)
            with at(.0, -.2, -.02):
                vent(0, 0, 0, .62, .3, 3)
    # the popcorn bucket: striped staves, a steel rim and a heap that never stays level
    with at(0, .45, .62):
        n = 14
        for i in range(n):
            a, b = TAU * i / n, TAU * (i + 1) / n
            p = [(r * k * math.cos(t), r * k * math.sin(t), z) for r, z in ((.62, 0), (.98, 1.35)) for k in (1, .9) for t in (a + .012, b - .012)]
            hull(p, 'cream' if i % 2 else 'red', .018)
        lathe([(.6, -.12), (.72, -.06), (.72, .1), (.64, .14)], 'gun', 28, bevel=.01)
        tube([(1.0 * math.cos(TAU * i / 28), 1.0 * math.sin(TAU * i / 28), 1.36) for i in range(29)], .07, 'ochre', 8)
        lathe([(0, 1.12), (.9, 1.12), (.9, 1.16), (0, 1.16)], 'frame', 24)
        rnd = random.Random(12)
        for i in range(34):
            r, t = .84 * math.sqrt((i + .5) / 34), i * 2.39996
            popcorn(r * math.cos(t), r * math.sin(t), 1.32 + .5 * (1 - (r / .84) ** 2) + rnd.uniform(-.04, .06), rnd.uniform(.19, .27), 100 + i)
        for i, (a, r, z) in enumerate(((3.6, 1.06, 1.42), (5.1, 1.08, 1.3), (.6, 1.05, 1.44))):
            popcorn(r * math.cos(a), r * math.sin(a), z, .17, 200 + i)
    # feed chute from the bucket to the breech
    for s in (-1, 1):
        tube([(s * .2, -.05, .95), (s * .2, -.55, .95), (s * .18, -.95, .62)], .06, 'gun', 8)
    for i, (y, z) in enumerate(((-.38, .98), (-.62, .9), (-.84, .74))):
        popcorn(.0 + .05 * (-1) ** i, y, z, .15, 220 + i)
    hull([(x, y, z) for x in (-.34, .34) for y, z in ((-.2, .6), (-.2, .82), (-1.0, .4), (-1.0, .62))], 'dark', .03, 1)
    # drive motor and lines
    cyl(.55, -.72, .42, .2, .8, 'gun', 'y', .02, 18)
    cyl(.55, -.72, .42, .22, .12, 'ochre', 'y', .015, 18)
    hose([(-.5, 1.0, -.5), (-.95, .5, -.95), (-.8, -.4, -.9), (-.4, -.85, -.5)], .11, bands=2)
    loom([(.5, 1.2, -.3), (.95, .8, -.8), (.7, -.2, -.85), (.4, -.8, -.45)], .05, 4)
    # arm to the back, matching the cannon's
    hull([(.6, .4, -.85), (.6, 1.3, -.95), (.6, .4, -.1), (.6, 1.3, -.1), (3.5, .4, -1.65), (3.5, 1.4, -1.65), (3.5, .4, -.9), (3.5, 1.4, -.9)], 'dark', .05, 2, trim='gun')
    piston((2.9, .05, -1.65), (.5, 0, -.65), .12)


def gatling_spin():
    with at(0, -1.0, 0):
        cyl(0, -.12, 0, .5, .3, 'gun', 'y', .03, 24)
        cyl(0, -1.7, 0, .13, 3.0, 'butter', 'y', 0, 14)  # the hot core between the barrels
        for i in range(6):
            a = TAU * i / 6
            x, z = .34 * math.cos(a), .34 * math.sin(a)
            with at(x, 0, z):
                lathe([(.125, .2), (.125, 3.5), (.16, 3.52), (.16, 3.86), (.1, 3.86), (.08, 3.5)], 'gun', 14, 'y', .008)
        for y, r, m in ((-.75, .53, 'dark'), (-1.9, .51, 'dark'), (-3.1, .53, 'ochre')):
            cyl(0, y, 0, r, .16, m, 'y', .02, 24)
            for i in range(6):
                a = TAU * (i + .5) / 6
                with at(.4 * math.cos(a), y - .08, .4 * math.sin(a)):
                    bolt(0, 0, 0, .035)


# ------------------------------------------------------------------ drill lance
def drill_sleeve():
    loft([octo(.74, .74, .24, 1.2), octo(.86, .86, .28, 1.0), octo(.96, .96, .32, -1.2), octo(.9, .9, .3, -1.36)], 'dark', .035, 1, trim='gun')
    for a, m, w in ((0, 'cream', .62), (90, 'patch', .62), (180, 'teal', .62), (270, 'patch', .62)):
        with at(ry=a), at(0, -.12, .9, rx=-90):  # plate lying on this side of the sleeve, pointing forward
            slab([(-w, -.98), (w, -.98), (w * .96, .3), (w * .5, .98), (-w * .5, .98), (-w * .96, .3)], .2, m, .08, .025, 2, seg=1)
    for a in (45, 135, 225, 315):
        with at(ry=a):
            box(0, -.1, 1.02, .22, 1.7, .16, 'gun', .025)
            tube([(-.02, .7, 1.12), (-.02, -.2, 1.18), (-.02, -1.35, 1.02)], .06, 'blood' if a % 90 == 45 and a < 180 else 'rubber', 8)
    for a in (90, 270):
        with at(ry=a), at(0, .62, 1.12, rx=-90):
            vent(0, 0, 0, .5, .42, 3)
    # thrust collar, gearbox and jaws
    with at(0, 0, 0):
        lathe([(.86, 1.3), (1.08, 1.4), (1.1, 1.78), (.96, 1.92)], 'ochre', 28, 'y', .02)
        lathe([(.7, 1.85), (.84, 1.92), (.84, 2.1), (.62, 2.2)], 'gun', 28, 'y', .015)
        lathe([(.88, 1.2), (.99, 1.24), (.99, 1.32), (.88, 1.36)], 'butter', 28, 'y')
    for i in range(12):
        a = TAU * i / 12
        with at(1.0 * math.cos(a), -1.9, 1.0 * math.sin(a)):
            bolt(0, 0, 0, .05)
    for s in (-1, 1):
        piston((s * 1.08, .95, -.55), (s * 1.02, -1.5, -.62), .1)
        hose([(s * .5, .95, -1.0), (s * .62, .1, -1.3), (s * .5, -1.25, -1.05)], .1, bands=1)


def drill_bit(L=3.5, r0=.82, n=3, turns=1.5, mat='steel', tooth='chrome'):
    steps, seg = 44, 36
    bm = bmesh.new()
    rings = []
    for k in range(steps + 1):
        t = k / steps
        R = r0 * (1 - t) ** .8 + .02
        ring = []
        for j in range(seg):
            a = TAU * j / seg
            ridge = (.5 + .5 * math.cos(n * (a - TAU * turns * t))) ** 2.6
            r = R * (.6 + .46 * ridge)
            ring.append(bm.verts.new((r * math.cos(a), -2.1 - t * L, r * math.sin(a))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, mat)
    for i in range(9):  # cutting teeth round the base
        a = 360 * i / 9
        with at(ry=a), at(0, -2.3, .6, rx=8):
            hull([(-.1, .2, 0), (.1, .2, 0), (-.1, .2, .2), (.1, .2, .2), (0, -.26, .16), (-.08, -.1, 0), (.08, -.1, 0)], tooth, .012)


# ------------------------------------------------------------------ baguette bludgeon
def loaf(L, r, y0, seed=3, voxel=.05, keep=.45, cuts=5):
    """A scored baguette along -Y: dark blistered crust that has burst open along diagonal cuts."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=1, radius2=1, depth=L)
    for v in bm.verts:
        v.co = (v.co.x * r, -(v.co.z + L / 2), v.co.y * r)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('loaf')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('loaf', me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH')
    m.mode, m.voxel_size = 'VOXEL', voxel
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    n = len(me2.vertices)
    p, nr = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
    me2.vertices.foreach_get('co', p)
    me2.vertices.foreach_get('normal', nr)
    p, nr = p.reshape(-1, 3), nr.reshape(-1, 3)
    flat = np.concatenate([p, nr], 1)
    s = np.clip(-p[:, 1] / L, 0, 1)
    k = np.clip(1 - np.abs(2 * s - 1) ** 3.2, 0, 1) ** .5
    k = k * (1 + .07 * np.sin(s * 23 + seed))
    phi = np.arctan2(p[:, 2], p[:, 0])
    cut, lip = np.zeros(n), np.zeros(n)
    for side in (0, math.pi):  # one row of cuts on each face
        d = (phi - side + math.pi) % TAU - math.pi
        for i in range(cuts):
            c = (.5 + (i - (cuts - 1) / 2) * .9 / cuts + (.05 if side else 0)) * L
            u, v = d * r, -p[:, 1] - c
            a = math.radians(32)
            x, y = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
            wob = (vnoise(p * 3.1 + i) - .5) * .1
            e = np.sqrt(((x + wob) / .23) ** 2 + (y / .74) ** 2)
            cut = np.maximum(cut, np.clip((1.05 - e) / .22, 0, 1))
            lip = np.maximum(lip, np.exp(-((e - 1.18) / .16) ** 2) * (x > 0))
    lump = (fbm(p * 1.6 + seed, 4) - .5) * .16 + (fbm(p * 7 + seed, 3) - .5) * .06
    pore = np.clip((vnoise(p * 9 + 5) - .6) / .2, 0, 1) * cut
    rad = np.sqrt(p[:, 0] ** 2 + p[:, 2] ** 2) + 1e-6
    q = np.where(rad > r * .6, r, rad)
    new = k * q + (lump - cut * .1 + lip * .09 - pore * .07) * np.clip(k * 1.6, 0, 1) * (rad > r * .6)
    w = np.stack([p[:, 0] / rad * new, p[:, 1] + y0, p[:, 2] / rad * new], 1).astype(np.float32)
    me2.vertices.foreach_set('co', w.ravel())
    at_ = {'crust': np.clip(1 - cut * 1.15, 0, 1), 'deep': np.clip(pore + .12 * cut, 0, 1), **{a: flat[:, i] for i, a in enumerate(FLAT)}}
    for a, v in at_.items():
        me2.attributes.new(a, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(v, np.float32))
    ob.modifiers.clear()
    ob.data = me2
    d = ob.modifiers.new('d', 'DECIMATE')
    d.ratio = keep * (.6 if S.lite else 1)
    me3 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    got = {a: np.array([x.value for x in me3.attributes[a].data], np.float32) for a in at_}
    out = bmesh.new()
    out.from_mesh(me3)
    for l in [*out.verts.layers.float.values()]:
        out.verts.layers.float.remove(l)
    bmesh.ops.recalc_face_normals(out, faces=out.faces)
    bpy.data.objects.remove(ob)
    emit(out, 'bread', attrs=got)


def baguette():
    L = 5.4
    loaf(L, .74, -.95)
    # grip and pommel
    lathe([(.17, -1.15), (.17, 1.2)], 'gun', 16, 'y')
    for i in range(9):
        cyl(0, .62 - i * .16, 0, .215, .1, 'rubber', 'y', .02, 14)
    lathe([(.2, -1.5), (.34, -1.4), (.38, -1.15), (.3, -.98)], 'ochre', 12, 'y', .02)
    cyl(0, 1.5, 0, .16, .06, 'lamp', 'y', 0, 14)
    # guard that clamps the heel of the loaf
    lathe([(.3, .72), (.62, .86), (.7, 1.2), (.66, 1.42), (.5, 1.42)], 'dark', 12, 'y', .025)
    lathe([(.68, .98), (.76, 1.02), (.76, 1.16), (.68, 1.2)], 'ochre', 12, 'y', .015)
    # studded iron bands
    for y, r in ((-2.32, .8), (-3.72, .83), (-5.12, .77)):
        lathe([(r - .1, -y - .15), (r, -y - .13), (r, -y + .13), (r - .1, -y + .15)], 'dark', 18, 'y', .015)
        for i in range(9):
            a = 360 * i / 9
            with at(ry=a), at(0, y, r - .02):
                lathe([(.1, 0), (.1, .05), (.075, .1), (0, .27)], 'steel', 8)
    # rails that carry the load along the loaf
    for a in (45, 135, 225, 315):
        with at(ry=a):
            tube([(0, -1.1, .66), (0, -2.3, .84), (0, -3.7, .87), (0, -5.1, .8), (0, -5.95, .46)], .055, 'gun', 8)
    # iron nose
    lathe([(.56, 5.82), (.5, 6.05), (.3, 6.36), (0, 6.5)], 'dark', 14, 'y', .02)
    lathe([(.6, 5.72), (.62, 5.78), (.6, 5.9)], 'ochre', 14, 'y')


def build():
    for k, p in PIVOT.items():
        node(k, p)
    node('gatlingSpin', PIVOT['gatling'], 'gatling')
    node('drillBit', PIVOT['drill'], 'drill')
    for name, home, f in (('gatling', 'gatling', gatling_mount), ('gatlingSpin', 'gatling', gatling_spin), ('drill', 'drill', drill_sleeve), ('drillBit', 'drill', drill_bit), ('baguette', 'baguette', baguette)):
        with part(name), at(*PIVOT[home]):
            f()
