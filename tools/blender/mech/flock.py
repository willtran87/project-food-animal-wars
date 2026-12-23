"""The great birds, after picture 32: a slim hull, wings of separate blades, a sensor head with a probe."""
from drones import *  # noqa: F401,F403
from drones import S, TAU, V, aim, at, blob, body, bolt, box, bracket, chain, cyl, feather, fill, flex, hull, jet, joint, lamp, lathe, lens, mark, math, node, pair, part, random, rect, slit, strap, swell, taper, torch, tube, turn, visor

HIP, ELBOW, WRIST = V((.5, -.1, .3)), V((1.45, .02, .98)), V((2.45, .12, 1.42))


def arm(main, second):
    """The two bones of a wing."""
    joint(*HIP, .24, .42, 'y', 'gun')
    for a, b, w, m in ((HIP, ELBOW, .22, main), (ELBOW, WRIST, .2, second)):
        with aim(a, b, up=(0, -.5, 1)):
            L = (b - a).length
            hull([(x * w * k, y, z) for z, k in ((.1, .7), (L * .45, 1.1), (L * .95, .7)) for x in (-1, 1) for y in (-.12, -.25)], m, .025, 1)
            hull([(x * w * .55, y, z) for z in (0, L) for x in (-1, 1) for y in (-.12, .1)], 'dark', .015)
            for k in (.3, .7):
                with at(0, -.26, L * k):
                    lamp(.1, .05)
    joint(*ELBOW, .19, .36, 'y', 'dark')
    joint(*WRIST, .15, .32, 'y', 'gun')


def roots(n):
    """Where the blades of a wing begin and which way they go: (place, direction, how far in)."""
    for i in range(n):
        u = i / (n - 1)
        a = math.radians(16 - u * 84)
        yield WRIST.lerp(HIP, u * .8) + V((0, .06, -.02)), V((math.cos(a), .2 + u * .14, math.sin(a) + .06)).normalized(), u


def blades(mats, main, second, n=9, L=2.7, w=.2, tip=None):
    def f():
        arm(main, second)
        for i, (p, d, u) in enumerate(roots(n)):
            l = L * (1 - .5 * u ** 1.2)
            with aim(p, p + d, up=(0, -1, .3)):
                hull([(x, y, z) for z, k in ((-.05, .1), (.4, .15)) for x in (-k, k) for y in (-.09, .05)], 'dark', .014)
            feather(p + d * .12, p + d * l + V((0, .1, -.06 * l)), (0, -1, .3), w, mats[i % len(mats)], tip, .08, .04)
    return f


def bird(main, second, food=None, probe=1.5, cap=None, r=.46):
    me = S.node
    hull([(x, y, z) for x, y, z in ((-.34, -1.1, .3), (.34, -1.1, .3), (-.42, .2, .36), (.42, .2, .36), (-.24, 1.6, .2), (.24, 1.6, .2), (-.3, -1.1, -.3), (.3, -1.1, -.3), (-.36, .3, -.4), (.36, .3, -.4), (-.2, 1.6, -.14), (.2, 1.6, -.14))], 'dark', .04, 2)
    if food:
        body([(0, y, .14) for y in (-1.0, -.2, .8, 1.5)], swell((0, .3), (.3, r), (.65, r * .96), (1, .22)), food, 18, .1)
    for y in (-.75, .0, .75, 1.35):
        k = r + .07 - max(0, y - .5) * .24
        lathe_y(y, [(k - .07, -.08), (k + .02, -.07), (k + .04, 0), (k + .02, .07), (k - .07, .08)], 'gun', .14)
    for s in (-1, 1):
        hull([(s * x, y, z) for x, y, z in ((.05, -.95, .66), (.05, .5, .7), (.34, .4, .6), (.4, -.8, .52), (.5, -.3, .3), (.46, .3, .34), (.05, -.6, .5))], main, .025, 1)
        hull([(s * x, y, z) for x, y, z in ((.3, .75, .5), (.05, .75, .58), (.05, 1.6, .42), (.2, 1.6, .34), (.34, .9, .3))], second, .02)
        hull([(s * x, y, z) for x, y, z in ((.34, -1.0, -.1), (.52, -.5, -.16), (.5, .4, -.2), (.3, .9, -.2), (.2, .8, -.44), (.3, -.7, -.42))], main, .025, 1)
        with at(s * .52, -.05, -.24, rz=s * 90):
            lamp(.36, .08)
        flex([(s * .3, -1.1, -.2), (s * .6, -.7, -.05), (s * .52, -.2, .1)], .05)
    for x, y in ((0, -.6), (-.24, .7), (.24, .7)):
        jet((x, y, -.46), .2)
    node('head', (0, -1.1, .05), me)
    with part('head'):
        with aim((0, -1.0, .06), (0, -1.5, .0)):
            lathe([(.36, 0), (.4, .06), (.38, .2), (.3, .26), (.26, .5)], 'gun', 18, bevel=.014)
        with at(0, -1.35, .0, rx=4):
            visor(1.5, .46, .5, main, second, .4, jaw=False)
            if cap:
                cap()
            taper([(0, -1.3, -.16), (0, -1.3 - probe * .5, -.2), (0, -1.3 - probe, -.26)], .06, .018, 'steel', 8, .3)
            lathe([(.08, 1.28), (.11, 1.33), (.11, 1.46), (.06, 1.54)], 'gun', 14, 'y', .01)
            cyl(0, -1.3 - probe, -.26, .03, .12, 'lamp', 'y', 0, 8)
    mark('eye', (0, -2.9, -.1), (0, -1, 0), 'head')
    mark('muzzle', (0, -2.9, -.1), (0, -1, 0), 'head')


