"""Berry's second line: hedge animals, beets, fireflies and charms."""
from parts import *
from models_critters import feather
from models_fused import frost
from models_galley import ringpts
from models_shop import tuning
from models_smithy import basket, family


def berries(pts, r=.05, m='berry', z=.3):
    """Berries with a small crown each."""
    for i, (x, y) in enumerate(pts):
        k = r * (1 + .18 * math.sin(i * 2.1))
        ball(x, y, z, k, m, sub=3)
        poly(star_pts(k * .5, k * .24), z + k * .86, .012, 'plumD', x=x + k * .15, y=y + k * .2, rot=i * 40, bevel=.002)
        shine(x - k * .35, y + k * .4, z + k * .84, k * .24, k * .15, 35)


# ------------------------------------------------------------------ hedgehogs
def hedgehog(quill, tip, under, face, nose='ink', hot=False):
    rnd = random.Random(6)
    fuse(under, (.16, -.02, .16, (.62, .34, .2)), voxel=.03)
    # quills in rows from the brow to the tail, all combed backwards
    with merged():
        for row in range(9):
            t = row / 8
            for k in range(11):
                a = math.radians(-14 + k * 20.8) + rnd.uniform(-.07, .07)
                x = -.28 + t * .92 + .05 * math.sin(k * 2.2)
                w = .33 * math.sin(math.radians(52 + t * 98))
                y, z = -.04 + w * math.cos(a), .2 + .27 * math.sin(a)
                if y < -.33:
                    continue
                with at(x, y, max(z, .12), rot=-62 + (y + .04) * 96 + rnd.uniform(-9, 9), rx=20 + 16 * math.sin(a)):
                    cone(0, .1, 0, .03, .27, quill, seg=6)
    with merged():
        for row in range(9):
            t = row / 8
            for k in range(8):
                a = math.radians(2 + k * 24) + rnd.uniform(-.1, .1)
                x = -.24 + t * .9 + rnd.uniform(-.03, .03)
                w = .33 * math.sin(math.radians(52 + t * 98))
                y, z = -.04 + w * math.cos(a), .22 + .28 * math.sin(a)
                with at(x, y, max(z, .16), rot=-62 + (y + .04) * 96 + rnd.uniform(-12, 12), rx=26 + 16 * math.sin(a)):
                    cone(0, .16, 0, .018, .2, tip, seg=6, tip=.002)
    # face, ears and paws
    fuse(face, (-.46, -.08, .24, (.23, .2, .18)), ([(-.58, -.1, .25), (-.74, -.13, .25), (-.88, -.1, .26)], .13, .045), voxel=.02, amp=.015, freq=8)
    ball(-.915, -.09, .27, (.05, .045, .05), nose), shine(-.93, -.065, .315, .016, .01, 30)
    eye(-.6, .0, .37, .045, 'gAmber' if not hot else 'gRed', 'ink', (-.2, .1))
    for x, y in ((-.4, .12), (-.52, .13)):
        fuse(face, (x, y, .28, (.075, .08, .04)), voxel=.016), ball(x, y - .005, .315, (.042, .048, .015), 'fleshL')
    tube([(-.86, -.17, .28), (-.76, -.2, .31), (-.66, -.17, .33)], .013, 'ink', r_end=.005)
    ball(-.62, -.13, .37, (.045, .03, .02), 'fleshL')
    for x, d in ((-.42, .02), (-.18, 0), (.34, 0), (.56, .02)):
        fuse(face, ([(x, -.26, .2), (x - .03, -.37 + d, .22)], .07, .055), (x - .06, -.395 + d, .24, (.085, .045, .06)), voxel=.018)
        for i in (-1, 0, 1):
            cone(x - .13 + i * .02, -.405 + d + i * .012, .26, .012, .045, 'ink', rot=100, seg=6)


