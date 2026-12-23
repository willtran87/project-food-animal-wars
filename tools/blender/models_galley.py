"""Gear every pilot can find: heavy shields, helmets, instruments, pots, hearts and odds and ends."""
from parts import *
from models_food import steam
from models_fused import chunk, frost


def ringpts(r, n, a0=0.):
    return [(r * math.cos(a0 + math.tau * i / n), r * math.sin(a0 + math.tau * i / n)) for i in range(n)]


def crystals(x, y, z, r, seed=0, m='gViolet', lean=0, spikes=5):
    """The rancid stuff: dark at the root, lit at the tips."""
    rnd = random.Random(seed)
    for i in range(spikes):
        a = lean + (i - (spikes - 1) / 2) * 30 + rnd.uniform(-9, 9)
        h = r * rnd.uniform(.6, 1)
        with at(x, y, z, rot=a, rx=rnd.uniform(12, 40)):
            lathe([(h * .13, 0), (h * .19, h * .34), (h * .15, h * .74), (.004, h)], m if i % 2 == 0 else 'plum', seg=5, bevel=.004)
    lump(x, y, z, (r * .34, r * .28, r * .2), 'plumD', .2, 3)


def mould(x, y, z, r, seed=0, m='moss'):
    rnd = random.Random(seed)
    for i in range(int(18 * r / .2)):
        a, d = rnd.uniform(0, math.tau), r * math.sqrt(rnd.random())
        k = rnd.uniform(.018, .05) * (1.2 - d / r * .6)
        ball(x + d * math.cos(a), y + d * math.sin(a), z, (k, k, k * .6), m if i % 4 else 'lime', sub=3)


# ------------------------------------------------------------------ boxes
@item('prizecrate')
def _():
    box(0, 0, .16, 1.8, 1.8, .3, 'woodD', bevel=.05)
    for i in range(5):  # slats
        box(-.66 + i * .33, 0, .32, .3, 1.7, .07, 'wood', bevel=.02)
        screws([(-.66 + i * .33, sy * .7) for sy in (-1, 1)], .36, .022, 'dark')
    with merged():
        for i in range(4):  # light between them
            box(-.495 + i * .33, 0, .315, .025, 1.6, .02, 'gAmber', bevel=0)
    for s in (-1, 1):
        box(0, s * .8, .37, 1.86, .2, .07, 'wood', bevel=.025)
        box(s * .8, 0, .37, .2, 1.44, .07, 'wood', bevel=.025)
        for t in (-1, 1):  # iron corners
            poly([(0, 0), (.4, 0), (.4, -.1), (.1, -.1), (.1, -.4), (0, -.4)], .42, .04, 'dark', x=s * .93, y=t * .93, rot={(-1, 1): 0, (1, 1): -90, (1, -1): 180, (-1, -1): 90}[(s, t)], bevel=.012)
            bolts([(s * .87, t * .87), (s * .6, t * .87), (s * .87, t * .6)], .45, .03, 'brass')
    for a in (0, 90):  # ribbon
        with at(rot=a):
            box(0, 0, .4 + a * .0004, .27, 1.88, .05, 'pepper', bevel=.012)
            for s in (-1, 1):
                box(s * .105, 0, .43 + a * .0004, .02, 1.88, .01, 'butter', bevel=0)
    # rosette
    for i in range(16):
        with at(0, 0, .46, rot=i * 22.5):
            poly(soft([(-.05, .1), (-.09, .34), (0, .4), (.09, .34), (.05, .1)], 3), 0 if i % 2 else .02, .035, 'pRed' if i % 2 else 'pButter', bevel=.008)
    for s in (-1, 1):
        poly([(s * .02, -.1), (s * .3, -.62), (s * .2, -.6), (s * .13, -.7), (s * -.08, -.14)][::s], .43, .035, 'pRed', bevel=.008)
    cyl(0, 0, .51, .24, .06, 'brass', bevel=.02)
    tor(0, 0, .54, .2, .014, 'copper')
    poly(star_pts(.17, .075), .55, .04, 'gAmber', bevel=.012)


@item('mysterydrop')
def _():
    out = [(-.6, .92), (.6, .92), (.92, .6), (.92, -.6), (.6, -.92), (-.6, -.92), (-.92, -.6), (-.92, .6)]
    poly(out, .14, .26, 'dark', bevel=.07)
    poly([(px * .88, py * .88) for px, py in out], .28, .1, 'oliveD', bevel=.035)
    bolts([(px * .93, py * .93) for px, py in out], .28, .042, 'chrome')
    for a in range(4):  # shock absorbers on every side
        with at(rot=a * 90):
            box(0, .84, .32, .62, .14, .16, 'gun', bevel=.035)
            chevrons(0, .84, .405, .56, .1, 5, 'amber')
            cyl(-.26, .68, .34, .045, .24, 'steel', axis='y'), cyl(.26, .68, .34, .045, .24, 'steel', axis='y')
    # the parachute it came down on, bunched up over the lid
    fuse('cloth', (0, .06, .36, (.62, .56, .13)), (-.4, .34, .36, (.28, .24, .12)), (.42, .3, .36, (.28, .26, .12)), (-.38, -.3, .36, (.3, .24, .11)), (.4, -.32, .35, (.28, .24, .11)), voxel=.03, amp=.13, freq=4)
    for i in range(10):  # folds
        a = math.tau * i / 10 + .3
        tube([(.3 * math.cos(a), .3 * math.sin(a), .47), (.46 * math.cos(a + .15), .44 * math.sin(a + .15), .45), (.66 * math.cos(a), .6 * math.sin(a), .36)], .045, 'cloth', r_end=.02)
    for s in (-1, 1):  # cords
        for t in (-1, 1):
            tube([(s * .2, t * .2, .5), (s * .5, t * .42, .5), (s * .74, t * .7, .38)], .018, 'cream')
            ball(s * .74, t * .7, .37, .045, 'brass')
    cyl(0, 0, .46, .36, .12, 'gun', bevel=.03)
    tor(0, 0, .52, .32, .03, 'brass')
    cyl(0, 0, .51, .29, .05, 'ink', bevel=.01)
    text(0, .0, .545, '?', .52, 'gAmber', d=.05)
    rivets(ringpts(.32, 8, .2), .54, .022, 'chrome')


