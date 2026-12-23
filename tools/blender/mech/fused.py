"""Weapons that come from fusing others. Each keeps a piece you can recognise of everything that went into it.

Same rules as in melee.py and guns.py: they point along -Y, held ones have the grip at the origin, sleeves have the wrist there.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, cyl, emit, hose, hull, lathe, loft, part, piston, shard, slab, stripes, strap, tube, vent
from arsenal import drill_bit
from berry import blaster
from curved import spline
from melee import O, P, blade, both, cheek, grip, hoop, lit, pommel, ring, sleeve, teeth
from organic import blob, blueberry, fan, leaf, salmon, taper
from sushi import lampbar, pipe
import math
import random

TAU = math.tau


def urchin(c, r, n=34, L=.55, seed=1, up=None, low=-.3, mat='plum'):
    """A live sea urchin. up: the side that shows; spines that point the other way are left out."""
    blob(c, r, mat, (1, 1, .82), .08, seed)
    rnd = random.Random(seed)
    for d in fan(n, seed):
        if up is not None and d.dot(V(up).normalized()) < low:
            continue
        k = L * rnd.uniform(.7, 1.15)
        taper([V(c) + d * r * .8, V(c) + d * (r + k * .5), V(c) + d * (r + k)], r * .16, .008, 'thorn', 7, .3)
        blob(V(c) + d * r * .92, r * .19, 'gun', sub=1)


# ------------------------------------------------------------------ crab crackers
def jaw(mid, high, wide, f0, L, side, mat):
    """One half of a crab's claw: a swollen shell that hooks over at the end. side: where its teeth point."""
    n, rings = 18, []
    for i in range(n + 1):
        u = i / n
        z, h, w = mid(u), high(u), wide(u)
        pts = []
        for k in range(14):
            a = TAU * k / 14
            x, y = math.cos(a), math.sin(a)
            y *= .72 if y * side > 0 else 1  # flatter towards the other half
            pts.append((x * w, -(f0 + L * u), z + y * h))
        rings.append(pts)
    loft(rings, mat, .012)
    for i in range(9):  # teeth, bigger at the root
        u = .24 + .075 * i
        z, s = mid(u) + side * high(u) * .66, .17 * (1.25 - u) * (1.25 if i % 3 == 0 else .85)
        with at(0, -(f0 + L * u), z):
            hull([(x, y, 0) for x in (-s * .8, s * .8) for y in (-s * .8, s * .8)] + [(x, y, side * s * .9) for x in (-s * .4, s * .4) for y in (-s * .45, s * .25)], 'bone', .015)


