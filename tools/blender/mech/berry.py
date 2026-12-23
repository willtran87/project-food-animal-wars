"""Berry frame: a slender high-waisted bat of blade armour, with berries caged in its joints. Modelled in world space, facing -Y, about 10 m tall.

Everything on the +X side is mirrored. +X is the mech's left: the arm with the thorn blade and the shield; -X carries the rifle.
Hard parts and colours follow the original Nightwing art: rusting grey steel, orange cables, amber lamps, magenta tendons.
"""
from hs import *  # noqa: F401,F403
from hs import Matrix, S, V, aim, curve, at, bolt, box, cyl, greeble, hose, hull, inset2, joint, lathe, loft, loom, node, nozzle, part, piston, rect, shard, slab, strap, stripes, text, tube, vent
from organic import Web, blackberry, blob, blueberry, bramble, leaf, taper, thorn
import math
import random

LIFT, WAIST, SIZE = .5, 6.35, .92  # the upper body is modelled around the waist and then set on longer legs
ELBOW, WRIST = V((2.85, -.35, 6.3)), V((3.3, -1.15, 4.85))
HIP, KNEE, ANKLE = V((.9, 0, 5.85 + LIFT)), V((2.02, -.95, 3.9)), V((2.75, .15, 1.4))
FRONT = V((.1, -1, .2))  # the way the forearm's front plate looks
SHIELD = ELBOW + (WRIST - ELBOW).normalized()  # on the forearm's own axis: the shield is part of the arm
GRIP = V((3.36, -1.36, 4.42))  # middle of the closed hand
UP1, UP2, LO1, LO2 = V((1.0, .95, 8.2)), V((2.75, 1.25, 9.2)), V((.95, 1.0, 7.2)), V((3.0, 1.5, 7.25))


def lifted(p):
    return V((p[0] * SIZE, p[1] * SIZE, WAIST + LIFT + (p[2] - WAIST) * SIZE))


def rig():
    node('root', (0, 0, 0))
    node('hips', (0, 0, 5.85 + LIFT), 'root')
    node('torso', lifted((0, 0, WAIST)), 'hips')
    node('head', lifted((0, -.55, 8.75)), 'torso')
    for name, p, up in (('pad', lifted((1.95, -.1, 8.1)), 'torso'), ('arm', lifted((2.1, -.1, 7.9)), 'torso'), ('fore', lifted(ELBOW), 'arm'), ('wingU', lifted(UP1), 'torso'), ('tipU', lifted(UP2), 'wingU'),
                        ('wingD', lifted(LO1), 'torso'), ('tipD', lifted(LO2), 'wingD'), ('thigh', HIP, 'hips'), ('shin', KNEE, 'thigh'), ('foot', ANKLE, 'shin')):
        side = up not in ('torso', 'hips')
        node(name + 'L', p, up + 'L' if side else up)
        node(name + 'R', (-p[0], p[1], p[2]), up + 'R' if side else up, name + 'L')
    node('shield', lifted(SHIELD), 'foreL')
    # weapons: origin at the grip, pointing forwards
    node('blaster', lifted((-GRIP.x, GRIP.y, GRIP.z)), 'foreR')
    node('bramble', lifted(GRIP), 'foreL')


def both(f):
    """Run a builder for +X, then mirrored for -X, inside one node."""
    f()
    old, S.xf = S.xf, S.xf @ Matrix.Diagonal((-1, 1, 1, 1))
    f()
    S.xf = old


def cord(pts, r=.06, bands=0):
    """Orange cable in machined collars."""
    hose(pts, r * .74, 'cable', 'gun', bands)


def window(w, h, mat='lamp', frame='plate'):
    """A lit pane in a chamfered frame, facing -Y."""
    c = min(w, h) * .3
    o = [(-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)]
    i = inset2(o, min(w, h) * .2)
    slab(i, .03, mat, .004, 0, y=-.02)
    for k in range(8):
        j = (k + 1) % 8
        hull([(a, y, b) for a, b in (o[k], o[j], i[j], i[k]) for y in (.04, -.05)] + [((o[k][0] + i[j][0]) / 2, -.07, (o[k][1] + i[j][1]) / 2)], frame, .006)


# ------------------------------------------------------------------ body
def pelvis():
    hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.34, -.4, 5.35), (.52, -.5, 5.95), (.5, .5, 6.05), (.34, .5, 5.4), (.2, 0, 5.1))], 'frame', .04, 1)
    greeble((-.45, -.62, 5.2), (.45, -.4, 6.1), 30, 4, size=(.08, .24))
    greeble((-.5, .35, 5.2), (.5, .7, 6.0), 26, 5, size=(.1, .28))
    # the long blade between the legs, with a shorter pair behind it
    shard((0, -.62, 6.3), (0, -.72, 4.05), (0, -1, .1), .3, .2, 'plum', .05, .22, .45, inlay='plate', bolts=4)
    for z, w in ((5.95, .2), (5.7, .17)):
        rect(0, -.92, z, w, .035, .02, 'gap', 0)

    def side():
        joint(.72, 0, 5.85, .4, .5, 'x', 'dark')
        shard((.24, -.55, 6.25), (.42, -.66, 4.6), (.45, -1, 0), .2, .13, 'plate', .06, .25, .5)
        # hip leaves fanning outwards over the joint
        shard((.32, -.42, 6.35), (1.25, -.72, 5.15), (.5, -1, .5), .3, .16, 'plate', .1, .3, .5, inlay='plum')
        shard((.4, -.1, 6.42), (1.62, -.2, 5.55), (.55, -.2, 1), .3, .16, 'plum', .12, .3, .5)
        shard((.35, .3, 6.35), (1.3, .75, 5.2), (.5, 1, .5), .3, .16, 'plate', .1, .3, .5, inlay='plum')
        with at(.5, -.72, 5.62, rz=24, rx=4):
            window(.2, .3)
        cord([(.3, -.5, 6.1), (.62, -.85, 5.8), (.9, -.62, 5.55), (1.0, -.35, 5.75)], .055)
        cord([(.3, .5, 6.0), (.75, .8, 5.7), (1.0, .5, 5.6)], .055)
        taper([(.28, -.42, 6.2), (.62, -.62, 5.75), (.95, -.45, 5.42), (1.1, -.2, 5.3)], .085, .05, 'tendon', 10, .1, .2, 3)
        loom([(.2, -.5, 5.5), (.4, -.75, 5.1), (.62, -.45, 4.95), (.8, -.1, 5.3)], .035, 3, 'rubber')
    both(side)
    # tail blades
    shard((0, .58, 6.2), (0, 1.05, 4.5), (0, 1, .2), .26, .16, 'plum', .06, .25, .5, inlay='plate')
    for s in (-1, 1):
        shard((s * .22, .5, 6.0), (s * .5, .95, 4.85), (s * .4, 1, 0), .18, .12, 'plate', .06)


