"""Toast's second line: the scorched set, hounds baked from bread, seared brands, and what the Bread Hammer makes better."""
from parts import *
from models_critters import feather
from models_food import steam
from models_galley import ringpts
from models_shop import tuning


def embers(pts, z, r=.022, m='gRed'):
    """A crack with something still burning in it."""
    tube([(x, y, z) for x, y in pts], r * 1.7, 'ink', r_end=r * .5)
    tube([(x, y, z + r * 1.1) for x, y in pts], r, m, r_end=r * .3)


# ------------------------------------------------------------------ the scorched set
@item('scorchplate')
def _():
    with dyed(teal='dark', cream='redD', red='gAmber', rust='ink', copper='gun', chrome='brass'):
        REG['plating']()
    for pts, z in (([(-.7, 1.2), (-.5, 1.02), (-.56, .82), (-.36, .66)], .325), ([(.72, .78), (.54, .7), (.5, .56), (.34, .54)], .325),
                   ([(-.74, .32), (-.62, .2), (-.66, -.02)], .285), ([(.8, -.12), (.66, -.2), (.6, -.36)], .285),
                   ([(.76, -.66), (.62, -.6), (.44, -.64), (.3, -.52)], .245), ([(-.12, -1.3), (.02, -1.14), (-.02, -1.0), (.12, -.9)], .245)):
        embers(pts, z)
    # a furnace door in the middle of the chest, open a hand's width
    cyl(0, .02, .3, .35, .1, 'gun', bevel=.025)
    cyl(0, .02, .35, .27, .05, 'gRed', bevel=.01)
    with merged():
        for x in (-.16, -.055, .055, .16):
            box(x, .02, .39, .045, .5, .05, 'dark', bevel=.012)
    tor(0, .02, .36, .31, .05, 'brass')
    bolts([(.31 * math.cos(a), .02 + .31 * math.sin(a)) for a in (i * math.tau / 8 + .2 for i in range(8))], .42, .026, 'steel')
    for x, y, s, a in ((-.66, 1.3, .42, 8), (-.3, 1.36, .3, -6), (.34, 1.35, .32, 6), (.68, 1.28, .44, -10)):
        flame(x, y - .04, s, .3, a)
    for i in range(16):  # soot flakes and sparks
        a = i * 2.4
        ball(.8 * math.cos(a) * (.5 + .5 * (i % 3) / 2), 1.2 * math.sin(a), .35, .015 + .008 * (i % 2), 'gAmber' if i % 3 else 'ink', sub=3)


@item('scorchmitts')
def _():
    with dyed(suede='crustD', leather='dark', cream='redD', red='brass', ink='gRed', brass='steel'):
        REG['mitts']()
    for s in (-1, 1):
        with at(s * .47, 0, 0, rot=s * -5, s=(s, 1, 1)):
            for i, x in enumerate((-.13, .0, .13, .25)):  # iron fingertips and hot knuckles
                fuse('gun', (x, .36 - abs(i - 1.4) * .02, .24, (.062, .085, .075)), voxel=.016)
                cyl(x, .2 - abs(i - 1.4) * .012, .355, .042, .03, 'dark', bevel=.008)
                ball(x, .2 - abs(i - 1.4) * .012, .37, (.028, .028, .016), 'gAmber')
            cyl(.06, .03, .345, .1, .035, 'dark', bevel=.01)
            tor(.06, .03, .365, .088, .018, 'brass')
            flame(.06, .02, .22, .37)
            embers([(.26, -.02), (.2, .06), (.24, .12)], .31, .013)
            embers([(-.1, -.06), (-.06, .0), (-.12, .08)], .33, .013)


