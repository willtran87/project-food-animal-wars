"""The oddities, after picture 37: living food held together by a steel frame."""
from drones import *  # noqa: F401,F403
from drones import S, TAU, V, aim, at, blob, body, bolt, box, bracket, chain, cyl, fan, flex, hull, jet, joint, lamp, lathe, leaf, lens, limb, mark, math, node, pair, part, plate, random, rect, slit, strap, swell, taper, torch, tube, turn, walks
from galley import drip, rime
from organic import fan as spread


def ringdeck(r, z, main='enamel', n=4, size=.42, turn0=45):
    """Thrusters around the edge of something round."""
    for i in range(n):
        a = turn0 + 360 * i / n
        p = turn(a, r, z)
        bracket(turn(a, r - .55, z + .05), p, .12)
        with at(*p):
            lathe([(size * .7, .2), (size * .95, .24), (size, .1), (size, -.1), (size * .8, -.24), (size * .6, -.2)], main, 20, bevel=.014)
            lathe([(0, .16), (size * .7, .18)], 'coolant', 16)
        jet(p + V((0, 0, -.22)), size * .62)


def mother():
    """Sourdough in a hoop."""
    rnd = random.Random(4)
    blob((0, 0, 0), 1.0, 'sourdough', (1.42, .92, 1.42), .16, 3, 4)
    for d in spread(34, 2):
        if abs(d.y) < .1:
            continue
        r = rnd.uniform(.2, .46)
        blob((d.x * 1.12, d.y * .8, d.z * 1.12), r, 'sourdough', (1, .9, 1), .08, int(r * 99), 2)
    for i in range(20):  # bubbles about to burst
        a, s = rnd.uniform(0, TAU), rnd.choice((-1, 1))
        k = rnd.uniform(.2, 1.0)
        r = rnd.uniform(.07, .17)
        with at(1.1 * k * math.cos(a), s * (.98 - .3 * k), 1.1 * k * math.sin(a), rz=0 if s < 0 else 180):
            lathe([(r * .7, -.02), (r, .06), (r * 1.05, .12), (r * .85, .15), (r * .75, .06), (0, .02)], 'sourdough', 12, 'y')
    with at(rz=0):
        lathe([(1.52, -.34), (1.78, -.36), (1.9, -.22), (1.9, .22), (1.78, .36), (1.52, .34), (1.46, 0), (1.52, -.34)], 'dark', 40, 'y', .02)
        for i in range(12):
            with at(ry=30 * i):
                box(0, 0, 1.86, .52, .56, .2, 'enamel' if i % 2 else 'gun', .03, 1)
                if i % 2 == 0:
                    for y in (-.3, .3):
                        rect(0, y, 1.86, .3, .03, .07, 'lamp', 0)
    for s in (-1, 1):  # the heating hose, on both sides
        q = [V((-1.5, s * .5, .75)), V((-.9, s * 1.12, .5)), V((0, s * 1.25, 0)), V((.9, s * 1.12, -.5)), V((1.5, s * .5, -.75))]
        tube(q, .15, 'copper', 14, rib=.15)
        with at(0, s * 1.16, 0, rz=0 if s < 0 else 180):
            lathe([(.3, -.06), (.5, .0), (.52, .14), (.42, .24), (.32, .2), (.3, .06)], 'gun', 24, 'y', .016)
            lathe([(0, .16), (.16, .15), (.33, .08)], 'butter', 20, 'y')
            for i in range(6):
                with at(ry=60 * i):
                    box(0, -.14, .48, .18, .16, .12, 'dark', .015)
    drip((.5, -.75, -1.15), .3, .13, 'sourdough')
    taper([(.95, 0, 1.0), (1.4, -.05, 1.5), (1.65, -.05, 1.9)], .28, .09, 'sourdough', 10, .1)
    blob((1.66, -.05, 1.95), .14, 'sourdough', sub=2)
    for a in (-140, 140, 180):
        p = V((2.05 * math.sin(math.radians(a)), 0, 2.05 * math.cos(math.radians(a))))
        with at(*p):
            lathe([(.24, .24), (.38, .22), (.42, .06), (.4, -.14), (.26, -.24)], 'enamel', 20, bevel=.014)
        jet(p + V((0, 0, -.24)), .26)
    mark('eye', (0, -1.5, 0), (0, -1, 0))


