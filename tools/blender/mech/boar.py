"""Truffle Boar frame: a fortress on tank tracks behind a tusked plough. Black truffle works its shoulders, gills cool it, and tanks of rot ferment on its back. World space, facing -Y, about 9.5 m tall.

+X is the mech's left. The hull stays on the ground (node base); everything above the turret ring hangs from the hips.
The tracks are one link, repeated along LOOP: here as copies for the pictures, in the game by the renderer, so that they can run.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, cyl, greeble, hull, inset2, joint, lathe, loft, loom, node, nozzle, part, piston, rect, shard, slab, strap, stripes, text, tube
from berry import both
from chassis import facet, handle, octa, pipe, socket
from curved import ball, limb, on, plate
from functools import partial
from organic import blob, taper
from sushi import sym
import chassis
from tissue import cushion, fist, flesh, gills, lump, threads
import math
import random

VIEWS = {'hero': ((-9.5, -15.5, 1.9), (.1, -.3, 4.5), 35), 'side': ((-24, -2, 5), (0, -.2, 4.7), 45), 'front': ((0, -23, 4.2), (0, 0, 4.7), 48), 'rear': ((9.5, 14, 8.5), (0, .5, 4.7), 40), 'chest': ((-3, -10.5, 6.6), (.1, -.8, 5.8), 40),
         'pad': ((8.5, -7.5, 8), (2.9, -.3, 6), 42), 'track': ((9.5, -8.5, 3.6), (1.9, -.6, 1.5), 40), 'guard': ((8, -13, 5), (4.4, -2.4, 4.2), 42), 'tanks': ((-5.5, 9, 10.2), (0, .9, 7), 42)}
STANCE = {'shield': None, 'torso': (0, 0, 9), 'armR': (10, 16, 0), 'foreR': (-14, 0, -10), 'armL': (8, -26, 0), 'foreL': (-26, -6, 0), 'head': (0, 0, -6)}

RING, WAIST, LEAN = V((0, .45, 2.55)), V((0, .45, 3.05)), 13
SHOULDER, ELBOW, WRIST = V((2.95, -.35, 6.25)), V((3.95, -.15, 4.6)), V((4.3, -1.5, 3.55))
FRONT = V((.25, -1, .5))
ARM, BIG = (WRIST - ELBOW).normalized(), 1.28  # size of the hands
GRIP = WRIST + ARM * .62 * BIG
DROP = .6  # how far the body, drawn upright, sinks into its hull
TRACK, LINKS = 2.15, 48  # middle of the left track, and how many links it has
AXLES = [-1.55 + i * .925 for i in range(5)]  # the road wheels
LOOP = ((-2.3, 1.12, .55), (-1.55, .5, .42), (2.15, .5, .42), (3.0, 1.05, .6))  # wheels the track runs round: y, z, radius
slot, louvre = partial(chassis.slot, mat='lamp'), partial(chassis.louvre, mat='spore')


def belt_path(t):
    """Point (y, z) and direction on the track, t from 0 to 1 all the way round. The same sum as in src/mech/belt.js."""
    n, legs, total = len(LOOP), [], 0
    tang = []
    for i in range(n):  # outer tangent from wheel i to the next
        (y0, z0, r0), (y1, z1, r1) = LOOP[i], LOOP[(i + 1) % n]
        d, a = math.hypot(y1 - y0, z1 - z0), math.atan2(z1 - z0, y1 - y0)
        tang.append(a - math.pi / 2 + math.asin((r0 - r1) / d))
    for i in range(n):
        (y0, z0, r0), (y1, z1, r1) = LOOP[i], LOOP[(i + 1) % n]
        a, b = tang[i], tang[(i + 1) % n]
        p, q = V((y0 + r0 * math.cos(a), z0 + r0 * math.sin(a))), V((y1 + r1 * math.cos(a), z1 + r1 * math.sin(a)))
        turn = (b - a) % math.tau
        legs.append(('line', p, q, (q - p).length))
        legs.append(('arc', V((y1, z1)), (r1, a, turn), r1 * turn))
    total = sum(k[3] for k in legs)
    s = (t % 1) * total
    for kind, a, b, L in legs:
        if s <= L:
            if kind == 'line':
                return a.lerp(b, s / L), (b - a).normalized()
            r, a0, turn = b
            e = a0 + turn * s / L
            return a + V((math.cos(e), math.sin(e))) * r, V((-math.sin(e), math.cos(e)))
        s -= L


def rig():
    node('root', (0, 0, 0))
    node('base', (0, 0, 0), 'root')
    node('plough', (0, -2.2, .95), 'base')
    node('hips', RING, 'root')
    low = lambda p: (p[0], p[1], p[2] - DROP)
    node('torso', low(WAIST), 'hips')
    node('head', low((0, -1.75, 7.0)), 'torso')
    for name, p, up in (('pad', (2.75, -.35, 6.7), 'torso'), ('arm', SHOULDER, 'torso'), ('fore', ELBOW, 'arm')):
        p = low(p)
        node(name + 'L', p, up + 'L' if up == 'arm' else up)
        node(name + 'R', (-p[0], p[1], p[2]), up + 'R' if up == 'arm' else up, name + 'L')
    node('shield', low(GRIP), 'foreL')
    S.apart = {**dict.fromkeys(('armL', 'foreL'), (9, 0, 0)), 'shield': (18, 0, 0), 'link': (0, -20, 0), 'wheel': (0, -24, 0), 'plough': (0, -9, 0)}
    for s in (1, -1):
        for i, y in enumerate(AXLES):
            first = s > 0 and i == 0
            node('wheel' if first else 'copyW%s%d' % ('L' if s > 0 else 'R', i), (TRACK * s, y, .5), 'base', None if first else 'wheel', (s, 1, 1))
        for i in range(LINKS):
            (y, z), d = belt_path(i / LINKS)
            name = 'link' if s > 0 and i == 0 else 'copy%s%d' % ('L' if s > 0 else 'R', i)
            e = node(name, (TRACK * s, y, z), 'base', None if name == 'link' else 'link', (1, 1, 1))
            e.rotation_euler = (math.atan2(d.y, d.x), 0, 0)


def wheel():
    y, z, r = AXLES[0], .5, .38
    with at(TRACK, y, z, ry=90):
        lathe([(r * .9, -.42), (r, -.38), (r, -.12), (r * .55, -.08), (r * .55, .08), (r, .12), (r, .38), (r * .9, .42)], 'iron', 26, bevel=.015)
        lathe([(r * .7, .4), (r * .62, .46), (r * .3, .46), (r * .26, .54), (0, .54)], 'umber', 22, bevel=.01)
        for i in range(6):
            a = math.tau * i / 6
            with at(r * .48 * math.cos(a), r * .48 * math.sin(a), .47, rx=-90):
                bolt(0, 0, 0, .035)


def link():
    """One shoe of the track, lying flat: its path runs along Y, -Z is the outside when it lies on the ground."""
    y, z = belt_path(0)[0]
    with at(TRACK, y, z):
        box(0, 0, -.03, 1.16, .29, .1, 'gun', .02)
        hull([(x, q, h) for x in (-.55, .55) for q, h in ((-.07, -.07), (.07, -.07), (-.035, -.17), (.035, -.17))], 'iron', .012)
        for s in (-1, 1):
            box(s * .46, 0, .03, .16, .34, .08, 'iron', .015)
            hull([(s * .1 + x, q, h) for x in (-.04, .04) for q, h in ((-.08, .02), (.08, .02), (-.03, .15), (.03, .15))], 'gun', .01)
            cyl(s * .59, .0, -.02, .05, .05, 'steel', 'x', .008, 10)


# ------------------------------------------------------------------ hull
def base():
    # tub between the tracks
    loft([octa(1.3, 2.5, .55, .3, .35), octa(1.5, 2.95, 1.0, .3, .35), octa(1.5, 2.9, 1.9, .3, .35), octa(1.35, 2.3, 2.3, .4, .45)], 'iron', .04, 2, trim='gun')
    greeble((-1.3, -2.6, .9), (1.3, -2.3, 2.0), 40, 3, size=(.12, .4))
    greeble((-1.2, 3.0, .9), (1.2, 3.3, 1.9), 34, 4, size=(.12, .36))
    # turret ring
    with at(RING.x, RING.y, 0):
        lathe([(1.2, 2.2), (1.42, 2.26), (1.46, 2.4), (1.36, 2.5), (1.1, 2.5)], 'gun', 44, bevel=.02)
        for i in range(0 if S.lite else 24):
            a = math.tau * i / 24
            with at(1.41 * math.cos(a), 1.41 * math.sin(a), 2.44, rx=-70, rz=math.degrees(a) + 90):
                bolt(0, 0, 0, .045)

    def side():
        # idler and sprocket; the road wheels between them are a part of their own
        x = TRACK
        for y, z, r in ((-2.3, 1.12, .5), (3.0, 1.05, .55)):
            with at(x, y, z, ry=90):
                lathe([(r * .9, -.42), (r, -.38), (r, -.12), (r * .55, -.08), (r * .55, .08), (r, .12), (r, .38), (r * .9, .42)], 'gun', 26, bevel=.015)
                lathe([(r * .7, .4), (r * .62, .46), (r * .3, .46), (r * .26, .54), (0, .54)], 'umber', 22, bevel=.01)
                for i in range(6):
                    a = math.tau * i / 6
                    with at(r * .48 * math.cos(a), r * .48 * math.sin(a), .47, rx=-90):
                        bolt(0, 0, 0, .035)
        for y in (-.9, .4, 1.7):
            cyl(x, y, 1.42, .16, .8, 'gun', 'x', .02, 16)
        box(x, .35, .95, .5, 4.6, .4, 'frame', .04, 1)
        # mudguard over the track, in steps, with tools and moss on it
        for y0, y1, z0, z1, m in ((-2.95, -1.9, 1.72, 2.02, 'umber'), (-1.86, -.35, 2.02, 2.06, 'iron'), (-.31, 1.35, 2.06, 2.06, 'umber'), (1.39, 2.7, 2.06, 1.96, 'iron'), (2.74, 3.7, 1.94, 1.62, 'umber')):
            hull([(xx, y, z + h) for xx in (1.42, 2.84) for y, z in ((y0, z0), (y1, z1)) for h in (0, .12)], m, .025, 2, trim='gun')
        # side skirts that leave the wheels open below
        for i, (y0, y1, low) in enumerate(((-2.1, -.9, 1.15), (-.84, .5, 1.0), (.56, 1.9, 1.05), (1.96, 3.0, 1.2))):
            with at(2.86, 0, 0, rz=90):
                facet([(y0 + .02, low + .08), (y0 + .2, low), (y1 - .2, low), (y1 - .02, low + .08), (y1 - .02, 2.0), (y0 + .02, 2.0)], ('iron', 'umber', 'iron', 'umber')[i], .1, .05, 2, ((y0 + .16, 1.88), (y1 - .16, 1.88), (y0 + .3, low + .14), (y1 - .3, low + .14)))
                if i in (0, 2):
                    stripes([(y0 + .25, 1.5), (y0 + .75, 1.5), (y0 + .87, 1.7), (y0 + .37, 1.7)], .02, y=-.105)
        with at(2.5, .5, 2.2):
            for q in (0, .22):
                cyl(q - .2, 0, .02, .07, 1.7, 'gun', 'y', .012, 12)
            box(-.1, -.5, 0, .5, .08, .22, 'dark', .015)
            box(-.1, .5, 0, .5, .08, .22, 'dark', .015)
        cushion((2.2, 2.0, 2.18), (.42, .5, .16), 6, 16)
        cushion((1.75, -1.2, 2.2), (.28, .5, .14), 7, 12)
        cushion((2.75, 3.3, 1.75), (.2, .3, .12), 8, 8)
        # exhausts and boosters at the back
        with at(.75, 3.22, 1.72, rx=-62):
            lathe([(.24, -.4), (.3, -.3), (.3, .1), (.24, .2)], 'umber', 24, bevel=.012)
            with at(0, 0, .18, rx=180):
                nozzle(.27, .42, glow='spore')
        for y in (-.9, 1.7):  # lift jets under the tub, for a jump
            with at(.7, y, .62):
                nozzle(.3, .38, glow='spore')
        pipe([(1.3, -2.2, 1.7), (1.5, -2.55, 1.5), (1.2, -2.75, 1.2), (.9, -2.6, 1.1)], .07)
    both(side)
    # glacis: two sloped plates with a lit slot
    with at(0, -2.5, 1.75, rx=-38):
        facet(sym([(0, -.5), (.9, -.46), (1.3, -.1), (1.2, .4), (0, .44)]), 'umber', .14, .06, 2, ((-1.0, .24), (1.0, .24), (-.8, -.32), (.8, -.32)))
        with at(0, -.16, .1):
            slot(.7, .08)
        threads([(-.9, -.17, .3), (-.6, -.2, .0), (-.7, -.18, -.4)], 4, .07, .022, 3)


def plough():
    """Toothed blade on two hydraulic arms, a ram tusk on either side."""
    # the blade: a trough curved from top to bottom
    prof = [(-3.25, 2.05), (-3.42, 1.7), (-3.46, 1.25), (-3.4, .8), (-3.52, .42), (-3.72, .16)]
    for i, (x0, x1, m) in enumerate(((-2.5, -1.53, 'umber'), (-1.5, -.52, 'iron'), (-.49, .49, 'umber'), (.52, 1.5, 'iron'), (1.53, 2.5, 'umber'))):
        k = lambda x: .1 * (x / 2.5) ** 2 * -4
        for (y0, z0), (y1, z1) in zip(prof, prof[1:]):
            hull([(x, y - k(x) + d, z) for x in (x0, x1) for y, z in ((y0, z0), (y1, z1)) for d in (0, .14)], m, .012, 1)
    for x in (-2.02, -1.0, 0, 1.0, 2.02):
        k = .4 * (x / 2.5) ** 2
        hull([(x + a, y + k, z) for a in (-.07, .07) for y, z in ((-3.36, 1.95), (-3.56, 1.25), (-3.5, .8), (-3.2, 1.9), (-3.3, .8))], 'gun', .02)
        for z in (1.7, 1.05):
            with at(x, -3.55 + k, z):
                bolt(0, 0, 0, .05)
    # teeth
    for i in range(9):
        x = (i - 4) * .59
        k = .4 * (x / 2.5) ** 2
        hull([(x + a * w, y + k, z) for w, y, z in ((.2, -3.5, .5), (.2, -3.3, .34), (.17, -3.86, .22), (.17, -3.62, .04), (.05, -4.22, .02), (.05, -4.18, .1)) for a in (-1, 1)], 'gun' if i % 2 else 'steel', .02)
        with at(x, -3.68 + k, .36, rx=-34):
            bolt(0, 0, 0, .045)
    stripes([(-.36, -.1), (.24, -.1), (.36, .1), (-.24, .1)], .03, y=-3.5, z=1.9)
    box(0, -3.1, 1.5, 4.3, .3, .22, 'dark', .03, 1)

    def side():
        piston((.95, -2.3, 1.75), (1.05, -3.14, 1.62), .13)
        hull([(x, y, z) for x in (.85, 1.2) for y, z in ((-2.2, 1.1), (-2.2, .8), (-3.2, 1.05), (-3.2, .65))], 'dark', .03, 1, trim='gun')
        # tusk: a jacketed ram, collars, then old ivory
        a = V((2.42, -2.55, 1.22))
        b = V((2.62, -3.55, 1.1))
        with aim(a, b, up=(0, 0, 1)):
            L = (b - a).length
            lathe([(.3, -.3), (.42, -.2), (.44, .3), (.36, .4), (.33, L - .2), (.42, L - .12), (.44, L + .14), (.36, L + .24)], 'iron', 28, bevel=.02)
            lathe([(.45, .02), (.49, .05), (.49, .2), (.45, .23)], 'gun', 28)
            for i in range(8):
                t = math.tau * i / 8
                with at(.43 * math.cos(t), .43 * math.sin(t), L + .01, rz=math.degrees(t) + 90):
                    bolt(0, -.01, 0, .04)
        hull([(x, y, z) for x in (2.0, 2.3) for y, z in ((-2.3, 1.5), (-2.3, .9), (-3.0, 1.35), (-3.0, .95))], 'umber', .03, 1, trim='gun')
        ring = [b - (b - a).normalized() * .1, V((2.78, -4.2, 1.15)), V((2.75, -4.85, 1.55)), V((2.5, -5.2, 2.25)), V((2.18, -5.2, 2.95)), V((1.95, -5.0, 3.42))]
        taper(ring, .33, .02, 'ivory', 24, .07, .05, 2, power=1.25)
        threads([(2.3, -2.6, 1.55), (2.45, -3.1, 1.55), (2.6, -3.5, 1.45), (2.75, -3.9, 1.4)], 3, .05, .02, 5)
        cushion((2.42, -2.5, 1.62), (.24, .3, .1), 9, 8)
    both(side)


# ------------------------------------------------------------------ body
def hips():
    with at(RING.x, RING.y, 0):
        lathe([(1.12, 2.46), (1.28, 2.52), (1.28, 2.7), (1.1, 2.82), (.9, 2.86)], 'umber', 40, bevel=.02)
        lathe([(1.0, 2.3), (1.02, 2.5)], 'dark', 30)
        for i in range(8):
            a = math.tau * (i + .5) / 8
            box(1.2 * math.cos(a), 1.2 * math.sin(a), 2.62, .22, .22, .26, 'iron', .03)
        greeble((-.8, -.8, 2.75), (.8, .8, 3.0), 40, 5, size=(.12, .34))
        lathe([(.7, 2.8), (.62, 3.0), (.7, 3.2)], 'gun', 28, bevel=.015)

        def side():
            hull([(x, y, z) for x, y, z in ((.78, -1.0, 2.6), (1.2, -.8, 2.6), (.7, -1.26, 3.0), (1.4, -.95, 3.05), (.74, -1.1, 3.3), (1.28, -.8, 3.34), (.9, .0, 2.6), (1.36, .0, 3.1), (1.2, .0, 3.4))], 'iron', .035, 2, trim='gun')
            hull([(x, y, z) for x, y, z in ((1.1, .06, 2.6), (.9, 1.0, 2.6), (1.4, .06, 3.0), (1.2, 1.15, 3.0), (1.26, .06, 3.36), (1.05, 1.0, 3.3), (.7, .6, 2.7), (.7, .6, 3.2))], 'umber', .035, 2, trim='gun')
            piston((1.0, -1.3, 2.62), (1.42, -1.62, 3.9), .14)
            joint(1.0, -1.3, 2.62, .17, .4, 'x', 'gun')
        both(side)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.4, -1.2, 2.55), (.56, -1.36, 2.9), (.44, -1.24, 3.2), (.4, -.8, 3.1), (.4, -.8, 2.6))], 'umber', .03, 2, trim='gun')
        with at(0, -1.37, 2.9):
            slot(.36, .07)


def torso():
    with at(*WAIST, rx=LEAN):
        # waist: a trunk of truffle flesh, root threads and rams
        flesh([(0, .05, -.15), (0, .02, .5), (0, -.05, 1.1)], .72, .62, (0, -1, 0), 1, (.95, 1.0))
        for s in (-1, 1):
            flesh([(s * .5, -.45, -.1), (s * .66, -.62, .5), (s * .8, -.72, 1.15)], .3, .26, (s * .4, -1, 0), 3 + s, (.7, .7))
            piston((s * .95, -.35, -.2), (s * 1.18, -.5, .95), .12)
            piston((s * .8, .6, -.2), (s * 1.0, .7, .95), .12)
            threads([(s * .3, -.62, 1.25), (s * .36, -.82, .8), (s * .3, -.7, .35), (s * .5, -.72, -.1)], 8, .13, .032, 11 + s)
            threads([(s * .95, -.5, 1.4), (s * .9, -.75, .9), (s * .75, -.62, .4), (s * .82, -.6, -.1)], 6, .12, .028, 15 + s)
        threads([(0, -.75, 1.3), (.02, -.9, .85), (-.04, -.72, .4), (.03, -.7, -.05)], 7, .16, .03, 19)
        # trunk of the body
        loft([octa(.95, .8, .95), octa(1.5, 1.15, 1.45), octa(1.95, 1.35, 2.3), octa(1.95, 1.3, 3.1), octa(1.4, 1.0, 3.65)], 'frame', .04, 1)
        greeble((-1.4, -1.5, 1.5), (1.4, -1.2, 3.1), 60, 8, size=(.12, .4))
        # breastplate: a stepped keel of four plates, cut square like an earth mover
        q = lambda s, p: [(s * a, y, z) for a, y, z in p]
        hull([v for s in (-1, 1) for v in q(s, ((.34, -1.98, 2.45), (.5, -1.72, 3.2), (.42, -1.86, 1.75), (.24, -1.72, 1.2), (.3, -1.3, 3.4), (.4, -1.3, 1.3), (.55, -1.4, 2.5)))], 'umber', .035, 2, trim='gun')
        hull([v for s in (-1, 1) for v in q(s, ((.2, -2.06, 2.4), (.28, -1.86, 2.95), (.24, -1.98, 1.95), (.2, -1.7, 2.9), (.2, -1.8, 2.0)))], 'iron', .02, 1)
        with at(0, -2.08, 2.42, rx=4):
            louvre(.22, .36, 4)
        with at(0, -1.78, 1.42, rx=16):
            stripes([(-.2, -.09), (.12, -.09), (.2, .09), (-.12, .09)], .03)
        for s in (-1, 1):
            hull(q(s, ((.46, -1.78, 2.4), (.58, -1.62, 3.22), (1.42, -1.36, 3.28), (1.62, -1.42, 2.62), (1.2, -1.62, 2.12), (.5, -1.72, 2.0), (1.0, -1.1, 2.7), (1.5, -1.0, 3.1))), 'iron', .035, 2, trim='gun')
            hull(q(s, ((.72, -1.76, 2.5), (.82, -1.66, 2.98), (1.26, -1.54, 3.0), (1.32, -1.56, 2.66), (1.1, -1.68, 2.34), (1.0, -1.4, 2.7))), 'umber', .02, 1)
            # gills in the cooling gap under the breastplates
            gills([(s * .45, -1.34, 1.95), (s * .95, -1.28, 2.0), (s * 1.5, -1.05, 2.3)], [(s * .5, -1.86, 1.86), (s * 1.15, -1.78, 1.96), (s * 1.78, -1.3, 2.4)], 28, .18, .4, (0, .1, -1), seed=21 + s)
            gills([(s * .5, -1.24, 1.6), (s * .95, -1.12, 1.66), (s * 1.4, -.9, 1.95)], [(s * .5, -1.62, 1.52), (s * 1.05, -1.5, 1.6), (s * 1.6, -1.1, 1.98)], 24, .16, .36, (0, .1, -1), seed=25 + s)
            # truffles grown into the ribs and the neck
            lump((s * 1.52, -.72, 1.62), (.52, .5, .5), (s * .8, -1, .1), 31 + s, .34)
            lump((s * 1.05, -1.02, 3.52), (.5, .46, .38), (s * .25, -1, .5), 35 + s, .36)
            lump((s * 1.86, .1, 2.0), (.4, .62, .55), (s, -.25, .1), 38 + s, .32)
            lump((s * .5, -.62, 3.78), (.44, .5, .34), (0, -.6, 1), 41 + s, .3, 3)
            # yoke
            hull([(s * x, y, z) for x, r in ((1.6, .72), (2.6, .5)) for y in (-r - .05, r - .05) for z in (3.05 - r, 3.05 + r * .8)], 'dark', .045, 2, trim='gun')
            # flank plates
            with at(s * 1.96, .45, 2.5, rz=s * 96, rx=-8):
                facet([(-.7, -.8), (.5, -.9), (.8, -.2), (.7, .7), (-.6, .76), (-.86, 0)], 'umber' if s > 0 else 'iron', .14, .06, 2, ((-.5, -.6), (.4, -.68), (.54, .5), (-.46, .56)))
            pipe([(s * .7, -1.3, 3.55), (s * 1.3, -1.62, 3.5), (s * 1.95, -1.2, 3.35), (s * 2.3, -.6, 3.2)], .08)
            pipe([(s * .6, -1.68, 1.7), (s * 1.1, -1.75, 1.35), (s * 1.3, -1.3, 1.1), (s * 1.0, -.8, .95)], .07, 'copper')
        with at(-1.0, -1.74, 2.72, rz=-18, rx=-10):
            text('15', .26)
        # collar
        lathe([(.7, 3.6), (.8, 3.68), (.8, 3.82), (.66, 3.88)], 'gun', 32, bevel=.015)
        # back: engine block with cooling gills, a ridge of rind
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((1.1, .9, 1.1), (1.35, .95, 3.4), (.9, 1.85, 1.3), (1.1, 1.95, 3.0), (.9, 1.2, 3.7))], 'iron', .05, 2, trim='gun')
        with at(0, 1.99, 2.2, rz=180, rx=3):
            louvre(1.1, .8, 6)
        for s in (-1, 1):
            gills([(s * .95, 1.3, 2.9), (s * 1.05, 1.25, 2.2), (s * .95, 1.2, 1.5)], [(s * 1.5, 1.45, 2.95), (s * 1.62, 1.4, 2.2), (s * 1.45, 1.35, 1.5)], 24, .16, .26, (0, 1, 0), seed=45 + s)
        # tanks of ferment: a great one in the middle, two smaller beside it
        for x, y, z, r, h, seed in ((0, 1.35, 3.6, .78, 1.75, 1), (-1.38, 1.15, 3.45, .52, 1.2, 2), (1.38, 1.15, 3.45, .52, 1.2, 3)):
            with at(x, y, z, rx=-LEAN):
                lathe([(r * 1.02, -.36), (r * 1.14, -.28), (r * 1.14, .06), (r * 1.02, .12)], 'umber', 36, bevel=.02)
                lathe([(r * .9, .05), (r * .9, h)], 'spore', 30)
                rnd = random.Random(seed)
                for i in range(int(16 * r)):  # what is fermenting in it
                    a, k = rnd.random() * math.tau, r * .92
                    blob((k * math.cos(a), k * math.sin(a), rnd.uniform(.2, h - .2)), rnd.uniform(.05, .13), 'rind', (1, 1, 1), .3, rnd.random() * 99, 2)
                for i in range(8):
                    a = math.tau * i / 8
                    with at(r * .97 * math.cos(a), r * .97 * math.sin(a), h / 2 + .04, rz=math.degrees(a)):
                        box(0, 0, 0, .07, .1, h + .06, 'iron', .015)
                for t in (.36, .7):
                    lathe([(r * .92, h * t - .05), (r * 1.03, h * t - .045), (r * 1.03, h * t + .045), (r * .92, h * t + .05)], 'gun', 34)
                lathe([(r * .98, h - .03), (r * 1.12, h + .02), (r * 1.12, h + .16), (r * .9, h + .3), (r * .5, h + .38), (r * .46, h + .5), (r * .3, h + .54), (0, h + .54)], 'umber', 34, bevel=.018)
                for i in range(0 if S.lite else 12):
                    a = math.tau * i / 12
                    with at(r * 1.12 * math.cos(a), r * 1.12 * math.sin(a), h + .09, rz=math.degrees(a) + 90):
                        bolt(0, -.01, 0, .04)
                cushion((r * .3, -r * .3, h + .32), (r * .5, r * .5, .12), seed, 10)
        for s in (-1, 1):
            pipe([(s * .3, 1.2, 5.85), (s * .8, 1.2, 6.0), (s * 1.3, 1.2, 5.6), (s * 1.36, 1.2, 5.15)], .1, 'copper')
            pipe([(s * 1.7, 1.3, 4.9), (s * 2.1, 1.0, 4.6), (s * 2.1, .7, 3.9), (s * 1.9, .5, 3.3)], .08, 'rubber')


def head():
    """A sunken block of a helmet under a heavy brow: one slit of amber light."""
    with at(0, -1.72, 7.02, rx=8, s=1.25):
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.34, -.3, -.26), (.38, .4, -.26), (.38, -.26, .06), (.36, .4, .14))], 'dark', .02)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.3, -.62, .04), (.44, -.3, .06), (.48, .2, .06), (.36, .5, .08), (.2, -.5, .22), (.34, -.1, .32), (.28, .4, .32), (.26, -.6, -.02))], 'umber', .02, 1)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.1, -.62, .16), (.13, -.1, .37), (.09, .38, .38), (.08, -.6, .06), (.1, .3, .28))], 'iron', .014)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.24, -.55, .0), (.38, -.28, .01), (.24, -.54, -.08), (.37, -.27, -.07), (.2, -.2, 0))], 'lamp', .004)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.26, -.62, -.09), (.44, -.3, -.07), (.46, .1, -.06), (.18, -.6, -.32), (.36, -.24, -.36), (.38, .1, -.32))], 'iron', .02, 1)
        for i in range(3):
            box(0, -.625, -.14 - i * .055, .26 - i * .03, .05, .025, 'gap', 0)
        for s in (-1, 1):
            cyl(s * .47, .06, -.02, .12, .1, 'gun', 'x', .012, 18)
            hull([(s * a, y, z) for a, y, z in ((.42, -.1, .1), (.54, .0, .12), (.6, .46, .4), (.5, .42, .2), (.44, .3, .06))], 'umber', .014)


# ------------------------------------------------------------------ arms
def shoulder():
    c = V((3.0, -.35, 6.75))
    joint(2.75, -.35, 6.3, .55, .8, 'x', 'gun')
    with at(*c, ry=12):
        # block pauldron with the weapon socket on top
        hull([(sx * a + .1, sy * b, z) for sx in (-1, 1) for sy in (-1, 1) for a, b, z in ((.72, .98, -.25), (.86, .8, -.28), (.86, 1.06, .18), (1.0, .86, .16), (.66, .86, .55), (.78, .7, .55))], 'iron', .045, 2, trim='gun')
        with at(.02, .1, .56):
            socket(.52)
        # overlapping plates down the outside
        with at(1.12, 0, .02, rz=90, rx=-14):
            facet([(-.98, -.36), (-.6, -.62), (.6, -.62), (.98, -.36), (.9, .34), (.5, .52), (-.5, .52), (-.9, .34)], 'umber', .16, .07, 2, ((-.74, -.24), (.74, -.24), (-.66, .24), (.66, .24)))
            stripes([(-.44, -.16), (.2, -.16), (.36, .12), (-.28, .12)], .025, y=-.165)
        with at(1.02, 0, -.5, rz=90, rx=8):
            facet([(-.82, .2), (-.66, -.36), (.66, -.36), (.82, .2)], 'iron', .13, .06, 1, ((-.6, .06), (.6, .06)))
        with at(.05, -1.02, .02, rx=-14):
            facet([(-.7, -.3), (.62, -.34), (.8, .06), (.6, .34), (-.56, .36), (-.74, .04)], 'umber', .13, .06, 1, ((-.52, -.16), (.48, -.2), (.46, .2), (-.42, .2)))
            with at(.02, -.15, .02):
                slot(.44, .08)
        cushion((-.1, .72, .5), (.4, .24, .14), 51, 12)
    # gills hang under the pauldron like the underside of a cap
    gills([(2.55, -.95, 6.4), (3.2, -1.15, 6.35), (3.7, -.85, 6.3), (3.85, -.3, 6.3)], [(2.45, -1.45, 6.38), (3.35, -1.62, 6.32), (4.15, -1.1, 6.25), (4.35, -.25, 6.25)], 40, .22, .5, (0, 0, -1), seed=52)
    gills([(3.8, -.2, 6.3), (3.65, .3, 6.3), (3.1, .55, 6.35)], [(4.3, -.1, 6.25), (4.0, .75, 6.25), (3.1, 1.0, 6.3)], 26, .22, .46, (0, 0, -1), seed=53)
    # flesh from the neck over the joint
    flesh([(2.15, -1.05, 6.55), (2.65, -1.12, 6.2), (3.1, -.95, 5.75), (3.35, -.7, 5.4)], .36, .27, (.3, -1, .1), 54)
    flesh([(2.2, .45, 6.45), (2.75, .55, 6.1), (3.2, .4, 5.7), (3.4, .1, 5.4)], .34, .26, (.3, 1, .1), 55)


def upper_arm():
    a, b = SHOULDER, ELBOW
    with aim(a, b, up=(.3, -1, 0)):
        L = (b - a).length
        lathe([(.42, 0), (.36, .3), (.3, L * .5), (.34, L - .2)], 'gun', 24, bevel=.012)
        flesh([(0, -.2, .3), (0, -.4, .8), (0, -.36, 1.3), (0, -.16, L - .1)], .46, .32, (0, -1, 0), 61)
        flesh([(0, .2, .3), (0, .38, .8), (0, .34, 1.3), (0, .16, L - .1)], .44, .3, (0, 1, 0), 62)
        threads([(-.4, -.1, .2), (-.52, -.16, .7), (-.44, -.1, 1.2), (-.3, -.1, L)], 6, .1, .026, 63)
        s = limb([(0, .6), (.7, .68), (1.3, .62), (L, .5)], .62)
        plate(s, [(.5, .5), (1.2, .36), (1.66, .8), (1.6, 1.5), (1.1, 1.8), (.55, 1.5)], .13, 'iron', .1, .055, .14, seams=(((1.05, 1.1), (1, .2)),), bolts=.034)
        plate(s, [(-.34, .5), (.34, .46), (.42, .95), (.3, 1.5), (-.3, 1.5), (-.42, 1.0)], .12, 'umber', .12, .05, .14, bolts=.03)
        plate(s, [(2.1, .5), (1.86, .6), (1.84, 1.4), (2.1, 1.5)], .1, 'umber', .1, .045, .14, bolts=.03)
        for m in (-1, 1):
            piston((m * .46, .1, .3), (m * .4, .08, L - .1), .1)
        pipe([(.3, -.5, .1), (.72, -.44, .6), (.66, -.4, 1.2), (.36, -.34, L - .1)], .07, 'copper')
    joint(ELBOW.x, ELBOW.y, ELBOW.z, .48, 1.16, 'x')


def forearm():
    a, b = ELBOW, WRIST
    with aim(a, b, up=FRONT):
        L = (b - a).length
        lathe([(.36, .1), (.46, .35), (.44, L - .4), (.3, L - .05)], 'dark', 26, bevel=.015)
        greeble((-.48, -.48, .3), (.48, .48, L - .25), 44, 71, size=(.12, .34))
        flesh([(0, .22, .1), (0, .46, .5), (0, .42, 1.0), (0, .22, L - .1)], .42, .28, (0, 1, 0), 72)
        gills([(-.42, .3, .3), (-.46, .28, .8), (-.4, .26, 1.3)], [(-.8, .36, .3), (-.88, .34, .8), (-.7, .3, 1.3)], 18, .12, .18, (0, 1, 0), seed=73)
        s = limb([(-.6, .56), (.2, .7), (.9, .68), (L, .52)], .66, keel=1.08)
        # gauntlet: three broad steps like the segments of a bucket
        plate(s, [(-.72, -.42), (.7, -.46), (.86, .1), (.7, .5), (-.7, .52), (-.88, .12)], .17, 'iron', .12, .07, .14, seams=(((0, 0), (.05, 1)),), bolts=.04)
        plate(s, [(-.72, .58), (.72, .56), (.78, .9), (.6, 1.18), (-.6, 1.2), (-.8, .92)], .15, 'umber', .1, .06, .14, bolts=.036)
        plate(s, [(-.6, 1.25), (.6, 1.24), (.5, L), (-.5, L)], .13, 'iron', .06, .05, .14, bolts=.03)
        with on(s, 0, .1, .31):
            stripes([(-.34, -.11), (.2, -.11), (.34, .11), (-.2, .11)], .025)
        plate(s, [(1.0, .0), (1.6, .06), (1.72, .8), (1.4, 1.3), (1.0, 1.2), (.94, .6)], .13, 'umber', .1, .055, .14, bolts=.034)
        cushion((.1, -.86, -.2), (.3, .14, .12), 74, 8)
        piston((.5, .3, .15), (.42, .22, L), .09)
        joint(0, 0, L - .04, .3, .74, 'x', 'gun')
        fist(L, 'iron', 'steel', k=BIG)


# ------------------------------------------------------------------ shield
def shield():
    """A dozer blade cut down to size: ribbed iron with a slice of truffle set in its middle under a steel cage."""
    with at(GRIP.x, GRIP.y - 1.15, GRIP.z + .25):
        o = [(-1.15, -2.0), (1.15, -2.0), (1.62, -1.3), (1.7, .9), (1.15, 1.95), (-1.15, 1.95), (-1.7, .9), (-1.62, -1.3)]
        slab(o, .18, 'dark', .06, .03, 1, y=.32, trim='gun')
        i = inset2(o, .42)
        for k in range(8):
            j = (k + 1) % 8
            hull([(a, y, b) for a, b in (o[k], o[j], i[j], i[k]) for y in (.3, -.12)] + [((o[k][0] * 1.1 + i[j][0] * .9) / 2, -.24, (o[k][1] * 1.1 + i[j][1] * .9) / 2)], 'iron' if k % 2 else 'umber', .035, 2, trim='gun')
        slab(inset2(o, .36), .1, 'spore', .01, 0, y=.2)
        # the slice
        lump((0, .22, 0), (1.2, .52, 1.42), (0, -1, 0), 81, .42, 5)
        # cage bars with bolted feet
        for z in (-.72, .02, .76):
            w = 1.3 - abs(z) * .12
            strap([(-w, -.16, z), (-w * .8, -.36, z), (0, -.42, z), (w * .8, -.36, z), (w, -.16, z)], .16, .08, 'gun', (0, -1, 0))
            for s in (-1, 1):
                bolt(s * w * .97, -.27, z, .055)
        for s in (-1, 1):
            strap([(s * .5, -.16, 1.5), (s * .5, -.4, 1.1), (s * .5, -.5, 0), (s * .5, -.4, -1.1), (s * .5, -.16, -1.5)], .12, .06, 'iron', (0, -1, 0))
            for z in (-.72, .02, .76):
                bolt(s * .5, -.56 + abs(z) * .08, z, .045)
            with at(s * 1.36, -.24, -.2):
                stripes([(-.14, -.44), (.1, -.44), (.1, .44), (-.14, .44)], .03)
        # teeth along the lower edge
        for k in range(5):
            x = (k - 2) * .48
            hull([(x + a * w, y, z) for a in (-1, 1) for w, y, z in ((.19, .2, -1.86), (.19, -.1, -1.86), (.15, .1, -2.2), (.15, -.12, -2.2), (.04, -.08, -2.52))], 'steel', .02)
        threads([(-1.2, -.2, 1.4), (-.9, -.3, .9), (-1.0, -.34, .3), (-.8, -.3, -.3)], 5, .1, .026, 82)
        threads([(1.1, -.2, -1.3), (.9, -.3, -.8), (1.05, -.3, -.3)], 4, .1, .024, 83)
        cushion((-1.1, -.14, 1.35), (.3, .1, .2), 84, 9)
        handle(.32, z=-.25, arms='dark', plate='umber', gap=.72, reach=1.15)


def build():
    rig()
    for name, f in dict(base=base, plough=plough, link=link, wheel=wheel, hips=hips, torso=torso, head=head, padL=shoulder, armL=upper_arm, foreL=forearm, shield=shield).items():
        with part(name), at(0, 0, 0 if f in (base, plough, link, wheel, hips) else -DROP):
            f()
