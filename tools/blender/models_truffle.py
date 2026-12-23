"""The Truffle Boar's gear: things dug up, things gone off, doubled flasks, and the order rail with its tickets."""
from parts import *
from kit import _emit, _skin
from models_critters import feather
from models_galley import mould
from models_haul import rope, coin
from models_racks import corners, rails, tray
from models_shop import patch, tuning
from models_smithy import basket, family


# ------------------------------------------------------------------ shared
def truffle(x, y, z, r, seed=0, cutaway=None):
    """A black truffle, warty all over. cutaway: turn of a fresh cut that shows the marbled flesh."""
    rnd = random.Random(seed)
    with at(x, y, z, rot=seed * 47):
        lump(0, 0, 0, (r, r * .9, r * .72), 'truffle', amp=.1, freq=2.2 / max(r, .2), sub=4)
        with merged():
            for i in range(int(26 + r * 60)):  # warts
                a, h = rnd.uniform(0, math.tau), rnd.uniform(.05, .95)
                q = math.sqrt(1 - h * h)
                rock(r * .98 * q * math.cos(a), r * .88 * q * math.sin(a), r * .7 * h, r * rnd.uniform(.1, .17), 'truffle', jitter=.12, sub=1)
        if cutaway is not None:
            with at(0, 0, r * .3, rot=cutaway, rx=0, ry=0):
                poly(circ(r * .72, r * .64, 28), r * .42, r * .1, 'truffle', bevel=r * .03)
                poly(circ(r * .64, r * .56, 28), r * .49, r * .04, 'marble', bevel=r * .01)
                marbling(r * .6, r * .52, r * .53, r * .028, seed)


def marbling(rx, ry, z, w, seed=0, n=9):
    """Pale veins wandering over a cut face."""
    rnd = random.Random(seed + 5)
    with merged():
        for i in range(n):
            a = math.tau * i / n + rnd.uniform(-.2, .2)
            p = [(rx * k * math.cos(a + b), ry * k * math.sin(a + b), z) for k, b in ((.12, rnd.uniform(-.8, .8)), (.4, rnd.uniform(-.35, .35)), (.68, rnd.uniform(-.25, .25)), (.95, rnd.uniform(-.14, .14)))]
            tube(p, w, 'vein', r_end=w * .5)
            b = rnd.choice((-1, 1)) * rnd.uniform(.3, .5)
            tube([p[1], (rx * .62 * math.cos(a + b), ry * .62 * math.sin(a + b), z), (rx * .9 * math.cos(a + b * 1.3), ry * .9 * math.sin(a + b * 1.3), z)], w * .7, 'vein', r_end=w * .3)


def shroom(x, y, z, s=1., cap='cap', lean=0, dots=True, tilt=36, rot=0):
    """A mushroom seen three-quarter from above: stem down, cap up, gills just showing. Height about .5 * s."""
    with at(x, y, z, rot=lean, s=s):
        lathe([(.05, 0), (.075, .02), (.06, .1), (.05, .22), (.055, .3)], 'gill', soft=True)
        tor(0, .19, 0, .058, .014, 'gill', axis='y')
        with at(0, .3, .01, rx=tilt, rot=rot):
            lathe([(.02, 0), (.15, .005), (.2, .03), (.19, .02)], 'gill', soft=True)
            with merged():
                for i in range(26):
                    a = math.tau * i / 26
                    tube([(.05 * math.cos(a), .0, .05 * math.sin(a)), (.19 * math.cos(a), .018, .19 * math.sin(a))], .006, 'crumb')
            lathe([(.205, .015), (.215, .04), (.19, .1), (.12, .155), (.05, .175), (0, .178)], cap, soft=True)
            if dots:
                for a, k in ((80, .62), (20, .66), (140, .68), (60, .25), (170, .3), (110, .95), (45, .95), (200, .85), (-15, .86)):
                    t = math.radians(a)
                    q = .2 * k
                    ball(q * math.cos(t), .178 - .15 * k * k, q * math.sin(t), (.026, .014, .026), 'gill', sub=2)


def spores(pts, r=.02, m='gGreen'):
    for i, p in enumerate(pts):
        ball(*p, r * (1 - .18 * (i % 3)), m, sub=2)


def roots(base, tips, r=.04, m='root', z=.12):
    """Roots creeping from one place."""
    for i, t in enumerate(tips):
        mid = ((base[0] + t[0]) / 2 + .1 * (-1) ** i * (t[1] - base[1]), (base[1] + t[1]) / 2 - .1 * (-1) ** i * (t[0] - base[0]))
        tube([(*base, z), (*mid, z + .05), (*t, z - .02)], r, m, r_end=r * .3)
        tube([(*mid, z + .05), (mid[0] + .35 * (t[0] - mid[0]) + .06, mid[1] + .35 * (t[1] - mid[1]) + .07, z)], r * .5, m, r_end=r * .15)


# ------------------------------------------------------------------ racks
@item('rootcrate')
def _():
    tray(2, 2, 'soil', 'woodD', stud='iron')
    with merged():  # crumbs of forest floor
        rnd = random.Random(7)
        for i in range(70):
            x, y = rnd.uniform(-.84, .84), rnd.uniform(-.84, .84)
            rock(x, y, .06, rnd.uniform(.012, .026), 'truffle', jitter=.2, sub=1)
    for i, a in enumerate((12, 130, 215, 300, 66, 250)):  # old leaves, pressed flat
        veg(.62 * math.cos(math.radians(a)), .6 * math.sin(math.radians(a)), .07, .5, a * 2, 'capB' if i % 2 else 'leafD')
    # split logs for walls, bark outwards
    for s in (-1, 1):
        with at(0, s * .92, .11):
            fuse('crustD', ([(-.95, 0, 0), (-.3, .012 * s, .02), (.4, -.01 * s, .01), (.95, 0, 0)], .088, .088), voxel=.02, amp=.025, freq=7)
            box(0, -s * .035, .055, 1.78, .055, .07, 'root', bevel=.012)
        with at(s * .92, 0, .1):
            fuse('crustD', ([(0, -.84, 0), (.012 * s, .2, .015), (0, .84, 0)], .084, .084), voxel=.02, amp=.025, freq=7)
            box(-s * .035, 0, .052, .055, 1.6, .07, 'root', bevel=.012)
    for sx in (-1, 1):
        for sy in (-1, 1):  # lashed corners
            for k in range(3):
                rope([(sx * (.99 - .0), sy * (.76 + .06 * k), .15), (sx * .9, sy * (.79 + .06 * k), .235), (sx * .8, sy * (.8 + .06 * k), .15)], .022)
            cyl(sx * .9, sy * .93, .2, .06, .05, 'root', bevel=.012, seg=28)
            for r in (.042, .024):
                tor(sx * .9, sy * .93, .226, r, .004, 'woodD')
    roots((-.93, .5), ((-.62, .8), (-.66, .24)), .045, z=.16), roots((.93, -.46), ((.6, -.78), (.66, -.16)), .045, z=.16)
    roots((.45, .93), ((.16, .7), (.72, .66)), .036, z=.16), roots((-.5, -.93), ((-.2, -.7), (-.76, -.68)), .036, z=.16)
    for x, y, s, c, l in ((-.94, .18, .5, 'cap', 24), (-.95, .02, .36, 'cap', -8), (.94, .2, .46, 'capB', -18), (.95, .38, .34, 'capB', 10), (.1, -.97, .44, 'cap', 4), (.26, -.96, .32, 'cap', -20)):
        shroom(x, y, .17, s, c, l)
    truffle(-.86, -.86, .2, .13, 3), truffle(.86, .86, .2, .13, 5, 20)
    for x, y, r in ((-.4, .95, .09), (.7, -.95, .08), (-.96, -.4, .07)):
        mould(x, y, .18, r, int(r * 100))


@item('cellarvault')
def _():
    tray(4, 2, 'ironD', 'ink', stud='iron')
    for i in range(4):  # flagstones, damp in the joints
        for j in range(2):
            with at(-1.5 + i, .5 - j, .05):
                poly(rr(.8, .8, .07), 0, .02, 'dark' if (i + j) % 2 else 'ironD', bevel=.01)
    rnd = random.Random(2)
    for i in range(12):
        mould(rnd.choice((-1, 0, 1)) + rnd.uniform(-.05, .05), rnd.uniform(-.8, .8), .045, rnd.uniform(.03, .06), i)
    # walls of old brick
    with merged():
        for s in (-1, 1):
            for row in range(2):
                for i in range(11):
                    x = -1.83 + i * .366 + (.09 if row else 0)
                    if abs(x) < 1.95:
                        box(x, s * (.955 - .075 * row), .11 + .035 * row, .345, .072, .16, 'clay', bevel=.016)
        for s in (-1, 1):
            for row in range(2):
                for i in range(5):
                    box(s * (1.955 - .075 * row), -.72 + i * .36 + (.05 if row else -.03), .11 + .035 * row, .072, .335, .16, 'clay', bevel=.016)
    # iron hoops of the vault door along the top, and its lock
    for x in (-1.2, 1.2):
        box(x, .93, .245, .14, .15, .05, 'iron', bevel=.014), box(x, -.93, .245, .14, .15, .05, 'iron', bevel=.014)
        rivets([(x - .04, .96), (x + .04, .96), (x - .04, -.96), (x + .04, -.96)], .272, .018, 'brass')
    with at(0, .93, .24):
        box(0, 0, .0, .54, .13, .06, 'iron', bevel=.02), cyl(0, 0, .04, .068, .05, 'brass', bevel=.012), tor(0, 0, .062, .045, .01, 'iron')
        poly([(-.012, -.03), (.012, -.03), (.007, .005), (-.007, .005)], .062, .012, 'ink', bevel=0), ball(0, .012, .066, .013, 'ink', sub=2)
        for s in (-1, 1):
            tube([(s * .07, 0, .035), (s * .24, 0, .035)], .018, 'steel', smooth=False), ball(s * .25, 0, .035, .028, 'brass')
    # spore lamps in cages, and what loves the dark
    for x in (-.6, .6):
        with at(x, -.93, .24):
            box(0, 0, -.01, .3, .13, .04, 'iron', bevel=.012), ball(0, 0, .03, (.1, .045, .05), 'gGreen')
            for k in (-.07, 0, .07):
                tube([(k, -.055, .02), (k, 0, .092), (k, .055, .02)], .01, 'ironD')
    for x, y, s, c, l in ((-1.94, .32, .5, 'capP', 14), (-1.95, .16, .36, 'capP', -12), (1.93, -.3, .52, 'cap', -12), (1.94, -.12, .36, 'cap', 14), (.32, .95, .34, 'capP', -10), (-.33, .95, .34, 'cap', 10), (1.62, .95, .3, 'capP', 0)):
        shroom(x, y - .06, .19, s, c, l)
    for x, y, r in ((-1.7, .93, .1), (-1.93, -.6, .09), (1.7, -.94, .09), (1.94, .55, .1), (-.2, -.95, .07)):
        mould(x, y, .2, r, int(r * 170))
    corners(4, 2, 'iron', .3, .23, 'brass')


