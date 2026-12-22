"""Sushi frame: a four-legged walker with a smooth diver's hull, pressed rice and salmon muscle strapped on with seaweed. World space, facing -Y, about 10 m tall.

Everything on the +X side is mirrored, and the hind legs are the front legs mirrored to the back. +X is the mech's left.
Shapes follow the approved concept; colours follow the original Tidewalker art: rusting sandy steel, teal patina, cyan coolant tanks, coral flesh, olive kelp, red lamps.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, cyl, greeble, hull, inset2, joint, lathe, loft, loom, node, nozzle, part, piston, rect, slab, strap, stripes, text, tube, vent
from berry import both
from curved import ball, band, frame, limb, on, plate, sheet, spline
from organic import rice, ricebed, roe, salmon, taper
import math
import random

WAIST = 5.6
SHOULDER, ELBOW, WRIST = V((2.42, -.1, 8.02)), V((3.3, -.25, 6.45)), V((3.85, -1.4, 5.25))
HIP, KNEE, ANKLE = V((1.0, -.7, 5.05)), V((3.0, -2.3, 4.3)), V((3.6, -2.9, 1.15))
OUT = V((ANKLE.x - HIP.x, ANKLE.y - HIP.y, 0)).normalized()  # the way a leg points, seen from above
FRONT = V((.25, -1, .5))  # the way the forearm's front plate looks
ARM = (WRIST - ELBOW).normalized()
GRIP = WRIST + ARM * .62  # middle of the closed hand
TANK = V((.74, 1.12, 8.35))
GUN = V((3.15, .1, 9.15))  # shoulder weapons


def rig():
    node('root', (0, 0, 0))
    node('hips', (0, 0, 5.05), 'root')
    node('torso', (0, 0, WAIST), 'hips')
    node('head', (0, -.5, 8.6), 'torso')
    for name, p, up in (('pad', (2.0, -.1, 8.15), 'torso'), ('pod', GUN, 'torso'), ('arm', SHOULDER, 'torso'), ('fore', ELBOW, 'arm'), ('thigh', HIP, 'hips'), ('shin', KNEE, 'thigh'), ('foot', ANKLE, 'shin')):
        side = up not in ('torso', 'hips')
        node(name + 'L', p, up + 'L' if side else up)
        node(name + 'R', (-p[0], p[1], p[2]), up + 'R' if side else up, name + 'L')
    for name, p, up in (('thighH', HIP, 'hips'), ('shinH', KNEE, 'thighH'), ('footH', ANKLE, 'shinH')):
        for s, x in (('L', 1), ('R', -1)):
            node(name + s, (p[0] * x, -p[1], p[2]), up + s if up != 'hips' else up, name[:-1] + 'L', (x, -1, 1))
    node('shield', GRIP, 'foreL')
    S.apart = {**dict.fromkeys(('armL', 'foreL'), (9, 0, 0)), 'shield': (18, 0, 0), 'cryo': (27, 0, 0), 'swordfish': (-27, 0, 0)}
    # weapons: origin in the hand, pointing forwards
    node('cryo', GRIP, 'foreL')
    node('swordfish', (-GRIP.x, GRIP.y, GRIP.z), 'foreR')


def sym(o):
    """Close a half outline, given for x >= 0 from bottom to top, over the middle."""
    return [tuple(p) for p in o] + [(-a, b) for a, b in reversed(o) if a > 1e-6]


def pipe(pts, r=.07, mat='pink', bands=0):
    """Ribbed hose in machined collars."""
    tube(pts, r, mat, 10, rib=.16)
    for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        with aim(p, q):
            lathe([(r * 1.15, -r * .4), (r * 1.55, -r * .2), (r * 1.55, r * 1.1), (r * 1.15, r * 1.5)], 'gun', 12, bevel=.008)


def rail(surf, v0, v1, lift, w=.13, t=.07, mat='tide', n=6):
    """Raised strip along a surface's ridge, covering the seam between the two halves of its armour."""
    pts = [surf(0, v0 + (v1 - v0) * i / n) + V(frame(surf, .02, v0 + (v1 - v0) * i / n)[3] * V((0, 1, 1))).normalized() * lift for i in range(n + 1)]
    strap(pts, w, t, mat, lambda p: V((0, -1, 0)), .55, .55, step=.12)
    for p in (pts[1], pts[-2]):
        with at(*(p + V((0, -t, 0)))):
            bolt(0, 0, 0, .026)


def lampbar(w, h=.07, mat='siren'):
    """A lit slot in a steel frame, facing -Y."""
    box(0, 0, 0, w + .07, .07, h + .07, 'dark', .012)
    rect(0, -.035, 0, w, .03, h, mat, .004)


# ------------------------------------------------------------------ hull
W = spline([(5.8, .62), (6.3, .98), (6.9, 1.38), (7.5, 1.62), (8.1, 1.62), (8.6, 1.28), (9.0, .82)])
F = spline([(5.8, .55), (6.3, 1.05), (6.9, 1.6), (7.5, 1.98), (8.0, 1.98), (8.5, 1.5), (9.0, .8)])
B = spline([(5.8, .6), (6.3, .85), (6.9, 1.05), (7.5, 1.16), (8.1, 1.14), (8.6, .95), (9.0, .7)])
RU = 1.6


def shell(u, v, k=1.):
    """The hull: a prow in front, flatter behind. v is the height in the world."""
    a = u / RU
    c = math.cos(a)
    return V((W(v) * math.sin(a) * k, (-F(v) * (.82 * abs(c) ** 1.2 + .24 * (1 - abs(math.sin(a))) ** 1.35) if c > 0 else B(v) * abs(c) ** .9) * k, v))


