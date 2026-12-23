"""Dumplings and dim sum, after pictures 26 to 28: pressure vessels of dough in a steel cradle, and the carriers that bring four of them."""
from drones import *  # noqa: F401,F403
from drones import sensor, S, TAU, V, aim, at, blob, bolt, box, bracket, cyl, fan, flex, hull, jet, lamp, lathe, leaf, lens, limb, loft, mark, math, on, plate, random, rect, strap, swell, taper, torch, tube, turn, visor
from curved import spline
from galley import drip, rime
from organic import blueberry, bramble
from tissue import lump, pepper

BELLY = spline([(0, .5), (.1, .8), (.26, .985), (.4, 1.), (.55, .9), (.7, .68), (.82, .42), (.9, .27), (.96, .25), (1., .16)])


def dough(mat, R=1.5, H=1.75, n=13, twist=1.3, deep=.13, z=-.6, top=1.):
    """A filled dumpling: a round belly, and pleats that run up into a twisted knot. top: how far up it is built."""
    m, rows = n * (4 if S.lite else 6), 13 if S.lite else 20
    out = []
    for i in range(rows + 1):
        u = i / rows * top
        k = min(1, max(0, (u - .34) / .4))
        amp = deep * k * k * (3 - 2 * k) * (1 + .8 * u)
        row = []
        for j in range(m):
            a = TAU * j / m
            f = abs(math.sin(n * a / 2 + twist * u * u * n / 5))
            r = R * BELLY(u) * (1 + amp * (f * 2 - 1.1))
            row.append((r * math.cos(a), r * math.sin(a), z + H * (u - .04 * math.sin(math.pi * u)) + .02 * math.sin(3 * a)))
        out.append(row)
    loft(out, mat, 0)


def skin_at(R, H, z, a, u, lift=0.):
    """A point on the dough: a in degrees from the front, u from 0 below to 1 on top."""
    return turn(a, R * BELLY(u) + lift, z + H * (u - .04 * math.sin(math.pi * u)))


def cradle(R=1.5, H=1.75, z=-.6, arms=(40, 100, 160, 220, 280, 340), main='enamel', second='tide', band=None, look=-32, glow='coolant', up=.62, fans=.3, eye=.3):
    """The steel that holds a dumpling: a bowl with thrusters, a belt with lamps, and arms over the dough."""
    lathe([(R * .3, z - .34), (R * .72, z - .3), (R * .99, z + .02), (R * 1.07, z + .2), (R * 1.07, z + .34), (R * .98, z + .38), (R * .7, z + .1), (R * .3, z)], 'dark', 30, bevel=.015)
    lathe([(R * 1.05, z + .38), (R * 1.12, z + .42), (R * 1.12, z + .58), (R * 1.05, z + .62), (R * .98, z + .6), (R * .98, z + .4), (R * 1.05, z + .38)], 'gun', 30, bevel=.012)
    for a in range(0, 360, 30):
        with at(*turn(a + 15, R * 1.12, z + .5), rz=a + 15):
            lamp(.17, .055) if a % 60 else box(0, 0, 0, .26, .1, .2, 'dark', .015)
    for i, a in enumerate(arms):
        pts = [skin_at(R, H, z, a, .3 + (up - .3) * k / 4, .06) for k in range(5)]
        o = turn(a, 1)
        strap(pts, .2, .1, 'dark', lambda p, o=o: (o + V((0, 0, .8))).normalized())
        with at(*pts[0], rz=a):
            hull([(x, y, h) for x, h in ((-.24, -.2), (.24, -.2), (.2, .24), (-.2, .24)) for y in (.02, -.14)], main if i % 2 == 0 else second, .02, 1)
            bolt(0, -.14, .02, .03)
        with at(*pts[-1], rz=a):
            box(0, 0, 0, .28, .2, .18, 'gun', .02)
    if band:  # painted plates along the belt
        drum = limb(R * 1.08, R, 1)
        for s in (-1, 1):
            for a0, a1, m in ((.5, 1.3, 'enamel'), (1.42, 2.1, band), (2.22, 2.9, 'enamel')):
                plate(drum, [(s * a0 * R, z + .0), (s * (a1 - .14) * R, z - .02), (s * a1 * R, z + .38), (s * (a0 + .14) * R, z + .4)], .09, m, .03, .03, .2)
    for i in range(3):
        jet(turn(120 * i, R * .56, z - .5), fans)
    p = turn(look, R * 1.02, z + .62)
    with at(*p, rz=look * .7):
        bracket((0, .2, -.1), (0, -.14, 0), .13)
        with at(0, -.05, 0):
            sensor(eye * 1.25, glow, main, second)
    d = (turn(look * .7, 1) * .7)
    mark('eye', p + d, d)
    flex([p + V((.1, .15, .3)), p + V((.1, .3, .6)), skin_at(R, H, z, look + 20, .56, .1)], .045)
    flex([turn(150, R * 1.1, z + .5), turn(130, R * 1.3, z + .1), turn(110, R * .95, z - .2)], .06)
    flex([turn(-150, R * 1.1, z + .5), turn(-130, R * 1.3, z + .1), turn(-110, R * .95, z - .2)], .06)


