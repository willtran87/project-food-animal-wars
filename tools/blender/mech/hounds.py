"""The hounds, after picture 33: bread between steel ribs, on four spring legs."""
from drones import *  # noqa: F401,F403
from drones import S, TAU, V, aim, at, blob, body, bolt, box, bracket, chain, cyl, flex, hull, joint, lamp, lathe, leg, lens, limb, mark, math, node, on, part, piston, plate, random, rect, slit, strap, swell, taper, tube, turn, visor, walks

Z = 2.3
RIB = swell((0, .5), (.12, .68), (.5, .66), (.88, .6), (1, .42))


def hound(bread, tail, main='enamel', second='tide', plates=None, light='lamp', horn=False, spikes=True, hoops=True):
    """bread(at) lays the food along the back. plates: colour of heavier armour over it."""
    me = S.node
    # frame: spine, keel and shoulders
    hull([(x, y, z) for x, y, z in ((-.3, -1.5, Z - .5), (.3, -1.5, Z - .5), (-.26, 1.8, Z - .42), (.26, 1.8, Z - .42), (-.4, -1.3, Z - .3), (.4, -1.3, Z - .3), (-.36, 1.6, Z - .24), (.36, 1.6, Z - .24), (-.2, -1.2, Z - .74), (.2, -1.2, Z - .74), (-.18, 1.3, Z - .66), (.18, 1.3, Z - .66))], 'dark', .03, 1)
    bread()
    if hoops:
        for y in (-.95, -.2, .55, 1.25):
            r = RIB((y + 1.5) / 3.3) + .05
            pts = [V((r * math.cos(math.radians(a)), y, Z + r * math.sin(math.radians(a)))) for a in range(-40, 221, 20)]
            strap(pts, .17, .07, main if not plates else 'dark', lambda p, y=y: (p - V((0, y, Z))).normalized())
            for s in (-1, 1):
                with at(s * r * .92, y, Z - .42, rz=s * 90):
                    box(0, 0, 0, .3, .14, .3, 'dark', .02)
                    rect(0, -.08, 0, .17, .03, .07, 'lamp', 0)
    for s in (-1, 1):
        flex([(s * .5, -1.4, Z + .1), (s * .78, -1.0, Z - .5), (s * .66, .2, Z - .62), (s * .7, 1.2, Z - .5)], .06)
        with at(s * .42, .2, Z - .62, rz=s * 90):
            slit(.5, .06)
    if spikes:
        for i in range(6):
            y = -1.05 + i * .46
            taper([(0, y, Z + .6), (0, y + .05, Z + .8), (0, y + .16, Z + 1.0 - .03 * i)], .09, .008, 'steel', 7, .1)
    # yoke
    with aim((0, -1.35, Z + .02), (0, -1.75, Z + .08)):
        lathe([(.4, -.1), (.56, -.06), (.56, .12), (.42, .2), (.34, .4)], 'gun', 22, bevel=.014)
    hull([(x, y, z) for x, y, z in ((-.34, -1.75, Z + .5), (.34, -1.75, Z + .5), (-.4, -.95, Z + .7), (.4, -.95, Z + .7), (-.28, -1.7, Z + .68), (.28, -1.7, Z + .68), (-.3, -1.0, Z + .86), (.3, -1.0, Z + .86))], main, .03, 1)
    # legs
    leg('F', (.62, -1.15, Z - .3), (.84, -.72, 1.32), (.8, -1.2, .42), .23, plates or main, toe=.55, spur=False)
    leg('H', (.56, 1.35, Z - .25), (.78, .92, 1.4), (.74, 1.62, .82), .22, plates or main, meta=(.74, 1.42, 0), toe=.5, spur=False)
    if plates:
        for s in (-1, 1):
            for i, y in enumerate((-.62, .3, 1.15)):
                w = .42 - .04 * i
                hull([(s * x, y + b * w, z) for x, z in ((.2, Z + .78 - .05 * i), (.56, Z + .6 - .04 * i), (.84 - .05 * i, Z + .1), (.78 - .05 * i, Z - .38), (.68 - .05 * i, Z - .38), (.62, Z + .3)) for b in (-1, 1)], plates, .03, 1)
                for b in (-.7, .7):
                    for x, z in ((.58, Z + .55), (.83 - .05 * i, Z - .22)):
                        blob((s * x, y + b * w, z), .05, 'steel', sub=1)
                with at(s * (.82 - .05 * i), y, Z - .3, rz=s * 90):
                    from hs import stripes
                    stripes([(-w * .7, -.06), (w * .7, -.06), (w * .6, .06), (-w * .8, .06)], .02)
            with at(s * .86, -1.18, Z - .12, rz=s * 90):  # the lamp on its shoulder
                lathe([(.24, -.04), (.42, .0), (.44, .1), (.36, .18), (.26, .14), (.24, .06)], 'gun', 22, 'y', .014)
                lathe([(0, .13), (.14, .12), (.27, .07)], light, 18, 'y')
    # head and clamp
    node('head', (0, -1.75, Z + .1), me)
    with part('head'):
        with at(0, -1.72, Z + .16, rx=-3):
            visor(1.6, .62, .66, plates or main, second, .52, jaw=False)
            if horn:
                hull([(x, y, z) for x, y, z in ((-.42, -.1, .56), (.42, -.1, .56), (-.5, -1.1, .3), (.5, -1.1, .3), (-.2, -.1, .72), (.2, -.1, .72), (-.24, -1.45, .22), (.24, -1.45, .22), (0, -.7, .66))], plates or main, .03, 1)
                taper([(0, -.62, .55), (0, -.62, .95), (0, -.38, 1.3)], .15, .008, 'steel', 9, .1)
        mark('eye', (0, -3.35, Z + .05), (0, -1, 0), 'head')
        mark('muzzle', (0, -3.3, Z - .3), (0, -1, 0), 'head')
    node('jaw', (0, -2.0, Z - .26), 'head')
    with part('jaw'):
        hull([(x, y, z) for x, y, z in ((-.4, -1.95, Z - .24), (.4, -1.95, Z - .24), (-.34, -3.05, Z - .36), (.34, -3.05, Z - .36), (-.28, -2.0, Z - .56), (.28, -2.0, Z - .56), (-.24, -2.95, Z - .6), (.24, -2.95, Z - .6))], plates or main, .03, 1)
        for i in range(5):
            for s in (-1, 1):
                x, y = s * (.33 - .02 * i), -2.45 - .15 * i
                taper([(x, y, Z - .34), (x, y, Z - .16)], .05, .006, 'steel', 6, .2)
        for s in (-1, 1):
            cyl(s * .42, -2.05, Z - .3, .14, .12, 'gun', 'x', .012, 14)
    node('tail', (0, 1.75, Z + .1), me)
    with part('tail'):
        with aim((0, 1.6, Z), (0, 1.95, Z + .16)):
            lathe([(.3, -.1), (.36, 0), (.36, .14), (.24, .22), (.18, .4)], 'gun', 18, bevel=.014)
        tail()


