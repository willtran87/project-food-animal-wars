"""Chili Gecko frame: a lean runner that stokes a furnace in its chest. Soot-black armour over chili muscle, a long counterweight tail with a thruster. World space, facing -Y, about 10 m tall.

Everything on the +X side is mirrored. +X is the mech's left.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, cyl, greeble, hull, inset2, joint, lathe, loft, loom, node, nozzle, part, piston, rect, shard, slab, strap, stripes, text, tube
from berry import both
from chassis import facet, handle, pipe
from curved import band, frame, limb, on, plate, spline
from sushi import sym
import chassis
from organic import blob
from tissue import bundle, calyx, coals, fist, pepper, split
from functools import partial
import math
import random

VIEWS = {'hero': ((-10.5, -14.5, 1.7), (.0, .9, 4.75), 38), 'side': ((-23, -2, 5), (0, 1.6, 4.9), 45), 'front': ((0, -22, 4.6), (0, 0, 4.9), 50), 'rear': ((10, 15, 8.5), (0, 1.6, 5.2), 40), 'chest': ((-2.8, -9.5, 7.2), (.1, -1.1, 7.5), 42),
         'pad': ((7.5, -7.5, 8.6), (2.6, -.9, 7.4), 44), 'leg': ((8, -8.5, 3.2), (1.9, .1, 3.2), 42), 'tail': ((9, 9, 6.5), (0, 3.8, 5), 40), 'guard': ((7, -13, 5.6), (3.9, -2.5, 5.7), 42), 'stacks': ((-4.5, 7.5, 10.5), (0, .3, 7.8), 45)}
STANCE = {'shield': None, 'hips': (4, 0, 0), 'torso': (5, 0, 8), 'armR': (22, 16, 0), 'foreR': (-6, 0, -16), 'armL': (24, -24, 0), 'foreL': (-22, -8, 0), 'head': (-6, 0, -10), 'tailA': (4, 0, 10), 'tailB': (0, 0, 12), 'tailC': (-6, 0, 10)}
PLANT = {'L': ((2.7, 2.5, 2.1), 14), 'R': ((-2.3, -.9, 2.1), -6)}

WAIST, LEAN = V((0, .2, 6.05)), 21
HIP, KNEE, ANKLE, BALL = V((1.08, .3, 5.45)), V((1.95, -1.25, 3.95)), V((2.3, .85, 2.1)), V((2.5, -.45, .42))
SHOULDER, ELBOW, WRIST = V((2.12, -.95, 8.12)), V((3.1, -.7, 6.62)), V((3.62, -1.85, 5.62))
FRONT = V((.3, -1, .45))
ARM = (WRIST - ELBOW).normalized()
GRIP = WRIST + ARM * .62
TAIL = [V(p) for p in ((0, .95, 5.5), (0, 2.1, 4.75), (0, 3.4, 4.3), (0, 4.75, 4.35), (0, 6.0, 4.95), (0, 6.95, 5.95))]
GUN = V((2.5, .1, 9.0))  # shoulder weapons


def rig():
    node('root', (0, 0, 0))
    node('hips', (0, .3, 5.45), 'root')
    node('torso', WAIST, 'hips')
    node('head', (0, -1.75, 8.72), 'torso')
    for name, p, up in (('pad', (1.95, -.9, 8.35), 'torso'), ('arm', SHOULDER, 'torso'), ('fore', ELBOW, 'arm'), ('thigh', HIP, 'hips'), ('shin', KNEE, 'thigh'), ('foot', ANKLE, 'shin')):
        side = up not in ('torso', 'hips')
        node(name + 'L', p, up + 'L' if side else up)
        node(name + 'R', (-p[0], p[1], p[2]), up + 'R' if side else up, name + 'L')
    node('tailA', TAIL[0], 'hips')
    node('tailB', TAIL[2], 'tailA')
    node('tailC', TAIL[4], 'tailB')
    node('shield', GRIP, 'foreL')
    S.apart = {**dict.fromkeys(('armL', 'foreL'), (9, 0, 0)), 'shield': (18, 0, 0)}


def oil(pts, r=.075, bands=1):
    """Chili oil in a clear line."""
    hose(pts, r, 'chilioil', 'dark', bands)


slot, louvre = partial(chassis.slot, mat='heat'), partial(chassis.louvre, mat='heat')


# ------------------------------------------------------------------ body
def pelvis():
    loft([[(sx * a, sy * b + .3, z) for sx, sy, a, b in ((1, -1, w, d - .2), (1, 1, w, d - .2), (1, 1, w - .2, d), (-1, 1, w - .2, d), (-1, 1, w, d - .2), (-1, -1, w, d - .2), (-1, -1, w - .2, d), (1, -1, w - .2, d))] for w, d, z in ((.4, .42, 4.8), (.66, .62, 5.05), (.72, .7, 5.55), (.5, .5, 5.85))], 'frame', .03, 1)
    greeble((-.6, -.5, 4.95), (.6, -.3, 5.7), 34, 4, size=(.08, .24))
    lathe_at = lambda z, r, m: (cyl(0, .22, z, r, .09, m, bevel=.02, seg=28))
    lathe_at(5.86, .5, 'gun')
    lathe_at(5.95, .44, 'steel')
    # loin plate: a long wedge with a lit slot, and two shorter ones beside it
    with at(0, -.42, 5.35, rx=-9):
        facet(sym([(0, -1.25), (.12, -1.12), (.3, -.3), (.34, .28), (.2, .5), (0, .5)]), 'soot', .16, .06, 1, ((-.2, .3), (.2, .3)))
        facet(sym([(0, -.98), (.07, -.9), (.17, -.28), (.17, .14), (0, .18)]), 'ember', .07, .03, 0, y=-.15)
        with at(0, -.17, .32):
            slot(.22, .06)
        for s in (-1, 1):
            with at(s * .42, .06, .08, rz=s * 24):
                facet([(-.16, -.72), (.1, -.62), (.2, .1), (.12, .38), (-.16, .4)] if s > 0 else [(.16, -.72), (-.1, -.62), (-.2, .1), (-.12, .38), (.16, .4)], 'scorch', .12, .05, 1, ((0, .24),))

    def side():
        # hip block and its skirt plate
        hull([(x, y + .3, z) for x, r in ((.55, .46), (.86, .36)) for y in (-r, r) for z in (5.45 - r, 5.45 + r)], 'dark', .03, 2, trim='gun')
        with aim((.72, .3, 5.45), (1.4, .3, 5.45), up=(0, 0, 1)):
            lathe([(.42, 0), (.46, .05), (.46, .17), (.38, .22)], 'gun', 28, bevel=.012)
        with at(1.18, .2, 5.98, rz=90, rx=-52):
            facet([(-.62, -.2), (.62, -.24), (.84, .1), (.6, .42), (-.5, .46), (-.8, .14)], 'soot', .12, .06, 2, ((-.55, -.06), (.55, -.08)))
            facet([(-.36, -.06), (.36, -.08), (.5, .1), (.34, .26), (-.3, .28), (-.46, .1)], 'ember', .06, .03, 0, y=-.12)
        oil([(.35, -.35, 5.75), (.7, -.62, 5.5), (.95, -.55, 5.15), (.9, -.2, 4.95)], .06)
        pipe([(.4, .85, 5.7), (.8, 1.05, 5.45), (.95, .8, 5.1), (.8, .6, 4.95)], .055)
        pepper([(.28, -.28, 5.85), (.52, -.45, 5.5), (.62, -.3, 5.05)], .17, .15, (.4, -1, .1), 3, char=(.3, 0))
    both(side)
    # root of the tail
    with aim((0, .75, 5.5), TAIL[1]):
        lathe([(.62, -.1), (.66, 0), (.66, .16), (.56, .24)], 'gun', 32, bevel=.015)
    greeble((-.45, .75, 4.95), (.45, 1.0, 5.3), 22, 5, size=(.08, .26))


SKIN_W = spline([(.3, .5), (.75, .72), (1.25, 1.12), (1.8, 1.42), (2.3, 1.36), (2.75, .9)])
SKIN_F = spline([(.3, .42), (.75, .7), (1.25, 1.1), (1.8, 1.2), (2.3, 1.0), (2.75, .6)])
SKIN_B = spline([(.3, .45), (.75, .62), (1.25, .84), (1.8, .98), (2.3, .92), (2.75, .6)])
RU = 1.3


def chest(u, v, k=1.):
    """The rib cage around the leaning axis: u in metres around from the front towards +X, v along the axis."""
    a = u / RU
    c = math.cos(a)
    return V((SKIN_W(v) * math.sin(a) * k, (-SKIN_F(v) if c > 0 else SKIN_B(v)) * abs(c) ** .85 * (1 if c > 0 else -1) * k * (1 if c > 0 else -1), v))


def grate():
    """The furnace: an oval basket of forged bars bulging out over white-hot coals."""
    n, w, h = 16 if S.lite else 28, .86, .6
    ring = lambda a, b, y, p=2.6: [(math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)) * a, y, math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t)) * b) for t in (math.tau * i / n for i in range(n))]
    # back of the firebox, lit
    loft([ring(w * .9, h * .88, .3), ring(w * .9, h * .88, .06)], 'heat', .0)
    coals((0, -.02, -.34), (.66, .2, .16), 24, .12, 4)
    for i, (x, z, k) in enumerate(((-.5, -.2, .13), (-.22, -.12, .16), (.1, -.2, .17), (.36, -.1, .14), (.58, -.24, .11), (-.05, .02, .12), (-.4, .02, .1), (.24, .04, .1))):
        blob((x, -.12, z), k, 'heat', (1, .8, .85), .3, i, 2)
    # heavy rim in two steps
    for a0, a1, y0, y1, m in ((.97, 1.16, .18, -.16, 'gun'), (.9, 1.05, .1, -.25, 'dark')):
        loft([ring(w * a0, h * a0, y0), ring(w * a1, h * a1, y0), ring(w * a1, h * a1, y1 + .05), ring(w * (a1 - .03), h * (a1 - .03), y1), ring(w * a0, h * a0, y1), ring(w * a0, h * a0, y0 - .02)], m, .012)
    for i in range(12):
        t = math.tau * (i + .5) / 12
        x, z = math.copysign(abs(math.cos(t)) ** (2 / 2.6), math.cos(t)) * w * 1.1, math.copysign(abs(math.sin(t)) ** (2 / 2.6), math.sin(t)) * h * 1.1
        bolt(x, -.15, z, .042)
    # bars: seven upright, two across
    out = lambda x, z: -.24 - .34 * max(0, 1 - (x / w) ** 2 * .9 - (z / h) ** 2 * .9) ** .6
    for i in range(7):
        x = (i - 3) * .235
        top = h * .96 * max(0, 1 - abs(x / w) ** 2.6) ** (1 / 2.6)
        strap([(x, out(x, z), z) for z in (top * k for k in (-1, -.72, -.36, 0, .36, .72, 1))], .05, .06, 'dark', (0, -1, 0), step=.1, bevel=.01)
    for z in (-.21, .21):
        end = w * .96 * (1 - abs(z / h) ** 2.6) ** (1 / 2.6)
        strap([(x, out(x, z) - .035, z) for x in (end * k for k in (-1, -.75, -.4, 0, .4, .75, 1))], .048, .045, 'gun', (0, -1, 0), step=.1, bevel=.01)
        for i in range(7):
            x = (i - 3) * .235
            if abs(x) < end * .95:
                bolt(x, out(x, z) - .085, z, .026)


def torso():
    with at(*WAIST, rx=LEAN):
        # spine and waist
        for i in range(4):
            z = .02 + i * .17
            hull([(sx * a, y, z + d) for sx in (-1, 1) for a, y, d in ((.24, -.16, -.065), (.3, .2, -.065), (.24, -.16, .05), (.3, .2, .05), (.12, .48, -.02), (.14, -.27, 0))], 'dark' if i % 2 else 'gun', .018)
        for s in (-1, 1):
            pepper([(s * .2, -.3, -.12), (s * .34, -.46, .25), (s * .5, -.66, .7), (s * .62, -.72, 1.0)], .2, .17, (s * .3, -1, 0), 5 + s, char=(0, .2))
            pepper([(s * .42, -.05, -.1), (s * .62, -.1, .3), (s * .86, -.2, .85), (s * .98, -.3, 1.2)], .2, .17, (s, -.4, 0), 8 + s)
            pepper([(s * .3, .35, -.1), (s * .46, .5, .35), (s * .6, .62, .9)], .22, .16, (s * .3, 1, 0), 11 + s)
            piston((s * .56, .22, -.12), (s * .82, .3, .85), .07)
            oil([(s * .1, -.42, -.08), (s * .12, -.62, .22), (s * .3, -.88, .5), (s * .42, -1.02, .72)], .055, 0)
        split([(0, -.26, -.05), (0, -.42, .3), (0, -.62, .66)], .2, .14, (0, -1, 0), 3, 26, .05)
        # rib cage
        n = 24
        loft([[tuple(chest(math.tau * RU * i / n, z, k)) for i in range(n)] for z, k in ((.55, .72), (.9, .82), (1.3, .86), (1.8, .87), (2.3, .85), (2.7, .75))], 'frame', .02, 0)
        greeble((-.9, -1.1, 1.0), (.9, -.8, 2.3), 40, 9, size=(.1, .3))
        # furnace
        with at(0, -1.08, 1.42, rx=-4):
            grate()
        # brow over the furnace: a stepped hood of three plates
        with at(0, -1.12, 2.1, rx=-34):
            facet(sym([(0, -.16), (.62, -.12), (1.0, .02), (.86, .3), (.4, .5), (0, .54)]), 'soot', .16, .07, 2, ((-.72, .06), (.72, .06), (-.3, .4), (.3, .4)))
            facet(sym([(0, -.02), (.34, .02), (.4, .18), (.2, .4), (0, .42)]), 'ember', .07, .035, 0, y=-.16)
        # chin under it, with a drip tray
        with at(0, -1.12, .72, rx=24):
            facet(sym([(0, -.3), (.26, -.26), (.62, .02), (.66, .2), (0, .16)]), 'scorch', .14, .05, 1, ((-.48, .08), (.48, .08)))
            stripes([(-.2, -.14), (.24, -.14), (.18, -.02), (-.26, -.02)], .02, y=-.15)

        def side():
            # breast muscle from the breastbone out to the shoulder, half covered by armour
            bundle([(.5, -1.0, 2.12), (.95, -1.12, 1.98), (1.45, -.92, 1.95), (1.95, -.45, 2.0)], .36, .24, lambda p: V((p[0] * .5, -1, .3)), 21, 3, char=(.5, 0))
            pepper([(1.0, -.86, 1.1), (1.28, -.72, 1.45), (1.6, -.45, 1.75), (1.9, -.2, 1.85)], .24, .18, lambda p: V((p[0], -.6, -.2)), 24, char=(.4, 0))
            split([(.98, -.62, .8), (1.22, -.55, 1.2), (1.46, -.3, 1.6)], .24, .16, (1, -.8, -.2), 6, 34, .055)
            # collar: two angular plates stepping up to the shoulder
            with at(1.02, -1.02, 2.3, rz=30, rx=-28):
                facet([(-.46, -.26), (.36, -.4), (.72, -.1), (.6, .3), (.1, .46), (-.5, .34)], 'ember', .15, .06, 1, ((-.34, -.1), (.42, -.2), (.4, .18), (-.34, .2)))
                facet([(-.2, -.1), (.28, -.18), (.48, 0), (.38, .18), (.04, .26), (-.24, .16)], 'soot', .06, .03, 0, y=-.15)
                with at(.12, -.22, .03):
                    slot(.3, .055)
            with at(.78, -.52, 2.74, rz=22, rx=-62):
                facet([(-.4, -.3), (.42, -.36), (.62, .1), (.3, .46), (-.36, .4)], 'soot', .13, .055, 2, ((-.26, -.16), (.3, -.18)))
            # ribs: three blades down the flank over the split pepper
            for i, (z, L) in enumerate(((1.72, 1.0), (1.36, .92), (1.0, .74))):
                shard((1.46 - i * .1, .42, z + .1), (.98 - i * .14, -.98 + i * .07, z - .34), (1, -.3, .1), .15, .1, ('soot', 'scorch', 'soot')[i], .16, .32, .6, bolts=1)
            # flank and back plates
            plate(chest, [(1.75, .82), (2.5, .74), (2.7, 1.5), (2.3, 2.1), (1.8, 1.9)], .1, 'ember', .1, .045, .12, seams=(((2.2, 1.35), (1, .25)),), bolts=.028)
            plate(chest, [(2.85, .72), (3.6, .62), (3.72, 1.5), (3.5, 2.4), (2.95, 2.3), (2.82, 1.5)], .11, 'soot', .1, .05, .12, seams=(((3.25, 1.4), (1, -.2)),), bolts=.028)
            with on(chest, 3.3, 1.9, .215):
                louvre(.36, .3, 3)
            # yoke
            hull([(x, y, z) for x, r in ((1.05, .46), (1.75, .34)) for y in (-r - .02, r) for z in (2.1 - r, 2.1 + r * .8)], 'dark', .035, 2, trim='gun')
            greeble((1.15, .2, 1.7), (1.7, .42, 2.3), 24, 12, size=(.07, .2))
            oil([(.7, -.98, 1.85), (1.15, -1.3, 1.8), (1.6, -1.0, 1.72), (1.85, -.5, 1.78)], .06)
            pipe([(.62, -.66, 2.62), (1.05, -.98, 2.72), (1.55, -.75, 2.6), (1.8, -.3, 2.35)], .055)
            loom([(.5, .8, 2.2), (.75, 1.12, 1.6), (.62, .95, .9), (.35, .5, .3)], .042, 4, 'rubber')
            # two rows of exhaust stacks down the spine
            for i in range(4):
                z, k = 2.62 - i * .5, 1 - abs(i - 1) * .1
                y = SKIN_B(z) * .92
                with at(.33 + (.05 if i in (1, 2) else 0), y, z, rx=-(46 + i * 12), rz=-10, s=k):
                    box(0, 0, .06, .34, .38, .3, 'dark', .03, 1)
                    loft([[(sx * a, sy * b, h) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for a, b, h in ((.13, .16, .15), (.14, .17, .7), (.15, .19, .92))], 'soot' if i % 2 else 'scorch', .025, 1)
                    loft([[(sx * a, sy * b, h) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for a, b, h in ((.165, .205, .86), (.175, .215, .9), (.175, .215, 1.0), (.12, .16, 1.0), (.115, .15, .8))], 'gun', .012)
                    rect(0, 0, .84, .22, .3, .03, 'heat', 0)
                    for h in (.32, .46, .6):
                        for s in (-1, 1):
                            box(s * .145, 0, h, .03, .22, .05, 'heat', 0)
                            box(s * .155, 0, h + .05, .05, .26, .03, 'gun', .006)
            with on(chest, 1.98, 1.72, .21, 18):
                stripes([(-.2, -.07), (.2, -.07), (.15, .07), (-.25, .07)], .02)
        both(side)
        # backbone between the stacks
        for i in range(8):
            z = .5 + i * .31
            y = SKIN_B(min(2.7, z)) * .95
            hull([(sx * a, y + b, z + h) for sx in (-1, 1) for a, b, h in ((.12, -.1, -.12), (.15, -.1, .1), (.06, .24, -.16), (.08, .2, .03))], 'ember' if i % 2 else 'gun', .018)
        with at(0, .98, 1.3, rz=180):
            text('EM-04', .13)
        # neck
        for s in (-1, 1):
            pepper([(s * .3, -.1, 2.6), (s * .32, -.42, 2.78), (s * .2, -.72, 2.78)], .15, .13, (s * .5, -.2, 1), 31 + s)
        cyl(0, -.42, 2.78, .2, .7, 'dark', 'y', .02, 18)
        for i in range(4):
            cyl(0, -.2 - i * .13, 2.78, .235, .05, 'gun', 'y', .01, 18)
        # thrusters low on the back
        for s in (-1, 1):
            with at(s * .5, .74, .75, rx=38, ry=-s * 6):
                hull([(x, y, z) for x in (-.24, .24) for y, z in ((-.22, -.02), (.26, -.02), (.2, .5), (-.24, .55))], 'soot', .03, 1, trim='gun')
                nozzle(.23, .42, glow='heat')


def head():
    """A flat wedge of a helmet: slanted visor slits under a long stepped brow, breather pipes in the cheeks, two swept blades behind. No face."""
    with at(0, -1.82, 8.76, rx=12, s=1.22):
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.24, .3, -.14), (.3, .3, .1), (.14, -.6, -.16), (.18, -.62, -.02), (.3, -.1, -.18), (.34, -.1, .06))], 'dark', .015)
        greeble((-.26, .2, -.14), (.26, .42, .12), 18, 5, size=(.05, .14))
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.03, -.86, -.03), (.05, -.5, .2), (.06, .1, .335), (.05, .42, .33), (.05, -.7, .02), (.05, .3, .2))], 'gun', .012)  # crest
        for y, z in ((-.52, .19), (-.3, .25), (-.08, .3), (.14, .335)):
            box(0, y, z, .15, .07, .05, 'soot', .01)
        for s in (-1, 1):
            q = lambda p: [(s * a, y, z) for a, y, z in p]
            # brow in two steps, from the nose back past the temples
            hull(q([(.05, -.84, -.02), (.05, -.42, .17), (.28, -.44, .07), (.24, -.28, .17), (.05, -.3, .21), (.16, -.72, -.05), (.3, -.36, .02)]), 'soot', .012, 1)
            hull(q([(.05, -.27, .23), (.24, -.25, .18), (.36, -.2, .08), (.38, .22, .1), (.24, .24, .27), (.05, .2, .31), (.3, -.24, .02), (.32, .2, 0)]), 'soot', .012, 1)
            hull(q([(.1, -.66, .075), (.23, -.44, .11), (.2, -.36, .165), (.09, -.44, .17), (.15, -.5, .06)]), 'ember', .008)
            bolt(s * .3, .1, .2, .022)
            bolt(s * .3, -.1, .19, .022)
            # blade: root, blade and a lit edge
            hull(q([(.34, -.12, .1), (.42, -.06, .08), (.46, .2, .14), (.36, .22, .24), (.4, .1, .0)]), 'gun', .01)
            hull(q([(.36, -.02, .16), (.45, .04, .13), (.6, .74, .46), (.52, .5, .24), (.4, .34, .26), (.44, .3, .1)]), 'ember', .012)
            hull(q([(.47, .1, .1), (.485, .12, .13), (.575, .56, .31), (.56, .56, .27)]), 'heat', .002)
            # visor: a long slit, and a small one under it
            hull(q([(.03, -.795, -.075), (.3, -.45, -.02), (.32, -.33, -.02), (.05, -.76, -.12), (.31, -.42, -.065)]), 'heat', .003)
            hull(q([(.2, -.6, -.115), (.31, -.42, -.09), (.2, -.59, -.14), (.3, -.41, -.115), (.2, -.4, -.12)]), 'heat', .002)
            # cheek and jaw guards, breather
            hull(q([(.05, -.8, -.145), (.32, -.42, -.125), (.36, .05, -.08), (.3, .12, -.24), (.1, -.62, -.28), (.05, -.72, -.26), (.24, -.3, -.3)]), 'scorch', .012, 1)
            hull(q([(.34, -.3, -.12), (.41, -.12, -.06), (.4, .28, -.06), (.33, .3, -.2), (.39, -.06, -.22), (.33, -.2, -.24)]), 'soot', .012)
            for i in range(3):
                with at(s * .4, -.1 + i * .1, -.13, rz=90 * s):
                    box(0, -.0, 0, .035, .04, .1, 'gap', 0)
            with aim((s * .12, -.68, -.24), (s * .15, -.86, -.27)):
                lathe([(.05, 0), (.06, .03), (.06, .12), (.045, .13), (.035, .06), (0, .06)], 'gun', 14, bevel=.006)
            pipe([(s * .16, -.6, -.26), (s * .24, -.4, -.34), (s * .28, -.1, -.34), (s * .24, .14, -.26)], .035)
            cyl(s * .4, .08, .02, .075, .08, 'gun', 'x', .008, 16)
            cyl(s * .445, .08, .02, .04, .02, 'steel', 'x', .004, 12)
        rect(0, -.79, -.2, .1, .04, .02, 'gap', 0)


# ------------------------------------------------------------------ arms
def shoulder():
    joint(2.08, -.95, 8.12, .36, .5, 'x', 'gun')
    c = V((2.3, -.95, 8.3))
    with at(*c, rz=78):  # -Y looks outwards here
        # main plate, pointed to the front and rising outwards
        with at(0, -.42, .16, rx=-32):
            facet([(-1.12, .0), (-.5, -.4), (.5, -.44), (.92, -.2), (.86, .34), (.3, .6), (-.6, .56)], 'soot', .16, .07, 2, ((-.72, .02), (-.4, -.24), (.4, -.28), (.68, .14), (-.44, .4), (.2, .44)))
            facet([(-.74, .02), (-.36, -.2), (.36, -.24), (.6, -.08), (.54, .2), (.18, .36), (-.4, .34)], 'ember', .08, .04, 0, y=-.16)
            with at(.0, -.25, .08):
                slot(.44, .06)
            stripes([(-.3, -.1), (-.1, -.1), (-.02, .0), (-.22, .0)], .018, y=-.245)
        # cap above, hanging skirt below
        with at(0, -.06, .52, rx=-68):
            facet([(-.76, -.3), (.62, -.34), (.7, .12), (.4, .5), (-.5, .46)], 'ember', .13, .055, 1, ((-.55, -.14), (.46, -.18), (.3, .34)))
        with at(0, -.52, -.36, rx=12):
            facet([(-.62, .22), (-.5, -.22), (-.1, -.5), (.38, -.36), (.56, .2)], 'scorch', .11, .05, 1, ((-.42, .06), (.38, .06)))
    # a horn-like intake in front
    with aim((2.2, -1.42, 8.4), (2.42, -2.0, 8.28), up=(0, 0, 1)):
        loft([[(sx * a, sy * b, h) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for a, b, h in ((.22, .17, -.1), (.2, .15, .35), (.15, .1, .52))], 'soot', .025, 1)
        rect(0, 0, .52, .2, .12, .03, 'heat', 0)
    bundle([(1.75, -1.35, 8.1), (2.1, -1.5, 7.9), (2.42, -1.32, 7.5), (2.6, -1.05, 7.2)], .3, .2, (.4, -1, .1), 41, 2)
    bundle([(1.8, -.45, 8.0), (2.2, -.4, 7.85), (2.52, -.45, 7.5), (2.66, -.6, 7.2)], .26, .18, (.4, 1, .1), 44, 2)


def upper_arm():
    a, b = SHOULDER, ELBOW
    with aim(a, b, up=(.3, -1, 0)):
        L = (b - a).length
        lathe([(.26, 0), (.22, .2), (.18, L * .5), (.22, L - .15)], 'gun', 20, bevel=.01)
        bundle([(-.02, -.12, .28), (0, -.26, .7), (0, -.24, 1.2), (0, -.1, L - .1)], .34, .24, (0, -1, 0), 51, 3)
        bundle([(.0, .1, .28), (0, .24, .7), (0, .22, 1.2), (0, .1, L - .1)], .32, .22, (0, 1, 0), 55, 2)
        split([(-.2, .02, .45), (-.3, .0, .85), (-.2, 0, 1.3)], .15, .12, (-1, 0, 0), 9, 18, .045)
        calyx((0, 0, .3), (0, 0, 1), .33, .42, 6, 2, .25)
        calyx((0, 0, L - .12), (0, 0, -1), .3, .34, 6, 5, .35)
        # outer guard with a red rider
        s = limb([(0, .4), (.5, .46), (1.1, .42), (L, .34)], .42)
        plate(s, [(.28, .34), (.8, .2), (1.14, .55), (1.1, 1.3), (.74, 1.62), (.36, 1.3)], .1, 'soot', .1, .045, .12, seams=(((.7, .95), (1, .25)),), bolts=.026)
        plate(s, [(.52, .5), (.9, .46), (.92, .84), (.6, .82)], .06, 'ember', .2, .03, .12)
        plate(s, [(-.24, .42), (-.72, .32), (-.98, .7), (-.9, 1.2), (-.5, 1.42), (-.22, 1.1)], .09, 'soot', .13, .04, .12, bolts=.024)
        plate(s, [(1.28, .42), (1.7, .5), (1.7, 1.25), (1.24, 1.3)], .08, 'scorch', .1, .04, .12, bolts=.024)
        piston((-.34, .16, .3), (-.28, .12, L - .08), .055)
    oil([(2.3, -1.45, 7.95), (2.95, -1.5, 7.6), (3.35, -1.25, 7.1), (3.25, -.98, 6.7)], .055)
    joint(ELBOW.x, ELBOW.y, ELBOW.z, .3, .74, 'x')


def forearm():
    a, b = ELBOW, WRIST
    with aim(a, b, up=FRONT):
        L = (b - a).length
        lathe([(.22, .1), (.28, .3), (.28, L - .4), (.2, L - .05)], 'dark', 22, bevel=.012)
        greeble((-.3, -.3, .35), (.3, .3, L - .25), 38, 33, size=(.07, .22))
        bundle([(0, .16, .08), (0, .34, .5), (0, .3, 1.0), (0, .16, L - .15)], .32, .22, (0, 1, 0), 61, 3)
        pepper([(-.2, .0, .15), (-.34, .02, .55), (-.28, 0, 1.0), (-.18, 0, L - .2)], .2, .16, (-1, .2, 0), 64)
        s = limb([(-.5, .36), (.3, .45), (.9, .42), (L, .32)], .45, keel=1.2)
        # gauntlet: a keeled blade that runs back past the elbow, a side plate, a heat vent
        for m in (-1, 1):
            plate(s, [(m * p, q) for p, q in ((.012, -.62), (.14, -.56), (.42, .1), (.46, .7), (.3, L - .16), (.012, L - .02))], .12, 'soot', .1, .05, .12, seams=(((m * .2, .55), (1, .2 * m)),), bolts=.026)
        strap([V(s(0, z)) + V((0, -.2 - (.03 if 0 < z < .9 else 0), 0)) for z in (-.56, -.1, .4, .9, L - .1)], .12, .07, 'gun', (0, -1, 0), .5, .5, step=.12)
        plate(s, [(.6, .0), (1.1, .1), (1.2, .7), (1.02, 1.14), (.66, 1.2), (.56, .6)], .09, 'scorch', .09, .04, .12, bolts=.024)
        with on(s, .3, .92, .235, 0):
            louvre(.18, .3, 4)
        with on(s, -.24, .3, .23):
            stripes([(-.12, -.07), (.14, -.07), (.1, .07), (-.16, .07)], .018)
        oil([(.3, .2, .1), (.5, .2, .5), (.46, .18, .95), (.24, .1, L - .1)], .05)
        shard((.3, .24, .5), (.42, .6, -.5), (1, .5, 0), .14, .08, 'soot', .05, .35, .6)
        joint(0, 0, L - .04, .22, .54, 'x', 'gun')
        fist(L, 'soot', 'steel')


# ------------------------------------------------------------------ legs
def thigh():
    with aim(HIP, KNEE, up=(.1, -1, .9)):
        L = (KNEE - HIP).length
        joint(0, 0, 0, .4, .7, 'x', 'gun')
        lathe([(.24, .2), (.22, .5), (.2, L - .5), (.28, L - .3), (.28, L)], 'dark', 22, bevel=.012)
        greeble((-.24, .1, .4), (.24, .34, L - .5), 30, 41, size=(.08, .24))
        # the big muscle in front and above, hamstrings behind, the seam between them split open
        bundle([(0, -.16, .2), (0, -.4, .75), (0, -.38, 1.35), (0, -.16, L - .1)], .52, .34, (0, -1, 0), 71, 3, char=(.3, 0))
        bundle([(.1, .2, .1), (.12, .5, .6), (.08, .46, 1.2), (0, .2, L - .15)], .46, .3, (0, 1, 0), 75, 3)
        split([(.36, .06, .35), (.5, .08, .85), (.42, .06, 1.45), (.2, .02, L - .25)], .26, .18, (1, 0, 0), 12, 52, .06)
        pepper([(-.36, .0, .3), (-.46, .02, .85), (-.36, 0, 1.6)], .26, .2, (-1, 0, 0), 79)
        calyx((0, 0, L - .24), (0, 0, -1), .34, .34, 6, 14, .25)
        # armour: a long front plate in three steps, an outer plate, a rear guard
        s = limb([(-.4, .5), (.3, .66), (1.1, .74), (1.8, .56), (L, .42)], .62, keel=1.12)
        plate(s, [(-.42, -.3), (.42, -.3), (.62, .18), (.5, .72), (0, .92), (-.5, .72), (-.62, .18)], .13, 'soot', .08, .055, .13, seams=(((0, 0), (0, 1)),), bolts=.03)
        plate(s, [(-.46, .84), (0, 1.02), (.46, .84), (.5, 1.3), (.3, 1.74), (-.3, 1.74), (-.5, 1.3)], .12, 'soot', .06, .05, .13, seams=(((0, 1.25), (1, 0)),), bolts=.028)
        plate(s, [(-.18, -.12), (.18, -.12), (.24, .36), (0, .56), (-.24, .36)], .07, 'ember', .205, .035, .12)
        with on(s, 0, 1.5, .185):
            slot(.26, .055)
        plate(s, [(.82, -.1), (1.4, -.06), (1.6, .5), (1.36, 1.2), (.98, 1.3), (.8, .6)], .11, 'scorch', .14, .05, .13, seams=(((1.15, .5), (1, .3)),), bolts=.028)
        with on(s, 1.12, .82, .255, 10):
            stripes([(-.2, -.08), (.16, -.08), (.22, .08), (-.14, .08)], .018)
        for m in (-1, 1):  # guards round the hamstrings
            plate(s, [(m * p, q) for p, q in ((1.95, .3), (1.3 if m < 0 else 1.72, .34), (1.22 if m < 0 else 1.66, .95), (1.4 if m < 0 else 1.7, 1.5), (1.94, 1.62))], .1, 'soot', .17, .045, .13, seams=(((m * 1.6, .95), (1, .15 * m)),), bolts=.026)
        plate(s, [(-.78, -.1), (-1.15, .0), (-1.2, .8), (-.95, 1.2), (-.72, .7)], .1, 'soot', .14, .045, .13, bolts=.026)
        piston((-.3, .4, .3), (-.22, .3, L - .1), .075)
        oil([(.3, -.3, .05), (.72, -.2, .5), (.7, -.1, 1.2), (.34, -.08, L - .2)], .06)


def shin():
    with aim(KNEE, ANKLE, up=(.15, -1, -.6)):
        L = (ANKLE - KNEE).length
        joint(0, 0, 0, .38, .8, 'x')
        lathe([(.24, .2), (.26, .5), (.2, 1.4), (.17, L - .3), (.22, L - .05)], 'dark', 22, bevel=.012)
        greeble((-.2, -.24, .5), (.2, .24, L - .4), 46, 52, size=(.07, .22))
        # calf high up at the back, thinning to a tendon
        bundle([(0, .2, .15), (0, .42, .6), (0, .36, 1.2), (0, .16, 2.0)], .36, .26, (0, 1, 0), 81, 3, ends=(.4, .12))
        pepper([(.2, .02, .3), (.32, .05, .75), (.24, .04, 1.4), (.14, .02, 2.1)], .2, .16, (1, .1, 0), 84, ends=(.4, .1))
        calyx((0, 0, L - .2), (0, 0, -1), .23, .32, 6, 24, .3)
        s = limb([(-.7, .3), (0, .46), (.7, .44), (1.6, .32), (L, .26)], .45, keel=1.3)
        # kneecap that juts forward, then a slim shin plate
        for m in (-1, 1):
            plate(s, [(m * p, q) for p, q in ((.012, -.78), (.12, -.74), (.4, -.2), (.46, .24), (.3, .56), (.012, .72))], .14, 'soot', .15, .055, .12, bolts=.03)
        plate(s, [(-.16, -.36), (.16, -.36), (.22, .06), (0, .34), (-.22, .06)], .07, 'ember', .29, .035, .1)
        for m in (-1, 1):
            plate(s, [(m * p, q) for p, q in ((.012, .82), (.34, .66), (.42, 1.0), (.3, 1.75), (.16, 2.2), (.012, 2.28))], .11, 'ember' if m > 0 else 'scorch', .08, .045, .12, seams=(((m * .2, 1.4), (1, -.3 * m)),), bolts=.026)
        shard((0, .5, .2), (0, .5, 1.9), (0, 1, 0), .3, .16, 'soot', .1, .3, .5, inlay='ember')
        for m in (-1, 1):
            piston((m * .28, .1, .3), (m * .2, .02, L - .1), .06)
        oil([(-.3, .1, .1), (-.5, .16, .6), (-.4, .14, 1.4), (-.2, .06, 2.0)], .05)


def foot():
    a, b = ANKLE, BALL
    joint(a.x, a.y, a.z, .28, .62, 'x')
    with at(a.x, a.y + .42, a.z - .06, rx=14):  # heel booster on a bracket
        hull([(x, y, z) for x in (-.13, .13) for y, z in ((-.4, .1), (-.4, -.1), (.02, .2), (.02, -.02))], 'dark', .02)
        lathe([(.14, .3), (.22, .2), (.24, -.04), (.19, -.1)], 'soot', 22, bevel=.012)
        nozzle(.2, .36, glow='heat')
    with aim(a, b, up=(.05, -1, .8)):  # the long bone from the heel to the ball of the foot
        L = (b - a).length
        hull([(x, y, z) for z, w, h in ((.05, .2, .2), (.5, .24, .26), (L - .3, .3, .22), (L, .3, .16)) for x in (-w, w) for y in (-h, h * .8)], 'dark', .03, 2, trim='gun')
        greeble((-.26, -.28, .3), (.26, .24, L - .2), 30, 61, size=(.07, .2))
        bundle([(0, .2, .1), (0, .28, .5), (0, .24, 1.0), (0, .14, L - .1)], .26, .16, (0, 1, 0), 91, 2)
        shard((0, -.22, -.2), (0, -.3, L - .02), (0, -1, 0), .3, .16, 'soot', .03, .42, .62, inlay='ember', bolts=4)
        for m in (-1, 1):
            shard((m * .22, -.06, .1), (m * .32, -.06, L - .15), (m, -.3, 0), .17, .1, 'scorch', .04, .4, .6)
            piston((m * .16, .2, .1), (m * .2, .16, L - .15), .05)
        calyx((0, 0, L - .3), (0, 0, 1), .32, .26, 6, 27, .2)
    lathe_y = b.z
    with at(b.x, b.y, 0):
        hull([(x, y, z) for x, y, z in ((-.4, -.25, .16), (.4, -.25, .16), (-.36, .32, .16), (.36, .32, .16), (-.3, -.3, .5), (.3, -.3, .5), (-.28, .3, .6), (.28, .3, .6))], 'dark', .03, 1, trim='gun')

        def toe(L, turn, w=.17):
            """A long finger ending in a broad ribbed pad."""
            with at(rz=turn):
                y = -.22
                for i, (l, h0, h1) in enumerate(((L * .5, .42, .3), (L * .5, .3, .2))):
                    hull([(x, y - q, z) for q, h in ((.02, h0), (l * .5, h0 * .94), (l - .02, h1)) for x in (-w * (1 - i * .1), w * (1 - i * .1)) for z in (h - .17, h + .05)], 'gun' if i else 'dark', .02)
                    hull([(x, y - q, z) for q, h, k in ((.04, h0 + .1, .7), (l * .45, h0 + .14, .95), (l - .05, h1 + .08, .8)) for x in (-w * k, w * k) for z in (h - .1, h - .03)] + [(0, y - l * .4, h0 + .17)], 'ember' if i else 'soot', .015)
                    cyl(0, y, h0 - .05, .13, w * 2.3, 'steel', 'x', .01, 14)
                    y -= l
                # pad
                with at(0, y - .12, 0):
                    ring = lambda a, z, f=1.: [(a * math.cos(math.tau * i / 14) * .94, a * math.sin(math.tau * i / 14) * f - .04, z) for i in range(14)]
                    loft([ring(.3, 0), ring(.37, .05), ring(.37, .11), ring(.3, .16)], 'rubber', .01)
                    for i in range(5):
                        box(0, -.28 + i * .12, .1, .7 - abs(i - 2) * .1, .03, .12, 'gap', .005)
                    hull([(x, q, z) for x, q, z in ((-.22, .2, .15), (.22, .2, .15), (-.29, -.04, .15), (.29, -.04, .15), (-.12, -.37, .14), (.12, -.37, .14), (-.14, .18, .27), (.14, .18, .27), (-.13, -.06, .25), (.13, -.06, .25))], 'soot', .018)
                    stripes([(-.09, -.05), (.07, -.05), (.11, .05), (-.05, .05)], .014, y=-.27, z=.17)
        for L, turn in ((1.1, -58), (1.3, -19), (1.3, 19), (1.1, 58)):
            toe(L, turn)
        with at(rz=180):
            toe(.62, 0, .16)


# ------------------------------------------------------------------ tail
def tail(i0, i1, r0, r1, seed, plates=3, tip=False):
    """One stretch of the tail between two points of its path: chili between steel hoops, armoured on top."""
    from hs import curve
    q = curve(TAIL, .02)
    near = lambda p: min(range(len(q)), key=lambda i: (q[i] - p).length)
    a, b = near(TAIL[i0]), near(TAIL[i1])
    run, n = q[a:b + 1], b - a
    spot = lambda u: run[min(n, max(0, round(u * n)))]
    way = lambda u: (spot(min(1, u + .04)) - spot(max(0, u - .04))).normalized()
    r = lambda u: r0 + (r1 - r0) * u
    # core and muscle: four peppers round a cable
    tube([spot(u / 8) for u in range(9)], r0 * .42, 'frame', 10)
    for k in range(4):
        t = math.tau * (k + .5) / 4
        line = []
        for u in range(7):
            p, d = spot(u / 6), way(u / 6)
            up = V((1, 0, 0)).cross(d).normalized()
            line.append(p + (V((1, 0, 0)) * math.cos(t) + up * math.sin(t)) * r(u / 6) * .46)
        pepper(line, r0 * .56, r0 * .5, lambda p, t=t: V((math.cos(t), 0, math.sin(t))), seed + k * 2.3, ends=(.75, .7 if not tip else .5))
    for s in (-1, 1):
        split([spot(u) + V((s * r(u) * .62, 0, -r(u) * .1)) for u in (.12, .5, .88)], r0 * .3, r0 * .22, (s, 0, -.2), seed + s, 26, .05)
    m = plates
    for i in range(m + 1):
        u = i / m if not tip else i / (m + .3)
        p, d = spot(u), way(u)
        with aim(p, p + d, up=(0, 0, 1)):  # -Y looks up here
            k = r(u)
            lathe([(k * .8, -.11), (k * 1.02, -.09), (k * 1.02, .09), (k * .8, .11)], 'dark' if i % 2 else 'gun', 26, bevel=.014)
            for j in range(6):
                with at(k * 1.0 * math.cos(math.tau * j / 6), k * 1.0 * math.sin(math.tau * j / 6), 0, rz=math.degrees(math.tau * j / 6) + 90):
                    bolt(0, -.01, 0, .034)
    for i in range(m):
        u = (i + .5) / (m if not tip else m + .3)
        p, d = spot(u), way(u)
        L = n * .02 / m * .5
        with aim(p, p + d, up=(0, 0, 1)):
            k = r(u)
            s = limb(k * 1.02, k)
            for j in (-1, 1):
                plate(s, [(j * x, z) for x, z in ((.012, -L * .98), (k * .72, -L * .8), (k * 1.0, L * .1), (k * .62, L * .86), (.012, L * 1.1))], .1, 'ember' if (i + i0) % 2 else 'soot', .05, .04, .12, bolts=.024)
            hull([(x, -k - y, z) for x, y, z in ((-.05, .1, -L * .7), (.05, .1, -L * .7), (-.04, .1, L * .5), (.04, .1, L * .5), (0, .34 * k / .5, L * .75), (0, .24 * k / .5, L * .3))], 'soot' if (i + i0) % 2 else 'gun', .012)
            if i == 1:
                with on(s, 0, L * .1, .16):
                    pass
    oil([spot(u) + V((-r(u) * 1.02, 0, -r(u) * .5)) for u in (.04, .35, .65, .96)], .05)


def tail_a():
    tail(0, 2, .62, .52, 101, 4)


def tail_b():
    tail(2, 4, .52, .42, 111, 4)


def tail_c():
    tail(4, 5, .42, .36, 121, 2, True)
    d = (TAIL[5] - TAIL[4]).normalized()
    with aim(TAIL[5] - d * .3, TAIL[5] + d, up=(0, 0, 1)):
        lathe([(.36, -.1), (.46, .02), (.48, .3), (.44, .62), (.4, .7)], 'soot', 28, bevel=.02)
        lathe([(.485, .1), (.52, .12), (.52, .24), (.485, .26)], 'gun', 28)
        for i in range(6):
            t = math.tau * i / 6
            box(.47 * math.cos(t), .47 * math.sin(t), .46, .1, .1, .3, 'dark', .012)
        with at(0, 0, .62, rx=180):
            nozzle(.42, .62, glow='heat')
        # four fins
        for i, t in enumerate((45, 135, 225, 315)):
            with at(rz=t):
                hull([(x, y, z) for x in (-.05, .05) for y, z in ((-.4, .0), (-.4, .75), (-.95, .95), (-1.02, .55))], 'ember' if i % 2 else 'soot', .02, 1)
                hull([(x, y, z) for x in (-.065, .065) for y, z in ((-.86, .84), (-.9, .56), (-1.03, .56), (-.96, .94))], 'hazard', .01)


# ------------------------------------------------------------------ shield
def shield():
    """Sun-baked clay in a steel door frame, its cracks still glowing. The fist holds a bar across its back."""
    with at(GRIP.x, GRIP.y - 1.05, GRIP.z + .15):
        o = [(-1.02, -2.2), (1.02, -2.2), (1.36, -1.8), (1.36, 1.75), (.9, 2.3), (-.9, 2.3), (-1.36, 1.75), (-1.36, -1.8)]
        bend = lambda x: .16 * x * x
        # backing and rim
        slab(o, .16, 'dark', .06, .03, 1, y=.26, trim='gun')
        i = inset2(o, .3)
        for k in range(8):
            j = (k + 1) % 8
            hull([(a, y, b) for a, b in (o[k], o[j], i[j], i[k]) for y in (.24, -.16)] + [((o[k][0] * 1.2 + i[j][0] * .8) / 2, -.24, (o[k][1] * 1.2 + i[j][1] * .8) / 2)], ('soot', 'dark', 'ember', 'soot', 'ember', 'soot', 'ember', 'dark')[k], .03, 1)
        slab(inset2(o, .26), .1, 'chilioil', .01, 0, y=.14)
        # clay: cells of a cracked pan, each a little cushion of its own height
        rnd = random.Random(11)
        pts = [V((rnd.uniform(-1.02, 1.02), rnd.uniform(-1.9, 2.0))) for _ in range(400)]
        seeds_ = []
        for p in pts:
            if all((p - q).length > .56 for q in seeds_):
                seeds_.append(p)
        from curved import clip, tidy
        area_ = inset2(o, .31)
        for a in seeds_:
            cell = [tuple(p) for p in area_]
            for b in seeds_:
                if b is not a and (a - b).length < 1.7:
                    m, d = (a + b) / 2, b - a
                    cell = clip(cell, m, (-d.y, d.x), .022 + .012 * rnd.random()) if len(cell) > 2 else cell
            cell = tidy(cell, .09)
            if len(cell) > 2:
                slab(cell, .2 + rnd.uniform(-.03, .04), 'clay', .035, .012, 0, y=.08)
        # corner clamps and side handles
        for s in (-1, 1):
            for z in (-1.35, 1.3):
                box(s * 1.3, -.06, z, .34, .52, .5, 'gun', .04, 1)
                bolt(s * 1.3, -.33, z + .12, .05)
                bolt(s * 1.3, -.33, z - .12, .05)
            with at(s * 1.24, -.3, 0):
                stripes([(-.1, -.5), (.1, -.5), (.1, .5), (-.1, .5)], .03)
        for z, w in ((2.08, .5), (-2.0, .6)):
            with at(0, -.28, z):
                slot(w, .08)
        handle(.26, arms='dark', plate='ember')


def build():
    rig()
    for name, f in dict(hips=pelvis, torso=torso, head=head, padL=shoulder, armL=upper_arm, foreL=forearm, thighL=thigh, shinL=shin, footL=foot, tailA=tail_a, tailB=tail_b, tailC=tail_c, shield=shield).items():
        with part(name):
            f()
