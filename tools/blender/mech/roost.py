"""The roost, after pictures 29 to 31: four incubators and the eleven cockatrices that hatch from them. All cockatrices share the body of picture 31."""
from drones import *  # noqa: F401,F403
from drones import S, TAU, V, aim, at, blob, body, bolt, box, bracket, chain, cyl, feather, fill, flex, hull, jet, lamp, lathe, leaf, leg, lens, limb, loft, mark, math, node, on, pair, part, piston, plate, random, rect, slit, strap, swell, taper, torch, tube, turn, visor, walks
from curved import spline
from galley import crystal, drip, rime

# ------------------------------------------------------------------ eggs
EGG = spline([(0, .0), (.03, .36), (.12, .7), (.28, .97), (.42, 1.), (.6, .9), (.78, .66), (.9, .4), (.97, .19), (1, .0)])
EH, ER, EZ = 2.9, 1.12, -.55


def egg_at(a, u, lift=0.):
    return turn(a, ER * EGG(u) + lift, EZ + EH * u)


def shell(mat, u0=0., u1=1., k=1., seg=28, rag=0., seed=0):
    rnd, n, rows, m = random.Random(seed), 14 if S.lite else 22, [], seg
    edge = [rnd.uniform(-rag, rag) for _ in range(m)]
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        w = 1 - abs(i - n / 2) / (n / 2)
        rows.append([tuple(turn(360 * j / m, max(.01, ER * EGG(min(1, max(0, u + edge[j] * (1 - w)))) * k), EZ + EH * min(1, max(0, u + edge[j] * (1 - w))) + (k - 1) * (u - .5))) for j in range(m)])
    loft(rows, mat, 0)


def cracks(mat, a=0, u=.55, seed=0, k=1.):
    """Light through a branching crack, lying on the shell."""
    rnd = random.Random(seed)

    def run(a, u, da, du, n, r):
        pts = [(a, u)]
        for i in range(n):
            a, u = a + da * rnd.uniform(.6, 1.3) + rnd.uniform(-9, 9), u + du * rnd.uniform(.6, 1.3) + (.035 if i % 2 else -.035)
            pts.append((a, u))
        q = [egg_at(x, y, -.005) for x, y in pts]
        for i, (p, s) in enumerate(zip(q, q[1:])):
            w = r * (1 - i / (n + .6))
            o = turn(pts[i][0], 1)
            side = (s - p).cross(o).normalized()
            hull([p + side * w, p - side * w, s + side * w * .75, s - side * w * .75, p + o * .035, s + o * .03, p - o * .04, s - o * .04], mat, 0)
        return pts
    for da, du, n in ((-13, .055, 4), (12, .045, 4), (3, -.075, 4), (-11, -.03, 3)):
        p = run(a, u, da * k, du * k, n, .055)
        run(*p[2], da * .5 + rnd.choice((-9, 9)), -du * .6 + .03, 2, .035)


def incubator(glow='coolant', main='enamel', second='tide', hoses='rubber', arms=True):
    """The base with its four thrusters and two clamp arms."""
    hull([(x * w, y * d, z) for x in (-1, 1) for y in (-1, 1) for w, d, z in ((1.5, .72, -.7), (1.75, .9, -.98), (1.1, 1.0, -1.3), (.75, .6, -1.45))], 'dark', .035, 1)
    lathe([(.75, -.72), (1.12, -.66), (1.16, -.5), (1.02, -.44), (.8, -.5)], 'gun', 28, bevel=.014)
    for k in (-1, 1):  # front and back alike
        hull([(x, k * y, z) for x, y, z in ((-.72, .84, -.72), (.72, .84, -.72), (-.86, 1.02, -.98), (.86, 1.02, -.98), (-.5, 1.06, -1.3), (.5, 1.06, -1.3), (-.6, .7, -.7), (.6, .7, -.7))], second, .025, 1)
        with at(0, k * 1.06, -1.04, rz=0 if k < 0 else 180):
            slit(.9, .1, glow)
        with at(0, k * 1.08, -1.24, rz=0 if k < 0 else 180):
            lamp(.4, .06)
    for s in (-1, 1):
        hull([(s * x, y, z) for x, z in ((1.0, -.68), (1.7, -.6), (2.15, -.85), (2.2, -1.1), (1.7, -1.22), (1.0, -1.25)) for y in (-.95, .95)], main, .03, 2)
        for y in (-.97, .97):
            with at(s * 1.62, y, -.9, rz=0 if y < 0 else 180):
                lamp(.34, .08)
        for y in (-.62, .62):
            jet((s * 1.75, y, -1.28), .3)
        if arms:
            q = [V((s * 1.75, 0, -.55)), V((s * 1.95, 0, .45)), V((s * 1.75, 0, 1.35)), V((s * 1.2, 0, 1.95))]
            for a, b, r in zip(q, q[1:], (.2, .18, .16)):
                bracket(a, b, r)
            for i, (a, b) in enumerate(zip(q, q[1:])):
                o = V((s * .9, 0, .25 + .2 * i)).normalized()
                hull([a.lerp(b, u) + o * h + V((0, y, 0)) for u, w in ((.12, .24), (.88, .2)) for y in (-w, w) for h in (.12, .3)], main, .025, 1)
                with at(*(a.lerp(b, .5) + V((0, -.24, 0)))):
                    lamp(.06, .2)
            with aim(q[-1], q[-1] + V((-s * .4, 0, .12))):
                hull([(x, y, z) for x in (-.18, .18) for y in (-.26, .26) for z in (0, .22)], 'dark', .03)
        for y in (-.5, .5):
            flex([(s * 1.1, y, -.62), (s * 1.45, y * 1.3, -.35), (s * 1.6, y * .6, .0)], .07, hoses)
    mark('eye', (0, -1.3, .6), (0, -1, 0))