@item('patchboar')
def _():
    def badge():  # a boar's head, tusks out, with a truffle on the brow
        fuse('truffle', (0, .04, .2, (.2, .19, .06)), (0, -.13, .21, (.105, .1, .06)), ([(-.13, .16, .19), (-.22, .28, .19)], .055, .02), ([(.13, .16, .19), (.22, .28, .19)], .055, .02), voxel=.012)
        fuse('fleshD', (0, -.2, .25, (.085, .05, .03)), voxel=.01)
        for s in (-1, 1):
            ball(s * .032, -.2, .277, .015, 'ink', sub=2), ball(s * .085, .03, .25, (.026, .02, .014), 'gGreen')
            tube([(s * .08, -.17, .25), (s * .19, -.2, .26), (s * .235, -.08, .26)], .03, 'bone', r_end=.006)
            tube([(s * .04, .1, .255), (s * .14, .075, .25)], .016, 'ironD', r_end=.008)
        marbling(.1, .06, .262, .006, 2, 6)
    patch('oliveD', 'pButter', badge)


# ------------------------------------------------------------------ toads
def toad(skin='toad', belly='toadL', eyes='gAmber', warts=26, s=1.):
    """A truffle toad, squatting, seen from the front and above. About 2 x 1.7 before scaling."""
    fuse(skin, (0, -.12, .22, (.68, .5, .32)), (0, .26, .34, (.54, .36, .28)), (-.3, .52, .42, (.19, .18, .17)), (.3, .52, .42, (.19, .18, .17)),
         ([(-.5, -.1, .2), (-.86, .02, .2), (-.84, -.42, .18), (-.56, -.56, .16)], .2, .13), ([(.5, -.1, .2), (.86, .02, .2), (.84, -.42, .18), (.56, -.56, .16)], .2, .13),
         ([(-.34, -.2, .3), (-.42, -.5, .26), (-.32, -.68, .16)], .13, .09), ([(.34, -.2, .3), (.42, -.5, .26), (.32, -.68, .16)], .13, .09), voxel=.03, amp=.035, freq=7)
    fuse(belly, (0, -.24, .38, (.4, .3, .2)), (0, .02, .48, (.38, .16, .15)), voxel=.026, amp=.02, freq=6)
    tube([(-.5, .16, .48), (-.28, .05, .6), (0, .01, .64), (.28, .05, .6), (.5, .16, .48)], .026, 'ink')  # a very wide mouth
    for s_ in (-1, 1):
        eye(s_ * .3, .56, .53, .16, eyes, 'butter', (s_ * -.1, -.2))
        tube([(s_ * .14, .6, .62), (s_ * .3, .69, .66), (s_ * .46, .58, .6)], .05, skin, r_end=.03)
        ball(s_ * .06, .24, .62, .018, 'ink', sub=2)
        for dx, a in ((-.1, 24), (0, 0), (.1, -24)):  # toes
            tube([(s_ * .32 + dx * .4, -.66, .17), (s_ * .32 + dx, -.8, .13)], .045, skin, r_end=.035), ball(s_ * .32 + dx, -.81, .13, .05, belly, sub=3)
            tube([(s_ * .62 + dx * .5, -.56, .15), (s_ * .66 + dx * 1.4, -.7, .11)], .045, skin, r_end=.035), ball(s_ * .66 + dx * 1.4, -.71, .11, .046, belly, sub=3)
    rnd = random.Random(warts)
    for i in range(warts):  # warts, each a tiny truffle
        sx = rnd.choice((-1, 1))
        a, k = rnd.uniform(.05, 1.35), rnd.uniform(.62, .97)
        x, y = sx * .66 * k * math.cos(a), -.1 + .48 * k * math.sin(a) * rnd.choice((1, 1, -.5))
        if abs(x) > .36 or y > .28:
            rock(x, y, .22 + .33 * math.sqrt(max(.04, 1 - (x / .72) ** 2 - ((y + .1) / .62) ** 2)) + .08 * (y > .1), rnd.uniform(.035, .065), 'truffle', jitter=.12, sub=2)


@item('toad')
def _():
    with at(0, .02, .02, s=.47):
        toad()
        truffle(0, .74, .56, .2, 2, 30)  # the find, carried on its head
        spores([(-.78, .5, .4), (.8, .42, .4), (.62, .82, .4), (-.6, .84, .4)], .035)


@item('toadking')
def _():
    # a throne of gills: one great mushroom cap behind and below it
    poly(circ(.9, .88, 56), .03, .1, 'capB', y=0, bevel=.04)
    with merged():
        for i in range(64):
            a = math.tau * i / 64
            tube([(.4 * math.cos(a), .4 * math.sin(a), .1), (.86 * math.cos(a), .84 * math.sin(a), .105)], .017, 'gill', r_end=.012)
    tor(0, 0, .09, .885, .045, 'cap', squash=1)
    for i in range(14):
        a = math.tau * i / 14 + .2
        ball(.9 * math.cos(a), .89 * math.sin(a), .125, (.04, .04, .02), 'gill', sub=2)
    # a lattice stole over the shoulders
    with at(0, -.04, .08, s=.93):
        toad('toad', 'toadL', 'gRed', 40)
        for s in (-1, 1):
            strip = soft([(s * .3, .2), (s * .62, .14), (s * .8, -.2), (s * .7, -.5), (s * .5, -.44), (s * .5, -.1)][::s], 3)
            poly(strip, .44, .06, 'plum', bevel=.02)
            for k in range(4):
                tube([(s * (.42 + .06 * k), .12 - .13 * k, .5), (s * (.68 + .03 * k), .02 - .14 * k, .5)], .022, 'cookie'), tube([(s * (.66 - .01 * k), .12 - .13 * k, .51), (s * (.5 + .03 * k), -.02 - .12 * k, .51)], .022, 'cookie')
        # crown of truffle and brass
        with at(0, .7, .62):
            lathe([(.27, -.02), (.3, 0), (.3, .09), (.26, .1)], 'brass', axis='z')
            for i in range(9):
                a = math.tau * i / 9 + .17
                with at(.29 * math.cos(a), .27 * math.sin(a), .1, rot=math.degrees(a) - 90):
                    cone(0, .05, .02, .05, .17, 'brass', seg=12), ball(0, .14, .02, .028, 'gRed' if i % 3 else 'gGreen')
            truffle(0, 0, .06, .2, 8, 10)
        # sceptre: a ladle
        tube([(.62, -.66, .5), (.72, -.1, .56), (.8, .5, .58)], .04, 'brass', smooth=False), tor(.8, .62, .58, .1, .03, 'brass'), ball(.8, .62, .58, .085, 'gGreen')
        fuse('toad', (.67, -.36, .56, (.13, .1, .09)), voxel=.02, amp=.02, freq=8)
    spores([(-.8, .74, .3), (-.68, .86, .3), (.5, .9, .3), (-.9, .5, .25)], .022)


# ------------------------------------------------------------------ dumplings
def mushbun():
    """A dumpling that has gone to the mushrooms."""
    bun('gill', eyes='ink', blush='salmon', drip='ferment', glint='gGreen')
    fuse('soil', (0, .52, .4, (.44, .22, .14)), (-.4, .3, .36, (.2, .14, .09)), (.42, .32, .36, (.18, .13, .08)), voxel=.026, amp=.05, freq=10)
    shroom(0, .5, .5, 1.05, 'cap', 0, tilt=30), shroom(-.34, .4, .46, .78, 'cap', 18, tilt=34), shroom(.34, .42, .46, .7, 'cap', -20, tilt=34)
    shroom(-.6, .2, .34, .5, 'capP', 30), shroom(.62, .2, .34, .5, 'capP', -32)
    for pts in ([(-.68, -.2), (-.5, -.12), (-.42, .06)], [(.7, -.24), (.54, -.12), (.46, .06)], [(-.5, -.52), (-.34, -.46), (-.2, -.54)]):
        tube([(x, y, .42 - (x * x + y * y) * .26) for x, y in pts], .024, 'root', r_end=.01)
    spores([(-.78, .5, .4), (.8, .56, .4), (-.62, .74, .4), (.66, .78, .42), (.86, .16, .3)], .036)


@item('shroomling')
def _():
    with at(0, -.06, 0, s=1.02):
        mushbun()


@item('blacktruffle')
def _():
    with dyed(leafD='leafD', lime='moss'):
        basket('ironD', 'iron', 'ink', 'oliveD')
    for i in range(12):  # truffles pressed into the rim
        a = math.tau * i / 12 + .13
        truffle(.89 * math.cos(a), .89 * math.sin(a), .25, .085 if i % 2 else .105, i, 40 if i % 4 == 0 else None)
    for i in range(6):
        a = math.tau * i / 6 + .4
        mould(.88 * math.cos(a), .88 * math.sin(a), .28, .05, i)
    family(mushbun)
    # what they share: half a truffle the size of a fist, shaved over everything
    truffle(0, .0, .46, .24, 4, 0)
    rnd = random.Random(9)
    for i in range(11):
        a = i * 2.4
        k = .74 * math.sqrt((i + 1.5) / 12)
        with at(k * math.cos(a), k * math.sin(a), .5 + .012 * (i % 3), rot=i * 50, rx=rnd.uniform(-14, 14), ry=rnd.uniform(-14, 14)):
            poly(circ(.085, .07, 20), 0, .012, 'marble', bevel=.002), tube([(p[0], p[1], .005) for p in circ(.085, .07, 20)], .009, 'truffle', closed=True, smooth=False)
            marbling(.075, .06, .013, .004, i, 6)