def gear_(r, mat='gun'):
    lathe([(r * .3, 0), (r * .72, .0), (r * .72, .08), (r * .3, .08), (r * .3, 0)], mat, 18, 'y')
    lathe([(r * .1, 0), (r * .24, .0), (r * .24, .1), (r * .1, .1), (r * .1, 0)], mat, 12, 'y')
    for i in range(10):
        with at(ry=36 * i):
            box(0, -.04, r * .84, r * .22, .08, r * .3, mat, .006)
    for i in range(4):
        with at(ry=90 * i):
            box(0, -.04, r * .28, r * .14, .06, r * .3, mat, 0)


def jelly():
    """A cube of jelly with what it swallowed."""
    from hs import S as _S
    h = 1.15
    hull([(x * h, y * h, z * h + .25) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], 'jelly', .12, 0, 2)
    rnd = random.Random(8)
    for k in range(4):  # each side shows something
        with at(rz=90 * k):
            with at(0, -h, .25):
                with at(-.55, .03, -.45, ry=14 * k):
                    gear_(.36)
                with at(.55, .03, -.2, ry=20 * k):
                    gear_(.28, 'glaze')
                with at(.2 if k % 2 else -.3, -.0, .5, ry=60 - 25 * k):
                    taper([(-.36, 0, 0), (0, -.01, .02), (.36, 0, 0)], .07, .07, 'bone', 8, .1)
                    for sx in (-1, 1):
                        for sz in (-1, 1):
                            blob((sx * .4, 0, sz * .075), .09, 'bone', sub=2)
                with at(-.1, .04, -.05, ry=35 + 30 * k):
                    lathe_z = [(.1, -.2), (.13, -.16), (.13, .16), (.1, .2)]
                    lathe(lathe_z, 'spore', 12)
                for i in range(9):
                    blob((rnd.uniform(-.95, .95), .0, rnd.uniform(-.95, .95)), rnd.uniform(.03, .08), 'spore', sub=1)
    for x in (-1, 1):  # the frame at its corners
        for y in (-1, 1):
            for z in (-1, 1):
                p = V((x * h, y * h, z * h + .25))
                for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                    e = V([-d[i] * (x, y, z)[i] for i in range(3)])
                    c = p + e * .3
                    box(c.x, c.y, c.z, .18 + .5 * abs(e.x), .18 + .5 * abs(e.y), .18 + .5 * abs(e.z), 'enamel' if d[2] == 0 else 'gun', .03)
            strap([(x * h * 1.03, y * h * 1.03, -.75), (x * h * 1.03, y * h * 1.03, 1.25)], .12, .1, 'dark', (x, y, 0))
    hull([(x * a, y * a, z) for x in (-1, 1) for y in (-1, 1) for a, z in ((1.35, -1.05), (1.5, -1.2), (1.4, -1.45), (1.0, -1.6))], 'dark', .05, 2)
    for k in range(4):
        with at(rz=90 * k):
            with at(0, -1.5, -1.24):
                slit(.6, .1, 'lamp')
            taper([(-1.1, -1.2, -.9), (0, -1.24, -.92), (1.1, -1.2, -.9)], .15, .15, 'jelly', 10, .12)  # what has oozed out, and runs over the edge
            for x, L, r in ((-.86, .1, .13), (-.5, .42, .17), (.02, .2, .13), (.42, .5, .15), (.9, .16, .14)):
                taper([(x, -1.16, -.88), (x, -1.38, -1.0), (x, -1.5, -1.12), (x, -1.53, -1.15 - L)], r * 1.15, r * .6, 'jelly', 9, .07)
                blob((x, -1.53, -1.17 - L), r * .72, 'jelly', (1, 1, 1.25), sub=2)
    ringdeck(1.95, -1.32, size=.4)
    with at(0, 0, 1.4):
        lathe([(.24, -.06), (.36, -.02), (.34, .1), (.2, .12)], 'gun', 20, bevel=.014)
        blob((0, 0, .3), .24, 'chili', sub=3)
    leaf((0, 0, 1.95), (.5, 0, 2.3), (0, -.4, 1), .6, 3, .1, 'pod')
    leaf((0, 0, 1.95), (-.4, 0, 2.35), (0, -.4, 1), .55, 4, .1, 'pod')
    mark('eye', (0, -1.6, .3), (0, -1, 0))


