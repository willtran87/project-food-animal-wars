"""Weapons from the galley: mops, ladles, lashes, fangs and light cutters, and what they become.

Same rules as in melee.py: they point along -Y with the grip at the origin, edge down, and look finished from both sides.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, cyl, hull, lathe, loft, piston, shard, slab, strap, stripes, tube, vent
from curved import spline
from guns import toadstool
from melee import O, P, blade, both, cheek, grip, hoop, lit, pommel, ring, teeth
from organic import blackberry, blob, bramble, fan, leaf, salmon, taper
from sushi import lampbar, pipe
import math
import random

TAU = math.tau


def pole(back, front, r=.13, cap='ochre'):
    lathe([(r * .75, -back), (r, -back + .05), (r, front)], 'gun', 14, 'y')
    pommel(back - .1, r * 1.75, cap)


def crystal(p, d, L, r, seed=0, mat='ice'):
    """A splinter of ice with five sides and a slanted tip."""
    rnd = random.Random(seed)
    m = aim(p, V(p) + V(d), (.3, .5, .8)).m
    turn = rnd.uniform(0, 72)
    hull([m @ V((r * k * math.cos(math.radians(turn + 72 * i)), r * k * math.sin(math.radians(turn + 72 * i)), z * L)) for i in range(5) for z, k in ((0, .8), (.62 + .05 * math.sin(i * 2), 1))] + [m @ V((r * .2, 0, L))], mat, .008)


def drip(p, L, r, mat):
    """A drop that is about to fall."""
    p = V(p)
    taper([p, p - V((0, 0, L * .5)), p - V((0, 0, L))], r * .75, r * .45, mat, 8, .06)
    blob(p - V((0, 0, L)), r, mat, (1, 1, 1.35), sub=2)


def rime(spots, size, seed=0):
    """Ice that grows out of a surface: (place, direction) pairs."""
    rnd = random.Random(seed)
    for i, (p, d) in enumerate(spots):
        for k in range(3):
            t = V(d) + V((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(-.5, .5))) * (k > 0)
            crystal(p, t.normalized(), size * rnd.uniform(.6, 1.1) * (1 if k == 0 else .6), size * .2, seed + i * 7 + k)


# ------------------------------------------------------------------ mop, and the hook it turns into elsewhere
def mop():
    """Galley mop: a clamp on a pole, and a head of thick wet noodles that are still alive."""
    grip(.7, .8, 'rubber')
    pole(1.9, 2.6)
    for f in (-1.35, 1.15):
        ring(f, .2, 'ochre', .16)
    for fr, s in both(.135, 1.85, 0):
        with fr:
            stripes([(-.42, -.07), (.42, -.07), (.42, .07), (-.42, .07)], .02)
    loft([O(.14, .16, .05, 2.2), O(.2, .24, .07, 2.4), O(.24, .5, .1, 2.72), O(.27, .7, .1, 2.95), O(.27, .7, .1, 3.3), O(.2, .64, .08, 3.38)], 'dark', .022, 2, trim='gun')
    cheek([(2.62, -.3), (2.92, -.6), (3.26, -.6), (3.26, .6), (2.92, .6), (2.62, .3)], .245, .07, 'red', .05, panel=1, bolts=((3.1, -.48), (3.1, .48), (2.76, 0)))
    lit(3.02, 0, .325, .14, .6)
    for z in (-.42, .42):  # jaws that clamp the strands
        piston(P(0, 1.75, z * .3), P(0, 2.75, z), .075)
    rnd = random.Random(3)
    for i in range(48):  # noodles
        a, z = rnd.uniform(-1, 1), rnd.uniform(-.62, .62)
        L, x = rnd.uniform(2.1, 3.3) * (1 - .3 * abs(z)), a * .2
        sway, w = rnd.uniform(-.3, .3), rnd.uniform(0, TAU)
        q = [P(x * (1 + 1.1 * t) + sway * .5 * t * t, 3.25 + L * t, z * (1 + .42 * t) + .11 * math.sin(w + t * 5) * t - .3 * t * t + sway * .5 * t * t) for t in (0, .2, .4, .6, .8, 1)]
        m = 'bone' if i % 5 else 'butter' if i % 10 else 'tendon'
        taper(q, rnd.uniform(.075, .105), .05, m, 8, .13, .06, i)
        blob(q[-1], .055, m, sub=1)
    for i, z in enumerate((-.62, -.5, -.74)):  # still dripping
        drip(P(.06 * (-1) ** i, 4.2 + .55 * i, z - .12 * i), .22, .06, 'coolant')
    pipe([P(0, -1.6, .16), P(.18, -.6, .3), P(.16, 1.2, .32), P(0, 2.5, .4)], .05, 'cable')


def lighter():
    """Grill lighter: a gas gun with a long neck, a lump of charcoal glowing in its collar and a flame that never goes out."""
    grip(.75, .5, 'rubber')
    pommel(.75, .23, 'dark')
    loft([O(.16, .28, .06, .45), O(.27, .46, .1, .62), O(.28, .5, .11, 1.5), O(.2, .36, .08, 1.85), O(.13, .2, .05, 2.0)], 'dark', .022, 2, trim='gun')
    cheek([(.66, -.38), (1.44, -.44), (1.78, -.12), (1.7, .24), (.66, .38)], .28, .06, 'red', .05, panel=1, bolts=((.78, -.24), (.78, .24), (1.56, .1)))
    with at(0, -1.05, .62):  # tank
        lathe([(0, -.5), (.18, -.47), (.22, -.36), (.22, .4), (.16, .5), (0, .53)], 'butter', 20, 'y')
        for f in (-.42, 0, .42):
            ring(f, .27, 'gun', .1, 18)
    strap([P(0, .74, -.42), P(0, .5, -.66), P(0, .1, -.62), P(0, -.16, -.4), P(0, -.24, -.14)], .16, .05, 'gun', lambda p: V((0, -.2, -1)))
    shard(P(0, .52, -.24), P(0, .3, -.52), (1, 0, 0), .1, .06, 'ochre', .1, bolts=0)
    lathe([(.13, 1.9), (.13, 3.3), (.17, 3.34), (.17, 3.5), (.13, 3.54), (.13, 3.85)], 'gun', 18, 'y', .01)
    for f in (2.1, 2.45, 2.8):
        ring(f, .19, 'copper', .07, 16)
    # collar with the coal in it
    for a in range(0, 360, 60):
        with at(ry=a):
            tube([(0, -3.42, .16), (0, -3.72, .4), (0, -4.06, .36), (0, -4.26, .2)], .035, 'gun', 7)
    blob(P(0, 3.86, 0), .25, 'dark', (1, 1.1, 1), .5, 4, 2)
    for i, d in enumerate(fan(12, 2)):
        blob(P(0, 3.86, 0) + d * .2, .07, 'lamp', (1, 1, .7), .2, i, 1)
    for i, (x, z, L, r) in enumerate(((0, 0, 1.45, .2), (.1, .12, 1.0, .13), (-.1, .1, .85, .12), (.06, -.14, .9, .13), (-.07, -.1, 1.15, .12))):  # flame
        taper([P(x * .8, 4.0, z * .8), P(x * 1.6, 4.0 + L * .35, z * 1.6), P(x * 1.2, 4.0 + L * .7, z * 1.1 + .08), P(x * .4, 4.0 + L, z * .5 + .16)], r, .01, 'lamp' if i else 'butter', 10, .1)
    pipe([P(0, .5, .62), P(0, 0, .56), P(0, -.6, .3), P(0, -.95, .1)], .05, 'blood')


def conch():
    """Conch club: a spiked sea snail's shell on a hammer shaft, coral growing over the socket."""
    grip(.8, .6, 'cable')
    pommel(.8, .24)
    lathe([(.13, .6), (.17, .7), (.17, 1.6)], 'gun', 14, 'y')
    loft([O(.2, .24, .07, 1.0), O(.36, .4, .11, 1.25), O(.42, .46, .13, 1.75), O(.36, .4, .1, 1.95)], 'dark', .022, 2, trim='gun')
    cheek([(1.16, -.26), (1.72, -.34), (1.82, 0), (1.72, .34), (1.16, .26)], .4, .06, 'tide', .04, bolts=((1.3, 0), (1.66, .2), (1.66, -.2)))
    ring(2.0, .52, 'ochre', .2, 24)
    n, turns = 170, 4.2
    path = lambda t: (lambda a, R: P(R * math.cos(a), 4.95 - 2.5 * t ** 1.12, R * math.sin(a)))(TAU * turns * t + 1.6, .02 + .5 * t ** 1.35)
    rad = lambda t: .035 + .6 * t ** 1.3
    rings = []
    for i in range(n + 1):
        t = i / n
        c, d = path(t), (path(min(1, t + .01)) - path(max(0, t - .01))).normalized()
        out = V((c.x, 0, c.z)).normalized()
        side = d.cross(out).normalized()
        knob = 1 + .13 * max(0, math.cos(TAU * turns * t * 7)) ** 4
        rings.append([c + (out * math.cos(TAU * k / 20) * (1.12 if math.cos(TAU * k / 20) > 0 else .9) + side * math.sin(TAU * k / 20)) * rad(t) * knob for k in range(20)])
    loft(rings, 'shell', .0)
    taper([P(0, 1.9, 0), P(0, 2.7, 0), P(0, 3.6, 0)], .44, .3, 'shell', 14)  # its spindle
    for i in range(17):  # horns on the shoulder of the whorl
        t = 1 - i / (7 * turns)
        c = path(t)
        out = V((c.x, 0, c.z)).normalized()
        b = c + (out + V((0, .3, 0))) * rad(t) * .84
        L = .95 * rad(t)
        taper([b, b + out * L * .5 + V((0, .03, 0)), b + out * L + V((0, .14, 0))], .3 * rad(t), .012, 'bone', 9, .1)
    c, d = path(1), (path(1) - path(.985)).normalized()  # the mouth
    with aim(c, c + d, (.2, .3, .9)):
        lathe([(rad(1) * .98, -.06), (rad(1) * 1.22, .06), (rad(1) * 1.24, .12), (rad(1) * .9, .06), (rad(1) * .6, -.12), (0, -.2)], 'pink', 26)
    rnd = random.Random(8)
    for i in range(12):  # coral
        a = TAU * i / 12
        p = P(.4 * math.cos(a), 1.3 + .3 * (i % 2), .42 * math.sin(a))
        o = V((math.cos(a), 0, math.sin(a)))
        q = p + o * .26 + V((0, -.2 - rnd.uniform(0, .15), 0))
        taper([p, (p + q) / 2 + o * .06, q], .075, .05, 'pink', 8, .1, .2, i)
        for s in (-1, 1):
            e = q + o * rnd.uniform(.05, .16) + V((0, -rnd.uniform(.1, .22), 0)) + V((-o.z, 0, o.x)) * s * .13
            taper([q, (q + e) / 2, e], .05, .04, 'pink', 7, .1, .2, i + s)
            blob(e, .055, 'bone', sub=1)


