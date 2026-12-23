"""The grand weapons, the odd ones a pilot starts with, and the cans that get thrown.

Same rules as in melee.py: they point along -Y with the grip at the origin, edge down, and look finished from both sides.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, cyl, hull, lathe, loft, piston, shard, slab, strap, stripes, tube, vent
from curved import spline
from galley import crystal, drip, pole, rime
from guns import toadstool
from melee import O, P, blade, both, cheek, grip, hoop, lit, pommel, ring, teeth
from organic import blob, fan, leaf, path, salmon, taper
from sushi import lampbar, pipe
import math
import random

TAU = math.tau


def layer(a, b, f0, L, k, mat, n=20, thin=.35):
    """A strip along a blade between two heights, k thick to either side."""
    rings = []
    for i in range(n + 1):
        u = i / n
        t, y, hi, lo = k * (1 - u * thin), -(f0 + L * u), a(u), b(u)
        rings.append([(-t, y, hi), (t, y, hi), (t, y, min(lo, hi - .012)), (-t, y, min(lo, hi - .012))])
    loft(rings, mat, .008)


def chain(pts, size=.17, wire=.045, mat='gun'):
    """Links along a path, every other one turned a quarter."""
    q = path([V(p) for p in pts], size * 1.45)
    for i, (a, b) in enumerate(zip(q, q[1:])):
        m = (V(a) + V(b)) / 2
        with aim(m, V(b), (.3, .2, .9)), at(rz=90 * (i % 2)):
            tube([(size * .62 * math.cos(TAU * k / 10), 0, size * 1.08 * math.sin(TAU * k / 10)) for k in range(11)], wire, mat, 7, straight=True)


def swirl(p, r, mat='bone', h=1.5):
    """A piped dot of cream, point up."""
    with at(*p):
        lathe([(0, r * h), (r * .2, r * h * .82), (r * .42, r * h * .56), (r * .5, r * h * .5), (r * .72, r * h * .3), (r * .78, r * h * .24), (r, r * .08), (r * .9, -r * .16), (0, -r * .2)], mat, 14)


# ------------------------------------------------------------------ grand weapons
def cathedral():
    """Cathedral lance: a church window for a spearhead, glazed with boiled sugar, under a ring of lights."""
    grip(.7, .8, 'cable')
    pole(1.9, 2.5, .13)
    for f in (-1.35, -.95, 1.15, 1.75):
        ring(f, .2, 'ochre' if f in (-1.35, 1.75) else 'dark', .14)
    # socket with four spires
    loft([O(.16, .18, .05, 1.95), O(.24, .3, .08, 2.12), O(.24, .52, .09, 2.5), O(.17, .5, .06, 2.72)], 'dark', .022, 2, trim='gun')
    cheek([(2.08, -.2), (2.48, -.42), (2.62, -.42), (2.62, .42), (2.48, .42), (2.08, .2)], .25, .05, 'cream', .04, bolts=((2.52, -.3), (2.52, .3), (2.2, 0)))
    for z in (-1, 1):
        for x in (-1, 1):
            with at(x * .2, -2.45, z * .56, rx=90):
                lathe([(.0, -.2), (.09, -.16), (.1, .22), (.15, .26), (.15, .36), (.09, .4), (.045, .8), (0, 1.18)], 'ochre', 10, bevel=.008)
        strap([P(0, 2.0, z * .24), P(0, 2.3, z * .62), P(0, 2.8, z * .72)], .16, .07, 'gun', (0, 0, z))
    hoop([(.92, 2.24), (1.0, 2.27), (1.0, 2.37), (.92, 2.4), (.88, 2.32)], 'ochre', 40, .01)  # halo
    for i in range(12):
        a = TAU * i / 12
        blob(P(.99 * math.cos(a), 2.32, .99 * math.sin(a)), .065, 'butter', sub=2)
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        tube([P(.2 * math.cos(t), 2.32, .3 * math.sin(t)), P(.9 * math.cos(t), 2.32, .9 * math.sin(t))], .028, 'gun', 6, straight=True)
    # the window
    f0, L = 2.62, 3.85
    w = spline([(0, .5), (.14, .66), (.34, .66), (.6, .46), (.84, .18), (1, .0)])
    for r in (0, 180):
        with at(ry=r):
            blade(w, lambda u: max(-.02, w(u) - .2 + .04 * u), f0, L, .1, 'blade', .5, 26, .3)
            strap([P(0, f0 + L * u, w(u) - .2 + .04 * u) for u in (.02, .14, .34, .55, .72)], .19, .05, 'dark', (0, 0, 1), .6)
    sugar = ('juice', 'coolant', 'butter', 'spore', 'butter', 'juice')
    cuts = (.2, .34, .47, .6, .72, .84)
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):  # panes on either side of the mullion
        for s in (-1, 1):
            lo = .03
            hull([(x, -(f0 + L * u), s * z) for x in (-.035, .035) for u, z in ((a + .008, lo), (b - .008, lo), (b - .008, max(lo + .01, w(b) - .17)), (a + .008, max(lo + .01, w(a) - .17)))], sugar[(i * 2 + (s > 0)) % 6], .004)
        box(0, -(f0 + L * b), 0, .13, .05, max(.05, 2 * w(b) - .36), 'gun', .01)
    tube([P(0, f0 + L * .16, 0), P(0, f0 + L * .9, 0)], .045, 'gun', 8, straight=True)
    for fr, s in both(.0, f0 + .34, 0):  # rose window
        with fr, at(rx=90):
            lathe([(.3, .04), (.32, .11), (.42, .12), (.44, .04)], 'ochre', 30, bevel=.01)
            lathe([(0, .07), (.31, .07)], 'butter', 24)
            for k in range(8):
                with at(rz=45 * k):
                    box(.2, 0, .085, .24, .028, .05, 'gun', .006)
                    with at(rz=22.5):
                        lathe_at(.215, .07, sugar[k % 4], .1)
            lathe([(0, .15), (.07, .13), (.09, .07)], 'ochre', 14)
    for s in (-1, 1):  # sinew on the pole
        taper([P(s * .13, 1.3, .05), P(s * .24, 1.7, .12 * s), P(s * .2, 2.15, .0)], .08, .04, 'tendon', 9, .12, .1, s)


def lathe_at(x, r, mat, z):
    with at(x, 0, 0):
        lathe([(0, z + .02), (r * .7, z + .012), (r, z - .02)], mat, 12)


def layersaber():
    """Layer cake saber: sponge, jam and cream over a ground edge, piped along the back."""
    grip(.9, .5, 'cable')
    pommel(.9, .24, 'red')
    blob(P(0, -1.3, 0), .2, 'juice', (1, 1, 1), .04, 2)
    lathe([(.18, .5), (.52, .54), (.66, .46), (.72, .52), (.6, .7), (.2, .76)], 'copper', 26, 'y', .014)
    for i in range(12):  # doily of steel round the guard
        a = TAU * i / 12
        with at(*P(.66 * math.cos(a), .56, .66 * math.sin(a))):
            blob((0, 0, 0), .1, 'bone', (1, .7, 1), sub=2)
    strap([P(0, .56, -.6), P(0, .1, -.72), P(0, -.5, -.64), P(0, -1.0, -.2)], .2, .06, 'copper', lambda p: V((0, 0, p[2] - .1)))
    loft([O(.17, .34, .06, .7), O(.2, .4, .07, .84), O(.2, .42, .07, 1.34), O(.14, .36, .05, 1.5)], 'dark', .018, 1, trim='gun')
    cheek([(.86, -.3), (1.32, -.3), (1.42, 0), (1.32, .3), (.86, .3)], .2, .05, 'red', bolts=((.98, .16), (.98, -.16)))
    lit(1.16, 0, .255, .2, .16, 'butter')
    f0, L = 1.4, 4.3
    rise = lambda u: .8 * u * u - .08 * u
    top = lambda u: rise(u) + spline([(0, .44), (.5, .46), (.82, .36), (1, .02)])(u)
    low = lambda u: rise(u) + spline([(0, -.42), (.5, -.46), (.82, -.34), (1, -.04)])(u)
    at_ = lambda q: (lambda u: low(u) + (top(u) - low(u)) * q)
    blade(at_(.36), low, f0, L, .085, 'blade', .42, 24, .4)
    for a, b, k, m in ((.5, .345, .135, 'nut'), (.565, .49, .15, 'juice'), (.63, .56, .145, 'bone'), (.8, .625, .135, 'nut'), (.86, .79, .15, 'pink'), (1, .85, .14, 'bone')):
        layer(at_(a), at_(b), f0, L * .985, k, m, 24, .5)
    for i in range(9):  # piping
        u = .03 + .1 * i
        s = .17 * (1 - .4 * u)
        swirl(P(0, f0 + L * u, top(u)), s, 'bone' if i % 2 == 0 else 'pink')
        if i in (1, 4, 7):
            blob(P(0, f0 + L * u, top(u) + s * 1.55), s * .62, 'juice', bumps=.04, seed=i)
    rnd = random.Random(3)
    for i in range(6):  # cream that ran down
        u = .08 + .13 * i
        for s in (-1, 1):
            k = .15 * (1 - .5 * u)
            taper([P(s * k, f0 + L * u, top(u) - .06), P(s * (k + .02), f0 + L * u, top(u) - .16), P(s * (k + .015), f0 + L * u, top(u) - rnd.uniform(.22, .36))], .05, .042, 'bone', 8, .05)
            blob(P(s * (k + .015), f0 + L * u, top(u) - .3), .05, 'bone', sub=1)
    for u in (.22, .5, .76):  # steel ties hold the cake to the edge
        for fr, s in both(.135 * (1 - .5 * u), f0 + L * u, at_(.44)(u)):
            with fr:
                hull([(x, y, z) for y in (0, -.045) for x, z in ((-.05, -.17), (.05, -.17), (.05, .17), (-.05, .17))], 'copper', .01)
                bolt(0, -.045, -.1, .028)


def artichoke():
    """Artichoke flail: a steel-tipped artichoke on a chain."""
    grip(.7, .8, 'cable', .17)
    pole(1.8, 2.3, .14)
    for f in (-1.3, 1.1):
        ring(f, .22, 'dark', .16)
    loft([O(.16, .2, .05, 1.5), O(.25, .3, .08, 1.68), O(.26, .34, .09, 2.3), O(.17, .24, .06, 2.5)], 'dark', .022, 2, trim='gun')
    cheek([(1.64, -.2), (2.26, -.24), (2.4, 0), (2.26, .24), (1.64, .2)], .255, .055, 'teal', .04, bolts=((1.76, 0), (2.24, .1), (2.24, -.1)))
    for s in (-1, 1):  # eye the chain hangs from
        hull([(s * x, -f, z) for x in (.1, .18) for f, z in ((2.35, -.16), (2.35, .16), (2.8, .12), (2.8, -.06))], 'gun', .02)
    cyl(0, -2.7, .03, .07, .46, 'ochre', 'x', .01, 14)
    chain([P(0, 2.7, .03), P(0, 3.0, .5), P(0, 3.35, .95), P(0, 3.75, 1.12)], .19, .052)
    c, d = P(0, 3.72, 1.1), P(0, 1, -.06).normalized()
    with aim(c, c + d, (0, 0, 1)):  # +Z: towards the tip of the head
        lathe([(0, -.12), (.14, -.08), (.24, .06), (.4, .12), (.4, .24), (.2, .3)], 'gun', 18, bevel=.012)
        taper([(0, 0, .1), (0, 0, .4)], .3, .4, 'vine', 12, .08)
        blob((0, 0, 1.05), .82, 'pod', (1, 1, 1.15), .05, 3)
        R, rows = 1.0, 6
        for j in range(rows):
            v = .16 + .66 * j / (rows - 1)
            t = math.pi * (1 - v)
            r, z = .92 * math.sin(t) ** .8, 1.05 - 1.02 * math.cos(math.pi * v)
            n = 8 if j < 4 else 6 if j < 5 else 4
            for i in range(n):
                a = TAU * (i + .5 * (j % 2)) / n
                o = V((math.cos(a), math.sin(a), 0))
                open_ = .34 - .06 * j
                p = o * (r * .9) + V((0, 0, z - .16))
                q = o * (r * .8 + open_ * (1 if j < 3 else .1)) + V((0, 0, z + .62 - .02 * j))
                shard(p, q, o, .66 - .05 * j, .1, 'pea' if j % 2 else 'pod', .16, .32, .6, bolts=0, bevel=.02)
                g = (q - p).normalized()
                taper([q - g * .14 + o * .06, q + g * .06 + o * .07, q + g * .3 + o * .05], .085, .008, 'blade', 8, .08)
                if j in (1, 3):
                    m = p + (q - p) * .28 + o * .12
                    with aim(m, m + o, (0, 0, 1)):
                        lathe([(.075, 0), (.06, .04), (0, .05)], 'ochre', 6)
        for k in range(7):  # the choke showing through
            a = TAU * k / 7
            taper([(.1 * math.cos(a), .1 * math.sin(a), 1.8), (.14 * math.cos(a), .14 * math.sin(a), 2.2), (.2 * math.cos(a), .2 * math.sin(a), 2.42)], .06, .012, 'plum', 7, .1)
    pipe([P(0, -1.4, .16), P(.2, -.4, .32), P(.2, 1.0, .32), P(0, 1.62, .3)], .05, 'cable')


def carvingstation():
    """Carving station: a roast on a hub, with three carving knives around it and lamps to keep it warm."""
    grip(.6, .7, 'rubber', .17)
    pole(1.2, 1.7, .15)
    ring(-.85, .24, 'ochre', .16), ring(.98, .24, 'ochre', .2)
    f = 3.15
    loft([O(.2, .22, .06, 1.2), O(.3, .36, .1, 1.4), O(.32, .5, .11, 1.95), O(.26, .6, .1, 2.3)], 'dark', .024, 2, trim='gun')
    cheek([(1.36, -.24), (1.9, -.36), (2.14, -.3), (2.14, .3), (1.9, .36), (1.36, .24)], .315, .06, 'red', .05, panel=1, bolts=((1.48, 0), (2.02, .2), (2.02, -.2)))
    with at(0, -f, 0, ry=90):  # hub: a tray ring that faces sideways
        lathe([(.8, -.34), (1.0, -.3), (1.08, -.12), (1.08, .12), (1.0, .3), (.8, .34), (.84, .2), (.84, -.2), (.8, -.34)], 'dark', 40, bevel=.014)
        for z in (-1, 1):
            lathe([(.86, z * .32), (.96, z * .36), (1.0, z * .3)] if z < 0 else [(1.0, .3), (.96, .36), (.86, .32)], 'copper', 40)
        for i in range(12):
            a = TAU * i / 12
            with at(1.02 * math.cos(a), 1.02 * math.sin(a), 0, rz=360 * i / 12 + 90):
                box(0, -.05, 0, .26, .1, .34, 'ochre' if i % 3 else 'gun', .015)
        # the roast
        lathe([(0, -.42), (.4, -.4), (.72, -.24), (.8, 0), (.72, .24), (.4, .4), (0, .42)], 'cap', 26)
        for z in (-1, 1):
            for i in range(5):
                a = TAU * i / 5 + .3
                c, s = math.cos(a), math.sin(a)
                salmon([(.12 * c, .12 * s, z * .4), (.42 * c - .1 * s, .42 * s + .1 * c, z * .4), (.74 * c, .74 * s, z * .24)], .4, .13, (0, 0, z), i, (.4, .4))
            blob((0, 0, z * .42), .17, 'bone', (1, 1, .7), .1, 3)
            lathe([(0, .5), (.07, .5), (.1, .44)] if z > 0 else [(.1, -.44), (.07, -.5), (0, -.5)], 'gun', 12)
    for a, L, w in ((90, 2.35, 1), (-90, 2.35, 1), (0, 2.75, 1.1)):  # knives: up, down, forwards
        with at(0, -f, 0, rx=-a):
            loft([O(.2, .3, .07, .98), O(.2, .34, .07, 1.2), O(.14, .28, .05, 1.42)], 'dark', .018, 1, trim='gun')
            cheek([(1.06, -.18), (1.3, -.2), (1.38, 0), (1.3, .2), (1.06, .18)], .2, .045, 'cream', .03, bolts=((1.14, 0),))
            hi = spline([(0, .27 * w), (.6, .29 * w), (.88, .16 * w), (1, -.06)])
            lo = spline([(0, -.27 * w), (.5, -.33 * w), (.85, -.25 * w), (1, -.12)])
            blade(hi, lo, 1.32, L, .085, 'blade', .42, 18)
            for i in range(5):
                u = .14 + .13 * i
                for fr, s in both(.077 * (1 - .4 * u), 1.32 + L * u, .02):
                    with fr, at(rx=90):
                        lathe([(0, .004), (.055, .004), (.07, .014), (.078, .0)], 'dark', 12)
    for z, g in ((-1, .74), (1, .74)):  # lamps between the knives
        p, q = P(0, f + .72, z * .72), P(0, f + 1.35, z * 1.32)
        with aim(p, q, (1, 0, 0)):
            lathe([(.1, 0), (.12, .3), (.2, .4), (.3, .66), (.26, .68), (.16, .5), (0, .46)], 'red', 18, bevel=.01)
            lathe([(0, .64), (.1, .62), (.17, .52)], 'lamp', 14)
        piston(P(0, f - .8, z * .8), P(0, f - 1.35, z * .42), .07)


# ------------------------------------------------------------------ odd ones
def mutineer():
    """Mutineer's knife: a stolen galley knife, notched and barnacled, with crossed bones for a guard."""
    grip(.8, .45, 'cable')
    lathe([(.1, -1.05), (.24, -1.0), (.3, -.86), (.24, -.74), (.12, -.7)], 'copper', 18, 'y', .012)
    lathe([(0, -1.09), (.1, -1.07), (.13, -1.03)], 'juice', 14, 'y')
    loft([O(.14, .26, .06, .45), O(.2, .36, .08, .58), O(.2, .38, .08, 1.05), O(.13, .34, .05, 1.2)], 'dark', .02, 1, trim='gun')
    for s in (-1, 1):  # bones
        for z in (-1, 1):
            a, b = P(s * .2, 1.12, -z * .5), P(s * .2, .5, z * .62)
            taper([a, (a + b) / 2, b], .075, .075, 'bone', 9, .06, .1, 2)
            for e, k in ((a, 1), (b, -1)):
                for o in (-1, 1):
                    blob(e + V((0, -.03 * k + .07 * o, .02 + .05 * o * z)), .1, 'bone', sub=2)
        with at(s * .28, -.8, .04, rz=90 * s):
            bolt(0, 0, 0, .1, 'copper')
    top = spline([(0, .3), (.45, .3), (.62, .42), (.8, .5), (1, .62)])
    low = spline([(0, -.34), (.4, -.46), (.7, -.3), (.88, .08), (1, .56)])
    f0, L = 1.15, 3.35
    blade(top, low, f0, L, .1, 'blade', .4, 22)
    teeth(top, f0, L, (.1, .17, .24, .31, .38), .1)
    for u, w in ((.3, .1), (.52, .13)):  # notches in the edge
        with at(0, -(f0 + L * u), low(u) + .03):
            hull([(x, y, z) for x in (-.05, .05) for y, z in ((-w, -.05), (w, -.05), (0, .12))], 'gap', 0)
    cheek([(1.15, -.12), (1.9, -.1), (2.1, .06), (1.9, .2), (1.15, .2)], .095, .05, 'dark', bolts=((1.28, .04), (1.78, .05)))
    rnd = random.Random(5)
    for i in range(16):  # barnacles
        s, u = (-1, 1)[i % 2], rnd.uniform(.34, .82)
        z = low(u) + (top(u) - low(u)) * rnd.uniform(.45, .92)
        r = rnd.uniform(.05, .11)
        with at(s * .08 * (1 - .4 * u), -(f0 + L * u), z, rz=90 * s), at(rx=90):
            lathe([(r * 1.3, 0), (r * .8, r * .8), (r * .6, r * .9), (r * .45, r * .4), (0, r * .3)], 'bone', 9)
    for k in range(3):  # a rag of red cloth
        p = P(.16, .42, -.1 - .08 * k)
        strap([p, p + V((.14, .3, -.28)), p + V((.02, .62 + .1 * k, -.34 - .12 * k)), p + V((.12, 1.0 + .16 * k, -.6 - .1 * k))], .2, .03, 'blood', (1, .2, .3), .35, 1)
        strap([p - V((.32, 0, 0)), p + V((-.46, .3, -.28)), p + V((-.34, .62 + .1 * k, -.34 - .12 * k)), p + V((-.44, 1.0 + .16 * k, -.6 - .1 * k))], .2, .03, 'blood', (-1, .2, .3), .35, 1)
    lathe([(.17, .34), (.21, .38), (.21, .5), (.17, .54)], 'blood', 14, 'y', .01)


