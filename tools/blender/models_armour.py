"""Shields, armour and things worn."""
from parts import *


@item('buckler')
def _():
    lathe([(.9, 0), (.95, .03), (.95, .08), (.88, .11), (.8, .10), (.74, .16), (.5, .25), (.44, .25), (.42, .29), (.2, .33), (.0, .335)], 'steel', z=.04, axis='z', bevel=.012, seg=72)
    tor(0, 0, .13, .915, .035, 'chrome')
    tor(0, 0, .29, .47, .022, 'gun')
    for i in range(12):
        a = math.tau * i / 12 + .13
        rivets([(.85 * math.cos(a), .85 * math.sin(a))], .16, .032, 'brass')
    lathe([(.7, .185), (.58, .235)], 'red', z=.04, axis='z', arc=(15, 75))
    lathe([(.7, .185), (.58, .235)], 'red', z=.04, axis='z', arc=(195, 255))
    # bakelite knob on a riveted strap
    poly(rr(.62, .17, .08), .4, .04, 'gun', bevel=.012, rot=-30)
    with at(rot=-30):
        rivets([(-.25, 0), (.25, 0)], .43, .035, 'chrome')
    cyl(0, 0, .46, .09, .12, 'brass')
    lathe([(.1, 0), (.17, .04), (.19, .11), (.13, .17), (.02, .185)], 'redD', z=.5, axis='z', soft=True)
    shine(-.06, .07, .665, .045, .025, 35)
    for x0, y0, x1, y1 in ((.42, -.6, .66, -.34), (.5, -.62, .68, -.44), (-.72, .3, -.56, .5)):
        tube([(x0, y0, .245), (x1, y1, .245)], .013, 'gun', smooth=False)
    for x, y, r in ((.3, -.52, .09), (-.6, -.08, .06)):  # dents
        ball(x, y, .255 if r > .07 else .24, (r, r * .8, .014), 'gun')


@item('urchinshield')
def _():
    cyl(0, 0, .1, .6, .16, 'gun', bevel=.04)
    tor(0, 0, .18, .58, .05, 'brass')
    for i in range(18):
        a = i * 20 + random.uniform(-3, 3)
        ln, r = (.42 if i % 2 else .34), math.radians(a)
        d = .56 + ln / 2
        cone(d * math.cos(r), d * math.sin(r), .16, .062, ln, 'plum', rot=a - 90, seg=12)
        t = d + ln * .32
        cone(t * math.cos(r), t * math.sin(r), .17, .03, ln * .36, 'berryL', rot=a - 90, seg=10)
    lump(0, 0, .22, (.5, .5, .3), 'plumD', .03, 5)
    for ring, n, tilt, ln in ((.38, 13, 50, .3), (.22, 8, 28, .3), (.06, 3, 8, .28)):
        for i in range(n):
            a = 360 * i / n + ring * 90
            r = math.radians(a)
            z = .22 + .3 * math.sqrt(max(0, 1 - (ring / .5) ** 2))
            with at(ring * math.cos(r), ring * math.sin(r), z, rot=a):
                with at(ry=tilt):
                    cone(0, 0, ln * .4, .05, ln, 'plum', axis='z', seg=10)
                    cone(0, 0, ln * .7, .026, ln * .42, 'berryL', axis='z', seg=8)
    for i in range(6):
        a = math.tau * i / 6 + .26
        ball(.47 * math.cos(a), .47 * math.sin(a), .34, .055, 'gViolet')