def devilegg():
    shell('eggpink')
    for i, a in enumerate((0, 95, -95, 180)):
        cracks('heat', a, .56, i + 3)
    incubator(hoses='blood')
    rnd = random.Random(5)
    for i in range(26):  # a nest of charred sticks
        a = 360 * i / 26 + rnd.uniform(-8, 8)
        p, q = turn(a, rnd.uniform(.85, 1.1), rnd.uniform(-.5, -.1)), turn(a + rnd.uniform(28, 55), rnd.uniform(1.0, 1.35), rnd.uniform(-.35, .25))
        taper([p, p.lerp(q, .5) + turn(a + 20, .1), q], .07, .045, 'charcoal' if i % 4 else 'heat', 6, .2)
    lathe([(.7, -.46), (1.1, -.42), (1.0, -.3)], 'heat', 22)
    for s in (-1, 1):  # horns
        q = [V((s * 1.2, 0, 1.95)), V((s * 1.62, 0, 2.25)), V((s * 1.72, 0, 2.7)), V((s * 1.45, 0, 3.1))]
        body(q, swell((0, .3), (.35, .27), (.75, .13), (1, .02)), 'scarlet', 12, .1, side=(0, 1, 0))
        for i in range(4):
            u = .12 + i * .1
            p = q[0].lerp(q[1], u * 2)
            for y in (-.27, .27):
                box(p.x, p.y + y, p.z, .05, .06, .2, 'heat', 0)
        p = V((s * 2.0, 0, -.45))
        lathe_at(p, [(.1, -.1), (.12, .1), (.26, .2), (.28, .3), (.2, .28)], 'glaze')
        torch(p + V((0, 0, .24)), (0, 0, 1), .32)


def lathe_at(p, prof, mat, seg=14):
    with at(*p):
        lathe(prof, mat, seg)


def centuryegg():
    shell('century')
    for i, a in enumerate((25, 120, -80, 205)):
        cracks('spore', a, .66, i + 13, .8)
    shell('clay', .0, .42, 1.06, rag=.06, seed=3)
    shell('clay', .84, .995, 1.09, rag=.07, seed=4)
    incubator(hoses='pink')
    lathe([(.7, -.46), (1.3, -.42), (1.2, -.28), (.9, -.26)], 'spore', 26)
    rnd = random.Random(2)
    for i in range(46 if not S.lite else 34):  # rice husks
        a, u = rnd.uniform(0, 360), rnd.uniform(.2, .4)
        p = egg_at(a, u, .08)
        d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.5, .5))).normalized()
        blob(p, .05, 'oat', (1, 1, 1), sub=1)
        taper([p - d * .13, p, p + d * .13], .035, .008, 'oat', 5, .2)
    for s in (-1, 1):
        lathe_at((s * 2.02, 0, -.42), [(.1, -.2), (.14, -.1), (.14, .3), (.1, .36)], 'spore')
        lathe_at((s * 2.02, 0, -.05), [(.12, -.04), (.17, 0), (.17, .1), (.1, .14)], 'gun')