def pelvis():
    # turntable under the hull
    lathe([(.7, 5.3), (.98, 5.36), (1.02, 5.46), (.98, 5.56), (.8, 5.6)], 'gun', 40, bevel=.012)
    lathe([(.9, 5.55), (.9, 5.68), (.75, 5.7)], 'steel', 40)
    for i in range(0 if S.lite else 20):
        a = math.tau * i / 20
        with at(1.0 * math.cos(a), 1.0 * math.sin(a), 5.46, rz=math.degrees(a) + 90):
            bolt(0, -.01, 0, .035)
    oct8 = lambda x, y, z, c: [(sx * a, sy * b, z) for sx, sy, a, b in ((1, -1, x, y - c), (1, 1, x, y - c), (1, 1, x - c, y), (-1, 1, x - c, y), (-1, 1, x, y - c), (-1, -1, x, y - c), (-1, -1, x - c, y), (1, -1, x - c, y))]
    loft([oct8(.62, .7, 4.35, .25), oct8(.95, 1.0, 4.7, .35), oct8(1.0, 1.06, 5.1, .35), oct8(.75, .8, 5.36, .25)], 'frame', .03, 1)
    greeble((-.8, -1.12, 4.55), (.8, -.95, 5.25), 34, 4, size=(.08, .26))
    greeble((-.8, .95, 4.55), (.8, 1.12, 5.25), 34, 5, size=(.08, .26))
    greeble((-.6, -.6, 4.12), (.6, .6, 4.4), 40, 6, size=(.12, .34))

    def end(back):
        """Bow plate with a vent, the same at both ends."""
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.3, -1.12, 5.32), (.5, -1.0, 5.2), (.44, -1.34, 4.9), (.2, -1.28, 4.12), (.3, -1.0, 4.15), (.16, -1.42, 4.8))], 'shell' if not back else 'tide', .025, 1)
        with at(0, -1.38, 4.6, rx=-7):
            vent(0, 0, 0, .3, .5, 5, 'dark', 'siren')
        for s in (-1, 1):
            hull([(s * a, y, z) for a, y, z in ((.5, -1.02, 5.2), (.86, -.86, 5.12), (.5, -1.26, 4.86), (.86, -1.02, 4.8), (.42, -1.18, 4.42), (.7, -.98, 4.5), (.5, -.9, 4.4))], 'tide' if not back else 'shell', .025, 1)
            with at(s * .64, -1.19, 4.72, rz=s * 24, rx=-20):
                lampbar(.2, .05)
    end(False)
    with at(rz=180):
        end(True)
    # lift thrusters
    for y in (-.42, .42):
        for s in (-1, 1):
            with at(s * .34, y, 4.3):
                lathe([(.27, .1), (.3, .04), (.3, -.08), (.27, -.12)], 'shell', 24, bevel=.012)
                nozzle(.27, .42, 'gun', 'coolant')

    def side():
        hull([(x, y, z) for x, r in ((.9, .5), (1.12, .4)) for y in (-r, r) for z in (4.75, 5.2)], 'dark', .03, 2, trim='gun')
        with at(1.13, 0, 4.98, rz=90):
            slab([(-.32, -.18), (.32, -.18), (.38, 0), (.3, .18), (-.3, .18), (-.38, 0)], .08, 'worn', .04, .015, 1)
            with at(0, -.12, 0):
                lampbar(.26, .05)
        # hip sockets
        for s in (-1, 1):
            with aim((HIP.x, HIP.y * s, HIP.z), (KNEE.x, KNEE.y * s, KNEE.z), up=(0, 0, 1)):
                lathe([(.3, -.5), (.46, -.36), (.52, -.1), (.52, .04), (.44, .1), (.4, .04)], 'dark', 28, bevel=.015)
                lathe([(.52, -.14), (.56, -.1), (.56, -.02), (.52, .02)], 'steel', 28)
            pipe([(.55, -.95 * s, 5.3), (1.05, -1.3 * s, 5.45), (1.5, -1.15 * s, 5.3), (1.55, -1.1 * s, 5.05)], .06, 'rubber' if s > 0 else 'pink')
        pipe([(.6, -.55, 4.4), (.95, -.3, 4.2), (.95, .3, 4.2), (.6, .55, 4.4)], .06)
    both(side)


def waist():
    lathe([(.62, 5.62), (.66, 5.7), (.52, 5.82), (.5, 6.0), (.7, 6.15)], 'dark', 28, bevel=.012)
    greeble((-.6, -.62, 5.7), (.6, -.4, 6.05), 26, 7, size=(.07, .2))
    greeble((-.6, .4, 5.7), (.6, .62, 6.05), 26, 8, size=(.07, .2))
    for a in (24, 62, 118, 156, -24, -62, -118, -156):
        c, s = math.sin(math.radians(a)), -math.cos(math.radians(a))
        piston((c * .72, s * .72, 5.66), (c * .86, s * .92, 6.42), .055)
    for a in (43, 90, 137, -43, -90, -137):
        c, s = math.sin(math.radians(a)), -math.cos(math.radians(a))
        pipe([(c * .6, s * .62, 5.68), (c * .92, s * .95, 5.86), (c * .98, s * 1.02, 6.12), (c * .84, s * .88, 6.5)], .055, 'pink' if abs(a) != 90 else 'rubber')


