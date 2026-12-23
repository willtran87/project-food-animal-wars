"""The small beasts, after picture 34: low, fast machines on short steel legs."""
from drones import *  # noqa: F401,F403
from drones import S, TAU, V, aim, at, blob, body, bolt, box, bracket, chain, cyl, flex, hull, jet, joint, lamp, lathe, lens, limb, mark, math, node, on, pair, part, plate, random, rect, slit, strap, swell, taper, torch, tube, turn, walks
from organic import fan as spread


def limb3(hip, knee, foot, main, r=.13, mat='dark'):
    """A short leg: two bones, a plate and a square foot."""
    hip, knee, foot = V(hip), V(knee), V(foot)
    joint(*hip, r * 1.5, r * 2.2, 'x', 'gun', 16)
    bracket(hip, knee, r, mat)
    bracket(knee, foot + V((0, 0, r)), r * .8, mat)
    for a, b, k in ((hip, knee, 1.), (knee, foot + V((0, 0, r)), .8)):
        d = (b - a)
        o = V((math.copysign(.8, hip.x) if abs(hip.x) > .01 else 0, -.5, .5)).normalized()
        o = (o - d.normalized() * o.dot(d.normalized())).normalized()
        with aim(a + o * r * .7, b + o * r * .7, up=o):
            L = d.length
            hull([(x * r * k, y, z) for z, w in ((L * .18, .8), (L * .5, 1.), (L * .84, .6)) for x in (-w, w) for y in (0, -r * .7)], main, .015)
    hull([(foot.x + x * r * 1.5, foot.y + y, z) for x in (-1, 1) for y, z in ((-r * 2.4, .0), (r * 1.4, .0), (-r * 2.0, r * .9), (-r * .8, r * 1.8), (r * 1.1, r * 1.6))], 'gun', .02, 1)
    with at(foot.x, foot.y - r * 1.7, r * 1.25, rx=-35):
        rect(0, 0, 0, r * 1.2, .03, .04, 'lamp', 0)


def ratbody(z=1.0, main='olive', ears=True, whiskers=True):
    """Everything of a rat but its legs and its tail."""
    along = lambda: aim((0, -1.1, z), (0, 1.4, z), up=(0, 0, 1))
    with along():
        body([(0, 0, h) for h in (0, .5, 1.2, 1.9, 2.5)], swell((0, .4), (.3, .56), (.7, .6), (1, .34)), 'dark', 18, .12)
        surf = limb([(0, .46), (.6, .62), (1.4, .68), (2.0, .62), (2.5, .42)], .62)
        for v0, v1 in ((.06, .62), (.7, 1.36), (1.44, 2.1)):
            for s in (-1, 1):
                plate(surf, [(s * a, b) for a, b in ((.01, v0), (1.02, v0 + .04), (1.1, v1 - .06), (.01, v1))], .09, main, .02, .035, .14, bolts=.026)
        for v, r in ((.66, .72), (1.4, .78), (2.14, .7)):
            lathe([(r - .08, v - .06), (r, v - .05), (r + .02, v), (r, v + .05), (r - .08, v + .06)], 'gun', 22, bevel=.01)
        for s in (-1, 1):
            with on(surf, s * 1.18, 1.0, .06):
                lamp(.08, .3)
            with on(surf, s * .72, .34, .13):
                from hs import stripes
                stripes([(-.08, -.14), (.08, -.14), (.08, .14), (-.08, .14)], .015)
    # head: a cone with a band across it
    hull([(x, y, h) for x, y, h in ((-.4, -1.0, z + .42), (.4, -1.0, z + .42), (-.46, -1.05, z - .2), (.46, -1.05, z - .2), (-.3, -1.6, z + .22), (.3, -1.6, z + .22), (-.34, -1.6, z - .26), (.34, -1.6, z - .26), (-.09, -2.2, z - .22), (.09, -2.2, z - .22), (0, -2.16, z - .08), (0, -2.1, z - .34))], main, .03, 1)
    for s in (-1, 1):
        hull([(s * x, y, h) for x, y, h in ((.18, -1.2, z + .42), (.4, -1.16, z + .3), (.42, -1.3, z - .08), (.2, -1.95, z - .1), (.1, -1.9, z + .02), (.26, -1.6, z + .28), (.36, -1.5, z - .14))], 'dark', .015)
        with at(s * .36, -1.56, z + .08, rz=s * 68, ry=s * 12):
            slit(.5, .08)
        hull([(s * x, y, h) for x, y, h in ((.03, -.98, z + .62), (.42, -1.02, z + .44), (.34, -1.36, z + .4), (.03, -1.5, z + .42), (.03, -1.0, z + .46), (.4, -1.06, z + .3))], main, .02, 1)
        if ears:
            with at(s * .42, -.98, z + .72, rz=s * 24, rx=-14):
                lathe([(0, 0), (.24, .0), (.27, .04), (.25, .08), (.18, .05), (0, .04)], 'umber', 20, 'y')
        if whiskers:
            for i in range(3):
                q = V((s * .08, -2.08, z - .2 - .04 * i))
                taper([q, q + V((s * .22, -.12, .1 - .08 * i)), q + V((s * .46, -.04, .12 - .16 * i))], .014, .005, 'copper', 4, .1)


