"""What is on the table: flasks and puddings, glands, fortunes out of a cookie, and the badges of the new tunings."""
from parts import *
from models_food import steam
from models_galley import crystals, ringpts
from models_shop import card, tuning


# ------------------------------------------------------------------ food
@item('pricklypear')
def _():
    def pad(x, y, z, rx, ry, a, n=11):
        with at(x, y, z, rot=a):
            fuse('leaf', (0, 0, 0, (rx, ry, .11)), voxel=.022, amp=.03, freq=5)
            for i in range(n):
                t, r = i * 2.4, .84 * math.sqrt((i + .5) / n)
                px, py = rx * r * math.cos(t), ry * r * math.sin(t)
                pz = .11 * math.sqrt(max(.05, 1 - r * r))
                ball(px, py, pz, .018, 'cream', sub=3)
                for k in (-26, 8, 40):
                    with at(px, py, pz, rot=k + math.degrees(t) - 90, rx=36):
                        cone(0, .045, 0, .008, .1, 'bone', seg=6)
    lathe([(.24, 0), (.27, .02), (.3, .26), (.33, .28), (.33, .36), (.29, .37)], 'rust', y=-.95, z=.2)
    text(0, -.8, .485, 'EAT ME', .085, 'cream')
    cyl(0, -.6, .2, .28, .03, 'woodD', axis='y')
    pad(0, -.24, .22, .27, .38, 0, 13)
    pad(-.25, .22, .2, .18, .27, 24, 9)
    pad(.24, .26, .24, .19, .28, -20, 9)
    for x, y, a, r in ((-.36, .52, 26, .1), (-.2, .56, -4, .09), (.2, .6, 8, .11), (.38, .56, -24, .1), (.02, .2, 0, .12)):  # fruit
        with at(x, y, .3, rot=a):
            fuse('jam' if r < .12 else 'pepper', (0, r * .5, 0, (r * .8, r * 1.2, r * .8)), voxel=.016)
            poly(star_pts(r * .5, r * .28, 6), .03, .02, 'lime', y=r * 1.6, bevel=.003)
            for k in range(4):
                ball(r * .5 * math.sin(k * 2.2), r * (.0 + .34 * k), r * .74, .012, 'cream', sub=3)
    with at(.02, .52, .34):
        for i in range(8):
            with at(rot=i * 45, rx=22):
                poly(soft([(0, 0), (.03, .05), (.028, .11), (0, .135), (-.028, .11), (-.03, .05)], 2), .01, .015, 'peach' if i % 2 else 'syrup', bevel=.004)
        ball(0, 0, .04, .04, 'gAmber')


@item('alaska')
def _():
    poly([(.93 * math.cos(t), -.56 + .32 * math.sin(t)) for t in (math.tau * i / 64 for i in range(64))], .06, .08, 'chrome', bevel=.03)
    poly([(.8 * math.cos(t), -.54 + .25 * math.sin(t)) for t in (math.tau * i / 64 for i in range(64))], .1, .03, 'steel', bevel=.006)
    # the dome, piped in rings of meringue whose tips have caught the torch
    fuse('dough', (0, -.3, .2, (.66, .32, .3)), (0, -.02, .24, (.56, .36, .3)), (0, .22, .26, (.36, .26, .24)), voxel=.03)
    for r, y, n, z, s in ((.68, -.42, 11, .3, .15), (.62, -.16, 10, .42, .15), (.5, .1, 8, .48, .14), (.32, .31, 6, .5, .13), (.1, .46, 3, .5, .12)):
        for i in range(n):
            u = -1 + 2 * (i + .5) / n
            x, zz = r * math.sin(u * 1.5), z * (.55 + .5 * math.cos(u * 1.4))
            if x > .1 and x < .62 and y < .06:
                continue
            with at(x, y - .06 * math.cos(u * 1.5), zz, rot=-u * 34, rx=34):
                lathe([(s, 0), (s * .96, s * .3), (s * .6, s * .85), (s * .3, s * 1.35), (.01, s * 1.75)], 'white', y=-s * .4, soft=True, seg=20)
                lathe([(s * .4, s * 1.16), (s * .22, s * 1.5), (.008, s * 1.79)], 'crust', y=-s * .4, soft=True, seg=16)
    # the first slice is out: sponge, ice cream, jam
    poly([(.08, -.62), (.66, -.62), (.6, -.16), (.42, .08), (.12, .16)], .44, .14, 'dough', bevel=.03)
    for y0, y1, x1, m in ((-.6, -.48, .63, 'bread'), (-.47, -.33, .6, 'mochi'), (-.32, -.24, .57, 'jam'), (-.23, -.09, .52, 'lime'), (-.08, .05, .4, 'crumb')):
        poly([(.12, y0), (x1, y0), (x1 - .03, y1), (.13, y1)], .52, .04, m, bevel=.014)
    flame(-.02, .64, .52, .44)
    for x, y in ((-.44, .5), (.42, .5)):
        flame(x, y, .3, .36, -x * 30)
    ball(-.1, .5, .62, .07, 'jam')
    tube([(-.1, .56, .62), (-.05, .66, .62), (.04, .7, .6)], .01, 'leafD')
    for x, y in ((-.74, -.62), (.76, -.58), (-.4, -.76), (.3, -.78)):
        ball(x, y, .15, .055, 'berry'), shine(x - .015, y + .015, .2, .014, .01)