def torso():
    waist()
    # inner body
    n = 22
    loft([[tuple(shell(math.tau * RU * i / n, z, k)) for i in range(n)] for z, k in ((5.95, .8), (6.3, .86), (6.9, .88), (7.5, .89), (8.1, .89), (8.6, .86), (8.92, .8))], 'frame', .02, 0)
    # prow: a ridged centre plate with a tongue running down to the waist, between two lower flanks
    for s in (-1, 1):  # in two halves, so that the ridge stays sharp
        plate(shell, [(s * a, b) for a, b in ((.014, 7.7), (.6, 7.42), (.68, 7.88), (.5, 8.3), (.3, 8.46), (.014, 8.4))], .15, 'shell', .1, .06, .1, bolts=.03)
        plate(shell, [(s * a, b) for a, b in ((.014, 5.98), (.24, 6.06), (.36, 6.5), (.5, 7.12), (.59, 7.38), (.014, 7.655))], .13, 'shell', .1, .06, .1, bolts=.03)
    rail(shell, 7.42, 8.44, .2, .15, .09)
    # raised keel with the intake
    plate(shell, sym([(0, 6.16), (.15, 6.2), (.22, 6.6), (.28, 7.1), (0, 7.34)]), .08, 'tide', .22, .035, .1)
    with on(shell, 0, 6.72, .33):
        vent(0, 0, -.08, .3, .5, 5, 'dark', 'siren')
        with at(0, -.01, .32):
            lampbar(.24, .055)
    for s in (-1, 1):
        plate(shell, [(s * a, b) for a, b in ((.43, 6.52), (.6, 6.6), (.96, 7.08), (1.28, 7.6), (1.42, 8.04), (1.22, 8.36), (.62, 8.46), (.76, 7.9), (.58, 7.2))], .12, 'shell', .04, .05, .12, seams=(((s * .9, 7.3), (1, s * -.5)),), bolts=.03)
        plate(shell, [(s * a, b) for a, b in ((.86, 7.68), (1.14, 7.62), (1.27, 7.98), (1.12, 8.2), (.8, 8.26), (.9, 7.98))], .06, 'tide', .155, .03, .1)
        with on(shell, s * 1.04, 7.93, .22, s * -14):
            lampbar(.2, .05)
        with on(shell, s * .8, 7.3, .165, s * -34):
            stripes([(-.2, -.07), (.2, -.07), (.15, .07), (-.25, .07)], .02)
    with on(shell, -.98, 7.55, .165, 24):
        text('TW-03', .13)
    # the neck ring
    with at(0, -.5, 0):
        lathe([(.8, 8.42), (.92, 8.46), (.94, 8.56), (.86, 8.62), (.7, 8.62)], 'gun', 36, bevel=.012)

    def side():
        # rice pressed along the flank, salmon laid over it, seaweed tying both down
        ricebed(shell, [(.62, 6.12), (1.5, 6.05), (2.35, 6.3), (2.65, 6.9), (1.9, 6.95), (1.25, 7.2), (.96, 6.98), (.56, 6.52)], -.06, 3, .1, 1.05, .16)
        nrm = lambda p: V((p[0] * 1.3, p[1], (p[2] - 7.3) * .5))
        along = lambda *q, lift=.06: [shell(u, v) + frame(shell, u, v)[3] * lift for u, v in q]
        salmon(along((2.75, 8.2), (2.2, 7.95), (1.72, 7.5), (1.42, 7.0), (1.28, 6.62)), .27, .2, nrm, 1, (.5, .3))
        salmon(along((3.05, 7.85), (2.62, 7.55), (2.22, 7.12), (1.95, 6.72)), .25, .19, nrm, 2, (.5, .3))
        salmon(along((1.95, 8.42), (1.62, 8.12), (1.4, 7.72), lift=.03), .17, .15, nrm, 3, (.5, .3))
        sheet(shell, [(1.02, 8.5), (1.42, 8.56), (1.5, 8.05), (1.36, 7.55), (1.05, 7.0), (.72, 6.45), (.62, 6.02), (.36, 6.0), (.46, 6.5), (.86, 7.12), (1.16, 7.66), (1.26, 8.05)], .05, 'nori', .13, .04, 5)
        sheet(shell, [(1.5, 7.42), (1.62, 7.12), (2.1, 6.98), (2.7, 7.2), (3.1, 7.5), (3.1, 7.8), (2.6, 7.52), (2.05, 7.3)], .05, 'nori', .27, .04, 6)
        # collar plates beside the head, and the rear quarter
        plate(shell, [(1.3, 8.42), (1.9, 8.2), (2.75, 8.32), (2.9, 8.72), (2.4, 8.95), (1.55, 8.92), (1.2, 8.72)], .12, 'shell', .12, .05, .12, seams=(((2.15, 8.5), (.2, 1)),), bolts=.03)
        for x, y, turn, tip, k, m in ((1.12, -.78, 34, 14, 1., 'shell'), (1.42, -.1, 78, 10, .82, 'tide')):
            with at(x, y, 8.42, rz=turn, rx=-tip, s=k):
                slab([(-.42, -.18), (.46, -.22), (.6, .34), (.42, .98), (.08, 1.14), (-.3, .5)], .2, m, .07, .025, 0, y=.08)
                slab([(-.2, .0), (.32, -.02), (.42, .34), (.27, .78), (.1, .84), (-.12, .42)], .05, 'worn' if m == 'shell' else 'shell', .03, .012, 0, y=-.12)
                with at(.1, -.18, .22, ry=-14):
                    lampbar(.3, .055)
                for a, b in ((-.3, -.1), (.36, -.12), (.46, .36), (.12, 1.0)):
                    bolt(a, -.12, b, .035)
        plate(shell, [(2.95, 6.35), (3.7, 6.2), (4.3, 6.35), (4.35, 7.0), (3.5, 7.3), (3.15, 7.05)], .12, 'worn', .06, .05, .13, seams=(((3.75, 6.7), (.3, 1)),), bolts=.03)
        plate(shell, [(3.2, 7.42), (4.3, 7.12), (4.32, 7.9), (3.35, 8.1)], .1, 'tide', .05, .04, .13, bolts=.03)
        # shoulder yoke
        hull([(x, y, z) for x, r in ((1.25, .55), (2.05, .4)) for y in (-r - .1, r - .1) for z in (8.1 - r, 8.1 + r * .8)], 'dark', .04, 2, trim='gun')
        greeble((1.3, -.72, 7.7), (1.95, -.5, 8.35), 30, 12, size=(.07, .22))
        for x, r in ((1.72, .56), (1.9, .53)):
            with at(x, -.1, 8.1, ry=90):
                lathe([(r - .08, -.06), (r, -.05), (r, .05), (r - .08, .06)], 'gun' if x < 1.8 else 'steel', 30, bevel=.012)
        pipe([(1.25, -1.32, 7.9), (1.75, -1.35, 8.1), (2.02, -.95, 8.35), (1.95, -.55, 8.5)], .065)
        pipe([(1.3, -1.25, 7.55), (1.95, -1.25, 7.5), (2.2, -.8, 7.7), (2.1, -.45, 7.85)], .055, 'rubber')
        # coolant tanks standing behind the shoulders
        x, y, z = TANK
        with at(x, y, z, rx=-7, ry=5):
            lathe([(.5, -.5), (.56, -.44), (.56, -.16), (.5, -.1), (.5, .02), (.46, .04)], 'shell', 32, bevel=.015)
            lathe([(.43, 0), (.43, 1.42)], 'coolant', 28)
            for h in (.42, .98):
                lathe([(.44, h - .035), (.475, h - .03), (.475, h + .03), (.44, h + .035)], 'gun', 30)
            for i in range(6):
                a = math.tau * i / 6 + .3
                box(.465 * math.cos(a), .465 * math.sin(a), .71, .05, .05, 1.42, 'gun', .01)
            lathe([(.46, 1.38), (.54, 1.42), (.54, 1.62), (.46, 1.7), (.32, 1.74), (.32, 1.86), (.36, 1.88), (.36, 1.98), (.22, 2.04), (0, 2.04)], 'shell', 32, bevel=.014)
            lathe([(.545, 1.48), (.56, 1.49), (.56, 1.55), (.545, 1.56)], 'steel', 32)
            for i in range(0 if S.lite else 10):
                a = math.tau * i / 10
                with at(.55 * math.cos(a), .55 * math.sin(a), 1.52, rz=math.degrees(a) + 90):
                    bolt(0, -.01, 0, .03)
            for i in range(3):
                a = math.tau * i / 3 + 1.2
                cyl(.27 * math.cos(a), .27 * math.sin(a), 2.0, .05, .14, 'gun', bevel=.01, seg=12)
        pipe([(x + .35, y + .15, z + 1.85), (x + .85, y + .3, z + 1.6), (x + .95, y + .25, z + .7), (x + .7, y, z - .2)], .085, 'rubber')
        pipe([(x - .2, y + .3, z + 1.9), (x - .35, y + .75, z + 1.5), (x - .4, y + .7, z + .3), (x - .3, y + .5, z - .5)], .06)
        # engines on the back
        with at(.66, 1.42, 7.0, rx=26):
            hull([(a, b, c) for a in (-.36, .36) for b, c in ((-.42, -.08), (.4, -.08), (.42, .5), (.1, 1.05), (-.42, .9))], 'shell', .04, 2)
            with at(0, .43, .2, rz=180):
                stripes([(-.28, -.09), (.28, -.09), (.28, .09), (-.28, .09)], .02)
            lathe([(.34, .0), (.37, -.04), (.37, -.16), (.33, -.2)], 'tide', 26, bevel=.012)
            with at(0, 0, -.12):
                nozzle(.33, .6, 'gun', 'coolant')
        loom([(.3, 1.3, 7.9), (.2, 1.62, 7.4), (.24, 1.3, 6.6), (.2, .8, 6.1)], .045, 4, 'rubber')
    both(side)
    # a pocket of roe in the right side of the belly
    u, v = -1.02, 6.62
    with on(shell, u, v, .1, 10):
        o = [(-.4, -.24), (-.22, -.36), (.26, -.32), (.42, -.08), (.36, .26), (.05, .36), (-.34, .24)]
        i = inset2(o, .09)
        slab(o, .02, 'gap', .01, 0, y=.02)
        for k in range(len(o)):
            j = (k + 1) % len(o)
            hull([(a, y, b) for a, b in (o[k], o[j], i[j], i[k]) for y in (.1, -.1)] + [((o[k][0] + i[j][0]) / 2, -.14, (o[k][1] + i[j][1]) / 2)], 'shell', .012)
        roe((0, .04, 0), (.24, .12, .2), 17, .115, 4)
    # backbone and the machinery between the tanks
    hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.34, .7, 6.5), (.42, .7, 8.7), (.3, 1.3, 6.8), (.38, 1.42, 8.3), (.3, 1.0, 8.95))], 'dark', .04, 2, trim='gun')
    greeble((-.36, 1.2, 6.9), (.36, 1.5, 8.5), 44, 14, size=(.1, .28))
    for i in range(5):
        hull([(sx * a, y, z + 6.95 + i * .34) for sx in (-1, 1) for a, y, z in ((.24, 1.3, -.13), (.3, 1.3, .1), (.12, 1.64, -.17), (.16, 1.62, .04))], 'shell' if i % 2 else 'tide', .02)
    with at(0, .55, 8.98):
        lathe([(.3, -.1), (.36, -.04), (.36, .16), (.26, .24), (.26, .4), (.18, .44), (0, .44)], 'gun', 24, bevel=.012)
    for s, h in ((-1, .95), (1, .6)):
        cyl(s * .2, .62, 9.3 + h / 2, .022, h, 'steel', bevel=0, seg=7)
        cyl(s * .2, .62, 9.3 + h, .035, .05, 'siren', bevel=0, seg=8)
    pipe([(-.62, .85, 9.0), (-.4, .3, 9.12), (.4, .3, 9.12), (.62, .85, 9.0)], .06, 'copper')