def crackers():
    """Crab crackers: a crab's claw bolted over the fist, with an urchin living on its knuckles."""
    sleeve('red', 'cream', 'lamp', .88, 2.35)
    hi = (spline([(0, .42), (.3, .92), (.66, .88), (.9, .45), (1, .06)]), spline([(0, .34), (.3, .5), (.66, .34), (.9, .15), (1, .03)]), spline([(0, .4), (.3, .56), (.66, .36), (.9, .15), (1, .03)]))
    lo = (spline([(0, -.42), (.3, -.74), (.66, -.72), (.9, -.36), (1, -.04)]), spline([(0, .3), (.3, .36), (.66, .25), (.9, .12), (1, .03)]), spline([(0, .36), (.3, .44), (.66, .28), (.9, .12), (1, .03)]))
    jaw(*hi, 1.2, 3.9, -1, 'red')
    jaw(*lo, 1.2, 3.55, 1, 'red')
    # plates on the shell, bolted through
    for u0, u1, m in ((.1, .36, 'cream'), (.4, .64, 'cream')):
        for fr, s in both(0, 0, 0):
            a, b = 1.2 + 3.9 * u0, 1.2 + 3.9 * u1
            x = max(hi[2](u0), hi[2](u1)) + .015
            with fr, at(0, -x, 0):
                o = [(-s * a, hi[0](u0) - .16), (-s * b, hi[0](u1) - .12), (-s * (b - .08), hi[0](u1) + .16), (-s * (a + .05), hi[0](u0) + .22)]
                slab(o[::-1] if s < 0 else o, .07, m, .04, .012, y=.06, seg=1)
    for z, m in ((.46, 1), (-.44, -1)):  # hinge pins on both sides
        for s in (-1, 1):
            with at(s * .46, -1.42, z, rz=90 * s):
                lathe([(.27, -.04), (.27, .08), (.2, .13), (.2, .16), (.1, .16), (.1, .22), (0, .22)], 'ochre', 18, 'y', .01)
        piston(P(0, .5, m * 1.12), P(0, 2.3, m * (1.36 if m > 0 else 1.02)), .1)
    for s in (-1, 1):  # muscle that closes it
        salmon([P(s * .3, 1.15, .24), P(s * .42, 1.75, .12), P(s * .3, 2.35, .3)], .26, .16, (s, 0, 0), 3 + s, (.5, .4))
        salmon([P(s * .3, 1.15, -.24), P(s * .4, 1.7, -.16), P(s * .28, 2.2, -.34)], .22, .14, (s, 0, 0), 7 + s, (.5, .4))
    for i in range(6):  # spines along the outer edge
        u = .14 + .13 * i
        p = P(0, 1.2 + 3.9 * u, hi[0](u) + hi[1](u) * .94)
        taper([p, p + V((0, .1, .2)), p + V((0, .26, .34 - .03 * i))], .085 - .008 * i, .008, 'bone', 8, .1)
        q = P(0, 1.2 + 3.55 * u, lo[0](u) - lo[1](u) * .94)
        taper([q, q + V((0, .08, -.15)), q + V((0, .2, -.25))], .065 - .006 * i, .008, 'bone', 8, .1)
    # the urchin, in a steel cup
    with at(0, .3, .98):
        lathe([(.3, 0), (.42, .06), (.46, .2), (.4, .26), (.36, .16), (0, .1)], 'gun', 20, bevel=.012)
    urchin(P(0, -.3, 1.3), .32, 40, .52, 4, (0, 0, 1), -.1)
    pipe([P(.2, -.75, 1.05), P(.5, -.1, 1.12), P(.42, .9, 1.02)], .055, 'cable')