def tentacle(pts, r=.17, seed=0):
    q = body(pts, lambda u, a: max(.02, r * (1 - u * .82)), 'squid', 14, .07, side=(1, .3, 0)) if False else taper(pts, r, r * .16, 'squid', 14, .07)
    q = [V(p) for p in (q or pts)]
    for i in range(2, len(q) - 2, 2):
        u = i / len(q)
        t = (q[i + 1] - q[i - 1]).normalized()
        o = (V((0, -.2, -1)) - t * V((0, -.2, -1)).dot(t)).normalized()
        w = r * (1 - u * .84)
        blob(q[i] + o * w * .92, w * .34, 'mochi', sub=1)


def thing():
    """Something has the lid open. The crate is as long as the drone, its hinge at the back."""
    L = 2.0
    hull([(x, y, z) for x, z in ((-.8, -.9), (.8, -.9), (-.95, -.7), (.95, -.7), (-.95, .3), (.95, .3)) for y in (-L, L)], 'dark', .05, 2)
    for s in (-1, 1):
        for i in range(17):
            box(s * .97, -L + .3 + i * .212, -.22, .1, .09, .92, 'gun', .012)
        for y in (-1.3, 0, 1.3):
            with at(s * .98, y, -.76, rz=s * 90):
                lamp(.34, .08)
        for y in (-L, L):
            hull([(s * x, y + math.copysign(b, y), z) for x, z in ((.7, .36), (1.04, .36), (1.04, -.8), (.7, -.98)) for b in (-.3, .08)], 'enamel', .03, 1)
    for x in (-.5, 0, .5):
        with at(x, -L - .04, -.3):
            box(0, 0, 0, .3, .1, .8, 'gun', .02)
    hull([(x, y, z) for x in (-.86, .86) for y in (-L + .1, L - .1) for z in (.24, .34)], 'gap', 0)
    # the lid
    with at(0, L - .1, .42, rx=-13):
        hull([(x, y, z) for x, z in ((-.98, .0), (.98, .0), (-.98, .26), (.98, .26), (-.8, .42), (.8, .42)) for y in (-2 * L + .04, .12)], 'enamel', .04, 2)
        hull([(x, y, z) for x in (-.88, .88) for y in (-2 * L + .1, .0) for z in (-.08, .02)], 'dark', .02)
        for y in (-3.4, -1.9, -.5):
            hull([(x, y + b, z) for x, z in ((-1.03, -.02), (1.03, -.02), (-1.03, .3), (1.03, .3), (-.8, .48), (.8, .48)) for b in (-.12, .12)], 'gun', .025, 1)
            for s in (-1, 1):
                rect(s * 1.04, y, .14, .02, .1, .12, 'lamp', 0)
    for s in (-1, 1):
        bracket((s * .98, L - .2, .1), (s * .98, L - .15, .5), .14)
        with at(s * .62, -1.5, .52, rz=s * 60):
            slit(.3, .12, 'spore')
        with at(s * .8, -.4, .46, rz=s * 90):
            slit(.34, .1, 'spore')
    with at(0, -1.72, .6):
        slit(.4, .14, 'spore')
    for i, p in enumerate((((.3, -1.6, .5), (.6, -2.3, .8), (.5, -2.7, .3), (.3, -2.65, -.3), (.5, -2.4, -.55)),
                           ((-.4, -1.5, .6), (-.6, -2.2, 1.3), (-.45, -2.5, 1.9), (-.1, -2.3, 2.1), (-.1, -2.1, 1.8)),
                           ((.7, -.9, .5), (1.3, -1.0, .75), (1.5, -.9, .2), (1.35, -.7, -.45), (1.6, -.6, -.7)),
                           ((-.7, -.6, .5), (-1.3, -.6, .75), (-1.55, -.5, .2), (-1.35, -.35, -.4), (-1.6, -.2, -.6)),
                           ((.7, .5, .4), (1.25, .5, .5), (1.4, .7, .0), (1.25, .8, -.4)),
                           ((-.7, .7, .4), (-1.25, .8, .5), (-1.4, 1.0, .0), (-1.25, 1.1, -.4)))):
        tentacle([V(q) for q in p], .19 - .02 * (i > 3), i)
    rime([(V((s * 1.0, -1.7 + .5 * i, .36)), (s * .4, 0, 1)) for s in (-1, 1) for i in range(8)], .16, 5)
    for s in (-1, 1):
        for i in range(8):
            taper([(s * .96, -1.6 + .45 * i, -.88), (s * .96, -1.6 + .45 * i, -1.12 - .1 * (i % 3))], .045, .006, 'ice', 6, .1)
    for y in (-1.3, 1.3):
        for s in (-1, 1):
            jet((s * .55, y, -.98), .26)
    mark('eye', (0, -2.1, .6), (0, -1, 0))