def head():
    """A diver's helmet sunk into the hull: a visor slit with three eyes of roe under a smooth brow."""
    c, r = (0, -.5, 8.56), (.84, 1.0, .7)
    d = ball(c, r, .85)
    n = 24
    loft([[tuple(V(c) + (d(math.tau * .85 * i / n, v) - V(c)) * .9) for i in range(n)] for v in (0, .3, .6, .9, 1.15)], 'frame', .01)
    plate(d, sym([(0, .47), (.5, .53), (.9, .46), (1.12, .5), (1.0, .72), (.6, .98), (0, 1.12)]), .09, 'shell', .03, .04, .1, seams=(((.42, .7), (.12, 1)), ((-.42, .7), (-.12, 1))), bolts=.022)
    plate(d, sym([(0, .92), (.3, .94), (.34, 1.05), (0, 1.12)]), .05, 'tide', .115, .02, .1)
    for s in (-1, 1):
        plate(d, [(s * a, b) for a, b in ((1.2, .02), (2.3, .02), (2.3, .6), (1.7, .92), (1.16, .62), (1.02, .24))], .09, 'worn', .03, .04, .12, seams=(((s * 1.75, .4), (0, 1)),))
        with on(d, s * 1.42, .3, .12):
            lathe([(.16, 0), (.17, .04), (.17, .09), (.12, .12), (.11, .07), (0, .07)][::1], 'gun', 20, 'y', .008)
    plate(d, sym([(0, -.2), (.34, -.08), (.8, -.02), (1.06, .16), (.96, .28), (.62, .2), (.2, .16), (0, .08)]), .11, 'shell', .03, .04, .1)
    plate(d, sym([(0, .14), (.62, .18), (.92, .24), (.9, .36), (.58, .48), (0, .52)]), .02, 'gap', -.02, .008, .12)
    for x, k in ((0, .125), (-.36, .11), (.36, .11)):
        with on(d, x, .335, .02):
            lathe([(k * 1.32, -.04), (k * 1.34, .04), (k * 1.14, .07), (k * 1.05, .0)], 'gun', 22, 'y', .006)
            roe((0, -.03, 0), (.001, .001, .001), 1, k, int(x * 9 + 9), cover=-2)
    for s in (-1, 1):
        with on(d, s * .76, .33, .03):
            lampbar(.13, .05)


# ------------------------------------------------------------------ arms
def shoulder():
    c = SHOULDER + V((.02, 0, .1))
    joint(2.1, -.1, 8.12, .4, .5, 'x', 'gun')
    with at(*c, rz=90):  # -Y looks outwards here
        s = ball((0, 0, 0), (.86, .8, .84), .84)
        lathe([(0, -.5), (.4, -.42), (.6, -.1), (.6, .25), (.4, .5), (0, .55)], 'dark', 26, bevel=.01)
        # layered pauldron, open below
        plate(s, [(-1.25, .1), (-.7, -.12), (0, -.2), (.7, -.12), (1.25, .1), (1.2, .5), (.8, .84), (0, .98), (-.8, .84), (-1.2, .5)], .12, 'shell', .05, .055, .12, seams=(((-.52, .3), (.1, 1)), ((.52, .3), (-.1, 1))), bolts=.03)
        plate(s, [(-.42, -.08), (.42, -.08), (.36, .5), (.2, .68), (-.2, .68), (-.36, .5)], .07, 'tide', .165, .035, .12, bolts=.024)
        with on(s, 0, .12, .235):
            lampbar(.34, .055)
            with at(0, 0, .2):
                stripes([(-.2, -.06), (.24, -.06), (.2, .06), (-.24, .06)], .02)
        plate(s, [(-.95, -.18), (-.5, -.34), (0, -.4), (.5, -.34), (.95, -.18), (.8, -.42), (.4, -.62), (-.4, -.62), (-.8, -.42)], .08, 'worn', .0, .035, .12)
    # deltoid between hull and arm
    salmon([(1.95, -.62, 8.3), (2.3, -.86, 8.05), (2.62, -.78, 7.6), (2.78, -.5, 7.25)], .26, .2, (.3, -1, .1), 4, (.5, .4))
    salmon([(1.98, .42, 8.3), (2.35, .64, 8.05), (2.68, .55, 7.6), (2.8, .3, 7.25)], .26, .2, (.3, 1, .1), 5, (.5, .4))


def pod():
    """Nine tubes of wasabi rockets in a chamfered box on a swivel."""
    x, y, z = GUN
    with at(x, y, z):
        hull([(a, b, c) for a in (-.5, -.12) for b, c in ((-.2, -.72), (.24, -.72), (.3, -.3), (-.3, -.3))], 'dark', .03, 1, trim='gun')
        joint(-.32, 0, -.34, .24, .6, 'x', 'gun')
        o = lambda w, h, k, yy: [(a, yy, b) for a, b in ((-w + k, -h), (w - k, -h), (w, -h + k), (w, h - k), (w - k, h), (-w + k, h), (-w, h - k), (-w, -h + k))]
        with at(.12, 0, .3, rx=-6):
            loft([o(.4, .36, .14, .92), o(.6, .54, .2, .74), o(.62, .56, .2, .2), o(.62, .56, .2, -.62), o(.56, .5, .18, -.7)], 'tide', .02, 2, trim='gun')
            loft([o(.56, .5, .18, -.7), o(.56, .5, .18, -.76), o(.5, .44, .15, -.76), o(.5, .44, .15, -.5)], 'dark', .008)
            for i in range(3):
                for j in range(3):
                    a, b = (i - 1) * .31, (j - 1) * .27
                    with at(a, -.74, b):
                        lathe([(.132, -.2), (.132, .03), (.112, .03), (.108, -.1), (0, -.1)], 'gun', 18, 'y')
                        lathe([(.09, -.1), (.09, .05), (.075, .12)], 'shell', 14, 'y')
                        lathe([(.077, .11), (.052, .18), (0, .21)], 'red', 14, 'y')
            # shell plates over the box
            for s in (-1, 1):
                with at(s * .62, -.02, 0, rz=90 * s):
                    slab([(-.62, -.3), (.56, -.36), (.62, .06), (.4, .4), (-.56, .4), (-.66, .1)], .08, 'shell', .045, .018, 2, seg=1)
                    with at(-.3 * s, -.085, .0):
                        stripes([(-.17, -.2), (.09, -.2), (.17, .2), (-.09, .2)], .02)
            hull([(a, b, c) for a in (-.44, .44) for b, c in ((-.7, .54), (.55, .54), (-.62, .64), (.4, .66))], 'shell', .03, 2)
            with at(0, -.66, -.55):
                lampbar(.3, .05)