def teaegg():
    shell('teaegg')
    incubator(hoses='blood')
    lathe([(.7, -.46), (1.12, -.42), (1.08, -.22), (.9, -.2)], 'butter', 26)
    with at(0, 0, 2.36):  # star anise
        blob((0, 0, .02), .2, 'nut', (1, 1, .6), sub=2)
        for i in range(8):
            with at(rz=45 * i, rx=-14):
                hull([(x, y, z) for x, y, z in ((0, -.1, -.1), (0, -.95, .06), (-.13, -.45, .1), (.13, -.45, .1), (-.03, -.5, -.14), (.03, -.5, -.14), (-.05, -.15, .06), (.05, -.15, .06))], 'nut', .012)
                blob((0, -.45, .1), .065, 'glaze', (1, 1.7, .7), sub=2)
    q = [V((.4, .0, 2.4)), V((1.3, -.1, 2.75)), V((2.0, -.15, 2.4)), V((2.15, -.15, 1.6))]
    tube(q, .035, 'rope', 7)
    p = q[-1]
    hull([p + V(v) for v in ((-.06, 0, .02), (.06, 0, .02), (-.3, -.16, -.62), (.3, -.16, -.62), (-.3, .16, -.62), (.3, .16, -.62), (-.24, 0, -.3), (.24, 0, -.3))], 'pith', .03)
    hull([p + V(v) for v in ((-.22, -.13, -.36), (.22, -.13, -.36), (-.31, -.18, -.6), (.31, -.18, -.6), (-.31, .18, -.6), (.31, .18, -.6), (-.22, .13, -.36), (.22, .13, -.36))], 'nut', .02)
    for s in (-1, 1):
        leaf(egg_at(s * 60, .1, .1), egg_at(s * 66, .42, .35), turn(s * 60, 1), .9, 3 + s, .1, 'pod')


def brineegg():
    shell('eggspeck')
    for i, a in enumerate((0, 95, -95, 180)):
        cracks('coolant', a, .56, i + 23)
    rnd = random.Random(6)
    for i in range(16):
        a, u = 360 * i / 16 * 2.4, .28 + .5 * ((i * .618) % 1)
        d = turn(a, 1)
        p = egg_at(a, u, -.0)
        with aim(p, p + d, up=(0, 0, 1)):
            lathe([(.13, -.02), (.12, .012), (0, .02)], 'jade', 10)
    incubator()
    for i in range(22):  # salt on top, brine and frost below
        a, r = rnd.uniform(0, 360), rnd.uniform(0, .5)
        crystal(turn(a, r, 2.28 - r * r * .9), turn(a, r * 1.4) + V((0, 0, 1)), rnd.uniform(.16, .36), .09, i, 'pith')
    lathe([(.7, -.46), (1.16, -.42), (1.12, -.24), (.9, -.22)], 'coolant', 26)
    for i in range(14):
        a = 360 * i / 14
        crystal(turn(a, 1.12, -.32), turn(a, .6) + V((0, 0, 1)), .24, .08, i + 40, 'pith')
        if i % 2:
            taper([turn(a, 1.14, -.4), turn(a, 1.2, -.6), turn(a, 1.18, -.85 - .1 * (i % 3))], .05, .01, 'ice', 6, .1)
    for s in (-1, 1):
        lathe_at((s * 2.02, 0, -.42), [(.1, -.2), (.13, -.1), (.13, .3), (.1, .36)], 'coolant')


# ------------------------------------------------------------------ cockatrices
def spray(root, spread, n, L, w, mats, up=0., back=1., tip=None, bend=.04, parent=None, flat=.35):
    """A fan of blade feathers that opens backwards from root. spread: degrees from the lowest to the highest."""
    root = V(root)
    for i in range(n):
        u = i / (n - 1) if n > 1 else .5
        a = math.radians(spread[0] + (spread[1] - spread[0]) * u)
        for s in (-1, 1) if flat else (1,):
            d = V((s * flat * (1 if i % 2 else .5), math.cos(a) * back, math.sin(a))).normalized()
            l = L * (.82 + .3 * math.sin(math.pi * u))
            feather(root + d * .1, root + d * l, (s * 1., -.2, .3), w, mats[(i + (s > 0)) % len(mats)], tip, .07, bend)