def crown(r, z, n=8, mat='dark'):
    """The collar around the knot, with lamps."""
    lathe([(r * .86, z - .08), (r, z - .1), (r * 1.06, z), (r, z + .1), (r * .86, z + .08), (r * .86, z - .08)], mat, 24, bevel=.012)
    for i in range(n):
        with at(*turn(360 * i / n, r * 1.05, z), rz=360 * i / n):
            lamp(.13, .05)


def dumplet():
    dough('dough', 1.3, 1.6, 11, deep=.14)
    cradle(1.3, 1.6, arms=(30, 100, 180, 260), eye=.28, fans=.27)
    flex([(0, .1, .9), (.05, .1, 1.2)], .07)
    taper([(.05, .1, 1.15), (.2, .05, 1.45), (.36, 0, 1.55)], .05, .035, 'gun', 7, .08)
    leaf((.34, 0, 1.54), (1.25, -.1, 2.05), (-.3, -.7, .7), .95, 3, .1, 'pod')
    taper([turn(-50, 1.2, -.5), turn(-46, 1.75, -.55), turn(-34, 2.0, -.85)], .07, .05, 'gun', 8, .1)
    taper([turn(-34, 2.0, -.85), turn(-33, 2.25, -1.05)], .045, .02, 'steel', 7, .1)


def dumpling():
    dough('dough', 1.55, 1.7, 13, z=-.3)
    lathe([(1.0, -1.2), (1.42, -1.02), (1.52, -.7), (1.5, -.36), (1.3, -.3)], 'spore', 30)
    for a in range(0, 360, 45):
        q = [turn(a, r, h) for r, h in ((1.08, -1.24), (1.5, -1.06), (1.6, -.7), (1.6, -.3))]
        strap(q, .17, .09, 'dark', turn(a, 1))
    cradle(1.55, 1.7, z=-.3, arms=(20, 80, 140, 220, 280, 340), fans=.01)
    lathe([(.4, -1.46), (1.0, -1.42), (1.2, -1.26), (1.2, -1.14), (.4, -1.14)], 'dark', 28, bevel=.015)
    for i in range(3):
        jet(turn(120 * i, .8, -1.6), .32)
    for a in (-24, 8, 40):
        p = turn(a, 1.32, -1.2)
        lathe_at(p, [(.1, .1), (.14, .02), (.1, -.1), (.07, -.16)], 'glaze')
        drip(p + V((0, 0, -.12)), .34, .075, 'spore')
    with at(1.35, .5, .55):
        lathe([(.16, -.24), (.18, -.2), (.18, .24), (.16, .28)], 'spore', 14)
        for h in (-.28, .28):
            lathe([(.2, h - .06), (.22, h), (.2, h + .06)], 'glaze', 14)
    flex([(1.35, .5, .9), (1.1, .5, 1.25), (.7, .3, 1.2)], .05)


def lathe_at(p, prof, mat, seg=14):
    with at(*p):
        lathe(prof, mat, seg)


def bloodling():
    dough('doughred', 1.5, 1.7, 14, deep=.16)
    cradle(band='scarlet')
    for s, m in ((-1, 'blood'), (1, 'slate')):
        q = [V((s * .45, .1, 1.0)), V((s * .75, .1, 1.75)), V((s * 1.45, .1, 1.95)), V((s * 1.95, .1, 1.4)), V((s * 1.7, .1, .55))]
        tube(q, .2, m, 14, rib=.16)
        for a, b in ((q[0], q[1]), (q[-1], q[-2])):
            with aim(a, b):
                lathe([(.2, -.12), (.28, -.08), (.28, .14), (.24, .2)], 'glaze', 18, bevel=.012)
    for a in (8, 36):  # needles
        p, d = turn(a, 1.5, -.72), turn(a * .4, 1)
        with aim(p, p + d):
            lathe([(.14, -.2), (.16, 0), (.16, .3), (.1, .36)], 'dark', 14, bevel=.01)
            lathe([(.1, .36), (.1, .72)], 'juice', 12)
            lathe([(.12, .7), (.13, .78), (.06, .9)], 'gun', 12)
        taper([p + d * .88, p + d * 1.6], .035, .008, 'steel', 6, .2)
    mark('muzzle', (.4, -2.9, -.72), (0, -1, 0))


