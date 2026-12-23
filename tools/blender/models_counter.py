"""Sushi's second line: stacking boxes, spirits, cookbooks, sachets, and the belt with its plates."""
from parts import *
from models_critters import feather
from models_food import steam
from models_fused import chunk, frost
from models_galley import mould, ringpts
from models_shop import tuning
from models_smithy import basket, family


# ------------------------------------------------------------------ jubako: lacquered boxes in the shapes of their racks
def jubako(cells, lacquer, floor, trim, w=3, h=2):
    """cells: (column, row) from the top left. The outer rim follows the shape; every slot has a felt floor."""
    cells = set(cells)
    X, Y = (lambda c: -w / 2 + .5 + c), (lambda r: h / 2 - .5 - r)
    for c, r in cells:
        x, y = X(c), Y(r)
        e = {k: (c + dx, r + dy) in cells for k, dx, dy in (('l', -1, 0), ('r', 1, 0), ('u', 0, -1), ('d', 0, 1))}
        x0, x1 = x - (.5 if e['l'] else .46), x + (.5 if e['r'] else .46)
        y0, y1 = y - (.5 if e['d'] else .46), y + (.5 if e['u'] else .46)
        box((x0 + x1) / 2, (y0 + y1) / 2, -.02, x1 - x0, y1 - y0, .06, lacquer, bevel=0)
        poly(rr(.84, .84, .08), .02, .05, floor, x=x, y=y, bevel=.025)
        for k, sx, sy in (('l', -1, 0), ('r', 1, 0), ('u', 0, 1), ('d', 0, -1)):
            if e[k]:  # a low divider
                if k in 'rd':
                    box(x + sx * .5, y + sy * .5, .03, .05 if sx else .8, .8 if sx else .05, .07, lacquer, bevel=.012)
                continue
            lx, ly = x + sx * .445, y + sy * .445
            box(lx, ly, .1, .1 if sx else .98, .98 if sx else .1, .2, lacquer, bevel=.022)
            box(lx, ly, .203, .03 if sx else .9, .9 if sx else .03, .016, trim, bevel=.004)
            for t in (-.3, .3):
                cyl(lx + (0 if sx else t), ly + (t if sx else 0), .208, .024, .02, trim, bevel=.005, seg=16)
        for sx in (-1, 1):
            for sy in (-1, 1):
                a, b = (c + sx, r) in cells, (c, r - sy) in cells
                if not a and not b:  # an outer corner gets a fitting
                    with at(x + sx * .485, y + sy * .485, 0, s=(-sx, -sy, 1)):
                        poly([(0, 0), (.25, 0), (.25, .085), (.12, .12), (.085, .25), (0, .25)], .212, .035, trim, bevel=.01)
                        screws([(.06, .06)], .235, .022, 'chrome')
    return X, Y


def crest(x, y, m='brass', r=.13):
    """A seal on the rim, turned to the reader."""
    cyl(x, y, .23, r, .05, 'dark', bevel=.012), tor(x, y, .255, r * .92, .016, m)


@item('jubakocare')
def _():
    X, Y = jubako(((2, 0), (0, 1), (1, 1), (2, 1)), 'cream', 'feltT', 'brass')
    crest(X(0), Y(1) + .36, 'brass')
    for a in (0, 90):
        box(X(0), Y(1) + .36, .27, .13, .045, .03, 'gGreen', rot=a, bevel=.008)
    for x, y, a in ((X(2) - .36, Y(0) + .2, 80), (X(2) - .36, Y(0) - .06, 104)):
        veg(x, y, .23, .5, a, 'leaf')
    for x in (X(1), X(2)):  # healing light under the lower rim
        box(x, Y(1) - .445, .215, .36, .03, .02, 'gGreen', bevel=.005)


@item('jubakoplenty')
def _():
    X, Y = jubako(((1, 0), (2, 0), (0, 1), (1, 1)), 'red', 'feltR', 'brass')
    for x, y in ((X(0), Y(1) + .36), (X(2), Y(0) - .35)):  # a coin on each step
        cyl(x, y, .235, .14, .05, 'brass', bevel=.012), tor(x, y, .262, .11, .012, 'copper')
        box(x, y, .265, .065, .065, .02, 'ink', bevel=.004)
    for x, y in ((X(1) - .4, Y(0) + .16), (X(1) + .4, Y(1) - .16)):
        fuse('rice', *[(x + .02 * math.sin(i * 2.2), y - .12 + i * .035, .22, (.03, .05, .022), i * 47) for i in range(7)], voxel=.012)


@item('jubakospoil')
def _():
    X, Y = jubako(((0, 0), (1, 0), (1, 1), (2, 1)), 'plumD', 'oliveD', 'copper')
    crest(X(2), Y(1) + .36, 'copper')
    fuse('lime', (X(2), Y(1) + .37, .27, (.055, .05, .03)), voxel=.012), box(X(2), Y(1) + .32, .275, .05, .05, .03, 'lime', bevel=.01)
    for s in (-1, 1):
        ball(X(2) + s * .022, Y(1) + .37, .3, (.015, .017, .008), 'ink')
    for x, y, r, k in ((X(0) - .36, Y(0) + .3, .11, 1), (X(1) + .38, Y(0) + .1, .09, 2), (X(1) - .36, Y(1) - .32, .11, 3), (X(2) + .37, Y(1) - .3, .1, 4), (X(0) + .1, Y(0) + .39, .09, 5)):
        mould(x, y, .215, r, k)
    drips(X(0) + .1, Y(0) - .38, .2, .4, [(-.12, .05), (.02, .07), (.14, .04)], 'lime', .028)


@item('jubakothrift')
def _():
    X, Y = jubako(((1, 0), (0, 1), (1, 1), (2, 1)), 'teal', 'feltD', 'copper')
    for x in (X(0), X(2)):  # a valve on each shoulder, so that nothing is lost
        valve(x, Y(1) + .36, .24, .105, 'copper')
        cyl(x, Y(1) + .36, .24, .03, .06, 'brass', bevel=.008)
    for s in (-1, 1):
        hose([(X(1) + s * .44, Y(0) + .3, .22), (X(1) + s * .47, Y(0) - .1, .24), (X(1) + s * .44, Y(0) - .42, .22)], .03, 'copper', 'brass')
    box(X(1), Y(1) - .445, .215, .5, .034, .02, 'gCyan', bevel=.005)


@item('jubakopatience')
def _():
    X, Y = jubako(((0, 0), (0, 1), (1, 1), (2, 1)), 'black', 'feltN', 'brass')
    gauge(X(2), Y(1) + .36, .235, .12, 'brass', 'white', 'red', 62)
    for x, y in ((X(0) - .41, Y(0) + .1), (X(0) - .41, Y(1) + .1), (X(1), Y(1) - .445), (X(2), Y(1) - .445)):  # mother of pearl: a slow river
        for k in range(3):
            tor(x + (0 if y < -.9 else .0), y + .0, .212 + .002 * k, .034 + .022 * k, .005, 'gCyan', arc=180, start=0)
    # sand runs down the inner step
    poly([(-.06, .16), (.06, .16), (.012, 0), (.06, -.16), (-.06, -.16), (-.012, 0)], .235, .04, 'glass', x=X(0) + .41, y=Y(0) + .06, bevel=.008)
    poly([(-.045, -.15), (.045, -.15), (0, -.04)], .25, .02, 'gAmber', x=X(0) + .41, y=Y(0) + .06, bevel=.004)
    for s in (-1, 1):
        box(X(0) + .41, Y(0) + .06 + s * .175, .24, .15, .03, .06, 'brass', bevel=.008)