def cock(flesh, crest, wing, fan=None, plates=('enamel', 'tide'), boom='jade', gun='heat', k=1., tip=None, straps='dark', tail=None, helmet=None, stern=None, back=None, neck=None):
    """k: how fat it is. fan: colours of the tail, or tail() builds another one. stern(p): what sits at the end of the serpent, instead of a camera."""
    me = S.node
    main, second = plates
    belly = [V(p) for p in ((0, 1.35, 3.0), (0, .7, 2.85), (0, -.1, 2.72), (0, -.8, 2.86), (0, -1.15, 3.3))]
    girth = swell((0, .34 * k), (.25, .74 * k), (.55, .92 * k), (.8, .8 * k), (1, .5))
    q = body(belly, girth, flesh, 22, .09)
    body([(0, -.95, 3.2), (0, -1.25, 3.65), (0, -1.3, 4.1)], swell((0, .5), (.5, .4), (1, .33)), neck or flesh, 16, .1)
    # the cage: straps over the belly, a spine, a keel
    n = len(q)
    for u, r in ((.16, .62), (.42, .9), (.68, .92), (.87, girth(.87) / k + .02)):
        i = int(u * (n - 1))
        p, t = q[i], (q[i + 1] - q[i]).normalized()
        with aim(p, p + t, up=(0, 0, 1)):
            r = r * k + .03
            lathe([(r - .06, -.09), (r + .03, -.08), (r + .05, 0), (r + .03, .08), (r - .06, .09)], straps, 26, bevel=.012)
            for a in (50, 130, 230, 310):
                with at(*turn(a, r + .04), rz=a):
                    box(0, 0, 0, .3, .1, .26, main if a % 100 == 30 else 'gun', .018)
                    rect(0, -.06, 0, .07, .03, .15, 'lamp', 0)
    for s in (-1, 1):
        flex([(s * .32, 1.2, 3.2), (s * .75 * k, .4, 3.4), (s * .7 * k, -.5, 3.5), (s * .3, -1.15, 3.7)], .065)
    with at(0, 0, .78 * (k - 1)):
        hull([(x, y, z) for x, y, z in ((-.24, 1.3, 3.36), (.24, 1.3, 3.36), (-.3, -.5, 3.72), (.3, -.5, 3.72), (-.16, 1.2, 3.5), (.16, 1.2, 3.5), (-.2, -.45, 3.88), (.2, -.45, 3.88), (-.3, .4, 3.5), (.3, .4, 3.5))], 'dark', .03, 1)
        for y in (.75, .1):
            box(0, y, 3.68, .4, .4, .16, main, .03)
            rect(0, y - .21, 3.68, .2, .03, .06, 'lamp', 0)
    hull([(x, y, z) for x, y, z in ((-.35, .7, 2.05), (.35, .7, 2.05), (-.4, -.7, 2.1), (.4, -.7, 2.1), (-.5, .3, 2.5), (.5, .3, 2.5), (-.45, -.3, 2.4), (.45, -.3, 2.4))], 'dark', .03, 1)
    # breast plate and collar
    def rib(a, lift=.04, u0=.3):
        a, pts = math.radians(a), []
        for i in range(int(u0 * (n - 1)), n - 1, 2):
            t = (q[i + 1] - q[i]).normalized()
            d = V((0, -t.z, t.y)) * math.cos(a) + V((1, 0, 0)) * math.sin(a)
            pts.append((q[i] + d * (girth(i / (n - 1)) + lift), d))
        d = V((math.sin(a), -math.cos(a), 0))
        pts.append((V((0, -1.25, 3.6)) + d * (.46 + lift), d))
        return [p for p, _ in pts], lambda p: min(pts, key=lambda e: (e[0] - p).length)[1]
    for a, w, m in ((0, .34, 'dark'), (44, .15, 'gun'), (-44, .15, 'gun')):
        p, o = rib(a)
        strap(p, w, .07, m, o)
    p, o = rib(0, .1, .45)
    strap(p, .2, .06, main, o)
    with aim((0, -1.25, 3.6), (0, -1.32, 3.85)):
        lathe([(.36, -.08), (.48, -.06), (.48, .1), (.36, .12)], 'gun', 20, bevel=.014)
    # legs
    leg('', (.62 * (.7 + .3 * k), .2, 2.45), (.8 * (.8 + .2 * k), -.4, 1.72), (.8 * (.8 + .2 * k), .42, .92), .2 * (.75 + .25 * k), main, meta=(.8 * (.8 + .2 * k), .02, 0), toe=.85)
    # head: a visor, and the gun where a beak would be
    node('head', (0, -1.3, 4.1), me)
    with part('head'):
        joint_ = [(.26, -.14), (.34, -.1), (.34, .1), (.26, .14)]
        with at(0, -1.3, 4.16):
            lathe(joint_, 'gun', 18, bevel=.012)
            for s in (-1, 1):
                cyl(s * .38, 0, .1, .16, .1, 'gun', 'x', .015, 14)
        with at(0, -1.12, 4.42, rx=4):
            visor(1.45, .5, .56, main if helmet != 'tide' else 'tide', second, .4, jaw=False)
        lathe_gun(gun)
        if crest:
            m = 7
            for i in range(m):  # swept back, longest in the middle
                a = math.radians(104 - i * 15)
                p = V((0, -1.86 + i * .135, 4.7 + .05 * math.sin(i / 2)))
                d = V((0, -math.cos(a), math.sin(a))) if a > math.pi / 2 else V((0, math.cos(a), math.sin(a)))
                L = .85 + .5 * math.sin(math.pi * (i + 1) / (m + 1))
                feather(p, p + d * L + V((0, .22 * L, 0)), (1, 0, 0), .115, crest[i % len(crest)], tip, .09, .0)
                if i % 2:
                    for s in (-1, 1):
                        feather(p + V((s * .1, .04, -.06)), p + V((s * .24, .1, -.06)) + d * L * .74, (s, 0, 0), .09, crest[(i + 1) % len(crest)], None, .06, .0)
        if helmet and helmet != 'tide':
            helmet()
        mark('muzzle', (0, -2.95, 3.92), (0, -1, 0), 'head')
        mark('eye', (0, -2.6, 4.4), (0, -1, 0), 'head')

    # wings: a shoulder with blades that lie along the body
    def folded():
        c = V((.86 * k, -.5, 3.2))
        with at(*c, rz=90):
            lathe([(.2, -.05), (.36, .0), (.38, .1), (.3, .18), (.24, .14)], 'gun', 20, 'y', .014)
            lathe([(0, .13), (.12, .12), (.23, .08)], 'coolant' if gun != 'heat' or True else gun, 16, 'y')
        hull([c + V(p) for p in ((-.04, -.4, .3), (.2, -.3, .36), (.24, .7, .42), (-.02, .8, .34), (.3, -.1, .1), (.3, .6, .16), (.0, -.3, .1))], main, .025, 2)
        for i in range(7):
            u = i / 6
            p = c + V((.2, .1 + .55 * (1 - u), .22 - .4 * u))
            a = math.radians(14 - 44 * u)
            L = 2.0 - .75 * u
            feather(p, p + V((.42 - .1 * u, math.cos(a) * L, math.sin(a) * L)), (1, 0, .25), .19, wing[i % len(wing)], tip, .08, .04)
        for i in range(4):
            p = c + V((.27, .2 + .16 * i, .1 - .1 * i))
            feather(p, p + V((.16, .8, -.12 - .08 * i)), (1, 0, .25), .15, second if i % 2 else main, None, .06, .04)
    pair('wing', (.86 * k, -.5, 3.2), folded, me)
    # the tail fan
    node('tail', (0, 1.3, 3.1), me)
    with part('tail'):
        with aim((0, 1.2, 3.05), (0, 1.75, 3.3)):
            lathe([(.3, -.1), (.38, 0), (.38, .22), (.3, .3), (.24, .5), (.18, .56)], 'gun', 18, bevel=.014)
            for a in range(0, 360, 90):
                with at(*turn(a + 45, .38, .1), rz=a + 45):
                    lamp(.12, .06)
        if tail:
            tail()
        else:
            spray((0, 1.62, 3.26), (-6, 74), 7, 1.95, .2, fan, tip=tip)
    # the serpent
    node('tail2', (0, 1.2, 2.7), me)
    with part('tail2'):
        pts = [(0, 1.1, 2.75), (0, 1.8, 2.45), (0, 2.5, 2.5), (0, 3.1, 2.95), (0, 3.6, 2.8)] if not stern else [(0, 1.1, 2.75), (0, 1.9, 2.35), (0, 3.1, 2.25), (0, 4.0, 2.6), (0, 4.25, 3.3)]
        chain(pts, .22, .13, boom, 10)
        if stern:
            stern(V(pts[-1]))
        else:
            with at(0, 3.6, 2.76, rz=180, rx=18):
                box(0, -.12, 0, .36, .42, .3, main, .03, 1)
                with at(0, -.32, 0):
                    lens(.13, .2, 'coolant' if gun != 'spore' else gun, 'dark')
    if back:
        back()