def gourd():
    """Gourd wrecker: a pumpkin with a furnace in it, banded with iron and left on a maul's shaft."""
    grip(.6, .7, 'cable', .18)
    pole(1.2, 2.0, .15, 'ochre')
    ring(-.82, .24, 'dark', .16), ring(1.0, .24, 'dark', .18)
    loft([O(.18, .22, .06, 1.1), O(.32, .38, .1, 1.35), O(.4, .46, .12, 1.8), O(.34, .4, .1, 2.0)], 'dark', .024, 2, trim='gun')
    cheek([(1.28, -.24), (1.76, -.34), (1.88, 0), (1.76, .34), (1.28, .24)], .385, .055, 'teal', .04, bolts=((1.4, 0), (1.74, .16), (1.74, -.16)))
    c, R, H, n = 3.1, 1.42, 1.14, 10
    lobe = lambda a: 1 - .13 * (1 - abs(math.cos(a * n / 2)) ** .55)
    def skin(v, a, k=1.):
        r = R * math.sin(v) ** .72 * lobe(a) * k
        return P(r * math.cos(a), c - H * math.cos(v) * k * (1 - .16 * math.exp(-(math.sin(v) * 2.4) ** 2)), r * math.sin(a))
    loft([[skin(math.pi * j / 22, TAU * i / 80) for i in range(80)] for j in range(1, 22)], 'cable', 0)
    for i in range(n):  # iron in every other groove, fire in the rest
        a = TAU * (i + .5) / n
        o = V((math.cos(a), 0, math.sin(a)))
        if i % 2:
            strap([skin(v, a, 1.0) for v in (.3, .7, 1.2, math.pi / 2, 1.95, 2.45, 2.85)], .24, .09, 'dark', lambda p: V((p[0], p[1] + c, p[2])))
            for v in (.95, math.pi / 2, 2.2):
                p = skin(v, a, 1.05)
                with aim(p, p + V((p[0], (p[1] + c) * 1.0, p[2])), (.1, .3, .9)):
                    lathe([(.15, 0), (.13, .08), (.1, .1), (0, .46 if v == math.pi / 2 else .34)], 'blade', 8)
        else:
            rnd = random.Random(i)
            pts = [skin(.65 + .17 * k, a + .05 * (-1) ** k * rnd.uniform(.4, 1.3), 1.0) for k in range(11)]
            tube(pts, .05, 'lamp', 7, straight=True)
            for k in (2, 5, 8):
                q = skin(.65 + .17 * k + .12, a + .17 * (-1) ** k, .995)
                tube([pts[k], q], .034, 'lamp', 6, straight=True)
    p = P(0, c + H * .86, 0)  # stalk
    taper([p, p + V((0, -.3, .02)), p + V((.04, -.62, .12)), p + V((.02, -.86, .34))], .24, .13, 'vine', 9, .2, .15, 3)
    for i in range(5):
        a = TAU * i / 5
        d = V((math.cos(a), 0, math.sin(a)))
        taper([p + d * .1, p + d * .4 + V((0, -.05, 0)), p + d * .66 + V((0, .16, 0))], .11, .03, 'vine', 8, .15, .1, i)
    m = 26
    taper([p + V((.2 * math.cos(i * .7) * (1 + i * .02), -.1 - i * .025, .2 * math.sin(i * .7) + i * .028)) for i in range(m)], .035, .014, 'vine', 7, .08)
    leaf(p + V((0, -.1, .1)), p + V((-.5, -.3, .7)), (-.7, -.3, .5), .8, 3, mat='pod')
    leaf(p + V((0, -.1, -.1)), p + V((.4, -.4, -.6)), (.7, -.3, -.4), .7, 5, mat='pod')
    for s in (-1, 1):
        piston(P(s * .3, 1.2, 0), P(s * .72, 2.2, 0), .07)


