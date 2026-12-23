"""The Citrus Eel's six, after picture 39: navy and enamel plates, copper that carries current, and lit lemon flesh as the battery in each of them."""
from drones import *  # noqa: F401,F403
from drones import S, TAU, V, aim, at, blob, body, bolt, box, bracket, chain, cyl, flex, hull, jet, joint, lamp, lathe, mark, math, node, on, pair, part, piston, plate, random, rect, sensor, slit, strap, swell, taper, tube, turn, visor, walks
from chassis import coil as spring
from dumplings import carrier, cradle, dough, skin_at
from eel import slice_
from hs import loft, slab
from oddities import gear_
from roost import cock


# ------------------------------------------------------------------ parts
def arc(a, b, seed=0, r=.018):
    """A spark frozen between two points, in the yellow of the picture."""
    rnd, a, b = random.Random(seed), V(a), V(b)
    L = (b - a).length
    n = max(4, round(L / .16))
    tube([a.lerp(b, i / n) + V([rnd.uniform(-1, 1) for _ in range(3)]) * L * .1 * math.sin(math.pi * i / n) ** .5 for i in range(n + 1)], r, 'lamp', 5, straight=True)


def pin(p, d, L=.4, r=.07):
    """A copper electrode in a ceramic seat."""
    with aim(p, V(p) + V(d), up=(0, 0, 1)):
        lathe([(r * 1.9, -.06), (r * 2.1, 0), (r * 2.1, .06), (r * 1.5, .1), (r * 1.7, .15), (r * 1.3, .2)], 'enamel', 16, bevel=.008)
        lathe([(r, .1), (r, L - .1), (r * 1.35, L - .08), (r * 1.35, L), (r * .8, L + .05), (0, L + .05)], 'copper', 14, bevel=.006)


def crisp(r=.6, mat='cheese', seed=0, bow=.2):
    """A ridged potato crisp that stands on its lower edge, its broad side to -Y."""
    rnd, n, m = random.Random(seed), 15 if S.lite else 30, 9 if S.lite else 16
    rag = [rnd.uniform(.93, 1.04) for _ in range(m + 1)]
    rows = []
    for i in range(m + 1):
        u = i / m
        w = r * 1.02 * math.sin(math.pi * (.05 + .9 * u)) ** .5 * rag[i]
        row = [(w * (2 * j / n - 1), bow * r * ((2 * j / n - 1) ** 2 + (2 * u - 1) ** 2) + .02 * r * math.sin(5 * u + seed), 1.8 * r * u) for j in range(n + 1)]
        ridged = [(x, y + .05 * r * (1 if j % 2 else -1), z) for j, (x, y, z) in enumerate(row)]
        rows.append([(x, y - .035 * r, z) for x, y, z in ridged] + [(x, y + .035 * r, z) for x, y, z in reversed(ridged)])
    loft(rows, mat, 0)


def cell(r=.4, trim='gun', n=8, bars=True):
    """The battery: a slice of lit lemon behind a bolted ring, with guards across it. It faces -Y."""
    lathe([(r * .98, -.04), (r * 1.1, -.03), (r * 1.22, .03), (r * 1.22, .2), (r * 1.08, .24), (r * .98, .2), (r * .96, .06)], trim, 24, 'y', .012)
    with at(0, .02, 0):
        slice_(r, 0, 360, n, r * .2, r * .13)
    if bars:
        for a in (30, 150, 270):
            with at(ry=a):
                hull([(x, y, z) for x in (-.05 * r, .05 * r) for y, z in ((-.2, r * 1.12), (-.3, r * 1.0), (-.3, r * .6), (-.22, r * .6))], 'dark', .008)
    for i in range(6):
        a = TAU * i / 6
        with at(r * 1.14 * math.cos(a), -.22, r * 1.14 * math.sin(a)):
            bolt(0, 0, 0, r * .08)


def drips(R, H, z, spots, r=.12):
    """Melted cheese running down over a dough."""
    for a, u0, u1 in spots:
        q = [skin_at(R, H, z, a, u0 + (u1 - u0) * k / 5, .03) for k in range(6)]
        taper(q, r, r * .7, 'zest', 9, .06)
        blob(q[-1], r * 1.05, 'zest', (1, 1, 1.35), sub=2)


def bolt_blade(L=1.9, w=.3, mat='lemon'):
    """A blade in the shape of a lightning bolt: it stands along +Z and faces -Y."""
    o = [(-.5 * w, 0), (.4 * w, 0), (.62 * w, .34 * L), (1.25 * w, .36 * L), (.95 * w, .66 * L), (1.55 * w, .68 * L), (1.2 * w, L), (.1 * w, .74 * L), (.5 * w, .7 * L), (-.45 * w, .4 * L), (.0, .37 * L)]
    for a, b, c, d in ((0, 1, 2, 10), (10, 2, 3, 9), (9, 3, 4, 8), (8, 4, 5, 7), (7, 5, 6, 6)):
        pts = {o[i] for i in (a, b, c, d)}
        hull([(x, y, z) for x, z in pts for y in (-.035, .035)] + [(sum(p[0] for p in pts) / len(pts), y, sum(p[1] for p in pts) / len(pts)) for y in (-.07, .07)], mat, .008)