# ------------------------------------------------------------------ shields, armour, helmets
@item('cactus')
def _():
    with merged():
        for a in range(0, 360, 30):  # its rim: a band of steel with clamps
            with at(rot=a):
                box(0, .84, .16, .12, .2, .16, 'gun', bevel=.025)
    tor(0, 0, .13, .86, .07, 'dark')
    lathe([(.8, 0), (.82, .08), (.68, .24), (.4, .34), (0, .37)], 'leaf', z=.05, axis='z', soft=True, seg=72)
    for i in range(10):  # ribs
        a = math.tau * i / 10
        tube([(.2 * math.cos(a), .2 * math.sin(a), .4), (.45 * math.cos(a), .45 * math.sin(a), .37), (.76 * math.cos(a), .76 * math.sin(a), .16)], .085, 'leaf' if i % 2 else 'leafD', r_end=.06)
        for k, r in enumerate((.34, .5, .66, .77)):  # spines
            x, y, z = r * math.cos(a), r * math.sin(a), .47 - r * r * .42
            ball(x, y, z, .032, 'cream', sub=3)
            for j in (-1, 0, 1):
                with at(x, y, z, rot=math.degrees(a) - 90 + j * 42, rx=26 + 20 * (j == 0)):
                    cone(0, .08 + .02 * k, 0, .016, .17 + .04 * k, 'bone', seg=8)
    for x, y, r, a in ((-.5, .5, .15, 38), (-.26, .66, .12, 14), (.62, -.4, .15, -122)):  # prickly pears
        with at(x, y, .42, rot=a):
            fuse('jam', (0, 0, 0, (r * .8, r * 1.1, r * .8)), voxel=.02, amp=.04)
            poly(star_pts(r * .4, r * .2, 6), r * .3, .03, 'lime', y=r * 1.05, bevel=.004)
            for j in range(5):
                ball(r * .5 * math.sin(j * 2.4), r * (.7 - j * .34), r * .72, .014, 'cream', sub=3)
    with at(.32, .34, .43):  # a flower
        for i in range(9):
            with at(rot=i * 40, rx=24):
                poly(soft([(0, 0), (.05, .08), (.045, .19), (0, .23), (-.045, .19), (-.05, .08)], 3), .02, .02, 'mochi' if i % 2 else 'peach', bevel=.006)
        ball(0, 0, .06, .06, 'gAmber')
    cyl(0, 0, .46, .2, .1, 'brass', bevel=.025)
    lens(0, 0, .52, .12, 'gGreen', 'dark', 6)


@item('moonlit')
def _():
    poly(rr(1.88, 2.88, .5), .08, .2, 'dark', bevel=.06)
    poly(rr(1.66, 2.66, .42), .18, .12, 'navy', bevel=.045)
    seam(rr(1.5, 2.5, .36), .245, 'gCyan', .012)
    bolts([(sx * .86, y) for sx in (-1, 1) for y in (-.9, -.45, 0, .45, .9)] + [(x, sy * 1.36) for x in (-.4, 0, .4) for sy in (-1, 1)], .2, .046, 'chrome')
    # the porthole is a moon
    cyl(0, .56, .28, .62, .12, 'gun', bevel=.035)
    tor(0, .56, .34, .56, .06, 'steel')
    cyl(0, .56, .33, .5, .05, 'ink', bevel=.01)
    ball(.0, .56, .33, (.46, .46, .1), 'glassD')
    poly(soft([(.16, .4), (-.12, .4), (-.36, .2), (-.42, -.06), (-.3, -.3), (-.04, -.42), (.2, -.36), (.0, -.24), (-.1, 0), (-.04, .24)], 4), .43, .07, 'gWhite', y=.56, x=.04, bevel=.03)
    for x, y, r in ((-.2, .12, .05), (-.24, -.12, .035), (-.12, -.26, .045)):
        ball(.04 + x, .56 + y, .47, (r, r, .012), 'cream')
    for x, y, r in ((.2, .74, .08), (.3, .44, .055), (.1, .34, .04)):
        poly(star_pts(r, r * .34, 4), .43, .03, 'gCyan', x=x, y=y, bevel=.005)
    for i in range(12):
        a = math.tau * i / 12
        bolts([(.56 * math.cos(a), .56 + .56 * math.sin(a))], .4, .034, 'brass')
    # the broth core that lights it, in a cage below, with leads up both sides
    poly(rr(.92, .84, .14), .3, .12, 'dark', y=-.72, bevel=.035)
    cyl(0, -.72, .38, .3, .08, 'brass', bevel=.02)
    ball(0, -.72, .4, (.22, .22, .16), 'gAmber')
    for a in range(0, 360, 60):
        with at(0, -.72, .42, rot=a):
            tube([(0, .28, 0), (0, .16, .15), (0, .02, .18)], .024, 'steel', r_end=.018)
    screws([(sx * .37, -.72 + sy * .33) for sx in (-1, 1) for sy in (-1, 1)], .37, .034, 'chrome')
    for s in (-1, 1):
        hose([(s * .44, -.62, .36), (s * .68, -.42, .38), (s * .72, .1, .36), (s * .6, .34, .36)], .05, 'copper', 'brass')
        for i in range(3):  # crescents down the flanks
            tor(s * .66, -.7 - i * .2, .28, .07, .018, 'chrome', arc=220, start=70 if s < 0 else -110)
    box(0, -1.24, .27, .7, .06, .05, 'gCyan', bevel=.015)


@item('spoiledshell')
def _():
    out = [(-.86, .5), (-.74, 1.0), (-.4, 1.3), (0, 1.38), (.4, 1.3), (.74, 1.0), (.86, .5), (.8, -.2), (.6, -.9), (.28, -1.3), (0, -1.38), (-.28, -1.3), (-.6, -.9), (-.8, -.2)]
    poly(soft(out, 4), .06, .14, 'plumD', bevel=.06)
    for i, (y, w, d) in enumerate(((-1.14, .3, .2), (-.92, .44, .22), (-.68, .56, .25), (-.42, .66, .28), (-.14, .73, .31), (.16, .77, .34), (.48, .78, .36))):
        plate_ = soft([(-w, .16), (-w * .5, .22), (0, .24), (w * .5, .22), (w, .16), (w * .92, -.1), (w * .4, -.18), (0, -.22), (-w * .4, -.18), (-w * .92, -.1)], 4)
        poly(plate_, d - .06, .16, 'plum' if i % 2 else 'leafD', y=y, bevel=.06)
        tube([(-w * .84, y - .09, d + .01), (-w * .4, y - .155, d + .025), (0, y - .19, d + .03), (w * .4, y - .155, d + .025), (w * .84, y - .09, d + .01)], .016, 'gGreen')
        for s in (-1, 1):
            cone(s * (w + .05), y - .02, .22, .05, .2, 'boneD', rot=-s * 112, seg=12)
    # it has burst along the back, and the crystals are coming through
    tube([(.05, 1.0, .46), (-.06, .6, .48), (.08, .2, .47), (-.05, -.2, .43), (.04, -.6, .38)], .06, 'gViolet', r_end=.02)
    for x, y, r, a, k in ((-.05, .56, .5, 14, 1), (.12, .1, .46, -22, 2), (-.1, -.36, .38, 20, 3), (.06, -.78, .28, -10, 4)):
        crystals(x, y, .42, r, k, lean=a)
    for x, y, r, k in ((-.5, .3, .18, 1), (.52, .5, .16, 2), (.42, -.4, .17, 3), (-.36, -.86, .12, 4), (.24, -1.08, .1, 5)):
        mould(x, y, .43 - abs(y - .4) * .12, r, k)
    fuse('plum', ([(-.56, .84, .3), (-.3, .98, .38), (0, 1.02, .4), (.3, .98, .38), (.56, .84, .3)], .2, .2), voxel=.03, amp=.06, freq=6)
    for s in (-1, 1):
        fuse('plum', (s * .56, 1.06, .42, (.22, .17, .15)), ([(s * .64, 1.14, .44), (s * .84, 1.24, .44), (s * .8, 1.38, .4)], .09, .02), ([(s * .5, 1.16, .44), (s * .56, 1.32, .44), (s * .72, 1.38, .4)], .07, .02), voxel=.018)
        ball(s * .56, 1.06, .56, .05, 'gGreen')
        drips(s * .56, .88, .4, .22, [(-.06, .16), (.07, .24)], 'lime', .036)
    cyl(0, .98, .56, .17, .1, 'rust', bevel=.02)
    lens(0, .98, .62, .11, 'gGreen', 'brass', 6)