def upper_arm():
    a, b = SHOULDER, ELBOW
    with aim(a, b, up=(.35, -1, 0)):
        L = (b - a).length
        lathe([(.3, 0), (.24, .2), (.2, L * .5), (.22, L - .2)], 'gun', 20, bevel=.01)
        greeble((-.24, -.24, .3), (.24, .24, L - .4), 26, 31, size=(.07, .2))
        s = limb([(0, .4), (.5, .42), (1.1, .38), (L, .32)], .4)
        rice((.06, .16, .98), (.33, .3, .46), 7, (.2, 1, 0), -.4, .095)
        salmon([(-.06, -.12, .2), (-.02, -.24, .65), (0, -.22, 1.15), (0, -.1, L - .1)], .32, .24, (0, -1, 0), 6, (.6, .4), .45)
        salmon([(.22, .0, .3), (.34, -.02, .75), (.28, 0, 1.3), (.16, 0, L - .12)], .24, .17, (1, -.2, 0), 7, (.6, .4), .45)
        band(s, .24, .5, .4, lift=.02, seed=2, slope=.05)
        band(s, L - .52, L - .3, .4, lift=.03, seed=3, slope=-.05)
        plate(s, [(.42, .3), (.95, .24), (1.2, .7), (1.12, 1.4), (.7, 1.62), (.42, 1.2)], .1, 'shell', .16, .045, .12, seams=(((.8, .95), (1, .2)),), bolts=.024)
        piston((-.3, .05, .2), (-.26, .02, L - .1), .06)
    pipe([(2.3, -.62, 7.75), (2.95, -.95, 7.4), (3.32, -.85, 6.9), (3.3, -.6, 6.55)], .055)
    joint(ELBOW.x, ELBOW.y, ELBOW.z, .32, .78, 'x')


def forearm():
    a, b = ELBOW, WRIST
    with aim(a, b, up=FRONT):
        L = (b - a).length
        lathe([(.24, .1), (.3, .3), (.3, L - .4), (.2, L - .1)], 'dark', 22, bevel=.012)
        greeble((-.3, -.3, .35), (.3, .3, L - .3), 36, 33, size=(.07, .22))
        s = limb([(-.4, .4), (.3, .46), (.9, .44), (L, .34)], .45, keel=1.24)
        salmon([(-.04, .2, .1), (-.02, .36, .55), (0, .3, 1.05), (0, .16, L - .1)], .32, .2, (0, 1, 0), 8, (.5, .4), .4)
        rice((-.24, .16, .78), (.2, .26, .4), 9, (-1, .5, 0), -.3, .09)
        band(s, .3, .52, .45, lift=.02, seed=5, slope=.04)
        band(s, L - .42, L - .22, .45, lift=.02, seed=6, slope=-.04)
        # sleeve: a broad front plate reaching back past the elbow, one more on the outside
        plate(s, [(-.46, -.02), (-.24, -.42), (.24, -.42), (.46, -.02), (.5, .7), (.34, L - .22), (.14, L - .02), (-.14, L - .02), (-.34, L - .22), (-.5, .7)], .11, 'shell', .1, .05, .12, seams=(((0, 0), (0, 1)), ((0, .55), (1, 0))), bolts=.026)
        plate(s, [(-.2, .66), (.2, .66), (.26, 1.05), (.12, L - .16), (-.12, L - .16), (-.26, 1.05)], .06, 'tide', .205, .03, .12)
        rail(s, -.36, .52, .19, .11)
        with on(s, 0, .9, .27):
            lampbar(.2, .05)
        with on(s, 0, .28, .215):
            stripes([(-.2, -.07), (.24, -.07), (.2, .07), (-.24, .07)], .018)
        plate(s, [(.62, .02), (1.1, .1), (1.2, .7), (1.05, 1.15), (.72, 1.2), (.58, .7)], .09, 'worn', .09, .04, .12, bolts=.024)
        tube([(.34, .16, .1), (.5, .2, .5), (.46, .18, 1.0), (.26, .1, L - .1)], .05, 'coolant', 10)
        for z in (.35, .75, 1.12):
            with at(.49 - abs(z - .6) * .1, .19, z):
                lathe([(.05, -.05), (.075, -.04), (.075, .04), (.05, .05)], 'gun', 12)
        joint(0, 0, L - .04, .23, .56, 'x', 'gun')
        hand(L)


def hand(L):
    """Four armoured fingers and a thumb, closed round a bar that runs along x."""
    hull([(x, y, z) for x, y, z in ((-.24, -.16, L + .08), (.24, -.16, L + .08), (-.3, -.24, L + .46), (.3, -.24, L + .46), (-.22, .18, L + .08), (.22, .18, L + .08), (-.27, .16, L + .4), (.27, .16, L + .4))], 'dark', .025, 1)
    slab([(-.2, -.2), (.2, -.2), (.27, .04), (.2, .18), (-.2, .18), (-.27, .04)], .08, 'shell', .035, .014, y=-.19, z=L + .27)
    for i in range(4):
        x = -.234 + i * .156
        for p, q, r, m in (((x, -.2, L + .44), (x, -.3, L + .66), .068, 'shell'), ((x, -.3, L + .66), (x, -.12, L + .84), .064, 'shell'), ((x, -.12, L + .84), (x, .12, L + .8), .058, 'steel')):
            with aim(p, q):
                d = (V(q) - V(p)).length
                hull([(u, v, w) for w, k in ((.02, .9), (d * .5, 1.05), (d - .01, .85)) for u in (-r * k, r * k) for v in (-r * k, r * k * .8)], m, .012)
            cyl(*p, r * .95, r * 2.15, 'gun', 'x', .006, 12)
        with aim((x, .12, L + .8), (x, .2, L + .62)):
            hull([(u, v, w) for w, k in ((0, 1), (.2, .25)) for u in (-.05 * k, .05 * k) for v in (-.05 * k, .05 * k)], 'gun', .008)
    for p, q, r, m in (((-.28, .02, L + .2), (-.4, .24, L + .4), .075, 'gun'), ((-.4, .24, L + .4), (-.2, .34, L + .62), .068, 'shell')):
        with aim(p, q):
            d = (V(q) - V(p)).length
            hull([(u, v, w) for w, k in ((0, .9), (d * .5, 1.05), (d, .7)) for u in (-r * k, r * k) for v in (-r * k, r * k)], m, .012)


