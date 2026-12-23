"""Gadgets, pilot tech and critters."""
from parts import *


def canister(m, band, y0=-.86, y1=.62, r=.34, z=.2):
    """Pressure vessel with domed ends and bolted bands."""
    lathe([(r * .7, 0), (r * .95, .05), (r, .12), (r, y1 - y0 - .12), (r * .95, y1 - y0 - .05), (r * .7, y1 - y0)], m, y=y0, z=z)
    for y in (y0 + .1, y1 - .1):
        cyl(0, y, z, r * 1.07, .09, band, axis='y', bevel=.02)
        for a in (-50, 0, 50):
            t = math.radians(a)
            bolts([(r * 1.05 * math.sin(t), y)], z + r * 1.08 * math.cos(t), .03, 'chrome')


@item('whetstone')
def _():
    with at(rot=28):
        box(0, -.06, .1, .84, .46, .2, 'woodD', bevel=.05)
        box(0, -.02, .26, .74, .36, .2, 'gun', bevel=.04)
        box(0, -.02, .345, .7, .32, .06, 'boneD', bevel=.02)
        tube([(-.26, -.04, .378), (0, .02, .382), (.27, -.06, .378)], .035, 'gun', flat=.2)
        for s in (-1, 1):
            box(s * .36, -.03, .28, .07, .44, .2, 'brass', bevel=.02)
            screws([(s * .36, -.17), (s * .36, .12)], .385, .024)
        for x, y, r in ((.12, .08, .05), (.2, .02, .03), (-.12, -.12, .04)):
            ball(x, y, .38, (r, r * .8, .015), 'gCyan')
    for x, y, r in ((.34, .36, .045), (.42, .22, .03), (.24, .42, .025)):
        poly(star_pts(r * 1.6, r * .5, 4), .4, .02, 'gAmber', x=x, y=y, rot=20, bevel=0)


@item('battery')
def _():
    canister('dark', 'brass', -.84, .66, .36)
    lathe([(.368, .34), (.368, 1.14)], 'pAmber', y=-.84, z=.2, arc=(200, 340))
    poly([(.11, .3), (-.18, -.05), (-.02, -.05), (-.1, -.3), (.18, .07), (.03, .07)], .6, .03, 'ink', y=-.1, bevel=.004)
    for s in (-1, 1):
        cyl(s * .16, .76, .2, .085, .18, 'copper' if s < 0 else 'steel', axis='y', bevel=.02)
        cyl(s * .16, .88, .2, .055, .08, 'red' if s > 0 else 'ink', axis='y', bevel=.015)
    for i in range(4):
        box(.0 - .12 + i * .08, -.42, .59, .05, .09, .03, 'gGreen' if i < 3 else 'ink', bevel=.006)
    tube([(-.16, .86, .24), (0, .97, .28), (.16, .86, .24)], .025, 'gCyan')


@item('chip')
def _():
    poly(rr(.84, .84, .06), .06, .08, 'leafD', bevel=.015)
    with merged():  # gold legs
        for i in range(6):
            t = -.3 + i * .12
            for s in (-1, 1):
                box(s * .44, t, .08, .09, .055, .04, 'brass', bevel=.008)
                box(t, s * .44, .08, .055, .09, .04, 'brass', bevel=.008)
    for pts in ([(-.38, .3), (-.3, .3), (-.24, .24)], [(.38, .3), (.3, .3), (.24, .24)], [(-.38, -.3), (-.3, -.3), (-.24, -.24)], [(.38, -.3), (.3, -.3), (.24, -.24)], [(0, .38), (0, .26)], [(0, -.38), (0, -.26)]):
        tube([(px, py, .11) for px, py in pts], .016, 'lime', smooth=False)
    poly(rr(.5, .5, .04), .15, .12, 'dark', bevel=.025)
    cyl(0, 0, .215, .19, .02, 'ink', bevel=.004)
    tor(0, 0, .23, .16, .018, 'gRed')
    tor(0, 0, .23, .075, .014, 'gRed')
    for a in range(4):
        box(.2 * math.cos(a * 1.571), .2 * math.sin(a * 1.571), .23, .1, .022, .02, 'gRed', rot=a * 90, bevel=0)
    ball(0, 0, .23, .026, 'gWhite')
    for x, y in ((-.33, .1), (.33, -.1), (.33, .1)):
        box(x, y, .13, .07, .1, .06, 'crust' if x < 0 else 'navy', bevel=.012)


@item('coolant')
def _():
    vessel([(.24, 0), (.34, .06), (.34, 1.22), (.24, 1.32)], 0, -.76, .22, 'ice', .78, wall=.05)
    helix(0, -.6, .3, .22, .2, .035, 5, 'gCyan')
    for y in (-.74, .52):
        cyl(0, y, .22, .37, .13, 'steel', axis='y', bevel=.03)
        for a in (-45, 0, 45):
            t = math.radians(a)
            bolts([(.36 * math.sin(t), y)], .22 + .37 * math.cos(t), .03, 'brass')
    for s in (-1, 1):
        tube([(s * .36, -.7, .26), (s * .4, -.1, .28), (s * .36, .5, .26)], .032, 'chrome')
    cyl(0, .68, .22, .13, .2, 'teal', axis='y', bevel=.02)
    valve(0, .84, .32, .12, 'red')
    with merged():
        for x, ln in ((-.28, .12), (-.14, .18), (.12, .13), (.26, .2)):
            cone(x, .44 - ln / 2, .5, .035, ln, 'ice', rot=180, seg=8)


@item('urchin')
def _():
    lump(0, 0, .14, (.29, .29, .24), 'plumD', .04, 5)
    for ring, n, tilt, ln in ((.27, 16, 90, .3), (.25, 13, 62, .32), (.17, 9, 38, .3), (.07, 4, 14, .28)):
        for i in range(n):
            a = 360 * i / n + ring * 200 + random.uniform(-6, 6)
            r = math.radians(a)
            z = .14 + .24 * math.sqrt(max(0, 1 - (ring / .29) ** 2))
            k = ln * random.uniform(.8, 1.1)
            with at(ring * .8 * math.cos(r), ring * .8 * math.sin(r), z, rot=a):
                with at(ry=tilt):
                    cone(0, 0, k * .4, .034, k, 'plum', axis='z', seg=8)
                    cone(0, 0, k * .72, .017, k * .4, 'berryL', axis='z', seg=8)
    for i in range(5):
        a = math.tau * i / 5 + .3
        ball(.16 * math.cos(a), .16 * math.sin(a), .36, .032, 'gViolet')


@item('sprig')
def _():
    lathe([(.2, 0), (.27, .05), (.3, .32), (.33, .34), (.33, .4), (.25, .4)], 'copper', y=-.46, z=.14)
    lathe([(.285, .1), (.3, .28)], 'white', y=-.46, z=.14, arc=(215, 325))
    box(0, -.27, .455, .16, .055, .02, 'red', bevel=.004)
    box(0, -.27, .456, .055, .16, .02, 'red', bevel=.004)
    lump(0, .0, .14, (.32, .15, .24), 'moss', .12, 3)
    for x, y, a, s in ((-.22, .2, 42, .8), (.22, .22, -40, .85), (0, .28, 2, .95), (-.33, .02, 78, .62), (.34, .04, -80, .62)):
        veg(x, y, .3 - abs(x) * .3, s, a, 'leaf' if x else 'moss')
    for x, y in ((-.12, .1), (.12, .08), (.02, .16)):
        tube([(x, y - .08, .34), (x, y, .4)], .014, 'lime')
        ball(x, y + .02, .42, .04, 'gGreen')


