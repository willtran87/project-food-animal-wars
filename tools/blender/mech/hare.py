"""Ration Hare frame: a rangy courier on long spring legs, patched together from other machines. Dried meat works its limbs, pressed grain and foil shield them. World space, facing -Y, about 10 m to the shoulders' masts.

+X is the mech's left. Limbs are mirrored; the plates on its body do not match, on purpose.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, cyl, greeble, hull, inset2, joint, lathe, loft, loom, node, nozzle, part, piston, rect, shard, slab, strap, stripes, text, tube
from berry import both
from chassis import coil, facet, handle, octa, pipe, socket
from curved import frame, limb, on, plate, sheet
from functools import partial
from sushi import sym
import chassis
from tissue import boot, fibres, fist, ration
import math
import random

VIEWS = {'hero': ((-8.5, -16.5, 1.5), (.1, .2, 5.6), 36), 'side': ((-23, -2, 5), (0, .4, 5.6), 45), 'front': ((0, -23, 4.6), (0, 0, 5.6), 50), 'rear': ((9, 15, 8.5), (0, .5, 6.2), 40), 'chest': ((-2.8, -10, 8), (.1, -.6, 8.1), 42),
         'pad': ((7.5, -7.5, 9), (2.4, -.4, 7.8), 44), 'leg': ((8, -9.5, 3.2), (1.9, -.2, 3.4), 40), 'guard': ((7, -13, 5.6), (3.9, -2.2, 5.6), 42), 'cargo': ((-6, 9, 8.2), (0, .9, 6.6), 45)}
STANCE = {'shield': None, 'hips': (6, 0, -8), 'torso': (6, 0, 12), 'armR': (18, 10, 0), 'foreR': (-16, 0, 0), 'armL': (-22, -14, 0), 'foreL': (-24, 0, 0), 'head': (-6, 0, 6)}
PLANT = {'L': ((2.9, 1.5, .78), 16), 'R': ((-2.5, -1.35, .78), -8)}

WAIST, LEAN = V((0, .1, 6.75)), 10
HIP, KNEE, ANKLE = V((1.02, .1, 6.1)), V((1.95, -1.25, 4.4)), V((2.3, .5, .78))
SHOULDER, ELBOW, WRIST = V((2.02, -.3, 8.55)), V((2.95, -.2, 6.75)), V((3.4, -1.25, 5.35))
FRONT = V((.3, -1, .35))
ARM = (WRIST - ELBOW).normalized()
GRIP = WRIST + ARM * .62
MAST = V((.52, .62, 9.1))
slot, louvre = partial(chassis.slot, mat='beam'), partial(chassis.louvre, mat='butter')


def rig():
    node('root', (0, 0, 0))
    node('hips', (0, .1, 6.1), 'root')
    node('torso', WAIST, 'hips')
    node('head', (0, -.75, 9.05), 'torso')
    for name, p, up in (('pad', (1.95, -.3, 8.75), 'torso'), ('mast', MAST, 'torso'), ('arm', SHOULDER, 'torso'), ('fore', ELBOW, 'arm'), ('thigh', HIP, 'hips'), ('shin', KNEE, 'thigh'), ('foot', ANKLE, 'shin')):
        side = up not in ('torso', 'hips')
        node(name + 'L', p, up + 'L' if side else up)
        node(name + 'R', (-p[0], p[1], p[2]), up + 'R' if side else up, name + 'L')
    node('shield', GRIP, 'foreL')
    S.apart = {**dict.fromkeys(('armL', 'foreL'), (9, 0, 0)), 'shield': (18, 0, 0)}


def belt(pts, w=.09, out=(0, -1, 0), mat='signal', buckle=None):
    """Webbing pulled tight over cargo or armour, with a buckle at the given point along it."""
    strap(pts, w, .028, mat, out, bevel=.004, step=.1)
    if buckle is not None:
        p = V(pts[buckle])
        o = V(out(p) if callable(out) else out).normalized()
        d = (V(pts[min(len(pts) - 1, buckle + 1)]) - V(pts[max(0, buckle - 1)])).normalized()
        with aim(p + o * .02, p + o * .02 + d, up=o):
            box(0, 0, 0, w * 1.5, .06, w * 1.1, 'steel', .008)
            box(0, -.02, 0, w * .9, .06, w * .3, 'gun', .004)


def lash(p, d, r, turns=4, wire=.022, squash=1.):
    """Cord wound tight round a limb."""
    with aim(p, V(p) + V(d)):
        n = turns * 12
        tube([(r * math.cos(math.tau * i / 12) * (1 + .02 * math.sin(i * 1.7)), r * squash * math.sin(math.tau * i / 12), i / n * turns * wire * 2.3) for i in range(n + 1)], wire, 'rope', 6, straight=True)
        for a in (0, .5):
            tube([(r * math.cos(a), r * squash * math.sin(a), 0), (r * 1.12 * math.cos(a), r * squash * 1.12 * math.sin(a), -.08), (r * 1.1 * math.cos(a + .2), r * 1.1 * squash * math.sin(a + .2), -.26)], wire * .9, 'rope', 6)


def crate(x, y, z, w, d, h, mat, seed=0):
    """Ribbed cargo case with corner guards and a latch."""
    with at(x, y, z):
        box(0, 0, 0, w, d, h, mat, .03, 1, trim='gun')
        for s in (-1, 1):
            for t in (-1, 1):
                for u in (-1, 1):
                    box(s * (w / 2 - .04), t * (d / 2 - .04), u * (h / 2 - .04), .13, .13, .13, 'dark', .02)
        n = max(2, round(w / .3))
        for i in range(n):
            q = (i + .5) / n * w - w / 2
            for t in (-1, 1):
                box(q, t * d / 2, 0, .06, .05, h * .7, mat, .012)
        box(0, d / 2 + .02, h * .1, .16, .05, .1, 'steel', .01)
        rect(0, d / 2 + .02, -h * .22, .24, .1, .02, 'signal', .004)


# ------------------------------------------------------------------ body
def pelvis():
    y = .1
    loft([octa(.42, .4, 5.45, .3, y), octa(.7, .55, 5.7, .3, y), octa(.74, .6, 6.25, .3, y), octa(.5, .45, 6.5, .3, y)], 'frame', .03, 1)
    greeble((-.62, -.62, 5.55), (.62, -.4, 6.3), 36, 4, size=(.08, .24))
    cyl(0, y, 6.55, .52, .1, 'gun', bevel=.02, seg=30)
    cyl(0, y, 6.64, .44, .08, 'steel', bevel=.015, seg=30)
    # loin: a long olive wedge, a sand plate bolted over it, one grain block
    with at(0, -.6, 6.0, rx=-8):
        facet(sym([(0, -1.2), (.16, -1.1), (.36, -.2), (.4, .28), (.24, .46), (0, .46)]), 'olive', .16, .06, 2, ((-.26, .26), (.26, .26)))
        facet([(-.24, -.62), (.14, -.7), (.24, .06), (-.2, .14)], 'sand', .07, .03, 0, ((-.14, .04), (.14, -.02), (.06, -.58)), y=-.16)
        with at(0, -.17, .27):
            slot(.24, .06)

    def side():
        hull([(x, yy + y, z) for x, r in ((.6, .42), (.85, .34)) for yy in (-r, r) for z in (6.1 - r, 6.1 + r)], 'dark', .03, 2, trim='gun')
        with aim((.7, y, 6.1), (1.4, y, 6.1), up=(0, 0, 1)):
            lathe([(.4, 0), (.45, .05), (.45, .16), (.36, .2)], 'gun', 28, bevel=.012)
        fibres([(.22, -.3, 6.5), (.5, -.48, 6.2), (.72, -.4, 5.75)], .15, .13, (.4, -1, .1), 3, 8)
        pipe([(.4, .6, 6.4), (.85, .78, 6.15), (1.0, .55, 5.75), (.8, .4, 5.6)], .055)
    both(side)
    with at(1.12, -.02, 6.68, rz=84, rx=-48):  # hip plates: olive on the left, a longer salvaged one on the right
        facet([(-.6, -.24), (.56, -.28), (.76, .08), (.5, .42), (-.5, .4), (-.72, .1)], 'olive', .12, .06, 2, ((-.5, -.1), (.5, -.12), (.4, .26)))
        stripes([(-.3, -.08), (.1, -.08), (.18, .08), (-.22, .08)], .02, y=-.125)
    with at(-1.12, -.02, 6.68, rz=-84, rx=-48):
        facet([(-.8, -.36), (.6, -.3), (.66, .2), (.3, .44), (-.6, .38)], 'salvage', .12, .06, 2, ((-.62, -.22), (.48, -.18), (.24, .3)))
        ration([(-.32, -.14), (.16, -.14), (.16, .18), (-.32, .18)], .09, y=-.11, seed=2)
    # canisters slung low behind the hips
    for s, z, yy, r, m in ((0, 5.45, 1.12, .27, 'olive'), (0, 5.98, 1.3, .3, 'sand')):
        with at(0, yy, z):
            cyl(0, 0, 0, r, 1.7, m, 'x', .03, 26)
            for x in (-.62, 0, .62):
                cyl(x, 0, 0, r * 1.05, .07, 'dark', 'x', .012, 26)
            for x in (-1, 1):
                with at(x * .86, 0, 0, ry=90 * x):
                    lathe([(r * .9, -.06), (r * .8, .03), (r * .5, .07), (r * .2, .07), (r * .18, .13), (0, .13)], 'gun', 22, bevel=.01)
    for x in (-.36, .36):
        belt([(x, .75, 6.35), (x, 1.12, 6.36), (x, 1.62, 6.1), (x, 1.52, 5.6), (x, 1.22, 5.14), (x, .85, 5.3), (x, .6, 5.6)], .1, lambda p: V((0, p[1] - 1.15, p[2] - 5.75)), 'signal', 3)
    for x in (-.8, .8):
        tube([(x, .5, 6.3), (x, .85, 6.36), (x, 1.66, 6.3), (x, 1.68, 5.95), (x, 1.46, 5.3), (x, 1.2, 5.08), (x, .8, 5.15), (x, .5, 5.7)], .04, 'gun', 8)


def torso():
    with at(*WAIST, rx=LEAN):
        # waist: dried meat round a leather boot
        boot((0, 0, -.12), (0, 0, .62), .36, .42, 1, 5)
        for s in (-1, 1):
            fibres([(s * .3, -.28, -.1), (s * .4, -.42, .25), (s * .46, -.5, .7)], .17, .15, (s * .3, -1, 0), 5 + s, 9)
            fibres([(s * .36, .26, -.1), (s * .5, .36, .3), (s * .56, .42, .75)], .17, .15, (s * .5, 1, 0), 8 + s, 9)
            piston((s * .52, 0, -.1), (s * .72, .02, .7), .065)
        loft([octa(.5, .46, .5), octa(.86, .7, .85), octa(1.08, .82, 1.4), octa(1.04, .8, 1.9), octa(.66, .56, 2.2)], 'frame', .03, 1)
        greeble((-.8, -.95, .8), (.8, -.7, 1.7), 50, 8, size=(.08, .26))
        # belly: three blocks of pressed grain under a cord
        for i, (x, z, w, h) in enumerate(((-.26, .88, .46, .3), (.24, .9, .44, .34), (0, .58, .5, .26))):
            with at(x, -.78 + (.14 if i == 2 else 0), z, rx=14):
                ration([(-w / 2, -h / 2), (w / 2, -h / 2 + .02), (w / 2 - .02, h / 2), (-w / 2 + .03, h / 2)], .1, seed=i + 4)
        # breast: a prow in two unlike halves
        for s, m, m2 in ((1, 'olive', 'sand'), (-1, 'sand', 'olive')):
            q = lambda p: [(s * a, y, z) for a, y, z in p]
            hull(q([(.012, -1.32, 1.42), (.012, -1.02, 1.98), (.6, -.98, 1.92), (.78, -1.04, 1.5), (.5, -1.06, 1.12), (.012, -1.12, 1.08), (.6, -.7, 1.7), (.012, -.8, 1.2)]), m, .025, 2)
            hull(q([(.82, -1.0, 1.5), (.66, -.94, 1.94), (1.18, -.62, 1.98), (1.22, -.66, 1.46), (1.0, -.8, 1.2), (.62, -.98, 1.1), (.9, -.5, 1.6)]), m2, .025, 1)
            # work lights
            with at(s * .92, -1.0, 1.72, rz=s * 22, rx=-6):
                box(0, .02, 0, .34, .2, .28, 'dark', .025)
                rect(0, -.09, 0, .24, .18, .03, 'beam', .006)
                for t in (-1, 1):
                    box(t * .14, -.12, 0, .03, .08, .28, 'gun', .006)
        with at(-.3, -1.14, 1.76, rx=-24):
            stripes([(-.16, -.06), (.14, -.06), (.2, .06), (-.1, .06)], .02)
        with at(.36, -1.18, 1.34, rx=12, rz=16):
            text('LH-12', .13)
        ration([(-.2, -.12), (.22, -.14), (.2, .12), (-.18, .13)], .07, x=-.36, y=-1.06, z=1.3, seed=9)
        # collar and neck
        lathe([(.42, 2.1), (.5, 2.16), (.5, 2.26), (.4, 2.32)], 'gun', 28, bevel=.012)

        def side():
            # chest muscle running out to the shoulder
            fibres([(.5, -.72, 1.98), (1.0, -.84, 1.94), (1.45, -.66, 1.9), (1.8, -.36, 1.86)], .24, .2, lambda p: V((.2, -1, .4)), 12, 12)
            fibres([(.7, -.6, 1.05), (1.05, -.55, 1.35), (1.45, -.4, 1.7)], .2, .16, (.6, -1, -.2), 15, 10)
            hull([(x, y, z) for x, r in ((.95, .44), (1.65, .33)) for y in (-r, r) for z in (1.85 - r, 1.85 + r * .8)], 'dark', .035, 2, trim='gun')
            for x, r in ((1.42, .42), (1.62, .39)):
                with at(x, 0, 1.83, ry=90):
                    lathe([(r - .06, -.05), (r, -.04), (r, .04), (r - .06, .05)], 'gun' if x < 1.5 else 'steel', 28, bevel=.01)
            # flank
            shard((1.05, -.1, 1.7), (.62, -.2, .5), (1, -.2, 0), .34, .14, 'olive', .06, .3, .6, bolts=2)
            shard((1.02, .42, 1.8), (.6, .4, .55), (1, .5, 0), .34, .13, 'sand', .06, .3, .6, bolts=2)
            # bottles under the shoulders, their nozzles down
            with at(1.36, -.42, 1.2, rx=-10, ry=-6):
                lathe([(.0, .4), (.12, .38), (.2, .3), (.21, -.28), (.17, -.34)], 'olive', 22, bevel=.01)
                for z in (.16, -.14):
                    lathe([(.215, z - .03), (.23, z - .025), (.23, z + .025), (.215, z + .03)], 'signal' if z > 0 else 'gun', 22)
                with at(0, 0, -.3):
                    nozzle(.17, .3, glow='butter')
            pipe([(1.36, -.42, 1.62), (1.3, -.7, 1.8), (1.05, -.75, 1.9), (.8, -.55, 2.0)], .05)
            pipe([(.45, -.55, 2.1), (.8, -.75, 2.22), (1.2, -.6, 2.2), (1.5, -.2, 2.05)], .05, 'cable')
            loom([(.3, .7, 2.1), (.5, .95, 1.6), (.45, .85, .9), (.25, .4, .4)], .04, 4)
        both(side)
        # power pack, wrapped in ration foil, with a vent on top
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.62, .6, .85), (.7, .62, 2.1), (.5, 1.1, 1.0), (.56, 1.15, 1.95), (.5, .7, 2.3))], 'dark', .04, 2, trim='gun')
        wrap = limb([(.6, .95), (1.4, 1.02), (2.2, .96)], 1.)
        sheet(wrap, [(1.9, .8), (2.7, .74), (4.1, .78), (4.35, 1.3), (4.2, 1.9), (3.1, 2.0), (2.0, 1.86)], .02, 'foil', .1, .05, 3, .08, .06)
        with at(0, .9, 2.32, rx=-78):
            louvre(.6, .34, 4)
        # engines
        for s in (-1, 1):
            with at(s * .82, .72, .95, rx=30, ry=-s * 10):
                hull([(x, y, z) for x in (-.2, .2) for y, z in ((-.2, -.02), (.22, -.02), (.18, .6), (-.2, .64))], 'sand' if s > 0 else 'olive', .03, 1, trim='gun')
                nozzle(.21, .4, glow='butter')
        # the cargo frame: low, so that both shoulders stay free
        for s in (-1, 1):
            for z in (.5, 1.62):
                tube([(s * .5, .9, z + .1), (s * .84, 1.0, z), (s * .86, 1.95, z)], .045, 'gun', 8)
            tube([(s * .86, 1.95, .42), (s * .86, 1.95, 1.72)], .045, 'gun', 8)
            tube([(s * .86, 1.06, .42), (s * .86, 1.06, 1.72)], .045, 'gun', 8)
        for z in (.5, 1.62):
            tube([(-.86, 1.95, z), (.86, 1.95, z)], .045, 'gun', 8)
        crate(-.4, 1.52, .84, .82, .74, .56, 'sand', 1)
        crate(.44, 1.5, .8, .74, .7, .48, 'olive', 2)
        crate(-.08, 1.5, 1.38, 1.3, .66, .42, 'olive', 3)
        crate(.72, 1.5, 1.32, .26, .6, .5, 'signal', 4)
        for x in (-.55, .28):
            belt([(x, 1.0, .5), (x, 1.12, 1.62), (x, 1.5, 1.64), (x, 1.9, 1.6), (x, 1.96, 1.1), (x, 1.94, .54), (x, 1.5, .5)], .1, lambda p: V((0, p[1] - 1.5, p[2] - 1.05)), 'signal', 4)
        with at(-.66, 1.62, 1.72, rz=18):  # a bedroll of fruit leather on top
            cyl(.5, 0, 0, .15, 1.1, 'leather', 'x', .03, 18)
            for x in (.2, .8):
                cyl(x, 0, 0, .165, .05, 'rope', 'x', .01, 18)


def head():
    """A low wedge like a scout car's cab: one long visor, a work light beside it."""
    with at(0, -.78, 9.12, rx=6, s=1.15):
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.24, -.3, -.2), (.3, .34, -.2), (.3, -.26, .04), (.3, .36, .12))], 'dark', .015)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.18, -.62, .06), (.34, -.34, .06), (.37, .1, .08), (.3, .46, .1), (.12, -.4, .22), (.24, -.1, .3), (.22, .36, .3), (.16, -.58, .0))], 'sand', .016, 1)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.09, -.5, .17), (.1, -.1, .315), (.08, .34, .32), (.06, -.46, .12), (.08, .3, .24))], 'olive', .01)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.15, -.55, .02), (.31, -.31, .03), (.15, -.53, -.07), (.3, -.3, -.06), (.2, -.2, 0))], 'beam', .004)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.16, -.62, -.08), (.35, -.34, -.07), (.36, .02, -.06), (.12, -.52, -.24), (.28, -.26, -.27), (.3, .04, -.24))], 'olive', .014)
        for s in (-1, 1):
            hull([(s * a, y, z) for a, y, z in ((.35, -.2, .04), (.43, -.12, .06), (.43, .22, .08), (.36, .36, .06), (.4, -.12, -.16), (.36, .24, -.18), (.34, -.16, -.12))], 'salvage', .012)
            cyl(s * .44, .06, -.02, .08, .05, 'gun', 'x', .008, 14)
        with at(.37, -.2, .22):
            cyl(0, 0, 0, .075, .16, 'dark', 'y', .012, 16)
            cyl(0, -.08, 0, .058, .02, 'beam', 'y', 0, 14)
        for i in range(3):
            box(0, -.5 + i * .02, -.13 - i * .04, .14, .05, .018, 'gap', 0)