def ironling():
    shell = lambda k: [(1.5 * k * r, z) for r, z in ((.3, -.95), (.8, -.8), (1.0, -.3), (1.0, .05), (.86, .55), (.55, .9), (.2, 1.02), (0, 1.03))]
    lathe(shell(1.), 'iron', 34)
    for a in range(0, 360, 45):
        q = [turn(a + 22, 1.5 * r + .02, z) for r, z in ((1.0, -.3), (1.0, .05), (.86, .55), (.55, .9), (.2, 1.02))]
        strap(q, .17, .06, 'soot', lambda p, a=a: (turn(a + 22, 1) + V((0, 0, .8))).normalized())
        for p in q[1:4]:
            bolt_on(p + (turn(a + 22, .05) + V((0, 0, .04))))
    cradle(arms=(), band='iron')
    for s in (0, 1):  # furnace slits
        with at(*turn(24, 1.5, -.02 + s * .3), rz=24, rx=-6 - s * 12):
            slitbox(.8, .13)
    with at(0, .1, 1.3, ry=-16):  # half a sabre
        slab_blade()
    for x in (-.35, .4):
        bracket((x, .1, .95), (x, .1, 1.24 + x * .28), .11)


def bolt_on(p, r=.05):
    blob(p, r, 'glaze', sub=2)


def slitbox(w, h):
    box(0, .02, 0, w + .2, .2, h + .16, 'dark', .02)
    rect(0, -.09, 0, w, .04, h, 'heat', .01)


def slab_blade():
    hull([(x, y, z) for x, z in ((-.4, -.14), (-.4, .2), (1.9, .16), (2.35, .3), (1.8, -.06)) for y in (-.035, .035)], 'blade', .015, 1)
    lathe_x = [(.12, -1.5), (.13, -1.45), (.11, -.5)]
    with aim((0, 0, .02), (1, 0, .02)):
        lathe([(r, h) for r, h in lathe_x], 'leather', 12)
        lathe([(.26, -.5), (.3, -.46), (.26, -.4)], 'glaze', 16)
        lathe([(.17, -1.62), (.17, -1.5), (.1, -1.46)], 'glaze', 14)


def mochi():
    dough('mochi', 1.5, 1.65, 13, deep=.0)
    cradle(up=.8)
    for i, (a, u, r) in enumerate(((-6, .62, .3), (28, .46, .34), (70, .62, .3), (-66, .6, .27), (120, .5, .32), (170, .6, .3), (-130, .5, .32))):
        p = skin_at(1.5, 1.65, -.6, a, u, .02)
        d = (turn(a, 1) + V((0, 0, (u - .4) * 2.4))).normalized()
        with aim(p, p + d):
            lathe([(0, -.05), (r, -.05), (r * 1.04, 0), (r * .98, .06)], 'rind', 16)
            lathe([(r * .9, .05), (r * .9, .075), (0, .08)], 'truffle', 16)
    crown(.52, .98, 6)
    lump((0, 0, 1.3), .48, (-.3, -1, .1), 5, .0)
    with at(-.16, -.4, 1.3, rz=-18):
        lens(.15, .16, 'lamp', 'gun')
    for s in (-1, 1):
        leaf(turn(s * 48, 1.4, -.7), turn(s * 62, 2.5, -.55), (0, -.2, 1), 1., 4 + s, .1, 'pod')


def steamling():
    dough('dough', 1.45, 1.6, 13, z=-.35)
    lathe([(1.5, -1.12), (1.58, -1.08), (1.58, -.34), (1.5, -.3), (1.4, -.3), (1.4, -1.12), (1.5, -1.12)], 'wicker', 34)
    weave(1.6, -1.04, -.4)
    cradle(1.45, 1.6, z=-.35, arms=(30, 90, 150, 210, 270, 330), fans=.01)
    lathe([(.4, -1.42), (1.3, -1.36), (1.62, -1.2), (1.62, -1.08), (.4, -1.08)], 'dark', 30, bevel=.015)
    for i in range(3):
        jet(turn(120 * i, .85, -1.56), .32)
    for a in (4, 34):  # gauges
        with at(*skin_at(1.45, 1.6, -.35, a, .62, .12), rz=a, rx=-24):
            lathe([(.2, 0), (.25, .03), (.25, .12), (.2, .14), (.19, .1)], 'glaze', 20, 'y')
            lathe([(.19, .11), (0, .11)], 'enamel', 16, 'y')
            hull([(x, -.13, z) for x, z in ((-.015, -.03), (.015, -.03), (.09, .12))] + [(0, -.115, 0)], 'scarlet', 0)
    for s in (-1, 1):
        q = [V((s * .85, .2, .75)), V((s * 1.45, .2, 1.05)), V((s * 1.85, .2, .5)), V((s * 1.55, .2, -.05))]
        tube(q, .12, 'copper', 12, rib=.14)
        lathe_at((s * .62, .25, .95), [(.09, -.1), (.12, 0), (.09, .3), (.13, .34), (.08, .4)], 'glaze')
    lathe_at((0, .1, 1.1), [(.09, -.1), (.12, 0), (.09, .22), (.13, .26), (.08, .32)], 'glaze')


