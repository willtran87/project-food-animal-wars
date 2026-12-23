"""The Citrus Eel's gear: lemons that drive the kitchen, wires and coils, stock cubes, and machines built from both."""
from parts import *
from kit import _emit, _skin
from models_galley import ringpts
from models_racks import corners, rails, tray
from models_shop import patch, tuning
from models_smithy import basket, family


# ------------------------------------------------------------------ shared
def sector(r0, r1, a0, a1, gap=.02, n=7):
    """Outline of one lemon segment, set back from its neighbours."""
    a0, a1 = math.radians(a0), math.radians(a1)
    g = gap / r1
    pts = [(r1 * math.cos(a0 + g + (a1 - a0 - 2 * g) * i / n), r1 * math.sin(a0 + g + (a1 - a0 - 2 * g) * i / n)) for i in range(n + 1)]
    m, k = (a0 + a1) / 2, r0 + gap / math.sin((a1 - a0) / 2)
    return pts + [(k * math.cos(m), k * math.sin(m))]


def wheel(x, y, z, r, n=8, rot=0, d=.1, rind='zest', flesh='pulp', a0=0, a1=360, pips=True):
    """A cut lemon, face up: rind, pith and n wet segments. a0, a1: only part of it."""
    with at(x, y, z, rot=rot):
        full = a1 - a0 >= 360
        arc = lambda k, m=44: circ(k, n=m) if full else [(k * math.cos(math.radians(a0 + (a1 - a0) * i / m)), k * math.sin(math.radians(a0 + (a1 - a0) * i / m))) for i in range(m + 1)]
        poly(arc(r), 0, d, rind, bevel=min(.03, d * .3)), poly(arc(r * .915), d * .5, .02, 'pith', bevel=.006)
        for i in range(n):
            b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            poly(sector(r * .07, r * .85, b0, b1, r * .045), d * .5 + .02, .035, flesh, bevel=.014)
            if pips and i % 3 == 1:
                b = math.radians((b0 + b1) / 2)
                ball(r * .3 * math.cos(b), r * .3 * math.sin(b), d * .5 + .038, (r * .055, r * .03, .012), 'pith', rot=math.degrees(b), sub=2)
        with merged():  # juice vesicles
            for i in range(n):
                for k, q in ((.45, .32), (.62, .22), (.62, .78), (.72, .5), (.45, .68)):
                    b = math.radians(a0 + (a1 - a0) * (i + q) / n)
                    ball(r * k * math.cos(b), r * k * math.sin(b), d * .5 + .035, (r * .075, r * .026, .012), flesh, rot=math.degrees(b), sub=2)
        ball(0, 0, d * .5 + .02, (r * .07, r * .07, .02), 'pith', sub=3)


def lemon(x, y, z, r, rot=0, m='zest', leaf_=False):
    """A whole lemon lying on its side, tip to tip along Y."""
    with at(x, y, z, rot=rot):
        lathe([(.01, -1.36 * r), (.17 * r, -1.3 * r), (.24 * r, -1.14 * r), (.62 * r, -.86 * r), (.93 * r, -.4 * r), (r, 0), (.93 * r, .42 * r), (.6 * r, .9 * r), (.26 * r, 1.12 * r), (.1 * r, 1.18 * r)], m, soft=True)
        with merged():  # pores
            rnd = random.Random(int(r * 1000) + 3)
            for _ in range(int(150 * r)):
                a, h = rnd.uniform(-1.3, 1.3), rnd.uniform(-.7, .7)
                q = r * math.sqrt(1 - .62 * h * h) * .985
                ball(q * math.sin(a), h * r, q * math.cos(a), r * .028, 'pulp', sub=1)
        cyl(0, 1.2 * r, 0, .06 * r, .12 * r, 'woodD', axis='y', bevel=.005)
        if leaf_:
            veg(.16 * r, 1.24 * r, .1, r * 1.3, -50, 'leaf')