def mast():
    """Radar mast: a long swept blade with ribs of antenna wire inside its frame."""
    a = MAST
    joint(a.x, a.y, a.z, .15, .3, 'x', 'gun')
    b = a + V((.42, 1.0, 2.75))
    with aim(a, b, up=(.25, -1, .3)):
        L = (b - a).length
        lathe([(.11, 0), (.13, .1), (.12, .4), (.08, .5)], 'dark', 16, bevel=.01)
        w = lambda u: .2 * math.sin(math.pi * min(1, .16 + u * .84)) ** .7 + .015
        o = [(-w(u), .3 + (L - .3) * u) for u in (0, .15, .35, .6, .85, 1)]
        o = o + [(-x, z) for x, z in reversed(o)]
        i = inset2(o, .045)
        n = len(o)
        for k in range(n):  # rim
            j = (k + 1) % n
            hull([(x, y, z) for x, z in (o[k], o[j], i[j], i[k]) for y in (.05, -.05)], 'olive' if k not in (4, 5, 6) else 'signal', .01)
        slab(i, .02, 'foil', .004, 0, y=.02)
        for k in range(14):
            u = .05 + k / 15
            box(0, -.025, .3 + (L - .3) * u, max(.03, w(u) * 2 - .06), .025, .022, 'gun', 0)
        box(0, -.05, .3 + (L - .3) * .45, .035, .05, (L - .3) * .84, 'gun', .008)
        for z in (1.1, 1.9):
            box(0, -.06, z, .14, .08, .1, 'sand', .015)
            rect(0, -.105, z, .07, .035, .02, 'butter', 0)
    piston((a.x, a.y + .4, a.z + .05), tuple(a.lerp(b, .3)), .045)