# ------------------------------------------------------------------ the itamae's hat
@item('itamae')
def _():
    for s in (-1, 1):  # two knives crossed behind it
        with at(0, .0, .06, rot=s * 38):
            ground([(-.1 * s, .3), (-.11 * s, .8), (-.02 * s, 1.15)], [(.09 * s, .3), (.12 * s, .84), (.03 * s, 1.18)], 0, .05, 'steel', 'chrome')
            cyl(0, -.94, .03, .075, .5, 'wood', axis='y', bevel=.02), cyl(0, -.7, .03, .085, .07, 'ink', axis='y', bevel=.015)
    # folded white cloth, tall in front
    lathe([(.66, -.2), (.68, .1), (.72, .38), (.74, .56), (.66, .68), (.4, .74), (.01, .75)], 'white', y=-.1, z=.1, soft=True, seg=72)
    for i in range(13):  # pleats
        a = math.radians(-78 + i * 13)
        tube([((r + .008) * math.sin(a), -.1 + h, .1 + (r + .008) * math.cos(a)) for r, h in ((.68, .06), (.72, .38), (.74, .56), (.65, .69))], .017, 'cream', r_end=.008)
        tube([((r + .006) * math.sin(a + .05), -.1 + h, .1 + (r + .006) * math.cos(a + .05)) for r, h in ((.68, .06), (.72, .38), (.74, .54))], .009, 'cloth', r_end=.004)
    # headband with a wave pattern, knotted at the side
    lathe([(.7, 0), (.74, .04), (.74, .25), (.69, .29)], 'navy', y=-.4, z=.12, seg=72)
    for row in range(2):
        for i in range(7):
            a = math.radians(-62 + i * 20.6 + row * 10)
            with at(.745 * math.sin(a), -.345 + row * .1, .12 + .745 * math.cos(a), ry=math.degrees(a)):
                for k in (.055, .034):
                    tor(0, 0, 0, k, .009, 'white', arc=180)
    cyl(0, -.26, .87, .15, .05, 'red', bevel=.014), tor(0, -.26, .895, .145, .016, 'brass')  # the rising sun
    for p in ([(.66, -.24, .36), (.84, -.12, .34), (.95, .04, .3)], [(.66, -.28, .36), (.86, -.36, .34), (.96, -.5, .3)]):
        tube(p, .085, 'navy', flat=.4, r_end=.05)
    ball(.68, -.26, .4, (.11, .1, .09), 'navy')
    lathe([(.7, 0), (.73, .03), (.73, .07), (.7, .1)], 'white', y=-.47, z=.12, seg=72)
    # a fish bone stuck through the fold
    with at(-.46, .34, .5, rot=52):
        tube([(0, -.3, 0), (0, .24, 0)], .02, 'bone')
        for i in range(5):
            for s in (-1, 1):
                tube([(0, -.2 + i * .08, 0), (s * (.09 - .008 * i), -.24 + i * .08, .01)], .012, 'bone', r_end=.005)
        fuse('bone', (0, .3, 0, (.07, .09, .04)), voxel=.016), ball(0, .31, .04, .018, 'gCyan')


# ------------------------------------------------------------------ spirits: animals of steam and cold light
def aura(pts, r=.03, m='gCyan'):
    tube(pts, r, m, r_end=r * .15)


@item('otter')
def _():
    # it floats on its back with its breakfast on its belly
    for y, m, r, z in ((-.3, 'gCyan', .045, .05), (-.4, 'navy', .05, .03)):
        tube([(-.94, y + .02, z), (-.6, y - .02, z), (-.3, y + .04, z), (0, y - .02, z), (.3, y + .04, z), (.6, y - .02, z), (.94, y + .03, z)], r, m, r_end=r * .4)
    fuse('furBrown', (.05, -.08, .2, (.48, .22, .2)), (.42, -.09, .18, (.2, .17, .16)), ([(.55, -.1, .16), (.76, -.02, .16), (.92, .14, .15)], .12, .035), (-.46, .04, .24, (.23, .21, .19)),
         ([(-.28, -.02, .2), (-.42, .02, .22)], .17, .16), voxel=.024, amp=.02, freq=12)
    fuse('furCream', (.04, .0, .29, (.36, .14, .13)), (-.5, -.0, .35, (.14, .12, .1)), (-.28, -.04, .3, (.12, .12, .1)), voxel=.022, amp=.015, freq=14)
    for s, y in ((1, .2), (-1, -.1)):  # round ears
        fuse('furBrown', (-.38, y, .24, (.06, .06, .045)), voxel=.016)
    for x, y in ((-.55, .13), (-.6, -.03)):
        ball(x, y, .38, (.036, .036, .024), 'ink'), ball(x - .01, y + .012, .402, .011, 'gCyan', sub=3)
    ball(-.685, .04, .32, (.04, .055, .045), 'ink')
    for i in range(6):  # whiskers
        tube([(-.62, .03 + (i - 2.5) * .022, .39), (-.72, .04 + (i - 2.5) * .075, .37)], .005, 'white', r_end=.002)
    # paws round a scallop that glows
    with at(.03, .13, .42):
        poly(soft([(-.16, -.04), (-.18, .08), (-.09, .17), (0, .19), (.09, .17), (.18, .08), (.16, -.04), (.05, -.12), (-.05, -.12)], 3), 0, .08, 'peach', bevel=.03)
        for a in (-52, -26, 0, 26, 52):
            tube([(0, -.09, .045), (.15 * math.sin(math.radians(a)), -.09 + .25 * math.cos(math.radians(a)), .035)], .016, 'cream', r_end=.022)
        ball(0, -.02, .06, (.045, .045, .03), 'gCyan')
    for p in ([(-.2, .04, .32), (-.18, .16, .4), (-.1, .17, .46)], [(.28, .02, .3), (.26, .16, .4), (.17, .17, .46)]):
        fuse('furBrown', (p, .062, .05), voxel=.018)
    fuse('furBrown', ([(.5, .02, .22), (.6, .16, .26), (.66, .24, .28)], .07, .055), ([(.5, -.16, .24), (.66, -.12, .3)], .065, .055), voxel=.018)
    for x, y in ((.68, .27), (.7, -.1)):  # webbed feet
        for a in (-26, 0, 26):
            with at(x, y, .3, rot=-40 + a):
                tube([(0, -.03, 0), (0, .07, 0)], .024, 'crust', r_end=.014)
    aura([(-.3, .24, .3), (-.14, .4, .3), (.1, .34, .3), (.3, .44, .28)]), aura([(.44, .22, .26), (.6, .4, .26), (.84, .36, .24), (.92, .44, .24)], .024, 'gWhite')
    aura([(-.72, .22, .24), (-.84, .34, .24), (-.76, .44, .24)], .022)
    for x, y, r in ((-.9, .14, .03), (-.86, -.12, .022), (.86, -.18, .028), (.24, -.34, .024)):
        ball(x, y, .2, r, 'gWhite', sub=3)


@item('koi')
def _():
    # it circles a pearl of light
    tor(0, -.02, .05, .84, .05, 'gCyan', arc=250, start=70), tor(0, -.02, .05, .7, .024, 'gWhite', arc=170, start=190)
    ball(.06, -.06, .16, (.2, .2, .17), 'gWhite'), tor(.06, -.06, .16, .26, .02, 'gCyan')
    C = [(.62 * math.cos(math.radians(a)) * k, .62 * math.sin(math.radians(a)) * k) for a, k in ((62, 1.12), (92, 1.08), (124, 1.04), (156, 1.03), (190, 1.03), (224, 1.04), (258, 1.06), (290, 1.12))]
    P = [(x, y, .26) for x, y in C]
    W_ = (.2, .235, .24, .225, .195, .15, .1, .06)
    fuse('white', *[([P[i], P[i + 1]], W_[i], W_[i + 1]) for i in range(7)], voxel=.03)
    for i, (k, r, o) in enumerate(((0, .15, .02), (1, .19, -.05), (3, .18, .04), (4, .15, -.04), (6, .085, .0))):  # red saddles, and one of black
        x, y, z = P[k]
        d = math.hypot(x, y)
        fuse('ink' if i == 3 else 'pepper', (x * (1 + o / d), y * (1 + o / d), z + W_[k] * .5, (r, r * .82, W_[k] * .62), math.degrees(math.atan2(y, x))), voxel=.02, amp=.05, freq=9)
    # scales along the flank
    with merged():
        for i in range(1, 7):
            for t in (.0, .33, .66):
                a, b = P[i - 1 + (i > 6)], P[min(i, 7)]
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                w = W_[i - 1] + (W_[min(i, 7)] - W_[i - 1]) * t
                th = math.degrees(math.atan2(y, x))
                for q in (-.55, -.05, .45):
                    d = math.hypot(x, y) + q * w
                    with at(d * math.cos(math.radians(th)), d * math.sin(math.radians(th)), .26 + w * math.sqrt(1 - q * q) + .002, rot=th):
                        tor(0, 0, 0, .042 * (w / .2 + .3), .006, 'boneD', arc=170, start=-175)
    # fins like wet silk
    for x, y, rot, L, w, z in ((-.62, .42, 44, .5, .19, .2), (-.24, .5, 200, .36, .13, .2), (-.76, -.16, 74, .34, .12, .2), (-.42, -.7, 128, .34, .11, .2), (.2, -.66, 236, .56, .17, .22), (.22, -.64, 272, .6, .15, .24), (.22, -.62, 300, .44, .13, .21)):
        with at(x, y, z, rot=rot):
            poly(soft([(-.03, 0), (-w, L * .55), (-w * .7, L), (0, L * .84), (w * .7, L), (w, L * .5), (.03, 0)], 3), 0, .03, 'peach' if L > .4 else 'fleshL', bevel=.01)
            for k in (-.6, -.2, .2, .6):
                tube([(0, .02, .018), (w * k, L * .5, .02), (w * k * 1.05, L * .84, .014)], .008, 'white', r_end=.003)
    # head: eyes, barbels, lips
    hx, hy, _z = P[0]
    for s, (dx, dy) in ((1, (.1, .1)), (-1, (.0, -.13))):
        ball(hx + dx, hy + dy, .4, (.04, .04, .028), 'ink'), ball(hx + dx + .01, hy + dy + .012, .424, .013, 'gCyan', sub=3)
    fuse('fleshL', (hx + .2, hy - .06, .28, (.05, .08, .06)), voxel=.014)
    for dy, e in ((.03, .16), (-.12, -.2)):
        tube([(hx + .17, hy + dy, .3), (hx + .32, hy + dy + e * .3, .3), (hx + .36, hy + dy + e, .28)], .017, 'butter', r_end=.004)
    for x, y, r in ((.7, .14, .04), (.8, -.16, .028), (-.05, .92, .03), (.86, .86, .036), (-.88, -.8, .035)):
        ball(x, y, .16, r, 'gWhite', sub=3)