def zap(a, b, z=.4, r=.016, seed=0, n=6, amp=.09, fork=False):
    """A spark frozen between two points."""
    rnd, L = random.Random(seed), math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    pts = [(a[0] + ux * L * i / n - uy * k, a[1] + uy * L * i / n + ux * k, z + rnd.uniform(-.015, .015)) for i in range(n + 1) for k in [0 if i in (0, n) else (-1) ** i * rnd.uniform(.3, 1) * amp * min(1, L * 2.2)]]
    tube(pts, r, 'gVolt', smooth=False), tube([(x, y, q + r * .5) for x, y, q in pts], r * .55, 'gWhite', smooth=False)
    if fork:
        p, k = pts[n // 2], rnd.choice((-1, 1))
        tube([p, (p[0] + ux * L * .12 - uy * L * .16 * k, p[1] + uy * L * .12 + ux * L * .16 * k, z), (p[0] + ux * L * .3 - uy * L * .15 * k, p[1] + uy * L * .3 + ux * L * .15 * k, z)], r * .7, 'gVolt', smooth=False, r_end=r * .2)


def horn(x, y, rot=0, z=.24, s=1.):
    """Where an arc leaves an item: a ceramic neck, a copper horn and a lit tip, pointing up before rotation."""
    with at(x, y, z, rot=rot, s=s):
        lathe([(.1, 0), (.115, .015), (.115, .04), (.075, .05), (.1, .065), (.1, .085), (.07, .1)], 'porc', y=-.12, bevel=.006)
        lathe([(.06, 0), (.052, .05), (.036, .1), (.03, .12)], 'copper', y=-.03, bevel=.005)
        ball(0, .1, 0, .042, 'gVolt', sub=3), shine(-.012, .112, .038, .012, .012)


def pole(x, y, rot, m='copper', L=.34, r=.035, z=.3):
    """An electrode stuck into something, head up and out."""
    with at(x, y, z, rot=rot, rx=24):
        cyl(0, L / 2, 0, r, L, m, axis='y', bevel=.006), cyl(0, L - .02, 0, r * 1.7, .045, m, axis='y', bevel=.01), cyl(0, .02, 0, r * 1.5, .03, 'ink', axis='y', bevel=.006)


def flex(pts, m='ink', r=.03, clip=None):
    """A wire. clip: material of the clamps at its ends."""
    tube(pts, r, m)
    if clip:
        for x, y, *z in (pts[0], pts[-1]):
            ball(x, y, z[0] if z else .3, r * 1.5, clip, sub=3)


def gem(x, y, z, r, seed=0, n=6, spread=150, lean=0, m='citrine'):
    """Citrine points growing out of one root."""
    rnd = random.Random(seed)
    for i in range(n):
        a = lean + (i - (n - 1) / 2) * spread / max(1, n - 1) + rnd.uniform(-7, 7)
        h, w = r * rnd.uniform(.62, 1), r * rnd.uniform(.15, .21)
        with at(x, y, z + .02 * (i % 3), rot=a, rx=rnd.uniform(14, 38)):
            lathe([(w * .8, 0), (w, h * .2), (w * .92, h * .72), (.003, h)], m, seg=6, bevel=.006)
            tube([(-w * .3, h * .22, w * .8), (-w * .26, h * .66, w * .76)], w * .09, 'gWhite', smooth=False)


def cut_gem(x, y, z, r, m='citrine', n=8):
    """A cut stone, table up."""
    a = math.pi / n
    lathe([(r, 0), (r * 1.0, r * .12), (r * .62, r * .5), (0, r * .5)], m, x=x, y=y, z=z, axis='z', seg=n, rot=22.5, bevel=.008)
    poly(circ(r * .5, n=n, start=a), z + r * .51, .012, 'gVolt', x=x, y=y, bevel=.003)
    shine(x - r * .2, y + r * .2, z + r * .53, r * .14, r * .06, 35)


# ------------------------------------------------------------------ racks
@item('geardrawer')
def _():
    tray(4, 2, 'feltN', 'ink', stud='brass')
    rails(4, 2, 'woodD', .15, .11, .24, .085, .045)
    for s in (-1, 1):  # drawer fronts: brass edge, screws and dovetails
        box(0, s * .92, .24, 3.5, .06, .03, 'brass', bevel=.01), box(s * 1.92, 0, .24, .06, 1.5, .03, 'brass', bevel=.01)
        for k in range(4):
            for t in (-1, 1):
                poly([(-.05, -.034), (.05, -.05), (.05, .05), (-.05, .034)], .232, .02, 'wood', x=s * (1.8 + .0), y=t * (.965 - .055 * k), rot=0 if s > 0 else 180, bevel=.004)
    corners(4, 2, 'brass', .3, .25, 'steel')
    # wheels let into the rim, meshed two by two
    for x, y, r, n, m, a in ((-1.2, .875, .115, 12, 'brass', 0), (-1.0, .885, .095, 10, 'copper', 11), (1.0, .875, .115, 12, 'steel', 6), (1.2, .885, .095, 10, 'brass', 0), (-1.0, -.875, .115, 12, 'copper', 3), (-.8, -.885, .095, 10, 'steel', 0), (1.88, .3, .1, 11, 'brass', 0), (1.89, .125, .085, 9, 'copper', 9), (-1.88, -.28, .1, 11, 'steel', 0), (-1.89, -.105, .085, 9, 'brass', 9)):
        cyl(x, y, .235, r * 1.02, .03, 'ink', bevel=.004), gear(x, y, .27, r * .97, n, m, .035, a, 'gun')
    # the pull at the front, and a card in its frame
    for s in (-1, 1):
        cyl(.62 + s * .3, -.95, .27, .05, .07, 'brass', bevel=.012)
    tube([(.32, -.95, .31), (.4, -.9, .35), (.84, -.9, .35), (.92, -.95, .31)], .035, 'brass')
    poly(rr(.62, .15, .03), .25, .03, 'brass', x=0, y=.93, bevel=.008), poly(rr(.53, .1, .015), .268, .014, 'pCream', x=0, y=.93, bevel=.002)
    gear(-.17, .93, .28, .035, 8, 'ink', .01, 0, None), tube([(-.08, .945, .28), (.2, .945, .28)], .006, 'ink', smooth=False), tube([(-.08, .915, .28), (.12, .915, .28)], .006, 'ink', smooth=False)


@item('chargingdock')
def _():
    tray(3, 2, 'navyE', 'ink', stud='copper')
    for i in range(3):  # a contact plate in every bay: two copper tracks and a lit ring
        for j in range(2):
            with at(-1 + i, .5 - j, .046):
                tor(0, 0, 0, .25, .012, 'copper'), tor(0, 0, 0, .19, .006, 'gVolt')
                for a in range(4):
                    with at(rot=45 + 90 * a):
                        box(0, .33, 0, .03, .14, .012, 'copper', bevel=.003)
    rails(3, 2, 'porc', .14, .12, .24, .07, .045)
    for s in (-1, 1):
        tube([(-1.34, s * .93, .245), (1.34, s * .93, .245)], .017, 'gVolt', smooth=False), tube([(s * 1.43, -.78, .245), (s * 1.43, .78, .245)], .017, 'gVolt', smooth=False)
        for x in (-1.0, 0, 1.0):  # terminal blocks
            box(x, s * .93, .25, .36, .13, .07, 'navyE', bevel=.016)
            for k in (-1, 1):
                lathe([(.045, 0), (.05, .015), (.05, .035), (.03, .045), (.03, .075), (.0, .08)], 'copper', x=x + k * .11, y=s * .93, z=.28, axis='z', bevel=.005)
            box(x, s * .93, .29, .05, .07, .02, 'gGreen' if x else 'gAmber', bevel=.006)
        box(s * 1.43, 0, .25, .12, .4, .07, 'navyE', bevel=.016), wheel(s * 1.425, 0, .29, .062, 6, 0, .03, pips=False)
        for y in (-.13, .13):
            screws([(s * 1.43, y)], .29, .022, 'chrome')
        for x0, x1 in ((-.8, -.2), (.2, .8)):  # jumper leads
            tube([(x0, s * .93, .3), ((x0 + x1) / 2, s * .9, .36), (x1, s * .93, .3)], .02, 'red' if x0 < 0 else 'ink')
    for sx in (-1, 1):  # ceramic posts
        for sy in (-1, 1):
            poly(rr(.2, .2, .05), .24, .04, 'copper', x=sx * 1.41, y=sy * .91, bevel=.012)
            lathe([(.08, 0), (.09, .012), (.09, .03), (.058, .038), (.078, .05), (.078, .066), (.045, .075), (.045, .1), (0, .105)], 'porc', x=sx * 1.41, y=sy * .91, z=.25, axis='z', bevel=.005), ball(sx * 1.41, sy * .91, .36, .028, 'gVolt', sub=3)


# ------------------------------------------------------------------ cells, wires and coils
@item('lemoncell')
def _():
    poly([(.43 * math.cos(math.radians(22.5 + 45 * i)), -.05 + .43 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)], .08, .12, 'navyE', bevel=.03)
    tor(0, -.05, .14, .385, .025, 'copper'), wheel(0, -.05, .16, .37, 9, 10)
    for s, m in ((-1, 'copper'), (1, 'foil')):  # one copper pin, one zinc
        pole(s * .16, -.16, -s * 16, m, .36, .04, .24)
        with at(s * .37, -.31, .13):
            cyl(0, 0, 0, .06, .1, 'gun', bevel=.012), cyl(0, 0, .06, .035, .05, m, bevel=.008)
        flex([(s * .25, .1, .4), (s * .38, .04, .38), (s * .42, -.16, .3), (s * .37, -.31, .2)], 'red' if s < 0 else 'ink', .021)
    zap((-.21, .15), (.21, .15), .43, .015, 4, 6, .06)
    horn(0, .36, 0, .22, .98)


@item('clockgear')
def _():
    gear(0, 0, .1, .455, 16, 'brass', .11, 0, None, 6), tor(0, 0, .16, .345, .018, 'brass'), tor(0, 0, .16, .15, .016, 'brass')
    with merged():  # minute marks
        for i in range(32):
            a = math.tau * i / 32
            box(.315 * math.cos(a), .315 * math.sin(a), .16, .035 if i % 4 else .05, .008, .01, 'ink', rot=math.degrees(a), bevel=0)
    pts = [(.03 + .0145 * i * .55) for i in range(24)]
    tube([(k * math.cos(i * .62), k * math.sin(i * .62), .185) for i, k in enumerate(pts)], .009, 'steel')  # hairspring
    gear(.16, -.17, .21, .19, 11, 'copper', .055, 5, 'steel', 4), gear(-.15, .13, .235, .125, 9, 'steel', .05, 0, 'brass')
    with at(0, 0, .27, rot=-38):  # hands
        poly([(-.018, -.07), (.018, -.07), (.026, .16), (0, .3), (-.026, .16)], 0, .02, 'navyE', bevel=.004)
    with at(0, 0, .29, rot=62):
        poly([(-.018, -.06), (.018, -.06), (.03, .1), (0, .2), (-.03, .1)], 0, .02, 'navyE', bevel=.004)
    cyl(0, 0, .3, .045, .04, 'brass', bevel=.01), cut_gem(0, 0, .31, .038, n=6)
    shine(-.28, .28, .165, .05, .014, 45)


@item('fusewire')
def _():
    with at(-.03, -.06, .22, rot=-10):  # the spool
        for y in (-.3, .22):
            lathe([(.3, 0), (.325, .015), (.325, .065), (.3, .08), (.08, .08)], 'wood', y=y), tor(0, y + .04, 0, .327, .01, 'woodD', axis='y')
        cyl(0, 0, 0, .19, .46, 'pCream', axis='y'), helix(0, -.21, .21, 0, .225, .027, 9, 'red'), helix(0, -.19, .19, 0, .262, .025, 8, 'pepper')
        tor(0, .3, 0, .1, .02, 'brass', axis='y'), cyl(0, .3, 0, .075, .02, 'ink', axis='y', bevel=0)
    tube([(.17, .1, .44), (.33, .06, .42), (.41, -.1, .38), (.39, -.3, .34), (.24, -.41, .3), (.05, -.43, .3)], .024, 'red', r_end=.022)
    tube([(.05, -.43, .3), (-.1, -.44, .3)], .012, 'copper'), tube([(-.1, -.44, .3), (-.17, -.41, .3)], .016, 'ink')
    tube([(-.16, .13, .4), (-.2, .28, .42), (-.08, .38, .42), (.1, .35, .42), (.2, .4, .42)], .024, 'pepper')  # the burning end
    ball(.23, .41, .43, .036, 'gFlame', sub=3)
    for i in range(9):
        a = math.radians(-70 + i * 40)
        L = .085 if i % 2 else .055
        tube([(.24 + .035 * math.cos(a), .4 + .035 * math.sin(a), .45), (.24 + L * math.cos(a), .4 + L * math.sin(a), .45)], .011, 'gVolt', smooth=False, r_end=.003)
    for x, y in ((.4, .3), (.36, .2), (.12, .46)):
        ball(x, y, .43, .012, 'gAmber', sub=2)


@item('coppercoil')
def _():
    poly(rr(.8, .2, .06), .1, .18, 'navyE', y=-.36, bevel=.03), box(0, -.36, .2, .62, .05, .02, 'copper', bevel=.006)
    for s in (-1, 1):
        bolts([(s * .32, -.36)], .2, .032, 'chrome')
        lathe([(.06, 0), (.07, .015), (.07, .04), (.045, .05), (.06, .062), (.06, .085), (.03, .095)], 'porc', x=s * .36, y=-.27, z=.2, bevel=.005)
        tube([(s * .36, -.17, .2), (s * .37, .02, .22), (s * .3, .13, .26), (s * .2, .13, .24)], .018, 'copper')
    cyl(0, -.02, .22, .165, .56, 'pCream', axis='y', bevel=.01)
    helix(0, -.25, .2, .22, .215, .031, 7.5, 'copper'), helix(0, -.25, .2, .22, .222, .012, 7.5, 'brass')
    lathe([(.1, 0), (.25, .02), (.31, .075), (.25, .13), (.08, .15), (0, .15)], 'foil', y=.2, z=.22, soft=True)  # its crown
    ball(0, .37, .24, .06, 'gVolt'), shine(-.12, .3, .46, .05, .014, 12)
    zap((-.06, .38), (-.4, .4), .3, .012, 3, 5, .06), zap((.06, .38), (.4, .33), .3, .012, 8, 5, .06), zap((.29, .24), (.4, -.12), .36, .009, 5, 5, .04)


@item('arcsplitter')
def _():
    poly(soft([(-.4, .1), (-.2, .2), (.2, .2), (.4, .1), (.4, -.1), (.21, -.17), (.19, -.42), (-.19, -.42), (-.21, -.17), (-.4, -.1)], 4), .1, .18, 'navyE', bevel=.045)
    seam(soft([(-.34, .07), (-.18, .15), (.18, .15), (.34, .07), (.34, -.06), (.17, -.13), (.14, -.37), (-.14, -.37), (-.17, -.13), (-.34, -.06)], 4), .193, 'lemonE', .012)
    tube([(0, -.36, .2), (0, -.14, .24), (-.1, .0, .24), (-.32, .01, .22)], .036, 'copper'), tube([(0, -.14, .24), (.1, .0, .24), (.32, .01, .22)], .036, 'copper')
    horn(-.35, .01, 90, .24, 1.05), horn(.35, .01, -90, .24, 1.05)
    lathe([(.1, 0), (.12, .02), (.12, .05), (.075, .065)], 'copper', y=-.46, z=.2, bevel=.006)
    # a valve bulb over the fork, a small lightning inside
    lathe([(.2, 0), (.205, .03), (.16, .13), (.0, .17)], 'glass', z=.22, axis='z', soft=True, y=.0)
    tor(0, 0, .225, .205, .024, 'brass'), cyl(0, 0, .215, .185, .02, 'glassD', bevel=0)
    zap((-.13, .05), (.13, .05), .29, .013, 2, 5, .05), zap((0, -.13), (0, .02), .29, .013, 5, 4, .05)
    poly(rr(.68, .13, .04), .15, .1, 'gun', y=.28, bevel=.02), box(0, .22, .14, .16, .1, .1, 'gun', bevel=.02)
    for x, y in ((-.24, .24), (.24, .24)):  # condensers
        lathe([(.07, 0), (.075, .01), (.075, .16), (.06, .175), (0, .175)], 'zest' if x < 0 else 'limeZ', x=x, y=y, z=.2, bevel=.008), tor(x, y + .05, .2, .077, .008, 'pith', axis='y')
    gauge(0, .33, .2, .1, 'brass', a=40), box(0, -.27, .2, .16, .05, .02, 'gGreen', bevel=.006)
    rivets([(-.14, -.36), (.14, -.36)], .195, .016, 'brass')


@item('pangenerator')
def _():
    # a pan with half a lemon for a rotor and field windings round the rim
    lathe([(.33, 0), (.4, .04), (.44, .16), (.455, .2), (.42, .2), (.38, .08), (0, .07)], 'dark', y=.4, axis='z', z=.03, seg=72)
    for i in range(12):
        with at(0, .4, .2, rot=i * 30 + 15):
            helix(0, .345, .43, 0, .04, .013, 3.2, 'copper')
            box(0, .39, .0, .05, .11, .03, 'gun', bevel=.006)
    wheel(0, .4, .17, .31, 10, 8), cyl(0, .4, .27, .06, .08, 'steel', bevel=.012), bolts([(0, .4)], .31, .038, 'brass')
    for a in (40, 160, 280):  # brushes
        with at(0, .4, .27, rot=a):
            box(0, .2, 0, .045, .26, .03, 'copper', bevel=.006), box(0, .33, .0, .08, .06, .06, 'ink', bevel=.012)
    box(0, -.08, .16, .2, .22, .13, 'steel', bevel=.03), rivets([(-.05, -.04), (.05, -.04), (0, -.13)], .225, .02, 'brass')
    with at(0, 0, .02):
        wrap(-.8, -.2, .1, 'leatherD', z=.17, w=.07)
    lathe([(.12, 0), (.13, .02), (.13, .05), (.09, .07)], 'copper', y=-.9, z=.19, bevel=.008)
    tube([(.13, -.05, .16), (.28, -.14, .16), (.3, -.5, .15), (.24, -.76, .16), (.1, -.86, .18)], .03, 'red'), tube([(-.13, -.05, .16), (-.26, -.16, .16), (-.28, -.42, .15), (-.2, -.52, .2)], .03, 'navy')
    box(-.27, -.5, .15, .2, .32, .16, 'navyE', bevel=.03), gauge(-.27, -.43, .23, .075, 'brass', a=-20), box(-.27, -.6, .235, .1, .05, .02, 'gVolt', bevel=.006)
    horn(0, .86, 0, .24, .9), zap((-.26, .72), (-.42, .9), .3, .012, 3, 4, .05), zap((.26, .72), (.42, .9), .3, .012, 6, 4, .05)


@item('floodlight')
def _():
    # the lamp, looking up at you, and the brand's handle under it
    lathe([(.16, -.12), (.3, -.06), (.42, .05), (.455, .13), (.455, .17), (.42, .17), (.35, .08), (.0, .02)], 'navyE', y=.46, z=.12, axis='z', seg=72)
    lathe([(.41, .16), (.3, .06), (.12, .03), (0, .03)], 'pulp', y=.46, z=.13, axis='z', seg=72), tor(0, .46, .235, .33, .012, 'gVolt'), tor(0, .46, .2, .25, .012, 'gVolt')
    tor(0, .46, .29, .44, .024, 'lemonE'), rivets([(.44 * math.cos(math.radians(a)), .46 + .44 * math.sin(math.radians(a))) for a in range(15, 360, 45)], .31, .016, 'chrome')
    ball(0, .46, .24, (.2, .2, .13), 'gVolt'), ball(0, .46, .3, (.13, .13, .1), 'gWhite'), helix(0, .38, .54, .4, .03, .008, 5, 'gFlame')
    for a in range(0, 180, 45):  # guard wires
        t = math.radians(a + 22)
        tube([(.42 * math.cos(t), .46 + .42 * math.sin(t), .3), (.2 * math.cos(t), .46 + .2 * math.sin(t), .42), (-.2 * math.cos(t), .46 - .2 * math.sin(t), .42), (-.42 * math.cos(t), .46 - .42 * math.sin(t), .3)], .013, 'dark')
    tor(0, .46, .425, .16, .012, 'dark')
    for s in (-1, 1):  # yoke
        tube([(s * .44, .42, .2), (s * .47, .22, .2), (s * .3, .02, .2), (s * .08, -.04, .2)], .04, 'steel'), cyl(s * .45, .46, .2, .05, .06, 'brass', axis='x', bevel=.01)
    helix(0, -.24, -.02, .18, .15, .028, 4.5, 'copper'), cyl(0, -.13, .18, .125, .26, 'ink', axis='y', bevel=.01)
    wrap(-.82, -.3, .105, 'leather', z=.18, w=.08), lathe([(.13, 0), (.14, .02), (.12, .07), (.06, .1)], 'brass', y=-.93, z=.18, bevel=.01)
    flex([(.12, -.2, .22), (.3, -.32, .18), (.24, -.56, .16), (.36, -.76, .16), (.22, -.92, .16)], 'ink', .032), flex([(-.12, -.2, .22), (-.26, -.34, .2), (-.2, -.5, .2)], 'red', .026)
    box(.0, -.5, .295, .07, .13, .03, 'gun', bevel=.01), ball(0, -.48, .315, .024, 'gGreen', sub=3)
    for x, y, a in ((-.4, .06, 30), (.4, .06, -30)):
        tube([(x, y, .1), (x * 1.08, y - .1, .1)], .012, 'gVolt', r_end=.004)


@item('breakfast')
def _():
    # one long counter: thermos, hot plate and egg, then the arm that shoves the next plate out
    poly(rr(2.62, .8, .14), .08, .16, 'navyE', x=-.1, bevel=.04), poly(rr(2.5, .68, .1), .17, .04, 'porc', x=-.1, bevel=.014)
    seam(rr(2.42, .6, .08), .193, 'lemonE', .011, x=-.1)
    with at(-1.02, -.02, .1, rot=0, s=.42):
        REG['thermos']()
    tube([(-1.02, .34, .3), (-.86, .43, .32), (-.7, .32, .32), (-.68, .16, .3)], .04, 'copper'), lathe([(.055, 0), (.065, .02), (.04, .09)], 'copper', x=-.68, y=.17, z=.29, rot=180, bevel=.006)
    lathe([(.16, 0), (.17, .02), (.15, .16), (.13, .16), (.12, .05), (0, .04)], 'porc', x=-.66, y=-.12, z=.19, axis='z', seg=48), cyl(-.66, -.12, .33, .125, .012, 'soup', bevel=0), tube([(-.5, -.1, .27), (-.43, -.12, .28), (-.5, -.2, .27)], .024, 'porc')
    # hot plate
    poly(rr(.74, .66, .08), .21, .08, 'dark', x=0, bevel=.02), tor(0, 0, .252, .24, .016, 'gFlame'), tor(0, 0, .252, .15, .014, 'gFlame')
    egg(0, .02, .29, .7), wheel(.24, -.22, .27, .1, 6, 0, .04, pips=False)
    for k in (-.24, .0, .24):
        tube([(k - .02, .28, .25), (k + .02, .31, .25)], .02, 'brass')
    # bread in the slot, chain and sprockets
    slice_(.5, .1, .24, .32, .1, 0)
    gear(.52, -.24, .22, .13, 10, 'brass', .06, 0, 'steel'), gear(.72, -.22, .22, .1, 9, 'copper', .06, 14, 'steel')
    # pusher: cylinder, rod, and a bumper with a fork on it
    cyl(.86, .06, .27, .13, .42, 'steel', axis='x', bevel=.02)
    for x in (.7, 1.02):
        cyl(x, .06, .27, .15, .05, 'brass', axis='x', bevel=.012)
    cyl(1.17, .06, .27, .05, .26, 'chrome', axis='x', bevel=.008), poly(rr(.12, .56, .05), .27, .26, 'red', x=1.33, y=.06, bevel=.035), box(1.4, .06, .27, .04, .46, .18, 'rubber', bevel=.014)
    hose([(.78, .18, .32), (.7, .34, .3), (.4, .37, .26), (.3, .3, .24)], .028, 'copper', 'brass')
    # two horns over the hot plate, up and down
    horn(0, .37, 0, .26, .82), horn(0, -.37, 180, .26, .82)
    box(1.06, -.26, .2, .34, .16, .06, 'gun', bevel=.014)
    for i, m in enumerate(('gGreen', 'gVolt', 'gRed')):
        ball(.97 + i * .09, -.26, .235, .026, m, sub=3)
    screws([(-1.32, .3), (-1.32, -.3)], .195, .024, 'chrome')


@item('feedingmachine')
def _():
    # an arm on a pillar that reaches over and holds out a spoon: the empty corner is where the food goes
    poly(rr(.88, .5, .1), .08, .16, 'navyE', x=-.5, y=-.7, bevel=.04), box(-.5, -.87, .17, .7, .07, .03, 'lemonE', bevel=.01), chevrons(-.5, -.87, .187, .66, .06, 7, 'ink', d=.006)
    cyl(-.5, -.62, .22, .24, .12, 'steel', bevel=.025), tor(-.5, -.62, .28, .2, .02, 'copper')
    for s in (-1, 1):
        box(-.5 + s * .12, -.06, .26, .07, 1.0, .14, 'porc', bevel=.025), rivets([(-.5 + s * .12, y) for y in (-.4, -.1, .2)], .335, .02, 'brass')
    cyl(-.5, -.28, .27, .065, .44, 'gun', axis='y', bevel=.01), cyl(-.5, .08, .27, .035, .4, 'chrome', axis='y', bevel=.006)
    cyl(-.5, .5, .28, .27, .2, 'navyE', bevel=.03), tor(-.5, .5, .385, .21, .02, 'copper'), wheel(-.5, .5, .4, .17, 8, 12, .05)
    for s in (-1, 1):
        with at(-.5, .5, .24, rot=-2):
            box(.5, s * .11, 0, .8, .06, .13, 'porc', bevel=.022)
    cyl(-.06, .5, .24, .055, .5, 'copper', axis='x', bevel=.008), helix(.5, -.24, .2, .24, .075, .014, 9, 'copper', axis='x')
    cyl(.36, .48, .28, .17, .2, 'steel', bevel=.025), bolts([(.36, .48)], .39, .06, 'brass')
    # the mitt, and the spoon it holds out
    with at(.6, .52, .24, rot=-116, s=.92):
        fuse('twine', (.0, .1, .06, (.22, .24, .14)), (0, -.08, .05, (.17, .17, .13)), ([(-.12, .04, .1), (-.24, .14, .12), (-.2, .25, .13)], .08, .065), voxel=.02, amp=.015, freq=7)
        tube([(-.17, -.12, .15), (0, -.12, .2), (.17, -.12, .15)], .035, 'red', flat=.6), stitches([(-.12, .02), (-.1, .22), (.06, .28), (.15, .16)], .2, 'red', .05, .008)
    tube([(.52, .7, .34), (.7, .5, .4), (.82, .3, .36), (.82, .2, .33)], .034, 'chrome')
    with at(.82, .08, .3, rot=0):
        ball(0, 0, 0, (.115, .15, .05), 'chrome'), ball(0, .0, .035, (.09, .12, .035), 'steel'), ball(0, 0, .05, (.075, .1, .045), 'rice'), ball(.02, .03, .09, (.03, .03, .02), 'pepper', sub=3)
    flex([(-.74, -.6, .22), (-.88, -.2, .2), (-.86, .3, .22), (-.68, .56, .3)], 'red', .032), flex([(-.3, .7, .28), (-.05, .86, .26), (.24, .78, .28), (.34, .62, .32)], 'ink', .03)
    lens(-.5, .5, .43, .055, 'gVolt', 'brass'), zap((-.82, .78), (-.6, .72), .36, .012, 4, 4, .05), ball(-.3, -.7, .18, .034, 'gGreen', sub=3)
    lathe([(.09, 0), (.1, .02), (.07, .05), (.09, .065), (.07, .1)], 'porc', x=-.78, y=.76, z=.2, bevel=.005)


@item('stinkbomb')
def _():
    lathe([(.26, 0), (.31, .03), (.31, .07), (.295, .09), (.3, .12), (.3, .46), (.31, .49), (.31, .53), (.26, .55), (0, .55)], 'steel', y=-.44, z=.22, bevel=.008)
    label(0, -.2, .22, .305, .3, 'ferment', 86), label(0, -.03, .22, .31, .03, 'ink', 86), label(0, -.37, .22, .31, .03, 'ink', 86)
    # a fish skeleton for a trade mark
    tube([(-.12, -.2, .535), (.1, -.2, .54)], .012, 'pith', smooth=False), ball(.13, -.2, .53, (.045, .05, .016), 'pith', sub=3), ball(.14, -.185, .546, .01, 'ink', sub=2)
    for x, h in ((-.07, .045), (-.02, .06), (.03, .055)):
        tube([(x - .02, -.2 + h, .53), (x, -.2, .54), (x - .02, -.2 - h, .53)], .009, 'pith')
    poly([(-.12, -.2), (-.18, -.13), (-.18, -.27)], .525, .014, 'pith', bevel=.003)
    for x, y, r in ((-.2, -.3, .05), (.22, -.12, .04)):  # dents
        ball(x, y, .46, (r, r * 1.3, .02), 'gun', sub=3)
    fuse('ferment', (-.03, .13, .24, (.26, .1, .24)), ([(-.22, .1, .36), (-.25, -.02, .4), (-.24, -.12, .42)], .05, .04), ([(.12, .1, .44), (.13, .02, .5), (.12, -.03, .52)], .05, .045), (.14, .19, .3, .08), (-.16, .2, .3, .09), voxel=.018)
    for x, y, r in ((-.3, .24, .05), (.02, .25, .045), (.27, .2, .035), (.33, .3, .025), (-.37, .33, .03)):
        ball(x, y, .34, r, 'gGreen', sub=3)
    tube([(.03, .16, .44), (.1, .3, .44), (.02, .36, .44), (.07, .42, .44)], .022, 'red'), ball(.075, .435, .45, .03, 'gFlame', sub=3)
    for i in range(7):
        a = i * .9
        tube([(.075 + .03 * math.cos(a), .43 + .03 * math.sin(a), .46), (.075 + .062 * math.cos(a), .428 + .058 * math.sin(a), .46)], .008, 'gVolt', smooth=False)
    # the timer strapped to its side
    tor(0, -.2, .22, .32, .014, 'leatherD', axis='y'), gauge(.27, -.32, .4, .1, 'brass', a=-60)
    for x, y in ((-.42, .1), (-.4, -.1), (.42, .08)):
        tube([(x, y, .3), (x + .025, y + .08, .3), (x - .025, y + .15, .3), (x + .01, y + .22, .3)], .013, 'lime', r_end=.004)


@item('springrack')
def _():
    poly(rr(1.84, .42, .1), .1, .2, 'navyE', y=-.72, bevel=.045), box(0, -.72, .21, 1.6, .08, .03, 'lemonE', bevel=.01), chevrons(0, -.72, .227, 1.5, .07, 12, 'ink', d=.006)
    bolts([(s * .8, -.6) for s in (-1, 1)] + [(s * .8, -.84) for s in (-1, 1)], .21, .034, 'chrome')
    for x in (-.56, 0, .56):  # three springs under tension
        cyl(x, -.47, .24, .19, .08, 'steel', axis='y', bevel=.015), cyl(x, .2, .24, .19, .08, 'steel', axis='y', bevel=.015)
        cyl(x, -.13, .24, .06, .6, 'chrome', axis='y', bevel=.008), helix(x, -.43, .16, .24, .16, .038, 4.6, 'copper')
    # the pot lid it throws from, lying across them on a cradle
    poly([(-.9, .22), (.9, .22), (.84, .36), (-.84, .36)], .2, .22, 'gun', bevel=.04)
    lathe([(.86, 0), (.89, .02), (.89, .055), (.82, .075), (.62, .19), (.36, .27), (.13, .3), (.12, .31), (0, .31)], 'steel', y=.4, z=.16, seg=80), tor(0, .44, .16, .885, .026, 'chrome', axis='y')
    for x in (-.52, .52):
        rivets([(x, .47)], .82 - .2, .028, 'brass')
    lathe([(.07, 0), (.075, .03), (.13, .06), (.15, .1), (.12, .15), (0, .16)], 'red', y=.7, z=.18, soft=True), cyl(0, .7, .18, .1, .03, 'brass', axis='y', bevel=.008)
    label(0, .41, .16, .9, .05, 'red', 62)
    for s in (-1, 1):  # catches
        tube([(s * .82, -.5, .3), (s * .87, -.1, .32), (s * .82, .3, .34)], .035, 'steel'), cyl(s * .84, -.5, .3, .06, .08, 'brass', bevel=.012), ball(s * .82, .32, .36, .05, 'red', sub=3)
        zap((s * .28, -.38), (s * .28, .1), .3, .013, 4 + s, 6, .06)
    lens(0, -.72, .24, .085, 'gVolt', 'brass', 0)


# ------------------------------------------------------------------ potatoes
def spudslice(x, y, z, r, rot=0, seed=0, face='potato', edge='spud'):
    out = soft([(r * (1 + .06 * math.sin(3 * a + seed)) * math.cos(a), r * .86 * (1 + .05 * math.cos(2 * a + seed)) * math.sin(a)) for a in [math.tau * i / 9 for i in range(9)]], 5)
    with at(x, y, z, rot=rot):
        poly(out, 0, .12, edge, bevel=.03), poly([(p * .93, q * .93) for p, q in out], .062, .02, face, bevel=.008)
        with merged():
            for k in (.62, .3):  # starch rings
                tube([(p * k, q * k, .074) for p, q in out[::3]], .006, 'crumb', closed=True)


@item('potatoslice')
def _():
    spudslice(0, -.04, .08, .455, 12, 1)
    rnd = random.Random(4)
    for i in range(7):  # eyes in the skin
        a = i * .9 + .3
        ball(.44 * math.cos(a), -.04 + .385 * math.sin(a), .1, .028, 'crustD', sub=2)
    for s, m in ((-1, 'copper'), (1, 'foil')):
        pole(s * .17, -.14, -s * 14, m, .34, .042, .17), tor(s * .17, -.13, .155, .06, .012, 'spud')
    flex([(-.245, .12, .32), (-.38, .2, .3), (-.3, .36, .26), (-.1, .36, .26)], 'red', .022), flex([(.245, .12, .32), (.38, .2, .3), (.3, .36, .26), (.1, .36, .26)], 'ink', .022)
    lathe([(.07, 0), (.075, .015), (.06, .05), (.05, .06)], 'brass', y=.27, z=.27, bevel=.006), ball(0, .38, .28, (.085, .095, .085), 'gVolt'), ball(0, .38, .34, (.045, .05, .04), 'gWhite', sub=3)
    zap((-.19, .02), (.19, .02), .3, .013, 7, 6, .05)
    for x, y in ((-.02, -.3), (.1, -.22), (-.16, -.28)):
        ball(x, y, .155, (.03, .022, .01), 'gWhite', sub=2)


def crisp(x, y, z, r, rot=0, seed=0, m='crisp', bend=.12):
    """A ridged potato crisp, curved like a saddle."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    n, k, rows = 9, 60, []
    for i in range(n + 1):
        ring = []
        for j in range(k):
            a, q = math.tau * j / k, i / n * (1 + .045 * math.sin(5 * math.tau * j / k + seed) + .03 * math.sin(9 * math.tau * j / k))
            u, v = q * math.cos(a), q * .84 * math.sin(a)
            ring.append(bm.verts.new((r * u, r * v, r * bend * 2.6 * (u * u - v * v * .8) + .013 * math.sin(u * 31))))
        rows.append(ring)
    for A, B in zip(rows, rows[1:]):
        for j in range(k):
            bm.faces.new((A[j], B[j], B[(j + 1) % k], A[(j + 1) % k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    with at(x, y, z, rot=rot):
        ob = _emit(bm, m, Matrix.Identity(4), name='crisp')
        s = ob.modifiers.new('thick', 'SOLIDIFY')
        s.thickness, s.offset = .03, 0
        rim = [(r * q * math.cos(a), r * .84 * q * math.sin(a)) for a in [math.tau * j / 40 for j in range(40)] for q in [1 + .045 * math.sin(5 * a + seed) + .03 * math.sin(9 * a)]]
        tube([(px, py, r * bend * 2.6 * ((px / r) ** 2 - (py / r) ** 2 * .8) + .013 * math.sin(px / r * 31)) for px, py in rim], .019, 'crispD' if m == 'crisp' else 'crust', closed=True, smooth=False)
        with merged():
            for _i in range(16):  # salt
                a, q = rnd.uniform(0, math.tau), r * math.sqrt(rnd.random()) * .85
                u, v = q * math.cos(a) / r, q * .84 * math.sin(a) / r
                rock(r * u, r * v, r * bend * 2.6 * (u * u - v * v * .8) + .03, .013, 'white', jitter=.2, sub=1)


@item('potatocrisp')
def _():
    crisp(-.14, .13, .12, .31, 24, 1, 'crispD'), crisp(.16, .1, .2, .3, -32, 4), crisp(-.0, -.13, .31, .37, 8, 7)
    for x, y, r in ((.32, -.32, .06), (-.36, -.3, .05), (.39, -.18, .035), (-.4, -.12, .03), (-.02, .42, .04)):
        poly(soft([(-r, -r * .5), (r * .3, -r * .8), (r, .1 * r), (0, r * .8)], 3), .1, .035, 'crisp', x=x, y=y, rot=x * 300, bevel=.008)
    zap((-.38, .24), (-.12, -.02), .47, .015, 5, 6, .08, True), zap((.1, .06), (.4, .3), .47, .015, 9, 6, .08, True)
    ball(-.02, -.12, .4, (.05, .035, .02), 'gVolt', sub=3)


@item('electricpeaches')
def _():
    with dyed(pAmber='feltN', pRed='zest', salmon='leafD'):
        REG['peaches']()
    gem(-.02, .5, .4, .3, 3, 7, 170), gem(.3, -.5, .44, .2, 8, 4, 120, -60), gem(-.3, -.62, .42, .17, 5, 4, 120, 70)
    zap((-.18, .74), (-.42, .56), .5, .013, 2, 5, .06), zap((.16, .78), (.42, .6), .5, .013, 5, 5, .06), zap((-.38, -.1), (-.36, -.46), .56, .012, 9, 5, .05)
    for s in (-1, 1):
        tube([(s * .41, .3, .24), (s * .44, -.1, .24), (s * .41, -.5, .24)], .022, 'copper'), ball(s * .41, .3, .26, .035, 'brass', sub=3)


# ------------------------------------------------------------------ worn
POWERED = dict(leatherD='navyE', redD='porc', pepper='lemonE', peach='gVolt', cream='brass', bone='copper', gAmber='gVolt')


@item('poweredshell')
def _():
    with dyed(**POWERED):
        REG['carapace']()
    # the crystal set into the collar, and what it feeds
    cyl(0, .95, .6, .27, .1, 'navyE', bevel=.03), tor(0, .95, .66, .25, .026, 'copper')
    for i in range(6):
        with at(0, .95, .67, rot=60 * i + 30):
            poly([(-.035, .17), (.035, .17), (.05, .27), (-.05, .27)], 0, .05, 'copper', bevel=.01)
    cut_gem(0, .95, .66, .185)
    for s in (-1, 1):  # current down both flanks, from cell to cell
        tube([(s * .22, .84, .62), (s * .4, .5, .47), (s * .43, .1, .44), (s * .38, -.4, .38), (s * .22, -.86, .3)], .034, 'ink'), tube([(s * .22, .84, .655), (s * .4, .5, .505), (s * .43, .1, .475), (s * .38, -.4, .415), (s * .22, -.86, .335)], .011, 'gVolt')
        for y, z in ((.32, .47), (-.16, .42)):
            cyl(s * .43, y, z, .12, .08, 'navyE', bevel=.02), wheel(s * .43, y, z + .05, .1, 7, 9, .03, pips=False)
        gem(s * .72, 1.02, .42, .2, 5 + s, 4, 90, -s * 22)
    zap((-.1, .62), (.06, .24), .53, .014, 3, 6, .06), zap((.1, .1), (-.04, -.3), .5, .013, 8, 6, .06)


@item('wiredcolander')
def _():
    with dyed(red='navyE', gAmber='gVolt', leather='ink'):
        REG['colander']()
    # plugged in, one lead for every few holes
    ends = ((-.52, .2), (-.42, .33), (-.24, .42), (.24, .42), (.42, .33), (.52, .2))
    for i, ((x, y), m) in enumerate(zip(ends, ('red', 'gVolt', 'ink', 'navyE', 'lemonE', 'red'))):
        s = -1 if x < 0 else 1
        cyl(x * .98, y - .08, .72 - abs(x) * .42, .045, .05, 'copper', bevel=.01)
        tube([(x * .98, y - .08, .76 - abs(x) * .42), (x * 1.28, y + .02 + .03 * (i % 2), .74 - abs(x) * .3), (s * (.7 + .07 * (i % 3)), .0 + .05 * (i % 2), .5), (s * .66, -.16, .6)], .023, m)
    cyl(0, .13, .66, .2, .08, 'navyE', bevel=.025), tor(0, .13, .71, .18, .02, 'copper'), cut_gem(0, .13, .7, .15)
    for s in (-1, 1):  # valves at the temples
        with at(s * .69, -.1, .5, rot=-s * 26):
            cyl(0, 0, 0, .085, .1, 'dark', axis='y', bevel=.015), lathe([(.07, 0), (.075, .03), (.06, .14), (0, .18)], 'gVolt', y=.04, soft=True), tor(0, .06, 0, .078, .01, 'copper', axis='y')
    zap((-.62, .16), (-.16, .22), .76, .012, 4, 6, .05), zap((.62, .16), (.16, .22), .76, .012, 9, 6, .05)


@item('arcboots')
def _():
    with dyed(dark='navyE', steel='porc', red='lemonE', gCyan='gVolt', leather='ink', chrome='copper'):
        REG['boots']()
    for x in (-.5, .42):
        with at(x, 0):
            cyl(-.07, .14, .43, .115, .06, 'copper', bevel=.015), cut_gem(-.07, .14, .455, .085)
            for i in range(3):
                zap((-.24 + .22 * i, -.4), (-.2 + .24 * i, -.47), .47, .009, i, 3, .02)
            for dx, dy, a in ((-.22, .28, 30), (.2, .02, -40)):
                gem(dx, dy, .4, .1, 3, 3, 70, a)
    zap((-.1, .1), (.1, .16), .42, .016, 4, 5, .06, True), zap((-.06, -.14), (.12, -.1), .42, .013, 9, 5, .05)


# ------------------------------------------------------------------ critters
def spudling():
    """A dumpling of potato dough, crowned with crisps."""
    bun('potato', eyes='ink', blush='salmon', drip=None)
    for i, (x, y, r, a, m) in enumerate(((-.36, .46, .3, 40, 'crispD'), (.36, .46, .3, -40, 'crispD'), (0, .56, .34, 0, 'crisp'))):
        with at(0, 0, 0):
            crisp(x, y, .46 + .05 * i, r, a, i, m, .1)
    drips(0, .3, .56, .7, [(-.26, .1), (-.02, .16), (.24, .08)], 'pulp', .055)
    for s in (-1, 1):  # a pin in each cheek
        with at(s * .72, .02, .3, rot=-s * 72):
            cyl(0, .06, 0, .045, .2, 'copper' if s < 0 else 'foil', axis='y', bevel=.008), cyl(0, .16, 0, .075, .05, 'copper' if s < 0 else 'foil', axis='y', bevel=.012)


@item('potatodumpling')
def _():
    spudling()
    zap((-.86, .1), (-.6, .42), .5, .02, 3, 6, .08, True), zap((.86, .1), (.6, .42), .5, .02, 8, 6, .08, True)
    for x, y in ((-.5, -.5), (-.3, -.6), (.1, -.62), (.46, -.52), (.62, -.34), (-.68, -.3)):
        ball(x, y, .36 - .1 * abs(x), (.045, .032, .02), 'spud', rot=x * 90, sub=3)


@item('sparkling')
def _():
    with dyed(leafD='feltN', lime='gVolt', suede='copper', woodD='navyE'):
        basket('lemonE', 'copper', 'navyE')
    family(spudling)
    with merged():  # bubbles
        rnd = random.Random(6)
        for i in range(34):
            a, k = rnd.uniform(0, math.tau), rnd.uniform(.12, .82)
            ball(k * math.cos(a), k * math.sin(a), .5 + rnd.uniform(-.05, .12), rnd.uniform(.012, .026), 'gVolt', sub=2)
    cyl(0, 0, .5, .19, .07, 'copper', bevel=.02), tor(0, 0, .54, .17, .02, 'brass'), cut_gem(0, 0, .54, .14)
    for i in range(4):
        a = math.radians(i * 90)
        zap((.18 * math.cos(a), .18 * math.sin(a)), (.8 * math.cos(a), .8 * math.sin(a)), .6, .014, i, 8, .06)
    for i in range(8):  # terminals round the rim
        a = math.radians(22.5 + i * 45)
        cyl(.9 * math.cos(a), .9 * math.sin(a), .3, .045, .06, 'porc', bevel=.01), ball(.9 * math.cos(a), .9 * math.sin(a), .345, .026, 'gVolt', sub=3)


@item('clockmoth')
def _():
    for s in (-1, 1):  # wings of enamel, a gear train in each
        with at(s * .1, .02, .1, s=(s, 1, 1)):
            for z, pts, m in ((0, [(0, .1), (.3, .42), (.68, .46), (.85, .3), (.78, .06), (.5, -.04), (.1, -.06)], 'navyE'), (.02, [(.02, -.02), (.42, .0), (.68, -.12), (.72, -.32), (.52, -.44), (.26, -.36), (.06, -.18)], 'porc')):
                poly(soft(pts, 5), z, .05, m, bevel=.016), tube([(x, y, z + .02) for x, y in soft(pts, 5)], .018, 'brass', closed=True, smooth=False)
            for x, y, r, n, m, z in ((.56, .24, .19, 14, 'brass', .06), (.3, .16, .12, 10, 'copper', .08), (.72, .06, .08, 8, 'steel', .08), (.47, -.24, .13, 11, 'copper', .08), (.62, -.17, .075, 8, 'brass', .1)):
                gear(x, y, z, r, n, m, .035, x * 90, 'gun', 4 if r > .15 else 0)
            for a, b in (((.05, .06), (.66, .4)), ((.05, .02), (.74, .16)), ((.06, -.08), (.56, -.4))):
                tube([(*a, .04), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .03, .055), (*b, .04)], .013, 'gVolt', r_end=.005)
    # a pumping heart for a body
    fuse('fleshD', (0, .1, .22, (.13, .14, .13)), (0, -.12, .2, (.11, .2, .12)), voxel=.016, amp=.03, freq=9)
    for y in (-.04, -.15, -.26):
        tor(0, y, .2, .115 - abs(y + .1) * .12, .02, 'brass', axis='y')
    ball(0, .27, .24, (.1, .09, .09), 'furBrown'), cut_gem(0, .11, .33, .05, 'jam')
    for s in (-1, 1):
        ball(s * .055, .3, .31, .042, 'gRed', sub=3)
        tube([(s * .03, .34, .28), (s * .1, .44, .28), (s * .2, .46, .26)], .012, 'copper'), ball(s * .2, .46, .26, .02, 'gVolt', sub=3)
        tube([(s * .08, .02, .26), (s * .17, .06, .22), (s * .16, .16, .2)], .02, 'jam')
    cone(0, -.36, .19, .05, .12, 'chrome', rot=180, seg=12)
    with at(0, -.1, .34):  # key in its back
        cyl(0, 0, 0, .025, .1, 'steel', bevel=.005), poly(soft([(-.03, 0), (-.1, .05), (-.1, -.05)], 3), .05, .025, 'brass', bevel=.006), poly(soft([(.03, 0), (.1, -.05), (.1, .05)], 3), .05, .025, 'brass', bevel=.006), ball(0, 0, .05, .028, 'brass', sub=3)


@item('scrounger')
def _():
    # tracks
    for s in (-1, 1):
        poly(rr(.42, 1.0, .19), .14, .24, 'rubber', x=s * .56, y=-.42, bevel=.04)
        with merged():
            for i in range(8):
                box(s * .56, -.86 + i * .126, .265, .4, .05, .03, 'dark', bevel=.008)
        poly(rr(.2, .82, .09), .28, .06, 'navyE', x=s * .56, y=-.42, bevel=.02), bolts([(s * .56, -.7), (s * .56, -.42), (s * .56, -.14)], .315, .04, 'brass')
    # a dustbin for a body, lid on its back, fuse wire round its waist
    lathe([(.34, 0), (.4, .03), (.44, .72), (.47, .74), (.47, .8), (.4, .82), (0, .82)], 'steel', y=-.84, z=.3, seg=64)
    with merged():
        for i in range(11):
            a = math.radians(-75 + i * 15)
            tube([(.375 * math.sin(a), -.78, .3 + .375 * math.cos(a)), (.435 * math.sin(a), -.16, .3 + .435 * math.cos(a))], .016, 'gun', smooth=False)
    helix(0, -.66, -.5, .3, .42, .026, 3, 'red'), poly(rr(.42, .26, .04), .72, .05, 'lemonE', y=-.3, bevel=.014), text(0, -.3, .75, '07', .2, 'ink')
    box(0, -.56, .74, .24, .14, .05, 'navyE', bevel=.014), ball(-.06, -.56, .775, .026, 'gGreen', sub=3), ball(.05, -.56, .775, .026, 'gRed', sub=3)
    # its haul sticks out of the top
    for x, y, r, m, a in ((-.3, .08, .15, 'brass', 10), (.3, .1, .13, 'copper', 0)):
        gear(x, y, .24, r, 10, m, .06, a, 'gun')
    femur(.12, -.02, .3, .34, .05, .22), tube([(-.12, -.04, .22), (-.26, .28, .22), (-.18, .36, .22)], .03, 'steel')
    # head: the magnet with one eye
    with at(0, .36, .36):
        tube([(-.22, .4, 0), (-.27, .12, 0), (-.16, -.1, 0), (0, -.16, 0), (.16, -.1, 0), (.27, .12, 0), (.22, .4, 0)], .105, 'red')
        for s in (-1, 1):
            cyl(s * .22, .42, 0, .115, .15, 'chrome', axis='y', bevel=.015), zap((s * .16, .5), (s * .02, .5), .04, .012, 3 + s, 4, .04)
        cyl(0, -.02, .1, .2, .14, 'navyE', bevel=.03), eye(0, -.02, .2, .13, 'gVolt', 'porc', (.1, .1), 'navyE'), tor(0, -.02, .18, .165, .024, 'brass')
    cyl(0, .06, .32, .09, .16, 'dark', axis='y', bevel=.02)
    # one claw up, one lamp
    hose([(-.4, -.24, .32), (-.68, -.02, .34), (-.74, .3, .36)], .055, 'copper', 'brass')
    with at(-.74, .36, .36, rot=8):
        cyl(0, 0, 0, .1, .1, 'gun', axis='y', bevel=.02)
        for k in (-1, 1):
            tube([(k * .05, .04, 0), (k * .16, .16, .02), (k * .13, .32, .03), (k * .03, .4, .03)], .038, 'steel', r_end=.018)
        tor(0, .3, .05, .07, .022, 'brass')
    hose([(.4, -.24, .32), (.66, -.06, .34), (.72, .2, .36)], .055, 'copper', 'brass'), lens(.72, .36, .38, .13, 'gVolt', 'lemonE', 4)
    tube([(.72, .52, .36), (.8, .74, .36)], .014, 'steel'), ball(.81, .78, .36, .045, 'red', sub=3)


@item('thundercock')
def _():
    # it faces right, where the lightning goes. A coil and a plug for a tail
    with dyed(mochi='porc', pepper='lemonE', syrup='navyE', redD='navyE', plum='zest', leaf='copper', leafD='ink', gRed='gVolt', gAmber='gVolt', gFlame='gVolt', gWhite='gWhite', bone='copper'):
        with at(.34, 0, .06, s=(-1.02, 1.02, 1.02)):
            REG['cockatrice']()
    for i, a in enumerate((60, 84, 108)):  # bolts for tail feathers
        with at(-.4, -.1, .1 + .03 * i, rot=a):
            poly([(-.09, .1), (.05, .1), (.01, .44), (.14, .42), (-.04, 1.02), (.0, .6), (-.13, .62)], 0, .06, 'lemonE' if i % 2 else 'zest', bevel=.014), tube([(-.02, .16, .04), (-.05, .52, .04), (.05, .52, .04), (-.02, .86, .04)], .012, 'gVolt', smooth=False)
    hose([(-.62, -.58, .28), (-1.0, -.78, .26), (-1.28, -.6, .26)], .07, 'copper', 'brass')
    with at(-1.3, -.55, .28, rot=20):
        cyl(0, .06, 0, .1, .14, 'porc', axis='y', bevel=.02)
        for s in (-1, 1):
            box(s * .045, .18, 0, .03, .12, .05, 'copper', bevel=.004)
    # two lemons strapped to its back
    for x, y, r in ((-.32, .16, .15), (-.1, .26, .13)):
        cyl(x, y, .58, r * 1.08, .07, 'navyE', bevel=.02), wheel(x, y, .63, r, 7, x * 200, .04, pips=False)
    tube([(-.32, .02, .6), (-.1, -.06, .62), (.16, .1, .6)], .024, 'red')
    # breath
    for a, b, k in (((1.16, .42), (1.44, .62), 3), ((1.18, .38), (1.46, .3), 5), ((1.14, .34), (1.42, .0), 8)):
        zap(a, b, .5, .024, k, 5, .07, True)
    ball(1.14, .39, .5, .05, 'gWhite', sub=3)


@item('autochef')
def _():
    # legs and arc boots
    for s in (-1, 1):
        cyl(s * .42, -.84, .3, .15, .36, 'navyE', axis='y', bevel=.03), tor(s * .42, -.8, .3, .155, .022, 'copper', axis='y'), tor(s * .42, -.9, .3, .155, .022, 'copper', axis='y')
        with at(s * .46, -1.16, .02, s=(s * .86, .86, .9)):
            poly(soft([(-.3, -.32), (.4, -.32), (.46, -.18), (.32, .0), (.14, .08), (.12, .3), (-.28, .3), (-.32, .1)], 5), .2, .4, 'navyE', bevel=.07), poly(soft([(.12, -.32), (.42, -.32), (.46, -.18), (.32, -.05), (.16, -.05)], 4), .24, .42, 'porc', bevel=.05)
            box(.05, -.36, .2, .8, .09, .44, 'lemonE', bevel=.025), box(-.08, .13, .41, .34, .06, .04, 'copper', bevel=.012), cut_gem(-.08, -.08, .4, .09)
    # body: the powered carapace, with an oven in its belly
    fuse('navyE', (0, .06, .26, (.66, .6, .26)), (0, -.5, .26, (.5, .26, .24)), voxel=.03)
    for i, (y, w, z) in enumerate(((-.56, .5, .44), (-.36, .58, .48))):
        poly(soft([(-w, .12), (0, .17), (w, .12), (w * .86, -.1), (0, -.16), (-w * .86, -.1)], 4), z, .1, 'porc' if i % 2 else 'lemonE', y=y, bevel=.03)
    poly(soft([(-.7, .44), (-.3, .56), (.3, .56), (.7, .44), (.66, -.06), (.42, -.22), (-.42, -.22), (-.66, -.06)], 4), .52, .14, 'porc', bevel=.05)
    poly(rr(.74, .46, .1), .6, .08, 'dark', y=.12, bevel=.025), poly(rr(.6, .33, .07), .635, .03, 'gFlame', y=.12, bevel=.008)
    for x in (-.2, -.07, .07, .2):
        tube([(x, -.04, .66), (x, .28, .66)], .014, 'dark', smooth=False)
    tube([(-.3, .4, .66), (-.24, .43, .7), (.24, .43, .7), (.3, .4, .66)], .026, 'copper'), gauge(.52, .3, .6, .085, 'brass', a=20), cyl(-.52, .3, .61, .075, .05, 'red', bevel=.012)
    flame(-.12, .0, .22, .66), flame(.1, .0, .26, .66)
    # head: the wired colander
    cyl(0, .66, .3, .2, .2, 'dark', axis='y', bevel=.03)
    with at(0, .92, .14, s=.6):
        REG['wiredcolander']()
    poly(soft([(-.34, -.14), (.34, -.14), (.3, .08), (-.3, .08)], 3), .42, .3, 'navyE', y=.8, bevel=.05)
    for s in (-1, 1):
        ball(s * .13, .78, .6, (.07, .045, .03), 'gVolt', sub=3)
        # shoulders
        ball(s * .82, .4, .34, (.27, .25, .25), 'lemonE'), tor(s * .82, .4, .34, .25, .026, 'copper', axis='x'), wheel(s * .84, .42, .57, .13, 7, 0, .04, pips=False)
    # the thunder cleaver raised on the left, a ladle on the right
    fuse('navyE', ([(-.94, .3, .34), (-1.12, .06, .38), (-1.14, -.08, .42)], .13, .12), voxel=.024), cyl(-1.13, -.08, .42, .15, .12, 'copper', axis='y', bevel=.02)
    with at(-1.14, -.02, .5, rot=6):
        cyl(0, -.12, .0, .055, .56, 'leatherD', axis='y', bevel=.012), ball(0, -.42, 0, .075, 'brass')
        poly([(-.24, .2), (.2, .2), (.26, .5), (.22, 1.22), (-.26, 1.3)], .02, .07, 'steel', bevel=.012), poly([(-.3, .24), (-.24, .2), (-.26, 1.3), (-.33, 1.2)], .02, .04, 'chrome', bevel=.008)
        tube([(.08, .3, .07), (-.06, .62, .07), (.1, .66, .07), (-.04, 1.1, .07)], .028, 'gVolt', smooth=False), box(0, .18, .02, .4, .07, .12, 'brass', bevel=.016), bolts([(.14, .3), (.14, 1.1)], .06, .03, 'brass')
        fuse('porc', (0, -.1, .06, (.13, .13, .1)), *[([(-.1, -.18 + .07 * k, .1), (.02, -.18 + .07 * k, .15), (.1, -.18 + .07 * k, .08)], .036) for k in range(4)], voxel=.014)
    fuse('navyE', ([(.94, .3, .34), (1.14, .02, .38), (1.12, -.24, .42)], .13, .12), voxel=.024), cyl(1.12, -.2, .42, .15, .12, 'copper', axis='y', bevel=.02)
    with at(1.14, -.34, .5, rot=-4):
        cyl(0, -.1, 0, .04, 1.3, 'steel', axis='y', bevel=.008), cyl(0, .1, 0, .055, .3, 'wood', axis='y', bevel=.01)
        lathe([(0, 0), (.14, .02), (.23, .1), (.25, .2), (.22, .2), (.12, .07), (0, .06)], 'chrome', y=-.84, z=-.06, axis='z', soft=False), cyl(0, -.84, .1, .21, .02, 'soup', bevel=.004), ball(-.06, -.8, .12, (.05, .04, .03), 'pepper', sub=3), ball(.08, -.88, .12, (.045, .04, .03), 'leaf', sub=3)
        fuse('porc', (0, .04, .06, (.13, .13, .1)), *[([(-.1, -.06 + .07 * k, .1), (.02, -.06 + .07 * k, .15), (.1, -.06 + .07 * k, .08)], .036) for k in range(4)], voxel=.014)
    zap((-1.4, .9), (-1.2, 1.38), .6, .018, 3, 6, .07, True), zap((-.6, .72), (-.42, 1.02), .6, .015, 7, 5, .06), zap((.6, .72), (.42, 1.02), .6, .015, 9, 5, .06)


# ------------------------------------------------------------------ stock cubes
def foil(r, z=.09, seed=0, m='foil'):
    """A wrapper folded open under a cube."""
    rnd = random.Random(seed)
    pts = []
    for i in range(4):
        a = math.radians(45 + 90 * i)
        for da, k in ((-34, .72), (-14, .88), (0, 1.12), (14, .9), (30, .7)):
            t = a + math.radians(da + rnd.uniform(-4, 4))
            pts.append((r * k * math.cos(t), r * k * math.sin(t)))
    poly(pts, z, .025, m, bevel=.008)
    with merged():
        for i in range(26):  # creases
            t, k = math.radians(45 + 90 * (i % 4) + rnd.uniform(-22, 22)), rnd.uniform(.5, .66)
            tube([(r * k * math.cos(t), r * k * math.sin(t), z + .01), (r * (k + .1) * math.cos(t + .05), r * (k + .1) * math.sin(t + .05), z + .018), (r * (k + .2) * math.cos(t + .02), r * (k + .2) * math.sin(t + .02), z + .01)], .006, m)


def cube(m, crumb_, paper, mark, seed=0, size=.46):
    """A pressed cube standing on its open wrapper, seen from above one corner."""
    foil(.43, .06, seed)
    poly([(px * .7, py * .7) for px, py in circ(.4, n=4, start=math.pi / 2)], .075, .02, paper, bevel=.004, rot=45)
    with at(0, -.03, .34, rx=-50):
        with at(rot=45):
            ob = box(0, 0, 0, size, size, size, m, bevel=.04)
            with merged():  # herbs and salt pressed into the faces
                rnd = random.Random(seed + 1)
                for i in range(44):
                    f, u, v = i % 3, rnd.uniform(-.42, .42) * size, rnd.uniform(-.42, .42) * size
                    p = ((u, v, size / 2), (-size / 2, u, v), (u, -size / 2, v))[f]
                    rock(*p, rnd.uniform(.009, .02), crumb_[i % len(crumb_)], jitter=.2, sub=1)
        with at(0, -.01, size / 2 + .012, s=1.4):
            mark()
    for i in range(6):  # crumbs that fell off
        a = seed + i * 1.1
        rock(.36 * math.cos(a), -.05 + .34 * math.sin(a), .1, .02 + .008 * (i % 3), m, jitter=.2, sub=1)
    # an arrow on a cocktail stick points up: that is the way it pushes
    tube([(0, .1, .5), (0, .36, .42)], .014, 'wood', smooth=False)
    poly([(-.085, 0), (.085, 0), (0, .13)], .42, .035, 'gVolt', y=.34, bevel=.01)


@item('beefcube')
def _():
    def mark():
        ball(0, -.02, 0, (.075, .085, .03), 'pith'), ball(0, -.09, .01, (.05, .035, .025), 'fleshL', sub=3)
        for s in (-1, 1):
            tube([(s * .05, .04, 0), (s * .14, .07, .01), (s * .16, .15, .01)], .022, 'pith', r_end=.006), ball(s * .03, .0, .03, .012, 'ink', sub=2)
    cube('cubeB', ('leafD', 'crumb', 'crust'), 'pRed', mark, 1)


@item('fishcube')
def _():
    def mark():
        poly(soft([(-.15, 0), (-.04, .07), (.08, .03), (.16, .08), (.14, 0), (.16, -.08), (.08, -.03), (-.04, -.07)], 3), .005, .03, 'navyE', bevel=.008), ball(-.08, .015, .03, .013, 'white', sub=2)
        for x in (-.02, .03):
            tube([(x, .04, .024), (x + .015, 0, .028), (x, -.04, .024)], .006, 'foil')
    cube('cubeF', ('leaf', 'white', 'nori'), 'feltN', mark, 2)


@item('goldcube')
def _():
    def mark():
        with at(rot=-38):
            fuse('roast', (0, .05, .005, (.075, .09, .035)), (0, -.03, .005, (.035, .05, .025)), voxel=.01), femur(0, -.17, 0, -.05, .021, .012)
    cube('cubeG', ('leaf', 'white', 'gold'), 'pButter', mark, 3)


@item('vegcube')
def _():
    def mark():
        with at(0, -.04, 0, rot=26):
            cone(0, -.03, .01, .05, .2, 'skinO', rot=180, seg=20)
            for a in (-26, 0, 26):
                veg(.0, .06, .015, .28, a, 'leaf')
        for x, y in ((-.12, .04), (-.09, .1), (.12, -.05)):
            ball(x, y, .008, .03, 'lime', sub=3)
    cube('cubeV', ('leaf', 'lime', 'pepper', 'white'), 'leafD', mark, 4)


@item('cubeblock')
def _():
    # four stocks pressed into one block, scored across, tied with string and half out of its foil
    foil(.92, .06, 5), poly(rr(1.64, 1.64, .06), .1, .05, 'pCream', bevel=.01, rot=3)
    with at(rot=-3):
        for sx, sy, m, bits, k in ((-1, 1, 'cubeB', ('leafD', 'crumb'), 0), (1, 1, 'cubeF', ('leaf', 'white', 'nori'), 1), (-1, -1, 'cubeG', ('leaf', 'white', 'gold'), 2), (1, -1, 'cubeV', ('lime', 'pepper', 'white'), 3)):
            x, y = sx * .365, sy * .365
            box(x, y, .32, .7, .7, .42, m, bevel=.055), poly(rr(.5, .5, .06), .545, .02, m, x=x, y=y, bevel=.008)
            with merged():
                rnd = random.Random(k)
                for i in range(34):
                    rock(x + rnd.uniform(-.3, .3), y + rnd.uniform(-.3, .3), .55, rnd.uniform(.01, .024), bits[i % len(bits)], jitter=.2, sub=1)
        box(0, 0, .3, .05, 1.36, .3, 'crustD', bevel=0), box(0, 0, .3, 1.36, .05, .3, 'crustD', bevel=0)
        with at(-.37, .38, .56):
            ball(0, -.02, 0, (.1, .12, .035), 'pith'), ball(0, -.12, .012, (.07, .045, .028), 'fleshL', sub=3)
            for s in (-1, 1):
                tube([(s * .07, .05, 0), (s * .19, .09, .01), (s * .22, .2, .01)], .03, 'pith', r_end=.008), ball(s * .042, .01, .035, .016, 'ink', sub=2)
        with at(.37, .38, .56, s=1.4):
            poly(soft([(-.15, 0), (-.04, .07), (.08, .03), (.16, .08), (.14, 0), (.16, -.08), (.08, -.03), (-.04, -.07)], 3), .005, .03, 'navyE', bevel=.008), ball(-.08, .015, .03, .013, 'white', sub=2)
        with at(-.37, -.38, .56, rot=-38, s=1.35):
            fuse('roast', (0, .05, .005, (.075, .09, .035)), (0, -.03, .005, (.035, .05, .025)), voxel=.01), femur(0, -.15, 0, -.05, .016, .01)
        with at(.37, -.41, .56, rot=26, s=1.4):
            cone(0, -.03, .01, .05, .2, 'skinO', rot=180, seg=20)
            for a in (-26, 0, 26):
                veg(.0, .06, .015, .28, a, 'leaf')
        for a in (0, 90):  # string, crossed and knotted
            with at(rot=a):
                tube([(0, -.8, .16), (0, -.74, .5), (0, -.3, .59), (0, .3, .59), (0, .74, .5), (0, .8, .16)], .024, 'twineR')
        tube([(0, 0, .62), (-.16, .1, .64), (-.2, -.02, .62), (0, 0, .63), (.17, .1, .64), (.2, -.03, .62), (0, 0, .62)], .022, 'twineR'), ball(0, 0, .63, .045, 'twineR', sub=3)
        tube([(0, 0, .62), (-.08, -.14, .61), (-.05, -.24, .6)], .02, 'twineR'), tube([(0, 0, .62), (.09, -.13, .61), (.13, -.22, .6)], .02, 'twineR')


# ------------------------------------------------------------------ cores
@item('testkitchen')
def _():
    poly(rr(2.84, .3, .08), .1, .18, 'woodD', y=-.32, bevel=.03), box(0, -.32, .2, 2.6, .05, .02, 'brass', bevel=.006)
    for x in (-1.36, 1.36):
        cyl(x, .04, .16, .04, .78, 'steel', axis='y', bevel=.008), ball(x, .44, .16, .055, 'brass', sub=3)
    cyl(0, .2, .13, .022, 2.72, 'steel', axis='x', bevel=.004)
    # five vessels, each feeds the next
    for i, (x, m, glow) in enumerate(((-1.08, 'soup', 'gFlame'), (-.54, 'ferment', 'gGreen'), (0, 'lime', 'gGreen'), (.54, 'jam', 'gRed'), (1.08, 'pulp', 'gVolt'))):
        r = .2 if i % 2 else .225
        vessel([(r * .5, 0), (r * .95, .06), (r, .18), (r * .92, .3), (r * .5, .42), (.07, .47), (.07, .58), (.085, .6)] if i % 2 == 0 else [(r * .8, 0), (r, .04), (r, .36), (r * .5, .44), (.07, .47), (.07, .58), (.085, .6)], x, -.22, .24, m, .62)
        tor(x, .24, .24, .08, .018, 'brass', axis='y'), cyl(x, .36, .24, .062, .08, 'rubber', axis='y', bevel=.012)
        for k, (dx, dy) in enumerate(((-.06, -.08), (.05, .0), (.0, -.12))):
            ball(x + dx, dy, .24 + r * .72, .02 + .006 * k, glow, sub=3)
        flame(x, -.31, .16, .24), cyl(x, -.33, .22, .07, .05, 'copper', axis='y', bevel=.01), shine(x - r * .5, -.02, .24 + r * .86, .016, .08, 8)
        if i < 4:  # the glass bridge
            tube([(x, .4, .24), (x + .06, .46, .26), (x + .2, .44, .28), (x + .4, .3, .28), (x + .54, .38, .24)], .026, 'glass'), tube([(x, .4, .24), (x + .06, .46, .26), (x + .2, .44, .28), (x + .4, .3, .28), (x + .54, .38, .24)], .012, glow)
    gauge(1.27, -.3, .22, .085, 'brass', a=30), lens(-1.28, -.31, .2, .06, 'gVolt', 'brass')


@item('citrine')
def _():
    # a crystal that has grown through its setting, a way out on every side
    poly([(.33 * math.cos(math.radians(22.5 + 45 * i)), .33 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)], .08, .12, 'navyE', bevel=.03), tor(0, 0, .14, .285, .022, 'copper')
    for a in range(0, 360, 90):
        horn(.375 * -math.sin(math.radians(a)), .375 * math.cos(math.radians(a)), a, .16, .82)
    for x, y, z, a, tip, h, w in ((-.1, -.17, .2, 34, 22, .3, .06), (.11, -.17, .2, -38, 22, .28, .06), (-.14, -.12, .22, 62, 26, .22, .05), (.15, -.12, .22, -66, 26, .2, .05), (-.06, -.2, .28, 14, 14, .44, .085), (.08, -.21, .28, -14, 14, .4, .08), (0, -.23, .34, 1, 6, .55, .115)):
        with at(x, y, z, rot=a, rx=tip):  # hexagonal points out of one root, the tallest in front
            lathe([(w * .82, 0), (w, h * .1), (w * .94, h * .7), (w * .1, h * .97), (.002, h)], 'citrine', seg=6, bevel=.007)
            tube([(-w * .38, h * .14, w * .84), (-w * .34, h * .68, w * .8), (-w * .06, h * .9, w * .3)], w * .07, 'gWhite', smooth=False), tube([(w * .3, h * .2, w * .84), (w * .27, h * .5, w * .8)], w * .05, 'gVolt', smooth=False)
    lump(0, -.24, .24, (.2, .09, .12), 'truffle', .12, 3)
    for x, y in ((-.24, .24), (.26, .22), (.23, -.25), (-.25, -.23)):
        ball(x, y, .3, .016, 'gVolt', sub=2)


@item('arctower')
def _():
    # feet, three lemon cells, the winding, and a crown that keeps every arc it catches
    poly([(-.42, -1.44), (.42, -1.44), (.36, -1.2), (-.36, -1.2)], .14, .24, 'navyE', bevel=.045), box(0, -1.35, .265, .6, .06, .02, 'lemonE', bevel=.006), chevrons(0, -1.35, .278, .56, .05, 6, 'ink', d=.005)
    cyl(0, -1.02, .22, .34, .3, 'navyE', axis='y', bevel=.03), tor(0, -1.17, .22, .345, .026, 'copper', axis='y'), tor(0, -.88, .22, .345, .026, 'copper', axis='y')
    for x, z in ((-.2, .5), (0, .57), (.2, .5)):
        wheel(x, -1.02, z, .1, 7, x * 60, .04, pips=False)
    lathe([(.22, 0), (.26, .02), (.26, .06), (.2, .08), (.24, .1), (.24, .14), (.17, .16)], 'porc', y=-.86, z=.22, bevel=.008)
    cyl(0, -.05, .22, .15, 1.32, 'pCream', axis='y', bevel=.01), helix(0, -.68, .56, .22, .17, .024, 21, 'copper')
    for y in (-.36, .0, .36):  # rings that hold the stored arcs
        tor(0, y, .22, .21, .02, 'brass', axis='y'), ball(0, y, .44, .04, 'gVolt', sub=3)
    for s in (-1, 1):
        cyl(s * .33, -.1, .16, .026, 1.5, 'steel', axis='y', bevel=.006), ball(s * .33, .68, .16, .05, 'porc', sub=3)
        flex([(s * .28, -.84, .34), (s * .4, -.62, .3), (s * .33, -.42, .24)], 'red' if s < 0 else 'ink', .026)
    lathe([(.17, 0), (.21, .03), (.14, .07), (.14, .14)], 'porc', y=.6, z=.22, bevel=.008)
    tor(0, .92, .22, .3, .125, 'foil', axis='y'), cyl(0, .92, .22, .27, .1, 'gun', axis='y', bevel=.02), tor(0, .92, .22, .425, .012, 'copper', axis='y')
    lathe([(.12, 0), (.06, .1), (.05, .22), (.11, .26), (0, .36)], 'copper', y=1.02, z=.22, bevel=.01), ball(0, 1.32, .24, .075, 'gVolt'), ball(0, 1.32, .29, .04, 'gWhite', sub=3)
    zap((-.06, 1.32), (-.42, 1.4), .3, .018, 2, 5, .07), zap((.06, 1.32), (.42, 1.22), .3, .018, 5, 5, .07), zap((-.34, .82), (-.42, .3), .34, .016, 7, 7, .07), zap((.34, .82), (.4, .4), .34, .014, 3, 6, .06), zap((-.24, .8), (.02, .4), .5, .013, 11, 6, .05)


@item('juicersuit')
def _():
    # a breastplate built round a press: tanks at the flanks, the reamer in the middle
    out = [(-.84, 1.0), (-.42, 1.32), (-.22, 1.12), (.22, 1.12), (.42, 1.32), (.84, 1.0), (.88, .3), (.72, -.5), (.66, -1.3), (-.66, -1.3), (-.72, -.5), (-.88, .3)]
    poly(soft(out, 3), .1, .2, 'navyE', bevel=.06)
    for s in (-1, 1):
        plate(soft([(s * .16, 1.0), (s * .4, 1.22), (s * .74, .96), (s * .78, .5), (s * .5, .62), (s * .22, .74)][::s], 3), .26, .14, 'porc', bevel=.04), rivets([(s * .44, 1.1), (s * .7, .84)], .36, .03, 'brass')
        # tanks of juice
        lathe([(.12, 0), (.17, .04), (.17, .86), (.12, .92)], 'glassD', x=s * .72, y=-.72, z=.26), lathe([(.1, .04), (.15, .08), (.15, .62), (.0, .63)], 'pulp', x=s * .72, y=-.72, z=.28), lathe([(.13, 0), (.18, .04), (.18, .86), (.13, .92)], 'glass', x=s * .72, y=-.72, z=.27)
        for y in (-.74, .16):
            cyl(s * .72, y + .02, .27, .195, .1, 'copper', axis='y', bevel=.02)
        for k in range(5):
            box(s * .72, -.5 + k * .12, .455, .08, .012, .01, 'white', bevel=0)
        hose([(s * .72, .22, .3), (s * .74, .38, .36), (s * .5, .4, .42)], .055, 'lemonE', 'brass'), hose([(s * .72, -.76, .28), (s * .6, -.98, .32), (s * .3, -.96, .36)], .05, 'ink', 'copper')
        for i, y in enumerate((-1.1, -1.22)):
            box(s * .36, y, .24, .5, .08, .12, 'porc' if i else 'lemonE', bevel=.02)
    # the press
    lathe([(.52, 0), (.56, .03), (.56, .1), (.48, .13), (.44, .06), (0, .05)], 'porc', y=.12, z=.22, axis='z', seg=72), tor(0, .12, .33, .54, .02, 'copper'), cyl(0, .12, .28, .43, .02, 'pulp', bevel=.004, seg=64)
    lathe([(.3, 0), (.26, .08), (.16, .2), (.05, .3), (0, .32)], 'foil', y=.12, z=.28, axis='z', soft=True)
    for i in range(10):
        a = math.tau * i / 10
        tube([(.3 * math.cos(a), .12 + .3 * math.sin(a), .29), (.2 * math.cos(a), .12 + .2 * math.sin(a), .44), (.04 * math.cos(a), .12 + .04 * math.sin(a), .6)], .034, 'chrome', r_end=.012)
    for i in range(7):
        a = i * .92
        ball(.39 * math.cos(a), .12 + .39 * math.sin(a), .3, (.03, .022, .012), 'gVolt', rot=math.degrees(a), sub=3)
    # half a lemon about to go on it, on its lever
    wheel(0, .82, .46, .24, 9, 6, .12), tube([(-.44, .92, .4), (-.3, .99, .46), (.3, .99, .46), (.44, .92, .4)], .035, 'steel')
    drips(0, .62, .5, .16, [(-.02, .1)], 'pulp', .03)
    cyl(0, -.62, .27, .3, .1, 'gun', bevel=.025), gauge(0, -.62, .34, .23, 'brass', a=-30), cyl(0, -.98, .28, .16, .1, 'copper', bevel=.02), valve(0, -.98, .37, .13, 'red')
    bolts([(-.5, -.42), (.5, -.42), (-.5, .62), (.5, .62)], .25, .04, 'chrome')
    zap((-.5, .5), (-.24, .72), .48, .014, 3, 5, .05), zap((.5, .5), (.24, .72), .48, .014, 6, 5, .05)


# ------------------------------------------------------------------ tunings and the patch
@tuning('highvoltage', 'ink', 'lemonE')
def _():
    tri = [(0, .28), (-.29, -.22), (.29, -.22)]
    poly(soft([(p[0] * k, p[1] * k) for p in tri for k in (1,)], 1), .17, .05, 'lemonE', bevel=.02), seam([(p[0] * .82, p[1] * .82 - .02) for p in tri], .2, 'ink', .018)
    poly([(.03, .16), (-.09, -.03), (-.01, -.03), (-.05, -.18), (.1, .02), (.015, .02), (.07, .16)], .21, .035, 'gVolt', bevel=.004)
    for s in (-1, 1):
        zap((s * .2, .28), (s * .3, .02), .24, .013, 3 + s, 5, .05)


@tuning('freeenergy', 'navyE', 'copper')
def _():
    tor(0, 0, .19, .25, .022, 'brass'), cyl(0, 0, .19, .05, .1, 'steel', bevel=.012)
    for i in range(6):  # a wheel that is always about to tip over
        with at(0, 0, .19, rot=60 * i):
            tube([(0, .05, 0), (.03, .16, .01), (0, .25, 0)], .014, 'brass')
            with at(.02, .25, .03, rot=-38):
                box(0, 0, 0, .055, .11, .05, 'red', bevel=.008), box(0, .055, 0, .057, .035, .052, 'chrome', bevel=.006)
    wheel(0, 0, .25, .11, 7, 0, .04, pips=False)
    for a in (20, 200):
        t = math.radians(a)
        tube([(.33 * math.cos(t + k * .2), .33 * math.sin(t + k * .2), .2) for k in range(5)], .014, 'gVolt'), ball(.33 * math.cos(t + .8), .33 * math.sin(t + .8), .2, .03, 'gVolt', sub=3)


@tuning('heatexchange', 'steel', 'copper')
def _():
    for s, m, g in ((-1, 'red', 'gEmber'), (1, 'navyE', 'gCyan')):
        pts = [(s * .27, .27), (s * .27, .2)] + [q for k in range(3) for q in ((s * .05, .17 - k * .15), (s * .05, .1 - k * .15), (s * .27, .07 - k * .15), (s * .27, .0 - k * .15))] + [(s * .06, -.28)]
        tube([(x, y, .21) for x, y in pts], .034, m), tube([(x, y, .24) for x, y in pts], .01, g)
    with merged():
        for i in range(7):
            box(0, .21 - i * .075, .17, .6, .012, .06, 'foil', bevel=.003)
    cyl(0, -.02, .25, .085, .07, 'brass', bevel=.014), gauge(0, -.02, .28, .085, 'brass', a=0)
    flame(-.18, .24, .16, .27), ball(.18, .3, .26, (.03, .042, .02), 'gCyan', sub=3)


@tuning('spinwheel', 'redD', 'gold')
def _():
    cyl(0, -.02, .17, .3, .05, 'woodD', bevel=.014, seg=64), tor(0, -.02, .2, .295, .022, 'gold')
    for i, m in enumerate(('pepper', 'spoonD', 'limeZ', 'cheese') * 2):
        poly(sector(.03, .27, i * 45, i * 45 + 45, .008), .2, .02, m, y=-.02, bevel=.004)
    with merged():
        for i in range(8):
            a = math.radians(i * 45)
            cyl(.285 * math.cos(a), -.02 + .285 * math.sin(a), .23, .016, .05, 'gold', bevel=.004)
    cyl(0, -.02, .23, .06, .05, 'gold', bevel=.012), wheel(0, -.02, .26, .05, 6, 0, .02, pips=False)
    poly([(-.05, .1), (.05, .1), (0, -.05)], .27, .04, 'red', y=.27, bevel=.01), ball(0, .34, .29, .026, 'gold', sub=3)


@item('patcheel')
def _():
    def badge():
        wheel(0, -.02, .2, .235, 9, 8, .05, pips=False)
        poly([(.05, .3), (-.13, -.06), (-.01, -.06), (-.08, -.34), (.16, .04), (.03, .04), (.13, .3)], .275, .035, 'porc', bevel=.008)
        tube([(x, y, .293) for x, y in ((.055, .285), (-.105, -.045), (.01, -.045), (-.045, -.27), (.13, .025), (.01, .025), (.105, .285))], .008, 'navyE', closed=True, smooth=False)
    patch('feltN', 'pButter', badge)