@item('plating')
def _():
    poly(rr(1.86, 2.86, .26), .06, .14, 'dark', bevel=.05)
    # three overlapping lames
    for y, h, m, z in ((.92, .92, 'teal', .24), (.03, .86, 'cream', .2), (-.94, .9, 'teal', .16)):
        poly([(-.88, -h / 2 + .12), (-.76, -h / 2), (.76, -h / 2), (.88, -h / 2 + .12), (.88, h / 2 - .1), (.78, h / 2), (-.78, h / 2), (-.88, h / 2 - .1)], z, .14, m, y=y, bevel=.045)
        seam([(-.76, -h / 2 + .15), (-.68, -h / 2 + .09), (.68, -h / 2 + .09), (.76, -h / 2 + .15), (.76, h / 2 - .13), (.7, h / 2 - .09), (-.7, h / 2 - .09), (-.76, h / 2 - .13)], z + .073, y=y)
        bolts([(sx * .81, y + sy * (h / 2 - .17)) for sx in (-1, 1) for sy in (-1, 1)], z + .085, .042, 'chrome')
    # roundel
    cyl(0, .93, .315, .3, .02, 'cream', bevel=.004)
    tor(0, .93, .325, .3, .016, 'ink')
    poly(star_pts(.25, .11), .34, .03, 'red', y=.92, bevel=.008)
    chevrons(-.22, .03, .278, .82, .34, 5, 'rust')
    vent(.52, .03, .28, .34, .4, 5)
    # riveted repair patch and a stitched gash
    poly([(-.26, -.2), (.2, -.24), (.28, .14), (-.2, .22)], .25, .05, 'copper', x=-.36, y=-.94, bevel=.015)
    rivets([(-.56, -1.08), (-.2, -1.12), (-.14, -.86), (-.5, -.8)], .285, .028, 'brass')
    stitches([(.16, -.74), (.34, -.9), (.36, -1.08), (.58, -1.2)], .24, 'chrome', .09, .018, cross=.055)
    tube([(.16, -.74, .235), (.34, -.9, .235), (.36, -1.08, .235), (.58, -1.2, .235)], .014, 'ink')
    for s in (-1, 1):  # shoulder lugs
        box(s * .6, 1.4, .2, .28, .1, .2, 'gun', bevel=.03)


@item('ossuary')
def _():
    poly(soft([(-.84, 1.3), (-.4, 1.4), (.4, 1.4), (.84, 1.3), (.9, .5), (.82, -.3), (.56, -1.02), (0, -1.38), (-.56, -1.02), (-.82, -.3), (-.9, .5)], 4), .06, .16, 'leatherD', bevel=.06)
    stitches([(-.74, 1.18), (-.79, .5), (-.72, -.3), (-.5, -.94), (0, -1.25), (.5, -.94), (.72, -.3), (.79, .5), (.74, 1.18)], .15, 'bone', .1, .014)
    with merged():
        for i in range(10):  # vertebrae
            y = .56 - i * .155
            box(0, y, .24, .17 - i * .006, .11, .16, 'bone', bevel=.035)
    for i in range(10):
        y = .56 - i * .155
        cone(0, y, .36, .035, .09, 'boneD', axis='z', seg=8)
    for i, y in enumerate((.5, .2, -.1, -.4, -.68)):
        w = .78 - i * .075 - (.06 if i == 4 else 0)
        for s in (-1, 1):
            tube([(s * .07, y, .3), (s * w * .5, y + .09, .42), (s * w * .95, y - .02, .36), (s * w, y - .2, .24), (s * w * .72, y - .29, .2)], .062, 'bone', r_end=.026)
    fuse('bone', (0, 1.04, .36, (.34, .3, .26)), (0, .8, .36, (.21, .16, .2)), (-.25, .92, .36, (.12, .1, .14)), (.25, .92, .36, (.12, .1, .14)), voxel=.026)
    for s in (-1, 1):
        ball(s * .14, 1.02, .58, (.1, .1, .07), 'ink')
        ball(s * .14, 1.02, .635, .04, 'gRed')
        fuse('bone', ([(s * .28, 1.2, .3), (s * .52, 1.34, .34), (s * .76, 1.22, .34), (s * .82, .98, .3)], .1, .03), voxel=.02)
        ball(s * .8, .72, .2, .1, 'bone')
    poly([(-.045, -.05), (.045, -.05), (0, .07)], .62, .03, 'ink', y=.88, bevel=0)
    with merged():
        for i in range(5):
            box(-.12 + i * .06, .72, .55, .045, .09, .06, 'white', bevel=.012)
    ball(0, -1.06, .2, (.15, .16, .14), 'gRed')
    for a in range(0, 360, 60):
        r = math.radians(a + 30)
        cone(.2 * math.cos(r), -1.06 + .2 * math.sin(r), .22, .045, .14, 'bone', rot=a + 120, seg=10)