# ------------------------------------------------------------------ birds
@item('crow')
def _():
    with dyed(berry='ink', navy='ironD', tealD='plumD', berryL='smoke', white='ironD', ink='black', dark='ironD', gun='iron', gAmber='gViolet', gRed='gViolet', gCyan='gGreen', brass='iron', steel='bone', copper='bone', chrome='bone', redD='hex'):
        REG['magpie']()
    # bones around the neck, and a flask hung from them
    for i in range(6):
        with at(-.5 + i * .1, .2 - .06 * math.sin(math.pi * i / 5), .55, rot=170 + i * 6):
            cone(0, .05, 0, .022, .12, 'bone', seg=10)
    with at(-.22, -.02, .6, rot=4):
        lathe([(.03, 0), (.11, .03), (.13, .11), (.1, .19), (.045, .24), (.045, .31)], 'hex', y=-.24, soft=True), cyl(0, .09, 0, .042, .05, 'crust', axis='y', bevel=.01)
        ball(-.03, -.12, .11, .022, 'gWhite'), ball(.03, -.15, .11, .018, 'gViolet')
    spores([(.72, .7, .3), (.56, .84, .3), (.84, .52, .3), (.4, .72, .3)], .026, 'gViolet')
    for x, y, a, L in ((.52, .56, 30, .3), (.76, .3, -40, .24)):  # feathers coming loose
        feather(L, .06, 'ink', 'smoke', x, y, .16, a)


@item('fatcock')
def _():
    # it has eaten well: the same bird, twice as wide, with a napkin
    with at(-.38, 0, .05, s=(1.14, 1.06, 1.05)):
        REG['cockatrice']()
        fuse('mochi', (.02, -.2, .34, (.56, .46, .28)), (-.12, .06, .36, (.38, .3, .2)), voxel=.03, amp=.03, freq=6)
        poly(soft([(-.34, .2), (-.06, .26), (.2, .14), (.16, -.24), (-.06, -.42), (-.3, -.2)], 4), .62, .035, 'pCream', bevel=.012)
        stitches(soft([(-.3, .15), (-.06, .21), (.15, .11), (.12, -.2), (-.06, -.35), (-.25, -.17)], 3), .642, 'pRed', .06, .009)
        tube([(-.4, .22, .56), (-.1, .32, .62), (.2, .18, .56)], .035, 'pCream')
        for i, (dx, dy, a, L) in enumerate(((.3, .06, -110, .5), (.34, -.06, -122, .48), (.34, -.18, -136, .42))):
            feather(L, .1, ('redD', 'pepper', 'syrup')[i], 'butter', dx, dy, .6 + .02 * i, a)
        ball(.3, .02, .64, (.13, .12, .06), 'pepper')
    # the flaming sambuca it will not share
    with at(1.08, -.28, .12):
        lathe([(.2, 0), (.23, .02), (.05, .06), (.04, .24), (.1, .3), (.24, .46), (.27, .66), (.25, .68)], 'glass', y=-.52, soft=True)
        lathe([(.05, .3), (.2, .43), (.235, .56), (.0, .56)], 'syrup', y=-.5)
        for x, y in ((-.08, .02), (.06, .0), (0, -.06)):
            ball(x, y - .02, .22, (.035, .05, .03), 'crustD')
        flame(0, .06, .92, .2), flame(-.12, .06, .5, .24), flame(.13, .08, .54, .24)
    for x, y, r in ((.78, .84, .03), (1.32, .62, .024), (.92, .62, .02), (1.24, .84, .018)):
        ball(x, y, .3, r, 'gFlame', sub=3)
    for x, y, a in ((.56, -.8, 20), (.76, -.86, 80), (-1.24, -.8, -30)):  # crumbs of the last guest
        femur(x - .1, y, x + .1, y + .05, .03, .08)


@item('frozencock')
def _():
    with at(-.36, 0, .06, s=1.03):
        with dyed(pepper='ice', syrup='gCyan', redD='navy', plum='berryL', mochi='snow', leaf='ice', leafD='gCyan', butter='snow', gRed='gCyan', gAmber='gCyan', gFlame='gCyan', gWhite='gWhite', bone='ice'):
            REG['cockatrice']()
    # a tail of icicles behind, a puff-pastry breastplate in front
    for i, (a, L) in enumerate(((-64, .98), (-80, 1.12), (-97, 1.1), (-114, .96), (-48, .8))):
        with at(.24, -.04, .1 + .03 * (i % 2), rot=a):
            cone(0, L / 2, 0, .1, L, 'ice', seg=7), cone(.05, L * .3, .05, .045, L * .6, 'snow', seg=6)
    with at(-.56, -.16, .58, rot=-6):
        poly(soft([(-.24, .16), (0, .2), (.24, .14), (.22, -.12), (0, -.25), (-.2, -.12)], 4), 0, .08, 'cookie', bevel=.03)
        for k in range(-2, 3):
            tube([(-.2, k * .08 + .06, .05), (.2, k * .08 - .03, .05)], .017, 'crust'), tube([(-.2, k * .08 - .05, .055), (.2, k * .08 + .04, .055)], .017, 'batter')
        for x, y in ((-.18, .1), (.18, .08), (0, -.18)):
            ball(x, y, .05, .03, 'brass', sub=3)
    for x, y, r, k in ((.98, .72, .1, 6), (-1.3, .78, .075, 6), (1.22, -.76, .075, 6)):  # snowflakes
        for i in range(k):
            with at(x, y, .2, rot=i * 60):
                box(0, r * .5, 0, r * .16, r, .02, 'gWhite', bevel=0), box(0, r * .66, 0, r * .5, r * .14, .02, 'gCyan', bevel=0)
    for x, y, r in ((.86, -.82, .11), (1.06, -.86, .08), (.68, -.88, .07), (-1.26, -.84, .09)):
        rock(x, y, .1, r, 'ice', jitter=.12)


# ------------------------------------------------------------------ gadgets
@item('badluck')
def _():
    # a horseshoe hung the wrong way up, so that the luck runs out of it
    with at(0, .34, .16):
        pts = [(.3 * math.cos(a), .33 * math.sin(a) - .02) for a in (math.radians(-52 + i * 284 / 30) for i in range(31))]
        tube([(*p, 0) for p in pts], .1, 'iron', flat=.55, smooth=False)
        tube([(*p, .05) for p in pts], .03, 'ironD', smooth=False)
        for i in range(2, 30, 4):
            box(pts[i][0], pts[i][1], .075, .034, .05, .03, 'steel', rot=math.degrees(math.atan2(pts[i][1], pts[i][0])) - 90, bevel=.006)
        for p in (pts[0], pts[-1]):
            box(p[0], p[1], .02, .15, .09, .12, 'iron', bevel=.02)
        ball(0, .02, .02, (.12, .1, .05), 'gViolet')  # something looks through
        poly([(-.018, -.08), (.018, -.08), (.026, .0), (.018, .08), (-.018, .08), (-.026, .0)], .06, .02, 'ink', y=.02, bevel=0)
        tor(0, .02, .03, .125, .026, 'brass', squash=.8)
        for s in (-1, 1):
            tube([(s * .12, .02, .02), (s * .24, .05, .02)], .014, 'brass')
    rope([(0, .66, .2), (.05, .82, .22), (0, .93, .2), (-.05, .82, .24), (0, .66, .2)], .024, ('redD', 'twine', 'redD'))
    # what hangs from it: a cracked mirror, a black feather, a wishbone snapped in two
    for x, L in ((-.26, .22), (0, .16), (.27, .2)):
        with merged():
            for k in range(int(L / .035)):
                tor(x, .08 - k * .036, .2, .018, .006, 'brass', axis='z' if k % 2 else 'x')
    with at(0, -.36, .16):
        poly(circ(.2, .26, 36), 0, .06, 'brass', bevel=.02), poly(circ(.16, .22, 36), .035, .03, 'mercury', bevel=.004)
        for q in ([(.02, .03), (-.05, .12), (-.03, .2)], [(.02, .03), (.1, .08), (.15, .06)], [(.02, .03), (.04, -.09), (-.01, -.21)], [(.02, .03), (-.08, -.02), (-.15, -.05)], [(.04, -.09), (.12, -.13)]):
            tube([(x, y, .053) for x, y in q], .007, 'ink', smooth=False)
        for i in range(10):
            a = math.tau * i / 10
            ball(.2 * math.cos(a), .26 * math.sin(a), .03, .018, 'gViolet' if i % 5 == 0 else 'brass', sub=2)
    feather(.42, .07, 'ink', 'smoke', -.28, -.14, .18, 176), feather(.32, .055, 'ironD', 'smoke', -.33, -.16, .15, 164)
    tube([(.28, -.14, .2), (.27, -.26, .22), (.2, -.42, .2), (.22, -.6, .2)], .032, 'bone', r_end=.024), tube([(.29, -.22, .22), (.38, -.36, .2), (.4, -.46, .2)], .03, 'bone', r_end=.026)
    ball(.28, -.13, .21, (.045, .06, .035), 'bone'), rock(.4, -.5, .19, .02, 'bone')
    with at(.0, -.79, .14):  # an unlucky number
        cyl(0, 0, 0, .12, .05, 'ironD', bevel=.012, seg=32), tor(0, 0, .025, .1, .01, 'brass'), text(0, 0, .028, '13', .14, 'pButter')
    tube([(0, -.62, .18), (0, -.68, .18)], .012, 'brass')


