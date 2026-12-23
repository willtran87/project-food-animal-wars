"""The Chili Gecko's gear: things that burn, things that hatch, and two racks to put them on."""
from parts import *
from models_counter import book, sachet
from models_critters import feather
from models_food import steam
from models_fused import chunk, frost
from models_galley import mould
from models_racks import corners, rails, tray
from models_shop import patch, tuning
from models_smithy import basket, embers, family
from kit import item as register
from parts import flame as tongue


def item(*ids):
    """Everything here glows a deeper orange than elsewhere, or so much fire would bleach the picture."""
    def deco(fn):
        def lit():
            with dyed(gAmber='gFlame', gRed='gEmber'):
                fn()
        register(*ids)(lit)
        return fn
    return deco


def flame(*a, **k):
    with dyed(gWhite='gHeart'):
        tongue(*a, **k)


# ------------------------------------------------------------------ shared
def hazard(x, y, z, w, h, n=4, rot=0):
    """A painted warning plate."""
    with at(x, y, z, rot=rot):
        box(0, 0, 0, w, h, .04, 'amber', bevel=.01)
        chevrons(0, 0, .022, w * .92, h * .8, n)
        for s in (-1, 1):
            ball(s * w * .46, 0, .02, .014, 'steel', sub=2)


def coals(x, y, z, rx, ry, n, r=.06, seed=1):
    """A bed of coals: dark lumps over a glow."""
    rnd = random.Random(seed)
    poly(rr(rx * 2, ry * 2, min(rx, ry) * .4), z - r * .5, .03, 'gRed', x=x, y=y, bevel=.005)
    for i in range(n):
        k = (i + .5) / n
        px, py = x + rx * .92 * (2 * k - 1), y + ry * rnd.uniform(-.6, .6)
        q = r * rnd.uniform(.75, 1.2)
        rock(px, py, z, (q * 1.15, q * .9, q * .7), 'ink', rot=rnd.uniform(0, 180), jitter=.2)
        if i % 3 == 0:
            ball(px + q * .3, py + q * .2, z + q * .55, (q * .34, q * .2, q * .1), 'gAmber', rot=rnd.uniform(0, 90), sub=2)


def chili(pts, r, m='pepper', z=None, stem=True, tip=.02):
    """A hot pepper: thick at the stalk, curling to a point."""
    p = [(*q, z) if len(q) == 2 else q for q in pts]
    fuse(m, (p, r, tip), (*p[0], (r * 1.12, r * 1.05, r)), voxel=max(.012, r * .2), smooth=4)
    a, b = Vector(p[0]), Vector(p[1])
    d = (a - b).normalized()
    if stem:
        s = Vector((-d.y, d.x, 0))
        ball(*(a + d * r * .8 + Vector((0, 0, r * .25))), (r * .8, r * .55, r * .6), 'leafD', rot=math.degrees(math.atan2(d.y, d.x)) + 90, sub=3)
        tube([a + d * r * .9 + Vector((0, 0, r * .3)), a + d * r * 1.9 + s * r * .3 + Vector((0, 0, r * .3)), a + d * r * 2.4 + s * r * 1.1 + Vector((0, 0, r * .2))], r * .24, 'leaf', r_end=r * .15)
    q = path(p, 6)
    tube([v + Vector((-r * .3, r * .3, r * .86 * (1 - .75 * i / len(q)))) for i, v in enumerate(q[2:int(len(q) * .55)])], r * .1, 'gWhite', r_end=r * .03)


def crackle(surface, inside, step=.2, r=.012, m='ink', seed=1, skip=.1):
    """A net of fine cracks laid over a surface."""
    rnd, pt, edges = random.Random(seed), {}, set()

    def corner(x, y):
        k = round(x / step * 2), round(y / step * 2)
        pt.setdefault(k, (x + rnd.uniform(-.32, .32) * step, y + rnd.uniform(-.32, .32) * step))
        return k
    for i in range(-9, 10):
        for j in range(-9, 10):
            cx, cy = step * 1.5 * i, step * math.sqrt(3) * (j + .5 * (i % 2))
            if abs(cx) > 1.6 or abs(cy) > 1.6:
                continue
            ks = [corner(cx + step * math.cos(math.radians(60 * k)), cy + step * math.sin(math.radians(60 * k))) for k in range(6)]
            edges |= {tuple(sorted(e)) for e in zip(ks, ks[1:] + ks[:1])}
    with merged():
        for a, b in sorted(edges):
            (ax, ay), (bx, by) = pt[a], pt[b]
            if not inside(ax, ay) or not inside(bx, by) or rnd.random() < skip:
                continue
            mx, my = (ax + bx) / 2 + rnd.uniform(-.12, .12) * step, (ay + by) / 2 + rnd.uniform(-.12, .12) * step
            tube([(x, y, surface(x, y)) for x, y in ((ax, ay), (mx, my), (bx, by))], r * rnd.uniform(.6, 1.2), m, smooth=False)


def sparks(pts, z=.4, m='gAmber', r=.02):
    for i, (x, y) in enumerate(pts):
        ball(x, y, z, r * (1 if i % 2 else .7), m, sub=2)


# ------------------------------------------------------------------ racks
@item('bbqpit')
def _():
    tray(3, 3, 'dark', 'ink', stud='copper')
    with merged():  # grate bars, low enough to stay out of the way
        for i in range(3):
            for j in range(3):
                for k in range(5):
                    tube([(-1.36 + i, -1.32 + j + k * .16, .05), (-.64 + i, -1.32 + j + k * .16, .05)], .014, 'gun', smooth=False)
    rails(3, 3, 'redD', .15, .1, .22, .075, .045)
    # a gutter of live coals in the middle of every side
    for a in range(4):
        with at(rot=a * 90):
            box(0, 1.42, .2, 1.26, .135, .05, 'ink', bevel=.015)
            box(0, 1.42, .226, 1.2, .1, .02, 'gRed', bevel=.004)
            rnd = random.Random(a + 2)
            for i in range(15):  # coals with the glow showing between them
                x = -.56 + i * .08
                rock(x, 1.42 + (.022 if i % 2 else -.022), .24, (.04, .03, .03), 'ink' if i % 3 else 'dark', rot=rnd.uniform(0, 180), jitter=.2)
                if i % 4 == 1:
                    poly(soft([(-.03, -.03), (.03, -.03), (.02, .02), (0, .05), (-.02, .01)], 3), .27, .015, 'gAmber', x=x + .04, y=1.42, bevel=.003)
            for x in (-.62, .62):
                box(x, 1.425, .225, .05, .14, .09, 'gun', bevel=.014)
            for x in (-.3, .3):
                box(x, 1.425, .275, .03, .13, .03, 'steel', bevel=.008)
            hazard(-.86, 1.425, .222, .32, .085, 5)
            rivets([(.76, 1.425), (.94, 1.425)], .235, .022, 'brass')
    corners(3, 3, 'gun', .36, .235, 'chrome')
    for sx in (-1, 1):  # a red cap over every corner
        for sy in (-1, 1):
            with at(sx * 1.36, sy * 1.36, .28, s=(-sx, -sy, 1)):
                poly([(-.11, -.11), (.09, -.11), (.02, .02), (-.11, .09)], 0, .05, 'red', bevel=.014)


@item('offertray')
def _():
    tray(2, 2, 'leatherD', 'ink', stud='brass')
    for i, (x, y) in enumerate(((-.5, .5), (.5, .5), (-.5, -.5), (.5, -.5))):  # what is left of earlier offerings
        with at(x, y, .046, rot=i * 90 + 20):
            tor(0, 0, 0, .24, .01, 'ink')
            tube([(.24 * math.cos(math.radians(t)), .24 * math.sin(math.radians(t)), 0) for t in (90, 210, 330, 90)], .008, 'ink', smooth=False)
        scatter(x, y, .05, .3, .3, 9, .012, 'ink')
    rails(2, 2, 'dark', .13, .1, .24, .065, .04)
    tube([(*p, .225) for p in rr(1.76, 1.76, .06)], .016, 'brass', closed=True, smooth=False)
    for a in range(4):
        with at(rot=a * 90):
            box(0, .935, .225, .62, .09, .04, 'copper', bevel=.012)
            for k in range(5):  # flames chased in brass
                x = -.22 + k * .11
                poly(soft([(-.035, -.03), (.035, -.03), (.03, .01), (0, .045 if k % 2 else .035), (-.03, .01)], 3), .25, .02, 'gAmber' if k == 2 else 'brass', x=x, y=.93, bevel=.004)
            embers([(-.78, .95), (-.66, .92), (-.55, .95), (-.4, .92)], .222, .012)
    for sx in (-1, 1):  # a small fire bowl at each corner
        for sy in (-1, 1):
            with at(sx * .9, sy * .9, .2):
                lathe([(.05, 0), (.09, .02), (.098, .09), (.075, .095), (.065, .06)], 'brass', axis='z', seg=28)
                ball(0, 0, .085, (.07, .07, .03), 'gRed', sub=3)
                flame(0, .015, .2, .1, core=True)