@item('biscuit')
def _():
    out = [(0, .84), (.24, .78), (.31, .56), (.22, .36), (.2, .27), (.42, .26), (.47, .12), (.4, .0), (.25, .0), (.24, -.16), (.3, -.44), (.4, -.68), (.36, -.86), (.18, -.9), (.08, -.74), (0, -.5)]
    pts = out + [(-x, y) for x, y in out[1:-1][::-1]]
    poly(soft(pts, 4), .14, .17, 'crust', bevel=.05)
    tube([(x * .87, .02 + (y - .02) * .93, .235) for x, y in soft(pts, 3)], .018, 'white', closed=True, smooth=False)
    for s in (-1, 1):
        ball(s * .1, .62, .24, .04, 'ink'), shine(s * .1 - .012, .635, .275, .01, .008)
        ball(s * .17, .52, .225, (.045, .03, .014), 'fleshL')
        tube([(s * .3, .2, .235), (s * .33, .13, .235), (s * .36, .19, .235), (s * .39, .11, .235)], .014, 'white')
        tube([(s * .2, -.66, .235), (s * .25, -.72, .235), (s * .28, -.65, .235), (s * .33, -.72, .235)], .014, 'white')
        poly([(0, 0), (s * .14, .075), (s * .14, -.075)][::s], .25, .05, 'pepper', y=.34, bevel=.014)
    ball(0, .34, .29, .035, 'butter')
    tube([(-.12, .52, .235), (0, .455, .24), (.12, .52, .235)], .02, 'white')
    for y, m in ((.18, 'gAmber'), (.02, 'jam'), (-.14, 'gAmber')):
        ball(0, y, .24, (.052, .052, .035), m)
    scatter(0, .1, .225, .3, .6, 30, .012, 'crustD')
    # spice grinder's chilli belt and crumbs
    tube([(-.25, -.27, .24), (0, -.31, .26), (.25, -.27, .24)], .035, 'leatherD', flat=.6)
    for x in (-.17, .02, .19):
        with at(x, -.34, .28, rot=x * 60):
            tube([(0, .06, 0), (.01, -.03, .01), (-.02, -.12, 0)], .034, 'pepper', r_end=.006)
            tube([(0, .06, 0), (.01, .1, 0)], .01, 'leafD')
    steam(-.4, .52, .2, .9), steam(.4, .52, .2, .9)


@item('brothflask')
def _():
    vessel([(.2, 0), (.38, .08), (.44, .3), (.4, .56), (.2, .82), (.14, .92), (.14, 1.2)], 0, -.9, .24, 'soup', .56, wall=.035)
    with at(0, -.52, .42, rot=40, rx=20, ry=14):  # the core, still dissolving
        box(0, 0, 0, .24, .24, .24, 'syrup', bevel=.04)
        box(0, 0, .122, .14, .14, .012, 'gAmber', bevel=.004)
    for x, y, r in ((-.2, -.38, .04), (.18, -.32, .05), (-.08, -.24, .03), (.06, -.16, .035), (.24, -.6, .03)):
        ball(x, y, .5, r, 'gAmber', sub=3)
    tor(0, .06, .24, .16, .035, 'copper', axis='y'), tor(0, .28, .24, .165, .03, 'copper', axis='y')
    for a in (-52, 0, 52):  # a cage of copper wire
        t = math.radians(a)
        tube([(.17 * math.sin(t), .04, .24 + .17 * math.cos(t)), (.42 * math.sin(t), -.32, .24 + .42 * math.cos(t)), (.46 * math.sin(t), -.6, .24 + .46 * math.cos(t)), (.3 * math.sin(t), -.88, .24 + .3 * math.cos(t))], .02, 'copper')
    tor(0, -.6, .24, .45, .02, 'copper', axis='y')
    lathe([(.12, 0), (.14, .02), (.15, .14), (.12, .18)], 'wood', y=.28, z=.24)
    cyl(0, .56, .24, .05, .22, 'brass', axis='y', bevel=.012)
    valve(0, .72, .26, .13, 'red')
    with at(.2, .1, .42, rot=-14):
        tube([(-.08, .1, 0), (0, .0, .02)], .01, 'leather')
        poly(rr(.24, .17, .02), .02, .02, 'pCream', x=.05, y=-.08, bevel=.004)
        poly(star_pts(.055, .025), .035, .012, 'pRed', x=.05, y=-.08, bevel=.002)
    shine(-.24, -.42, .58, .04, .12, 0)


