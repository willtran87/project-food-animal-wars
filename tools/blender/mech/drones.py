"""The drones that fight beside a mech: one for every spirit and critter, each with a model file of its own.

    blender -b --factory-startup -P tools/blender/mech/build.py -- drones:koi --export --lite --texture 1024
    blender -b --factory-startup -P tools/blender/mech/build.py -- drones:koi --look output/koi --views hero,side

They are modelled at twice their size, facing -Y. What flies has its pivot in its middle, what walks has it on the ground.
The game moves the nodes by name: wingL/R and wing2L/R flap, head looks, tail sways, spin turns, thigh/shin/foot + a leg's name walk.
Empty nodes tell it where fire1, fire2 ... burn (along their Z), where muzzle shoots from and where eye sends its light.
"""
import importlib
import math
import random
import sys

import hs
import mats
from hs import *  # noqa: F401,F403
from hs import S, TAU, V, aim, at, bolt, box, cyl, hull, joint, lathe, loft, node, part, piston, rect, shard, slab, strap, tube
from chassis import octa
from curved import ball, band, frame, limb, on, plate
from organic import blob, leaf, roe, taper

FAMILIES = ('spirits', 'dumplings', 'swarm', 'roost', 'hounds', 'flock', 'vermin', 'heavies', 'oddities', 'citrus')  # a file for each
LOOK = {'hero': ((-8.2, -10.5, 5.4), (0, 0, 3.1), 46), 'side': ((-14, 0, 3.4), (0, 0, 3.0), 46), 'other': ((8.2, -10.5, 5.4), (0, 0, 3.1), 46), 'rear': ((-8, 11, 6), (0, 0, 3.1), 46), 'front': ((0, -14, 3.6), (0, 0, 3.0), 46)}
VIEWS = LOOK
mats.WEAR = .3
hs.SOFT += ('dough', 'doughred', 'mochi', 'cheese', 'beet', 'doughchili', 'doughgreen', 'potato', 'sourdough', 'brain', 'leech', 'squid', 'jelly', 'mercury', 'brioche', 'pretzel', 'ham', 'salted', 'century', 'teaegg', 'pear', 'fat', 'eggpink', 'eggspeck', 'roast', 'chili', 'butter', 'spore')


def makers():
    out = {}
    for f in FAMILIES:
        try:
            out.update(importlib.import_module(f).MAKE)
        except ModuleNotFoundError as e:
            if e.name != f:
                raise
    return out


def build(name):
    make = makers()[name]
    node(name, (0, 0, 0))
    S.fires = S.torches = 0
    with part(name):
        make()
        if '--bare' not in sys.argv:
            importlib.import_module('loadouts').fit(name)
    if '--look' in sys.argv and not getattr(make, 'walks', False):
        S.nodes[name].location.z = 3.1


def walks(f):
    """Marks what stands on the ground."""
    f.walks = True
    return f


# ------------------------------------------------------------------ nodes
def mark(name, p, d=(0, -1, 0), parent=None, size=1.):
    """An empty node at p whose Z looks along d."""
    e = node(name, p, parent or S.node)
    e.rotation_euler = V(d).to_track_quat('Z', 'Y').to_euler()
    e.scale = (size,) * 3
    return e


def fire(p, d=(0, 0, -1), size=1., parent=None):
    S.fires += 1
    mark('fire%d' % S.fires, p, d, parent, size)


def pair(name, p, make, parent=None):
    """A left part and its mirror image. make() builds the left one, at x > 0."""
    p, parent = V(p), parent or S.node
    node(name + 'L', p, parent)
    with part(name + 'L'):
        make()
    node(name + 'R', (-p.x, p.y, p.z), parent, mirror=name + 'L')


def both():
    return (at(), at(m=__import__('mathutils').Matrix.Scale(-1, 4, (1, 0, 0))))


# ------------------------------------------------------------------ machine parts
def slit(w, h=.09, mat='coolant', frame='dark'):
    """A lit slot in a steel frame, facing -Y."""
    box(0, 0, 0, w + .12, .1, h + .12, frame, .016)
    rect(0, -.055, 0, w, .03, h, mat, .004)


def lamp(w=.16, h=.06, mat='lamp'):
    slit(w, h, mat, 'gun')


