"""Gear that comes from fusing two items. Each shows a piece of everything that went into it."""
from parts import *
from models_food import steam


def chunk(x, y, z, r, seed=0, m='ice', spikes=5, lean=0):
    """A cluster of ice crystals that grows out of one point."""
    for i in range(spikes):
        a = lean + (i - (spikes - 1) / 2) * 34 + 9 * math.sin(seed + i * 2.3)
        k = r * (.65 + .35 * abs(math.cos(seed * 1.7 + i * 1.9)))
        with at(x, y, z, rot=a, rx=24 + 9 * math.sin(seed + i)):
            cone(0, k * .34, 0, r * .17, k * .68, m, seg=6, tip=r * .13)
            cone(0, k * .84, 0, r * .13, k * .32, m, seg=6, tip=.004)


def frost(pts, z, r=.05, m='snow'):
    """Rime that has settled along a line."""
    drift = [(p.x + .02 * math.sin(i * 5.1), p.y + .02 * math.cos(i * 3.7), z, [r * (.7 + .45 * abs(math.sin(i * 2.7))) * v for v in (1, .85, .6)]) for i, p in enumerate(spaced(path([(x, y, z) for x, y in pts]), r * .9))]
    fuse(m, *drift, voxel=r * .28, smooth=2, amp=r * .5, freq=16)


# ------------------------------------------------------------------ dumplings
@item('bloodling')
def _():
    bun('flesh', eyes='ink', blush=None, drip='jam', glint='gRed')
    for s in (-1, 1):  # fangs, and brows that mean it
        cone(s * .08, -.44, .5, .034, .15, 'bone', rot=180, seg=12)
        tube([(s * .12, .04, .5), (s * .26, .09, .5), (s * .4, .15, .44)], .038, 'fleshD', r_end=.02)
    for pts in ([(-.7, -.02), (-.52, .06), (-.44, .2), (-.5, .3)], [(.7, -.06), (.56, .04), (.5, .22)], [(-.62, -.4), (-.44, -.46), (-.3, -.42)], [(.62, -.38), (.46, -.46), (.34, -.42)]):
        tube([(x, y, .43 - (x * x + y * y) * .28) for x, y in pts], .03, 'jam', r_end=.012)
    # the pump's plumbing: two arteries out of the crown and back into its sides
    cyl(0, .66, .42, .15, .1, 'steel', axis='z', bevel=.02)
    bolts([(.11 * math.cos(a), .66 + .11 * math.sin(a)) for a in (.8, 2.4, 3.9, 5.5)], .475, .024, 'brass')
    ball(0, .66, .47, (.085, .085, .05), 'gRed')
    for s, m in ((-1, 'redD'), (1, 'navy')):
        hose([(s * .13, .68, .36), (s * .42, .86, .34), (s * .78, .62, .28), (s * .8, .24, .24), (s * .7, .06, .26)], .07, m, 'brass', rib=(.12, .09))


@item('ironling')
def _():
    bun('dark', pleats=False, eyes='gAmber', mouth=False, blush=None, drip=None, glint='gWhite')
    # cast plates with a raised rim, bolted on like a pot belly stove
    with at(0, .34, .4):
        for i in range(8):
            a = math.tau * i / 8
            tube([(.06 * math.cos(a), .06 * math.sin(a) + .16, .1), (.3 * math.cos(a), .24 * math.sin(a) + .06, .06), (.5 * math.cos(a), .36 * math.sin(a) - .04, -.08)], .035, 'gun', r_end=.03)
    poly(soft([(-.56, .02), (-.3, .1), (0, .06), (.3, .1), (.56, .02), (.5, -.24), (.24, -.3), (0, -.23), (-.24, -.3), (-.5, -.24)], 4), .41, .06, 'gun', bevel=.025)  # visor
    for s in (-1, 1):
        ball(s * .26, -.1, .46, (.11, .1, .05), 'gAmber')
        ball(s * .26 - .03, -.07, .5, .032, 'gWhite')
        rivets([(s * .5, -.04), (s * .46, -.18)], .455, .026, 'brass')
    vent(0, -.4, .4, .34, .14, 5, frame='gun', slat='dark', back='gRed')
    for k, m in ((.72, 'copper'), (.76, 'gun')):  # belly band
        tor(0, -.12, .2 if m == 'gun' else .24, k + .04, .028, m, squash=.8)
    rivets([(.76 * math.cos(a), -.12 + .61 * math.sin(a)) for a in (-.5, -.95, -1.4, -1.75, -2.2, -2.65)], .27, .03, 'brass')
    # the saber, run through the crown
    with at(0, .56, .46, rot=-64):
        ground([(-.09, -.42), (-.1, .1), (-.04, .62)], [(.08, -.42), (.12, .1), (.03, .7)], 0, .05, 'steel', 'chrome')
        box(0, -.45, .02, .34, .07, .1, 'brass', bevel=.02)
        cyl(0, -.6, .02, .05, .24, 'redD', axis='y')
        ball(0, -.74, .02, .065, 'brass')
    cyl(0, .6, .5, .13, .1, 'gun', bevel=.03)
    bolts([(0, .6)], .56, .06, 'steel')