# ------------------------------------------------------------------ legs
def thigh():
    with aim(HIP, KNEE, up=(0, 0, 1)):
        L = (KNEE - HIP).length
        lathe([(0, -.36), (.22, -.32), (.37, -.1), (.37, .12), (.24, .34)], 'gun', 26, bevel=.01)
        lathe([(.24, .2), (.22, .5), (.2, L - .5), (.28, L - .3), (.28, L)], 'dark', 22, bevel=.012)
        greeble((-.24, -.2, .4), (.24, .26, L - .5), 40, 41, size=(.08, .24))
        s = limb([(0, .4), (.7, .56), (1.4, .56), (L, .36)], .55, keel=1.24)
        # rice underneath, salmon on both flanks and above
        rice((0, .32, 1.32), (.4, .28, .62), 11, (0, 1, 0), -.35, .1)
        for m in (-1, 1):
            salmon([(m * .16, -.02, .28), (m * .4, .02, .8), (m * .42, .04, 1.4), (m * .22, .02, L - .22)], .33, .2, (m, -.12, 0), 10 + m, (.5, .4), .45)
        salmon([(0, -.16, .3), (0, -.32, .8), (0, -.3, 1.5), (0, -.16, L - .3)], .34, .2, (0, -1, 0), 14, (.5, .4), .45)
        band(s, .34, .66, .55, lift=.05, seed=8, slope=.06)
        band(s, L - .86, L - .56, .55, lift=.02, seed=9, slope=-.08)
        # armour on top, split by a seam, with a green rider
        top = [(-.36, .1), (.36, .1), (.62, .5), (.66, 1.2), (.42, 1.9), (0, 2.12), (-.42, 1.9), (-.66, 1.2), (-.62, .5)]
        plate(s, top, .13, 'shell', .16, .055, .13, seams=(((0, 0), (0, 1)), ((0, 1.36), (1, 0))), bolts=.03)
        plate(s, [(-.2, .34), (.2, .34), (.27, .7), (.12, 1.08), (-.12, 1.08), (-.27, .7)], .07, 'tide', .285, .035, .12, bolts=.024)
        with on(s, 0, .56, .36):
            lampbar(.24, .055)
        rail(s, 1.12, 2.06, .26, .13)
        # roe in a steel cage on the outer flank
        with on(s, .95, 1.28, .16):
            lathe([(.24, -.06), (.32, -.04), (.34, .06), (.29, .1), (.25, .04)], 'shell', 26, 'y', .012)
            roe((0, .0, 0), (.16, .09, .16), 14, .1, 6)
        piston((-.3, .3, .3), (-.24, .22, L - .2), .075)
        piston((.3, .3, .3), (.24, .22, L - .2), .075)
        pipe([(-.3, -.1, .15), (-.68, .05, .7), (-.66, .12, 1.6), (-.32, .05, L - .1)], .06)


def shin():
    with aim(KNEE, ANKLE, up=OUT):
        L = (ANKLE - KNEE).length
        joint(0, 0, 0, .4, .86, 'x')
        lathe([(.28, .2), (.32, .5), (.24, 1.4), (.2, L - .3), (.24, L - .1)], 'dark', 22, bevel=.012)
        greeble((-.28, -.28, .4), (.28, .34, L - .7), 50, 52, size=(.08, .24))
        s = limb([(-.8, .3), (0, .5), (.7, .54), (1.6, .42), (L, .32)], .5, keel=1.32)
        # calf
        salmon([(0, .22, .25), (0, .44, .8), (0, .38, 1.4), (0, .2, 2.15)], .36, .24, (0, 1, 0), 21, (.5, .3), .4)
        for m in (-1, 1):
            salmon([(m * .24, .12, .3), (m * .4, .14, .8), (m * .32, .12, 1.4), (m * .18, .08, 2.0)], .25, .16, (m, .4, 0), 22 + m, (.5, .3), .4)
        rice((0, .42, 1.62), (.24, .2, .42), 23, (0, 1, 0), -.3, .09)
        band(s, .42, .72, .5, lift=.1, seed=11, slope=.05)
        band(s, 1.86, 2.08, .45, lift=-.02, seed=12, slope=-.05)
        # kneecap that rises past the joint, then a long shin plate with a green lower half
        plate(s, [(-.12, -.98), (.12, -.98), (.34, -.42), (.5, .16), (.36, .6), (0, .8), (-.36, .6), (-.5, .16), (-.34, -.42)], .13, 'shell', .16, .055, .12, seams=(((0, 0), (0, 1)), ((0, -.1), (1, 0))), bolts=.03)
        plate(s, [(-.4, .72), (0, .94), (.4, .72), (.56, 1.05), (.4, 1.9), (.2, 2.12), (-.2, 2.12), (-.4, 1.9), (-.56, 1.05)], .12, 'shell', .1, .05, .12, seams=(((0, 0), (0, 1)),), bolts=.028)
        plate(s, [(-.3, 2.02), (.3, 2.02), (.36, 2.3), (.24, 2.96), (-.24, 2.96), (-.36, 2.3)], .1, 'tide', .14, .04, .12, bolts=.024)
        with on(s, 0, 2.32, .245):
            stripes([(-.16, -.11), (.1, -.11), (.16, .11), (-.1, .11)], .018)
        with on(s, 0, 1.24, .275):
            lampbar(.2, .055)
        rail(s, -.94, .74, .25, .12)
        rail(s, .98, 2.06, .18, .12, mat='shell')
        for m in (-1, 1):
            plate(s, [(m * a, b) for a, b in ((.72, .9), (1.1, .98), (1.14, 1.6), (.86, 2.3), (.66, 2.2), (.7, 1.5))], .09, 'worn', .08, .04, .12, bolts=.024)
            piston((m * .22, .34, .5), (m * .16, .26, L - .1), .065)
        pipe([(-.36, .1, -.1), (-.62, .22, .5), (-.5, .3, 1.3), (-.26, .24, 2.1)], .055)
        tube([(.3, .28, .6), (.46, .3, 1.1), (.36, .26, 1.9), (.24, .2, 2.5)], .045, 'coolant', 9)


def foot():
    yaw = math.degrees(math.atan2(OUT.x, -OUT.y))
    with at(ANKLE.x, ANKLE.y, 0, rz=yaw):  # everything below the ankle is broad, to carry the weight
        joint(0, 0, ANKLE.z, .3, .72, 'x')
        for s in (-1, 1):
            cyl(s * .39, 0, ANKLE.z, .12, .05, 'siren', 'x', 0, 16)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.24, -.22, 1.1), (.24, .22, 1.1), (.4, -.5, .5), (.42, .4, .5), (.36, -.5, .24), (.36, .4, .24))], 'dark', .03, 2, trim='gun')
        greeble((-.4, -.42, .4), (.4, .4, .9), 26, 61, size=(.08, .22))

        def toe(L, w, h):
            """One hoof, pointing to -Y."""
            hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((w, .1, 0), (w, .1, .26), (w, -L * .8, 0), (w * .9, -L * .8, .2), (w * .6, -L, .0), (w * .55, -L, .12))], 'dark', .02, 1, trim='gun')
            hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((w * .8, .16, .3), (w * 1.04, -L * .2, .22), (w * .98, -L * .74, .16), (w * .5, -L * .98, .13), (w * .5, .1, h), (w * .56, -L * .35, h * .82), (w * .36, -L * .8, h * .42))], 'shell', .03, 2)
            hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((w * .3, .06, h + .01), (w * .34, -L * .3, h * .9), (w * .2, -L * .72, h * .55), (w * .3, .04, h - .1), (w * .3, -L * .66, h * .46))], 'tide', .018)
            with at(0, -L * .985, .075, rx=-6):
                lampbar(w * .8, .05)
            for s in (-1, 1):
                with at(s * w * 1.0, -L * .45, .12, rz=90 * s):
                    lampbar(L * .3, .045)
        for a, L, w in ((-29, 1.12, .32), (29, 1.12, .32), (180, .78, .34)):
            r = math.radians(a)
            with at(.36 * math.sin(r), -.36 * math.cos(r), 0, rz=a):
                toe(L, w, .74 if a != 180 else .6)
            piston((.2 * math.sin(r), -.26 * math.cos(r), 1.0), (.62 * math.sin(r), -.62 * math.cos(r), .5), .055)
        # shin guard over the ankle, and a strip of seaweed caught on it
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.16, -.36, 1.5), (.3, -.3, 1.2), (.26, -.52, .86), (.12, -.62, .72), (.24, -.3, .8))], 'shell', .025, 1)
        a = limb([(0, .42), (1.4, .36)], .4)
        band(a, .74, .92, .4, lift=.02, seed=13, slope=.05)