@item('heron')
def _():
    # in flight: neck folded, legs trailing, both wings open
    for i, (a, L, m) in enumerate(((-64, .5, 'navy'), (-50, .56, 'berryL'), (-36, .6, 'snow'), (-22, .6, 'berryL'), (-8, .56, 'snow'), (6, .5, 'berryL'), (20, .42, 'snow'))):  # far wing, swept up
        feather(L, .085, m, 'white', .08, .02, .1 + .012 * i, a, .025)
    fuse('snow', (.06, -.06, .26, (.32, .13, .14)), ([(-.18, -.03, .28), (-.36, .1, .3), (-.28, .22, .3), (-.44, .3, .31)], .09, .052), (-.5, .29, .31, (.1, .075, .07)), ([(.3, -.09, .24), (.46, -.12, .22)], .09, .045), voxel=.02)
    for i, (a, L, m) in enumerate(((-128, .5, 'navy'), (-117, .54, 'berryL'), (-106, .54, 'snow'), (-95, .5, 'berryL'), (-140, .44, 'berryL'))):  # near wing, on the downstroke
        feather(L, .085, m, 'white', -.02 + .03 * i, -.02, .36 + .014 * i, a, .025)
    fuse('snow', (.02, .0, .42, (.17, .085, .05)), voxel=.018)
    cone(-.76, .275, .32, .035, .36, 'butter', rot=88, seg=14), tube([(-.6, .29, .355), (-.92, .272, .325)], .007, 'ink')
    ball(-.55, .315, .37, (.024, .024, .016), 'gCyan'), tube([(-.58, .35, .36), (-.48, .345, .375), (-.34, .37, .36), (-.18, .42, .33)], .026, 'navy', r_end=.005)
    for y, d in ((-.1, 0), (-.15, -.05)):
        tube([(.42, y, .24), (.66, y - .02 + d, .23), (.88, y - .04 + d, .22)], .018, 'butter', r_end=.013)
        for a in (-24, 0, 24):
            with at(.88, y - .04 + d, .22, rot=-92 + a):
                tube([(0, 0, 0), (0, .075, 0)], .012, 'butter', r_end=.004)
    # it leaves tea-coloured steam behind
    aura([(-.12, -.3, .1), (.12, -.4, .1), (.4, -.33, .1), (.7, -.42, .1), (.93, -.34, .1)], .034), aura([(.3, .1, .1), (.55, .2, .1), (.74, .1, .1), (.93, .18, .1)], .026, 'gWhite')
    aura([(-.92, .1, .1), (-.76, .04, .1), (-.6, .1, .1)], .024)
    for x, y, r in ((-.86, -.2, .03), (-.68, -.34, .022), (.84, .38, .03), (.66, .44, .02)):
        ball(x, y, .2, r, 'gCyan', sub=3)


# ------------------------------------------------------------------ dim sum and cockatrice of the deep
def scallop(x, y, z, r, rot=0, m='peach'):
    with at(x, y, z, rot=rot, s=r):
        poly(soft([(-.9, -.1), (-1, .5), (-.5, .95), (0, 1.05), (.5, .95), (1, .5), (.9, -.1), (.35, -.55), (-.35, -.55)], 3), 0, .3, m, bevel=.12)
        for a in (-56, -28, 0, 28, 56):
            t = math.radians(a)
            tube([(0, -.45, .2), (.62 * math.sin(t), -.45 + .8 * math.cos(t), .22), (.95 * math.sin(t), -.45 + 1.36 * math.cos(t), .1)], .075, 'cream', r_end=.1)