# ------------------------------------------------------------------ in the air
def potatodumpling():
    R, H, z = 1.55, 1.7, -.55
    body([(-.9, 0, .16), (0, 0, .24), (.9, 0, .16)], swell((0, .7), (.3, .98), (.5, .94), (.7, .98), (1, .7)), 'potato', 26, .08, side=(0, 1, 0))
    cradle(R, H, z, arms=(70, 125, 180, 235, 290), main='navy', second='enamel', look=-38)
    # the fold on top holds a crest of crisps in melted cheese
    with at(0, .05, 1.02):
        lathe([(0, -.08), (.62, -.06), (.8, .04), (.66, .14), (0, .2)], 'zest', 20)
        for i, (x, y, rz, ry, r) in enumerate(((-.62, .12, 14, -26, .62), (.62, .14, -14, 26, .62), (0, -.06, 0, 2, .84), (.1, .42, 6, 12, .66))):
            with at(x, y, -.02, rz=rz, ry=ry, rx=-6):
                crisp(r, 'cheese', i)
    for a, L in ((-20, .75), (4, 1.0), (24, .6), (52, .7), (-60, .55), (150, .7), (205, .8)):
        p, q = turn(a, .72, 1.06), turn(a, 1.0, .82)
        taper([p, q, q + turn(a, .05, -L * .6)], .13, .09, 'zest', 9, .07)
        blob(q + turn(a, .05, -L * .6), .12, 'zest', (1, 1, 1.4), sub=2)
    with at(1.42, -.72, .1, rz=62):
        cell(.36)


def sparkling():
    def core():
        with at(0, 0, .52, rx=-90):
            cell(.5, 'glaze', 10, False)
        for i, a in enumerate((0, 90, 180, 270)):
            p = turn(a, 2.0, .3)
            arc(turn(a, .55, .55), p, i, .022)
            pin(turn(a, 2.2, .22), turn(a, -1), .3, .06)

    def rim():
        pts = [turn(a, 2.3, .18) for a in range(24, 337, 12)]
        tube(pts, .22, 'zest', 12)
        for a in range(36, 336, 37):
            with at(*turn(a, 2.3, .18), rz=a):
                hull([(x, y, z) for x in (-.17, .17) for y, z in ((-.3, -.16), (-.3, .14), (-.16, .3), (.16, .3), (.28, .1))], 'dark', .02, 1)
                box(0, -.31, 0, .2, .05, .2, 'navy', .012)
    carrier('potato', core, rim, 'enamel', 'navy')
    with at(.95, -.6, .92):
        for i, (x, rz, ry) in enumerate(((-.3, 14, -24), (.3, -14, 24), (0, 0, 0))):
            with at(x, .04 * i, 0, rz=rz, ry=ry):
                crisp(.4, 'cheese', i + 9)
        lathe([(0, -.04), (.42, -.02), (.5, .04), (.36, .1), (0, .12)], 'zest', 16)