@item('spore')
def _():
    vessel([(.28, 0), (.36, .06), (.36, 1.16), (.26, 1.28)], 0, -.82, .22, None)
    lump(0, -.62, .22, (.27, .16, .24), 'moss', .15, 3)
    for x, y, r, h in ((-.1, -.42, .13, .22), (.13, -.3, .16, .3), (-.06, .04, .1, .14)):  # mushrooms
        tube([(x, y - h, .3), (x + .01, y, .32)], .032, 'cream')
        lathe([(.02, .11), (.6 * r, .1), (r, .0), (.8 * r, -.02), (.02, .0)], 'gGreen', x=x, y=y, z=.32, soft=True)
        for k in (-.4, .3):
            ball(x + r * k, y + .045, .32 + r * .7, .018, 'white')
    for i in range(9):
        ball(random.uniform(-.2, .2), random.uniform(.1, .38), .34, random.uniform(.014, .028), 'gGreen')
    for y in (-.78, .5):
        cyl(0, y, .22, .38, .12, 'leafD', axis='y', bevel=.03)
        rivets([(x, y) for x in (-.2, 0, .2)], .6, .026, 'brass')
    cyl(0, .68, .22, .15, .2, 'brass', axis='y', bevel=.02)
    cyl(0, .82, .22, .22, .1, 'dark', axis='y', bevel=.025)
    box(.2, .72, .3, .06, .3, .05, 'red', rot=14, bevel=.015)


@item('kiln')
def _():
    lathe([(.36, 0), (.42, .06), (.43, .9), (.34, 1.14), (.2, 1.3), (.17, 1.52), (.22, 1.56), (.22, 1.64), (.14, 1.64)], 'crust', y=-.86, z=.16)
    with merged():  # mortar lines
        for i in range(6):
            tor(0, -.7 + i * .15, .16, .43, .012, 'crumb', axis='y')
    for y in (-.76, .06):
        cyl(0, y, .16, .45, .07, 'gun', axis='y', bevel=.015)
        rivets([(x, y) for x in (-.26, 0, .26)], .6, .026, 'brass')
    poly(soft([(-.2, -.2), (.2, -.2), (.22, .06), (.12, .22), (-.12, .22), (-.22, .06)], 4), .58, .1, 'dark', y=-.36, bevel=.025)
    poly(soft([(-.14, -.14), (.14, -.14), (.15, .05), (.08, .15), (-.08, .15), (-.15, .05)], 4), .62, .05, 'gRed', y=-.36, bevel=.01)
    flame(0, -.38, .44, .62)
    for x in (-.09, 0, .09):
        tube([(x, -.5, .72), (x, -.22, .72)], .016, 'ink', smooth=False)
    gauge(0, .26, .5, .1, 'brass', a=130)
    for x, y, r in ((-.06, .86, .07), (.06, .93, .05)):
        ball(x, y, .2, r, 'gAmber')


@item('wishbone')
def _():
    fuse('bone', ([(0, .64, .16), (-.05, .4, .17), (-.3, .0, .16), (-.36, -.42, .15), (-.24, -.78, .14)], .095, .075),
         ([(0, .64, .16), (.05, .4, .17), (.3, .0, .16), (.36, -.42, .15), (.24, -.78, .14)], .095, .075),
         (0, .74, .16, (.13, .15, .1)), (-.23, -.8, .14, .105), (.23, -.8, .14, .105), voxel=.02, amp=.012, freq=8)
    helix(0, .5, .66, .16, .115, .024, 4, 'red')
    tube([(.1, .56, .22), (.24, .44, .22), (.3, .26, .24)], .022, 'red', r_end=.012)
    tube([(.0, .44, .24), (.0, .1, .24)], .016, 'brass', smooth=False)
    cyl(0, -.1, .22, .17, .06, 'brass', bevel=.018)  # charm
    tor(0, -.1, .25, .13, .014, 'copper')
    poly(star_pts(.1, .045), .262, .02, 'gAmber', y=-.1, bevel=.004)


@item('censer')
def _():
    for s in (-1, 0, 1):
        for i in range(6):
            t = i / 5
            tor(s * .3 * (1 - t), .16 + t * .56, .3, .045, .015, 'brass', rot=90 * (i % 2), squash=.65 if i % 2 else 1)
    tor(0, .82, .3, .09, .026, 'copper')
    lathe([(.06, 0), (.12, .04), (.1, .1), (.3, .24), (.4, .42), (.4, .52), (.44, .55), (.44, .6), (.3, .6)], 'brass', y=-.94, z=.16)
    lathe([(.4, 0), (.34, .16), (.18, .32), (.07, .38), (.09, .44), (.02, .5)], 'copper', y=-.32, z=.16)
    for i in range(5):
        a = math.radians(-60 + i * 30)
        with at(.37 * math.sin(a), -.2, .16 + .37 * math.cos(a), ry=-math.degrees(a) * -1):
            box(0, 0, 0, .07, .13, .03, 'gRed', bevel=.02)
    for i in range(4):
        a = math.radians(-52 + i * 35)
        ball(.39 * math.sin(a), -.5, .16 + .39 * math.cos(a), .04, 'red')
    for pts in ([(-.12, .1, .4), (-.24, .3, .42), (-.1, .48, .42), (-.2, .66, .4)], [(.14, .08, .4), (.26, .26, .42), (.14, .42, .4)]):
        tube(pts, .045, 'white', r_end=.012)


@item('coral')
def _():
    rock(-.1, -.76, .12, (.7, .2, .2), 'gun', jitter=.08, sub=3)
    def branch(x0, y0, x1, y1, r, z=.22):
        return ([(x0, y0, z), ((x0 + x1) / 2 + .04, (y0 + y1) / 2, z + .04), (x1, y1, z)], r, r * .72)
    fuse('fleshL', branch(-.5, -.8, -.5, -.1, .14), branch(-.5, -.2, -.74, .34, .1), branch(-.5, -.1, -.36, .5, .1), branch(-.36, .3, -.2, .74, .075), branch(-.36, .4, -.48, .84, .075), branch(-.72, .2, -.84, .66, .07),
         branch(.2, -.8, .34, -.34, .12), branch(.34, -.4, .2, -.08, .08), branch(.34, -.4, .62, -.14, .085), branch(-.3, -.76, -.08, -.36, .08), voxel=.024, amp=.03, freq=8)
    for x, y in ((-.84, .68), (-.48, .86), (-.2, .76), (.2, -.06), (.63, -.12), (-.07, -.34)):  # polyps
        cyl(x, y, .25, .07, .06, 'gCyan', bevel=.02)
        for i in range(5):
            a = math.tau * i / 5
            ball(x + .075 * math.cos(a), y + .075 * math.sin(a), .29, .022, 'white', sub=3)
    for x, y, r in ((-.52, -.4, .035), (-.46, -.2, .028), (.3, -.56, .032), (-.66, .12, .025), (-.36, .2, .025)):
        ball(x, y, .36, r, 'flesh')
    tube([(-.8, -.8, .2), (-.4, -.74, .36), (.1, -.74, .37), (.6, -.8, .22)], .06, 'brass', flat=.5)
    bolts([(-.26, -.735), (.02, -.735), (.3, -.75)], .4, .032, 'chrome')
    stitches([(-.62, -.56), (-.38, -.56)], .37, 'ink', .07, .013, cross=.045)
    veg(.62, -.66, .28, .7, -50, 'leaf')