def satchel(z=1.0):
    for s in (-1, 1):
        hull([(s * x, y, h) for x, h in ((.66, z + .34), (.86, z + .3), (.94, z - .22), (.7, z - .26)) for y in (.0, .86)], 'hide', .04)
        hull([(s * x, y, h) for x, h in ((.5, z + .46), (.88, z + .34), (.95, z + .02), (.9, z + .02), (.84, z + .28)) for y in (-.03, .89)], 'hide', .02)
        for y in (.2, .66):
            box(s * .95, y, z + .02, .04, .1, .24, 'glaze', .01)
    strap([(-.72, .43, z + .3), (-.45, .43, z + .62), (0, .43, z + .74), (.45, .43, z + .62), (.72, .43, z + .3)], .5, .06, 'hide', (0, 0, 1))
    hull([(x, y, h) for x, y, h in ((-.24, .16, z + .7), (.24, .16, z + .7), (-.24, .8, z + .7), (.24, .8, z + .7), (-.24, .84, z + 1.22), (.24, .84, z + 1.22), (-.24, .62, z + 1.2), (.24, .62, z + 1.2))], 'cheese', .03)
    for x, y, h, r in ((.24, .5, z + .86, .07), (-.24, .56, z + .9, .08), (.24, .7, z + 1.06, .05), (.05, .38, z + .98, .06), (-.24, .72, z + 1.1, .05)):
        blob((x, y, h), r, 'butter', sub=2)


LEGS = (('1', (.5, -.75, .8), (.86, -.95, .62), (.9, -1.15, 0)), ('2', (.5, .85, .8), (.88, .62, .72), (.92, .95, 0)))


@walks
def messrat():
    ratbody()
    satchel()
    for n, a, b, c in LEGS:
        pair('leg' + n, a, lambda a=a, b=b, c=c: limb3(a, b, c, 'olive'), 'messrat')
    node('tail', (0, 1.35, 1.0), 'messrat')
    with part('tail'):
        q = [(0, 1.3, 1.0), (0, 1.9, .8), (0, 2.5, .95), (0, 2.8, 1.5), (0, 2.6, 2.05), (0, 2.3, 2.3)]
        tube(q, .1, 'pink', 10, rib=.12)
        for i in (1, 2, 3):
            with aim(q[i], V(q[i]) + (V(q[i + 1]) - V(q[i - 1]))):
                lathe([(.08, -.08), (.15, -.06), (.15, .06), (.08, .08)], 'gun', 12, bevel=.008)
        taper([q[-1], (0, 2.05, 2.36)], .07, .02, 'pink', 7, .1)
    mark('eye', (0, -2.3, .8), (0, -1, 0))