@item('mochi')
def _():
    bun('mochi', pleats=False, blush='salmon', drip=None)
    fuse('mochi', (0, .42, .3, (.48, .32, .16)), (0, .1, .3, (.62, .4, .14)), voxel=.03)
    # cocoa and truffle, shaved over the crown
    lump(-.02, .56, .44, (.3, .24, .16), 'ink', .14, 5, ridge=.3)
    for i in range(16):
        a, r = i * 2.4, .27 * math.sqrt(i / 16)
        ball(-.02 + r * math.cos(a), .56 + r * .8 * math.sin(a), .44 + .15 * math.sqrt(max(0, 1 - (r / .3) ** 2)), .03, 'crustD', sub=3)
    for x, y, a, k in ((-.42, .4, 20, 1), (.42, .42, -34, .9), (.24, .24, 12, .75), (-.2, .24, -20, .7), (-.6, .1, 60, .7), (.62, .14, -70, .75)):  # shavings
        with at(x, y, .46 - (x * x + y * y) * .22, rot=a, rx=-12, s=k):
            cyl(0, 0, 0, .15, .03, 'crustD', bevel=.01, seg=28)
            cyl(0, 0, .018, .128, .012, 'cloth', bevel=.003, seg=28)
            for pts in ([(-.09, .04), (0, .0), (.07, .07)], [(-.06, -.07), (0, -.02), (.09, -.04)]):
                tube([(px, py, .028) for px, py in pts], .009, 'cream', r_end=.004)
    scatter(0, .12, .44, .5, .2, 16, .013, 'crustD')
    poly(soft([(-.12, -.02), (0, .1), (.14, .02), (.02, -.08)], 3), .6, .02, 'brass', x=.03, y=.6, rot=24, bevel=.004)  # gold leaf
    for x, y in ((-.36, -.42), (.12, -.52), (.52, -.12), (-.62, -.16)):
        poly(soft([(-.05, 0), (0, .05), (.06, .01), (.01, -.04)], 3), .44 - (x * x + y * y) * .42, .012, 'brass', x=x, y=y, rot=x * 90, bevel=.003)
    # a bamboo leaf underneath
    for s in (-1, 1):
        poly(soft([(0, -.13), (s * .5, -.1), (s * .95, .06), (s * .5, .1), (0, .1)], 4), .03, .04, 'leafD', y=-.72, bevel=.012)
        tube([(s * .04, -.72, .075), (s * .5, -.7, .075), (s * .88, -.67, .06)], .012, 'leaf', r_end=.005)


@item('fondue')
def _():
    lathe([(.5, 0), (.84, .06), (.92, .2), (.94, .24), (.88, .25), (.78, .12)], 'red', y=-.03, z=.02, axis='z', seg=64)
    tor(0, -.03, .26, .91, .024, 'chrome')
    cyl(0, -.03, .14, .86, .1, 'cheese', bevel=.02, seg=64)
    for i in range(22):  # it is bubbling
        a = i * 2.4
        k = .03 + .035 * abs(math.sin(i * 1.7))
        ball(.8 * math.cos(a), -.03 + .8 * math.sin(a), .19, (k, k, k * .7), 'cheese' if i % 3 else 'butter', sub=3)
    with at(0, .02, .06, s=(.86, .84, 1)):
        bun('butter', eyes='ink', blush='salmon', drip=None)
    # melted cheese runs down from the crown
    fuse('cheese', *[([(.16 * math.cos(a), .46 + .1 * math.sin(a), .52), (.36 * math.cos(a), .36 + .2 * math.sin(a), .47), (.56 * math.cos(a), .24 + .32 * math.sin(a) - d, .36)], .06, .075) for a, d in ((-.35, .02), (.3, .0), (2.85, .0), (3.5, .06), (-1.05, -.02), (4.2, -.02))], (0, .46, .5, (.2, .12, .05)), voxel=.02)
    for x, y, a, k in ((.56, .5, -38, 1), (-.58, .48, 34, .86)):  # forks with crusty cubes, stuck in its head
        with at(x, y, .5, rot=a, s=k):
            box(0, -.06, 0, .27, .25, .22, 'bread', bevel=.04)
            box(0, -.06, -.02, .285, .1, .23, 'crust', bevel=.03)
            tube([(0, .06, .02), (0, .3, .04)], .022, 'chrome')
            cyl(0, .38, .04, .036, .16, 'red' if k == 1 else 'teal', axis='y', bevel=.012)


