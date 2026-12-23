"""Everything in the pack that is alive, or was until dinner."""
from parts import *
from models_food import steam
from models_galley import crystals, ringpts


def feather(L, w, m, rib='cream', x=0, y=0, z=0, rot=0, d=.035):
    with at(x, y, z, rot=rot):
        poly(soft([(0, 0), (w * .7, L * .3), (w, L * .66), (w * .45, L * .92), (0, L), (-w * .5, L * .9), (-w * .9, L * .6), (-w * .6, L * .28)], 3), 0, d, m, bevel=d * .35)
        tube([(0, -.02, d * .55), (0, L * .5, d * .6), (0, L * .9, d * .5)], .011, rib, r_end=.004)
        for s in (-1, 1):  # splits in the vane
            tube([(s * w * .15, L * .5, d * .55), (s * w * .8, L * .66, d * .45)], .006, 'ink', r_end=.003)


# ------------------------------------------------------------------ dumplings
@item('dumplet')
def _():
    with at(0, -.03, 0, s=.5):
        bun('dough', drip=None)
        veg(.12, .84, .34, .7, -30)
    for i in range(3):  # flour
        ball(-.3 + i * .3, -.4 + .02 * (i % 2), .03, (.05, .03, .02), 'white', sub=3)


@item('steamling')
def _():
    with at(0, .05, 0, s=(.94, .94, 1)):
        bun('dough', eyes='gCyan', blush='salmon', drip=None, glint='gWhite')
    # steam goggles up on its brow, copper pipes from its cheeks
    tube([(-.66, .2, .28), (-.3, .28, .44), (.3, .28, .44), (.66, .2, .28)], .035, 'leatherD', flat=.6)
    for s in (-1, 1):
        cyl(s * .2, .27, .48, .14, .07, 'brass', bevel=.02)
        ball(s * .2, .27, .5, (.1, .1, .045), 'gAmber')
        shine(s * .2 - .03, .31, .54, .025, .014, 30)
        hose([(s * .62, -.2, .34), (s * .86, -.06, .3), (s * .84, .3, .26), (s * .6, .5, .26)], .045, 'copper', 'brass')
        cyl(s * .58, .54, .26, .07, .12, 'brass', axis='y', rot=-s * 30, bevel=.015)
        steam(s * .52, .62, .28, 1.1)
    steam(0, .74, .3, .9)
    with at(0, -.92, 0):
        poly([(-.76, 0), (.76, 0), (.84, .06), (.84, .28), (-.84, .28), (-.84, .06)], .32, .3, 'wood', bevel=.05)
        for y in (.06, .25):
            box(0, y, .48, 1.72, .05, .05, 'suede', bevel=.02)
        with merged():
            for i in range(14):
                box(-.76 + i * .117, .155, .475, .02, .15, .02, 'woodD', bevel=0)
        for x in (-.5, 0, .5):
            ball(x, .02, .4, (.07, .04, .05), 'gCyan')


@item('kingling')
def _():
    # cape
    poly(soft([(-1.05, .3), (-1.3, -.3), (-1.36, -.84), (-.7, -.93), (0, -.95), (.7, -.93), (1.36, -.84), (1.3, -.3), (1.05, .3)], 4), .05, .1, 'pRedD', bevel=.03)
    fuse('furWhite', ([(-1.1, .24, .14), (-1.34, -.3, .14), (-1.38, -.84, .14)], .09, .09), ([(1.1, .24, .14), (1.34, -.3, .14), (1.38, -.84, .14)], .09, .09), ([(-1.36, -.86, .14), (-.5, -.92, .13), (.5, -.92, .13), (1.36, -.86, .14)], .07, .07), voxel=.03, amp=.1, freq=9)
    for x, y in ((-1.36, -.1), (1.34, -.1), (-1.36, -.56), (1.36, -.56), (-1.0, -.9), (1.0, -.9)):
        poly(soft([(0, .05), (.03, -.02), (0, -.05), (-.03, -.02)], 2), .235, .015, 'ink', x=x, y=y, bevel=.002)
    with at(0, -.03, .02, s=(1.36, 1, 1)):
        fuse('dough', (0, -.1, .16, (.84, .68, .3)), (0, .22, .22, (.5, .4, .28)), voxel=.034)
    for s in (-1, 1):
        ball(s * .34, -.12, .47, (.13, .15, .06), 'ink')
        ball(s * .34 - .04, -.05, .525, .045, 'white')
        ball(s * .68, -.3, .42, (.12, .065, .03), 'fleshL')
        tube([(s * .2, .11, .5), (s * .34, .15, .5), (s * .5, .09, .47)], .026, 'crust', r_end=.014)
    tube([(-.13, -.33, .49), (0, -.4, .5), (.13, -.33, .49)], .03, 'ink')
    for s in (-1, 1):  # moustache of noodles
        tube([(s * .04, -.24, .52), (s * .22, -.3, .53), (s * .42, -.22, .5), (s * .52, -.1, .46)], .04, 'crumb', r_end=.014)
    # crown of ribs
    tube([(-.52, .36, .3), (-.3, .29, .46), (0, .26, .52), (.3, .29, .46), (.52, .36, .3)], .085, 'brass')
    for i in range(7):
        a = (i - 3) / 3
        x = .5 * a
        with at(x, .315 + .06 * a * a, .48 - .2 * a * a, rot=-a * 26):
            tube([(0, 0, 0), (0, .2, .02), (0, .36, 0)], .042, 'bone', r_end=.034)
            for k in range(5):
                with at(0, .36, .02, rot=(k - 2) * 24):
                    poly(soft([(-.014, 0), (-.024, .07), (0, .095), (.024, .07), (.014, 0)], 2), .006 * (k % 2), .014, 'white', bevel=.003)
        if i < 6:
            ball(x + .083, .31, .55 - .2 * a * a, .05, ('gRed', 'gCyan')[i % 2])
    # chain of office
    tube([(-.56, -.44, .38), (-.24, -.56, .46), (0, -.6, .47), (.24, -.56, .46), (.56, -.44, .38)], .035, 'brass', rib=(.3, .06))
    cyl(0, -.66, .48, .13, .05, 'brass', bevel=.015)
    ball(0, -.66, .5, (.085, .085, .04), 'gAmber')