@item('bulkhead')
def _():
    poly(rr(1.9, 2.9, .42), .08, .2, 'gun', bevel=.06)
    seam(rr(1.72, 2.72, .36), .185, 'ink', .016)
    poly(rr(1.5, 2.5, .3), .2, .14, 'tealD', bevel=.05)
    seam(rr(1.34, 2.34, .25), .275, 'ink', .012)
    bolts([(sx * .84, y) for sx in (-1, 1) for y in (-1.02, -.5, 0, .5, 1.02)] + [(x, sy * 1.34) for x in (-.36, .36) for sy in (-1, 1)], .2, .048, 'chrome')
    for y in (.62, -.62):  # hinges on the left edge
        box(-.84, y, .3, .22, .34, .16, 'dark', bevel=.035)
        cyl(-.9, y, .36, .06, .4, 'brass', axis='y')
    # porthole
    cyl(0, .84, .28, .34, .08, 'dark', bevel=.02)
    ball(0, .84, .28, (.27, .27, .09), 'gCyan')
    tor(0, .84, .33, .3, .055, 'brass')
    for i in range(8):
        a = math.tau * i / 8 + .2
        cyl(.3 * math.cos(a), .84 + .3 * math.sin(a), .39, .026, .03, 'steel', seg=6, bevel=.005)
    for x in (-.1, .1):
        tube([(x, .6, .4), (x, 1.08, .4)], .022, 'dark', smooth=False)
    # wheel and locking bars
    for s in (-1, 1):
        tube([(s * .16, -.14, .32), (s * .74, -.14, .32)], .045, 'chrome', smooth=False)
        box(s * .66, -.14, .31, .13, .2, .12, 'dark', bevel=.025)
        tube([(0, -.14 + s * .16, .32), (0, -.14 + s * .44, .32)], .045, 'chrome', smooth=False)
    cyl(0, -.14, .34, .16, .14, 'dark')
    valve(0, -.14, .46, .38, 'red')
    box(0, -.92, .28, 1.12, .34, .05, 'amber', bevel=.015)
    chevrons(0, -.92, .308, 1.06, .3, 6)
    screws([(-.5, -.82), (.5, -.82), (-.5, -1.02), (.5, -1.02)], .315, .026)
    tube([(-.42, .34, .29), (-.44, .16, .29), (-.4, .02, .285)], .024, 'rust', r_end=.008)
    tube([(.56, -.46, .29), (.57, -.62, .29)], .024, 'rust', r_end=.008)


@item('colander')
def _():
    with at(0, -.16, 0, rx=-12):
        lathe([(.8, 0), (.79, .1), (.72, .3), (.54, .5), (.28, .6), (.01, .62)], 'chrome', z=.0, soft=True, seg=72)
        with merged():  # drained by the dozen
            for h, r, n, o in ((.13, .79, 13, 0), (.24, .75, 12, .5), (.35, .67, 10, 0), (.45, .57, 8, .5)):
                for i in range(n):
                    a = math.radians(14 + (i + o) * 152 / n)
                    with at(r * math.cos(a), h, r * math.sin(a), rot=0, ry=90 - math.degrees(a)):
                        cyl(0, 0, .0, .034, .05, 'ink', bevel=0, seg=14)
        tor(0, .0, 0, .82, .06, 'steel', axis='y')
        tor(0, .56, 0, .34, .02, 'steel', axis='y')
    poly(soft([(-.72, .06), (.72, .06), (.8, -.06), (.62, -.2), (-.62, -.2), (-.8, -.06)], 4), .74, .06, 'red', y=-.2, bevel=.025)
    box(0, -.25, .785, 1.02, .1, .03, 'ink', bevel=.01)
    box(0, -.25, .795, .92, .045, .025, 'gAmber', bevel=.006)
    screws([(-.64, -.25), (.64, -.25)], .775, .035, 'chrome')
    for s in (-1, 1):  # pan handles for ears
        tube([(s * .76, .02, .3), (s * .93, .06, .3), (s * .93, -.16, .3), (s * .78, -.16, .3)], .045, 'dark')
        rivets([(s * .78, .02), (s * .79, -.16)], .36, .03, 'brass')
        tube([(s * .6, -.3, .5), (s * .42, -.44, .5), (0, -.47, .52)], .035, 'leather', flat=.5)
    box(0, -.45, .55, .16, .07, .04, 'brass', bevel=.012)
    lens(0, .16, .66, .085, 'gAmber', 'brass')