# ------------------------------------------------------------------ quartermaster glaive
def glaive():
    """Quartermaster glaive: the saber's blade grown to twice its weight and set on a pole, with the whetstones clamped at its root."""
    grip(.7, .8, 'rubber')
    lathe([(.1, -1.9), (.13, -1.84), (.13, 1.9)], 'gun', 14, 'y')
    pommel(1.8, .25, 'ochre')
    with at(0, 2.1, 0):
        lathe([(.0, -.5), (.05, -.3), (.12, -.02)][::-1], 'blade', 8, 'y')
    for f in (-1.35, -.95):
        ring(f, .2, 'dark', .14)
    for fr, s in both(.135, -1.15, 0):
        with fr:
            stripes([(-.12, -.07), (.12, -.07), (.12, .07), (-.12, .07)], .02)
    # socket
    loft([O(.15, .18, .05, .95), O(.22, .3, .08, 1.12), O(.24, .4, .09, 1.7), O(.2, .5, .08, 2.2), O(.12, .44, .05, 2.45)], 'dark', .022, 2, trim='gun')
    ring(1.0, .27, 'ochre', .2)
    cheek([(1.25, -.24), (1.85, -.34), (2.5, -.4), (2.75, -.05), (2.5, .36), (1.85, .34), (1.25, .24)], .2, .07, 'tide', .045, panel=1, bolts=((1.38, -.14), (1.38, .14), (2.45, -.26), (2.42, .24)))
    # blade: heavy belly, raised point
    f0, L = 2.2, 4.0
    top = spline([(0, .38), (.3, .42), (.6, .5), (.85, .72), (1, 1.0)])
    low = spline([(0, -.42), (.16, -.62), (.42, -.82), (.68, -.62), (.88, .12), (1, .94)])
    blade(top, low, f0, L, .105, 'blade', .42, 24)
    teeth(top, f0, L, (.34, .4, .46, .52), .11)
    for s in (-1, 1):  # lit fuller, broken by steel bridges
        tube([P(s * .1, f0 + L * u, .12 + .62 * max(0, u - .35) ** 1.5) for u in (.12, .3, .5, .7, .8)], .03, 'lamp', 6)
        for u in (.13, .36, .58, .8):
            box(s * .095, -(f0 + L * u), .12 + .62 * max(0, u - .35) ** 1.5, .06, .1, .16, 'gun', .01)
    # hook on the back
    shard(P(0, 2.35, .42), P(0, 2.0, 1.32), (0, 1, 0), .2, .1, 'blade', -.1, .3, .7, bolts=0)
    shard(P(0, 2.9, .4), P(0, 3.4, .98), (0, 1, 0), .15, .09, 'blade', .06, .3, .7, bolts=0)
    # two whetstones in clamps
    for s in (-1, 1):
        with at(s * .36, -1.62, -.08):
            hull([(x, y, z) for x in (-.09, .09) for y, z in ((-.46, -.13), (.46, -.13), (-.46, .13), (.46, .13))], 'shell', .03)
            hull([(x * 1.02, y, z) for x in (-.09, .09) for y, z in ((-.46, -.135), (.46, -.135), (-.46, -.05), (.46, -.05))], 'cap', .02)
            for y in (-.26, .26):
                box(0, y, 0, .24, .1, .34, 'ochre', .014)
                with at(s * .125, y, 0, rz=90 * s):
                    bolt(0, 0, 0, .05)
    # sinew that ties blade to pole
    for i, (z0, z1) in enumerate(((.22, .46), (-.22, -.5))):
        for s in (-1, 1):
            taper([P(s * .15, .85, z0 * .5), P(s * .3, 1.5, z0 * 1.4), P(s * .24, 2.3, z1), P(s * .08, 2.9, z1 * .9)], .075, .03, 'tendon', 9, .12, .1, i + s)
    # a short pennant of quilted cloth-red steel under the hook
    for i, (a, b) in enumerate(((.52, .98), (.44, .84))):
        with at(0, -1.0 - .22 * i, 0):
            hull([(x, y, z) for x in (-.03, .03) for y, z in ((-.09, .2), (.09, .2), (.07, a + .1), (-.05, b))], 'red' if i == 0 else 'cream', .012)


# ------------------------------------------------------------------ twin carvers
def carver(m):
    """One of the two knives: straight, with hollows ground in its flank and a heated edge. m: 1 above, -1 below."""
    a, b = spline([(0, .2), (.5, .24), (.85, .2), (1, -.02)]), spline([(0, -.2), (.4, -.24), (.8, -.2), (1, -.06)])
    with at(0, 0, .5 if m > 0 else -.5, ry=0 if m < 0 else 180):
        f0, L = 1.45, 4.1 if m < 0 else 3.75
        blade(a, b, f0, L, .09, 'blade', .36, 18)
        for i in range(7):
            u = .17 + .095 * i
            for s in (-1, 1):
                with at(s * .074, -(f0 + L * u), .06, rz=90 * s):
                    with at(rx=0):
                        lathe([(0, .0), (.075, .004), (.09, .016), (.1, .02)], 'dark', 12, 'y')
        tube([P(0, f0 + L * u, b(u) + .012) for u in (.1, .3, .5, .7, .88)], .021, 'butter', 6)
        # clamp and shaker motor
        loft([O(.14, .26, .05, 1.05), O(.18, .32, .07, 1.18), O(.18, .32, .07, 1.72), O(.12, .27, .05, 1.88)], 'dark', .018, 1, trim='gun')
        cheek([(1.22, -.2), (1.7, -.2), (1.8, .0), (1.68, .2), (1.22, .2)], .175, .05, 'red' if m > 0 else 'cream', .03, bolts=((1.32, -.1), (1.32, .1)))
        cyl(0, -1.45, .43, .13, .5, 'gun', 'y', .015, 14)
        for f in (1.28, 1.6):
            ring(f, .16, 'copper', .06, 14, z=.43)