def lathe_gun(glow):
    """A flamethrower on the chin."""
    with at(0, -1.5, 3.95):
        box(0, -.1, .06, .3, .5, .26, 'dark', .03)
        lathe([(.13, .2), (.17, .26), (.17, .5), (.13, .56), (.13, .95), (.17, 1.0), (.17, 1.3), (.12, 1.32), (.09, 1.2)], 'gun', 16, 'y', .01)
        lathe([(0, 1.24), (.1, 1.26)], glow, 12, 'y')
        for a in range(0, 360, 60):
            with at(ry=a):
                box(0, -.76, .135, .05, .3, .02, glow, 0)
        flex([(.12, .1, .0), (.2, .3, -.2), (.1, .5, -.4)], .05, 'copper')


@walks
def cockatrice():
    cock('ham', ['scarlet'], ['scarlet', 'scarlet', 'amber'], ['scarlet', 'amber'], boom='olive')


@walks
def centurycock():
    cock('century', ['acid'], ['acid', 'olive'], ['acid', 'acid', 'olive'], boom='violet', gun='spore')
    vents('spore')


def vents(glow='lamp', z=3.8):
    for y in (.85, .3):
        lathe_at((0, y, z - .1), [(.13, 0), (.18, .06), (.18, .3), (.22, .34), (.22, .44), (.14, .46), (.12, .3)], 'gun')
        lathe_at((0, y, z + .28), [(0, 0), (.13, .02)], glow)