def lash():
    """Barbed lash: a braided vine with a steel spine, thorns as long as fingers, and a hooked tip."""
    grip(.85, .5, 'cable')
    pommel(.85, .25, 'dark', 'spore')
    loft([O(.15, .2, .05, .45), O(.26, .32, .09, .62), O(.28, .36, .1, 1.0), O(.2, .24, .07, 1.2)], 'dark', .02, 1, trim='gun')
    cheek([(.6, -.22), (1.0, -.28), (1.12, 0), (1.0, .28), (.6, .22)], .26, .05, 'teal', .03, bolts=((.7, 0), (1.0, .14), (1.0, -.14)))
    c = lambda t: P(.1 * math.sin(t * 9), 1.05 + 4.9 * t, .62 * math.sin(t * 7.4) * (.35 + .65 * t))
    n = 44
    for k in range(3):  # three strands around each other
        taper([c(i / n) + V((math.cos(i * .62 + k * TAU / 3), 0, math.sin(i * .62 + k * TAU / 3))) * .13 * (1 - .6 * i / n) for i in range(n + 1)], .125, .035, 'vine', 9, .1, .12, k)
    for i in range(1, 9):  # steel vertebrae
        t = i / 9
        with aim(c(t), c(t + .02), (0, 0, 1)):
            k = 1 - .55 * t
            lathe([(.2 * k, -.07), (.29 * k, -.05), (.29 * k, .05), (.2 * k, .07)], 'gun', 14, bevel=.01)
            for a in (0, 180):
                with at(rz=a):
                    box(0, -.3 * k, 0, .1 * k, .1 * k, .1, 'ochre', .01)
    for i in range(26):  # thorns
        t = .06 + .9 * i / 26
        a = i * 2.4
        d, k = V((math.cos(a), 0, math.sin(a))), 1 - .5 * t
        p = c(t) + d * .16 * k
        taper([p, p + d * .24 * k + V((0, .04, 0)), p + d * .46 * k + V((0, .2 * k, 0))], .085 * k, .006, 'thorn', 8, .1)
    e = c(1)
    taper([e, e + V((0, -.25, .1)), e + V((0, -.42, -.12)), e + V((0, -.3, -.42))], .09, .008, 'blade', 9, .06)
    for i, t in enumerate((.22, .47, .72)):
        leaf(c(t), c(t) + V((.3 * (-1) ** i, -.2, .4)), (.7 * (-1) ** i, 0, .7), .5, i, mat='pod')