def lathe_y(y, prof, mat, z=0., x=0.):
    with at(x, y, z):
        lathe([(r, -h) for r, h in prof], mat, 24, 'y', .012)


def tailfan(mats, n=9, L=2.2, spread=56, drop=.25, w=.17, tip=None):
    me = S.node
    node('tail', (0, 1.55, .1), me)
    with part('tail'):
        lathe_y(1.62, [(.22, -.1), (.3, -.04), (.3, .12), (.2, .2)], 'gun', .05)
        for i in range(n):
            a = math.radians(-spread / 2 + spread * i / (n - 1))
            d = V((math.sin(a), math.cos(a), -drop - .1 * math.cos(a * 2))).normalized()
            feather(V((0, 1.62, .08 - .01 * (i % 2))) + d * .1, V((0, 1.62, .08)) + d * L * (1 - .18 * abs(math.sin(a) * 1.6)), (0, .2, 1), w, mats[i % len(mats)], tip, .07, .03)


def drumstick(p, d, L=.95, r=.24):
    """A roasted wing on a spit."""
    p, d = V(p), V(d).normalized()
    q = [p, p + d * L * .5, p + d * L]
    body(q, swell((0, .06), (.22, .085), (.48, r * .72), (.74, r), (.93, r * .66), (1, .05)), 'roast', 14, .07)
    taper([p - d * .16, p, p + d * L * .3], .055, .05, 'bone', 7, .1)
    blob(p - d * .16, .1, 'bone', sub=2)


def spits(burn=False):
    def f():
        arm('scarlet', 'scarlet')
        for i, (p, d, u) in enumerate(roots(6)):
            L = 1.8 - .5 * u
            e = p + d * L
            taper([p, p.lerp(e, .5), e + d * .32], .045, .008, 'steel', 7, .25)
            drumstick(p + d * .3, d, L * .64, .34 - .06 * u)
            if burn:
                feather(p + d * .3, p + d * (L + .6), (0, 1, .1), .2, ['amber', 'scarlet'][i % 2], 'heat', .05, .05)
    return f


def grill(core='heat'):
    """The turning fire in the chest, and the baskets of coals."""
    me = S.node
    lathe_y(-.78, [(.62, -.14), (.8, -.12), (.86, 0), (.8, .14), (.64, .16), (.6, .0), (.62, -.14)], 'glaze', .1)
    lathe_y(-.8, [(0, -.03), (.62, -.02), (.62, .02)], core, .1)
    node('roll', (0, -.78, .1), me)
    with part('roll'):
        for i in range(10):
            with at(0, -.86, .1, ry=36 * i):
                hull([(x, y, z) for x, z in ((-.03, .1), (.03, .1), (.055, .62), (-.055, .62)) for y in (-.05, .02)], 'dark', .008)
        lathe_y(-.86, [(.05, -.05), (.17, -.03), (.17, .1), (.08, .12)], 'gun', .1)
    for s in (-1, 1):
        a = V((s * .5, .3, -.15))
        b = V((s * 1.05, .1, -.2))
        bracket(a, b, .1)
        for k in range(3):
            o = turn(120 * k, .34)
            taper([b, b + o + V((0, 0, -.62))], .022, .022, 'steel', 5, .2)
        with at(b.x, b.y, b.z - .82):
            lathe([(.2, -.22), (.32, -.12), (.4, .1), (.44, .2), (.36, .18), (.3, .0), (.18, -.12)], 'gun', 18, bevel=.01)
            for k in range(7):
                blob(turn(51 * k, .2 if k else 0, .14 + .05 * (k % 2)), .14, 'heat' if k % 2 else 'charcoal', (1, 1, .8), .3, k, 2)
        torch(b + V((0, 0, -.62)), (0, 0, 1), .26)


