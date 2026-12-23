"""The second line of arms: what the Bread Hammer forges, four longbows, three more ladles and a knife that cuts nothing away.

Same rules as in melee.py: they point along -Y with the grip at the origin, edge down, and look finished from both sides.
A longbow stands upright in the hand. Its string and arrow are the part called barrel, so a shot can move them.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, cyl, hull, lathe, loft, piston, shard, slab, strap, stripes, tube, vent
from arsenal import loaf
from banquet import chain
from curved import spline
from fused import clover, urchin
from galley import crystal, drip, pole, scoop
from guns import toadstool
from melee import O, P, blade, both, cheek, grip, hoop, lit, pommel, ring, teeth
from organic import blob, blueberry, bramble, fan, leaf, taper
from sushi import lampbar, pipe
import math
import random

TAU = math.tau


# ------------------------------------------------------------------ Toast: the hammer, and what it makes
def breadhammer():
    """Bread hammer: a forge hammer with a block of stale loaf for a face. It knocks gear into shape without a dent."""
    grip(.8, .7, 'cable', .23)
    lathe([(.17, -1.0), (.2, -.95), (.24, 1.5), (.21, 2.3), (.16, 3.6)], 'nut', 14, 'y')
    pommel(.95, .33, 'ochre')
    for f in (.86, 2.3):
        ring(f, .31, 'dark', .16)
    f = 3.35
    # iron cheeks round the eye
    hull([(x, -f + y, z) for x in (-.42, .42) for y, z in ((-.58, -.5), (-.58, .5), (.58, -.5), (.58, .5), (-.7, -.2), (-.7, .2), (.7, -.2), (.7, .2))], 'dark', .05, 2, trim='gun')
    cheek([(f - .5, -.3), (f + .5, -.3), (f + .5, .3), (f - .5, .3)], .42, .07, 'red', .05, panel=1, bolts=((f - .38, -.18), (f + .38, -.18), (f - .38, .18), (f + .38, .18)))
    for fr, _ in both(.5, f, 0):  # a wheat ear, chased in brass
        with fr:
            tube([(0, -.01, -.22), (0, -.02, .22)], .022, 'ochre', 6)
            for i in range(4):
                for s in (-1, 1):
                    with at(s * .055, -.02, -.12 + i * .1, ry=s * 34):
                        blob((0, 0, 0), .052, 'ochre', (.6, .5, 1.3), sub=2)
    # the face: a loaf, banded so it can't split
    with at(0, -f, -.45, rx=90):
        loaf(1.35, .66, 0, 9, .045, .42, 2)
    for z, r in ((-.66, .7), (-1.36, .68)):
        with at(0, -f, z):
            lathe([(r - .1, -.09), (r + .04, -.07), (r + .04, .07), (r - .1, .09)], 'gun', 20, bevel=.012)
            for i in range(8):
                with at(rz=i * 45), at(0, -r - .03, 0):
                    bolt(0, 0, 0, .05)
    with at(0, -f, -1.78):
        lathe([(.0, 0), (.5, .02), (.6, .1), (.6, .2), (.5, .26)], 'steel', 20, bevel=.02)
    # the peen: a wedge with fire in the seam
    hull([(x, -f + y, z) for x, y, z in ((-.36, -.42, .46), (.36, -.42, .46), (-.36, .42, .46), (.36, .42, .46), (-.3, -.1, 1.3), (.3, -.1, 1.3), (-.3, .1, 1.3), (.3, .1, 1.3))], 'steel', .03, 1, trim='gun')
    lit(f, .56, .43, .5, .07, 'butter')
    for fr, _ in both(.35, f, .92):
        with fr:
            stripes([(-.2, -.1), (.2, -.1), (.12, .12), (-.12, .12)], .02)


def sausage(a, b, r, seed=0, char=3):
    """One link: a tight skin between two twists, with grill marks."""
    a, b = V(a), V(b)
    d, L = (b - a).normalized(), (b - a).length
    with aim(a, b, (1, 0, .2)):
        lathe([(0, 0), (r * .22, .01), (r * .34, L * .05), (r * .78, L * .13), (r * .98, L * .27), (r * 1.02, L * .5), (r * .97, L * .74), (r * .76, L * .88), (r * .32, L * .96), (r * .2, L)], 'blood', 18)
        for i in range(char):  # seared stripes, one spiral round the link
            z = L * (.32 + .36 * i / max(1, char - 1))
            tube([(r * 1.0 * math.cos(t), r * 1.0 * math.sin(t), z + .07 * math.sin(t * 2)) for t in (TAU * k / 14 for k in range(15))], .035, 'gap', 6)
        for z in (.02, L - .02):
            lathe([(r * .2, z - .05), (r * .34, z - .03), (r * .34, z + .03), (r * .2, z + .05)], 'bone', 10)
            for s in (-1, 1):  # ends of the twine
                taper([(0, 0, z), (s * r * .4, -.05, z + .03), (s * r * .62, -.02, z - .08)], .025, .012, 'bone', 5, .08)


def sausagechain():
    """Sausage chain: smoked links on a steel core, a spiked one at the end."""
    grip(.85, .5, 'cable')
    pommel(.85, .25, 'dark', 'roe')
    loft([O(.15, .2, .05, .45), O(.28, .32, .09, .62), O(.3, .36, .1, 1.0), O(.2, .24, .07, 1.2)], 'dark', .02, 1, trim='gun')
    cheek([(.6, -.24), (1.0, -.3), (1.12, 0), (1.0, .3), (.6, .24)], .28, .05, 'red', .03, bolts=((.7, 0), (1.0, .15), (1.0, -.15)))
    pts = [P(0, 1.2, 0), P(.12, 2.15, .3), P(-.1, 3.1, -.02), P(.1, 4.05, -.34), P(0, 5.0, -.04)]
    chain([P(0, .9, 0), *pts], .13, .036, 'gun')
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = (b - a).normalized()
        sausage(a + d * .09, b - d * .09, .3 + .02 * (i % 2), i)
        with aim(a - d * .02, a + d):  # shackle between two links
            lathe([(.1, -.08), (.2, -.06), (.2, .06), (.1, .08)], 'steel', 12, bevel=.01)
    # the last one is as fat as a fist, and studded
    e = P(0, 5.62, .06)
    blob(e, .5, 'blood', (.96, 1.16, .96), .05, 3)
    for d in fan(26, 4):
        if d.y > .72:
            continue
        p = e + V((d.x * .46, d.y * .55, d.z * .46))
        with aim(p, p + d):
            lathe([(.1, -.04), (.09, .05), (.06, .08), (0, .3)], 'blade', 7)
    with aim(P(0, 5.0, -.04), e):
        lathe([(.1, -.02), (.24, .02), (.24, .12), (.1, .16)], 'ochre', 14, bevel=.01)
    for i in range(3):
        drip(e + V((.2 * (i - 1), -.1 * i, -.42)), .16 + .07 * (i % 2), .045, 'butter')


def spiral(f0, f1, r0, r1, turns, mat, w=.05, start=0.):
    """A raised thread along a cone."""
    n = int(turns * 14)
    tube([P((r0 + (r1 - r0) * i / n) * math.cos(TAU * turns * i / n + start), f0 + (f1 - f0) * i / n, (r0 + (r1 - r0) * i / n) * math.sin(TAU * turns * i / n + start)) for i in range(n + 1)], w, mat, 6)


def halberd():
    """Baguette halberd: a loaf for a shaft, an axe honed on the master's stone, and a drill for a point."""
    lathe([(.12, -1.7), (.15, -1.6), (.15, 1.2)], 'gun', 14, 'y')
    for i in range(9):
        cyl(0, .5 - i * .125, 0, .19, .09, 'rubber', 'y', .016, 12)
    pommel(1.6, .26, 'ochre')
    ring(-1.05, .22, 'dark', .18)
    lathe([(.2, .72), (.42, .84), (.48, 1.05), (.44, 1.2), (.3, 1.22)], 'dark', 12, 'y', .02)
    loaf(2.9, .44, -.95, 5, .042, .42, 4)
    for f in (1.75, 2.7, 3.55):
        hoop([(.38, f - .1), (.48, f - .08), (.48, f + .08), (.38, f + .1)], 'dark', 18, .012)
        for i in range(6):
            with at(ry=60 * i), at(0, -f, .47):
                lathe([(.05, 0), (.045, .04), (0, .1)], 'steel', 7)
    # socket and axe
    f = 4.15
    loft([O(.3, .3, .1, f - .5), O(.4, .42, .13, f - .3), O(.4, .42, .13, f + .32), O(.26, .28, .09, f + .5)], 'dark', .025, 1, trim='gun')
    cheek([(f - .34, -.3), (f + .34, -.3), (f + .34, .3), (f - .34, .3)], .39, .06, 'red', .04, bolts=((f - .24, .2), (f + .24, .2), (f - .24, -.2), (f + .24, -.2)))
    for fr, _ in both(.46, f, 0):  # the grindstone, set in the socket
        with fr:
            lathe([(0, .05), (.2, .05), (.2, -.01), (.0, -.01)], 'steel', 18, 'y', .01)
            lathe([(.07, .07), (.1, .07), (.1, -.02), (.07, -.02)], 'butter', 14, 'y')
    blade(spline([(0, -.98), (.22, -.36), (.78, -.36), (1, -.98)]), spline([(0, -1.18), (.25, -1.42), (.75, -1.42), (1, -1.18)]), f - .95, 1.9, .1, thin=0)
    with at(ry=180):  # a hook on the back
        blade(spline([(0, -.3), (.5, -.34), (1, -1.0)]), spline([(0, -.52), (.5, -.86), (1, -1.16)]), f - .3, .75, .08, thin=.3)
    # the drill
    lathe([(.3, f + .46), (.36, f + .54), (.36, f + .72), (.28, f + .78)], 'ochre', 16, 'y', .015)
    lathe([(.3, f + .74), (.27, f + 1.1), (.17, f + 1.75), (0, f + 2.4)], 'steel', 18, 'y')
    for k in range(2):
        spiral(f + .8, f + 2.3, .3, .03, 2.2, 'chrome', .05, k * math.pi)