@item('weepjar')
def _():
    vessel([(.3, 0), (.4, .08), (.42, .3), (.42, .92), (.36, 1.08), (.29, 1.16), (.29, 1.26)], 0, -.92, .22, 'ferment', .8, m='gelatine')
    # the onion in it has a face, and it is not happy
    with at(0, -.3, .52):
        fuse('onion', (0, -.02, 0, (.27, .27, .16)), (0, .22, 0, (.09, .12, .07)), voxel=.02)
        for k in (-.7, -.35, 0, .35, .7):
            tube([(k * .36, -.24 + abs(k) * .1, .07), (k * .42, 0, .165 - abs(k) * .11), (k * .14, .24, .08)], .009, 'syrup')
        for s in (-1, 1):
            tube([(s * .05, .03, .16), (s * .11, .0, .15), (s * .17, .04, .13)], .018, 'ink')  # eyes screwed shut
            tube([(s * .06, .11, .155), (s * .16, .075, .14)], .013, 'crust')
            tube([(s * .12, -.03, .155), (s * .135, -.12, .14), (s * .13, -.2, .11)], .02, 'gCyan', r_end=.03)
        tube([(-.07, -.13, .16), (-.03, -.09, .165), (.03, -.09, .165), (.07, -.13, .16)], .016, 'ink')
        for i in range(5):
            tube([(-.06 + i * .03, -.26, .02), (-.1 + i * .05, -.36, -.01)], .009, 'root', r_end=.004)
    for x, y, r in ((-.28, -.62, .03), (.26, -.7, .024), (.1, -.76, .034), (-.12, -.7, .02), (.3, -.1, .022), (-.3, .0, .026)):
        ball(x, y, .5, r, 'gGreen', sub=3)
    # tears come through the glass
    for x, y0, L in ((-.32, -.2, .3), (.33, -.34, .34), (.2, -.62, .22)):
        tube([(x, y0, .56), (x * 1.03, y0 - L, .53)], .018, 'gCyan', r_end=.034), ball(x * 1.03, y0 - L, .53, .038, 'gCyan', sub=3)
    # cloth lid tied down, soaked through
    fuse('cloth', (0, .38, .24, (.36, .12, .32)), (0, .47, .26, (.26, .08, .25)), voxel=.024, amp=.02, freq=9)
    for i in range(9):
        a = math.radians(-76 + i * 19)
        tube([(.3 * math.sin(a), .36, .24 + .3 * math.cos(a)), (.42 * math.sin(a), .22, .22 + .42 * math.cos(a)), (.4 * math.sin(a + .1), .13, .22 + .4 * math.cos(a + .1))], .05, 'cloth', r_end=.03)
    rope([(-.36, .32, .34), (-.2, .3, .54), (0, .29, .6), (.2, .3, .54), (.36, .32, .34)], .03, ('twineR', 'twine', 'twineR'))
    mould(-.16, .46, .46, .09, 4), mould(.14, .5, .42, .07, 8)
    shroom(0, .5, .44, .78, 'capP', 8), shroom(-.2, .52, .4, .52, 'capP', 26), shroom(.2, .54, .4, .48, 'capP', -20)
    drips(0, -.86, .5, .5, [(-.16, .06), (.12, .08)], 'gCyan', .03)
    shine(-.27, -.1, .58, .03, .14, 0)


@item('inklotus')
def _():
    # lily pads on black broth, and a lotus the colour of ink
    pts = [(.93 * math.cos(a) * (1 + .03 * math.sin(a * 5)), .92 * math.sin(a) * (1 + .03 * math.cos(a * 4))) for a in (math.tau * i / 72 for i in range(72))]
    poly(pts, .0, .1, 'ironD', bevel=.04), tube([(*p, .06) for p in pts], .05, 'iron', closed=True, smooth=False), poly([(x * .92, y * .92) for x, y in pts], .06, .03, 'oil', bevel=.004)
    for k in (.55, .72, .86):
        tube([(x * k, y * k, .078) for x, y in pts], .005, 'plum', closed=True, smooth=False)
    for x, y, r, a in ((-.62, .58, .28, 30), (.64, .5, .3, 160), (.58, -.62, .27, 250), (-.62, -.56, .3, 300), (.02, -.8, .15, 90)):
        with at(x, y, .1, rot=a):
            q = [(0, 0)] + [(r * math.cos(t), r * math.sin(t)) for t in (math.radians(16 + i * 328 / 26) for i in range(27))]
            poly(q, 0, .03, 'leafD', bevel=.01)
            for i in range(7):
                t = math.radians(40 + i * 40)
                tube([(0, 0, .018), (r * .86 * math.cos(t), r * .86 * math.sin(t), .018)], .008, 'lime', r_end=.003)
    for ring, (n, L, w, lift, m, off) in enumerate(((11, .72, .17, .12, 'plumD', 0), (10, .6, .16, .24, 'plum', 17), (8, .46, .14, .36, 'berry', 8), (6, .32, .11, .48, 'plum', 25))):
        for i in range(n):
            with at(0, .02, lift, rot=360 * i / n + off, rx=14 + ring * 13):
                fuse(m, (0, L * .5, 0, (w, L * .46, .035)), (0, L * .86, .012, (w * .5, L * .18, .025)), voxel=.022)
                tube([(0, L * .16, .036), (0, L * .6, .042), (0, L * .98, .025)], .01, 'gViolet' if ring > 1 else 'hex', r_end=.004)
    lathe([(.1, 0), (.14, .05), (.15, .12), (.12, .14)], 'butter', z=.56, y=.02, axis='z')
    for i in range(7):
        a = math.tau * i / 6
        ball((0 if i == 6 else .08) * math.cos(a), .02 + (0 if i == 6 else .08) * math.sin(a), .7, .022, 'gViolet', sub=2)
    for x, y, r in ((-.2, -.7, .035), (.26, .8, .03), (-.18, .82, .024), (.84, -.1, .03), (-.86, .06, .034)):  # beads of broth
        ball(x, y, .12, r, 'hex', sub=3)


@item('orderrail')
def _():
    # the bar over the pass: a steel rail with a roller, a bell and a lamp
    box(0, .14, .08, 1.88, .46, .1, 'ironD', bevel=.03)
    box(0, .14, .14, 1.8, .36, .06, 'iron', bevel=.02)
    box(0, .02, .2, 1.76, .15, .09, 'chrome', bevel=.03), box(0, -.05, .24, 1.7, .03, .05, 'steel', bevel=.01)
    with merged():  # marbles that grip the paper
        for i in range(17):
            ball(-.8 + i * .1, -.045, .2, .026, 'gun', sub=2)
    screws([(-.85, .27), (.85, .27), (-.42, .27), (.42, .27)], .175, .028, 'brass')
    for i in range(3):
        box(-.62 + i * .1, .24, .185, .06, .05, .02, ('gGreen', 'gAmber', 'gRed')[i], bevel=.008)
    # three orders already up
    for x, w, h, a, m in ((-.56, .3, .4, 3, 'pCream'), (-.18, .27, .34, -4, 'pButter'), (.16, .28, .42, 2, 'pCream')):
        with at(x, -.03, .17, rot=a):
            n = 7
            edge = [(w / 2 - w * i / (n * 2), -h - (.02 if i % 2 else 0)) for i in range(n * 2 + 1)]
            poly([(-w / 2, .02)] + edge[::-1] + [(w / 2, .02)], 0, .014, m, bevel=.002)
            box(0, -.1, .01, w * .7, .035, .006, 'pRed', bevel=0)
            for k in range(4):
                box(-w * .06 * (k % 2), -.17 - k * .05, .01, w * (.66 - .12 * (k % 2)), .014, .006, 'ink', bevel=0)
    # a bell to call the next one
    with at(.66, .12, .2):
        cyl(0, 0, 0, .21, .05, 'woodD', bevel=.015), lathe([(.18, 0), (.17, .06), (.12, .13), (.04, .16)], 'brass', z=.03, axis='z', soft=True), cyl(0, 0, .2, .035, .05, 'chrome', bevel=.01), shine(-.07, .07, .16, .03, .02, 40)
    tube([(.42, .3, .16), (.36, .42, .2), (.2, .43, .2), (.06, .34, .18)], .024, 'rubber'), box(.02, .28, .19, .14, .09, .05, 'gun', bevel=.015)
    with at(.62, -.27, .14, rot=-24):  # a pencil on a string
        cyl(0, 0, 0, .035, .42, 'amber', axis='x', bevel=.004, seg=6), cone(.25, 0, 0, .034, .09, 'dough', rot=-90, seg=12), ball(.29, 0, 0, .012, 'ink', sub=2), cyl(-.22, 0, 0, .036, .06, 'brass', axis='x', bevel=.004), ball(-.255, 0, 0, .034, 'fleshL', sub=3)
    for s in (-1, 1):
        box(s * .91, .1, .17, .07, .4, .12, 'iron', bevel=.02), rivets([(s * .91, .24), (s * .91, -.02)], .235, .018, 'brass')


# ------------------------------------------------------------------ tickets
def ticket(iid, ground, ink='jam', bar='pRed', no='7'):
    """An order slip, torn off the roll and pinned to a board. fn lays the dish on it, about .8 x .9 round the origin."""
    def deco(fn):
        def model():
            poly(rr(.9, 1.9, .07), .0, .06, 'ironD', bevel=.02), poly(rr(.84, 1.84, .05), .03, .03, ground, bevel=.008)
            n = 9
            low = [(-.38 + .76 * i / (n * 2), -.87 + (.035 if i % 2 else 0)) for i in range(n * 2 + 1)]
            with at(rot=-1.2):
                poly([(.38, .84), (-.38, .84)] + low, .065, .022, 'pCream', bevel=.003)
                poly(rr(.7, .92, .04), .075, .014, ground, y=-.02, bevel=.003), seam(rr(.65, .87, .03, 2), .084, 'brass', .006, y=-.02)
                box(0, .57, .078, .64, .13, .012, bar, bevel=.002)
                box(-.13, .57, .085, .28, .022, .006, 'pCream', bevel=0), text(.2, .57, .084, '#' + no, .13, 'pCream')
                for k, (w, x) in enumerate(((.6, 0), (.42, -.09), (.52, -.04))):
                    box(x, -.585 - k * .065, .078, w, .02, .008, ink, bevel=0)
                cyl(.27, -.71, .078, .055, .008, bar, bevel=0, seg=24)
                with at(0, -.02, .09):
                    fn()
            # a clip holds it
            box(0, .84, .12, .34, .1, .08, 'steel', bevel=.02), cyl(0, .86, .16, .05, .2, 'chrome', axis='x', bevel=.01), rivets([(-.12, .83), (.12, .83)], .163, .016, 'brass')
        return item(iid)(model)
    return deco


def dishplate(r=.33, m='white', rim='brass', y=0):
    cyl(0, y, .02, r, .04, m, bevel=.014, seg=56), tor(0, y, .035, r * .95, .014, rim), cyl(0, y, .042, r * .7, .012, m, bevel=.004, seg=48)