@item('consomme')
def _():
    lathe([(.28, 0), (.32, .02), (.3, .07), (.1, .1), (.07, .18), (.12, .22)], 'brass', y=-.94, z=.24)
    vessel([(.1, 0), (.3, .1), (.36, .36), (.3, .66), (.15, .86), (.1, .96), (.1, 1.18)], 0, -.72, .24, 'brine', .6, wall=.03)
    with at(0, -.36, .46):  # so clear you can see the star in it
        poly(star_pts(.16, .07), 0, .04, 'gWhite', bevel=.012)
        for i in range(5):
            with at(rot=i * 72 + 36):
                box(0, .15, .0, .012, .12, .012, 'gAmber', bevel=0)
    for x, y, r in ((-.16, -.18, .02), (.14, -.12, .026), (.18, -.44, .02), (-.18, -.5, .018)):
        ball(x, y, .5, r, 'gAmber', sub=3)
    for h, r in ((.1, .3), (.66, .305)):
        tor(0, -.72 + h, .24, r, .024, 'brass', axis='y')
    with merged():
        for i in range(9):  # pierced gallery round the foot
            t = math.radians(-72 + i * 18)
            tube([(.33 * math.sin(t), -.6, .24 + .33 * math.cos(t)), (.35 * math.sin(t + .1), -.53, .24 + .35 * math.cos(t + .1)), (.33 * math.sin(t + .2), -.6, .24 + .33 * math.cos(t + .2))], .014, 'brass')
    for s in (-1, 1):  # swan handles
        tube([(s * .28, -.1, .24), (s * .43, .02, .24), (s * .36, .2, .24), (s * .2, .22, .24), (s * .12, .16, .24)], .028, 'brass', r_end=.018)
        ball(s * .29, -.11, .26, .04, 'brass')
    tor(0, .44, .24, .11, .026, 'brass', axis='y')
    lathe([(.09, 0), (.13, .04), (.15, .14), (.09, .26), (.02, .34)], 'ice', y=.46, z=.24, seg=8)
    ball(0, .84, .24, .05, 'gWhite')
    veg(-.2, -.02, .44, .4, 40), veg(.2, .0, .44, .4, -40)
    shine(-.2, -.3, .54, .03, .12, 0)


@item('storm')
def _():
    with at(-.06, 0, 0):
        poly(soft([(-.8, .1), (-.72, .38), (.2, .4), (.46, .2), (.74, .15), (.74, -.17), (.46, -.22), (.2, -.42), (-.72, -.4), (-.8, -.12)], 3), .1, .08, 'glassD', bevel=.03)
        fuse('furAsh', (-.36, .16, .28, (.26, .14, .14)), (-.08, .2, .3, (.22, .14, .14)), (.12, .13, .27, (.18, .11, .12)), (-.58, .12, .26, (.14, .11, .11)), voxel=.022, amp=.09, freq=7)
        for pts in ([(-.46, .06), (-.38, -.08), (-.46, -.1), (-.34, -.32)], [(-.12, .06), (-.2, -.08), (-.1, -.1), (-.18, -.34)], [(.12, .04), (.18, -.08), (.1, -.12), (.2, -.27)]):
            tube([(x, y, .36) for x, y in pts], .028, 'gCyan', smooth=False, r_end=.008)
            tube([(x, y, .385) for x, y in pts], .011, 'gWhite', smooth=False, r_end=.004)
        for i in range(12):  # rain and a small sea
            x = -.64 + i * .075
            tube([(x, -.02 - .05 * (i % 3), .34), (x - .02, -.1 - .05 * (i % 3), .34)], .009, 'gCyan')
        poly(soft([(-.74, -.24), (-.6, -.2), (-.46, -.25), (-.3, -.2), (-.14, -.25), (.02, -.2), (.2, -.25), (.32, -.27), (.18, -.38), (-.68, -.36)], 3), .26, .12, 'berry', bevel=.03)
        lathe([(.12, 0), (.4, .06), (.43, .2), (.43, 1.0), (.3, 1.24), (.17, 1.34), (.16, 1.5)], 'glass', x=-.84, y=-.01, z=.26, axis='x')
        for x, r in ((-.68, .435), (.12, .435), (.62, .175)):
            tor(x, -.01, .26, r, .026, 'gun' if r > .2 else 'brass', axis='x')
        lathe([(.14, 0), (.15, .02), (.15, .14), (.12, .18)], 'wood', x=.68, y=-.01, z=.26, axis='x')
        cyl(.92, -.01, .26, .03, .12, 'brass', axis='x', bevel=.008)
        tube([(.62, .15, .32), (.76, .24, .34), (.9, .12, .32)], .014, 'steel'), tube([(.62, -.17, .32), (.76, -.26, .34), (.9, -.14, .32)], .014, 'steel')
        shine(-.4, .3, .62, .2, .025, 0)
    for s in (-1, 1):  # cradle
        box(-.28 + s * .4, -.42, .2, .1, .12, .4, 'dark', bevel=.025)
        screws([(-.28 + s * .4, -.42)], .405, .03, 'brass')