@item('hedgehog')
def _():
    hedgehog('leafD', 'lime', 'crust', 'cookie')
    # the chestnut it hatched from, still shining between the spines
    for x, y, r, a in ((.1, .2, .13, 20), (.42, .1, .12, -30)):
        fuse('crust', (x, y, .43, (r, r * .82, .1), a), voxel=.018)
        ball(x - .02, y - r * .62, .46, (r * .55, r * .26, .05), 'cream', rot=a), shine(x - r * .3, y + r * .3, .53, .03, .017, 30)
    veg(.7, .32, .3, .5, -50), veg(.24, .38, .4, .42, 16, 'leafD')


@item('roasthog')
def _():
    hedgehog('crustD', 'gRed', 'crustD', 'crust', hot=True)
    for x, y, r, a in ((.06, .18, .13, 20), (.4, .1, .125, -30)):  # split open by the heat
        fuse('crustD', (x, y, .43, (r, r * .82, .1), a), voxel=.018)
        poly(soft([(-r * .7, 0), (-.01, r * .34), (r * .7, .01), (.01, -r * .3)], 3), .53, .02, 'gAmber', x=x, y=y, rot=a, bevel=.005)
    drips(.16, .3, .46, .62, [(-.24, .12), (-.06, .2), (.1, .13), (.26, .19)], 'pepper', .05)
    for x, y, s, a in ((.24, .38, .3, 0), (.58, .28, .34, -20), (-.1, .36, .26, 14), (.78, .08, .26, -40)):
        flame(x, y, s, .5, a)


# ------------------------------------------------------------------ beets
@item('beet')
def _():
    lathe([(.006, 0), (.03, .1), (.1, .24), (.26, .42), (.355, .66), (.33, .88), (.2, 1.02), (.08, 1.06)], 'plum', y=-.95, z=.22, soft=True)
    for y, r in ((-.62, .19), (-.42, .3), (-.24, .345), (-.08, .325)):  # rings under the skin
        tor(0, y, .22, r, .011, 'jam', axis='y')
    for pts in ([(0, -.9, .24), (-.06, -.98, .22)], [(.05, -.7, .26), (.2, -.8, .2)], [(-.08, -.66, .28), (-.22, -.74, .2)]):
        tube(pts, .014, 'plum', r_end=.004)
    # glazed with syrup, rolled in sugar
    fuse('syrup', (0, .02, .3, (.27, .12, .2)), *[([(x, .02, .48 - abs(x) * .5), (x * 1.2, -.12, .55 - abs(x) * .6), (x * 1.24, y, .57 - abs(x) * .66)], .06, .055) for x, y in ((-.24, -.34), (-.08, -.52), (.1, -.38), (.25, -.56))], voxel=.02)
    for i in range(22):
        a = i * 2.4
        x, y = .24 * math.sqrt(i / 22) * math.cos(a), -.2 + .3 * math.sqrt(i / 22) * math.sin(a)
        rock(x, y, .23 + .36 * math.sqrt(max(.05, 1 - (x / .36) ** 2 - ((y + .24) / .5) ** 2)), .017, 'white', jitter=.2, sub=1)
    for i, (a, L) in enumerate(((-30, .62), (30, .6), (-11, .84), (12, .8), (-46, .4), (44, .42))):  # red ribbed leaves
        with at(0, .08, .2 + .03 * (i % 3), rot=-a):
            poly(soft([(0, .12), (.12, .26), (.17, .5), (.1, L * .86), (0, L), (-.1, L * .84), (-.17, .48), (-.11, .24)], 3), 0, .04, ('leafD', 'leaf')[i % 2], bevel=.014)
            tube([(0, -.06, .02), (0, L * .5, .035), (0, L * .9, .02)], .024, 'jam', r_end=.006)
            for s in (-1, 1):
                for h in (.36, .5, .62):
                    if h < L * .8:
                        tube([(0, h - .06, .03), (s * .1, h, .026)], .009, 'jam', r_end=.003)
    shine(-.18, -.06, .52, .05, .03, 40)