@walks
def ratking():
    """Three of them, tied together at the back."""
    from mathutils import Matrix
    for k in range(3):
        a = 120 * k
        m = Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Translation((0, -1.75, 0)) @ Matrix.Scale(.78, 4)
        with at(m=m):
            ratbody(1.0)
            satchel()
            flex([(0, 1.3, 1.0), (.1, 1.7, 1.2), (0, 2.1, 1.05)], .1, 'pink')
            flex([(.1, 1.3, .9), (-.15, 1.65, .8), (.1, 2.1, .95)], .08, 'pink')
        for n, h, b, c in LEGS:
            for s, side in ((1, 'L'), (-1, 'R')):
                name = 'leg%d%s%s' % (k, n, side)
                f = V((s, 1, 1))
                node(name, m @ V([h[i] * f[i] for i in range(3)]), 'ratking')
                with part(name), at(m=m):
                    limb3(*([p[i] * f[i] for i in range(3)] for p in (h, b, c)), 'olive')
    lathe([(.38, .66), (.62, .72), (.7, .9), (.7, 1.1), (.6, 1.26), (.4, 1.3), (.36, 1.18)], 'glaze', 28, bevel=.015)
    lathe([(0, 1.3), (.2, 1.29), (.37, 1.2)], 'butter', 20)
    for i in range(9):
        with at(*turn(40 * i + 20, .7, 1.0), rz=40 * i + 20):
            box(0, 0, 0, .2, .14, .34, 'gun', .02)
            rect(0, -.08, 0, .05, .03, .2, 'lamp', 0)
    for i in range(6):  # a crown for the three of them
        p = turn(60 * i, .5, 1.28)
        taper([p, p + turn(60 * i, .1) + V((0, 0, .5 + .14 * (i % 2)))], .09, .01, 'glaze', 7, .1)
    mark('eye', (0, 0, 1.4), (0, 0, 1))
    mark('muzzle', (0, -3.4, .8), (0, -1, 0))


def hog(spike, tip, nuts, main, head, roast=False):
    z = 1.05
    hull([(x, y, h) for x, y, h in ((-.7, -1.1, z - .2), (.7, -1.1, z - .2), (-.85, 1.0, z - .15), (.85, 1.0, z - .15), (-.6, -1.1, z - .5), (.6, -1.1, z - .5), (-.6, 1.2, z - .45), (.6, 1.2, z - .45), (-.6, 1.4, z), (.6, 1.4, z), (-.75, -.9, z + .1), (.75, -.9, z + .1))], 'dark', .04, 2)
    blob((0, .15, z), (1.0), 'soot', (.92, 1.36, .98), .06, 2, 3)
    for s in (-1, 1):
        for y in (-.62, .1, .8):
            hull([(s * x, y + b, h) for x, h in ((.8, z + .06), (1.0, z - .02), (.98, z - .32), (.74, z - .4)) for b in (-.3, .3)], main, .025, 1)
            with at(s * 1.0, y, z - .17, rz=s * 90):
                lamp(.22, .06)
    rnd = random.Random(3)
    n = 0
    for d in spread(260 if S.lite else 420, 5):  # the husk
        if d.z < .06 or d.y < -.78:
            continue
        p = V((d.x * .9, .15 + d.y * 1.32, z + d.z * .96))
        o = V((d.x, d.y * .7 + .55, d.z * 1.05)).normalized()
        L = rnd.uniform(.62, .95)
        side = o.orthogonal().normalized()
        up = o.cross(side)
        w = .062
        hull([p + side * w, p - side * w * .6 + up * w * .9, p - side * w * .6 - up * w * .9, p + o * L], tip if roast and n % 3 == 0 else spike, 0)
        n += 1
    for c, r in zip(((.25, -.05, 1.0), (-.35, .45, .98), (.3, .75, .92), (-.62, -.1, .8), (.7, .4, .74)), (.24, .26, .22, .2, .22)):
        blob((c[0], c[1], z + c[2] * 1.02), r, nuts, (1, 1, .85), .04, int(r * 99), 3)
    # the probe
    lathe_y(-1.12, [(.5, -.12), (.66, -.08), (.66, .1), (.54, .16)], 'gun', z - .08)
    hull([(x, y, h) for x, y, h in ((-.46, -1.1, z + .32), (.46, -1.1, z + .32), (-.52, -1.12, z - .3), (.52, -1.12, z - .3), (-.22, -1.8, z + .02), (.22, -1.8, z + .02), (-.26, -1.8, z - .34), (.26, -1.8, z - .34), (0, -2.5, z - .3))], head, .03, 1)
    for s in (-1, 1):
        with at(s * .33, -1.74, z - .14, rz=s * 70):
            slit(.62, .08)
        hull([(s * x, y, h) for x, y, h in ((.02, -1.06, z + .5), (.5, -1.08, z + .36), (.4, -1.4, z + .26), (.02, -1.5, z + .3), (.56, -1.1, z + .1))], main, .02, 1)
    mark('eye', (0, .1, z + 1.2), (0, -.4, 1))
    mark('muzzle', (0, -2.5, z - .3), (0, -1, 0))
    me = S.node
    for nme, a, b, c in (('1', (.62, -.8, .75), (.98, -1.0, .6), (1.02, -1.2, 0)), ('2', (.62, .9, .75), (1.0, .7, .7), (1.04, 1.05, 0))):
        pair('leg' + nme, a, lambda a=a, b=b, c=c: limb3(a, b, c, main), me)