@item('pressurehelm')
def _():
    lathe([(.82, 0), (.84, .06), (.8, .2), (.72, .36), (.5, .52), (.3, .58), (0, .6)], 'chrome', y=-.22, z=.06, soft=True, seg=72)
    tor(0, -.2, .06, .85, .055, 'dark', axis='y')
    for a in range(-60, 61, 30):  # clamps along the rim
        t = math.radians(a)
        with at(.84 * math.sin(t), -.2, .06 + .84 * math.cos(t), ry=a):
            box(0, .04, 0, .12, .24, .07, 'gun', bevel=.02)
            cyl(0, -.1, .03, .045, .1, 'red', axis='y', bevel=.01)
            bolts([(0, .1)], .05, .028, 'brass')
    # visor: three lit slots
    poly(soft([(-.46, .1), (.46, .1), (.5, -.02), (.36, -.12), (-.36, -.12), (-.5, -.02)], 4), .82, .07, 'dark', y=.03, bevel=.025)
    for i in (-1, 0, 1):
        box(i * .27, .03, .87, .2, .06, .03, 'gRed', bevel=.012)
    # lid gear: weight, gauge, valve
    cyl(0, .34, .34, .12, .1, 'gun', axis='y', bevel=.02)
    lathe([(.07, 0), (.1, .02), (.1, .1), (.05, .13)], 'red', y=.35, z=.34)
    gauge(-.36, .2, .66, .13, 'brass', a=130)
    valve(.38, .2, .68, .1, 'red')
    for s in (-1, 1):  # ear handles
        tube([(s * .76, .0, .2), (s * .91, .06, .2), (s * .91, -.2, .2), (s * .78, -.22, .2)], .05, 'redD')
        rivets([(s * .77, .0), (s * .79, -.22)], .28, .028, 'brass')
    steam(-.12, .2, .7, .9), steam(.12, .2, .7, 1.0)
    crystals(.62, -.02, .6, .24, 3, lean=-40, spikes=4)


@item('crownroast')
def _():
    lathe([(.52, 0), (.72, .03), (.76, .16), (.7, .28), (.5, .32), (.4, .2)], 'meat', y=-.1, z=.06, axis='z', soft=True, seg=72)
    n = 13
    for i in range(n):  # ribs stand all the way round, each in a paper frill
        a = math.tau * (i + .5) / n
        c, s = math.cos(a), math.sin(a)
        x, y = .6 * c, -.1 + .6 * s
        fuse('crust', (x, y, .26, (.13, .13, .17)), voxel=.03, amp=.07, freq=6)
        X, Y = .8 * c, -.02 + .78 * s
        tube([(x, y, .32), ((x + X) / 2, (y + Y) / 2, .44), (X, Y, .46)], .05, 'bone', r_end=.042)
        with at(X, Y, .47, rot=math.degrees(a) - 90):
            for k in range(6):
                with at(rot=(k - 2.5) * 22):
                    poly(soft([(-.016, 0), (-.026, .1), (0, .13), (.026, .1), (.016, 0)], 2), .0 + .008 * (k % 2), .014, 'pCream' if k % 2 else 'white', bevel=.003)
            tor(0, 0, 0, .045, .016, 'brass', axis='y')
    tor(0, -.1, .4, .5, .05, 'brass')  # the band that makes it a crown
    for i in range(8):
        a = math.tau * i / 8 + .39
        ball(.5 * math.cos(a), -.1 + .5 * math.sin(a), .45, .055, ('jam', 'gCyan')[i % 2])
    # stuffing, herbs and a cooling core
    fuse('bread', (0, -.1, .22, (.4, .4, .16)), voxel=.03, amp=.16, freq=7)
    for x, y, a in ((-.2, .06, 30), (.2, .1, -36), (-.08, -.34, 150), (.24, -.28, -130)):
        veg(x, y, .38, .6, a)
    for x, y in ((-.26, -.16), (.3, -.08), (.02, .2), (.08, -.4)):
        ball(x, y, .38, .06, 'berry')
        shine(x - .02, y + .02, .43, .016, .01)
    cyl(0, -.1, .38, .18, .08, 'dark', bevel=.02)
    lens(0, -.1, .43, .12, 'gCyan', 'brass', 6)


# ------------------------------------------------------------------ tools and instruments
@item('caddy')
def _():
    box(0, -.08, .12, 1.84, 1.6, .2, 'woodD', bevel=.05)
    for s in (-1, 1):
        box(s * .87, -.08, .26, .12, 1.62, .4, 'wood', bevel=.03)
        box(0, -.08 + s * .78, .24, 1.84, .12, .36, 'wood', bevel=.03)
        box(s * .87, .5, .48, .16, .3, .06, 'steel', bevel=.015)
        screws([(s * .87, .42), (s * .87, .58)], .52, .03, 'brass')
    box(0, -.08, .22, .09, 1.5, .3, 'wood', bevel=.02), box(0, -.08, .22, 1.7, .09, .3, 'wood', bevel=.02)
    for x, y, m, k in ((-.42, .3, 'pepper', 0), (.42, .3, 'pButter', 1), (-.42, -.46, 'lime', 2), (.42, -.46, 'pCream', 3)):  # cans, seen from above
        with at(x, y - .1, .14, rx=-34):  # leaning back, so the label shows
            lathe([(.27, 0), (.29, .02), (.29, .44), (.27, .46)], 'chrome', axis='z', seg=56)
            lathe([(.297, .08), (.297, .38)], m, axis='z', seg=56, bevel=0)
            lathe([(.302, .2), (.302, .25)], 'pRedD' if k != 0 else 'pButter', axis='z', seg=56, bevel=0)
            tor(0, 0, .46, .27, .028, 'chrome')
            cyl(0, 0, .44, .255, .03, 'chrome', bevel=.008)
            tor(0, 0, .458, .18, .009, 'gun')
            with at(0, 0, .47, rot=k * 80 + 20):
                tor(0, .06, .02, .06, .016, 'brass', squash=1.3)
                ball(0, -.04, .01, .03, 'brass')
    # carrying handle
    tube([(-.87, .56, .46), (-.8, .84, .5), (-.5, .88, .52), (.5, .88, .52), (.8, .84, .5), (.87, .56, .46)], .05, 'steel')
    cyl(0, .88, .52, .075, .62, 'leather', axis='x', bevel=.02)
    for i in range(5):
        tor(-.24 + i * .12, .88, .52, .078, .012, 'leatherD', axis='x')
    poly(rr(.5, .2, .04), .44, .03, 'brass', y=-.86, bevel=.01)
    text(0, -.86, .46, 'CANS', .13, 'ink')