# ------------------------------------------------------------------ sparks
@item('spark')
def _():
    # the burner
    poly([(.3 * math.cos(math.tau * i / 6), -.26 + .16 * math.sin(math.tau * i / 6)) for i in range(6)], .1, .18, 'gun', bevel=.035)
    box(0, -.4, .14, .8, .1, .16, 'redD', bevel=.025)
    for s in (-1, 1):
        bolts([(s * .33, -.4)], .225, .035, 'chrome')
    hazard(0, -.4, .225, .3, .07, 4)
    lathe([(.17, 0), (.2, .03), (.2, .1), (.14, .13), (.14, .16)], 'brass', y=-.3, z=.22)
    for i in range(5):
        cyl(-.12 + i * .06, -.16, .36, .014, .04, 'ink', bevel=0)
    # the flame, with the igniter reaching into it
    flame(0, .11, .86, .24)
    tube([(.3, -.34, .24), (.4, -.12, .3), (.36, .08, .36), (.2, .12, .4)], .026, 'copper', r_end=.014)
    lathe([(.04, 0), (.05, .02), (.05, .16), (.035, .18)], 'white', x=.375, y=-.12, z=.3)
    poly(star_pts(.13, .028, 4), .5, .02, 'gWhite', x=.15, y=.15, rot=12, bevel=.004)
    poly(star_pts(.075, .018, 4), .515, .02, 'gWhite', x=.15, y=.15, rot=57, bevel=.003)
    tube([(-.3, -.34, .24), (-.42, -.2, .24), (-.4, .0, .2)], .03, 'copper', rib=(.2, .04))
    sparks([(-.3, .22), (-.38, .36), (.34, .33), (.4, .22), (-.18, .44), (.3, .44)], .42)


# ------------------------------------------------------------------ eggs in a warm cradle
EGG = [(.0, 0), (.3, .06), (.5, .3), (.53, .56), (.44, .92), (.24, 1.18), (.0, 1.26)]
E0, EZ = -.44, .26  # where the egg starts, and how deep it stands


def egg_z(x, y, lift=.0):
    p = path(EGG, 6)
    h = y - E0
    r = next((a.x + (b.x - a.x) * (h - a.y) / max(1e-4, b.y - a.y) for a, b in zip(p, p[1:]) if a.y <= h <= b.y), .01)
    return EZ + math.sqrt(max(.0004, r * r - x * x)) + lift


def in_egg(x, y, k=.9):
    p = path(EGG, 6)
    h = y - E0
    r = next((a.x + (b.x - a.x) * (h - a.y) / max(1e-4, b.y - a.y) for a, b in zip(p, p[1:]) if a.y <= h <= b.y), 0)
    return abs(x) < r * k


def cradle(glow='gAmber', veins='pepper'):
    """The Gecko's hatching stand: a heated foot and four clamps."""
    fuse(glow, (0, -.46, .22, (.42, .12, .2)), voxel=.03)
    out = [(-.74, -.93), (.74, -.93), (.86, -.8), (.8, -.6), (.52, -.5), (-.52, -.5), (-.8, -.6), (-.86, -.8)]
    poly(out, .14, .26, 'gun', bevel=.04)
    poly([(-.64, -.88), (.64, -.88), (.72, -.78), (.66, -.64), (-.66, -.64), (-.72, -.78)], .3, .12, 'redD', bevel=.03)
    seam([(-.58, -.85), (.58, -.85), (.64, -.77), (.6, -.67), (-.6, -.67), (-.64, -.77)], .362)
    hazard(0, -.76, .38, .46, .13, 5)
    for s in (-1, 1):
        for k in range(3):
            box(s * (.34 + k * .075), -.76, .366, .04, .11, .03, glow, bevel=.006)
        bolts([(s * .74, -.84), (s * .72, -.62)], .28, .035, 'chrome')
        box(s * .62, -.92, .12, .26, .08, .22, 'dark', bevel=.02)
        # clamps
        with at(0, 0, 0, s=(s, 1, 1)):
            poly([(.56, -.58), (.8, -.6), (.92, -.3), (.9, .06), (.76, .2), (.64, .14), (.72, -.02), (.7, -.26)], .4, .2, 'gun', bevel=.035)
            poly([(.74, -.46), (.85, -.3), (.84, .02), (.76, .1), (.74, -.06), (.75, -.26)], .5, .08, 'redD', bevel=.022)
            embers([(.79, -.36), (.8, -.2), (.785, -.04)], .545, .011, glow)
            cyl(.68, -.5, .46, .1, .2, 'steel', bevel=.025), bolts([(.68, -.5)], .575, .05, 'brass')
            tube([(.66, .12, .44), (.56, .16, .52)], .05, 'rubber', smooth=False)
            tube([(.62, -.42, .56), (.78, -.18, .58)], .03, 'chrome', smooth=False)
        chili([(s * .5, -.52), (s * .42, -.62), (s * .2, -.6), (s * .08, -.52)], .055, veins, .52, stem=False)


def shell_(m):
    lathe(EGG, m, y=E0, z=EZ, soft=True, seg=80)


def crack(pts, m, r=.026):
    p = [(x, y, egg_z(x, y)) for x, y in pts]
    tube(p, r * 1.6, 'ink', smooth=False, r_end=r * .5)
    tube([(x, y, z + r * .9) for x, y, z in p], r, m, smooth=False, r_end=r * .35)


@item('centuryegg')
def _():
    cradle('gGreen', 'plum')
    shell_('boneD')
    # husks and ash on its lower half, and a window broken out of the shell
    rnd = random.Random(8)
    fuse('leatherD', *[(x, y, egg_z(x, y, -.05), (.1, .09, .07)) for x, y in ((rnd.uniform(-.48, .48), rnd.uniform(-.4, .02)) for _ in range(70)) if in_egg(x, y, .93)], voxel=.026, amp=.05, freq=10)
    with merged():
        for _ in range(80):
            x, y = rnd.uniform(-.48, .48), rnd.uniform(-.4, .1)
            if in_egg(x, y, .92):
                with at(x, y, egg_z(x, y, .035), rot=rnd.uniform(0, 180)):
                    ball(0, 0, 0, (.04, .012, .01), 'suede', sub=2)
    hole = soft([(-.24, .2), (-.1, .1), (.1, .14), (.27, .1), (.26, .36), (.16, .56), (-.04, .6), (-.2, .46)], 4)
    fuse('oil', (.02, .33, .62, (.27, .26, .16)), voxel=.02)
    tube([(x, y, egg_z(x, y, .0)) for x, y in hole], .034, 'bone', closed=True, smooth=False)
    ball(.03, .3, .72, (.13, .12, .07), 'gGreen'), ball(.03, .3, .745, (.07, .065, .05), 'ink')
    for a in range(0, 360, 60):  # the pine branch pattern that grows in them
        with at(.03, .3, .775, rot=a + 15):
            tube([(0, .1, 0), (0, .23, -.02)], .008, 'gAmber', smooth=False, r_end=.004)
            for s in (-1, 1):
                tube([(0, .15, 0), (s * .035, .2, -.01)], .006, 'gAmber', smooth=False, r_end=.003)
    for pts in ([(-.24, .22), (-.34, .14), (-.36, .02), (-.44, -.04)], [(.27, .12), (.36, .04), (.34, -.08)], [(.16, .56), (.2, .66), (.14, .74)]):
        crack(pts, 'gGreen', .018)
    for x, s in ((-.62, 1.2), (.6, 1.4), (.36, 1.0)):
        steam(x, .42, .4, s, 'lime')