@ticket('ttable', 'pRedD', no='2')
def _():
    # candlelight, two glasses, one heart
    for s in (-1, 1):
        with at(s * .19, -.1, .05):
            lathe([(.1, 0), (.105, .012), (.015, .03), (.014, .16), (.05, .2), (.1, .28), (.105, .38), (.095, .4)], 'glass', y=-.24, soft=True), lathe([(.04, .2), (.09, .27), (.095, .33), (0, .33)], 'jam', y=-.24)
    cyl(0, .02, .05, .045, .28, 'pCream', axis='y', bevel=.008), lathe([(.09, 0), (.1, .02), (.05, .05)], 'brass', y=-.16, z=.05), flame(0, .2, .42, .08)
    poly(soft([(0, -.085), (.1, .02), (.065, .09), (0, .05), (-.065, .09), (-.1, .02)], 4), .05, .05, 'pepper', y=-.31, bevel=.018)
    for x, y in ((-.24, .3), (.25, .28), (-.29, .14), (.29, .1)):
        ball(x, y, .02, .015, 'gAmber', sub=2)


@ticket('trush', 'pAmber', bar='ink', no='1')
def _():
    # a stopwatch with its hand on the stroke, going like the clappers
    for k, y in enumerate((-.24, -.08, .08, .24)):
        box(-.24 - .02 * (k % 2), y, .01, .16 + .05 * (k % 2), .03, .012, 'pRed', bevel=0)
    with at(.05, -.02, .04):
        cyl(0, 0, .02, .25, .08, 'brass', bevel=.02, seg=56), cyl(0, 0, .06, .21, .02, 'white', bevel=.004, seg=48)
        with merged():
            for i in range(12):
                a = math.tau * i / 12
                box(.175 * math.cos(a), .175 * math.sin(a), .072, .045, .014, .006, 'ink', rot=math.degrees(a), bevel=0)
        poly([(0, 0)] + [(.16 * math.cos(math.radians(90 - i * 10)), .16 * math.sin(math.radians(90 - i * 10))) for i in range(13)][::-1], .072, .006, 'pRed', bevel=0)
        with at(0, 0, .085, rot=-120):
            box(0, .07, 0, .022, .2, .012, 'ink', bevel=.002)
        cyl(0, 0, .09, .028, .02, 'brass', bevel=.004), cyl(0, .285, .02, .045, .08, 'steel', axis='y', bevel=.01), tor(0, .35, .02, .05, .014, 'brass')
        with at(.0, 0, 0, rot=-40):
            cyl(0, .285, .02, .03, .05, 'red', axis='y', bevel=.008)


@ticket('tsteak', 'pButter', no='3')
def _():
    dishplate(.34, 'dark', 'iron')
    fuse('crustD', (-.05, .03, .08, (.21, .19, .05)), (.1, -.08, .08, (.17, .13, .05)), voxel=.018, amp=.03, freq=8)
    poly(soft([(-.21, .08), (-.08, .18), (.1, .1), (.22, -.05), (.12, -.17), (-.04, -.12), (-.2, -.08)], 4), .125, .02, 'meat', bevel=.006)
    for q in ([(-.14, .08), (-.04, .04), (.04, .08)], [(-.1, -.06), (.02, -.04), (.12, -.1)], [(.06, .02), (.13, -.02)]):
        tube([(x, y, .138) for x, y in q], .01, 'fat', r_end=.004)
    tube([(-.2, -.1, .1), (-.23, .05, .1), (-.13, .19, .1)], .03, 'fat', r_end=.02), box(.03, .03, .16, .09, .09, .05, 'butter', rot=20, bevel=.014)
    veg(-.13, -.2, .1, .4, 60, 'leafD'), ball(-.21, .22, .07, .035, 'pepper'), ball(-.27, .16, .07, .03, 'pepper')
    for s in (-1, 1):
        femur(s * .34, -.38, s * .06, -.32, .02, .04)


@ticket('tsentback', 'pCream', ink='ink', no='4')
def _():
    dishplate(.31, 'white', 'red', .02)
    fuse('capP', (-.05, .03, .08, (.13, .1, .05)), (.08, -.02, .08, (.1, .08, .05)), voxel=.016, amp=.06, freq=10), mould(.02, .06, .13, .05, 3), ball(-.09, .0, .13, .02, 'gGreen', sub=2)
    for x in (-.1, .02, .12):
        tube([(x, .14, .1), (x + .025, .21, .11), (x - .02, .28, .1)], .012, 'lime', r_end=.004)
    # stamped, and turned round
    with at(0, -.02, .15, rot=-24):
        for s in (-1, 1):
            box(0, s * .075, 0, .62, .022, .014, 'pepper', bevel=.002), box(s * .3, 0, 0, .022, .17, .014, 'pepper', bevel=.002)
        text(0, -.0, 0, 'NO', .17, 'pepper')
    tube([(.2, -.33, .05), (-.08, -.4, .06), (-.3, -.3, .05), (-.33, -.12, .05)], .026, 'jam'), cone(-.335, -.04, .05, .06, .13, 'jam', rot=2, seg=16)


@ticket('twellington', 'feltN', ink='ink', bar='navy', no='5')
def _():
    dishplate(.35, 'white', 'brass')
    with at(-.01, .02, .04, rot=24):
        fuse('batter', (0, 0, .09, (.27, .17, .11)), voxel=.018)
        for k in range(-3, 4):  # a lattice of puff pastry
            tube([(k * .075 - .05, -.16, .1), (k * .075, 0, .205 - abs(k) * .016), (k * .075 + .05, .16, .1)], .014, 'crust'), tube([(k * .075 + .05, -.16, .1), (k * .075, 0, .21 - abs(k) * .016), (k * .075 - .05, .16, .1)], .014, 'cookie')
    with at(.2, -.16, .06, rot=30):  # the slice
        cyl(0, 0, .03, .13, .06, 'batter', bevel=.016, seg=36), cyl(0, 0, .055, .11, .02, 'truffle', bevel=.004, seg=32), cyl(0, 0, .062, .09, .016, 'meat', bevel=.004, seg=32)
        tube([(-.04, .02, .072), (.02, -.01, .072), (.05, .03, .072)], .006, 'fat')
    veg(-.24, -.2, .06, .4, 100, 'leafD'), veg(-.18, -.26, .06, .4, 140, 'leaf'), poly([(-.09, -.02), (0, .08), (.09, -.02), (.05, -.09), (-.05, -.09)], .06, .03, 'steel', y=.33, bevel=.01), ball(0, .32, .09, .02, 'gCyan', sub=2)


@ticket('tsambuca', 'feltR', ink='jam', no='6')
def _():
    with at(0, -.04, .05):
        lathe([(.15, 0), (.16, .015), (.024, .04), (.02, .15), (.09, .19), (.2, .27), (.22, .38), (.21, .395)], 'glass', y=-.33, soft=True), lathe([(.07, .19), (.185, .27), (.2, .34), (0, .34)], 'syrup', y=-.33)
        for x, y in ((-.06, -.06), (.06, -.07), (0, -.02)):
            ball(x, y, .17, (.03, .042, .025), 'crustD', sub=3)
        tor(0, .06, .0, .21, .012, 'gCyan', axis='y')
    with dyed(gWhite='gHeart', gAmber='gFlame', gRed='gEmber'):
        flame(0, .06, .74, .15), flame(-.13, .04, .46, .2), flame(.13, .04, .5, .2)
    for x, y, r in ((-.27, .28, .018), (.27, .3, .02), (-.3, .06, .014), (.3, .04, .015)):
        ball(x, y, .06, r, 'gFlame', sub=2)


@ticket('tsurprise', 'plum', ink='plumD', bar='hex', no='?')
def _():
    dishplate(.34, 'steel', 'brass', -.06)
    with at(0, .1, .06, rot=16):  # the lid goes up
        lathe([(.29, 0), (.3, .02), (.28, .1), (.2, .2), (.08, .255), (0, .26)], 'chrome', soft=True), tor(0, .012, 0, .295, .018, 'brass', axis='y'), ball(0, .29, 0, .035, 'brass')
        shine(-.13, .13, .26, .025, .06, 30)
    for i, (a, L, m) in enumerate(((200, .22, 'gRed'), (240, .28, 'gAmber'), (275, .3, 'gGreen'), (310, .28, 'gCyan'), (345, .22, 'gViolet'))):
        t = math.radians(a)
        tube([(0, .0, .1), (L * .6 * math.cos(t), .0 + L * .7 * math.sin(t), .13), (L * 1.1 * math.cos(t), L * 1.1 * math.sin(t), .1)], .016, m, r_end=.03)
    poly(star_pts(.12, .05), .14, .03, 'gAmber', y=-.12, bevel=.008), poly(star_pts(.06, .025), .165, .012, 'gWhite', y=-.12, bevel=.001)
    for x, y, m in ((-.3, .28, 'gCyan'), (.3, .32, 'gAmber'), (.31, -.3, 'gRed'), (-.3, -.32, 'gGreen')):
        poly(star_pts(.045, .015, 4), .03, .014, m, x=x, y=y, bevel=.001)


@ticket('trisotto', 'pCream', ink='ink', bar='ink', no='8')
def _():
    dishplate(.35, 'white', 'silver')
    fuse('risotto', (0, 0, .07, (.24, .23, .06)), (.03, .02, .1, (.15, .14, .05)), voxel=.018, amp=.02, freq=12)
    rnd = random.Random(8)
    with merged():
        for i in range(90):
            a, k = rnd.uniform(0, math.tau), math.sqrt(rnd.random()) * .235
            with at(k * math.cos(a), k * math.sin(a), .085 + .068 * (1 - (k / .24) ** 2), rot=rnd.uniform(0, 180)):
                ball(0, 0, 0, (.022, .0095, .0095), 'risotto', sub=2)
    for x, y, a in ((-.06, .06, 20), (.08, -.05, 130)):  # rings of squid, a shaving of truffle, a curl of ink
        tor(x, y, .17, .055, .02, 'onion')
    with at(.05, .12, .165, rx=12):
        poly(circ(.07, .06, 20), 0, .01, 'marble', bevel=.002), marbling(.06, .05, .01, .004, 3, 6), tube([(*p, .004) for p in circ(.07, .06, 20)], .007, 'truffle', closed=True, smooth=False)
    tube([(-.09, -.1, .15), (-.18, -.2, .1), (-.1, -.29, .06), (.04, -.31, .055), (.1, -.26, .055)], .026, 'plum', r_end=.007)
    veg(-.02, .02, .18, .32, 60, 'leaf'), ball(.27, .2, .05, .014, 'oil', sub=2), ball(.29, .13, .05, .01, 'oil', sub=2)