@item('coil')
def _():
    poly(rr(1.8, 1.8, .3), .06, .12, 'dark', bevel=.04)
    seam(rr(1.62, 1.62, .24), .125, 'ink', .013)
    bolts([(sx * .72, sy * .72) for sx in (-1, 1) for sy in (-1, 1)], .15, .055, 'brass')
    cyl(0, 0, .16, .7, .1, 'gun', bevel=.03)
    n = 26
    pts = []
    for i in range(n * 14 + 1):  # toroidal winding
        t = math.tau * i / (n * 14)
        a = t * n
        R = .52 + .15 * math.cos(a)
        pts.append((R * math.cos(t), R * math.sin(t), .3 + .13 * math.sin(a)))
    tube(pts, .035, 'copper', smooth=False, closed=False)
    tor(0, 0, .3, .52, .1, 'tealD')
    cyl(0, 0, .28, .26, .18, 'dark', bevel=.03)
    lens(0, 0, .38, .18, 'gCyan', 'steel', 6)
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        box(.52 * math.cos(t), .52 * math.sin(t), .4, .36, .11, .1, 'steel', rot=a, bevel=.025)
        screws([(.64 * math.cos(t), .64 * math.sin(t)), (.4 * math.cos(t), .4 * math.sin(t))], .455, .03)
    cord([(.6, -.36, .3), (.84, -.4, .24), (.86, -.1, .22), (.8, .2, .2)], .035)


@item('aegis')
def _():
    cyl(0, 0, .1, .9, .18, 'gun', bevel=.05, seg=72)
    for i in range(12):
        a = math.tau * i / 12
        bolts([(.82 * math.cos(a), .82 * math.sin(a))], .21, .04, 'chrome')
    cyl(0, 0, .2, .7, .06, 'ink', bevel=.01, seg=72)
    for i in range(6):  # stator coils
        a = i * 60
        r = math.radians(a)
        with at(.5 * math.cos(r), .5 * math.sin(r), .28, rot=a):
            box(0, 0, 0, .28, .2, .16, 'dark', bevel=.02)
            with merged():
                for k in range(5):
                    box(-.1 + k * .05, 0, .01, .034, .24, .19, 'copper', bevel=.014)
        r2 = r + math.pi / 6
        box(.5 * math.cos(r2), .5 * math.sin(r2), .25, .26, .05, .06, 'gAmber', rot=a + 30, bevel=.012)
    pts = [(0, .3), (.13, .23), (.27, .23), (.26, -.02), (.16, -.2), (0, -.32), (-.16, -.2), (-.26, -.02), (-.27, .23), (-.13, .23)]
    poly(pts, .4, .14, 'brass', bevel=.03)
    poly([(px * .8, py * .8) for px, py in pts], .47, .05, 'navy', bevel=.015)
    box(0, .0, .5, .055, .36, .03, 'brass', bevel=.01)
    box(0, .05, .5, .32, .055, .03, 'brass', bevel=.01)
    ball(0, .05, .51, .055, 'gAmber')


@item('capacitor')
def _():
    box(0, -.82, .14, .86, .2, .28, 'dark', bevel=.04)
    screws([(-.34, -.82), (.34, -.82)], .285, .035, 'brass')
    for s in (-1, 1):
        lathe([(.17, 0), (.19, .03), (.19, 1.14), (.17, 1.18), (.12, 1.18)], 'navy', x=s * .21, y=-.74, z=.2)
        lathe([(.196, .2), (.196, .92)], 'pCream', x=s * .21, y=-.74, z=.2, arc=(278 if s < 0 else 222, 318 if s < 0 else 262))
        for y in (-.68, .38):
            cyl(s * .21, y, .2, .2, .05, 'steel', axis='y', bevel=.012)
        box(s * .21, -.14, .4, .085, .74, .04, 'gCyan', bevel=.02)
        with merged():
            for i in range(6):
                box(s * .21, -.42 + i * .11, .425, .1, .02, .02, 'navy', bevel=0)
        cyl(s * .21, .5, .2, .075, .14, 'brass', axis='y', bevel=.015)
        ball(s * .21, .62, .2, .075, 'copper')
    pts = [(-.21, .64, .22), (-.12, .8, .26), (-.04, .72, .28), (.05, .88, .28), (.13, .74, .26), (.21, .64, .22)]
    tube(pts, .036, 'gCyan', smooth=False)
    tube(pts, .016, 'gWhite', smooth=False)
    box(0, -.14, .26, .88, .1, .24, 'amber', bevel=.025)
    bolts([(0, -.14)], .39, .035, 'chrome')


@item('optic')
def _():
    barrel(-.62, .56, 0, .24, .24, 'teal', bands=(-.42, .02), band='brass')
    lathe([(.25, 0), (.36, .1), (.38, .3), (.34, .34), (.3, .3)], 'dark', x=.52, z=.24, axis='x')
    cyl(.82, 0, .24, .3, .05, 'gRed', axis='x')
    lathe([(.2, 0), (.27, .04), (.27, .16), (.2, .2)], 'rubber', x=-.82, z=.24, axis='x')
    cyl(-.9, 0, .24, .19, .08, 'glass', axis='x')
    lens(-.2, .02, .46, .12, 'gRed', 'steel', 4)
    cyl(.28, .27, .28, .1, .14, 'brass', axis='y', bevel=.015)
    with merged():
        for i in range(7):
            box(.2 + i * .027, .31, .38 - abs(i - 3) * .012, .012, .08, .02, 'ink', bevel=0)
    cyl(.28, 0, .47, .08, .08, 'copper', bevel=.015)
    box(-.1, -.29, .16, .62, .18, .18, 'dark', bevel=.03)
    bolts([(-.3, -.32), (.1, -.32)], .26, .035, 'chrome')
    cord([(.3, -.24, .24), (.5, -.4, .22), (.76, -.38, .2)], .03)


@item('pump')
def _():
    poly(rr(1.76, .5, .14), .08, .16, 'dark', y=-.68, bevel=.04)
    bolts([(x, -.78) for x in (-.72, -.24, .24, .72)], .175, .04, 'brass')
    fuse('flesh', (-.18, .1, .22, (.44, .44, .3)), (.18, .1, .22, (.42, .42, .3)), (0, -.24, .22, (.34, .32, .28)), voxel=.03, amp=.04, freq=4)
    for pts in ([(-.44, .3), (-.2, .1), (-.24, -.2)], [(-.2, .1), (.06, -.02), (.04, -.34)], [(.46, .24), (.24, .06), (.28, -.16)]):
        tube([(px, py, .5) for px, py in pts], .038, 'jam', r_end=.018)
    for s in (-1, 1):
        hose([(s * .26, .44, .28), (s * .34, .8, .3), (s * .72, .8, .3), (s * .8, .3, .28), (s * .74, -.5, .22)], .09, 'redD' if s < 0 else 'navy', 'brass', rib=(.12, .09))
        cyl(s * .74, -.52, .2, .15, .14, 'steel', axis='y', bevel=.03)
    cyl(0, .56, .28, .15, .34, 'steel', axis='y', bevel=.02)
    cyl(0, .7, .28, .2, .06, 'brass', axis='y')
    valve(0, .84, .34, .13)
    gauge(0, .06, .5, .16, 'brass', a=60)
    tor(0, .0, .22, .56, .03, 'gun', squash=.9)
    stitches([(-.3, -.32), (0, -.4), (.3, -.32)], .46, 'cream', .09, .015, cross=.045)