def weave(r, z0, z1, n=30, rows=3):
    """Bamboo strips that go over and under."""
    n = 20 if S.lite else n
    h = (z1 - z0) / rows
    for k in range(rows):
        for i in range(n):
            if (i + k) % 2:
                with at(*turn(360 * i / n, r, z0 + h * (k + .5)), rz=360 * i / n):
                    w = TAU * r / n
                    hull([(x * w * .56, y, z * h * .42) for x in (-1, 1) for z in (-1, 1) for y in (.04, -.012 if abs(x) else -.03)] + [(0, -.045, z * h * .4) for z in (-1, 1)], 'wicker', 0)


def kingling():
    dough('dough', 1.75, 1.75, 12, z=-.65, top=.86)
    cradle(1.75, 1.75, z=-.65, arms=(30, 90, 150, 210, 270, 330), glow='lamp', band='scarlet', eye=.34, fans=.34)
    crown(.86, .74, 10)
    for i in range(9):  # rib bones
        a = 360 * i / 9
        p, q = turn(a, .82, .8), turn(a, 1.12, 1.75)
        taper([p, p.lerp(q, .5), q], .085, .07, 'bone', 8, .14)
        o = turn(a + 90, .075)
        for k in (-1, 1):
            blob(q + o * k + V((0, 0, .04)), .11, 'bone', sub=2)
    for s in (-1, 1):  # the mantle: plates down the back and the sides
        for i, (a, w) in enumerate(((78, 30), (112, 30), (146, 30))):
            top, mid, low = 1.0, 2.15, 2.5
            pts = []
            for k in (-1, 1):
                pts += [turn(s * (a + k * w * .5), top, .72), turn(s * (a + k * w * .56), mid, .1), turn(s * (a + k * w * .56), low, -.9)]
            for q0, q1 in ((0, 1), (1, 2)):
                hull([p + turn(s * a, t) for p in (pts[q0], pts[q1], pts[q0 + 3], pts[q1 + 3]) for t in (0, .07)], 'scarlet', .02, 1)
            rim = [pts[2], turn(s * a, low + .08, -.94), pts[5]]
            tube(rim, .13, 'dough', 8)
        for q in ((pts[0:3]),):
            tube([p + turn(s * 160, .05) for p in q], .1, 'dough', 8)


def fondue():
    dough('cheese', 1.35, 1.5, 14, z=.0, deep=.12)
    lathe([(.9, -.95), (1.36, -.82), (1.56, -.3), (1.6, .38), (1.7, .42), (1.7, .52), (1.52, .52), (1.44, .3), (.9, .3)], 'scarlet', 34, bevel=.012)
    lathe([(0, .34), (1.5, .4), (1.52, .46)], 'cheese', 26)
    rnd = random.Random(3)
    for i in range(11):
        a = 360 * i / 11 + rnd.uniform(-8, 8)
        L = rnd.uniform(.25, .8)
        taper([turn(a, 1.5, .5), turn(a, 1.74, .5), turn(a, 1.75, .3), turn(a, 1.7, .4 - L)], .12, .05, 'cheese', 8, .08)
        blob(turn(a, 1.7, .36 - L), .085, 'cheese', (1, 1, 1.4), sub=2)
    for s in (-1, 1):
        tube([(s * 1.55, .2, .2), (s * 2.0, .16, .25), (s * 2.0, -.16, .25), (s * 1.55, -.2, .2)], .08, 'scarlet', 8)
    cradle(1.5, 1.5, z=-.75, arms=(), band='scarlet', up=.4)
    for s in (-1, 1):  # two forks with bread
        a, b, c = V((s * 1.5, .3, .0)), V((s * 2.15, .3, .75)), V((s * 1.8, .1, 1.45))
        bracket(a, b, .12)
        bracket(b, c, .1)
        tip = V((s * 1.25, -.5, 1.75))
        d = (tip - c).normalized()
        taper([c - d * .9, c, tip], .05, .035, 'steel', 7, .2)
        cyl(*(c - d * .9), .07, .3, 'scarlet' if s > 0 else 'jade', 'z', .01, 10)
        m = tip + d * .1
        with aim(m - d * .25, m + d, up=(0, -1, .3)):
            crumb(.3)
        for k in (-1, 1):
            drip(m + V((k * .14, -.1, -.24)), .3 + .1 * k, .05, 'cheese')