# ------------------------------------------------------------------ stew and flasks
def skull(x, y, z, s=1., m='bone', glow='gGreen', rot=0):
    with at(x, y, z, rot=rot, s=s):
        fuse(m, (0, .06, 0, (.17, .16, .1)), (0, -.1, .0, (.1, .09, .07)), ([(-.14, -.02, .02), (-.08, -.07, .04)], .04, .03), ([(.14, -.02, .02), (.08, -.07, .04)], .04, .03), voxel=.012, amp=.012, freq=9)
        for k in (-1, 1):
            ball(k * .068, .03, .085, (.05, .055, .025), 'ink', sub=3), ball(k * .068, .03, .103, .018, glow, sub=2)
        poly([(-.018, -.03), (.018, -.03), (0, .025)], .085, .014, 'ink', y=-.03, bevel=0)
        for i in range(4):
            box(-.045 + i * .03, -.15, .055, .024, .05, .03, m, bevel=.006)


def bubbles(pts, m='gGreen', r=.05, z=.3):
    for i, (x, y) in enumerate(pts):
        k = r * (1 - .2 * (i % 4))
        ball(x, y, z, (k, k, k * .7), m, sub=3), shine(x - k * .3, y + k * .35, z + k * .66, k * .3, k * .18, 30)


@item('deathcap')
def _():
    # a black crock seen from above, and four caps nobody should eat
    pts = lambda k: [(k * .93 * math.cos(math.tau * i / 72), k * .92 * math.sin(math.tau * i / 72)) for i in range(72)]
    poly(pts(1), .06, .2, 'ironD', bevel=.07), tube([(*p, .2) for p in pts(.95)], .065, 'iron', closed=True, smooth=False), poly(pts(.88), .2, .05, 'ferment', bevel=.006)
    rivets([(.885 * math.cos(math.tau * i / 14), .875 * math.sin(math.tau * i / 14)) for i in range(14)], .262, .024, 'brass')
    for k, r in ((.84, .02), (.6, .009), (.36, .008)):
        tube([(*p, .232) for p in pts(k)], r, 'lime' if k > .8 else 'gGreen', closed=True, smooth=False)
    for x, y, a, m in ((-.5, -.4, 20, 'leaf'), (.52, -.28, -40, 'pepper'), (.1, .62, 70, 'crumb'), (-.62, .22, 10, 'pepper'), (.3, -.62, 0, 'leaf'), (.62, .3, 60, 'leaf'), (-.12, -.68, 90, 'crumb')):  # cabbage from the kimchi
        with at(x, y, .25, rot=a):
            tube([(-.15, 0, 0), (-.05, .05, .03), (.05, -.04, .03), (.15, .02, 0)], .055, m, flat=.5)
    for x, y, r, m, t in ((-.24, .22, .4, 'capP', 8), (.34, .1, .31, 'capP', -12), (.04, -.34, .3, 'capP', 14), (-.5, -.12, .17, 'gill', 0), (.42, .5, .16, 'gill', 0)):
        with at(x, y, .3, rx=t * .6, ry=t):
            lathe([(r * .55, -.05), (r * .98, -.02), (r, .02), (r * .86, r * .22), (r * .5, r * .38), (0, r * .44)], m, axis='z', soft=True)
            with merged():
                for i in range(22):
                    a = math.tau * i / 22
                    tube([(r * .98 * math.cos(a), r * .98 * math.sin(a), .035), (r * .8 * math.cos(a), r * .8 * math.sin(a), r * .28)], .006, 'gill' if m == 'capP' else 'capP', r_end=.002)
            rnd = random.Random(int(r * 100))
            for i in range(7):  # flakes of the torn veil
                a, k = rnd.uniform(0, math.tau), rnd.uniform(.1, .7) * r
                poly(soft([(-.04, -.02), (.01, .035), (.045, -.01), (0, -.035)], 2), r * .44 - k * k / r * .4, .02, 'gill', x=k * math.cos(a), y=k * math.sin(a), rot=i * 60, bevel=.005)
    skull(.52, -.5, .27, .92, rot=-16)
    bubbles(((-.7, .0), (-.36, .66), (.7, .02), (-.28, -.56), (.2, .4), (.02, .02), (-.66, -.34)), 'lime', .06, .24)
    for s in (-1, 1):
        tube([(s * .86, .16, .2), (s * .97, .1, .24), (s * .97, -.1, .24), (s * .86, -.16, .2)], .045, 'iron')
    for x, y in ((-.1, .5), (.14, .16), (-.4, -.36)):  # fumes
        tube([(x, y, .5), (x + .06, y + .12, .55), (x - .02, y + .22, .56), (x + .05, y + .33, .52)], .024, 'gGreen', r_end=.006)


def hexbottle(x, y, r=.4, rot=0, eye_=True, seed=1):
    """A six-sided flask lying on its back, with something in it that looks out."""
    six = lambda k: [(k * math.cos(math.radians(60 * i)), k * math.sin(math.radians(60 * i))) for i in range(6)]
    with at(x, y, .0, rot=rot):
        poly(six(r * 1.08), .06, .1, 'glassD', bevel=.04), poly(six(r * .94), .14, .16, 'hex', bevel=.05)
        for i in range(6):
            a, b = six(r * 1.05)[i], six(r * 1.05)[(i + 1) % 6]
            tube([(*a, .2), (*b, .2)], .034, 'iron', smooth=False), ball(*a, .21, .052, 'brass', sub=3)
        poly(six(r * .84), .225, .02, 'gViolet', bevel=.002), poly(six(r * .79), .235, .02, 'hex', bevel=.004)
        rnd = random.Random(seed)
        for i in range(9):
            a, k = rnd.uniform(0, math.tau), r * rnd.uniform(.35, .72)
            ball(k * math.cos(a), k * math.sin(a), .25, rnd.uniform(.012, .03), 'gViolet', sub=2)
    if eye_:
        with at(x, y, .22):
            poly(soft([(-r * .58, 0), (0, r * .34), (r * .58, 0), (0, -r * .34)], 5), .02, .06, 'pButter', bevel=.02)
            tube([(*p, .055) for p in soft([(-r * .6, 0), (0, r * .36), (r * .6, 0), (0, -r * .36)], 5)], .026, 'plumD', closed=True)
            ball(0, 0, .06, (r * .25, r * .27, .04), 'gGreen'), ball(0, 0, .092, (r * .07, r * .22, .02), 'ink', sub=3), ball(-r * .1, r * .1, .1, .018, 'white', sub=2)
    shine(x - r * .55, y + r * .5, .29, .07, .03, 40)


@item('hexflask')
def _():
    tube([(-.12, 0, .2), (.2, .02, .22), (.44, .03, .22)], .15, 'glassD', smooth=False), tube([(-.1, .0, .22), (.4, .03, .24)], .12, 'hex', smooth=False)
    hexbottle(-.46, 0, .41)
    for x in (.12, .34):
        tor(x, .02, .22, .165, .03, 'iron', axis='x')
    fuse('crust', (.56, .035, .22, (.13, .13, .13)), voxel=.018, amp=.03, freq=14)
    # a wax seal, a bent nail through the cork, and a curse on a slip of paper
    fuse('hex', (.45, .03, .24, (.06, .18, .15)), ([(.44, -.1, .3), (.42, -.24, .28), (.43, -.32, .26)], .04, .025), ([(.48, .13, .3), (.5, .24, .28)], .035, .025), voxel=.014)
    tube([(.5, .2, .4), (.62, .04, .4), (.72, -.14, .38)], .018, 'steel', smooth=False), cyl(.49, .215, .4, .032, .02, 'iron', bevel=.004)
    rope([(.02, .16, .24), (.0, -.02, .4), (.03, -.17, .24)], .024, ('twine', 'twineR', 'twine'))
    with at(.76, -.24, .1, rot=-14):
        poly(rr(.32, .34, .02), 0, .02, 'pCream', bevel=.004), tube([(-.09, .1, .014), (.08, .06, .014), (-.07, 0, .014), (.09, -.04, .014), (-.08, -.1, .014)], .011, 'jam'), ball(.02, -.12, .014, .02, 'jam', sub=2)
    tube([(.05, -.17, .24), (.3, -.3, .16), (.62, -.2, .12)], .012, 'twine')
    for x, y, r in ((.8, .3, .06), (.9, .16, .04), (.68, .38, .035)):
        ball(x, y, .2, r, 'gViolet', sub=3)
    tube([(.86, .02, .16), (.92, .1, .18), (.86, .2, .18), (.93, .32, .16)], .018, 'gViolet', r_end=.005)


@item('hexflask2')
def _():
    tube([(-.22, 0, .2), (.22, 0, .2)], .16, 'glassD', smooth=False), tube([(-.24, 0, .22), (.24, 0, .22)], .125, 'hex', smooth=False)
    hexbottle(-.545, 0, .4, 0, seed=1), hexbottle(.545, 0, .4, 0, seed=4)
    for x in (-.14, .14):
        tor(x, 0, .22, .175, .03, 'iron', axis='x')
    band('gGreen', 0, 0, .4, .15, 90)


def band(glow, x, y, z, w=.34, rot=0):
    """The mark the Coven Kettle leaves on what it doubles: an iron clasp and two green drops."""
    with at(x, y, z, rot=rot):
        poly(soft([(-w, -.085), (0, -.12), (w, -.085), (w, .085), (0, .12), (-w, .085)], 3), 0, .05, 'iron', bevel=.016)
        for s in (-1, 1):
            poly(soft([(0, .07), (.035, .0), (.025, -.04), (-.025, -.04), (-.035, 0)], 3), .03, .02, glow, x=s * .048, bevel=.005)
            rivets([(s * w * .82, 0)], .03, .018, 'brass')