@item('mitts')
def _():
    for s in (-1, 1):
        with at(s * .47, 0, 0, rot=s * -5, s=(s, 1, 1)):
            fuse('suede', (.06, .2, .16, (.27, .25, .16)), (.06, .02, .16, (.25, .22, .17)), ([(-.14, -.04, .16), (-.28, .08, .18), (-.3, .22, .18)], .1, .085), voxel=.022, amp=.015, freq=7)
            poly(soft([(-.17, -.12), (.17, -.12), (.2, .1), (.12, .26), (-.12, .26), (-.2, .1)], 4), .315, .03, 'leather', x=.07, y=.14, bevel=.015)
            stitches([(-.1, .02), (-.13, .22), (-.04, .37), (.18, .37), (.27, .22), (.24, .02)], .335, 'cream', .055, .009)
            for t in (-.07, .07, .21):  # finger seams
                tube([(t, .24, .33), (t + .005, .42, .25)], .012, 'ink')
            for y in (-.24, -.32, -.4):  # quilted cuff
                fuse('cream', ([(-.2, y, .16), (.32, y, .16)], .075), (.06, y, .17, (.3, .06, .16)), voxel=.022, smooth=3)
            tube([(-.26, -.2, .28), (.06, -.2, .345), (.36, -.2, .28)], .03, 'red', flat=.6)
            rivets([(-.1, -.2), (.22, -.2)], .37, .03, 'brass')
            for x, y in ((.02, .16), (.15, .08)):  # scorch marks
                ball(x, y, .333, (.045, .035, .008), 'ink')
            tube([(.32, -.4, .2), (.42, -.44, .2), (.42, -.3, .2), (.34, -.3, .2)], .018, 'red')


@item('gauntlets')
def _():
    for s in (-1, 1):
        with at(s * .47, 0, 0, s=(s, 1, 1)):
            poly([(-.24, -.16), (.27, -.16), (.32, .0), (.3, .2), (-.24, .2), (-.3, .02)], .2, .3, 'dark', x=.02, y=.05, bevel=.06)
            for i, x in enumerate((-.19, -.04, .11, .26)):  # fingers: two armoured joints each
                h = .02 if i in (1, 2) else 0
                box(x + .01, .28 + h, .24, .125, .13, .24, 'gun', bevel=.035)
                box(x + .01, .4 + h, .2, .11, .1, .2, 'steel', bevel=.035)
                cyl(x + .01, .345 + h, .33, .03, .12, 'brass', axis='x')
            box(-.31, .07, .2, .13, .27, .2, 'steel', rot=24, bevel=.04)
            lens(.03, .06, .35, .105, 'gRed', 'brass', 4)
            box(.03, -.1, .37, .34, .05, .04, 'gAmber', bevel=.01)
            cyl(.03, -.2, .2, .22, .08, 'brass', axis='y', bevel=.02)
            cyl(.03, -.33, .2, .25, .2, 'dark', axis='y', bevel=.03)
            fins(0, 0, 0, 0, .01, 1, 'dark')
            for o in (-.38, -.33, -.28):
                tor(.03, o, .2, .252, .014, 'copper', axis='y')
            for x in (-.17, .23):  # wrist pistons
                cyl(x, -.14, .37, .022, .24, 'chrome', axis='y')
                cyl(x, -.3, .37, .036, .14, 'steel', axis='y')
            hose([(.3, .06, .3), (.42, -.1, .28), (.36, -.32, .28)], .03, 'copper', 'brass')


@item('boots')
def _():
    for x in (-.5, .42):
        with at(x, 0):
            poly(soft([(-.24, -.3), (.36, -.3), (.42, -.18), (.3, -.03), (.12, .06), (.1, .34), (-.24, .34), (-.27, .1)], 5), .2, .36, 'dark', bevel=.07)
            poly(soft([(.12, -.3), (.4, -.3), (.44, -.18), (.32, -.06), (.16, -.06)], 4), .22, .4, 'steel', bevel=.06)  # toe cap
            rivets([(.18, -.1), (.18, -.24)], .43, .024, 'brass')
            box(.06, -.365, .2, .78, .17, .42, 'red', bevel=.03)  # magnet sole
            for t in (-.22, -.02, .18, .38):
                box(t, -.46, .22, .09, .06, .4, 'ink', bevel=.015)
            for t in (-.2, .32):
                box(t, -.4, .42, .14, .08, .03, 'chrome', bevel=.01)
            cyl(-.07, .38, .2, .2, .12, 'leather', axis='y', bevel=.03)
            for y in (.02, .13, .24):  # buckled straps
                box(-.07, y, .39, .36, .055, .04, 'leather', bevel=.012)
                box(.02, y, .42, .08, .075, .025, 'brass', bevel=.008)
            box(-.02, -.12, .395, .22, .05, .03, 'gCyan', bevel=.01)
            hose([(-.24, .24, .28), (-.36, .1, .28), (-.34, -.16, .28), (-.22, -.26, .3)], .032, 'copper', 'brass')
            cyl(-.16, -.2, .4, .06, .04, 'steel', bevel=.01)