# ------------------------------------------------------------------ a gland that remembers
@item('nerve1', 'nerve2', 'nerve3', 'nerve4', 'nerve5')
def _(tier=1):
    from models_food import _gland
    with at(0, 0, 0, s=_gland(tier)):
        lobes = [(-.14, .08, .2, (.2, .21, .2)), (.14, .08, .2, (.2, .21, .2)), (0, .2, .2, (.2, .16, .18)), (0, -.08, .18, (.17, .14, .16)), ([(0, -.14, .2), (.02, -.28, .2), (-.03, -.42, .18)], .08, .035)]
        if tier > 1:
            lobes += [(-.28, -.02, .18, .12), (.28, -.02, .18, .12)]
        if tier > 3:
            lobes += [(-.24, .28, .18, .11), (.24, .28, .18, .11)]
        fuse('mochi' if tier < 4 else 'fleshL', *lobes, voxel=.018, amp=.09, freq=9)
        for pts in ([(0, .32), (.015, .18), (-.01, .04), (.0, -.08)], [(-.3, .14), (-.18, .2), (-.1, .1), (-.2, .02)], [(.3, .14), (.18, .2), (.1, .1), (.2, .02)], [(-.22, -.06), (-.1, -.04), (-.08, -.14)], [(.22, -.06), (.1, -.04), (.08, -.14)]):
            tube([(x, y, .41 - (x * x + (y - .08) ** 2) * 1.1) for x, y in pts], .02, 'plum', r_end=.01)
        n = 2 + tier  # nerves, sparking at the ends
        for i in range(n):
            a = math.radians(-160 + 320 * i / (n - 1) + 90)
            x, y = .3 * math.cos(a), .08 + .27 * math.sin(a)
            X, Y = .44 * math.cos(a), .05 + .39 * math.sin(a)
            tube([(x, y, .22), ((x + X) / 2 + .03 * math.sin(i * 2), (y + Y) / 2, .27), (X, Y, .24)], .024, 'plum', r_end=.012)
            ball(X, Y, .24, .032 + .003 * tier, 'gViolet')
        shine(-.16, .2, .4, .045, .026, 40)
        if tier > 1:
            for x, y in ((-.16, .04), (.17, .12)):
                ball(x, y, .385, .03, 'gViolet')
        if tier > 2:
            for s in (-1, 1):
                tube([(s * .12, .24, .38), (s * .22, .32, .4), (s * .18, .42, .34)], .014, 'gWhite', smooth=False, r_end=.005)
            tor(0, -.17, .2, .09, .024, 'brass', axis='y')
        if tier > 3:
            eye(0, .06, .36, .1, 'gViolet', 'butter', (0, -.2))
        if tier > 4:
            eye(-.2, .16, .34, .06, 'gRed', 'butter', (-.3, 0)), eye(.2, .14, .34, .065, 'gRed', 'butter', (.3, 0))
            for i in range(5):  # a crown of electrodes
                with at(-.2 + .1 * i, .3 + .03 * math.sin(i * math.pi / 4), .3, rot=20 - 10 * i):
                    cone(0, .07, 0, .026, .16, 'chrome', seg=10)


# ------------------------------------------------------------------ fortunes
def half(x, y, rot, s=1., flip=1):
    """Half a cookie: a folded shell with a hollow, browned along the edge."""
    with at(x, y, .1, rot=rot, s=(s * flip, s, s)):
        fuse('cookie', ([(-.02, -.02, .05), (.14, .06, .1), (.27, .0, .08)], .12, .055), ([(.0, -.04, .02), (.12, -.1, .06), (.24, -.05, .06)], .1, .05), voxel=.016, amp=.03, freq=6)
        tube([(.0, .09, .12), (.13, .16, .15), (.26, .07, .12), (.29, .0, .1)], .02, 'crustD', r_end=.01)


@item('cookie')
def _():
    # a round wafer folded over, then bent until its two horns nearly meet
    for s in (-1, 1):
        fuse('cookie', ([(s * .05, .14, .16), (s * .2, .1, .18), (s * .31, -.06, .16), (s * .33, -.22, .12)], .17, .05), ([(s * .06, .04, .24), (s * .18, .0, .26), (s * .27, -.12, .2)], .12, .05), voxel=.016, amp=.02, freq=4)
        tube([(s * .02, .31, .2), (s * .2, .27, .22), (s * .37, .1, .2), (s * .39, -.14, .16)], .018, 'crustD', r_end=.008)
        tube([(s * .03, .06, .38), (s * .13, -.02, .38), (s * .2, -.14, .32), (s * .28, -.23, .2)], .014, 'crustD', r_end=.006)
    fuse('cookie', (0, .16, .17, (.12, .15, .14)), voxel=.016, amp=.02)
    fuse('ink', (0, -.02, .16, (.07, .1, .06)), voxel=.016)
    with at(.16, -.2, .3, rot=-16):  # the slip
        poly(rr(.42, .13, .01), .02, .015, 'pCream', x=.08, y=-.02, bevel=.002)
        for k in (-1, 0, 1):
            box(.1, -.02 + k * .03, .03, .28 - .06 * (k < 0), .009, .006, 'pRedD' if k > 0 else 'ink', bevel=0)
    for x, y, r in ((-.34, -.3, .022), (-.24, -.36, .014), (.36, -.38, .02)):
        rock(x, y, .06, r, 'crust')
    poly(star_pts(.07, .02, 4), .44, .02, 'gWhite', x=-.24, y=.3, bevel=.003)


def fortune(iid, ground, ink='pRed'):
    """A cracked cookie with its slip pulled out; fn draws what the slip promises, around the origin."""
    def deco(fn):
        def model():
            half(-.18, -.29, 168, .82, 1), half(.18, -.27, 8, .82, 1)
            with at(0, .1, .2, rot=-3):
                poly(rr(.78, .6, .03), 0, .03, 'pCream', bevel=.005)
                poly(rr(.72, .54, .02), .012, .025, ground, bevel=.004)
                poly(rr(.64, .46, .02), .02, .025, 'pCream', bevel=.004)
                with at(0, 0, .04):
                    fn()
            for x, y in ((-.4, -.42), (.02, -.44), (.4, -.4)):
                rock(x, y, .05, .02, 'crust')
        return item(iid)(model)
    return deco