def doubled(iid, s=.75, dx=.13, dy=.2):
    """Two of the same bottle, strapped together by the Kettle."""
    with at(-dx, dy, 0, s=s, rot=3):
        REG[iid]()
    with at(dx, -dy, .2, s=s, rot=-3):
        REG[iid]()
    for k in range(2):
        tube([(-.44, .02 - k * .06, .2), (-.3, -.02 - k * .06, .46), (0, -.05 - k * .06, .66), (.3, -.06 - k * .06, .68), (.47, -.03 - k * .06, .4)], .028, 'leatherD', flat=.7)
    band('gGreen', .1, -.09, .72, .17, -4)


for _iid, _of in (('consomme2', 'consomme'), ('brothflask2', 'brothflask'), ('marinade2', 'marinade'), ('tonic2', 'tonic')):
    item(_iid)((lambda of: lambda: doubled(of))(_of))  # no parameters of its own: the build would take one for a variant number


# ------------------------------------------------------------------ cores
@item('covenkettle')
def _():
    ring = lambda k, z: [(k * math.cos(math.tau * i / 72), k * math.sin(math.tau * i / 72), z) for i in range(72)]
    for a in (90, 210, 330):  # feet with claws, and the fire between them
        with at(rot=a):
            fuse('iron', ([(.74, 0, .06), (.92, 0, .05)], .11, .07), voxel=.02)
            for k in (-1, 0, 1):
                cone(.93, k * .055, .06, .028, .07, 'bone', rot=-90, seg=10)
    with dyed(gWhite='gGreen', gAmber='gGreen', gRed='ferment'):
        for i in range(12):
            if i % 4 != 1:
                a = 360 * i / 12 + 0
                with at(.78 * math.cos(math.radians(a)), .78 * math.sin(math.radians(a)), .02, rot=a - 90):
                    flame(0, 0, .44, .03, core=False)
    lathe([(.0, .0), (.7, .02), (.83, .12), (.84, .22), (.77, .3), (.8, .34)], 'ironD', axis='z', seg=72, soft=True)
    tube(ring(.79, .35), .065, 'iron', closed=True, smooth=False)
    for i in range(12):  # runes on the rim
        a = 30 * i + 15
        with at(.79 * math.cos(math.radians(a)), .79 * math.sin(math.radians(a)), .41, rot=a - 90):
            [box(0, 0, 0, .014, .07, .012, 'gGreen', bevel=0), box((-1) ** i * .018, .015 * (i % 3 - 1), 0, .04, .013, .012, 'gGreen', rot=(i % 3 - 1) * 30, bevel=0)]
    poly([p[:2] for p in ring(.75, 0)], .35, .03, 'ferment', bevel=.004)
    for k, w in ((.7, .02), (.52, .01), (.33, .009)):
        tube([(p[0] * k / .7, p[1] * k / .7, .372) for p in ring(.7, 0)], w, 'gGreen' if k > .6 else 'lime', closed=True, smooth=False)
    # three bottles left to steep, necks out
    for x, y, a, m, st in ((-.4, .26, 24, 'jam', 'crust'), (.02, .46, -4, 'syrup', 'brass'), (.42, .22, -28, 'hex', 'bone')):
        with at(x, y, .4, rot=a):
            lathe([(.17, 0), (.16, .06), (.07, .14), (.06, .3), (.085, .32), (.085, .36)], 'glass', y=-.1, soft=True), lathe([(.14, 0), (.13, .05), (.045, .13), (.04, .2)], m, y=-.1)
            cyl(0, .3, 0, .052, .09, st, axis='y', bevel=.012), tor(0, -.09, -.02, .18, .014, 'gGreen', axis='z')
    # the ladle, and what came up with it
    tube([(-.02, -.2, .48), (.3, -.5, .52), (.62, -.84, .48)], .036, 'brass', smooth=False), tor(.66, -.88, .48, .05, .018, 'brass')
    with at(-.1, -.12, .42):
        lathe([(0, 0), (.13, .02), (.18, .09), (.17, .11)], 'brass', axis='z', soft=True), cyl(0, 0, .075, .15, .02, 'gGreen', bevel=.004), ball(.03, .02, .1, .04, 'gill', sub=3), ball(.03, .02, .135, .016, 'ink', sub=2)
    skull(-.44, -.3, .4, .8, rot=20), veg(.44, -.2, .4, .7, 50, 'leafD'), shroom(.5, -.06, .4, .55, 'cap', -20, tilt=60)
    bubbles(((-.62, .02), (.16, -.5), (.2, .06), (-.18, .14), (-.14, -.56), (.6, .1), (.3, -.1), (-.6, -.1)), 'gGreen', .065, .385)
    for s in (-1, 1):  # lugs and the bail
        tor(s * .87, 0, .34, .08, .03, 'iron', squash=1)


@item('grinjar')
def _():
    vessel([(.32, 0), (.43, .08), (.44, .3), (.44, 1.0), (.38, 1.16), (.31, 1.24), (.31, 1.34)], 0, -.93, .22, 'plumD', .9)
    # nothing in it but a grin and two eyes that do not match
    lip = [(-.36, .02, .54), (-.24, -.22, .62), (0, -.32, .66), (.24, -.22, .62), (.36, .02, .54)]
    top = [(-.36, .02, .54), (-.2, -.05, .64), (0, -.08, .67), (.2, -.05, .64), (.36, .02, .54)]
    with at(0, -.36, 0):
        a, b = path(top, 10), path(lip, 10)
        poly([(p[0], p[1]) for p in a] + [(p[0], p[1]) for p in b[::-1]], .6, .05, 'ink', bevel=.004)
        with merged():
            n = 9
            for i in range(n):
                k = (i + .5) / n
                p, q = a[int(k * (len(a) - 1))], b[int(k * (len(b) - 1))]
                h = (p[1] - q[1]) * .52
                box(p[0], p[1] - h * .5, .645 - abs(p[0]) * .16, .07, h, .045, 'bone', rot=-p[0] * 30, bevel=.014), box(q[0], q[1] + h * .5, .645 - abs(p[0]) * .16, .066, h * .94, .045, 'bone', rot=p[0] * 44, bevel=.014)
        tube(top, .034, 'jam'), tube(lip, .04, 'jam')
        for s in (-1, 1):
            tube([(s * .36, -.05, .52), (s * .41, .04, .5), (s * .37, .11, .5)], .02, 'jam', r_end=.01)
    eye(-.17, .0, .58, .14, 'gGreen', 'butter', (.2, -.3)), eye(.18, .04, .58, .1, 'gRed', 'butter', (-.3, -.3))
    tube([(-.32, .12, .6), (-.18, .2, .66), (-.05, .12, .64)], .03, 'ironD', r_end=.012), tube([(.06, .18, .62), (.18, .2, .66), (.31, .14, .58)], .026, 'ironD', r_end=.01)
    for x, y, r in ((-.3, -.74, .024), (.28, -.8, .03), (.06, -.84, .02), (.33, -.14, .02), (-.35, -.2, .018)):
        ball(x, y, .54, r, 'gViolet', sub=2)
    # lid, bail and a padlock: better not
    lathe([(.35, 0), (.38, .03), (.38, .17), (.34, .22)], 'iron', y=.4, z=.22), tor(0, .44, .22, .385, .018, 'brass', axis='y')
    with merged():
        for i in range(13):
            a_ = math.radians(-78 + i * 13)
            box(.385 * math.sin(a_), .52, .22 + .385 * math.cos(a_), .02, .13, .03, 'ironD', bevel=.004)
    cyl(0, .65, .22, .24, .07, 'iron', axis='y', bevel=.02), ball(0, .74, .24, (.09, .08, .09), 'bone'), ball(0, .74, .32, .03, 'gRed', sub=2)
    for s in (-1, 1):
        tube([(s * .4, .26, .3), (s * .46, .44, .34), (s * .34, .64, .42), (s * .1, .7, .42)], .02, 'steel')
    with at(0, .3, .6):
        tor(0, .06, 0, .055, .018, 'steel', arc=180), box(0, -.02, 0, .16, .13, .07, 'brass', bevel=.02), cyl(0, -.01, .04, .02, .01, 'ink', bevel=0), box(0, -.04, .04, .012, .04, .01, 'ink', bevel=0)
    shine(-.3, -.5, .56, .03, .18, 0)


@item('midnightsnack')
def _():
    # a crescent roll as the moon, bitten, with a red filling; somebody left two small holes
    cyl(0, 0, .03, .45, .05, 'navy', bevel=.016, seg=64), tor(0, 0, .055, .435, .018, 'silver'), cyl(0, 0, .058, .37, .012, 'plumD', bevel=.002, seg=56)
    for x, y, r in ((.2, .2, .05), (.29, .02, .032), (.1, .3, .028), (.24, -.16, .036), (.06, .12, .024)):
        poly(star_pts(r, r * .4, 5 if r > .03 else 4), .07, .012, 'gWhite', x=x, y=y, rot=x * 90, bevel=.001)
    n = 9
    seg = [(math.radians(62 + i * 236 / (n - 1)), .045 + .092 * math.sin(math.pi * (i + .5) / n)) for i in range(n)]
    p = [(.05 + .275 * math.cos(math.radians(d)), .275 * math.sin(math.radians(d)), .12) for d in range(60, 301, 8)]
    for q, r in ((p[:16], (.06, .135)), (p[15:], (.135, .05))):  # one roll, thick in the middle
        fuse('batter', (list(q), *r), voxel=.012)
    for i, (a, w) in enumerate(seg[:-1]):  # and the seams where the dough was wound
        b = a + math.radians(14)
        with at(.05 + .275 * math.cos(b), .275 * math.sin(b), .12, rot=math.degrees(b) + 16):
            tube([(w * .99 * math.cos(math.radians(t)), 0, w * .99 * math.sin(math.radians(t))) for t in range(14, 167, 12)], .0115, 'crustD'), tube([(w * .985 * math.cos(math.radians(t)), .02, w * .985 * math.sin(math.radians(t))) for t in range(14, 167, 12)], .013, 'cookie')
    with at(.05 + .3 * math.cos(math.radians(62)), .3 * math.sin(math.radians(62)), .14, rot=-20):
        ball(0, .0, .02, (.07, .05, .05), 'jam'), drips(0, -.02, .05, .1, [(-.02, .07), (.04, .11)], 'jam', .02)
    for s in (-1, 1):  # the holes, and what ran out
        x, y = -.235 + s * .012, .02 + s * .055
        ball(x, y, .235, .022, 'ink', sub=2), tube([(x, y, .24), (x - .05, y - .03, .225), (x - .11, y - .08, .16)], .013, 'jam', r_end=.018)
    with at(.2, -.3, .13, rot=30):  # a night cap for one
        fuse('gRed', (0, 0, 0, (.045, .06, .03)), voxel=.01)