def rye(cracked=True):
    q = [(0, y, Z) for y in (-1.45, -.6, .3, 1.1, 1.75)]
    body(q, lambda u, a: RIB(u) * (1 + .03 * math.sin(a * 3 + u * 20) + .025 * math.sin(u * 37 + a * 2)), 'rye', 22, .1)
    rnd = random.Random(4)
    for i in range(16):  # plates of crust that have burst apart
        y, a = -1.1 + 2.6 * i / 15, rnd.uniform(20, 160)
        r = RIB((y + 1.5) / 3.3)
        c = V((r * math.cos(math.radians(a)), y, Z + r * math.sin(math.radians(a))))
        o = (c - V((0, y, Z))).normalized()
        t = V((0, 1, 0)).cross(o)
        hull([c + V((0, 1, 0)) * math.cos(b) * rnd.uniform(.16, .27) + t * math.sin(b) * rnd.uniform(.14, .24) + o * h for b in (TAU * j / 6 for j in range(6)) for h in (-.08, .05)], 'rye', .02)


def antenna():
    taper([(0, 1.9, Z + .15), (0, 2.5, Z + .5), (0, 2.95, Z + 1.1), (0, 3.4, Z + 1.55)], .09, .02, 'rubber', 8, .1)
    with aim((0, 3.36, Z + 1.5), (0, 3.55, Z + 1.7)):
        lathe([(.03, 0), (.06, .03), (.06, .2), (.03, .24)], 'lamp', 9)