@item('scorchboots')
def _():
    with dyed(dark='crustD', steel='dark', red='gun', leather='redD', gCyan='gAmber', copper='steel'):
        REG['boots']()
    for x in (-.5, .42):
        with at(x, 0):
            embers([(-.2, -.02), (-.1, .06), (-.14, .18), (-.04, .27)], .39, .015)
            embers([(.34, -.12), (.22, -.16), (.14, -.24)], .435, .015)
            for t, k in ((-.24, .3), (.0, .24), (.3, .26)):  # they leave a burning footprint
                flame(t, -.4, k, .42, -t * 24)
            for s, a in ((-.24, 28), (-.3, 46)):  # winglets of hot iron at the heel
                poly(soft([(0, -.05), (-.16, .06), (-.24, .2), (-.08, .14), (.02, .07)], 3), .34, .04, 'steel', x=s + .02, y=.12 + (a - 28) * .008, rot=a - 40, bevel=.012)


# ------------------------------------------------------------------ hounds
def hound(skin, belly, eyes='gAmber', ear='crustD', stout=1., tail=True, collar='leather', amp=.03):
    """A running dog of baked dough, seen from its left. stout: how round it is."""
    k = stout
    for x0, x1, x2, dy in ((-.22, -.14, .02, 0), (.5, .66, .82, .02)):  # the legs on the far side
        fuse('crustD', ([(x0, -.08, .1), (x1, -.24, .09), (x2, -.4 + dy, .09)], .085, .05), (x2 - .045, -.41 + dy, .1, (.085, .05, .07)), voxel=.022, amp=.02, freq=8)
    fuse(skin, (-.3, .03, .24, (.3, .25 * k, .22 * k)), (.04, .05, .24, (.32, .21 * k, .2 * k)), (.42, .04, .23, (.26, .23 * k, .21 * k)),
         ([(-.42, .12, .28), (-.56, .22, .32), (-.66, .27, .34)], .16, .15), (-.68, .27, .34, (.17, .155, .15)), ([(-.72, .23, .36), (-.88, .15, .36), (-.95, .13, .35)], .1, .066),
         ([(-.36, -.06, .3), (-.52, -.22, .3), (-.68, -.36, .3)], .105, .056), (-.74, -.39, .31, (.09, .05, .07)),
         ([(.44, -.04, .28), (.34, -.22, .3), (.46, -.38, .3)], .13, .06), (.4, -.41, .31, (.09, .05, .07)), voxel=.021, smooth=4, amp=amp, freq=7)
    fuse(belly, (-.36, -.08, .34, (.17, .1, .12)), (0, -.09, .33, (.22, .08, .11)), ([(-.8, .11, .39), (-.92, .08, .38)], .055, .045), voxel=.02)
    if tail:
        fuse(skin, ([(.6, .12, .24), (.76, .26, .26), (.86, .4, .26), (.94, .38, .26)], .075, .03), voxel=.018)
    for y, z, a in ((.38, .28, 14), (.36, .44, -4)):  # ears laid back by the wind
        poly(soft([(0, .05), (.12, .09), (.3, .03), (.2, -.07), (.02, -.05)], 4), z, .05, ear, x=-.63, y=y, rot=a, bevel=.018)
    eye(-.72, .31, .475, .042, eyes, 'ink', (-.4, 0))
    tube([(-.79, .36, .47), (-.7, .375, .49), (-.63, .34, .48)], .02, ear, r_end=.008)
    ball(-.965, .155, .37, (.04, .036, .04), 'ink')
    tube([(-.96, .1, .4), (-.86, .085, .435), (-.76, .13, .46)], .014, 'ink', r_end=.006)
    for x in (-.92, -.87, -.82):
        cone(x, .075 + (x + .92) * .1, .43, .014, .045, 'white', rot=180, seg=8)
    tube([(-.44, .3, .3), (-.42, .2, .43), (-.46, .08, .45), (-.54, .02, .4)], .036, collar, flat=.6)
    for px, py in ((-.71, -.41), (.43, -.43), (-.02, -.41), (.79, -.4)):  # claws
        for i in (-1, 0, 1):
            cone(px - .06 + i * .034, py - .012, .36, .012, .04, 'ink', rot=112, seg=6)