# ------------------------------------------------------------------ gadgets
@item('boil')
def _():
    for i in range(11):  # burner flames round the pot
        a = math.tau * i / 11
        flame(.8 * math.cos(a), .8 * math.sin(a), .34, .02, math.degrees(a) - 90)
    lathe([(.6, 0), (.76, .05), (.8, .2), (.82, .3), (.8, .33), (.72, .32), (.7, .2)], 'dark', z=.05, axis='z', seg=72)
    tor(0, 0, .37, .77, .026, 'copper')
    for i in range(12):
        a = math.tau * i / 12 + .1
        rivets([(.77 * math.cos(a), .77 * math.sin(a))], .39, .03, 'brass')
    cyl(0, 0, .24, .71, .1, 'soup', bevel=.01, seg=64)
    rnd = random.Random(4)
    for i in range(26):  # a rolling boil
        a, r = rnd.uniform(0, math.tau), .62 * math.sqrt(rnd.random())
        k = rnd.uniform(.03, .1)
        ball(r * math.cos(a), r * math.sin(a), .29, (k, k, k * .7), 'soup' if i % 3 else 'gAmber', sub=3)
        if k > .06:
            shine(r * math.cos(a) - k * .3, r * math.sin(a) + k * .3, .29 + k * .62, k * .3, k * .2)
    egg(-.3, .28, .3, .72, 20)
    for x, y, a in ((.3, .44, -30), (-.44, -.18, 65)):  # carrot coins and a rasher
        with at(x, y, .32, rot=a, rx=12):
            cyl(0, 0, 0, .1, .045, 'peach', bevel=.014)
            cyl(0, 0, .024, .045, .01, 'butter', bevel=.003)
    veg(-.1, .52, .34, .5, 24)
    # the pot-lid, slid aside: a steel shield with a red flash and a bakelite knob
    with at(.3, -.32, .42, rot=-20, rx=-8, ry=-10):
        lathe([(.5, 0), (.53, .02), (.53, .06), (.48, .08), (.42, .08), (.28, .15), (.24, .15), (.12, .19), (0, .195)], 'steel', axis='z', bevel=.01, seg=64)
        tor(0, 0, .065, .51, .024, 'chrome')
        for i in range(9):
            a = math.tau * i / 9
            rivets([(.455 * math.cos(a), .455 * math.sin(a))], .085, .022, 'brass')
        lathe([(.4, .1), (.3, .15)], 'red', axis='z', arc=(20, 80))
        lathe([(.4, .1), (.3, .15)], 'red', axis='z', arc=(200, 260))
        cyl(0, 0, .22, .05, .08, 'brass')
        lathe([(.06, 0), (.11, .03), (.12, .07), (.08, .11), (.01, .12)], 'redD', z=.25, axis='z', soft=True)
        shine(-.04, .04, .355, .03, .018, 35)
    for s in (-1, 1):
        with at(s * .82, .14, .3, rot=-s * 90):
            tube([(-.17, 0, 0), (-.13, .11, .04), (.13, .11, .04), (.17, 0, 0)], .042, 'gun')
    steam(-.42, .56, .4, 1.1)
    steam(-.02, .62, .4, .9)