@item('teaegg')
def _():
    cradle('gAmber', 'jam')
    shell_('cookie')
    fuse('crust', *[(x, y, egg_z(x, y, -.055), (.13, .11, .07)) for x, y in ((-.26, .4), (-.12, .52), (.24, .0), (.3, -.14), (-.2, -.2), (.1, .3), (.02, .66))], voxel=.024)
    crackle(lambda x, y: egg_z(x, y, .002), in_egg, .15, .017, 'crustD', 5, .04)
    crack([(-.12, .74), (-.04, .6), (-.12, .46), (.02, .34), (-.02, .2), (.12, .1)], 'gAmber', .026)
    crack([(.02, .34), (.16, .4), (.24, .34)], 'gAmber', .02)
    # star anise on its brow, and the tag of the bag it was steeped with
    for i in range(8):
        with at(.2, .52, .68, rot=i * 45 + 10):
            fuse('woodD', (0, .1, 0, (.035, .075, .03)), voxel=.01), ball(0, .1, .025, (.014, .03, .012), 'copper', sub=2)
    ball(.2, .52, .7, .03, 'wood')
    tube([(-.3, .7, .44), (-.5, .62, .5), (-.6, .42, .52), (-.58, .3, .54)], .012, 'cloth')
    with at(-.6, .18, .56, rot=8):
        poly([(-.11, -.13), (.11, -.13), (.11, .08), (.05, .14), (-.05, .14), (-.11, .08)], 0, .025, 'pCream', bevel=.006)
        veg(0, -.02, .022, .5, 24)
    for x, s in ((.52, 1.5), (.66, 1.0)):
        steam(x, .4, .4, s)


@item('brineegg')
def _():
    cradle('gCyan', 'salmon')
    shell_('snow')
    fuse('tealD', *[(x, y, egg_z(x, y, -.055), (.1, .09, .07)) for x, y in ((-.28, .34), (-.14, .14), (.28, .28), (.14, -.12), (-.3, -.14), (.06, .58), (.36, -.02), (-.02, -.26))], voxel=.024, amp=.02, freq=8)
    crack([(-.4, .16), (-.24, .22), (-.16, .1), (.0, .2), (.1, .08), (.26, .16), (.36, .06)], 'gCyan', .026)
    crack([(.0, .2), (.04, .36), (-.06, .46)], 'gCyan', .02), crack([(.1, .08), (.06, -.08)], 'gCyan', .018)
    for x, y, r, k, l in ((-.2, .72, .3, 1, 26), (.04, .78, .34, 2, 0), (.24, .68, .26, 4, -30)):  # a cap of salt
        chunk(x, y - .06, .42, r * .7, k, 'ice', 4, l)
    fuse('snow', *[(x, y, .56 - abs(x) * .3, (.12, .08, .08)) for x, y in ((-.26, .62), (-.12, .7), (.02, .72), (.16, .68), (.28, .6))], voxel=.022, amp=.03, freq=10)
    frost([(-.7, -.5), (-.4, -.46), (-.1, -.49), (.2, -.46), (.7, -.5)], .56, .05)
    drips(0, -.6, .44, 1.0, [(-.36, .1), (.0, .14), (.3, .09)], 'gCyan', .03)
    for x, y, r in ((-.6, .5, .05), (.62, .44, .06), (.5, .66, .035), (-.5, .72, .03)):
        ball(x, y, .3, r, 'gCyan', sub=3), shine(x - r * .3, y + r * .3, .3 + r * .9, r * .3, r * .2)


# ------------------------------------------------------------------ what hatches
@item('centurycock')
def _():
    with dyed(mochi='oil', pepper='lime', syrup='skinG', redD='leafD', plum='jam', leaf='plum', leafD='ink', butter='bone'):
        REG['cockatrice']()
    # amber jelly shines through, and pine branches grow on it
    for x, y, r in ((.06, -.26, .1), (.2, -.2, .06), (-.06, -.36, .055)):
        ball(x, y, .5, (r, r * .9, .03), 'gGreen')
    for x, y, a, s in ((.12, -.12, 30, .8), (-.02, -.3, -40, .7), (.24, -.34, 80, .6)):
        with at(x, y, .52, rot=a, s=s):
            tube([(0, -.1, 0), (0, .12, 0)], .009, 'gAmber', smooth=False, r_end=.004)
            for t in (-.04, .03):
                for k in (-1, 1):
                    tube([(0, t, 0), (k * .06, t + .05, 0)], .007, 'gAmber', smooth=False, r_end=.003)
    for x, s in ((-.62, 1.4), (.64, 1.6), (.4, 1.1)):
        steam(x, .5, .3, s, 'lime')
    mould(.3, -.44, .46, .09, 3, 'lime')


@item('teacock')
def _():
    with dyed(mochi='cookie', pepper='leaf', syrup='crust', redD='leafD', plum='crustD', leaf='wood', leafD='crustD'):
        REG['cockatrice']()
    crackle(lambda x, y: .24 + math.sqrt(max(.001, 1 - (x / .44) ** 2 - ((y + .16) / .42) ** 2)) * .285, lambda x, y: (x / .4) ** 2 + ((y + .2) / .33) ** 2 < 1 and x > -.1, .11, .012, 'crustD', 3, .05)
    # a pot lid for a hat, and a tag on its neck
    with at(-.3, .82, .5, rot=14):
        lathe([(.24, 0), (.25, .03), (.19, .1), (.07, .14), (.04, .15)], 'copper'), ball(0, .18, 0, .045, 'brass'), tor(0, .02, 0, .25, .02, 'brass', axis='y')
    tube([(-.18, .2, .62), (-.06, .04, .66), (-.1, -.14, .66)], .011, 'cloth')
    with at(-.1, -.24, .66, rot=-10):
        poly([(-.1, -.12), (.1, -.12), (.1, .07), (.045, .13), (-.045, .13), (-.1, .07)], 0, .025, 'pCream', bevel=.006), veg(0, -.02, .022, .46, 20)
    for x, s in ((.42, 1.6), (.62, 1.2)):
        steam(x, .56, .3, s)


@item('brinecock')
def _():
    with dyed(mochi='snow', pepper='salmon', syrup='berryL', redD='teal', plum='tealD', leaf='nori', leafD='gCyan'):
        REG['cockatrice']()
    for x, y, r, k, l in ((.1, -.02, .22, 1, 10), (.26, -.12, .2, 3, -30), (-.22, .74, .2, 2, 10)):  # salt on its back and brow
        chunk(x, y, .5, r, k, 'ice', 4, l)
    frost([(-.02, -.02), (.14, -.04), (.3, -.16)], .52, .05)
    for i in range(6):  # a necklace of roe
        a = math.radians(200 + i * 26)
        ball(-.26 + .24 * math.cos(a), .16 + .13 * math.sin(a), .64, .036, 'roe')
    drips(.04, -.4, .46, .4, [(-.14, .08), (.04, .12), (.16, .07)], 'gCyan', .024)
    for x, y, r in ((-.78, .7, .05), (.62, .62, .06), (.46, .76, .035), (-.8, -.3, .04)):
        ball(x, y, .3, r, 'gCyan', sub=3)


@item('charcoalcock')
def _():
    # a tail like a bed of coals fanned to a blaze
    for i, a in enumerate((-116, -100, -84, -68, -52, -36)):
        with at(.32, -.14, .04 + .03 * (i % 2), rot=a):
            feather(1.14, .15, 'pepper' if i % 2 else 'syrup', 'gAmber')
            tube([(0, .1, .04), (.02, .5, .045), (0, .95, .04)], .026, 'gRed', r_end=.008)
            rock(0, .32, .06, (.09, .12, .05), 'ink', jitter=.2), rock(.02, .56, .06, (.07, .09, .04), 'ink', jitter=.2)
            flame(0, 1.02, .34, .06)
    with at(-.46, 0, .06, s=1.02):
        with dyed(mochi='ink', pepper='pepper', syrup='copper', redD='dark', plum='redD', leaf='dark', leafD='gRed', butter='brass'):
            REG['cockatrice']()
        rnd = random.Random(6)
        for i in range(24):  # its skin is charcoal, split over the fire
            a, k = i * 2.4, math.sqrt((i + .5) / 24)
            x, y = .06 + .34 * k * math.cos(a), -.2 + .31 * k * math.sin(a)
            rock(x, y, .5 - .16 * k * k, (.075, .065, .045), 'ink' if i % 3 else 'dark', rot=rnd.uniform(0, 90), jitter=.24)
        for pts in ([(-.12, -.1), (.02, -.2), (.0, -.32), (.12, -.42)], [(.02, -.2), (.18, -.16), (.3, -.24)], [(.18, -.16), (.2, -.02)], [(-.24, -.24), (-.1, -.34), (-.12, -.46)]):
            embers(pts, .535, .02)
        eye(-.34, .45, .54, .085, 'gRed', 'gAmber', (-.4, 0))
        for x, y, s, a in ((-.42, .76, .34, 14), (-.24, .84, .42, 0), (-.06, .72, .32, -16)):  # a comb of fire
            flame(x, y, s, .44, a)
    sparks([(-1.3, .72), (-1.12, .86), (.2, .8), (1.3, .74), (1.36, -.7), (.94, -.84)], .3, 'gAmber', .026)