@item('ryehound')
def _():
    hound('crustD', 'bread', 'gAmber', 'crust')
    for i in range(6):  # scored like a loaf, with flour in the cuts
        x = -.36 + i * .165
        tube([(x - .05, .2, .37), (x + .02, .1, .43), (x + .06, -.03, .435)], .026, 'crumb', r_end=.01)
        tube([(x - .075, .2, .375), (x - .005, .09, .44), (x + .03, -.03, .442)], .014, 'crust', r_end=.006)
    rnd = random.Random(8)
    for i in range(46):  # caraway
        x, y = rnd.uniform(-.5, .6), rnd.uniform(-.05, .24)
        ball(x, y, .235 + .2 * math.sqrt(max(.06, 1 - ((y - .04) / .25) ** 2)), (.017, .009, .009), ('wood', 'cream')[i % 2], rot=rnd.uniform(0, 180), sub=2)
    for i in range(7):  # hackles of crust
        with at(-.44 + i * .12, .245 - abs(i - 2) * .008, .26, rot=-34):
            cone(0, .03, 0, .035, .12, 'crust', seg=8)
    cyl(-.55, -.02, .44, .045, .03, 'brass', bevel=.008)


@item('pretzelhound')
def _():
    hound('cookie', 'crumb', 'gGreen', 'crust', tail=False, collar='redD', amp=.015)
    # the back is one long twist, and the tail ties itself into the knot
    for ph, m in ((0, 'crust'), (math.pi, 'cookie')):
        tube([(-.44 + i * .052, .11 + .09 * math.sin(i * .62 + ph), .4 + .06 * math.cos(i * .62 + ph)) for i in range(20)], .062, m, r_end=.05)
    with at(.72, .26, .28, rot=-16, s=.72):
        for s, m in ((-1, 'crust'), (1, 'crust')):
            tube([(0, -.26, 0), (s * .17, -.12, .05 * s), (-s * .06, .06, -.04 * s), (-s * .26, .18, 0), (-s * .2, .32, 0), (0, .2, .06 * s), (s * .03, .04, .04)], .062, m)
    rnd = random.Random(5)
    for i in range(40):  # coarse salt
        x, y = rnd.uniform(-.48, .56), rnd.uniform(-.02, .22)
        rock(x, y, .47 + .02 * math.sin(i), .019, 'snow', jitter=.2, sub=1)
    for i in range(8):
        a = i * .8
        rock(.72 + .17 * math.cos(a), .3 + .13 * math.sin(a), .345, .018, 'snow', jitter=.2, sub=1)
    ball(-.55, -.02, .44, (.04, .05, .03), 'brass')


@item('briochehound')
def _():
    hound('bread', 'butter', 'gCyan', 'cookie', stout=1.12, tail=False, collar='tealD')
    for i, (x, y, r) in enumerate(((-.4, .16, .17), (-.14, .2, .185), (.14, .2, .185), (.4, .15, .175), (-.27, .0, .16), (.0, .02, .175), (.27, .0, .165))):  # a loaf of small buns
        fuse('cookie' if i % 2 else 'bread', (x, y, .37, (r, r * .82, .125)), voxel=.022, amp=.012, freq=9)
        tube([(x - r * .5, y + r * .3, .475), (x, y + r * .46, .49), (x + r * .5, y + r * .28, .475)], .016, 'crust', r_end=.005)
        shine(x - r * .3, y + r * .22, .487, .032, .016, 24)
    for x, y, r in ((.76, .24, .12), (.86, .34, .09), (-.62, .44, .1), (-.7, .42, .075)):  # a puff for a tail, a topknot
        fuse('cookie', (x, y, .32, (r, r * .92, r)), voxel=.018)
        shine(x - r * .3, y + r * .3, .32 + r * .92, .024, .012, 30)
    for i in range(12):  # pearl sugar
        rock(-.42 + (i * .37) % .86, .06 + .16 * abs(math.sin(i * 1.7)), .485, .02, 'white', jitter=.2, sub=1)
    cyl(-.55, -.02, .45, .05, .035, 'brass', bevel=.01), ball(-.55, -.02, .47, (.03, .03, .014), 'gCyan')