@item('stitcher')
def _():
    poly(rr(.84, 1.0, .12), .14, .24, 'cream', y=-.42, bevel=.05)
    seam(rr(.72, .88, .08), .262, y=-.42)
    box(0, -.52, .28, .34, .11, .04, 'red', bevel=.012)
    box(0, -.52, .281, .11, .34, .04, 'red', bevel=.012)
    screws([(sx * .32, -.42 + sy * .39) for sx in (-1, 1) for sy in (-1, 1)], .265, .028)
    box(0, -.14, .27, .44, .11, .03, 'gGreen', bevel=.012)
    tube([(-.2, -.14, .29), (-.08, -.14, .29), (-.04, -.1, .29), (.02, -.18, .29), (.06, -.14, .29), (.2, -.14, .29)], .011, 'ink', smooth=False)
    cyl(0, .16, .16, .24, .16, 'steel', axis='y', bevel=.03)
    cyl(0, .32, .16, .13, .2, 'dark', axis='y')
    helix(0, .24, .42, .16, .14, .02, 5, 'chrome')
    tube([(0, .4, .16), (0, .7, .18), (.1, .92, .16), (.2, .86, .14)], .034, 'chrome', r_end=.008)
    for s in (-1, 1):  # spools
        cyl(s * .32, .26, .2, .1, .22, 'red' if s < 0 else 'gCyan', axis='y', bevel=.01)
        for y in (.13, .39):
            cyl(s * .32, y, .2, .13, .035, 'brass', axis='y', bevel=.008)
    tube([(-.32, .38, .3), (-.2, .62, .28), (0, .72, .23)], .014, 'red')


@item('echo')
def _():
    lathe([(.34, 0), (.38, .05), (.38, .14), (.26, .2)], 'dark', y=-.92, z=.18)
    lathe([(.26, 0), (.38, .06), (.38, .14), (.34, .19)], 'dark', y=.73, z=.18)
    for y in (-.8, .8):
        rivets([(x, y) for x in (-.22, 0, .22)], .555, .03, 'brass')
    cyl(0, 0, .18, .12, 1.5, 'steel', axis='y')
    for i in range(7):  # humming discs, widest in the middle
        y = -.54 + i * .18
        r = .22 + .15 * math.cos((i - 3) / 3 * 1.35)
        cyl(0, y, .18, r, .085, 'copper' if i % 2 else 'brass', axis='y', bevel=.02)
        cyl(0, y + .09, .18, r * .7, .08, 'gViolet', axis='y', bevel=.01) if i < 6 else None
    for s in (-1, 1):
        tube([(s * .33, -.76, .2), (s * .43, 0, .2), (s * .33, .76, .2)], .03, 'chrome')
    ball(0, .96, .18, .05, 'gViolet')


@item('bell')
def _():
    grip(-.04, .78, .1, 'wood', z=.2, ring=False)
    ball(0, .84, .2, .115, 'woodD')
    lathe([(.1, .86), (.2, .8), (.27, .66), (.3, .4), (.36, .2), (.46, .05), (.47, .0), (.43, -.02), (.36, .04)], 'brass', y=-.8, z=.2, soft=True)
    for h, r in ((.11, .425), (.42, .305), (.7, .262)):
        tor(0, -.8 + h, .2, r, .018, 'copper', axis='y')
    tor(0, -.79, .2, .455, .03, 'brass', axis='y')
    ball(0, -.86, .2, (.1, .08, .1), 'dark')
    poly(soft([(-.05, -.09), (.05, -.09), (.045, .02), (.0, .1), (-.045, .02)], 4), .53, .02, 'copper', y=-.5, rot=-14, bevel=.005)
    for s in (-1, 1):
        tube([(s * .4, -.34, .3), (s * .46, -.24, .3), (s * .46, -.12, .3)], .02, 'gAmber', r_end=.008)


@item('heart')
def _():
    fuse('meat', (-.3, .2, .22, (.44, .46, .34)), (.32, .16, .22, (.42, .46, .34)), (.02, -.28, .22, (.42, .46, .32)), (.06, -.64, .2, (.18, .22, .18)), voxel=.032, amp=.05, freq=3.5)
    for pts in ([(-.56, .3), (-.36, .0), (-.42, -.3), (-.2, -.6)], [(-.36, .0), (-.14, -.14), (-.16, -.4)], [(.6, .24), (.46, -.08), (.4, -.4)], [(.46, -.08), (.3, -.24), (.24, -.5)]):
        tube([(px, py, .5 - abs(px) * .22) for px, py in pts], .042, 'jam', r_end=.016)
    lathe([(.13, 0), (.14, .3), (.18, .34), (.18, .4), (.11, .4)], 'steel', x=-.16, y=.5, z=.24, rot=12)
    lathe([(.11, 0), (.12, .24), (.16, .28), (.16, .33), (.1, .33)], 'copper', x=.26, y=.54, z=.24, rot=-20)
    hose([(-.56, .36, .26), (-.86, .5, .26), (-.88, .1, .26), (-.6, -.12, .3)], .06, 'redD', 'brass')
    hose([(.62, .34, .26), (.88, .3, .26), (.86, -.2, .26), (.44, -.5, .28)], .05, 'copper', 'brass')
    cyl(.02, -.02, .46, .36, .14, 'dark', bevel=.03)
    lens(.02, -.02, .55, .22, 'gRed', 'brass', 8)
    poly([(.04, .13), (-.09, -.02), (-.01, -.02), (-.05, -.14), (.1, .04), (.02, .04)], .66, .02, 'gWhite', x=.02, y=-.02, bevel=0)
    stitches([(-.3, -.42), (-.08, -.52), (.16, -.5)], .5, 'cream', .09, .016, cross=.05)


@item('blackbox')
def _():
    poly(rr(.88, 1.8, .12), .16, .3, 'amber', bevel=.055)
    for y in (-.62, .62):
        box(0, y, .2, .93, .16, .3, 'dark', bevel=.03)
        bolts([(-.34, y), (.34, y)], .365, .04, 'chrome')
    box(0, .02, .33, .66, .8, .05, 'ink', bevel=.02)
    for s in (-1, 1):  # tape reels
        cyl(0, .02 + s * .19, .37, .16, .05, 'crust', bevel=.012)
        cyl(0, .02 + s * .19, .39, .08, .05, 'chrome', bevel=.01)
        for k in range(3):
            a = math.tau * k / 3 + s
            cyl(.05 * math.cos(a), .02 + s * .19 + .05 * math.sin(a), .418, .017, .01, 'ink', bevel=0)
    tube([(.16, .2, .39), (.25, .02, .39), (.16, -.16, .39)], .012, 'crustD')
    box(-.25, .02, .37, .07, .3, .03, 'gRed', bevel=.012)
    tube([(-.22, .8, .26), (-.18, .94, .34), (.18, .94, .34), (.22, .8, .26)], .045, 'red')
    chevrons(0, -.78, .315, .7, .1, 6)
    ball(.3, .78, .33, .04, 'gGreen')


