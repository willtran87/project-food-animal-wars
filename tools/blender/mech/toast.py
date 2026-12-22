"""Toast frame: a siege mech with a crust carapace. Modelled in world space, facing -Y, about 10 m tall.

The legs and shoulders are built on the +X side and mirrored. +X is the shield side, -X the cannon side.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, at, aim, box, bread, cyl, ellipsoid, greeble, hose, hull, joint, lathe, log, loft, loom, node, nozzle, text, part, piston, rect, sheet, slab, stripes, tube, vent
import math
import random

GRIP = V((4.94, -2.52, 3.61))  # middle of the closed left fist


def rig():
    node('root', (0, 0, 0))
    node('hips', (0, 0, 4.6), 'root')
    node('torso', (0, 0, 5.2), 'hips')
    node('head', (0, -1.5, 7.3), 'torso')
    node('dome', (0, 1.5, 7.2), 'torso')
    node('padL', (3.1, -.3, 7.0), 'torso')
    node('padR', (-3.1, -.3, 7.0), 'torso', 'padL')
    node('armL', (3.2, -.35, 6.6), 'torso')
    node('armR', (-3.2, -.35, 6.6), 'torso', 'armL')
    node('foreL', (4.25, -.7, 5.5), 'armL')
    node('foreR', (-4.25, -.7, 5.5), 'armR', 'foreL')
    node('shield', GRIP, 'foreL')  # turns in the hand
    node('cannon', (-5.3, .9, 7.95), 'torso')
    node('barrel', (-5.3, -.8, 7.95), 'cannon')
    node('thighL', (1.35, 0, 4.5), 'hips')
    node('thighR', (-1.35, 0, 4.5), 'hips', 'thighL')
    node('shinL', (3.15, -.2, 4.45), 'thighL')
    node('shinR', (-3.15, -.2, 4.45), 'thighR', 'shinL')
    node('footL', (4.0, 0, 1.2), 'shinL')
    node('footR', (-4.0, 0, 1.2), 'shinR', 'footL')


def both(f):
    """Run a builder for +X, then mirrored for -X, inside one node."""
    f()
    old, S.xf = S.xf, S.xf @ Matrix.Diagonal((-1, 1, 1, 1))
    f()
    S.xf = old


def pelvis():
    hull([(sx * .85, y, z) for sx in (-1, 1) for y, z in ((-.75, 4.1), (-.85, 4.9), (.95, 5.0), (.95, 4.0), (0, 3.7))], 'frame', .05, 1)
    greeble((-.8, -.95, 3.8), (.8, -.7, 4.9), 26, 4, size=(.12, .32))
    greeble((-1.0, .5, 3.7), (1.0, 1.15, 4.8), 26, 5)
    # W-shaped front plate
    w = [(-.36, -1.62), (.36, -1.62), (.56, -.86), (.8, -.5), (1.36, -.12), (1.42, .42), (1.0, .62), (.62, .34), (.34, .02), (-.34, .02), (-.62, .34), (-1.0, .62), (-1.42, .42), (-1.36, -.12), (-.8, -.5), (-.56, -.86)]
    with at(0, -1.02, 4.72, rx=-6):
        slab(w, .3, 'cream', .09, .025, 0, seg=1)
        slab([(-.24, -1.5), (.24, -1.5), (.36, -.98), (.3, -.32), (-.3, -.32), (-.36, -.98)], .07, 'teal', .04, .012, y=-.29)
        for s in (-1, 1):
            slab([(s * a, b) for a, b in ((.72, -.3), (1.22, .02), (1.26, .34), (1.0, .46), (.7, .2))], .06, 'cream', .035, .012, y=-.29)
            for a, b in ((1.16, .3), (.82, -.12), (.3, -.16)):
                bolt(s * a, -.35 if a > .5 else -.3, b, .035)
            rect(s * .5, -.3, -.42, .1, .3, .02, 'gap', 0)
        rect(0, -.37, -1.2, .3, .05, .012, 'gap', 0)
        text('NO STEP', .085, 0, -.366, -.62)
        text('T-01', .15, .86, -.356, .16)
        rect(0, -.37, -.55, .34, .05, .012, 'gap', 0)
    # hanging blocks under the hull
    hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.42, -.95, 3.7), (.42, .1, 3.7), (.36, -1.0, 3.1), (.24, -.8, 2.72), (.3, 0, 2.9))], 'dark', .035, 1)
    box(0, -1.02, 3.25, .4, .08, .5, 'gun', .015)
    rect(0, -1.08, 3.25, .22, .3, .03, 'gap', 0)

    def side():
        joint(1.28, 0, 4.5, .62, .5, 'x', 'dark')
        with at(.86, -.55, 3.55, ry=-9):
            hull([(sx * .28, y, z) for sx in (-1, 1) for y, z in ((-.32, .5), (.4, .5), (-.36, -.3), (.2, -.62), (-.12, -.66))], 'dark', .03, 2, trim='gun')
            rect(0, -.36, -.02, .28, .42, .05, 'gun')
            rect(0, -.39, -.02, .16, .3, .03, 'gap', 0)
        with at(.7, .9, 3.75, rx=14):
            hull([(sx * .5, y, z) for sx in (-1, 1) for y, z in ((-.25, .5), (.3, .5), (.42, -.4), (.1, -.75), (-.2, -.6))], 'patch', .035, 2)
        hose([(.75, -.75, 5.1), (1.25, -1.15, 4.65), (1.12, -1.1, 4.1), (.72, -.75, 3.85)], .1, bands=1)
        loom([(.5, -.8, 5.2), (.72, -1.0, 4.8), (.62, -.9, 4.2)], .05, 3)
        tube([(.4, -.85, 3.8), (.48, -1.3, 3.05), (.82, -1.3, 2.75), (.92, -.75, 3.25)], .085, 'blood', 10, rib=.16)
        tube([(1.3, -.6, 3.9), (1.75, -1.0, 3.45), (2.1, -.85, 3.6), (2.2, -.4, 4.1)], .08, 'blood', 10, rib=.16)
    both(side)


def torso():
    # spine and belly
    hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.55, -.6, 5.0), (.75, -1.0, 5.6), (.95, -1.0, 6.9), (.8, -.5, 7.4), (.95, 1.3, 7.4), (.8, 1.1, 5.2))], 'frame', .05, 1)
    for i, (z, w, y) in enumerate(((5.02, .56, -.78), (5.24, .66, -.92), (5.47, .74, -1.04))):
        hull([(sx * w * k, yy, z + dz) for sx in (-1, 1) for k, yy, dz in ((1, y + .1, -.09), (.72, y - .14, -.09), (1, y + .1, .08), (.74, y - .16, .08), (1, .4, .08), (1, .4, -.09))], 'dark', .025)
        rect(0, y - .15, z, w * .6, .05, .03, 'gun', .008)
    greeble((-1.5, -.6, 5.6), (1.5, .4, 7.2), 60, 8)
    greeble((-1.35, -1.05, 5.5), (1.35, -.75, 6.9), 46, 9, size=(.1, .3))
    # reactor window
    with at(0, -1.12, 6.28, rx=-7):
        win = [(-.3, -.46), (.3, -.46), (.42, -.2), (.44, .42), (-.44, .42), (-.42, -.2)]
        slab([(a * 1.02, b * 1.02) for a, b in win], .3, 'butter', .05, .02, y=.08, seg=2)
        for i in range(3):
            tube([(-.36, -.24, -.24 + i * .24), (0, -.3, -.24 + i * .24), (.36, -.24, -.24 + i * .24)], .016, 'gun', 6)
        fr = [win, inset2(win, -.17)]
        for i in range(6):
            j = (i + 1) % 6
            q = [fr[0][i], fr[0][j], fr[1][j], fr[1][i]]
            hull([(a, y, b) for a, b in q for y in (.1, -.3)] + [((q[0][0] + q[1][0]) / 2 * 1.06, -.36, (q[0][1] + q[1][1]) / 2 * 1.06)], 'dark', .02)
        for x, z in ((-.46, .52), (.46, .52), (-.4, -.58), (.4, -.58)):
            bolt(x, -.32, z, .045)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.5, 0, .56), (.42, -.42, .62), (.34, -.4, .92), (.46, .1, 1.05))], 'dark', .03, 2, trim='gun')
        rect(0, -.41, .77, .42, .12, .04, 'gun')
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.4, 0, -.62), (.32, -.36, -.64), (.24, -.34, -.86), (.34, .1, -.92))], 'dark', .025)
        vent(0, -.33, -.75, .36, .14, 2)
    # neck ring under the head
    cyl(0, -1.35, 7.18, .42, .24, 'dark', bevel=.03)
    cyl(0, -1.35, 7.3, .34, .1, 'steel')

    def side():
        # collar plates
        with at(.56, -1.24, 6.95, rx=-14, ry=-4, rz=14):
            slab([(-.16, -.4), (.2, -.55), (.62, -.32), (.66, .2), (.3, .42), (-.12, .34)], .28, 'cream', .08, .025, 2, seg=1)
        with at(1.02, -1.26, 6.35, rx=-4, ry=22, rz=20):
            slab([(-.28, -.62), (.22, -.7), (.42, -.3), (.36, .5), (-.1, .56), (-.36, .1)], .28, 'patch', .08, .025, 2, seg=1)
            rect(.05, -.31, -.36, .34, .07, .03, 'gun')
        with at(.62, -1.3, 5.75, ry=28):
            slab([(-.16, -.34), (.2, -.3), (.24, .26), (-.1, .34)], .2, 'dark', .05, .02, 1)
        # upright strap blocks beside the neck
        with at(1.62, -.95, 7.15, ry=13, rx=-5):
            hull([(x, y, z) for x in (-.32, .32) for y, z in ((-.34, -.68), (.34, -.78), (-.3, .62), (-.05, .84), (.42, .84))], 'patch', .045, 2, seg=1)
            box(0, -.1, .86, .4, .5, .14, 'dark', .02)
            box(-.18, -.35, .34, .16, .06, .34, 'gap', 0)
            box(0, 0, -.86, .5, .56, .2, 'dark', .025)
            piston((.42, -.1, -.6), (.42, -.1, .5), .07)
        greeble((1.1, -.6, 6.5), (2.3, .5, 7.3), 30, 12)
        # shoulder socket
        joint(2.35, 0, 6.95, .62, .8, 'x')
        hull([(x, y, z) for x, r in ((1.2, .85), (2.1, .6)) for y, z in ((-r, 6.7 - r * .5), (r, 6.7 - r * .5), (-r, 6.8 + r * .5), (r, 6.8 + r * .5))], 'frame', .04, 1)
        # flank ribs and hoses
        for i in range(3):
            with at(1.18 - i * .06, -.55, 6.1 - i * .33, ry=-8, rz=24):
                hull([(x, y, z) for x in (-.36, .36) for y, z in ((-.2, -.1), (.5, -.12), (-.14, .1), (.5, .12))], 'dark', .025, 0)
        hose([(1.45, -.9, 6.35), (1.95, -1.05, 6.05), (2.0, -.8, 5.55), (1.45, -.7, 5.3), (1.0, -.75, 5.25)], .12, bands=1)
        loom([(1.3, -.7, 6.4), (1.75, -.6, 5.8), (1.2, -.5, 5.1)], .05, 4)
        # dark red pressure lines, as on the original frame
        for q, r in (([(1.1, -1.0, 6.0), (1.72, -1.36, 5.62), (1.78, -1.3, 5.02), (1.2, -.95, 4.86)], .1), ([(1.75, -.85, 6.75), (2.3, -1.3, 6.3), (2.75, -1.2, 5.95), (2.95, -.7, 6.2)], .11),
                     ([(1.95, -.7, 6.5), (2.35, -1.0, 5.75), (2.1, -.8, 5.2), (1.4, -.4, 5.15)], .085)):
            tube(q, r, 'blood', 10, rib=.16)
        # back engines
        with at(1.05, 2.15, 6.0, rx=38):
            hull([(x, y, z) for x in (-.62, .62) for y, z in ((-.6, -.1), (.55, -.1), (.5, .9), (-.55, .9))], 'dark', .05, 2, trim='gun')
            with at(0, 0, -.1):
                nozzle(.52, .75)
    both(side)
    # back: spine column, a plate between the engines, and two swept guards over the hips
    for i in range(5):
        with at(0, 1.62 - i * .1, 5.75 - i * .33, rz=180, rx=6):
            hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.42, .3, -.13), (.26, -.2, -.1), (.26, -.2, .1), (.42, .3, .13))], 'dark', .03, 0)
            rect(0, -.21, 0, .22, .09, .04, 'gun')
    with at(0, 2.42, 6.72, rz=180, rx=-8):
        slab([(-.3, -.8), (.3, -.8), (.42, -.3), (.42, .5), (.22, .72), (-.22, .72), (-.42, .5), (-.42, -.3)], .3, 'teal', .07, .025, 2, seg=1)
        vent(0, -.3, .2, .36, .42, 4)
        text('T-01', .17, 0, -.3, -.34)

    def rear():
        with at(.98, 1.42, 4.98, rz=164, rx=-16):
            slab([(-.5, -.62), (.32, -.8), (.56, -.2), (.5, .5), (-.36, .56), (-.56, .1)], .24, 'patch', .07, .025, 2, seg=1)
            rect(.02, -.25, -.34, .4, .07, .03, 'gun')
        with at(1.75, 1.05, 4.55, rz=140, rx=-10):
            slab([(-.34, -.6), (.3, -.5), (.36, .46), (-.3, .52)], .2, 'dark', .05, .02, 2, trim='gun')
        hose([(.45, 1.85, 5.95), (.62, 1.95, 5.4), (.5, 1.6, 4.75), (.42, 1.2, 4.3)], .1, bands=2)
        loom([(1.5, 1.5, 6.0), (1.7, 1.45, 5.4), (1.35, 1.1, 4.7)], .05, 4)
        piston((1.85, 1.2, 6.2), (1.5, 1.05, 4.9), .1)
    both(rear)
    greeble((-1.2, 1.1, 5.0), (1.2, 1.5, 6.0), 40, 21, size=(.1, .28))
    hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((1.6, .6, 7.2), (1.6, 2.3, 7.0), (1.2, 2.2, 6.0), (1.3, .7, 5.9))], 'frame', .06, 1)
    greeble((-1.6, 1.6, 5.9), (1.6, 2.5, 7.1), 46, 14)


def head():
    with at(0, -1.7, 7.5, rx=5, s=1.12):
        # skull and jaw
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.28, -.28, -.26), (.34, .1, -.24), (.38, -.22, .06), (.34, .34, .08), (.18, -.4, -.2))], 'dark', .018, 0)
        for s in (-1, 1):
            # two slanted eyes set back under the brow
            slab([(s * a, b) for a, b in ((.045, -.045), (.29, .005), (.33, .075), (.06, .03))], .06, 'lamp', .008, .006, y=-.335, z=0)
            # brow and crown: flat facets meeting on a centre ridge
            hull([(s * a, y, z) for a, y, z in ((0, -.56, .05), (0, -.4, .3), (.4, -.27, .1), (.3, -.18, .32), (0, -.5, .1), (.42, -.2, .16))], 'cream', .014, 0)
            hull([(s * a, y, z) for a, y, z in ((.03, -.32, .31), (.29, -.14, .33), (.2, .34, .4), (.03, .4, .42), (.42, -.16, .12), (.4, .3, .14), (.03, .0, .44))], 'cream', .016, 0)
            # cheek guards
            hull([(s * a, y, z) for a, y, z in ((.32, -.38, -.05), (.44, -.12, .02), (.42, .16, .02), (.2, -.47, -.2), (.3, -.32, -.34), (.4, .04, -.26))], 'cream', .014, 0)
            rect(s * .32, -.4, -.17, .03, .1, .06, 'gap', 0)
            cyl(s * .46, .08, .08, .1, .1, 'gun', 'x')
            cyl(s * .5, .08, .08, .05, .06, 'steel', 'x')
            # swept fins
            hull([(s * a, y, z) for a, y, z in ((.44, -.02, .1), (.5, .2, .06), (.47, .42, .2), (.56, .62, .52), (.5, .3, .3), (.47, .56, .5))], 'dark', .01, 0)
        tube([(.5, .2, .16), (.56, .34, .82)], .011, 'steel', 6)
        # chin: vented muzzle
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.13, -.5, -.08), (.17, -.36, -.05), (.1, -.5, -.3), (.14, -.3, -.36))], 'gun', .014, 0)
        for i in range(3):
            rect(0, -.51, -.13 - i * .06, .15, .022, .03, 'gap', 0)
        # sensor ridge
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.045, -.5, .16), (.05, -.3, .4), (.05, .36, .5), (.05, .42, .34))], 'dark', .01, 0)


def carapace():
    c, r = (0, 1.75, 6.95), (3.5, 3.05, 3.1)
    # structural shell with ribs
    prof = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(8, 91, 6)]
    old, S.xf = S.xf, S.xf @ Matrix.Translation(c) @ Matrix.Diagonal((r[0] * .87, r[1] * .87, r[2] * .87, 1))
    lathe([(max(a, 0), b) for a, b in prof], 'frame', 64)
    S.xf = old

    def spot(lon, lat, lift=0):
        a, b = math.radians(lon), math.radians(lat)
        d = V((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
        p = V([c[i] + d[i] * r[i] for i in range(3)])
        n = V([d[i] / r[i] for i in range(3)]).normalized()
        return p + n * lift, n, d

    def on(lon, lat, lift=0):
        p, n, _ = spot(lon, lat, lift)
        up = V((0, 0, 1)) if n.z < .95 else V((0, 1, 0))
        x = up.cross(n).normalized()
        z = n.cross(x)
        return at(*p, m=Matrix((x, -n, z)).transposed().to_4x4())
    # rim
    for i in range(26):
        lon = -140 + i * 280 / 25
        with on(lon, 11, -.12):
            box(0, 0, 0, .76, .34, .46, 'dark' if i % 3 else 'gun', .03, taper=(.9, .8))
            if i % 3 == 1:
                box(0, -.2, .02, .4, .1, .2, 'gun', .015)
    # machinery visible in the gaps
    rnd = random.Random(5)
    for i in range(420):
        lon, lat = rnd.uniform(-175, 180), rnd.choice((rnd.uniform(14, 24), rnd.uniform(47, 57), rnd.uniform(18, 82), rnd.uniform(18, 82)))
        with on(lon, lat, -.24):
            w, h = rnd.uniform(.12, .42), rnd.uniform(.12, .5)
            box(0, 0, 0, w, rnd.uniform(.12, .34), h, rnd.choice(('frame', 'dark', 'dark', 'gun')), .018)
    for lon in (22, 67, 111, 156, -22, -67, -111, -156):
        for d, m, q in ((-2.2, 'blood', .055), (1.6, 'copper', .035)):
            tube([spot(lon + d + k * (4 if lon > 0 else -4) * .4, 14 + k * 11, .1)[0] for k in range(5)], q, m, 8)
    # toast tiles: a lower ring, an upper ring and a cap
    ring1 = [(0, 41, 1.95, 1.8), (45, 35, 1.7, 1.55), (-45, 35, 1.7, 1.55), (89, 32, 1.75, 1.55), (-89, 32, 1.75, 1.55), (133, 33, 1.65, 1.55), (-133, 33, 1.65, 1.55), (180, 34, 1.8, 1.55)]
    ring2 = [(29, 67, 1.25, 1.0), (-29, 67, 1.25, 1.0), (86, 63, 1.5, 1.15), (-86, 63, 1.5, 1.15), (146, 64, 1.45, 1.1), (-146, 64, 1.45, 1.1)]
    for i, (lon, lat, w, h) in enumerate(ring1 + ring2 + [(0, 89, 1.3, 1.25)]):
        _, _, d = spot(lon, lat)
        k = .78 if i < 8 else .66
        if i == 14:
            o = [(math.cos(math.radians(a)) * w / 2, math.sin(math.radians(a)) * h / 2) for a in range(20, 380, 60)]
        else:
            o = [(-w / 2, -h * .36), (-w * .3, -h / 2), (w * .3, -h / 2), (w / 2, -h * .36), (w / 2 * k, h * .42), (w * .2, h / 2), (-w * .2, h / 2), (-w / 2 * k, h * .42)]
        bread(o, .5 if i else .6, ellipsoid(c, r, d, spin=S.rnd.uniform(-3, 3), lift=-.02 + .06 * (i % 2)), crust=.13, seed=i * 5, amp=.075, dome=.05, peel=.62 if i == 0 else .42 if i < 14 else 0)
    # clamps that hold the tiles
    for lon, lat in ((22, 27), (-22, 27), (65, 24), (-65, 24), (109, 24), (-109, 24), (155, 24), (-155, 24)):
        with on(lon, lat, .2):
            hull([(x, y, z) for x, z in ((-.17, -.34), (.17, -.34), (.13, .34), (-.13, .34)) for y in (.3, -.1)] + [(0, -.2, -.1)], 'dark', .025, 0)
            bolt(0, -.17, -.1, .06)
            box(0, .0, .36, .3, .3, .1, 'gun', .015)
    for lon, lat in ((0, 62), (50, 52), (-50, 52), (111, 50), (-111, 50), (180, 52)):
        with on(lon, lat, .16):
            cyl(0, 0, 0, .2, .4, 'dark', 'y', .03, 8)
            bolt(0, -.2, 0, .09)
    # front jaw bracket below the centre tile
    with on(0, 19, .2):
        slab([(-.95, .42), (-.62, .5), (-.38, .16), (.38, .16), (.62, .5), (.95, .42), (.82, -.12), (.42, -.42), (-.42, -.42), (-.82, -.12)], .36, 'cream', .08, .025, 0, y=.2, seg=1)
        slab([(-.36, -.3), (.36, -.3), (.44, .02), (-.44, .02)], .07, 'dark', .03, .01, y=-.15)
        rect(0, -.23, -.14, .5, .06, .02, 'gap', 0)
        for s in (-1, 1):
            bolt(s * .68, -.17, .16, .05)
            rect(s * .62, -.165, -.08, .16, .04, .02, 'gap', 0)


def shoulder():
    c, r = (3.4, -.5, 6.5), (1.5, 1.6, 1.3)
    hull([(x, y, z) for x, y, z in ((2.2, -1.1, 6.9), (2.2, 1.1, 6.9), (4.1, -.95, 6.6), (4.1, .95, 6.6), (3.6, -.8, 7.45), (3.6, .8, 7.45), (2.5, -.9, 7.6), (2.5, .9, 7.6))], 'frame', .05, 1)
    greeble((2.2, -1.25, 6.45), (4.1, -.9, 7.2), 36, 21, size=(.12, .36))
    greeble((2.3, -.9, 6.2), (3.9, .9, 6.7), 36, 22)
    bread([(-1.0, -.95), (-.35, -1.1), (.25, -.8), (.78, -1.0), (.86, -.3), (.8, .6), (.35, .8), (-.85, .75), (-1.05, .2)], .4, ellipsoid(c, r, (.0, -.6, 1.0)), crust=.13, seed=71, amp=.08, dome=.05, peel=.5)
    bread([(-.85, -.8), (0, -.95), (.8, -.75), (.85, .4), (.4, .6), (-.6, .6), (-.9, .25)], .4, ellipsoid(c, r, (1.0, -.12, .32)), crust=.13, seed=72, amp=.08, dome=.04, peel=.45)
    bread([(-1.0, -.8), (.9, -.8), (1.0, .4), (.5, .75), (-.8, .7)], .36, ellipsoid(c, r, (.25, .95, .6)), crust=.13, seed=73, amp=.07, peel=.35)
    # cream cheek plate under the front edge
    with at(3.1, -1.5, 6.72, rx=9, rz=6):
        slab([(-.72, -.02), (-.4, -.46), (.42, -.5), (.92, -.12), (.88, .36), (.4, .5), (-.5, .42)], .26, 'patch', .08, .025, 2, seg=1)
    with at(4.32, -.35, 6.45, rz=78, rx=6):
        slab([(-.8, .1), (-.6, -.4), (.6, -.4), (.8, .1), (.6, .36), (-.6, .36)], .24, 'teal', .08, .025, 2, seg=1)
    for y in (-.9, .55):
        with at(4.7, y, 7.05, ry=52):
            box(0, 0, 0, .3, .3, .5, 'dark', .03)
            bolt(0, -.16, 0, .06)


def arm():
    a, b = (3.25, -.35, 6.5), (4.25, -.7, 5.5)
    joint(3.25, -.35, 6.45, .5, .9, 'y')
    with aim(a, b):
        hull([(x, y, z) for x, y, z in ((-.36, -.4, .15), (.36, -.4, .15), (.4, .36, .15), (-.4, .36, .15), (-.3, -.34, 1.05), (.3, -.34, 1.05), (.3, .3, 1.05), (-.3, .3, 1.05))], 'dark', .04, 2, trim='gun')
        slab([(-.3, .28), (.26, .22), (.3, .8), (.08, .98), (-.28, .9)], .12, 'dark', .05, .02, 1, y=-.38)
    piston((3.7, .05, 6.4), (4.5, -.15, 5.5), .1)
    hose([(3.7, -1.05, 6.45), (4.4, -1.35, 6.2), (4.95, -1.3, 5.7), (4.85, -1.15, 5.2)], .14, bands=1)
    loom([(3.2, -.8, 6.3), (3.5, -1.1, 5.8), (3.95, -1.1, 5.3)], .05, 4)


def forearm():
    a, b = (4.25, -.7, 5.5), (4.85, -2.0, 3.95)
    joint(4.25, -.7, 5.5, .5, 1.2, 'x')
    with aim(a, b, up=(-.35, -1, .3)), at(s=1.32):
        L = (V(b) - V(a)).length / 1.32
        hull([(x, y, z) for z, k in ((.3, .8), (.75, 1), (1.45, .92)) for x, y in ((-.42 * k, -.34 * k), (.42 * k, -.34 * k), (.46 * k, .4 * k), (-.46 * k, .4 * k))], 'dark', .04, 2, trim='gun')
        greeble((-.45, -.42, .3), (.45, -.3, 1.5), 22, 31, size=(.1, .28))
        # armour sleeves
        for s in (-1, 1):
            with at(s * .5, 0, .82, rz=s * 78):
                slab([(-.42, -.5), (.34, -.58), (.44, .3), (.2, .56), (-.36, .5)], .18, 'patch', .06, .022, 2, seg=1)
        with at(0, -.42, .7):
            slab([(-.3, -.36), (.3, -.36), (.36, .22), (.16, .46), (-.16, .46), (-.36, .22)], .16, 'cream', .06, .02, 2, seg=1)
        vent(0, -.4, 1.32, .44, .34, 3)
        joint(0, 0, L - .1, .32, .7, 'x', 'gun')
        # fist
        hull([(x, y, z) for x, y, z in ((-.36, -.3, L), (.36, -.3, L), (.36, .32, L), (-.36, .32, L), (-.34, -.42, L + .5), (.34, -.42, L + .5), (.3, .3, L + .55), (-.3, .3, L + .55))], 'dark', .035, 1)
        for i in range(4):
            x = -.29 + i * .193
            box(x, -.46, L + .36, .17, .22, .3, 'gun', .025)
            box(x, -.36, L + .62, .165, .34, .2, 'dark', .025)
            box(x, -.1, L + .7, .15, .26, .16, 'gun', .02)
            bolt(x, -.58, L + .36, .035)
        hull([(-.42, -.3, L + .12), (-.56, -.38, L + .2), (-.5, -.52, L + .5), (-.32, -.52, L + .5), (-.36, -.24, L + .5)], 'dark', .025)
        slab([(-.24, -.1), (.24, -.1), (.2, .12), (-.2, .12)], .08, 'cream', .03, .012, y=-.36, z=L + .16)
    hose([(4.85, -1.0, 5.3), (5.35, -1.2, 4.9), (5.3, -1.6, 4.4)], .1)


def shield():
    """Two layered wings folded along a spine. The fist holds it by a bar across the back, with the forearm behind it."""
    with at(GRIP.x, GRIP.y - 1.2, GRIP.z + .35):
        for s, k, mats in ((1, 1, ('cream', 'patch', 'teal')), (-1, .82, ('teal', 'patch', 'cream'))):
            def o(pts):
                return [(s * a * k, b) for a, b in pts]
            with at(rz=s * 13):
                slab(o([(0, -3.15), (.5, -2.75), (1.28, -1.55), (1.5, .85), (1.28, 2.15), (.72, 2.7), (0, 2.35)]), .3, 'dark', .1, .03, 1, y=.3, trim='gun')
                plates = ([(.2, .98), (1.3, .8), (1.12, 2.02), (.66, 2.46), (.2, 2.2)], [(.2, .84), (1.33, .66), (1.2, -1.22), (.2, -.78)], [(.2, -.92), (1.14, -1.36), (.48, -2.5), (.2, -2.72)])
                for p, m in zip(plates, mats):
                    slab(o(p), .22, m, .07, .025, 1 if s > 0 else 2, y=.02, seg=1)
                # ochre clamps lock the plates to the backing at each seam
                for a, z in ((1.4, .74), (1.24, -1.3)):
                    box(s * a * k, .06, z, .3, .56, .34, 'ochre', .035)
                    bolt(s * a * k, -.22, z, .06)
                if s > 0:
                    stripes([(.34, 1.1), (.98, 1.0), (.98, 1.24), (.34, 1.34)], .03, y=-.205)
                    text('07', .5, .74, -.224, 1.74)
                    text('CRUST CLASS IV', .1, .7, -.224, -.56)
        # spine with a lit boss
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.2, .05, -2.95), (.28, .05, 2.3), (.12, -.36, -2.5), (.17, -.42, 1.95))], 'dark', .03, 1, trim='gun')
        for z, w in ((1.55, .62), (-1.55, .54)):
            box(0, -.26, z, w, .42, .26, 'ochre', .04)
            for t in (-1, 1):
                bolt(t * w * .32, -.47, z, .045)
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.34, -.2, -.62), (.34, -.2, .82), (.24, -.56, -.5), (.24, -.56, .7))], 'gun', .04)
        vent(0, -.57, .1, .34, .96, 6)
        # back: two rails with a bracket each, and between them the bar in the fist
        for s in (-1, 1):
            hull([(s * .98 + a, y, z) for a in (-.16, .16) for y, z in ((.24, -1.7), (.24, 1.55), (.72, -1.3), (.72, 1.15))], 'frame', .04, 1, trim='gun')
            hull([(s * .98 + a, y, z) for a in (-.11, .11) for y, z in ((.6, -.95), (.6, .25), (1.36, -.55), (1.36, -.15))], 'ochre', .04, 1)
            joint(s * .98, 1.2, -.35, .2, .36, 'x', 'gun')
            piston((s * .98, .72, .95), (s * .98, 1.1, -.12), .075)
            for z in (-1.45, 1.3):
                with at(s * .98, .6, z, rz=180):
                    bolt(0, 0, 0, .06)
        cyl(0, 1.2, -.35, .12, 1.8, 'steel', 'x', .01, 20)
        cyl(0, 1.2, -.35, .16, 1.3, 'rubber', 'x', .02, 20)
        # padding in front of the knuckles, machinery above and below the hand
        hull([(x, y, z) for x in (-.7, .7) for y, z in ((.25, -.95), (.25, .3), (.52, -.8), (.52, .15))], 'rubber', .05)
        greeble((-.8, .3, .4), (.8, .62, 1.5), 30, 41, size=(.12, .34))
        greeble((-.75, .3, -1.7), (.75, .56, -1.05), 18, 42, size=(.12, .3))
        for z in (-1.95, 1.9):
            box(0, .42, z, 1.7, .3, .2, 'dark', .03)


def gun_mount():
    x, y, z = -5.3, .9, 7.95
    joint(x + .1, y, z - .35, .55, 1.3, 'x')
    hull([(x + a, y + b, z + d) for a in (-.6, .62) for b, d in ((1.5, -.6), (1.6, .35), (1.2, .72), (-1.0, .72), (-1.2, .3), (-1.0, -.62))], 'dark', .05, 2, trim='gun')
    greeble((x - .7, y - 1.0, z - .85), (x + .6, y + 1.3, z - .5), 30, 51)
    for s in (-1, 1):  # cheek armour
        with at(x + s * .66, y - .15, z + .02, rz=90 * s):
            slab([(-.95, -.42), (.5, -.5), (1.0, -.1), (.9, .4), (.3, .56), (-.8, .5)], .2, 'patch', .07, .025, 2, seg=1)
    with at(x, y + .2, z + .72):
        box(0, 0, .1, .84, 1.7, .2, 'dark', .04, 2, taper=(.8, .9))
    # sight
    with at(x + .42, y - .3, z + 1.06):
        box(0, 0, 0, .42, 1.5, .36, 'dark', .04, 1, taper=(.8, .94))
        box(0, .1, -.24, .2, .7, .2, 'gun', .02)
        for s in (-1, 1):
            cyl(s * .1, -.77, .02, .075, .08, 'gun', 'y')
            cyl(s * .1, -.8, .02, .055, .06, 'lamp', 'y', 0)
        box(0, -.62, .19, .44, .3, .05, 'cream', .012)
    # magazine and feed
    with at(x - .1, y + 1.1, z - .95, rx=12):
        hull([(a, b, d) for a in (-.42, .42) for b, d in ((-.5, .45), (.5, .45), (.42, -.45), (-.32, -.55))], 'dark', .04, 2, trim='gun')
        vent(0, -.45, -.02, .44, .4, 3)
    hose([(x + .5, y + .9, z - .7), (x + .95, y + .4, z - 1.1), (x + .7, y - .5, z - 1.05), (x + .3, y - .95, z - .7)], .11, bands=2)
    # arm to the back
    hull([(-4.7, 1.3, 7.2), (-4.7, 2.2, 7.1), (-4.7, 1.3, 7.9), (-4.7, 2.2, 7.9), (-1.8, 1.3, 6.3), (-1.8, 2.3, 6.3), (-1.8, 1.3, 7.1), (-1.8, 2.3, 7.1)], 'dark', .05, 2, trim='gun')
    piston((-2.4, .95, 6.3), (-4.8, .9, 7.3), .12)


def gun_barrel():
    x, z = -5.3, 7.95
    S.xf = S.xf @ Matrix.Translation((0, .2, 0))

    def octo(w, h, c, y):
        return [(x + a, y, z + b) for a, b in ((-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c))]
    # housing, shroud, muzzle
    loft([octo(.5, .5, .16, y) for y in (-.45, -.7)] + [octo(.58, .56, .18, -.75), octo(.58, .56, .18, -2.0), octo(.5, .5, .16, -2.12)], 'dark', .025, 1, trim='gun')
    loft([octo(.4, .4, .13, -2.05), octo(.4, .4, .13, -2.3)], 'gun', .02)
    loft([octo(.48, .46, .15, -2.25), octo(.52, .5, .16, -2.35), octo(.5, .48, .16, -4.1), octo(.43, .42, .14, -4.25)], 'dark', .025, 1, trim='gun')
    loft([octo(.35, .35, .12, -4.2), octo(.35, .35, .12, -4.7)], 'gun', .02)
    loft([octo(.46, .46, .16, -4.6), octo(.6, .6, .2, -4.78), octo(.62, .62, .21, -5.45), octo(.55, .55, .19, -5.58), octo(.42, .42, .15, -5.58), octo(.38, .38, .14, -5.05)], 'ochre', .02, 1, trim='gun')
    cyl(x, -5.1, z, .36, .06, 'butter', 'y', 0, 24)
    for a in range(0, 360, 60):  # rails inside the lit bore
        with at(x, -5.25, z, ry=a):
            box(.335, 0, 0, .05, .4, .1, 'gun', .008)
    for k in range(3):
        tube([(x + .37 * math.cos(a * math.tau / 24), -5.2 - k * .1, z + .37 * math.sin(a * math.tau / 24)) for a in range(25)], .022, 'gun', 6)
    # top rail and cream plates
    box(x, -2.4, z + .54, .34, 3.4, .14, 'gun', .02)
    for i in range(9):
        box(x, -.95 - i * .34, z + .63, .3, .16, .07, 'dark', .012)
    for s in (-1, 1):
        with at(x + s * .56, -1.35, z, rz=90 * s):
            slab([(-.5, -.3), (.4, -.36), (.56, 0), (.4, .34), (-.5, .3)], .1, 'cream', .04, .015, 1, seg=1)
        with at(x + s * .5, -3.1, z + .02, rz=90 * s):
            vent(0, 0, 0, 1.0, .34, 1)
            for k in range(4):
                box(-.36 + k * .24, -.1, 0, .05, .06, .3, 'dark', .008)
        with at(x + s * .61, -5.1, z, rz=90 * s):
            slab([(-.2, -.2), (.2, -.2), (.2, .2), (-.2, .2)], .06, 'gun', .03, .01)
            vent(0, -.03, 0, .26, .28, 2)
    # underslung recuperator
    cyl(x, -2.6, z - .66, .17, 2.6, 'gun', 'y', .02, 16)
    for y in (-1.5, -2.6, -3.7):
        box(x, y, z - .58, .5, .16, .3, 'dark', .02)
    hose([(x, -1.6, z - .95), (x, -2.4, z - 1.0), (x, -3.3, z - .95), (x, -3.75, z - .7)], .085, 'blood', bands=2)


def thigh():
    joint(1.5, 0, 4.5, .55, .5, 'x', 'gun')
    log((1.55, -.12, 4.62), (3.0, -.28, 4.7), .55, 61, squash=(1, .92))
    hull([(1.4, -.35, 4.0), (1.4, .75, 4.0), (1.4, .75, 4.75), (3.1, -.25, 4.0), (3.1, .6, 4.0), (3.1, .6, 4.75), (2.2, .8, 4.9)], 'frame', .05, 1)
    greeble((1.5, .3, 3.9), (3.0, .85, 5.0), 34, 62)
    # cowl over the hip
    with at(2.1, -.2, 5.28, ry=13):
        hull([(-.85, -.85, 0), (.8, -.95, -.1), (.95, .8, -.1), (-.85, .8, 0), (-.72, -.68, .26), (.55, -.72, .24), (.62, .6, .24), (-.7, .6, .26), (1.02, -.8, -.42), (1.05, .7, -.42)], 'cream', .045, 2, seg=1)
        box(-.1, .75, -.05, 1.2, .3, .3, 'dark', .03)
    with at(1.55, -.86, 4.98, rx=-8, ry=6):
        slab([(-.36, -.3), (.3, -.4), (.42, .22), (-.3, .3)], .16, 'teal', .05, .02, 1, seg=1)
    piston((1.6, -.62, 4.12), (3.0, -.68, 4.2), .12)
    piston((1.6, .55, 4.2), (3.0, .5, 4.35), .11)
    # inner hanging pod
    with at(2.25, -.55, 3.55, ry=-10):
        hull([(x, y, z) for x in (-.34, .34) for y, z in ((-.3, .52), (.4, .52), (-.36, -.42), (.3, -.62), (-.1, -.68))], 'dark', .035, 2, trim='gun')
        vent(0, -.37, .0, .4, .46, 4)
    hose([(1.55, -.55, 4.35), (1.9, -.95, 4.05), (2.45, -.95, 4.0), (2.9, -.75, 4.15)], .09)


def shin():
    k, a = V((3.15, -.2, 4.45)), V((4.0, 0, 1.3))
    joint(k.x, k.y - .05, k.z, .56, 1.5, 'y')
    # bones
    with aim(k, a):
        L = (a - k).length
        hull([(x, y, z) for z, w in ((.35, .4), (1.2, .5), (2.4, .42), (3.0, .34)) for x in (-w, w) for y in (-w * .7, w * .9)], 'frame', .05, 1)
        greeble((-.55, -.5, .4), (.55, .55, 2.9), 60, 71)
        for s in (-1, 1):
            piston((s * .56, .25, .5), (s * .46, .15, 2.95), .13)
            piston((s * .3, -.5, 1.4), (s * .26, -.4, 3.0), .085, .5)
    # knee yoke
    with at(3.25, -.55, 4.95, rx=-10, ry=8):
        hull([(x, y, z) for x in (-.62, .62) for y, z in ((-.35, -.2), (.55, -.2), (-.2, .26), (.45, .26))], 'dark', .045, 2, trim='gun')
        for s in (-1, 1):
            box(s * .5, -.32, -.3, .24, .3, .62, 'dark', .03)
            bolt(s * .5, -.48, -.36, .07)
    # toast greaves
    bread([(-.5, -.95), (-.15, -1.1), (.25, -.86), (.55, -1.0), (.68, -.65), (.86, .5), (.66, .88), (0, .96), (-.7, .86), (-.82, .35)], .42, sheet(3.62, -.98, 3.98, rx=13, ry=-14, rz=-6, bend=.2, curl=.03), crust=.13, seed=81, amp=.08, dome=.08, peel=.5)
    bread([(-.5, -1.0), (.05, -1.15), (.48, -.85), (.6, .5), (.3, .82), (-.42, .78), (-.6, .2)], .38, sheet(4.55, .02, 3.72, rx=12, ry=-5, rz=72, bend=.18), crust=.13, seed=82, amp=.08, dome=.05, peel=.55)
    log((4.25, -.35, 3.1), (4.4, -.3, 2.05), .33, 83, squash=(1, .8))
    # inner calf plate
    with at(3.02, -.72, 2.95, ry=-17, rz=-20, rx=4):
        slab([(-.36, -.95), (.12, -1.1), (.42, -.7), (.4, .62), (.05, .95), (-.42, .7)], .26, 'cream', .08, .025, 2, seg=1)
    with at(2.86, .15, 3.2, rz=-88, ry=0, rx=-6):
        slab([(-.5, -.9), (.4, -1.0), (.52, .5), (.1, .8), (-.5, .62)], .18, 'dark', .06, .025, 2, trim='gun')
    # calf pack
    with at(3.95, .95, 3.2, rx=-8, ry=-14):
        hull([(x, y, z) for x in (-.55, .55) for y, z in ((-.4, -1.0), (.25, -.9), (.55, .1), (.35, .9), (-.4, .95))], 'patch', .045, 2, seg=1)
        with at(0, .15, -.95, rx=14):
            nozzle(.34, .5)
    hose([(2.95, -.78, 3.9), (2.7, -.95, 3.3), (3.15, -1.0, 2.7), (3.25, -.8, 2.1), (3.5, -.75, 1.6)], .1, bands=2)
    loom([(3.4, -.7, 2.6), (3.7, -.85, 2.0), (3.8, -.7, 1.4)], .05, 4)
    # shin guard under the toast
    with at(3.86, -.74, 2.62, rx=6, ry=-15):
        slab([(-.34, -.42), (.34, -.42), (.46, .3), (.2, .46), (-.2, .46), (-.46, .3)], .2, 'dark', .06, .022, 2, trim='gun')
        vent(0, -.2, -.06, .36, .3, 3)


def foot():
    x0 = 4.0
    joint(x0, 0, 1.3, .42, 1.5, 'x')
    joint(x0, -.05, 1.3, .34, 1.7, 'y', 'gun')
    # ankle cuff
    with at(x0, -.55, 1.78, rx=-26):
        loft([[(x, y, z) for x, y in ((-w, d), (-w * .72, -d), (w * .72, -d), (w, d))] for w, d, z in ((1.0, .5, -.42), (.92, .46, .1), (.68, .3, .36))], 'cream', .045, 2, 2)
        slab([(-.42, -.24), (.42, -.24), (.34, .1), (-.34, .1)], .1, 'dark', .04, .015, y=-.46, z=-.02)
    # hub
    with at(x0, 0, 0):
        lathe([(1.02, .06), (1.1, .16), (1.1, .5), (.98, .62), (.98, .74), (.8, .95), (.5, 1.1)], 'dark', 12, bevel=.03)
        for i in range(12):
            with at(rz=i * 30 + 15):
                rect(0, -1.08, .3, .34, .07, .08, 'lamp', 0)
                rect(0, -1.08, .45, .34, .05, .08, 'lamp', 0)
                box(0, -1.05, .56, .46, .16, .08, 'gun', .015)
        greeble((-.8, -.8, .75), (.8, .8, 1.15), 34, 91, size=(.12, .34))
        for ang, L, W, big in ((0, 2.6, 1.2, 1), (66, 2.35, 1.12, 0), (-66, 2.35, 1.12, 0), (140, 2.1, 1.1, 0), (-140, 2.1, 1.1, 0)):
            with at(rz=ang):
                toe(L, W, big)


def toe(L, W, big):
    w = W / 2
    # sole, wedge, top armour
    hull([(s * a, y, z) for s in (-1, 1) for a, y, z in ((w * .94, -.75, .02), (w * .94, -L + .16, .02), (w * .8, -L, .1), (w * .8, -L + .04, .24), (w * .94, -.75, .3))], 'gun', .025)
    hull([(s * a, y, z) for s in (-1, 1) for a, y, z in ((w, -.72, .2), (w, -L + .3, .2), (w * .78, -L + .08, .3), (w * .74, -L + .34, .58), (w * .7, -1.02, 1.0), (w * .8, -.72, .98), (w, -.9, .66))], 'cream', .04, 2, 1, trim='gun')
    slope = math.degrees(math.atan2(.42, L - 1.36))
    with at(0, -(L - .34 + 1.02) / 2, .79, rx=slope - 90):
        n = (L - 1.36) / 2 + .1
        if big:
            slab([(-.2, -n * 1.25), (.2, -n * 1.25), (.27, n), (-.27, n)], .16, 'teal', .05, .02, 1, y=.08, seg=1)
            for s in (-1, 1):
                rect(s * .38, -.02, .05, .12, n * 1.2, .05, 'gun')
        else:
            slab([(-.3, -n * .8), (.3, -n * .8), (.26, n * .8), (-.26, n * .8)], .07, 'ochre', .03, .014, y=.0)
            rect(0, -.075, 0, .3, .06, .02, 'gap', 0)
    joint(0, -.78, .98, .19, W * .72, 'x', 'gun')
    for s in (-1, 1):
        bolt(s * w * .62, -L + .03, .2, .045)
        piston((s * .28, -.42, 1.12), (s * .28, -1.2, .92), .07, .5)


def build():
    rig()
    for name, fns in dict(hips=[pelvis], torso=[torso], head=[head], dome=[carapace], padL=[shoulder], armL=[arm], foreL=[forearm], shield=[shield], cannon=[gun_mount],
                          barrel=[gun_barrel], thighL=[thigh], shinL=[shin], footL=[foot]).items():
        with part(name):
            for f in fns:
                f()
