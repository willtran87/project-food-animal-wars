"""Close-range weapons for the mechs, one function each. They point forwards along -Y.

Held ones have their grip at the origin, blade edge down. Sleeves (talons, breacher, splicer) swallow the hand; their origin is the wrist.
Both sides carry the same fittings, because either side can face the camera.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, at, aim, bolt, box, cyl, greeble, hull, lathe, loft, node, nozzle, part, piston, rect, shard, slab, stripes, strap, tube, vent
from arsenal import loaf, octo
from curved import spline
from organic import blackberry, blob, salmon, taper
from sushi import lampbar, pipe
import math
import random

TAU = math.tau


# ------------------------------------------------------------------ shared pieces. f is metres forwards
def P(x, f, z):
    return V((x, -f, z))


def O(w, h, c, f, x=0, z=0):
    return octo(w, h, c, -f, x, z)


def both(x, f, z, **k):
    """A frame on each side, facing outwards. Yields the frame and the side."""
    return [(at(s * x, -f, z, rz=90 * s, **k), s) for s in (-1, 1)]


def cheek(outline, x, t, mat, c=.04, bevel=.012, panel=0, bolts=()):
    """The same plate on both sides. outline: (forwards, up) points."""
    for fr, s in both(x, 0, 0):
        with fr:
            o = [(-s * a, b) for a, b in outline]
            slab(o[::-1] if s > 0 else o, t, mat, c, bevel, panel, seg=1)
            for a, b in bolts:
                bolt(-s * a, -t, b, .045)


def lit(f, z, x, w, h=.05, mat='lamp'):
    for fr, _ in both(x, f, z):
        with fr:
            lampbar(w, h, mat)


def hoop(pts, mat, seg=26, bevel=.01):
    """An open ring along the weapon, from (radius, forwards) points."""
    lathe([*pts, pts[0]], mat, seg, 'y', bevel)


def ring(f, r, mat='ochre', w=.2, seg=20, x=0, z=0):
    """A collar around something round."""
    with at(x, 0, z):
        hoop([(r * .7, f - w / 2), (r, f - w * .32), (r, f + w * .32), (r * .7, f + w / 2)], mat, seg, .012)


def grip(back=.85, front=.6, mat='rubber', r=.155):
    lathe([(r * .8, -back), (r * .8, front)], 'gun', 14, 'y')
    for i in range(8):
        cyl(0, .43 - i * .123, 0, r, .09, mat, 'y', .016, 12)


def pommel(back=.85, r=.25, mat='dark', glow='lamp'):
    lathe([(.12, -back - .3), (r * .8, -back - .27), (r, -back - .1), (r * .92, -back + .06), (.13, -back + .14)], mat, 10, 'y', .018)
    cyl(0, back + .3, 0, .085, .04, glow, 'y', 0, 12)


def blade(top, low, f0, L, t=.09, mat='blade', bev=.38, n=16, thin=.5):
    """A blade with a flat spine and a ground edge. top and low: heights along it, from 0 at the guard to 1 at the point."""
    rings = []
    for i in range(n + 1):
        u = i / n
        a, b, k = top(u), low(u), t * (1 - u * thin)
        a = max(a, b + .03)
        m, y = b + (a - b) * bev, -(f0 + L * u)
        rings.append([(-k, y, a), (k, y, a), (k, y, m), (0, y, b), (-k, y, m)])
    loft(rings, mat, .007)


def teeth(top, f0, L, us, size=.13, w=.03, mat='blade', up=1):
    for u in us:
        with at(0, -(f0 + L * u), top(u)):
            hull([(x, a, b * up) for x in (-w, w) for a, b in ((-size * .9, -.05), (size, -.05))] + [(0, size * .9, size * up)], mat, .006)


def sleeve(main, second, glow='lamp', r=.86, L=2.5, trim='ochre'):
    """Armoured cuff that swallows the fist. Runs from 1.2 behind the wrist to L - 1.2 in front of it."""
    k, e = r / .96, L - 1.2
    loft([O(.72 * k, .72 * k, .23, -1.15), O(.84 * k, .84 * k, .27, -.98), O(.96 * k, .96 * k, .32, e - .16), O(.86 * k, .86 * k, .29, e)], 'dark', .03, 1, trim='gun')
    for a, m in ((0, main), (90, second), (180, main), (270, second)):
        with at(ry=a), at(0, -.05, .9 * k, rx=-90):
            slab([(-.6 * k, -.92), (.6 * k, -.92), (.58 * k, e - .5), (.32 * k, e - .08), (-.32 * k, e - .08), (-.58 * k, e - .5)], .17, m, .07, .022, 2, seg=1)
            with at(0, -.17, -.3):
                lampbar(.5 * k, .06, glow)
    for a in (45, 135, 225, 315):
        with at(ry=a):
            box(0, -.1, .98 * k, .2, 1.5, .14, 'gun', .02)
    hoop([(.7 * k, e - .1), (.98 * k, e), (.98 * k, e + .2), (.82 * k, e + .3), (.7 * k, e + .22)], trim, 26, .018)
    for s in (-1, 1):
        pipe([P(s * .45, -.95, -.86 * k), P(s * .56, -.1, -1.12 * k), P(s * .45, e - .05, -.86 * k)], .08, 'blood' if s > 0 else 'rubber')


# ------------------------------------------------------------------ knives and swords
def knife():
    """Paring shiv: a snapped galley blade bolted into a clamp, with a motor that makes it buzz."""
    grip(.85, .55, 'cable')
    pommel(.85, .23)
    loft([O(.14, .28, .06, .5), O(.2, .4, .08, .6), O(.2, .42, .08, 1.0), O(.13, .34, .05, 1.14)], 'dark', .02, 1, trim='gun')
    cheek([(.64, -.3), (1.0, -.34), (1.1, .08), (.92, .3), (.66, .3)], .2, .06, 'red', bolts=((.76, -.16), (.76, .18)))
    top, low = spline([(0, .3), (.4, .37), (.76, .24), (1, -.02)]), spline([(0, -.32), (.3, -.4), (.72, -.32), (1, -.06)])
    blade(top, low, 1.05, 3.75, .1)
    teeth(top, 1.05, 3.75, [.16 + .05 * i for i in range(6)], .1)
    cheek([(1.1, -.14), (2.2, -.1), (2.5, .06), (2.3, .22), (1.1, .24)], .09, .07, 'dark', bolts=((1.24, .12), (1.24, -.02), (2.2, .1)))
    lit(1.72, .06, .165, .66, .05)
    cyl(0, -.9, .54, .14, .62, 'gun', 'y', .02, 16)
    for f in (.72, 1.08):
        ring(f, .17, 'ochre', .07, 14, z=.54)
    tube([P(0, .6, .54), P(0, .1, .66), P(0, -.5, .5), P(0, -.95, .2)], .04, 'blood')


def siphon():
    """Siphon shiv: two hollow fangs with a juice line between them, and a flask that fills."""
    grip(.85, .55, 'rubber')
    pommel(.85, .24, 'plum', 'juice')
    loft([O(.16, .3, .07, .5), O(.24, .46, .1, .64), O(.24, .46, .1, 1.05), O(.16, .38, .06, 1.2)], 'dark', .02, 1, trim='gun')
    cheek([(.68, -.34), (1.02, -.4), (1.12, .1), (.95, .34), (.7, .34)], .24, .06, 'plum')
    for m in (1, -1):
        a = spline([(0, .4), (.35, .46), (.8, .24), (1, .09)])
        b = spline([(0, .1), (.35, .15), (.75, .08), (1, .04)])
        with at(0, 0, 0, ry=0 if m > 0 else 180):
            blade(a, b, 1.1, 3.7, .09, 'blade', .3)
            teeth(a, 1.1, 3.7, (.2, .3, .4), .12)
    tube([P(0, 1.0, 0), P(0, 4.0, 0)], .085, 'juice', 12, straight=True)
    lathe([(.06, 3.94), (.12, 3.98), (.12, 4.1), (.03, 4.35), (0, 4.4)], 'gun', 12, 'y', .01)
    for f in (1.5, 2.2, 2.9, 3.6):
        loft([O(.12, .2, .04, f - .05), O(.12, .2, .04, f + .05)], 'gun', .012)
    # flask on top of the guard
    with at(0, 0, .72):
        lathe([(0, .2), (.22, .2), (.24, .26), (.24, 1.3), (.2, 1.36), (0, 1.36)], 'juice', 20, 'y')
        for f in (.12, .5, .9, 1.32):
            ring(f, .3, 'dark' if f in (.12, 1.32) else 'gun', .13 if f in (.12, 1.32) else .05, 18)
        for a in range(0, 360, 90):
            with at(ry=a + 45):
                box(0, -.72, .27, .05, 1.2, .04, 'gun', .008)
    pipe([P(0, .1, .72), P(0, -.4, .74), P(0, -.95, .5), P(0, -1.12, .12)], .055, 'blood')
    pipe([P(0, 1.42, .72), P(0, 1.7, .66), P(0, 1.72, .4)], .05, 'blood')


def saber():
    """Quartermaster saber: a long curved cavalry blade with a caged guard and a lit fuller."""
    grip(.9, .5, 'rubber')
    pommel(.9, .24, 'ochre')
    lathe([(.18, .5), (.5, .56), (.6, .5), (.64, .54), (.5, .66), (.2, .72)], 'ochre', 24, 'y', .014)
    strap([P(0, .56, -.55), P(0, .1, -.66), P(0, -.5, -.6), P(0, -1.0, -.2)], .2, .06, 'ochre', lambda p: V((0, 0, p[2] - .1)))
    for s in (-1, 1):
        strap([P(s * .4, .56, -.38), P(s * .34, .0, -.46), P(0, -.9, -.24)], .09, .045, 'gun', lambda p: V((p[0], 0, p[2])))
    loft([O(.15, .26, .05, .66), O(.17, .3, .06, .78), O(.17, .3, .06, 1.3), O(.11, .24, .04, 1.45)], 'dark', .016, 1, trim='gun')
    cheek([(.82, -.2), (1.25, -.18), (1.36, .02), (1.22, .2), (.82, .2)], .17, .05, 'tide', bolts=((.92, 0),))
    rise = lambda u: .95 * u * u - .1 * u
    top = lambda u: rise(u) + spline([(0, .24), (.5, .22), (.85, .2), (1, .0)])(u)
    low = lambda u: rise(u) + spline([(0, -.26), (.5, -.24), (.82, -.2), (1, -.04)])(u)
    blade(top, low, 1.35, 4.2, .085, 'blade', .42, 20)
    for s in (-1, 1):
        tube([P(s * .083, 1.35 + 4.2 * u, rise(u) + .08) for u in (.02, .2, .4, .58)], .026, 'lamp', 6)
        for u in (.0, .6):
            box(s * .08, -(1.35 + 4.2 * u), rise(u) + .08, .06, .12, .12, 'gun', .01)
    teeth(top, 1.35, 4.2, (.78, .83, .88), .1)


def chopper(face, spine, storm):
    """The two cleavers: a slab of a blade with a grip of bone, and something on its spine that drives it down."""
    grip(.35, .35, 'cable' if not storm else 'rubber', .16)
    for m in (-1, 1):  # knuckle end of the bone, or a capacitor
        if storm:
            continue
        blob(P(0, -1.12, m * .14), .2, 'bone', (.9, 1, 1), .14, 3 + m)
    if storm:
        lathe([(.12, -1.1), (.22, -1.06), (.24, -.9), (.24, -.45), (.16, -.38)], 'dark', 16, 'y', .015)
        for i in range(4):
            ring(-.98 + i * .15, .28, 'copper', .08, 16)
        cyl(0, 1.12, 0, .13, .08, 'coolant', 'y', 0, 14)
    else:
        lathe([(.15, -1.1), (.13, -.8), (.15, -.4)], 'bone', 14, 'y')
    lathe([(.16, .42), (.27, .5), (.3, .75), (.22, .92)], 'dark', 14, 'y', .018)
    # tang: two plates that hold the blade
    loft([O(.17, .3, .06, .7), O(.21, .42, .08, .85), O(.21, .46, .08, 1.35), O(.15, .4, .05, 1.5)], 'dark', .02, 1, trim='gun')
    f0, f1, hi, lo, m = 1.2, 4.9, .62, -1.12, -.62
    body = [(f0, hi - .1), (f0 + .14, hi), (f1 - .3, hi), (f1, hi - .26), (f1 + .06, m), (f0 + .02, m)]
    for s in (-1, 1):
        with at(0, 0, 0, rz=90 * s):
            o = [(-s * a, b) for a, b in body]
            slab(o[::-1] if s > 0 else o, .13, 'blade', .05, .016, 2, seg=1)
    # ground edge
    e = [(f0 + .02, m + .06), (f1 + .06, m + .06), (f1 + .04, lo + .1), (f1 - .12, lo), (f0 + .3, lo), (f0 + .04, lo + .16)]
    k = [.115, .115, .012, .008, .008, .012]
    loft([[(q * w, -a, b) for (a, b), w in zip(e, k)] for q in (-1, 1)], 'blade', .006)
    for i, f in enumerate((1.9, 2.6, 3.5, 4.2)):  # chipped edge
        with at(0, -f, lo + .015):
            hull([(x, a, b) for x in (-.012, .012) for a, b in ((-.08, -.02), (.06, -.02), (0, .06 + .02 * (i % 2)))], 'gap', 0)
    cheek([(1.7, -.42), (3.0, -.42), (3.24, -.1), (3.05, .34), (1.7, .34)], .13, .06, face, .05, panel=1, bolts=((1.82, -.3), (1.82, .22), (2.95, -.3), (2.9, .22)))
    for fr, s in both(.13, 4.25, .18):  # hanging hole with a steel rim
        with fr, at(rx=90):
            rim = [(.2, 0), (.31, .01), (.31, .07), (.2, .08)]
            lathe([*rim, rim[0]], 'steel', 22, bevel=.008)
            lathe([(0, .012), (.21, .012)], 'gap', 20)
    if storm:
        for fr, s in both(.19, 2.35, -.04):
            with fr:
                for o in ([(-.04, .3), (.18, .3), (.02, -.02), (-.18, -.02)], [(.0, .06), (.2, .06), (-.14, -.36)]):
                    slab(o, .03, 'coolant', .004, 0)
        box(0, -3.0, .78, .22, 3.2, .16, 'dark', .02)
        for i in range(9):
            with at(0, -(1.7 + i * .33), .98):
                lathe([(.12, -.1), (.2, -.09), (.2, .09), (.12, .1)], 'copper', 16, 'y', .012)
        tube([P(0, 1.5, .98), P(0, 4.6, .98)], .1, 'coolant', 12, straight=True)
        lathe([(.1, 4.5), (.22, 4.55), (.22, 4.75), (.08, 4.9)], 'gun', 14, 'y', .012)
        for s in (-1, 1):
            tube([P(s * .105, 1.4 + i * .355, m + .02 + (.05 if i % 2 else -.05)) for i in range(11)], .024, 'coolant', 6, straight=True)
        pipe([P(0, 1.4, .98), P(0, .8, .86), P(0, .2, .56), P(0, -.6, .32)], .055, 'cable')
    else:
        # two boosters on the spine push the blade down
        box(0, -3.1, .74, .24, 2.6, .18, 'dark', .02, 1)
        for f in (2.5, 3.6):
            with at(0, -f, .84, rx=180):
                nozzle(.26, .5)
            for s in (-1, 1):
                piston(P(s * .2, f - .55, .8), P(s * .2, f - .18, 1.06), .05)
        for fr, s in both(.13, 2.9, .5):
            with fr:
                stripes([(-1.0, -.07), (1.0, -.07), (1.0, .07), (-1.0, .07)], .02)
        pipe([P(.0, 1.9, .84), P(0, 1.3, .86), P(0, .8, .5)], .06, 'blood')


def cleaver():
    """Bone cleaver: a slab of steel on a leg bone, with two boosters on its spine."""
    chopper('red', 'dark', False)


def thunder():
    """Thunder cleaver: the same slab wound with copper, its edge crackling with charge."""
    chopper('tide', 'dark', True)


# ------------------------------------------------------------------ prongs and poles
def fork():
    """Ration fork: a mess-hall fork at mech size, on a braced pole."""
    grip(.6, .9, 'rubber')
    lathe([(.1, -1.5), (.13, -1.45), (.13, 1.9)], 'gun', 14, 'y')
    pommel(1.4, .22, 'ochre')
    ring(-.75, .2, 'dark', .16)
    ring(1.0, .23, 'ochre', .2)
    loft([O(.12, .14, .04, 1.1), O(.16, .2, .06, 1.3), O(.16, .22, .06, 1.9), O(.12, .5, .05, 2.4), O(.12, .8, .05, 2.75), O(.1, .8, .04, 2.95)], 'dark', .018, 1, trim='gun')
    cheek([(1.5, -.12), (2.0, -.18), (2.62, -.62), (2.84, -.62), (2.84, .62), (2.62, .62), (2.0, .18), (1.5, .12)], .13, .06, 'cream', .04, bolts=((2.72, -.48), (2.72, .48), (1.66, 0)))
    lit(2.36, 0, .2, .4, .06)
    for i, z in enumerate((-.7, -.235, .235, .7)):
        L = 2.35 if i in (1, 2) else 2.15
        w = lambda u: .115 * (1 - .5 * u) if u < .84 else .115 * .58 * (1 - (u - .84) / .16) + .006
        bow = lambda u: z * (1 + .1 * math.sin(u * math.pi)) + 0
        loft([[(a * w(u) * .8, -(2.8 + L * u), bow(u) + b * w(u)) for a, b in ((-1, -.5), (-.5, -1), (.5, -1), (1, -.5), (1, .5), (.5, 1), (-.5, 1), (-1, .5))] for u in (0, .2, .45, .7, .84, .93, 1)], 'blade', .006)
        box(0, -2.98, z, .26, .16, .3, 'gun', .015)
    for s in (-1, 1):
        piston(P(s * .19, 1.2, 0), P(s * .17, 2.3, s * .42), .06)
    for s in (-1, 1):  # raw muscle that pulls the head round, and a hot root under the tines
        salmon([P(s * .17, 1.15, 0), P(s * .27, 1.75, .04), P(s * .25, 2.3, .3)], .15, .1, (s, 0, 0), 2 + s, (.4, .3))
        salmon([P(s * .17, 1.15, -.04), P(s * .26, 1.8, -.12), P(s * .24, 2.35, -.36)], .13, .09, (s, 0, 0), 6 + s, (.4, .3))
    box(0, -2.93, 0, .2, .07, 1.2, 'lamp', .01)


def skewer():
    """Kebab skewer: a lance with its rations clamped along the shaft."""
    grip(.6, .7, 'cable')
    lathe([(.09, -1.4), (.11, -1.35), (.11, 5.0)], 'gun', 12, 'y')
    pommel(1.3, .21, 'ochre')
    lathe([(.16, .72), (.42, .8), (.5, .92), (.42, 1.02), (.16, 1.08)], 'ochre', 20, 'y', .014)
    for i, f in enumerate((1.24, 1.98, 2.66, 3.3, 3.98, 4.62)):
        lathe([(.14, f - .05), (.36, f - .045), (.4, f), (.36, f + .045), (.14, f + .05)], 'dark', 18, 'y', .01)
        for a in range(4):
            with at(ry=a * 90 + 45), at(0, -f - .05, .3):
                bolt(0, 0, 0, .04)
    loaf(.6, .46, -1.31, 4, .04, .5, 1)
    salmon([P(0, 2.32, -.6), P(0, 2.34, 0), P(0, 2.3, .6)], .3, .42, (-1, 0, 0), 4, (.6, .6))
    blob(P(0, 2.98, 0), .44, 'pea', (1, .66, 1), .1, 6)
    salmon([P(0, 3.66, .6), P(0, 3.62, 0), P(0, 3.66, -.6)], .3, .4, (1, 0, 0), 9, (.6, .6))
    blackberry(P(0, 4.3, 0), (.42, .28, .42), 26, 8)
    # spearhead
    for a in (0, 90, 180, 270):
        with at(ry=a):
            hull([(x, -f, z) for x, f, z in ((-.045, 4.7, .06), (.045, 4.7, .06), (-.035, 5.15, .3), (.035, 5.15, .3), (0, 6.25, 0), (-.03, 4.86, .1), (.03, 4.86, .1))], 'blade', .008)
    ring(4.78, .2, 'gun', .2, 14)
    for s in (-1, 1):  # rails that carry the load past the food
        with at(ry=90 * s):
            tube([P(0, .95, .42), P(0, 1.3, .56), P(0, 4.5, .54), P(0, 4.74, .2)], .035, 'gun', 7)


def brand():
    """Kiln brand: a furnace on a pole that heats the iron at its end."""
    grip(.6, .55, 'rubber')
    lathe([(.11, -1.3), (.13, -1.26), (.13, .9)], 'gun', 12, 'y')
    pommel(1.2, .24, 'dark')
    # kiln
    loft([O(.26, .26, .09, .7), O(.44, .46, .14, .9), O(.47, .5, .15, 2.1), O(.34, .36, .11, 2.36)], 'dark', .025, 2, trim='gun')
    for fr, s in both(.46, 1.5, 0):
        with fr:
            vent(0, 0, 0, .9, .6, 4, 'ochre', 'butter')
    with at(0, -1.5, .5, rx=90):
        with at(rx=-90):
            box(0, 0, .04, .5, 1.0, .1, 'red', .02, 1)
    for f in (1.12, 1.86):  # stacks
        with at(0, -f, .5):
            lathe([(.13, 0), (.13, .4), (.17, .44), (.17, .56), (.1, .56), (.1, .3), (0, .28)], 'gun', 14, bevel=.01)
            lathe([(0, .4), (.1, .4)], 'butter', 12)
    # rods to the iron, glowing towards the end
    for z in (-.2, .2):
        tube([P(0, 2.3, z), P(0, 3.4, z)], .08, 'gun', 10, straight=True)
        tube([P(0, 3.35, z), P(0, 4.45, z * 1.6)], .075, 'butter', 10, straight=True)
    loft([O(.12, .34, .05, 3.3), O(.14, .36, .05, 3.42)], 'dark', .012)
    # the iron: a ring with a cross, tilted to be seen from the side
    with at(*P(0, 4.62, 0), rx=90):
        for mat, o in (('butter', [(.52, -.1), (.72, -.1), (.74, .1), (.54, .12)]), ('dark', [(.46, -.16), (.76, -.18), (.8, -.1), (.8, .0), (.76, .02), (.76, -.08), (.46, -.08)])):
            lathe([*o, o[0]], mat, 26, bevel=.01)
        for a in (0, 60, 120):
            with at(rz=a):
                box(0, 0, -.06, 1.3, .16, .14, 'gun', .012)
                box(0, 0, .04, 1.1, .1, .14, 'butter', .01)
    for i in range(6):  # spikes round the rim
        a = TAU * i / 6
        with at(*P(.76 * math.cos(a), 4.62, .76 * math.sin(a)), ry=90 - math.degrees(a)):
            lathe([(.09, 0), (.07, .08), (0, .3)], 'blade', 8)
    pipe([P(.3, 1.0, -.44), P(.36, .4, -.6), P(.2, -.4, -.5), P(.06, -1.0, -.16)], .06, 'cable')


# ------------------------------------------------------------------ pans
def pan(face, rim, fire):
    """The two skillets. The bowl faces the side, so what is burning in it shows."""
    grip(.7, .6, 'rubber')
    pommel(.75, .24, 'ochre')
    lathe([(.14, .5), (.22, .58), (.22, .74), (.15, .8)], 'ochre', 16, 'y', .012)
    loft([O(.1, .17, .04, .7), O(.12, .2, .05, .9), O(.12, .24, .05, 1.7), O(.16, .42, .06, 2.0)], 'dark', .015, 1, trim='gun')
    cheek([(1.0, -.12), (1.7, -.14), (1.96, -.3), (1.96, .3), (1.7, .14), (1.0, .12)], .12, .05, face, bolts=((1.12, 0), (1.84, .18), (1.84, -.18)))
    f, R = 3.28, 1.42
    with at(0, -f, 0, ry=-90):  # +Z here looks out of the bowl
        lathe([(0, -.34), (.98, -.34), (1.16, -.26), (R - .04, .26), (R + .05, .3), (R + .05, .42), (R - .08, .42), (1.08, -.08), (0, -.1)], 'copper' if fire else 'dark', 40, bevel=.012)
        lathe([(0, .1), (.6, .12), (1.17, .1)], 'butter', 30)
        rnd = random.Random(5 if fire else 2)
        for i in range(9 if fire else 13):  # slag, or coals
            a, r = i * 2.4, (.25 + .75 * ((i + .5) / 13) ** .5) * .98
            k = rnd.uniform(.12, .24)
            with at(r * math.cos(a), r * math.sin(a), .12, rz=rnd.uniform(0, 360)):
                rock = [(k * 1.2 * math.cos(TAU * j / 7) * rnd.uniform(.7, 1.15), k * 1.2 * math.sin(TAU * j / 7) * rnd.uniform(.7, 1.15)) for j in range(7)]
                hull([(x, y, -.04) for x, y in rock] + [(x * .7, y * .7, k * rnd.uniform(.25, .5)) for x, y in rock], 'frame', .015)
        # armour round the rim
        n = 8
        for i in range(n):
            if i == 0 and not fire:
                continue
            with at(rz=360 * (i + .5) / n + 90):
                w = R * math.tan(math.pi / n) - .05
                hull([(x * w * q, -R * e, z) for x in (-1, 1) for q, e, z in ((.96, .92, -.2), (1, 1.1, .02), (1, 1.1, .3), (.94, 1.0, .38))], rim if i % 2 else 'dark', .022, 1)
                bolt(0, -R * 1.1, .16, .05)
        # underside: a burner ring behind a guard
        lathe([(.42, -.36), (.62, -.36), (.62, -.41), (.42, -.41)], 'butter', 26)
        lathe([(0, -.34), (.34, -.34), (.38, -.44), (.3, -.5), (0, -.5)], 'gun', 20, bevel=.012)
        for a in range(0, 360, 60):
            with at(rz=a):
                box(.72, 0, -.4, .74, .12, .12, 'gun', .015)
        if fire:
            for i in range(10):  # jets all the way round
                a = 360 * i / 10
                with at(rz=a), at(R * .82, 0, .34, ry=18):
                    lathe([(.1, 0), (.13, .1), (.13, .28), (.09, .28), (.08, .16), (0, .15)], 'gun', 12, bevel=.008)
                    lathe([(0, .2), (.085, .2)], 'lamp', 10)
    if fire:
        with at(0, 0, -.5):  # fuel bottle under the handle
            lathe([(0, .5), (.18, .54), (.22, .66), (.22, 1.4), (.16, 1.52), (.08, 1.56), (0, 1.56)], 'red', 18, 'y', .01)
            for f_ in (.72, 1.3):
                ring(f_, .25, 'gun', .07, 16)
        pipe([P(0, 1.6, -.5), P(0, 1.95, -.56), P(-.12, 2.1, -.4)], .05, 'cable')
    else:
        for s in (-1, 1):
            piston(P(s * .16, .95, -.1), P(s * .2, 1.98, -.42), .055)


def skillet():
    """Slag skillet: an armoured pan full of molten slag."""
    pan('cream', 'teal', False)


def flambe():
    """Flambé skillet: a copper pan with gas jets around the rim."""
    pan('red', 'red', True)


# ------------------------------------------------------------------ machines
def saw():
    """Arc saw: a rescue saw with a disc as tall as a man."""
    grip(.6, .5, 'rubber')
    pommel(.7, .2)
    loft([O(.2, .24, .07, .45), O(.34, .42, .12, .62), O(.36, .46, .12, 1.5), O(.26, .34, .09, 1.74)], 'dark', .025, 2, trim='gun')
    cheek([(.7, -.34), (1.4, -.38), (1.62, -.05), (1.42, .36), (.7, .34)], .36, .07, 'red', .05, bolts=((.82, .2), (.82, -.2)))
    for fr, s in both(.43, 1.12, .0):
        with fr:
            vent(0, 0, 0, .5, .34, 3)
    cyl(0, -1.05, .56, .2, .8, 'gun', 'y', .02, 18)
    for f in (.7, 1.4):
        ring(f, .24, 'ochre', .1, 16, z=.56)
    # arm to the hub, on both sides of the disc
    c = P(0, 3.35, 0)
    cheek([(1.4, -.16), (3.1, -.13), (3.4, -.02), (3.4, .12), (3.1, .2), (1.4, .26)], .16, .1, 'dark', .04, bolts=((1.6, .06), (2.4, .05)))
    for fr, s in both(.24, 3.35, 0):
        with fr, at(rx=90):
            lathe([(.34, -.04), (.36, .06), (.24, .14), (0, .16)], 'ochre', 20, bevel=.012)
            lathe([(.12, .14), (.12, .2), (0, .22)], 'gun', 6)
    # guard over the back half of the disc
    R = 1.42
    for i in range(7):
        a0, a1 = math.radians(62 + i * 24), math.radians(62 + i * 24 + 22.6)
        pts = [(x, c.y - q * math.cos(a), c.z + q * math.sin(a)) for x in (-.17, .17) for q in (R * .86, R * 1.12) for a in (a0, a1)]
        hull(pts, 'red' if i % 2 == 0 else 'hazard', .02, 1 if i % 2 == 0 else 0)
    for s in (-1, 1):
        tube([P(s * .19, 3.35 + R * .98 * math.cos(math.radians(a)), R * .98 * math.sin(math.radians(a))) for a in range(64, 232, 14)], .035, 'gun', 7)
    pipe([P(0, .7, .74), P(0, .1, .84), P(0, -.6, .56), P(0, -.95, .14)], .06, 'cable')
    with part('sawSpin'), at(*c, ry=90):
        n = 18
        prof = []
        for i in range(n):
            for d, q in ((0, .9), (.34, 1.06), (.52, 1.04), (.6, .9)):
                a = TAU * (i + d) / n
                prof.append((R * q * math.cos(a), R * q * math.sin(a)))
        loft([[(a, b, z) for a, b in prof] for z in (-.045, .045)], 'steel', .008)
        for z in (-1, 1):
            lathe([(.5, z * .05), (.5, z * .085), (.42, z * .1), (0, z * .1)] if z > 0 else [(0, -.1), (.42, -.1), (.5, -.085), (.5, -.05)], 'dark', 28)
            for i in range(6):
                a = TAU * i / 6
                with at(.86 * math.cos(a), .86 * math.sin(a), 0):
                    lathe([(0, .052), (.14, .052)], 'gap', 14)
                    lathe([(.14, -.052), (0, -.052)], 'gap', 14)
        lathe([(R * .945, -.028), (R * .955, 0), (R * .945, .028)], 'lamp', 40)


def crustmaul():
    """Crust maul: a stale loaf between two spiked iron caps."""
    grip(.6, .7, 'cable', .2)
    lathe([(.12, -1.5), (.15, -1.45), (.15, 3.4)], 'gun', 14, 'y')
    pommel(1.4, .27, 'ochre')
    for f in (1.0, 1.9, 2.7):
        ring(f, .24, 'ochre' if f == 1.9 else 'dark', .2)
    cheek([(1.15, -.1), (2.6, -.1), (2.6, .1), (1.15, .1)], .14, .06, 'patch', .03, bolts=((1.3, 0), (2.45, 0)))
    f = 4.05
    with at(0, -f, 1.28, rx=90):
        loaf(2.56, .8, 0, 6, .05, .4, 2)
    for s in (-1, 1):
        with at(0, -f, s * 1.0, rx=0 if s > 0 else 180):
            lathe([(.86, -.12), (.95, 0), (.95, .3), (.82, .5), (0, .56)], 'dark', 12, bevel=.03)
            lathe([(.96, .06), (1.0, .08), (1.0, .2), (.96, .22)], 'ochre', 12, bevel=.01)
            for i in range(5):
                a = TAU * i / 5
                with at(.5 * math.cos(a), .5 * math.sin(a), .5):
                    lathe([(.17, 0), (.15, .08), (.12, .12), (0, .44)], 'blade', 8)
            with at(0, 0, .54):
                lathe([(.2, 0), (.18, .1), (.14, .14), (0, .5)], 'blade', 8)
    # yoke that ties caps and shaft together
    for a in (0, 90, 180, 270):
        with at(0, -f, 0, rz=a + 45):
            box(.84, 0, 0, .12, .24, 2.1, 'gun', .02)
    hull([(x, -f + y, z) for x in (-.4, .4) for y, z in ((.66, -.42), (1.05, -.24), (1.05, .24), (.66, .42))], 'dark', .03, 1, trim='gun')
    lit(f - .9, 0, .41, .2, .28)


def carrion():
    """Carrion engine: a bone-toothed wheel driven by raw muscle."""
    grip(.5, .5, 'rubber')
    lathe([(.13, -1.0), (.16, -.4)], 'bone', 12, 'y')
    for m in (-1, 1):
        blob(P(0, -1.12, m * .15), .22, 'bone', (.9, 1, 1), .14, 8 + m)
    loft([O(.24, .28, .08, .5), O(.42, .5, .14, .72), O(.44, .56, .15, 1.5), O(.36, .44, .12, 1.8)], 'dark', .028, 2, trim='gun')
    cheek([(.8, -.36), (1.4, -.42), (1.64, 0), (1.42, .42), (.8, .38)], .44, .08, 'red', .05, bolts=((.92, .2), (.92, -.2)))
    for fr, s in both(.52, 1.16, 0):
        with fr:
            vent(0, 0, 0, .5, .36, 3, 'dark', 'juice')
    for s in (-1, 1):  # stacks
        with at(s * .22, -1.0, .5, rx=20):
            lathe([(.13, 0), (.13, .7), (.18, .74), (.18, .9), (.11, .9), (.1, .5), (0, .48)], 'gun', 14, bevel=.01)
    R, f = 1.3, 3.3
    cheek([(1.5, -.2), (3.2, -.18), (3.5, 0), (3.2, .22), (1.5, .28)], .3, .12, 'dark', .04, bolts=((1.7, .04), (2.3, .03)))
    for fr, s in both(.42, f, 0):
        with fr, at(rx=90):
            lathe([(.36, -.02), (.38, .08), (.24, .18), (0, .2)], 'ochre', 20, bevel=.012)
            lathe([(.16, .19), (.12, .24), (0, .25)], 'juice', 16)
    for s in (-1, 1):  # muscles that pull the arm
        for i, (z0, z1) in enumerate(((.5, .3), (-.5, -.26))):
            taper([P(s * .3, 1.4, z0), P(s * .44, 2.2, z0 * 1.12), P(s * .36, 3.1, z1)], .19, .09, 'tendon', 12, .12, .1, i)
        tube([P(s * .42, 1.3, .62), P(s * .52, 2.2, .72), P(s * .4, 3.2, .4)], .045, 'juice', 8)
    out = lambda a, r, x: P(x, f + r * math.cos(a), r * math.sin(a))
    for i in range(5):  # a rib cage over the back of the wheel
        a = math.radians(78 + i * 24)
        for s in (-1, 1):
            taper([out(a, .42, s * .44), out(a, .9, s * .5), out(a, 1.4, s * .42), out(a, 1.74, s * .22), out(a, 1.84, s * .02)], .075, .06, 'bone', 9, .12, .08, i)
        blob(out(a, 1.86, 0), .13, 'bone', bumps=.14, seed=i)
    taper([out(math.radians(70 + i * 9), 1.86, 0) for i in range(14)], .06, .06, 'tendon', 8, .14)
    with part('carrionSpin'), at(0, -f, 0, ry=90):
        lathe([(0, -.16), (.5, -.16), (.56, -.1), (R * .8, -.1), (R * .86, -.16), (R * .94, -.14), (R * .94, .14), (R * .86, .16), (R * .8, .1), (.56, .1), (.5, .16), (0, .16)], 'dark', 36, bevel=.014)
        n = 12
        for i in range(n):
            with at(rz=360 * i / n):
                hull([(R * .88, y, z) for y in (-.16, .16) for z in (-.1, .1)] + [(R * 1.08, -.02, z) for z in (-.07, .07)] + [(R * 1.3, -.2, 0)], 'bone', .015)
                box(R * .66, 0, 0, .34, .1, .26, 'gun', .015)


# ------------------------------------------------------------------ sleeves
def talons():
    """Razor talons: four long claws on a violet gauntlet."""
    sleeve('plum', 'wine', 'juice', .84, 2.35, 'plate')
    for i, (x, z, up) in enumerate(((-.56, .3, 1), (0, .56, 1), (.56, .3, 1), (0, -.6, -1))):
        k = 1 if i < 3 else .74
        with at(x, -1.35, z):
            with at(ry=90):
                lathe([(.26, -.2), (.3, -.1), (.3, .1), (.26, .2)], 'gun', 16, bevel=.012)
        shard(P(x, 1.3, z + .1 * up), P(x * 1.1, 1.4 + 3.5 * k, z + .16 * up), (0, 0, up), .24, .24, 'blade', .06, .22, .6, bolts=2)
        taper([P(x, 1.15, z + .22 * up), P(x, 1.8, z + .44 * up), P(x * 1.05, 2.5, z + .34 * up)], .07, .03, 'tendon', 8)
    lathe([(.62, 1.1), (.62, 1.22), (.4, 1.24), (.34, 1.3), (.3, 1.22), (0, 1.2)], 'dark', 24, 'y', .012)
    lathe([(.3, 1.2), (.26, 1.33), (.14, 1.4), (0, 1.42)], 'juice', 18, 'y')


def breacher():
    """Breacher ram: a pile driver with a wedge for doors, hulls and heads."""
    sleeve('red', 'patch', 'lamp', .92, 2.4)
    lathe([(.62, 1.3), (.66, 1.4), (.66, 1.75), (.5, 1.85)], 'gun', 22, 'y', .015)
    lathe([(.4, 1.7), (.4, 3.4)], 'steel', 20, 'y')
    for f in (2.0, 2.3, 2.6):
        ring(f, .5, 'dark', .16, 18)
    for a in range(45, 405, 90):
        with at(ry=a):
            piston(P(0, 1.25, .86), P(0, 3.35, .62), .085)
    # head
    loft([O(.62, .62, .2, 3.1), O(.94, .94, .3, 3.32), O(1.0, 1.0, .32, 3.9), O(.8, .8, .26, 4.12)], 'dark', .035, 2, trim='gun')
    for a in range(0, 360, 90):
        with at(ry=a), at(0, -3.62, .98):
            hull([(x, y, z) for x, y, z in ((-.5, .26, 0), (.5, .26, 0), (-.5, -.26, 0), (.5, -.26, 0), (-.42, .2, .1), (.42, .2, .1), (-.42, -.2, .1), (.42, -.2, .1))], 'hazard' if a % 180 else 'red', .012)
    hull([P(x, f, z) for x, f, z in ((-.74, 4.05, -.74), (.74, 4.05, -.74), (-.74, 4.05, .74), (.74, 4.05, .74), (-.6, 5.0, -.07), (.6, 5.0, -.07), (-.6, 5.0, .07), (.6, 5.0, .07))], 'blade', .03, 1)
    for s in (-1, 1):  # boosters
        with at(s * .98, .95, .0, rx=-90):
            nozzle(.3, .6)
        cyl(s * .98, .2, 0, .24, 1.6, 'gun', 'y', .03, 18)
        for f in (-.4, .3):
            ring(f, .29, 'ochre', .12, 16, x=s * .98)


def splicer():
    """Splicer claw: three jointed fingers strung with sinew, and a needle in the palm."""
    sleeve('shell', 'tide', 'juice', .84, 2.3, 'gun')
    lathe([(0, 1.4), (.44, 1.36), (.5, 1.2)], 'juice', 20, 'y')
    lathe([(.16, 1.3), (.13, 2.0), (.07, 2.1), (0, 3.2)], 'steel', 12, 'y')
    for a in (0, 120, 240):
        with at(ry=a):
            with at(0, -1.25, .74, ry=90):
                lathe([(.24, -.26), (.28, -.2), (.28, .2), (.24, .26)], 'gun', 16, bevel=.012)
            hull([P(x, f, z) for x in (-.17, .17) for f, z in ((1.3, .56), (1.2, .94), (2.7, 1.2), (2.65, 1.5), (2.0, 1.36))], 'dark', .025, 1, trim='gun')
            hull([P(x, f, z) for x in (-.13, .13) for f, z in ((1.45, 1.04), (2.5, 1.5), (2.45, 1.6), (1.6, 1.2))], 'tide', .02)
            with at(0, -2.72, 1.32, ry=90):
                lathe([(.2, -.24), (.24, -.18), (.24, .18), (.2, .24)], 'ochre', 16, bevel=.012)
            shard(P(0, 2.7, 1.36), P(0, 4.7, .34), (0, -.5, 1), .2, .24, 'blade', .08, .25, .7, bolts=0)
            for s in (-1, 1):
                taper([P(s * .2, 1.2, .8), P(s * .24, 1.9, .98), P(s * .2, 2.7, 1.24)], .1, .05, 'tendon', 9, .12, .1, a)
            tube([P(0, 1.3, .5), P(0, 2.0, .9), P(0, 2.7, 1.14), P(0, 3.4, 1.0)], .045, 'juice', 7)


HELD = {'knife': knife, 'siphon': siphon, 'saber': saber, 'cleaver': cleaver, 'thunder': thunder, 'fork': fork, 'skewer': skewer, 'brand': brand,
        'skillet': skillet, 'flambe': flambe, 'saw': saw, 'crustmaul': crustmaul, 'carrion': carrion}
SLEEVES = {'talons': talons, 'breacher': breacher, 'splicer': splicer}
SPIN = {'saw': ('sawSpin', (0, -3.35, 0)), 'carrion': ('carrionSpin', (0, -3.3, 0))}  # parts that turn around their own pivot