# ------------------------------------------------------------------ arms
def shoulder():
    joint(1.95, -.3, 8.55, .36, .5, 'x', 'gun')
    c = V((2.12, -.3, 8.9))
    with at(*c, ry=8):
        hull([(sx * a + .06, sy * b, z) for sx in (-1, 1) for sy in (-1, 1) for a, b, z in ((.42, .56, -.2), (.5, .46, -.22), (.5, .62, .12), (.58, .5, .1), (.4, .5, .32), (.46, .4, .32))], 'olive', .03, 2, trim='gun')
        with at(.06, 0, .32):
            socket(.32)
        # skirt: a sand plate outside, a grain block tied to the front
        with at(.66, 0, -.18, rz=90, rx=10):
            facet([(-.6, -.42), (.5, -.52), (.64, .1), (.5, .34), (-.5, .34), (-.68, .06)], 'sand', .1, .05, 2, ((-.48, -.26), (.4, -.36), (.44, .2), (-.42, .2)))
            stripes([(-.32, -.1), (.06, -.1), (.14, .06), (-.24, .06)], .02, y=-.105)
        with at(.02, -.62, -.2, rx=-8):
            ration([(-.36, -.24), (.34, -.2), (.36, .2), (-.34, .22)], .12, seed=21)
        belt([(-.24, -.56, .3), (-.24, -.72, .06), (-.24, -.8, -.2), (-.24, -.68, -.46), (-.24, -.4, -.5)], .08, lambda p: V((0, -1, .2)), 'signal', 2)
    fibres([(1.72, -.66, 8.5), (2.1, -.82, 8.25), (2.4, -.7, 7.85), (2.5, -.45, 7.5)], .24, .18, (.4, -1, .1), 41, 11)
    fibres([(1.72, .1, 8.45), (2.12, .24, 8.2), (2.42, .15, 7.8), (2.52, -.05, 7.5)], .24, .18, (.4, 1, .1), 44, 11)