# ------------------------------------------------------------------ the fangs
def fang(glow, main, second, edge=None, bend=.35, guard='bone'):
    """The body that bloodletter and what grows from it share: a broad blade with a lit gutter down its middle, and teeth for a guard."""
    grip(.85, .5, 'rubber')
    pommel(.85, .25, main, glow)
    loft([O(.16, .26, .06, .45), O(.25, .44, .1, .62), O(.26, .5, .1, 1.0), O(.17, .4, .07, 1.2)], 'dark', .022, 2, trim='gun')
    cheek([(.62, -.34), (1.0, -.44), (1.14, 0), (1.0, .44), (.62, .34)], .25, .06, main, .04, bolts=((.74, -.2), (.74, .2), (1.0, 0)))
    f0, L = 1.1, 3.75
    rise = lambda u: bend * u * u
    a, b = spline([(0, .34), (.25, .5), (.6, .44), (.85, .26), (1, .02)]), spline([(0, -.34), (.25, -.52), (.6, -.44), (.85, -.24), (1, -.04)])
    top, low = (lambda u: rise(u) + a(u)), (lambda u: rise(u) + b(u))
    g = lambda u: rise(u) + .0
    # two halves with the gutter between them
    blade(top, lambda u: g(u) + .075 * (1 - u), f0, L, .1, edge or 'blade', .55, 24)
    blade(lambda u: g(u) - .075 * (1 - u), low, f0, L, .1, edge or 'blade', .45, 24)
    tube([P(0, f0 - .05 + L * u, g(u)) for u in (0, .15, .3, .45, .6, .75, .88)], .07, glow, 9)
    for i, u in enumerate((.1, .28, .46, .64)):  # bridges over it
        for fr, s in both(.095, f0 + L * u, g(u)):
            with fr:
                hull([(x, y, z) for y in (0, -.05) for x, z in ((-.06, -.19), (.06, -.19), (.06, .19), (-.06, .19))], 'gun', .012)
                bolt(0, -.05, .13, .03), bolt(0, -.05, -.13, .03)
    for s in (-1, 1):  # guard of teeth
        for z, k in ((.5, 1), (.3, .7), (-.3, .7), (-.5, 1)):
            p = P(s * .12, .98, z * .85)
            q = 1 if z > 0 else -1
            taper([p, p + V((s * .06, -.22 * k, q * .14 * k)), p + V((s * .02, -.55 * k, q * .1 * k))], .1 * k, .008, guard, 9, .08)
    pipe([P(0, -1.0, .16), P(0, -.4, .42), P(0, .4, .5), P(0, .9, .3)], .06, 'blood')
    return f0, L, top, low, g