def tuft(p, d, L, r, n, mats, seed=0, droop=.2):
    """Fur: a bunch of soft spikes that spread out."""
    rnd, p, d = random.Random(seed), V(p), V(d).normalized()
    for i in range(n):
        o = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))) * .26
        t, k = (d + o).normalized(), L * rnd.uniform(.7, 1.15)
        s = p + o * r * 1.2
        taper([s, s + t * k * .5, s + t * k + V((0, 0, -droop * k))], r, .012, mats[i % len(mats)], 8, .1)


def bell(p, r):
    with at(*p):
        blob((0, 0, 0), r, 'copper', sub=3)
        lathe([(r * 1.0, -.03), (r * 1.09, -.02), (r * 1.09, .02), (r * 1.0, .03)], 'ochre', 18)
        box(0, 0, -r * .8, r * 1.3, r * .16, r * .5, 'gap', 0)
        tube([(0, 0, r * .9), (0, 0, r * 1.5)], r * .16, 'gun', 6, straight=True)


def liondance():
    """Lion dance blade: a broad sword in festival dress, with a mane at the guard, scallops down the back and bells."""
    grip(1.0, .5, 'cable', .17)
    with at(0, 1.35, 0, ry=90):  # ring pommel
        lathe([(.24, -.07), (.38, -.07), (.42, 0), (.38, .07), (.24, .07), (.2, 0), (.24, -.07)], 'copper', 26, bevel=.01)
    lathe([(.12, -1.06), (.2, -1.0), (.2, -.9), (.14, -.84)], 'dark', 14, 'y', .01)
    for i, x in enumerate((-.1, .1)):
        for k in range(5):
            p = P(x, -1.72, 0)
            taper([p, p + V((x * .6, .2 + .03 * k, -.12)), p + V((x + .05 * (k - 2), .5 + .05 * k, -.4 - .05 * k))], .045, .02, 'blood' if k % 2 else 'butter', 7, .1)
    lathe([(.18, .46), (.6, .5), (.72, .42), (.8, .5), (.66, .7), (.2, .8)], 'copper', 28, 'y', .014)
    # mane
    for i in range(20):
        a = TAU * i / 20
        d = V((math.cos(a) * .8, -.62, math.sin(a)))
        tuft(P(.42 * math.cos(a), .72, .5 * math.sin(a)), d, .72 if i % 2 else .92, .085, 4, ('blood', 'bone', 'butter') if i % 2 else ('blood', 'blood', 'bone'), i, .05)
    loft([O(.18, .4, .06, .75), O(.22, .5, .08, .95), O(.22, .54, .08, 1.7), O(.15, .46, .05, 1.9)], 'dark', .02, 1, trim='gun')
    cheek([(1.2, -.36), (1.7, -.42), (1.86, 0), (1.7, .42), (1.2, .36)], .22, .06, 'red', .05, panel=1, bolts=((1.66, .26), (1.66, -.26)))
    f0, L = 1.75, 4.2
    rise = lambda u: .5 * u * u
    top = lambda u: rise(u) + spline([(0, .42), (.4, .58), (.72, .82), (.86, .66), (1, .36)])(u)
    low = lambda u: rise(u) + spline([(0, -.46), (.4, -.72), (.7, -.84), (.9, -.4), (1, .3)])(u)
    blade(top, low, f0, L, .11, 'blade', .36, 26, .45)
    layer(lambda u: top(u * .84) + .02, lambda u: top(u * .84) - .2, f0, L * .84, .13, 'blood', 22, .3)
    for i in range(9):  # scallops of gold, each with a lit bead
        u = .06 + .088 * i
        for fr, s in both(.115, f0 + L * u, top(u) - .2):
            with fr, at(rx=90):
                lathe([(0, .05), (.13, .045), (.17, .0)], 'copper', 16)
                lathe([(0, .085), (.05, .075), (.07, .04)], 'butter', 10)
    for i in range(7):
        u = .1 + .11 * i
        tuft(P(0, f0 + L * u, top(u) - .02), (0, -.45, 1), .34 - .02 * i, .06, 5, ('blood', 'bone', 'butter'), 40 + i, -.05)
    for s in (-1, 1):  # flames etched into the steel
        for k, (u, h) in enumerate(((.12, .5), (.32, .56), (.52, .5))):
            z = low(u) + (top(u) - low(u)) * .42
            x = s * .112 * (1 - .45 * u)
            tube([P(x, f0 + L * u, z - .14), P(x, f0 + L * (u + .05), z + .1), P(x, f0 + L * (u + .11), z - .04), P(x, f0 + L * (u + .16), z + .14)], .028, 'butter', 7)
    for i, (f, z) in enumerate(((1.02, -.92), (1.5, -.78))):
        bell(P(0, f, z), .15)
    pipe([P(0, -.95, .18), P(0, -.2, .4), P(0, .4, .5)], .05, 'cable')