def upper_arm():
    a, b = SHOULDER, ELBOW
    with aim(a, b, up=(.3, -1, 0)):
        L = (b - a).length
        lathe([(.24, 0), (.2, .2), (.17, L * .5), (.2, L - .15)], 'gun', 20, bevel=.01)
        fibres([(0, -.12, .28), (0, -.24, .75), (0, -.2, 1.35), (0, -.08, L - .08)], .27, .19, (0, -1, 0), 51, 12, frayed=2)
        fibres([(0, .1, .28), (0, .22, .75), (0, .2, 1.35), (0, .08, L - .08)], .26, .18, (0, 1, 0), 55, 11)
        lash((0, 0, .5), (0, 0, 1), .37, 4)
        lash((0, 0, L - .5), (0, 0, 1), .31, 5)
        s = limb([(0, .38), (.6, .42), (1.3, .38), (L, .3)], .4)
        plate(s, [(.24, .36), (.78, .26), (1.06, .6), (1.0, 1.5), (.66, 1.74), (.3, 1.4)], .1, 'olive', .1, .045, .12, seams=(((.65, 1.0), (1, .2)),), bolts=.026)
        with on(s, -.08, .98, .12, 6):
            ration([(-.17, -.3), (.17, -.28), (.16, .28), (-.16, .3)], .09, seed=33)
        plate(s, [(-.34, .5), (-.86, .42), (-1.0, .95), (-.8, 1.4), (-.38, 1.3)], .08, 'salvage', .08, .035, .12, bolts=.024)
        piston((-.34, .08, .3), (-.27, .06, L - .08), .055)
    boot(V(ELBOW) + (V(SHOULDER) - V(ELBOW)).normalized() * .42, ELBOW, .26, .3, 3, 3)
    joint(ELBOW.x, ELBOW.y, ELBOW.z, .28, .7, 'x')
    pipe([(2.25, -.75, 8.35), (2.85, -.95, 7.9), (3.2, -.75, 7.3), (3.1, -.45, 6.85)], .05, 'cable')