def bloodletter():
    """Bloodletter: a broad blade that drinks through the gutter in its middle, tied to the hilt with raw muscle."""
    f0, L, top, low, _ = fang('juice', 'red', 'dark')
    teeth(low, f0, L, (.3, .4, .5, .6), .11, up=-1)
    for s in (-1, 1):
        salmon([P(s * .22, .7, .12), P(s * .24, 1.3, .2), P(s * .13, 2.1, .3)], .24, .1, (s, 0, 0), 3 + s, (.4, .2))
        salmon([P(s * .22, .7, -.12), P(s * .24, 1.25, -.22), P(s * .13, 1.9, -.3)], .2, .1, (s, 0, 0), 7 + s, (.4, .2))
    for i, (u, k) in enumerate(((.2, .2), (.42, .3), (.62, .18))):  # it runs over the edge
        drip(P(.02, f0 + L * u, low(u) + .05), k, .055, 'juice')


def freezerfang():
    """Freezer fang: the same blade, frozen. Ice has grown along its back and out of the hilt."""
    f0, L, top, low, g = fang('coolant', 'tide', 'dark', guard='ice')
    rnd = random.Random(4)
    for i in range(12):
        u = .06 + .07 * i
        crystal(P(rnd.uniform(-.04, .04), f0 + L * u, top(u) - .06), (rnd.uniform(-.3, .3), -.7, 1), .52 - .03 * i + rnd.uniform(-.06, .1), .13 - .006 * i, i)
    for i in range(6):
        u = .16 + .11 * i
        crystal(P(0, f0 + L * u, low(u) + .05), (0, -.6, -1), .26 - .02 * i, .07, 40 + i)
    for s in (-1, 1):
        rime([(P(s * .28, .66, .3), (s, .2, .5)), (P(s * .3, .8, -.3), (s, .3, -.4)), (P(s * .3, 1.02, .1), (s, -.8, .3))], .36, 60 + s)
        with at(s * .3, -.82, 0):
            lathe([(0, -.3), (.1, -.27), (.12, -.2), (.12, .24), (.08, .3), (0, .32)], 'coolant', 14, 'y')
            for f in (-.22, .22):
                ring(f, .15, 'gun', .08, 14)


def brothdrinker():
    """Brothdrinker: a fang wound with feeding tubes, and two glass bulbs of broth at the hilt that fill as it bites."""
    f0, L, top, low, g = fang('butter', 'cream', 'ochre', bend=-.1)
    for s in (-1, 1):
        with at(s * .42, -.62, .0):
            lathe([(0, -.42), (.16, -.38), (.25, -.18), (.25, .14), (.15, .34), (.09, .46), (0, .48)], 'butter', 20, 'y')
            ring(.36, .17, 'gun', .12, 16), ring(-.34, .2, 'ochre', .1, 16)
            for a in range(0, 360, 90):
                with at(ry=a + 45):
                    tube([(0, .34, .19), (0, .1, .285), (0, -.14, .285), (0, -.36, .16)], .022, 'gun', 6)
        n = 34  # tubes that climb the blade
        taper([P(s * (.2 - .0022 * i), 1.0 + i * .075, g(i / 50) + .3 * math.sin(i * .5 + (0 if s > 0 else 2.6)) * (1 - i / 60)) for i in range(n)], .05, .025, 'blood', 8, .08)
    lathe([(.1, 4.5), (.13, 4.55), (.13, 4.68), (.05, 4.98), (0, 5.0)], 'gun', 12, 'y')
    for i, u in enumerate((.3, .5, .7)):
        for z in (top(u) - .04, low(u) + .04):
            with at(0, -(f0 + L * u), z):
                lathe([(.05, -.05), (.09, -.03), (.09, .03), (.05, .05)], 'ochre', 12, 'x', .008)