@item('crouton')
def _():
    for x, y, s, a in ((-.56, .06, .42, 18), (.12, -.1, .4, -24), (.62, .1, .36, 40), (.12, .28, .24, 10), (-.2, -.28, .22, -12)):
        with at(x, y, .18, rot=a, rx=14, ry=12):
            box(0, 0, 0, s, s, s, 'crust', bevel=.045)
            box(0, 0, s * .48, s * .82, s * .82, .04, 'bread', bevel=.02)
            for k in range(5):
                rock(random.uniform(-.3, .3) * s, random.uniform(-.3, .3) * s, s * .51, .03, 'crumb' if k % 2 else 'leaf', sub=1)
            for q in range(4):
                b = math.radians(q * 90 + 45)
                cone(s * .8 * math.cos(b), s * .8 * math.sin(b), 0, .045, s * .52, 'chrome', rot=q * 90 - 45, seg=8)
            cone(0, 0, s * .66, .04, s * .34, 'chrome', axis='z', seg=8)
    scatter(0, 0, .08, .8, .36, 14, .022, 'bread')


@item('jam')
def _():
    vessel([(.32, 0), (.41, .06), (.42, 1.08), (.32, 1.24), (.31, 1.34)], 0, -.88, .24, 'jam', .84)
    for x, y, r in ((-.2, -.6, .1), (.18, -.7, .09), (.24, .0, .08), (-.24, .06, .09)):
        ball(x, y, .54, r, 'pepper')
        shine(x - .03, y + .03, .54 + r * .9, .025, .016, 30)
    cyl(0, .52, .24, .37, .18, 'steel', axis='y', bevel=.03)
    with merged():
        for i in range(11):
            a = math.radians(-75 + i * 15)
            box(.37 * math.sin(a), .52, .24 + .37 * math.cos(a), .02, .14, .03, 'gun', bevel=.004)
    label(0, -.3, .24, .42, .5, 'cream', 46)
    label(0, -.09, .24, .425, .05, 'red', 46)
    label(0, -.51, .24, .425, .05, 'red', 46)
    ball(0, -.31, .67, (.11, .12, .03), 'jam')
    for a in (-34, 0, 34):
        veg(0, -.2, .69, .3, a)
    cyl(-.16, .68, .24, .06, .16, 'brass', axis='y')
    hose([(-.16, .7, .26), (-.12, .92, .28), (.24, .9, .3), (.38, .64, .28)], .045, 'redD', 'brass')
    valve(.14, .7, .3, .1, 'red')
    drips(.22, .4, .6, .2, [(-.04, .1), (.06, .2)], 'jam', .032)


@item('goggles')
def _():
    tube([(-.96, .06, .06), (-.8, .16, .14), (0, .22, .12), (.8, .16, .14), (.96, .06, .06)], .15, 'leather', flat=.4)
    stitches([(-.86, .2), (-.4, .29), (0, .31), (.4, .29), (.86, .2)], .2, 'cream', .07, .009)
    for s in (-1, 1):
        cyl(s * .42, -.02, .2, .39, .24, 'rubber', bevel=.05)
        cyl(s * .42, -.02, .32, .35, .12, 'brass', bevel=.03)
        with merged():
            for i in range(16):
                a = math.tau * i / 16
                box(s * .42 + .35 * math.cos(a), -.02 + .35 * math.sin(a), .32, .035, .05, .1, 'brass', rot=math.degrees(a), bevel=.008)
        ball(s * .42, -.02, .34, (.27, .27, .12), 'gGreen')
        tor(s * .42, -.02, .39, .27, .032, 'dark')
        for r in (.17, .09):
            tor(s * .42, -.02, .465 - r * .2, r, .01, 'leafD')
        shine(s * .42 - .1, .1, .47, .06, .03, 40)
        screws([(s * .82, .03)], .22, .04)
    box(0, .02, .3, .2, .1, .1, 'steel', bevel=.025)
    screws([(0, .02)], .355, .03, 'brass')
    cyl(.72, .3, .26, .07, .12, 'dark', axis='y')
    ball(.72, .37, .26, .045, 'gRed')


@item('veil')
def _():
    canister('plumD', 'gun', -.88, .5, .34)
    box(0, -.2, .5, .34, .72, .12, 'dark', bevel=.03)
    for i in range(5):  # stacked field plates
        box(0, -.46 + i * .13, .565, .26, .06, .05, 'gViolet', bevel=.018)
    lathe([(.34, 0), (.24, .1), (.2, .16), (.26, .2), (.26, .25), (.12, .26)], 'steel', y=.5, z=.2)
    for i, (x, w) in enumerate(((-.12, 1), (.1, .8), (0, .6))):  # smoke
        tube([(x, .74, .24 + i * .05), (x + .1 * (-1) ** i, .84, .26 + i * .05), (x - .04, .96, .24)], .07 * w, 'plum', r_end=.02)
    for s in (-1, 1):
        hose([(s * .3, .36, .3), (s * .43, .1, .3), (s * .43, -.5, .3), (s * .3, -.74, .3)], .04, 'plumD', 'brass')
    ball(0, -.66, .54, .04, 'gGreen')


@item('wasabi')
def _():
    lathe([(.22, 0), (.25, .03), (.25, 1.0), (.2, 1.06)], 'glass', x=-.5, y=0, z=.24, axis='x')
    lathe([(.2, .04), (.205, .96)], 'lime', x=-.5, y=0, z=.24, axis='x')
    for x, y, r in ((-.3, .06, .06), (-.08, -.05, .07), (.12, .06, .05)):
        lump(x, y, .42, (r, r * .8, r * .4), 'moss', .15, 3, sub=4)
    with merged():
        for i in range(8):
            box(-.4 + i * .11, .14, .455, .014, .1 if i % 2 else .06, .012, 'ink', bevel=0)
    for x in (-.5, .54):
        cyl(x, 0, .24, .28, .09, 'steel', axis='x', bevel=.02)
        bolts([(x, -.12), (x, .12)], .5, .028, 'brass')
    cyl(-.7, 0, .24, .06, .36, 'chrome', axis='x')
    cyl(-.88, 0, .24, .2, .07, 'red', axis='x', bevel=.025)
    lathe([(.2, 0), (.1, .1), (.07, .2)], 'dark', x=.56, z=.24, axis='x')
    lathe([(.04, 0), (.026, .16), (.004, .24)], 'chrome', x=.74, z=.24, axis='x')
    ball(.95, -.08, .24, (.03, .045, .03), 'gGreen')
    for s in (-1, 1):
        tube([(-.52, s * .28, .24), (-.44, s * .4, .24), (-.34, s * .38, .24), (-.34, s * .26, .24)], .03, 'dark')
    veg(.24, .36, .2, .5, -70)


@item('phase')
def _():
    poly(rr(1.8, .8, .14), .1, .18, 'dark', bevel=.045)
    seam(rr(1.66, .66, .1), .193)
    screws([(sx * .8, sy * .3) for sx in (-1, 1) for sy in (-1, 1)], .195, .032)
    for i in range(3):
        x = -.5 + i * .5
        cyl(x, 0, .22, .21, .1, 'gun', bevel=.025)
        tor(x, 0, .28, .2, .03, 'copper')
        ball(x, 0, .28, .14, 'gCyan' if i != 1 else 'gViolet')
        shine(x - .05, .06, .41, .035, .02, 35)
        for a in (90, 210, 330):
            t = math.radians(a)
            tube([(x + .22 * math.cos(t), .22 * math.sin(t), .24), (x + .15 * math.cos(t), .15 * math.sin(t), .4), (x + .06 * math.cos(t), .06 * math.sin(t), .44)], .02, 'chrome')
    for s in (-1, 1):
        x = s * .25
        tube([(x - .09, .02, .3), (x - .03, -.05, .33), (x + .03, .06, .33), (x + .09, -.02, .3)], .022, 'gWhite', smooth=False)
    box(0, -.33, .22, .5, .07, .05, 'amber', bevel=.012)
    box(0, .34, .22, .7, .06, .05, 'steel', bevel=.012)