def forearm():
    a, b = ELBOW, WRIST
    with aim(a, b, up=FRONT):
        L = (b - a).length
        lathe([(.22, .1), (.27, .3), (.25, L - .4), (.19, L - .05)], 'dark', 22, bevel=.012)
        greeble((-.28, -.28, .35), (.28, .28, L - .25), 40, 33, size=(.07, .22))
        fibres([(0, .14, .1), (0, .28, .55), (0, .25, 1.1), (0, .12, L - .12)], .26, .18, (0, 1, 0), 61, 11)
        s = limb([(-.4, .34), (.3, .42), (.9, .4), (L, .3)], .42, keel=1.15)
        plate(s, [(-.42, -.24), (.4, -.3), (.48, .5), (.36, 1.0), (-.38, 1.04), (-.5, .4)], .11, 'olive', .1, .05, .12, seams=(((0, .35), (1, .12)),), bolts=.028)
        plate(s, [(-.36, 1.1), (.34, 1.06), (.28, L - .04), (-.26, L - .02)], .09, 'sand', .08, .04, .12, bolts=.024)
        plate(s, [(.56, .1), (1.0, .14), (1.1, .8), (.92, 1.3), (.6, 1.24), (.54, .7)], .09, 'salvage', .08, .04, .12, bolts=.024)
        with on(s, -.72, .72, .08, -8):
            ration([(-.16, -.34), (.16, -.32), (.14, .3), (-.15, .33)], .09, seed=35)
        with on(s, .0, .74, .215):
            stripes([(-.2, -.07), (.16, -.07), (.22, .07), (-.14, .07)], .018)
        with on(s, 0, .12, .23):
            slot(.24, .06)
        lash((0, 0, L - .3), (0, 0, 1), .36, 4)
        coil((.36, .24, .3), (.3, .18, L - .2), .07, .018, 9)
        joint(0, 0, L - .04, .2, .5, 'x', 'gun')
        fist(L, 'sand', 'steel')