def blackthorn():
    """Blackthorn fang: the lash has grown into the blade. Thorns for an edge, sloes along the vine."""
    f0, L, top, low, g = fang('juice', 'plum', 'dark', edge='wine', bend=.5, guard='thorn')
    for i in range(13):
        u = .08 + .066 * i
        for f, q in ((top, 1), (low, -1)):
            p = P(0, f0 + L * u, f(u) - q * .05)
            k = (.42 if i % 2 else .3) * (1 - .4 * u)
            taper([p, p + V((0, -.05, q * k * .5)), p + V((0, -.2 * (1 if q > 0 else .6), q * k))], .085 * (1 - .4 * u), .006, 'thorn', 8, .08)
    n = 40
    for k in (0, math.pi):
        taper([P(.17 * math.cos(i * .42 + k), .95 + i * .085, g(i * .085 / L) + (.36 - .004 * i) * math.sin(i * .42 + k)) for i in range(n)], .06, .025, 'vine', 9, .08, .2, 5)
    for i, (x, f, z) in enumerate(((.24, 1.4, .3), (-.24, 1.55, -.24), (.22, 2.4, -.2), (-.2, 2.6, .3), (.17, 3.3, .3), (-.17, 3.5, .06))):
        blackberry(P(x, f, z), (.15, .15, .15), 16, i)
        leaf(P(x, f, z), P(x * 1.6, f + .3, z + .24), (x * 4, 0, .4), .4, i, mat='leaf')


# ------------------------------------------------------------------ ladles
def scoop(liquid, main, trim='ochre'):
    """A ladle at mech size: a pole, a bent neck and a bowl with portholes."""
    grip(.7, .8, 'cable')
    pole(1.8, 2.7, cap=trim)
    for f in (-1.25, 1.2):
        ring(f, .2, 'dark', .16)
    loft([O(.15, .18, .05, 2.3), O(.2, .26, .07, 2.5), O(.2, .28, .07, 3.0), O(.14, .2, .05, 3.2)], 'dark', .02, 1, trim='gun')
    cheek([(2.42, -.17), (2.98, -.2), (3.12, 0), (2.98, .2), (2.42, .17)], .2, .05, main, .03, bolts=((2.52, 0), (2.94, 0)))
    for z in (-.09, .09):
        tube([P(0, 3.0, z), P(0, 3.5, z + .1), P(0, 3.95, z + .3), P(0, 4.2, z + .34)], .075, 'gun', 10)
    for s in (-1, 1):
        piston(P(s * .2, 2.6, .1), P(s * .16, 3.8, .3), .055)
    R, c = .95, (4.95, .28)
    with at(0, -c[0], c[1]):
        lathe([(0, -R), (R * .5, -R * .87), (R * .87, -R * .5), (R, 0), (R * 1.04, .08), (R * 1.04, .16), (R * .94, .16), (R * .9, 0), (R * .78, -R * .45), (R * .4, -R * .78), (0, -R * .88)], 'dark', 36, bevel=.012)
        hoop_z(R * 1.0, .04, .2, 'gun')
        with at(0, 0, .02):
            lathe([(0, .05), (R * .5, .03), (R * .9, 0), (R * .9, -.1)], liquid, 32)
        for a in range(0, 360, 45):  # portholes
            with at(rz=a), at(0, -R * .85, -R * .48, rx=30):
                with at(rx=90):
                    lathe([(.0, .05), (.13, .05), (.13, .0)], liquid, 16)
                    lathe([(.13, .0), (.13, .08), (.19, .1), (.21, .0)], trim, 16, bevel=.01)
        for a in (45, 135, 225, 315):  # straps
            with at(rz=a + 22.5):
                strap([V((0, -R * 1.02, .05)), V((0, -R * .92, -R * .46)), V((0, -R * .54, -R * .9)), V((0, -.05, -R * 1.05))], .16, .045, main, lambda p: V((p[0], p[1], p[2])))
        with at(0, 0, -R * 1.0):
            lathe([(0, -.14), (.16, -.12), (.2, .04), (0, .1)], trim, 16, bevel=.01)
        with at(0, -R * 1.02, .12):  # pouring lip
            hull([(x, y, z) for x, y in ((-.24, .06), (.24, .06), (.1, -.26), (-.1, -.26)) for z in (-.08, .06)], 'gun', .02)
    pipe([P(0, -1.5, .16), P(.18, -.4, .3), P(.18, 1.6, .3), P(0, 2.9, .42), P(0, 3.9, .7), P(0, 4.2, .52)], .055, 'blood')
    return R, c


def hoop_z(r, z0, z1, mat):
    lathe([(r * .98, z0), (r * 1.1, z0 + .02), (r * 1.1, z1 - .02), (r * .98, z1), (r * .98, z0)], mat, 36, bevel=.01)


def ladle():
    """Soup ladle: a bowl of hot broth on a pole. What spills over burns."""
    R, (f, z) = scoop('butter', 'cream')
    rnd = random.Random(2)
    for i, (x, y, r) in enumerate(((.3, .2, .2), (-.35, -.1, .17), (.1, -.4, .15), (-.1, .42, .14), (.45, -.25, .1))):  # dumplings and peas afloat
        blob(P(x, f + y, z + .08), r, 'bone' if i < 2 else 'pea', (1, 1, .8), .1, i)
    for i in range(3):
        drip(P(1.0 * math.cos(i * 2.2 + .5), f + 1.0 * math.sin(i * 2.2 + .5), z + .12), .3 + .12 * i, .07, 'butter')