def rotisserie(rage):
    """A roast bird in red armour, wings spread. rage: it has come back angry."""
    hide, tips = ('roast', 'steel') if not rage else ('pepper', 'gAmber')
    # the spit it turned on
    tube([(-1.42, -.2, .1), (1.42, -.2, .1)], .035, 'chrome', smooth=False)
    for s in (-1, 1):
        for y in (-.27, -.13):
            tube([(s * .56, -.2, .12), (s * .52, y, .14), (s * .3, y, .16)], .022, 'chrome')
        cyl(s * .58, -.2, .12, .06, .1, 'brass', axis='x', bevel=.012)
    tube([(1.38, -.2, .12), (1.38, -.48, .14), (1.2, -.52, .16)], .032, 'gun'), cyl(1.12, -.53, .16, .055, .2, 'wood', axis='x', bevel=.02)
    ball(-1.4, -.2, .11, .055, 'brass')
    # tail
    for i, (x, y1, w) in enumerate(((-.42, -.86, .1), (.42, -.84, .1), (-.2, -.93, .12), (.2, -.93, .12), (0, -.95, .13))):
        fuse(hide, ([(x * .2, -.36, .2 + .02 * i), (x * .7, -.62, .24 + .02 * i), (x * 1.15, y1, .18 + .02 * i)], w * .72, w * .34), voxel=.024, amp=.02, freq=9)
        tube([(x * .2, -.42, .29 + .02 * i), (x * .7, -.62, .33 + .02 * i), (x * 1.1, y1 + .1, .25 + .02 * i)], .016, 'gRed' if rage else 'crumb', r_end=.006)
    for s in (-1, 1):
        chili([(s * .12, -.38), (s * .4, -.5), (s * .62, -.72), (s * .56, -.9)], .055, 'pepper', .26, stem=False)
    for s in (-1, 1):
        with at(0, 0, 0, s=(s, 1, 1)):
            # wing: blades outside, roast feathers inside
            pin = [(.36, .3, -172), (.52, .4, -166), (.68, .48, -158), (.84, .54, -148), (.98, .57, -136), (1.1, .57, -122), (1.18, .55, -106), (1.24, .52, -90)]
            for i, (x, y, a) in enumerate(pin):
                L = (.62, .72, .8, .82, .74, .6, .46, .34)[i]
                with at(x, y, .1 + .012 * i, rot=a):
                    ground([(-.05, .05), (-.075, L * .55), (-.02, L)], [(.06, .05), (.085, L * .5), (.03, L + .02)], 0, .035, 'gun' if i % 2 else 'steel', 'chrome')
                    if rage:
                        flame(0, L - .02, .3, .02, core=i % 2 == 0)
                    else:
                        tube([(.0, L * .6, .04), (.01, L * .94, .035)], .014, 'gRed', r_end=.005)
            for i, (x, y, a) in enumerate(pin[:7]):
                L = (.4, .48, .52, .52, .46, .38, .3)[i]
                with at(x, y, .22 + .015 * i, rot=a + 4):
                    fuse(hide, (0, L * .62, 0, (.085, L * .4, .065)), ([(0, .02, 0), (0, L * .4, 0)], .035, .06), voxel=.022, amp=.018, freq=10)
                    shine(-.03, L * .72, .06, .014, .07, 0)
                    if rage:
                        embers([(0, L * .3), (.015, L * .6), (-.01, L * .9)], .062, .01)
            # arm: strut, joints, armour
            tube([(.16, .14, .3), (.52, .46, .36), (1.0, .64, .36), (1.34, .56, .3)], .05, 'gun')
            tube([(.2, .06, .34), (.5, .34, .4), (.94, .54, .4)], .024, 'copper')
            for x, y, r in ((.24, .2, .1), (.62, .52, .085), (1.04, .64, .07)):
                cyl(x, y, .42, r, .1, 'dark', bevel=.02), bolts([(x, y)], .48, r * .55, 'brass')
            for x, y, a, w in ((.42, .4, 40, .3), (.83, .6, 18, .34), (1.2, .62, -16, .24)):
                poly([(-w / 2, -.05), (w / 2, -.04), (w * .42, .075), (-w * .38, .085)], .42, .07, 'red' if rage else 'redD', x=x, y=y, rot=a, bevel=.02)
                tube([(x - w * .3 * math.cos(math.radians(a)), y - w * .3 * math.sin(math.radians(a)), .465), (x + w * .3 * math.cos(math.radians(a)), y + w * .3 * math.sin(math.radians(a)), .465)], .009, 'gAmber', smooth=False)
            cone(1.4, .6, .32, .05, .2, 'steel', rot=-58, seg=8)
            chili([(.3, .1), (.42, -.02), (.4, -.18)], .045, 'pepper', .36, stem=False)
    # body
    fuse(hide, (0, -.1, .28, (.25, .34, .24)), (0, -.36, .24, (.15, .14, .14)), voxel=.026, amp=.025, freq=8)
    plate([(-.24, .3), (0, .38), (.24, .3), (.2, -.02), (0, -.3), (-.2, -.02)], .52, .09, 'red' if rage else 'redD', y=-.04, bevel=.025, lip=.8)
    lens(0, .06, .62, .085, 'gRed' if rage else 'gAmber', 'brass', 6)
    for i in range(3):
        box(0, -.12 - i * .055, .59, .13 - i * .035, .026, .02, 'gAmber', bevel=.004)
    for s in (-1, 1):
        rivets([(s * .15, .2), (s * .13, -.04)], .59, .02, 'chrome')
        tube([(s * .08, -.4, .3), (s * .1, -.54, .34)], .034, 'brass')  # feet
        for k in (-28, 0, 28):
            with at(s * .1, -.54, .35, rot=180 + k):
                tube([(0, 0, 0), (0, .07, .015), (0, .13, -.02)], .022, 'steel', r_end=.007)
    # head
    tube([(0, .24, .44), (0, .42, .46)], .085, 'rubber', rib=(.12, .05))
    fuse('red' if rage else 'redD', (0, .52, .46, (.13, .12, .12)), (0, .6, .44, (.09, .09, .09)), voxel=.018)
    poly([(-.1, .0), (.1, .0), (.08, .07), (-.08, .07)], .57, .03, 'ink', y=.51, bevel=.008)
    for s in (-1, 1):
        box(s * .05, .55, .59, .065, .022, .02, 'gAmber', rot=s * 16, bevel=.004)
    cone(0, .43, .58, .055, .17, 'brass', rot=180, seg=14)
    for x, y1, r in ((-.11, .84, .04), (0, .93, .048), (.11, .84, .04)):  # a comb of peppers
        chili([(x * .6, .62), (x * 1.1, .74), (x * 1.5, y1)], r, 'pepper', .44, stem=False)
    if rage:
        for x, y, s, a in ((-.3, .74, .42, 24), (.3, .74, .42, -24), (0, .84, .3, 0)):
            flame(x, y, s, .2, a)
        for x, y in ((-1.36, .84), (1.36, .82), (-1.3, -.72), (1.0, -.84), (-.94, -.86), (.8, .86), (-.78, .86)):
            ball(x, y, .3, .026, 'gAmber', sub=2)
    for s in (-1, 1):  # what is left of the fire below it
        for i in range(9):
            a, k = i * 2.4, math.sqrt((i + .5) / 9)
            rock(s * 1.02 + .3 * k * math.cos(a), -.82 + .09 * k * math.sin(a), .1, (.085, .07, .06), 'ink' if i % 3 else 'dark', rot=i * 40, jitter=.22)
        ball(s * 1.02, -.84, .09, (.3, .09, .05), 'gRed')
        for x, y, q, a in ((.86, -.66, .3, 8), (1.06, -.62, .4, 0), (1.25, -.7, .26, -8)):
            flame(s * x, y, q * (1.12 if rage else 1), .12, -s * a)