# ------------------------------------------------------------------ legs
def thigh():
    with aim(HIP, KNEE, up=(.1, -1, .7)):
        L = (KNEE - HIP).length
        joint(0, 0, 0, .38, .66, 'x', 'gun')
        lathe([(.24, .2), (.22, .5), (.2, L - .5), (.27, L - .3), (.27, L)], 'dark', 22, bevel=.012)
        greeble((-.24, -.2, .4), (.24, .3, L - .5), 36, 41, size=(.08, .24))
        fibres([(0, -.16, .2), (0, -.36, .8), (0, -.33, 1.5), (0, -.14, L - .1)], .42, .28, (0, -1, 0), 71, 15, frayed=2)
        fibres([(.06, .18, .15), (.08, .42, .7), (.05, .38, 1.35), (0, .16, L - .12)], .4, .26, (0, 1, 0), 75, 14)
        for m in (-1, 1):
            fibres([(m * .28, .02, .25), (m * .42, .04, .85), (m * .34, .02, 1.6), (m * .2, 0, L - .2)], .2, .17, (m, 0, 0), 78 + m, 9)
        s = limb([(-.4, .46), (.3, .6), (1.1, .64), (1.8, .5), (L, .38)], .56)
        # armour: a hip plate, an outer plate, and grain blocks belted to the front
        plate(s, [(-.42, -.28), (.46, -.32), (.66, .16), (.5, .6), (-.44, .56), (-.6, .14)], .12, 'olive', .09, .055, .13, seams=(((.05, 0), (.12, 1)),), bolts=.03)
        for i, (u, v, w, h) in enumerate(((-.2, .92, .4, .5), (.24, .94, .4, .54), (0, 1.52, .46, .46))):
            with on(s, u, v, .06, (-3, 4, 1)[i]):
                ration([(-w / 2, -h / 2), (w / 2, -h / 2 + .03), (w / 2 - .03, h / 2), (-w / 2 + .02, h / 2 - .02)], .12, seed=81 + i)
        plate(s, [(.72, .0), (1.32, .04), (1.46, .8), (1.2, 1.6), (.86, 1.74), (.72, 1.0)], .11, 'sand', .13, .05, .13, seams=(((1.05, .85), (1, -.2)),), bolts=.03)
        with on(s, 1.08, .42, .245, 6):
            stripes([(-.2, -.08), (.14, -.08), (.22, .08), (-.12, .08)], .02)
        sheet(s, [(-.7, .2), (-1.3, .3), (-1.4, .95), (-1.15, 1.5), (-.76, 1.3)], .02, 'foil', .03, .05, 5, .08, .05)
        plate(s, [(1.62, .5), (1.92, .4), (1.92, 1.4), (1.66, 1.5)], .1, 'olive', .1, .04, .12, bolts=.026)
        for v, m in ((.98, 'signal'), (1.52, 'leather')):  # belts holding the grain blocks down
            belt([V(s(u, v)) + V(frame(s, u, v)[3]) * k for u, k in ((-.74, .02), (-.5, .14), (-.25, .205), (0, .21), (.25, .205), (.5, .16), (.74, .06))], .09, lambda p: V((p[0], p[1], 0)), m, 3)
        lash((0, 0, L - .42), (0, 0, 1), .4, 5)
        piston((-.26, .4, .3), (-.2, .3, L - .1), .07)
        pipe([(.28, -.3, .1), (.66, -.2, .5), (.62, -.05, 1.3), (.3, 0, L - .2)], .055, 'cable')
    boot(V(KNEE) + (V(HIP) - V(KNEE)).normalized() * .4, KNEE, .31, .35, 7, 3)