def crumb(r):
    """A cube of bread: crust on one side."""
    import bmesh
    import numpy as np
    from hs import emit, fbm
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=5, use_grid_fill=True)
    co = np.array([v.co for v in bm.verts])
    k = 1 + .22 * (fbm(co * 1.7 + 4, 2) - .5)
    for v, q, m in zip(bm.verts, co, k):
        v.co = V(q) * float(m) * r * (1 - .07 * (abs(q[0] * q[1] * q[2]))) + V((0, 0, r))
    emit(bm, 'bread', attrs={'crust': np.where(co[:, 2] > .7, .9, .05), 'deep': np.zeros(len(co))})


def beetling():
    dough('beet', 1.5, 1.6, 9, deep=.06, twist=.3)
    cradle(band='violet')
    with at(*skin_at(1.5, 1.6, -.6, 14, .5, .0), rz=14, rx=-14):  # a cut that shows the rings
        for i in range(6):
            r = .66 - i * .11
            lathe([(r, .02 + i * .008), (r - .02, .05 + i * .008), (r - .07, .05 + i * .008), (r - .09, .02 + i * .008)], 'beet' if i % 2 else 'doughred', 22, 'y')
    crown(.42, 1.0, 6)
    for i in range(8):
        a = 45 * i + 12
        p = turn(a, .16, .95)
        q = turn(a, .8 + .5 * (i % 2), 1.85 - .4 * (i % 2))
        taper([p, p.lerp(q, .5) + V((0, 0, .12)), q], .06, .035, 'tendon', 7, .12)
        leaf(p.lerp(q, .35), q + (q - p) * .55 + turn(a, .3), (turn(a, -.5) + V((0, 0, 1.))), .85, i, .14, 'pod')
    for i, a in enumerate((-20, 30, 75, -80, 130, -140)):
        taper([skin_at(1.5, 1.6, -.6, a, .82, .06), skin_at(1.5, 1.6, -.6, a + 5, .68, .07), skin_at(1.5, 1.6, -.6, a + 3, .5 + .05 * (i % 3), .06)], .1, .07, 'butter', 8, .08)
    for s in (-1, 1):
        wingplate(s)


def wingplate(s, mat='enamel'):
    """The armour that folds up at the sides."""
    for y0, y1, k in ((-.75, -.08, .96), (.0, .7, 1.)):
        hull([(s * x, y, z) for x, z in ((1.64, -.05), (1.92, -.2), (1.86, .3), (1.7, .4), (1.42, .62), (1.5, .72)) for y in (y0 * (1 if x > 1.4 else .7), y1 * (1 if x > 1.4 else .7))], mat, .025, 1)
    hull([(s * x, y, z) for x, z in ((1.9, -.14), (1.94, -.12), (1.88, .24), (1.84, .26)) for y in (-.3, .28)], 'tide', .012)
    box(s * 1.72, 0, .1, .12, 1.3, .14, 'dark', .02)


def chililing():
    dough('doughchili', 1.5, 1.6, 12, deep=.1)
    cradle(band='scarlet')
    crown(.44, .98, 6)
    pepper([(1.05, .1, 1.05), (.55, .05, 1.3), (-.1, 0, 1.62), (-.75, -.05, 1.6), (-1.35, -.05, 1.35)][::-1], .3, .28, (0, -1, .2), 4, ends=(.05, .5))
    taper([(1.0, .1, 1.06), (1.3, .1, 1.1), (1.45, .1, 1.4)], .09, .05, 'pod', 8, .1)
    for s in (-1, 1):
        wingplate(s)
        p = V((s * 1.25, .35, 1.0))
        bracket(p + V((s * -.05, 0, -.5)), p, .1)
        lathe_at(p, [(.13, -.1), (.17, .0), (.17, .22), (.2, .26), (.2, .34), (.12, .34), (.1, .2)], 'copper')
        torch(p + V((0, 0, .3)), (0, 0, 1), .3)
    tube([turn(a, 1.62, -.78 + .05 * math.sin(a * .1)) for a in range(-60, 211, 15)], .11, 'chilioil', 10)
    for a in range(-60, 211, 45):
        with at(*turn(a, 1.62, -.78), rz=a):
            box(0, 0, 0, .14, .32, .32, 'dark', .02)