def rotisserie():
    def comb():
        for i in range(3):
            taper([(0, -.2 + .1 * i, .4), (0, -.22 + .16 * i, .75 + .06 * (i % 2)), (0, -.05 + .2 * i, 1.0)], .07, .01, 'scarlet', 7, .1)
    bird('scarlet', 'soot', 'roast', cap=comb)
    grill()
    pair('wing', HIP, spits(), 'rotisserie')
    tailfan(['steel', 'scarlet'], 5, 1.5, 44, .1, .12)


def ragingrotisserie():
    def fire_crown():
        for i in range(3):
            q = [V((0, -.2, .4)), V(((i - 1) * .24, -.12, .8)), V(((i - 1) * .42, .0, 1.15 + .12 * (i == 1)))]
            taper(q, .05, .03, 'glaze', 6, .1)
            blob(q[-1] + V((0, 0, .1)), .14, 'heat', sub=2)
    bird('scarlet', 'scarlet', 'roast', cap=fire_crown)
    grill('butter')
    torch((0, -1.5, 1.2), (0, .5, 1), .4, 'head')
    pair('wing', HIP, spits(True), 'ragingrotisserie')
    for s, side in ((1, 'wingL'), (-1, 'wingR')):  # fire along both wings
        for i, (p, d, u) in enumerate(roots(6)):
            if i % 2 == 0:
                q = p + d * (1.3 - .4 * u)
                torch((s * q.x, q.y, q.z), (s * d.x, d.y + .5, d.z + .5), .32, side)
    tailfan(['scarlet', 'amber'], 7, 1.9, 56, .1, .15, 'heat')
    torch((0, 3.0, .0), (0, 1, .4), .4, 'tail')


def magpie():
    bird('enamel', 'soot', None, 1.3)
    with aim((0, -.35, -.62), (0, .75, -.6), up=(0, 0, 1)):  # the egg it carries
        body([(0, 0, z) for z in (0, .35, .75, 1.1)], swell((0, .06), (.12, .27), (.45, .42), (.8, .33), (1, .06)), 'enamel', 18, .07)
        for z in (.28, .8):
            lathe([(.38, z - .05), (.44, z - .04), (.44, z + .04), (.38, z + .05)], 'gun', 20)
    pair('wing', HIP, blades(['jade', 'slate', 'violet', 'jade'], 'soot', 'enamel', 9, 2.8), 'magpie')
    tailfan(['jade', 'violet', 'slate'], 9, 2.7, 46, .4)
    c = V((0, .1, -1.15))
    bracket((0, .1, -.9), c, .08)
    for k in range(3):  # the claw and what it stole
        o = turn(120 * k + 30, 1)
        taper([c, c + o * .3 + V((0, 0, -.12)), c + o * .3 + V((0, 0, -.38)), c + o * .08 + V((0, 0, -.52))], .06, .012, 'steel', 7, .08)
    tube([c + V((.2 * math.cos(a), 0, -.55 + .2 * math.sin(a))) for a in (TAU * i / 12 for i in range(13))], .03, 'glaze', 6)
    for x, y, z, m in ((.2, -.08, -.95, 'scarlet'), (.3, .1, -.72, 'enamel'), (-.05, .12, -1.02, 'glaze')):
        with at(*(c + V((x, y, z))), rz=30 * x * 10, rx=20):
            lathe([(0, .0), (.13, .0), (.16, .05), (.13, .06), (0, .04)], m, 12, 'y')
    p = c + V((-.22, -.04, -.72))
    tube([p + V((.09 * math.cos(a), 0, .09 * math.sin(a))) for a in (TAU * i / 8 for i in range(9))], .028, 'glaze', 6)
    box(p.x, p.y, p.z - .3, .05, .05, .44, 'glaze', .008)
    box(p.x + .07, p.y, p.z - .46, .12, .04, .05, 'glaze', .008)
    box(p.x + .07, p.y, p.z - .36, .1, .04, .05, 'glaze', .008)