def carvers():
    """Twin carvers: two hot carving knives on one grip, shaken by a motor each, so every cut lands twice."""
    grip(.85, .5, 'cable')
    pommel(.85, .24)
    loft([O(.16, .24, .06, .42), O(.24, .4, .09, .56), O(.25, .72, .1, .82), O(.2, .84, .08, 1.12), O(.14, .74, .05, 1.28)], 'dark', .022, 2, trim='gun')
    cheek([(.6, -.3), (.86, -.62), (1.18, -.72), (1.3, -.3), (1.18, 0), (1.3, .3), (1.18, .72), (.86, .62), (.6, .3)], .235, .06, 'ochre', .04, bolts=((1.1, .5), (1.1, -.5), (.76, .2), (.76, -.2)))
    lit(.98, 0, .275, .2, .34, 'butter')
    carver(1)
    carver(-1)
    # spreader bars, and the muscle that pulls the blades together
    for f in (2.1, 2.42):
        for s in (-1, 1):
            tube([P(s * .1, f, -.32), P(s * .1, f, .32)], .035, 'gun', 7, straight=True)
    salmon([P(0, 1.3, .1), P(0, 1.95, .06), P(0, 2.6, .0)], .3, .16, (1, 0, 0), 5, (.5, .25))
    salmon([P(0, 1.3, -.12), P(0, 1.9, -.1), P(0, 2.45, -.04)], .26, .16, (-1, 0, 0), 8, (.5, .25))
    # quilted heat shield over the knuckles, from the mitts
    for i in range(5):
        f = -.52 + i * .24
        strap([P(-.3, f, -.42), P(0, f, -.56), P(.3, f, -.42)], .25, .07, 'red' if i % 2 == 0 else 'cream', (0, 0, -1), 1, 1)
    for s in (-1, 1):
        strap([P(s * .3, .55, -.44), P(s * .32, .0, -.46), P(s * .3, -.66, -.42), P(s * .1, -.84, -.12)], .08, .05, 'gun', (s, 0, 0))
        pipe([P(s * .12, -.72, .2), P(s * .3, -.1, .42), P(s * .24, .6, .5), P(s * .1, 1.2, .9 if s > 0 else -.9)], .05, 'blood' if s > 0 else 'rubber')