def clockmoth():
    me = S.node
    with aim((0, -.9, .12), (0, 1.6, -.5), up=(0, 0, 1)):
        body([(0, 0, h) for h in (.1, .5, 1., 1.5, 2.1)], swell((0, .28), (.25, .5), (.45, .46), (.75, .3), (1, .16)), 'brain', 18, .08)
        for i, (z, r) in enumerate(((.2, .44), (.95, .5), (1.4, .41), (1.75, .33), (2.05, .25))):
            lathe([(r - .06, z - .08), (r + .03, z - .07), (r + .05, z), (r + .03, z + .07), (r - .06, z + .08)], 'copper' if i % 2 else 'navy', 20, bevel=.01)
        for a in (0, 60, 120, 180, 240, 300):  # ribs
            strap([turn(a, .47, .2), turn(a, .56, .6), turn(a, .5, .95), turn(a, .36, 1.5)], .1, .05, 'dark', lambda p: V((p.x, p.y, 0)).normalized())
        lathe([(.24, 2.05), (.3, 2.12), (.3, 2.3), (.2, 2.38)], 'gun', 16, bevel=.01)
        lathe([(0, 2.3), (.2, 2.34), (.17, 2.6), (.11, 2.95), (.04, 3.3), (0, 3.4)], 'steel', 14)
        for k in range(14):  # the thread of the drill
            t = k / 13
            with at(rz=k * 62):
                hull([((.19 - .15 * t) + x, y, 2.4 + t * .85 + z) for x, y, z in ((-.03, -.05, 0), (-.03, .05, 0), (.06, 0, .02), (-.02, 0, .08))], 'chrome', 0)
    hull([(x, y, z) for x, y, z in ((-.3, -.8, .5), (.3, -.8, .5), (-.36, .2, .42), (.36, .2, .42), (-.2, -.75, .66), (.2, -.75, .66), (-.2, .25, .56), (.2, .25, .56))], 'navy', .025, 1)
    node('head', (0, -.95, .15), me)
    with part('head'):
        with at(0, -.9, .16):
            visor(1.05, .46, .5, 'navy', 'enamel', .34, jaw=False)
        for s in (-1, 1):
            q = [V((s * .18, -1.0, .42)), V((s * .42, -1.35, 1.0)), V((s * .85, -1.6, 1.5))]
            taper(q, .05, .02, 'copper', 7, .08)
            lathe_at(q[-1], [(0, -.05), (.06, -.03), (.075, .03), (.05, .09), (0, .11)], 'lamp')
            joint(s * .18, -1.0, .42, .08, .12, 'x', 'gun')
    mark('eye', (0, -2.0, .1), (0, -1, 0), 'head')

    upper = [(0, -.12), (.45, .42), (1.5, 1.3), (2.75, 1.72), (3.45, 1.5), (3.5, .95), (2.9, .2), (1.9, -.3), (.7, -.36)]
    lower = [(0, .12), (.8, .3), (1.8, .16), (2.45, -.35), (2.45, -1.05), (1.95, -1.5), (1.25, -1.35), (.5, -.65)]

    def wing(o, mat, trim, rx, rz, root, gears, spark):
        def f():
            c = (sum(p[0] for p in o) / len(o), sum(p[1] for p in o) / len(o))
            inner = [(c[0] + (x - c[0]) * .74, c[1] + (z - c[1]) * .7) for x, z in o]
            with at(*root, rx=rx, rz=rz):
                n = len(o)
                slab(inner, .05, mat, c=.01, bevel=0, y=.025)
                if trim == 'enamel':  # a wedge of lemon in the lower pair, lit from inside
                    for s in (1, -1):
                        with at(rz=0 if s > 0 else 180):
                            slice_(2.0, -44 if s > 0 else 176, 4 if s > 0 else 224, 4, .05, .3, rind=False)
                for i in range(n):  # an armoured hem of straight plates, not a soft edge
                    a, b, p, q = o[i], o[(i + 1) % n], inner[(i + 1) % n], inner[i]
                    k = .06
                    a, b, p, q = [tuple(u[j] + (v[j] - u[j]) * k for j in (0, 1)) for u, v in ((a, b), (b, a), (p, q), (q, p))]
                    hull([(x, y, z) for x, z in (a, b, p, q) for y in (-.07, .07)] + [((a[0] + q[0]) / 2, y, (a[1] + q[1]) / 2) for y in (-.11, .11)] + [((b[0] + p[0]) / 2, y, (b[1] + p[1]) / 2) for y in (-.11, .11)], trim if i % 3 else 'dark', .014, 1)
                for x, z in inner[1:-1]:
                    taper([(0, 0, 0), (x * .5, 0, z * .5 + .04), (x, 0, z)], .06, .025, 'copper', 6, .2)
                for x, z, r in gears:
                    for s in (0, 180):
                        with at(x, 0, z, rz=s):
                            with at(0, -.03, 0):
                                gear_(r, 'glaze')
                            cyl(0, -.1, 0, r * .16, .14, 'steel', 'y', .01, 10)
                for x, z in spark:
                    for y in (-1, 1):
                        with at(x, y * .11, z, rz=0 if y < 0 else 180, ry=-24):
                            lamp(.34, .1)
        return f
    pair('wing', (.32, -.3, .28), wing(upper, 'dark', 'navy', -16, 26, (.32, -.3, .28), ((1.45, .45, .4), (2.15, .85, .46), (2.8, 1.15, .3)), ((1.5, 1.08), (3.15, 1.35), (2.4, .02))), me)
    pair('wing2', (.32, .15, .1), wing(lower, 'dark', 'enamel', -16, 32, (.32, .15, .1), ((1.95, -.75, .34),), ((2.3, -.1),)), me)
    jet((0, .1, -.42), .2)


def lathe_at(p, prof, mat, seg=14):
    with at(*p):
        lathe(prof, mat, seg)