@item('miso')
def _():
    lathe([(.7, 0), (.86, .1), (.93, .28), (.94, .34), (.86, .35), (.8, .24), (.78, .22)], 'black', z=.02, axis='z', bevel=.01, seg=80)
    tor(0, 0, .3, .925, .03, 'red')
    cyl(0, 0, .25, .83, .05, 'soup', bevel=.005, seg=72)
    for i in range(8):
        a = math.tau * i / 8 + .2
        bolts([(.9 * math.cos(a), .9 * math.sin(a))], .37, .035, 'brass')
    lump(-.2, .3, .275, (.34, .22, .035), 'peach', .35, 2.4)  # miso cloud
    lump(.34, -.3, .275, (.3, .2, .035), 'peach', .35, 2.4)
    for x, y, a in ((-.34, .06, 14), (-.1, -.42, -20), (.42, .28, 32)):  # tofu
        box(x, y, .32, .25, .25, .16, 'white', rot=a, bevel=.03)
    for x, y in ((-.02, .5), (-.5, -.28), (.5, -.04), (.12, -.62), (-.56, .3)):  # scallion rings
        tor(x, y, .3, .07, .026, 'lime')
    poly(soft([(-.3, -.1), (-.05, -.04), (.2, -.12), (.34, .02), (.1, .1), (-.16, .06)], 4), .295, .03, 'leafD', x=-.3, y=-.6, rot=12, bevel=.01)
    poly(soft([(-.2, -.07), (.1, -.1), (.24, .04), (-.06, .1)], 4), .295, .03, 'leafD', x=.3, y=.56, rot=-24, bevel=.01)
    cyl(.06, .0, .3, .24, .1, 'dark', bevel=.03)
    lens(.06, .0, .37, .15, 'gAmber', 'brass', 6)
    scatter(0, 0, .28, .66, .66, 16, .026, 'butter', 'ball')


@item('lattice')
def _():
    tube([(-.84, -.42, .16), (-.4, -.56, .34), (0, -.6, .38), (.4, -.56, .34), (.84, -.42, .16)], .12, 'brass', flat=.8)
    tube([(-.84, -.3, .16), (-.4, -.43, .34), (0, -.47, .38), (.4, -.43, .34), (.84, -.3, .16)], .03, 'copper')
    top = [(-.86, .56), (-.44, .3), (0, .84), (.44, .3), (.86, .56)]
    base = [(-.8, -.38), (-.4, -.48), (0, -.52), (.4, -.48), (.8, -.38)]
    for i in range(4):  # woven crystal lattice
        for a, b in ((base[i], top[i + 1]), (base[i + 1], top[i])):
            tube([(a[0], a[1], .26), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .34), (b[0], b[1], .22)], .035, 'chrome')
    for i, (x, y) in enumerate(top):
        big = i in (0, 2, 4)
        k = 1.25 if big else .85
        poly([(0, .16 * k), (.09 * k, .02), (.06 * k, -.12 * k), (-.06 * k, -.12 * k), (-.09 * k, .02)], .28, .12, 'gCyan' if big else 'gViolet', x=x, y=y, bevel=.03)
        cyl(x, y - .13 * k, .26, .06, .06, 'brass', axis='y', bevel=.01)
    for i in range(5):
        x, y = base[i]
        lens(x * .98, y - .02, .4 - abs(x) * .16, .075 if i != 2 else .11, 'gViolet' if i % 2 else 'gCyan', 'steel')


@item('brinicle')
def _():
    for x, y, r, ln, a in ((0, .1, .2, 1.5, 180), (-.2, .3, .13, 1.0, 172), (.21, .26, .14, 1.1, 190), (-.09, .42, .1, .7, 178), (.1, .44, .1, .62, 184)):  # ice fingers
        cone(x, y - .06, .2, r, ln, 'ice', rot=a, seg=9)
        cone(x, y, .2, r * .5, ln * .8, 'gCyan', rot=a, seg=9)
    lump(0, .72, .2, (.4, .2, .2), 'ice', .12, 4)
    for i in range(9):
        a = math.radians(-160 + i * 40)
        rock(.32 * math.cos(a), .72 + .13 * math.sin(a), .28, .09, 'ice', jitter=.25)
    lump(.02, .06, .36, (.17, .17, .12), 'plumD', .04, 5)  # the urchin frozen into it
    for i in range(18):
        a = math.radians(i * 20)
        ln = .24 + .06 * (i % 3)
        cone(.02 + (.12 + ln / 2) * math.cos(a), .06 + (.12 + ln / 2) * math.sin(a), .34 + .02 * (i % 2), .026, ln, 'plum', rot=math.degrees(a) - 90, seg=8)
    for i in range(6):
        a = math.radians(i * 60 + 20)
        cone(.02 + .07 * math.cos(a), .06 + .07 * math.sin(a), .5, .02, .16, 'berryL', axis='z', seg=8)
    ball(.02, .06, .47, .035, 'gViolet')
    for x, y in ((-.3, -.5), (.28, -.42), (.16, -.76)):
        ball(x, y, .22, .025, 'gWhite')


@item('fermenter')
def _():
    vessel([(.3, 0), (.38, .06), (.38, 1.1), (.28, 1.24)], 0, -.9, .22, 'brine', .86)
    for x, y, a, m in ((-.14, -.66, 20, 'lime'), (.12, -.58, -30, 'pepper'), (-.06, -.42, 70, 'lime'), (.16, -.3, 10, 'leaf'), (-.16, -.2, -50, 'pepper'), (.04, -.08, 30, 'lime')):  # cabbage and chilli
        with at(x, y, .6 - abs(x) * .3, rot=a):
            poly(soft([(-.14, -.06), (.02, -.1), (.15, -.02), (.08, .08), (-.06, .07)], 4), 0, .05, m, bevel=.016)
    for x, y, r, h in ((-.12, .04, .1, .16), (.12, .08, .13, .22)):  # spores on top
        tube([(x, y - h, .58), (x + .01, y, .6)], .028, 'cream')
        lathe([(.02, .09), (.6 * r, .08), (r, 0), (.8 * r, -.02), (.02, 0)], 'gGreen', x=x, y=y, z=.6, soft=True)
    for y in (-.86, .3):
        cyl(0, y, .22, .4, .12, 'leafD', axis='y', bevel=.03)
        rivets([(x, y) for x in (-.22, 0, .22)], .62, .026, 'brass')
    cyl(0, .5, .22, .3, .12, 'dark', axis='y', bevel=.03)
    tube([(-.1, .54, .24), (-.12, .8, .26), (0, .92, .28), (.12, .8, .26), (.1, .66, .24)], .035, 'glass')  # airlock
    ball(.1, .68, .26, .07, 'brine')
    valve(.26, .56, .36, .1, 'red')
    drips(-.1, .22, .6, .24, [(-.06, .14), (.08, .22)], 'lime', .03)


