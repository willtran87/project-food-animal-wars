"""What the Citrus Eel fights with: a plumber's wrench, a chainsaw, a ladle full of storm and a gun that fires leftovers.

Same rules as in melee.py: held weapons point along -Y with the grip at the origin, edge down, and look finished from both sides.
Lemon and white enamel over navy frames; lit citrus flesh is the battery in each of them, and copper carries the current out.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, cyl, hose, hull, joint, lathe, loft, part, piston, slab, strap, stripes, tube  # noqa: F401
from chassis import coil
from eel import arc, louvre, pin, slice_
from galley import drip, scoop
from guns import mount, slice_ as toastslice
from melee import O, P, both, cheek, grip, hoop, lit, pommel, ring
from organic import blob, taper
from sushi import pipe
from tissue import padding, segment
import math
import random

TAU = math.tau


def cell(f, z, x, r, n=8, trim='copper'):
    """A slice of lemon behind a bolted ring, on both sides."""
    for fr, _ in both(x, f, z):
        with fr:
            lathe([(r * .98, -.16), (r * 1.08, -.17), (r * 1.2, -.1), (r * 1.24, .02), (r * .98, .02), (r * .98, -.16)], trim, 32, 'y', .01)
            slice_(r, 0, 360, n, r * .26, r * .13)
            for i in range(6):
                a = TAU * i / 6 + .26
                with at(r * 1.12 * math.cos(a), -.14, r * 1.12 * math.sin(a)):
                    bolt(0, 0, 0, r * .085)


# ------------------------------------------------------------------ wrench
def wrench():
    """Plumber's wrench: a pipe wrench with a live battery in its handle. Whatever its jaws close on completes the circuit."""
    grip(.7, .62, 'rubber', .17)
    pommel(.76, .27, 'navy', 'volt')
    ring(.66, .28, 'copper', .16)
    # handle: an I-beam with citrus flesh between its rails
    loft([O(.16, .2, .05, .66), O(.2, .4, .07, 1.05), O(.22, .5, .08, 3.1)], 'navy', .02, 1, trim='gun')
    for z in (-1, 1):
        hull([P(x, f, z * q) for f, a, b in ((.8, .2, .34), (1.1, .4, .56), (3.05, .5, .66)) for x in (-.3, .3) for q in (a, b)], 'lemon', .025, 1, trim='gun')
    for s in (-1, 1):
        for i in range(3):
            f = 1.12 + i * .64
            segment([P(s * .22, f, -.03), P(s * .27, f + .3, 0), P(s * .22, f + .62, .03)], .3, .16, (s, 0, 0), 4 + i, (.5, .45))
        for f in (1.12, 1.76, 2.4, 3.02):
            hull([P(s * x, f + a, z) for x in (.2, .34) for a in (-.05, .05) for z in (-.44, .44)], 'steel', .012)
            for z in (-.32, .32):
                with at(s * .34, -f, z, rz=90 * s):
                    bolt(0, 0, 0, .04)
    # head
    loft([O(.3, .5, .1, 2.95), O(.46, .74, .16, 3.2), O(.46, .78, .16, 4.0), O(.36, .6, .12, 4.12)], 'enamel', .025, 2, trim='gun')
    cell(3.6, -.06, .47, .46)
    # heel jaw
    hull([P(x, f, z) for x in (-.36, .36) for f, z in ((3.2, -.62), (4.06, -.62), (3.52, -1.5), (4.06, -1.62), (3.2, -.9))], 'steel', .03, 1)
    cheek([(3.24, -.7), (3.9, -.74), (3.88, -1.12), (3.5, -1.22)], .36, .05, 'lemon', .04, bolts=((3.5, -.9),))
    # hook jaw: its threaded shank runs back through the nut
    box(0, -3.55, .98, .4, 2.7, .32, 'steel', .03)
    for i in range(13):
        box(0, -(2.3 + i * .1), 1.0, .46, .045, .36, 'gun', .008)
    hull([P(x, f, z) for x in (-.34, .34) for f, z in ((4.6, 1.22), (5.2, 1.18), (5.62, .72), (5.62, -.1), (4.82, .5), (4.82, -.1))], 'enamel', .04, 2, trim='gun')
    hull([P(x, f, z) for x in (-.36, .36) for f, z in ((4.82, .1), (5.62, .1), (4.82, -1.62), (5.3, -1.5), (5.62, -.7))], 'steel', .03, 1)
    cheek([(4.86, .92), (5.2, .9), (5.44, .6), (5.44, -.5), (5.16, -1.0), (5.08, .3)], .35, .05, 'lemon', .04, bolts=((5.26, .55), (5.26, -.4)))
    for i in range(7):  # teeth on both faces
        z = -.74 - i * .125
        for f, d in ((4.06, .1), (4.82, -.1)):
            hull([P(x, f + a, z + b) for x in (-.33, .33) for a, b in ((-d * .4, -.06), (-d * .4, .06), (d, -.05 if d < 0 else .05))], 'gun', .008)
    # nut
    with at(0, -2.95, 1.0):
        lathe([(.2, -.2), (.4, -.18), (.44, -.1), (.44, .1), (.4, .18), (.2, .2)], 'copper', 26, 'y', .012)
        for i in range(18):
            a = TAU * i / 18
            with at(ry=math.degrees(a)):
                box(0, 0, .44, .055, .22, .06, 'copper', .01)
    # the circuit: electrodes in the jaws, and what jumps between them
    for s in (-1, 1):
        arc(P(s * .2, 4.14, -.86), P(s * .16, 4.74, -.98), 3 + s, .032)
        arc(P(s * .24, 4.14, -1.34), P(s * .26, 4.74, -1.26), 8 + s, .026)
        pipe([P(s * .1, -.8, .2), P(s * .3, .1, .36), P(s * .4, 1.0, .74), P(s * .36, 2.3, .8), P(s * .4, 3.0, .7), P(s * .4, 3.3, .6)], .05, 'cable')
    padding(P(0, 4.0, .4), (0, -1, 0), .36, .3, 5)