# ------------------------------------------------------------------ on the ground
def track(s):
    """A caterpillar track in a frame; its wheels turn."""
    x, r, y0, y1 = s * 1.3, .42, -1.05, 1.05
    line = []
    for i in range(8):
        a = math.radians(90 + 180 * i / 7)
        line.append((y0 + r * math.cos(a), .5 + r * math.sin(a)))
    for i in range(8):
        a = math.radians(-90 + 180 * i / 7)
        line.append((y1 + r * math.cos(a), .5 + r * math.sin(a)))
    n = len(line)
    out = []
    for i in range(n):
        a, b = V((0, *line[i])), V((0, *line[(i + 1) % n]))
        m = max(1, round((b - a).length / .22))
        out += [(a.lerp(b, k / m), (b - a).normalized()) for k in range(m)]
    for p, d in out:
        o = V((0, d.z, -d.y))
        o = o if (p - V((0, max(y0, min(y1, p.y)), .5))).dot(o) > 0 else -o
        c = V((x, p.y, p.z))
        hull([c + V((w, 0, 0)) + d * e + o * h for w, e, h in ((-.34, -.1, 0), (.34, -.1, 0), (-.34, .1, 0), (.34, .1, 0), (-.3, -.05, .1), (.3, -.05, .1), (-.3, .05, .1), (.3, .05, .1))], 'dark', .01)
    hull([(x + w, y, z) for w in (-.2, .2) for y, z in ((y0, .3), (y1, .3), (y0 - .1, .55), (y1 + .1, .55), (y0 + .2, .78), (y1 - .2, .78))], 'gun', .02, 1)
    hull([(x + s * w, y, z) for w, y, z in ((.1, -1.0, 1.0), (.1, 1.0, 1.0), (.42, -.85, 1.02), (.42, .85, 1.02), (.1, -1.25, .98), (.36, -1.2, .98), (.12, -.9, 1.2), (.34, -.75, 1.2), (.12, .9, 1.2), (.34, .75, 1.2))], 'navy', .03, 1)
    for i, y in enumerate((y0, 0, y1)):
        name = 'wheel%d%s' % (i, 'L' if s > 0 else 'R')
        node(name, (x, y, .5), S.node)
        with part(name):
            with at(x + s * .27, y, .5, rz=s * 90):
                lathe([(0, .02), (.3, .02), (.32, .08), (.32, .2), (0, .2)], 'gun', 18, 'y', .01) if i == 1 else cell(.23, 'steel', 6, False)
                if i == 1:
                    for a in range(0, 360, 90):
                        with at(ry=a):
                            box(0, .0, .16, .08, .08, .2, 'steel', .01)