def barding(m, trim, glow):
    """Plate for a hound: a peytral, three lames over the back, a chanfron and greaves."""
    for i, (x, w) in enumerate(((.42, .2), (.17, .21), (-.09, .22))):
        poly(soft([(-w * .62, .16), (0, .2), (w * .72, .15), (w * .8, -.02), (w * .3, -.13), (-w * .46, -.1)], 4), .49 + .022 * i, .05, m, x=x, y=.1, bevel=.02)
        tube([(x - w * .4, -.01, .53 + .022 * i), (x + w * .3, -.03, .53 + .022 * i), (x + w * .78, .08, .52 + .022 * i)], .014, trim)
        rivets([(x - w * .38, .21), (x + w * .46, .2)], .527 + .022 * i, .017, trim)
        cone(x, .3, .42, .035, .13, 'steel', rot=-24, seg=8)
    fuse(m, (-.4, .02, .43, (.15, .15, .08)), ([(-.5, .2, .4), (-.42, .27, .4), (-.3, .29, .38)], .06, .05), voxel=.018)
    lens(-.4, .02, .5, .058, glow, trim)
    poly(soft([(-.94, .19), (-.8, .25), (-.7, .24), (-.58, .3), (-.56, .4), (-.7, .43), (-.82, .37), (-.95, .23)], 3), .49, .045, m, bevel=.016)
    eye(-.72, .31, .505, .036, glow, 'ink', (-.4, 0))
    cone(-.68, .44, .48, .03, .15, 'steel', rot=26, seg=8)
    for pts in ([(-.42, -.12, .39), (-.54, -.24, .39), (-.64, -.32, .38)], [(.42, -.1, .4), (.36, -.22, .4), (.42, -.33, .39)]):
        tube(pts, .06, m, r_end=.05, flat=.6)
        for x, y, z in pts[1:]:
            tube([(x - .06, y + .035, z + .03), (x, y, z + .05), (x + .05, y - .045, z + .03)], .012, trim)


@item('platedrye')
def _():
    REG['ryehound']()
    barding('gun', 'brass', 'gRed')


@item('platedpretzel')
def _():
    REG['pretzelhound']()
    barding('tealD', 'copper', 'gGreen')


@item('platedbrioche')
def _():
    REG['briochehound']()
    with at(0, 0, .03):
        barding('cream', 'brass', 'gCyan')


# ------------------------------------------------------------------ dim sum: four dumplings in one basket
def basket(rim='wood', band='suede', floor='woodD', cloth='leafD'):
    """A steamer seen from above, lined with a leaf."""
    lathe([(.84, 0), (.94, .02), (.95, .24), (.93, .27), (.85, .27), (.83, .08)], rim, z=.0, axis='z', seg=72)
    for h, m in ((.06, band), (.2, band)):
        tor(0, 0, h, .945, .022, m)
    with merged():
        for i in range(36):  # stitched bamboo
            a = math.tau * i / 36
            box(.89 * math.cos(a), .89 * math.sin(a), .275, .09, .022, .02, band, rot=math.degrees(a) + 24, bevel=.004)
    cyl(0, 0, .05, .85, .06, floor, bevel=.01, seg=64)
    for i in range(9):
        with at(rot=i * 40 + 8):
            poly(soft([(0, .1), (.2, .3), (.17, .62), (0, .84), (-.17, .62), (-.2, .3)], 4), .1 + .006 * (i % 2), .025, cloth, bevel=.01)
            tube([(0, .2, .125), (0, .76, .125)], .01, 'lime', r_end=.004)


def family(fourth, seat=.44, s=.47):
    """The three dumplings every dim sum starts with, and the pilot's own."""
    for x, y, fn in ((-seat, seat * .86, lambda: (bun('flesh', eyes='ink', blush=None, drip='jam', glint='gRed'), [cone(k * .08, -.44, .5, .034, .15, 'bone', rot=180, seg=12) for k in (-1, 1)])),
                     (seat, seat * .86, lambda: (bun('dough', eyes='gCyan', blush='salmon', drip=None, glint='gWhite'), [cyl(k * .2, .27, .48, .14, .07, 'brass', bevel=.02) for k in (-1, 1)],
                                                 [ball(k * .2, .27, .5, (.1, .1, .045), 'gAmber') for k in (-1, 1)], tube([(-.66, .2, .28), (-.3, .28, .44), (.3, .28, .44), (.66, .2, .28)], .035, 'leatherD', flat=.6))),
                     (-seat, -seat * .98, lambda: (bun('dark', eyes='gAmber', mouth=False, blush=None, drip=None, glint='gWhite'), vent(0, -.4, .4, .34, .14, 5, frame='gun', slat='dark', back='gRed'),
                                                   rivets([(k * .5, .02) for k in (-1, 1)] + [(k * .3, .14) for k in (-1, 1)], .44, .03, 'brass'))),
                     (seat, -seat * .98, fourth)):
        with at(x, y, .16, s=s):
            fn()