@item('rotisserie')
def _():
    rotisserie(False)


@item('ragingrotisserie')
def _():
    rotisserie(True)


@item('rocketcrab')
def _():
    with dyed(olive='red', pCream='pButter', pRed='pRedD', red='dark', salmon='pepper', flesh='gFlame'):
        REG['hermit']()
    with at(.3, .06, .24, rot=-78):  # the flask has been turned into a rocket
        lathe([(.24, .3), (.2, .36), (.16, .4), (.26, .52), (.24, .53), (.13, .42)], 'gun')
        tor(0, .36, 0, .2, .03, 'brass', axis='y')
        for a, z in ((-1, 0), (1, 0), (0, .3)):
            if a:
                poly([(a * .27, .32), (a * .27, .02), (a * .43, .22), (a * .44, .46)][::a], z, .05, 'dark', bevel=.015)
            else:
                box(0, .2, .32, .045, .34, .16, 'dark', bevel=.015)
        for k, (r, L, m) in enumerate(((.2, .44, 'gRed'), (.14, .36, 'gAmber'), (.075, .24, 'gWhite'))):
            cone(0, .5 + L / 2, .04 + k * .06, r, L, m, seg=20)
        embers([(-.12, -.42), (-.06, -.3), (-.14, -.2)], .29, .011)
    hazard(.36, .1, .56, .2, .1, 4, 12)
    sparks([(.9, .32), (.96, -.2), (.84, -.32), (.97, .12)], .3, 'gAmber', .02)


# ------------------------------------------------------------------ dumplings
def chiliface():
    """The Chili Dumpling itself, without its surroundings."""
    bun('peach', pleats=False, eyes='ink', blush='pepper', drip='pepper')
    for i in range(12):  # pleats, gathered round a pepper
        a = math.tau * i / 12
        with at(0, .5, .34):
            tube([(.06 * math.cos(a + .7), .07 * math.sin(a + .7), .12), (.24 * math.cos(a + .25), .2 * math.sin(a + .25), .1), (.44 * math.cos(a), .36 * math.sin(a) - .08, -.04)], .07, 'peach', r_end=.055)
    for s in (-1, 1):  # brows
        tube([(s * .12, .06, .49), (s * .26, .1, .5), (s * .4, .18, .44)], .036, 'jam', r_end=.02)


@item('chililing')
def _():
    chiliface()
    chili([(.02, .56), (-.06, .7), (.06, .84), (.26, .88)], .11, 'pepper', .5, stem=False, tip=.03)
    tube([(-.2, .5, .44), (-.02, .44, .54), (.18, .52, .46)], .05, 'leafD', r_end=.03)
    for x, y, a in ((-.24, .52, 60), (.22, .5, -70)):
        veg(x, y, .48, .8, a)
    tube([(-.1, -.36, .5), (0, -.4, .52), (.1, -.36, .5)], .03, 'jam')  # it breathes a little fire
    flame(.02, -.52, .34, .5, 180)
    rnd = random.Random(3)
    for i in range(34):  # flakes and seeds
        a, k = rnd.uniform(0, math.tau), math.sqrt(rnd.random())
        x, y = .72 * k * math.cos(a), -.1 + .5 * k * math.sin(a)
        if abs(x) < .45 and -.45 < y < .1:
            continue
        with at(x, y, .16 + .3 * math.sqrt(max(.02, 1 - (x / .84) ** 2 - ((y + .1) / .68) ** 2)), rot=rnd.uniform(0, 180)):
            poly([(-.035, -.02), (.03, -.025), (.04, .015), (-.02, .025)], 0, .012, 'pepper' if i % 3 else 'butter', bevel=.003)
    for x, y, s, a in ((-.82, .46, .36, 10), (.84, .4, .4, -10)):
        flame(x, y, s, .2, a)
    sparks([(-.7, .74), (.66, .78), (-.9, .1), (.92, .02)], .36, 'gAmber', .026)


@item('firecracker')
def _():
    with dyed(leafD='redD', lime='brass'):
        basket('red', 'brass', 'crustD')
    for i in range(22):  # a string of crackers round the rim
        a = math.tau * i / 22
        with at(.89 * math.cos(a), .89 * math.sin(a), .33, rot=math.degrees(a) + (18 if i % 2 else -18) + 90):
            cyl(0, 0, 0, .05, .2, 'pepper', axis='y', bevel=.01, seg=20)
            for y in (-.08, .08):
                cyl(0, y, 0, .052, .022, 'brass', axis='y', bevel=.004, seg=20)
            tube([(0, .1, 0), (.02, .14, .02)], .008, 'cloth')
        if i % 5 == 0:
            poly(star_pts(.09, .02, 4), .44, .015, 'gWhite', x=.94 * math.cos(a + .14), y=.94 * math.sin(a + .14), rot=i * 20, bevel=.003)
            ball(.94 * math.cos(a + .14), .94 * math.sin(a + .14), .43, .035, 'gAmber')
    family(lambda: (chiliface(), chili([(.02, .56), (-.06, .7), (.06, .84), (.26, .88)], .11, 'pepper', .5, stem=False, tip=.03)))
    # one rocket in the middle, already lit
    cyl(0, 0, .44, .13, .16, 'pepper', bevel=.02), tor(0, 0, .5, .13, .022, 'brass')
    poly(star_pts(.24, .06, 8), .56, .03, 'gAmber', bevel=.006), poly(star_pts(.13, .045, 8), .59, .03, 'gWhite', rot=22, bevel=.005)
    for i in range(10):
        a = i * 2.4
        ball((.22 + .03 * i) * math.cos(a), (.22 + .03 * i) * math.sin(a), .6, .018, 'gAmber', sub=2)


# ------------------------------------------------------------------ gadgets
@item('embereye')
def _():
    lump(0, 0, .12, (.42, .4, .18), 'ink', .12, 2.2, ridge=.3)
    for i in range(7):  # it glows out of every crack
        a = math.tau * i / 7 + .2
        c, s = math.cos(a), math.sin(a)
        embers([(.27 * c, .27 * s), (.34 * math.cos(a + .1), .34 * math.sin(a + .1)), (.41 * math.cos(a - .04), .41 * math.sin(a - .04))], .27 - .02 * (i % 2), .014)
    for i in range(6):  # iron claws hold it
        with at(rot=i * 60 + 30):
            poly([(-.075, .44), (.075, .44), (.045, .28), (0, .2), (-.045, .28)], .3, .08, 'redD' if i % 2 else 'gun', bevel=.02)
            rivets([(0, .38)], .345, .02, 'brass')
    tor(0, 0, .3, .225, .04, 'dark')
    ball(0, 0, .28, (.21, .21, .15), 'gAmber')
    with merged():
        for i in range(26):  # iris
            a = math.tau * i / 26
            t = lambda r: .28 + .15 * math.sqrt(max(0, 1 - (r / .21) ** 2)) + .004
            tube([(.075 * math.cos(a), .075 * math.sin(a), t(.075)), (.18 * math.cos(a + .06), .18 * math.sin(a + .06), t(.18))], .007, 'pepper', smooth=False, r_end=.003)
    ball(0, 0, .4, (.032, .135, .045), 'ink')
    shine(-.07, .08, .435, .035, .022, 35)
    sparks([(-.42, .3), (.43, .26), (.36, -.38), (-.38, -.36)], .3, 'gRed', .018)


@item('bookcold')
def _():
    book('navy', 'gCyan', 'chrome', ribbon='pepper')
    # a plate of cold cuts, fanned out
    cyl(.04, -.1, .37, .33, .03, 'white', bevel=.01, seg=64), tor(.04, -.1, .39, .31, .012, 'steel')
    for i in range(9):
        a = math.radians(210 - i * 30)
        x, y = .04 + .19 * math.cos(a), -.1 + .19 * math.sin(a)
        with at(x, y, .41 + .008 * i, rot=math.degrees(a), rx=-8):
            if i % 3 == 1:
                poly(soft([(-.12, -.09), (.1, -.1), (.13, .04), (0, .1), (-.13, .06)], 3), 0, .018, 'fleshL', bevel=.005)
                tube([(-.12, -.08, .012), (.1, -.095, .012), (.125, .03, .012)], .012, 'fat')
            else:
                cyl(0, 0, 0, .11, .018, 'meat', bevel=.005, seg=32), tor(0, 0, 0, .11, .009, 'fat')
                for k in range(6):
                    ball(.06 * math.sqrt(k / 6) * 1.2 * math.cos(k * 2.4), .06 * math.sqrt(k / 6) * 1.2 * math.sin(k * 2.4), .01, (.013, .011, .005), 'fat', sub=2)
    fuse('pepper', (.02, -.1, .48, (.06, .055, .05)), voxel=.012), veg(.1, -.06, .5, .42, -60), veg(-.05, -.05, .5, .4, 40)
    text(.05, .62, .37, 'COLD', .2, 'gCyan')
    text(.05, -.66, .37, 'CUTS', .16, 'gCyan')
    frost([(-.3, .86), (-.06, .82), (.2, .86), (.42, .8)], .35, .05), frost([(-.34, -.86), (0, -.84), (.36, -.87)], .35, .042)
    for x, y, r, k, l in ((-.28, .4, .2, 1, 30), (.36, .36, .2, 3, -24), (.34, -.5, .17, 5, -40)):
        chunk(x, y, .36, r, k, 'ice', 4, l)