@fortune('fflasks', 'berry')
def _():
    for x, m, h in ((-.18, 'jam', .2), (0, 'lime', .24), (.18, 'berryL', .2)):
        lathe([(.03, 0), (.075, .04), (.08, .11), (.035, .18), (.03, h)], m, x=x, y=-.16, z=.04)
        cyl(x, -.16 + h + .02, .04, .03, .05, 'wood', axis='y', bevel=.006)
        shine(x - .03, -.06, .12, .01, .024, 0)


@fortune('fshadows', 'plumD')
def _():
    poly(soft([(0, .2), (.12, .12), (.17, -.04), (.13, -.18), (0, -.15), (-.13, -.18), (-.17, -.04), (-.12, .12)], 3), .02, .06, 'ink', bevel=.02)
    for s in (-1, 1):
        ball(s * .055, .05, .055, (.028, .02, .012), 'gViolet')
        poly([(0, .14), (.03, -.02), (0, -.06), (-.03, -.02)], .03, .02, 'steel', x=s * .24, y=0, rot=-s * 24, bevel=.004)


@fortune('fhaste', 'pRed')
def _():
    for i, x in enumerate((-.2, -.04, .12)):
        poly([(0, .15), (.08, .15), (.18, 0), (.08, -.15), (0, -.15), (.1, 0)], .02, .04, ('pButter', 'pAmber', 'gAmber')[i], x=x, bevel=.01)


@fortune('fplenty', 'lime')
def _():
    tube([(-.24, -.12, .06), (-.12, -.16, .08), (.0, -.06, .1), (.1, .02, .1)], .025, 'wood', r_end=.1)
    tor(.12, .04, .1, .1, .02, 'brass', axis='x', rot=40)
    for x, y, r, m in ((.2, .12, .06, 'pepper'), (.12, .16, .05, 'plum'), (.24, .02, .05, 'peach'), (.17, .05, .05, 'lime'), (.06, .13, .035, 'berry')):
        ball(x, y, .12, r, m)
    veg(-.05, .14, .08, .5, 60)


@fortune('fchance', 'leafD')
def _():
    for i in range(4):
        with at(0, 0, .03, rot=45 + i * 90):
            poly(soft([(0, .0), (.08, .08), (.075, .17), (.02, .17), (0, .14), (-.02, .17), (-.075, .17), (-.08, .08)], 3), 0, .04, 'leaf', bevel=.012)
            tube([(0, .02, .025), (0, .11, .025)], .007, 'lime')
    tube([(.0, .0, .04), (.05, -.1, .04), (.03, -.2, .03)], .013, 'leafD')
    ball(0, 0, .06, .022, 'gAmber')


@fortune('flife', 'pepper')
def _():
    poly([(x * .22, y * .22) for x, y in soft([(0, -.9), (.5, -.45), (.85, .1), (.8, .55), (.45, .75), (0, .42), (-.45, .75), (-.8, .55), (-.85, .1), (-.5, -.45)], 4)], .03, .07, 'pepper', bevel=.025)
    tube([(-.29, -.01, .08), (-.12, -.01, .085), (-.06, .08, .09), (.02, -.09, .09), (.07, -.01, .085), (.29, -.01, .08)], .013, 'gWhite', smooth=False)
    shine(-.09, .08, .075, .028, .018, 40)


@fortune('fskies', 'berryL')
def _():
    ball(.08, .05, .04, (.12, .12, .05), 'gAmber')
    for i in range(10):
        with at(.08, .05, .03, rot=i * 36):
            box(0, .17, 0, .018, .06, .02, 'gAmber', bevel=.004)
    fuse('white', (-.12, -.08, .07, (.1, .065, .05)), (-.02, -.06, .08, (.09, .075, .05)), (.08, -.09, .07, (.09, .055, .05)), (-.03, -.1, .07, (.17, .04, .045)), voxel=.012)


@fortune('firon', 'steel')
def _():
    poly([(-.17, .17), (0, .21), (.17, .17), (.15, -.05), (0, -.21), (-.15, -.05)], .03, .06, 'steel', bevel=.02)
    poly([(-.12, .12), (0, .15), (.12, .12), (.105, -.03), (0, -.145), (-.105, -.03)], .06, .03, 'dark', bevel=.01)
    bolts([(-.12, .13), (.12, .13), (0, -.15)], .075, .02, 'brass')
    poly(star_pts(.07, .03), .08, .02, 'brass', bevel=.005)


@fortune('fbeasts', 'suede')
def _():
    fuse('leatherD', (0, -.07, .04, (.1, .075, .04)), (-.055, -.1, .04, (.05, .05, .035)), (.055, -.1, .04, (.05, .05, .035)), voxel=.01)
    for x, y, a in ((-.15, .03, 24), (-.055, .11, 8), (.055, .11, -8), (.15, .03, -24)):
        ball(x, y, .04, (.04, .055, .03), 'leatherD', rot=a)
        cone(x - .02 * math.sin(math.radians(a)), y + .075, .05, .014, .05, 'bone', rot=a, seg=8)


# ------------------------------------------------------------------ tunings
@tuning('fullload', 'olive', 'steel')
def _():
    poly(rr(.42, .34, .05), .16, .12, 'leather', y=-.04, bevel=.03)
    poly(rr(.44, .16, .04), .23, .05, 'leatherD', y=.08, bevel=.02)
    for x in (-.12, .12):
        box(x, .0, .25, .045, .22, .03, 'suede', bevel=.008), box(x, -.03, .27, .06, .05, .02, 'brass', bevel=.006)
    cyl(0, .19, .2, .055, .4, 'cloth', axis='x', bevel=.02)