@item('gunner')
def _():
    """Fills an L: the gun lies along the bottom row, the thing that fires it sits in the corner, its feeder rises above."""
    # gun
    with at(0, -.5, 0, s=(1, 1.35, 1.15)):
        box(-.02, 0, .2, .92, .3, .24, 'dark', bevel=.05)
        plate([(-.36, -.12), (.3, -.12), (.4, 0), (.3, .12), (-.3, .12), (-.4, 0)], .33, .05, 'white', x=-.02, y=0, screw=[(-.26, 0), (.26, 0)])
        for i, m in enumerate(('dark', 'plum', 'dark')):
            box(-.46 - i * .13, 0, .22, .1, .26 - i * .03, .22, m, bevel=.03)
        cyl(-.55, 0, .22, .075, .5, 'jam', axis='x')
        cyl(-.86, 0, .22, .085, .14, 'gun', axis='x', bevel=.02)
        cyl(-.945, 0, .22, .055, .02, 'gRed', axis='x')
        for s in (-1, 1):
            poly([(-.34, -.03), (.0, -.05), (.0, .05), (-.24, .05)], .28, .05, 'steel', x=-.6, y=s * .17, bevel=.012)
        cyl(-.12, .21, .34, .06, .34, 'gun', axis='x', bevel=.015)  # sight
        cyl(-.3, .21, .34, .048, .02, 'gAmber', axis='x')
    # brain in its cradle
    lathe([(.3, 0), (.42, .05), (.44, .14), (.4, .16), (.34, .1)], 'brass', x=.5, y=-.46, z=.04, axis='z')
    with at(.5, -.44, .08, s=1.02):
        fuse('fleshL', (-.02, .08, .24, (.34, .26, .22)), (-.2, .04, .24, (.2, .2, .18)), (.2, .04, .24, (.2, .2, .18)), voxel=.02, amp=.07, freq=9)
        for pts in ([(-.32, .14), (-.18, .24), (-.06, .12), (-.2, .02)], [(.06, .26), (.02, .08), (.16, .02), (.3, .14)], [(-.28, -.06), (-.1, -.1), (.1, -.12)]):
            tube([(px, py, .45 - abs(px) * .16) for px, py in pts], .024, 'flesh')
        lens(0, -.02, .43, .12, 'gGreen', 'brass', 4)
        for s in (-1, 1):
            ball(s * .22, -.06, .41, .045, 'gGreen')
    for i, (y0, y1) in enumerate(((-.36, -.42), (-.6, -.58))):  # it has the trigger
        hose([(.24, y0, .34), (.1, y0 - .02, .44), (-.06 - i * .1, y1, .4)], .035, 'dark', 'chrome', rib=(.18, .05))
    # feeder: berries in a jar above it
    vessel([(.22, 0), (.27, .05), (.27, .46), (.2, .56)], .5, .12, .22, 'jam', .5)
    for x, y, r in ((.4, .3, .1), (.56, .26, .11), (.5, .44, .1), (.64, .42, .08), (.38, .46, .07)):
        ball(x, y, .34, r, 'berry')
        shine(x - r * .3, y + r * .3, .34 + r * .9, r * .28, r * .18)
    cyl(.5, .74, .22, .24, .12, 'gun', axis='y', bevel=.025)
    for x in (.38, .5, .62):
        rivets([(x, .74)], .45, .026, 'brass')
    cyl(.5, .85, .22, .1, .1, 'plum', axis='y', bevel=.02)
    cyl(.5, .1, .22, .16, .1, 'brass', axis='y', bevel=.02)
    hose([(.74, .3, .22), (.88, .12, .26), (.86, -.22, .3), (.76, -.36, .3)], .045, 'copper', 'brass')
    hose([(.3, .08, .3), (.12, -.04, .34), (.06, -.26, .34)], .05, 'jam', 'brass')


@item('bloomsight')
def _():
    # one elderflower: five petals bolted round a lens
    for i in range(5):
        with at(0, 0, .12, rot=i * 72, rx=14):
            poly(soft([(-.07, .1), (-.19, .26), (-.15, .42), (0, .455), (.15, .42), (.19, .26), (.07, .1)], 4), 0, .05, 'dough', bevel=.02)
            tube([(0, .2, .05), (0, .32, .055), (0, .41, .045)], .012, 'pCream', r_end=.004)
            for s in (-1, 1):
                tube([(s * .03, .22, .05), (s * .08, .31, .05), (s * .1, .38, .04)], .008, 'pCream', r_end=.003)
    for i in range(5):  # coral between the petals
        a = math.radians(i * 72 + 36)
        x, y = math.sin(a), math.cos(a)
        fuse('red', ([(x * .2, y * .2, .1), (x * .33, y * .33, .12), (x * .44, y * .44, .1)], .034, .02), ([(x * .32, y * .32, .12), (x * .36 + y * .09, y * .36 - x * .09, .14)], .022, .015), voxel=.012)
        ball(x * .44, y * .44, .11, .026, 'cream')
    cyl(0, 0, .22, .21, .2, 'dark', bevel=.03)
    with merged():
        for i in range(16):
            a = math.tau * i / 16
            box(.205 * math.cos(a), .205 * math.sin(a), .27, .025, .036, .09, 'brass', rot=math.degrees(a), bevel=.006)
    cyl(0, 0, .31, .19, .05, 'brass', bevel=.015)
    ball(0, 0, .31, (.15, .15, .07), 'gGreen')
    tor(0, 0, .345, .155, .02, 'dark')
    tor(0, 0, .378, .075, .007, 'leafD')
    for a in range(0, 360, 90):
        with at(0, 0, .37, rot=a):
            box(0, .1, 0, .012, .07, .01, 'leafD', bevel=0)
    shine(-.055, .06, .385, .032, .018, 40)
    for i in range(5):  # stamens
        a = math.radians(i * 72 + 14)
        x, y = math.sin(a), math.cos(a)
        tube([(x * .2, y * .2, .3), (x * .26, y * .26, .36)], .01, 'lime')
        ball(x * .27, y * .27, .37, .024, 'gAmber')