@walks
def teacock():
    def lid():
        with at(0, -1.62, 4.86, rx=6):
            lathe([(.2, -.12), (.8, -.1), (.86, -.04), (.8, .04), (.5, .22), (.2, .32), (.14, .4), (.0, .42)], 'glaze', 28)
            blob((0, 0, .5), .13, 'glaze', sub=2)
            for i in range(10):
                bolt_(turn(36 * i, .8, .03))

    cock('teaegg', None, ['pod', 'pod', 'leaf'], fan=['pod', 'leaf', 'pod'], boom='umber', helmet=lid, plates=('enamel', 'umber'))
    vents()


def bolt_(p, r=.035):
    blob(p, r, 'glaze', sub=1)


@walks
def brinecock():
    cock('salted', ['slate', 'coral'], ['slate', 'slate', 'coral'], ['coral', 'slate', 'enamel'], boom='tide')
    rnd = random.Random(3)
    rime([(V((rnd.uniform(-.24, .24), rnd.uniform(-.4, 1.2), 3.8)), (rnd.uniform(-.4, .4), 0, 1)) for _ in range(9)], .22, 4)
    rime([(V((s * 1.12, -.3 + .3 * i, 3.6)), (s * .5, 0, 1)) for s in (-1, 1) for i in range(3)], .2, 8)
    for s in (-1, 1):  # a tank of brine under the wing
        with at(s * .62, -.35, 2.42, rx=90):
            lathe([(.16, -.44), (.24, -.38), (.24, .38), (.16, .44)], 'coolant', 14)
            for h in (-.4, .4):
                lathe([(.1, h - .06), (.27, h - .05), (.27, h + .05), (.1, h + .06)], 'glaze', 14)


@walks
def charcoalcock():
    cock('charcoal', ['scarlet', 'heat'], ['scarlet', 'amber', 'scarlet'], ['scarlet', 'heat', 'amber'], plates=('scarlet', 'soot'), boom='soot')
    rnd = random.Random(8)
    for i in range(12):  # what glows in the cracks
        a = rnd.uniform(35, 145) * rnd.choice((-1, 1))
        y = rnd.uniform(-.7, .9)
        r = .93 - .22 * abs(y)
        pts = [V((r * math.sin(math.radians(a + j * 11)), y + .13 * ((j % 2) * 2 - 1) + j * .06, 2.8 - r * math.cos(math.radians(a + j * 11)) * .98)) for j in range(4)]
        for p, q in zip(pts, pts[1:]):
            taper([p, q], .05, .03, 'heat', 5, .3)
    with part('head'):
        torch((0, -1.3, 4.95), (0, .4, 1), .5, 'head')
        torch((0, -1.02, 4.85), (0, .7, 1), .4, 'head')
    with part('tail'):
        torch((0, 2.6, 4.1), (0, .6, 1), .42, 'tail')
        torch((0, 3.1, 3.5), (0, .8, 1), .36, 'tail')


@walks
def frozencock():
    def icicles():
        rnd = random.Random(2)
        for i in range(17):
            a = math.radians(-14 + 92 * i / 16)
            d = V((rnd.uniform(-.34, .34), math.cos(a), math.sin(a))).normalized()
            crystal(V((0, 1.6, 3.24)) + d * .1, d, rnd.uniform(1.4, 2.3), .15, i)
    cock('salted', ['ice'], ['ice', 'ice', 'enamel'], tail=icicles, boom='enamel', gun='coolant')
    rnd = random.Random(5)
    rime([(V((rnd.uniform(-.24, .24), rnd.uniform(-.4, 1.2), 3.8)), (rnd.uniform(-.4, .4), 0, 1)) for _ in range(10)], .24, 4)
    for s in (-1, 1):
        tube([(s * (.5 + .16 * (i % 2)), -.7 + .12 * i, 2.35) for i in range(9)], .05, 'glaze', 8)