def shin():
    with aim(KNEE, ANKLE, up=(.1, -1, -.4)):
        L = (ANKLE - KNEE).length
        joint(0, 0, 0, .38, .84, 'x')
        # upper housing with the calf, then an open frame around the great spring
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.24, -.22, .2), (.3, .26, .2), (.34, -.26, .8), (.34, .32, .8), (.26, -.22, 1.35), (.26, .24, 1.35))], 'dark', .03, 2, trim='gun')
        greeble((-.3, .1, .4), (.3, .34, 1.2), 26, 51, size=(.08, .22))
        fibres([(0, .2, .1), (0, .44, .55), (0, .4, 1.1), (0, .18, 1.75)], .3, .22, (0, 1, 0), 81, 12, ends=(.45, .2))
        coil((0, .04, 1.4), (0, .02, L - .52), .24, .062, 6.5)
        cyl(0, .03, (1.4 + L - .5) / 2, .11, L - 1.8, 'chrome', bevel=.01, seg=18)
        for m in (-1, 1):
            hull([(m * a, y, z) for z, a0, h in ((1.2, .3, .16), (2.2, .34, .13), (L - .45, .27, .13)) for a in (a0, a0 + .1) for y in (-h, h)], 'olive', .02, 1, trim='gun')
            for z in (1.45, 2.1, L - .7):
                with at(m * .43, 0, z, rz=90 * m):
                    bolt(0, 0, 0, .04)
            piston((m * .2, .34, 1.0), (m * .14, .26, L - .15), .05)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.36, -.2, L - .55), (.36, .2, L - .55), (.28, -.18, L - .1), (.28, .18, L - .1))], 'dark', .03, 1, trim='gun')
        # knee shield, tall and square-cut, and a lower guard
        s = limb([(-.8, .32), (0, .48), (.8, .5), (1.5, .44), (L, .34)], .48, keel=1.2)
        plate(s, [(-.3, -.82), (.3, -.82), (.48, -.2), (.46, .5), (.24, .78), (-.24, .78), (-.46, .5), (-.48, -.2)], .14, 'sand', .16, .055, .12, seams=(((0, -.12), (1, 0)),), bolts=.032)
        plate(s, [(-.18, -.62), (.18, -.62), (.24, -.24), (-.24, -.24)], .06, 'olive', .3, .03, .1)
        with on(s, 0, .3, .315):
            stripes([(-.2, -.09), (.14, -.09), (.2, .09), (-.14, .09)], .02)
        plate(s, [(-.36, .86), (.36, .86), (.4, 1.3), (.22, 1.9), (-.22, 1.9), (-.4, 1.3)], .11, 'olive', .14, .045, .12, seams=(((0, 1.3), (1, .15)),), bolts=.028)
        plate(s, [(-.22, L - .95), (.22, L - .95), (.28, L - .6), (.2, L - .16), (-.2, L - .16), (-.28, L - .6)], .1, 'sand', .06, .04, .12, bolts=.026)
        lash((0, 0, 1.32), (0, 0, 1), .4, 3)
        pipe([(-.3, .14, .0), (-.56, .2, .6), (-.44, .16, 1.5), (-.3, .1, 2.1)], .05, 'cable')


def foot():
    a = ANKLE
    with at(a.x, a.y, 0, rz=6):
        joint(0, 0, a.z, .27, .64, 'x')
        hull([(sx * w, y, z) for sx in (-1, 1) for w, y, z in ((.2, -.24, .8), (.2, .24, .8), (.36, -.55, .34), (.36, .5, .34), (.36, -.5, .22), (.36, .5, .22))], 'dark', .03, 2, trim='gun')
        with at(s=1.2):
            # one long sprung sole in two pieces, turned up at the toe
            hull([(sx * w, y, z) for sx in (-1, 1) for w, y, z in ((.36, .72, 0), (.4, -1.1, 0), (.34, .8, .16), (.38, -1.1, .24), (.3, .4, .34), (.32, -.7, .36))], 'olive', .03, 2, trim='gun')
            hull([(sx * w, y, z) for sx in (-1, 1) for w, y, z in ((.39, -1.14, .0), (.36, -1.9, .04), (.2, -2.12, .14), (.37, -1.14, .22), (.32, -1.8, .22), (.18, -2.06, .22))], 'sand', .03, 1, trim='gun')
            cyl(0, -1.12, .16, .1, .84, 'steel', 'x', .012, 16)
            for i in range(8):
                box(0, .55 - i * .2, .012, .84, .07, .05, 'rubber', .01)
            for i in range(3):
                box(0, -1.3 - i * .2, .02, .76 - i * .08, .07, .05, 'rubber', .01)
        # leaf spring from the heel to the instep, piston, plates on top
        for i in range(3):
            strap([(0, .95 - i * .12, .2 + i * .05), (0, .7 - i * .06, .46 + i * .05), (0, .28, .66 + i * .045)], .3 - i * .05, .035, 'steel', (0, .6, 1), bevel=.006)
        for m in (-1, 1):
            piston((m * .2, -.2, .72), (m * .24, -.92, .3), .055)
            with at(m * .4, -.3, .2, rz=90 * m):
                facet([(-.55, -.12), (.5, -.12), (.42, .14), (-.4, .16)], 'salvage' if m > 0 else 'olive', .05, .03, 0, ((-.42, 0), (.38, 0)))
        with at(0, -.92, .42, rx=-76):
            facet([(-.28, -.3), (.28, -.3), (.24, .34), (-.24, .34)], 'sand', .08, .04, 1, ((-.18, -.2), (.18, -.2), (0, .24)))
        with at(0, -1.84, .27, rx=-84):
            stripes([(-.26, -.12), (.18, -.12), (.26, .12), (-.18, .12)], .02)
        ration([(-.2, -.12), (.2, -.12), (.17, .12), (-.17, .12)], .08, y=-.3, z=.56, seed=95)
        # booster behind the ankle
        with at(0, .44, .78, rx=16):
            lathe([(.12, .24), (.19, .16), (.2, -.04), (.16, -.1)], 'olive', 20, bevel=.01)
            nozzle(.17, .3, glow='butter')
        hull([(x, y, z) for x in (-.1, .1) for y, z in ((.1, .9), (.1, .7), (.44, .96), (.44, .78))], 'dark', .015)