@tuning('redkitchen', 'redD', 'chrome')
def _():
    poly([(-.2, .1), (-.1, .18), (.22, .18), (.22, -.02), (-.2, -.02)], .17, .05, 'chrome', bevel=.012)
    cyl(.18, -.12, .18, .035, .2, 'woodD', axis='y', bevel=.01)
    drips(.0, -.02, .2, .4, [(-.14, .16), (-.04, .22), (.06, .12)], 'jam', .03)
    ball(-.04, -.26, .19, (.045, .03, .02), 'jam')


@tuning('freshdaily', 'leafD')
def _():
    fuse('pepper', (-.08, -.06, .2, (.14, .15, .1)), voxel=.018)
    fuse('peach', (.12, -.1, .2, (.1, .1, .09)), voxel=.016)
    veg(-.06, .13, .22, .75, 24), veg(.08, .1, .22, .7, -46, 'lime')
    tube([(-.08, .06, .28), (-.06, .14, .28)], .012, 'wood')
    shine(-.13, .0, .3, .03, .02, 40)


@tuning('deepscrounge', 'rust')
def _():
    with at(0, 0, .18, rot=-38):  # spade
        poly(soft([(-.1, .0), (.1, .0), (.1, -.14), (0, -.27), (-.1, -.14)], 3), 0, .04, 'steel', bevel=.012)
        cyl(0, .12, .01, .022, .26, 'wood', axis='y')
        box(0, .26, .01, .14, .04, .04, 'dark', bevel=.012)
    for x, y, r in ((-.17, -.2, .06), (-.06, -.25, .05), (.1, -.24, .06), (.2, -.2, .05), (.02, -.21, .06)):
        rock(x, y, .19, r, 'crustD')
    poly(star_pts(.07, .022, 4), .24, .02, 'gAmber', x=.17, y=.02, bevel=.003)


@tuning('seconds', 'cloth')
def _():
    for x, y, z in ((-.08, .08, .17), (.08, -.08, .22)):
        cyl(x, y, z, .18, .035, 'white', bevel=.012)
        tor(x, y, z + .02, .15, .01, 'berry')
    for x, y, r, m in ((.04, -.06, .055, 'crust'), (.12, -.11, .05, 'lime'), (.1, -.03, .04, 'pepper')):
        ball(x, y, .26, r, m)


@tuning('encore', 'plumD')
def _():
    tor(0, 0, .19, .18, .032, 'gAmber', arc=290, start=60)
    poly([(-.02, .1), (.14, .0), (-.02, -.1)], .19, .05, 'gAmber', x=.05, y=.2, rot=14, bevel=.012)
    lathe([(.09, 0), (.09, .03), (.05, .05), (.02, .08)], 'brass', y=-.08, z=.18)
    ball(0, .02, .18, .022, 'brass')
    cyl(0, -.09, .18, .11, .02, 'dark', axis='y', bevel=.004)


@tuning('seasoned', 'dark', 'copper')
def _():
    cyl(-.04, .04, .18, .18, .04, 'ink', bevel=.014)
    tor(-.04, .04, .2, .17, .018, 'gun')
    with at(-.04, .04, .19, rot=-135):
        box(0, .27, 0, .05, .2, .035, 'gun', bevel=.012)
    for i in range(12):  # salt
        a = i * 2.4
        ball(-.04 + .13 * math.sqrt(i / 12) * math.cos(a), .04 + .13 * math.sqrt(i / 12) * math.sin(a), .21, .011, 'white', sub=3)
    shine(-.1, .11, .215, .05, .02, 40)


@tuning('comfort', 'cloth', 'copper')
def _():
    lathe([(.08, 0), (.16, .04), (.23, .15), (.24, .18), (.2, .18)], 'pepper', y=-.24, z=.2)
    cyl(0, -.07, .2, .2, .02, 'soup', axis='y')
    poly([(x * .1, y * .1) for x, y in soft([(0, -.9), (.5, -.45), (.85, .1), (.8, .55), (.45, .75), (0, .42), (-.45, .75), (-.8, .55), (-.85, .1), (-.5, -.45)], 3)], .43, .03, 'white', y=-.14, bevel=.008)
    for x in (-.1, 0, .1):
        steam(x, .0, .22, .95, 'cream')


@tuning('chefskiss', 'pAmber')
def _():
    lathe([(.13, 0), (.14, .02), (.14, .13)], 'white', y=.02, z=.18)
    fuse('white', (-.12, .2, .2, (.09, .08, .08)), (0, .23, .2, (.1, .08, .09)), (.12, .2, .2, (.09, .08, .08)), voxel=.014)
    fuse('pepper', ([(-.15, -.13, .2), (-.06, -.08, .23), (0, -.1, .23), (.06, -.08, .23), (.15, -.13, .2)], .025, .025), ([(-.14, -.14, .2), (0, -.2, .23), (.14, -.14, .2)], .03, .03), voxel=.012)
    tube([(-.13, -.135, .25), (0, -.145, .26), (.13, -.135, .25)], .009, 'redD')