def splitter():
    """Loaf splitter: a two-handed axe with a burning loaf at its heart."""
    grip(.6, .7, 'cable', .2)
    lathe([(.13, -1.6), (.16, -1.5), (.16, 3.0)], 'gun', 14, 'y')
    pommel(1.5, .3, 'red', 'butter')
    for f in (.95, 1.75, 2.45):
        ring(f, .26, 'ochre' if f == 1.75 else 'dark', .2)
    cheek([(1.1, -.12), (2.35, -.12), (2.35, .12), (1.1, .12)], .15, .06, 'red', .03, bolts=((1.22, 0), (2.22, 0)))
    f0, L = 2.55, 3.0
    loaf(L, .62, -f0, 7, .046, .42, 3)
    for f, r in ((f0 + .5, .66), (f0 + 1.5, .7), (f0 + 2.5, .64)):  # iron ribs, hot between them
        hoop([(r - .1, f - .12), (r + .04, f - .1), (r + .04, f + .1), (r - .1, f + .12)], 'dark', 20, .015)
        for s in (-1, 1):
            hull([(x, -f + y, z * s) for x in (-.2, .2) for y, z in ((-.16, .5), (.16, .5), (.13, 1.0), (-.13, 1.0))], 'dark', .02, 1, trim='gun')
    for f in (f0 + 1.0, f0 + 2.0):
        for a in range(0, 360, 60):
            with at(ry=a + 30), at(0, -f, .6):
                box(0, 0, 0, .1, .44, .1, 'butter', .02)
    lathe([(.5, f0 + L - .12), (.46, f0 + L + .06), (.3, f0 + L + .3), (0, f0 + L + .7)], 'steel', 12, 'y', .02)
    lathe([(.54, f0 + L - .22), (.56, f0 + L - .16), (.54, f0 + L - .06)], 'ochre', 14, 'y')
    # one bit down, one up: crescents with swept horns
    for a in (0, 180):
        with at(ry=a):
            blade(spline([(0, -1.62), (.2, -.82), (.5, -.62), (.8, -.82), (1, -1.62)]), spline([(0, -1.84), (.25, -2.12), (.5, -2.2), (.75, -2.12), (1, -1.84)]), f0 - .42, L + .74, .13, bev=.34, n=22, thin=0)
            for fr, s in both(.13, f0 + 1.5, 0):
                with fr:
                    o = [(-.95, -1.12), (-.5, -.86), (.5, -.86), (.95, -1.12), (.6, -1.4), (-.6, -1.4)]
                    slab(o, .05, 'red', .05, .012, 1)
                    for x in (-.55, 0, .55):
                        bolt(x, -.05, -1.0, .05)
                    for g, k in ((-1.0, .3), (-.42, .42), (.42, .42), (1.0, .3)):  # heat shows through slots in the cheek
                        hull([(g + a, .02 - d, -1.68 + b * k) for a in (-.05, .05) for b in (-.5, .5) for d in (0, .075)], 'butter', .012)
                        slab([(g - .1, -1.68 - k * .62), (g + .1, -1.68 - k * .62), (g + .1, -1.68 + k * .62), (g - .1, -1.68 + k * .62)], .035, 'dark', .03, .008)