def aspic():
    """Quicksilver that climbs out of its dish."""
    lathe([(.5, -1.25), (1.2, -1.1), (1.75, -.55), (1.95, .05), (2.0, .14), (1.86, .2), (1.7, .1), (1.45, -.4), (.5, -.8)], 'olive', 36, bevel=.02)
    lathe([(1.84, .1), (2.02, .08), (2.06, .2), (1.98, .3), (1.84, .26), (1.84, .1)], 'glaze', 36, bevel=.012)
    for i in range(12):
        with at(*turn(30 * i, 1.99, .16), rz=30 * i):
            box(0, 0, 0, .42, .2, .3, 'dark', .025)
            rect(0, -.11, 0, .2, .03, .08, 'lamp' if i % 3 else 'coolant', 0)
    blob((0, 0, .35), 1.0, 'mercury', (1.3, 1.3, .95), .12, 3, 4)
    rnd = random.Random(6)
    for d in spread(46, 4):
        if d.z < -.12:
            continue
        r = rnd.uniform(.16, .46)
        blob((d.x * 1.32, d.y * 1.32, .3 + d.z * .95), r, 'mercury', (1, 1, .95), 0, 0, 3 if r > .3 else 2)
    for i in range(7):
        a = 51 * i + 10
        blob(turn(a, 1.35, .5 + .3 * (i % 3)), .17, 'steel' if i % 2 else 'butter', sub=2)
    for a in (-30, 20, 80, 160, 230, 290):  # over the rim
        q = [turn(a, 1.3, .5), turn(a, 1.9, .42), turn(a, 2.12, .2), turn(a, 2.12, -.3 - .2 * (a % 40 == 0))]
        taper(q, .3, .13, 'mercury', 12, .09)
        blob(q[-1], .19, 'mercury', (1, 1, 1.3), sub=3)
    taper([(.1, 0, 1.2), (.0, -.05, 1.6), (.25, -.05, 1.85), (.5, -.05, 1.7)], .4, .1, 'mercury', 14, .07)
    for p, r in (((-1.1, 0, 1.9), .14), ((.9, .3, 2.1), .1)):
        blob(p, r, 'mercury', sub=2)
    ringdeck(2.2, -.5, n=4, size=.38)
    jet((0, 0, -1.25), .4)
    mark('eye', (0, -.6, 1.7), (0, -1, 0))