@item('crook')
def _():
    lathe([(.05, 0), (.075, .06), (.07, 1.5), (.062, 2.75)], 'wood', y=-1.9, z=.18, soft=True)
    lathe([(.0, 0), (.05, .05), (.085, .18), (.085, .3)], 'steel', y=-1.95, z=.18)
    pts = [(0, .8, .18), (0, 1.16, .18), (-.13, 1.42, .18), (-.08, 1.76, .18), (.16, 1.84, .18), (.33, 1.62, .18), (.26, 1.36, .18), (.12, 1.32, .18)]
    tube(pts, .085, 'steel', r_end=.04)
    tube([(x, y, z + .075) for x, y, z in pts[1:]], .014, 'chrome', r_end=.006)
    ball(.12, 1.32, .18, .06, 'brass')
    for y, m in ((.76, 'brass'), (1.02, 'brass'), (-1.52, 'brass')):
        tor(0, y, .18, .088, .026, m, axis='y')
    lathe([(.09, 0), (.1, .02), (.1, .2), (.09, .22)], 'dark', y=.78, z=.18)
    bolts([(0, .89)], .285, .03, 'brass')
    wrap(-.62, .1, .078, 'leather', z=.18, w=.075, ends='brass')
    # whetstone and a cow bell, tied on
    tube([(-.06, .6, .24), (-.2, .5, .26), (-.24, .36, .26)], .018, 'leatherD')
    with at(-.24, .2, .24, rot=8):
        box(0, 0, 0, .17, .36, .09, 'boneD', bevel=.02)
        box(0, .1, 0, .185, .05, .1, 'leatherD', bevel=.01)
    tube([(.06, .62, .24), (.2, .56, .27), (.24, .44, .28)], .018, 'leatherD')
    lathe([(.15, 0), (.13, .03), (.1, .2), (.04, .24)], 'brass', x=.25, y=.18, z=.24)
    ball(.25, .17, .24, .045, 'dark')
    for i in range(5):  # noodles left from the mop
        x = -.05 + i * .025
        tube([(x, -.7, .25), (x * 2.4, -.95, .27), (x * 2 + .04 * (-1) ** i, -1.25 - .05 * (i % 3), .24)], .022, 'dough', r_end=.014)
    tor(0, -.72, .18, .095, .025, 'redD', axis='y')


@item('brothcore')
def _():
    poly(ringpts(.44, 8, math.pi / 8), .08, .12, 'dark', bevel=.04)
    bolts(ringpts(.39, 8, math.pi / 8), .155, .03, 'brass')
    tor(0, 0, .16, .3, .035, 'copper')
    with at(0, 0, .26, rot=45, rx=20, ry=20):  # a stock cube that never dissolves
        box(0, 0, 0, .34, .34, .34, 'syrup', bevel=.05)
        for s in (-1, 1):
            box(0, s * .165, .1, .24, .02, .1, 'gAmber', bevel=.006), box(s * .165, 0, .1, .02, .24, .1, 'gAmber', bevel=.006)
        box(0, 0, .172, .2, .2, .016, 'gWhite', bevel=.006)
        for x, y in ((-.1, .11), (.12, -.08), (.09, .12), (-.12, -.09)):
            ball(x, y, .172, (.022, .016, .01), 'leaf', sub=3)
    for a in range(45, 360, 90):  # claws
        with at(rot=a):
            tube([(0, .4, .16), (0, .36, .36), (0, .2, .44)], .045, 'brass', r_end=.02)
            ball(0, .4, .17, .05, 'brass')
    shine(-.1, .1, .47, .04, .02, 40)


@item('whistle')
def _():
    lathe([(.14, 0), (.16, .04), (.16, 2.1), (.13, 2.16)], 'copper', x=-1.3, y=-.18, z=.2, axis='x')  # steam main
    for x in (-1.2, -.5, .2, .8):
        cyl(x, -.18, .2, .19, .07, 'brass', axis='x', bevel=.015)
    for i, (x, h) in enumerate(((-.86, .34), (-.16, .44), (.5, .36))):  # three bells
        cyl(x, .0, .22, .05, .1, 'steel', axis='y')
        lathe([(.12, 0), (.15, .03), (.15, .09), (.08, .1), (.08, .13), (.14, .14), (.15, h - .06), (.12, h - .02), (.05, h)], 'brass', x=x, y=.0, z=.22)
        box(x, .12, .34, .2, .035, .06, 'ink', bevel=.005)
        ball(x, h + .01, .22, .035, 'copper')
        shine(x - .05, h * .6, .37, .02, .07, 0)
    lathe([(.16, 0), (.2, .06), (.34, .36), (.4, .5), (.42, .54), (.36, .54), (.24, .3), (.1, .2)], 'brass', x=.86, y=-.02, z=.2, axis='x', seg=64)  # horn
    cyl(1.1, -.02, .2, .22, .04, 'ink', axis='x', bevel=0)
    tor(1.38, -.02, .2, .41, .025, 'copper', axis='x')
    gauge(-1.16, .2, .26, .15, 'brass', a=110)
    cyl(-1.16, .03, .22, .04, .1, 'steel', axis='y')
    valve(-.5, -.2, .42, .12, 'red')
    tube([(.16, .3, .24), (.2, .16, .32), (.14, -.1, .4), (.18, -.32, .4)], .014, 'steel')  # pull chain
    ball(.18, -.36, .4, (.05, .065, .05), 'redD')
    for x, y, k in ((-.86, .38, .3), (.5, .38, .3)):
        tube([(x + .06, y - .02, .26), (x + .1, y + .04, .26), (x + .02, y + .08, .26)], .022, 'white', r_end=.006)
    for x in (-1.0, .1):  # brackets
        box(x, -.38, .14, .24, .12, .2, 'dark', bevel=.025)
        screws([(x - .07, -.38), (x + .07, -.38)], .25, .025, 'chrome')


@item('flourgolem')
def _():
    fuse('cloth', (-.1, -.08, .18, (.62, .36, .24)), (-.5, -.12, .16, (.3, .3, .2)), (.3, -.1, .17, (.34, .32, .22)), (-.08, .2, .2, (.34, .16, .16)), voxel=.03, amp=.05, freq=4)
    fuse('cloth', (-.08, .38, .2, (.2, .07, .13)), ([(-.24, .44, .2), (.08, .42, .2)], .05, .05), voxel=.02, amp=.1, freq=9)  # its topknot
    tor(-.08, .3, .2, .17, .035, 'leather', axis='y')
    stitches([(-.6, .08), (-.3, .02), (.0, .04)], .42, 'ink', .09, .014, cross=.05)
    poly(rr(.46, .22, .03), .42, .015, 'pRed', x=-.06, y=-.26, bevel=.004)
    text(-.06, -.26, .435, 'FLOUR', .12, 'cream')
    for s in (-1, 1):  # eyes deep in the sacking
        cyl(-.08 + s * .17, .0, .4, .085, .05, 'dark', bevel=.015)
        ball(-.08 + s * .17, .0, .42, (.055, .055, .03), 'gAmber')
        tube([(-.08 + s * .3, .1, .4), (-.08 + s * .1, .08, .43)], .026, 'leatherD', r_end=.016)
    for s in (-1, 1):  # dough arms that end in fists
        fuse('dough', ([(-.08 + s * .6, .0, .2), (-.08 + s * .78, -.12, .28), (-.08 + s * .74, -.3, .34)], .08, .09), (-.08 + s * .72, -.34, .36, (.13, .11, .11)), voxel=.02, amp=.05)
        for k in range(3):
            tube([(-.08 + s * .72 - .07 + k * .06, -.3, .46), (-.08 + s * .72 - .07 + k * .06, -.41, .45)], .014, 'crumb')
    with at(.8, .22, .3, rot=-30):  # scoop of flour
        lathe([(.02, 0), (.1, .03), (.12, .12), (.11, .22)], 'steel', y=-.12, arc=(180, 360))
        fuse('white', (0, .04, .03, (.09, .1, .06)), voxel=.015, amp=.1, freq=9)
        cyl(0, -.19, 0, .025, .12, 'wood', axis='y')
    rnd = random.Random(3)
    for i in range(26):  # dust
        a = rnd.uniform(0, math.tau)
        k = rnd.uniform(.012, .035)
        ball(-.05 + .78 * math.cos(a), -.05 + .4 * math.sin(a), .1 + rnd.uniform(0, .2), k, 'white', sub=3)