@walks
def scrounger():
    me = S.node
    for s in (1, -1):
        track(s)
    hull([(x, y, z) for x in (-.95, .95) for y, z in ((-.95, .5), (.95, .5), (-1.1, .95), (1.05, .95), (-.95, 1.35), (.95, 1.35))], 'dark', .04, 2)
    # the pot, and what it has dug up
    lathe([(.4, 1.3), (1.02, 1.34), (1.08, 1.45), (1.08, 2.62), (1.2, 2.68), (1.2, 2.78), (1.06, 2.8), (1.02, 2.7), (1.0, 2.45), (.2, 2.4)], 'iron', 34, bevel=.015)
    lathe([(0, 2.44), (1.0, 2.46)], 'umber', 20)
    lathe([(1.07, 1.7), (1.14, 1.72), (1.14, 1.88), (1.07, 1.9)], 'gun', 30)
    rnd = random.Random(8)
    for i in range(9):
        a, r = 40 * i + rnd.uniform(-10, 10), rnd.uniform(.45, .85)
        p = turn(a, r, 2.42)
        d = V((rnd.uniform(-.5, .5), rnd.uniform(-.5, .4), 1)).normalized()
        q = p + d * rnd.uniform(.5, .75)
        taper([p, p.lerp(q, .5), q], .075, .07, 'bone', 7, .1)
        for k in (-1, 1):
            blob(q + V((k * .07, 0, .03)), .1, 'bone', sub=1)
    with at(.3, -.72, 2.62, rx=-14, rz=12):
        slice_(.4, 0, 180, 5, .12, .06)
    # breast plate with its vents, batteries at the side
    hull([(x, y, z) for x, y, z in ((-.8, -1.0, .7), (.8, -1.0, .7), (-.9, -1.22, 1.0), (.9, -1.22, 1.0), (-.86, -1.3, 1.9), (.86, -1.3, 1.9), (-.66, -1.12, 2.2), (.66, -1.12, 2.2), (-.7, -.8, 2.1), (.7, -.8, 2.1), (-.8, -.7, .7), (.8, -.7, .7))], 'navy', .04, 2)
    for z, w in ((1.72, 1.0), (1.42, 1.0)):
        with at(-.12, -1.32, z, rx=-3):
            slit(w, .13, 'heat')
    with at(.0, -1.3, 2.0, rx=-24):
        lamp(.44, .08)
    for s in (-1, 1):
        with at(s * 1.12, -.35, 1.85, rz=s * 78):
            cell(.3)
        booster_((s * .62, 1.15, 1.75), s)
    # the magnet over its back, poles forward
    node('gunmagnet', (0, .55, 2.75), me)
    with part('gunmagnet'):
        with at(0, .55, 2.7, rx=34):
            box(0, .02, .1, .7, .5, .4, 'dark', .03, 1)
            joint(0, 0, .1, .22, .95, 'x', 'gun')
            pts = [(-.68, 0, 1.75), (-.7, 0, 1.2), (-.52, 0, .6), (0, 0, .34), (.52, 0, .6), (.7, 0, 1.2), (.68, 0, 1.75)]
            strap(pts, .42, .4, 'scarlet', (0, -1, 0), bevel=.03)
            for s in (-1, 1):
                box(s * .68, 0, 1.98, .44, .46, .5, 'steel', .025)
                for z in (.75, 1.35):
                    box(s * (.6 if z < 1 else .71), 0, z, .5, .5, .14, 'dark', .02)
                flex([(s * .3, .2, .1), (s * .95, .35, .6), (s * .86, .28, 1.3)], .06)
            arc((-.46, 0, 2.1), (.46, 0, 2.1), 5, .022)
            mark('barrel1', (0, 0, 2.3), (0, 0, 1), 'gunmagnet')
    with at(-.62, -1.05, 2.72, rz=-14, rx=6):  # its sensor sits off to one side, half behind the rim
        sensor(.3, 'coolant', 'navy', 'gun')
    mark('eye', (-.7, -1.7, 2.7), (0, -1, 0))
    # the arms reach low and forward: one grips, one burns
    for s, tool in ((1, 'claw'), (-1, 'torch')):
        name = 'arm' + ('L' if s > 0 else 'R')
        node(name, (s * 1.12, -.35, 2.3), me)
        with part(name):
            joint(s * 1.2, -.35, 2.3, .26, .44, 'x', 'gun')
            chain([(s * 1.3, -.4, 2.3), (s * 1.75, -.75, 2.2), (s * 1.8, -1.35, 1.5), (s * 1.45, -2.0, 1.15)], .2, .16, 'copper', 9)
            with aim((s * 1.45, -2.0, 1.15), (s * 1.3, -2.6, 1.0), up=(0, 0, 1)):
                lathe([(.16, -.1), (.26, -.04), (.26, .16), (.18, .24)], 'lemon', 18, bevel=.012)
                if tool == 'claw':  # a wrench with teeth
                    slab([(-.2, .2), (.2, .2), (.24, .6), (.56, .8), (.6, 1.25), (.36, 1.6), (.3, 1.2), (.14, 1.0), (-.14, 1.0), (-.3, 1.2), (-.36, 1.6), (-.6, 1.25), (-.56, .8), (-.24, .6)], .24, 'steel', .03, .015, y=.12)
                    for i in range(3):
                        for k in (-1, 1):
                            taper([(k * .33, 0, 1.12 + .14 * i), (k * .2, 0, 1.12 + .14 * i)], .07, .01, 'chrome', 5, .1)
                else:
                    lathe([(.14, .2), (.3, .32), (.34, .5), (.34, .78), (.24, .86), (.2, .7)], 'dark', 20, bevel=.012)
                    lathe([(0, .68), (.24, .72)], 'heat', 14)
                    for a in range(0, 360, 90):
                        with at(rz=a + 45):
                            box(0, -.36, .55, .1, .08, .3, 'gun', .01)


def booster_(p, s, main='navy', d=(0, 1, -.2), r=.32):
    from outfit import booster
    booster(p, (s * d[0], d[1], d[2]), r, main, 'dark')


@walks
def thundercock():
    def bolts():
        for i in range(7):
            a = math.radians(-14 + 98 * i / 6)
            s = (0, -1, 1)[i % 3]
            d = V((s * .26, math.cos(a), math.sin(a))).normalized()
            p = V((0, 1.62, 3.26)) + d * .22
            with aim(p, p + d, up=(1, 0, 0)):
                hull([(x, y, z) for x, z in ((-.1, -.05), (-.1, .22), (.1, .22), (.1, -.05)) for y in (-.06, .06)], 'dark', .012)
                bolt_blade(2.05 - .3 * abs(i - 3) / 3, .27)

    def plug(p):
        with aim(p, p + V((0, .25, .9)), up=(0, -1, 0)):
            lathe([(.16, -.12), (.24, -.05), (.24, .1), (.18, .18)], 'copper', 16, bevel=.01)
            hull([(x, y, z) for x, y, z in ((-.2, -.16, .12), (.2, -.16, .12), (-.2, .16, .12), (.2, .16, .12), (-.34, -.24, .32), (.34, -.24, .32), (-.34, .24, .32), (.34, .24, .32), (-.3, -.22, .72), (.3, -.22, .72), (-.3, .22, .72), (.3, .22, .72))], 'enamel', .03, 1)
            for s in (-1, 1):
                box(s * .16, 0, .95, .09, .05, .5, 'copper', .012)
            arc((-.16, 0, 1.2), (.16, 0, 1.2), 3, .02)
    cock('salted', ['lemon', 'lemon', 'navy'], ['navy', 'navy', 'lemon'], tail=bolts, plates=('navy', 'enamel'), boom='copper', gun='lamp', stern=plug)
    for s in (-1, 1):
        with at(s * .98, .35, 3.05, rz=s * 90):
            cell(.27)