def studs(R, c, spots, mat, L, r):
    """Spikes on the outside of a ladle's bowl: (turn, down) in degrees."""
    for a, b in spots:
        t, q = math.radians(a), math.radians(b)
        d = V((math.cos(t) * math.cos(q), math.sin(t) * math.cos(q), -math.sin(q)))
        p = V((0, -c[0], c[1])) + d * R * .98
        with aim(p, p + d):
            lathe([(r * 1.3, -.05), (r * 1.2, .06), (r * .8, .1), (0, L)], mat, 8)


def spikedladle():
    """Spiked ladle: chilli broth, croutons as hard as bolts, and steel all round the bowl."""
    R, c = scoop('roe', 'red', 'ochre')
    f, z = c
    studs(R, c, [(a, b) for b, n, o in ((8, 10, 0), (38, 8, 20), (68, 4, 0)) for a in range(o, 360 + o, 360 // n)], 'blade', .42, .1)
    rnd = random.Random(3)
    for i, (x, y) in enumerate(((.25, .3), (-.4, .1), (.05, -.42), (-.12, .5), (.5, -.12), (-.35, -.4))):  # croutons
        with at(x, -f - y, z + .12, rx=rnd.uniform(-24, 24), ry=rnd.uniform(-24, 24), rz=rnd.uniform(0, 90)):
            box(0, 0, 0, .3, .3, .28, 'nut', .05), box(0, 0, .03, .31, .2, .2, 'bone', .03)
    for i in range(3):
        drip(P(1.0 * math.cos(i * 2.2 + .5), f + 1.0 * math.sin(i * 2.2 + .5), z + .12), .3 + .12 * i, .07, 'roe')
    for g in (2.5, 2.9):  # more on the neck
        for a in range(0, 360, 90):
            with at(ry=a + 45), at(0, -g, .22):
                lathe([(.07, 0), (.06, .05), (0, .28)], 'blade', 7)


def brambleladle():
    """Bramble ladle: berry punch, a vine up the pole, and a hunter's lens to aim the pour."""
    R, c = scoop('juice', 'plum', 'gun')
    f, z = c
    n = 40
    bramble([P((.24 - .05 * i / n) * math.cos(i * .62), -1.3 + 4.4 * i / n, .04 + (.26 - .05 * i / n) * math.sin(i * .62)) for i in range(n)], .06, .035, 34, 4, .2)
    for i, (x, y, r) in enumerate(((.3, .15, .19), (-.32, -.2, .2), (.0, .46, .17), (.05, -.42, .16), (-.45, .3, .14), (.5, -.3, .13))):
        blueberry(P(x, f + y, z + .1), r, (x, -.3, 1), i)
    leaf(P(.1, f + .1, z + .22), P(.5, f + .3, z + .5), (0, 0, 1), .5, 3, mat='pod'), leaf(P(-.1, f, z + .22), P(-.5, f + .2, z + .46), (0, 0, 1), .46, 5, mat='pod')
    for g, s, k in ((-.9, 1, .5), (1.6, -1, .55), (2.4, 1, .5)):
        leaf(P(s * .2, g, .2), P(s * .6, g + .3, .5), (s, 0, .7), k, int(g * 10), mat='pod')
    for a in range(0, 360, 40):  # thorns hold the rim
        t = math.radians(a + 10)
        p = P(R * 1.06 * math.cos(t), f + R * 1.06 * math.sin(t), z + .1)
        d = V((math.cos(t), -math.sin(t), 0))
        taper([p, p + d * .16 + V((0, 0, .1)), p + d * .2 + V((0, 0, .34))], .07, .006, 'thorn', 7, .08)
    # the sight, on a bracket over the neck
    box(0, -2.72, .42, .12, .3, .3, 'gun', .015)
    with at(0, -2.72, .74):
        lathe([(.2, -.34), (.26, -.3), (.22, .0), (.22, .22), (.28, .32), (.28, .4), (.2, .4)], 'dark', 18, 'y', .012)
        cyl(0, -.36, 0, .19, .04, 'spore', 'y', 0, 18), cyl(0, .4, 0, .18, .04, 'spore', 'y', 0, 18)
        for g in (-.12, .12):
            hoop([(.21, g - .04), (.27, g - .03), (.27, g + .03), (.21, g + .04)], 'ochre', 18, .008)
    for i in range(3):
        drip(P(1.0 * math.cos(i * 2.2 + .5), f + 1.0 * math.sin(i * 2.2 + .5), z + .12), .28 + .12 * i, .065, 'juice')


def mochiladle():
    """Mochi ladle: cold broth, soft dumplings, shaved truffle and a little gold."""
    R, c = scoop('coolant', 'tide', 'copper')
    f, z = c
    for i, (x, y, r, m) in enumerate(((.22, .3, .27, 'pink'), (-.36, .12, .26, 'rice'), (.12, -.3, .26, 'pea'), (-.3, -.42, .2, 'pink'), (-.05, .64, .18, 'rice'))):
        blob(P(x, f + y, z + .12), r, m if m != 'rice' else 'bone', (1, 1, .78), .06, i)
        if i < 3:
            for k in range(3):  # truffle, shaved over them
                a = i + k * 2.1
                with at(x + .1 * math.cos(a), -f - y + .1 * math.sin(a), z + .12 + r * .8, rx=14 * math.sin(a), ry=14 * math.cos(a)):
                    lathe([(0, .012), (.085, .012), (.09, 0), (.085, -.012), (0, -.012)], 'cap', 10)
    blob(P(-.62, f + .1, z + .1), .13, 'gap', (1, 1, .8), .3, 4)
    for a in (30, 100, 170, 240, 310):  # a rope of straw round the rim
        t = math.radians(a)
        with at(R * 1.08 * math.cos(t), -f + R * 1.08 * math.sin(t), z + .1, rz=a + 90):
            blob((0, 0, 0), .12, 'bone', (1.5, .8, .9), .1, a)
            for s in (-1, 1):
                strap([V((s * .03, -.04, -.05)), V((s * .1, -.1, -.26)), V((s * .06, -.09, -.46))], .09, .015, 'bone', (0, -1, 0))
    tube([P(R * 1.08 * math.cos(TAU * i / 26), f + R * 1.08 * math.sin(TAU * i / 26), z + .1) for i in range(27)], .055, 'bone', 7)
    for i in range(3):
        drip(P(1.0 * math.cos(i * 2.2 + .5), f + 1.0 * math.sin(i * 2.2 + .5), z + .12), .3 + .12 * i, .07, 'coolant')
    for g in (-1.0, 1.65):  # mother of pearl on the pole
        hoop([(.13, g - .2), (.17, g - .18), (.17, g + .18), (.13, g + .2)], 'shell', 14, .01)


def nullknife():
    """Null sashimi knife: a long single bevel, black from the garlic it was cured in, with a hole that lets nothing back out."""
    grip(.9, .6, 'rubber', .16)
    pommel(.9, .24, 'plum', 'coolant')
    loft([O(.15, .24, .05, .5), O(.21, .38, .08, .6), O(.21, .4, .08, 1.0), O(.13, .32, .05, 1.14)], 'dark', .02, 1, trim='gun')
    for s in (-1, 1):  # cloves for a guard
        for i, (g, z, r) in enumerate(((.72, .3, .15), (.9, .36, .17), (.8, -.32, .16), (1.0, -.34, .14))):
            blob(P(s * .13, g, z), r, 'plum' if i % 2 else 'bone', (.7, 1.25, .9), .08, i)
    top = spline([(0, .26), (.5, .28), (.85, .2), (1, -.04)])
    low = spline([(0, -.3), (.4, -.38), (.8, -.3), (1, -.12)])
    blade(top, low, 1.1, 4.4, .1, 'dark', bev=.5)
    blade(lambda u: low(u) + .12, lambda u: low(u) - .05, 1.16, 4.3, .06, 'chrome', bev=.7)  # only the edge is bright
    for fr, _ in both(.1, 3.0, .02):  # the hole
        with fr:
            lathe([(0, .02), (.15, .02), (.15, -.01), (0, -.01)], 'gap', 20, 'y')
            lathe([(.15, .0), (.15, -.05), (.19, -.05), (.21, .0), (.15, .0)], 'coolant', 20, 'y')
    for i, (g, h, a) in enumerate(((1.6, .0, 0), (2.1, .06, 0), (3.7, .02, 0), (4.2, .04, 0), (4.6, .03, 0))):  # and what it has cut out of things
        for x in (-.1, .1):
            box(x, -g, h, .03, .2 - .02 * i, .035, 'coolant', .005)
    tube([P(.05, -.95, .2), P(.12, -1.35, .02), P(.02, -1.6, -.3)], .03, 'bone', 6), tube([P(.05, -.95, .2), P(-.1, -1.3, -.06), P(-.04, -1.45, -.42)], .03, 'bone', 6)


# ------------------------------------------------------------------ longbows
LIMB = [(.16, .72), (.3, 1.3), (.16, 1.95), (-.36, 2.44), (-1.0, 2.6), (-1.55, 2.44)]  # forwards, up


def longbow(wood, main, second, glow, growth, tip='gun'):
    """A war bow as tall as its mech: living wood between armour plates, wheels at the tips."""
    # riser
    hull([(x, y, z) for x in (-.09, .09) for y, z in ((-.1, .4), (.13, .4), (.16, -.4), (-.06, -.4))], 'rubber', .025)
    for i in range(5):
        box(0, -.02, -.3 + i * .14, .21, .3, .05, 'cable', .015)
    for s in (-1, 1):
        loft([[(x * k, -f, s * z) for x, f in ((-.17, -.12), (.17, -.12), (.17, .3), (.09, .44), (-.09, .44), (-.17, .3))] for z, k in ((.42, .8), (.5, 1), (.95, 1), (1.12, .7))], 'dark', .02, 1, trim='gun')
        for fr, q in both(.17, .1, s * .74):
            with fr:
                slab([(-.24, -.2), (.2, -.2), (.26, .06), (.12, .26), (-.18, .24)], .06, main if s > 0 else second, .035, .012, 1)
                bolt(-.12, -.06, -.1, .045), bolt(.1, -.06, .12, .045)
        # the limb: two strands of wood round a steel leaf
        L = [P(0, f, s * z) for f, z in LIMB]
        strap(L, .15, .09, 'steel', lambda p: V((0, -p[1] - .1, p[2] * .16)), .5, .9)
        for x in (-.12, .12):
            taper([p + V((x * (1 - .5 * i / 5), .02 * i, 0)) for i, p in enumerate(L)], .13, .05, wood, 9, .12, .14, 3 + x * 9 + s)
        # plates down its back
        for (a, b, w, m) in ((0, 2, .23, main), (1, 3, .2, second), (2, 4, .165, main)):
            p, q_ = L[a], L[b]
            o = V((0, -1, s * (.1 + .62 * a)))
            shard(p + o * .1, q_ + o.normalized() * .16, o, w, .1, m, .02, .4, .7, bolts=2 if a == 0 else 0)
        for x in (-1, 1):  # and along its sides, where the camera looks
            for a, b, w, m in ((.03, .3, .34, main if s > 0 else second), (.36, .6, .27, second if s > 0 else main), (.66, .88, .2, 'dark')):
                strap([limb_at(a + (b - a) * i / 5, s)[0] + V((x * (.15 - .05 * a), 0, 0)) for i in range(6)], w, .06, m, (x, 0, 0), .75, .85)
                for t in (a + .04, b - .05):
                    p = limb_at(t, s)[0]
                    with at(x * (.21 - .05 * a), p.y, p.z, rz=90 * x):
                        bolt(0, 0, 0, .045)
        # wheel and cable at the tip
        e = L[-1]
        for x in (-.07, .07):
            with at(x, e.y, e.z, ry=90):
                lathe([(.09, -.03), (.24, -.03), (.24, -.01), (.19, 0), (.24, .01), (.24, .03), (.09, .03)], tip, 18, bevel=.006)
        with at(0, e.y, e.z, ry=90):
            lathe([(0, -.14), (.07, -.13), (.07, .13), (0, .14)], glow, 12)
        hull([(x, e.y + y, e.z + z * s) for x in (-.04, .04) for y, z in ((-.3, .06), (-.3, .2), (.05, .1), (.05, -.06))], 'gun', .01)
        pipe([P(0, .1, s * 1.0), P(0, -.2, s * 1.5), P(0, -.62, s * 2.06), P(0, -1.38, s * 2.32)], .035, 'blood')
        lit(.26, s * .5, .175, .2, .05, glow)
    # shelf, sight and stabiliser
    box(.14, -.2, .1, .2, .5, .06, 'gun', .012)
    tube([P(.2, .3, .3), P(.26, .62, .34), P(.26, .74, .34)], .03, 'gun', 6)
    with at(.26, -.76, .34):
        lathe([(.12, -.03), (.16, -.03), (.16, .03), (.12, .03)], tip, 16, 'y'), cyl(0, 0, 0, .035, .05, glow, 'y', 0, 8)
    lathe([(.05, .3), (.05, .98), (.1, 1.0), (.12, 1.1), (.1, 1.22), (0, 1.24)], 'gun', 10, 'y')
    growth(lambda t, s, off=0.: limb_at(t, s, off))


def limb_at(t, s, off=0.):
    """A place on a limb: t from 0 at the riser to 1 at the wheel, off metres away from the string."""
    from hs import curve
    q = curve([P(0, f, s * z) for f, z in LIMB], .05)
    i = min(len(q) - 2, int(t * (len(q) - 1)))
    d = (q[i + 1] - q[i]).normalized()
    out = V((0, d.z, -d.y)) * (-s)
    return q[i] + out * off, out


def string(shaft, head, fletch, glow='lamp', cord='gun'):
    """What a shot moves: the string, and the arrow on it."""
    f, z = LIMB[-1]
    n = P(.02, f - .22, 0)
    for s in (-1, 1):
        tube([P(0, f - .2, s * (z - .02)), P(0, f - .24, s * z * .5), n], .022, cord, 6)
    cyl(n.x, n.y, 0, .045, .16, glow, 'z', .01, 8)
    taper([n, P(.1, .2, .13), P(.12, 1.6, .14)], .045, .04, shaft, 8, .2, .1, 2)
    for a in (90, 210, 330):
        with aim(n + V((.01, -.12, .01)), P(.05, .2, .1), (0, 0, 1)), at(rz=a):
            hull([(x, y, h) for x in (-.012, .012) for y, h in ((.03, .02), (.2, -.06), (.2, .26), (.03, .44))], fletch, .004)
    head(P(.12, 1.6, .14))


def point(p, mat='blade', L=.5, r=.11):
    with aim(p, p + V((0, -1, 0))):
        lathe([(r * .6, -.08), (r, .0), (r * .5, L * .5), (0, L)], mat, 6)


def thornwood():
    """Thornwood longbow: bramble that was trained into a bow and never forgave it."""
    def growth(on):
        for s in (-1, 1):
            n = 34
            pts = []
            for i in range(n):
                p, o = on(.04 + .86 * i / n, s)
                a = i * .7 + s
                pts.append(p + (o * math.cos(a) + V((1, 0, 0)) * math.sin(a)) * (.24 - .1 * i / n))
            bramble(pts, .06, .025, 20, 3 + s, .24)
            for i, t in enumerate((.12, .34, .55, .74)):
                p, o = on(t, s, .16)
                taper([p, p + o * .22, p + o * .5 + V((0, .14, s * .06))], .085, .008, 'thorn', 8, .08)
                leaf(p, p + o * .4 + V(((-1) ** i * .4, .1, 0)), ((-1) ** i, 0, .3), .46, i + 9 * s, mat='pod')
    longbow('vine', 'plate', 'plum', 'juice', growth)


def urchinbow():
    """Urchin longbow: an urchin at every joint, ready to be shot off one spine at a time."""
    def growth(on):
        for s in (-1, 1):
            for t, r, L in ((.13, .2, .34), (.47, .22, .36), (.78, .16, .28)):
                p, o = on(t, s, .16)
                urchin(p, r, 34, L, int(t * 50) + s, o, -.25, 'wine')
        urchin(P(0, .52, 0), .15, 24, .26, 9, (0, -1, 0), -.2, 'wine')
    longbow('thorn', 'plum', 'plate', 'juice', growth, 'steel')


def fourleafbow():
    """Fourleaf longbow: two wishbones for limbs' horns, clover in every joint."""
    def growth(on):
        for s in (-1, 1):
            for x in (-1, 1):  # wishbone astride the riser end
                taper([P(0, .62, s * 1.36), P(x * .16, .5, s * 1.2), P(x * .34, .24, s * .92), P(x * .3, .0, s * .52)], .075, .045, 'bone', 9, .08, .1, 2)
                blob(P(x * .3, -.01, s * .5), .075, 'bone')
            blob(P(0, .66, s * 1.42), .12, 'bone', (.7, 1.2, 1), .1, 4)
            for i, (t, r) in enumerate(((.26, .34), (.44, .4), (.63, .34), (.8, .28))):
                p, o = on(t, s, .16)
                clover(p + V(((-1) ** i * .12, 0, 0)), o * .8 + V(((-1) ** i * .9, 0, .0)), r, i * .8)
            n = 26
            taper([on(.06 + .84 * i / n, s)[0] + (on(.06 + .84 * i / n, s)[1] * math.cos(i * .66) + V((1, 0, 0)) * math.sin(i * .66)) * .2 for i in range(n)], .035, .018, 'vine', 8, .1, .2, 5)
    longbow('nut', 'cream', 'teal', 'lamp', growth, 'copper')


def nightshadebow():
    """Nightshade longbow: berries nobody should eat, and a sap line to the arrow."""
    def growth(on):
        rnd = random.Random(5)
        for s in (-1, 1):
            for i, t in enumerate((.1, .17, .4, .47, .54, .72, .78)):
                p, o = on(t, s, .2)
                blueberry(p + V((rnd.uniform(-.14, .14), 0, 0)), rnd.uniform(.11, .17), tuple(o), i)
            for i, t in enumerate((.26, .62, .86)):
                p, o = on(t, s, .1)
                toadstool(p, o + V(((-1) ** i * .5, 0, 0)), .22 - .03 * i, .24, i + 3)
                leaf(p, p + o * .3 + V(((-1) ** i * .5, .1, 0)), ((-1) ** i, 0, .3), .5, i + 7 * s, mat='pod')
            with at(0, -.36, s * .3):  # sap in a vial on each side of the hand
                lathe([(0, -.2), (.1, -.19), (.12, -.1), (.12, .12), (.07, .2), (.05, .26)], 'spore', 12)
            for i in range(3):
                p, o = on(.34 + .2 * i, s, .0)
                drip(p + V((0, 0, -.1)), .2 + .06 * i, .05, 'spore')
    longbow('vine', 'dark', 'plum', 'spore', growth)


STRINGS = {
    'longbow': lambda: string('thorn', lambda p: point(p, 'thorn', .6, .1), 'plum', 'juice'),
    'urchinbow': lambda: string('thorn', lambda p: urchin(p + V((0, -.1, 0)), .17, 40, .34, 2, (0, -1, 0), -.6, 'wine'), 'plate', 'juice'),
    'fourleafbow': lambda: string('nut', lambda p: (point(p, 'chrome', .55, .12), clover(p + V((0, .1, .06)), (0, -.2, 1), .24)), 'pod', 'lamp'),
    'nightshadebow': lambda: string('vine', lambda p: (point(p, 'spore', .6, .13), blueberry(p + V((0, .06, 0)), .12, (0, 0, 1), 3)), 'plum', 'spore'),
}
HELD = {'breadhammer': breadhammer, 'sausagechain': sausagechain, 'halberd': halberd, 'spikedladle': spikedladle, 'splitter': splitter, 'brambleladle': brambleladle, 'mochiladle': mochiladle,
        'nullknife': nullknife, 'longbow': thornwood, 'urchinbow': urchinbow, 'fourleafbow': fourleafbow, 'nightshadebow': nightshadebow}