# ------------------------------------------------------------------ cans
def tin(metal, label, band, dents=(), bulge=0., tab='gun', R=.86, f0=.62, f1=2.55):
    """A ration can on a throwing handle, its label still on."""
    lathe([(.13, -.86), (.15, -.8), (.15, .55)], 'gun', 14, 'y')
    for i in range(6):
        cyl(0, .5 - i * .135, 0, .175, .1, 'rubber', 'y', .016, 12)
    lathe([(0, -1.0), (.2, -.98), (.24, -.86), (.2, -.76), (.14, -.74)], 'ochre', 14, 'y', .012)
    tube([P(0, -1.2 + .2 * math.cos(a), .2 * math.sin(a)) for a in [TAU * k / 14 for k in range(15)]], .035, 'steel', 7, straight=True)

    def wall(a, f, k=0., rib=1):
        u = (f - f0) / (f1 - f0)
        r = R + bulge * math.sin(math.pi * u) ** .8 + k
        r += .022 * math.cos((f - f0) * TAU / .17) * (rib if .1 < u < .9 else 0)
        for a1, f_, w, d in dents:
            e = (math.remainder(a - a1, TAU) * R) ** 2 + (f - f_) ** 2
            r -= d * math.exp(-e / w ** 2)
        return P(r * math.cos(a), f, r * math.sin(a))
    skin = lambda a, b, k, n, rib=1: [[wall(TAU * i / 40, a + (b - a) * j / n, k, rib) for i in range(40)] for j in range(n + 1)]
    loft(skin(f0, f1, 0, 44), metal, 0)
    L = f1 - f0
    loft(skin(f0 + L * .17, f1 - L * .17, .036, 12, 0), label, 0)
    loft(skin(f0 + L * .2, f0 + L * .28, .05, 2, 0), band, 0), loft(skin(f1 - L * .28, f1 - L * .2, .05, 2, 0), band, 0)
    for f in (f0, f1):  # rolled rims
        hoop([(R * .92, f - .07), (R * 1.05, f - .06), (R * 1.07, f), (R * 1.05, f + .06), (R * .92, f + .07)], metal, 34, .012)
    lathe([(.0, f0 - .02), (R * .95, f0 - .02), (R * .95, f0 + .04)], metal, 30, 'y')
    lathe([(.16, f0 - .16), (.36, f0 - .1), (.42, f0 - .0), (.3, f0 + .04)], 'dark', 16, 'y', .012)
    for a in range(0, 360, 90):  # clamps from the handle to the rim
        with at(ry=a + 45):
            strap([V((0, -(f0 - .1), .3)), V((0, -(f0 - .12), R * .8)), V((0, -(f0 + .02), R * 1.12)), V((0, -(f0 + .34), R * 1.12))], .16, .05, tab, lambda p: V((0, .4, 1)))
            bolt(0, -(f0 + .2), R * 1.16, .04)
    return wall