def torso():
    # spine: vertebrae with tendons to either side
    for i in range(6):
        z, k = 6.15 + i * .19, 1 - .05 * abs(i - 2)
        hull([(sx * a * k, y, z + d) for sx in (-1, 1) for a, y, d in ((.2, -.14, -.075), (.26, .16, -.075), (.2, -.14, .06), (.26, .16, .06), (.1, .42, -.02), (.12, -.24, 0))], 'dark' if i % 2 else 'gun', .018)
    core = [(.36, -.3, 6.95), (.62, -.52, 7.5), (.72, -.5, 8.2), (.5, -.25, 8.55), (.6, .5, 8.5), (.66, .62, 7.6), (.36, .45, 6.95)]
    hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in core], 'frame', .04, 1)
    greeble((-.62, -.7, 7.0), (.62, -.45, 8.3), 60, 8, size=(.08, .26))
    # breastbone blade, and a glowing seam on either side of it
    shard((0, -.86, 8.62), (0, -.78, 6.55), (0, -1, .12), .3, .24, 'plum', .09, .3, .42, inlay='plate', bolts=4)
    for z, w in ((8.2, .2), (7.98, .24)):
        rect(0, -1.23 + (8.2 - z) * .1, z, w, .03, .02, 'gap', 0)

    def side():
        taper([(.3, -.3, 6.1), (.44, -.5, 6.5), (.36, -.52, 6.95), (.4, -.5, 7.3)], .1, .07, 'tendon', 12, .1, .25, 1)
        taper([(.34, .3, 6.1), (.5, .3, 6.55), (.52, .4, 7.1)], .1, .07, 'tendon', 12, .1, .25, 2)
        tube([(.13, -.98, 7.05), (.2, -1.02, 7.5), (.26, -.98, 8.0), (.24, -.86, 8.4)], .035, 'juice', 8)
        # ribs closing to a point at the waist
        for i in range(4):
            shard((.78 - i * .05, -.18, 7.38 - i * .22), (.07, -.82 + i * .05, 6.98 - i * .2), (.35, -1, .25), .13, .09, 'plate' if i % 2 == 0 else 'dark', .12, .35, .6, bolts=0)
        # blueberries in a clawed cradle
        c, d = V((.66, -.86, 7.72)), V((.42, -1, .1)).normalized()
        with at(*c, m=(d.to_track_quat('Z', 'X').to_matrix().to_4x4())):
            lathe([(.2, -.34), (.4, -.22), (.5, .0), (.47, .06), (.4, .03), (.34, -.12), (0, -.2)], 'dark', 24, bevel=.012)
            lathe([(.38, -.06), (.2, -.12), (0, -.13)], 'juice', 24)
            lathe([(.5, -.03), (.545, 0), (.53, .06), (.47, .075), (.46, .03)], 'plate', 24, bevel=.01)
            for i in range(6):
                a = math.tau * i / 6 + .3
                blueberry((.27 * math.cos(a), .27 * math.sin(a), .1 + .03 * (i % 2)), .165 + .015 * (i % 3), (math.cos(a) * .7, math.sin(a) * .7, 1), i)
            blueberry((0, .02, .22), .19, (-.3, .3, 1), 9)
            for i in range(4):
                a = math.tau * i / 4 + .75
                e = V((math.cos(a), math.sin(a), 0))
                strap([e * .5 + V((0, 0, -.1)), e * .57 + V((0, 0, .12)), e * .46 + V((0, 0, .3)), e * .26 + V((0, 0, .39))], .1, .05, 'blade', lambda p, e=e: e + V((0, 0, .8)), .12)
        # collar leaves, layered from the breastbone out to the shoulder
        shard((.14, -.8, 8.08), (1.62, -.9, 8.62), (.1, -1, .35), .27, .16, 'plate', .08, .34, .4, sweep=-.03, inlay='plum')
        shard((.22, -.62, 8.5), (1.35, -.55, 9.15), (.1, -1, .8), .22, .14, 'plum', .08, .34, .45, sweep=-.03)
        shard((.35, -.72, 7.35), (1.45, -.72, 7.18), (.3, -1, -.1), .2, .13, 'plate', .12, .3, .5, sweep=.03)
        # shoulder yoke
        hull([(x, y, z) for x, r, m in ((.5, .42, 8.0), (1.6, .3, 7.98)) for y, z in ((-r, m - r), (r * 1.2, m - r), (-r, m + r * .8), (r * 1.2, m + r * .8))], 'dark', .035, 2, trim='gun')
        joint(1.78, 0, 7.98, .42, .5, 'x')
        with at(1.12, -.4, 7.86, rx=8, rz=8):
            window(.36, .24)
        greeble((.7, -.42, 7.4), (1.5, .4, 7.75), 34, 12, size=(.08, .24))
        cord([(.7, -.5, 7.3), (1.2, -.85, 7.3), (1.6, -.62, 7.6), (1.62, -.35, 7.9)], .06, 1)
        cord([(.55, -.55, 8.35), (1.0, -.95, 8.12), (1.4, -.7, 7.72), (1.7, -.4, 7.7)], .05)
        taper([(.6, -.3, 7.1), (1.05, -.62, 7.22), (1.5, -.55, 7.55), (1.85, -.3, 7.72)], .1, .06, 'tendon', 12, .1, .25, 5)
        # flank
        shard((.6, .1, 7.7), (.5, .25, 6.45), (1, 0, .1), .3, .14, 'plate', .1, .3, .5, inlay='dark')
        # wing roots on the back
        joint(UP1.x, UP1.y, UP1.z, .34, .5, 'y')
        joint(LO1.x, LO1.y, LO1.z, .3, .5, 'y')
        hull([(x, y, z) for x, y in ((.3, .45), (.3, 1.05), (1.05, .7), (1.05, 1.1)) for z in (7.05, 8.35)], 'dark', .04, 2, trim='gun')
        # engines
        with at(.42, 1.28, 7.3, rx=24, ry=-6):
            hull([(x, y, z) for x in (-.3, .3) for y, z in ((-.3, -.05), (.3, -.05), (.26, .75), (-.3, .8))], 'plate', .035, 2)
            with at(0, 0, -.04):
                nozzle(.27, .5)
        cord([(.7, 1.1, 8.1), (.85, 1.5, 7.7), (.62, 1.5, 7.2), (.4, 1.0, 6.7)], .06, 1)
        loom([(.3, 1.1, 8.2), (.16, 1.42, 7.6), (.2, 1.1, 6.9), (.2, .5, 6.4)], .04, 4)
        # tall fins behind the head, with a lit pane, and the lamp drums of the original
        shard((.5, .62, 8.3), (1.02, 1.0, 10.05), (.55, -1, .1), .27, .15, 'plum', .03, .3, .55, sweep=.02, inlay='plate')
        shard((.3, .72, 8.4), (.55, 1.15, 9.75), (.3, -1, .1), .2, .12, 'plate', .03, .3, .55)
        with at(.72, .46, 8.86, ry=16, rz=28, rx=-12):
            window(.15, .42)
        with aim((1.18, .35, 8.62), (1.72, .1, 8.92)):
            lathe([(.13, -.3), (.2, -.26), (.2, .3), (.24, .34), (.24, .46), (.19, .5)], 'dark', 20, bevel=.012)
            for z in (-.1, .1):
                lathe([(.2, z - .03), (.225, z - .03), (.225, z + .03), (.2, z + .03)], 'plate', 20)
            lathe([(.185, .44), (.185, .49), (0, .52)], 'lamp', 20)
    both(side)
    # backbone cover
    shard((0, .98, 8.7), (0, .75, 6.5), (0, 1, .1), .26, .16, 'plate', .12, .3, .5, inlay='plum', bolts=4)
    greeble((-.4, .6, 7.0), (.4, 1.0, 8.3), 40, 14, size=(.1, .28))
    cyl(0, -.3, 8.6, .22, .3, 'dark', bevel=.02)
    for i in range(3):
        cyl(0, -.36, 8.58 + i * .07, .19 - i * .015, .04, 'steel', bevel=.008)