@tuning('fullkit', 'tealD', 'chrome')
def _():
    lathe([(.13, 0), (.125, .05), (.08, .11), (.01, .13)], 'steel', y=.12, z=.18, soft=True)
    poly([(-.16, .1), (-.06, .08), (.06, .08), (.16, .1), (.14, -.1), (0, -.14), (-.14, -.1)], .18, .07, 'steel', y=-.02, bevel=.02)
    for s in (-1, 1):
        poly([(-.05, .06), (.03, .06), (.03, -.02), (.08, -.05), (.08, -.08), (-.05, -.08)][::1], .17, .08, 'leatherD', x=s * .09, y=-.22, bevel=.014)
    bolts([(-.09, .03), (.09, .03), (0, -.08)], .22, .018, 'brass')


@tuning('basicissue', 'oliveD')
def _():
    poly(rr(.34, .42, .04), .16, .04, 'pCream', bevel=.008)
    box(0, .2, .19, .14, .05, .03, 'steel', bevel=.01)
    for i in range(3):
        y = .09 - i * .11
        box(-.1, y, .185, .06, .06, .015, 'ink', bevel=.003), box(-.1, y, .192, .042, .042, .012, 'pCream', bevel=.002)
        tube([(-.13, y + .005, .2), (-.105, y - .02, .2), (-.06, y + .04, .2)], .009, 'red', smooth=False)
        box(.05, y, .185, .15, .02, .01, 'ink', bevel=0)


@tuning('openbar', 'navy')
def _():
    for x, m, h in ((-.17, 'leaf', .34), (0, 'jam', .4), (.17, 'syrup', .34)):
        lathe([(.06, 0), (.075, .02), (.075, .2), (.03, .28), (.028, h)], m, x=x, y=-.18, z=.18)
        lathe([(.077, .06), (.077, .15)], 'pCream', x=x, y=-.18, z=.18, arc=(215, 325))
        cyl(x, -.17 + h, .18, .032, .04, 'brass', axis='y', bevel=.006)
    box(0, -.22, .19, .58, .05, .14, 'wood', bevel=.014)


@tuning('dumplingweek', 'crust')
def _():
    for x, y, s in ((-.12, -.08, .24), (.13, -.1, .22), (.01, .12, .25)):
        with at(x, y, .14, s=s):
            bun('dough', drip=None)


@tuning('organdonor', 'white', 'chrome')
def _():
    fuse('meat', (-.07, .05, .2, (.11, .12, .08)), (.07, .04, .2, (.1, .12, .08)), (0, -.1, .2, (.09, .12, .07)), voxel=.014, amp=.05)
    tube([(-.05, .15, .22), (-.1, .25, .22), (-.2, .25, .2)], .028, 'redD'), tube([(.05, .14, .22), (.09, .24, .22)], .026, 'fleshL')
    box(.16, -.16, .2, .17, .055, .05, 'red', bevel=.012), box(.16, -.16, .201, .055, .17, .05, 'red', bevel=.012)


@tuning('stockmaster', 'wood', 'copper')
def _():
    lathe([(.17, 0), (.19, .02), (.19, .24), (.2, .26)], 'steel', y=-.22, z=.18)
    cyl(0, .04, .18, .18, .03, 'soup', axis='y')
    for s in (-1, 1):
        tube([(s * .19, -.02, .2), (s * .27, -.02, .2), (s * .27, -.1, .2), (s * .19, -.1, .2)], .02, 'dark')
    poly([(-.14, .1), (-.16, .24), (-.07, .17), (0, .27), (.07, .17), (.16, .24), (.14, .1)], .2, .05, 'gAmber', bevel=.01)


@tuning('smashjar', 'dark', 'brass')
def _():
    poly(rr(.28, .32, .06), .15, .08, 'glassD', x=-.06, y=-.05, bevel=.02)
    for x, y in ((-.12, -.13), (.0, -.14), (-.07, -.05), (-.14, -.03), (.02, -.04)):
        cyl(x, y, .22, .04, .025, 'brass', bevel=.006, seg=24)
    for pts in ([(.02, .08), (-.04, .0), (.01, -.06), (-.06, -.14)], [(-.04, .0), (-.14, .03)]):
        tube([(x, y, .245) for x, y in pts], .01, 'gWhite', smooth=False)
    with at(.12, .13, .27, rot=52):
        box(0, .02, 0, .12, .2, .1, 'steel', bevel=.02)
        cyl(.18, .02, 0, .024, .28, 'wood', axis='x')


@tuning('graveyard', 'plumD', 'steel')
def _():
    poly(soft([(-.14, -.2), (.14, -.2), (.14, .08), (.08, .2), (-.08, .2), (-.14, .08)], 3), .17, .08, 'boneD', bevel=.025)
    for s in (-1, 1):  # crossed fork and spoon on the stone
        with at(0, .03, .22, rot=s * 35):
            box(0, 0, 0, .02, .2, .012, 'dark', bevel=.003), box(0, .1, 0, .05, .05, .012, 'dark', bevel=.006)
    for x, y in ((-.22, -.2), (.2, -.21), (-.1, -.23), (.08, -.23)):
        ball(x, y, .18, (.07, .04, .04), 'moss')
    poly(soft([(.03, .09), (-.04, .06), (-.07, 0), (-.04, -.06), (.03, -.09), (-.01, 0)], 3), .18, .03, 'gAmber', x=.23, y=.2, bevel=.006)