# ------------------------------------------------------------------ popcorn, eggs, birds
def puff(x, y, z, r, seed=0):
    """One popped kernel."""
    rnd = random.Random(seed)
    fuse('snow' if seed % 3 else 'butter', *[(x + r * .55 * math.cos(a), y + r * .55 * math.sin(a), z + r * rnd.uniform(-.1, .3), r * rnd.uniform(.5, .72)) for a in (math.tau * k / 5 + rnd.uniform(-.2, .2) for k in range(5))], (x, y, z + r * .3, r * .6), voxel=.018)
    ball(x + r * .1, y - r * .05, z + r * .82, (r * .2, r * .16, r * .1), 'syrup', sub=3)


@item('popimp')
def _():
    for s in (-1, 1):  # wings and horns
        poly([(s * .34, .1), (s * .86, .56), (s * .82, .22), (s * .93, .06), (s * .76, .0), (s * .74, -.18), (s * .4, -.16)][::s], .08, .07, 'pepper', bevel=.02)
        for q in ((.86, .56), (.93, .06), (.74, -.18)):
            tube([(s * .36, .02, .15), (s * q[0], q[1], .13)], .022, 'redD', r_end=.012, smooth=False)
        tube([(s * .24, .56, .3), (s * .36, .74, .32), (s * .3, .92, .3)], .08, 'pepper', r_end=.012)
        for k in range(3):
            tor(s * (.27 + .02 * k), .62 + .07 * k, .31, .07 - .014 * k, .012, 'redD', axis='y', rot=-s * 24)
    rnd = random.Random(1)
    n = 0
    for r, k, z in ((.44, 11, .16), (.24, 7, .28), (.0, 1, .34)):
        for i in range(k):
            a = math.tau * (i + .5 * (k % 2)) / k
            puff(r * math.cos(a), .16 + r * .95 * math.sin(a), z, .15, n)
            n += 1
    for s in (-1, 1):
        eye(s * .17, .2, .52, .12, 'gRed', 'butter', (-s * .5, -.2))
        tube([(s * .32, .42, .56), (s * .16, .35, .62), (s * .06, .28, .62)], .035, 'pepper', r_end=.02)
    poly(soft([(-.2, .03), (0, -.05), (.2, .03), (.14, -.1), (0, -.15), (-.14, -.1)], 3), .56, .04, 'ink', y=.03, bevel=.01)
    for x in (-.1, 0, .1):
        cone(x, .0, .6, .024, .07, 'white', rot=180, seg=8)
    # the bucket it came in
    poly([(-.38, .26), (.38, .26), (.28, -.46), (-.28, -.46)], .3, .34, 'pCream', y=-.46, bevel=.05)
    for i in range(4):
        x = -.27 + i * .18
        poly([(x - .045, .26), (x + .045, .26), (x * .76 + .034, -.45), (x * .76 - .034, -.45)], .475, .012, 'pRed', y=-.46, bevel=0)
    tube([(-.39, -.2, .46), (0, -.25, .52), (.39, -.2, .46)], .04, 'pButter')
    for s in (-1, 1):
        fuse('pepper', ([(s * .42, -.02, .4), (s * .54, -.2, .44), (s * .36, -.32, .5)], .055, .06), voxel=.02)
    for x, y, k in ((-.6, -.7, 31), (.62, -.76, 33), (.52, -.5, 34)):
        puff(x, y, .06, .09, k)
    tube([(.3, -.66, .2), (.6, -.6, .2), (.78, -.38, .2), (.68, -.22, .2)], .035, 'pepper', r_end=.022)
    poly([(0, .14), (.09, 0), (.03, .02), (0, -.04), (-.03, .02), (-.09, 0)], .2, .05, 'pepper', x=.67, y=-.18, rot=18, bevel=.012)