@item('goldencrust')
def _():
    with dyed(leafD='pButter', lime='brass'):
        basket('crust', 'cookie', 'crustD')
    for i in range(20):  # a rim of laminated pastry
        a = math.tau * i / 20
        with at(.9 * math.cos(a), .9 * math.sin(a), .27, rot=math.degrees(a) + 24):
            fuse('cookie' if i % 2 else 'bread', ([(0, -.15, 0), (0, 0, .035), (0, .15, 0)], .062, .036), voxel=.018)
    family(lambda: (bun('butter', eyes='ink', blush='salmon', drip=None),
                    fuse('cheese', (0, .5, .46, (.34, .24, .12)), *[([(x, .42, .5), (x * 1.25, .1, .5), (x * 1.3, y, .44)], .07, .06) for x, y in ((-.34, -.1), (-.02, .06), (.36, -.22))], voxel=.024)))
    # the crown they share, baked gold
    lathe([(.17, 0), (.2, .03), (.2, .1), (.16, .12)], 'brass', z=.42, axis='z')
    for i in range(6):
        a = math.tau * i / 6 + .26
        with at(.18 * math.cos(a), .18 * math.sin(a), .5, rot=math.degrees(a) - 90):
            cone(0, .06, .02, .05, .16, 'brass', seg=12), ball(0, .14, .02, .028, 'gAmber')
    ball(0, 0, .52, (.13, .13, .08), 'gRed')
    shine(-.04, .05, .6, .03, .016, 30)
    for i in range(12):
        a = i * 2.4
        poly(soft([(-.04, 0), (0, .04), (.05, .01), (.01, -.035)], 3), .42 + .01 * (i % 3), .01, 'brass', x=.66 * math.sqrt((i + 1) / 12) * math.cos(a), y=.66 * math.sqrt((i + 1) / 12) * math.sin(a), rot=i * 50, bevel=.002)


# ------------------------------------------------------------------ cockatrice in plate
@item('armoredcock')
def _():
    # a tail of blades, fanned out behind it
    for i, a in enumerate((-118, -101, -84, -67, -50, -33)):
        with at(.32, -.12, .04 + .035 * (i % 2), rot=a):
            ground([(-.1, .1), (-.13, .7), (-.03, 1.12)], [(.1, .1), (.14, .66), (.05, 1.18)], 0, .05, 'steel', 'chrome')
            box(0, .3, .05, .2, .07, .05, 'brass', bevel=.015)
            tube([(0, .12, .06), (0, .74, .06)], .016, 'redD', r_end=.006)
    with at(-.46, 0, .06, s=1.02):
        REG['cockatrice']()
        # breastplate, pauldron over the wing, cheek guards and a visor
        poly(soft([(-.42, .16), (-.2, .24), (.02, .1), (.0, -.3), (-.16, -.46), (-.34, -.32)], 4), .52, .07, 'gun', bevel=.025)
        embers([(-.3, .02), (-.2, -.08), (-.24, -.22)], .57, .014)
        for i, (x, y) in enumerate(((.12, -.02), (.2, -.16), (.27, -.3))):
            poly(soft([(-.2, .06), (0, .13), (.2, .05), (.16, -.08), (0, -.12), (-.16, -.07)], 4), .62 - .018 * i, .06, 'gun' if i % 2 else 'redD', x=x, y=y, rot=-26, bevel=.022)
            rivets([(x - .1, y + .08), (x + .13, y - .02)], .662 - .018 * i, .02, 'brass')
        poly(soft([(-.5, .52), (-.36, .62), (-.18, .56), (-.2, .44), (-.36, .42), (-.52, .4)], 3), .56, .05, 'gun', bevel=.018)
        eye(-.35, .47, .57, .07, 'gRed', 'ink', (-.4, 0))
        for x, a in ((-.42, 24), (-.28, 4), (-.14, -14)):  # comb of spikes
            cone(x, .7, .5, .045, .24, 'steel', rot=a, seg=8)
        tube([(-.52, .2, .5), (-.3, .12, .56), (-.08, .2, .54)], .035, 'brass', rib=(.3, .06))