def venomladle():
    """Venom ladle: rotten marinade bubbles in the bowl, and toadstools have taken the neck."""
    R, (f, z) = scoop('spore', 'plum', 'gun')
    rnd = random.Random(6)
    for i in range(9):
        a, d = rnd.uniform(0, TAU), rnd.uniform(0, .72)
        blob(P(d * math.cos(a), f + d * math.sin(a), z + .06), rnd.uniform(.07, .2), 'spore', (1, 1, .8), sub=2)
    for i, (x, g, h, d, r) in enumerate(((.16, 2.55, .28, (.4, .2, 1), .3), (-.18, 2.85, .22, (-.6, -.1, .9), .24), (.1, 3.35, .3, (.3, -.3, 1), .22), (-.1, 2.3, -.18, (-.6, .2, -.8), .2), (.2, 3.0, -.1, (1, 0, -.4), .2))):
        toadstool(P(x, g, h), V(d), r, r * 1.3, i)
    for i in range(5):
        a = i * 1.3
        drip(P(1.02 * math.cos(a), f + 1.02 * math.sin(a), z + .12), .35 + .2 * (i % 3), .08, 'spore')
    for s in (-1, 1):  # fangs hold the rim
        for a in (.5, 1.1):
            p = P(s * R * math.cos(a), f + R * math.sin(a), z + .12)
            taper([p, p + V((s * .12, -.12, .2)), p + V((-s * .02, -.1, .46))], .09, .008, 'bone', 9, .08)


# ------------------------------------------------------------------ torch
def everflame():
    """Everflame brand: a cage of iron petals around a fire that feeds on broth."""
    grip(.7, .55, 'rubber')
    pole(1.3, 1.2, cap='dark')
    loft([O(.2, .22, .07, .75), O(.34, .38, .12, .95), O(.36, .4, .12, 1.6), O(.26, .3, .09, 1.8)], 'dark', .024, 2, trim='gun')
    cheek([(.94, -.24), (1.56, -.28), (1.7, 0), (1.56, .28), (.94, .24)], .355, .055, 'ochre', .04, panel=1, bolts=((1.04, .1), (1.04, -.1)))
    lit(1.4, 0, .41, .3, .07, 'butter')
    for s in (-1, 1):  # flasks of broth
        with at(0, -1.2, s * .58):
            lathe([(0, -.42), (.14, -.4), (.18, -.3), (.18, .28), (.1, .42), (0, .44)], 'butter', 18, 'y')
            for f in (-.32, .02, .32):
                ring(f, .22, 'gun', .08, 16)
        pipe([P(0, 1.6, s * .58), P(0, 1.95, s * .6), P(0, 2.1, s * .4)], .05, 'blood')
    lathe([(.2, 1.7), (.5, 1.95), (.58, 2.15), (.5, 2.3), (.36, 2.2), (0, 2.12)], 'gun', 26, 'y', .015)
    for i in range(7):  # petals
        a = 360 * i / 7
        with at(ry=a):
            strap([V((0, -2.1, .46)), V((0, -2.55, .86)), V((0, -3.15, .9)), V((0, -3.7, .62)), V((0, -4.05, .74))], .24, .06, 'dark' if i % 2 else 'red', lambda p: V((0, 0, 1)), .25, 1)
            bolt(0, -2.2, .6, .05)
    hoop([(.8, 2.75), (.93, 2.8), (.93, 2.95), (.8, 3.0)], 'ochre', 30, .012)
    rnd = random.Random(9)
    blob(P(0, 2.75, 0), .5, 'butter', (1, 1.3, 1), .3, 2)
    for i in range(15):  # fire
        a, d = rnd.uniform(0, TAU), rnd.uniform(.05, .42)
        x, z, L = d * math.cos(a), d * math.sin(a), rnd.uniform(1.3, 2.6) * (1.1 - d)
        taper([P(x, 2.7, z), P(x * 1.5, 2.7 + L * .35, z * 1.5), P(x * 1.1 + .06 * math.sin(i), 2.7 + L * .7, z * 1.1 + .1), P(x * .3, 2.7 + L, z * .4 + .12 * math.sin(i * 2))], .2 * (1.2 - d), .01, 'lamp' if i % 3 else 'butter', 9, .1)