def head():
    """A narrow helmet: a V-shaped visor under a beaked brow, ear blades and two long horns."""
    with at(0, -.62, 8.98, rx=4, s=.92):
        hull([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.2, -.22, -.24), (.27, .16, -.2), (.31, -.14, .1), (.27, .34, .14), (.1, -.34, -.26), (.1, .3, .3))], 'dark', .014)
        for s in (-1, 1):
            q = lambda p: [(s * a, y, z) for a, y, z in p]
            slab([(s * a, b) for a, b in ((.0, -.075), (.27, .055), (.29, .115), (.0, -.005))], .07, 'juice', .006, .004, y=-.27)
            hull(q([(0, -.5, .0), (0, -.36, .2), (.33, -.2, .15), (.3, -.1, .3), (0, -.42, .06), (.35, -.1, .2)]), 'plum', .01)  # brow
            hull(q([(.015, -.28, .23), (.26, -.06, .31), (.15, .4, .36), (.015, .46, .4), (.34, -.06, .2), (.32, .32, .14), (.015, .0, .42)]), 'plate', .012)
            hull(q([(.3, -.24, .02), (.35, -.04, .06), (.33, .2, .04), (.08, -.42, -.22), (.13, -.3, -.38), (.31, .06, -.2), (.2, -.36, -.08)]), 'plate', .01)  # cheek
            hull(q([(.02, -.42, -.12), (.09, -.38, -.13), (.02, -.46, -.3), (.07, -.38, -.34), (.02, -.3, -.4)]), 'plum', .008)
            cyl(s * .36, .08, .06, .085, .09, 'gun', 'x')
            cyl(s * .4, .08, .06, .045, .05, 'lamp', 'x', 0)
            # ear blades swept back, horns rising in a curve
            shard((s * .33, .05, .1), (s * .62, .5, .62), (s * 1, -.4, 0), .1, .05, 'plate', .03, .3, .6, bolts=0)
            taper([(s * .16, -.16, .3), (s * .3, -.24, .52), (s * .42, -.18, .8), (s * .42, -.02, 1.12)], .062, .006, 'blade', 9, .06, power=.8)
        shard((0, -.3, .3), (0, .55, .68), (0, -.4, 1), .06, .07, 'plum', .06, .3, .6, bolts=0)
        for i in range(3):
            rect(0, -.445, -.17 - i * .045, .09, .02, .02, 'gap', 0)


# ------------------------------------------------------------------ arms
def shoulder():
    c = V((2.3, -.42, 8.0))
    hull([(x, y, z) for x, r in ((1.75, .34), (2.35, .26)) for y in (-r, r) for z in (8.0 - r, 8.0 + r)], 'frame', .03, 1)
    blackberry(c, (.56, .5, .54), 36, 3)
    # claws of the cage
    out = lambda p: V(p) - c
    for a, z0, z1 in ((-38, .62, -.4), (18, .66, -.55), (66, .6, -.45)):
        d = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        strap([c + V((0, .1, .62)) * .9, c + d * .46 + V((0, 0, .5)), c + d * .66, c + d * .52 + V((0, 0, z1))], .11, .05, 'blade', out, .1)
    # layered leaves above, one hanging below
    shard((1.62, -.55, 8.42), (3.75, -.72, 8.82), (.05, -.75, 1), .36, .2, 'plate', .1, .3, .5, sweep=-.03, inlay='plum', bolts=4)
    shard((1.6, -.1, 8.62), (3.4, .02, 9.38), (-.1, -.55, 1), .34, .18, 'plum', .1, .3, .5, inlay='plate')
    shard((1.7, .35, 8.5), (3.2, .85, 8.78), (0, .7, 1), .3, .16, 'plate', .1, .3, .5)
    shard((2.35, -.15, 7.75), (3.3, -.5, 6.95), (.9, -.7, .55), .24, .13, 'plate', .12, .3, .5, inlay='plum')
    shard((1.95, -.72, 7.7), (2.62, -1.08, 7.02), (.3, -1, .3), .16, .1, 'plum', .1)
    leaf((2.62, -.7, 8.5), (3.15, -1.2, 8.15), (.1, -.7, 1), .62, 4)
    cord([(1.7, -.35, 8.35), (1.95, -.95, 8.3), (1.85, -1.05, 7.85), (1.9, -.6, 7.6)], .05, 1)


def arm():
    a, b = V((2.2, -.1, 7.85)), ELBOW
    with aim(a, b):
        L = (b - a).length
        hull([(x, y, z) for z, k in ((.15, 1), (.7, .8), (L - .25, .62)) for x in (-.2 * k, .2 * k) for y in (-.2 * k, .24 * k)], 'dark', .025, 2, trim='gun')
        greeble((-.22, -.24, .2), (.22, .24, L - .4), 34, 31, size=(.07, .2))
        shard((0, -.22, .1), (0, -.2, L + .12), (0, -1, 0), .2, .12, 'plate', .06, .35, .6, inlay='plum')
        shard((.2, .06, .15), (.24, .1, L - .05), (1, .1, 0), .17, .1, 'plate', .06, .35, .6)
        piston((-.24, -.06, .2), (-.2, -.02, L - .12), .06)
        taper([(-.12, .22, .05), (-.2, .3, .6), (-.1, .24, L)], .085, .06, 'tendon', 10, .1, .25, 4)
    cord([(2.35, -.35, 7.7), (2.95, -.62, 7.35), (3.1, -.6, 6.75), (2.95, -.6, 6.4)], .055, 1)
    joint(ELBOW.x, ELBOW.y, ELBOW.z, .27, .62, 'x')