def lid(f, R, metal, tab='copper'):
    """The end you open, with its ring pull."""
    lathe([(R * .94, f + .0), (R * .9, f - .05), (R * .72, f - .05), (R * .68, f - .02), (R * .3, f - .02), (0, f - .02)][::-1], metal, 30, 'y')
    with at(0, -f, 0):
        tube([(.0 + .17 * math.cos(TAU * k / 12), -.05 - .03 * math.sin(TAU * k / 12), .2 + .2 * math.sin(TAU * k / 12)) for k in range(13)], .035, tab, 7, straight=True)
        blob((0, -.02, -.04), .08, tab, (1, .5, 1), sub=2)


def roundel(wall, a, f, r, main, dot):
    """A printed badge on the label."""
    p = wall(a, f, .045, 0)
    with aim(p, p + V((math.cos(a), 0, math.sin(a))), (0, -1, 0)):
        lathe([(0, .02), (r * .8, .012), (r, -.03)], main, 24)
        lathe([(0, .06), (r * .42, .04), (r * .52, .0)], dot, 18)


def can():
    """Dented can: standard issue, thrown when nothing else is left."""
    wall = tin('steel', 'bone', 'blood', ((2.9, 1.35, .42, .3), (3.7, 2.1, .3, .2), (.35, 1.8, .45, .28), (1.7, 1.2, .3, .16), (-1.3, 2.0, .34, .2)))
    lid(2.55, .86, 'steel')
    for a in (math.pi + .1, 0):
        roundel(wall, a, 1.6, .36, 'blood', 'pea')