# ------------------------------------------------------------------ shield and weapons
def shield():
    """A thick slice of a maki roll in a riveted steel hoop. The fist holds a bar across its back."""
    with at(GRIP.x, GRIP.y - 1.05, GRIP.z + .2):
        R = 1.95
        disc = lambda u, v: V((u, -.05 * (1 - (u * u + v * v) / R ** 2) * 3, v))
        ring = lambda r, n=36, p=0.: [(r * math.cos(math.tau * i / n + p), r * math.sin(math.tau * i / n + p)) for i in range(n)]
        # hoop and backing
        with at(rx=90):
            lathe([(R - .22, -.34), (R, -.34), (R + .1, -.2), (R + .1, .16), (R, .3), (R - .1, .3), (R - .14, .12), (R - .22, .12)], 'shell', 48, bevel=.02)
            lathe([(R - .1, -.3), (0, -.36)], 'dark', 40)
            lathe([(R + .1, -.07), (R + .15, -.05), (R + .15, .05), (R + .1, .07)], 'steel', 48)
            # seaweed skin
            lathe([(R - .26, -.1), (R - .13, -.1), (R - .13, .26), (R - .19, .28), (R - .26, .2)], 'nori', 40, bevel=.01)
        for i in range(12):
            a = math.tau * i / 12
            with at(R * math.cos(a), -.02, R * math.sin(a), ry=-math.degrees(a)):
                box(.02, -.12, 0, .3, .5, .3, 'tide' if i % 3 else 'dark', .03)
                bolt(.02, -.38, 0, .055)
        # rice, then the salmon in the middle
        plate(disc, ring(R - .22), .1, 'rice', .02, .05, .2, back=False)
        from organic import grains
        rnd, spots, near = random.Random(4), [], []
        for _ in range(9000):
            a, r = rnd.random() * math.tau, math.sqrt(rnd.uniform(.74 ** 2, (R - .24) ** 2))
            p = V((r * math.cos(a), r * math.sin(a)))
            if all((p - q).length > .108 for q in near):
                near.append(p)
                spots.append((disc(*p) + V((0, -.15 - rnd.uniform(0, .05), 0)), V((0, -1, 0))))
        grains(spots, .125, 5, .3)
        for i, (z, w) in enumerate(((.5, .62), (0, .8), (-.5, .62))):
            salmon([(-w, -.2, z - .06), (-w * .3, -.27, z), (w * .3, -.27, z + .02), (w, -.2, z - .04)], .3, .17, (0, -1, 0), 30 + i, (.7, .7))
        # steel straps across the front, clear of the salmon
        for s in (-1, 1):
            strap([(s * 1.0, -.1, 1.72), (s * .94, -.36, .9), (s * .92, -.4, 0), (s * .94, -.36, -.9), (s * 1.0, -.1, -1.72)], .24, .08, 'shell', (0, -1, 0))
            for z in (-1.1, -.35, .35, 1.1):
                bolt(s * .935, -.47 + abs(z) * .05, z, .045)
            with at(s * .93, -.475, 0):
                lampbar(.08, .3, 'coolant')
        # back: two rails, and between them the bar in the fist
        for s in (-1, 1):
            hull([(s * .62 + a, y, z) for a in (-.13, .13) for y, z in ((.3, -1.35), (.3, 1.25), (.66, -1.0), (.66, .9))], 'dark', .035, 1, trim='gun')
            hull([(s * .62 + a, y, z) for a in (-.09, .09) for y, z in ((.55, -.7), (.55, .3), (1.18, -.36), (1.18, -.04))], 'tide', .03, 1)
            joint(s * .62, 1.05, -.2, .17, .28, 'x', 'gun')
            piston((s * .62, .66, .8), (s * .62, .96, -.06), .065)
        cyl(0, 1.05, -.2, .075, 1.2, 'steel', 'x', .01, 16)
        greeble((-.5, .3, .3), (.5, .55, 1.2), 24, 71, size=(.1, .3))
        greeble((-.5, .3, -1.3), (.5, .55, -.7), 18, 72, size=(.1, .28))
        # coolant line round the back
        tube([(1.3 * math.cos(t * math.tau / 28), .4, 1.3 * math.sin(t * math.tau / 28)) for t in range(29)], .05, 'coolant', 8)


def octo(w, h, c, y, z=0):
    return [(a, y, z + b) for a, b in ((-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c))]


