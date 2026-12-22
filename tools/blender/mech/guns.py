"""Guns for the mechs, one function each. They fire along -Y.

Shoulder guns sit on the same pivot and arm as the popcorn gatling: built for the right shoulder, mirrored for the left.
Hand guns are held like the berry rifle: the grip is at the origin and the bore runs half a metre above it.
What slides back when a gun fires is in the part called barrel.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, bread, cyl, greeble, hose, hull, joint, lathe, loft, loom, part, piston, shard, sheet, slab, stripes, strap, tube, vent
from curved import spline
from organic import blob, fan, salmon, taper
from sushi import lampbar, pipe
from melee import O, P, both, cheek, hoop, lit, ring
import math
import random

TAU = math.tau
UP = 30  # how steeply the mortar points up, in degrees


def mount(arm='dark'):
    """The shoulder joint and the arm that carries the gun out from the body."""
    joint(.1, 0, -.35, .5, 1.3, 'x')
    greeble((-.6, -.6, -.9), (.55, 1.1, -.55), 20, 61)
    hull([(.6, .4, -.85), (.6, 1.3, -.95), (.6, .4, -.1), (.6, 1.3, -.1), (3.5, .4, -1.65), (3.5, 1.4, -1.65), (3.5, .4, -.9), (3.5, 1.4, -.9)], arm, .05, 2, trim='gun')
    piston((2.9, .05, -1.65), (.5, 0, -.65), .12)


# ------------------------------------------------------------------ shoulders
def mortar():
    """Bone mortar: a short, wide barrel with a spine grown along it. It throws its shells in a high arc."""
    mount()
    loft([O(.5, .42, .15, -1.3, z=-.1), O(.72, .56, .2, -1.05, z=-.1), O(.76, .58, .2, .55, z=-.1), O(.6, .42, .16, .85, z=-.14)], 'dark', .035, 2, trim='gun')
    for fr, s in both(.74, -.1, .3):  # trunnion plates
        with fr:
            slab([(-.85, -.75), (.8, -.75), (.95, -.3), (.42, .62), (-.42, .62), (-.95, -.3)], .2, 'red', .07, .022, 2, seg=1)
            with at(0, -.2, .12, rx=90):
                lathe([(.4, 0), (.42, .08), (.3, .18), (0, .2)], 'ochre', 24, bevel=.012)
                lathe([(.17, .19), (.13, .26), (0, .27)], 'gun', 6)
    # ready shells in a rack behind
    for i, x in enumerate((-.42, 0, .42)):
        with at(x, 1.15 + .06 * (i % 2), .5, rx=-UP):
            lathe([(0, -.55), (.17, -.5), (.19, -.3), (.19, .2)], 'gun', 14, bevel=.01)
            lathe([(.2, .02), (.21, .05), (.21, .12), (.2, .15)], 'copper', 14)
            blob((0, 0, .36), .2, 'bone', (1, 1, 1.25), .12, i)
            for s in (-1, 1):
                blob((s * .075, -.15, .42), .05, 'gap')
    box(0, 1.1, .32, 1.4, .5, .2, 'dark', .03, 1)
    with part('barrel'), at(0, 0, .32, rx=-UP):
        lathe([(0, -1.35), (.5, -1.3), (.72, -1.05), (.78, -.7), (.74, -.35), (.66, -.2)], 'dark', 28, 'y', .02)
        lathe([(.66, -.25), (.66, 2.5), (.72, 2.55), (.72, 2.7), (.8, 2.78), (.84, 3.1), (.8, 3.25), (.6, 3.25), (.55, 3.1), (.55, .6), (0, .5)], 'gun', 32, 'y', .015)
        lathe([(0, 1.5), (.5, 1.5), (.54, 1.7)], 'butter', 24, 'y')
        for f in (.05, .75, 1.45, 2.15):  # vertebrae clamp round the tube
            hoop([(.62, f - .2), (.8, f - .15), (.84, f), (.8, f + .15), (.62, f + .2)], 'bone', 20, .02)
            with at(0, -f, .78):
                hull([(x, y, z) for x in (-.13, .13) for y, z in ((-.17, 0), (.17, 0), (.2, .3))] + [(x, .34, .52) for x in (-.05, .05)], 'bone', .03)
            for s in (-1, 1):
                taper([P(s * .72, f, .3), P(s * 1.0, f - .06, .18), P(s * 1.1, f - .16, -.12)], .12, .05, 'bone', 9, .1)
        taper([P(0, -.4, .96), P(0, .8, 1.02), P(0, 2.3, .98)], .075, .06, 'tendon', 9, .14, .12, 3)
        for i in range(10):  # teeth round the mouth
            with at(ry=36 * i + 18), at(0, -3.2, .72):
                hull([(x, y, z) for x in (-.09, .09) for y, z in ((.05, -.08), (.05, .1), (-.06, .1))] + [(0, -.3, -.04)], 'bone', .015)
        for fr, s in both(.68, 1.1, -.36):
            with fr:
                stripes([(-.7, -.09), (.7, -.09), (.7, .09), (-.7, .09)], .03)
    for s in (-1, 1):
        piston((s * .5, -.75, -.3), (s * .5, -1.75, .72), .1)
    hose([(-.5, .9, -.35), (-.95, .4, -.7), (-.8, -.5, -.7), (-.45, -.95, -.3)], .1, bands=2)


def puffball(c, r, seed):
    """A ripe spore ball with a torn mouth that glows."""
    blob(c, r, 'cap', (1, 1, 1), .1, seed)
    rnd = random.Random(seed)
    for d in fan(16, seed):
        blob(V(c) + d * r * .97, r * rnd.uniform(.06, .13), 'bone', sub=2)


def toadstool(p, d, r, L, seed):
    """A mushroom growing from p along d."""
    d = V(d).normalized()
    q = V(p) + d * L
    taper([p, V(p) + d * L * .5, q], r * .34, r * .24, 'bone', 10, .08, .06, seed)
    with aim(q - d * r * .1, q + d):
        lathe([(0, .08 * r), (.35 * r, .02 * r), (.92 * r, -.12 * r)], 'bone', 22)
        lathe([(.9 * r, -.13 * r), (1.0 * r, -.06 * r), (.94 * r, .16 * r), (.7 * r, .42 * r), (.36 * r, .58 * r), (0, .62 * r)], 'cap', 22)
        rnd = random.Random(seed)
        for i in range(9):
            a, k = i * 2.4, math.sqrt((i + .4) / 9) * .86
            z = .62 * math.sqrt(max(0, 1 - k ** 2.2)) * r
            blob((k * r * math.cos(a), k * r * math.sin(a), z), r * rnd.uniform(.07, .13), 'bone', (1, 1, .5), sub=2)


def sporelob():
    """Spore lobber: a revolver of ripe puffballs, with toadstools sprouting from the housing."""
    mount()
    loft([O(.5, .5, .16, -1.4), O(.7, .64, .2, -1.15), O(.74, .68, .2, -.35), O(.6, .56, .18, -.2)], 'dark', .03, 2, trim='gun')
    cheek([(-1.2, -.42), (-.45, -.5), (-.3, 0), (-.45, .5), (-1.1, .46)], .72, .1, 'teal', .05, panel=2, bolts=((-1.0, -.28), (-1.0, .3)))
    # frame that holds the drum
    box(0, -.55, .98, .5, 2.3, .2, 'dark', .03, 2)
    box(0, -.55, -.98, .5, 2.3, .16, 'dark', .03, 1)
    loft([O(.52, .9, .2, 1.32), O(.6, 1.0, .24, 1.42), O(.6, 1.0, .24, 1.62), O(.46, .76, .18, 1.8)], 'dark', .025, 1, trim='gun')
    lathe([(.16, -.3), (.16, 1.5)], 'steel', 14, 'y')
    # drum: open tubes, each with a ball in it
    for i in range(6):
        with at(ry=60 * i):
            with at(0, 0, .56):
                lathe([(.29, -.12), (.33, -.08), (.33, .16), (.29, .2)], 'gun', 18, 'y', .01)
                lathe([(.29, .98), (.33, 1.02), (.33, 1.2), (.29, 1.24)], 'gun', 18, 'y', .01)
                puffball(P(0, .32, 0), .3, i)
                puffball(P(0, .82, 0), .29, i + 9)
            box(0, -.56, .3, .1, 1.2, .14, 'gun', .015)
    for f in (-.06, 1.12):
        lathe([(.2, f - .05), (.44, f - .04), (.44, f + .04), (.2, f + .05)], 'dark', 24, 'y', .01)
    with part('barrel'):
        with at(0, 0, .3):
            lathe([(.4, 1.7), (.42, 1.8), (.42, 3.0), (.48, 3.1), (.66, 3.5), (.8, 3.72), (.82, 3.86), (.74, 3.88), (.58, 3.6), (.34, 3.2), (.34, 2.2), (0, 2.1)], 'gun', 30, 'y', .014)
            lathe([(.38, 3.3), (.3, 3.24), (.2, 3.36), (0, 3.4)], 'spore', 26, 'y')
            for i in range(18):  # gills in the mouth
                with at(ry=20 * i):
                    hull([(x, -f, z) for x in (-.018, .018) for f, z in ((3.86, .76), (3.6, .62), (3.24, .36), (3.42, .3), (3.8, .5))], 'cap', 0)
            for f in (2.05, 2.5, 2.95):
                ring(f, .5, 'ochre' if f == 2.5 else 'dark', .14, 22)
            for s in (-1, 1):
                with at(s * .42, -2.28, 0, rz=90 * s):
                    lampbar(.3, .1, 'spore')
    toadstool((.1, .85, .55), (.1, .25, 1), .52, .62, 3)
    toadstool((-.42, .55, .5), (-.75, -.1, 1), .36, .5, 5)
    toadstool((-.2, 1.3, .4), (-.35, .8, .8), .3, .42, 8)
    toadstool((.2, -.9, 1.05), (.35, -.1, 1), .26, .24, 12)
    toadstool((-.12, -1.35, 1.03), (-.4, .1, 1), .2, .2, 14)
    for i, (x, y, z) in enumerate(((-.7, .4, -.2), (-.74, .8, .1), (.5, 1.2, .5), (.3, -1.6, .96))):
        toadstool((x, y, z), (x * 2, 0, .8), .14, .14, 20 + i)
    hose([(-.5, 1.0, -.45), (-.95, .5, -.9), (-.85, -.5, -1.0), (-.4, -1.2, -.95)], .1, 'spore', bands=2)


def toaster():
    """Toaster turret: a battery of launch slots with heated rails, and a clip of slices on top."""
    mount()
    loft([O(.62, .6, .16, -1.4, z=.1), O(.8, .84, .2, -1.15, z=.14), O(.86, .9, .2, 1.5, z=.14), O(.8, .84, .18, 1.62, z=.14)], 'dark', .035, 2, trim='gun')
    for fr, s in both(.86, .15, .14):
        with fr:
            slab([(-1.1, -.62), (1.0, -.7), (1.24, -.2), (1.1, .56), (.6, .72), (-.95, .66), (-1.2, .2)], .16, 'cream' if s < 0 else 'patch', .06, .02, 2, seg=1)
            for i in range(4):
                with at(-.5 + i * .3, -.16, -.12, ry=14):
                    vent(0, 0, 0, .18, .62, 1, 'red', 'butter')
    # two slots with glowing wires on both walls
    for x in (-.4, .4):
        for a in (-1, 1):
            box(x + a * .29, -1.72, .14, .08, .3, 1.3, 'ochre', .012)
            box(x, -1.72, .14 + a * .62, .66, .3, .1, 'ochre', .012)
        box(x, -1.63, .14, .5, .04, 1.16, 'gap', 0)
        for a in (-1, 1):
            for i in range(5):
                box(x + a * .225, -1.72, -.32 + i * .23, .03, .2, .05, 'butter', .006)
    box(0, -1.76, .14, .12, .4, 1.5, 'hazard', .015)
    with part('barrel'):  # slices ready to go, on the carriage that throws them
        for i, x in enumerate((-.4, .4)):
            slice_(x, -1.9, .14, 7 + i, .5, side=1 if i else -1)
    # the clip: upright slices between guide rails
    for i in range(7):
        slice_(0, 1.05 - i * .27, 1.36, 20 + i, .52)
    for s in (-1, 1):
        for z, w in ((1.2, .09), (1.62, .07)):
            box(s * .68, .24, z, w, 2.2, .1, 'gun', .015)
        for y in (1.25, .24, -.8):
            box(s * .68, y, 1.3, .12, .14, .86, 'dark', .015)
    for y in (1.36, -.92):
        box(0, y, 1.3, 1.46, .1, .8, 'dark', .02, 1)
    with at(0, -1.0, 1.3):
        lampbar(.8, .1)
    piston((-.95, .9, -.2), (-.95, -1.2, -.2), .09)
    piston((.95, .9, -.2), (.95, -1.2, -.2), .09)
    for s in (-1, 1):  # chimneys at the back
        with at(s * .45, 1.2, .9, rx=-25):
            lathe([(.16, 0), (.16, .5), (.21, .55), (.21, .72), (.13, .72), (.12, .4), (0, .38)], 'gun', 16, bevel=.01)
    hose([(-.5, 1.1, -.5), (-.95, .5, -.95), (-.8, -.4, -.9), (-.4, -.95, -.6)], .1, bands=2)


def slice_(x, y, z, seed, r, side=0):
    """A slice of toast standing up, its baked face to the front or to one side."""
    o = [(-.8, -1), (.8, -1), (.86, -.2), (.98, .3), (.86, .78), (.45, 1), (-.45, 1), (-.86, .78), (-.98, .3), (-.86, -.2)]
    bread([(a * r * (.86 if side else 1), b * r) for a, b in o], .16, sheet(x - .08 * side, y, z, rz=90 * side), crust=.12, seed=seed, voxel=.035, amp=.02, pores=.5)


def shriek():
    """Sonic shrieker: a flayed horn that opens like a bat's ear around a pulsing throat."""
    mount('plate')
    loft([O(.46, .46, .15, -1.5), O(.66, .62, .2, -1.2), O(.7, .66, .2, .1), O(.56, .54, .17, .4)], 'dark', .03, 2, trim='gun')
    cheek([(-1.25, -.36), (-.1, -.46), (.24, -.1), (.1, .4), (-1.1, .44)], .69, .12, 'plum', .06, panel=2, bolts=((-1.05, -.2), (-1.05, .26)))
    lit(-.5, .02, .82, .6, .08, 'juice')
    # amplifier rings around the neck
    lathe([(.42, .3), (.42, 1.4)], 'tendon', 26, 'y')
    for i in range(5):
        f = .5 + i * .2
        hoop([(.4, f - .05), (.6 + .03 * i, f - .045), (.62 + .03 * i, f), (.6 + .03 * i, f + .045), (.4, f + .05)], 'plate' if i % 2 else 'dark', 26, .008)
    with part('barrel'):
        lathe([(.44, 1.4), (.5, 1.6), (.62, 2.1), (.86, 2.7), (1.16, 3.15), (1.24, 3.24), (1.2, 3.32), (1.08, 3.26), (.78, 2.85), (.5, 2.2), (.34, 1.7), (.3, 1.4)], 'tendon', 40, 'y')
        lathe([(.34, 1.75), (.2, 1.62), (0, 1.58)], 'juice', 24, 'y')
        hoop([(.3, 2.0), (.42, 2.02), (.42, 2.1), (.3, 2.12)], 'gun', 24, .008)
        for a in range(0, 360, 90):
            with at(ry=a + 45):
                box(0, -2.06, .4, .07, .1, .26, 'gun', .01)
        lathe([(0, 2.0), (.12, 2.02), (.15, 2.12), (.1, 2.3), (0, 2.5)], 'steel', 16, 'y')
        n = 8
        for i in range(n):  # petals of armour with sinew between them
            with at(ry=360 * i / n):
                k = 1 if i % 2 == 0 else .82
                shard(P(0, 1.5, .52), P(0, 3.3 + .7 * k, 1.28 + .34 * k), (0, .25, 1), .34, .15, ('plum', 'wine')[i % 2], -.05, .42, .5, bolts=2)
            with at(ry=360 * (i + .5) / n):
                taper([P(0, 1.4, .56), P(0, 2.2, .82), P(0, 3.0, 1.2), P(0, 3.5, 1.42)], .075, .03, 'tendon', 8, .12, .12, i)
                tube([P(0, 1.7, .4), P(0, 2.4, .66), P(0, 3.0, 1.02)], .03, 'juice', 6)
        for r, f in ((.66, 2.15), (.96, 2.8)):
            hoop([(r, f - .05), (r + .07, f - .04), (r + .07, f + .04), (r, f + .05)], 'blade', 34, .008)
    for s in (-1, 1):  # ears at the back
        shard(P(s * .5, -.9, .55), P(s * 1.05, -2.0, 1.75), (s, 0, .4), .3, .12, 'wine', .06, .35, .5, inlay='plum', bolts=2)
        taper([P(s * .4, .2, .62), P(s * .62, -.4, .86), P(s * .5, -1.1, .7)], .09, .06, 'tendon', 9, .12, .12, 3)
    hose([(-.5, 1.1, -.5), (-.95, .5, -.95), (-.8, -.3, -.8), (-.35, -.7, -.4)], .1, 'juice', bands=2)