@item('deepsea')
def _():
    basket('tealD', 'brass', 'navy', 'nori')
    for i in range(12):  # a reef round the rim, clear of the faces
        a = math.radians(90 * (i // 3) + (i % 3 - 1) * 19)
        x, y = .89 * math.cos(a), .89 * math.sin(a)
        if i % 3 == 0:
            scallop(x, y, .32, .1, math.degrees(a) - 90, ('peach', 'mochi')[i // 3 % 2])
        elif i % 3 == 1:
            fuse('pepper', *[([(x, y, .3), (x + .07 * math.cos(b), y + .07 * math.sin(b), .36), (x + .11 * math.cos(b + .3), y + .11 * math.sin(b + .3), .37)], .032, .018) for b in (0, 1.6, 3.1, 4.7)], voxel=.014)
        else:
            poly(star_pts(.115, .05), .32, .05, 'syrup', x=x, y=y, rot=i * 33, bevel=.018)
            scatter(x, y, .355, .05, .05, 7, .011, 'cream', 'ball')
    family(lambda: (bun('mochi', pleats=False, blush='salmon', drip=None), lump(-.02, .52, .44, (.34, .26, .16), 'ink', .14, 5, ridge=.3),
                    [poly(soft([(-.05, 0), (0, .05), (.06, .01), (.01, -.04)], 3), .6, .015, 'brass', x=x, y=y, rot=x * 300, bevel=.003) for x, y in ((-.14, .5), (.12, .6), (.04, .42))]))
    with at(0, 0, .42):  # a pearl in the middle, held by kelp
        for k in range(6):
            with at(rot=k * 60):
                tube([(.06, 0, 0), (.16, .04, .06), (.25, -.02, .02)], .035, 'leafD', r_end=.012, flat=.5)
        ball(0, 0, .07, .12, 'snow'), tor(0, 0, .05, .135, .02, 'gCyan'), shine(-.04, .05, .175, .03, .018, 35)


@item('mochicock')
def _():
    # a tail of skewered dango, shaved with truffle
    for i, (a, L) in enumerate(((-122, 1.0), (-98, 1.12), (-74, 1.16), (-50, 1.06))):
        with at(.3, -.1, .12 + .02 * (i % 2), rot=a):
            tube([(0, .0, 0), (0, L + .12, 0)], .022, 'wood')
            for k in range(4):
                r = .135 - .008 * k
                fuse(('mochi', 'white', 'lime', 'mochi')[(k + i) % 4], (0, .36 + k * .225, .02, (r, r * .9, r)), voxel=.02)
                shine(-.04, .4 + k * .225, .02 + r * .95, .026, .015, 30)
            drips(0, .98, .13, .1, [(0, .07)], 'syrup', .024)
    with at(-.5, 0, .06, s=1.0), dyed(pepper='mochi', redD='plum', syrup='cream', leaf='berryL', leafD='berry', butter='peach'):
        REG['cockatrice']()
    with at(-.5, 0, .06):
        lump(-.24, .7, .5, (.2, .13, .11), 'ink', .14, 5, ridge=.3)  # it wears the truffle as a comb
        for i in range(12):
            a = i * 2.4
            ball(-.24 + .15 * math.sqrt(i / 12) * math.cos(a), .7 + .09 * math.sqrt(i / 12) * math.sin(a), .6, .022, 'crustD', sub=3)
        for x, y, a in ((.08, .02, 20), (.24, -.16, -30), (-.1, -.26, 50), (.3, -.34, 10)):
            with at(x, y, .66 - abs(x) * .3, rot=a, rx=-14):
                cyl(0, 0, 0, .095, .025, 'crustD', bevel=.008, seg=28), cyl(0, 0, .015, .08, .01, 'cloth', bevel=.002, seg=28)
                tube([(-.05, .02, .023), (0, 0, .023), (.05, .03, .023)], .007, 'cream', r_end=.003)
        for x, y in ((-.02, -.3), (-.2, -.08), (.12, -.4)):
            poly(soft([(-.05, 0), (0, .05), (.06, .01), (.01, -.04)], 3), .55, .012, 'brass', x=x, y=y, rot=x * 200, bevel=.002)


# ------------------------------------------------------------------ cookbooks
def book(cover, band, clasp='brass', page='pCream', ribbon='red'):
    """A thick closed book, spine to the left. Drawings go on top at z .38."""
    poly(rr(.86, 1.84, .07), .06, .1, cover, bevel=.03)
    box(.02, 0, .17, .78, 1.72, .18, page, bevel=.02)
    with merged():
        for i in range(6):
            box(.02, 0, .1 + i * .03, .79, 1.73, .006, 'cloth', bevel=0)
    poly(rr(.86, 1.84, .07), .3, .09, cover, bevel=.03)
    fuse(cover, ([(-.4, -.86, .18), (-.4, .86, .18)], .1), voxel=.022)
    for y in (-.62, -.2, .22, .64):  # raised cords on the spine
        tor(-.4, y, .18, .105, .02, band, axis='y')
    seam(rr(.68, 1.64, .05), .35, band, .012, x=.05)
    for sx, sy in ((1, 1), (1, -1)):
        with at(.05 + sx * .37, sy * .91, 0, s=(-sx, -sy, 1)):
            poly([(0, 0), (.2, 0), (.2, .05), (.07, .07), (.05, .2), (0, .2)], .355, .03, clasp, bevel=.008)
    box(.4, 0, .22, .1, .2, .3, clasp, bevel=.022), cyl(.42, 0, .385, .045, .03, 'dark', bevel=.008)
    tube([(.2, -.88, .2), (.21, -.95, .22), (.26, -.95, .24)], .03, ribbon, flat=.4)


@item('booksoup')
def _():
    book('redD', 'pButter')
    lathe([(.0, 0), (.13, .0), (.16, .03), (.28, .22), (.3, .3), (.27, .31)], 'white', x=.04, y=-.34, z=.4, soft=True)
    poly(circ(.27, .06), .5, .05, 'soup', x=.04, y=-.04, bevel=.015)
    for x, y, m in ((-.08, -.03, 'leaf'), (.1, -.05, 'pepper'), (.17, -.03, 'leaf'), (.02, -.02, 'crumb')):
        ball(x, y, .535, (.035, .022, .02), m, sub=3)
    tor(.04, -.2, .4, .262, .014, 'navy', axis='y')
    for x, s in ((-.1, 1.0), (.05, 1.3), (.2, 1.0)):
        steam(x, .08, .42, 1.2 * s, 'gWhite')
    text(.04, .66, .37, 'SOUP', .2, 'brass')
    text(.04, -.62, .37, '1-2-3', .13, 'brass')


@item('bookseaweed')
def _():
    book('tealD', 'copper', 'copper', ribbon='leaf')
    for x, a, L, m in ((-.22, 6, 1.3, 'leafD'), (-.06, -4, 1.55, 'nori'), (.12, 5, 1.42, 'leafD'), (.26, -7, 1.1, 'nori')):  # kelp grows out of the pages
        tube([(x, -.78, .38), (x + .06, -.78 + L * .25, .42), (x - .05, -.78 + L * .5, .42), (x + .05, -.78 + L * .75, .42), (x + a * .004, -.78 + L, .39)], .058, m, flat=.35, r_end=.014)
        for k in (.3, .52, .74):
            veg(x + .07 * (1 if k != .52 else -1), -.78 + L * k + .05, .42, .5, -50 if k != .52 else 50, 'leaf' if m == 'nori' else 'leafD')
    for x, y, r in ((-.16, .1, .035), (.05, -.3, .04), (.2, .22, .03), (-.02, .52, .032)):
        ball(x, y, .46, r, 'lime', sub=3)
    for x, y, r in ((.26, .66, .04), (.2, .78, .025), (-.18, .78, .03)):
        tor(x, y, .4, r, .008, 'gCyan')
    lens(.04, -.02, .43, .085, 'gGreen', 'copper')
    fuse('leafD', ([(.44, .16, .3), (.36, .3, .4), (.12, .3, .43)], .035, .015), ([(-.46, -.4, .2), (-.36, -.46, .4), (-.1, -.44, .43)], .04, .016), voxel=.016)


@item('bookink')
def _():
    book('ink', 'gViolet', 'steel', page='boneD', ribbon='plum')
    # something inside wants out
    fuse('plumD', (.04, .3, .38, (.24, .3, .15)), (.04, .56, .38, (.19, .2, .1)), voxel=.022, amp=.03, freq=8)
    for s in (-1, 1):
        poly(soft([(s * .12, .5), (s * .32, .56), (s * .22, .76), (s * .06, .82)], 3)[::s], .38, .05, 'plumD', x=.04, bevel=.018)
        eye(.04 + s * .11, .13, .47, .062, 'gViolet', 'butter', (0, -.3))
    for i, pts in enumerate((((-.1, .02), (-.3, -.12), (-.28, -.4), (-.44, -.56), (-.36, -.72)), ((-.04, .0), (-.12, -.22), (-.04, -.5), (-.16, -.74), (-.06, -.86)), ((.1, .0), (.2, -.2), (.08, -.44), (.2, -.66), (.12, -.84)),
                             ((.18, .02), (.36, -.1), (.32, -.36), (.44, -.52), (.36, -.7)), ((-.14, .1), (-.36, .14), (-.44, .34), (-.34, .46)), ((.22, .1), (.4, .2), (.42, .42), (.34, .5)))):
        z = [.42, .43, .42, .42, .4][:len(pts)]
        tube([(x, y, q) for (x, y), q in zip(pts, z)], .055, 'plumD', r_end=.014)
        for k, p in enumerate(spaced(path([(x, y, q) for (x, y), q in zip(pts, z)]), .085)[2:-1]):
            ball(p.x, p.y, p.z + .05 - .003 * k, .02 - .001 * k, 'fleshL', sub=2)
    fuse('ink', *[(x, y, .36, (r, r * .7, .03)) for x, y, r in ((-.2, -.86, .1), (.26, -.82, .08), (.3, .8, .07))], voxel=.014)
    for x, y in ((-.3, .74), (.33, .68), (-.34, -.3)):
        ball(x, y, .37, .022, 'gViolet', sub=3)


# ------------------------------------------------------------------ chopsticks
def tray_box(m, inner, trim):
    """A long lacquered case, open."""
    poly(rr(.88, 1.86, .12), .06, .12, m, bevel=.035)
    poly(rr(.76, 1.74, .09), .115, .03, inner, bevel=.01)
    tube([(*p, .15) for p in rr(.82, 1.8, .11)], .045, m, closed=True, smooth=False)
    tube([(*p, .19) for p in rr(.82, 1.8, .11)], .012, trim, closed=True, smooth=False)


def stick(x0, y0, x1, y1, m, tip, band='brass', z=.3, r=.055):
    a = math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90
    L = math.hypot(x1 - x0, y1 - y0)
    with at(x0, y0, z, rot=a):
        lathe([(r * .9, 0), (r, .03), (r * .9, L * .45), (r * .5, L * .97), (r * .3, L)], m, seg=8)
        lathe([(r * .74, L * .7), (r * .54, L * .955), (r * .34, L * 1.005)], tip, seg=16)
        for t in (.03, .3, .34):
            cyl(0, L * t + .03, 0, r * 1.12, .035, band, axis='y', bevel=.008)


@item('chopsticks')
def _():
    tray_box('red', 'cream', 'brass')
    stick(-.2, -.84, -.04, .72, 'wood', 'red'), stick(.17, -.84, .07, .72, 'wood', 'red')
    box(0, -.3, .2, .66, .13, .1, 'navy', bevel=.04)  # the rest
    for x in (-.25, 0, .25):
        tor(x, -.3, .255, .045, .009, 'white', arc=180)
    # a taste of three things between the tips
    fuse('salmon', (.01, .7, .4, (.17, .12, .1)), voxel=.018), ball(-.07, .82, .42, .06, 'roe'), ball(.05, .84, .43, .05, 'roe'), veg(.16, .8, .42, .5, -40)
    for y in (-.62, .1):
        text(-.3, y, .14, '*', .16, 'red')


@item('crossedsticks')
def _():
    tray_box('ink', 'plumD', 'copper')
    stick(-.3, -.84, .3, .8, 'dark', 'gViolet', 'copper', .28, .06), stick(.3, -.84, -.3, .8, 'dark', 'gViolet', 'copper', .38, .06)
    tor(0, -.02, .4, .12, .035, 'copper'), lens(0, -.02, .42, .075, 'gRed', 'copper')
    fuse('ink', ([(-.3, .8, .4), (-.32, .5, .4), (-.3, .34, .4)], .05, .03), ([(.3, .8, .34), (.31, .6, .34)], .05, .03), voxel=.014)
    for s in (-1, 1):  # a squid arm winds up each of them
        tube([(s * (.27 - i * .021) + .075 * math.cos(i * 1.15), -.76 + i * .055, .36 + .075 * math.sin(i * 1.15)) for i in range(12)], .028, 'plum', r_end=.01)
    for x, y, r in ((-.24, .02, .04), (.27, .06, .032), (.02, -.6, .045), (.02, .56, .035)):
        ball(x, y, .16, (r * 1.4, r, .02), 'ink'), ball(x, y, .19, r * .4, 'gViolet', sub=3)


@item('mastersticks')
def _():
    tray_box('navy', 'ink', 'brass')
    for x in (-.16, .16):
        tube([(x, -.8, .2), (x, .8, .2)], .1, 'gAmber', r_end=.04, flat=.3)
    stick(-.17, -.86, -.1, .8, 'brass', 'gWhite', 'red', .32, .068), stick(.17, -.86, .1, .8, 'brass', 'gWhite', 'red', .32, .068)
    # a dragon in gold wire round the pair, and a lens to see every flavour
    tube([(.22 * math.sin(i * .62), -.62 + i * .055, .37 + .07 * math.cos(i * .62)) for i in range(20)], .032, 'copper', r_end=.018)
    lens(0, -.02, .46, .13, 'gCyan', 'brass', 8)
    for i, m in enumerate(('gRed', 'gGreen', 'gAmber', 'gViolet')):
        a = math.radians(45 + i * 90)
        ball(.25 * math.cos(a), -.02 + .25 * math.sin(a), .44, .04, m), tor(.25 * math.cos(a), -.02 + .25 * math.sin(a), .43, .045, .012, 'brass')
    for i in range(7):  # light at the tips
        a = math.radians(30 + i * 20)
        poly([(-.016, 0), (0, .12), (.016, 0)], .42, .014, 'gWhite', x=.13 * math.cos(a), y=.72 + .13 * math.sin(a), rot=math.degrees(a) - 90, bevel=0)


# ------------------------------------------------------------------ sachets
def sachet(m, band, seal='gun', torn=False):
    """A flat packet with crimped ends."""
    top = .5 if torn else .82
    poly([(-.4, -.88), (.4, -.88), (.4, top), (-.4, top)], .1, .08, m, bevel=.02)
    fuse(m, (0, -.05, .14, (.39, .7, .14)), (0, .42 if not torn else .2, .12, (.38, .34, .11)), (0, -.5, .13, (.385, .32, .12)), voxel=.026, amp=.025, freq=5)
    for x, y, a in ((-.3, .62, 24), (.3, .6, -20), (-.31, -.64, -28), (.29, -.66, 22))[2 if torn else 0:]:  # creases
        tube([(x, y, .15), (x * .7, y * .84, .2)], .014, m, r_end=.004)
    for y in (-.86,) if torn else (-.86, .86):
        box(0, y, .12, .8, .13, .05, m, bevel=.012)
        with merged():
            for i in range(17):
                box(-.36 + i * .045, y, .148, .018, .12, .014, band, bevel=0)
    for y in (-.76, .76)[:1 if torn else 2]:
        box(0, y, .13, .78, .03, .06, band, bevel=.01)


@item('sachetstock')
def _():
    sachet('pCream', 'soup')
    # a window, with the stock standing in it
    fuse('soup', (0, -.1, .24, (.26, .36, .09)), voxel=.02)
    tube([(*p, .27) for p in [(x, y - .1) for x, y in soft([(-.28, 0), (-.2, .3), (0, .4), (.2, .3), (.28, 0), (.2, -.3), (0, -.4), (-.2, -.3)], 4)]], .03, 'brass', closed=True, smooth=False)
    for x, y, m, r in ((-.1, -.22, 'leaf', .05), (.12, -.02, 'butter', .055), (-.04, .1, 'leaf', .04), (.08, -.3, 'crumb', .045)):
        ball(x, y, .33, (r, r * .7, .02), m, sub=3)
    shine(-.13, .1, .33, .05, .1, -20)
    # string and tag
    tube([(0, .8, .17), (.16, .66, .22), (.05, .5, .24), (.2, .42, .24)], .013, 'cloth')
    with at(.2, .4, .25, rot=-16):
        poly([(-.1, -.12), (.1, -.12), (.1, .06), (0, .14), (-.1, .06)], 0, .025, 'red', bevel=.006), cyl(0, .07, .016, .018, .01, 'ink', bevel=0)
        veg(0, -.04, .02, .32, 20, 'lime')
    text(-.12, .52, .235, '5x', .15, 'redD')


@item('sachetgarlic')
def _():
    sachet('ink', 'gViolet')
    # a bulb of it, aged black
    for x, w, z in ((-.19, .1, .24), (.19, .1, .24), (-.1, .115, .28), (.1, .115, .28), (0, .12, .31)):
        fuse('plum' if x else 'berryL', (x, -.24, z, (w, .17, .1)), ([(x, -.14, z), (x * .6, .0, z - .01), (x * .2, .1, z - .02)], w * .7, .03), voxel=.016)
        tube([(x * .2, .1, z + .02), (x * .8, -.1, z + .085), (x, -.24, z + .1), (x * .9, -.38, z + .05)], .007, 'white', r_end=.003)
    fuse('boneD', ([(0, .04, .29), (.02, .18, .29), (-.03, .3, .27)], .05, .02), (0, -.39, .27, (.12, .04, .06)), voxel=.016)
    for i in range(7):
        a = -90 + (i - 3) * 22
        t = math.radians(a)
        tube([(.08 * math.cos(t), -.4 + .03 * math.sin(t), .28), (.16 * math.cos(t), -.42 + .12 * math.sin(t), .26)], .01, 'cloth', r_end=.004)
    for x, y in ((-.24, .5), (0, .56), (.24, .5)):  # three small skulls of warning
        fuse('bone', (x, y, .25, (.062, .055, .035)), voxel=.012), box(x, y - .06, .25, .06, .05, .04, 'bone', bevel=.012)
        for s in (-1, 1):
            ball(x + s * .024, y, .283, (.016, .018, .008), 'ink')
    for x, s in ((-.18, .9), (.2, 1.1)):
        steam(x, .06, .3, s, 'gViolet')


@item('sachetice')
def _():
    sachet('tealD', 'gCyan', torn=True)
    # torn open at the top: the ice has already started to grow
    pts = [(-.4, .5), (-.3, .62), (-.2, .53), (-.1, .66), (0, .56), (.1, .68), (.2, .55), (.3, .64), (.4, .52)]
    poly(pts + [(.38, .34), (-.38, .34)], .2, .04, 'chrome', bevel=.008)
    for x, r, k, l in ((-.22, .46, 1, 16), (.02, .56, 2, 0), (.24, .44, 5, -16)):
        chunk(x, .46, .2, r, k, 'ice', 4, l)
    fuse('snow', *[(x, .44 + .03 * math.sin(i * 2.4), .27, (.1, .075, .06)) for i, x in enumerate((-.28, -.14, 0, .14, .28))], voxel=.02, amp=.03, freq=10)
    with at(0, -.2, .3):  # the mark: a snow crystal
        for a in range(0, 360, 60):
            with at(rot=a):
                tube([(0, 0, 0), (0, .24, 0)], .02, 'gWhite', smooth=False)
                for s in (-1, 1):
                    tube([(0, .13, 0), (s * .07, .2, 0)], .014, 'gWhite', smooth=False)
        ball(0, 0, .0, .045, 'gCyan')
    frost([(-.3, -.68), (-.1, -.72), (.12, -.68), (.32, -.72)], .19, .035)
    text(0, -.58, .235, 'S O S', .12, 'gCyan')


# ------------------------------------------------------------------ ice, pearl, lotus, lantern
@item('mirrorice')
def _():
    # a hand mirror, its glass one clean sheet of ice
    grip(-.93, -.3, .11, 'navy', z=.18)
    tube([(.37 * math.cos(math.tau * i / 48), .36 + .5 * math.sin(math.tau * i / 48), .2) for i in range(48)], .07, 'steel', closed=True, smooth=False)
    tube([(.37 * math.cos(math.tau * i / 48), .36 + .5 * math.sin(math.tau * i / 48), .262) for i in range(48)], .016, 'brass', closed=True, smooth=False)
    poly(circ(.35, .48, 48), .16, .06, 'gCyan', y=.36, bevel=.01), poly(circ(.33, .46, 48), .2, .03, 'ice', y=.36, bevel=.01)
    for pts in ([(-.24, .6), (-.05, .5), (.02, .28), (.2, .12)], [(-.05, .5), (.1, .66), (.12, .8)], [(.02, .28), (-.14, .16), (-.2, .02)]):
        tube([(x, y, .225) for x, y in pts], .01, 'gWhite', smooth=False, r_end=.004)
    for x, y, r, k, l in ((-.33, .02, .26, 1, 50), (.34, .06, .24, 4, -50), (0, .88, .16, 2, 0), (-.34, .7, .18, 3, 60), (.35, .68, .18, 6, -62)):
        chunk(x, y, .24, r, k, 'ice', 4, l)
    fuse('bone', (0, -.17, .24, (.13, .1, .09)), voxel=.018)
    for s in (-1, 1):
        ball(s * .045, -.16, .32, (.026, .03, .014), 'gCyan')
    frost([(-.24, -.08), (-.1, -.06), (.1, -.06), (.24, -.08)], .27, .035)
    shine(-.16, .56, .24, .03, .16, -24)


@item('pearl')
def _():
    # an oyster from the trench, prised open
    for k, (m, z, s) in enumerate((('ink', .06, 1), ('plumD', .1, .92), ('tealD', .13, .8))):
        poly(soft([(x * s, y * s - .02) for x, y in ((-.44, -.1), (-.4, .2), (-.2, .4), (.06, .44), (.3, .34), (.44, .1), (.4, -.18), (.18, -.4), (-.12, -.44), (-.34, -.32))], 4), z, .07, m, bevel=.025)
    for i in range(12):
        a = math.tau * i / 12 + .2
        rock(.42 * math.cos(a), -.01 + .4 * math.sin(a), .13, (.06, .05, .045), 'ink' if i % 3 else 'boneD', jitter=.25)
    fuse('fleshD', *[(.24 * math.cos(a), -.02 + .22 * math.sin(a), .19, (.1, .07, .05), math.degrees(a) + 90) for a in (i * math.tau / 9 for i in range(9))], voxel=.018, amp=.03, freq=10)
    ball(0, -.01, .28, .19, 'black'), ball(0, -.01, .29, (.186, .186, .186), 'ink')
    tor(0, -.01, .26, .2, .014, 'gViolet'), tor(0, -.01, .22, .235, .01, 'gCyan')
    shine(-.07, .07, .455, .05, .028, 38), ball(.07, -.09, .44, (.04, .016, .01), 'gViolet', rot=40)
    for i in range(6):  # it pulls the light in
        a = math.tau * i / 6 + .3
        tube([(.4 * math.cos(a), -.01 + .4 * math.sin(a), .22), (.31 * math.cos(a + .28), -.01 + .31 * math.sin(a + .28), .3), (.21 * math.cos(a + .5), -.01 + .21 * math.sin(a + .5), .33)], .012, 'gViolet', r_end=.004)


@item('lotus')
def _():
    for x, y, r, a in ((-.62, -.18, .3, 40), (.62, -.16, .31, 200), (-.3, -.34, .16, 110), (.36, -.34, .15, 290)):  # pads
        pts = [(r * math.cos(math.radians(a + 18 + i * 324 / 28)), r * .62 * math.sin(math.radians(a + 18 + i * 324 / 28))) for i in range(29)] + [(0, 0)]
        poly(pts, .06, .05, 'leafD', x=x, y=y, bevel=.018)
        for k in range(5):
            t = math.radians(a + 50 + k * 56)
            tube([(x, y, .09), (x + r * .8 * math.cos(t), y + r * .5 * math.sin(t), .088)], .008, 'lime', r_end=.003)
        frost([(x + r * .9 * math.cos(math.radians(a + q)), y + r * .55 * math.sin(math.radians(a + q))) for q in (90, 130, 170)], .09, .026)
    # petals of ice in three rings
    for n, L, w, m, z, spread, o in ((9, .62, .13, 'berryL', .12, 84, 0), (8, .54, .115, 'ice', .19, 66, 0), (6, .42, .1, 'snow', .26, 44, 0), (4, .3, .085, 'ice', .32, 24, 0)):
        for i in range(n):
            a = (i - (n - 1) / 2) / ((n - 1) / 2) * spread
            k = L * (1 - .1 * abs(a) / 84)
            with at(0, -.24 + .02 * (z * 4), z + .006 * (i % 2), rot=-a):
                poly(soft([(0, 0), (w, k * .4), (w * .8, k * .76), (0, k * 1.06), (-w * .8, k * .76), (-w, k * .4)], 3), 0, .035, m, bevel=.014)
                tube([(0, .05, .02), (0, k * .9, .016)], .009, 'gCyan', r_end=.003)
    ball(0, .0, .36, (.085, .085, .05), 'gAmber')
    for i in range(9):
        a = math.tau * i / 9
        tube([(.05 * math.cos(a), .05 * math.sin(a), .39), (.1 * math.cos(a), .03 + .1 * math.sin(a), .42)], .009, 'butter'), ball(.1 * math.cos(a), .03 + .1 * math.sin(a), .425, .016, 'gWhite', sub=2)
    for x, r, k, l in ((-.86, .22, 1, 34), (.88, .22, 4, -34), (-.42, .2, 2, 30), (.44, .2, 6, -30)):
        chunk(x, -.24, .1, r, k, 'ice', 3, l)
    tube([(-.94, -.4, .03), (-.5, -.43, .03), (0, -.4, .03), (.5, -.43, .03), (.94, -.4, .03)], .035, 'gCyan', r_end=.02)


@item('lanternfish')
def _():
    # paper ribs over a fish, with the light inside
    fuse('pAmber', (.12, -.05, .22, (.5, .34, .24)), (-.24, -.08, .22, (.26, .28, .22)), ([(.54, -.03, .2), (.72, .0, .18)], .15, .07), voxel=.028)
    for i, x in enumerate((-.2, -.04, .12, .28, .44)):  # hoops
        r = (.32, .35, .355, .33, .27)[i]
        tube([(x + .03 * math.cos(a), -.05 + r * math.sin(a), .22 + (.245 - .02 * abs(i - 2)) * math.cos(a)) for a in (math.radians(-88 + k * 17.6) for k in range(11))], .015, 'redD')
    fuse('gAmber', (.12, -.04, .39, (.24, .17, .085)), voxel=.02)
    tor(.12, -.04, .475, .1, .016, 'pRedD')
    # jaw full of needles
    fuse('leatherD', ([(-.3, .14, .3), (-.52, .06, .32), (-.58, -.02, .32)], .1, .05), ([(-.26, -.3, .3), (-.52, -.32, .32), (-.66, -.2, .34)], .11, .055), voxel=.02, amp=.02, freq=9)
    poly(soft([(-.28, .06), (-.54, .0), (-.6, -.16), (-.48, -.26), (-.26, -.22)], 3), .3, .05, 'jam', bevel=.015)
    for i in range(6):
        cone(-.56 + i * .05, -.02 + i * .012, .37, .014, .13 - .01 * (i % 2) * 3, 'white', rot=176, seg=8)
        cone(-.62 + i * .058, -.18 - i * .012, .38, .014, .12, 'white', rot=-6, seg=8)
    eye(-.32, .14, .41, .075, 'gCyan', 'ink', (-.4, .1))
    # lure: a second, smaller lantern on a rod
    tube([(-.16, .26, .34), (-.3, .42, .36), (-.56, .44, .36), (-.72, .32, .36)], .02, 'leatherD', r_end=.012)
    lathe([(.04, 0), (.1, .05), (.11, .1), (.1, .15), (.04, .2)], 'gWhite', x=-.76, y=.09, z=.36, soft=True)
    for y in (.09, .285):
        cyl(-.76, y, .36, .055, .025, 'ink', axis='y', bevel=.006)
    tube([(-.76, .08, .37), (-.77, -.02, .37)], .012, 'red', r_end=.006)
    # fins of folded paper
    for x, y, rot, L, w in ((.12, .27, -20, .2, .16), (.3, .24, -34, .18, .13), (.74, .0, -62, .28, .13), (.74, .0, -118, .28, .13), (.76, .0, -90, .22, .1), (.1, -.34, 196, .15, .12), (-.04, -.16, -128, .22, .1)):
        with at(x, y, .2 if y < .2 and x > .5 or y > .2 or y < -.3 else .46, rot=rot):
            poly([(-w * .3, 0), (-w, L * .9), (-w * .5, L * .78), (0, L), (w * .5, L * .78), (w, L * .9), (w * .3, 0)], 0, .03, 'pRed', bevel=.006)
            for k in (-.6, 0, .6):
                tube([(w * k * .3, .01, .018), (w * k, L * .82, .018)], .008, 'pButter', smooth=False)
    for x, y, r in ((-.92, .02, .02), (-.9, .3, .024), (.92, .34, .022), (-.58, .24, .016)):
        ball(x, y, .36, r, 'gAmber', sub=3)


# ------------------------------------------------------------------ the belt
@item('kaiten')
def _():
    poly(rr(2.88, .88, .4), .04, .12, 'steel', bevel=.035)
    poly(rr(2.7, .7, .34), .11, .05, 'dark', bevel=.012)
    # crescent slats run round a middle island
    with merged():
        for s in (-1, 1):
            for i in range(17):
                x = -.98 + i * .1225
                poly([(-.052, -.125), (-.018, 0), (-.052, .125), (.052, .125), (.086, 0), (.052, -.125)][::1], .15, .035, 'gun', x=x, y=s * .215, rot=0 if s > 0 else 180, bevel=.008)
    with merged():
        for s in (-1, 1):
            for i in range(7):
                a = math.radians(-78 + i * 26)
                with at(s * (1.0 + .215 * math.cos(a)), .215 * math.sin(a), .15, rot=math.degrees(a) * s + (0 if s > 0 else 180)):
                    box(0, 0, 0, .25, .1, .035, 'gun', bevel=.012)
    poly(rr(2.2, .13, .06), .18, .1, 'red', bevel=.03)
    for x in (-.8, -.4, 0, .4, .8):
        box(x, 0, .236, .2, .05, .02, 'gAmber', bevel=.006)
    for s in (-1, 1):
        for m, y in (('chrome', .4), ('brass', .365)):
            box(0, s * y, .16, 2.1, .03, .12 if m == 'chrome' else .06, m, bevel=.01)
        cyl(s * 1.0, 0, .2, .1, .12, 'brass', bevel=.02), bolts([(s * 1.0, 0)], .27, .05, 'steel')
        bolts([(s * 1.26, .27), (s * 1.26, -.27)], .13, .032, 'chrome')
    # three plates already on their way
    for x, y, rim, food in ((-.86, .2, 'brass', 'butter'), (.1, -.2, 'red', 'pepper'), (.92, .2, 'red', 'salmon')):
        cyl(x, y, .2, .165, .035, rim, bevel=.012), cyl(x, y, .22, .125, .02, 'white', bevel=.005)
        fuse('rice', (x, y, .26, (.09, .05, .04)), voxel=.012), fuse(food, (x, y, .3, (.1, .055, .025)), voxel=.012)
    # its motor, geared straight to the end roller
    cyl(-1.2, 0, .24, .1, .12, 'tealD', bevel=.02), gear(1.24, 0, .24, .12, 12, 'brass', .05)
    for s, t in ((-1, 0), (1, 180)):  # which way it runs
        for k in range(2):
            poly([(-.045, .04), (.03, 0), (-.045, -.04), (-.02, 0)], .172, .015, 'gCyan', x=s * -.35 + k * .08 * -s, y=s * .215, rot=t + 180, bevel=0)


def dish(kind):
    """A plate seen from above: gold with a hammered rim, or red lacquer with a gold line."""
    rim, inner, line = ('brass', 'pButter', 'copper') if kind == 'gold' else ('red', 'redD', 'brass')
    lathe([(.2, 0), (.3, .02), (.43, .1), (.46, .13), (.44, .15), (.32, .08), (.0, .065)], rim, z=.0, axis='z', seg=72)
    cyl(0, 0, .075, .31, .03, inner, bevel=.008, seg=64)
    tor(0, 0, .15, .445, .014, line), tor(0, 0, .098, .305, .01, line)
    for i in range(12):
        a = math.tau * i / 12
        if kind == 'gold':
            ball(.385 * math.cos(a), .385 * math.sin(a), .122, (.028, .028, .012), 'pButter', sub=3)
        else:
            tor(.385 * math.cos(a), .385 * math.sin(a), .125, .024, .007, 'brass', arc=180, start=math.degrees(a) - 90)


def rice(x, y, z=.17, w=.24, h=.1, rot=0):
    with at(x, y, z, rot=rot):
        fuse('rice', (0, 0, 0, (w, h, .08)), voxel=.018, amp=.02, freq=16)


def nigiri(top, y=0, rot=-24, stripes=None, w=.27, h=.115):
    with at(0, y, 0, rot=rot):
        rice(0, 0, w=.23, h=.105)
        fuse(top, (0, 0, .255, (w, h, .05)), ([(-w * .8, 0, .245), (-w * 1.06, -.02, .2)], h * .55, h * .4), ([(w * .8, 0, .245), (w * 1.04, .01, .2)], h * .55, h * .4), voxel=.015)
        for i in range(5 if stripes else 0):
            x = -w * .72 + i * w * .36
            tube([(x - .03, h * .82, .27), (x + .015, 0, .312), (x - .02, -h * .82, .27)], .012, stripes)


def plated(iid, kind):
    def deco(fn):
        def model():
            dish(kind)
            fn()
        return item(iid)(model)
    return deco


@plated('tamago', 'gold')
def _():
    for y, r in ((.105, -16), (-.12, -16)):
        with at(0, y, 0, rot=r):
            rice(0, 0, w=.23, h=.085)
            box(0, 0, .26, .52, .17, .09, 'butter', bevel=.035)
            tube([(-.24, .02, .306), (.24, .03, .306)], .008, 'cookie')
            box(0, 0, .22, .075, .215, .18, 'nori', bevel=.012)


@plated('ebi', 'gold')
def _():
    for y, r in ((.12, -14), (-.13, -14)):
        with at(0, y, 0, rot=r):
            rice(.02, 0, w=.2, h=.08)
            fuse('fleshL', ([(-.24, -.02, .25), (-.08, .03, .275), (.12, .02, .26), (.22, 0, .23)], .085, .045), voxel=.016)
            for i in range(6):
                x = -.23 + i * .075
                tube([(x - .02, .085, .26), (x + .012, .02, .345 - abs(i - 2) * .008), (x - .01, -.075, .26)], .014, 'pepper')
            for s in (-1, 1):  # tail fan
                poly(soft([(0, 0), (.12, .05), (.15, .015), (.1, -.01)], 3), .25, .03, 'pepper', x=.21, y=0, rot=s * 24 - 8, bevel=.008)


@plated('hotate', 'gold')
def _():
    scallop(0, .06, .14, .29, 0, 'mochi')
    for x, y, r in ((-.12, -.13, .115), (.13, -.12, .115), (0, .05, .125)):
        cyl(x, y, .24, r, .1, 'snow', bevel=.04)
        for k in (.4, .7):
            tor(x, y, .292, r * k, .006, 'crumb')
        ball(x, y + r * .1, .3, (.022, .022, .012), 'roe', sub=3)
    veg(.22, .16, .24, .5, -50), veg(-.23, .15, .24, .44, 48, 'leafD')


@plated('ikura', 'gold')
def _():
    for x, y in ((-.13, .1), (.13, -.1)):  # two gunkan
        poly(rr(.29, .25, .11), .2, .2, 'nori', x=x, y=y, rot=-14, bevel=.02), poly(rr(.24, .2, .09), .29, .04, 'rice', x=x, y=y, rot=-14, bevel=.01)
        for i in range(15):
            a, r = i * 2.4, .095 * math.sqrt((i + .5) / 15)
            ball(x + r * 1.15 * math.cos(a), y + r * math.sin(a), .335 + .03 * (1 - i / 15), .037, 'roe', sub=3)
            shine(x + r * 1.15 * math.cos(a) - .01, y + r * math.sin(a) + .012, .368 + .03 * (1 - i / 15), .009, .006, 30)
    veg(-.2, -.16, .16, .55, 60), veg(.2, .18, .16, .5, -120, 'leafD')


@plated('uni', 'gold')
def _():
    # half an urchin shell with the good part laid out in it
    for i in range(26):
        a = math.tau * i / 26 + .06 * math.sin(i * 3)
        with at(.24 * math.cos(a), .24 * math.sin(a), .16, rot=math.degrees(a) - 90, rx=14):
            cone(0, .07, 0, .022, .17 + .03 * (i % 3), 'plumD', seg=6)
    cyl(0, 0, .18, .25, .14, 'ink', bevel=.04), cyl(0, 0, .25, .2, .02, 'plum', bevel=.005)
    for i in range(5):
        with at(0, 0, .275, rot=i * 72 + 12):
            fuse('cheese', (0, .105, 0, (.05, .085, .04)), voxel=.012, amp=.02, freq=20)
            tube([(0, .04, .042), (0, .17, .03)], .007, 'syrup')
    ball(0, 0, .29, .035, 'gAmber')


@plated('otoro', 'gold')
def _():
    with at(0, .02, 0):
        nigiri('salmon', .1, -18), nigiri('salmon', -.12, -18)
    for y in (.12, -.1):
        with at(0, y, 0, rot=-18):
            for i in range(6):  # marbling
                x = -.22 + i * .082
                tube([(x, .08, .28), (x + .03, .02, .316), (x + .01, -.08, .28)], .012, 'fat', r_end=.007)
    for i in range(7):  # gold leaf
        a = i * 2.4
        poly(soft([(-.035, 0), (0, .035), (.04, .008), (.008, -.03)], 3), .325, .008, 'brass', x=.17 * math.sqrt(i / 7) * math.cos(a), y=.15 * math.sqrt(i / 7) * math.sin(a), rot=i * 50, bevel=.002)
    poly(star_pts(.045, .014, 4), .36, .012, 'gWhite', x=.2, y=.2, bevel=0)


@plated('kappa', 'red')
def _():
    for x, y in ((-.13, .12), (.13, .13), (-.14, -.12), (.12, -.13), (0, 0)):  # thin cucumber rolls
        z = .19 + (.05 if x == 0 else 0)
        cyl(x, y, z, .115, .16, 'nori', bevel=.02), cyl(x, y, z + .08, .098, .012, 'rice', bevel=.004)
        for i in range(8):
            a = math.tau * i / 8
            ball(x + .072 * math.cos(a), y + .072 * math.sin(a), z + .088, (.02, .012, .008), 'white', rot=i * 60, sub=2)
        cyl(x, y, z + .088, .045, .016, 'lime', bevel=.004), ball(x, y, z + .096, (.02, .02, .006), 'cream', sub=2)


@plated('saba', 'red')
def _():
    for y in (.11, -.12):
        with at(0, y, 0, rot=-18):
            rice(0, 0, w=.23, h=.09)
            fuse('steel', (0, 0, .25, (.27, .1, .05)), ([(-.2, 0, .24), (-.29, -.01, .2)], .06, .04), ([(.2, 0, .24), (.29, .0, .2)], .06, .04), voxel=.015)
            for i in range(6):  # mackerel stripes
                x = -.2 + i * .078
                tube([(x - .02, .09, .275), (x + .02, .05, .298), (x - .005, .015, .306)], .013, 'navy', r_end=.005)
            tube([(-.24, -.045, .285), (.24, -.04, .285)], .014, 'mochi')
    for i in range(6):
        cyl(-.02 + .02 * math.sin(i * 2), .13 - .05 * i, .33 - (.012 if i in (2, 3) else 0), .026, .018, 'lime', bevel=.004, seg=16)


@plated('tako', 'red')
def _():
    fuse('pepper', ([(-.02, -.02, .2), (.12, .05, .23), (.1, .2, .22), (-.06, .23, .21), (-.21, .12, .2), (-.22, -.08, .19), (-.08, -.24, .19), (.13, -.23, .18), (.27, -.1, .17), (.3, .05, .16)], .085, .022), voxel=.018)
    P = spaced(path([(-.02, -.02, .29), (.12, .05, .31), (.1, .2, .295), (-.06, .23, .28), (-.21, .12, .268), (-.22, -.08, .255), (-.08, -.24, .25), (.13, -.23, .232), (.27, -.1, .208)]), .062)
    for i, p in enumerate(P):  # suckers
        r = .029 - .0009 * i
        cyl(p.x, p.y, p.z, r, .02, 'fleshL', bevel=.006, seg=18), cyl(p.x, p.y, p.z + .01, r * .5, .008, 'fleshD', bevel=0, seg=14)
    veg(.24, .24, .16, .5, -50, 'leafD')


@plated('unagi', 'red')
def _():
    for y in (.11, -.12):
        with at(0, y, 0, rot=-18):
            rice(0, 0, w=.23, h=.09)
            box(0, 0, .25, .56, .2, .07, 'crustD', bevel=.03)
            for v in (-.055, 0, .055):
                tube([(-.25, v, .283), (-.08, v + .012, .29), (.1, v - .01, .29), (.25, v, .283)], .02, 'crust', flat=.4)
            for x in (-.19, -.1, .08, .16):
                tube([(x - .03, .09, .29), (x + .015, 0, .302), (x - .005, -.09, .29)], .011, 'syrup')
            box(.0, 0, .22, .06, .22, .17, 'nori', bevel=.012)
    scatter(0, 0, .32, .22, .2, 18, .011, 'cream', 'ball')
    steam(-.2, .16, .3, .7, 'gWhite')


@plated('fugu', 'red')
def _():
    for n, r, z in ((12, .25, .13), (8, .15, .16)):  # slices as thin as a petal
        for i in range(n):
            with at(rot=i * 360 / n + (8 if n == 8 else 0)):
                poly(soft([(-.03, r - .11), (-.065, r), (0, r + .06), (.065, r), (.03, r - .11)], 3), z + .008 * (i % 2), .014, 'ice' if i % 2 else 'snow', bevel=.004)
    fuse('butter', (0, -.01, .25, (.11, .1, .09)), voxel=.015)  # and the one who knows better
    with merged():
        for i in range(14):
            a = math.tau * i / 14
            cone(.105 * math.cos(a), -.01 + .1 * math.sin(a), .25, .012, .06, 'bone', rot=math.degrees(a) - 90, seg=6)
    for s in (-1, 1):
        ball(s * .042, .02, .33, (.024, .026, .012), 'white'), ball(s * .042, .02, .34, (.012, .014, .008), 'ink')
    fuse('salmon', (0, -.045, .335, (.024, .014, .012)), voxel=.006)
    ball(.2, .2, .2, .03, 'gViolet'), ball(-.21, -.18, .2, .024, 'gViolet')


@plated('maguro', 'red')
def _():
    nigiri('jam', .11, -18, 'pepper'), nigiri('jam', -.12, -18, 'pepper')
    fuse('lime', (.25, .18, .18, (.06, .05, .045)), voxel=.014, amp=.05, freq=14)
    for i in range(3):
        poly(soft([(-.05, -.03), (0, .045), (.05, -.03)], 3), .15 + .02 * i, .014, 'fleshL', x=-.25 + i * .02, y=-.2 - i * .015, rot=i * 40, bevel=.004)
    for i in range(3):
        poly([(-.012, 0), (0, .09), (.012, 0)], .35, .012, 'gRed', x=-.03 + i * .05, y=.02, rot=18 - i * 18, bevel=0)


# ------------------------------------------------------------------ tunings
@tuning('beltmaster', 'red', 'brass')
def _():
    for s in (0, 180):  # round and round
        with at(0, 0, .19, rot=s):
            tube([(-.27, .02, 0), (-.24, .15, 0), (-.1, .23, 0), (.08, .23, 0), (.19, .17, 0)], .026, 'gAmber')
            cone(.235, .105, 0, .055, .1, 'gAmber', rot=-130, seg=12)
    for x, m, f in ((-.085, 'brass', 'butter'), (.085, 'redD', 'salmon')):
        cyl(x, -.0, .19, .1, .03, m, bevel=.01), cyl(x, -.0, .205, .075, .02, 'white', bevel=.004)
        fuse('rice', (x, 0, .235, (.055, .032, .025)), voxel=.01), fuse(f, (x, 0, .26, (.062, .034, .018)), voxel=.01)


@tuning('omakase', 'navy', 'chrome')
def _():
    # five courses round a knife
    with at(0, 0, .22, rot=-38):
        ground([(-.04, -.04), (-.05, .16), (-.01, .3)], [(.04, -.04), (.055, .18), (.015, .32)], 0, .035, 'steel', 'chrome')
        cyl(0, -.16, .01, .034, .24, 'wood', axis='y', bevel=.01), cyl(0, -.05, .01, .038, .03, 'ink', axis='y', bevel=.006)
    for i, (m, g) in enumerate((('leaf', 'gGreen'), ('ice', 'gCyan'), ('pepper', 'gRed'), ('soup', 'gAmber'), ('jam', 'gRed'))):
        a = math.radians(90 + i * 72)
        x, y = .23 * math.cos(a), .23 * math.sin(a)
        cyl(x, y, .17, .075, .03, 'white', bevel=.008), tor(x, y, .186, .07, .008, g)
        fuse(m, (x, y, .2, (.045, .04, .03)), voxel=.01)