def lathe_y(y, prof, mat, z=0., x=0.):
    with at(x, y, z):
        lathe([(r, -h) for r, h in prof], mat, 24, 'y', .012)


@walks
def hedgehog():
    hog('pod', 'pod', 'nut', 'olive', 'umber')


@walks
def roasthog():
    hog('charcoal', 'heat', 'nut', 'soot', 'umber', True)
    for p, k in (((0, .2, 2.1), .5), ((-.5, .8, 1.9), .4), ((.5, .7, 1.95), .42), ((.4, -.3, 1.9), .36), ((-.45, -.1, 1.95), .36)):
        torch(p, (0, .5, 1), k)


def claw(k=1.):
    """One of the big pincers, held in front."""
    a, b, c = V((.55, -.95, 1.05)), V((1.15, -1.45, 1.35)), V((1.15, -2.0, 1.0))
    bracket(a, b, .15)
    bracket(b, c, .14)
    hull([V(p) for p in ((.98, -1.2, 1.4), (1.34, -1.2, 1.4), (1.0, -1.65, 1.5), (1.32, -1.65, 1.5), (1.0, -1.3, 1.62), (1.3, -1.3, 1.62))], 'crab', .04)
    with at(*c, rx=24):
        body([(0, .1, .0), (0, -.35, .1), (0, -.85, .05), (-.02, -1.2, -.1)], swell((0, .2), (.35, .42), (.7, .3), (1, .05)), 'crab', 14, .08)
        for i in range(6):
            blob((.05 * (-1) ** i, -.1 - .14 * i, .42 - .05 * abs(i - 2)), .06, 'crab', sub=1)
        taper([(-.02, -.8, .06), (-.02, -1.2, -.02), (0, -1.55, -.3)], .19, .02, 'ivory', 9, .08)
        taper([(0, -.3, -.2), (0, -.75, -.42), (0, -1.3, -.42)], .2, .02, 'ivory', 9, .08)
        for i in range(4):
            taper([(0, -.82 - .15 * i, -.12 - .05 * i), (0, -.84 - .15 * i, -.26 - .04 * i)], .045, .008, 'ivory', 5, .1)