def salt(p, seed=0, r=.05):
    rnd = random.Random(seed)
    with at(*p, rx=rnd.uniform(0, 90), ry=rnd.uniform(0, 90), rz=rnd.uniform(0, 90)):
        box(0, 0, 0, r * 1.5, r, r, 'pith', .008)


def braid():
    core = [(0, y, Z) for y in (-1.45, .2, 1.75)]
    body(core, lambda u, a: RIB(u) * .72, 'pretzel', 12, .2)
    rnd = random.Random(7)
    for k in range(4):  # strands that wind round each other
        pts = []
        for i in range(17):
            u = i / 16
            r = RIB(u) * .66
            a = math.radians(90 * k + 300 * u)
            pts.append(V((r * math.cos(a), -1.42 + 3.14 * u, Z + r * math.sin(a))))
        q = tube(pts, .27, 'pretzel', 12) or pts
        for p in pts[1:-1]:
            o = (p - V((0, p.y, Z))).normalized()
            if o.z > -.3:
                for j in range(3):
                    salt(p + (o + V((rnd.uniform(-.6, .6), rnd.uniform(-.8, .8), rnd.uniform(-.4, .4)))).normalized() * .275, rnd.randrange(999))


def knot():
    """A pretzel for a tail."""
    half = [(.46, -.74, .16), (.24, -.36, .14), (-.02, -.1, .15), (-.12, .08, 0), (0, .24, -.15), (.3, .56, -.06), (.72, .68, 0), (1.05, .36, 0), (1.0, -.2, 0), (.62, -.7, 0)]  # along, up, sideways
    line = half + [(0, -.9, 0)] + [(-x, y, -d if i in (2, 4) else d) for i, (x, y, d) in reversed(list(enumerate(half)))]
    pts = [V((d, 2.95 + x * .86, Z + 1.35 + y * .86)) for x, y, d in line]
    pts = tube(pts, .165, 'pretzel', 12) or pts
    rnd = random.Random(2)
    for p in pts[::2]:
        for s in (-1, 1):
            salt(p + V((s * .17, rnd.uniform(-.06, .06), rnd.uniform(-.06, .06))), rnd.randrange(999), .055)
    bracket((0, 1.95, Z + .16), (0, 2.45, Z + .62), .1)


def buns():
    body([(0, y, Z - .08) for y in (-1.4, .2, 1.7)], lambda u, a: RIB(u) * .7, 'brioche', 12, .2)
    rnd = random.Random(5)
    for i in range(6):
        y = -1.18 + i * .54
        r = RIB((y + 1.5) / 3.3)
        for a in (22, 90, 158):
            j = .27 if a == 90 else 0
            k = .38 - .012 * i
            p = V((r * .62 * math.cos(math.radians(a)), y + j, Z + .02 + r * .6 * math.sin(math.radians(a))))
            blob(p, k, 'brioche', (1, 1, .92), .05, i * 3 + a, 3)


def buntail():
    bracket((0, 1.95, Z + .16), (0, 2.5, Z + .6), .1)
    blob((0, 2.75, Z + .85), .36, 'brioche', (1, 1, .92), .05, 3, 3)
    blob((0, 3.05, Z + 1.28), .26, 'brioche', (1, 1, .92), .05, 6, 3)


@walks
def ryehound():
    hound(rye, antenna)


@walks
def pretzelhound():
    hound(braid, knot, spikes=False)


@walks
def briochehound():
    hound(buns, buntail, spikes=False)


@walks
def platedrye():
    hound(rye, antenna, plates='tide', second='signal', horn=True)


@walks
def platedpretzel():
    hound(braid, knot, plates='tide', second='signal', horn=True, light='butter')


@walks
def platedbrioche():
    hound(buns, buntail, plates='enamel', second='enamel', horn=True, light='coolant', spikes=False)


MAKE = {f.__name__: f for f in (ryehound, pretzelhound, briochehound, platedrye, platedpretzel, platedbrioche)}