@item('dice')
def _():
    fuse('bone', ([(0, .62, .16), (-.05, .38, .17), (-.3, .0, .16), (-.36, -.42, .15), (-.24, -.76, .14)], .095, .075),
         ([(0, .62, .16), (.05, .38, .17), (.3, .0, .16), (.36, -.42, .15), (.24, -.76, .14)], .095, .075),
         (0, .72, .16, (.13, .15, .1)), (-.23, -.78, .14, .105), (.23, -.78, .14, .105), voxel=.02, amp=.012, freq=8)
    for s in (-1, 1):  # copper traces let into the bone
        tube([(s * .02, .5, .27), (s * .16, .2, .27), (s * .32, -.06, .26), (s * .36, -.42, .25), (s * .26, -.72, .24)], .016, 'gRed')
        for y in (-.2, -.5):
            box(s * .35, y, .24, .1, .1, .06, 'dark', bevel=.012)
            ball(s * .35, y, .275, .022, 'gGreen')
    poly(rr(.46, .46, .05), .2, .1, 'leafD', y=-.18, bevel=.015)
    with merged():
        for i in range(4):
            for s in (-1, 1):
                box(s * .25, -.3 + i * .08, .2, .06, .035, .03, 'brass', bevel=.005)
    poly(rr(.32, .32, .03), .26, .08, 'dark', y=-.18, bevel=.02)
    tor(0, -.18, .305, .11, .014, 'gRed')
    for a in range(4):
        with at(0, -.18, .305, rot=a * 90):
            box(0, .12, 0, .016, .07, .015, 'gRed', bevel=0)
    ball(0, -.18, .31, .024, 'gWhite')
    helix(0, .46, .64, .16, .12, .022, 5, 'copper')
    tube([(0, -.4, .2), (0, -.62, .18)], .014, 'copper')
    ball(0, -.68, .18, (.07, .08, .06), 'brass')


@item('fusion')
def _():
    lathe([(.24, 0), (.36, .05), (.4, .16), (.4, .3), (.3, .36)], 'steel', y=-.94, z=.22)
    lathe([(.3, 0), (.4, .06), (.4, .2), (.36, .31), (.24, .36)], 'steel', y=.58, z=.22)
    lathe([(.3, 0), (.35, .1), (.36, .58), (.35, 1.06), (.3, 1.16)], 'glass', y=-.58, z=.22)
    ball(0, 0, .22, (.21, .21, .2), 'gCyan')
    ball(0, 0, .36, .12, 'gWhite')
    for a, r in ((24, .27), (-32, .25)):
        with at(0, 0, .3, rot=a, rx=64):
            tor(0, 0, 0, r, .022, 'chrome')
    for y in (-.46, .46):
        tor(0, y, .22, .34, .035, 'copper', axis='y')
        cone(0, y * .72, .28, .09, .26, 'dark', rot=0 if y < 0 else 180, seg=12)
    for s in (-1, 1):
        tube([(s * .36, -.66, .28), (s * .44, -.3, .3), (s * .44, .3, .3), (s * .36, .66, .28)], .042, 'tealD')
        tor(s * .44, 0, .3, .055, .02, 'brass', axis='y')
        with merged():
            for i in range(6):
                rock(s * random.uniform(.16, .36), -.74 + random.uniform(-.1, .1), .52, .05, 'ice', sub=1)
    bolts([(-.24, .74), (0, .74), (.24, .74), (-.24, -.8), (0, -.8), (.24, -.8)], .6, .034, 'brass')
    box(0, .87, .24, .22, .08, .2, 'dark', bevel=.02)
    box(0, .66, .62, .22, .05, .02, 'gGreen', bevel=.005)


# ------------------------------------------------------------------ critters
@item('leechpod')
def _():
    fuse('fleshD', ([(0, -.66, .2), (.06, -.2, .24), (-.04, .3, .22), (.02, .62, .18)], .33, .2), (0, -.4, .2, (.4, .44, .3)), voxel=.028, amp=.05, freq=5)
    for i in range(6):  # segments
        y = -.62 + i * .21
        r = .4 - abs(y + .36) * .22
        tube([(-r, y, .22), (0, y + .05, .24 + r * .74), (r, y, .22)], .03, 'jam')
    tor(.02, .72, .24, .19, .07, 'flesh')
    cyl(.02, .72, .24, .16, .05, 'ink', bevel=0)
    for i in range(10):
        a = math.tau * i / 10
        cone(.02 + .13 * math.cos(a), .72 + .13 * math.sin(a), .3, .026, .11, 'white', rot=math.degrees(a) + 90, seg=8)
    for s in (-1, 1):
        ball(s * .2, .34, .38, .065, 'gRed')
        for y in (-.5, -.2, .1):
            tube([(s * .3, y, .14), (s * .42, y + .04, .12), (s * .46, y - .08, .08)], .034, 'fleshD', r_end=.012)
    lens(0, -.34, .52, .12, 'gRed', 'steel', 4)
    shine(-.14, -.08, .47, .06, .025, 60)


@item('messrat')
def _():
    fuse('cloth', (.12, -.06, .2, (.5, .3, .26)), (-.4, .02, .2, (.27, .22, .22)), (-.62, -.04, .18, (.16, .12, .13)), (.44, -.12, .2, (.28, .26, .24)), voxel=.024, amp=.03, freq=9)
    for y, z in ((.24, .2), (.16, .38)):  # ears
        cyl(-.34, y, z, .12, .04, 'cloth', bevel=.015)
        cyl(-.345, y, z + .022, .08, .02, 'fleshL', bevel=.006)
    ball(-.78, -.04, .2, .05, 'flesh')
    ball(-.54, .06, .37, .045, 'ink')
    ball(-.555, .075, .41, .014, 'white', sub=3)
    for a in (-18, 0, 18):
        tube([(-.7, -.06, .3), (-.86, -.06 + a * .006, .32), (-.95, -.05 + a * .011, .28)], .008, 'cream')
    tube([(.68, -.16, .16), (.9, -.28, .16), (.94, .06, .16), (.76, .24, .16), (.86, .38, .14)], .04, 'fleshL', r_end=.012)
    for x in (-.24, .4):
        fuse('fleshL', ([(x, -.3, .16), (x - .03, -.4, .18)], .05), (x - .08, -.42, .18, (.09, .035, .05)), voxel=.014)
    # tin-lid helmet and pack
    lathe([(.24, 0), (.24, .03), (.15, .1), (.03, .13)], 'steel', x=-.4, y=.14, z=.3, rot=16)
    poly(rr(.42, .32, .05), .46, .12, 'leather', x=.24, y=.02, rot=-6, bevel=.03)
    box(.24, .04, .53, .13, .07, .03, 'brass', rot=-6, bevel=.01)
    tube([(.04, .16, .4), (.0, -.1, .46), (.06, -.3, .34)], .028, 'leatherD', flat=.5)
    poly(soft([(-.12, -.07), (.12, -.07), (.03, .1)], 3), .54, .08, 'cheese', x=.3, y=.22, rot=10, bevel=.015)