@item('devilegg')
def _():
    # nest of straw and wire
    rnd = random.Random(4)
    poly([(.68 * math.cos(t), -.52 + .27 * math.sin(t)) for t in (math.tau * i / 48 for i in range(48))], .06, .1, 'woodD', bevel=.03)
    for i in range(26):
        a, r = rnd.uniform(0, math.tau), .56 * math.sqrt(rnd.random())
        with at(r * math.cos(a), -.54 + r * .4 * math.sin(a), .13 + .02 * (i % 3), rot=rnd.uniform(0, 180)):
            tube([(0, -.13, 0), (0, .13, 0)], .016, ('suede', 'brass', 'wood')[i % 3], r_end=.008)
    fuse('woodD', *[([(.66 * math.cos(a), -.5 + .26 * math.sin(a), .1), (.7 * math.cos(a + .5), -.5 + .27 * math.sin(a + .5), .14), (.66 * math.cos(a + 1), -.5 + .26 * math.sin(a + 1), .1)], .09, .09) for a in (i * .9 for i in range(7))], voxel=.03, amp=.1, freq=9)
    for i in range(34):
        a = rnd.uniform(0, math.tau)
        x, y = .7 * math.cos(a), -.52 + .26 * math.sin(a)
        t = a + 1.57 + rnd.uniform(-.7, .7)
        L = rnd.uniform(.14, .3)
        tube([(x - L * .6 * math.cos(t), max(-.95, y - L * .5 * math.sin(t)), .16), (x, y, .24), (x + L * .6 * math.cos(t), max(-.95, y + L * .5 * math.sin(t)), .16)], .02, ('suede', 'brass', 'wood')[i % 3], r_end=.01)
    lathe([(.0, 0), (.3, .06), (.5, .3), (.53, .56), (.44, .92), (.24, 1.18), (.0, 1.26)], 'mochi', y=-.62, z=.24, soft=True, seg=72)
    for x, y, r in ((-.24, .3, .06), (.22, .14, .05), (-.3, -.02, .045), (.04, .42, .04), (.3, -.24, .05), (-.12, -.34, .04)):  # speckles
        ball(x, y, .24 + math.sqrt(max(.02, .27 - x * x - (y + .08) ** 2 * .7)), (r, r * .8, .012), 'pepper')
    # cracks, with something hot inside
    for pts in ([(-.42, .06), (-.26, .12), (-.2, .0), (-.02, .1), (.06, -.02), (.24, .06), (.3, -.04), (.44, .04)], [(-.02, .1), (.02, .24), (-.06, .32)], [(.06, -.02), (.02, -.16), (.1, -.26)], [(-.2, .0), (-.24, -.14)]):
        tube([(x, y, .27 + math.sqrt(max(.02, .27 - x * x - (y + .08) ** 2 * .6))) for x, y in pts], .03, 'gRed', smooth=False, r_end=.014)
    poly(soft([(-.12, .1), (0, .05), (.1, .09), (.07, -.0), (-.05, -.03)], 2), .76, .03, 'gAmber', x=.0, y=.0, bevel=.006)
    for s in (-1, 1):  # horns through the shell
        tube([(s * .26, .4, .4), (s * .46, .56, .42), (s * .5, .78, .38), (s * .38, .92, .34)], .1, 'redD', r_end=.014)
        for k, (x, y) in enumerate(((.36, .48), (.46, .6), (.5, .72))):
            tor(s * x, y, .41, .085 - .015 * k, .014, 'pepper', axis='y', rot=-s * (50 - 26 * k))
        for a in (0, 1.3, 2.6, 4, 5.2):
            rock(s * .27 + .12 * math.cos(a), .42 + .1 * math.sin(a), .46, .035, 'mochi', jitter=.2)
    for x, s in ((-.7, .34), (.72, .36)):
        flame(x, -.42, s, .3, -x * 14)


@item('cockatrice')
def _():
    for i, (a, L, m) in enumerate(((66, .62, 'pepper'), (44, .72, 'syrup'), (22, .74, 'pepper'), (88, .5, 'syrup'))):  # tail feathers
        feather(L, .12, m, 'butter', .34, -.1, .06 + .03 * i, -a)
    tube([(.4, -.36, .2), (.7, -.5, .22), (.84, -.72, .22), (.58, -.88, .22), (.3, -.82, .22), (.22, -.68, .24)], .13, 'leaf', r_end=.05)  # and a snake for the rest
    for i, (x, y) in enumerate(((.55, -.43), (.72, -.52), (.8, -.68), (.72, -.82), (.56, -.88), (.4, -.86))):
        poly(star_pts(.055, .03, 4), .36 - .012 * i, .02, 'leafD', x=x, y=y, rot=i * 30, bevel=.003)
    fuse('leaf', (.2, -.62, .28, (.1, .12, .08)), voxel=.018)
    for s in (-1, 1):
        ball(.2 + s * .05, -.6, .35, .022, 'gRed')
    # body
    fuse('mochi', (.02, -.16, .24, (.44, .42, .28)), (-.2, .12, .28, (.26, .32, .24)), (-.3, .42, .3, (.24, .22, .22)), voxel=.03, amp=.03, freq=6)
    for i in range(13):  # ruff
        a = math.radians(-150 + i * 22)
        feather(.24, .065, 'pepper' if i % 2 else 'syrup', 'butter', -.25 + .22 * math.cos(a) * .9, .2 + .1 * math.sin(a), .46, math.degrees(a) - 90, .03)
    for i, (dx, dy, a, L) in enumerate(((.02, .0, -112, .52), (.06, -.1, -124, .48), (.08, -.2, -138, .42), (-.02, .06, -100, .5))):  # wing
        feather(L, .1, ('redD', 'pepper', 'redD', 'plum')[i], 'butter', -.06 + dx, .02 + dy, .5 + .02 * i, a)
    ball(-.04, .0, .56, (.14, .13, .07), 'pepper')
    # head: comb, wattle, beak, horns
    for x, y, r in ((-.44, .66, .09), (-.3, .74, .11), (-.15, .68, .1), (-.05, .57, .07)):
        ball(x, y, .32, (r, r * 1.3, .07), 'pepper')
    for s, x in ((1, -.12), (-1, -.4)):
        tube([(x, .6, .44), (x + .06 * s, .76, .48), (x + .02 * s, .9, .46)], .05, 'bone', r_end=.01)
    fuse('pepper', (-.44, .2, .42, (.06, .12, .06)), (-.34, .19, .44, (.055, .1, .06)), voxel=.018)
    cone(-.6, .38, .4, .1, .26, 'butter', rot=98, seg=20), cone(-.56, .32, .4, .07, .18, 'syrup', rot=110, seg=20)
    eye(-.34, .45, .5, .1, 'gRed', 'butter', (-.4, 0))
    tube([(-.48, .55, .56), (-.34, .58, .6), (-.22, .54, .57)], .03, 'redD', r_end=.012)
    for x, a in ((-.16, 0), (.14, 8)):  # feet
        tube([(x, -.52, .24), (x + .01, -.72, .24)], .045, 'butter')
        for k in (-34, 0, 34):
            with at(x + .01, -.72, .25, rot=180 + k + a):
                tube([(0, 0, 0), (0, .1, .02), (0, .19, -.02)], .035, 'butter', r_end=.012)
    flame(-.82, .4, .3, .44, 88)
    for x, y, r in ((-.86, .62, .02), (-.7, .74, .016), (.6, .64, .022)):
        ball(x, y, .4, r, 'gAmber', sub=3)