# ------------------------------------------------------------------ worn
@item('frostlid')
def _():
    lathe([(.86, 0), (.91, .03), (.91, .08), (.84, .11), (.76, .10), (.7, .16), (.48, .25), (.42, .25), (.4, .29), (.2, .33), (.0, .335)], 'steel', z=.04, axis='z', bevel=.012, seg=72)
    tor(0, 0, .13, .875, .035, 'chrome')
    # a coil of coolant runs round the lid under a guard
    for r in (.6, .7):
        tor(0, 0, .25 if r < .65 else .19, r, .032, 'gCyan')
    for i in range(8):
        with at(rot=i * 45 + 12):
            box(0, .65, .24, .07, .26, .1, 'gun', bevel=.018)
            screws([(0, .57), (0, .73)], .295, .026, 'brass')
    tor(0, 0, .29, .45, .024, 'gun')
    cyl(0, 0, .36, .27, .1, 'dark', bevel=.025)
    rivets([(.21 * math.cos(a), .21 * math.sin(a)) for a in (i * math.tau / 6 for i in range(6))], .415, .028, 'chrome')
    cyl(0, 0, .44, .12, .1, 'brass')
    ball(0, 0, .52, (.15, .15, .1), 'ice')
    ball(0, 0, .5, (.09, .09, .08), 'gCyan')
    # ice has hold of the lower left
    for i, (a, k) in enumerate(((196, .44), (218, .52), (240, .46), (262, .36), (178, .32), (20, .3), (38, .36))):
        t = math.radians(a)
        chunk(.72 * math.cos(t), .72 * math.sin(t), .2, k * .72, i, lean=a - 90, spikes=4)
    frost([(.86 * math.cos(math.radians(a)), .86 * math.sin(math.radians(a))) for a in range(165, 280, 12)], .16, .075)
    frost([(.86 * math.cos(math.radians(a)), .86 * math.sin(math.radians(a))) for a in range(4, 60, 10)], .16, .06)
    frost([(-.4, -.06), (-.34, -.24), (-.18, -.36), (.02, -.42)], .3, .05)
    for x, y, a in ((-.3, .32, 20), (.36, .06, -10)):  # hoarfrost stars
        with at(x, y, .3, rot=a):
            for i in range(6):
                with at(rot=i * 60):
                    box(0, .06, 0, .014, .12, .012, 'white', bevel=0)
                    box(0, .08, 0, .06, .012, .012, 'white', bevel=0)