# ------------------------------------------------------------------ better whetstones
@item('honedstone')
def _():
    poly(rr(.92, .66, .08), .08, .16, 'woodD', bevel=.045)
    poly(rr(.8, .52, .05), .2, .14, 'gun', bevel=.03)
    for y, m in ((.13, 'boneD'), (-.13, 'steel')):  # coarse and fine side by side
        box(0, y, .29, .74, .235, .09, m, bevel=.022)
    tube([(-.3, .1, .34), (0, .17, .345), (.31, .12, .34)], .028, 'gun', flat=.2)
    tube([(-.32, -.16, .34), (.0, -.09, .345), (.32, -.14, .34)], .02, 'chrome', flat=.2)
    for s in (-1, 1):
        box(s * .4, 0, .22, .085, .6, .22, 'brass', bevel=.022)
        screws([(s * .4, -.22), (s * .4, .22)], .335, .028)
    for x, y, r in ((-.1, .13, .05), (.17, -.11, .04), (.04, -.15, .025)):
        ball(x, y, .34, (r, r * .8, .014), 'gCyan')
    # the mark the hammer left
    cyl(.24, .13, .335, .062, .02, 'redD', bevel=.006), poly(star_pts(.045, .02), .35, .012, 'brass', x=.24, y=.13, bevel=.002)
    with at(-.02, 0, .4, rot=-31):
        ground([(-.07, -.12), (-.075, .24), (-.02, .46)], [(.05, -.12), (.07, .26), (.02, .5)], 0, .045, 'steel', 'chrome')
        box(0, -.15, .015, .18, .055, .07, 'brass', bevel=.015)
        cyl(0, -.3, .015, .045, .26, 'leather', axis='y', bevel=.012)
    for x, y, r in ((.3, .4, .05), (.4, .3, .03), (.17, .43, .028)):
        poly(star_pts(r * 1.6, r * .45, 4), .46, .02, 'gAmber', x=x, y=y, rot=20, bevel=0)


@item('masteredge')
def _():
    # a grinding wheel in a brass yoke, lit from within
    poly(rr(.9, .3, .08), .09, .18, 'dark', y=-.3, bevel=.04)
    bolts([(-.36, -.32), (.36, -.32)], .185, .034, 'brass')
    gear(0, .03, .16, .43, 22, 'gun', .1, hub=None)
    cyl(0, .03, .22, .37, .14, 'boneD', bevel=.02)
    cyl(0, .03, .29, .31, .03, 'steel', bevel=.01)
    for r, m in ((.34, 'chrome'), (.24, 'brass')):
        tor(0, .03, .3, r, .018, m)
    for i in range(6):
        a = math.tau * i / 6 + .3
        poly([(0, -.035), (.1, 0), (0, .035), (-.03, 0)], .31, .03, 'gAmber', x=.16 * math.cos(a), y=.03 + .16 * math.sin(a), rot=math.degrees(a), bevel=.006)
    lens(0, .03, .32, .085, 'gRed', 'brass', 5)
    for s in (-1, 1):  # two finished blades held against it
        with at(s * .3, -.02, .4, rot=s * 24):
            ground([(-.05 * s, -.2), (-.06 * s, .22), (-.01, .44)], [(.06 * s, -.2), (.07 * s, .24), (.02 * s, .47)], 0, .045, 'steel', 'chrome')
            box(0, -.22, .015, .17, .05, .07, 'brass', bevel=.014)
            cyl(0, -.33, .015, .04, .18, 'redD', axis='y', bevel=.012)
    for i in range(9):
        a = 1.1 + i * .11
        poly(star_pts(.03 + .014 * (i % 2), .012, 4), .44, .014, 'gWhite' if i % 3 else 'gAmber', x=.44 * math.cos(a), y=.02 + .44 * math.sin(a), rot=i * 17, bevel=0)