@walks
def autochef():
    """The biggest of them: an oven on legs, a cleaver for a shield and a ladle for a mace."""
    me = S.node
    # the oven
    c = [(-1.25, 2.55), (1.25, 2.55), (1.5, 2.85), (1.5, 4.25), (1.25, 4.6), (-1.25, 4.6), (-1.5, 4.25), (-1.5, 2.85)]
    hull([(x, y, z) for x, z in c for y in (-.7, .85)] + [(x * .82, y, 3.58 + (z - 3.58) * .8) for x, z in c for y in (-1.05, 1.1)], 'enamel', .06, 2)
    box(0, -1.05, 3.7, 1.95, .22, 1.3, 'navy', .05, 1)
    box(0, -1.12, 3.7, 1.6, .2, .98, 'dark', .04)
    rect(0, -1.2, 3.7, 1.36, .76, .05, 'heat', .01)
    for x, r, sd in ((-.36, .3, 1), (.08, .34, 2), (.44, .24, 3)):
        blob((x, -1.24, 3.55), r, 'roast', (1, .5, .85), .15, sd, 3)
    for i in range(5):
        taper([(-.56 + .28 * i, -1.36, 3.24), (-.56 + .28 * i, -1.36, 4.16)], .035, .035, 'steel', 6, .4)
    for z in (3.2, 4.2):
        box(0, -1.34, z, 1.7, .14, .12, 'gun', .02)
    box(0, -1.4, 4.36, 1.3, .12, .1, 'steel', .03)
    with at(0, -1.02, 2.78, rx=10):
        slit(.8, .1, 'lamp')
    for i in range(3):
        box(.95, -1.04, 2.78 + .09 * i, .34, .1, .035, 'dark', .004)
    for s in (-1, 1):  # layered plates beside the door
        hull([(s * x, y, z) for x, y, z in ((1.1, -1.12, 2.9), (1.62, -.7, 2.95), (1.66, -.6, 4.1), (1.12, -1.1, 4.3), (1.2, -.85, 2.7), (1.6, -.4, 2.8), (1.6, -.4, 4.35), (1.15, -.8, 4.5))], 'navy', .03, 1)
        with at(s * 1.42, -.98, 3.5, rz=s * 42):
            lamp(.16, .5)
    hull([(x, y, z) for x in (-1.1, 1.1) for y, z in ((.9, 2.8), (.9, 4.4), (1.35, 3.0), (1.35, 4.1))], 'dark', .05, 2)
    for s in (-1, 1):
        booster_((s * .62, 1.55, 3.6), s, 'navy', (.1, 1, -.3), .44)
    # hips
    hull([(x, y, z) for x in (-.8, .8) for y, z in ((-.5, 2.15), (.5, 2.15), (-.62, 2.6), (.62, 2.6))], 'dark', .05, 2)
    hull([(x, y, z) for x, y, z in ((-.4, -.6, 2.5), (.4, -.6, 2.5), (-.44, -.86, 2.3), (.44, -.86, 2.3), (-.22, -.7, 1.75), (.22, -.7, 1.75), (-.3, -.4, 2.0), (.3, -.4, 2.0))], 'navy', .03, 1)
    # a colander for a dome, over one slit
    node('head', (0, 0, 4.6), me)
    with part('head'):
        lathe([(.62, 4.55), (.8, 4.6), (.8, 4.72), (.7, 4.76)], 'gun', 28, bevel=.014)
        lathe([(.7, 4.72), (.94, 4.76), (.94, 4.98), (.8, 5.04)], 'dark', 30, bevel=.014)
        lathe([(.86, 5.0), (1.1, 5.02), (1.1, 5.1), (.98, 5.14), (.92, 5.36), (.72, 5.62), (.4, 5.78), (0, 5.82)], 'steel', 34, bevel=.008)
        for u, n in ((.2, 18), (.48, 14), (.74, 9)):
            a_ = math.radians(90 * u)
            for i in range(n):
                p = turn(360 * i / n, .97 * math.cos(a_) + .005, 5.14 + .68 * math.sin(a_))
                d = turn(360 * i / n, math.cos(a_), math.sin(a_) * 1.3).normalized()
                with aim(p + d * .012, p + d, up=(0, -1, .01) if abs(d.y) < .9 else (0, 0, 1)):
                    lathe([(0, .0), (.062, .0), (.062, .012), (0, .012)], 'dark', 10)
        with at(0, -.94, 4.87):
            slit(.95, .1, 'lamp')
        for s in (-1, 1):
            cyl(s * 1.02, 0, 4.88, .2, .18, 'gun', 'x', .02, 16)
            flex([(s * 1.05, .1, 4.95), (s * 1.35, .2, 5.3), (s * 1.3, .35, 4.8), (s * 1.15, .5, 4.45)], .08)
        mark('eye', (0, -1.2, 4.87), (0, -1, 0), 'head')
    mark('muzzle', (0, -1.6, 3.7), (0, -1, 0))

    # arms: lemon flesh in the shoulders, muscle above the elbow
    def upper(s, elbow, wrist):
        a, e, w = V((s * 1.7, 0, 4.1)), V(elbow), V(wrist)
        joint(*a, .36, .5, 'x', 'gun')
        with at(s * 2.12, 0, 4.2, rz=s * 26):
            hull([(x, y, z) for x, y, z in ((-.5, -.42, -.4), (.5, -.42, -.4), (-.58, -.5, .2), (.58, -.5, .2), (-.4, -.4, .62), (.4, -.4, .62), (-.5, .5, -.35), (.5, .5, -.35), (-.55, .5, .3), (.55, .5, .3), (-.35, .4, .66), (.35, .4, .66))], 'lemon', .05, 2)
            with at(0, -.5, .05):
                cell(.4, 'dark', 8, False)
        body([a + V((s * .35, 0, -.3)), (a + e) / 2 + V((s * .3, 0, -.12)), e], swell((0, .26), (.4, .34), (1, .2)), 'brain', 14, .1, side=(0, 1, 0))
        for k in (-1, 1):
            piston(a + V((s * .35, k * .3, -.35)), e + V((0, k * .22, .1)), .08)
        joint(*e, .27, .52, 'x', 'steel')
        with aim(e, w, up=(0, -1, .2)):
            L = (w - e).length
            hull([(x, y, z) for x, y, z in ((-.2, -.2, .1), (.2, -.2, .1), (-.32, -.32, L * .5), (.32, -.32, L * .5), (-.24, -.24, L), (.24, -.24, L), (-.2, .2, .1), (.2, .2, .1), (-.3, .3, L * .5), (.3, .3, L * .5), (-.22, .22, L), (.22, .22, L))], 'enamel', .04, 1)
            hull([(x, y, z) for x in (-.2, .2) for y, z in ((-.3, L * .2), (-.44, L * .35), (-.4, L * .75), (-.26, L * .9))], 'navy', .02, 1)
        return a, e, w

    def fist(p, r=.3):
        hull([V(p) + V((x * r, y * r, z * r)) for x, y, z in ((-.9, -.7, -1), (.9, -.7, -1), (-.9, .8, -1), (.9, .8, -1), (-.9, -.7, 1), (.9, -.7, 1), (-.9, .8, 1), (.9, .8, 1))], 'dark', .05, 1)
        for i in range(4):
            z = (-.78 + .52 * i) * r
            hull([V(p) + V((x * r, y * r, z + h * r)) for x, y in ((-1.1, -.6), (-.7, -1.15), (.7, -1.15), (1.1, -.5), (.9, -.4), (-.9, -.4)) for h in (-.21, .21)], 'enamel', .02)

    node('bladeL', (1.7, 0, 4.1), me)
    with part('bladeL'):  # the cleaver, held up in front as a shield
        _, _, w = upper(1, (2.35, -.15, 3.1), (2.3, -1.15, 2.75))
        fist((2.3, -1.3, 2.75))
        taper([(2.3, -1.3, 2.05), (2.3, -1.3, 3.6)], .11, .11, 'leather', 10, .2)
        with at(2.3, -1.3, 3.6):
            box(0, 0, .02, .7, .3, .22, 'gun', .03)
            slab([(-.5, .15), (1.0, .15), (1.1, .4), (1.1, 2.5), (.95, 2.75), (-.45, 2.6), (-.62, 2.4), (-.62, .3)], .16, 'steel', .05, .014, 2, y=.08)
            hull([(x, y, z) for z in (.3, 2.45) for x, y in ((-.6, -.08), (-.6, .08), (-.86, 0))], 'chrome', .004)
            for y in (-.13, .13):
                slab([(.62, .3), (1.16, .3), (1.16, 2.55), (.7, 2.6)], .06, 'navy', .02, .01, y=y + .03)
                for z in (.6, 1.4, 2.25):
                    cyl(.92, y, z, .06, .1, 'steel', 'y', .01, 8)
            q = [(.2, -.12, .45), (.42, -.12, 1.0), (.05, -.12, 1.15), (.34, -.12, 1.75), (-.08, -.12, 1.9), (.2, -.12, 2.5)]
            tube(q, .05, 'lamp', 6, straight=True)
            cyl(.55, 0, 2.85, .1, .34, 'copper', 'z', .01, 12)
    node('armR', (-1.7, 0, 4.1), me)
    with part('armR'):  # the ladle, a mace with holes
        _, _, w = upper(-1, (-2.5, .05, 3.05), (-2.6, -.75, 2.4))
        fist((-2.6, -.9, 2.35))
        a, b = V((-2.6, -.55, 2.85)), V((-2.62, -2.0, 1.15))
        tube([a, b], .1, 'steel', 10, straight=True)
        for k in (.35, .55):
            with aim(a.lerp(b, k), b):
                lathe([(.1, -.04), (.17, 0), (.17, .08), (.1, .12)], 'copper', 14)
        with at(b.x, b.y - .3, b.z - .22, rx=24):
            lathe([(0, -.46), (.34, -.36), (.54, -.1), (.6, .14), (.68, .16), (.68, .24), (.54, .22), (.46, .0), (.28, -.24), (0, -.32)], 'steel', 26, bevel=.01)
            lathe([(0, .0), (.46, .02)], 'heat', 18)
            for i in range(10):
                d = turn(36 * i, 1, -.35)
                p = turn(36 * i, .5, -.14)
                taper([p, p + d * .22], .07, .012, 'chrome', 6, .1)
    # legs: copper springs over the shins, heavy boots
    for side, s in (('L', 1), ('R', -1)):
        node('thigh' + side, (s * .8, 0, 2.3), me)
        node('shin' + side, (s * .98, -.12, 1.5), 'thigh' + side)
        node('foot' + side, (s * 1.0, .02, .45), 'shin' + side)
        with part('thigh' + side):
            joint(s * .85, 0, 2.3, .36, .56, 'x', 'gun')
            bracket((s * .88, 0, 2.3), (s * .98, -.12, 1.5), .3)
            hull([(s * .95 + x, y, z) for x, y, z in ((-.36, -.42, 2.45), (.42, -.42, 2.45), (-.4, -.58, 2.0), (.46, -.58, 2.0), (-.3, -.46, 1.6), (.34, -.46, 1.6), (-.3, -.2, 2.55), (.4, -.2, 2.55), (.46, .3, 2.3), (.4, .25, 1.75))], 'enamel', .04, 2)
            with at(s * .98, -.56, 2.05, rx=6):
                lamp(.34, .07)
        with part('shin' + side):
            joint(s * .98, -.12, 1.5, .28, .62, 'x', 'steel')
            bracket((s * .98, -.1, 1.45), (s * 1.0, .02, .45), .22)
            for k in (-1, 1):
                spring((s * .98 + k * .3, .1, 1.35), (s * 1.0 + k * .28, .12, .5), .12, .035, 6, 'copper')
            hull([(s * 1.0 + x, y, z) for x, y, z in ((-.34, -.42, 1.3), (.34, -.42, 1.3), (-.42, -.56, .95), (.42, -.56, .95), (-.32, -.46, .5), (.32, -.46, .5), (-.3, -.15, 1.35), (.3, -.15, 1.35), (-.34, -.1, .55), (.34, -.1, .55))], 'navy', .04, 2)
        with part('foot' + side):
            joint(s * 1.0, .02, .45, .24, .6, 'x', 'gun')
            hull([(s * 1.0 + x, y, z) for x, y, z in ((-.46, -.7, .12), (.46, -.7, .12), (-.44, .6, .12), (.44, .6, .12), (-.36, -.5, .5), (.36, -.5, .5), (-.34, .4, .52), (.34, .4, .52), (-.3, -.1, .66), (.3, -.1, .66))], 'enamel', .04, 2)
            hull([(s * 1.0 + x, y, z) for x in (-.54, .54) for y, z in ((-.95, 0), (.72, 0), (-1.0, .16), (.7, .18), (-.72, .3))], 'dark', .03, 1)
            for i in (-1, 0, 1):
                hull([(s * 1.0 + i * .34 + x, y, z) for x in (-.15, .15) for y, z in ((-1.18, .02), (-.7, .02), (-1.12, .22), (-.78, .42))], 'lemon', .025, 1)


MAKE = {f.__name__: f for f in (potatodumpling, sparkling, clockmoth, scrounger, thundercock, autochef)}