@item('brass')
def _():
    lathe([(.05, 0), (.055, 1.5), (.08, 1.9), (.16, 2.24), (.3, 2.44), (.4, 2.52), (.42, 2.55), (.36, 2.54), (.2, 2.34), (.05, 2.0)], 'brass', x=-1.18, y=.02, z=.24, axis='x', seg=64)  # the long tube and its bell
    tor(1.35, .02, .24, .41, .024, 'copper', axis='x')
    cyl(1.12, .02, .24, .2, .03, 'ink', axis='x', bevel=0)
    lathe([(.1, 0), (.09, .03), (.04, .1), (.05, .2)], 'chrome', x=-1.36, y=.02, z=.24, axis='x')
    tube([(.5, .0, .16), (.72, -.06, .15), (.74, -.28, .15), (.5, -.38, .16), (-.7, -.38, .16), (-.96, -.3, .16), (-.96, -.1, .16), (-.72, -.03, .18)], .05, 'brass')
    tube([(-.36, -.36, .2), (-.5, -.12, .22), (-.3, .0, .24)], .04, 'copper')
    for i, x in enumerate((-.24, .0, .24)):  # valves
        lathe([(.09, 0), (.095, .03), (.095, .52), (.08, .56), (.05, .58)], 'brass', x=x, y=-.42, z=.3)
        for y in (-.38, -.16, .08):
            tor(x, y, .3, .096, .014, 'copper', axis='y')
        k = (.0, .06, .02)[i]
        cyl(x, .2 + k, .3, .022, .14, 'chrome', axis='y')
        cyl(x, .29 + k, .3, .065, .035, 'bone', axis='y', bevel=.01)
        shine(x - .04, -.12, .4, .014, .12, 0)
    with at(-.64, -.14, .32, rot=-8):  # a mess tin lid for a mute, hung from the tube
        tube([(0, .18, 0), (0, .1, .03)], .012, 'leather')
        cyl(0, -.04, .02, .15, .04, 'steel', bevel=.012)
        tor(0, -.04, .045, .11, .01, 'chrome')
        poly(star_pts(.07, .03), .05, .015, 'red', y=-.04, bevel=.004)
    poly([(-.04, 0), (.38, 0), (.36, -.2), (.28, -.15), (.2, -.23), (.12, -.15), (.03, -.22), (-.02, -.14)], .2, .03, 'pRedD', x=.38, y=-.04, bevel=.008)  # pennant
    stitches([(.37, -.07), (.74, -.07)], .225, 'brass', .05, .009)
    for x, y in ((.5, .24), (.74, .3)):  # notes
        ball(x, y, .4, (.05, .038, .02), 'ink', rot=20)
        tube([(x + .04, y + .01, .41), (x + .05, y + .13, .41)], .01, 'ink', smooth=False)


@item('samovar')
def _():
    lathe([(.3, 0), (.34, .03), (.32, .1), (.18, .17), (.16, .25)], 'brass', y=-.94, z=.24)
    for s in (-1, 1):
        ball(s * .26, -.93, .34, .055, 'brass')
    lathe([(.16, 0), (.3, .08), (.38, .28), (.4, .5), (.35, .74), (.22, .86), (.24, .9)], 'copper', y=-.72, z=.24, soft=True, seg=64)
    for h, r in ((.18, .345), (.5, .4), (.76, .345)):
        tor(0, -.72 + h, .24, r, .02, 'brass', axis='y')
    with merged():  # gadroons
        for i in range(9):
            t = math.radians(-64 + i * 16)
            tube([(.33 * math.sin(t), -.52, .24 + .33 * math.cos(t)), (.4 * math.sin(t), -.34, .24 + .4 * math.cos(t)), (.395 * math.sin(t), -.24, .24 + .395 * math.cos(t))], .022, 'brass', r_end=.01)
    cyl(0, -.1, .6, .13, .05, 'dark', bevel=.012)
    lens(0, -.1, .62, .085, 'gAmber', 'brass')
    cyl(0, -.44, .66, .035, .14, 'brass', axis='z')  # tap
    tube([(0, -.44, .72), (0, -.52, .73), (0, -.6, .72)], .03, 'brass')
    box(0, -.4, .74, .16, .035, .035, 'redD', bevel=.01)
    ball(0, -.68, .72, (.024, .04, .024), 'soup')
    for s in (-1, 1):
        tube([(s * .36, -.02, .24), (s * .455, .02, .24), (s * .455, -.24, .24), (s * .38, -.28, .24)], .03, 'wood')
    lathe([(.24, 0), (.25, .03), (.14, .1), (.12, .16)], 'brass', y=.16, z=.24)
    # teapot keeping warm on top
    lathe([(.1, 0), (.19, .06), (.22, .16), (.17, .28), (.08, .31)], 'white', y=.32, z=.24, soft=True)
    for a in (-34, 0, 34):
        t = math.radians(a)
        ball(.21 * math.sin(t), .48, .24 + .21 * math.cos(t), (.03, .03, .012), 'berry')
    tube([(.18, .42, .24), (.29, .48, .24), (.33, .58, .24)], .035, 'white', r_end=.022)
    tube([(-.18, .56, .24), (-.31, .56, .24), (-.29, .42, .24), (-.18, .4, .24)], .022, 'white')
    lathe([(.1, 0), (.09, .03), (.02, .05)], 'white', y=.62, z=.24)
    ball(0, .69, .24, .03, 'brass')
    steam(.3, .62, .28, .9), steam(-.06, .72, .28, .9)


def heartpts(k):
    return soft([(0, -.86 * k), (.42 * k, -.5 * k), (.8 * k, -.02 * k), (.84 * k, .38 * k), (.6 * k, .68 * k), (.28 * k, .68 * k), (0, .42 * k), (-.28 * k, .68 * k), (-.6 * k, .68 * k), (-.84 * k, .38 * k), (-.8 * k, -.02 * k), (-.42 * k, -.5 * k)], 5)