def crow():
    bird('soot', 'violet', 'doughred', 1.5)
    pair('wing', HIP, blades(['soot', 'violet', 'soot'], 'soot', 'soot', 10, 3.0, .2), 'crow')
    tailfan(['soot', 'violet'], 8, 2.5, 50, .3)
    lathe_y(-.98, [(.4, -.1), (.56, -.06), (.56, .08), (.42, .12)], 'gun', .08)
    for i in range(9):  # a collar of teeth
        a = -100 + 200 * i / 8
        p = V((.54 * math.sin(math.radians(a)), -1.0, .08 + .54 * math.cos(math.radians(a))))
        o = V((p.x, 0, p.z - .08)).normalized()
        taper([p, p + o * .16 + V((0, -.2, 0)), p + o * .04 + V((0, -.52, 0))], .085, .008, 'ivory', 8, .08)
    c = V((0, .1, -1.3))
    for s in (-1, 1):
        taper([(s * .3, .1, -.4), c + V((s * .2, 0, .42))], .03, .03, 'steel', 6, .2)
    with at(*c):  # the flask
        lathe([(0, -.42), (.24, -.4), (.42, -.18), (.42, .0), (.26, .22), (.13, .32), (.13, .46)], 'squid', 22)
        lathe([(.15, .4), (.2, .43), (.2, .54), (.12, .6), (0, .6)], 'glaze', 16)
        lathe([(.2, -.5), (.4, -.42), (.46, -.26), (.42, -.24), (.3, -.38)], 'gun', 20, bevel=.01)
        lathe([(.43, -.08), (.47, -.06), (.47, .02), (.43, .04)], 'gun', 20)
    for s in (-1, 1):
        flex([(s * .1, .1, -.72), (s * .5, .3, -.5), (s * .4, .7, -.2)], .05, 'pink')


def feastbird():
    bird('gilt', 'gilt', None, 1.4)
    body([(0, y, .42) for y in (-.95, -.2, .7, 1.45)], swell((0, .3), (.25, .62), (.6, .78), (.9, .55), (1, .3)), 'roast', 22, .09)
    for s in (-1, 1):
        drumstick((s * .4, 1.75, .65), (s * .3, -1, .05), 1.3, .34)
        for i in range(3):
            q = V((s * .12, -.2 + i * .36, 1.12 + .03 * i))
            taper([q, q + V((s * .2, .1, .06)), q + V((s * .42, .16, .0))], .022, .01, 'pod', 5, .08)
            for k in range(5):
                m = q + V((s * .08 * k, .03 * k, .05))
                taper([m, m + V((.05, .12 if k % 2 else -.12, .06))], .016, .005, 'pod', 4, .1)
    for y, r in ((-.72, .66), (1.3, .56)):
        lathe_y(y, [(r - .07, -.09), (r + .02, -.08), (r + .05, 0), (r + .02, .08), (r - .07, .09)], 'gilt', .42)
    with at(0, -1.02, .5):
        lens(.36, .26, 'butter', 'gilt')
    pair('wing', HIP, blades(['scarlet', 'scarlet', 'gilt'], 'gilt', 'gilt', 10, 2.6, .19), 'feastbird')
    node('tail', (0, 1.5, .5), 'feastbird')
    with part('tail'):
        lathe_y(1.55, [(.3, -.1), (.42, -.06), (.42, .1), (.3, .16)], 'gilt', .5)
        for i, m in enumerate(('juice', 'butter', 'spore', 'coolant', 'juice', 'butter', 'spore')):
            a = math.radians(-81 + 27 * i)
            d = V((math.sin(a), .34, math.cos(a))).normalized()
            p, e = V((0, 1.6, .5)) + d * .3, V((0, 1.6, .5)) + d * 2.35
            with aim(p, e, up=(0, -1, 0)):
                L = 2.05
                hull([(x, y, z) for z, w in ((0, .07), (.5, .16), (1.3, .3), (1.75, .33), (2.05, .2)) for x in (-w, w) for y in (-.03, .04)], ['scarlet', 'gilt'][i % 2], .015, 1)
                taper([(0, -.05, 0), (0, -.06, 1.4)], .035, .025, 'glaze', 6, .3)
                for k in (-1, 1):
                    with at(0, k * .05, 1.72, rz=0 if k < 0 else 180):
                        lathe([(.17, 0), (.23, .02), (.22, .1), (.17, .1)], 'glaze', 18, 'y', .008)
                        lathe([(0, .13), (.1, .12), (.17, .05)], m, 14, 'y')


MAKE = {f.__name__: f for f in (rotisserie, ragingrotisserie, magpie, crow, feastbird)}