# ------------------------------------------------------------------ chainsaw
def chain(f0, f1, r, back):
    """Links round a bar from f0 to a nose at f1: place, direction and outward side of each."""
    L, arc_ = f1 - f0, math.pi * r
    n = round((2 * L + arc_) / .2)
    for i in range(n):
        s = (i + .5) / n * (2 * L + arc_)
        if s < L:
            yield i, (f0 + s, r), 0
        elif s < L + arc_:
            a = (s - L) / r
            yield i, (f1 + r * math.sin(a), r * math.cos(a)), math.degrees(a)
        else:
            yield i, (f1 - (s - L - arc_), -r), 180


def chainsaw():
    """Arc chainsaw: the coil drives the chain and feeds it, so that every tooth is live."""
    grip(.62, .5, 'rubber', .17)
    pommel(.7, .24, 'navy', 'volt')
    ring(.56, .27, 'copper', .14)
    # hand guard, one bow over the fist
    tube([P(0, -.8, .1), P(0, -.62, .56), P(0, -.1, .8), P(0, .5, .78), P(0, .98, .56)], .085, 'navy', 10)
    # motor
    loft([O(.24, .3, .08, .5), O(.5, .66, .18, .78), O(.56, .8, .2, 1.1), O(.56, .8, .2, 2.0), O(.4, .62, .16, 2.3)], 'navy', .03, 2, trim='gun')
    cheek([(.72, -.62), (1.9, -.86), (2.24, -.5), (2.24, .46), (1.9, .84), (.92, .8), (.72, .4)], .53, .1, 'lemon', .06, .02, 1, bolts=((.86, -.44), (2.08, -.4), (2.08, .4), (.96, .6)))
    hull([P(x, f, z) for x in (-.36, .36) for f, z in ((.9, .78), (2.0, .78), (1.05, 1.16), (1.75, 1.2))], 'enamel', .04, 2, trim='gun')
    for f in (1.18, 1.4, 1.62):
        box(0, -f, 1.21, .5, .07, .06, 'volt', .01)
    hull([P(x, f, z) for x in (-.3, .3) for f, z in ((.9, -.76), (1.9, -.8), (1.1, -1.12), (1.7, -1.12))], 'dark', .03, 1)
    for f in (1.12, 1.68):  # spark plugs
        pin(P(0, f, -1.1), (0, 0, -1), .36, .07)
    arc(P(0, 1.12, -1.44), P(0, 1.68, -1.44), 5, .03)
    # front handle, wrapped
    tube([P(-.66, 2.0, -.62), P(-.98, 2.05, 0), P(-.86, 2.1, .95), P(0, 2.12, 1.42), P(.86, 2.1, .95), P(.98, 2.05, 0), P(.66, 2.0, -.62)], .09, 'gun', 12)
    tube([P(-.7, 2.11, 1.13), P(0, 2.12, 1.42), P(.7, 2.11, 1.13)], .135, 'rubber', 12, rib=.12)
    # coil round the neck, between two ceramic flanges
    lathe([(0, 2.2), (.42, 2.22), (.42, 3.0), (0, 3.02)], 'gun', 20, 'y')
    for i in range(6):
        with at(0, -(2.34 + i * .115), 0):
            lathe([(.42, -.055), (.6, -.05), (.64, 0), (.6, .05), (.42, .055)], 'copper', 28, 'y', .008)
    for f in (2.26, 3.02):
        ring(f, .72, 'enamel', .12, 28)
    # bar and chain
    r = .54
    for s in (-1, 1):
        o = [(2.9, -r + .06), (5.3, -r + .06), (5.3 + .34, -.34), (5.3 + .48, 0), (5.3 + .34, .34), (5.3, r - .06), (2.9, r - .06)]
        with at(0, 0, 0, rz=90 * s):
            q = [(-s * a, b) for a, b in o]
            slab(q[::-1] if s > 0 else q, .1, 'steel', .03, .012, 1, seg=1)
            for a, w in ((3.5, .5), (4.25, .5), (4.95, .42)):
                with at(-s * a, -.1, 0):
                    slab([(-w / 2, -.12), (w / 2 - .06, -.12), (w / 2, 0), (w / 2 - .06, .12), (-w / 2, .12), (-w / 2 + .06, 0)], .03, 'volt', .01, .006, 0)
            for a in (3.12, 3.88, 4.62, 5.34):
                bolt(-s * a, -.1, 0, .06)
    for i, (f, z), a in chain(2.95, 5.3, r, 0):
        with at(0, -f, z, rx=a):  # local: -Y runs on along the chain, +Z points outwards
            box(0, 0, .03, .22, .19, .13, 'gun' if i % 2 else 'copper', .012)
            if i % 2 == 0:
                for x in ((-.1, .02), (-.02, .1))[i // 2 % 2:][:1]:
                    hull([(x[0], .1, .08), (x[1], .1, .08), (x[0], -.12, .08), (x[1], -.12, .08), (x[0], -.15, .27), (x[1], -.15, .27), (x[0], .02, .2), (x[1], .02, .2)], 'steel', .008)
    for a, b, k in ((P(.14, 3.4, .62), P(.14, 4.1, .66), 1), (P(-.14, 4.3, .64), P(-.14, 5.1, .7), 2), (P(.14, 5.2, -.62), P(.14, 4.4, -.68), 3), (P(-.14, 4.0, -.62), P(-.14, 3.3, -.66), 4)):
        arc(a, b, k, .024)
    pipe([P(.3, .8, .66), P(.52, 1.3, 1.0), P(.5, 2.0, .96), P(.36, 2.5, .62)], .06, 'butter')
    pipe([P(-.3, .8, .66), P(-.52, 1.3, 1.0), P(-.5, 2.0, .96), P(-.36, 2.5, .62)], .06, 'cable')
    with part('chainsawSpin'):  # flywheel: a slice of lemon on each side
        cell(1.48, 0, .66, .5, 9)
        cyl(0, -1.48, 0, .2, 1.3, 'gun', 'x', .02, 18)


# ------------------------------------------------------------------ storm ladle
def stormladle():
    """Storm ladle: soup that has been struck by lightning and never settled."""
    R, (f, z) = scoop('volt', 'lemon', 'copper')
    lathe([(0, 1.36), (.2, 1.38), (.2, 2.26), (0, 2.28)], 'gun', 16, 'y')
    for i in range(7):  # windings on the pole
        with at(0, -(1.46 + i * .115), 0):
            lathe([(.2, -.055), (.3, -.05), (.335, 0), (.3, .05), (.2, .055)], 'copper', 22, 'y', .008)
    for q in (1.36, 2.3):
        ring(q, .42, 'enamel', .12, 24)
    rnd = random.Random(3)
    for x, y, r, a in ((-.3, -.34, .5, 0), (.3, .36, .54, 0), (-.34, .5, .36, 30)):  # wheels of lemon, bobbing upright
        for s in (-1, 1):
            with at(*P(x + s * .05, f + y, z + .2), rz=90 * s + a):
                slice_(r, 0, 360, 8, .1, .06)
    for i in range(6):  # bubbles
        a, d = i * 1.05 + .4, rnd.uniform(.6, .78)
        blob(P(d * math.cos(a), f + d * math.sin(a), z + .08), rnd.uniform(.05, .1), 'volt', sub=2)
    tips = []
    for i in range(6):  # electrodes round the rim
        a = TAU * i / 6 + .52
        c, s = math.cos(a), math.sin(a)
        p, d = P(R * 1.06 * c, f + R * 1.06 * s, z + .2), V((c * .3, -s * .3, 1)).normalized()
        pin(p, d, .34, .085)
        tips.append(p + d * .38)
    for i, (a, b) in enumerate(((0, 1), (2, 3), (4, 5), (1, 4))):
        m = (tips[a] + tips[b]) / 2 + V((0, 0, .12 if i < 3 else .3))
        arc(tips[a], m, 11 + i, .034), arc(m, tips[b], 21 + i, .034)
    for i in range(3):  # and down the outside of the bowl to earth
        a = -.9 + i * .9
        arc(P(R * 1.08 * math.sin(a), f + R * 1.08 * math.cos(a), z + .1), P(R * .7 * math.sin(a), f + R * .7 * math.cos(a), z - R * 1.0), 31 + i, .028)
    for i in range(2):
        drip(P(1.02 * math.cos(i * 2.5 + .3), f + 1.02 * math.sin(i * 2.5 + .3), z + .08), .34 + .1 * i, .07, 'volt')


# ------------------------------------------------------------------ leftover launcher
def scraps(x, f, z, seed=0, k=1.):
    """What nobody finished: a bone, a crust, a ball of foil, peas and half a lemon."""
    rnd = random.Random(seed)
    toastslice(x - .3 * k, -(f - .3), z + .24 * k, seed + 1, .42 * k, -1)
    taper([P(x + .1, f + .34, z + .04), P(x + .18, f + .4, z + .4 * k), P(x + .26, f + .44, z + .74 * k)], .085 * k, .075 * k, 'bone', 10, .08)
    for a in (-.07, .07):
        blob(P(x + .27 + a, f + .45, z + .82 * k), .105 * k, 'bone', sub=2)
    blob(P(x + .34, f - .3, z + .2 * k), .3 * k, 'foil', (1, 1, .9), .5, seed + 3)
    with at(*P(x + .02, f + .02, z + .46 * k), rx=-28, rz=14):
        slice_(.36 * k, 0, 360, 8, .1, .05)
    for i in range(9):
        blob(P(x + rnd.uniform(-.5, .5) * k, f + rnd.uniform(-.5, .55) * k, z + rnd.uniform(.04, .16) * k), .09 * k, 'pea', sub=2)


def leftovers():
    """Leftover launcher: a lunch box over a coil gun. It fires whatever nobody finished."""
    mount('navy')
    loft([O(.5, .42, .15, -1.7, z=.02), O(.76, .66, .2, -1.4, z=.02), O(.8, .7, .2, .5, z=.02), O(.62, .56, .18, .85, z=.02)], 'enamel', .035, 2, trim='gun')
    for fr, s in both(.8, -.45, .02):  # an old fridge door on each side
        with fr:
            slab([(-.86, -.56), (.86, -.56), (.86, .56), (-.86, .56)], .13, 'lemon', .1, .025, 1, seg=2)
            tube([(-s * .62, -.13, -.36), (-s * .62, -.3, -.3), (-s * .62, -.3, .3), (-s * .62, -.13, .36)], .055, 'steel', 9)
            with at(s * .3, -.12, .16):  # held up by a magnet: a note and a slice
                slice_(.26, 0, 360, 8, .07, .04)
            with at(s * .3, -.14, -.3):
                stripes([(-.4, -.09), (.4, -.09), (.4, .09), (-.4, .09)], .02)
            for a in (-.74, .74):
                bolt(a, -.13, .45, .05), bolt(a, -.13, -.45, .05)
    # pressure tank behind
    for x in (-.36, .36):
        with at(x, 0, .02):
            lathe([(0, -2.62), (.2, -2.58), (.32, -2.4), (.32, -1.75), (.24, -1.6), (0, -1.6)], 'navy', 22, 'y', .015)
            for q in (-2.34, -1.84):
                hoop([(.3, q - .05), (.36, q - .04), (.36, q + .04), (.3, q + .05)], 'copper', 22)
    # lunch box on top, open and overfull
    n = [(-.66, -1.35), (.66, -1.35), (.74, -1.2), (.74, .32), (.66, .46), (-.66, .46), (-.74, .32), (-.74, -1.2)]
    loft([[P(x * k, -.45 + (q + .45) * k, h) for x, q in n] for h, k in ((.66, .8), (.74, .88), (1.2, 1.0), (1.3, 1.04))], 'navy', .025, 1, trim='gun')
    loft([[P(x * k, -.45 + (q + .45) * k, h) for x, q in n] for h, k in ((1.24, 1.1), (1.34, 1.1))], 'copper', .02, 1)
    loft([[P(x * k, -.45 + (q + .45) * k, h) for x, q in n] for h, k in ((1.33, .98), (1.36, .98))], 'pith', .01)
    scraps(0, -.02, 1.34, 2)
    scraps(.04, -.92, 1.34, 7, .92)
    with at(0, 1.52, 1.34, rx=-24):  # lid, thrown back
        slab([(-.76, 0), (.76, 0), (.76, 1.0), (.64, 1.12), (-.64, 1.12), (-.76, 1.0)], .1, 'lemon', .05, .02, 1, seg=2)
        with at(0, -.1, .56):
            slice_(.36, 0, 360, 9, .09, .05)
    for x in (-.5, .5):
        joint(x, 1.46, 1.32, .1, .24, 'x', 'gun')
    with part('barrel'), at(0, 0, .02):
        lathe([(0, .7), (.44, .72), (.44, 3.3), (.52, 3.36), (.66, 3.95), (.74, 4.0), (.74, 4.14), (.6, 4.16), (.5, 3.9), (.4, 3.3), (.4, 1.6), (0, 1.5)], 'gun', 34, 'y', .015)
        for k in range(3):  # coils that throw it out, with lit cells between them
            f = 1.0 + k * .82
            for i in range(4):
                with at(0, -(f + .1 + i * .11), 0):
                    lathe([(.44, -.052), (.6, -.05), (.64, 0), (.6, .05), (.44, .052)], 'copper', 28, 'y', .008)
            for q in (f - .02, f + .56):
                ring(q, .74, 'enamel', .1, 28)
            lathe([(.44, f + .62), (.5, f + .64), (.5, f + .74), (.44, f + .76)], 'volt', 28, 'y')
        for a in (45, 135, 225, 315):  # rails hold the coils together
            with at(ry=a):
                hull([(x, -f, z_) for x in (-.1, .1) for f, z_ in ((.8, .66), (.8, .82), (3.5, .66), (3.4, .82))], 'lemon' if a % 180 == 45 else 'navy', .02, 1, trim='gun')
                for f in (1.0, 2.1, 3.2):
                    with at(0, -f, .82, rx=-90):
                        bolt(0, 0, 0, .05)
        hoop([(.62, 3.9), (.82, 3.94), (.86, 4.06), (.82, 4.2), (.62, 4.22)], 'steel', 34, .015)
        # the next round, too big for the barrel
        taper([P(-.1, 3.5, -.05), P(-.12, 4.2, .02), P(-.18, 4.62, .1)], .13, .11, 'bone', 12, .08)
        for a in (-.1, .1):
            blob(P(-.2 + a, 4.72, .12 + a * .3), .15, 'bone', sub=2)
        blob(P(.2, 4.0, -.14), .3, 'foil', (1, 1, 1), .5, 4)
        for i, (x, z_) in enumerate(((.05, .38), (.28, .28), (-.36, -.22), (-.1, -.36))):
            blob(P(x, 4.08, z_), .1, 'pea', sub=2)
    for s in (-1, 1):
        piston((s * .62, -.6, -.52), (s * .56, -1.75, -.5), .08)
    hose([(-.5, 1.7, -.2), (-.98, 1.1, -.62), (-.94, 0, -.72), (-.5, -1.0, -.5)], .1, 'butter', 'dark', 2)
    pipe([P(.36, -1.7, .3), P(.6, -1.6, .66), P(.6, -1.2, .7)], .06, 'cable')


HELD = {'wrench': wrench, 'chainsaw': chainsaw, 'stormladle': stormladle}
SHOULDER = {'leftovers': leftovers}
SPIN = {'chainsaw': ('chainsawSpin', (0, -1.48, 0))}