def siege():
    """Siege breaker: a howitzer nearly as long as the mech is wide, its recoil caught by muscle."""
    mount()
    loft([O(.6, .56, .18, -2.0, z=.12), O(.8, .74, .22, -1.7, z=.12), O(.84, .78, .22, .7, z=.12), O(.66, .62, .19, 1.05, z=.12)], 'dark', .04, 2, trim='gun')
    cheek([(-1.75, -.42), (.3, -.56), (.95, -.1), (.8, .5), (.2, .72), (-1.5, .66)], .84, .2, 'patch', .08, .025, 2, bolts=((-1.5, -.2), (-1.5, .44), (.5, .42)))
    for fr, s in both(1.03, -.6, .1):
        with fr:
            stripes([(-.5, -.12), (.7, -.12), (.6, .12), (-.6, .12)], .03)
    # breech block and the tray with the next round
    with at(0, 0, .12):
        lathe([(0, -2.75), (.34, -2.72), (.4, -2.6), (.4, -2.0)], 'gun', 8, 'y', .02)
        ring(-2.3, .5, 'ochre', .16, 24)
    hull([P(x, f, z) for x in (-.3, .3) for f, z in ((-1.9, -.5), (-1.9, -.7), (-.2, -.7), (-.2, -.5))], 'dark', .03, 1)
    for i, x in enumerate((-.52, -.02, .48)):
        with at(x, 1.0, 1.05):
            lathe([(.2, -.9), (.21, -.86), (.21, .3), (.17, .4)], 'copper', 18, 'y', .01)
            lathe([(.215, .18), (.23, .2), (.23, .28), (.215, .3)], 'gun', 18, 'y')
            blob(P(0, .52, 0), .19, 'nut', (1, 1.5, 1), .12, i)
    box(0, 1.1, .84, 1.6, 1.4, .1, 'dark', .02, 1)
    for f in (-1.6, -.62):
        for s in (-1, 1):
            box(s * .82, -f, 1.0, .1, .16, .4, 'gun', .015)
        box(0, -f, 1.3, 1.7, .12, .07, 'gun', .015)
    with part('barrel'):
        z = .12
        loft([O(.46, .46, .15, .9, z=z), O(.5, .5, .16, 1.0, z=z), O(.46, .46, .15, 3.1, z=z), O(.38, .38, .12, 3.3, z=z)], 'dark', .025, 1, trim='gun')
        with at(0, 0, z):
            lathe([(.33, 3.2), (.31, 5.1)], 'gun', 26, 'y')
            for f in (3.45, 4.0, 4.55):
                ring(f, .4, 'ochre' if f == 4.0 else 'dark', .16, 24)
            # muzzle brake with three open baffles
            lathe([(.26, 5.0), (.26, 6.15)], 'gap', 20, 'y')
            for i, f in enumerate((5.05, 5.42, 5.79, 6.16)):
                w = .56 if i < 3 else .5
                loft([O(w * .82, w * .74, .16, f - .1), O(w, w * .9, .2, f - .05), O(w, w * .9, .2, f + .05), O(w * .82, w * .74, .16, f + .1)], 'red' if i in (0, 2) else 'dark', .018, 0, trim='gun')
            for a in (45, 135, 225, 315):
                with at(ry=a):
                    box(0, -5.6, .42, .16, 1.2, .1, 'gun', .015)
            lathe([(.27, 6.27), (.2, 6.2), (.2, 5.6), (0, 5.6)], 'butter', 20, 'y')
        cheek([(1.2, .02), (2.7, .06), (2.95, .2), (2.7, .4), (1.2, .4)], .49, .08, 'cream', .035, panel=1, bolts=((1.32, .22), (2.62, .22)))
        box(0, -2.05, .68, .3, 2.0, .14, 'gun', .02)
        for i in range(8):
            box(0, -1.2 - i * .24, .77, .26, .12, .06, 'dark', .01)
    for s in (-1, 1):
        for zz, r in ((-.24, .15), (.52, .11)):  # muscles that catch the recoil
            taper([P(s * .55, .6, zz), P(s * .68, 1.7, zz * 1.1), P(s * .44, 3.2, zz * .6 + .06)], r, r * .5, 'tendon', 12, .12, .08, s + 3)
        cyl(s * .3, -1.9, -.5, .15, 2.6, 'gun', 'y', .02, 16)
        ring(1.2, .19, 'ochre', .12, 16, x=s * .3, z=-.5)
        ring(2.9, .19, 'dark', .2, 16, x=s * .3, z=-.5)
    hose([(-.5, 1.2, -.5), (-1.0, .6, -.95), (-.85, -.4, -.95), (-.45, -.95, -.62)], .12, bands=3)
    loom([(.5, 1.3, -.4), (1.0, .8, -.85), (.75, -.2, -.9), (.4, -.9, -.55)], .05, 4)