@item('warhelm')
def _():
    with at(0, -.14, 0, rx=-12):
        lathe([(.8, 0), (.79, .1), (.72, .3), (.54, .5), (.28, .6), (.01, .62)], 'tealD', soft=True, seg=72)
        with merged():
            for h, r, n in ((.13, .79, 13), (.35, .67, 10)):
                for i in range(n):
                    a = math.radians(14 + i * 152 / n)
                    with at(r * math.cos(a), h, r * math.sin(a), rot=0, ry=90 - math.degrees(a)):
                        cyl(0, 0, 0, .032, .05, 'ink', bevel=0, seg=14)
        tor(0, 0, 0, .82, .065, 'brass', axis='y')
        tube([(0, .03, .84), (0, .3, .74), (0, .52, .5), (0, .62, .16)], .05, 'red', flat=.7)
    box(0, -.27, .8, 1.16, .17, .05, 'dark', bevel=.03)
    box(0, -.27, .83, 1.04, .08, .03, 'gRed', bevel=.01)
    # the relay optic, bolted over one eye
    barrel(.12, .5, .1, .74, .15, 'teal', bands=(.2, .42), band='brass')
    lathe([(.15, 0), (.21, .06), (.22, .18), (.19, .2)], 'dark', x=.5, y=.1, z=.74, axis='x')
    lens(.2, .1, .88, .085, 'gRed', 'steel', 6)
    cord([(.1, .12, .8), (-.12, .3, .74), (-.42, .26, .62), (-.66, .06, .44)], .026)
    for s in (-1, 1):
        cyl(s * .84, -.1, .34, .13, .1, 'steel', axis='x', bevel=.025)
        bolts([(s * .8, -.1)], .5, .04, 'brass')
        tube([(s * .6, -.3, .5), (s * .42, -.44, .5), (0, -.47, .52)], .035, 'leather', flat=.5)
    tube([(-.86, 0, .34), (-.88, .3, .32), (-.86, .46, .3)], .016, 'chrome', r_end=.008)
    ball(-.86, .46, .3, .035, 'gRed')


@item('reactive')
def _():
    poly(rr(1.86, 2.86, .26), .06, .14, 'dark', bevel=.05)
    for y, h, m, z in ((.98, .8, 'cream', .22), (-1.0, .78, 'teal', .22)):
        poly([(-.88, -h / 2 + .12), (-.76, -h / 2), (.76, -h / 2), (.88, -h / 2 + .12), (.88, h / 2 - .1), (.78, h / 2), (-.78, h / 2), (-.88, h / 2 - .1)], z, .16, m, y=y, bevel=.045)
        bolts([(sx * .81, y + sy * (h / 2 - .17)) for sx in (-1, 1) for sy in (-1, 1)], z + .095, .042, 'chrome')
    chevrons(0, 1.06, .31, 1.2, .26, 7, 'rust')
    # the barrier coil sits in the belly
    cyl(0, 0, .16, .8, .14, 'gun', bevel=.04)
    n = 24
    pts = []
    for i in range(n * 14 + 1):
        t = math.tau * i / (n * 14)
        R = .56 + .13 * math.cos(t * n)
        pts.append((R * math.cos(t), R * math.sin(t), .3 + .12 * math.sin(t * n)))
    tube(pts, .036, 'copper', smooth=False)
    tor(0, 0, .3, .56, .09, 'tealD')
    lens(0, 0, .34, .25, 'gCyan', 'steel', 8)
    for a in (30, 90, 150, 210, 270, 330):
        t = math.radians(a)
        box(.62 * math.cos(t), .62 * math.sin(t), .42, .3, .12, .1, 'steel', rot=a, bevel=.025)
        screws([(.66 * math.cos(t), .66 * math.sin(t))], .475, .032)
    for s in (-1, 1):  # field lines out to the plates
        for y in (.72, -.72):
            tube([(s * .4, y * .8, .34), (s * .62, y, .34), (s * .66, y * 1.32, .33)], .03, 'gCyan', r_end=.014)
        cord([(s * .78, .2, .24), (s * .88, 0, .24), (s * .78, -.24, .24)], .035)
        box(s * .6, 1.4, .2, .28, .1, .2, 'gun', bevel=.03)
    vent(0, -1.06, .3, .8, .3, 5)