@item('trufflesnake')
def _():
    # coils
    def coil(R, z, r, a0, a1, m='scale'):
        p = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a)) * .96, z) for a in range(a0, a1 + 1, 12)]
        tube(p, r, m, smooth=False)
        return p
    outer = coil(.72, .17, .2, -30, 330)
    tube([(.62, -.36, .17), (.78, -.6, .15), (.9, -.8, .12), (.76, -.93, .1)], .15, 'scale', r_end=.03)
    inner = coil(.4, .3, .19, 0, 360)
    rnd = random.Random(12)
    for R, z, r, n in ((.72, .17, .2, 26), (.4, .3, .19, 15)):  # bands of pale scales, warts between them
        for i in range(n):
            a = math.tau * i / n
            with at(R * math.cos(a), R * .96 * math.sin(a), z, rot=math.degrees(a)):
                tube([(r * math.cos(t) * 1.01, 0, r * math.sin(t) * 1.01) for t in (math.radians(v) for v in range(38, 143, 13))], .018 if i % 2 else .01, 'scaleL' if i % 2 else 'truffle', smooth=False)
                if i % 2 == 0:
                    for k in (50, 90, 130):
                        t = math.radians(k + rnd.uniform(-12, 12))
                        rock(r * math.cos(t), .05, r * math.sin(t), .03, 'truffle', jitter=.12, sub=1)
    # the find it guards
    truffle(-.02, -.02, .44, .25, 6, 40)
    # neck and head, raised over the coils
    tube([(.36, .22, .4), (.3, .52, .56), (.0, .66, .66), (-.24, .54, .72)], .17, 'scale', r_end=.14)
    for i, p in enumerate(path([(.36, .22, .57), (.3, .52, .73), (.0, .66, .83), (-.2, .56, .87)], 5)):
        with at(*p, rot=i * 22 - 60):
            poly([(-.06, 0), (0, .034), (.06, 0), (0, -.034)], 0, .02, 'scaleL', bevel=.004)
    with at(-.42, .34, .74, rot=-44):  # looking down and left, out over its own back
        fuse('scale', (0, .1, 0, (.3, .2, .13)), (0, -.14, 0, (.2, .24, .11)), (0, -.32, -.01, (.14, .11, .09)), (0, .24, .0, (.2, .12, .11)), voxel=.022, amp=.015, freq=10)
        fuse('scaleL', (0, .02, .1, (.055, .22, .05)), (0, -.24, .08, (.075, .13, .045)), voxel=.016)
        for x, y, r in ((0, .26, .055), (-.07, .2, .04), (.07, .2, .04), (0, .15, .034)):
            rock(x, y, .12, r, 'truffle', jitter=.12, sub=2)
        for k in (-1, 1):
            ball(k * .155, .0, .1, (.075, .085, .055), 'gGreen'), ball(k * .16, -.005, .15, (.016, .066, .014), 'ink', sub=3)
            tube([(k * .06, .07, .13), (k * .15, .1, .17), (k * .25, .05, .11)], .034, 'scale', r_end=.02)
            ball(k * .05, -.38, .075, .014, 'ink', sub=2), cone(k * .085, -.42, .02, .024, .13, 'bone', rot=180, seg=10)
            tube([(k * .15, -.3, .03), (k * .21, -.1, .02), (k * .26, .06, .02)], .014, 'ink')
        tube([(0, -.4, .02), (0, -.52, .03)], .02, 'pepper')
        for k in (-1, 1):
            tube([(0, -.52, .03), (k * .06, -.6, .03)], .014, 'pepper', r_end=.005)
    shroom(.76, .26, .3, .56, 'cap', -14), shroom(.7, .44, .3, .4, 'cap', 10), shroom(-.62, -.5, .3, .5, 'capP', 14), mould(.1, -.72, .36, .08, 3), mould(-.8, .1, .34, .06, 5)
    spores([(-.1, -.44, .5), (.36, -.2, .52), (-.44, -.12, .52), (.9, .84, .2), (.72, .9, .2), (-.86, -.84, .2)], .026)


# ------------------------------------------------------------------ tunings
@tuning('headpass', 'cream', 'brass')
def _():
    # the bell on the pass, and a ticket under it
    with at(-.03, .06, .15, rot=8):
        poly(rr(.34, .44, .02), 0, .016, 'pCream', bevel=.003), box(0, .16, .01, .28, .06, .008, 'pRed', bevel=0)
    cyl(0, -.17, .17, .22, .05, 'woodD', bevel=.014, seg=48)
    lathe([(.2, 0), (.205, .02), (.18, .11), (.11, .19), (.03, .215)], 'gold', y=-.16, z=.24, soft=True), cyl(0, .07, .24, .03, .05, 'chrome', axis='y', bevel=.008), ball(0, .11, .24, .034, 'chrome', sub=3)
    shine(-.08, -.04, .41, .02, .06, 24)
    for s in (-1, 1):
        for k, a in enumerate((28, 52)):
            t = math.radians(90 - s * a)
            tube([(.26 * math.cos(t), -.1 + .28 * math.sin(t), .26), (.36 * math.cos(t), -.1 + .4 * math.sin(t), .26)], .014, 'gAmber', smooth=False)


@tuning('rottenbanquet', 'plumD', 'iron')
def _():
    with at(.0, -.04, .2, rot=-34):  # a drumstick well past it
        femur(0, -.32, 0, -.06, .034, .03), fuse('capP', (0, .1, .04, (.155, .18, .1)), (0, -.04, .04, (.09, .1, .07)), voxel=.014, amp=.05, freq=12)
        for x, y, r in ((-.05, .15, .05), (.06, .06, .04), (.02, .22, .035)):
            mould(x, y, .13, r, int(r * 100))
        poly(soft([(-.05, 0), (0, .05), (.06, .01), (.01, -.05)], 3), .135, .014, 'meat', x=.06, y=.17, bevel=.002)
    for x, y, a in ((.2, .24, 30), (-.24, .16, -60), (.22, -.14, 100)):  # flies
        with at(x, y, .36, rot=a):
            ball(0, 0, 0, (.022, .036, .02), 'ink', sub=3), ball(0, .036, 0, .016, 'gRed', sub=2)
            for s in (-1, 1):
                ball(s * .03, -.012, .01, (.026, .014, .004), 'ice', rot=s * 30, sub=2)
    for x in (-.12, .04, .16):
        tube([(x - .1, .12, .34), (x - .07, .2, .35), (x - .12, .27, .34)], .012, 'gGreen', r_end=.004)


@tuning('mushcellar', 'soil', 'root')
def _():
    poly([(.3 * math.cos(math.radians(a)), .04 + .26 * math.sin(math.radians(a))) for a in range(0, 181, 12)] + [(-.3, -.28), (.3, -.28)], .15, .03, 'ink', bevel=.006)
    with merged():  # the arch
        for i in range(9):
            a = math.radians(10 + i * 20)
            box(.3 * math.cos(a), .04 + .265 * math.sin(a), .19, .075, .095, .07, 'clay', rot=math.degrees(a), bevel=.012)
        for s in (-1, 1):
            for k in range(3):
                box(s * .3, -.02 - k * .1, .19, .075, .09, .07, 'clay', bevel=.012)
    fuse('soil', (0, -.27, .18, (.27, .06, .06)), voxel=.014, amp=.04, freq=16)
    shroom(-.0, -.25, .2, .82, 'cap', 0, tilt=34), shroom(-.17, -.25, .2, .56, 'cap', 12, tilt=34), shroom(.17, -.26, .2, .6, 'capP', -12, tilt=34)
    spores([(-.12, .2, .24), (.13, .19, .24), (.02, .25, .24)], .016)


@tuning('toxicprecision', 'olive', 'gun')
def _():
    tor(0, 0, .19, .235, .024, 'chrome'), tor(0, 0, .19, .14, .012, 'gGreen')
    for a in range(0, 360, 90):
        with at(rot=a):
            box(0, .25, .2, .022, .13, .02, 'chrome', bevel=.004), box(0, .15, .2, .01, .08, .012, 'gGreen', bevel=0)
    skull(0, .02, .18, .62, rot=0)
    with at(.0, 0, .3, rot=-45):  # a dart, right through the middle
        tube([(0, -.02, .03), (0, .32, .1)], .016, 'woodD', smooth=False), cone(0, -.05, .025, .024, .08, 'steel', rot=180, seg=10)
        for s in (-1, 1):
            poly([(0, .24), (s * .06, .3), (s * .06, .38), (0, .33)][::s], .1, .012, 'pRed', bevel=.002)
    drips(.02, -.02, .3, .06, [(0, .1)], 'gGreen', .016)


@tuning('badbroth', 'tealD', 'copper')
def _():
    cyl(0, -.08, .16, .26, .05, 'ironD', bevel=.014, seg=56), tor(0, -.08, .19, .25, .03, 'iron'), cyl(0, -.08, .19, .225, .016, 'ferment', bevel=.003, seg=48)
    bubbles(((-.13, -.02), (.12, -.16), (-.02, -.22), (.15, -.0), (-.14, -.15)), 'gGreen', .04, .2)
    ball(.02, -.06, .21, (.045, .06, .03), 'white'), ball(.02, -.06, .238, (.022, .026, .01), 'gRed', sub=3), ball(.02, -.06, .247, .01, 'ink', sub=2)
    for s in (-1, 1):
        tube([(s * .24, -.02, .2), (s * .31, -.05, .21), (s * .31, -.12, .21), (s * .24, -.15, .2)], .018, 'iron')
    # the steam makes a face
    fuse('smoke', (0, .2, .24, (.12, .11, .04)), (0, .09, .24, (.06, .06, .03)), (-.1, .13, .24, (.05, .05, .03)), (.1, .13, .24, (.05, .05, .03)), (.08, .29, .24, (.05, .04, .03)), voxel=.014, amp=.03, freq=12)
    for s in (-1, 1):
        ball(s * .045, .21, .28, (.026, .032, .012), 'gGreen', sub=3)
    tube([(-.04, .13, .275), (0, .155, .28), (.04, .13, .275)], .012, 'ink')