@walks
def armoredcock():
    def knives():
        for i in range(9):
            a = math.radians(-16 + 104 * i / 8)
            s = (-1, 0, 1)[i % 3]
            d = V((s * .22, math.cos(a), math.sin(a))).normalized()
            p = V((0, 1.62, 3.26)) + d * .2
            with aim(p, p + d, up=(1, 0, 0)):
                hull([(x, y, z) for x, z in ((-.06, 0), (-.06, .3), (.08, .3), (.08, 0)) for y in (-.05, .05)], 'dark', .012)
                hull([(x, y, z) for x, z, w in ((-.13, .3, .012), (.13, .3, .035), (.17, 1.3, .03), (.13, 1.75, .02), (-.05, 1.95, .008), (-.16, 1.4, .008)) for y in (-w, w)], 'blade', .008, 1)
    cock('ham', ['scarlet', 'coral'], ['tide', 'tide', 'signal'], tail=knives, plates=('tide', 'signal'), boom='gun', helmet='tide')
    for s in (-1, 1):
        for i, (y, z) in enumerate(((-.95, 2.85), (.2, 2.6), (.85, 2.95))):
            c = V((s * (.8 if i < 2 else .6), y, z))
            hull([c + V((s * a, b, h)) for a, b, h in ((.1, -.3, -.3), (.1, .3, -.3), (.2, -.26, .2), (.2, .26, .2), (.0, -.3, .34), (.0, .3, .34), (-.1, -.2, -.42), (-.1, .2, -.42))], 'tide', .025, 1)
            for b in (-.18, .18):
                bolt_(c + V((s * .19, b, .08)), .045)


@walks
def orchardcock():
    def branch():
        q = [(0, 1.6, 3.24), (.05, 2.2, 3.6), (-.05, 2.75, 3.75), (0, 3.4, 4.3)]
        taper(q, .17, .06, 'vine', 9, .12, .2, 3)
        twigs = [((.05, 2.2, 3.6), (.3, 2.3, 4.4)), ((-.02, 2.6, 3.72), (-.35, 3.2, 3.4)), ((-.05, 2.75, 3.75), (-.25, 2.8, 4.7)), ((0, 3.1, 4.05), (.35, 3.7, 3.9)), ((.02, 1.9, 3.42), (-.4, 2.1, 4.2))]
        n = 0
        for a, b in twigs:
            a, b = V(a), V(b)
            taper([a, a.lerp(b, .5) + V((.05, .05, .06)), b], .07, .03, 'vine', 7, .12, .2, 5)
            for j in range(4):
                n += 1
                p = a.lerp(b, .35 + .2 * j)
                d = V((math.cos(n * 2.4), .4 + math.sin(n * 1.7) * .5, .6 * math.sin(n * 2.4) + .3)).normalized()
                leaf(p, p + d * .62, (d.z, 0, 1), .62, n, .12, 'pod')
        for p in ((.2, 2.35, 3.9), (.32, 2.5, 3.95), (-.3, 3.1, 3.2), (-.16, 3.25, 3.15), (.3, 3.6, 3.66), (.12, 3.45, 3.72), (-.3, 2.75, 4.3), (-.42, 2.2, 3.85)):
            p = V(p)
            taper([p + V((0, 0, .42)), p + V((.03, 0, .2)), p], .018, .014, 'vine', 5, .1)
            blob(p, .15, 'chili', sub=2)
    cock('pear', ['olive', 'moss'], ['olive', 'scarlet', 'olive'], tail=branch, plates=('olive', 'olive'), boom='umber')


def dango(p, d, L, mats, r=.17):
    p, d = V(p), V(d).normalized()
    cyl_line(p, p + d * L, .035)
    for i, m in enumerate(mats):
        blob(p + d * (L - .26 - i * r * 1.95), r, m, sub=3)


def cyl_line(a, b, r, mat='steel'):
    taper([a, b], r, r * .8, mat, 7, .4)