# ------------------------------------------------------------------ brands: an animal seared into a round of crust
def seal(rim='brass', glow='gRed', field='crustD'):
    cyl(0, 0, .09, .46, .18, 'crust', bevel=.05)
    for i in range(18):  # crimped edge
        a = math.tau * i / 18
        fuse('crust', (.435 * math.cos(a), .435 * math.sin(a), .15, (.055, .055, .06)), voxel=.018)
    cyl(0, 0, .18, .365, .05, field, bevel=.015)
    tor(0, 0, .205, .37, .026, rim)
    tor(0, 0, .21, .325, .012, glow)
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        cyl(.37 * math.cos(t), .37 * math.sin(t), .22, .032, .04, 'steel', seg=6, bevel=.006)


@item('oxbrand')
def _():
    seal('brass', 'gAmber')
    fuse('gun', (0, .03, .27, (.14, .13, .1)), (0, -.13, .29, (.1, .1, .09)), ([(-.12, .06, .26), (-.24, .03, .25)], .045, .025), ([(.12, .06, .26), (.24, .03, .25)], .045, .025), voxel=.016)
    for s in (-1, 1):
        tube([(s * .09, .13, .28), (s * .26, .16, .3), (s * .33, .29, .3), (s * .25, .4, .28)], .05, 'bone', r_end=.01)
        ball(s * .075, .035, .355, (.024, .018, .014), 'gAmber')
        ball(s * .042, -.16, .37, (.018, .022, .01), 'ink')
    tor(0, -.2, .36, .055, .014, 'brass')
    poly(soft([(0, .17), (.05, .09), (0, .02), (-.05, .09)], 3), .365, .02, 'gRed', bevel=.005)


@item('rambrand')
def _():
    seal('steel', 'gRed', 'dark')
    fuse('cream', (0, .02, .27, (.105, .14, .1)), (0, -.14, .28, (.075, .09, .08)), voxel=.015)
    for s in (-1, 1):  # horns wound twice round
        pts = [(s * (.17 + (.15 - .011 * i) * math.cos(1.9 - i * .52)), .04 + (.17 - .0125 * i) * math.sin(1.9 - i * .52), .27 + .008 * i) for i in range(13)]
        tube(pts, .062, 'boneD', r_end=.012, rib=(.12, .045))
        ball(s * .055, .03, .35, (.022, .016, .012), 'gRed')
        tube([(s * .08, .0, .27), (s * .15, -.05, .3)], .024, 'cream', r_end=.012)
    poly([(-.03, .12), (.03, .12), (.02, -.08), (0, -.12), (-.02, -.08)], .365, .02, 'steel', bevel=.005)
    for s in (-1, 1):
        ball(s * .028, -.18, .35, (.012, .016, .008), 'ink')
    for i in range(3):  # sparks where it struck
        poly(star_pts(.04, .014, 4), .33, .015, 'gAmber', x=-.05 + i * .05, y=.27 + .03 * (i % 2), rot=i * 20, bevel=0)


@item('kestrelbrand')
def _():
    seal('copper', 'gCyan', 'tealD')
    for s in (-1, 1):  # wings swept up
        for i in range(5):
            feather(.34 - .035 * i, .05, ('syrup', 'crust')[i % 2], 'cream', s * (.05 + .012 * i), .02 - .035 * i, .25 + .014 * i, -s * (28 + 20 * i), .025)
    feather(.2, .05, 'crust', 'cream', -.03, -.12, .25, 188, .022), feather(.2, .05, 'crust', 'cream', .03, -.12, .25, 172, .022)
    fuse('syrup', (0, -.03, .32, (.07, .13, .07)), (0, .12, .34, (.06, .06, .055)), voxel=.014)
    fuse('cream', (0, -.05, .36, (.045, .09, .05)), voxel=.014)
    cone(0, .085, .4, .022, .06, 'brass', rot=180, seg=10)
    for s in (-1, 1):
        ball(s * .03, .135, .385, (.016, .016, .01), 'gCyan')
    tor(0, .12, .27, .105, .009, 'gCyan')
    for a in (0, 90, 270):
        t = math.radians(a)
        box(.12 * math.cos(t), .12 + .12 * math.sin(t), .275, .05, .012, .012, 'gCyan', rot=a, bevel=0)