@item('scrambler')
def _():
    fuse('fleshL', (-.02, .08, .24, (.36, .24, .22)), (-.24, .06, .24, (.2, .18, .18)), (.24, .06, .24, (.2, .18, .18)), voxel=.02, amp=.07, freq=9)
    for pts in ([(-.34, .14), (-.18, .22), (-.06, .1), (-.2, .0)], [(.06, .24), (.02, .06), (.16, .0), (.3, .12)], [(-.3, -.04), (-.1, -.08), (.1, -.1)]):  # brain folds
        tube([(px, py, .43 - abs(px) * .16) for px, py in pts], .022, 'flesh')
    for s in (-1, 1):
        for i, (x, y) in enumerate(((.62, .36), (.9, .1), (.86, -.3), (.5, -.42))):
            hose([(s * .24, .02, .22), (s * (.24 + x) / 2, y * .5 + .16, .3), (s * x, y, .16)], .035, 'dark', None, rib=(.18, .05))
            cone(s * x, y, .14, .04, .12, 'chrome', rot=-s * (100 + i * 22), seg=8)
    lens(0, -.02, .42, .12, 'gGreen', 'brass', 4)
    for s in (-1, 1):
        ball(s * .2, -.04, .4, .05, 'gGreen')
        tube([(s * .1, .26, .3), (s * .16, .4, .3), (s * .22, .44, .3)], .014, 'steel')
        ball(s * .22, .45, .3, .03, 'gRed')


@item('dumpling')
def _():
    fuse('dough', (0, -.1, .16, (.84, .68, .3)), (0, .26, .22, (.48, .42, .28)), (0, .56, .24, (.18, .16, .16)), voxel=.034)
    with at(0, .5, .34):  # pleats twist to the crown
        for i in range(12):
            a = math.tau * i / 12
            tube([(.05 * math.cos(a + .7), .06 * math.sin(a + .7), .14), (.24 * math.cos(a + .25), .2 * math.sin(a + .25), .1), (.44 * math.cos(a), .36 * math.sin(a) - .08, -.04)], .07, 'dough', r_end=.055)
        ball(0, 0, .17, (.13, .12, .08), 'dough')
    for s in (-1, 1):
        ball(s * .26, -.12, .46, (.12, .14, .06), 'ink')
        ball(s * .26 - .035, -.06, .515, .04, 'white')
        ball(s * .48, -.3, .4, (.09, .055, .03), 'fleshL')
    tube([(-.12, -.32, .46), (0, -.39, .47), (.12, -.32, .46)], .028, 'ink')
    drips(0, -.58, .3, 1.0, [(-.42, .16), (-.12, .24), (.18, .14), (.44, .22)], 'lime', .07)
    for x, y, r in ((-.72, .34, .07), (.74, .28, .09), (.62, .5, .05)):
        ball(x, y, .24, r, 'lime')


@item('ratking')
def _():
    for i in range(3):  # three rats, one tail
        with at(0, 0, 0, rot=i * 120 + 14):
            fuse('cloth' if i != 1 else 'leatherD', (0, .42, .2, (.25, .32, .25)), (0, .72, .2, (.19, .19, .19)), (0, .88, .17, (.1, .1, .1)), voxel=.024, amp=.03, freq=9)
            for s in (-1, 1):
                cyl(s * .16, .68, .34, .09, .04, 'cloth' if i != 1 else 'leatherD', bevel=.015)
                cyl(s * .16, .68, .362, .06, .02, 'fleshL', bevel=.006)
                ball(s * .08, .82, .3, .034, 'gRed')
                tube([(s * .06, .9, .22), (s * .2, .92, .24), (s * .28, .88, .2)], .007, 'cream')
                fuse('fleshL', ([(s * .2, .56, .1), (s * .32, .66, .09)], .045, .03), voxel=.014)
            ball(0, .955, .18, .04, 'flesh')
            if i == 0:
                lathe([(.17, 0), (.17, .03), (.1, .09), (.02, .11)], 'steel', y=.7, z=.36, axis='z')
            if i == 1:
                stitches([(-.12, .34), (0, .42), (.1, .52)], .45, 'cream', .08, .014, cross=.05)
            if i == 2:
                poly(rr(.26, .2, .04), .46, .08, 'leather', y=.42, bevel=.025)
                box(0, .42, .51, .08, .05, .02, 'brass', bevel=.006)
    for i in range(6):  # the knot
        a = i * 1.05
        tube([(.3 * math.cos(a), .3 * math.sin(a), .22), (.16 * math.cos(a + 1.2), .16 * math.sin(a + 1.2), .36), (.17 * math.cos(a + 2.6), .17 * math.sin(a + 2.6), .33), (.26 * math.cos(a + 3.5), .26 * math.sin(a + 3.5), .24)], .05, 'fleshL', r_end=.03)
    with at(0, 0, .42):  # crown of bottle caps
        tor(0, 0, 0, .15, .035, 'brass')
        for i in range(6):
            a = math.tau * i / 6
            cone(.16 * math.cos(a), .16 * math.sin(a), .07, .035, .13, 'brass', axis='z', seg=8)
        ball(0, 0, .03, (.09, .09, .06), 'gAmber')


@item('queen')
def _():
    for s in (-1, 1):  # wings under the body
        for a, ln, w in ((52, .92, .24), (102, .74, .19)):
            with at(s * .16, .2, .16, rot=-s * a):
                poly(soft([(0, 0), (-w * .7, ln * .5), (-w * .4, ln * .9), (w * .2, ln), (w * .8, ln * .7), (w * .6, ln * .3)], 4), 0, .025, 'ice', bevel=.008)
                for k in (-.4, .1, .5):
                    tube([(0, .04, .02), (w * k, ln * .5, .022), (w * k * .9, ln * .85, .02)], .011, 'dark', r_end=.004)
    fuse('peach', (0, -.3, .26, (.3, .36, .28)), (0, -.62, .2, (.19, .22, .18)), voxel=.024)
    for y, r in ((-.12, .3), (-.3, .325), (-.48, .29), (-.63, .21)):
        tube([(-r, y, .22), (-r * .7, y - .02, .3 + r * .62), (0, y - .03, .27 + r * .88), (r * .7, y - .02, .3 + r * .62), (r, y, .22)], .036, 'ink')
    cone(0, -.9, .2, .05, .18, 'chrome', rot=180, seg=10)
    ball(0, .16, .3, (.24, .22, .22), 'dark')
    poly(soft([(-.16, -.14), (.16, -.14), (.2, .06), (0, .16), (-.2, .06)], 4), .5, .06, 'amber', y=.16, bevel=.03)
    rivets([(-.1, .1), (.1, .1), (0, .24)], .54, .022, 'chrome')
    ball(0, .48, .28, (.2, .16, .17), 'peach')
    for s in (-1, 1):
        ball(s * .14, .52, .38, (.085, .12, .08), 'gRed')
        tube([(s * .06, .6, .36), (s * .16, .78, .4), (s * .3, .86, .34)], .02, 'ink', r_end=.012)
        cone(s * .06, .68, .28, .03, .14, 'ink', rot=s * 12, seg=8)
        for y, x1, y1 in ((.24, .5, .44), (.08, .56, .02), (-.02, .5, -.34)):
            tube([(s * .18, y, .2), (s * .38, (y + y1) / 2 + .06, .3), (s * x1, y1, .08)], .03, 'dark', r_end=.012)
        poly(star_pts(.05, .022, 3), .42, .02, 'brass', x=s * .07, y=.6, bevel=.003)
    poly([(-.13, 0), (.13, 0), (.15, .1), (.07, .05), (0, .13), (-.07, .05), (-.15, .1)], .47, .04, 'brass', y=.46, bevel=.008)
    drips(0, -.72, .34, .12, [(0, .12)], 'lime', .024)