# ------------------------------------------------------------------ rotbore lance
def rotbore_sleeve():
    """Rotbore lance: the drill, fed with rotten marinade from two tanks. Fungus has got into the housing."""
    sleeve('teal', 'dark', 'spore', .94, 2.5, 'ochre')
    lathe([(.7, 1.45), (.98, 1.55), (1.0, 1.86), (.84, 1.98), (.6, 2.06)], 'gun', 26, 'y', .015)
    for i in range(10):
        a = TAU * i / 10
        with at(.86 * math.cos(a), -1.95, .86 * math.sin(a)):
            bolt(0, 0, 0, .055)
    for s in (-1, 1):  # tanks
        with at(s * 1.24, .1, .1):
            lathe([(0, -.92), (.24, -.9), (.3, -.78), (.3, .66), (.24, .8), (0, .82)], 'spore', 20, 'y')
            for f in (-.8, -.1, .62):
                ring(f, .37, 'dark' if f != -.1 else 'ochre', .15, 20)
            for a in range(0, 360, 60):
                with at(ry=a):
                    box(0, .06, .335, .05, 1.4, .05, 'gun', .008)
            lathe([(.1, .8), (.16, .86), (.16, 1.0), (.08, 1.06)], 'gun', 12, 'y', .01)
        hull([P(x, f, z) for x in (s * .84, s * 1.02) for f in (-.6, .5) for z in (-.16, .3)], 'dark', .02)
        pipe([P(s * 1.24, .95, .1), P(s * 1.3, 1.35, .3), P(s * 1.02, 1.6, .5), P(s * .7, 1.75, .62)], .075, 'spore')
    rnd = random.Random(5)
    for i, (x, f, z, r) in enumerate(((.16, .3, .98, .4), (-.36, .62, .92, .28), (.44, -.15, .92, .24), (-.2, -.5, .98, .2), (.1, .98, .96, .2))):  # brackets of fungus
        with at(*P(x, f, z), rx=rnd.uniform(-16, 16), ry=rnd.uniform(-20, 20)):
            taper([(0, 0, 0), (0, 0, r * .8)], r * .36, r * .26, 'bone', 9, .1, .08, i)
            with at(0, 0, r * .72):
                lathe([(0, .1 * r), (.4 * r, 0), (.95 * r, -.12 * r), (1.04 * r, -.02 * r), (.92 * r, .24 * r), (.5 * r, .5 * r), (0, .58 * r)], 'cap', 20)
                for k in range(6):
                    a = k * 2.4
                    blob((r * .55 * math.cos(a) * math.sqrt((k + 1) / 6), r * .55 * math.sin(a) * math.sqrt((k + 1) / 6), r * .5 - .06 * k * r), r * .1, 'bone', (1, 1, .5), sub=1)
    for s in (-1, 1):
        taper([P(s * .5, .9, -.85), P(s * .62, 1.5, -.8), P(s * .5, 2.05, -.5)], .11, .05, 'tendon', 9, .12, .15, s)


def rotbore_bit():
    drill_bit(3.9, .84, 2, 2.1, 'dark', 'bone')
    n = 46
    for m in (0, .5):  # marinade in the flutes
        tube([(lambda t, a, r: (r * math.cos(a), -2.12 - t * 3.9, r * math.sin(a)))(i / n, TAU * (2.1 * i / n + m + .25), (.84 * (1 - i / n) ** .8 + .02) * .66 + .012) for i in range(n - 4)], .062, 'spore', 7, straight=True)
    lathe([(.5, 2.0), (.74, 2.06), (.74, 2.2), (.5, 2.28)], 'ochre', 24, 'y', .012)