@item('magpie')
def _():
    for i, (a, L) in enumerate(((-126, .84), (-136, .92), (-147, .86))):  # long tail
        feather(L, .1, ('berry', 'tealD', 'navy')[i], 'berryL', .18, -.2, .06 + .035 * i, a)
    fuse('ink', (.0, -.06, .24, (.38, .34, .26)), (-.24, .22, .28, (.24, .26, .22)), (-.36, .48, .3, (.24, .22, .22)), ([(.1, -.2, .2), (.3, -.36, .18)], .2, .1), voxel=.028, amp=.03, freq=8)
    fuse('white', (-.14, -.18, .32, (.26, .24, .22)), (.06, .1, .38, (.17, .1, .12)), voxel=.028)
    for i, (x, y, a, L, m) in enumerate(((.02, .1, -112, .74, 'berry'), (.0, .02, -120, .68, 'navy'), (.0, -.06, -130, .58, 'berry'), (.0, .16, -104, .66, 'tealD'))):  # wing
        feather(L, .105, m, 'berryL', x, y, .46 + .025 * i, a)
    fuse('ink', (.02, .1, .56, (.16, .12, .06)), voxel=.02)
    eye(-.42, .54, .47, .1, 'gAmber', 'ink', (-.3, .1))
    cone(-.68, .46, .36, .09, .34, 'dark', rot=96, seg=20), cone(-.66, .41, .36, .06, .26, 'gun', rot=104, seg=20)
    # stolen: a key ring, a spoon round its neck, a ring in the beak
    tor(-.8, .3, .4, .11, .024, 'brass')
    for a, h in ((-14, .24), (16, .28)):
        with at(-.8, .2, .4, rot=180 + a):
            box(0, h / 2, .01, .03, h, .03, 'chrome' if a < 0 else 'brass', bevel=.006)
            box(.035, h - .02, .01, .05, .03, .03, 'chrome' if a < 0 else 'brass', bevel=.004), box(.03, h - .08, .01, .04, .025, .03, 'chrome' if a < 0 else 'brass', bevel=.004)
    tube([(-.52, .26, .46), (-.32, .2, .53), (-.12, .3, .5)], .02, 'redD')
    with at(-.3, .16, .54, rot=186):
        tube([(0, 0, 0), (0, .16, .01)], .018, 'chrome')
        ball(0, .23, .01, (.05, .075, .025), 'chrome')
    for x, a in ((-.14, -4), (.08, 6)):
        tube([(x, -.36, .22), (x, -.6, .22)], .03, 'dark')
        for k in (-36, 0, 36):
            with at(x, -.6, .22, rot=180 + k + a):
                tube([(0, 0, 0), (0, .16, 0)], .026, 'dark', r_end=.01)
    # its hoard
    rnd = random.Random(3)
    for i in range(13):
        with at(-.72 + (i % 7) * .13, -.84 + .1 * (i // 7) + rnd.uniform(-.02, .02), .08 + .05 * (i // 7), rot=rnd.uniform(0, 90), rx=rnd.uniform(-20, 20)):
            cyl(0, 0, 0, .085, .03, ('brass', 'steel', 'copper')[i % 3], bevel=.008, seg=28)
    rock(-.3, -.76, .2, .07, 'gCyan', jitter=.1), rock(-.62, -.72, .2, .055, 'gRed', jitter=.1)
    poly(star_pts(.08, .025, 4), .6, .02, 'gWhite', x=-.7, y=-.5, bevel=.003)


@item('feastbird')
def _():
    # a tail of cutlery and coloured glass, spread behind it
    cols = ('gRed', 'gAmber', 'gGreen', 'gCyan', 'gViolet', 'gAmber', 'gRed')
    for i in range(7):
        a = -72 + i * 24
        with at(.0, -.2, .05 + .02 * (i % 2), rot=-a):
            feather(1.02 if abs(a) < 50 else .88, .15, ('pepper', 'syrup')[i % 2], 'butter')
            q = .86 if abs(a) < 50 else .72
            cyl(0, q, .05, .1, .04, 'brass', bevel=.01)
            ball(0, q, .065, (.07, .07, .035), cols[i])
    for i, a in enumerate((-84, -60, -36, -12, 12, 36, 60, 84)):
        with at(.0, -.2, .12, rot=-a):
            tube([(0, .2, 0), (0, .58, .02)], .018, 'chrome')
            if i % 2:
                ball(0, .62, .02, (.045, .07, .025), 'chrome')
            else:
                for k in (-1, 0, 1):
                    box(k * .024, .64, .02, .012, .12, .02, 'chrome', bevel=.003)
                box(0, .58, .02, .07, .03, .02, 'chrome', bevel=.005)
    fuse('syrup', (0, -.3, .28, (.36, .4, .28)), (0, .04, .32, (.22, .26, .22)), (0, .26, .36, (.2, .19, .18)), voxel=.026, amp=.03, freq=7)
    for row, (y, n, w) in enumerate(((-.56, 5, .27), (-.42, 6, .32), (-.28, 5, .3), (-.14, 4, .22))):  # breast
        for i in range(n):
            x = (i - (n - 1) / 2) * w * 2 / n
            feather(.17, .06, 'butter' if (i + row) % 2 else 'peach', 'cream', x, y + .1, .54 - abs(x) * .35 + .012 * row, 180, .025)
    for s in (-1, 1):  # wings folded round
        for i in range(4):
            feather(.52 - .05 * i, .1, ('pepper', 'redD', 'syrup', 'pepper')[i], 'butter', s * (.22 - .015 * i), .0 - .05 * i, .42 + .03 * i, 180 + s * (34 - 9 * i))
        ball(s * .2, .0, .5, (.12, .13, .08), 'syrup')
    for i, a in enumerate((-30, -10, 10, 30)):  # crest
        with at(0, .38, .38, rot=-a):
            tube([(0, 0, 0), (0, .2, .01)], .012, 'brass')
            ball(0, .23, .01, .042, cols[i + 1])
    for s in (-1, 1):
        eye(s * .1, .3, .5, .066, 'gRed', 'butter', (-s * .3, -.1))
    cone(0, .2, .58, .06, .16, 'butter', rot=180, seg=16)
    lens(0, -.3, .57, .1, 'gWhite', 'brass', 6)
    for s in (-1, 1):
        tube([(s * .13, -.66, .24), (s * .14, -.8, .24)], .035, 'brass')
        for k in (-34, 0, 34):
            with at(s * .14, -.8, .24, rot=180 + k):
                tube([(0, 0, 0), (0, .13, 0)], .028, 'brass', r_end=.01)


# ------------------------------------------------------------------ beasts
@item('larder')
def _():
    def tin_(x, y, z, r, h, m, rot=0, band='pButter'):
        with at(x, y, z, rot=rot):
            lathe([(r * .93, 0), (r, .02), (r, h - .02), (r * .93, h)], 'chrome', y=-h / 2)
            lathe([(r * 1.02, 0), (r * 1.02, h * .62)], m, y=-h * .31, bevel=0)
            lathe([(r * 1.035, 0), (r * 1.035, h * .13)], band, y=-h * .06, bevel=0)
            for y_ in (-h / 2 + .01, h / 2 - .01):
                tor(0, y_, 0, r * .98, .022, 'steel', axis='y')
    for s in (-1, 1):  # legs, arms, fists
        tin_(s * .32, -.72, .2, .22, .36, 'pRedD' if s < 0 else 'lime')
        box(s * .32, -.92, .26, .5, .12, .4, 'dark', bevel=.04)
        hose([(s * .5, .28, .3), (s * .74, .2, .32), (s * .76, -.02, .34)], .07, 'copper', 'brass')
        tin_(s * .76, -.2, .32, .175, .4, 'pAmber' if s < 0 else 'pRed', -s * 6, 'ink')
        for k in range(3):
            box(s * .76 - .1 + k * .1, -.46, .4, .075, .14, .16, 'gun', rot=-s * 6, bevel=.02)
        ball(s * .52, .3, .3, (.15, .15, .13), 'gun')
        bolts([(s * .52, .3)], .43, .045, 'brass')
    # body: the stockpot, with the heart beating in it
    lathe([(.4, 0), (.46, .04), (.48, .7), (.46, .74)], 'steel', y=-.5, z=.24, seg=64)
    tor(0, .22, .24, .47, .035, 'chrome', axis='y'), tor(0, -.46, .24, .45, .03, 'dark', axis='y')
    cyl(0, -.13, .66, .27, .1, 'dark', bevel=.025)
    cyl(0, -.13, .7, .22, .03, 'soup', bevel=.004)
    fuse('meat', (-.06, -.08, .72, (.09, .09, .07)), (.06, -.08, .72, (.09, .09, .07)), (0, -.19, .72, (.08, .1, .06)), voxel=.014)
    tor(0, -.13, .71, .24, .03, 'brass')
    rivets([(x, y - .13) for x, y in ringpts(.24, 8, .2)], .74, .02, 'chrome')
    # head: one more can, lid prised open
    tin_(0, .48, .3, .27, .38, 'pCream', 0, 'pRed')
    for s in (-1, 1):
        cyl(s * .11, .5, .56, .075, .05, 'dark', bevel=.014)
        ball(s * .11, .5, .58, (.052, .052, .03), 'gAmber')
    box(0, .36, .57, .24, .035, .03, 'ink', bevel=.006)
    with at(0, .665, .24, rx=52):
        cyl(0, .24, 0, .25, .03, 'chrome', bevel=.008)
        with merged():
            for i in range(20):
                a = math.tau * i / 20
                cone(.25 * math.cos(a), .24 + .25 * math.sin(a), 0, .02, .05, 'chrome', rot=math.degrees(a) - 90, seg=6)
    for x, y, a in ((-.1, .74, 20), (.1, .76, -24)):
        veg(x, y, .32, .5, a)
    steam(.3, .72, .3, 1.0)


@item('hermit')
def _():
    # thermos for a shell, coral on its back
    with at(.3, .06, .24, rot=-78):
        lathe([(.24, -.6), (.3, -.56), (.3, .2), (.24, .34)], 'olive', seg=56)
        for y in (-.5, .1):
            tor(0, y, 0, .305, .028, 'chrome', axis='y')
        lathe([(.302, -.36), (.302, -.08)], 'pCream', bevel=0)
        poly(star_pts(.09, .04), .3, .02, 'pRed', y=-.22, bevel=.003)
        lathe([(.2, -.72), (.24, -.7), (.24, -.58)], 'red')
    for i, (x, y, a) in enumerate(((.14, .32, 16), (.36, .34, -4), (.58, .28, -24))):
        fuse('salmon' if i % 2 else 'flesh', ([(x, y - .06, .34), (x + .02, y + .02, .36)], .05, .045), ([(x, y, .36), (x - .06, y + .1, .37)], .035, .028), ([(x, y, .36), (x + .07, y + .09, .36)], .035, .028), voxel=.015)
    fuse('pepper', (-.42, -.06, .24, (.3, .22, .2)), (-.22, -.04, .22, (.2, .22, .2)), voxel=.024, amp=.05, freq=7)
    for s, (x, y) in ((1, (-.5, .14)), (-1, (-.3, .16))):  # eyes on stalks
        tube([(x, y - .1, .36), (x - .01, y + .06, .4), (x + .02 * s, y + .18, .42)], .034, 'pepper')
        ball(x + .02 * s, y + .22, .43, .065, 'ink'), shine(x + .02 * s - .02, y + .25, .49, .018, .012)
    for y0, k in ((-.12, 1), (-.02, .8)):  # claws
        fuse('pepper', ([(-.6, y0, .3), (-.76, y0 + .06, .32)], .06, .06), (-.82, y0 + .02 + .16 * (k < 1), .36, (.1 * k, .13 * k, .1 * k)), voxel=.018)
    fuse('pepper', ([(-.82, .06, .4), (-.94, .2, .4), (-.86, .36, .38)], .055, .014), ([(-.76, .1, .4), (-.76, .24, .4), (-.84, .34, .38)], .045, .012), voxel=.014)
    fuse('pepper', ([(-.8, -.2, .38), (-.92, -.3, .38), (-.86, -.42, .36)], .06, .014), ([(-.74, -.22, .38), (-.74, -.34, .38), (-.83, -.42, .36)], .05, .012), voxel=.014)
    for i in range(4):  # legs
        x = -.46 + i * .15
        tube([(x, -.18, .26), (x + .02, -.32, .34), (x - .05, -.45, .2)], .04, 'pepper', r_end=.012)
    for x, y in ((-.52, .0), (-.36, .02), (-.44, -.12)):
        ball(x, y, .43, .02, 'cream', sub=3)


@item('jackalope')
def _():
    with at(0, -.02, 0, s=.955):
        poly([(.93 * math.cos(t), -.56 + .38 * math.sin(t)) for t in (math.tau * i / 64 for i in range(64))], .05, .08, 'chrome', bevel=.03)
        poly([(.8 * math.cos(t), -.56 + .3 * math.sin(t)) for t in (math.tau * i / 64 for i in range(64))], .1, .03, 'steel', bevel=.008)
        for i in range(9):  # bed of leaves
            a = math.pi + math.pi * i / 8
            veg(.68 * math.cos(a), -.56 + .27 * math.sin(a), .14, .75, math.degrees(a) + 90, 'leaf' if i % 2 else 'leafD')
        fuse('crust', (0, -.36, .3, (.52, .38, .3)), (-.4, -.52, .28, (.22, .2, .2)), (.4, -.52, .28, (.22, .2, .2)), (0, .08, .38, (.3, .3, .26)), voxel=.03, amp=.04, freq=5)
        for s in (-1, 1):  # drumsticks with frills
            fuse('crust', ([(s * .5, -.56, .36), (s * .7, -.64, .36)], .12, .06), voxel=.024)
            tube([(s * .7, -.64, .36), (s * .82, -.68, .36)], .035, 'bone')
            for k in range(5):
                with at(s * .84, -.69, .37, rot=-s * 100 + (k - 2) * 26):
                    poly(soft([(-.016, 0), (-.024, .06), (0, .085), (.024, .06), (.016, 0)], 2), .006 * (k % 2), .014, 'white', bevel=.003)
            fuse('crust', ([(s * .14, .28, .36), (s * .2, .52, .38), (s * .3, .78, .34)], .1, .05), voxel=.024)  # ears
            poly(soft([(0, -.2), (.045, 0), (.02, .2), (-.03, .04)], 3), .46, .02, 'fleshL', x=s * .21, y=.52, rot=-s * 18, bevel=.006)
            # antlers
            tube([(s * .08, .34, .44), (s * .1, .56, .48), (s * .02 + s * .12, .72, .48), (s * .08, .92, .46)], .045, 'bone', r_end=.014)
            for y0, dx, dy in ((.54, -.1, .14), (.7, .15, .14), (.62, .12, .04)):
                tube([(s * .11, y0, .48), (s * (.11 + dx * .6), y0 + dy * .5, .5), (s * (.11 + dx), y0 + dy, .49)], .03, 'bone', r_end=.01)
            eye(s * .13, .13, .6, .075, 'syrup', 'ink', (0, 0))
            for k in (-1, 0, 1):
                tube([(s * .08, -.02, .64), (s * .34, .0 + k * .06, .6)], .008, 'cream', r_end=.003)
        fuse('crumb', (-.05, -.03, .62, (.075, .06, .05)), (.05, -.03, .62, (.075, .06, .05)), voxel=.014)
        ball(0, .03, .67, (.035, .026, .02), 'flesh')
        for s in (-1, 1):
            box(s * .02, -.1, .64, .034, .05, .02, 'white', bevel=.005)
        for k in range(4):  # scored and glazed
            for t in (-1, 1):
                tube([(x, -.14 - .1 * k + t * x * .34, .615 - x * x * .62 - (.22 - .1 * k) ** 2 * .5) for x in (-.34, -.12, .12, .34)], .013, 'syrup', r_end=.008)
        shine(-.2, -.22, .6, .06, .03, 30)
        with at(-.0, -.68, .46, rot=82):  # carrot
            lathe([(.012, 0), (.06, .2), (.075, .34), (.04, .38)], 'peach', y=-.2)
            for a in (-18, 0, 18):
                with at(0, .18, 0, rot=a):
                    tube([(0, 0, 0), (0, .16, .01)], .02, 'leaf', r_end=.008)


@item('potato')
def _():
    # armchair
    fuse('leather', (0, .3, .14, (.72, .56, .2)), (0, -.3, .12, (.78, .5, .2)), voxel=.036)
    for s in (-1, 1):
        fuse('leather', ([(s * .74, .06, .26), (s * .78, -.3, .3), (s * .72, -.66, .28)], .18, .18), voxel=.032)
        cyl(s * .73, -.7, .4, .14, .06, 'brass', bevel=.02), rivets([(s * .73, -.7)], .44, .035, 'copper')
        cyl(s * .6, -.9, .16, .06, .1, 'woodD', axis='y', bevel=.015)
        rivets([(s * .62 - s * .0, .14 + .13 * k) for k in range(4)], .33, .024, 'brass')
    box(0, -.72, .26, 1.2, .24, .24, 'leatherD', bevel=.07)
    for x, y in ((-.3, .62), (0, .7), (.3, .62)):
        ball(x, y, .34, .035, 'brass')
    fuse('crumb', (0, -.08, .36, (.46, .42, .27)), (.06, .22, .36, (.38, .32, .25)), voxel=.03, amp=.06, freq=4)
    rnd = random.Random(6)
    for i in range(16):
        a, r = rnd.uniform(0, math.tau), .36 * math.sqrt(rnd.random())
        x, y = .03 + r * math.cos(a), .04 + r * math.sin(a)
        ball(x, y, .64 - r * r * .9, (.018, .012, .01), 'crust', sub=3)
    for x, y, a in ((-.36, .26, 40), (.42, .22, -40), (.4, -.24, -110)):  # sprouts
        tube([(x, y, .42), (x * 1.15, y * 1.2, .46), (x * 1.16, y * 1.2 + .08, .46)], .03, 'lime', r_end=.014)
    for s in (-1, 1):
        ball(s * .14 + .04, .2, .6, (.1, .1, .05), 'white'), ball(s * .14 + .04, .17, .64, (.045, .045, .02), 'ink')
        lathe([(.115, 0), (.1, .05), (.05, .09), (.005, .1)], 'crumb', x=s * .14 + .04, y=.2, z=.61, axis='y', soft=True)
    tube([(-.06, .0, .66), (.04, -.03, .67), (.14, .0, .66)], .02, 'crustD')
    box(-.02, -.42, .6, .9, .13, .12, 'cloth', bevel=.05)  # blanket
    poly(rr(1.0, .34, .08), .54, .1, 'pRedD', x=0, y=-.55, bevel=.04)
    for i in range(5):
        box(-.4 + i * .2, -.55, .6, .035, .34, .012, 'pButter', bevel=0)
    fuse('crumb', ([(.38, .02, .5), (.56, -.1, .6), (.44, -.28, .66)], .06, .06), voxel=.02)
    box(.4, -.3, .72, .13, .28, .06, 'ink', rot=18, bevel=.02)  # remote
    for k in range(4):
        ball(.41 + .02 * k - .03, -.24 - .05 * k, .755, .015, ('gRed', 'cream', 'cream', 'gGreen')[k], sub=3)
    for i, (x, y) in enumerate(((.5, .6), (.62, .74), (.76, .88))):
        text(x, y, .4, 'Z', .12 + .04 * i, 'white')


@item('jelly')
def _():
    # dish
    poly(rr(1.84, .3, .1), .1, .14, 'chrome', y=-.78, bevel=.05)
    # a cube of aspic with things in it
    poly(rr(1.5, 1.4, .2), .08, .1, 'leafD', y=.06, bevel=.04)
    with at(-.34, .32, .26, rot=30):  # swallowed: fork, bone, gear, key
        tube([(0, -.26, 0), (0, .08, 0)], .026, 'chrome')
        box(0, .1, 0, .13, .04, .03, 'chrome', bevel=.008)
        for k in (-1, 0, 1):
            box(k * .045, .18, 0, .018, .14, .025, 'chrome', bevel=.004)
    femur(.18, .3, .46, .48, .045, .26)
    gear(.42, -.26, .26, .15, 9, 'brass', .06, 0)
    ball(-.44, -.28, .26, .11, 'white'), ball(-.44, -.28, .35, .05, 'berry')
    for x, y, r in ((-.1, .5, .05), (.06, .1, .035), (.56, .1, .05), (-.56, .08, .04), (.1, -.44, .045), (-.16, -.36, .03), (.3, .06, .03)):
        ball(x, y, .3, r, 'gGreen')
    with at(0, .06, .3):
        box(0, 0, 0, 1.5, 1.4, .5, 'gelatine', bevel=.17)
    tube([(-.6, .7, .54), (.0, .72, .57), (.6, .7, .54)], .02, 'gWhite', r_end=.01)
    shine(-.5, .5, .57, .1, .05, 35), shine(-.62, .3, .57, .03, .07, 0)
    for s in (-1, 1):
        eye(s * .2, .02, .58, .12, 'lime', 'white', (0, -.2))
    tube([(-.13, -.2, .6), (0, -.25, .61), (.13, -.2, .6)], .026, 'leafD')
    drips(0, -.6, .5, 1.3, [(-.5, .1), (-.2, .2), (.16, .12), (.48, .18)], 'lime', .06)
    veg(0, .82, .5, .6, 60), veg(.1, .84, .5, .5, -50)
    ball(-.04, .8, .56, .07, 'pepper')


@item('thing')
def _():
    with at(0, -.02, 0, s=(1, .94, 1)):
        # foil tub, lid pushed up from the inside
        poly([(-.86, .1), (.86, .1), (.74, -.34), (-.74, -.34)], .2, .34, 'steel', y=-.1, bevel=.06)
        with merged():
            for i in range(17):
                x = -.76 + i * .095
                tube([(x, -.02, .38), (x * .88, -.42, .38)], .018, 'chrome')
        tube([(-.88, .0, .36), (0, -.02, .4), (.88, .0, .36)], .045, 'chrome')
        poly(rr(.5, .17, .02), .42, .015, 'pCream', x=.3, y=-.24, rot=-3, bevel=.003)
        text(.3, -.24, .432, 'MINE', .11, 'ink')
        with at(-.04, .3, .12, rot=9):
            poly(rr(1.64, .2, .05), 0, .1, 'pCream', bevel=.02)
            for s in (-1, 1):
                box(s * .7, 0, .06, .1, .2, .02, 'steel', bevel=.008)
        poly([(-.74, .2), (.74, .34), (.78, .0), (-.78, .0)], .14, .1, 'ink', bevel=.02)
        for x, y, r in ((-.3, .13, .07), (.08, .16, .09), (.42, .2, .065)):  # who is there
            eye(x, y, .3, r, 'gViolet', 'gGreen', (.1, -.3))
        for pts, r in (([(-.6, .08, .3), (-.72, .24, .42), (-.86, .18, .44), (-.88, .0, .42), (-.78, -.08, .4)], .06), ([(.62, .1, .3), (.72, -.04, .44), (.62, -.2, .46), (.74, -.34, .44), (.86, -.28, .42)], .065), ([(-.16, .06, .32), (-.2, -.1, .44), (-.36, -.18, .46), (-.44, -.32, .44)], .055)):
            tube(pts, r, 'plum', r_end=.014)
            for i in range(1, len(pts)):
                x, y, z = [(a + b) / 2 for a, b in zip(pts[i - 1], pts[i])]
                ball(x, y, z + r * .8, (.024, .024, .012), 'mochi', sub=3)
        for x, y in ((-.7, .4), (.12, .42), (.72, .42)):
            steam(x - .02, y - .12, .3, .5, 'gCyan')
        drips(-.05, -.06, .4, .5, [(-.06, .16), (.12, .1)], 'plum', .035)