def forearm():
    a, b = ELBOW, WRIST
    with aim(a, b, up=FRONT):
        L = (b - a).length
        hull([(x, y, z) for z, k in ((.1, .75), (.45, 1), (L - .35, .8), (L, .55)) for x in (-.22 * k, .22 * k) for y in (-.2 * k, .22 * k)], 'dark', .025, 2, trim='gun')
        greeble((-.24, -.25, .3), (.24, .25, L - .3), 40, 33, size=(.07, .2))
        shard((.05, -.24, L - .05), (.02, -.3, -.55), (0, -1, 0), .2, .13, 'plate', .05, .35, .6, inlay='plum')  # points back past the elbow
        shard((.24, .02, L - .1), (.36, .1, -.3), (1, 0, 0), .19, .11, 'plate', .06, .35, .6)
        shard((-.22, .02, .2), (-.2, 0, L + .1), (-1, 0, 0), .16, .1, 'plum', .06, .35, .6)
        with at(.0, -.36, .72, rz=0):
            window(.13, .3)
        piston((-.12, .27, .15), (-.1, .22, L - .1), .055)
        joint(0, 0, L, .16, .4, 'x', 'gun')
        # hand: three jointed talons and a thumb, half closed round a grip
        hull([(x, y, z) for x, y, z in ((-.2, -.13, L + .06), (.2, -.13, L + .06), (-.23, -.16, L + .42), (.23, -.16, L + .42), (-.18, .12, L + .06), (.18, .12, L + .06), (-.2, .1, L + .44), (.2, .1, L + .44))], 'dark', .025, 1)
        shard((0, -.15, L + .02), (0, -.17, L + .5), (0, -1, 0), .17, .07, 'plate', .02, .4, .7, bolts=0)
        for i in range(4):
            x = -.18 + i * .12
            for p, q, r in (((x, -.1, L + .42), (x * 1.15, -.3, L + .66), .058), ((x * 1.15, -.3, L + .66), (x * 1.1, -.2, L + .92), .05)):
                with aim(p, q):
                    d = (V(q) - V(p)).length
                    hull([(u, v, w) for w, k in ((0, 1), (d, .8)) for u in (-r * k, r * k) for v in (-r * k, r * k)], 'gun' if r > .055 else 'dark', .01)
                cyl(*q, r * 1.05, r * 2.3, 'steel', 'x', .006, 12)
            taper([(x * 1.1, -.2, L + .92), (x, -.04, L + 1.04), (x * .9, .16, L + 1.0), (x * .85, .3, L + .86)], .055, .006, 'blade', 9, .05, power=.8)
        with aim((-.2, .0, L + .15), (-.32, .22, L + .4)):
            hull([(u, v, w) for w, k in ((0, 1), (.36, .8)) for u in (-.06 * k, .06 * k) for v in (-.06 * k, .06 * k)], 'gun', .01)
        taper([(-.32, .22, L + .4), (-.26, .36, L + .56), (-.1, .4, L + .68), (.04, .34, L + .74)], .06, .006, 'blade', 9, .05, power=.8)
        # bramble wound round the arm, with a small cluster at the elbow
        n = 26
        bramble([((.5 - .16 * i / n) * math.cos(i * .52 + 2.4), (.5 - .16 * i / n) * math.sin(i * .52 + 2.4), -.2 + i * (L + .1) / n) for i in range(n)], .075, .034, 20, 5, .3)
        blackberry((.34, -.12, .1), .2, 16, 7, (1, -.4, 0), -.7)
        leaf((.34, -.1, .3), (.72, -.4, .55), (.4, -1, -.3), .42, 8)
    cord([(2.75, -.62, 6.35), (2.7, -1.05, 6.0), (2.85, -1.25, 5.5), (3.05, -1.2, 5.2)], .045, 1)


# ------------------------------------------------------------------ legs
def thigh():
    with aim(HIP, KNEE):
        L = (KNEE - HIP).length
        joint(0, 0, 0, .36, .66, 'x')
        # collars above and below the cage, and the bone behind it
        lathe([(.2, .18), (.36, .24), (.42, .36), (.36, .46), (.22, .42)], 'dark', 14, bevel=.02)
        lathe([(.24, L - .72), (.34, L - .66), (.36, L - .5), (.26, L - .34), (.18, L - .2)], 'dark', 14, bevel=.02)
        hull([(x, y, z) for x in (-.13, .13) for y, z in ((.42, .3), (.62, .5), (.62, L - .8), (.36, L - .45), (.3, .3), (.3, L - .5))], 'gun', .025, 1)
        greeble((-.2, .4, .4), (.2, .66, L - .6), 26, 41, size=(.07, .22))
        c, r = V((0, -.06, 1.12)), V((.52, .5, .74))
        blackberry(c, r, 54, 11)
        for i, (a, z, q) in enumerate(((-12, 1.56, .16), (22, 1.66, .17), (52, 1.52, .15), (8, 1.82, .14), (-40, 1.7, .13), (38, 1.86, .13))):
            d = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
            k = math.sqrt(max(0, 1 - ((z - c.z) / r.z / 1.12) ** 2)) * .58
            blueberry(c + d * k + V((0, 0, z - c.z)), q, d + V((0, 0, .3)), i)
        out = lambda p: V((p[0], p[1], 0)) - V((0, -.06, 0))

        def rib(a, z0=.34, z1=L - .5, w=.085, mat='blade', fat=1.12):
            d = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
            z = [z0 + (z1 - z0) * k for k in (0, .2, .45, .7, 1)]
            strap([d * (.36 if k in (0, 4) else (.5 + .14 * math.sin(math.pi * (z[k] - z0) / (z1 - z0))) * fat) + V((0, -.03, z[k])) for k in range(5)], w, .05, mat, out)
        for a in (-150, -104, -62, -22, 30, 84, 128, 172):
            rib(a)
        for z in (.62, 1.72):  # hoops
            k = .64 if z < 1 else .6
            tube([(k * math.cos(t * math.tau / 20), k * math.sin(t * math.tau / 20) - .04, z + .05 * math.sin(t * math.tau / 10)) for t in range(21)], .025, 'gun', 7)
        # leaves over the cage: a cap, an outer blade that runs past the knee, an inner one
        shard((.02, -.36, -.12), (-.06, -.62, 1.28), (0, -1, 0), .36, .16, 'plum', .1, .28, .55, inlay='plate', bolts=4)
        shard((.32, -.18, .0), (.5, -.42, 2.75), (1, -.55, 0), .34, .17, 'plate', .16, .34, .5, inlay='plum', bolts=4)
        shard((-.34, -.1, .2), (-.42, -.3, 2.2), (-1, -.45, 0), .26, .14, 'plate', .16, .34, .5)
        shard((.18, .4, .1), (.2, .62, 2.1), (.25, 1, 0), .32, .15, 'plate', .14, .34, .5, inlay='plum')
        shard((.0, -.5, 2.5), (.1, -.62, 1.42), (0, -1, 0), .2, .12, 'plate', .1, .3, .6)  # comes up from the knee
        leaf((.42, -.4, .28), (.95, -.72, .12), (.2, -1, -.2), .62, 2)
        leaf((.3, -.55, .2), (.5, -1.05, -.2), (0, -1, -.8), .46, 6)
        cord([(-.3, -.2, .1), (-.72, -.35, .7), (-.7, -.2, 1.6), (-.32, -.1, 2.2)], .05, 1)
        taper([(.2, .3, .15), (.62, .3, .9), (.55, .3, 1.7), (.2, .2, 2.4)], .085, .05, 'tendon', 11, .1, .25, 6)
        piston((-.16, .72, .3), (-.12, .5, L - .1), .065)


