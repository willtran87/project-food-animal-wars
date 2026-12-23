"""Citrus Eel frame: a slim floater that rides on a turning ring of citrus cells, with a long tail hanging through it. Lemon flesh is its battery: copper pins draw the current. World space, facing -Y, about 9.5 m tall.

+X is the mech's left. There are no legs: the ring (node ring) turns under the hub, and the tail trails behind.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, curve, cyl, greeble, hull, joint, lathe, loft, loom, node, nozzle, part, piston, rect, slab, strap, stripes, text, tube
from berry import both
from chassis import coil, facet, handle, octa, pipe, socket
from curved import limb, on, plate
from functools import partial
from sushi import sym
import chassis
from tissue import fist, padding, segment, wedge
import math
import random

VIEWS = {'hero': ((-9, -16, 2.2), (.0, .5, 5.2), 36), 'side': ((-24, -2, 5), (0, 1.4, 5.2), 45), 'front': ((0, -23, 4.4), (0, 0, 5.3), 50), 'rear': ((10, 15, 8.5), (0, 1.2, 5.4), 40), 'chest': ((-2.8, -10, 7.4), (.1, -.5, 7.2), 42),
         'pad': ((8, -7.5, 8.8), (2.7, -.3, 7.5), 42), 'ring': ((-6, -9, 2.2), (0, 0, 4.1), 42), 'tail': ((10, 8, 4), (0, 2.6, 2.6), 42), 'guard': ((7.5, -13, 5.4), (4.1, -2.4, 5.2), 42)}
STANCE = {'shield': None, 'hips': (6, 0, -6), 'torso': (2, 0, 12), 'armR': (24, 16, 0), 'foreR': (-14, 0, -8), 'armL': (10, -24, 0), 'foreL': (-32, -6, 0), 'head': (-4, 0, 6), 'tailB': (0, 0, 10), 'tailC': (0, 0, 12), 'tailD': (4, 0, 10)}

HUB, WAIST, LEAN = V((0, .1, 4.05)), V((0, .1, 4.9)), 9
SHOULDER, ELBOW, WRIST = V((2.28, -.25, 7.95)), V((3.2, -.1, 6.15)), V((3.75, -1.25, 4.8))
FRONT = V((.3, -1, .4))
ARM = (WRIST - ELBOW).normalized()
GRIP = WRIST + ARM * .62
CELLS, RIM = 10, 2.55
TAIL = [V(p) for p in ((0, .1, 3.75), (0, .2, 2.95), (.1, .75, 2.1), (.3, 1.75, 1.5), (.32, 3.0, 1.4), (0, 4.2, 1.85), (-.32, 5.05, 2.75), (-.38, 5.45, 3.8))]
SEATS = (0, 2, 4, 6)  # points of the tail that carry nodes A to D
slot, louvre = partial(chassis.slot, mat='volt'), partial(chassis.louvre, mat='volt')


def rig():
    node('root', (0, 0, 0))
    node('hips', HUB, 'root')
    node('ring', HUB, 'hips')
    node('torso', WAIST, 'hips')
    node('head', (0, -.85, 8.25), 'torso')
    node('spark', (0, -.6, 7), 'torso')
    for name, p, up in (('pad', (2.15, -.25, 8.35), 'torso'), ('arm', SHOULDER, 'torso'), ('fore', ELBOW, 'arm'), ('zap', ELBOW.lerp(WRIST, .5), 'fore')):
        side = up != 'torso'
        node(name + 'L', p, up + 'L' if side else up)
        node(name + 'R', (-p[0], p[1], p[2]), up + 'R' if side else up, name + 'L')
    for i, k in enumerate(SEATS):
        node('tail' + 'ABCD'[i], TAIL[k], 'hips' if i == 0 else 'tail' + 'ABCD'[i - 1])
    node('shield', GRIP, 'foreL')
    S.apart = {**dict.fromkeys(('armL', 'foreL', 'zapL'), (9, 0, 0)), 'shield': (18, 0, 0), 'ring': (0, 0, -12)}


# ------------------------------------------------------------------ battery parts
def slice_(r, a0, a1, n, h=.12, hub=.07, y=0, rind=True):
    """A slice of lemon in the XZ plane, facing -Y, from a0 to a1 degrees: rind, pith and n lit wedges."""
    full = a1 - a0 >= 360
    m = 10 if S.lite else 28

    def arc(k):
        p = [(k * math.cos(math.radians(a0 + (a1 - a0) * i / m)), k * math.sin(math.radians(a0 + (a1 - a0) * i / m))) for i in range(m + (not full))]
        return p
    if rind:
        slab(arc(r), .08, 'zest', .025, .008, 0, y=y)
    slab(arc(r * .95), .1, 'pith', .02, .006, 0, y=y)
    for i in range(n):
        wedge(hub, r * .87, a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n, h, .022 * max(.6, r), y - .09)


def pin(p, d, L=.4, r=.07):
    """Copper electrode in a ceramic seat."""
    with aim(p, V(p) + V(d)):
        lathe([(r * 1.9, -.06), (r * 2.1, 0), (r * 2.1, .06), (r * 1.5, .1), (r * 1.7, .13), (r * 1.7, .17), (r * 1.3, .2)], 'enamel', 18, bevel=.008)
        lathe([(r, .1), (r, L - .1), (r * 1.35, L - .08), (r * 1.35, L), (r * .8, L + .05), (0, L + .05)], 'copper', 16, bevel=.006)


def arc(a, b, seed=0, r=.018, fork=1):
    """A spark frozen between two points."""
    rnd, a, b = random.Random(seed), V(a), V(b)
    n, L = max(4, round((b - a).length / .13)), (b - a).length
    pts = [a.lerp(b, i / n) + V([rnd.uniform(-1, 1) for _ in range(3)]) * L * .09 * math.sin(math.pi * i / n) ** .5 for i in range(n + 1)]
    tube(pts, r, 'volt', 5, straight=True)
    for _ in range(fork):
        i = rnd.randrange(1, n)
        q = [pts[i]]
        for _ in range(3):
            q.append(q[-1] + (b - a) / n * .8 + V([rnd.uniform(-1, 1) for _ in range(3)]) * L * .09)
        tube(q, r * .6, 'volt', 4, straight=True)


# ------------------------------------------------------------------ ring and hub
def ring():
    c = HUB
    with at(*c):
        # race and body
        lathe([(1.72, -.34), (1.84, -.42), (2.3, -.42), (2.46, -.3), (2.46, .36), (2.3, .46), (1.84, .46), (1.72, .36), (1.72, -.34)], 'navy', 80, bevel=.02)
        lathe([(1.7, -.16), (1.64, -.12), (1.64, .12), (1.7, .16)], 'steel', 80)
        lathe([(1.9, -.44), (1.94, -.5), (2.0, -.5), (2.04, -.44)], 'gun', 80)
        lathe([(2.36, -.42), (2.4, -.52), (2.5, -.5), (2.52, -.38)], 'gun', 80)
        for i in range(CELLS):
            with at(rz=360 * i / CELLS):
                # the cell: half a slice in a lit frame, standing upright
                hull([(x, y, z) for x, z in ((-.72, -.4), (.72, -.4), (.72, .3), (.5, .46), (-.5, .46), (-.72, .3)) for y in (-RIM + .22, -RIM + .02)], 'dark', .02)
                with at(0, -RIM + .02, -.37):
                    slice_(.74, 4, 176, 5, .15, .1)
                # frame between this cell and the next
                with at(rz=180 / CELLS):
                    hull([(x, y, z) for x, y, z in ((-.17, -2.5, .56), (.17, -2.5, .56), (-.13, -2.92, .3), (.13, -2.92, .3), (-.13, -2.92, -.26), (.13, -2.92, -.26), (-.17, -2.5, -.52), (.17, -2.5, -.52), (-.2, -2.1, .6), (.2, -2.1, .6), (-.2, -2.2, -.56), (.2, -2.2, -.56))], 'navy', .03, 2, trim='gun')
                    with at(0, -2.93, .02):
                        facet([(-.07, -.2), (.07, -.2), (.09, .16), (-.09, .16)], 'enamel' if i % 2 else 'lemon', .05, .02, 0, ((0, .08), (0, -.12)))
                    hull([(x, y, z) for x in (-.12, .12) for y, z in ((-2.15, .6), (-2.5, .56), (-2.2, .68), (-2.42, .65))], 'steel' if i % 2 else 'lemon', .015)
                # top deck: alternating plates and vents
                if i % 2 == 0:
                    hull([(x, y, z) for x, y, z in ((-.5, -1.9, .46), (.5, -1.9, .46), (-.62, -2.52, .44), (.62, -2.52, .44), (-.44, -1.94, .56), (.44, -1.94, .56), (-.52, -2.42, .56), (.52, -2.42, .56))], 'enamel', .02, 1, trim='gun')
                    with at(0, -2.18, .565, rx=-90):
                        stripes([(-.2, -.07), (.12, -.07), (.2, .07), (-.12, .07)], .015)
                else:
                    with at(0, -2.16, .47, rx=-90):
                        louvre(.7, .32, 4)
                # below: coil and emitter that hold it in the air
                with at(0, -2.18, -.44, rx=90):
                    box(0, .02, 0, .86, .08, .34, 'gun', .02)
                    rect(0, -.03, 0, .72, .22, .05, 'volt', .01)
                    for k in range(5):
                        box(-.3 + k * .15, -.07, 0, .04, .05, .3, 'navy', .008)
                with at(rz=180 / CELLS):
                    pin((0, -2.22, -.54), (0, 0, -1), .3, .06)


def hub():
    with at(*HUB):
        lathe([(.0, -.5), (.7, -.5), (.95, -.36), (1.0, -.2), (1.0, .24), (1.2, .34), (1.2, .5), (.9, .66), (.62, .72)], 'navy', 44, bevel=.02)
        lathe([(.72, -.52), (.74, -.6), (.6, -.64), (.5, -.62)], 'gun', 40)
        for i in range(6):  # spokes with rollers that carry the ring
            with at(rz=60 * i + 30):
                hull([(x, y, z) for x, y, z in ((-.24, -.9, .2), (.24, -.9, .2), (-.24, -.9, -.2), (.24, -.9, -.2), (-.15, -1.5, .12), (.15, -1.5, .12), (-.15, -1.5, -.12), (.15, -1.5, -.12))], 'dark', .025, 1, trim='gun')
                cyl(0, -1.55, 0, .12, .34, 'steel', 'z', .012, 18)
                piston((.3, -.95, -.1), (.2, -1.48, -.1), .045)
        # apron of plates round the waist, above the ring
        for i, (a, m) in enumerate(((0, 'enamel'), (52, 'lemon'), (-52, 'enamel'), (104, 'enamel'), (-104, 'lemon'), (180, 'enamel'))):
            with at(rz=a):
                w = .5 if i else .44
                hull([(x, y, z) for x, y, z in ((-w * .7, -.72, .8), (w * .7, -.72, .8), (-w, -1.5, .66), (w, -1.5, .66), (-w * .9, -1.74, .58), (w * .9, -1.74, .58), (-w * .7, -.72, .66), (w * .7, -.72, .66), (-w, -1.5, .54), (w, -1.5, .54))], m, .025, 2, trim='gun')
                hull([(x, y, z) for x, y, z in ((-w * .3, -.9, .88), (w * .3, -.9, .88), (-w * .42, -1.42, .79), (w * .42, -1.42, .79), (0, -1.1, .72))], 'lemon' if m == 'enamel' else 'navy', .012)
                with at(0, -1.745, .62):
                    slot(.3, .05)
        for a in (26, -26, 78, -78, 142, -142):
            with at(rz=a):
                pin((0, -1.05, .56), (0, -.75, .7), .4, .06)
        loom([(.6, -.5, .7), (1.0, -.9, .6), (1.3, -.6, .55), (1.1, 0, .6)], .035, 3)
        loom([(-.6, .5, .7), (-1.0, .9, .6), (-1.3, .5, .55), (-1.1, 0, .6)], .035, 3)


# ------------------------------------------------------------------ body
def torso():
    with at(*WAIST, rx=LEAN):
        # spine: vertebrae with a lit joint between them
        for i in range(6):
            z = -.05 + i * .27
            k = .9 + .07 * i
            hull([(sx * a * k, y * k - .05, z + h) for sx in (-1, 1) for a, y, h in ((.17, -.52, .02), (.2, -.5, .2), (.26, -.2, 0), (.26, -.2, .22), (.22, .34, 0), (.22, .34, .22), (.1, .5, .11))], 'navy', .02, 1, trim='gun')
            with at(0, -.52 * k - .055, z + .115):
                slot(.14, .035)
        # belly: peeled segments between the spine and the flanks, copper pins in them
        for s in (-1, 1):
            segment([(s * .3, -.4, -.1), (s * .36, -.52, .35), (s * .42, -.62, .85)], .2, .2, (s * .35, -1, 0), 3 + s)
            segment([(s * .56, -.22, -.05), (s * .7, -.32, .4), (s * .8, -.4, 1.0)], .22, .2, (s, -.7, 0), 6 + s)
            segment([(s * .56, .16, -.05), (s * .74, .18, .4), (s * .86, .2, 1.0)], .22, .2, (s, .25, 0), 9 + s)
            segment([(s * .3, .42, -.05), (s * .42, .52, .4), (s * .5, .6, 1.0)], .2, .18, (s * .4, 1, 0), 12 + s)
            pin((s * .6, -.46, .3), (s * .7, -1, .2), .3, .05)
            pin((s * .72, -.5, .78), (s * .8, -1, .3), .3, .05)
            piston((s * .5, -.02, -.15), (s * .98, .0, 1.1), .06)
            pipe([(s * .3, .5, -.1), (s * .9, .62, .3), (s * 1.0, .5, .9), (s * .8, .4, 1.4)], .055)
        padding((0, .02, -.2), (0, 0, 1), .74, .2, 2, squash=.82)
        # rib cage
        loft([octa(.62, .5, .95), octa(.98, .72, 1.3), octa(1.3, .86, 2.0), octa(1.26, .82, 2.6), octa(.74, .58, 3.0)], 'navy', .035, 1, trim='gun')
        greeble((-.9, -.95, 1.2), (.9, -.72, 2.3), 40, 8, ('navy', 'dark', 'gun', 'navy'), (.08, .28))
        # breast: segments fan out from under the collar to the shoulders
        for s in (-1, 1):
            segment([(s * .2, -.8, 1.08), (s * .66, -.98, 1.28), (s * 1.16, -.8, 1.66)], .25, .22, (s * .2, -1, -.2), 21 + s)
            segment([(s * .3, -.92, 1.46), (s * .86, -1.0, 1.72), (s * 1.42, -.72, 2.12)], .27, .22, (s * .3, -1, 0), 24 + s)
            segment([(s * 1.02, -.3, 1.3), (s * 1.24, -.32, 1.75), (s * 1.42, -.3, 2.3)], .3, .24, (s, -.4, 0), 30 + s)
            segment([(s * 1.02, .36, 1.3), (s * 1.24, .38, 1.75), (s * 1.42, .3, 2.3)], .3, .24, (s, .5, 0), 33 + s)
            pin((s * 1.18, -.9, 1.56), (s * .9, -1, .1), .42, .06)
            pin((s * 1.52, -.78, 2.2), (s * .9, -1, -.1), .42, .06)
        # collar: a white keel on the breastbone, yellow and white wings over it up to the shoulders
        q = lambda s, p: [(s * a, y, z) for a, y, z in p]
        hull([v for s in (-1, 1) for v in q(s, ((.02, -1.58, 1.02), (.14, -1.56, 1.16), (.36, -1.46, 1.72), (.4, -1.32, 2.2), (.2, -1.14, 2.72), (.3, -1.0, 1.8), (.06, -1.1, 1.1)))], 'enamel', .022, 2, trim='gun')
        hull([v for s in (-1, 1) for v in q(s, ((.02, -1.62, 1.3), (.12, -1.6, 1.5), (.2, -1.52, 1.84), (.12, -1.44, 2.1), (.1, -1.4, 1.5)))], 'navy', .012, 1)
        with at(0, -1.6, 1.7, rx=-8):
            slot(.22, .05)
        with at(0, -1.36, 2.42, rx=-26):
            facet(sym([(0, -.2), (.12, -.14), (.17, .1), (.1, .24), (0, .24)]), 'lemon', .05, .03, 0)
        for s in (-1, 1):
            hull(q(s, ((.4, -1.46, 1.66), (.42, -1.36, 2.1), (1.0, -1.3, 2.34), (1.36, -1.08, 2.36), (1.24, -1.18, 2.04), (.76, -1.36, 1.72), (.8, -.9, 2.0))), 'lemon', .022, 2, trim='gun')
            hull(q(s, ((.36, -1.34, 2.16), (.98, -1.26, 2.42), (1.5, -.98, 2.46), (1.84, -.66, 2.72), (1.74, -.42, 3.0), (1.0, -.74, 3.08), (.3, -1.0, 2.86), (1.0, -.6, 2.5))), 'enamel', .025, 2, trim='gun')
            hull(q(s, ((.47, -1.34, 2.44), (1.0, -1.26, 2.6), (1.46, -1.02, 2.67), (1.32, -.87, 2.93), (.9, -.97, 3.0), (.45, -1.2, 2.74), (.9, -.8, 2.6))), 'lemon', .014, 1)
            hull(q(s, ((.34, -.7, 2.98), (1.0, -.6, 3.05), (1.5, -.36, 2.96), (1.42, .4, 2.86), (.9, .56, 2.94), (.5, .5, 3.0), (.46, -.5, 3.12), (1.0, -.4, 3.14), (.94, .4, 3.08), (.9, 0, 2.7))), 'enamel', .025, 2, trim='gun')
            with at(s * .82, -1.37, 1.98, rz=s * 17, rx=-18):
                stripes([(-.2, -.06), (.1, -.06), (.2, .07), (-.1, .07)], .02)
            with at(s * 1.0, -.05, 3.15, rx=-90):
                louvre(.3, .34, 4)
            for a_, y_, z_ in ((.5, -1.33, 2.22), (1.6, -.86, 2.62), (1.5, -.62, 2.96), (.42, -1.06, 2.84)):
                with at(s * a_, y_, z_, rz=s * 24, rx=-24):
                    bolt(0, 0, 0, .035)
            # yoke
            hull([(s * x, y, z) for x, r in ((1.0, .46), (1.78, .34)) for y in (-r, r) for z in (2.5 - r, 2.5 + r * .8)], 'dark', .035, 2, trim='gun')
            padding((s * 1.62, 0, 2.5), (s, 0, 0), .42, .22, 5 + s)
            # side thruster on a short arm
            joint(s * 1.12, .5, 1.5, .14, .4, 'x', 'gun')
            with at(s * 1.5, .5, 1.42, rx=18, ry=-s * 12):
                hull([(x, y, z) for x in (-.2, .2) for y, z in ((-.24, -.1), (.24, -.1), (.2, .46), (-.16, .56), (-.3, .2))], 'enamel', .025, 1, trim='gun')
                box(s * .21, 0, .2, .04, .3, .3, 'lemon', .01)
                nozzle(.19, .36, glow='volt')
            loom([(s * .3, .75, 2.5), (s * .8, 1.0, 2.1), (s * 1.0, .9, 1.4), (s * .6, .55, .7)], .04, 4)
            pipe([(s * .4, .1, 3.0), (s * .8, .7, 3.12), (s * 1.4, .5, 3.0), (s * 1.8, .2, 2.75)], .05, 'cable')
        # collar round the neck
        lathe([(.46, 2.9), (.54, 2.96), (.54, 3.06), (.42, 3.12)], 'gun', 30, bevel=.012)
        # battery on the back: four whole slices behind bars
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.86, .66, 1.2), (.98, .68, 2.86), (.8, 1.2, 1.34), (.88, 1.24, 2.7), (.6, .8, 3.1))], 'navy', .04, 2, trim='gun')
        for s in (-1, 1):
            for z in (1.7, 2.36):
                with at(s * .42, 1.2, z, rz=180, rx=-3):
                    lathe([(.36, -.1), (.4, -.1), (.4, .1), (.36, .1), (.36, -.1)], 'gun', 34, 'y')
                    slice_(.36, 0, 360, 8, .07, .04, y=-.0)
            with at(s * .42, 1.36, 2.03, rz=180):
                box(0, 0, 0, .07, .07, 1.5, 'enamel', .015)
        for z in (1.36, 2.03, 2.72):
            box(0, 1.33, z, 1.7, .07, .08, 'enamel', .015)
            for x in (-.8, 0, .8):
                with at(x, 1.37, z, rz=180):
                    bolt(0, 0, 0, .04)
        with at(0, 1.0, 3.0, rx=-60):
            louvre(.7, .3, 4)
        for s in (-1, 1):  # pair of long aerials
            pin((s * .55, .95, 3.0), (s * .16, .5, 1), .9, .055)


def spark():
    with at(*WAIST, rx=LEAN):
        for s in (-1, 1):
            arc((s * 1.45, -1.3, 1.6), (s * 1.8, -1.17, 2.17), 3 + s)
            arc((s * .78, -.74, .36), (s * .93, -.77, .87), 7 + s)
        arc((-.67, 1.35, 3.82), (.67, 1.35, 3.82), 11, .022, 3)


def head():
    """Flat and pointed like the head of an eel: a yellow shield on top and one bent line of blue light."""
    with at(0, -.95, 8.32, rx=8, s=1.15):
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.2, -.4, -.2), (.28, .3, -.2), (.28, -.2, .02), (.26, .36, .1))], 'dark', .015)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.0, -.86, .02), (.24, -.52, .06), (.38, -.08, .1), (.34, .4, .14), (.08, -.7, .13), (.24, -.14, .28), (.2, .4, .28), (.0, -.82, -.03))], 'enamel', .014, 1)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.0, -.76, .12), (.13, -.5, .2), (.17, -.08, .32), (.1, .46, .36), (.1, .4, .24), (.05, -.6, .08))], 'lemon', .012)
        for s in (-1, 1):  # the line of light runs back from the snout
            hull([(s * a, y, z) for a, y, z in ((.01, -.82, -.02), (.01, -.8, -.08), (.27, -.42, .05), (.27, -.4, -.01), (.4, -.06, .09), (.39, -.06, .05), (.1, -.4, 0), (.3, -.05, .05))], 'volt', .004)
            hull([(s * a, y, z) for a, y, z in ((.0, -.78, -.1), (.26, -.42, -.03), (.4, -.02, .02), (.0, -.6, -.26), (.2, -.3, -.28), (.3, .08, -.22), (.0, -.3, -.1))], 'enamel', .012)
            hull([(s * a, y, z) for a, y, z in ((.38, -.06, .14), (.46, .06, .14), (.44, .56, .3), (.36, .52, .22), (.42, .1, -.06), (.36, .4, .02))], 'lemon', .012)
            for i in range(3):  # gill slits
                with at(s * .36, .02 + i * .11, -.08, rz=s * 80, ry=12):
                    box(0, 0, 0, .025, .04, .16, 'gap', 0)
        padding((0, .1, -.42), (0, 0, 1), .27, .2, 7)


# ------------------------------------------------------------------ arms
def shoulder():
    joint(1.98, -.25, 7.98, .38, .5, 'x', 'gun')
    with at(2.36, -.25, 8.42, ry=7):
        hull([(x, sy * b, z) for sy in (-1, 1) for x, b, z in ((-.5, .56, -.2), (.6, .6, -.26), (-.56, .74, .08), (.84, .78, -.02), (-.44, .6, .3), (.62, .62, .26))], 'enamel', .03, 2, trim='gun')
        hull([(.04 + .5 * math.cos(math.tau * (k + .5) / 8) * w, .5 * math.sin(math.tau * (k + .5) / 8) * w, z) for k in range(8) for w, z in ((1.16, .2), (1.0, .38))], 'navy', .02, 1, trim='gun')
        for sy in (-1, 1):  # blades that run back past the joint
            hull([(x, sy * y, z) for x, y, z in ((-.5, .62, .24), (.5, .66, .22), (.62, .84, .02), (-.5, .82, .04), (.3, .94, .3), (-.3, .98, .34), (0, .7, .36))], 'enamel', .02, 1)
        with at(.02, .0, .36):
            socket(.4)
        # outer blade of yellow that sweeps down
        with at(.9, 0, -.1, rz=90, rx=16):
            facet([(-.74, -.3), (-.4, -.74), (.44, -.7), (.72, -.24), (.62, .34), (-.6, .36)], 'lemon', .12, .06, 2, ((-.56, -.2), (.54, -.16), (.48, .22), (-.46, .24)))
            facet([(-.3, -.5), (.32, -.48), (.46, -.12), (-.46, -.14)], 'enamel', .06, .03, 0, (), y=-.12)
        for s in (-1, 1):
            with at(.04, s * .72, -.04, rz=0 if s < 0 else 180, rx=-10):
                facet([(-.46, -.26), (.46, -.26), (.54, .14), (-.54, .14)], 'navy', .08, .04, 1)
                stripes([(-.3, -.14), (.18, -.14), (.3, .04), (-.18, .04)], .02, y=-.085)
        for y in (-.3, .3):  # lights that look down
            cyl(.56, y, -.24, .1, .12, 'dark', 'z', .012, 16)
            cyl(.56, y, -.305, .075, .02, 'volt', 'z', 0, 14)
    # neck muscle
    segment([(1.6, -.7, 7.85), (1.98, -.78, 7.85), (2.34, -.62, 7.6)], .2, .18, (.2, -1, .1), 41)
    segment([(1.6, .3, 7.85), (1.98, .36, 7.85), (2.34, .2, 7.6)], .2, .18, (.2, 1, .1), 44)


def upper_arm():
    a, b = SHOULDER, ELBOW
    with aim(a, b, up=(.3, -1, 0)):
        L = (b - a).length
        # rind sleeve with a collar of pith at either end, then a bare hydraulic arm
        n = 30
        loft([[(r * math.cos(math.tau * i / n) * (1 + .015 * math.sin(i * 2.3 + z * 9)), r * .95 * math.sin(math.tau * i / n) * (1 + .015 * math.sin(i * 1.7 + z * 7)), z) for i in range(n)] for r, z in ((.36, .06), (.47, .16), (.52, .4), (.5, .7), (.42, .92), (.34, .98))], 'zest', 0)
        padding((0, 0, .02), (0, 0, 1), .43, .16, 11)
        padding((0, 0, .86), (0, 0, 1), .41, .22, 12)
        lathe([(.2, .9), (.22, 1.1), (.18, 1.2), (.18, L - .3), (.26, L - .24), (.26, L)], 'navy', 22, bevel=.012)
        for m in (-1, 1):
            piston((m * .27, -.06, 1.0), (m * .26, -.04, L - .05), .085)
        piston((0, .26, 1.0), (0, .24, L - .05), .07)
        for z in (.34, .6):
            lathe([(.5, z - .035), (.545, z - .03), (.545, z + .03), (.5, z + .035)], 'gun', 34, bevel=.006)
        s = limb([(0, .5), (.5, .56), (1, .5), (L, .36)], .5)
        plate(s, [(-.3, .12), (.3, .12), (.36, .5), (.2, .98), (-.2, .98), (-.36, .5)], .09, 'enamel', .02, .045, .12, seams=(((0, .5), (1, .1)),), bolts=.026)
        plate(s, [(.5, .1), (1.1, .16), (1.16, .6), (.8, .96), (.5, .7)], .09, 'navy', .02, .04, .12, bolts=.024)
        plate(s, [(-.26, 1.16), (.26, 1.16), (.3, L - .3), (.16, L - .08), (-.16, L - .08), (-.3, L - .3)], .08, 'enamel', -.04, .04, .12, bolts=.024)
        coil((0, 0, 1.18), (0, 0, L - .3), .24, .026, 8, 'copper')
    padding(V(ELBOW) + (V(SHOULDER) - V(ELBOW)).normalized() * .3, V(ELBOW) - V(SHOULDER), .3, .16, 14)
    joint(ELBOW.x, ELBOW.y, ELBOW.z, .3, .74, 'x')
    pipe([(2.1, -.7, 7.7), (2.75, -.95, 7.2), (3.1, -.8, 6.7), (3.15, -.45, 6.2)], .05, 'rubber')


def forearm():
    a, b = ELBOW, WRIST
    with aim(a, b, up=FRONT):
        L = (b - a).length
        lathe([(.22, .1), (.26, .3), (.24, L - .4), (.19, L - .05)], 'navy', 22, bevel=.012)
        greeble((-.26, -.26, .35), (.26, .26, L - .25), 34, 33, ('navy', 'dark', 'gun', 'navy'), (.07, .22))
        segment([(.2, -.04, .12), (.36, -.06, .6), (.32, -.04, 1.1), (.2, -.02, L - .1)], .24, .22, (1, -.2, 0), 51)
        segment([(-.2, .02, .12), (-.34, .04, .6), (-.3, .02, 1.1), (-.2, 0, L - .1)], .22, .2, (-1, .2, 0), 54)
        segment([(0, .2, .1), (0, .34, .55), (0, .3, 1.1), (0, .16, L - .1)], .24, .2, (0, 1, 0), 57)
        s = limb([(-.3, .36), (.35, .46), (.9, .42), (L, .32)], .44, keel=1.12)
        plate(s, [(-.34, -.32), (.34, -.32), (.46, .14), (.32, .6), (-.32, .6), (-.46, .14)], .1, 'enamel', .08, .05, .12, seams=(((0, .16), (.1, 1)),), bolts=.028)
        plate(s, [(-.2, -.2), (.2, -.2), (.24, .1), (-.24, .1)], .05, 'lemon', .18, .025, .1)
        plate(s, [(-.32, 1.24), (.32, 1.24), (.27, L - .04), (-.27, L - .04)], .09, 'enamel', .06, .04, .12, bolts=.024)
        plate(s, [(.74, -.1), (1.16, .0), (1.26, .6), (1.0, 1.2), (.78, .8)], .08, 'lemon', .12, .04, .12, bolts=.024)
        plate(s, [(-1.2, .1), (-.76, .0), (-.72, .7), (-.96, 1.1), (-1.22, .7)], .08, 'navy', .1, .04, .12, bolts=.024)
        # open bay on top: two pairs of copper electrodes
        box(0, -.24, .92, .42, .14, .56, 'dark', .02)
        for x in (-.14, .14):
            for z, d in ((.66, 1), (1.18, -1)):
                pin((x, -.36, z), (0, -.12, d), .2, .045)
        with on(s, 0, .4, .2):
            slot(.22, .05)
        padding((0, 0, L - .2), (0, 0, 1), .27, .16, 58)
        joint(0, 0, L - .04, .2, .5, 'x', 'gun')
        fist(L, 'enamel', 'steel', 'navy')


def zap():
    a, b = ELBOW, WRIST
    with aim(a, b, up=FRONT):
        for x in (-.14, .14):
            arc((x, -.4, .84), (x, -.4, 1.0), 61 + round(x * 9), .016, 0)
        arc((-.14, -.42, .82), (.14, -.42, 1.02), 65, .016, 2)
        arc((.14, -.44, .82), (-.14, -.44, 1.04), 68, .012, 1)


# ------------------------------------------------------------------ tail
def tail(i0, i1, r0, r1, seed, n):
    """A stretch of tail between two points of its path: five segments round a cable, between hoops, plated along the back."""
    q = curve(TAIL, .02)
    near = lambda p: min(range(len(q)), key=lambda i: (q[i] - p).length)
    a, b = near(TAIL[i0]), near(TAIL[i1])
    run, m = q[a:b + 1], b - a
    spot = lambda u: run[min(m, max(0, round(u * m)))]
    way = lambda u: (spot(min(1, u + .05)) - spot(max(0, u - .05))).normalized()
    back = lambda d: V((1, 0, 0)).cross(d).normalized()
    r = lambda u: r0 + (r1 - r0) * u
    tube([spot(u / 8) for u in range(9)], r0 * .5, 'navy', 10)
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        for k in range(5):
            t = math.tau * (k + .5) / 5 + math.pi / 2
            line = []
            for w in range(4):
                u = u0 + (u1 - u0) * (w / 3 * .92 + .04)
                p, d = spot(u), way(u)
                o = V((1, 0, 0)) * math.cos(t) + back(d) * math.sin(t)
                line.append(p + o * r(u) * .52)
            d = way((u0 + u1) / 2)
            segment(line, r(u0) * .56, r(u0) * .46, V((1, 0, 0)) * math.cos(t) + back(d) * math.sin(t), seed + i * 7 + k, ends=(.75, .72), skin=k in (1, 3))
    for i in range(n + 1):
        u = i / n
        p, d = spot(u), way(u)
        with aim(p, p + d, up=back(d)):  # -Y looks along the back
            k = r(u)
            lathe([(k * .7, -.09), (k * 1.03, -.07), (k * 1.03, .07), (k * .7, .09)], 'navy' if i % 2 else 'gun', 28, bevel=.012)
            for j in range(6):
                with at(k * 1.02 * math.cos(math.tau * j / 6), k * 1.02 * math.sin(math.tau * j / 6), 0, rz=math.degrees(math.tau * j / 6) + 90):
                    bolt(0, -.01, 0, .03)
            with at(0, k * 1.02, 0, rz=180):
                slot(.16 * k / .4, .05)
    for i in range(n):
        u = (i + .5) / n
        p, d = spot(u), way(u)
        L = m * .02 / n * .5
        with aim(p, p + d, up=back(d)):
            k = r(u)
            s = limb(k * 1.04, k)
            for j in (-1, 1):
                plate(s, [(j * x, z) for x, z in ((.012, -L * .98), (k * .6, -L * .8), (k * .92, L * .05), (k * .55, L * .86), (.012, L * 1.12))], .08, 'enamel' if (i + i0) % 2 else 'lemon', .04, .035, .12, bolts=.022)
            # low fin along the back
            hull([(x, -k - y, z) for x in (-.025, .025) for y, z in ((.08, -L * .6), (.08, L * .8), (.3 * k / .45 + .05, L * 1.0), (.2 * k / .45 + .05, L * .1))], 'navy', .008)


def tail_a():
    tail(0, 2, .52, .47, 101, 3)


def tail_b():
    tail(2, 4, .47, .39, 131, 4)


def tail_c():
    tail(4, 6, .39, .26, 161, 4)


def tail_d():
    tail(6, 7, .26, .16, 191, 2)
    d = (TAIL[7] - TAIL[6]).normalized()
    up = V((1, 0, 0)).cross(d).normalized()
    with aim(TAIL[7] - d * .1, TAIL[7] + d, up=up):
        lathe([(.17, -.1), (.24, .0), (.24, .18), (.16, .26)], 'navy', 24, bevel=.014)
        # fluke: two yellow blades with a copper spike between them
        for m in (-1, 1):
            hull([(x, m * y, z) for x, y, z in ((-.05, .1, .0), (.05, .1, .0), (-.03, .5, .5), (.03, .5, .5), (0, .72, 1.25), (0, .46, 1.0), (-.03, .12, .6), (.03, .12, .6))], 'lemon', .014, 1, trim='gun')
            hull([(x, m * y, z) for x, y, z in ((-.062, .2, .2), (.062, .2, .2), (-.045, .42, .55), (.045, .42, .55), (0, .56, .95), (-.045, .24, .55), (.045, .24, .55))], 'enamel', .008)
        lathe([(.1, .2), (.1, .5), (.13, .54), (.13, .6), (.07, .7), (.0, 1.35)], 'copper', 18, bevel=.006)
        coil((0, 0, .24), (0, 0, .56), .13, .02, 4, 'copper')


# ------------------------------------------------------------------ shield
def shield():
    """One great wedge of lemon in a frame of blades: current runs from the copper boss at its foot out to the rim."""
    with at(GRIP.x, GRIP.y - 1.1, GRIP.z + .2):
        apex, half, far = -2.35, 24, 4.35
        P = lambda r, a: (r * math.sin(math.radians(a)), apex + r * math.cos(math.radians(a)))
        rim = lambda r0, r1, a, e=6: [P(r0, -a)] + [P(r1, -a + 2 * a * i / e) for i in range(e + 1)] + [P(r0, a)]
        slab(rim(.35, far, half), .16, 'navy', .05, .025, 1, y=.32, trim='gun')
        with at(0, 0, apex):
            slab([(x, z - apex) for x, z in rim(.55, far - .28, half - 2.6, 10)], .08, 'pith', .02, .01, 0, y=.18)
            n = 5
            for i in range(n):
                w = (half - 3.2) * 2 / n
                wedge(.62, far - .36 - abs(i - 2) * .03, 90 - half + 3.2 + i * w, 90 - half + 3.2 + (i + 1) * w, .26, .035, .1)
        # frame: long blades down both sides, a stepped crown on top
        for s in (-1, 1):
            q = lambda p: [(s * x, z) for x, z in p]
            o = [P(.5, half - 1.5), P(2.3, half - 3.4), P(far - .3, half - 3.6), P(far + .08, half + .6), P(far - .5, half + 2.4), P(1.9, half + 3.2), P(.7, half + 9)]
            facet(q(o), 'enamel', .22, .07, 2, y=.2)
            o = [P(1.5, half - 1.4), P(3.2, half - 1.6), P(3.4, half + .8), P(1.6, half + 1.6)]
            facet(q(o), 'lemon', .07, .03, 0, (), y=-.02)
            for k in (1.1, 2.4, 3.7):
                x, z = P(k, half - .2)
                bolt(s * x, -.03 if k in (1.1, 3.7) else -.1, z, .05)
            x, z = P(2.55, half + 3.4)  # copper terminals on the flanks
            pin((s * x, .1, z), (s * 1, -.3, .35), .34, .07)
        for i, (a0, a1, m) in enumerate(((-half - .4, -8.2, 'lemon'), (-7.8, 7.8, 'enamel'), (8.2, half + .4, 'lemon'))):
            o = [P(far - .42, a0), P(far + .14 + (i == 1) * .14, a0), P(far + .2 + (i == 1) * .16, (a0 + a1) / 2), P(far + .14 + (i == 1) * .14, a1), P(far - .42, a1), P(far - .5 - (i == 1) * .14, (a0 + a1) / 2)]
            facet(o, m, .28, .07, 2, (), y=.2)
            for a in (a0 + 2.4, a1 - 2.4):
                x, z = P(far - .1, a)
                bolt(x, -.09, z, .05)
        with at(0, -.1, apex + far - .02):
            slot(.4, .08)
        # copper boss at the foot, with rods running up over the flesh
        with at(0, -.02, apex + .55):
            slab([(.62 * math.cos(math.tau * k / 8 + .39), .62 * math.sin(math.tau * k / 8 + .39)) for k in range(8)], .3, 'navy', .1, .02, 1, y=.24, trim='gun')
            cyl(0, -.1, 0, .36, .16, 'copper', 'y', .03, 32)
            cyl(0, -.2, 0, .2, .1, 'volt', 'y', .02, 24)
            for k in range(8):
                t = math.tau * k / 8
                bolt(.46 * math.cos(t), -.07, .46 * math.sin(t), .045)
        for a in (-half * .6 + .5, -half * .2 - .3, half * .2 + .3, half * .6 - .5):
            a *= .93
            x0, z0 = P(1.0, a)
            x1, z1 = P(far - .4, a)
            tube([(x0, -.16, z0), ((x0 * 2 + x1) / 3, -.22, (z0 * 2 + z1) / 3), ((x0 + x1 * 2) / 3, -.22, (z0 + z1 * 2) / 3), (x1, -.12, z1)], .035, 'copper', 8)
            for k in (1.9, 2.8, 3.5):
                x, z = P(k, a)
                box(x, -.2, z, .13, .1, .1, 'enamel', .015)
        for z in (-.55, .75):  # cross ties
            w = (z - apex) * math.tan(math.radians(half - 1))
            strap([(-w, -.02, z), (-w * .7, -.24, z), (0, -.29, z), (w * .7, -.24, z), (w, -.02, z)], .13, .05, 'navy', (0, -1, 0))
        hull([(x, y, z) for x, y, z in ((-.34, .2, apex + .2), (.34, .2, apex + .2), (-.3, -.06, apex + .16), (.3, -.06, apex + .16), (0, .1, apex - .55), (0, 0, apex - .5))], 'enamel', .025, 1, trim='gun')
        handle(.32, z=-.2, arms='navy', plate='enamel', gap=.62, reach=1.1)


def build():
    rig()
    for name, f in dict(hips=hub, ring=ring, torso=torso, spark=spark, head=head, padL=shoulder, armL=upper_arm, foreL=forearm, zapL=zap, tailA=tail_a, tailB=tail_b, tailC=tail_c, tailD=tail_d, shield=shield).items():
        with part(name):
            f()