def cryocannon():
    """Cryo cannon: a pulse cannon rebuilt around a core of coolant, frozen at the mouth."""
    mount('tide')
    loft([O(.5, .5, .16, -1.6), O(.68, .64, .2, -1.35), O(.7, .66, .2, .8), O(.56, .52, .17, 1.05)], 'dark', .035, 2, trim='gun')
    cheek([(-1.35, -.4), (.35, -.5), (.92, -.1), (.8, .4), (.2, .56), (-1.2, .5)], .7, .17, 'shell', .07, .022, 2, bolts=((-1.15, -.2), (-1.15, .3), (.5, .3)))
    lit(-.35, .02, .87, .9, .09, 'coolant')
    # tanks on top
    for s in (-1, 1):
        with at(s * .36, .1, .98):
            lathe([(0, -1.0), (.2, -.96), (.27, -.84), (.27, .5), (.2, .62), (0, .66)], 'coolant', 22, 'y')
            for f in (-.86, -.46, -.06, .34, .52):
                ring(f, .31, 'dark' if f in (-.86, .52) else 'gun', .14 if f in (-.86, .52) else .06, 20)
            for a in (45, 135, 225, 315):
                with at(ry=a):
                    box(0, .17, .29, .05, 1.4, .04, 'gun', .008)
        pipe([P(s * .36, .62, .98), P(s * .4, 1.0, .98), P(s * .36, 1.25, .6)], .07)
    box(0, .15, .68, 1.1, 1.7, .14, 'dark', .025, 1)
    with part('barrel'):
        lathe([(.2, .9), (.2, 4.0)], 'coolant', 20, 'y')
        for i in range(11):
            f = 1.25 + i * .24
            hoop([(.17, f - .07), (.32, f - .05), (.32, f + .05), (.17, f + .07)], 'gun' if i % 2 else 'coolant', 22, 0)
        for a in range(0, 360, 60):  # cage
            with at(ry=a + 30):
                box(0, -2.5, .46, .14, 3.1, .1, 'dark', .02, 1)
        for f in (1.12, 2.0, 2.9):
            hoop([(.38, f - .1), (.54, f - .09), (.58, f), (.54, f + .09), (.38, f + .1)], 'gun', 28, .012)
        for a, m in ((0, 'shell'), (180, 'worn')):
            with at(ry=a), at(0, 0, .52, rx=-90):
                slab([(-.2, -3.55), (.2, -3.55), (.26, -1.2), (-.26, -1.2)], .1, m, .04, .014, 1, seg=1)
        loft([O(.4, .4, .13, 3.75), O(.6, .6, .19, 3.9), O(.62, .62, .2, 4.75), O(.52, .52, .17, 4.92), O(.42, .42, .14, 4.92), O(.36, .36, .12, 4.4)], 'tide', .02, 1, trim='gun')
        lathe([(.37, 4.6), (0, 4.5)], 'coolant', 24, 'y')
        for a in range(0, 360, 60):
            with at(ry=a):
                box(0, -4.68, .35, .08, .36, .1, 'gun', .01)
        rnd = random.Random(4)
        for i in range(26):  # icicles and rime
            a, f = rnd.uniform(-1.1, 1.1), rnd.uniform(3.9, 4.9)
            x, zz = .6 * math.sin(a), -.6 * math.cos(a)
            d = rnd.uniform(.2, .62) * math.cos(a)
            taper([P(x, f, zz + .06), P(x * 1.02, f, zz - d * .5), P(x * 1.02, f, zz - d)], .075, .006, 'ice', 6, .1)
        for i in range(34):  # rime along the top, creeping over the rim
            x, f = rnd.uniform(-.44, .44), rnd.uniform(3.92, 4.8)
            blob(P(x, f, .575 - max(0, abs(x) - .3) * .6), rnd.uniform(.08, .16), 'ice', (1.1, 1.4, .45), .4, i, 2)
        for i in range(16):
            blob(P(rnd.uniform(-.2, .2), rnd.uniform(1.3, 3.5), .6), rnd.uniform(.05, .1), 'ice', (1.1, 1.6, .45), .4, i, 2)
    for s in (-1, 1):
        pipe([P(s * .56, .6, -.3), P(s * .74, 1.1, -.42), P(s * .54, 1.75, -.32), P(s * .36, 2.0, -.2)], .06)
    hose([(-.5, 1.0, -.5), (-.95, .5, -.95), (-.8, -.4, -.9), (-.4, -1.0, -.5)], .1, 'coolant', bands=2)