# ------------------------------------------------------------------ shield
def shield():
    """A hatch cover patched with whatever was at hand, cord and belts holding it together."""
    with at(GRIP.x, GRIP.y - 1.05, GRIP.z + .15):
        o = [(-.95, -2.15), (.8, -2.25), (1.3, -1.7), (1.36, 1.6), (.95, 2.2), (-.7, 2.3), (-1.34, 1.7), (-1.3, -1.75)]
        slab(o, .16, 'dark', .06, .03, 1, y=.26, trim='gun')
        # four panels that never belonged together
        facet([(-1.2, .28), (-.02, .42), (-.04, 2.12), (-.68, 2.14), (-1.22, 1.62)], 'olive', .2, .06, 2, ((-1.02, .44), (-.18, .56), (-.2, 1.94), (-1.04, 1.54)), y=.08)
        facet([(.06, .3), (1.26, .1), (1.26, 1.56), (.9, 2.08), (.06, 2.12)], 'sand', .24, .06, 2, ((.22, .46), (1.1, .3), (1.1, 1.46), (.22, 1.94)), y=.08)
        facet([(-1.2, .16), (.2, .3), (.42, -1.0), (-.1, -2.06), (-.9, -2.02), (-1.18, -1.68)], 'salvage', .22, .06, 2, ((-1.02, .02), (.06, .14), (-.2, -1.88), (-1.02, -1.6)), y=.08)
        facet([(.34, .16), (1.24, -.02), (1.18, -1.64), (.76, -2.12), (.02, -2.06), (.52, -1.0)], 'signal', .18, .05, 1, ((.48, .04), (1.08, -.12), (1.04, -1.56), (.2, -1.96)), y=.08)
        # grain blocks and a foil patch
        for i, (x, z, w, h) in enumerate(((-.76, -.5, .56, .44), (-.18, -.44, .5, .46), (-.7, -1.02, .5, .46), (-.14, -.98, .5, .46))):
            ration([(x - w / 2, z - h / 2), (x + w / 2, z - h / 2 + .03), (x + w / 2 - .03, z + h / 2), (x - w / 2 + .02, z + h / 2)], .12, y=-.13, seed=101 + i)
        flat = lambda u, v: V((u, -.17, v))
        sheet(flat, [(.3, .66), (.98, .6), (1.04, 1.3), (.36, 1.42)], .02, 'foil', .0, .05, 7, .08, .05)
        for a, b in ((.36, .74), (.92, .68), (.96, 1.22), (.42, 1.34)):
            bolt(a, -.2, b, .035)
        stripes([(-1.05, .72), (-.45, .8), (-.25, 1.06), (-.85, .98)], .02, y=-.125)
        with at(-.62, -.126, 1.5):
            text('FRAGILE', .17)
        with at(.86, -.105, -.8):
            text('12', .5)
        # rim, buffers and the lashings across the joins
        for z, w in ((2.18, 1.5), (-2.18, 1.6)):
            box(0, .1, z, w, .3, .16, 'gun', .03)
        for s in (-1, 1):
            for z in (-1.1, .1, 1.2):
                box(s * 1.32, .08, z, .16, .38, .5, 'rubber', .04)
                bolt(s * 1.32, -.12, z, .045)
        for z in (1.72, -1.5):
            belt([(-1.38, .2, z), (-1.32, -.12, z), (-.6, -.19, z), (0, -.2, z), (.6, -.19, z), (1.3, -.14, z), (1.38, .2, z)], .12, lambda p: V((p[0] * .2, -1, 0)), 'leather', 4)
        for i in range(6):
            z = .62 + i * .24
            tube([(-.16, -.13, z), (0, -.2, z + .06), (.2, -.17, z + .12)], .024, 'rope', 6)
            tube([(.2, -.17, z), (0, -.21, z + .06), (-.16, -.13, z + .12)], .024, 'rope', 6)
        handle(.26, arms='dark', plate='olive')


def build():
    rig()
    for name, f in dict(hips=pelvis, torso=torso, head=head, padL=shoulder, mastL=mast, armL=upper_arm, foreL=forearm, thighL=thigh, shinL=shin, footL=foot, shield=shield).items():
        with part(name):
            f()