def popcorn(p, r, rnd):
    p = V(p)
    for k in range(4):
        blob(p + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * r * .6, r * rnd.uniform(.5, .75), 'popcorn', (1, 1, 1), .3, rnd.randrange(99), 2)


def popimp():
    """A striped bucket that throws what it pops."""
    n = 16
    for i in range(n):
        a0, a1 = 360 * i / n, 360 * (i + 1) / n
        hull([turn(a, r, z) for a in (a0, a1) for r, z in ((1.28, .75), (.86, -1.3), (1.12, .75), (.72, -1.3))], 'scarlet' if i % 2 else 'enamel', .008)
    lathe([(1.2, .68), (1.36, .7), (1.4, .82), (1.3, .9), (1.16, .86)], 'gun', 32, bevel=.014)
    lathe([(.4, -1.5), (.8, -1.42), (.96, -1.24), (.9, -1.1), (.7, -1.1)], 'dark', 28, bevel=.016)
    for a in range(0, 360, 60):
        with at(*turn(a, 1.36, .72), rz=a, rx=-10):
            hull([(x, y, z) for x, z in ((-.18, -.3), (.18, -.3), (.22, .16), (-.22, .16)) for y in (.04, -.1)], 'soot', .02, 1)
        with at(*turn(a + 30, .97, -1.18), rz=a + 30):
            lamp(.24, .09)
    rnd = random.Random(3)
    for i in range(38 if S.lite else 54):
        k = math.sqrt((i + .5) / 54)
        a = i * 137.5
        popcorn(turn(a, 1.1 * k, .98 + .72 * (1 - k * k) + rnd.uniform(-.08, .08)), .25, rnd)
    for p in ((1.6, -.3, 1.0), (-1.5, .2, 1.4), (.4, -.9, 2.1)):
        popcorn(p, .15, rnd)
    for s in (-1, 1):  # horns
        q = [V((s * .85, 0, 1.0)), V((s * 1.05, 0, 1.5)), V((s * 1.15, 0, 2.0)), V((s * .8, 0, 2.5))]
        body(q, lambda u, a: (.27 * (1 - u) ** .8 + .012) * (1 + .1 * math.sin(u * 40)), 'scarlet', 12, .07, side=(0, 1, 0))
        with aim(q[0] - V((0, 0, .1)), q[1]):
            lathe([(.2, 0), (.34, .04), (.34, .2), (.24, .26)], 'gun', 18, bevel=.014)
        # the two guns
        bracket((s * 1.0, -.2, -.1), (s * 1.4, -.3, -.1), .14)
        for k in range(4):
            o = V((s * 1.45 + .1 * math.cos(TAU * (k + .5) / 4), 0, -.1 + .1 * math.sin(TAU * (k + .5) / 4)))
            with at(o.x, 0, o.z):
                lathe([(.075, .2), (.075, .95), (.09, .97), (.09, 1.05), (.045, 1.05)], 'gun', 10, 'y')
        with at(s * 1.45, 0, -.1):
            lathe([(.12, -.25), (.24, -.2), (.26, .25), (.18, .35)], 'dark', 18, 'y', .014)
            lathe([(.12, .7), (.22, .7), (.22, .8), (.12, .8)], 'glaze', 16, 'y')
    mark('muzzle', (0, -.7, 1.6), (0, -1, .3))
    mark('eye', (0, -1.3, .2), (0, -1, 0))

    def bat():
        a, b, c = V((1.2, .35, .5)), V((1.9, .5, 1.1)), V((2.9, .6, 1.5))
        bracket(a, b, .11)
        taper([b, c], .09, .03, 'gun', 8, .2)
        tips = [c, V((2.75, .62, .75)), V((2.3, .6, .2)), V((1.7, .5, .0))]
        for t in tips[1:]:
            taper([b, b.lerp(t, .5) + V((0, -.05, .06)), t], .06, .02, 'gun', 7, .15)
        for t0, t1 in zip(tips, tips[1:]):
            m = t0.lerp(t1, .5).lerp(b, .2)
            for y in (0,):
                hull([b + V((0, e, 0)) for e in (-.015, .015)] + [t0 + V((0, e, 0)) for e in (-.015, .015)] + [m + V((0, e, 0)) for e in (-.015, .015)], 'scarlet', 0)
                hull([b + V((0, e, 0)) for e in (-.015, .015)] + [t1 + V((0, e, 0)) for e in (-.015, .015)] + [m + V((0, e, 0)) for e in (-.015, .015)], 'scarlet', 0)
    pair('wing', (1.2, .35, .5), bat, 'popimp')
    node('tail', (0, .9, -.6), 'popimp')
    with part('tail'):
        q = [(0, .85, -.7), (0, 1.5, -1.1), (0, 2.1, -.7), (0, 2.2, .0), (0, 2.6, .35)]
        tube(q, .09, 'blood', 10, rib=.12)
        with aim(q[-2], q[-1]):
            lathe([(.08, .6), (.16, .66), (.16, .9), (.1, .96)], 'gun', 12, bevel=.01)
            hull([(x, y, z) for x, z in ((-.24, .92), (.24, .92), (0, 1.4)) for y in (-.05, .05)], 'scarlet', .012)
    for i in range(3):
        jet(turn(120 * i, .55, -1.5), .28)