# ------------------------------------------------------------------ hands
def handle():
    hull([(x, y, z) for x in (-.08, .08) for y, z in ((-.1, .3), (.12, .3), (.2, -.36), (.02, -.4))], 'rubber', .02)
    tube([(0, -.12, .02), (0, -.34, -.02), (0, -.42, .12), (0, -.4, .26)], .028, 'gun', 7)


def stock(z=.5, L=2.1, mat='cream'):
    for d in (-.13, .13):
        tube([(0, .9, z + d), (0, L - .15, z + d - .06)], .055, 'gun', 10, straight=True)
    hull([(x, y, z + d) for x in (-.12, .12) for y, d in ((L - .4, .3), (L, .34), (L + .08, -.4), (L - .08, -.5), (L - .35, -.2))], mat, .03, 1)


def peashooter():
    """Pea shooter: a long carbine fed by a pod as big as a man."""
    handle()
    stock(.5, 1.95)
    loft([O(.18, .22, .07, -1.1, z=.5), O(.24, .29, .09, -.95, z=.5), O(.24, .29, .09, .95, z=.5), O(.17, .2, .06, 1.12, z=.5)], 'dark', .02, 2, trim='gun')
    cheek([(-.75, .34), (.5, .3), (.85, .5), (.6, .7), (-.55, .7)], .24, .08, 'cream', .035, panel=1, bolts=((-.6, .52), (.5, .5)))
    # pod: two halves sprung open round the peas
    n = 7
    bow = lambda u: 1.18 - .34 * (2 * u - 1) ** 2
    fat = lambda u: .30 * (1 - abs(2 * u - 1) ** 2.6) ** .5 + .02
    f = lambda u: -1.05 + 2.7 * u
    for i in range(n):
        u = (i + .75) / (n + .5)
        blob(P(0, f(u), bow(u) + .05), fat(u) * .84, 'pea', bumps=.03, seed=i)
    for s in (-1, 1):
        for j in range(5):
            a = math.radians(-82 + j * 27)
            pts = [P(s * (fat(u) + .03) * math.cos(a), f(u), bow(u) + (fat(u) + .03) * math.sin(a)) for u in [k / 14 for k in range(15)]]
            strap(pts, .17, .045, 'pod', lambda p, s=s, a=a: V((s * math.cos(a), 0, math.sin(a))), .5, .5, .01, .2)
        tube([P(s * (fat(u) + .05) * .88, f(u), bow(u) + fat(u) * .52) for u in [k / 14 for k in range(15)]], .028, 'pod', 7)
    taper([P(0, 1.6, .86), P(0, 1.85, .78), P(0, 2.0, .9)], .05, .02, 'pod', 8)
    taper([P(0, -1.0, .86), P(0, -1.3, .9), P(.05, -1.5, 1.1)], .07, .05, 'pod', 8)
    for q in (-.62, .3, 1.1):  # clamps on the receiver
        for s in (-1, 1):
            strap([P(s * .2, q, .7), P(s * .36, q, .9), P(s * .37, q, 1.12)], .12, .04, 'gun', lambda p: V((p[0], 0, .0)))
    tube([P(0, 1.3, .78), P(0, 1.7, .74), P(0, 1.95, .56)], .1, 'gun', 10)
    with part('barrel'), at(0, 0, .5):
        lathe([(.12, 1.0), (.12, 4.4)], 'gun', 18, 'y')
        loft([O(.2, .2, .06, 1.2, z=0), O(.21, .21, .07, 1.3, z=0), O(.18, .18, .06, 2.7, z=0), O(.14, .14, .05, 2.8, z=0)], 'teal', .015, 1, trim='gun')
        for i in range(5):
            for a in (0, 90, 180, 270):
                with at(ry=a):
                    box(0, -1.5 - i * .24, .2, .1, .13, .05, 'gap', .01)
        for q in (3.0, 3.5, 4.0):
            ring(q, .17, 'dark', .1, 16)
        lathe([(.13, 4.3), (.22, 4.38), (.24, 4.5), (.24, 4.9), (.2, 5.0), (.12, 5.0), (.11, 4.6), (0, 4.6)], 'ochre', 20, 'y', .01)
        lathe([(.115, 4.75), (0, 4.7)], 'spore', 16, 'y')
    pipe([P(.1, -.5, .24), P(.2, .4, .08), P(.12, 1.2, .3)], .045, 'blood')