@item('beetling')
def _():
    bun('plum', eyes='ink', blush='fleshL', drip=None, glint='white')
    for k in (.62, .72):  # the rings of a cut beet show through
        tor(0, -.12, .44 - k * .3, k, .016, 'jam', squash=.8)
    fuse('syrup', (0, .5, .44, (.3, .2, .14)), *[([(x, .42, .47), (x * 1.3, .22, .48), (x * 1.4, y, .46)], .065, .06) for x, y in ((-.36, .0), (-.12, .1), (.14, .06), (.36, -.04))], voxel=.024)
    for i, (a, L) in enumerate(((-42, .5), (40, .5), (-15, .62), (17, .6))):
        with at(0, .5, .5 + .02 * i, rot=-a):
            poly(soft([(0, .06), (.1, .16), (.13, .34), (0, L * .8), (-.13, .32), (-.1, .15)], 3), 0, .04, ('leafD', 'leaf')[i % 2], bevel=.014)
            tube([(0, 0, .02), (0, L * .7, .03)], .024, 'jam', r_end=.006)
    for x, y in ((-.62, -.3), (.6, -.26), (-.36, -.56), (.34, -.58), (0, -.62)):
        rock(x, y, .36 - (x * x + y * y) * .2, .035, 'white', jitter=.2, sub=1)
    tube([(0, -.72, .1), (.04, -.84, .1), (-.02, -.93, .08)], .07, 'plum', r_end=.01)  # its tap root
    for s in (-1, 1):
        veg(s * .56, -.72, .1, 1.2, s * 112, 'leafD')


# ------------------------------------------------------------------ frostberry moth
@item('moth')
def _():
    for s in (-1, 1):
        # wings: four panels of frozen berry skin
        fore = soft([(s * .06, .1), (s * .4, .4), (s * .86, .45), (s * .95, .3), (s * .74, .02), (s * .3, -.08)], 5)
        hind = soft([(s * .06, -.02), (s * .4, -.06), (s * .74, -.14), (s * .7, -.36), (s * .46, -.45), (s * .18, -.3)], 5)
        poly(hind[::s], .1, .05, 'plum', bevel=.02), poly(fore[::s], .16, .055, 'berry', bevel=.02)
        for c, pts, z, m in ((.72, fore, .2, 'berryL'), (.68, hind, .135, 'mochi')):
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            poly([(cx + (x - cx) * c, cy + (y - cy) * c) for x, y in pts][::s], z, .02, m, bevel=.006)
        for x, y, r, m in ((.6, .24, .1, 'gCyan'), (.48, -.24, .075, 'gViolet')):  # eye spots
            cyl(s * x, y, .22 if y > 0 else .155, r * 1.35, .02, 'ink', bevel=.004), ball(s * x, y, .23 if y > 0 else .165, (r, r, .03), m)
            shine(s * x - r * .3, y + r * .35, .262 if y > 0 else .2, r * .25, r * .16, 30)
        for pts in ([(.08, .1), (.4, .3), (.8, .4)], [(.08, .08), (.4, .12), (.78, .16)], [(.08, .05), (.36, .02), (.66, .02)], [(.08, -.03), (.36, -.14), (.64, -.18)], [(.08, -.06), (.26, -.24), (.42, -.38)]):
            tube([(s * x, y, .215 if y > 0 else .155) for x, y in pts], .013, 'berryL', r_end=.005)
        frost([(s * .42, .39), (s * .66, .43), (s * .86, .43), (s * .93, .31), (s * .86, .18)], .2, .035)
        frost([(s * .72, -.18), (s * .69, -.35), (s * .48, -.44)], .13, .03)
        for x, y, L, a in ((.9, .22, .12, 200), (.78, .06, .1, 214), (.62, -.41, .1, 190), (.36, -.39, .09, 170)):  # icicles on the hem
            cone(s * x, y - L * .45, .16, .022, L, 'ice', rot=s * a, seg=6)
        with at(s * .05, .28, .3, rot=-s * 36):  # antennae like combs
            tube([(0, 0, 0), (0, .1, .02), (s * .03, .19, 0)], .014, 'suede', r_end=.006)
            for i in range(6):
                for k in (-1, 1):
                    tube([(s * i * .004, .04 + i * .026, .015), (k * .042, .062 + i * .026, .01)], .006, 'suede', r_end=.002)
    fuse('furWhite', (0, .16, .3, (.12, .12, .11)), (0, .02, .3, (.14, .13, .13)), voxel=.018, amp=.03, freq=12)
    for i in range(5):
        fuse('berryL' if i % 2 else 'furWhite', (0, -.1 - i * .065, .28 - i * .012, (.105 - i * .012, .05, .1 - i * .012)), voxel=.016)
    for s in (-1, 1):
        ball(s * .065, .2, .39, (.045, .05, .035), 'gCyan')
    for i in range(14):  # ruff
        a = math.tau * i / 14
        cone(.1 * math.cos(a), .08 + .07 * math.sin(a), .4, .022, .08, 'snow', rot=math.degrees(a) - 90, seg=6)
    berries([(0, .04)], .05, 'berry', .42)