# ------------------------------------------------------------------ filleting blade
def filleter():
    """Filleting blade: a long, thin, whippy blade. The arc saw's disc is its guard."""
    grip(1.05, .5, 'cable', .15)
    for i in range(6):  # nori wrapped over the grip
        with at(0, .82 - i * .24, 0, rz=0):
            lathe([(.16, -.05), (.185, -.03), (.185, .03), (.16, .05)], 'dark' if i % 2 else 'red', 12, 'y')
    pommel(1.05, .22, 'dark')
    n, R = 16, .66
    prof = []
    for i in range(n):
        for d, q in ((0, .86), (.4, 1.06), (.52, 1.04), (.6, .86)):
            a = TAU * (i + d) / n
            prof.append((R * q * math.cos(a), R * q * math.sin(a)))
    loft([[(a, -f, b) for a, b in prof] for f in (.62, .7)], 'steel', .008)
    lathe([(.42, .54), (.46, .58), (.46, .74), (.36, .82), (.2, .84)], 'dark', 22, 'y', .012)
    for i in range(6):
        a = TAU * i / 6
        with at(.31 * math.cos(a), -.78, .31 * math.sin(a)):
            bolt(0, 0, 0, .045)
    loft([O(.12, .22, .05, .8), O(.15, .27, .06, .9), O(.15, .27, .06, 1.5), O(.1, .2, .04, 1.66)], 'dark', .015, 1, trim='gun')
    cheek([(.95, -.18), (1.42, -.18), (1.56, .02), (1.4, .19), (.95, .19)], .15, .05, 'red', .03, bolts=((1.04, .09), (1.04, -.09)))
    rise = lambda u: .72 * u * u - .24 * u
    top = lambda u: rise(u) + spline([(0, .17), (.5, .15), (.86, .13), (1, .02)])(u)
    low = lambda u: rise(u) + spline([(0, -.19), (.5, -.17), (.86, -.12), (1, -.02)])(u)
    blade(top, low, 1.5, 4.9, .07, 'blade', .4, 26, .6)
    teeth(top, 1.5, 4.9, [.05 + .034 * i for i in range(8)], .085)
    for s in (-1, 1):
        tube([P(s * .062, 1.55 + 4.9 * u, rise(u) + .02) for u in (.0, .15, .3, .45, .6)], .02, 'coolant', 6)
        for u in (.0, .3, .6):
            box(s * .058, -(1.55 + 4.9 * u), rise(u) + .02, .05, .1, .1, 'gun', .008)
    # motor behind the guard keeps the edge humming
    cyl(0, -.16, .4, .13, .84, 'gun', 'y', .015, 14)
    for f in (-.1, .36):
        box(0, -f, .26, .12, .1, .22, 'dark', .012)
    for f in (-.12, .12, .36):
        ring(f, .16, 'copper', .07, 14, z=.4)
    pipe([P(0, -.3, .4), P(0, -.75, .42), P(0, -1.08, .12)], .045, 'blood')
    salmon([P(.0, .95, .24), P(0, 1.5, .3), P(0, 2.2, .2)], .14, .1, (0, 0, 1), 4, (.5, .2))


# ------------------------------------------------------------------ three rifles
def spiker():
    """Urchin blaster: an urchin in the cradle, and spines down the barrel."""
    def feed(c):
        urchin(V(c) + V((0, 0, .06)), .33, 54, .42, 8, (0, 0, 1), -.35, 'wine')

    def growth():
        for i, y in enumerate((-1.62, -2.5, -3.32, -4.1)):
            for a in range(0, 360, 45):
                t = math.radians(a + 22 * (i % 2))
                d = V((math.cos(t), 0, math.sin(t)))
                p, k = V((0, y, .5)) + d * (.27 - .025 * i), .34 - .045 * i
                taper([p, p + d * k * .6 + V((0, .04, 0)), p + d * k + V((0, .16, 0))], .04, .006, 'thorn', 7, .1)
    blaster('plum', 'plate', 'juice', feed, growth)


def clover(p, d, r, seed=0):
    """A four-leaf clover on its stalk. d: the way it faces."""
    p, d = V(p), V(d).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    taper([p - d * r * .9 - V((0, 0, r * .2)), p - d * r * .3, p], r * .05, r * .035, 'vine', 7, .1)
    heart = [(0, .02), (.2, .16), (.42, .42), (.72, .5), (.95, .38), (1, .17), (.88, 0), (1, -.17), (.95, -.38), (.72, -.5), (.42, -.42), (.2, -.16)]
    for i in range(4):
        a = TAU * i / 4 + seed
        t, w = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        lay = lambda k, h, o=0: [p + (t * (x * k + o) + w * (y * k) + d * (h - .16 * x * x + .12 * abs(y))) * r for x, y in heart]
        loft([lay(1, 0), lay(.98, .05), lay(.8, .09, .08)], 'pod', 0)
        loft([lay(.52, .085, .2), lay(.4, .115, .26)], 'pea', 0)  # the pale mark