def greensling():
    dough('doughgreen', 1.5, 1.6, 12, deep=.14)
    cradle(band='tide')
    crown(.5, .98, 8)
    for i in range(12):  # kale: a low open ring of leaves, a few that stand in the middle
        a, mid = 360 * i / 8 + (20 if i > 7 else 0), i > 7
        p, q = turn(a, .3, .95), turn(a, .5, 2.05) if mid else turn(a, 1.55 - .15 * (i % 2), 1.45 + .4 * (i % 2))
        leaf(p, q, (turn(a, -.5) + V((0, 0, 1.))), 1.0 if mid else 1.2, i, .22, 'pod')
        taper([p, p.lerp(q, .55)], .05, .025, 'pod', 6, .2)
    for s in (-1, 1):
        wingplate(s)


def shroom(p, h, r, mat='cap', lean=(0, 0), glow='butter', stem='gill'):
    p = V(p)
    q = p + V((lean[0], lean[1], h))
    taper([p, p.lerp(q, .5) + V((lean[0] * -.1, 0, 0)), q], r * .34, r * .24, stem, 9, .1)
    with aim(q - (q - p).normalized() * .02, q + (q - p)):
        lathe([(r * .2, -r * .02), (r * .62, -r * .06), (r * .96, -r * .14)], glow, 18)
        lathe([(r * .94, -r * .17), (r, -r * .08), (r * .93, r * .16), (r * .68, r * .42), (r * .34, r * .56), (0, r * .6)], mat, 20)
        for i in range(8 if S.lite else 14):
            with at(rz=i * 360 / (8 if S.lite else 14)):
                hull([(x, y, z) for x in (-.012, .012) for y, z in ((r * .2, -.01), (r * .9, -r * .15), (r * .9, -r * .02), (r * .2, .04))], 'gill', 0)


def shroomling():
    dough('dough', 1.5, 1.6, 12, deep=.12)
    cradle(band='moss')
    crown(.6, .92, 8)
    shroom((0, .1, .85), .95, .72, 'cap')
    shroom((-.55, -.1, .75), .7, .45, 'cap', (-.3, 0))
    shroom((.6, 0, .75), .6, .42, 'cap', (.3, 0))
    shroom((-.85, .3, .6), .5, .3, 'wart', (-.3, 0), 'spore')
    shroom((.9, .35, .55), .45, .28, 'wart', (.3, 0), 'spore')
    shroom((.1, -.55, .8), .35, .22, 'cap', (0, -.2))
    for s in (-1, 1):
        wingplate(s)
    tube([turn(a, 1.6, -.78) for a in range(-60, 211, 15)], .12, 'spore', 10)
    for a in range(-60, 211, 45):
        with at(*turn(a, 1.6, -.78), rz=a):
            box(0, 0, 0, .14, .32, .32, 'dark', .02)


# ------------------------------------------------------------------ dim sum
def carrier(fourth, core, rim, main='enamel', second='tide'):
    """Four dumplings in a flying basket. fourth: material of the one that differs. core, rim: build what sits in the middle and around."""
    lathe([(1.0, -.72), (1.9, -.66), (2.2, -.4), (2.3, .1), (2.2, .16), (2.05, .1), (1.95, -.36), (1.0, -.44)], 'dark', 32, bevel=.02)
    lathe([(0, -.4), (2.0, -.38)], 'wicker', 24)
    lathe([(2.22, -.34), (2.34, -.3), (2.36, .02), (2.24, .06)], 'wicker', 32)
    weave(2.36, -.32, .04, 36, 2)
    for x, y, m in ((-.95, .85, 'doughred'), (.95, .85, 'dough'), (-.95, -.6, 'charcoal'), (.95, -.6, fourth)):
        with at(x, y, .32, s=.6):
            dough(m, 1.5, 1.75, 9, deep=.16, twist=.6, z=-.6)
            lathe([(1.2, -.9), (1.56, -.8), (1.62, -.3), (1.56, -.1), (1.4, -.12), (1.4, -.6)], 'gun', 20, bevel=.015)
            for a in range(0, 360, 60):
                with at(*turn(a, 1.62, -.2), rz=a):
                    box(0, 0, .05, .4, .2, .5, 'dark', .03)
                    if a % 120 == 0:
                        rect(0, -.11, .1, .24, .03, .09, 'lamp', 0)
    lathe([(.3, -.4), (.42, -.3), (.42, .4), (.36, .48), (.28, .44)], 'glaze', 20, bevel=.012)
    for a in (45, 135, 225, 315):
        bracket(turn(a, .4, .0), turn(a, 2.1, .0), .07)
    core()
    rim()
    for i, a in enumerate((52, 128, 232, 308)):
        p = turn(a, 3.1, -.1)
        bracket(turn(a, 2.2, -.25), turn(a, 2.7, -.15), .13)
        fan(p, .5, .44, main, second)
    with at(0, -2.2, -.25):
        visor(1.7, .8, .74, main, second, .62)
    mark('eye', (0, .1, .7), (0, 0, 1))