@tuning('haggler', 'pRed')
def _():
    tube([(0, -.2, .18), (0, .18, .18)], .022, 'brass'), box(0, -.22, .18, .2, .04, .08, 'brass', bevel=.01)
    with at(0, .15, .2, rot=10):
        box(0, 0, 0, .46, .03, .03, 'brass', bevel=.008)
        for s in (-1, 1):
            for k in (-1, 1):
                tube([(s * .21, 0, .01), (s * .21 + k * .07, -.17 + s * .0, .01)], .006, 'steel')
            lathe([(.02, 0), (.09, .04), (.1, .055)], 'copper', x=s * .21, y=-.22, z=0)
        cyl(-.21, -.15, .02, .045, .03, 'gAmber', bevel=.008), ball(.21, -.13, .02, .045, 'pepper')
    ball(0, .2, .2, .035, 'brass')


@tuning('shielddrill', 'teal', 'chrome')
def _():
    for s in (-1, 1):
        with at(s * .11, .0, .17 + .03 * (s > 0), rot=-s * 10):
            poly([(-.12, .15), (0, .19), (.12, .15), (.11, -.05), (0, -.18), (-.11, -.05)], 0, .05, 'steel' if s < 0 else 'red', bevel=.016)
            poly([(-.075, .1), (0, .13), (.075, .1), (.07, -.03), (0, -.115), (-.07, -.03)], .03, .02, 'dark' if s < 0 else 'pCream', bevel=.006)
    poly([(-.1, .0), (.0, .07), (.1, .0), (.1, -.04), (0, .03), (-.1, -.04)], .28, .03, 'gAmber', y=-.24, bevel=.006)


@tuning('stalebread', 'suede', 'steel')
def _():
    fuse('crust', ([(-.18, -.06, .2), (0, .02, .22), (.18, .08, .2)], .1, .1), voxel=.018, amp=.05)
    for x, y in ((-.1, -.02), (0, .03), (.1, .07)):
        tube([(x - .05, y + .05, .3), (x + .04, y - .04, .3)], .016, 'crumb')
    for x, y, r in ((-.16, .0, .03), (.12, .0, .035), (.02, -.05, .025), (.2, .12, .025)):
        ball(x, y, .29, (r, r, .014), 'moss')
    tube([(-.2, -.2, .18), (-.1, -.13, .18), (-.14, -.22, .18)], .012, 'dark', smooth=False), tube([(.06, -.14, .18), (.13, -.2, .18), (.18, -.12, .18)], .012, 'dark', smooth=False)


@tuning('sharpening', 'wood', 'steel')
def _():
    with at(0, -.09, .17, rot=12):
        box(0, 0, 0, .44, .15, .09, 'boneD', bevel=.018)
        for s in (-1, 1):
            box(s * .2, 0, 0, .04, .17, .1, 'brass', bevel=.01)
    with at(.0, .07, .26, rot=62):
        ground([(-.04, -.06), (-.05, .12), (-.01, .26)], [(.04, -.06), (.055, .12), (.0, .265)], 0, .03, 'steel', 'chrome')
        cyl(0, -.15, .015, .03, .17, 'red', axis='y', bevel=.008)
    for x, y, r in ((.17, .1, .05), (.24, .0, .035), (.1, .2, .03)):
        poly(star_pts(r, r * .3, 4), .3, .015, 'gAmber', x=x, y=y, bevel=.002)


@tuning('whisperer', 'leather')
def _():
    fuse('bone', (0, -.09, .19, (.12, .09, .04)), (-.07, -.13, .19, (.055, .055, .035)), (.07, -.13, .19, (.055, .055, .035)), voxel=.011)
    for x, y, a in ((-.17, .02, 24), (-.065, .1, 8), (.065, .1, -8), (.17, .02, -24)):
        ball(x, y, .19, (.045, .06, .032), 'bone', rot=a)
    for r in (.07, .12):
        tor(.13, .18, .18, r, .013, 'gGreen', arc=80, start=5)


@tuning('cando', 'gun', 'red')
def _():
    lathe([(.14, 0), (.15, .01), (.15, .3), (.14, .31)], 'chrome', y=-.2, z=.18)
    lathe([(.153, .06), (.153, .25)], 'pRed', y=-.2, z=.18, bevel=0)
    tor(0, .1, .18, .145, .016, 'chrome', axis='y')
    with at(0, -.045, .34):  # a flexed arm for a label
        fuse('fleshL', ([(-.08, -.04, 0), (.02, -.05, .01), (.05, .03, 0)], .026, .024), (-.03, -.02, .01, (.04, .034, .026)), (.05, .05, 0, .03), voxel=.008)
    with at(.0, .16, .2, rot=-16):
        cyl(0, .04, 0, .13, .02, 'steel', axis='y', bevel=.005)


@tuning('longsimmer', 'redD', 'copper')
def _():
    lathe([(.16, 0), (.2, .03), (.21, .15), (.22, .17)], 'gun', y=-.16, z=.18)
    lathe([(.2, 0), (.17, .06), (.03, .1)], 'copper', y=.02, z=.18, soft=True)
    ball(0, .14, .18, .028, 'brass')
    for x, s in ((-.12, .2), (0, .24), (.12, .2)):
        flame(x, -.21, s, .2, 0)
    for s in (-1, 1):
        tube([(s * .06, .2, .2), (s * .12, .25, .2), (s * .08, .3, .2)], .012, 'cream', r_end=.004)