@walks
def mochicock():
    def skewers():
        for i in range(7):
            a = math.radians(-14 + 96 * i / 6)
            s = (-.3, .3)[i % 2]
            dango((0, 1.6, 3.24), (s, math.cos(a), math.sin(a)), 1.9 + .3 * (i % 2), [('mochi', 'doughgreen', 'dough'), ('dough', 'mochi', 'doughgreen')][i % 2])
    cock('mochi', ['enamel', 'violet'], ['violet', 'enamel', 'violet'], tail=skewers, plates=('enamel', 'violet'), boom='violet')
    for s in (-1, 1):
        for y, z, r, w in ((-.4, 2.74, .24, .93), (.3, 2.76, .25, .88), (-.85, 2.9, .19, .8)):
            d = V((s, -.1 if y > -.8 else -.7, -.42)).normalized()
            c = V((0, y, z)) + d * w
            with aim(c - d * .02, c + d):
                lathe([(0, -.05), (r, -.05), (r * 1.04, 0), (r * .98, .06)], 'rind', 14)
                lathe([(r * .9, .05), (r * .9, .075), (0, .08)], 'truffle', 14)


@walks
def ridercock():
    def saddle():
        with at(0, .15, 4.12):  # a small turret with one slit
            lathe([(.3, -.34), (.52, -.3), (.55, -.16), (.4, -.1)], 'dark', 22, bevel=.014)
            blob((0, 0, .16), .5, 'dough', (1, 1, .72), .06, 3)
            lathe([(.42, .0), (.54, .03), (.55, .2), (.42, .24)], 'gun', 22, bevel=.014)
            hull([(x, y, z) for x, y, z in ((-.34, -.42, .3), (.34, -.42, .3), (-.38, -.56, .1), (.38, -.56, .1), (-.3, -.5, -.02), (.3, -.5, -.02), (-.3, -.1, .5), (.3, -.1, .5))], 'enamel', .025, 1)
            with at(0, -.57, .14):
                slit(.5, .1)
        bracket((.5, .1, 4.1), (.72, -.2, 4.3), .09)
        with aim((.72, 1.2, 4.32), (.72, -3.2, 4.42)):  # the lance
            lathe([(.05, 0), (.06, .1), (.06, 3.2), (.11, 3.24), (.12, 3.5), (.05, 3.56), (.05, 3.8)], 'gun', 12)
            lathe([(.05, 3.7), (.13, 3.95), (.1, 4.2), (.0, 4.85)], 'blade', 8)
            lathe([(.09, .9), (.26, 1.0), (.2, 1.1), (.08, 1.12)], 'scarlet', 16)
        taper([(-.4, .8, 3.7), (-.42, .85, 4.5), (-.42, .85, 5.3)], .05, .035, 'gun', 7, .2)
        for i in range(6):  # a pennant
            z0, z1 = 5.2 - .02 * i, 4.72 + .06 * i
            y0 = .86 + i * .3
            x = lambda j: -.42 + .09 * math.sin(j * 1.3)
            hull([(x(i) + e, y0, z0) for e in (0, .03)] + [(x(i) + e, y0, z1) for e in (0, .03)] + [(x(i + 1) + e, y0 + .3, z0 - .02) for e in (0, .03)] + [(x(i + 1) + e, y0 + .3, z1 + .06) for e in (0, .03)], 'scarlet', 0)
    cock('ham', ['scarlet'], ['scarlet', 'scarlet', 'amber'], ['amber', 'scarlet'], boom='umber', back=saddle)


@walks
def fatcock():
    def burner(p):
        with at(*p):
            lathe([(.12, -.05), (.16, .1), (.16, .3), (.42, .42), (.46, .6), (.36, .58), (.3, .46)], 'glaze', 22)
            lathe([(0, .48), (.34, .52)], 'heat', 16)
        torch(p + V((0, 0, .52)), (0, 0, 1), .75, 'tail2')
    cock('fat', ['scarlet'], ['scarlet', 'amber'], ['scarlet', 'amber'], boom='umber', k=1.36, stern=burner, neck='ham')
    for s in (-1, 1):  # stitches along the slab of fat
        for i in range(11):
            a = math.radians(-70 + 14 * i)
            p = V((s * (1.13 - .1 * abs(math.sin(a))), -.12 + math.sin(a) * .82, 2.85 + math.cos(a) * .5))
            d = V((0, math.cos(a), -math.sin(a)))
            n = V((0, -d.z, d.y))
            taper([p + n * .12, p + V((s * .06, 0, 0)), p - n * .12], .025, .025, 'rope', 5, .1)


MAKE = {f.__name__: f for f in (devilegg, centuryegg, teaegg, brineegg, cockatrice, centurycock, teacock, brinecock, charcoalcock, frozencock, armoredcock, orchardcock, mochicock, ridercock, fatcock)}