def shin():
    with aim(KNEE, ANKLE):
        L = (ANKLE - KNEE).length
        joint(0, 0, 0, .29, .7, 'x')
        hull([(x, y, z) for z, k in ((.12, .9), (.6, 1.1), (1.5, .8), (L - .1, .55)) for x in (-.18 * k, .18 * k) for y in (-.18 * k, .26 * k)], 'dark', .025, 2, trim='gun')
        greeble((-.24, -.24, .25), (.24, .34, L - .5), 54, 52, size=(.07, .22))
        # kneecap pointing up, long shin blade pointing down
        shard((0, -.36, .42), (0, -.52, -.72), (0, -1, 0), .23, .15, 'plum', .06, .35, .55, inlay='plate')
        shard((0, -.28, .28), (.02, -.3, L + .1), (0, -1, 0), .26, .16, 'plate', .05, .22, .5, inlay='plum', bolts=4)
        for s in (-1, 1):
            shard((s * .24, .04, .2), (s * .2, .1, L - .15), (s, -.15, 0), .22, .12, 'plate' if s > 0 else 'plum', .07, .28, .5)
            piston((s * .16, .34, .25), (s * .1, .2, L - .25), .05)
        with at(0, -.42, 1.08, rx=2):
            window(.11, .34)
        # calf: a caged cluster and the heel thruster
        blackberry((0, .34, .74), (.24, .26, .36), 24, 21, (0, 1, 0), -.45)
        for a in (-60, 0, 60):
            d = V((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
            strap([V((0, .1, .24)) + d * .16, V((0, .3, .5)) + d * .3, V((0, .32, .86)) + d * .32, V((0, .16, 1.24)) + d * .12], .07, .04, 'blade', lambda p, d=d: d, .3)
        shard((0, .36, 1.0), (0, .62, 2.3), (0, 1, 0), .22, .12, 'plate', .02, .3, .5)
        # bramble
        n = 30
        bramble([((.5 - .16 * i / n) * math.cos(i * .42 + .6), (.55 - .18 * i / n) * math.sin(i * .42 + .6) + .03, -.35 + i * (L - .1) / n) for i in range(n)], .088, .04, 22, 9, .34)
        leaf((.3, -.25, .2), (.78, -.55, -.12), (.1, -1, .2), .56, 3)
        leaf((.32, -.1, .12), (.7, -.1, -.35), (.3, -1, .1), .44, 5)
        cord([(-.24, .1, -.15), (-.46, -.1, .4), (-.36, -.05, 1.1), (-.18, .05, 1.6)], .045, 1)
    # heel thruster, square to the ground so the exhaust goes straight down
    with at(2.72, .52, 1.78, rx=10):
        hull([(x, y, z) for x in (-.17, .17) for y, z in ((-.24, .5), (.1, .62), (.18, .05), (-.2, .0))], 'dark', .022, 1, trim='gun')
        lathe([(.2, .06), (.23, .03), (.23, -.06), (.2, -.08)], 'plate', 18, bevel=.01)
        nozzle(.2, .36)
        with at(0, .19, .3, rz=180, rx=-8):
            stripes([(-.13, -.15), (.13, -.15), (.13, .15), (-.13, .15)], .03)


def foot():
    a, tip = ANKLE, V((2.86, -.5, .02))
    joint(a.x, a.y, a.z, .21, .52, 'x')
    with aim(a, tip):
        L = (tip - a).length
        hull([(x, y, z) for z, k in ((.05, 1), (.5, .8), (L - .25, .12)) for x in (-.16 * k, .16 * k) for y in (-.16 * k, .18 * k)], 'dark', .018, 1, trim='gun')
        tube([(-.1, -.16, .3), (-.06, -.17, .7), (0, -.1, L - .2)], .035, 'juice', 7)
        tube([(.1, -.16, .3), (.06, -.17, .7), (0, -.1, L - .2)], .035, 'juice', 7)
        shard((0, -.18, -.3), (0, -.06, L), (0, -1, 0), .2, .15, 'plate', .05, .35, .55, inlay='plum')
        for s in (-1, 1):
            shard((s * .17, -.02, -.12), (s * .01, .0, L), (s, -.3, 0), .17, .1, 'plate', .06, .35, .55)
            shard((s * .2, -.1, .1), (s * .32, -.32, .85), (s, -.6, 0), .1, .06, 'plum', .04, .35, .6, bolts=0)
        shard((0, .18, -.05), (0, .02, L - .03), (0, 1, 0), .17, .1, 'blade', .05, .35, .55, bolts=0)
    # heel spur
    shard((2.74, .3, 1.25), (2.72, .92, .03), (0, 1, .25), .12, .1, 'blade', .1, .3, .7, bolts=0)
    piston((2.74, .36, 1.3), (2.73, .66, .75), .04)


# ------------------------------------------------------------------ wings
def beam(p, q, w0, w1, seed=0, plate='plate'):
    """One section of the leading edge: a boxed spar with a leaf on top, a ram in front and cables behind."""
    with aim(p, q, up=(0, -1, 0)):
        L = (V(q) - V(p)).length
        hull([(x, y, z) for z, w in ((.12, w0), (L - .1, w1)) for x in (-w, w) for y in (-w * .8, w * .8)], 'dark', .02, 2, trim='gun')
        greeble((-w0, -w0, .2), (w0, w0, L - .2), int(12 * L), 60 + seed, size=(.05, .16))
        piston((0, -w0 * 1.25, .16), (0, -w1 * 1.2, L - .12), w1 * .42)
        tube([(w0 * .5, w0, .1), (w0 * .9, w0 * 1.5, L * .5), (w1 * .5, w1, L - .05)], .04, 'cable', 8)
    up = (V(q) - V(p)).cross(V((0, 1, 0))).normalized()
    up = up if up.z > 0 else -up
    a, b = V(p) + up * w0 * .9, V(q) + up * w1 * 1.0
    shard(a, a.lerp(b, 1.16), up + V((0, -.35, 0)), w0 * 1.5, w0 * .7, plate, .05, .3, .5, bolts=2, inlay='plum' if plate == 'plate' else 'plate')


def knuckle(p, r, w):
    joint(*p, r, w, 'y')
    for s in (-1, 1):
        cyl(p[0], p[1] + s * (w / 2 + r * .2), p[2], r * .3, .04, 'lamp', 'y', 0, 14)


def inner(a, b, seed):
    beam(a, b, .19, .16, seed)
    m = V(a).lerp(V(b), .5)
    taper([V(a) + V((0, -.2, -.1)), m + V((.1, -.28, -.26)), V(b) + V((-.1, -.2, -.12))], .1, .07, 'tendon', 12, .1, .25, seed)
    cord([V(a) + V((.1, -.3, .1)), m + V((0, -.42, .3)), V(b) + V((-.2, -.26, .2))], .045, 1)


def wing(spar, tip, fingers, seed, holes, scale=1.):
    """Outer wing: the leading edge from the joint to the blade at its tip, and the skin under it."""
    w = [(.17 - .06 * i / (len(spar) - 1)) * scale for i in range(len(spar))]
    for i in range(len(spar) - 1):
        beam(spar[i], spar[i + 1], w[i], w[i + 1], seed + i, 'plate' if i != 1 else 'plum')
    for i, p in enumerate(spar):
        knuckle(p, (.27 if i == 0 else .19 - .02 * i) * scale, (.5 if i == 0 else .4) * scale)
    end = V(spar[-1])
    d = (V(tip) - end).normalized()
    shard(end - d * .25, tip, (0, -1, .15), .2 * scale, .1, 'blade', .0, .22, .6, sweep=-.05, bolts=4)
    shard(end + V((0, .08, .08)), V(end).lerp(V(tip), .62) + V((.1, .1, .26)), (0, -.5, 1), .12 * scale, .08, 'plate', .05, .3, .6)
    with at(*(end + V((-.16, -.16, -.12))), ry=-10, rx=8):
        lathe([(.1, .14), (.15, .1), (.15, -.02), (.12, -.05)], 'plate', 16, bevel=.01)
        nozzle(.14 * scale, .3 * scale)
    web = Web(fingers, (0, -1, .05), .3, .1, seed)
    web.skin(holes=holes)
    web.bones(.1 * scale, .026, skip=(len(fingers) - 1,))
    for i in range(len(fingers) - 1):
        web.vein(i, .5, .5, .12, .9, .034 * scale, 4, seed=seed + i)
        if i:
            f = web.fingers[i]
            e = (f[-1] - f[-5]).normalized()
            shard(f[-1] - e * .12, f[-1] + e * .5 * scale, (0, -1, 0), .06, .05, 'blade', .04, .3, .7, bolts=0)
    # stitches across an old tear
    f = web
    for k in range(7):
        t = .42 + k * .07
        a, b = f.at(1, .36 + .02 * (k % 2), t), f.at(1, .5, t + .03)
        tube([a + V((0, -.03, 0)), a.lerp(b, .5) + V((0, -.06, 0)), b + V((0, -.03, 0))], .012, 'gun', 5)


def wing_up():
    inner(UP1, UP2, 1)


def wing_up2():
    j = UP2
    spar = [j, (4.55, 1.2, 9.72), (6.35, 1.08, 9.42), (7.85, .95, 8.55)]
    wing(spar, (8.95, .82, 7.35), [
        [j, (2.98, 1.3, 8.5), (3.2, 1.32, 7.75)],
        [j, (3.55, 1.32, 8.25), (4.35, 1.36, 6.7)],
        [j, (4.5, 1.26, 8.55), (5.6, 1.24, 7.55), (6.15, 1.2, 6.65)],
        [j, (4.55, 1.2, 9.55), (6.3, 1.1, 9.2), (7.6, 1.0, 8.3)]], 3, (0, 1, 1))
    leaf((4.2, 1.02, 9.5), (4.35, .8, 8.8), (0, -1, .1), .7, 1)


def wing_low():
    inner(LO1, LO2, 5)


def wing_low2():
    j = LO2
    spar = [j, (4.55, 1.45, 7.2), (6.0, 1.32, 6.45), (7.0, 1.2, 5.45)]
    wing(spar, (7.75, 1.1, 4.25), [
        [j, (3.12, 1.55, 6.7), (3.3, 1.56, 6.0)],
        [j, (3.6, 1.55, 6.35), (4.2, 1.58, 5.0)],
        [j, (4.4, 1.46, 6.5), (5.2, 1.44, 5.6), (5.6, 1.4, 4.75)],
        [j, (4.5, 1.42, 7.05), (5.9, 1.32, 6.28), (6.8, 1.24, 5.3)]], 8, (0, 1, 0), .9)


# ------------------------------------------------------------------ gear
def shield():
    """The forearm's armour grown into a folded wing: three blades to each side of a long keel that runs down the arm and past the hand."""
    with aim(ELBOW, WRIST, up=FRONT), at(0, -.62, 1.0, ry=180):
        # backing, then blades that hang from the top edge and overlap like the fingers of a folded wing
        slab([(0, -2.2), (.55, -1.5), (1.0, -.2), (1.08, .95), (.7, 1.45), (-.7, 1.45), (-1.08, .95), (-1.0, -.2), (-.55, -1.5)], .16, 'dark', .06, .02, 2, y=.18, trim='gun')
        for s in (-1, 1):
            for i, (x0, z0, x1, z1, w, m, n) in enumerate(((1.0, 1.42, 1.5, -1.0, .36, 'plate', None), (.66, 1.5, 1.0, -1.95, .4, 'plum', 'plate'), (.3, 1.55, .42, -2.75, .4, 'plate', 'plum'))):
                shard((s * x0, .06 - .075 * i, z0), (s * x1, .06 - .075 * i, z1), (0, -1, 0), w, .13, m, .025, .45, .72, inlay=n, bolts=4, hip=.68)
            # top edge: two blades swept outwards, with a hooked claw at the corner
            shard((s * .05, -.2, 1.42), (s * 1.75, -.02, 1.98), (0, -1, .25), .27, .16, 'plate', .02, .35, .7, inlay='plum', bolts=4)
            taper([(s * 1.2, .0, 1.5), (s * 1.55, -.06, 1.42), (s * 1.78, -.08, 1.12), (s * 1.8, -.06, .74)], .09, .008, 'blade', 9, .07, power=.8)
            cord([(s * .22, -.24, 1.2), (s * .56, -.36, .85), (s * .46, -.36, .25), (s * .2, -.28, -.05)], .055)
            with at(s * .74, -.13, .98):
                window(.2, .12)
        shard((0, -.2, 1.75), (0, -.14, -3.05), (0, -1, 0), .25, .24, 'plum', .03, .28, .6, inlay='plate', bolts=4)
        # boss: a clawed cluster
        with at(0, -.36, .52, rx=90):
            lathe([(.24, -.14), (.36, -.08), (.38, .06), (.3, .12), (.22, .06)], 'dark', 12, bevel=.014)
        blackberry((0, -.44, .52), (.27, .2, .27), 22, 31, (0, -1, 0), -.2)
        for a in (40, 140, 220, 320):
            d = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
            c = V((0, -.4, .52))
            strap([c + d * .4 + V((0, .1, 0)), c + d * .4 + V((0, -.12, 0)), c + d * .26 + V((0, -.24, 0)), c + d * .1 + V((0, -.27, 0))], .09, .045, 'blade', lambda p, c=c: V(p) - c + V((0, -.2, 0)), .12)
        for i in range(5):
            box(0, .16, 1.2 - i * .55, .5, .12, .12, 'gun', .015)
    with aim(ELBOW, WRIST, up=FRONT):
        L = (WRIST - ELBOW).length
        # clamps round the back of the forearm
        for z, r in ((.32, .5), (1.22, .46)):
            pts = [(r * 1.12, -.5, z)] + [(r * math.cos(math.radians(k)), r * math.sin(math.radians(k)), z) for k in range(-10, 191, 25)] + [(-r * 1.12, -.5, z)]
            strap(pts, .24, .07, 'plate', lambda p, z=z: V(p) - V((0, 0, z)))
            for k in (20, 160):
                with at(r * 1.14 * math.cos(math.radians(k)), r * 1.14 * math.sin(math.radians(k)), z, rz=k + 90):
                    bolt(0, 0, 0, .04)
            for t in (-1, 1):
                box(t * r * 1.1, -.42, z, .16, .22, .34, 'gun', .02)
        # the bar in the hand
        for t in (-1, 1):
            hull([(t * .46 + x, y, L + z) for x in (-.05, .05) for y, z in ((-.42, .45), (-.42, 1.0), (.1, .62), (.1, .82))], 'plate', .02, 1)
        cyl(0, .03, L + .72, .065, 1.04, 'steel', 'x', .008, 14)
        # brambles grow through the blades and lash them to the arm
        n = 30
        bramble([((.6 + .05 * math.sin(i)) * math.cos(i * .5 + .6), -.33 + .84 * math.sin(i * .5 + .6), 1.42 + i * .55 / n) for i in range(n)], .085, .04, 20, 9, .34)
        leaf((.3, -1.1, 1.7), (.75, -1.35, 2.0), (.1, -1, 0), .5, 12)


def octo(w, h, c, y, z=0):
    return [(a, y, z + b) for a, b in ((-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c))]


def cluster(c):
    """What feeds the plain rifle."""
    blackberry(c, (.25, .5, .25), 40, 41, (0, 0, 1), -.75)


def runner():
    """A bramble that has grown along the underside of the barrel."""
    n = 26
    bramble([((.3 - .06 * i / n) * math.cos(i * .5 + 3.6), -1.5 - i * .11, .5 + (.34 - .06 * i / n) * math.sin(i * .5 + 3.6)) for i in range(n)], .045, .02, 14, 13, .2)
    leaf((-.24, -1.7, .3), (-.62, -2.05, .1), (-.4, 0, 1), .4, 14)


def blaster(main='plate', second='plum', glow='juice', feed=cluster, growth=runner):
    """Long juice rifle: a berry cluster feeds a glowing core that shows between stepped armour blocks.
    main and second: its paint. feed models what sits in the cradle on top, growth what has taken hold of the barrel."""
    # grip and guard
    hull([(x, y, z) for x in (-.07, .07) for y, z in ((-.1, .3), (.12, .3), (.2, -.32), (.02, -.36))], 'rubber', .02)
    tube([(0, -.12, .02), (0, -.34, -.02), (0, -.42, .12), (0, -.4, .26)], .025, 'gun', 7)
    # receiver
    loft([octo(.2, .24, .08, 1.0, .5), octo(.25, .3, .1, .82, .5), octo(.25, .3, .1, -1.0, .5), octo(.2, .24, .08, -1.16, .5)], 'dark', .02, 2, trim='gun')
    for s in (-1, 1):
        with at(s * .25, -.1, .5, rz=90 * s):
            slab([(-.8, -.18), (.5, -.22), (.86, .02), (.6, .22), (-.6, .2)], .09, main if s > 0 else second, .04, .015, 2, seg=1)
        with at(s * .27, .62, .52, rz=90 * s):
            window(.34, .16)
    # stock
    for z in (.36, .64):
        tube([(0, .9, z), (0, 2.0, z - .1)], .06, 'gun', 10, straight=True)
    hull([(x, y, z) for x in (-.11, .11) for y, z in ((1.75, .78), (2.12, .82), (2.2, .1), (2.05, -.02), (1.8, .3))], main, .03, 1)
    # the cluster that feeds it, in a clawed cradle on top
    hull([(x, y, z) for x in (-.18, .18) for y, z in ((.85, .78), (-.6, .78), (.7, .9), (-.45, .9))], 'gun', .02, 1)
    c = V((0, .12, 1.12))
    feed(c)
    for y in (-.3, .12, .52):
        for s in (-1, 1):
            strap([(s * .16, y, .86), (s * .32, y, 1.02), (s * .29, y, 1.26), (s * .08, y, 1.42)], .08, .04, 'blade', lambda p: V((p[0], 0, p[2] - 1.1)), .15)
    tube([(0, -.38, 1.1), (0, -.75, 1.12), (0, -1.0, .92), (0, -1.1, .72)], .1, glow, 12)
    for y, z in ((-.52, 1.12), (-.92, 1.0)):
        cyl(0, y, z, .13, .1, 'gun', 'y', .012, 16)
    # core and barrel blocks: upper and lower jaws stepped down towards the muzzle
    tube([(0, -1.1, .5), (0, -4.7, .5)], .1, glow, 14, straight=True)
    cyl(0, -3.1, .5, .055, 4.6, 'gun', 'y', .01, 14)
    blocks = [(-1.2, -2.05, .24, .2), (-2.12, -2.9, .22, .185), (-2.97, -3.7, .2, .165), (-3.77, -4.45, .175, .145)]
    for i, (y0, y1, w, h) in enumerate(blocks):
        for s in (1, -1):
            o = [(-w, .1), (w, .1), (w, .1 + h * .6), (w * .55, .1 + h), (-w * .55, .1 + h), (-w, .1 + h * .6)]
            m = main if (i + (s < 0)) % 2 == 0 else 'dark'
            loft([[(a * k, y, .5 + s * (.02 + b * k)) for a, b in o] for y, k in ((y0, .9), (y0 - .08, 1), (y1 + .16, 1), (y1, .8))], m, .015, 2 if m == 'dark' else 1, trim='gun')
        for y in (y0 - .03, y1 + .03):
            loft([octo(w * .8, w * .8, w * .25, y + d, .5) for d in (.035, -.035)], 'gun', .01)
        for s in (-1, 1):
            box(s * w * .92, (y0 + y1) / 2, .5, .05, (y0 - y1) * .3, .2, second if i % 2 else 'dark', .012)
    for s in (-1, 1):
        with at(s * .2, -3.35, .5 + .2, rz=90 * s):
            stripes([(-.2, -.06), (.2, -.06), (.14, .07), (-.26, .07)], .02)
    # top rail, sight and carrying handle
    box(0, -1.65, .86, .12, 1.5, .08, 'gun', .012)
    for i in range(7):
        box(0, -1.0 - i * .22, .92, .14, .1, .05, 'dark', .008)
    with at(.0, -1.5, 1.08):
        lathe([(.1, -.42), (.12, -.38), (.1, -.1), (.1, .2), (.14, .32), (.14, .42), (.11, .42)], 'dark', 16, 'y', .008)
        cyl(0, -.41, 0, .1, .03, 'lamp', 'y', 0, 14)
        box(0, 0, -.13, .08, .3, .12, 'gun', .01)
    # muzzle: a lit bore between two blades
    loft([octo(.16, .16, .05, -4.4, .5), octo(.19, .19, .06, -4.5, .5), octo(.17, .17, .055, -5.05, .5), octo(.12, .12, .04, -5.05, .5), octo(.1, .1, .03, -4.7, .5)], 'gun', .01)
    for i in range(3):
        for s in (-1, 1):
            box(s * .185, -4.62 - i * .14, .5, .03, .07, .2, 'gap', 0)
    shard((0, -4.2, .74), (0, -5.75, .66), (0, 0, 1), .13, .08, 'blade', .0, .3, .6, bolts=0)
    shard((0, -4.2, .26), (0, -5.55, .33), (0, 0, -1), .12, .08, 'blade', .0, .3, .6, bolts=0)
    # lines, and what has grown along the underside
    cord([(.12, .4, .22), (.2, -.2, .02), (.16, -.9, .06), (.1, -1.3, .28)], .06, 1)
    loom([(-.12, .3, .22), (-.24, -.5, .06), (-.18, -1.25, .1), (-.1, -1.7, .24)], .03, 3, 'rubber')
    growth()


def thornblade():
    """Two woody runners twisted into a haft that grows into a long hooked blade, its edge wet with juice."""
    lathe([(.09, -.42), (.09, .36)], 'gun', 14, 'y')
    for i in range(6):
        cyl(0, .26 - i * .1, 0, .115, .065, 'rubber', 'y', .01, 12)
    lathe([(.1, -.62), (.17, -.55), (.19, -.42), (.12, -.34)], 'plate', 12, 'y', .012)
    lathe([(.1, .36), (.24, .42), (.27, .62), (.16, .74)], 'plate', 12, 'y', .014)
    cyl(0, .64, 0, .1, .04, 'lamp', 'y', 0, 14)
    for s in (-1, 1):
        shard((0, -.5, s * .16), (0, -1.25, s * .62), (1, 0, .0), .11, .07, 'blade', .0, .3, .6, bolts=0)
    # the blade: a curved spine with a hollow-ground edge underneath
    spine = [V((0, -1.5, .1)), V((0, -2.5, .42)), V((0, -3.6, .46)), V((0, -4.7, .1)), V((0, -5.6, -.7))]
    q = curve(spine, .16 if not S.lite else .3)
    n, rings, edge = len(q), [], []
    for i, p in enumerate(q):
        d = (q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized()
        up, u = V((1, 0, 0)).cross(d), i / (n - 1)
        up = up if up.z > 0 else -up
        w = .5 * min(1, .35 + u * 2.4) * (1 - u ** 3) + .012
        k = .085 * (1 - .75 * u)
        rings.append([p + up * .13 * (1 - u * .8), p + V((k, 0, 0)), p - up * w * .62 + V((k * .45, 0, 0)), p - up * w * .8, p - up * w * .62 - V((k * .45, 0, 0)), p - V((k, 0, 0))])
        edge.append(p - up * w * .84)
    loft(rings, 'blade', .008)
    taper(edge, .05, .012, 'juice', 8, .16)
    # runners
    for s, seed in ((0, 51), (math.pi, 52)):
        m = 30
        pts = []
        for i in range(m):
            u = i / (m - 1)
            y = -.7 - u * (3.9 if s else 3.2)
            j = min(range(n), key=lambda j: abs(q[j].y - y)) if y < -1.5 else 0
            z = q[j].z if y < -1.5 else .1 * max(0, (-y - .7) / .8)
            r = .13 + .1 * math.sin(math.pi * min(1, u * 1.3)) * (1 if u < .77 else .6)
            pts.append((r * math.cos(i * .62 + s), y, z - .02 + r * math.sin(i * .62 + s)))
        bramble(pts, .1, .03, 17, seed, .36)
    for i, u in enumerate((.3, .48, .66, .82)):  # hooked spikes along the back
        p = q[int(u * (n - 1))]
        thorn(p + V((0, 0, .06)), (0, -.35, 1), .42 - i * .06, .07, (0, 1, 0))
    blackberry((0, -.98, .0), (.2, .24, .2), 18, 53, None)
    leaf((.05, -1.3, .2), (.35, -1.6, .55), (.4, .6, 1), .5, 15)
    leaf((-.05, -1.5, .2), (-.42, -1.75, .3), (-.4, .6, 1), .42, 16)


def weapons():
    """Only the gear, for its pictures in the racks."""
    for name, x, f in (('blaster', 30, blaster), ('bramble', 40, thornblade)):
        node(name, (x, 0, 0))
        with part(name), at(x):
            f()


UPPER = dict(torso=torso, head=head, padL=shoulder, armL=arm, foreL=forearm, wingUL=wing_up, tipUL=wing_up2, wingDL=wing_low, tipDL=wing_low2, shield=shield)


def build():
    rig()
    with at(0, 0, LIFT):
        with part('hips'):
            pelvis()
    for name, f in UPPER.items():
        with part(name), at(0, 0, WAIST + LIFT, s=SIZE), at(0, 0, -WAIST):
            f()
    for name, f in dict(thighL=thigh, shinL=shin, footL=foot).items():
        with part(name):
            f()
    for name, f, s in (('blaster', blaster, -1), ('bramble', thornblade, 1)):
        with part(name), at(*lifted((s * GRIP.x, GRIP.y, GRIP.z))):
            f()