def orb(mat, r=.3):
    return lambda: blob((0, 0, .56), r * 1.15, mat)


def around(r=2.25, z=.16, n=12, skip=()):
    """Places along the rim and their angle, the front left free for the head."""
    return [(turn(a, r, z), a) for a in (24 + (312) * i / (n - 1) for i in range(n))]


def goldencrust():
    def rim():
        for i, (p, a) in enumerate(around(2.28, .2, 9)):
            o = turn(a + 90, 1)
            q = [p - o * .72 + turn(a, -.1), p + turn(a, .1), p + o * .72 + turn(a, -.1)]
            loaf(q, .27, i)
            for k in (-.34, .34):
                with aim(p + o * (k - .04), p + o * (k + .04)):
                    lathe([(.27, 0), (.31, .01), (.31, .07), (.27, .08)], 'dark', 14)
    carrier('cheese', orb('butter', .32), rim)


def loaf(q, r, seed=0):
    """A small baguette with slashes in its crust."""
    import bmesh
    import numpy as np
    from hs import curve, emit
    pts = curve([V(p) for p in q], .06 if not S.lite else .1)
    bm, n, val, rings = bmesh.new(), len(pts), [], []
    seg = 10 if S.lite else 16
    for i, p in enumerate(pts):
        u = i / (n - 1)
        t = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        x = t.cross(V((0, 0, 1))).normalized()
        k = r * max(.12, math.sin(math.pi * (u * .96 + .02))) ** .45
        ring = []
        for j in range(seg):
            a = TAU * j / seg
            slash = max(0, 1 - abs(((u * 4 + math.cos(a) * .35 + .5) % 1) - .5) * 5) * max(0, math.sin(a)) if .12 < u < .88 else 0
            ring.append(bm.verts.new(p + (x * math.cos(a) + V((0, 0, 1)) * math.sin(a)) * k * (1 - .13 * slash)))
            val.append(.46 - .4 * slash)
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            m = (j + 1) % seg
            bm.faces.new((a[j], a[m], b[m], b[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, 'bread', attrs={'crust': np.array(val), 'deep': np.zeros(len(val))})


def wildberry():
    def rim():
        for k in range(3):
            bramble([turn(a, 2.26 + .1 * math.sin(a * .06 + k * 2.1), .2 + .1 * math.cos(a * .06 + k * 2.1)) for a in range(22, 340, 14)], .1, .08, 14 if S.lite else 26, k, .2)
        for i, a in enumerate((40, 78, 118, 160, 205, 248, 290, 324)):
            p = turn(a, 2.36, .34)
            for k in range(3):
                q = p + V((math.cos(k * 2.1 + i) * .17, math.sin(k * 2.1 + i) * .17, .08 * k))
                blueberry(q, .17, (0, -.3, 1), k) if i % 2 else blob(q, .14, 'chili', sub=2)
            leaf(p, p + turn(a + 60, .55) + V((0, 0, .25)), (0, 0, 1), .6, i, .14, 'pod')
    carrier('beet', orb('juice', .33), rim)


def deepsea():
    def rim():
        for i, (p, a) in enumerate(around(2.3, .2, 11)):
            with at(*p, rz=a, rx=-30):
                if i % 3 == 0:
                    clam(.55)
                elif i % 3 == 1:
                    star(.42)
                else:
                    for k in range(5):
                        with at(math.cos(k * 1.3) * .24, 0, math.sin(k * 1.3) * .2, rx=90):
                            lathe([(.13, 0), (.09, .18), (.05, .2), (.04, .1)], 'bone', 9)
        for a in (55, 145, 235, 300):
            strap([turn(a, 2.0, .1), turn(a, 2.2, .3), turn(a, 2.42, .1), turn(a, 2.4, -.3)], .3, .05, 'nori', turn(a, 1))
    carrier('mochi', orb('ivory', .33), rim)


def clam(r):
    """A scallop shell, its fan towards -Y."""
    n = 9
    for i in range(n):
        a = math.radians(-64 + 128 * i / (n - 1))
        hull([(math.sin(a + k) * r * u, y, math.cos(a + k) * r * u - r * .35) for u, w, y0, y1 in ((.1, .05, 0, -.1), (.7, .11, .02, -.2), (1.0, .1, .06, -.1)) for k in (-w, w) for y in (y0, y1 if abs(k) < .06 else y1 * .6)] + [(math.sin(a) * r * .7, -.25, math.cos(a) * r * .7 - r * .35)], 'coral' if i % 2 else 'enamel', .008)


def star(r):
    for i in range(5):
        a = math.radians(72 * i)
        d = V((math.sin(a), 0, math.cos(a)))
        taper([V((0, -.08, 0)), d * r * .55 + V((0, -.1, 0)), d * r * 1.1 + V((0, -.02, 0))], r * .3, r * .08, 'pine', 8, .1)


def firecracker():
    def rim():
        for i, (p, a) in enumerate(around(2.3, .22, 11)):
            o = turn(a + 90, 1)
            with aim(p - o * .46, p + o * .46):
                lathe([(.2, 0), (.2, .92)], 'scarlet', 14)
                for h in (0, .82):
                    lathe([(.2, h), (.24, h + .01), (.24, h + .1), (.2, h + .11)], 'glaze', 14)
            if i % 2:
                for k in (-.16, .16):
                    q = p + o * k + turn(a, .3)
                    with at(*q):
                        lathe([(.1, -.5), (.1, .0)], 'scarlet', 10)
                        lathe([(.12, -.02), (.12, .08), (.03, .1)], 'glaze', 10)

    def core():
        blob((0, 0, .6), .24, 'heat')
        rnd = random.Random(1)
        for i in range(16):
            d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 1.2))).normalized()
            taper([V((0, 0, .6)) + d * .2, V((0, 0, .6)) + d * rnd.uniform(.5, .75)], .03, .006, 'flame', 5, .2)
        torch((0, 0, .7), (0, 0, 1), .22)
    carrier('doughchili', core, rim)