def cannon():
    """Cryo nozzle: a gauntlet gun that swallows the hand up to the wrist. Glowing coils in a cage, and ice where the cold gets out."""
    from curved import limb as tubeface
    with at(rx=90), at(rz=180):  # from here on +Z is forwards and -Y up
        # collar round the wrist
        lathe([(.44, -.62), (.6, -.6), (.68, -.46), (.68, -.1), (.6, .02), (.6, .66), (.5, .72)], 'dark', 32, bevel=.015)
        lathe([(.68, -.42), (.73, -.38), (.73, -.2), (.68, -.16)], 'steel', 32)
        lathe([(.44, -.62), (.44, .3), (0, .4)], 'gap', 24)
        for i in range(8):
            a = math.tau * i / 8
            box(.7 * math.cos(a), .7 * math.sin(a), -.29, .12, .12, .3, 'shell' if i % 2 else 'dark', .015)
        # breech block
        s = tubeface([(-.6, .7), (.5, .68), (1.4, .58), (4.2, .5)], .6)
        lathe([(.5, .66), (.56, .72), (.56, 1.36), (.46, 1.44)], 'gun', 28, bevel=.012)
        greeble((-.5, -.5, .75), (.5, .5, 1.3), 40, 81, size=(.09, .26))
        # coils
        lathe([(.2, 1.3), (.2, 3.35)], 'coolant', 20)
        for i in range(8):
            z = 1.6 + i * .215
            tube([(.33 * math.cos(t * math.tau / 20), .33 * math.sin(t * math.tau / 20), z) for t in range(21)], .05, 'coolant', 9, straight=True)
            if i < 7:
                lathe([(.2, z + .08), (.3, z + .085), (.3, z + .13), (.2, z + .135)], 'gun', 20)
        for i in range(6):
            a = math.tau * (i + .5) / 6
            with at(.45 * math.cos(a), .45 * math.sin(a), 2.38, rz=math.degrees(a)):
                box(0, 0, 0, .1, .12, 2.1, 'dark', .02, 1)
        for z in (1.42, 3.36):
            lathe([(.36, z - .08), (.54, z - .07), (.56, z), (.54, z + .07), (.36, z + .08)], 'gun', 30, bevel=.01)
        # muzzle: a wide ring lit from inside
        lathe([(.42, 3.38), (.56, 3.44), (.62, 3.6), (.62, 4.02), (.54, 4.16), (.44, 4.16), (.4, 3.98), (.36, 3.6), (0, 3.5)], 'dark', 32, bevel=.014)
        lathe([(.635, 3.66), (.66, 3.68), (.66, 3.78), (.635, 3.8)], 'steel', 32)
        lathe([(.42, 4.12), (.38, 3.9), (.35, 3.9), (.4, 4.13)], 'coolant', 30)
        lathe([(.25, 3.56), (.28, 3.66), (.16, 3.72), (0, 3.74)], 'coolant', 24)
        for i in range(5):
            a = math.tau * i / 5
            tube([(.4 * math.cos(a), .4 * math.sin(a), 3.6), (.3 * math.cos(a), .3 * math.sin(a), 3.8), (.12 * math.cos(a), .12 * math.sin(a), 3.86)], .025, 'steel', 6)
        # plates: long top guard, shorter ones on the sides; up is -Y here
        plate(s, [(-.42, -.5), (.42, -.5), (.5, .3), (.36, 1.5), (-.36, 1.5), (-.5, .3)], .11, 'shell', .04, .05, .13, seams=(((0, .52), (1, .1)),), bolts=.028)
        plate(s, [(-.2, .62), (.2, .62), (.16, 2.9), (0, 3.2), (-.16, 2.9)], .1, 'tide', .14, .035, .14)
        for m in (-1, 1):
            plate(s, [(m * a, b) for a, b in ((.68, .1), (1.2, .1), (1.28, .7), (1.16, 1.75), (.92, 1.9), (.66, 1.2))], .1, 'shell' if m > 0 else 'worn', .03, .045, .13, bolts=.026)
            with on(s, m * .95, .62, .135):
                stripes([(-.16, -.2), (.08, -.2), (.16, .2), (-.08, .2)], .018)
            with on(s, m * .95, 1.35, .135):
                lampbar(.05, .34, 'coolant')
            pipe([(m * .5, .45, -.2), (m * .66, .5, .5), (m * .55, .42, 1.2), (m * .4, .34, 1.45)], .055)
        # nori round the breech, frost along the top, icicles below
        band(s, .8, 1.06, .6, lift=.02, seed=21, slope=.05)
        rnd = random.Random(8)
        rime = tubeface([(1.3, .54), (3.3, .53), (3.42, .57), (3.62, .625), (4.0, .625), (4.14, .56)], .6)
        for i, (u, v, a, b) in enumerate(((.08, 3.9, .4, .2), (.62, 3.94, .22, .15), (-.6, 3.84, .3, .2), (-.1, 3.42, .3, .12), (-.3, 2.5, .1, .26), (.34, 2.0, .1, .2), (.95, 3.7, .14, .22), (-1.1, 3.95, .2, .12))):
            for k in (1, .62):
                sheet(rime, [(u + a * k * math.cos(t * math.tau / 11) * rnd.uniform(.75, 1.15), v + b * k * math.sin(t * math.tau / 11) * rnd.uniform(.75, 1.15)) for t in range(11)], .05, 'ice', .01 if k == 1 else .05, .06, i, .07, .035)
        for i in range(13):
            z, a = rnd.uniform(1.5, 4.1), rnd.uniform(-.55, .55)
            r = .6 if z > 3.44 else .5
            p = V((r * math.sin(a), r * math.cos(a), z))
            d = rnd.uniform(.18, .5)
            taper([p + V((0, -.05, 0)), p + V((0, d * .5, 0)), p + V((0, d, 0))], .05, .004, 'ice', 6, .08)


def swordfish():
    """Swordfish saber: a long tapering bill, its flesh held between a steel spine and a keel that glows with cold. The guard is a fin."""
    lathe([(.07, -.5), (.07, .46)], 'gun', 14, 'y')
    for i in range(7):
        cyl(0, .3 - i * .1, 0, .095, .075, 'nori', 'y', .012, 12)
    lathe([(.0, -.8), (.09, -.74), (.16, -.62), (.15, -.5), (.08, -.44)], 'shell', 14, 'y', .014)
    # fin guard: rays with skin between them, above and below the hand
    for s, n, top in ((1, 5, 1.05), (-1, 4, .74)):
        rays = [(V((0, -.52 - i * .1, s * .1)), V((0, -.28 + i * .16 - .5 * i / n, s * (top - .16 * i)))) for i in range(n)]
        for i, (a, b) in enumerate(rays):
            taper([a, a.lerp(b, .5) + V((0, -.05, 0)), b], .036, .01, 'blade', 7, .12)
        for (a, b), (c, d) in zip(rays, rays[1:]):
            hull([p + V((x, 0, 0)) for x in (-.014, .014) for p in (a, c, a.lerp(b, .9), c.lerp(d, .86))], 'tide', .004)
    loft([octo(.13, .17, .05, -.4), octo(.2, .27, .08, -.52), octo(.2, .3, .08, -.86), octo(.12, .24, .05, -1.05)], 'shell', .015, 1)
    with at(.2, -.68, 0, rz=90):
        lampbar(.16, .08, 'coolant')
    with at(-.2, -.68, 0, rz=-90):
        lampbar(.16, .08, 'coolant')
    # blade: spine, flesh, keel
    n = 9
    y = lambda u: -1.0 - 4.7 * u
    top, low = lambda u: .24 * (1 - u) ** .8 + .1 * math.sin(math.pi * min(1, u * 1.6)) * (1 - u), lambda u: -.26 * (1 - u) ** .9
    ring = lambda u, a, b, w: [(-w, y(u), a), (0, y(u), a - .05 * (1 - u)), (w, y(u), a), (w * .8, y(u), b), (0, y(u), b + .03 * (1 - u)), (-w * .8, y(u), b)]
    loft([ring(u, top(u) * .45, top(u) + .02, .075 * (1 - u * .85)) for u in [i / n for i in range(n)] + [1]], 'blade', .008)
    for i in range(7):  # saw teeth along the back
        u = .1 + i * .1
        with at(0, y(u), top(u)):
            hull([(x, a, b) for x in (-.03, .03) for a, b in ((-.12, -.04), (.14, -.04))] + [(0, -.16, .13 * (1 - u * .6))], 'blade', .006)
    salmon([(0, y(u), (top(u) * .45 + low(u) * .55) / 2) for u in (0, .15, .3, .45, .62)], .17, .06, (1, 0, 0), 40, (.95, .2), .1)
    loft([ring(u, low(u) * .55, low(u), .06 * (1 - u * .85)) for u in [i / n for i in range(n)] + [1]], 'blade', .008)
    taper([(0, y(u), low(u) - .012) for u in (.0, .3, .6, .85, .99)], .036, .01, 'coolant', 8, .2)
    for u in (.06, .24, .42):  # clasps
        for s in (-1, 1):
            hull([(s * x, y(u) + a, b) for x in (.03, .1 * (1 - u * .5)) for a in (-.06, .06) for b in (low(u) * .8, top(u) * .85)], 'shell', .012)
    tube([(0, .3, -.1), (.1, .1, -.3), (.1, -.4, -.34), (.05, -.7, -.24)], .03, 'pink', 7)


def weapons():
    """Only the gear, for its pictures in the racks."""
    for name, x, f in (('cryo', 30, cannon), ('swordfish', 40, swordfish)):
        node(name, (x, 0, 0))
        with part(name), at(x):
            f()


def build():
    rig()
    for name, f in dict(hips=pelvis, torso=torso, head=head, padL=shoulder, podL=pod, armL=upper_arm, foreL=forearm, thighL=thigh, shinL=shin, footL=foot, shield=shield).items():
        with part(name):
            f()
    with part('cryo'), at(*GRIP):
        cannon()
    with part('swordfish'), at(-GRIP.x, GRIP.y, GRIP.z):
        swordfish()