@item('carapace')
def _():
    out = [(-.86, .5), (-.74, 1.0), (-.4, 1.3), (0, 1.38), (.4, 1.3), (.74, 1.0), (.86, .5), (.8, -.2), (.6, -.9), (.28, -1.3), (0, -1.38), (-.28, -1.3), (-.6, -.9), (-.8, -.2)]
    poly(soft(out, 4), .06, .14, 'leatherD', bevel=.06)
    # shell plates lap from the tail up to the collar, a keel runs down the middle
    for i, (y, w, d) in enumerate(((-1.14, .3, .2), (-.92, .44, .22), (-.68, .56, .25), (-.42, .66, .28), (-.14, .73, .31), (.16, .77, .34), (.48, .78, .36))):
        plate_ = soft([(-w, .16), (-w * .5, .22), (0, .24), (w * .5, .22), (w, .16), (w * .92, -.1), (w * .4, -.18), (0, -.22), (-w * .4, -.18), (-w * .92, -.1)], 4)
        poly(plate_, d - .06, .16, 'pepper' if i % 2 else 'redD', y=y, bevel=.06)
        tube([(-w * .84, y - .09, d + .01), (-w * .4, y - .155, d + .025), (0, y - .19, d + .03), (w * .4, y - .155, d + .025), (w * .84, y - .09, d + .01)], .015, 'peach')
        for s in (-1, 1):
            cone(s * (w + .05), y - .02, .22, .05, .2, 'bone', rot=-s * 112, seg=12)
            for k in (.34, .56, .76):
                ball(s * w * k, y + .05 - k * .05, d + .018, .022, 'cream')
        cone(0, y - .04, d + .06, .05, .13, 'bone', axis='z', seg=10)
    fuse('pepper', ([(-.56, .84, .3), (-.3, .98, .38), (0, 1.02, .4), (.3, .98, .38), (.56, .84, .3)], .2, .2), voxel=.03, amp=.04, freq=6)  # collar
    for s in (-1, 1):  # a claw folded over each shoulder
        fuse('pepper', (s * .56, 1.06, .42, (.22, .17, .15)), ([(s * .64, 1.14, .44), (s * .84, 1.24, .44), (s * .8, 1.38, .4)], .09, .02), ([(s * .5, 1.16, .44), (s * .56, 1.32, .44), (s * .72, 1.38, .4)], .07, .02), voxel=.018)
        stitches([(s * .3, .8), (s * .12, .82)], .56, 'cream', .08, .016, cross=.05)
        hose([(s * .16, .92, .56), (s * .34, .72, .6), (s * .3, .5, .46)], .04, 'copper', 'brass')
    cyl(0, .95, .56, .17, .1, 'brass', bevel=.02)
    lens(0, .95, .62, .11, 'gAmber', 'brass', 6)


@item('thrusters')
def _():
    for x in (-.5, .42):
        with at(x, 0):
            poly(soft([(-.24, -.24), (.36, -.24), (.42, -.12), (.3, .02), (.12, .1), (.1, .38), (-.24, .38), (-.27, .12)], 5), .2, .36, 'tealD', bevel=.07)
            poly(soft([(.12, -.24), (.4, -.24), (.44, -.12), (.32, 0), (.16, 0)], 4), .22, .4, 'brass', bevel=.06)
            box(.06, -.28, .2, .76, .1, .42, 'dark', bevel=.03)
            for t, k in ((-.18, 1), (.1, .85), (.32, .7)):  # nozzles under the sole
                lathe([(.07 * k, .1), (.075 * k, .06), (.11 * k, 0)], 'steel', x=t, y=-.4, z=.26)
                cone(t, -.435, .26, .06 * k, .11, 'gAmber', rot=180, seg=14)
            cyl(-.07, .42, .2, .2, .08, 'leather', axis='y', bevel=.03)
            canister_ = (-.09, .14)
            cyl(canister_[0], canister_[1], .44, .1, .36, 'pAmber', axis='y', bevel=.02)  # the battery, strapped on
            for y in (.0, .29):
                cyl(-.09, y, .44, .112, .05, 'dark', axis='y', bevel=.012)
            poly([(.05, .12), (-.08, -.02), (-.01, -.02), (-.05, -.12), (.08, .03), (.01, .03)], .55, .02, 'ink', x=-.09, y=.14, bevel=.003)
            cord([(-.09, .34, .46), (.1, .34, .42), (.2, .1, .42), (.24, -.06, .44)], .026)
            box(.2, -.13, .43, .16, .04, .03, 'gCyan', bevel=.01)
