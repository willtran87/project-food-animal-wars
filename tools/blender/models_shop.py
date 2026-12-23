"""Gear that works on the shop, salvage, patches, and the tunings sold in rounds 3 and 10."""
from parts import *


@item('tipjar')
def _():
    vessel([(.3, 0), (.38, .06), (.38, 1.02), (.3, 1.2), (.3, 1.3)], 0, -.92, .2, None)
    for i in range(30):  # coins pile up from the bottom, against the front of the glass
        x = (-.24, .02, .25, -.12, .15)[i % 5] + .03 * math.sin(i * 1.9)
        with at(x, -.76 + (i // 5) * .15 + .03 * math.cos(i * 2.7), .56 - abs(x) * .5 + (i % 3) * .015, rot=i * 47, rx=-22 + (i % 4) * 11, ry=x * 60):
            cyl(0, 0, 0, .1, .035, ('brass', 'steel', 'brass', 'copper')[i % 4], bevel=.01, seg=28)
            cyl(0, 0, .02, .062, .012, ('copper', 'gun', 'copper', 'brass')[i % 4], bevel=.004, seg=24)
    for x, y, a in ((.08, .1, -16), (-.12, .02, 24)):
        poly(rr(.2, .34, .02), .58, .015, 'lime', x=x, y=y, rot=a, bevel=.004)
        cyl(x, y, .592, .05, .008, 'leafD', bevel=0)
    label(0, -.7, .2, .42, .24, 'cream', 46)
    text(0, -.7, .635, 'TIPS', .17, 'ink')
    label(0, -.84, .2, .425, .03, 'red', 46)
    label(0, -.56, .2, .425, .03, 'red', 46)
    cyl(0, .42, .2, .35, .12, 'steel', axis='y', bevel=.025)
    with merged():
        for i in range(11):
            a = math.radians(-75 + i * 15)
            box(.35 * math.sin(a), .42, .2 + .35 * math.cos(a), .02, .1, .03, 'gun', bevel=.004)
    box(0, .485, .2, .24, .03, .07, 'ink', bevel=.008)
    with at(.02, .66, .24, rot=-14):  # one more on its way in
        cyl(0, 0, 0, .15, .05, 'brass', bevel=.014)
        tor(0, 0, .026, .12, .012, 'copper')
        poly(star_pts(.08, .035), .035, .014, 'copper', bevel=0)
    tube([(-.3, .4, .3), (-.42, .2, .28), (-.4, -.1, .28)], .022, 'steel')


def card(m, edge, w=.6, h=.8, z=.12, rot=0, x=0, y=0):
    """Stiff ration card with a rounded edge and a hole for the string."""
    with at(x, y, 0, rot=rot):
        poly(rr(w, h, .07), z, .05, edge, bevel=.015)
        poly(rr(w - .05, h - .05, .055), z + .02, .04, m, bevel=.01)


@item('punchcard')
def _():
    card('pCream', 'crust', .74, .56, rot=9, x=.05, y=-.08)
    with at(.05, -.08, 0, rot=9):
        box(0, .19, .165, .64, .09, .012, 'pRed', bevel=.003)
        for i in range(5):
            for j in range(2):
                x, y = -.26 + i * .13, .06 - j * .17
                done = i + j * 5 < 6
                cyl(x, y, .162, .05, .012, 'ink' if done else 'pAmber', bevel=.002, seg=24)
                if not done:
                    cyl(x, y, .168, .036, .01, 'pCream', bevel=0, seg=24)
    with at(-.14, .2, .3, rot=-34):  # the conductor's punch
        for s in (-1, 1):
            tube([(s * .03, .12, 0), (s * .1, .0, .01), (s * .13, -.2, .01), (s * .08, -.36, 0)], .042, 'chrome' if s < 0 else 'steel', r_end=.034)
            tube([(s * .115, -.1, .02), (s * .13, -.22, .02), (s * .09, -.33, .02)], .054, 'red')
        box(0, .2, 0, .15, .2, .12, 'gun', bevel=.03)
        cyl(0, .1, .06, .055, .05, 'brass', bevel=.012)
        cyl(0, .28, .02, .04, .1, 'chrome', axis='y', bevel=.008)
    for x, y in ((.36, .3), (.42, .2), (.3, .38)):
        cyl(x, y, .1, .035, .02, 'pCream', bevel=.003, seg=18)


@item('mealpass')
def _():
    card('pRedD', 'brass', .62, .78, rot=-8)
    with at(0, 0, 0, rot=-8):
        tube([(*p, .165) for p in rr(.5, .66, .05)], .012, 'brass', closed=True, smooth=False)
        cyl(0, .06, .18, .2, .05, 'brass', bevel=.015)
        tor(0, .06, .21, .17, .014, 'copper')
        for s in (-1, 1):  # crossed fork and knife
            with at(0, .06, .22, rot=s * 40):
                box(0, -.05, 0, .026, .2, .025, 'chrome', bevel=.006)
                if s > 0:
                    for k in (-1, 0, 1):
                        box(k * .022, .09, 0, .012, .1, .02, 'chrome', bevel=.003)
                    box(0, .045, 0, .06, .025, .02, 'chrome', bevel=.005)
                else:
                    poly(soft([(-.02, 0), (.03, 0), (.035, .1), (.0, .16), (-.02, .1)], 3), 0, .022, 'chrome', y=.02, bevel=.005)
        for i in range(3):
            poly(star_pts(.05, .022), .18, .02, 'gAmber', x=-.14 + i * .14, y=-.24, bevel=.004)
        box(0, .33, .18, .16, .035, .03, 'ink', bevel=.008)
    tube([(-.02, .36, .2), (-.2, .46, .16), (-.4, .34, .14), (-.44, .06, .12), (-.4, -.2, .1)], .02, 'red')
    ball(-.4, -.24, .12, .045, 'brass')


@item('cooler')
def _():
    box(0, -.06, .18, 1.72, .74, .36, 'white', bevel=.07)
    box(0, -.06, .3, 1.5, .52, .2, 'tealD', bevel=.04)
    for s in (-1, 1):
        box(s * .8, -.06, .24, .16, .8, .4, 'red', bevel=.04)
        for y in (-.3, .18):
            screws([(s * .8, y)], .45, .036, 'chrome')
        tube([(s * .86, -.24, .3), (s * .95, -.2, .3), (s * .95, .1, .3), (s * .86, .14, .3)], .035, 'dark')
    for i in range(20):  # crushed ice
        rock(random.uniform(-.64, .64), random.uniform(-.26, .14), .39 + random.uniform(-.02, .03), random.uniform(.06, .1), 'ice', jitter=.22)
    # what it is growing
    fuse('fleshD', (-.22, -.04, .46, (.22, .17, .14)), (.02, .0, .47, (.15, .15, .13)), (-.06, -.14, .45, (.14, .1, .1)), voxel=.018, amp=.06, freq=7)
    for pts in ([(-.38, .02), (-.24, .06), (-.12, -.04)], [(-.24, .06), (-.14, .12)], [(-.06, -.1), (.06, -.02), (.12, .06)]):
        tube([(x, y, .6 - abs(x + .1) * .16) for x, y in pts], .016, 'jam', r_end=.007)
    ball(-.2, -.06, .59, .045, 'gRed')
    hose([(.1, .06, .5), (.3, .2, .52), (.5, .06, .48), (.62, .1, .44)], .036, 'copper', 'brass')
    gauge(.46, -.12, .48, .1, 'chrome', a=-30)
    box(0, .36, .2, 1.5, .12, .3, 'white', bevel=.035)  # lid folded back
    for x in (-.4, .4):
        box(x, .33, .37, .2, .1, .04, 'steel', bevel=.012)
    box(0, .37, .365, .22, .07, .02, 'red', bevel=.004)
    box(0, .37, .366, .07, .16, .02, 'red', bevel=.004)
    box(0, -.445, .22, .3, .04, .1, 'gCyan', bevel=.01)


@item('magnet')
def _():
    with at(0, .2, .22):
        tube([(-.3, -.36, 0), (-.3, .02, 0), (-.2, .3, 0), (0, .42, 0), (.2, .3, 0), (.3, .02, 0), (.3, -.36, 0)], .15, 'red')
        for s in (-1, 1):
            cyl(s * .3, -.42, 0, .165, .2, 'chrome', axis='y', bevel=.02)
            cyl(s * .3, -.3, 0, .17, .04, 'ink', axis='y', bevel=.008)
            tube([(s * .3, -.24, .14), (s * .3, .02, .15), (s * .2, .26, .15)], .014, 'gWhite', r_end=.005)
        helix(0, .3, .56, 0, .19, .026, 6, 'copper')
        cyl(0, .5, 0, .15, .2, 'dark', axis='y', bevel=.02)
        tor(0, .66, 0, .1, .03, 'steel')
        cord([(-.16, .44, .06), (-.38, .4, .06), (-.42, .1, .04), (-.34, -.1, .1)], .026)
    for i, (x, y, r) in enumerate(((-.28, -.42, .1), (-.1, -.5, .08), (.12, -.46, .09), (.3, -.44, .1), (-.18, -.62, .08), (.06, -.66, .1), (.26, -.64, .07), (-.34, -.62, .06))):  # its catch
        k = i % 4
        if k == 0:
            gear(x, y, .24 + i * .01, r, 9, 'rust', .06, i * 23, 'brass')
        elif k == 1:
            with at(x, y, .26, rot=i * 41):
                cyl(0, 0, 0, r * .5, r * 2, 'steel', axis='y', bevel=.01)
                cyl(0, r, 0, r * .85, r * .7, 'gun', axis='y', seg=6, bevel=.012)
        elif k == 2:
            with at(x, y, .27, rot=i * 57):
                box(0, 0, 0, r * 2, r * 1.5, .03, 'teal', bevel=.008)
                rivets([(-r * .6, 0), (r * .6, 0)], .02, .018)
        else:
            tor(x, y, .26, r * .7, r * .3, 'copper')
    for x, a in ((-.38, 14), (0, 0), (.36, -16)):
        tube([(x, -.72, .2), (x + a * .003, -.8, .2), (x, -.9, .2)], .018, 'gCyan', r_end=.006)


def pot(m, rim, rx, ry, soup, foam):
    """Open pot seen from above."""
    pts = lambda k: [(rx * k * math.cos(t), ry * k * math.sin(t)) for t in (math.tau * i / 64 for i in range(64))]
    poly(pts(1), .12, .24, m, bevel=.07)
    tube([(*p, .27) for p in pts(.97)], .05, rim, closed=True, smooth=False)
    poly(pts(.86), .25, .04, soup, bevel=.005)
    tube([(*p, .275) for p in pts(.83)], .016, foam, closed=True, smooth=False)


@item('slop')
def _():
    pot('dark', 'steel', .84, .42, 'brine', 'cream')
    for s in (-1, 1):
        tube([(s * .82, -.14, .26), (s * .95, -.1, .3), (s * .95, .1, .3), (s * .82, .14, .26)], .04, 'red')
        rivets([(s * .82, -.14), (s * .82, .14)], .33, .03, 'brass')
    gear(-.44, .08, .31, .14, 9, 'rust', .06, 12, 'brass')  # half melted gear
    with at(.1, -.12, .32, rot=28):
        box(0, 0, 0, .3, .1, .05, 'steel', bevel=.015)
        bolts([(-.1, 0), (.1, 0)], .035, .026, 'brass')
    fuse('fleshL', ([(.36, .16, .3), (.5, .06, .32), (.6, .14, .3)], .06, .03), voxel=.016)
    femur(-.24, -.2, -.02, -.04, .035, .32)
    ball(.42, -.12, .31, .07, 'white')
    ball(.425, -.13, .37, .032, 'leafD')
    for x, y, r in ((-.6, -.1, .05), (-.1, .2, .07), (.24, .1, .05), (.02, .06, .035), (.6, -.06, .045), (-.3, .24, .035)):
        ball(x, y, .29, (r, r, r * .7), 'lime')
        shine(x - r * .3, y + r * .35, .29 + r * .62, r * .28, r * .18, 30)
    with at(-.62, .2, .34, rot=-52):  # ladle
        cyl(0, .06, .04, .026, .44, 'steel', axis='y')
        ball(0, -.18, 0, (.1, .1, .05), 'chrome')
    drips(.5, -.34, .26, .3, [(-.08, .1), (.08, .06)], 'brine', .035)


@item('stew')
def _():
    lathe([(.7, 0), (.86, .1), (.93, .26), (.94, .32), (.84, .33), (.78, .24)], 'copper', z=.02, axis='z', bevel=.01, seg=80)
    tor(0, 0, .3, .9, .04, 'brass')
    cyl(0, 0, .24, .81, .05, 'soup', bevel=.005, seg=72)
    for r, a0 in ((.62, 0), (.44, 1.3), (.27, 2.4)):  # it stirs itself
        tube([(r * (1 - i * .012) * math.cos(a0 + i * .24), r * (1 - i * .012) * math.sin(a0 + i * .24), .275) for i in range(20)], .026, 'syrup', r_end=.006)
    for i in range(8):
        a = math.tau * i / 8 + .2
        bolts([(.9 * math.cos(a), .9 * math.sin(a))], .37, .034, 'steel')
    for x, y, r, m in ((-.44, .3, .13, 'peach'), (.46, .24, .11, 'pepper'), (-.36, -.42, .12, 'lime'), (.3, -.5, .1, 'peach'), (.02, .58, .09, 'plum'), (.6, -.12, .08, 'lime')):
        lump(x, y, .28, (r, r * .85, r * .55), m, .14, 2.5, sub=4)
    for x, y, a in ((-.62, -.06, 30), (.2, .4, -50), (.52, .5, 14)):
        veg(x, y, .3, .5, a)
    cyl(0, 0, .28, .2, .12, 'dark', bevel=.03)
    lens(0, 0, .36, .13, 'gAmber', 'brass', 8)
    for a in range(0, 360, 120):  # stirring arms
        t = math.radians(a + 20)
        tube([(.16 * math.cos(t), .16 * math.sin(t), .34), (.4 * math.cos(t + .25), .4 * math.sin(t + .25), .34), (.56 * math.cos(t + .6), .56 * math.sin(t + .6), .28)], .03, 'chrome', r_end=.05, flat=.6)
    for s in (-1, 1):
        tube([(s * .9, -.16, .24), (s * .985, -.12, .26), (s * .985, .12, .26), (s * .9, .16, .24)], .045, 'dark')


@item('coupons')
def _():
    for i, (m, a, x, y) in enumerate((('pRed', -26, -.14, -.02), ('pAmber', -8, -.04, .02), ('pCream', 10, .07, .02), ('pButter', 27, .17, -.03))):
        with at(x, y, .05 + i * .045, rot=a):
            n, w, h, pts = 7, .4, .68, []
            for k in range(n * 2 + 1):  # stamped edge
                pts.append((-w / 2 + w * k / (n * 2), h / 2 - (.018 if k % 2 else 0)))
            for k in range(n * 2 + 1):
                pts.append((w / 2 - w * k / (n * 2), -h / 2 + (.018 if k % 2 else 0)))
            poly(pts, .05, .03, m, bevel=.006)
            if i == 3:
                box(0, .2, .068, .3, .1, .01, 'pRed', bevel=.002)
                poly(star_pts(.12, .055), .07, .02, 'brass', y=-.02, bevel=.005)
                for k in range(3):
                    box(0, -.17 - k * .045, .068, .26, .014, .008, 'ink', bevel=0)
    with at(.05, -.34, .32, rot=14):  # spring clip
        box(0, 0, 0, .5, .13, .08, 'steel', bevel=.03)
        box(0, -.03, .045, .38, .04, .02, 'gun', bevel=.006)
        for s in (-1, 1):
            tube([(s * .12, .04, .04), (s * .15, .16, .08), (s * .08, .17, .09), (s * .07, .05, .05)], .016, 'chrome')
        screws([(-.19, 0), (.19, 0)], .05, .026, 'brass')


@item('sealed')
def _():
    box(0, 0, .16, 1.76, 1.7, .32, 'oliveD', bevel=.06)
    for x in (-.62, .62):
        box(x, 0, .19, .2, 1.76, .34, 'olive', bevel=.04)
    seam(rr(1.6, 1.54, .06), .325, 'ink', .014)
    for s in (-1, 1):  # straps
        box(0, s * .46, .33, 1.8, .13, .05, 'leather', bevel=.015)
        stitches([(-.84, s * .5), (.84, s * .5)], .36, 'cream', .08, .009)
        stitches([(-.84, s * .42), (.84, s * .42)], .36, 'cream', .08, .009)
        box(s * .3, s * .46, .37, .16, .19, .04, 'brass', bevel=.012)
        box(s * .3, s * .46, .39, .09, .1, .03, 'leatherD', bevel=.006)
    text(0, .7, .335, 'OPEN LAST', .16, 'cream')
    cyl(0, 0, .37, .34, .07, 'pepper', bevel=.03, seg=40)  # wax seal
    drips(-.02, -.26, .37, .3, [(-.08, .1), (.1, .14)], 'pepper', .05)
    tor(0, 0, .41, .24, .024, 'jam')
    poly(star_pts(.18, .08), .41, .04, 'jam', bevel=.012)
    tube([(-.86, .1, .32), (-.4, .06, .37), (.4, -.06, .37), (.86, -.1, .32)], .026, 'cream')
    for x, y, m in ((-.62, -.72, 'gAmber'), (.62, .72, 'gGreen')):
        box(x, y, .37, .12, .06, .03, m, bevel=.01)
    corners_ = [(sx * .84, sy * .8) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in corners_:
        box(x, y, .2, .16, .16, .3, 'steel', bevel=.04)
        bolts([(x, y)], .36, .04, 'chrome')


@item('timer')
def _():
    lathe([(.1, 0), (.26, .06), (.38, .22), (.4, .38), (.4, .44)], 'white', y=-.46, z=.18, soft=True)
    lathe([(.4, 0), (.4, .05), (.36, .24), (.24, .4), (.08, .47), (.01, .475)], 'butter', y=-.0, z=.18, soft=True)
    cyl(0, -.01, .18, .415, .05, 'brass', axis='y', bevel=.012)
    with merged():
        for i in range(17):
            a = math.radians(-80 + i * 10)
            box(.4 * math.sin(a), -.075, .18 + .4 * math.cos(a), .012, .07 if i % 4 == 0 else .04, .015, 'ink', bevel=0)
    poly([(-.04, 0), (.04, 0), (0, .09)], .6, .03, 'gRed', y=.02, bevel=.004)
    lens(0, -.25, .5, .09, 'gAmber', 'steel', 4)
    cyl(0, .45, .18, .05, .05, 'steel', axis='y', bevel=.01)
    for s in (-1, 1):
        cyl(s * .2, -.44, .14, .05, .07, 'dark', axis='y', bevel=.015)
    shine(-.18, .22, .43, .035, .07, 24)


@item('mother')
def _():
    lathe([(.8, 0), (.9, .08), (.93, .22), (.93, .28), (.85, .28), (.82, .2)], 'glass', z=.0, axis='z', bevel=.01, seg=72)
    tor(0, 0, .28, .9, .05, 'steel')
    fuse('dough', (0, 0, .22, (.74, .72, .22)), (-.34, .28, .34, (.34, .3, .24)), (.3, .32, .32, (.32, .3, .22)), (.38, -.26, .34, (.34, .32, .24)), (-.28, -.32, .32, (.36, .3, .22)), (0, 0, .42, (.32, .3, .22)),
         ([(.5, .5, .3), (.72, .72, .24), (.82, .62, .2)], .13, .05), ([(-.56, -.44, .3), (-.78, -.62, .22), (-.72, -.8, .18)], .13, .05), voxel=.03, amp=.05, freq=4)
    for x, y, z, r in ((-.5, .06, .42, .1), (.1, .46, .44, .12), (.52, .04, .46, .11), (-.06, -.46, .44, .1), (.3, -.5, .44, .07), (-.4, .5, .46, .07), (.0, .26, .56, .06), (-.24, .02, .56, .07)):  # breathing bubbles
        ball(x, y, z, (r, r, r * .7), 'crumb')
        shine(x - r * .3, y + r * .36, z + r * .6, r * .26, r * .16, 30)
    cyl(.02, -.04, .56, .2, .1, 'dark', bevel=.025)
    lens(.02, -.04, .62, .13, 'gRed', 'brass', 6)
    hose([(.18, -.06, .6), (.5, -.2, .62), (.76, -.44, .4), (.84, -.3, .26)], .042, 'redD', 'brass')
    hose([(-.16, .02, .6), (-.5, .2, .62), (-.78, .4, .4), (-.86, .2, .26)], .042, 'copper', 'brass')
    scatter(0, 0, .5, .5, .5, 14, .02, 'white', 'ball')


# ------------------------------------------------------------------ patches
def patch(cloth, thread, badge):
    """Sewn shoulder patch, folded a little at one corner."""
    poly(soft([(-.4, .38), (0, .43), (.4, .38), (.42, 0), (.34, -.3), (0, -.45), (-.34, -.3), (-.42, 0)], 4), .08, .1, 'ink', bevel=.03)
    out = soft([(-.36, .34), (0, .39), (.36, .34), (.38, 0), (.3, -.27), (0, -.41), (-.3, -.27), (-.38, 0)], 4)
    poly(out, .13, .06, cloth, bevel=.02)
    stitches([(px * .9, py * .9) for px, py in out] + [(out[0][0] * .9, out[0][1] * .9)], .165, thread, .06, .011)
    badge()
    for x, y, a in ((.36, .36, 40), (-.37, -.2, 200)):  # loose threads
        t = math.radians(a)
        tube([(x, y, .16), (x + .06 * math.cos(t), y + .06 * math.sin(t), .18), (x + .08 * math.cos(t + .8), y + .1 * math.sin(t + .8), .14)], .009, thread, r_end=.004)


@item('patchtoast')
def _():
    def badge():
        slice_(0, .0, .2, .5, .07)
        poly(soft([(0, .13), (.12, .02), (0, -.13), (-.12, .02)], 2), .245, .02, 'butter', y=.02, bevel=.008)
        bolts([(-.15, .13), (.15, .13), (-.13, -.15), (.13, -.15)], .26, .024, 'brass')
    patch('cloth', 'cream', badge)


@item('patchberry')
def _():
    def badge():
        for x, y in ((-.1, .02), (.1, .02), (0, .14), (0, -.12)):
            ball(x, y, .2, (.115, .115, .07), 'berry')
            shine(x - .035, y + .04, .265, .028, .018, 30)
        for s in (-1, 1):  # wings
            poly([(s * .1, .06), (s * .33, .2), (s * .3, .06), (s * .31, -.06), (s * .22, -.02), (s * .16, -.1)][::s], .18, .04, 'plum', bevel=.01)
        veg(0, .27, .2, .34, 10)
    patch('plumD', 'berryL', badge)


@item('patchsushi')
def _():
    def badge():
        cyl(0, .02, .19, .23, .08, 'nori', bevel=.015)
        cyl(0, .02, .2, .2, .08, 'rice', bevel=.02)
        cyl(0, .02, .21, .1, .08, 'salmon', bevel=.02)
        for a in range(3):
            t = a * 2.1 + .4
            ball(.05 * math.cos(t), .02 + .05 * math.sin(t), .255, .03, 'roe')
        for s in (-1, 1):
            tube([(s * .33, -.12, .18), (s * .2, -.24, .19), (0, -.27, .19)], .02, 'gCyan', r_end=.01)
    patch('navy', 'cream', badge)


@item('fleetpass')
def _():
    with at(0, -.03, 0, rot=-6):
        poly(rr(.72, .72, .1), .1, .1, 'dark', bevel=.03)
        poly(rr(.62, .62, .07), .15, .06, 'steel', bevel=.015)
        for i, m in enumerate(('bread', 'berry', 'salmon')):  # the three crews
            a = math.radians(90 + i * 120)
            x, y = .145 * math.cos(a), .145 * math.sin(a)
            cyl(x, y, .2, .125, .06, 'brass', bevel=.012, seg=32)
            ball(x, y, .22, (.095, .095, .045), m)
        cyl(0, 0, .22, .055, .05, 'dark', seg=6, bevel=.01)
        ball(0, 0, .25, .03, 'gWhite')
        screws([(sx * .27, sy * .27) for sx in (-1, 1) for sy in (-1, 1)], .185, .026, 'chrome')
    tube([(.0, .34, .12), (.1, .44, .14), (.3, .42, .12), (.42, .28, .1)], .022, 'red')
    box(0, .34, .16, .16, .07, .05, 'brass', bevel=.015)


@item('straytag')
def _():
    with at(.02, -.08, .14, rot=16):
        poly(rr(.44, .62, .16), 0, .06, 'steel', bevel=.02)
        tube([(*p, .035) for p in rr(.39, .57, .14)], .013, 'chrome', closed=True, smooth=False)
        cyl(0, .22, .02, .05, .05, 'ink', bevel=0)
        for i, w in enumerate((.26, .2, .28)):
            box(0, .09 - i * .09, .035, w, .028, .012, 'ink', bevel=0)
        tube([(-.16, -.2, .04), (.02, -.02, .042), (.12, .14, .04)], .018, 'rust', smooth=False)  # scored out
        ball(.1, -.22, .03, (.05, .04, .015), 'jam')
    with at(-.12, .04, .08, rot=-22):
        poly(rr(.4, .56, .15), 0, .05, 'rust', bevel=.02)
    for i in range(13):  # ball chain
        a = math.radians(200 - i * 17)
        ball(.02 + .36 * math.cos(a), .16 + .25 * math.sin(a), .16, .03, 'chrome', sub=3)


# ------------------------------------------------------------------ class gear made from two parts
@item('crunch')
def _():
    with at(0, 0, 0, s=(1, .5, 1)):
        lathe([(.7, 0), (.92, .06), (.95, .1), (.9, .11), (.68, .06)], 'dark', z=.0, axis='z')
    for x, y, s, a in ((-.56, .06, .4, 18), (.1, -.1, .4, -24), (.6, .1, .36, 40), (.06, .26, .24, 10), (-.2, -.26, .22, -12)):
        with at(x, y * .85, .22, rot=a, rx=14, ry=12):
            box(0, 0, 0, s, s * .92, s, 'crust', bevel=.045)
            box(0, 0, s * .48, s * .82, s * .76, .04, 'bread', bevel=.02)
            fuse('butter', (0, 0, s * .52, (s * .4, s * .36, .05)), ([(s * .2, 0, s * .5), (s * .46, -.03, s * .3), (s * .5, -.06, 0)], .05, .025), voxel=.016)
            for q in range(4):
                b = math.radians(q * 90 + 45)
                cone(s * .76 * math.cos(b), s * .7 * math.sin(b), 0, .045, s * .5, 'brass', rot=q * 90 - 45, seg=8)
            cone(0, 0, s * .72, .04, s * .34, 'chrome', axis='z', seg=8)
    drips(.1, -.3, .16, .9, [(-.3, .08), (.05, .1), (.3, .07)], 'butter', .035)


@item('nighteye')
def _():
    tube([(-.96, .06, .06), (-.8, .14, .14), (0, .2, .12), (.8, .14, .14), (.96, .06, .06)], .15, 'plumD', flat=.4)
    stitches([(-.86, .19), (-.4, .27), (0, .29), (.4, .27), (.86, .19)], .2, 'berryL', .07, .009)
    fuse('plum', (-.42, -.02, .2, (.42, .4, .2)), (.42, -.02, .2, (.42, .4, .2)), (0, 0, .18, (.24, .16, .14)), voxel=.026, amp=.04, freq=6)
    for s in (-1, 1):
        cyl(s * .42, -.02, .34, .33, .12, 'gun', bevel=.03)
        with merged():
            for i in range(14):
                a = math.tau * i / 14
                box(s * .42 + .33 * math.cos(a), -.02 + .33 * math.sin(a), .35, .035, .05, .1, 'gun', rot=math.degrees(a), bevel=.008)
        ball(s * .42, -.02, .37, (.26, .26, .12), 'gViolet')
        poly([(0, .2), (.05, 0), (0, -.2), (-.05, 0)], .49, .02, 'ink', x=s * .42, y=-.02, bevel=.004)  # slit pupil
        tor(s * .42, -.02, .42, .265, .03, 'brass')
        shine(s * .42 - .12, .1, .48, .05, .03, 40)
        for x, y, r in ((.78, .24, .075), (.86, .13, .06), (.72, .33, .05)):  # elderberries feed the lenses
            ball(s * x, y, .26, r, 'berry')
        tube([(s * .7, .22, .3), (s * .6, .3, .36), (s * .5, .27, .42)], .022, 'leafD')
    for s in (-1, 1):
        cone(s * .2, .36, .16, .06, .22, 'plum', rot=-s * 14, seg=14)


@item('hotroe')
def _():
    lathe([(.24, 0), (.3, .05), (.3, 1.0), (.24, 1.08)], 'glassD', x=-.56, z=.2, axis='x')
    for i in range(17):  # roe packed in the chamber
        x = -.42 + (i % 6) * .165 + (.08 if i // 6 % 2 else 0)
        y = (-.15, .02, .17)[i // 6]
        r = .095 if i % 3 else .11
        z = .5 if i // 6 == 1 else .43
        ball(x, y, z, r, 'roe' if i % 4 else 'lime')
        shine(x - r * .3, y + r * .36, z + r * .86, r * .26, r * .17, 35)
    for x in (-.58, .54):
        cyl(x, 0, .22, .33, .1, 'steel', axis='x', bevel=.025)
        bolts([(x, -.18), (x, 0), (x, .18)], .54, .03, 'brass')
    cyl(-.76, 0, .22, .07, .3, 'chrome', axis='x')
    cyl(-.91, 0, .22, .24, .07, 'red', axis='x', bevel=.025)
    lathe([(.24, 0), (.13, .12), (.1, .24), (.14, .28), (.1, .32)], 'dark', x=.58, z=.22, axis='x')
    cyl(.92, 0, .22, .08, .03, 'gGreen', axis='x', bevel=.004)
    for s in (-1, 1):
        hose([(-.5, s * .3, .26), (-.1, s * .41, .28), (.34, s * .4, .28), (.52, s * .28, .26)], .034, 'tealD', 'brass')
    veg(.24, .36, .34, .42, -70)


# ------------------------------------------------------------------ tunings: a brass-framed recipe plate with a relief
def plate_(m, rim='brass'):
    poly(rr(.88, .88, .1), .05, .1, 'dark', bevel=.03)
    poly(rr(.8, .8, .08), .1, .06, rim, bevel=.02)
    poly(rr(.68, .68, .05), .125, .05, m, bevel=.01)
    screws([(sx * .345, sy * .345) for sx in (-1, 1) for sy in (-1, 1)], .145, .035, 'chrome')


def tuning(iid, m, rim='brass'):
    def deco(fn):
        def model():
            plate_(m, rim)
            fn()
        return item(iid)(model)
    return deco


@tuning('frame3', 'teal')
def _():
    poly([(-.22, .2), (0, .27), (.22, .2), (.2, -.06), (0, -.27), (-.2, -.06)], .18, .08, 'cream', bevel=.025)
    box(0, 0, .235, .26, .08, .04, 'gGreen', bevel=.012)
    box(0, 0, .236, .08, .26, .04, 'gGreen', bevel=.012)


@tuning('frame10', 'redD', 'chrome')
def _():
    poly([(-.22, .2), (0, .27), (.22, .2), (.2, -.06), (0, -.27), (-.2, -.06)], .18, .08, 'steel', bevel=.025)
    for y in (-.1, .04):
        poly([(-.13, -.05), (0, .05), (.13, -.05), (.13, .02), (0, .12), (-.13, .02)], .235, .04, 'gAmber', y=y, bevel=.01)


@item('envelope')
def _():
    with at(0, 0, 0, rot=-7):
        poly(rr(.86, .62, .03), .08, .08, 'crumb', bevel=.012)
        poly(rr(.84, .6, .03), .12, .03, 'pCream', bevel=.008)
        poly([(-.41, .29), (.41, .29), (.02, -.05), (-.02, -.05)], .15, .03, 'pCream', bevel=.012)
        for s in (-1, 1):
            tube([(s * .4, -.28, .142), (s * .06, .0, .142)], .009, 'crust', smooth=False)
        cyl(0, -.03, .19, .12, .05, 'pepper', bevel=.022, seg=32)
        ball(.09, -.11, .18, (.05, .04, .025), 'pepper')
        text(0, -.03, .225, '?', .17, 'jam')
    box(.24, .19, .16, .2, .1, .015, 'pRed', rot=-7, bevel=.003)


@tuning('hotline', 'rust')
def _():
    flame(0, .0, .6, .2)
    for s in (-1, 1):
        tube([(s * .2, -.24, .17), (s * .26, -.08, .17), (s * .2, .06, .17), (s * .27, .2, .17)], .02, 'gAmber', r_end=.008)


@tuning('ironstomach', 'tealD')
def _():
    fuse('flesh', ([(-.06, .22, .2), (.08, .12, .2), (.14, -.04, .2), (.02, -.17, .2), (-.16, -.12, .2)], .105, .045), voxel=.018, amp=.03, freq=8)
    for y in (.1, -.04):
        tube([(-.02, y - .02, .28), (.1, y + .03, .31), (.24, y - .01, .24)], .024, 'steel')
    rivets([(.1, .13), (.1, -.01)], .33, .018, 'brass')


@tuning('prickly', 'crust')
def _():
    ball(0, 0, .16, (.13, .13, .1), 'bread')
    for i in range(10):
        a = math.tau * i / 10
        cone(.19 * math.cos(a), .19 * math.sin(a), .2, .035, .17, 'chrome', rot=math.degrees(a) - 90, seg=8)
    cone(0, 0, .3, .04, .14, 'chrome', axis='z', seg=8)


@tuning('knifework', 'dark')
def _():
    for s in (-1, 1):
        with at(0, 0, .17 + (.05 if s > 0 else 0), rot=s * 42):
            ground([(-.035, -.02), (-.045, .16), (-.01, .3)], [(.03, -.02), (.05, .16), (.0, .305)], 0, .035, 'steel', 'chrome')
            cyl(0, -.13, .02, .032, .2, 'red', axis='y', bevel=.008)
            cyl(0, -.03, .02, .042, .03, 'brass', axis='y', bevel=.006)


@tuning('longreach', 'navy')
def _():
    tor(0, 0, .17, .22, .022, 'chrome')
    tor(0, 0, .17, .11, .018, 'chrome')
    for a in range(4):
        with at(0, 0, .18, rot=a * 90):
            box(0, .22, 0, .026, .16, .03, 'gRed', bevel=.006)
    ball(0, 0, .19, .042, 'gRed')


@tuning('coldchain', 'navy', 'steel')
def _():
    for a in range(6):
        with at(0, 0, .18, rot=a * 60):
            box(0, .13, 0, .04, .26, .05, 'gCyan', bevel=.01)
            for s in (-1, 1):
                box(s * .045, .19, 0, .034, .1, .045, 'gCyan', rot=-s * 48, bevel=.008)
    cyl(0, 0, .22, .06, .05, 'gWhite', seg=6, bevel=.01)
    for s in (-1, 1):
        tor(s * .29, 0, .17, .05, .016, 'chrome', squash=1.4)


@tuning('overtime', 'olive')
def _():
    for i in range(3):
        cyl(-.08 + i * .06, -.12 + i * .09, .16 + i * .04, .15, .045, 'brass', bevel=.012, seg=32)
        tor(-.08 + i * .06, -.12 + i * .09, .185 + i * .04, .12, .01, 'copper')
    box(.04, .06, .275, .02, .14, .02, 'ink', bevel=0)
    box(.08, .04, .275, .08, .02, .02, 'ink', bevel=0)


@tuning('rackdeal', 'wood')
def _():
    for x in (-.13, .13):
        for y in (-.13, .13):
            box(x, y, .15, .21, .21, .04, 'cloth', bevel=.012)
    for s in (-1, 1):
        box(s * .27, 0, .19, .05, .58, .1, 'steel', bevel=.012)
        box(0, s * .27, .19, .58, .05, .1, 'steel', bevel=.012)
    text(0, 0, .2, '%', .3, 'gAmber', d=.05)


@tuning('tasting', 'plumD')
def _():
    lathe([(.27, 0), (.28, .03), (.24, .15), (.12, .22), (.02, .235)], 'chrome', y=-.1, z=.12, soft=True)  # covered dish
    box(0, -.12, .2, .62, .045, .12, 'brass', bevel=.015)
    ball(0, .16, .16, .035, 'brass')
    poly(star_pts(.07, .032), .4, .02, 'gAmber', y=0, bevel=.004)


@tuning('lastorders', 'redD')
def _():
    lathe([(.05, .3), (.12, .27), (.15, .12), (.21, .02), (.215, 0), (.19, 0)], 'brass', y=-.13, z=.2, soft=True)
    ball(0, -.15, .22, .045, 'dark')
    cyl(0, .2, .2, .03, .07, 'wood', axis='y')
    for s in (-1, 1):
        for r in (.25, .3):
            tor(0, .0, .17, r, .011, 'gRed', arc=46, start=-23 if s > 0 else 157)


@tuning('doublecrust', 'cloth')
def _():
    slice_(-.06, .05, .16, .42, .06, 8)
    slice_(.07, -.06, .24, .42, .06, -8)
    bolts([(-.05, .05), (.17, .03), (-.03, -.17), (.19, -.18)], .3, .022, 'brass')


@tuning('nightshift', 'plumD', 'chrome')
def _():
    poly(soft([(.06, .27), (-.14, .2), (-.23, 0), (-.14, -.2), (.06, -.27), (-.02, -.14), (-.06, 0), (-.02, .14)], 4), .17, .06, 'gAmber', bevel=.02)
    for x, y, r in ((.15, .13, .07), (.2, -.08, .05), (.06, 0, .035)):
        poly(star_pts(r, r * .36, 4), .17, .04, 'gWhite', x=x, y=y, bevel=.006)


@tuning('slowsimmer', 'tealD', 'copper')
def _():
    lathe([(.2, 0), (.25, .04), (.26, .2), (.28, .22)], 'copper', y=-.27, z=.16)
    tube([(-.25, -.055, .3), (0, -.055, .4), (.25, -.055, .3)], .025, 'soup')
    for s in (-1, 1):
        box(s * .3, -.1, .2, .08, .035, .04, 'dark', bevel=.01)
    for x in (-.13, 0, .13):
        tube([(x, .03, .2), (x + .04, .1, .2), (x - .03, .18, .2), (x + .02, .27, .2)], .022, 'gCyan', r_end=.008)