@item('sachetchips')
def _():
    sachet('red', 'chrome')
    # a window full of ice, and some of it already out
    hole = soft([(-.29, -.02), (-.24, .22), (0, .3), (.24, .22), (.29, -.02), (.22, -.3), (0, -.36), (-.22, -.3)], 4)
    poly(hole, .27, .05, 'tealD', bevel=.01)
    tube([(x, y, .3) for x, y in hole], .032, 'chrome', closed=True, smooth=False)
    rnd = random.Random(12)
    for i in range(17):
        a, k = i * 2.4, math.sqrt((i + .5) / 17)
        with at(.21 * k * math.cos(a), -.03 + .25 * k * math.sin(a), .33 + .05 * (1 - k), rot=rnd.uniform(0, 90), rx=rnd.uniform(-30, 30), ry=rnd.uniform(-30, 30)):
            box(0, 0, 0, .1, .08, .07, 'ice', bevel=.014)
    text(0, .5, .245, 'ICE', .22, 'pCream', 0), text(0, -.56, .272, 'CHIPS', .16, 'pCream')
    frost([(-.32, .72), (-.1, .69), (.14, .72), (.34, .68)], .18, .045)
    for x, y, a in ((-.32, -.42, 20), (.33, .36, 50), (.3, -.44, 70)):
        with at(x, y, .28, rot=a, rx=20):
            box(0, 0, 0, .1, .075, .06, 'ice', bevel=.013)


# ------------------------------------------------------------------ frame cores
@item('smokebanner')
def _():
    # a war flag that smokes: pole across the top, cloth in folds
    tube([(-.95, .36, .3), (.95, .36, .3)], .045, 'gun', smooth=False)
    for s in (-1, 1):
        cone(s * .96, .36, .3, .07, .0 + .16, 'brass', rot=-s * 90, seg=16), cyl(s * .84, .36, .3, .075, .06, 'brass', axis='x', bevel=.015)
        tube([(s * .8, .36, .34), (s * .86, .0, .3), (s * .82, -.24, .28)], .014, 'cloth')
        ball(s * .82, -.28, .28, (.035, .06, .035), 'brass')
    n = 40
    for sheet, m, z0, w, low in ((0, 'pRedD', .16, .76, -.4), (1, 'pRed', .2, .6, -.3)):
        top = [(-w + 2 * w * i / n, .36) for i in range(n + 1)]
        ragged = [(w - 2 * w * i / n, low + .06 * math.sin(i * 1.9 + sheet) - .06 * (i % 5 == 2) + .16 * abs(i / n - .5)) for i in range(n + 1)]
        ob = poly(top + ragged, z0, .035, m, bevel=.008)
        for v in ob.data.vertices:  # folds
            v.co.z += .035 * math.sin(v.co.x * 11 + sheet)
    for i in range(7):
        x = -.6 + i * .2
        box(x, .37, .33, .07, .13, .06, 'leatherD', bevel=.015), rivets([(x, .37)], .362, .015, 'brass')
    # the badge: a pepper on fire
    cyl(0, .02, .29, .25, .05, 'ink', bevel=.015), tor(0, .02, .315, .25, .024, 'brass')
    flame(.0, .05, .5, .32, core=False)
    chili([(-.08, .13), (-.1, .0), (.0, -.1), (.13, -.12)], .06, 'pepper', .44)
    for s in (-1, 1):
        for k in range(2):
            poly([(-.07, .05), (0, 0), (.07, .05), (.07, .0), (0, -.05), (-.07, 0)], .27, .02, 'pButter', x=s * .43, y=.12 - k * .1, bevel=.004)
    # smoke that keeps rising off the hem
    for x, y, r in ((-.72, -.34, .12), (-.86, -.2, .09), (-.5, -.42, .085), (.7, -.36, .13), (.87, -.22, .09), (.46, -.42, .08), (0, -.44, .06)):
        fuse('smoke', (x, y, .2, (r, r * .8, r * .7)), (x + r * .7, y + r * .3, .19, (r * .6, r * .55, r * .5)), (x - r * .6, y + r * .4, .2, (r * .55, r * .5, r * .5)), (x + r * .1, y + r * .7, .18, (r * .6, r * .55, r * .5)), voxel=.016, smooth=8)
        tube([(x + r * .2 + r * .62 * (1 - i / 14) * math.cos(i * .62), y + r * .15 + r * .5 * (1 - i / 14) * math.sin(i * .62), .2 + r * .72) for i in range(13)], r * .1, 'white', r_end=r * .03)
    for x in (-.62, -.3, .28, .6):
        embers([(x, -.24), (x + .05, -.3), (x + .02, -.36)], .24, .012)


@item('pilotlight')
def _():
    # valve block
    poly(rr(.84, .5, .08), .14, .26, 'gun', y=-.7, bevel=.04)
    poly(rr(.66, .34, .05), .28, .08, 'redD', y=-.7, bevel=.025)
    bolts([(sx * .35, -.7 + sy * .18) for sx in (-1, 1) for sy in (-1, 1)], .285, .034, 'chrome')
    valve(-.15, -.7, .38, .12, 'amber'), gauge(.17, -.7, .33, .1, 'brass', a=110)
    # burner under a glass chimney
    lathe([(.3, 0), (.34, .03), (.34, .1), (.22, .16), (.2, .22), (.28, .26), (.28, .3)], 'brass', y=-.48, z=.24)
    for i in range(6):
        cyl(-.17 + i * .068, -.4, .24 + math.sqrt(max(.01, .1156 - (-.17 + i * .068) ** 2)), .018, .02, 'ink', bevel=0)
    lathe([(.29, 0), (.33, .16), (.33, .5), (.27, .72), (.2, .82)], 'glassD', y=-.19, z=.2, arc=(0, 180))
    flame(0, .05, 1.0, .28), flame(-.13, -.08, .5, .32, 10), flame(.14, -.08, .46, .32, -10)
    lathe([(.29, 0), (.33, .16), (.33, .5), (.27, .72), (.2, .82)], 'glass', y=-.19, z=.24)
    # cage, hood and a ring to hang it from
    for x in (-.36, .36):
        tube([(x, -.2, .28), (x * 1.06, .2, .3), (x * .9, .52, .28), (x * .5, .68, .26)], .026, 'gun')
    for x in (-.15, .15):
        tube([(x, -.2, .58), (x * 1.05, .2, .6), (x * .85, .52, .54), (x * .5, .68, .44)], .022, 'gun')
    for y, r in ((-.19, .33), (.18, .37)):
        tor(0, y, .24, r, .022, 'brass', axis='y')
    lathe([(.36, 0), (.38, .03), (.3, .1), (.16, .17), (.13, .22), (.15, .24), (.1, .27)], 'redD', y=.56, z=.24)
    for i in range(5):
        box(-.2 + i * .1, .64, .24 + math.sqrt(max(.01, .1 - (-.2 + i * .1) ** 2)), .03, .06, .02, 'gAmber', bevel=.004)
    tor(0, .9, .24, .075, .024, 'steel')
    tube([(-.36, -.62, .3), (-.44, -.36, .3), (-.34, -.24, .34)], .03, 'copper', rib=(.2, .04))
    tube([(.36, -.62, .3), (.44, -.36, .3), (.34, -.24, .34)], .03, 'copper', rib=(.2, .04))


