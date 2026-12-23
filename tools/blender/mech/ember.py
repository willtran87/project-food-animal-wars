"""Arms the Chili Gecko sets alight: a shiv, two drills, two sabres, a lash, a ladle and a mortar full of molten iron.

Same rules as in melee.py: they point along -Y with the grip at the origin, edge down, and look finished from both sides.
Peppers drive them the way they drive the mech: as tendons and muscle, never as a garnish.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, hose, hull, lathe, loft, part, piston, slab, strap, stripes, tube
from arsenal import drill_bit
from curved import spline
from galley import drip, scoop
from guns import UP, mount
from melee import O, P, blade, both, cheek, grip, hoop, lit, pommel, ring, sleeve, teeth
from organic import blob, taper
from sushi import lampbar
from tissue import calyx, coals, muscle, pepper
import math
import random

TAU = math.tau


# ------------------------------------------------------------------ fire and hot steel
FAN = (0, -.72, .7)  # where fire goes off the back of a blade: up, and on towards the point


def lick(p, d, curl, L, w=.13, t=.4, side=(1, 0, 0), core=True):
    """One tongue of fire, bent like an S, with a paler heart. t: its thickness, as a share of its width."""
    p, d, c = V(p), V(d).normalized(), V(curl).normalized()
    line = lambda k: [p - d * .08 * L * k, p + (d * .26 + c * .13) * L * k, p + (d * .6 - c * .03) * L * k, p + (d * .96 + c * .24) * L * k]
    muscle(line(1), w * L, w * L * t, side, 'flame', (.55, .02), .26, L / 12, 12, None, lambda a, u, d_: (u, 0))
    if core and not S.lite:
        muscle(line(.5), w * L * .5, w * L * (t * .62 + .06), side, 'flame', (.6, .03), .3, L / 14, 10, None, lambda a, u, d_: (u * .3 - .1, 0))


def blaze(spot, us, L0, L1, d=(0, .9, .42), curl=(0, .25, .97), seed=0, w=.13):
    """Fire along an edge, growing from L0 to L1: long and short tongues in turn. spot: from 0 to 1 to a place."""
    rnd = random.Random(seed)
    for i, u in enumerate(us):
        k = i / max(1, len(us) - 1)
        L = (L0 + (L1 - L0) * k) * (1.12 if i % 2 else .66) * rnd.uniform(.92, 1.08)
        lick(spot(u) + V(((-1) ** i * .03, 0, 0)), V(d) + V((0, 0, rnd.uniform(-.08, .1))), curl, L, w * (1 if i % 2 else 1.25))


def hotblade(f0, L, rise, up, down, t=.1, edge=.13, mat='gun', n=22):
    """A blade whose edge has been heated until it glows. Returns its spine and its edge as functions of 0 to 1."""
    top, low = (lambda u: rise(u) + up(u)), (lambda u: rise(u) + down(u))
    cut = lambda u: low(u) + (edge + .02) * (1 - u * .72)
    blade(top, cut, f0, L, t, mat, .16, n)
    blade(lambda u: cut(u) + .035 * (1 - u), low, f0, L, t * .84, 'heat', .8, n)
    return top, low, cut


def cracks(f0, L, cut, us, t, high=.2, seed=0):
    """Heat creeping from the edge into the cheeks of a blade."""
    rnd = random.Random(seed)
    for s in (-1, 1):
        for u in us:
            x, h = s * t * (1 - u * .5) * 1.02, high * rnd.uniform(.6, 1.1)
            z = cut(u)
            tube([P(x, f0 + L * u, z), P(x, f0 + L * u - .05, z + h * .4), P(x, f0 + L * u + .06, z + h * .65), P(x, f0 + L * u - .02, z + h)], .022, 'heat', 5, straight=True)


def saddle(f0, L, rise, u1, h, x, main='ember', stripe=True):
    """Armour over the root of a blade, following its curve, with a line of heat let into it."""
    us = [u1 * i / 5 for i in range(6)]
    hi, lo = [(f0 + L * u, rise(u) + h * (1 - .45 * u / u1)) for u in us], [(f0 + L * u, rise(u) - h * (.8 - .5 * u / u1)) for u in us]
    cheek(lo + [(f0 + L * (u1 + .06), rise(u1 + .05) + h * .2)] + hi[::-1], x, .06, main, .03, bolts=((f0 + .14, rise(.03) + h * .55), (f0 + .14, rise(.03) - h * .4), (f0 + L * u1 * .92, rise(u1) + h * .2)))
    for s in (-1, 1):
        tube([P(s * (x + .062), f0 + L * u, rise(u) + h * .1) for u in (u1 * .3, u1 * .6, u1 * .95)], .026, 'heat', 6)
        if stripe:
            with at(s * (x + .062), -(f0 + L * u1 * .14), rise(.05) + h * .02, rz=90 * s):
                stripes([(-.1, -h * .5), (.1, -h * .5), (.1, h * .6), (-.1, h * .6)], .025)


def hilt(main='ember', w=.26, h=.42, f=.62, L=.62):
    """The block between grip and blade: dark iron, painted cheeks, a slot of heat."""
    loft([O(w * .62, h * .62, .06, f - .16), O(w, h, .1, f), O(w * 1.04, h * 1.08, .1, f + L * .68), O(w * .68, h * .9, .07, f + L)], 'soot', .022, 2, trim='gun')
    cheek([(f, -h * .74), (f + L * .7, -h * .9), (f + L * .86, 0), (f + L * .7, h * .9), (f, h * .74)], w, .06, main, .04, bolts=((f + .1, -h * .48), (f + .1, h * .48)))
    lit(f + L * .46, 0, w + .062, L * .5, .06, 'heat')


def bow(back, front, z=.56, r=.1):
    """The knuckle bow: a pepper drawn tight as a tendon between pommel and guard."""
    p = [P(0, -back - .06, .16), P(0, -back * .45, z * .92), P(0, front * .3, z), P(0, front + .08, z * .62)]
    pepper(p, r, r * .9, (1, 0, 0), 3, ends=(.6, .5), char=(0, .5))
    for a, b in ((p[0], p[1]), (p[3], p[2])):
        d = (b - a).normalized()
        with aim(a - d * .03, a + d, (1, 0, 0)):
            lathe([(.05, -.06), (r * 1.15, -.04), (r * 1.15, .1), (r * .8, .13)], 'steel', 14, bevel=.01)


def strand(s, pts, w=.15, t=.12, seed=0, char=.5):
    """A pepper as a working muscle along one side of a weapon, clamped in steel at both ends."""
    p = [P(s * x, f, z) for x, f, z in pts]
    pepper(p, w, t, (s, 0, 0), seed, ends=(.55, .4), char=(0, char))
    for a, b in ((p[0], p[1]), (p[-1], p[-2])):
        d = (b - a).normalized()
        with aim(a - d * .05, a + d, (s, 0, 0)):
            lathe([(.05, -.05), (w * .92, -.03), (w * .92, .12), (w * .6, .15)], 'gun', 14, bevel=.012)


# ------------------------------------------------------------------ blades
def moltenshiv():
    """Molten shiv: a short broad knife with a white-hot edge."""
    grip(.85, .5, 'rubber')
    pommel(.85, .24, 'soot', 'heat')
    hilt(w=.23, h=.36, f=.58, L=.56)
    f0, L = 1.05, 3.6
    rise = lambda u: .16 * u * u
    up, down = spline([(0, .3), (.3, .4), (.62, .38), (.86, .16), (1, -.1)]), spline([(0, -.34), (.3, -.46), (.7, -.4), (.9, -.26), (1, -.12)])
    top, low, cut = hotblade(f0, L, rise, up, down, .1, .2)
    cracks(f0, L, cut, (.36, .48, .6, .72, .82), .1, .24, 3)
    saddle(f0, L, rise, .3, .26, .1)
    teeth(top, f0, L, (.12, .18, .24, .3), .12)
    for s in (-1, 1):
        tube([P(s * .102, f0 + L * u, rise(u) + .19) for u in (.36, .5, .66)], .024, 'steel', 6)
    blaze(lambda u: P(0, f0 + L * u, top(u) - .1), (.44, .55, .66, .77, .87, .97), .7, 1.05, FAN, seed=4)
    bow(.85, .6, .5, .085)


def flamesaber():
    """Flame saber: a long curved blade with its edge alight."""
    grip(.9, .5, 'rubber')
    pommel(.9, .25, 'soot', 'heat')
    hilt(w=.25, h=.4, f=.62, L=.7)
    for m in (-1, 1):  # guard: two iron horns
        hull([(x, -f, z * m) for x in (-.13, .13) for f, z in ((.62, .3), (1.0, .3), (.72, .74), (.92, .7))] + [(0, -1.2 if m < 0 else -.5, .92 * m)], 'gun', .022, 1, trim='steel')
        with at(0, -.82, .62 * m):
            box(0, 0, 0, .3, .12, .12, 'ember', .02)
    f0, L = 1.3, 4.25
    rise = lambda u: .92 * u * u - .1 * u
    up, down = spline([(0, .28), (.3, .34), (.62, .32), (.86, .2), (1, -.02)]), spline([(0, -.32), (.35, -.4), (.72, -.36), (.9, -.2), (1, -.05)])
    top, low, cut = hotblade(f0, L, rise, up, down, .1, .19, n=26)
    cracks(f0, L, cut, (.4, .48, .57, .66, .75, .84), .1, .26, 7)
    saddle(f0, L, rise, .34, .24, .1)
    for s in (-1, 1):
        tube([P(s * .102, f0 + L * u, rise(u) + .13) for u in (.42, .56, .72)], .026, 'steel', 6)
    blaze(lambda u: P(0, f0 + L * u, top(u) - .1), (.4, .48, .56, .64, .72, .8, .88, .97), .8, 1.3, FAN, seed=11)
    bow(.9, .7, .6, .095)


def infernosaber():
    """Inferno saber: the same steel, honed twice and burning from guard to point."""
    grip(.9, .5, 'rubber')
    pommel(.9, .29, 'ochre', 'heat')
    hilt(w=.29, h=.46, f=.62, L=.78)
    for m in (-1, 1):  # two whetstones for a guard, bound in brass
        with at(0, -.9, .74 * m, rx=-12 * m):
            hull([(x, y, z) for x in (-.17, .17) for y in (-.2, .2) for z in (-.36, .36)], 'bone', .03)
            for z in (-.26, .26):
                box(0, 0, z, .42, .48, .11, 'ochre', .02)
            for s in (-1, 1):
                with at(s * .175, 0, 0):
                    box(0, 0, 0, .03, .1, .3, 'heat', .008)
        hull([(x, -f, z * m) for x in (-.09, .09) for f, z in ((.72, 1.06), (1.06, 1.06), (1.0, 1.22))] + [(0, -1.42, 1.42 * m)], 'steel', .014)
    f0, L = 1.38, 4.4
    rise = lambda u: 1.05 * u * u - .12 * u
    up = spline([(0, .34), (.24, .48), (.5, .42), (.78, .4), (.92, .2), (1, -.04)])
    down = spline([(0, -.38), (.3, -.52), (.6, -.44), (.82, -.42), (.93, -.24), (1, -.07)])
    top, low, cut = hotblade(f0, L, rise, up, down, .115, .27, 'soot', 30)
    cracks(f0, L, cut, (.36, .44, .52, .6, .68, .76, .84), .115, .32, 3)
    for i in range(4):  # the fuller has burnt right through
        u = .38 + i * .125
        for s in (-1, 1):
            tube([P(s * .112, f0 + L * u, rise(u) + .16), P(s * .106, f0 + L * (u + .085), rise(u + .085) + .16)], .045, 'heat', 7)
    saddle(f0, L, rise, .3, .32, .115, 'ochre')
    teeth(top, f0, L, (.1, .16, .22, .28), .15)
    blaze(lambda u: P(0, f0 + L * u, top(u) - .12), (.32, .39, .46, .53, .6, .67, .74, .81, .88, .98), 1.0, 1.6, FAN, seed=21, w=.14)
    blaze(lambda u: P(0, f0 + L * u, low(u) + .08), (.24, .4, .56, .72, .86), .5, .62, (0, .93, -.3), (0, .3, -.9), 5, .15)
    bow(.9, .74, .66, .105)


# ------------------------------------------------------------------ lash
def firelash():
    """Fire lash: dried peppers strung on a steel cord, thorns between them, and the end on fire."""
    grip(.85, .5, 'rubber')
    pommel(.85, .26, 'soot', 'heat')
    hilt(w=.27, h=.36, f=.56, L=.7)
    c = lambda t: P(.12 * math.sin(t * 9), 1.12 + 4.75 * t, .64 * math.sin(t * 7.4) * (.35 + .65 * t))
    tube([c(i / 40) for i in range(41)], .06, 'gun', 8)
    n = 13
    for i in range(n):  # each one overlaps the next, left and right in turn
        k, s = 1 - .38 * i / n, (-1) ** i
        at_ = lambda u, o: c(min(1.0, (i + u) / n)) + V((s * o * .5, 0, s * o))
        p = [at_(-.1, .05), at_(.45, .13 * k), at_(1.0, .15 * k), at_(1.7, .24 * k)]
        pepper(p, .125 * k, .12 * k, (s, 0, .2), i * 1.7, ends=(.7, .05), fat=.3, char=(0, .9 if i > n - 4 else .25))
        d = (p[1] - p[0]).normalized()
        calyx(p[0], d, .095 * k, .16 * k, 4, i, .4, up=(s, 0, 0))
    for i in range(1, 9):  # steel collars with thorns
        t = i / 9
        k = 1 - .45 * t
        with aim(c(t), c(t + .02), (0, 0, 1)):
            lathe([(.12 * k, -.07), (.21 * k, -.05), (.21 * k, .05), (.12 * k, .07)], 'steel', 14, bevel=.01)
        for j in range(3):
            q = j * TAU / 3 + i * .8
            d = V((math.cos(q), 0, math.sin(q)))
            taper([c(t) + d * .14 * k, c(t) + d * .38 * k + V((0, .04, 0)), c(t) + d * .6 * k + V((0, .2 * k, 0))], .06 * k, .006, 'blade', 7, .08)
    e = c(1)
    for a, L in ((0, 1.25), (.5, .85), (-.5, .8)):
        lick(e + V((0, .1, 0)), (0, -1, .3 + a), (0, .2, 1 if a >= 0 else -1), L, .15, .8)
    blaze(lambda u: c(u) + V((0, 0, .08)), (.7, .8, .9), .45, .6, (0, .6, .8), (0, 1, .2), 7, .14)
    bow(.85, .62, .5, .085)


# ------------------------------------------------------------------ ladle
def fireladle():
    """Fire ladle: a bowl of burning oil on a pole, with an ember eye that watches the pot."""
    R, (f, z) = scoop('heat', 'ember')
    coals(P(0, f, z + .04), (R * .7, R * .7, .1), 15, .17, 4, (0, 0, 1))
    for i in range(9):
        a, d = i * 2.4, R * .68 * math.sqrt((i + .4) / 9)
        lick(P(d * math.cos(a) * .8, f + d * math.sin(a), z + .06), (0, .12, 1), (0, 1 if i % 2 else -1, .2), 1.75 - .85 * d / R + .15 * math.sin(i * 2), .14, .7)
    for fr, _ in both(.24, 2.72, 0):
        with fr:
            lathe([(.14, -.02), (.3, -.02), (.3, .06), (.24, .1), (.17, .08)], 'ochre', 22, 'y', .012)
            lathe([(.2, .02), (.17, .09), (.1, .13), (0, .145)], 'heat', 20, 'y')
            hull([(x, y, h) for y in (-.1, -.165) for x, h in ((-.03, 0), (.03, 0), (0, -.13), (0, .13))], 'gap', .006)
    for i in range(5):
        a = i * 1.35 + .4
        drip(P((R + .07) * math.cos(a), f + (R + .07) * math.sin(a), z + .1), .26 + .1 * (i % 3), .065, 'heat')
    for s in (-1, 1):
        strand(s, [(.13, 1.42, 0), (.19, 1.85, .03), (.13, 2.3, 0)], .1, .08, 3 + s, .4)


# ------------------------------------------------------------------ drills
def thrust(trim, bolts_=12):
    """The gearbox between a sleeve and its bit."""
    lathe([(.84, 1.3), (1.06, 1.4), (1.08, 1.76), (.94, 1.9)], trim, 28, 'y', .02)
    lathe([(.7, 1.85), (.84, 1.92), (.84, 2.1), (.62, 2.2)], 'gun', 28, 'y', .015)
    lathe([(.86, 1.18), (.99, 1.22), (.99, 1.32), (.86, 1.36)], 'heat', 28, 'y')
    for i in range(bolts_):
        a = TAU * i / bolts_
        bolt(1.0 * math.cos(a), -1.9, 1.0 * math.sin(a), .05)


def flank(d, seed, char, w=.19):
    """A muscle along the outside of a sleeve, in direction d."""
    p = [d * 1.02 + P(0, -.95, 0), d * 1.16 + P(0, -.2, 0), d * 1.18 + P(0, .5, 0), d * 1.06 + P(0, 1.2, 0)]
    pepper(p, w, w * .8, d, seed, ends=(.6, .45), char=(0, char))
    for a, b in ((p[0], p[1]), (p[-1], p[-2])):
        e = (b - a).normalized()
        with aim(a - e * .06, a + e, d):
            lathe([(.06, -.06), (w * .95, -.03), (w * .95, .16), (w * .7, .2)], 'gun', 16, bevel=.015)


def moltendrill():
    """Molten drill: a bit that has been run until its flutes glow, in a sleeve cooled with chili oil."""
    sleeve('ember', 'soot', 'heat', .9, 2.5, 'gun')
    thrust('gun')
    for a in (-24, 204):
        flank(V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))), 4 + a, .5)
    for s in (-1, 1):
        piston((s * 1.06, .95, .52), (s * 1.0, -1.5, .6), .09)
        hose([(s * .5, .95, 1.0), (s * .62, .1, 1.24), (s * .5, -1.2, 1.02)], .075, 'chilioil', 'dark', 1)
    for fr, _ in both(1.0, .1, .1):
        with fr:
            stripes([(-.34, -.13), (.34, -.13), (.34, .13), (-.34, .13)], .03)


def hotcore(L, r0, k=.71):
    """What shows between the flutes of a drill bit."""
    lathe([(0, 2.1), *[((r0 * (1 - t) ** .8 + .02) * k, 2.1 + t * L * .985) for t in (i / 16 for i in range(17))]], 'heat', 24, 'y')


def moltenbit():
    drill_bit(3.6, .86, 3, 1.6, 'gun', 'steel')
    hotcore(3.6, .86, .635)
    lathe([(.1, 5.1), (.085, 5.35), (.04, 5.62), (0, 5.76)], 'heat', 14, 'y')  # the point is white hot


def blazingdrill():
    """Blazing drill: twice the muscle, six exhausts, and a bit that sheds fire."""
    sleeve('ember', 'soot', 'heat', .94, 2.5, 'ochre')
    thrust('ochre', 14)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        flank(V((math.cos(a), 0, math.sin(a))) * 1.05, 4 + i, .7, .21)
    for i in range(6):  # exhausts swept back round the collar
        a = TAU * i / 6 + .52
        d = V((math.cos(a), 0, math.sin(a)))
        p = d * 1.06 + P(0, 1.56, 0)
        q = d * 1.46 + P(0, 1.12, 0)
        with aim(p, q, (0, 1, 0)):
            lathe([(.1, 0), (.15, .04), (.16, .4), (.21, .54), (.21, .6), (.14, .6), (.12, .3)], 'gun', 14, bevel=.01)
            lathe([(0, .5), (.13, .5)], 'heat', 12)
        lick(q, (q - p).normalized() + V((0, .5, 0)), d, 1.0, .13, .8, d.cross(V((0, 1, 0))))


def blazingbit():
    drill_bit(3.9, .92, 4, 1.9, 'soot', 'ochre')
    hotcore(3.9, .92, .65)
    for i in range(14):  # fire thrown off the flutes
        t = .03 + .82 * i / 14
        r, a = (.92 * (1 - t) ** .8 + .02) * .8, i * 2.4
        d, side = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
        lick(d * r + P(0, 2.1 + t * 3.9, 0), d * .5 + side * .45 + V((0, .75, 0)), d, .85 * (1 - t * .5), .13, .7, side)
    lathe([(.1, 5.45), (.09, 5.7), (.04, 5.98), (0, 6.1)], 'heat', 14, 'y')


# ------------------------------------------------------------------ mortar
def moltenmortar():
    """Molten mortar: a foundry bucket on a gun carriage. It lobs iron that has not set yet."""
    mount('soot')
    loft([O(.52, .42, .15, -1.3, z=-.1), O(.76, .56, .2, -1.05, z=-.1), O(.8, .58, .2, .6, z=-.1), O(.62, .42, .16, .9, z=-.14)], 'soot', .035, 2, trim='gun')
    for fr, s in both(.78, -.1, .3):  # trunnion plates
        with fr:
            slab([(-.9, -.75), (.86, -.75), (1.0, -.3), (.46, .64), (-.46, .64), (-1.0, -.3)], .2, 'ember', .07, .022, 2, seg=1)
            with at(0, -.2, .12, rx=90):
                lathe([(.44, 0), (.46, .08), (.33, .18), (0, .2)], 'gun', 24, bevel=.012)
                lathe([(.13, .19), (.1, .24), (0, .25)], 'heat', 16)
                for k in range(6):
                    bolt(.31 * math.cos(k * TAU / 6), .31 * math.sin(k * TAU / 6), .17, .04)
            with at(0, -.21, -.5):
                stripes([(-.62, -.13), (.62, -.13), (.62, .13), (-.62, .13)], .03)
    # crucibles waiting behind the gun
    for i, x in enumerate((-.46, 0, .46)):
        with at(x, 1.2 + .06 * (i % 2), .42, rx=-UP * .5):
            lathe([(0, -.5), (.17, -.46), (.21, -.1), (.22, .22), (.26, .26), (.26, .33), (.2, .33), (.19, .2), (0, .2)], 'clay' if i % 2 else 'gun', 16, bevel=.01)
            lathe([(0, .27), (.2, .27)], 'heat', 14)
    box(0, 1.15, .24, 1.5, .55, .2, 'soot', .03, 1)
    with part('barrel'), at(0, 0, .32, rx=-UP):
        lathe([(0, -1.35), (.5, -1.3), (.74, -1.05), (.8, -.7), (.76, -.35), (.68, -.2)], 'soot', 28, 'y', .02)
        lathe([(.62, -.25), (.66, 1.0), (.8, 2.9), (.84, 3.0), (.84, 3.25), (.7, 3.25), (.68, 2.9), (.58, 1.2), (0, 1.1)], 'gun', 36, 'y', .015)
        n = 9
        for i in range(n):  # staves
            a = 360 * i / n
            with at(ry=a):
                hull([(x * k, -f, r) for f, r0, k in ((.1, .7, .8), (2.72, .87, 1)) for x in (-.24, .24) for r in (r0, r0 + .1)], 'ember' if i % 3 else 'soot', .025, 1, trim='gun')
                for f, r in ((.5, .85), (2.35, .97)):
                    with at(0, -f, r):
                        lathe([(.05, 0), (.045, .035), (0, .05)], 'steel', 7)
        for f, r in ((-.05, .84), (1.42, .94), (2.78, 1.02)):
            hoop([(r - .16, f - .12), (r, f - .09), (r, f + .09), (r - .16, f + .12)], 'gun', 32, .015)
        hoop([(.82, 2.98), (1.0, 3.02), (1.02, 3.28), (.94, 3.36), (.8, 3.34)], 'steel', 36, .015)
        lathe([(0, 3.08), (.6, 3.06), (.83, 3.0)], 'heat', 32, 'y')
        rnd = random.Random(4)
        for i in range(9):  # slag afloat
            a, d = i * 2.4, .62 * math.sqrt((i + .5) / 9)
            blob(P(d * math.cos(a), 3.07, d * math.sin(a)), rnd.uniform(.08, .15), 'rind', (1, .4, 1), .3, i, 2)
        for i, (a, L) in enumerate(((-90, .5), (-60, .32), (-124, .36), (-20, .2), (200, .24))):  # it has boiled over
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            taper([P(.84 * c, 3.2, .84 * q), P(.98 * c, 3.4, .98 * q), P(1.06 * c, 3.22, 1.06 * q), P(1.04 * c, 3.2 - L, 1.04 * q)], .1, .06, 'heat', 9, .08)
            blob(P(1.04 * c, 3.2 - L, 1.04 * q), .085, 'heat', (1, 1.3, 1), sub=2)
        for s in (-1, 1):  # the muscles that take the recoil, clamped to breech and barrel
            for pts, w, o in (([(.78, -.85, -.42), (1.02, -.1, -.58), (1.1, .8, -.52), (.98, 1.42, -.4)], .2, (s, 0, -.5)), ([(.56, -.85, .56), (.78, -.1, .8), (.8, .7, .84), (.66, 1.42, .74)], .15, (s * .6, 0, .8))):
                p = [P(s * x, f, z) for x, f, z in pts]
                pepper(p, w, w * .8, o, 6 + s, ends=(.6, .45), char=(0, .5))
                for a, b in ((p[0], p[1]), (p[-1], p[-2])):
                    e = (b - a).normalized()
                    with aim(a - e * .07, a + e, o):
                        lathe([(.06, -.07), (w * .96, -.03), (w * .96, .17), (w * .7, .22)], 'gun', 16, bevel=.015)
        for i in range(4):  # heat gauge along the top
            with at(0, -(.35 + i * .24), .87), at(rx=90):
                lampbar(.3, .1, 'heat')
        strap([P(-.34, 1.75, .92), P(-.34, 1.85, 1.24), P(.34, 1.85, 1.24), P(.34, 1.75, .92)], .16, .08, 'gun', lambda p: V((0, -1, 0)))
    for s in (-1, 1):
        piston((s * .55, -.75, -.3), (s * .55, -1.75, .72), .1)
    hose([(-.5, .9, -.35), (-.98, .4, -.7), (-.84, -.5, -.7), (-.45, -.95, -.3)], .1, 'chilioil', 'dark', 2)


HELD = {'moltenshiv': moltenshiv, 'flamesaber': flamesaber, 'infernosaber': infernosaber, 'firelash': firelash, 'fireladle': fireladle}
SLEEVES = {'moltendrill': moltendrill, 'blazingdrill': blazingdrill}
SHOULDER = {'moltenmortar': moltenmortar}