def tin(a, b, r, m0, m1):
    """A dented food tin around a limb."""
    a, b = V(a), V(b)
    with aim(a, b):
        L = (b - a).length
        for z0, z1, m in ((0, .34, m0), (.34, .68, m1), (.68, 1, m0)):
            lathe([(r * .8, L * z0), (r, L * z0 + .004), (r, L * z1 - .004), (r * .8, L * z1)], m, 22)
        for z in (0, .34, .68, 1):
            lathe([(r * .9, L * z - .035), (r * 1.06, L * z - .03), (r * 1.06, L * z + .03), (r * .9, L * z + .035)], 'steel', 22)


@walks
def larder():
    """Tins for limbs, a pot for a chest, a pan for a hat."""
    me = S.node
    # pot
    lathe([(.5, 1.75), (1.0, 1.8), (1.1, 1.95), (1.12, 3.3), (1.2, 3.36), (1.2, 3.46), (.95, 3.5), (.4, 3.55)], 'steel', 34, bevel=.02)
    lathe([(1.08, 2.0), (1.16, 2.02), (1.16, 2.16), (1.08, 2.18)], 'gun', 34)
    for a in range(30, 360, 60):
        with at(*turn(a, 1.18, 3.3), rz=a):
            box(0, 0, 0, .34, .16, .34, 'dark', .025)
            rect(0, -.09, 0, .2, .03, .07, 'lamp', 0)
    for a in (0, 180):  # the porthole, on its back as well
        with at(rz=a):
            with at(0, -1.02, 2.72):
                lathe([(.5, .0), (.72, .06), (.74, .2), (.62, .28), (.5, .24), (.46, .1), (.5, 0)], 'glaze', 28, 'y', .014)
                lathe([(0, .17), (.3, .16), (.5, .1)], 'doughred', 22, 'y')
                blob((-.12, -.14, .06), .24, 'ham', (1, .5, 1), .1, 3, 3)
                blob((.18, -.14, -.12), .2, 'ham', (1, .5, 1), .1, 5, 3)
                lathe([(.44, .15), (.49, .2), (.52, .15)], 'butter', 24, 'y')
                for i in range(6):
                    with at(ry=60 * i):
                        box(0, -.18, .68, .22, .2, .14, 'gun', .02)
    node('head', (0, 0, 3.5), me)
    with part('head'):
        lathe([(.3, 3.45), (.44, 3.5), (.44, 3.62), (.3, 3.66)], 'gun', 22, bevel=.014)
        lathe([(.36, 3.64), (.62, 3.68), (.64, 3.76), (.64, 4.2), (.56, 4.28), (.3, 4.3)], 'enamel', 28, bevel=.016)
        with at(0, -.63, 3.96):
            slit(.62, .1)
        for s in (-1, 1):
            with at(s * .56, -.32, 3.96, rz=s * 60):
                slit(.22, .09)
            cyl(s * .66, 0, 3.95, .16, .14, 'gun', 'x', .02, 16)
        with at(0, 0, 4.42, rx=5, ry=4):
            lathe([(0, .0), (.7, .0), (.98, .22), (1.04, .24), (1.0, .28), (.9, .24), (.66, .07), (0, .06)], 'soot', 32)
            taper([(.9, .1, .2), (1.35, .15, .3), (1.85, .2, .32)], .08, .07, 'enamel', 8, .2)
        mark('eye', (0, -.8, 3.96), (0, -1, 0), 'head')

    def arm_():
        a, b, c = V((1.2, 0, 3.15)), V((1.7, .05, 2.6)), V((1.85, -.35, 1.75))
        joint(*a, .3, .5, 'x', 'gun')
        hull([a + V(p) for p in ((.0, -.34, .2), (.0, .34, .2), (.5, -.3, .1), (.5, .3, .1), (.1, -.24, .42), (.1, .24, .42), (.56, -.26, -.25), (.56, .26, -.25))], 'enamel', .03, 1)
        bracket(a, b, .17)
        tin(b, c, .42, 'amber', 'scarlet')
        with aim(c, c + (c - b)):
            lathe([(.2, 0), (.28, .05), (.28, .14), (.2, .2)], 'gun', 16)
            hull([(x, y, z) for x in (-.36, .36) for y in (-.3, .3) for z in (.2, .72)], 'dark', .06, 1)
            for i in range(4):
                hull([(-.36 + .24 * i + x, y, z) for x in (-.1, .1) for y, z in ((-.42, .36), (-.42, .8), (-.1, .86), (-.24, .3))], 'gun', .03)
    pair('arm', (1.2, 0, 3.15), arm_, me)
    hull([(x, y, z) for x in (-.7, .7) for y in (-.45, .45) for z in (1.5, 1.85)], 'dark', .05, 2)
    for side, s in (('L', 1), ('R', -1)):
        node('thigh' + side, (s * .6, 0, 1.6), me)
        node('shin' + side, (s * .72, -.08, 1.05), 'thigh' + side)
        node('foot' + side, (s * .74, .0, .3), 'shin' + side)
        with part('thigh' + side):
            joint(s * .6, 0, 1.6, .28, .44, 'x', 'gun')
            bracket((s * .6, 0, 1.6), (s * .72, -.08, 1.05), .22)
            hull([(s * .66 + x, y, z) for x in (-.26, .26) for y, z in ((-.34, 1.62), (-.4, 1.2), (-.2, 1.7), (-.2, 1.1))], 'enamel', .03, 1)
        with part('shin' + side):
            tin((s * .72, -.04, 1.05), (s * .74, 0, .34), .44, 'scarlet' if s < 0 else 'olive', 'amber')
        with part('foot' + side):
            hull([(s * .74 + x, y, z) for x in (-.42, .42) for y, z in ((-.75, 0), (.5, 0), (-.7, .2), (-.2, .38), (.4, .36))], 'gun', .04, 2)
            for i in (-1, 0, 1):
                hull([(s * .74 + i * .28 + x, y, z) for x in (-.12, .12) for y, z in ((-.7, 0), (-1.0, 0), (-.7, .24), (-.94, .14))], 'dark', .025)


MAKE = {f.__name__: f for f in (mother, jelly, thing, aspic, popimp, larder)}