def peabomb():
    """Frozen pea bomb: the can has burst with frost, and the peas are on their way out."""
    wall = tin('steel', 'pod', 'bone', ((.4, 1.2, .3, .12), (3.6, 1.3, .3, .12)), .04)
    rnd = random.Random(4)
    for i in range(26):
        a, r = i * 2.4, .7 * math.sqrt((i + .5) / 26)
        blob(P(r * math.cos(a), 2.58 + .2 * (1 - r) + rnd.uniform(0, .08), r * math.sin(a)), .15, 'pea', bumps=.04, seed=i, sub=2)
    for i in range(16):
        a = TAU * i / 16 + rnd.uniform(-.1, .1)
        d = V((math.cos(a), -rnd.uniform(.4, 1.6), math.sin(a)))
        crystal(P(.76 * math.cos(a), 2.4, .76 * math.sin(a)), d.normalized(), rnd.uniform(.4, .8), rnd.uniform(.1, .15), i)
    for i in range(14):
        a, f = rnd.uniform(0, TAU), rnd.uniform(.8, 2.2)
        p = wall(a, f)
        crystal(p, V((math.cos(a), -.5, math.sin(a))).normalized(), rnd.uniform(.14, .28), .06, 50 + i)
    for i in range(7):
        a = TAU * i / 7
        p = P(.94 * math.cos(a), 2.5, .94 * math.sin(a))
        taper([p, p + V((0, .16, -.02)), p + V((0, .3 + .16 * (i % 3), -.02))], .07, .012, 'ice', 7, .1)
    for a in (math.pi + .1, 0):
        roundel(wall, a, 1.55, .32, 'bone', 'pea')