# ------------------------------------------------------------------ ghost shiv and the light cutters
def ghostshiv():
    """Ghost shiv: half of its blade is gone. What is left floats in line, held by a thread of light."""
    grip(.85, .55, 'cable')
    pommel(.85, .23, 'plum', 'coolant')
    loft([O(.14, .28, .06, .5), O(.21, .42, .08, .62), O(.21, .44, .08, 1.0), O(.13, .34, .05, 1.14)], 'dark', .02, 1, trim='gun')
    cheek([(.64, -.32), (1.0, -.38), (1.12, .08), (.92, .32), (.66, .32)], .21, .06, 'plate', .04, bolts=((.76, -.16), (.76, .18)))
    top, low = spline([(0, .3), (.4, .4), (.76, .26), (1, -.02)]), spline([(0, -.34), (.3, -.44), (.72, -.34), (1, -.06)])
    f0, L = 1.1, 3.75
    cuts = ((0, .2), (.26, .42), (.48, .61), (.67, .79), (.85, 1))
    for i, (u0, u1) in enumerate(cuts):
        slant = .05
        lift = .05 * math.sin(i * 2.2)
        rings = []
        for q in (-1, 1):
            k = .085 * (1 - .4 * u0)
            pts = [(u0 + slant * .5, top(u0)), (u1 + slant * .5, top(u1)), (u1 - slant * .5, low(u1)), (u0 - slant * .5, low(u0))]
            rings.append([(q * k, -(f0 + L * min(1, max(0, u))), z + lift) for u, z in pts])
        loft(rings, 'blade' if i < 2 else 'ice', .02)
        if i < 4:
            u = u1 + .025
            box(0, -(f0 + L * u), (top(u) + low(u)) / 2 + lift, .05, .05, (top(u) - low(u)) * .8, 'coolant', .01)
    tube([P(0, 1.0, 0), P(0, 2.4, .02), P(0, 4.0, -.02), P(0, 4.75, -.04)], .032, 'coolant', 8)
    for s in (-1, 1):  # projectors
        with at(s * .3, -1.1, .0):
            lathe([(.05, -.4), (.11, -.35), (.11, .2), (.15, .24), (.15, .34), (.07, .3), (.07, .1)], 'gun', 14, 'y', .01)
            lathe([(0, .2), (.075, .2)], 'coolant', 12, 'y')
        box(s * .22, -.9, 0, .12, .3, .14, 'dark', .012)
    with at(0, -.9, .54):  # core
        lathe([(0, -.32), (.13, -.28), (.17, 0), (.13, .28), (0, .32)], 'coolant', 18, 'y')
        for f in (-.24, 0, .24):
            ring(f, .21, 'ochre' if f == 0 else 'gun', .08, 16)
    pipe([P(0, .5, .54), P(0, 0, .56), P(0, -.6, .4), P(0, -.98, .12)], .045, 'blood')


def beam(light, core, main, second, spikes=None):
    """A chef's knife made of light between two rails."""
    grip(1.0, .5, 'rubber', .15)
    pommel(1.0, .24, main, light)
    loft([O(.15, .2, .05, .4), O(.26, .38, .1, .56), O(.27, .46, .1, 1.25), O(.18, .5, .07, 1.5)], 'dark', .022, 2, trim='gun')
    cheek([(.6, -.3), (1.2, -.38), (1.42, -.2), (1.42, .3), (1.2, .4), (.6, .3)], .265, .06, main, .05, panel=1, bolts=((.72, -.16), (.72, .16), (1.3, -.1)))
    lit(1.02, 0, .33, .34, .07, light)
    for i in range(4):
        ring(-.2 - .17 * i, .19, second, .05, 16)
    # rails: a long one above, a short one below
    rise = lambda u: .3 * u * u
    f0, L = 1.35, 4.65
    hi, lo = spline([(0, .36), (.5, .34), (.86, .16), (1, -.06)]), spline([(0, -.5), (.5, -.5), (.82, -.3), (1, -.1)])
    top, low = (lambda u: hi(u) + rise(u)), (lambda u: lo(u) + rise(u))
    n = 24
    for k, m, a, b in ((.03, light, .0, .0), (.012, core, .1, .1)):
        rings = []
        for i in range(n + 1):
            u = i / n
            p, q = top(u) - a, low(u) + b
            p = max(p, q + .015)
            rings.append([(-k if m == light else -.045, -(f0 + L * u), (p + q) / 2), (0, -(f0 + L * u), p), (k if m == light else .045, -(f0 + L * u), (p + q) / 2), (0, -(f0 + L * u), q)])
        loft(rings, m, 0)
    strap([P(0, 1.2, .46), P(0, 2.2, top(.18) + .07), P(0, 3.4, top(.44) + .07), P(0, 4.4, top(.66) + .06)], .2, .1, 'dark', lambda p: V((0, 0, 1)), .5, 1)
    strap([P(0, 1.2, -.46), P(0, 1.7, low(.08) - .07), P(0, 2.4, low(.22) - .06)], .17, .09, 'dark', lambda p: V((0, 0, -1)), .4, 1)
    for f, q in ((1.75, 1), (2.5, 1), (3.25, 1), (4.0, 1), (1.7, -1)):
        u = (f - f0) / L
        z = (top(u) + .09) if q > 0 else (low(u) - .09)
        for fr, s in both(.06, f, z):
            with fr:
                with at(rx=90):
                    lathe([(0, .05), (.055, .05), (.055, 0)], light, 12)
                    lathe([(.055, 0), (.055, .06), (.1, .06), (.11, 0)], second, 14, bevel=.008)
    pipe([P(0, -1.1, .14), P(0, -.3, .46), P(0, .5, .6), P(0, 1.3, .62)], .05, 'cable')
    for s in (-1, 1):
        salmon([P(s * .2, .8, -.36), P(s * .22, 1.3, -.42), P(s * .1, 2.0, -.58)], .15, .08, (s, 0, 0), 4 + s, (.4, .2))
    return top, low, f0, L