@item('iceplate')
def _():
    poly(rr(1.86, 2.86, .26), .06, .14, 'dark', bevel=.05)
    for y, h, m, z in ((.92, .92, 'white', .24), (.03, .86, 'tealD', .2), (-.94, .9, 'white', .16)):  # a freezer's enamel, in three lames
        poly([(-.88, -h / 2 + .12), (-.76, -h / 2), (.76, -h / 2), (.88, -h / 2 + .12), (.88, h / 2 - .1), (.78, h / 2), (-.78, h / 2), (-.88, h / 2 - .1)], z, .14, m, y=y, bevel=.045)
        seam([(-.76, -h / 2 + .15), (-.68, -h / 2 + .09), (.68, -h / 2 + .09), (.76, -h / 2 + .15), (.76, h / 2 - .13), (.7, h / 2 - .09), (-.7, h / 2 - .09), (-.76, h / 2 - .13)], z + .073, y=y)
        bolts([(sx * .81, y + sy * (h / 2 - .17)) for sx in (-1, 1) for sy in (-1, 1)], z + .085, .042, 'chrome')
    for s in (-1, 1):
        box(s * .6, 1.4, .2, .28, .1, .2, 'gun', bevel=.03)
    # window with the coolant coil behind it
    poly(rr(1.16, .66, .12), .3, .1, 'gun', y=.0, bevel=.03)
    poly(rr(.98, .48, .08), .34, .04, 'ink', y=.0, bevel=.01)
    tube([(-.42, .16, .39), (.36, .16, .39), (.42, .08, .39), (.36, 0, .39), (-.36, 0, .39), (-.42, -.08, .39), (-.36, -.16, .39), (.42, -.16, .39)], .036, 'gCyan')
    screws([(sx * .52, sy * .27) for sx in (-1, 1) for sy in (-1, 1)], .355, .035, 'brass')
    # canister on the chest
    with at(-.12, 1.0, .1, rot=90):
        vessel([(.13, 0), (.19, .04), (.19, .7), (.13, .76)], 0, -.42, .34, 'ice', .8, wall=.03)
        for y in (-.4, .3):
            cyl(0, y, .34, .21, .08, 'steel', axis='y', bevel=.02)
        helix(0, -.32, .22, .34, .1, .02, 5, 'gCyan')
    valve(.62, 1.0, .4, .13, 'red')
    hose([(.4, 1.0, .42), (.66, .78, .42), (.68, .42, .38), (.5, .24, .36)], .045, 'copper', 'brass')
    gauge(.5, -.94, .28, .17, 'brass', a=130)
    vent(-.36, -.98, .24, .6, .34, 5)
    # ice: down from the shoulders, up from the hem
    for i, (x, y, k, a) in enumerate(((-.8, 1.1, .4, -40), (-.84, .7, .32, -60), (.84, -.5, .34, 40), (.74, -1.24, .46, 24), (.34, -1.34, .34, 0), (-.8, -1.26, .44, -28))):
        chunk(x, y, .3, k, i, lean=a, spikes=4)
    frost([(-.84, .5), (-.4, .47), (.1, .49), (.5, .47), (.84, .5)], .32, .07)
    frost([(-.84, -.46), (-.3, -.44), (.2, -.47), (.84, -.46)], .27, .065)
    frost([(.84, -.7), (.8, -1.1), (.6, -1.34), (.2, -1.36)], .25, .07)
    with merged():
        for i in range(13):  # icicles off the lames
            x = -.78 + i * .13
            ln = .1 + .13 * abs(math.sin(i * 1.9))
            cone(x, .46 - ln / 2, .36, .035, ln, 'ice', rot=180, seg=8)
            if i % 2:
                cone(x, -.48 - ln * .4, .3, .03, ln * .8, 'ice', rot=180, seg=8)


def pudding_slice(x, y, z, r, seed=0, tilt=0):
    """A slice of black pudding: tight skin, dark crumb, flecks of fat and barley."""
    with at(x, y, z, rot=seed * 40, rx=tilt):
        cyl(0, 0, 0, r, .13, 'ink', bevel=.045)
        cyl(0, 0, .06, r * .88, .03, 'crustD', bevel=.012)
        for i in range(17):
            a, q = i * 2.4 + seed, r * .78 * math.sqrt((i + .5) / 17)
            k = r * (.055 + .045 * abs(math.sin(i * 1.7 + seed)))
            ball(q * math.cos(a), q * math.sin(a), .075, (k * 1.3, k, .012), ('fat', 'fat', 'jam')[i % 3], rot=i * 50, sub=2)