def lens(r=.3, L=.4, mat='coolant', hood='shell'):
    """A camera looking to -Y from the origin: a stepped barrel with a small lit glass deep inside, under an armoured hood."""
    lathe([(r * .7, -r * .4), (r * .95, 0), (r * 1.02, L * .1), (r * 1.02, L * .5), (r * .86, L * .55), (r * .86, L * .8), (r * .96, L * .85), (r * .92, L), (r * .72, L), (r * .6, L * .8), (r * .44, L * .74)], 'gun', 22, 'y', .01)
    lathe([(r * .7, L * .87), (r * .62, L * .84), (r * .56, L * .87), (r * .7, L * .87)], 'steel', 20, 'y')
    lathe([(0, L * .84), (r * .22, L * .82), (r * .36, L * .75)], mat, 18, 'y')
    for z in (-1, 1):  # shutters: what is left of the glass is a slot
        hull([(x * r, -y * L, z * r * k) for x in (-.66, .66) for y, k in ((.86, .2), (.86, .7), (1.06, .26), (1.04, .7))], 'dark', .01)
    hull([(x * r, -y, z * r) for y in (-r * .3, L * .62) for x, z in ((-1.15, .45), (-1.15, .8), (-.7, 1.3), (.7, 1.3), (1.15, .8), (1.15, .45), (0, .6))], hood, .02, 1)
    hull([(x * r, -y, z * r) for y in (L * .02, L * .5) for x, z in ((-.45, 1.26), (-.4, 1.4), (.4, 1.4), (.45, 1.26))], 'dark', .012)
    for s in (-1, 1):
        box(s * r * 1.08, -L * .28, -r * .1, r * .22, L * .5, r * .6, 'dark', .012)
        rect(s * r * 1.2, -L * .28, -r * .1, .02, L * .3, r * .2, 'lamp', 0)


def sensor(r=.36, mat='coolant', main='enamel', second='tide'):
    """A targeting block facing -Y: a wedge of plates with one narrow slot low down, a rangefinder beside it and an aerial. Nothing round."""
    hull([(x * r, y, z * r) for x, z in ((-1.15, -.7), (1.15, -.7), (1.3, .1), (1.0, .8), (-1.0, .8), (-1.3, .1)) for y in (.1, -.2)], 'dark', .02, 1)
    hull([(x * r, y, z * r) for x, y, z in ((-1.25, -.1, .15), (1.25, -.1, .15), (.95, -.05, .95), (-.95, -.05, .95), (-.8, -.36, .7), (.8, -.36, .7), (1.05, -.62, .12), (-1.05, -.62, .12))], main, .025, 1)
    hull([(x * r, y, z * r) for x, y, z in ((-1.1, -.1, -.22), (1.1, -.1, -.22), (.7, -.05, -.95), (-.7, -.05, -.95), (-.6, -.34, -.85), (.6, -.34, -.85), (.95, -.56, -.25), (-.95, -.56, -.25))], second, .025, 1)
    box(0, -.3, -.04 * r, r * 1.9, .44, r * .3, 'gun', .01)
    rect(-r * .18, -.53, -.04 * r, r * 1.2, r * .13, .03, mat, 0)
    for i in range(2):
        rect(r * (.62 + .24 * i), -.53, -.04 * r, r * .12, r * .15, .03, 'lamp', 0)
    with at(r * 1.25, -.12, r * .35):
        box(0, 0, 0, r * .4, .34, r * .7, 'gun', .015)
        cyl(0, -.24, r * .1, r * .13, .16, 'steel', 'y', .008, 10)
    taper([(-r * 1.05, .02, r * .6), (-r * 1.2, .1, r * 1.9), (-r * 1.3, .2, r * 2.7)], .022, .008, 'steel', 5, .2)


def fan(p, r=.42, h=.34, main='shell', second='tide', size=None, glow='coolant', parent=None):
    """A ducted thruster at p that blows downwards. The flame gets a node of its own."""
    with at(*p):
        lathe([(r * .78, h * .5), (r * .96, h * .56), (r * 1.06, h * .34), (r * 1.08, -h * .12), (r * .98, -h * .42), (r * .74, -h * .5), (r * .7, -h * .3), (r * .7, h * .36), (r * .78, h * .5)], main, 26, bevel=.012)
        lathe([(r * 1.1, h * .1), (r * 1.13, h * .04), (r * 1.13, -h * .1), (r * 1.1, -h * .16), (r * 1.02, -h * .16), (r * 1.02, h * .1), (r * 1.1, h * .1)], second, 26)
        lathe([(0, h * .1), (r * .7, h * .1)], glow, 20)
        lathe([(r * .28, h * .02), (r * .26, h * .3), (r * .14, h * .42), (0, h * .44)], 'gun', 14)
        for i in range(6):
            with at(rz=i * 60):
                hull([(x, y, z) for y in (r * .2, r * .74) for x, z in ((-.03, h * .16), (.05, h * .3), (.07, h * .28), (-.01, h * .13))], 'dark', 0)
        lathe([(r * .66, -h * .3), (r * .72, -h * .72), (r * .62, -h * .74), (r * .5, -h * .5)], 'gun', 20, bevel=.01)
        lathe([(0, -h * .56), (r * .56, -h * .6)], glow, 18)
    fire(V(p) + V((0, 0, -h * .66)), (0, 0, -1), size or r * 1.25, parent)