@item('cocknest')
def _():
    lump(0, -.02, .08, (.9, .88, .14), 'ink', .06, 4)
    cyl(0, 0, .14, .6, .06, 'gRed', bevel=.01)
    rnd = random.Random(9)
    for i in range(44):  # it is lined with coals
        a, k = i * 2.4, .6 * math.sqrt((i + .5) / 44)
        rock(k * math.cos(a), k * math.sin(a), .19, (.08, .07, .05), 'ink' if i % 4 else 'dark', rot=rnd.uniform(0, 180), jitter=.24)
    for i in range(46):  # woven of wire, rebar and pepper stalks
        a, r = i * 2.39, .64 + .14 * math.sin(i * 1.7)
        b = a + rnd.uniform(.8, 1.3)
        m = ('copper', 'gun', 'woodD', 'leafD', 'rust')[i % 5]
        c = (a + b) / 2
        tube([(r * math.cos(a), r * math.sin(a), .18 + .05 * (i % 3)), (.82 * math.cos(c), .82 * math.sin(c), .28 + .05 * (i % 3)), (r * math.cos(b), r * math.sin(b), .2 + .06 * (i % 2))], .04 if m != 'leafD' else .03, m, r_end=.018)
    for x, y, r, a, m, s in ((-.34, -.14, .27, 24, 'boneD', 'gGreen'), (.36, -.12, .27, -22, 'cookie', 'gAmber'), (.02, -.4, .24, 80, 'snow', 'gCyan')):  # one of each kind
        with at(x, y, .32, rot=a):
            fuse(m, (0, 0, 0, (r * .8, r, r * .78)), (0, r * .3, 0, (r * .62, r * .82, r * .62)), voxel=.02)
            tube([(-.1, .02, r * .77), (-.03, .08, r * .82), (.02, -.02, r * .82), (.09, .05, r * .76)], .018, s, smooth=False, r_end=.008)
            shine(-r * .3, r * .5, r * .72, r * .13, r * .08, 30)
    # the first one is out
    fuse('butter', (0, .3, .36, (.23, .24, .22)), (0, .54, .42, (.19, .18, .18)), voxel=.022, amp=.03, freq=9)
    for s in (-1, 1):
        eye(s * .085, .57, .57, .055, 'gRed', 'white', (0, -.2))
        feather(.26, .07, 'pepper', 'brass', s * .17, .34, .46, -s * 122)
        tube([(s * .09, .68, .44), (s * .15, .78, .46), (s * .12, .86, .44)], .03, 'bone', r_end=.008)
    cone(0, .48, .6, .05, .12, 'syrup', rot=180, seg=14)
    for x, y, r in ((-.055, .73, .05), (.02, .77, .058), (.08, .72, .042)):
        ball(x, y, .47, (r, r * 1.3, .04), 'pepper')
    # still sitting in half its shell
    fuse('mochi', (0, .15, .4, (.27, .2, .23)), (0, .06, .38, (.2, .14, .2)), voxel=.02)
    for i in range(8):
        x = -.24 + i * .0686
        with at(x, .28 - .05 * (1 - (x / .26) ** 2), .4 + .22 * math.sqrt(max(.02, 1 - (x / .27) ** 2)), rot=-x * 60, rx=-10):
            poly([(-.045, -.06), (.045, -.06), (.03, .02), (0 if i % 2 else .015, .1), (-.03, .03)], 0, .03, 'mochi', bevel=.008)
    for x, y, r in ((-.1, .14, .03), (.08, .08, .026), (.14, .18, .022), (-.02, .2, .02)):
        ball(x, y, .625 - abs(x) * .3, (r, r * .8, .01), 'pepper', sub=2)
    for a in (35, 145, 215, 325):  # heat lamps
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        tube([(.84 * c, .84 * s, .3), (.78 * c, .78 * s, .46), (.68 * c, .68 * s, .5)], .03, 'gun')
        lathe([(.03, 0), (.1, .06), (.11, .1)], 'redD', x=.7 * c, y=.7 * s, z=.5, rot=a + 90), ball(.64 * c, .64 * s, .5, .07, 'gAmber')


@item('backdraft')
def _():
    # a blower on the left feeds a burner on the right
    poly(rr(1.9, .56, .1), .06, .14, 'gun', y=-.12, bevel=.035)
    for x in (-.8, .74):
        box(x, -.42, .1, .3, .1, .18, 'dark', bevel=.02)
    cyl(-.52, 0, .22, .4, .26, 'redD', bevel=.05), tor(-.52, 0, .35, .36, .035, 'brass')
    cyl(-.52, 0, .34, .33, .04, 'ink', bevel=.01), ball(-.52, 0, .34, (.26, .26, .03), 'gRed')
    for i in range(9):  # fan
        with at(-.52, 0, .38, rot=i * 40, ry=0):
            poly(soft([(.03, .06), (.1, .16), (.09, .3), (-.03, .31), (-.02, .16)], 3), 0, .03, 'steel', bevel=.008)
    cyl(-.52, 0, .41, .09, .08, 'brass', bevel=.02), bolts([(-.52, 0)], .455, .05, 'steel')
    with merged():
        for r in (.17, .27):
            tor(-.52, 0, .45, r, .01, 'chrome')
        for a in (0, 60, 120):
            box(-.52, 0, .45, .66, .016, .016, 'chrome', rot=a + 15, bevel=0)
    # duct and burner
    tube([(-.3, .22, .26), (-.02, .24, .28), (.2, .12, .28)], .16, 'dark', rib=(.1, .08))
    barrel(.14, .6, .02, .28, .25, 'gun', bands=(.2, .5), band='brass', muzzle='redD', glow='gAmber', bore=.7)
    vent(.35, .02, .53, .16, .24, 4, frame='steel', slat='dark', back='gRed')
    for x, y, s, a in ((.86, .02, .74, -90), (.8, .17, .42, -70), (.8, -.13, .42, -110)):
        flame(x, y, s, .28, a)
    gauge(-.06, -.2, .2, .12, 'brass', a=140), hazard(.36, -.33, .15, .4, .11, 5)
    hose([(-.2, -.3, .2), (-.02, -.4, .24), (.16, -.28, .24)], .035, 'copper', 'brass')
    ball(-.2, .4, .2, .05, 'gGreen'), rivets([(-.9, .12), (-.9, -.32), (.9, -.33), (.62, -.33)], .14, .025, 'chrome')
    sparks([(.92, .36), (.7, .4), (.95, -.3)], .3, 'gAmber', .02)


@item('freezerburn')
def _():
    # one bottle, frozen above and on fire below
    lathe([(.3, 0), (.36, .04), (.38, .14), (.38, .72)], 'redD', y=-.86, z=.22)
    lathe([(.38, 0), (.38, .5), (.32, .66), (.2, .74), (.16, .78)], 'teal', y=-.1, z=.22)
    lathe([(.16, 0), (.21, .02), (.21, .1), (.13, .13), (.13, .16)], 'brass', y=.68, z=.22)
    for y in (-.76, -.24):
        cyl(0, y, .22, .4, .06, 'gun', axis='y', bevel=.015)
    cyl(0, .5, .22, .33, .05, 'steel', axis='y', bevel=.012)
    # the seam where the two meet
    cyl(0, -.08, .22, .42, .15, 'dark', axis='y', bevel=.025)
    lens(0, -.08, .62, .14, 'gWhite', 'brass', 8)
    for s, m in ((-1, 'gCyan'), (1, 'gRed')):
        for k in range(2):
            box(s * (.22 + k * .07), -.08, .6 - .03 * k, .035, .09, .03, m, bevel=.006)
    chunk(-.2, .22, .5, .34, 1, 'ice', 5, 24), chunk(.18, .3, .48, .32, 3, 'ice', 5, -20), chunk(0, .56, .44, .26, 5, 'ice', 4, 0)
    fuse('snow', *[(x, y, z, (.12, .08, .08)) for x, y, z in ((-.28, .16, .44), (-.12, .1, .54), (.06, .12, .56), (.24, .16, .48), (-.16, .54, .42), (.1, .56, .44))], voxel=.02, amp=.035, freq=10)
    with merged():
        for x, ln in ((-.3, .13), (-.16, .2), (.0, .12), (.15, .18), (.29, .12)):
            cone(x, .07 - ln / 2, .22 + math.sqrt(max(.01, .16 - x * x)) + .05, .035, ln, 'ice', rot=180, seg=8)
    for pts in ([(-.24, -.3), (-.14, -.42), (-.2, -.54), (-.08, -.66)], [(.1, -.28), (.16, -.42), (.06, -.52), (.12, -.68)], [(-.14, -.42), (.0, -.46)]):
        embers([(x, y) for x, y in pts], .56, .016)
    for x, y, s, a in ((-.3, -.62, .46, 12), (.3, -.6, .5, -12), (0, -.7, .5, 0), (-.16, -.78, .3, 6), (.17, -.78, .3, -6)):
        flame(x, y, s, .56, a)
    for s in (-1, 1):
        tube([(s * .2, .78, .22), (s * .4, .7, .22), (s * .42, .42, .24), (s * .36, .2, .3)], .026, 'copper')