def heartpot(shell_, rim, broth, foam, organ, vein, lid):
    poly(heartpts(1.05), .12, .22, shell_, y=.04, bevel=.08)
    tube([(x, y + .04, .26) for x, y in heartpts(1.02)], .06, rim, closed=True, smooth=False)
    poly(heartpts(.92), .24, .05, broth, y=.04, bevel=.01)
    tube([(x, y + .04, .27) for x, y in heartpts(.88)], .014, foam, closed=True, smooth=False)
    bolts([(x, y + .04) for x, y in heartpts(1.02)[2::6]], .33, .034, 'brass')
    fuse(organ, (-.2, .1, .3, (.27, .28, .2)), (.2, .08, .3, (.26, .28, .2)), (0, -.18, .3, (.25, .26, .19)), (.02, -.38, .28, (.11, .13, .1)), voxel=.022, amp=.05, freq=5)
    for pts in ([(-.36, .2), (-.22, .02), (-.26, -.16), (-.12, -.34)], [(-.22, .02), (-.06, -.06)], [(.36, .16), (.26, -.04), (.24, -.24)], [(.26, -.04), (.1, -.14)]):
        tube([(x, y, .49 - (x * x + y * y) * .4) for x, y in pts], .026, vein, r_end=.01)
    for s in (-1, 1):
        lathe([(.08, 0), (.085, .2), (.11, .22), (.11, .27)], 'steel' if s < 0 else 'copper', x=s * .13, y=.3, z=.34, rot=-s * 14)
        with at(s * .92, .3, .22, rot=-s * 90):  # handles
            tube([(-.14, -.05, 0), (-.12, .015, .03), (.12, .015, .03), (.14, -.05, 0)], .038, lid)


@item('stockpot')
def _():
    heartpot('steel', 'chrome', 'soup', 'butter', 'meat', 'jam', 'redD')
    for x, y, a in ((-.62, .36, 30), (.6, .3, -50), (.36, -.42, 80)):
        veg(x, y, .3, .55, a)
    for x, y, m, r in ((-.54, .06, 'peach', .08), (.58, .0, 'peach', .08), (-.36, -.34, 'butter', .07), (.0, .42, 'peach', .06)):
        cyl(x, y, .28, r, .05, m, bevel=.014)
    lens(.02, .02, .47, .11, 'gAmber', 'brass', 6)
    hose([(-.17, .54, .38), (-.34, .78, .36), (-.66, .78, .34), (-.78, .56, .32)], .045, 'redD', 'brass')
    hose([(.18, .54, .38), (.3, .8, .36), (.64, .8, .34), (.78, .56, .32)], .045, 'copper', 'brass')
    steam(-.46, .3, .34, 1.1), steam(.46, .3, .34, 1.1)


@item('spoiledheart')
def _():
    heartpot('rust', 'dark', 'plum', 'gViolet', 'plumD', 'gGreen', 'dark')
    for x, y, r, a, k in ((-.4, .34, .42, 34, 1), (.44, .22, .4, -40, 2), (.16, -.42, .32, -160, 5), (-.42, -.18, .3, 110, 7)):
        crystals(x, y, .36, r, k, lean=a)
    for x, y, r, k in ((-.6, .1, .12, 1), (.6, -.06, .12, 2), (.0, .5, .1, 3), (-.18, -.5, .1, 4)):
        mould(x, y, .3, r, k)
    lens(.02, .02, .47, .11, 'gGreen', 'rust', 6)
    hose([(-.17, .54, .38), (-.34, .78, .36), (-.66, .78, .34), (-.78, .56, .32)], .045, 'rubber', 'brass')
    drips(-.5, -.46, .3, .3, [(-.08, .2), (.1, .3)], 'plum', .04)
    drips(.46, -.44, .3, .3, [(-.1, .32), (.08, .18)], 'plum', .04)


# ------------------------------------------------------------------ small things
@item('lens')
def _():
    with at(.02, .06, .1):
        lathe([(.26, 0), (.33, .02), (.35, .08), (.34, .14), (.29, .17), (.26, .14)], 'brass', axis='z', seg=56)
        ball(0, 0, .07, (.28, .28, .1), 'glassD')
        for i, m in enumerate(('gAmber', 'gGreen', 'gCyan', 'gViolet', 'gRed', 'gWhite')):  # one flavour in every facet
            a0, a1 = math.tau * (i + .06) / 6, math.tau * (i + .94) / 6
            poly([(.07 * math.cos(a0), .07 * math.sin(a0)), (.23 * math.cos(a0), .23 * math.sin(a0)), (.25 * math.cos((a0 + a1) / 2), .25 * math.sin((a0 + a1) / 2)), (.23 * math.cos(a1), .23 * math.sin(a1)), (.07 * math.cos(a1), .07 * math.sin(a1))], .15, .03, m, bevel=.01)
        cyl(0, 0, .17, .055, .04, 'brass', bevel=.012)
        with merged():
            for x, y in ringpts(.345, 20):
                ball(x, y, .1, .022, 'copper', sub=3)
        shine(-.12, .14, .2, .06, .026, 40)
    with at(.27, -.2, .16, rot=48):  # its handle is a spoon
        tube([(0, 0, 0), (0, -.14, .01)], .03, 'chrome', r_end=.022)
        ball(0, -.2, .0, (.055, .075, .03), 'chrome')
    tube([(-.26, .3, .16), (-.4, .38, .14), (-.44, .2, .12), (-.38, .02, .12), (-.44, -.16, .12), (-.32, -.34, .12), (-.12, -.42, .12)], .014, 'copper')


@item('sugar')
def _():
    with at(0, .02, 0, s=.88):
        rnd = random.Random(8)
        lathe([(.05, 0), (.05, 1.5)], 'wood', x=-.86, y=-.3, z=.12, axis='x', rot=8)
        for i in range(30):  # rock sugar grown along the stick
            t = i / 30
            x, y = -.48 + 1.1 * t, -.22 + .2 * t + rnd.uniform(-.06, .06)
            a, h = rnd.uniform(-70, 70) + (180 if i % 3 == 0 else 0), rnd.uniform(.18, .44) * (1 - .45 * abs(t - .5))
            with at(x, y, .16 + rnd.uniform(0, .14), rot=a, rx=rnd.uniform(-10, 40)):
                lathe([(h * .16, 0), (h * .24, h * .3), (h * .22, h * .76), (h * .1, h), (.004, h * 1.02)], ('ice', 'mochi', 'snow', 'ice')[i % 4], seg=6, bevel=.006)
        for x, y in ((-.3, -.1), (.1, .02), (.44, .1)):
            ball(x, y, .3, (.09, .09, .06), 'gWhite')
        for x, y, r in ((-.42, .3, .07), (.7, .3, .08), (.3, -.36, .05), (-.1, .38, .05)):
            poly(star_pts(r, r * .3, 4), .5, .02, 'gWhite', x=x, y=y, bevel=.003)
        tor(-.62, -.26, .12, .065, .02, 'redD', axis='x', rot=8)