def travellersum():
    def rim():
        for i, (p, a) in enumerate(around(2.28, .2, 10)):
            o = turn(a + 90, 1)
            tube([p - o * .74 + turn(a, -.12), p + turn(a, .1), p + o * .74 + turn(a, -.12)], .27, 'leather', 12)
            strap([p + o * .6 + turn(a, k) + V((0, 0, h)) for k, h in ((-.3, .06), (-.1, .3), (.2, .28), (.36, .0), (.24, -.26))], .24, .06, 'leather', turn(a, .6) + V((0, 0, .8)))
            if i % 2:
                with at(*(p + turn(a, .2) + V((0, 0, .24))), rz=a, rx=-45):
                    for x, z, w, h in ((-.2, 0, .06, .4), (.2, 0, .06, .4), (0, .18, .44, .06), (0, -.18, .44, .06)):
                        box(x, -.05, z, w, .07, h, 'glaze', .01)

    def core():
        lathe([(0, .54), (.36, .56), (.37, .6), (.44, .62), (.46, .4)], 'glaze', 24)
        for a in (0, 90, 180, 270):
            with at(0, 0, .59, rz=a):
                hull([(-.05, 0, 0), (.05, 0, 0), (0, -.27, .0), (0, -.02, .05)], 'scarlet' if a == 0 else 'enamel', 0)
    carrier('doughgreen', core, rim)


def blacktruffle():
    def rim():
        for i, (p, a) in enumerate(around(2.3, .16, 13)):
            if i % 3 == 0:
                shroom(p, .4, .28, 'wart', (0, 0))
                shroom(p + turn(a + 90, .3), .28, .2, 'wart', (0, 0))
            lump(p + turn(a + 90, .0 if i % 3 else -.24) + V((0, 0, .05)), .36, turn(a, .6) + V((0, 0, .9)), i, .35, 3)
            blob(p + turn(a + 14, .1) + V((0, 0, -.1)), .3, 'moss', (1, 1, .6), .3, i, 2)
        tube([turn(a, 2.26, .02) for a in range(20, 341, 16)], .22, 'rind', 8)
    carrier('dough', orb('spore', .33), rim)


MAKE = {f.__name__: f for f in (dumplet, dumpling, bloodling, ironling, mochi, steamling, kingling, fondue, beetling, chililing, greensling, shroomling, goldencrust, wildberry, deepsea, firecracker, travellersum, blacktruffle)}
