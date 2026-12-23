"""What the Ration Hare ties together with Trussing Cord: a drill on a drill, shears, a thieving ladle, two arms that come back, and a cannon in thorns.

Same rules as in melee.py: they point along -Y with the grip at the origin, edge down, and look finished from both sides.
Every one is made of two others, so nothing matches: olive next to sand, foil over cracks, and cord round every joint.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, cyl, emit, hose, hull, lathe, loft, part, piston, slab, strap, stripes, tube
from curved import spline
from ember import thrust
from galley import scoop
from guns import mount
from melee import O, P, blade, both, cheek, grip, hoop, lit, pommel, ring, sleeve, teeth
from organic import blackberry, blob, bramble, leaf, taper, thorn
from sushi import lampbar, pipe
from tissue import fibres, ration
import bmesh
import math
import random

TAU = math.tau


# ------------------------------------------------------------------ cord
def lashing(c, d, w, h, n=5, r=.045, mat='rope', knot=None):
    """Turns of cord round something. c: the middle, d: the way it runs; w: half width across x, h: half height."""
    c, d = V(c), V(d).normalized()
    x = V((1, 0, 0))
    up = d.cross(x).normalized()
    m = 14 if S.lite else 22
    for i in range(n):
        o = c + d * (i - (n - 1) / 2) * r * 1.95
        lean = d * r * .9
        e = .72  # between an oval and a box, so that it lies on flat cheeks
        q = [o + x * w * math.copysign(abs(math.cos(a)) ** e, math.cos(a)) + up * h * math.copysign(abs(math.sin(a)) ** e, math.sin(a)) + lean * math.sin(a) * (1 if i % 2 else -1) * .3 for a in (TAU * k / m for k in range(m + 1))]
        tube(q, r, mat, 6, .16, straight=True)
    if knot is not None:
        for s in (-1, 1):
            p = c + x * s * (w + r * .6)
            blob(p, r * 2.1, mat, (.8, 1, 1), .15, 3, 2)
            for k in (-1, 1):
                taper([p, p + x * s * r * 1.6 + d * k * r * 3 - up * r * 2 * knot, p + x * s * r + d * k * r * 4.4 - up * r * 7 * knot], r * .85, r * .6, mat, 6, .08)


def bit_ring(f, r, mat='signal', n=10):
    """The coupling between two stages of a drill."""
    lathe([(r * .7, f - .2), (r, f - .16), (r * 1.06, f - .02), (r * .92, f + .06), (r * .6, f + .16)], mat, 26, 'y', .015)
    hoop([(r * .9, f - .13), (r * 1.13, f - .11), (r * 1.13, f - .05), (r * .9, f - .03)], 'gun', 26)
    for i in range(n):
        a = TAU * i / n
        bolt(r * .86 * math.cos(a), -(f + .05), r * .86 * math.sin(a), .035)


# ------------------------------------------------------------------ very long drill
def longdrill():
    """Very long drill: two drills, one behind the other, on a sleeve patched to take the strain."""
    sleeve('olive', 'sand', 'beam', .92, 2.5, 'signal')
    thrust('gun', 14)
    for i, a in enumerate((45, 135, 225, 315)):  # dried meat braces the gearbox
        d = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
        fibres([d * 1.0 + P(0, -.95, 0), d * 1.2 + P(0, -.2, 0), d * 1.24 + P(0, .6, 0), d * 1.06 + P(0, 1.36, 0)], .2, .16, d, 3 + i, 9)
        for f, r in ((-.86, 1.04), (1.26, 1.12)):
            with aim(d * r + P(0, f - .1, 0), d * r + P(0, f + .12, 0), d):
                lathe([(.08, -.08), (.23, -.05), (.23, .15), (.16, .2)], 'gun', 16, bevel=.015)
    for fr, s in both(1.02, .15, 0):  # pressed grain over the cracks in the paint
        with fr:
            ration([(-.44, -.34), (.4, -.38), (.46, .3), (-.38, .36)], .1, seed=5 + s)
            for x, z in ((-.36, -.27), (.33, -.3), (.37, .24), (-.31, .28)):
                bolt(x, -.11, z, .05)
    with at(0, .2, 1.02), at(rx=-90):
        stripes([(-.4, -.16), (.4, -.16), (.4, .16), (-.4, .16)], .03)
    for s in (-1, 1):
        hose([(s * .34, .95, -.98), (s * .5, .1, -1.26), (s * .4, -1.2, -1.02)], .085, 'signal' if s > 0 else 'rubber', 'dark', 1)
    lashing(P(0, -.72, 0), (0, -1, 0), 1.03, 1.03, 4, .05)


def auger(f0, L, r0, r1, n, turns, mat, tooth):
    """A stretch of drill that ends in the next one, not in a point."""
    steps, seg, bm, rings = (22, 24, bmesh.new(), []) if S.lite else (34, 32, bmesh.new(), [])
    for k in range(steps + 1):
        t = k / steps
        R, ring_ = r0 + (r1 - r0) * t, []
        for j in range(seg):
            a = TAU * j / seg
            q = R * (.6 + .46 * (.5 + .5 * math.cos(n * (a - TAU * turns * t))) ** 2.6)
            ring_.append(bm.verts.new((q * math.cos(a), -(f0 + t * L), q * math.sin(a))))
        rings.append(ring_)
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, mat)
    for i in range(n * 2):  # cutters set into the flutes
        t = .12 + .8 * i / (n * 2)
        a, R = TAU * (turns * t + (i % n) / n), r0 + (r1 - r0) * t
        with at(ry=-math.degrees(a) + 90), at(0, -(f0 + t * L), R * .98, rx=6):
            hull([(-.07, .13, -.06), (.07, .13, -.06), (-.07, .13, .07), (.07, .13, .07), (0, -.2, .07), (-.05, -.08, -.06), (.05, -.08, -.06)], tooth, .01)


def longbit():
    auger(2.1, 1.9, .84, .72, 3, .85, 'gun', 'steel')
    bit_ring(4.05, .66)
    auger(4.2, 1.75, .54, .46, 3, 1.05, 'steel', 'gun')
    lashing(P(0, 4.42, 0), (0, -1, 0), .6, .6, 4, .04)
    bit_ring(6.0, .45, 'olive', 8)
    auger(6.14, 1.75, .4, .07, 3, 1.3, 'gun', 'steel')
    lathe([(.09, 7.8), (.075, 8.0), (.03, 8.2), (0, 8.26)], 'steel', 12, 'y')


# ------------------------------------------------------------------ kitchen shears
def shears():
    """Kitchen shears: two blades that never belonged together, with dried meat to pull them shut."""
    grip(.85, .5, 'rubber')
    pommel(.85, .22, 'olive', 'beam')
    pv = 1.62  # the pivot
    for m, main, x in ((1, 'olive', .075), (-1, 'sand', -.075)):
        with at(ry=0 if m > 0 else 180):  # each half is built the same way up; the other one is turned over
            k = x * m
            loop = [P(k, 1.5, -.2), P(k, 1.06, .22), P(k, .62, .62), P(k, .0, .96), P(k, -.62, 1.02), P(k, -1.06, .78), P(k, -1.0, .46), P(k, -.5, .38), P(k, .2, .4), P(k, .7, .42)]
            tube(loop[:7], .15, main, 12, .1)
            tube([loop[6], *loop[7:]], .1, 'gun', 10, .1)
            tube([P(k, .5, .5), P(k, .0, .76), P(k, -.5, .82), P(k, -.84, .68)], .11, 'rubber', 10, .1)
            for f, z, a in ((.3, .83, 34), (-.62, 1.02, -4)):
                with at(k, -f, z, rx=a):
                    lashing((0, 0, 0), (0, -1, 0), .19, .19, 3, .042)
            for i in range(4):  # the nutcracker
                hull([(k + e, -(.86 + i * .13 + q), .3 - i * .115 + h) for e in (-.07, .07) for q, h in ((-.05, .05), (.06, 0), (0, -.12))], 'steel', .01)
            # the blade itself opens downwards from its pivot
            with at(0, -pv, 0, rx=-11):
                top, low = spline([(0, .34), (.25, .5), (.6, .44), (.88, .24), (1, .05)]), spline([(0, -.3), (.3, -.06), (.7, 0), (1, -.02)])
                with at(k, 0, 0):
                    blade(top, low, -.36, 4.0, .085, 'blade' if m > 0 else 'steel', .34, 20)
                    cheek([(-.3, -.22), (.35, -.12), (1.25, .12), (1.36, .3), (.9, .42), (-.24, .28)], .085, .045, main, .03, bolts=((1.12, .24), (.78, .3)))
                    if m > 0:
                        teeth(low, -.36, 4.0, [.36 + .05 * i for i in range(11)], .075, .05, 'blade', -1)
                    else:  # a crack closed with foil
                        for s in (-1, 1):
                            with at(s * .085, -2.35, .24, rz=90 * s):
                                slab([(-.24, -.17), (.05, -.22), (.27, -.1), (.2, .18), (-.1, .13), (-.26, .16)], .025, 'foil', .01, .004)
                    for s in (-1, 1):
                        tube([P(s * .088, f, z) for f, z in ((1.5, .34), (2.3, .33), (3.0, .22))], .02, 'gun', 5)
    for f, h in ((.62, .5), (-.8, .92)):  # crossbars from the grip to both loops
        loft([O(.1, h, .05, f - .09), O(.13, h, .06, f - .04), O(.13, h, .06, f + .04), O(.1, h, .05, f + .09)], 'gun', .014, 0)
        for fr, _ in both(.13, f, 0):
            with fr:
                for z in (-h * .72, h * .72):
                    bolt(0, -.01, z, .05)
    loft([O(.12, .17, .05, .6), O(.17, .24, .07, .8), O(.17, .2, .06, 1.3)], 'dark', .018, 1, trim='gun')
    for s in (-1, 1):  # muscles that cross over the pivot
        for m in (-1, 1):
            p = [P(s * .16, .3, m * .8), P(s * .34, .95, m * .52), P(s * .36, 1.6, m * .06 + .02 * s), P(s * .3, 2.35, -m * .3)]
            fibres(p, .12, .1, (s, 0, 0), 4 + s + 3 * m, 7)
            for a, b in ((p[0], p[1]), (p[3], p[2])):
                d = (b - a).normalized()
                with aim(a - d * .05, a + d, (s, 0, 0)):
                    lathe([(.05, -.05), (.14, -.03), (.14, .1), (.1, .14)], 'gun', 12, bevel=.012)
    for fr, _ in both(.2, pv, 0):
        with fr, at(rx=90):
            lathe([(.44, 0), (.46, .2), (.4, .28), (.3, .3)], 'signal', 26, bevel=.014)
            lathe([(.3, .24), (.26, .34), (0, .36)], 'gun', 6)
            lathe([(.1, .34), (.09, .4), (0, .41)], 'beam', 12)


# ------------------------------------------------------------------ magpie ladle
def plume(a, b, face, w, mat, tip='enamel'):
    """A feather cut from sheet steel: dark vane, pale tip, a rib down the middle."""
    a, b, n = V(a), V(b), V(face).normalized()
    d = b - a
    L = d.length
    d.normalize()
    n = (n - d * n.dot(d)).normalized()
    s = d.cross(n)
    for u0, u1, m, lift in ((0, .8, mat, 0), (.66, 1, tip, -.012)):
        out = []
        for i in range(7):
            u = u0 + (u1 - u0) * i / 6
            out.append((u, w * max(.05, math.sin(math.pi * min(1, .12 + u * .84)) ** .7) * (1 - .3 * u)))
        rim = [a + d * L * u + s * h for u, h in out] + [a + d * L * (u + .02) - s * h * .8 for u, h in reversed(out)]
        hull([p + n * (k + lift) for p in rim for k in (-.014, .014)], m, .004)
    tube([a - d * .06 + n * .02, a.lerp(b, .5) + n * .03, a.lerp(b, .94) + n * .02], .022, 'steel', 6)


def magpieladle():
    """Magpie ladle: whatever shines ends up in the bowl. Steel feathers trail from its neck."""
    R, (f, z) = scoop('butter', 'olive', 'sand')
    for s in (-1, 1):
        for i, (f0, z0, dz, L, m) in enumerate(((3.5, .3, 1.02, 1.55, 'soot'), (3.36, .2, .62, 1.85, 'navy'), (3.2, .08, .06, 2.0, 'soot'), (3.06, -.04, -.5, 1.8, 'navy'), (2.92, -.1, -.92, 1.45, 'soot'))):
            plume(P(s * (.17 + .02 * i), f0, z0), P(s * (.3 + .03 * i), f0 - L, z0 + dz), (s, .25, 0), .27, m)
        lashing(P(0, 3.02, .02), (0, -1, 0), .25, .3, 4, .045, knot=1) if s > 0 else None
    # the haul: a cog, coins, a ring, a spoon, a nut
    top = z + .24
    with at(-.3, -(f + .3), top + .2, rx=62, ry=-14):
        lathe([(.12, -.05), (.3, -.05), (.3, .05), (.12, .05), (.12, -.05)], 'ochre', 20, bevel=.01)
        for i in range(9):
            with at(rz=40 * i):
                box(0, .33, 0, .1, .12, .09, 'ochre', .01)
    blob(P(0, f, z + .06), .74, 'butter', (1, 1, .3), .12, 3, 3)
    for i, (x, y, h, a, b) in enumerate(((.3, .3, .06, 20, 8), (.42, .06, .1, -14, 22), (.18, -.4, .12, 58, -18), (-.44, -.24, .08, -16, -10), (.02, -.08, .2, 70, 14), (-.12, -.5, .1, 30, 0), (.5, -.3, .06, 0, 30))):
        with at(x, -(f + y), top + h, rx=a, ry=b):
            lathe([(0, -.03), (.15, -.03), (.165, 0), (.15, .03), (.11, .022), (0, .022)], 'ochre' if i % 3 else 'foil', 18, bevel=.006)
    with at(.16, -(f + .62), top + .16, rx=-24, rz=30):
        lathe([(.13, 0), (.17, .03), (.2, 0), (.17, -.03), (.13, 0)], 'foil', 20)
        blob((0, .2, .02), .09, 'juice', (1, 1, .8), sub=2)
    tube([P(-.1, f - .3, top), P(-.02, f - .5, top + .5), P(.1, f - .62, top + .95)], .045, 'foil', 8)  # a spoon, standing in it
    with at(.11, -(f - .66), top + 1.12, rx=100):
        blob((0, 0, 0), .16, 'foil', (.8, 1.25, .35), sub=3)
    blob(P(-.5, f + .02, top + .12), .12, 'beam', (1, 1, .9), sub=2)
    # a beak where other ladles have a lip
    with at(0, -(f + R * 1.0), z + .12):
        hull([(x, y, h) for x, y, h in ((-.3, .1, .12), (.3, .1, .12), (-.3, .1, -.02), (.3, .1, -.02), (0, -.62, .02), (0, -.2, .24), (0, .1, .26))], 'soot', .015)
        hull([(x, y, h) for x, y, h in ((-.25, .1, -.05), (.25, .1, -.05), (-.2, .1, -.17), (.2, .1, -.17), (0, -.46, -.05))], 'gun', .012)
        for s in (-1, 1):
            with at(s * .2, .02, .17, rz=s * 32):
                lathe([(.09, -.03), (.09, .03), (0, .05)], 'beam', 12)
    for s in (-1, 1):  # sinew along the pole
        fibres([P(s * .13, 1.36, .02), P(s * .21, 1.8, .03), P(s * .15, 2.3, 0)], .1, .08, (s, 0, 0), 8 + s, 7)
    lashing(P(0, 1.42, 0), (0, -1, 0), .2, .2, 4, .042)


# ------------------------------------------------------------------ the two that come back
F0, C, R = -.75, 2.55, .95  # where the grip starts, how far forwards the bend is, and how tight
ARM = C - F0
LEN = (C - R - F0) + R * math.pi / 2 + (ARM - R)


def crook(s):
    """The line a returning arm follows: forwards, then straight down. Place, direction and outward side at distance s from the end of the grip, as (forwards, up)."""
    a = C - R - F0
    if s < a:
        return (F0 + s, 0), (1, 0), (0, 1)
    if s < a + R * math.pi / 2:
        t = (s - a) / R
        return (C - R + R * math.sin(t), -R + R * math.cos(t)), (math.cos(t), -math.sin(t)), (math.sin(t), math.cos(t))
    return (C, -R - (s - a - R * math.pi / 2)), (0, -1), (1, 0)


def spot(s, x=0., o=0.):
    """A place beside that line. o: how far out."""
    (f, z), _, (nf, nz) = crook(s)
    return P(x, f + nf * o, z + nz * o)


def heading(s):
    _, (f, z), _ = crook(s)
    return P(0, f, z)


def bent(out, inn, s0, s1, t, mat, edge=.36, n=26, thin=.4, inner=False):
    """A blade along the bend. out, inn: how far it reaches either way, for 0 to 1; its edge is on the outside, or on the inside as well."""
    rings = []
    for i in range(n + 1):
        u = i / n
        s, a, b = s0 + (s1 - s0) * u, out(u), inn(u)
        b, k = min(b, a - .03), t * (1 - u * thin)
        e = a - (a - b) * edge
        rings.append([spot(s, 0, a), spot(s, -k, e), spot(s, -k * (.25 if inner else 1), b), spot(s, k * (.25 if inner else 1), b), spot(s, k, e)])
    loft(rings, mat, .007)


def returnrib():
    """Returning rib: a rib as long as an arm, with a steel edge let into its back. Thrown, it finds its way home."""
    grip(.8, .5, 'leather')
    for f in (-.62, .56):
        lashing(P(0, f, 0), (0, -1, 0), .2, .2, 4, .045)
    n = 26  # the bone: flat, with a ridge, thicker at the bend
    prof, rings = spline([(0, .26), (.12, .2), (.45, .32), (.6, .34), (.86, .26), (1, .36)]), []
    for i in range(n + 1):
        u = i / n
        s, w = 1.05 + (LEN - 1.05) * u, prof(u)
        x = .15 + .05 * math.sin(math.pi * u)
        rings.append([spot(s, x * math.cos(a) * (1 + .06 * math.sin(s * 9 + a)), w * math.sin(a) - .06) for a in (TAU * k / 14 for k in range(14))])
    loft(rings, 'bone', .012)
    for s, r, k in ((1.02, .27, 1), (LEN + .02, .26, 1)):  # knuckles
        for q in (-1, 1):
            blob(spot(s, 0, q * r * .72 - .06), r, 'bone', (.82, 1, 1), .1, 3 + q, 3)
    edge = spline([(0, .2), (.12, .46), (.5, .62), (.86, .5), (1, .22)])
    bent(edge, lambda u: .12, 1.55, LEN - .16, .06, 'blade', .5, 30)
    for i in range(7):  # it has been in a fight or two
        s = 2.0 + i * .46
        with at(*spot(s, 0, edge((s - 1.55) / (LEN - 1.71)) - .03)):
            hull([(x, *(spot(s, 0, .0) * 0 + heading(s) * d + (spot(s, 0, 1) - spot(s, 0, 0)) * o)[1:]) for x in (-.03, .03) for d, o in ((-.12, -.05), (.12, -.05), (.03, .13))], 'steel', .006)
    # dried meat still on it, on the inside of the bend
    fibres([spot(s, 0, -.36 - .1 * math.sin(math.pi * (s - 1.5) / 3.2)) for s in (1.45, 2.0, 2.6, 3.2, 3.8, 4.5)], .17, .2, lambda p: V((1, 0, 0)), 5, 12, frayed=7)
    for s in (-1, 1):
        fibres([spot(q, s * .17, -.16) for q in (1.5, 2.1, 2.8, 3.5, 4.2)], .13, .08, (s, 0, 0), 9 + s, 7)
        for q, m in ((2.35, 'olive'), (3.55, 'sand')):  # plates that hold edge and bone together
            with aim(spot(q, s * .2, .06), spot(q, s * .2, .06) + heading(q), (s, 0, 0)):
                slab([(-.32, -.26), (.32, -.26), (.36, .1), (.2, .3), (-.2, .3), (-.36, .1)], .06, m, .04, .014, 0)
                for x in (-.22, .22):
                    bolt(x, -.06, -.12, .045)
    for q in (1.62, 2.98, 4.36):
        lashing(spot(q, 0, -.06), heading(q), .25, .44, 5, .046, knot=1 if q < 2 else None)
    for k, m in ((-.19, 1), (0, 1.25), (.19, 1)):  # the fork it used to be
        o = spot(LEN + .14, 0, k - .05)
        d = heading(LEN)
        taper([o, o + d * .28 * m, o + d * .55 * m], .062, .012, 'steel', 8, .08)


def returnshiv():
    """Returning shiv: two blades on one elbow, with vents to turn it round in the air."""
    grip(.8, .5, 'cable')
    pommel(.8, .22, 'olive', 'beam')
    loft([O(.16, .24, .06, .46), O(.23, .34, .09, .6), O(.23, .36, .09, .95), O(.15, .3, .06, 1.1)], 'dark', .02, 1, trim='gun')
    out, inn = spline([(0, .3), (.2, .44), (.46, .64), (.6, .5), (.8, .34), (.93, .3), (1, .3)]), spline([(0, -.3), (.2, -.28), (.45, -.3), (.62, -.32), (.8, -.24), (.93, .02), (1, .24)])
    s0, s1 = 1.75, LEN + .75
    bent(out, inn, s0, s1, .085, 'blade', .34, 36, .5)
    q = lambda s: (s - s0) / (s1 - s0)
    for s in (-1, 1):
        for a, b in ((2.0, 2.5), (3.75, 4.1), (4.5, 4.8)):  # light let into the fuller
            tube([spot(a + (b - a) * i / 5, s * .082 * (1 - .5 * q(a)), .02) for i in range(6)], .032, 'beam', 7)
        tube([spot(1.95 + i * .19, s * .083 * (1 - .45 * q(1.95 + i * .19)), out(q(1.95 + i * .19)) * .42) for i in range(17)], .016, 'gun', 5)
        for a, b, m in ((2.52, 3.62, 'olive'),):  # armour on the elbow
            n = 7
            hi, lo = [spot(a + (b - a) * i / n, 0, .4 - .1 * abs(2 * i / n - 1)) for i in range(n + 1)], [spot(a + (b - a) * i / n, 0, -.3 + .06 * abs(2 * i / n - 1)) for i in range(n + 1)]
            for i in range(n):
                hull([p + V((s * x, 0, 0)) for p in (hi[i], hi[i + 1], lo[i], lo[i + 1]) for x in (.06, .15)], m if i not in (1, 5) else 'sand', .008)
            for i in (0, n):
                for h in (hi[i], lo[i]):
                    k = h.lerp(spot((a + b) / 2, 0, 0), .16)
                    bolt(k.x + s * .15, k.y, k.z, .05)
            c = spot((a + b) / 2, s * .15, .03)
            with at(*c, rz=90 * s), at(rx=90):
                lathe([(.24, 0), (.25, .07), (.18, .1)], 'signal', 24, bevel=.01)
                lathe([(.17, .06), (.13, .1), (0, .11)], 'beam', 20)
        cheek([(.66, -.24), (1.0, -.28), (1.12, 0), (1.0, .28), (.66, .24)], .23, .05, 'sand', .03, bolts=((.76, -.12), (.76, .12))) if s > 0 else None
    for s, k in ((2.62, .9), (3.07, 1.1), (3.52, .9)):  # vents along the outside of the bend
        d = (spot(s, 0, 1) - spot(s, 0, 0)).normalized()
        with aim(spot(s, 0, out(q(s)) - .14), spot(s, 0, out(q(s)) + .3), (1, 0, 0)):
            lathe([(.1, 0), (.13, .05), (.12, .2 * k), (.17, .34 * k), (.17, .38 * k), (.11, .38 * k), (.09, .2 * k)], 'gun', 14, bevel=.01)
            lathe([(0, .3 * k), (.12, .3 * k)], 'beam', 12)
    fibres([spot(s, 0, -.34 - .13 * math.sin(math.pi * (s - 1.7) / 2.7)) for s in (1.62, 2.1, 2.6, 3.1, 3.6, 4.1, 4.4)], .13, .15, lambda p: V((1, 0, 0)), 7, 10)
    for q_ in (1.72, 4.34):
        lashing(spot(q_, 0, -.04), heading(q_), .15, .42 if q_ < 2 else .44, 5, .044, knot=1 if q_ < 2 else None)
    for s in (-1, 1):
        with at(*spot(1.42, s * .16, 0), rz=90 * s):
            slab([(-.24, -.2), (.2, -.24), (.26, .16), (-.2, .22)], .03, 'foil', .01, .005)
    tube([P(0, .95, .32), P(0, 1.3, .4), spot(2.05, 0, .44)], .045, 'signal', 8)


# ------------------------------------------------------------------ blackthorn cannon
def thorncannon():
    """Blackthorn cannon: a field gun left standing in a hedge until the hedge took it over."""
    mount('olive')
    loft([O(.56, .54, .17, -1.8, z=.05), O(.76, .7, .21, -1.5, z=.05), O(.8, .74, .21, .8, z=.05), O(.62, .58, .18, 1.1, z=.05)], 'dark', .04, 2, trim='gun')
    cheek([(-1.55, -.42), (.3, -.56), (.95, -.1), (.8, .5), (.2, .68), (-1.3, .6)], .8, .18, 'olive', .08, .024, 2, bolts=((-1.32, -.22), (-1.32, .4), (.5, .4)))
    for fr, s in both(.99, -.5, .06):
        with fr:
            ration([(-.5, -.26), (.36, -.3), (.42, .22), (-.44, .28)], .1, seed=11 + s)
            for x, z in ((-.42, -.2), (.29, -.22), (.33, .16), (-.36, .21)):
                bolt(x, -.11, z, .05)
    # a drum of sloes feeds it
    with at(0, .78, .92):
        for f in (-.62, .62):
            hoop([(.44, f - .09), (.62, f - .07), (.62, f + .07), (.44, f + .09)], 'sand', 26, .015)
        lathe([(.12, -.72), (.12, .72)], 'gun', 12, 'y')
        for i in range(7):
            a = TAU * i / 7
            for j, f in enumerate((-.36, 0, .36)):
                blackberry(P(.36 * math.cos(a + j * .4), f, .36 * math.sin(a + j * .4)), (.19, .19, .19), 14, i * 3 + j)
        for a in (30, 90, 150, 210, 330):
            q = math.radians(a)
            tube([P(.58 * math.cos(q), -.62, .58 * math.sin(q)), P(.58 * math.cos(q), .62, .58 * math.sin(q))], .045, 'gun', 8, straight=True)
        for f in (-.78, .74):
            lathe([(0, f - .05), (.2, f - .05), (.22, f), (.16, f + .06), (0, f + .06)], 'signal', 6, 'y', .012)
    box(0, .78, .36, 1.0, 1.3, .16, 'dark', .02, 1)
    with part('barrel'):
        z = .06
        loft([O(.46, .46, .15, .95, z=z), O(.52, .52, .16, 1.08, z=z), O(.48, .48, .15, 2.3, z=z), O(.4, .4, .12, 2.5, z=z)], 'dark', .025, 1, trim='gun')
        with at(0, 0, z):
            lathe([(.36, 2.4), (.33, 4.7)], 'gun', 28, 'y')
            for f, m in ((2.72, 'sand'), (3.4, 'gun'), (4.08, 'sand')):
                ring(f, .43, m, .17, 26)
            lathe([(.34, 4.55), (.46, 4.66), (.6, 5.1), (.68, 5.5), (.68, 5.66), (.56, 5.66), (.5, 5.4), (.4, 5.1)], 'olive', 32, 'y', .015)
            hoop([(.6, 5.44), (.76, 5.47), (.76, 5.6), (.6, 5.63)], 'signal', 32)
            lathe([(.42, 5.2), (.24, 5.02), (0, 5.0)], 'juice', 24, 'y')
        cheek([(1.25, -.2), (2.2, -.16), (2.36, .06), (2.2, .28), (1.25, .32)], .5, .07, 'sand', .035, panel=1, bolts=((1.36, .06), (2.12, .06)))
        rnd = random.Random(8)
        for k in range(3):  # three runners wind their way to the muzzle
            r = lambda f: (.62 if f < 2.4 else .5 + .16 * max(0, (f - 4.4) / 1.2))
            pts = [P(r(f) * math.cos(a), f, z + r(f) * math.sin(a)) for f, a in ((.7 + 4.75 * i / 26, k * TAU / 3 + .9 + i * .27) for i in range(27))]
            bramble(pts, .1, .055, 14 if not S.lite else 11, k * 7 + 1, .5)
        for i in range(9):  # a crown of thorns round the mouth
            a = TAU * i / 9 + .2
            d = V((math.cos(a), 0, math.sin(a)))
            thorn(P(0, 5.36, z) + d * .66, d * .55 + P(0, .85, 0), .78 if i % 2 else .56, .09, d * .3)
        for i, (f, a) in enumerate(((1.6, 60), (2.55, 200), (3.1, 20), (3.75, 120), (4.4, -40), (3.3, -70), (2.1, 130))):  # sloes and leaves
            d = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
            c = P(0, f, z) + d * (.66 if f < 2.4 else .56)
            blackberry(c, (.17, .17, .17), 16, 30 + i)
            for t in (-1, 1):
                leaf(c, c + d * .3 + P(0, .42 * t, 0) + V((0, 0, .1)), d, .52, i * 2 + t, mat='leaf')
        for f in (1.12, 2.44):
            lashing(P(0, f, z), (0, -1, 0), .55, .55, 4, .055)
    for s in (-1, 1):  # dried meat takes the recoil
        p = [P(s * .6, -.2, -.46), P(s * .82, .5, -.56), P(s * .74, 1.3, -.5), P(s * .5, 2.0, -.32)]
        fibres(p, .17, .14, (s, 0, -.6), 6 + s, 9)
        for a, b in ((p[0], p[1]), (p[3], p[2])):
            d = (b - a).normalized()
            with aim(a - d * .08, a + d, (s, 0, -.6)):
                lathe([(.07, -.07), (.2, -.04), (.2, .16), (.14, .2)], 'gun', 16, bevel=.015)
    # roots down the mount
    for i, (x, y) in enumerate(((-.5, .5), (.3, .8), (.62, .2))):
        bramble([V((x, y, -.4)), V((x + .5, y + .1, -.8)), V((x + 1.3, y - .1, -1.0)), V((x + 2.0, y + .1, -1.35))], .085, .03, 6, 40 + i, .3)
    hose([(-.5, 1.1, -.4), (-1.0, .5, -.85), (-.84, -.4, -.85), (-.44, -.95, -.5)], .1, 'juice', 'dark', 2)


HELD = {'shears': shears, 'magpieladle': magpieladle, 'returnrib': returnrib, 'returnshiv': returnshiv}
SLEEVES = {'longdrill': longdrill}
SHOULDER = {'thorncannon': thorncannon}