# ------------------------------------------------------------------ patch and tunings
@item('patchgecko')
def _():
    def badge():  # a gecko seen from above, its tail a pepper
        fuse('red', (0, .06, .2, (.085, .13, .05)), (0, .24, .2, (.075, .075, .05)), voxel=.014)
        for s in (-1, 1):
            tube([(s * .06, .13, .2), (s * .18, .19, .21), (s * .2, .28, .2)], .026, 'red', r_end=.018)
            tube([(s * .06, -.02, .2), (s * .19, -.02, .21), (s * .24, -.11, .2)], .028, 'red', r_end=.018)
            for x, y in ((.2, .29), (.24, -.12)):
                for k in (-1, 0, 1):
                    ball(s * (x + k * .03), y + (.025 if y > 0 else -.025), .2, .017, 'gAmber', sub=2)
            ball(s * .04, .28, .245, .02, 'gAmber', sub=2)
        tube([(0, .16, .255), (0, -.02, .255)], .012, 'gAmber', r_end=.006)
        chili([(0, -.08), (.02, -.2), (-.06, -.3), (-.17, -.31)], .06, 'pepper', .2, stem=False)
    patch('leatherD', 'pButter', badge)


@tuning('keepburning', 'redD', 'gun')
def _():
    flame(0, .02, .74, .16, core=False)
    with at(.0, -.02, .28, rot=-38):  # a sabre in the fire
        ground([(-.03, -.1), (-.05, .1), (-.02, .32)], [(.045, -.1), (.06, .1), (.05, .36)], 0, .05, 'steel', 'gAmber')
        box(0, -.12, .03, .15, .04, .07, 'brass', bevel=.012), box(0, -.21, .03, .045, .15, .05, 'leatherD', bevel=.012), ball(0, -.3, .03, .03, 'brass')
    sparks([(-.24, .18), (.24, -.16), (-.2, -.2), (.22, .24)], .26, 'gAmber', .015)


@tuning('highnoon', 'navy', 'brass')
def _():
    for i in range(12):  # the sun is a clock, and both hands point up
        with at(0, 0, .17, rot=i * 30):
            poly([(-.035, .2), (.035, .2), (0, .3 if i % 3 else .33)], 0, .03, 'gAmber' if i % 3 else 'gRed', bevel=.006)
    cyl(0, 0, .19, .2, .06, 'butter', bevel=.02, seg=48), tor(0, 0, .22, .195, .018, 'brass')
    for i in range(12):
        a = math.tau * i / 12
        box(.155 * math.cos(a), .155 * math.sin(a), .226, .03, .011, .01, 'ink', rot=math.degrees(a), bevel=0)
    poly([(-.018, -.03), (.018, -.03), (.008, .15), (-.008, .15)], .24, .015, 'ink', bevel=.003)
    poly([(-.026, -.03), (.026, -.03), (.014, .095), (-.014, .095)], .255, .015, 'pepper', bevel=.003), ball(0, 0, .265, .024, 'brass')


@tuning('hotcrust', 'crustD', 'copper')
def _():
    slice_(0, -.03, .17, .5, .07)
    flame(0, .0, .46, .22, core=True)
    for i in range(9):  # thorns all along the crust
        a = math.radians(-30 + i * 30)
        x, y = .25 * math.cos(a), -.02 + .25 * math.sin(a)
        cone(x, y, .2, .026, .12, 'pepper' if i % 2 else 'steel', rot=math.degrees(a) - 90, seg=8)


# ------------------------------------------------------------------ sunbaked
@item('sunbulkhead')
def _():
    # a slab of clay that has never cooled, held in iron
    poly(rr(1.5, 2.6, .14), .12, .26, 'ink', bevel=.03)
    poly(rr(1.34, 2.44, .1), .2, .16, 'gRed', bevel=.02)
    rnd = random.Random(21)
    cols, rows = 4, 7
    cx = [[(-.66 + 1.32 * i / cols + (rnd.uniform(-.09, .09) if 0 < i < cols else 0), -1.2 + 2.4 * j / rows + (rnd.uniform(-.1, .1) if 0 < j < rows else 0)) for i in range(cols + 1)] for j in range(rows + 1)]
    for j in range(rows):  # it broke into tiles as it dried
        for i in range(cols):
            q = [cx[j][i], cx[j][i + 1], cx[j + 1][i + 1], cx[j + 1][i]]
            mx, my = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
            wide = .9 if abs(i - j * .5 - .1) < .9 or (i, j) in ((2, 1), (0, 4), (1, 5)) else .982
            pts = []
            for a, b in zip(q, q[1:] + q[:1]):
                pts += [a, ((a[0] + b[0]) / 2 + rnd.uniform(-.02, .02), (a[1] + b[1]) / 2 + rnd.uniform(-.02, .02))]
            poly([(mx + (x - mx) * wide, my + (y - my) * wide) for x, y in pts], .28 + rnd.uniform(-.012, .02), .14, 'clay', bevel=.022)
    # frame
    for s in (-1, 1):
        box(s * .77, 0, .26, .2, 2.5, .3, 'gun', bevel=.04)
        for y in (-.5, .5):
            tube([(s * .84, y - .42, .42), (s * .84, y + .42, .42)], .04, 'chrome', smooth=False)
        box(s * .82, 0, .4, .24, .46, .16, 'redD', bevel=.04), hazard(s * .8, 0, .49, .1, .32, 2, 0)
        box(0, s * 1.31, .26, 1.3, .2, .3, 'gun', bevel=.04)
        box(0, s * 1.33, .41, .62, .13, .05, 'dark', bevel=.015)
        rivets([(s * .73, y) for y in (-.78, -.36, .36, .78)], .42, .03, 'brass')
    for i in range(4):
        box(-.18 + i * .12, 1.33, .44, .07, .06, .03, 'gAmber', bevel=.008)
    hazard(0, -1.33, .44, .5, .09, 6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with at(sx * .95, sy * 1.45, 0, s=(-sx, -sy, 1)):
                poly([(0, .1), (.1, 0), (.52, 0), (.46, .2), (.3, .3), (.24, .56), (0, .62)], .42, .16, 'redD', bevel=.04)
                seam([(.05, .13), (.12, .05), (.44, .05), (.4, .16), (.25, .26), (.19, .49), (.05, .52)], .503)
                bolts([(.13, .13)], .51, .045, 'chrome'), rivets([(.36, .1), (.1, .42)], .505, .022, 'brass')
    for x, y, s in ((-.2, .3, .3), (.26, -.6, .26), (.1, .92, .22)):
        flame(x, y, s, .36, 0, core=False)


@item('suncarapace')
def _():
    with dyed(pepper='clay', redD='dark', peach='gAmber', leatherD='ink', bone='steel', cream='brass'):
        REG['carapace']()
    # cracks run over the plates, and the sun sits on the collar
    for pts, z in (([(-.5, .56), (-.36, .46), (-.4, .34), (-.24, .26)], .44), ([(.56, .5), (.42, .38), (.46, .26), (.3, .16)], .43), ([(-.5, -.02), (-.34, -.12), (-.38, -.26)], .4),
                   ([(.5, -.1), (.38, -.24), (.42, -.4), (.28, -.5)], .37), ([(-.34, -.56), (-.2, -.68), (-.24, -.82)], .33), ([(.22, -.76), (.12, -.92), (.16, -1.06)], .3)):
        embers(pts, z, .02)
    for i in range(14):
        with at(0, .95, .66, rot=i * 360 / 14):
            poly([(-.04, .17), (.04, .17), (0, .3 if i % 2 else .26)], 0, .035, 'gAmber' if i % 2 else 'brass', bevel=.008)
    for s in (-1, 1):
        for y in (.3, -.3, -.8):
            veg(s * (.74 + y * .14), y, .34, .9, -s * 70 + y * 20, 'leafD' if y < 0 else 'leaf')
        flame(s * .62, 1.24, .34, .5, -s * 10)