@item('sharkbrand')
def _():
    seal('steel', 'gCyan', 'navy')
    # it comes up through the crust, mouth first
    fuse('gun', (0, .1, .27, (.2, .15, .11)), (0, .22, .3, (.12, .1, .09)), ([(0, .24, .3), (0, .34, .32)], .07, .025), voxel=.016)
    poly(soft([(-.19, .06), (0, .1), (.19, .06), (.17, -.13), (0, -.23), (-.17, -.13)], 4), .3, .1, 'jam', bevel=.03)
    poly(soft([(-.12, .02), (0, .05), (.12, .02), (.1, -.1), (0, -.16), (-.1, -.1)], 4), .335, .06, 'ink', bevel=.015)
    for i in range(9):  # teeth, two rows
        a = math.radians(-160 + i * 17.5)
        cone(.155 * math.cos(a), -.03 + .165 * math.sin(a), .38, .02, .075, 'white', rot=math.degrees(a) + 90, seg=6)
    for i in range(8):
        x = -.145 + i * .0415
        cone(x, .045 + .025 * (1 - (x / .15) ** 2), .385, .02, .075, 'white', rot=180, seg=6)
    for s in (-1, 1):
        ball(s * .13, .17, .355, (.022, .022, .014), 'gRed')
        for k in range(3):
            tube([(s * (.23 + .028 * k), .1, .235), (s * (.25 + .028 * k), .02, .235), (s * (.24 + .028 * k), -.06, .235)], .009, 'steel')
    drips(0, -.2, .3, .1, [(-.02, .07), (.03, .04)], 'jam', .02)


# ------------------------------------------------------------------ tunings
@tuning('secondwind', 'redD', 'brass')
def _():
    for i, (y, w) in enumerate(((.14, .26), (.02, .3), (-.1, .22))):  # a gust that curls back on itself
        tube([(-.28, y, .2), (0, y + .02, .22), (w * .75, y + .01, .22), (w * .95, y + .08, .22), (w * .7, y + .12, .22), (w * .58, y + .06, .22)], .026, ('cream', 'gAmber', 'cream')[i], r_end=.012)
    flame(-.02, -.06, .34, .24)
    for s in (0, 180):
        with at(0, 0, .22, rot=s):
            tor(0, 0, 0, .29, .018, 'gAmber', arc=120, start=30)
            cone(-.25, .15, 0, .045, .09, 'gAmber', rot=130, seg=10)


@tuning('scorchedearth', 'dark', 'copper')
def _():
    rnd = random.Random(2)
    for i in range(14):  # broken ground with fire underneath
        a, r = i * 2.4, .24 * math.sqrt((i + .5) / 14)
        rock(r * math.cos(a), r * math.sin(a), .16, (rnd.uniform(.05, .085), rnd.uniform(.05, .08), .05), 'crustD' if i % 3 else 'ink', jitter=.2)
    for pts in ([(-.3, .1), (-.12, .04), (0, .12), (.16, .02), (.3, .08)], [(-.26, -.16), (-.1, -.1), (.02, -.2), (.22, -.12)], [(0, .12), (-.03, .28)], [(.02, -.2), (.06, -.3)]):
        tube([(x, y, .205) for x, y in pts], .03, 'gRed', r_end=.014)
        tube([(x, y, .225) for x, y in pts], .014, 'gAmber', r_end=.006)
    flame(-.17, .0, .2, .22, 10), flame(.17, -.02, .24, .22, -8), flame(.0, .02, .34, .24)