def shockrail():
    """Shock rail: two bare rails with the charge crawling between them."""
    handle()
    stock(.5, 2.1, 'tide')
    loft([O(.22, .28, .08, -1.15, z=.52), O(.3, .38, .11, -.98, z=.52), O(.3, .38, .11, 1.3, z=.52), O(.24, .3, .08, 1.45, z=.52)], 'dark', .025, 2, trim='gun')
    cheek([(-.8, .3), (.8, .24), (1.2, .5), (1.0, .8), (-.6, .8)], .3, .09, 'plate', .04, panel=1, bolts=((-.62, .54), (.9, .5)))
    lit(.1, .54, .4, .7, .07, 'coolant')
    # cells on top
    for i in range(4):
        with at(0, .7 - i * .42, 1.06):
            lathe([(0, -.2), (.13, -.2), (.15, -.16), (.15, .16), (.13, .2), (0, .2)], 'coolant', 16)
            for z in (-.17, .17):
                lathe([(.1, z - .04), (.18, z - .035), (.18, z + .035), (.1, z + .04)], 'copper' if z > 0 else 'dark', 16, bevel=.008)
    box(0, -.07, 1.31, .16, 1.75, .06, 'gun', .012)
    with part('barrel'):
        for m in (1, -1):
            rings = []
            for f, a, b, w in ((1.2, .12, .34, .17), (1.35, .1, .4, .2), (3.6, .1, .34, .17), (4.9, .1, .26, .13), (5.6, .1, .13, .05)):
                rings.append([P(x, f, .52 + m * z) for x, z in ((-w, a + .04), (-w * .6, a), (w * .6, a), (w, a + .04), (w, b - .06), (w * .6, b), (-w * .6, b), (-w, b - .06))])
            loft(rings, 'blade' if m > 0 else 'dark', .014, 2 if m > 0 else 1, trim='gun')
            box(0, -3.2, .52 + m * .115, .14, 4.2, .04, 'copper', .008)
        tube([P(.035 * math.sin(i * 2.1), 1.2 + i * .2, .52 + .045 * math.cos(i * 1.7)) for i in range(21)], .032, 'coolant', 7, straight=True)
        for i in range(6):
            f = 1.75 + i * .5
            k = 1 - i * .06
            loft([O(.24 * k, .46 * k, .1, f + d, z=.52) for d in (-.07, .07)], 'copper' if i % 2 else 'gun', .014)
            for s in (-1, 1):
                box(s * .24 * k, -f, .52, .05, .2, .22, 'coolant' if i % 2 else 'dark', .008)
        for m in (1, -1):
            shard(P(0, 4.6, .52 + m * .26), P(0, 6.0, .52 + m * .2), (0, 0, m), .16, .09, 'blade', .0, .3, .6, bolts=0)
    for s in (-1, 1):
        pipe([P(s * .14, -.6, .16), P(s * .34, .3, .04), P(s * .3, 1.3, .1), P(s * .16, 1.8, .16)], .045, 'cable' if s > 0 else 'rubber')


SHOULDER = {'mortar': mortar, 'sporelob': sporelob, 'toaster': toaster, 'shriek': shriek, 'siege': siege, 'cryocannon': cryocannon}
HAND = {'peashooter': peashooter, 'shockrail': shockrail}