def arccutter():
    """Arc cutter: a chef's knife of mint-green light."""
    beam('coolant', 'coolant', 'cream', 'copper')


def blackout():
    """Blackout cutter: the light has gone bad. A black blade with a burning rim."""
    top, low, f0, L = beam('juice', 'gap', 'plum', 'gun')
    for s in (-1, 1):  # the crystal at its root
        rime([(P(s * .24, 1.35, .1), (s, -.5, .4)), (P(s * .26, 1.1, -.24), (s, .1, -.5))], .34, 11 + s)
        for i in range(4):
            taper([P(s * .28, 1.2, .1), P(s * .16, 1.7 + .2 * i, .3 - .2 * i), P(s * .06, 2.2 + .35 * i, .36 - .24 * i)], .05, .012, 'blood', 8, .1, .3, i)


def oyster():
    """Oyster rapier: a thin blade out of a half-open oyster, with the pearl for a counterweight."""
    grip(.9, .4, 'cable', .14)
    lathe([(.1, -1.05), (.17, -.98), (.12, -.86)], 'gun', 14, 'y', .01)
    blob(P(0, -1.24, 0), .27, 'steel')
    for a in range(0, 360, 90):
        with at(ry=a + 45):
            tube([(0, .95, .1), (0, 1.12, .28), (0, 1.38, .26), (0, 1.52, .06)], .03, 'ochre', 7)
    for s in (-1, 1):  # the two valves, hinged at the grip and standing open
        with at(s * .1, -.34, .0, rz=s * 13):
            shape = lambda a: .86 + .16 * math.cos(a) + .1 * math.cos(2 * a)
            for j in range(7):  # frills of shell, one on top of the other
                k = 1 - .125 * j
                rim = [(a, k * shape(a) * (1 + .05 * math.sin(a * 13 + j * 1.7) + .03 * math.sin(a * 23 + 2 * j))) for a in (TAU * i / 60 for i in range(60))]
                lay = lambda q, x: [(s * (x + .02 * math.sin(a * 13 + j)), -(.82 * k + r * q * math.cos(a) * .92), r * q * math.sin(a) * .95) for a, r in rim]
                x = .03 + .062 * j
                loft([lay(1, x), lay(1.0, x + .035), lay(.9, x + .085)], 'shell' if j % 2 == 0 else 'worn', 0)
            loft([[(s * -.02 * q, -(.82 + r * w * math.cos(a) * .9), r * w * math.sin(a) * .92) for a, r in [(TAU * i / 60, .86 + .16 * math.cos(TAU * i / 60) + .1 * math.cos(TAU * i / 30)) for i in range(60)]] for q, w in ((0, .98), (1, .9))], 'bone', 0)
    with at(0, -.36, 0):  # hinge
        cyl(0, 0, 0, .13, .62, 'gun', 'z', .015, 16)
        for z in (-.24, 0, .24):
            lathe([(.12, z - .05), (.17, z - .04), (.17, z + .04), (.12, z + .05)], 'ochre', 16, bevel=.008)
    salmon([P(-.4, .8, -.02), P(0, .95, .02), P(.4, .8, -.02)], .5, .18, (0, 0, 1), 3, (.5, .5), .3)
    blob(P(.3, 1.0, .1), .15, 'steel'), blob(P(-.28, 1.05, .08), .1, 'steel')
    loft([O(.1, .13, .04, .6), O(.12, .15, .04, 1.1), O(.09, .12, .03, 1.7)], 'dark', .012, trim='gun')
    lathe([(.11, 1.6), (.19, 1.66), (.19, 1.78), (.1, 1.84)], 'ochre', 16, 'y', .01)
    top, low = spline([(0, .13), (.7, .085), (1, .012)]), spline([(0, -.13), (.7, -.085), (1, -.012)])
    blade(top, low, 1.7, 4.7, .07, 'blade', .5, 22, .6)
    for s in (-1, 1):
        tube([P(s * .064, 1.9, 0), P(s * .05, 3.4, 0), P(s * .04, 4.6, 0)], .018, 'lamp', 6)
    strap([P(0, .5, -.75), P(0, .0, -.72), P(0, -.6, -.5), P(0, -.95, -.14)], .13, .05, 'ochre', lambda p: V((0, 0, -1)))


HELD = {'mop': mop, 'lighter': lighter, 'conch': conch, 'lash': lash, 'bloodletter': bloodletter, 'freezerfang': freezerfang, 'brothdrinker': brothdrinker, 'blackthorn': blackthorn,
        'ladle': ladle, 'venomladle': venomladle, 'everflame': everflame, 'ghostshiv': ghostshiv, 'arccutter': arccutter, 'blackout': blackout, 'oyster': oyster}