def crab(main, stripe, rocket=False):
    z = 1.55
    me = S.node
    # the tin
    with aim((0, -.75, z - .02), (0, 1.85, z + .2), up=(0, 0, 1)):
        for a, b, m in ((0, .8, main), (.8, 1.6, stripe), (1.6, 2.4, main)):
            lathe([(.7, a), (.92, a + .004), (.92, b - .004), (.7, b)], m, 30)
        for h in (0, .8, 1.6, 2.4):
            lathe([(.86, h - .06), (.97, h - .05), (.99, h), (.97, h + .05), (.86, h + .06)], 'gun', 30, bevel=.012)
        for a in (0, 90, 180, 270):
            strap([turn(a + 45, .95, h) for h in (-.05, .8, 1.6, 2.45)], .2, .07, 'dark', turn(a + 45, 1))
            with at(*turn(a + 45, 1.0, 1.2), rz=a + 45):
                box(0, 0, 0, .3, .12, .3, 'gun', .02)
                rect(0, -.07, 0, .06, .03, .18, 'lamp', 0)
        lathe([(0, .02), (.84, .0)], 'gap', 24)
        if rocket:
            lathe([(.86, 2.4), (.7, 2.62), (.6, 2.8), (.72, 3.02), (.6, 3.0), (.46, 2.8)], 'gun', 26, bevel=.014)
            lathe([(0, 2.8), (.5, 2.84)], 'heat', 20)
            for a in (180, 60, -60):
                with at(rz=a):
                    hull([(x, y, h) for y, h in ((-.9, 1.5), (-.9, 2.6), (-1.65, 2.95), (-1.6, 2.5)) for x in (-.05, .05)], 'scarlet', .015, 1)
        else:
            lathe([(0, 2.42), (.84, 2.4)], 'steel', 26)
            for r in (.3, .6):
                lathe([(r - .04, 2.4), (r, 2.45), (r + .04, 2.4)], 'steel', 24)
    if rocket:
        torch((0, 2.35, z + .24), (0, 1, .06), .72)
    # what lives in it
    hull([(x, y, h) for x, y, h in ((-.6, -.3, .95), (.6, -.3, .95), (-.66, -.8, 1.2), (.66, -.8, 1.2), (-.5, -1.5, 1.24), (.5, -1.5, 1.24), (-.44, -1.6, 1.0), (.44, -1.6, 1.0), (-.5, .9, .75), (.5, .9, .75), (-.5, -1.2, .72), (.5, -1.2, .72), (-.4, -.9, 1.5), (.4, -.9, 1.5))], 'dark', .04, 2)
    for s in (-1, 1):
        hull([(s * x, y, h) for x, y, h in ((.03, -.75, 1.68), (.42, -.8, 1.5), (.56, -1.2, 1.32), (.42, -1.62, 1.2), (.03, -1.72, 1.26), (.03, -1.2, 1.6), (.5, -.8, 1.3))], 'soot', .025, 1)
        blob((s * .24, -1.05, 1.66), .001, 'dark')
    with at(0, -1.64, 1.06):
        slit(.66, .1)
    for s in (-1, 1):
        with at(s * .5, -1.42, 1.1, rz=s * 64):
            slit(.2, .08)
    mark('eye', (0, -1.8, 1.1), (0, -1, 0))
    pair('arm', (.55, -.95, 1.05), claw, me)
    for n, (y, f) in enumerate(((-.5, -.45), (.2, .1), (.85, .6))):
        def leg_(y=y, f=f):
            h, k, t = V((.55, y, .9)), V((1.25, y + f * .5, 1.15)), V((1.55, y + f, 0))
            limb3(h, k, t, 'crab', .12)
            for a, b, r in ((h, k, .19), (k, t, .16)):
                body([a.lerp(b, u) + V((0, 0, .06)) for u in (.15, .5, .82)], swell((0, .06), (.5, r), (1, .05)), 'crab', 10, .1)
        pair('leg%d' % (n + 1), (.55, y, .9), leg_, me)


@walks
def hermit():
    crab('olive', 'enamel')


@walks
def rocketcrab():
    crab('scarlet', 'amber', True)


MAKE = {f.__name__: f for f in (messrat, ratking, hedgehog, roasthog, hermit, rocketcrab)}