def expired():
    """Expired can: swollen, split at the seam and growing."""
    wall = tin('copper', 'bone', 'gap', ((2.3, 1.1, .3, .16), (.9, 2.0, .3, .16)), .2)
    lathe([(.8, 2.56), (.7, 2.66), (.4, 2.8), (0, 2.86)], 'copper', 28, 'y')
    rnd = random.Random(7)
    for s in (0, math.pi):  # a split seam with something bright inside
        q = [wall(s + .2 + .05 * (-1) ** k, .95 + .16 * k, .03) for k in range(9)]
        tube(q, .085, 'spore', 8, straight=True)
        for k in range(8):
            for m in (-1, 1):
                p = wall(s + .2 + m * .13, 1.0 + .16 * k, .0)
                o = V((p[0], 0, p[2])).normalized()
                shard(p, p + o * .16 + V((0, -.05, 0)), V((0, -1, 0)), .13, .03, 'copper', 0, bolts=0, bevel=.005)
        drip(wall(s + .2, 1.5, .06), .36, .08, 'spore'), drip(wall(s + .2, 2.0, .06), .5, .09, 'spore')
    for i in range(9):  # froth round the lid
        a = TAU * i / 9
        blob(P(.72 * math.cos(a), 2.62, .72 * math.sin(a)), rnd.uniform(.1, .19), 'spore', sub=2)
    for i, (a, f, r) in enumerate(((3.7, 1.7, .32), (2.5, 2.1, .26), (3.0, 1.15, .24), (.7, 1.6, .3), (5.6, 2.0, .26), (1.5, 1.3, .3), (1.8, 2.2, .22))):
        toadstool(wall(a, f, -.03), V((math.cos(a), -.25, math.sin(a) + .35)), r, r * 1.2, i)