def fourleaf():
    """Fourleaf blaster: two wishbones for sights, and clover rooted in the cradle."""
    def feed(c):
        c = V(c)
        blob(c + V((0, 0, -.1)), .27, 'vine', (.9, 1.9, .6), .2, 3)
        for i, (x, y, z, r) in enumerate(((-.1, .4, .34, .42), (.1, -.1, .5, .5), (-.1, -.5, .3, .38))):
            clover(c + V((x, y, z)), (-.9 if i != 1 else -.6, -.2, .8), r, i * .7)
        for s in (-1, 1):
            clover(c + V((s * .36, .1 * s, .14)), (s, -.2, .3), .36, 5 + s)

    def growth():
        for y, k in ((-1.02, 1), (-2.95, .86)):  # wishbones astride the barrel
            for s in (-1, 1):
                taper([V((0, y, .5 + .62 * k)), V((s * .14, y - .03, .5 + .5 * k)), V((s * .34 * k, y - .1, .5 + .1)), V((s * .3 * k, y - .16, .5 - .28 * k))], .06, .035, 'bone', 9, .08, .1, 2)
                blob((s * .3 * k, y - .17, .5 - .3 * k), .06, 'bone')
            blob((0, y, .5 + .66 * k), .1, 'bone', (.7, .8, 1.3), .1, 4)
        for i, (x, y, z) in enumerate(((-.3, -1.9, .3), (.3, -2.3, .34), (-.27, -3.5, .36))):
            clover((x * 1.1, y, z), (x * 3, -.2, .1), .3, i)
        n = 22
        taper([((.27 - .04 * i / n) * math.cos(i * .55 + 3.4), -1.4 - i * .12, .5 + (.3 - .05 * i / n) * math.sin(i * .55 + 3.4)) for i in range(n)], .035, .016, 'vine', 8, .1, .2, 5)
    blaster('cream', 'teal', 'lamp', feed, growth)


def nightshade():
    """Nightshade blaster: poisonous berries drip into a flask that feeds the core."""
    def feed(c):
        c = V(c)
        with at(0, c.y + .1, c.z + .02):
            lathe([(0, -.5), (.22, -.48), (.25, -.36), (.25, .3), (.16, .46), (.1, .5)], 'spore', 20, 'y')
            for f in (-.42, .0, .3):
                ring(f, .3, 'gun', .08, 18)
        for i, (x, y, z, r) in enumerate(((0, .42, .36, .19), (.2, .1, .34, .17), (-.18, -.02, .38, .18), (.04, -.3, .36, .17), (-.2, .36, .24, .14), (.24, -.26, .2, .13))):
            blueberry(c + V((x, y, z)), r, (x * 2, -.3, 1), i)
        leaf(c + V((0, .1, .32)), c + V((-.5, .5, .34)), (-.6, 0, .8), .6, 21, mat='pod')
        leaf(c + V((0, 0, .32)), c + V((.52, -.3, .4)), (.6, 0, .8), .56, 22, mat='pod')

    def growth():
        n = 28
        taper([((.29 - .05 * i / n) * math.cos(i * .48 + 3.8), -1.35 - i * .115, .5 + (.33 - .06 * i / n) * math.sin(i * .48 + 3.8)) for i in range(n)], .042, .018, 'vine', 9, .1, .24, 7)
        for i, (x, y, z) in enumerate(((-.3, -1.75, .22), (.3, -2.2, .3), (-.28, -2.75, .34), (.24, -3.3, .28))):
            blueberry((x, y, z), .12, (x * 3, -.3, -.2), 30 + i)
            leaf((x * .8, y + .1, z + .05), (x * 2.2, y - .1, z + .2), (x * 3, 0, .5), .4, 40 + i, mat='pod')
        for i in range(5):  # drips
            taper([(0, -1.7 - i * .55, .36), (0, -1.7 - i * .55, .2), (0, -1.7 - i * .55, .08 - .05 * (i % 2))], .02, .05, 'spore', 8, .06)
    blaster('dark', 'plum', 'spore', feed, growth)


HELD = {'glaive': glaive, 'carvers': carvers, 'filleter': filleter, 'spiker': spiker, 'fourleaf': fourleaf, 'nightshade': nightshade}
SLEEVES = {'crackers': crackers, 'rotbore': rotbore_sleeve}