@item('bloodplate')
def _():
    poly(soft([(-.82, 1.28), (-.4, 1.38), (.4, 1.38), (.82, 1.28), (.9, .6), (.88, -.4), (.8, -1.2), (.4, -1.38), (-.4, -1.38), (-.8, -1.2), (-.88, -.4), (-.9, .6)], 4), .06, .16, 'leatherD', bevel=.06)
    stitches([(-.74, 1.18), (-.8, .5), (-.78, -.4), (-.7, -1.12), (0, -1.26), (.7, -1.12), (.78, -.4), (.8, .5), (.74, 1.18)], .15, 'cream', .1, .014)
    # rows of slices that overlap like scales
    n = 0
    for row in range(5, -1, -1):
        y = -1.02 + row * .41
        for i in range(4 if row % 2 else 3):
            x = (i - (1.5 if row % 2 else 1)) * .46
            pudding_slice(x, y, .2 + .018 * (5 - row), .275, n, -10)
            n += 1
    # the pump, at the heart of it
    cyl(0, .16, .32, .46, .12, 'gun', bevel=.03)
    bolts([(.39 * math.cos(a), .16 + .39 * math.sin(a)) for a in (i * math.tau / 8 for i in range(8))], .385, .035, 'brass')
    fuse('flesh', (-.1, .2, .4, (.22, .22, .16)), (.1, .2, .4, (.21, .21, .16)), (0, .02, .4, (.17, .16, .14)), voxel=.022, amp=.03, freq=5)
    for pts in ([(-.22, .3), (-.1, .2), (-.12, .04)], [(-.1, .2), (.04, .12), (.02, -.04)], [(.24, .28), (.12, .18), (.14, .06)]):
        tube([(px, py, .55) for px, py in pts], .022, 'jam', r_end=.01)
    for s, m in ((-1, 'redD'), (1, 'navy')):
        hose([(s * .14, .36, .44), (s * .2, .66, .46), (s * .56, .8, .42), (s * .8, .56, .34), (s * .8, .1, .3)], .06, m, 'brass', rib=(.12, .09))
        cyl(s * .8, .04, .3, .1, .1, 'steel', axis='y', bevel=.02)
        hose([(s * .12, -.08, .42), (s * .3, -.44, .44), (s * .7, -.52, .38), (s * .76, -.9, .3)], .05, 'redD', 'brass', rib=(.12, .09))
    # steel collar and butcher's string
    poly([(-.7, .1), (-.5, -.12), (.5, -.12), (.7, .1), (.6, .2), (.34, .06), (-.34, .06), (-.6, .2)], .34, .1, 'steel', y=1.12, bevel=.03)
    rivets([(-.5, 1.12), (-.2, 1.08), (.2, 1.08), (.5, 1.12)], .4, .034, 'brass')
    for y in (-.62, -1.12):
        tube([(-.88, y, .24), (-.5, y + .03, .38), (0, y, .4), (.5, y + .03, .38), (.88, y, .24)], .024, 'cream')
    tube([(0, -.62, .42), (.02, -.88, .43), (0, -1.12, .42)], .024, 'cream')
    fuse('cream', (0, -.62, .43, (.055, .045, .035)), ([(0, -.62, .44), (.1, -.54, .44), (.14, -.62, .43)], .018, .014), ([(0, -.62, .44), (-.1, -.55, .44), (-.13, -.64, .43)], .018, .014), voxel=.01)
    drips(-.3, -1.2, .3, .7, [(-.2, .12), (.06, .16), (.3, .1)], 'jam', .04)


@item('stompers')
def _():
    for x in (-.5, .42):
        with at(x, 0):
            poly(soft([(-.27, -.26), (.36, -.26), (.42, -.14), (.32, .02), (.16, .1), (.14, .36), (-.27, .36), (-.31, .1)], 5), .2, .38, 'dark', bevel=.07)
            poly(soft([(.1, -.27), (.4, -.27), (.45, -.14), (.34, 0), (.14, 0)], 4), .23, .42, 'gun', bevel=.05)
            seam([(.17, -.21), (.35, -.21), (.385, -.13), (.31, -.05), (.17, -.05)], .445)
            for y, k in ((-.06, .4), (.12, .44), (.3, .46)):  # cooper's bands, like the broth pot
                box(-.085, y, .23, k - .02, .055, .4, 'copper', bevel=.015)
                rivets([(-.22, y), (.05, y)], .435, .022, 'brass')
            # broth keeps them warm: a window in the shin
            poly(rr(.2, .12, .04), .42, .05, 'gun', x=-.08, y=.21, bevel=.012)
            poly(rr(.14, .07, .025), .45, .03, 'gAmber', x=-.08, y=.21, bevel=.008)
            box(.06, -.33, .2, .82, .12, .46, 'gun', bevel=.03)
            # anchor flukes that bite into the floor
            for s, t in ((-1, -.28), (1, .42)):
                tube([(.07, -.36, .4), (t * .62 + .03, -.44, .42), (t, -.36, .42), (t + s * .04, -.2, .4)], .048, 'steel', r_end=.03)
                with at(t + s * .035, -.21, .41, rot=-s * 6):
                    poly([(-.085, -.05), (0, .12), (.085, -.05), (0, -.01)], 0, .06, 'steel', bevel=.014)
            for t in (-.2, .02, .24):
                cone(t, -.43, .28, .05, .12, 'steel', rot=180, seg=10)
            cyl(-.07, .39, .2, .22, .1, 'leather', axis='y', bevel=.03)
            tor(-.07, .4, .4, .055, .018, 'steel')
            hose([(-.27, .26, .28), (-.38, .1, .28), (-.36, -.14, .28), (-.24, -.24, .3)], .032, 'copper', 'brass')