def flashfry():
    """Flashfry can: an oil tin with a burner screwed into its lid."""
    wall = tin('gun', 'blood', 'butter', ((2.6, 1.3, .3, .12), (.4, 1.9, .3, .14)))
    lathe([(.8, 2.5), (.72, 2.62), (.5, 2.68), (.46, 2.86), (.6, 2.94), (.6, 3.06), (.44, 3.08), (.36, 2.9), (0, 2.86)], 'gun', 30, 'y', .012)
    for i in range(10):
        a = TAU * i / 10
        with at(ry=360 * i / 10):
            tube([(0, -2.62, .74), (0, -2.98, .82), (0, -3.32, .66)], .035, 'gun', 7)
    hoop([(.62, 3.26), (.7, 3.28), (.7, 3.36), (.62, 3.38)], 'copper', 28, .01)
    rnd = random.Random(2)
    blob(P(0, 2.98, 0), .4, 'butter', (1, .8, 1), .25, 3)
    for i in range(13):
        a, d = rnd.uniform(0, TAU), rnd.uniform(.05, .36)
        x, z, L = d * math.cos(a), d * math.sin(a), rnd.uniform(.8, 1.5) * (1.1 - d)
        taper([P(x, 2.95, z), P(x * 1.5, 2.95 + L * .4, z * 1.5), P(x * .5, 2.95 + L, z * .6 + .1)], .17 * (1.2 - d), .01, 'lamp' if i % 3 else 'butter', 9, .1)
    for a in (math.pi + .1, 0):
        roundel(wall, a, 1.58, .34, 'gap', 'lamp')
    for s in (-1, 1):
        pipe([P(s * .2, .5, .7), P(s * .5, .8, .86), P(s * .45, 1.8, .9), P(s * .3, 2.6, .66)], .06, 'copper')


HELD = {'cathedral': cathedral, 'layersaber': layersaber, 'artichoke': artichoke, 'carvingstation': carvingstation, 'mutineer': mutineer, 'gourd': gourd, 'liondance': liondance,
        'can': can, 'peabomb': peabomb, 'expired': expired, 'flashfry': flashfry}