# ------------------------------------------------------------------ dim sum, cockatrice
@item('wildberry')
def _():
    with dyed(suede='leaf'):
        basket('woodD', 'suede', 'plumD', 'leaf')
    for ph in (0, math.pi):  # a bramble wound round the rim
        tube([((.9 + .035 * math.sin(i * .9 + ph)) * math.cos(i * math.tau / 60), (.9 + .035 * math.sin(i * .9 + ph)) * math.sin(i * math.tau / 60), .3 + .03 * math.cos(i * .9 + ph)) for i in range(60)], .026, 'leafD', closed=True)
    for i in range(16):
        a = math.tau * i / 16 + .1
        if i % 4 == 0:
            berries([(.88 * math.cos(a), .88 * math.sin(a)), (.86 * math.cos(a + .11), .86 * math.sin(a + .11)), (.8 * math.cos(a + .05), .8 * math.sin(a + .05))], .058, ('berry', 'pepper')[i // 4 % 2], .34)
        else:
            veg(.87 * math.cos(a), .87 * math.sin(a), .33, .42, math.degrees(a) + 60 * (-1) ** i, ('leaf', 'leafD')[i % 2])
    family(lambda: (bun('plum', eyes='ink', blush='fleshL', drip=None, glint='white'), fuse('syrup', (0, .5, .45, (.32, .22, .13)), voxel=.026),
                    [veg(x, .66, .56, 1.4, a, m) for x, a, m in ((-.14, 34, 'leafD'), (.14, -30, 'leaf'), (0, 2, 'leaf'))]))
    with at(0, 0, .42):  # a strawberry between them
        fuse('pepper', (0, .02, .06, (.15, .13, .1)), (0, -.1, .06, (.09, .1, .08)), voxel=.018)
        for i in range(11):
            a = i * 2.4
            ball(.1 * math.sqrt(i / 11) * math.cos(a), -.03 + .13 * math.sqrt(i / 11) * math.sin(a), .155 - .03 * i / 11, (.011, .016, .006), 'butter', sub=2)
        for a in (-60, -20, 20, 60):
            veg(.09 * math.sin(math.radians(a)), .13, .13, .5, -a, 'leaf')


@item('orchardcock')
def _():
    # its tail is a bough in fruit
    fuse('woodD', ([(.14, -.1, .12), (.6, .08, .14), (.98, .22, .14), (1.3, .52, .13)], .08, .03), ([(.6, .08, .14), (.9, -.12, .14), (1.32, -.2, .13)], .055, .022), ([(.8, .16, .14), (.86, .5, .14), (.78, .84, .13)], .05, .02), ([(.88, -.1, .14), (1.0, -.46, .14), (.94, -.74, .13)], .045, .018), voxel=.022, amp=.02, freq=9)
    rnd = random.Random(12)
    for x, y in ((1.3, .56), (1.12, .4), (.96, .4), (.78, .86), (.92, .68), (.72, .6), (1.34, -.16), (1.16, -.02), (1.08, -.3), (.92, -.78), (1.1, -.6), (.84, -.5), (.66, .3), (1.32, .2), (.6, -.14), (1.28, .8), (1.3, -.5)):
        for k in range(2):
            veg(x + rnd.uniform(-.07, .07), y + rnd.uniform(-.07, .07), .16 + .05 * k, rnd.uniform(.7, 1.0), rnd.uniform(-180, 180), ('leaf', 'leafD')[k])
    for x, y, r in ((1.14, .62, .14), (.68, .72, .12), (1.24, -.32, .14), (.94, -.62, .12), (1.18, .16, .13)):  # apples
        fuse('pepper', (x - r * .3, y, .3, (r * .75, r * .92, r * .8)), (x + r * .3, y, .3, (r * .75, r * .92, r * .8)), voxel=.018)
        tube([(x, y + r * .7, .36), (x + .02, y + r * 1.25, .36)], .016, 'woodD'), veg(x + .08, y + r * 1.0, .38, .4, -60)
        shine(x - r * .4, y + r * .35, .3 + r * .78, r * .24, r * .14, 35)
    for x, y in ((1.36, .42), (.98, .9), (.8, -.24), (1.38, -.7), (.5, .52), (1.02, .02)):  # fireflies
        ball(x, y, .42, .032, 'gGreen'), ball(x, y + .035, .42, (.018, .022, .018), 'ink')
        for s in (-1, 1):
            ball(x + s * .035, y + .035, .44, (.03, .014, .006), 'white', rot=s * 28, sub=2)
    with at(-.48, 0, .06, s=1.0), dyed(mochi='lime', pepper='leaf', redD='leafD', syrup='pepper', plum='lime', leaf='woodD', leafD='wood'):
        REG['cockatrice']()
    with at(-.48, 0, .06):
        for i, (x, y) in enumerate(((-.44, .72), (-.28, .82), (-.12, .74))):  # a crest of blossom
            for k in range(5):
                a = math.tau * k / 5 + i
                ball(x + .055 * math.cos(a), y + .055 * math.sin(a), .5, (.046, .034, .014), 'mochi', rot=math.degrees(a), sub=3)
            ball(x, y, .515, .024, 'butter', sub=3)


# ------------------------------------------------------------------ small things
@item('firefly')
def _():
    # a gland like a lantern: ribs of twig round a sac full of light
    fuse('gGreen', (0, -.06, .2, (.25, .3, .2)), voxel=.024)
    for i in range(9):
        a = i * 2.4
        ball(.15 * math.sqrt(i / 9) * math.cos(a), -.06 + .19 * math.sqrt(i / 9) * math.sin(a), .39 - .02 * (i % 3), .02, 'gWhite', sub=3)
    for i in range(5):
        a = -1 + i * .5
        tube([(.06 * a, .3, .22), (.3 * a, .1, .22 + .2 * math.cos(a)), (.33 * a, -.12, .2 + .21 * math.cos(a)), (.1 * a, -.38, .24)], .024, 'woodD', r_end=.018)
    fuse('woodD', (0, .3, .22, (.13, .07, .12)), (0, -.38, .22, (.08, .045, .08)), ([(0, .32, .22), (.04, .42, .22), (.15, .45, .22)], .04, .022), voxel=.018, amp=.02, freq=8)
    for x, y, a, s in ((-.13, .34, 56, .7), (.12, .32, -48, .62), (0, .36, 8, .6)):
        veg(x, y, .34, s, a, 'leaf' if x else 'leafD')
    # the queen of them sits on the front
    with at(.02, -.02, .43, rot=-24):
        fuse('ink', (0, .07, 0, (.045, .055, .04)), (0, .135, 0, (.034, .03, .03)), voxel=.012)
        ball(0, -.03, 0, (.045, .075, .04), 'gAmber')
        for s in (-1, 1):
            poly(soft([(0, .08), (s * .13, .1), (s * .17, .0), (s * .09, -.07), (s * .02, .02)], 3)[::s], .035, .012, 'white', bevel=.003)
            tube([(s * .012, .155, .01), (s * .045, .2, .02)], .007, 'ink', r_end=.003)
    for x, y, r in ((-.36, .16, .026), (.38, .06, .03), (.32, -.34, .024), (-.34, -.3, .028)):
        ball(x, y, .3, r, 'gGreen', sub=3)


def clover(x, y, z, r, rot=0, m='leaf'):
    with at(x, y, z, rot=rot):
        tube([(0, 0, 0), (r * .2, -r * .7, -.01), (r * .1, -r * 1.3, -.02)], r * .09, 'leafD', r_end=r * .06)
        for k in range(4):
            with at(rot=k * 90 + 45):
                poly(soft([(0, 0), (r * .5, r * .42), (r * .42, r * .86), (0, r * .74), (-r * .42, r * .86), (-r * .5, r * .42)], 3), .01 * k, .03, m, bevel=.01)
                tube([(0, r * .1, .03 + .01 * k), (0, r * .62, .028 + .01 * k)], r * .04, 'lime', r_end=.003)


@item('luckyjar')
def _():
    with dyed(red='leaf', steel='brass'):
        REG['tipjar']()
    with dyed(red='leaf'), at(.21, .2, .5, rot=-28, s=.42):
        REG['wishbone']()
    with dyed(red='leaf'), at(-.23, .14, .48, rot=22, s=.36):
        REG['wishbone']()
    clover(-.18, .62, .42, .2, 12), clover(.26, .5, .5, .14, -20, 'leafD'), clover(-.27, -.5, .56, .11, 30)
    tube([(-.36, .34, .4), (0, .28, .56), (.36, .34, .4)], .035, 'leafD', flat=.6)
    for x, y in ((-.36, .8), (.36, .74), (.4, -.1), (-.4, -.2)):
        poly(star_pts(.05, .017, 4), .5, .014, 'gWhite', x=x, y=y, rot=x * 60, bevel=0)


@item('blueberrysight')
def _():
    # half a scope, half a berry: brass optics round a living lens
    cyl(0, 0, .1, .44, .18, 'dark', bevel=.045)
    cyl(0, 0, .2, .39, .1, 'brass', bevel=.03)
    with merged():
        for i in range(20):
            a = math.tau * i / 20
            box(.39 * math.cos(a), .39 * math.sin(a), .2, .035, .05, .09, 'brass', rot=math.degrees(a), bevel=.008)
    ball(0, 0, .2, (.3, .3, .24), 'berry')
    for k in range(5):  # the berry's crown is the iris
        with at(0, 0, .42, rot=k * 72 + 10):
            poly(soft([(-.05, .1), (0, .24), (.05, .1), (.035, .06), (-.035, .06)], 3), 0, .03, 'plumD', bevel=.008)
    cyl(0, 0, .43, .095, .04, 'ink', bevel=.01), ball(0, 0, .44, (.07, .07, .035), 'gCyan')
    for a in (0, 90, 180, 270):
        t = math.radians(a)
        box(.21 * math.cos(t), .21 * math.sin(t), .41 - .04, .13, .018, .02, 'gCyan', rot=a, bevel=0)
    tor(0, 0, .3, .315, .022, 'gCyan')
    shine(-.13, .15, .405, .055, .03, 40)
    hose([(.3, -.3, .2), (.42, -.4, .2), (.2, -.45, .22), (-.1, -.44, .22)], .034, 'copper', 'brass')
    berries([(-.34, .34), (-.22, .42)], .06, 'berry', .3), veg(-.4, .22, .3, .4, 60), veg(-.1, .44, .32, .36, -50, 'leafD')
    screws([(.34, .3), (-.34, -.28)], .255, .032, 'chrome')


@tuning('quietfocus', 'tealD', 'copper')
def _():
    # a pepper corn balanced on a still leaf, with rings spreading out from it
    for r in (.29, .215, .14):
        tor(0, -.06, .16, r, .011, 'gCyan', squash=.62)
    veg(0, .02, .2, 1.15, 90, 'leaf')
    fuse('pepper', (0, .1, .27, (.095, .09, .08)), (.0, .0, .27, (.06, .07, .06)), voxel=.016)
    tube([(0, .17, .3), (.02, .24, .3), (.08, .27, .3)], .018, 'leafD')
    shine(-.035, .12, .345, .02, .012, 30)
    for s in (-1, 1):
        tube([(s * .24, .2, .19), (s * .19, .27, .19), (s * .1, .3, .19)], .013, 'gAmber', r_end=.005)