@item('butchers')
def _():
    for s in (-1, 1):
        with at(s * .47, 0, 0, rot=s * -4, s=(s, 1, 1)):
            fuse('suede', (.06, .16, .16, (.27, .25, .16)), (.06, .0, .16, (.25, .22, .17)), ([(-.14, -.06, .16), (-.28, .06, .18), (-.3, .2, .18)], .1, .085), voxel=.022, amp=.015, freq=7)
            # iron over the back of the hand, with the pot's red cross
            plate([(-.2, -.13), (.2, -.13), (.25, .06), (.18, .22), (-.18, .22), (-.25, .06)], .33, .07, 'dark', x=.06, y=.06, screw=[(-.17, -.06), (.17, -.06), (-.15, .16), (.15, .16)])
            poly([(-.1, .1), (0, .13), (.1, .1), (.09, -.02), (0, -.12), (-.09, -.02)], .385, .03, 'steel', x=.06, y=.09, bevel=.01)
            for w, h in ((.03, .16), (.12, .03)):
                box(.06, .105, .405, w, h, .015, 'red', bevel=.003)
            for i, x in enumerate((-.13, .0, .13, .26)):  # four short cleaver blades over the knuckles
                h = .03 if i in (1, 2) else 0
                box(x, .29 + h, .3, .1, .1, .14, 'gun', bevel=.025)
                ground([(x - .035, .32 + h), (x - .04, .44 + h)], [(x + .035, .32 + h), (x + .04, .465 + h)], .31, .04, 'steel', 'chrome')
            for y in (-.2, -.29, -.38):  # quilted cuff
                fuse('cream' if y != -.29 else 'red', ([(-.2, y, .16), (.32, y, .16)], .07), (.06, y, .17, (.3, .055, .16)), voxel=.022, smooth=3)
            tube([(-.24, -.12, .3), (.06, -.13, .37), (.36, -.12, .3)], .032, 'copper', flat=.6)
            rivets([(-.1, -.125), (.06, -.13), (.22, -.125)], .38, .026, 'brass')
            box(-.3, .1, .28, .11, .2, .1, 'gun', rot=18, bevel=.03)
            for x, y, r in ((.2, -.02, .03), (-.05, .3, .024), (.28, .2, .022)):
                ball(x, y, .39, (r, r * .8, .008), 'jam', sub=2)


# ------------------------------------------------------------------ flask
@item('tonic')
def _():
    vessel([(.26, 0), (.38, .05), (.4, .2), (.4, .72), (.32, .94), (.15, 1.06), (.14, 1.22)], 0, -.92, .2, 'jam', .74, wall=.045)
    # the pump, no bigger than a walnut, still beating in the bottle
    fuse('fleshL', (-.08, -.28, .58, (.15, .15, .08)), (.08, -.28, .58, (.145, .145, .08)), (0, -.42, .58, (.11, .11, .07)), voxel=.014, amp=.02, freq=8)
    for pts in ([(-.14, -.2), (-.06, -.28), (-.07, -.4)], [(.15, -.22), (.08, -.3), (.05, -.42)]):
        tube([(x, y, .665) for x, y in pts], .015, 'jam', r_end=.006)
    for sx, m in ((-1, 'redD'), (1, 'navy')):
        tube([(sx * .05, -.18, .6), (sx * .1, -.06, .58), (sx * .07, .06, .48), (sx * .05, .2, .36)], .032, m)
    for y in (-.8, -.02):
        cyl(0, y, .2, .425, .07, 'gun', axis='y', bevel=.02)
        for a in (-50, -18, 18, 50):
            t = math.radians(a)
            rivets([(.425 * math.sin(t), y)], .2 + .43 * math.cos(t), .028, 'brass')
    for sx in (-1, 1):
        tube([(sx * .4, -.8, .28), (sx * .425, -.4, .3), (sx * .4, -.02, .28)], .026, 'steel')
    # paper seal with a drop
    label(0, -.62, .2, .405, .2, 'cream', 40)
    poly(soft([(0, .08), (.045, 0), (.03, -.05), (-.03, -.05), (-.045, 0)], 3), .625, .02, 'red', y=-.62, bevel=.004)
    cyl(0, .26, .2, .19, .08, 'brass', axis='y', bevel=.02)
    lathe([(.12, 0), (.17, .04), (.19, .14), (.13, .22), (.08, .24)], 'bone', y=.3, z=.2, soft=True)  # knuckle of bone for a stopper
    for sx in (-1, 1):
        ball(sx * .09, .54, .22, (.11, .1, .1), 'bone')
    tube([(-.19, .24, .3), (-.3, .3, .3), (-.26, .5, .32), (-.1, .46, .36)], .018, 'chrome')
    drips(.08, .2, .34, .24, [(-.06, .16), (.06, .24)], 'jam', .035)
    for x, y, r in ((-.2, -.12, .022), (.2, -.2, .018), (-.23, -.5, .02), (.24, -.48, .024)):
        ball(x, y, .53, r, 'gRed', sub=2)
    shine(-.24, -.3, .56, .03, .1, 0)