@item('second')
def _():
    lathe([(.4, 0), (.43, .03), (.43, .08), (.37, .09), (.33, .06)], 'white', y=-.02, z=.03, axis='z', seg=56)
    tor(0, -.02, .11, .4, .014, 'berry')
    cyl(0, -.02, .12, .29, .08, 'brass', bevel=.02)
    cyl(0, -.02, .165, .245, .02, 'pCream', bevel=.004)
    for i in range(12):
        with at(0, -.02, .18, rot=-i * 30):
            box(0, .2, 0, .022 if i % 3 == 0 else .012, .05 if i % 3 == 0 else .03, .012, 'ink', bevel=0)
    poly([(.0, .0)] + [(.17 * math.sin(math.radians(a)), .17 * math.cos(math.radians(a))) for a in range(0, 61, 12)][::-1], .18, .008, 'pAmber', y=-.02, bevel=0)
    for a, l, w in ((0, .19, .02), (-60, .14, .028)):
        with at(0, -.02, .195, rot=a):
            box(0, l / 2, 0, w, l, .014, 'red', bevel=.004)
    cyl(0, -.02, .205, .03, .03, 'brass', bevel=.008)
    tube([(-.24, .13, .2), (-.3, .3, .2), (-.12, .42, .2), (.06, .38, .2)], .028, 'gAmber', r_end=.02)  # round again
    poly([(.04, .47), (.2, .37), (.04, .28)], .2, .04, 'gAmber', bevel=.01)
    for s in (-1, 1):  # fork and knife
        cyl(s * .44, -.06, .12, .02, .5, 'chrome', axis='y')
    for k in (-1, 0, 1):
        box(-.44 + k * .02, .25, .12, .012, .12, .02, 'chrome', bevel=.003)
    poly([(-.02, 0), (.02, 0), (.028, .18), (-.01, .24), (-.02, .2)], .12, .02, 'chrome', x=.44, y=.16, bevel=.005)


@item('slowcooker')
def _():
    lathe([(.3, 0), (.37, .03), (.41, .14), (.41, .38), (.37, .42)], 'pepper', y=-.43, z=.18, seg=56)
    tor(0, -.4, .18, .33, .028, 'dark', axis='y'), tor(0, -.02, .18, .39, .026, 'chrome', axis='y')
    lathe([(.36, 0), (.33, .08), (.2, .15), (.05, .18)], 'glass', y=.0, z=.18, soft=True)
    lathe([(.33, 0), (.3, .06), (.0, .08)], 'soup', y=.0, z=.18)
    ball(0, .22, .18, .05, 'dark')
    for s in (-1, 1):
        box(s * .42, -.12, .2, .09, .07, .1, 'dark', bevel=.02)
    cyl(0, -.24, .57, .12, .05, 'chrome', bevel=.015)
    cyl(0, -.24, .605, .08, .04, 'dark', bevel=.012)
    box(.02, -.2, .632, .02, .07, .014, 'gAmber', rot=-24, bevel=.002)
    with merged():
        for i in range(7):
            t = math.radians(-120 + i * 40)
            ball(.155 * math.sin(t), -.24 + .155 * math.cos(t), .57, .014, 'cream', sub=3)
    ball(.25, -.32, .49, .03, 'gRed')
    steam(-.18, .22, .3, .85), steam(.16, .2, .3, .9)


@item('loosescrap')
def _():
    rnd = random.Random(12)
    for i in range(9):
        a, r = i * 2.4, .1 + .26 * math.sqrt(i / 9)
        with at(r * math.cos(a), -.06 + r * .8 * math.sin(a), .08 + .016 * (9 - i), rot=rnd.uniform(0, 360), rx=rnd.uniform(-24, 24), ry=rnd.uniform(-20, 20)):
            m, n = ('brass', 'steel', 'copper')[i % 3], ('copper', 'gun', 'brass')[i % 3]
            cyl(0, 0, 0, .13, .035, m, bevel=.01, seg=32)
            tor(0, 0, .018, .1, .008, n)
            poly(star_pts(.05, .022), .02, .01, n, bevel=.002)
    gear(-.16, .18, .24, .19, 9, 'gun', .07, 10, 'brass')
    with at(.18, .1, .26, rot=38):
        cyl(0, 0, 0, .11, .08, 'steel', seg=6, bevel=.014), cyl(0, 0, .035, .055, .03, 'ink', seg=24, bevel=0)
    with at(.12, -.28, .22, rot=-62):  # a bent screw and half a fork
        tube([(0, -.2, 0), (0, 0, .02), (.05, .16, .02)], .026, 'chrome', rib=(.2, .035))
        cyl(.06, .2, .02, .055, .05, 'chrome', axis='y', seg=6, bevel=.01)
    with at(-.26, -.22, .22, rot=30):
        box(0, -.06, 0, .05, .2, .025, 'chrome', bevel=.008), box(0, .06, 0, .14, .05, .025, 'chrome', bevel=.01)
        for k, h in ((-.052, .12), (-.017, .06), (.018, .13), (.052, .1)):
            box(k, .08 + h / 2, 0, .02, h, .022, 'chrome', bevel=.005)
    shine(.3, .28, .3, .03, .014, 30)


@item('snowcone')
def _():
    box(0, -.9, .14, .84, .14, .24, 'wood', bevel=.03)
    for s in (-1, 1):
        cyl(s * .33, -.02, .1, .03, 1.7, 'chrome', axis='y')
        ball(s * .33, .86, .1, .045, 'red')
    for i in range(6):  # striped awning
        x = -.375 + i * .15
        m = 'pRed' if i % 2 == 0 else 'pCream'
        poly([(x * .84 - .063, .18), (x * .84 + .063, .18), (x + .075, -.06), (x - .075, -.06)], .26, .05, m, y=.68, bevel=.01)
        cyl(x, .62, .26, .075, .05, m, bevel=.01, seg=28)
    box(0, .87, .26, .7, .06, .08, 'brass', bevel=.015)
    # the cone
    poly([(-.24, .3), (.24, .3), (.03, -.46), (-.03, -.46)], .24, .12, 'pCream', y=-.3, bevel=.045)
    for k in range(3):
        poly([(-.1 + k * .11, .3), (-.04 + k * .11, .3), (.004 + k * .012, -.38), (-.008 + k * .012, -.38)], .305, .012, 'pRed', y=-.3, bevel=0)
    fuse('snow', (0, .12, .26, (.3, .24, .2)), (-.14, .06, .28, (.16, .14, .16)), (.14, .06, .28, (.16, .14, .16)), (0, .3, .26, (.18, .12, .14)), voxel=.016, amp=.09, freq=13)
    for x, y, m, a in ((-.14, .16, 'gRed', 24), (.0, .27, 'gAmber', 0), (.15, .15, 'gCyan', -24)):  # syrups
        lump(x, y, .38, (.12, .13, .08), {'gRed': 'jam', 'gAmber': 'peach', 'gCyan': 'berryL'}[m], .16, 5, rot=a)
    rnd = random.Random(2)
    for i in range(22):
        a, r = rnd.uniform(0, math.tau), .27 * math.sqrt(rnd.random())
        rock(r * math.cos(a), .14 + r * .8 * math.sin(a), .46 - r * .5, rnd.uniform(.014, .028), 'ice', sub=2)
    with at(.16, .28, .34, rot=-22):
        tube([(0, 0, 0), (0, .2, .02)], .018, 'pRed', smooth=False)
    tor(0, -.3, .3, .2, .022, 'chrome', squash=.3)
    poly(rr(.44, .15, .03), .27, .03, 'brass', y=-.9, bevel=.008)
    text(0, -.9, .29, 'ICE', .12, 'ink')