def bracket(a, b, r=.1, main='dark'):
    """A short strong arm between two points, with a drum at both ends."""
    d = (V(b) - V(a)).length
    with aim(a, b):
        hull([(x * r * k, y * r * k, z) for z, k in ((0, 1.25), (d * .5, .8), (d, 1.15)) for x in (-1, 1) for y in (-.8, .8)], main, .015)
        for z in (0, d):
            cyl(0, 0, z, r * .95, r * 2.7, 'gun', 'x', .015, 14)


def ribs(surf, vs, mat='gun', w=.1, t=.07, a0=-math.pi, a1=math.pi, R=.5, lift=0.):
    """Straps round a body at the heights vs."""
    for v in vs:
        n = 14 if not S.lite else 9
        us = [R * (a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        plate(surf, [(u, v - w / 2) for u in us] + [(u, v + w / 2) for u in reversed(us)], t, mat, lift, .02, .16, back=False)


def visor(L=1.3, w=.62, h=.5, main='shell', second='tide', slitw=.62, drop=.0, glow='coolant', jaw=True):
    """An armoured sensor head with its neck at the origin, pointing to -Y: a wedge with a slit where a face would be."""
    hull([(x * w * .7, y, z) for x in (-1, 1) for y, z in ((.1, h * .5), (.1, -h * .5), (-L * .8, h * .1 - drop), (-L * .86, -h * .42 - drop))], 'dark', .03, 1)
    # brow plates over the slit, split down the middle
    for s in (-1, 1):
        hull([(s * x, y, z) for x, y, z in ((.02, .0, h * .74), (w * .62, .02, h * .56), (w * .9, -.2, h * .1), (w * .86, -L * .55, h * .02 - drop * .5), (.02, -L * .5, h * .56 - drop * .4), (.02, -L, h * .16 - drop), (w * .6, -L * .93, h * .05 - drop), (w * .8, -.2, h * -.02))], main, .025, 1)
        hull([(s * x, y, z) for x, y, z in ((w * .28, -.06, h * .74), (w * .5, -.08, h * .68), (w * .42, -L * .62, h * .5 - drop * .4), (w * .24, -L * .6, h * .56 - drop * .4), (w * .3, -.1, h * .4), (w * .4, -L * .6, h * .3 - drop * .4))], second, .015)
        hull([(s * x, y, z) for x, y, z in ((w * .55, .0, -h * .1), (w * .92, -.12, -h * .06), (w * .84, -L * .6, -h * .2 - drop), (w * .6, -L * .72, -h * .56 - drop), (w * .5, -.05, -h * .6))], main, .02)
        with at(s * w * .9, -L * .25, -h * .02, rz=s * 90):
            lamp(.16, .05)
    with at(0, -L * .87, -h * .12 - drop):
        slit(slitw * 1.5, .1, glow)
    for s in (-1, 1):  # the slit runs on round the corner
        with at(s * w * .77, -L * .72, -h * .1 - drop, rz=s * 82):
            slit(L * .22, .08, glow)
    if jaw:
        hull([(x * w * k, y, z) for x in (-1, 1) for y, z, k in ((-L * .3, -h * .52 - drop, .6), (-L * .84, -h * .34 - drop, .62), (-L * .8, -h * .74 - drop, .46), (-L * .35, -h * .9 - drop, .44))], main, .025, 1)


def leg(name, hip, knee, foot, r=.2, main='shell', bone='dark', toes=3, claw='steel', toe=.55, parent=None, meta=None, spur=True, mirror=True):
    """A leg in three nodes, and its mirror image. foot: the ankle. meta: where the toes start, if there is another bone below the ankle."""
    hip, knee, foot = V(hip), V(knee), V(foot)
    base = V(meta) if meta else V((foot.x, foot.y, 0))
    for side in ('L', 'R') if mirror else ('',):
        k = V((-1 if side == 'R' else 1, 1, 1))
        for i, (n, p) in enumerate((('thigh', hip), ('shin', knee), ('foot', foot))):
            node(n + name + side, [p[j] * k[j] for j in range(3)], (parent or S.node) if i == 0 else ('thigh', 'shin')[i - 1] + name + side, mirror=n + name + 'L' if side == 'R' else None)
    side = 'L' if mirror else ''
    L1, L2 = (knee - hip).length, (foot - knee).length
    ax = 'x'
    with part('thigh' + name + side):
        joint(*hip, r * 1.25, r * 2.3, ax, 'gun', 18)
        with aim(hip, knee):
            hull([(x * r, y * r, z) for z, a, b in ((r * .4, .95, 1.), (L1 * .4, 1.0, 1.25), (L1 * .92, .6, .7)) for x, y in ((-a, -b), (a, -b), (-a, b), (a, b))], bone, .03, 1)
            hull([(x * r, -y * r, z) for z, a, y0, y1 in ((r * .2, .8, .9, 1.45), (L1 * .42, 1.15, 1.1, 1.75), (L1 * .8, .75, .7, 1.15)) for x in (-a, a) for y in (y0, y1)], main, .03, 1)
        piston(hip + V((0, r * 1.1, -r * .3)), knee + (hip - knee).normalized() * L1 * .16 + V((0, r * .7, 0)), r * .26)
    with part('shin' + name + side):
        joint(*knee, r * .95, r * 1.9, ax, 'steel', 16)
        with aim(knee, foot):
            hull([(x * r, y * r, z) for z, a in ((0, .62), (L2 * .45, .7), (L2, .46)) for x in (-a, a) for y in (-a, a)], bone, .02, 1)
            hull([(x * r, -y * r, z) for z, a, y0, y1 in ((r * .5, .66, .6, 1.05), (L2 * .35, .85, .6, 1.3), (L2 * .86, .5, .4, .72)) for x in (-a, a) for y in (y0, y1)], main, .02, 1)
            with at(0, -r * 1.24, L2 * .38):
                rect(0, 0, 0, r * .5, r * .9, .04, 'lamp', 0)
    with part('foot' + name + side):
        joint(*foot, r * .7, r * 1.5, ax, 'gun', 14)
        if meta:
            with aim(foot, base):
                d = (base - foot).length
                hull([(x * r, y * r, z) for z, a in ((0, .5), (d * .5, .42), (d, .55)) for x in (-a, a) for y in (-a, a)], bone, .02, 1)
                hull([(x * r, -y * r, z) for z, a, y0, y1 in ((d * .15, .5, .4, .72), (d * .5, .6, .4, .85), (d * .85, .4, .4, .6)) for x in (-a, a) for y in (y0, y1)], main, .015)
        else:
            hull([(foot.x + x * r, foot.y + y * r, z) for x in (-1, 1) for y, z in ((-.9, r * .25), (.9, r * .25), (-.7, foot.z * .7), (.7, foot.z * .7))], bone, .02)
        c = V((base.x, base.y, r * .42))
        for i in range(toes):
            a = math.radians((i - (toes - 1) / 2) * (38 if toes > 2 else 30))
            d = V((math.sin(a), -math.cos(a), 0))
            m = c + d * toe * .5 + V((0, 0, r * .14))
            bracket(c, m, r * .34, bone)
            taper([m - d * r * .1, m + d * toe * .3 + V((0, 0, r * .08)), m + d * toe * .75 - V((0, 0, c.z * .95))], r * .34, r * .05, claw, 8, .1)
        if spur:
            taper([c, c + V((0, toe * .4, 0)), c + V((0, toe * .7, -c.z * .8))], r * .3, r * .06, claw, 8, .1)


def feather(a, b, out, w, mat, tip=None, t=.07, bend=.03):
    """One blade of a wing or a tail, from a to b, with a lit or painted tip."""
    a, b = V(a), V(b)
    shard(a, b, out, w, t, mat, bend=bend, belly=.42, base=.55, bolts=0, bevel=.01, panel=0, hip=.8)
    if tip:
        with aim(a, b, up=out):
            L = (b - a).length
            hull([(x * w, -bend * 4 * u * (1 - u) * L - t * k, u * L) for u, x in ((.62, .92), (.8, .8), (.985, .1)) for k in (.1, -.1) for x in (x, x + .14)], tip, 0)


def quills(root, tips, out, w, mats, tip=None, t=.07, bend=.03):
    """A fan of blades from points along a bone. root, tips: lists of places."""
    for i, (a, b) in enumerate(zip(root, tips)):
        feather(a, b, out, w if not hasattr(w, '__len__') else w[i], mats[i % len(mats)] if not isinstance(mats, str) else mats, tip, t, bend)


def fill(lo, hi, n, seed=0, size=(.1, .32)):
    """Machinery between the plates."""
    from hs import greeble
    greeble(lo, hi, n if not S.lite else max(4, round(n * .7)), seed, ('frame', 'dark', 'gun', 'frame'), size)


def flex(pts, r=.09, mat='rubber', collar='gun'):
    """A ribbed hose in machined collars."""
    tube(pts, r, mat, 10, rib=.16)
    for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        with aim(p, q):
            lathe([(r * 1.15, -r * .4), (r * 1.55, -r * .2), (r * 1.55, r * 1.1), (r * 1.15, r * 1.5)], collar, 12, bevel=.008)


def chain(pts, r0, r1, mat, n, joint_='gun', skip=.5):
    """A tail or an arm of armoured rings that get thinner."""
    from hs import curve
    q = curve(pts, .05)
    m = len(q) - 1
    tube(pts, r1 * .7, 'rubber', 8)
    for i in range(n):
        a, b = q[round(m * i / n)], q[min(m, round(m * (i + .82) / n))]
        r = r0 + (r1 - r0) * i / max(1, n - 1)
        L = (b - a).length
        with aim(a, b, up=(1, 0, 0)):  # a tail never runs sideways
            lathe([(r * .7, 0), (r, L * .15), (r * 1.04, L * .5), (r * .86, L * .95), (r * .6, L)], mat, 14, bevel=.01)
            lathe([(r * .55, -L * .12), (r * .78, -L * .06), (r * .78, L * .08), (r * .55, L * .12)], joint_, 12)


def body(pts, r, mat, seg=20, step=.1, side=(1, 0, 0), attrs=None):
    """A solid with round ends along a path that bends in one plane. r(u, a): its radius at u, from 0 to 1, and angle a: 0 at `side`, 90 degrees on top."""
    import bmesh
    from hs import curve, emit
    q = curve([V(p) for p in pts], step * (1.7 if S.lite else 1))
    seg = max(8, round(seg * .7)) if S.lite else seg
    x, bm, rings, n = V(side).normalized(), bmesh.new(), [], len(q)
    for i, p in enumerate(q):
        t = (q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized()
        y = x.cross(t).normalized()
        if y.z < -.01 or (abs(y.z) <= .01 and y.y > 0):
            y = -y
        u = i / (n - 1)
        rings.append([bm.verts.new(p + (x * math.cos(a) + y * math.sin(a)) * r(u, a)) for a in (TAU * j / seg for j in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            bm.faces.new((a[j], a[k], b[k], b[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, mat)
    return q


def swell(*knots):
    """A smooth radius for body() through (u, r) pairs."""
    from curved import spline
    f = spline(knots)
    return lambda u, a=0: max(.004, f(u))


def jet(p, r=.26, d=(0, 0, -1), glow='coolant', main='gun', size=None, parent=None, name='fire'):
    """A flat thruster at p, blowing along d."""
    p, d = V(p), V(d).normalized()
    with aim(p, p + d):
        lathe([(r * .7, -r * .7), (r * 1.0, -r * .55), (r * 1.08, -r * .1), (r * 1.2, 0), (r * 1.2, r * .3), (r * .95, r * .42), (r * .8, r * .42), (r * .74, r * .1)], main, 20, bevel=.012)
        lathe([(0, r * .3), (r * .5, r * .34), (r * .78, r * .44)], glow, 18)
    if name == 'fire':
        fire(p + d * r * .45, d, size or r * 1.3, parent)
    else:
        torch(p + d * r * .45, d, size or r * 1.3, parent)


def torch(p, d=(0, 0, 1), size=.4, parent=None):
    """An open flame."""
    S.torches += 1
    mark('torch%d' % S.torches, p, d, parent, size)


def pane(outline, t, mat, at_=(0, 0, 0), rx=0, ry=0, rz=0, veins=(), rib=None, r=.04):
    """A thin wing in its own plane: x runs outwards, z across. veins: lines on it. rib: a strut along these points of its edge."""
    with at(*at_, rx=rx, ry=ry, rz=rz):
        slab(outline, t, mat, c=t * .5, bevel=0, y=t / 2)
        for v in veins:
            tube([(a, 0, b) for a, b in v], r * .55, 'dark', 6)
        if rib:
            taper([(a, 0, b) for a, b in rib], r * 1.8, r * .8, 'gun', 8, .14)


def rib_lamps(pts, w=.16):
    for p, rz in pts:
        with at(*p, rz=rz):
            lamp(w, .06)


def turn(a, r, z=0.):
    """A point on a circle: a in degrees, 0 in front and 90 on its left."""
    return V((r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)), z))