@item('contract')
def _():
    with at(-.03, .01, 0, rot=8, s=.97):
        poly(rr(.6, .74, .02), .08, .03, 'pCream', bevel=.006)
        for y in (.38, -.38):  # rolled ends
            cyl(0, y, .12, .055, .66, 'pCream', axis='x', bevel=.01)
            for s in (-1, 1):
                cyl(s * .35, y, .12, .032, .06, 'wood', axis='x', bevel=.01)
        box(0, .24, .1, .4, .055, .008, 'pRedD', bevel=.001)
        with merged():
            for i in range(5):
                box(-.03 * (i % 2), .14 - i * .065, .1, .46 - .06 * (i % 2), .014, .006, 'ink', bevel=0)
        tube([(-.24, -.24, .1), (-.16, -.2, .1), (-.12, -.28, .1), (-.06, -.2, .1), (.0, -.25, .1), (.04, -.23, .1)], .008, 'berry')
    for s in (-1, 1):
        poly([(0, 0), (.08, -.02), (.07 + s * .05, -.24), (.02 + s * .05, -.19), (-.03 + s * .05, -.24)], .12, .02, 'pRed', x=.18 + s * .02, y=-.18, bevel=.003)
    cyl(.2, -.16, .15, .11, .05, 'jam', bevel=.02, seg=28)
    ball(.28, -.22, .14, (.05, .04, .025), 'jam')
    poly(star_pts(.06, .028), .18, .015, 'pepper', x=.2, y=-.16, bevel=.004)
    with at(.3, .16, .2, rot=-32):  # pen
        tube([(0, -.26, -.02), (0, -.16, 0)], .008, 'chrome', r_end=.03)
        cyl(0, .06, .0, .032, .44, 'dark', axis='y', bevel=.012)
        cyl(0, -.12, 0, .036, .035, 'brass', axis='y', bevel=.006), cyl(0, .26, 0, .034, .05, 'brass', axis='y', bevel=.01)


@item('servicestar')
def _():
    poly(rr(.4, .1, .02), .12, .06, 'brass', y=.41, bevel=.015)
    for i, m in enumerate(('pRed', 'pButter', 'pRed')):
        box(-.11 + i * .11, .29, .1, .11, .2, .02, m, bevel=.002)
    for s in (-1, 1):
        poly([(0, .2), (s * .165, .2), (s * .03, .02), (0, .02)][::-s], .1, .02, 'pRed', bevel=.002)
    tor(0, .03, .14, .045, .016, 'brass')
    with at(0, -.16, .1):
        for i in range(10):  # rays behind it
            with at(rot=i * 36 + 18):
                poly([(-.03, .1), (.03, .1), (0, .28)], .02, .03, 'copper', bevel=.006)
        poly(star_pts(.32, .135), .06, .08, 'brass', bevel=.035)
        for i in range(5):
            with at(0, 0, .1, rot=i * 72):
                tube([(0, .06, .02), (0, .26, -.006)], .012, 'chrome', r_end=.004)
        cyl(0, 0, .11, .1, .04, 'redD', bevel=.012)
        for s in (-1, 1):
            with at(0, 0, .135, rot=s * 40):
                box(0, 0, 0, .016, .13, .012, 'gWhite', bevel=.003)
                box(0, .055, 0, .04 if s > 0 else .022, .035, .012, 'gWhite', bevel=.003)


# ------------------------------------------------------------------ stones
@item('briquette')
def _():
    fuse('ink', (0, 0, .16, (.34, .28, .15)), voxel=.02, amp=.07, freq=5)
    with at(0, 0, .29):
        for x in (-.1, .1):
            box(x, 0, .0, .022, .38, .03, 'dark', bevel=.008)
        poly(soft([(0, .1), (.07, 0), (.045, -.09), (-.045, -.09), (-.07, 0)], 3), .01, .02, 'dark', bevel=.006)
    scatter(0, 0, .28, .26, .2, 16, .016, 'dark')
    for x, y in ((-.24, .1), (.22, -.12), (.02, -.2)):
        ball(x, y, .24, (.03, .02, .012), 'gRed')
    for i in range(6):
        a = i * 1.1 + .3
        rock(.38 * math.cos(a), .32 * math.sin(a), .05, .03, 'dark')


@item('livecoal')
def _():
    lathe([(.3, 0), (.4, .04), (.42, .1), (.37, .1), (.32, .05)], 'dark', y=-.02, z=.02, axis='z', seg=48)
    rock(0, 0, .2, (.27, .24, .19), 'ink', jitter=.1, sub=3)
    ball(0, 0, .19, (.262, .232, .18), 'gRed')
    rnd = random.Random(5)
    for i in range(7):  # a crust that is splitting over the fire
        a, r = i * 2.4, .2 * math.sqrt((i + .3) / 7)
        rock(r * math.cos(a), r * math.sin(a) * .9, .32 - r * .4, (.085, .075, .06), 'ink', rot=rnd.uniform(0, 90), jitter=.2)
    for x, y, s, a in ((-.16, .2, .3, 14), (.02, .24, .4, 0), (.18, .18, .28, -16)):
        flame(x, y, s, .3, a)
    for x, y, r in ((-.32, .28, .016), (.3, .34, .02), (.12, .44, .014), (-.14, .42, .012)):
        ball(x, y, .3, r, 'gAmber', sub=3)


@item('rancid')
def _():
    crystals(0, -.14, .16, .56, 4, spikes=7)
    crystals(-.14, -.2, .24, .3, 9, 'gGreen', 40, 3)
    crystals(.17, -.2, .24, .3, 6, 'gViolet', -46, 3)
    mould(0, -.28, .24, .2, 3)
    drips(0, -.3, .2, .4, [(-.14, .1), (.02, .15), (.16, .08)], 'plum', .03)
    for x, y, r in ((-.3, .22, .02), (.3, .28, .026), (.36, .06, .016)):
        ball(x, y, .3, r, 'gViolet', sub=3)


@item('gus')
def _():
    lump(0, -.04, .22, (.31, .27, .22), 'cheese', .13, 2.6, ridge=.2)
    for x, y, r in ((-.24, .16, .08), (.26, .1, .07), (.18, -.24, .07), (-.22, -.2, .08)):
        lump(x, y, .22, (r, r, r * .8), 'syrup', .16, 3)
    for s in (-1, 1):  # somebody stuck eyes on it
        ball(s * .115, .06, .42, (.1, .11, .05), 'white')
        ball(s * .115 + .02 * s, .04 - .02 * (s > 0), .465, (.045, .05, .015), 'ink')
        shine(s * .115 - .02, .08, .478, .014, .01)
    tube([(-.12, -.12, .43), (-.02, -.17, .44), (.12, -.11, .42)], .02, 'crustD')
    box(.05, -.165, .44, .05, .05, .02, 'white', bevel=.006)
    with at(0, .22, .3, rot=-8):  # and a bow tie, but on top
        for s in (-1, 1):
            poly([(0, 0), (s * .15, .08), (s * .15, -.08)][::s], .06, .04, 'pepper', y=.05, bevel=.012)
        ball(0, .05, .1, .035, 'pButter')
