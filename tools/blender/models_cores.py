"""Frame cores (one per advanced frame) and the interface icons."""
from parts import *


@item('bastion')
def _():
    out = [(-.88, .8), (0, .93), (.88, .8), (.88, .0), (.56, -.58), (0, -.93), (-.56, -.58), (-.88, .0)]
    poly(out, .08, .2, 'gun', bevel=.06)
    seam([(px * .93, py * .93) for px, py in out], .185, 'ink', .014)
    bolts([(px * .86, py * .86) for px, py in out] + [(-.77, .36), (.77, .36)], .2, .045, 'chrome')
    poly(soft([(px * .74, py * .74) for px, py in out], 3), .22, .16, 'crust', bevel=.06)
    poly(soft([(px * .6, py * .6) for px, py in out], 3), .3, .08, 'bread', bevel=.03)
    scatter(0, 0, .345, .44, .46, 18, .02, 'crumb')
    for s in (-1, 1):  # iron straps
        tube([(s * .1, .86, .26), (s * .3, .3, .37), (s * .28, -.3, .37), (s * .08, -.84, .26)], .055, 'dark', flat=.6)
        rivets([(s * .22, .56), (s * .31, 0), (s * .22, -.5)], .41, .03, 'brass')
    cyl(0, .02, .38, .31, .12, 'dark', bevel=.03)
    lens(0, .02, .46, .19, 'gCyan', 'brass', 8)
    poly([(-.09, .06), (0, .1), (.09, .06), (.08, -.03), (0, -.12), (-.08, -.03)], .56, .02, 'gWhite', y=.02, bevel=.004)


@item('furnace')
def _():
    poly(rr(1.72, 1.5, .24), .14, .3, 'rust', y=-.16, bevel=.08)
    for x in (-.5, .5):  # stacks
        lathe([(.16, 0), (.16, .3), (.21, .33), (.21, .4), (.13, .4)], 'gun', x=x, y=.54, z=.22)
        cyl(x, .92, .22, .14, .04, 'gAmber', axis='y')
        tor(x, .64, .22, .17, .025, 'brass', axis='y')
    cyl(0, .66, .2, .13, .16, 'copper', axis='y')
    arch = [(-.52, -.44), (.52, -.44), (.54, .08), (.34, .36), (-.34, .36), (-.54, .08)]
    poly(soft(arch, 3), .3, .12, 'dark', y=-.24, bevel=.035)
    poly(soft([(px * .84, py * .84) for px, py in arch], 3), .345, .06, 'ink', y=-.24, bevel=.01)
    for x, y, s, a in ((-.24, -.3, .62, 6), (.24, -.3, .6, -6), (0, -.24, .84, 0)):
        flame(x, y, s, .37 + s * .04, a)
    for x, y, r in ((-.28, -.54, .08), (-.08, -.56, .09), (.13, -.55, .08), (.3, -.54, .07)):
        rock(x, y, .5, r, 'dark', sub=2)
        ball(x + .02, y + .03, .5 + r * .7, r * .4, 'gRed')
    with merged():
        for i in range(5):
            tube([(-.32 + i * .16, -.62, .6), (-.32 + i * .16, .06, .6)], .024, 'gun', smooth=False)
    box(0, -.3, .6, .86, .05, .05, 'gun', bevel=.012)
    for s in (-1, 1):
        hose([(s * .72, -.74, .3), (s * .86, -.4, .32), (s * .84, .1, .32), (s * .6, .44, .3)], .055, 'copper', 'brass')
    bolts([(sx * .72, sy) for sx in (-1, 1) for sy in (-.76, .42)], .3, .05, 'brass')
    gauge(0, .36, .31, .13, 'brass', a=30)
    box(0, -.86, .2, 1.2, .08, .2, 'dark', bevel=.02)


@item('razor')
def _():
    for s in (-1, 1):
        for i, (a, l) in enumerate(((84, .8), (62, .98), (40, 1.1), (18, 1.16))):  # feather blades
            with at(s * .1, -.46 + i * .05, .1 + i * .055, rot=-s * a, s=(s, 1, 1)):
                ground([(-.05, .1), (-.1, l * .5), (-.03, l * .82), (.05, l)], [(.06, .1), (.12, l * .45), (.12, l * .75), (.055, l + .005)], 0, .05, 'steel' if i % 2 else 'gun', 'chrome', .5)
                tube([(-.02, .14, .058), (-.03, l * .6, .058)], .018, 'red', r_end=.006)
    poly([(-.2, .3), (.2, .3), (.28, .02), (.14, -.4), (0, -.52), (-.14, -.4), (-.28, .02)], .34, .2, 'plumD', y=-.38, bevel=.05)
    seam([(-.14, .22), (.14, .22), (.2, .02), (.1, -.32), (0, -.42), (-.1, -.32), (-.2, .02)], .443, 'gRed', .014, y=-.38)
    lens(0, -.32, .45, .13, 'gRed', 'brass', 6)
    bolts([(-.1, -.62), (.1, -.62)], .45, .03, 'chrome')
    for s in (-1, 1):
        cyl(s * .24, -.3, .36, .09, .1, 'brass')
        bolts([(s * .24, -.3)], .43, .045, 'steel')


@item('signal')
def _():
    for r in (.36, .56, .76):  # broadcast rings
        tor(0, .14, .1, r, .026, 'gCyan', arc=104, start=38)
    pts = [(-.8, -.36, .16), (-.4, -.56, .34), (0, -.62, .38), (.4, -.56, .34), (.8, -.36, .16)]
    tube(pts, .15, 'navy', flat=.8)
    for o in (.1, -.1):
        tube([(px, py + o, pz + .06) for px, py, pz in pts], .035, 'brass')
    for x, y, h, m in ((-.7, -.3, .6, 'gCyan'), (-.37, -.46, .9, 'gAmber'), (0, -.5, 1.18, 'gCyan'), (.37, -.46, .9, 'gAmber'), (.7, -.3, .6, 'gCyan')):
        z = .34 - abs(x) * .2
        cyl(x, y + .1, z, .07, .12, 'brass', axis='y', bevel=.015)
        cyl(x, y + h / 2, z, .032, h, 'steel', axis='y')
        for k in range(3):
            cyl(x, y + h * (.5 + k * .14), z, .07 - k * .012, .025, 'chrome', axis='y', bevel=.005)
        ball(x, y + h, z, .075, m)
    lens(0, -.6, .52, .14, 'gCyan', 'steel', 6)
    for s in (-1, 1):
        lens(s * .42, -.55, .44, .06, 'gRed', 'brass')
        cord([(s * .72, -.44, .26), (s * .84, -.66, .22), (s * .6, -.84, .2), (s * .2, -.78, .24)], .03)
    box(0, -.82, .2, .36, .16, .18, 'dark', bevel=.03)
    for i in range(4):
        box(-.1 + i * .07, -.82, .3, .035, .08, .02, 'gGreen', bevel=.005)


@item('shade')
def _():
    cape = [(0, .5), (.42, .4), (.64, .0), (.86, -.66), (.66, -.6), (.5, -.86), (.3, -.66), (.12, -.92), (0, -.7), (-.12, -.92), (-.3, -.66), (-.5, -.86), (-.66, -.6), (-.86, -.66), (-.64, .0), (-.42, .4)]
    poly(cape, .1, .16, 'plumD', bevel=.05)
    for x0, x1, y1 in ((.1, .12, -.8), (.22, .46, -.74), (.32, .74, -.58)):  # folds
        for s in (-1, 1):
            tube([(s * x0, .3, .2), (s * (x0 + x1) / 2, -.2, .24), (s * x1, y1, .18)], .05, 'plumD', r_end=.02)
            tube([(s * (x0 + .05), .26, .235), (s * ((x0 + x1) / 2 + .05), -.2, .275), (s * x1, y1 + .04, .2)], .012, 'berryL', r_end=.005)
    fuse('plumD', (0, .56, .24, (.36, .34, .24)), (0, .84, .2, (.14, .12, .14)), (0, .3, .22, (.42, .16, .2)), voxel=.026)
    poly(soft([(0, .3), (.2, .16), (.24, -.08), (.12, -.26), (-.12, -.26), (-.24, -.08), (-.2, .16)], 4), .46, .05, 'ink', y=.52, bevel=.02)
    tube([(v[0], v[1] + .52, .49) for v in soft([(0, .31), (.21, .17), (.25, -.08), (.12, -.27), (-.12, -.27), (-.25, -.08), (-.21, .17)], 4)], .03, 'plum', closed=True, smooth=False)
    for s in (-1, 1):
        poly([(0, .03), (.12, .07), (.1, -.02), (.02, -.035)][::1 if s > 0 else -1] if s > 0 else [(0, .03), (-.02, -.035), (-.1, -.02), (-.12, .07)], .5, .03, 'gRed', x=s * .035, y=.52, bevel=.005)
        ball(s * .3, .24, .42, .07, 'brass')
        for i in range(5):
            t = i / 4
            tor(s * .3 * (1 - t), .22 - .06 * math.sin(t * 1.57), .45, .035, .012, 'brass', rot=90 * (i % 2))
    lens(0, .12, .44, .1, 'gViolet', 'brass', 6)


@item('mender')
def _():
    fuse('flesh', (-.32, .1, .22, (.42, .52, .32)), (.34, .04, .22, (.4, .48, .3)), (0, -.2, .2, (.4, .36, .28)), voxel=.032, amp=.04, freq=4.5)
    _v = [[(-.62, .34), (-.4, .2), (-.46, -.1), (-.3, -.3)], [(-.4, .2), (-.18, .16)], [(.1, .34), (.12, .1), (.0, -.12)]]
    for pts in _v:
        tube([(px, py, .5) for px, py in pts], .036, 'jam', r_end=.014)
    cyl(.34, .06, .46, .33, .12, 'steel', bevel=.03)
    cyl(.34, .06, .52, .27, .04, 'white', bevel=.01)
    box(.34, .06, .555, .4, .13, .04, 'gGreen', bevel=.012)
    box(.34, .06, .556, .13, .4, .04, 'gGreen', bevel=.012)
    for i in range(6):
        a = math.tau * i / 6 + .5
        bolts([(.34 + .3 * math.cos(a), .06 + .3 * math.sin(a))], .53, .026, 'brass')
    stitches([(-.66, -.02), (-.48, .02), (-.28, -.06), (-.12, -.02)], .53, 'cream', .09, .017, cross=.06)
    for s, m in ((-1, 'redD'), (1, 'teal')):
        cyl(s * .28, .6, .24, .14, .2, 'chrome', axis='y', bevel=.025)
        hose([(s * .28, .66, .26), (s * .34, .88, .28), (s * .72, .86, .28), (s * .86, .5, .26), (s * .84, .1, .24)], .075, m, 'brass', rib=(.13, .08))
    hose([(-.32, -.4, .3), (-.24, -.76, .32), (.2, -.8, .32), (.36, -.44, .34)], .07, 'teal', 'brass', rib=(.13, .08))
    vessel([(.1, 0), (.14, .04), (.14, .4), (.1, .46)], -.74, -.9, .24, 'lime', .75)
    for y in (-.88, -.46):
        cyl(-.74, y, .24, .15, .05, 'steel', axis='y', bevel=.01)
    cord([(-.74, -.42, .3), (-.7, -.24, .32), (-.56, -.22, .34)], .028, 'rubber')
    veg(.7, -.62, .24, .8, -50)
    veg(.52, -.76, .24, .7, -90, 'leafD')


@item('condenser')
def _():
    poly(rr(1.8, .44, .12), .12, .26, 'dark', y=-.72, bevel=.05)
    vent(0, -.72, .27, .62, .22, 3)
    gauge(-.62, -.72, .26, .13, 'brass', a=20)
    lens(.62, -.72, .27, .1, 'gCyan', 'steel', 4)
    for s in (-1, 1):
        x = s * .46
        vessel([(.27, 0), (.35, .05), (.35, .92), (.25, 1.1), (.15, 1.16)], x, -.52, .22, None)
        cyl(x, -.02, .22, .1, .88, 'gCyan', axis='y', bevel=.02)
        helix(x, -.42, .38, .22, .2, .036, 6, 'copper')
        for y in (-.46, .4):
            cyl(x, y, .22, .37, .08, 'navy', axis='y', bevel=.02)
            for a in (-45, 0, 45):
                t = math.radians(a)
                bolts([(x + .37 * math.sin(t), y)], .22 + .37 * math.cos(t), .028, 'chrome')
        cyl(x, .72, .22, .13, .16, 'steel', axis='y', bevel=.02)
    tube([(-.46, .76, .24), (-.4, .92, .26), (0, .94, .28), (.4, .92, .26), (.46, .76, .24)], .065, 'copper')
    valve(0, .84, .4, .14, 'red')
    for x, y, r, a in ((-.86, -.44, .1, 20), (-.02, -.4, .13, 4), (.1, -.44, .09, -24), (.86, -.42, .11, -18), (-.12, -.46, .08, 26)):
        rock(x, y, .42, (r * .6, r * 1.6, r * .7), 'ice', rot=a)
    for x in (-.6, -.2, .7):
        lump(x, -.5, .32, (.16, .05, .08), 'white', .12, 3)


# ------------------------------------------------------------------ icons: one cell, bold shapes that read at text size
ICONS = {}


@item('proofer')
def _():
    poly(rr(1.76, 1.7, .2), .12, .24, 'cream', bevel=.07)
    seam(rr(1.6, 1.54, .15), .243)
    bolts([(sx * .77, sy * .74) for sx in (-1, 1) for sy in (-1, 1)], .26, .05, 'chrome')
    poly(rr(1.24, .96, .12), .25, .12, 'dark', y=.12, bevel=.04)
    poly(rr(1.08, .8, .08), .3, .06, 'gAmber', y=.12, bevel=.01)
    for x, s in ((-.3, 1), (.28, .92)):  # loaves rising behind the glass
        fuse('crust', (x - .09, .02, .36, (.2 * s, .2, .13)), (x + .09, .04, .37, (.2 * s, .22, .15)), voxel=.022, amp=.03, freq=6)
        for k in (-.1, .02, .14):
            tube([(x + k - .05, -.06, .49), (x + k + .05, .14, .49)], .018, 'crumb', r_end=.01)
    for i in range(3):
        tube([(-.52, .36 - i * .24, .52), (.52, .36 - i * .24, .52)], .02, 'gun', smooth=False)
    for x in (-.24, .1, .4):
        tube([(x, .3, .42), (x + .05, .38, .42), (x - .03, .46, .4)], .03, 'white', r_end=.01)
    box(0, -.46, .34, 1.1, .08, .1, 'steel', bevel=.025)
    for i, m in enumerate(('red', 'amber', 'red')):
        cyl(-.42 + i * .3, -.66, .29, .1, .08, m, bevel=.02)
        box(-.42 + i * .3, -.62, .34, .02, .08, .02, 'ink', bevel=0)
    gauge(.52, -.66, .27, .13, 'brass', a=20)
    for s in (-1, 1):
        lathe([(.13, 0), (.13, .16), (.17, .18), (.17, .22), (.11, .22)], 'gun', x=s * .5, y=.74, z=.2)
        hose([(s * .7, -.5, .28), (s * .88, -.3, .3), (s * .88, .3, .3), (s * .7, .5, .28)], .05, 'redD', 'brass')


@item('anchor')
def _():
    poly(rr(1.8, 1.8, .4), .06, .12, 'dark', bevel=.05)
    seam(rr(1.64, 1.64, .34), .125, 'ink', .013)
    fuse('crust', (0, .1, .2, (.18, .62, .16)), ([(-.72, -.02, .2), (-.6, -.42, .2), (-.3, -.66, .2), (0, -.74, .22), (.3, -.66, .2), (.6, -.42, .2), (.72, -.02, .2)], .17, .12),
         ([(-.42, .42, .2), (.42, .42, .2)], .12), (0, -.66, .22, (.24, .2, .18)), voxel=.03, amp=.04, freq=5)
    for s in (-1, 1):  # flukes
        poly([(s * .52, -.1), (s * .74, .22), (s * .92, -.14)][::s], .26, .14, 'steel', bevel=.035)
        cyl(s * .44, .42, .2, .16, .1, 'steel', axis='x', bevel=.025)
        tube([(s * .2, -.6, .4), (s * .44, -.5, .39), (s * .6, -.3, .37)], .05, 'bread', r_end=.03)
        for y in (.3, -.1, -.3):
            tube([(s * -.07 + .02, y - .05, .36), (s * .08, y + .05, .36)], .018, 'crumb', smooth=False)
    cyl(0, -.24, .34, .27, .1, 'gun', bevel=.03)
    lens(0, -.24, .41, .17, 'gCyan', 'brass', 8)
    tor(0, .76, .2, .16, .05, 'chrome')
    for i, (x, y) in enumerate(((.18, .82), (.4, .78), (.6, .66), (.74, .48))):  # chain
        tor(x, y, .2, .085, .03, 'steel', rot=-20 - i * 18, squash=1.35 if i % 2 else .8)
    scatter(0, -.1, .36, .5, .5, 14, .02, 'crumb')
    bolts([(sx * .72, sy * .72) for sx in (-1, 1) for sy in (-1, 1)], .15, .05, 'brass')


@item('brood')
def _():
    lump(0, -.02, .1, (.88, .82, .16), 'plumD', .08, 4)
    for i in range(34):  # woven bramble nest
        a = i * 2.39
        r = .62 + .2 * math.sin(i * 1.7)
        b = a + 1.1
        tube([(r * math.cos(a), r * .92 * math.sin(a), .2 + .06 * (i % 3)), (.76 * math.cos((a + b) / 2), .7 * math.sin((a + b) / 2), .3 + .05 * (i % 3)), (r * math.cos(b), r * .92 * math.sin(b), .2)], .034, 'leatherD' if i % 3 else 'leafD', r_end=.016)
        if i % 2:
            cone(.84 * math.cos((a + b) / 2), .78 * math.sin((a + b) / 2), .32, .022, .11, 'jam', rot=math.degrees((a + b) / 2) - 90, seg=8)
    for x, y, r, a in ((-.28, .18, .26, 20), (.28, .2, .27, -16), (0, -.2, .29, 4), (-.4, -.22, .17, 50), (.42, -.2, .18, -40)):  # eggs
        ball(x, y, .34, (r * .82, r, r * .78), 'berryL' if r > .2 else 'berry', rot=a)
        shine(x - r * .3, y + r * .4, .34 + r * .66, r * .16, r * .1, 30)
    tube([(-.08, -.02, .54), (.0, -.12, .58), (-.04, -.2, .58), (.06, -.3, .56)], .016, 'ink', smooth=False)  # one is hatching
    for s in (-1, 1):
        ball(.0 + s * .06, -.17, .575, .034, 'gRed')
    ball(-.28, .2, .52, (.07, .09, .03), 'gViolet')
    ball(.3, .22, .53, (.07, .09, .03), 'gViolet')
    for x, y, a in ((-.74, .44, 40), (.78, .3, -60), (.3, -.74, 160)):
        veg(x, y, .36, .8, a)
    hose([(-.6, -.56, .3), (-.2, -.78, .34), (.3, -.7, .34), (.62, -.5, .3)], .05, 'redD', 'steel')


@item('spur')
def _():
    gear(0, 0, .14, .62, 14, 'steel', .16, 0, 'gun', 7)
    for i in range(7):  # rowel spikes
        a = math.tau * i / 7
        with at(.72 * math.cos(a), .72 * math.sin(a), .16, rot=math.degrees(a) - 90):
            cone(0, .04, 0, .09, .34, 'chrome', seg=10)
            cyl(0, -.12, 0, .1, .06, 'brass', axis='y', bevel=.015)
    tor(0, 0, .24, .44, .05, 'brass')
    for i in range(8):  # current jumps round the ring
        a = math.tau * i / 8
        b = a + .4
        tube([(.5 * math.cos(a), .5 * math.sin(a), .28), (.42 * math.cos(a + .15), .42 * math.sin(a + .15), .31), (.52 * math.cos(a + .25), .52 * math.sin(a + .25), .31), (.45 * math.cos(b), .45 * math.sin(b), .28)], .018, 'gViolet', smooth=False)
    cyl(0, 0, .28, .34, .14, 'plumD', bevel=.04)
    lens(0, 0, .37, .21, 'gRed', 'brass', 8)
    poly([(.1, .3), (-.2, -.03), (-.03, -.03), (-.09, -.3), (.2, .06), (.04, .06)], .49, .02, 'gWhite', bevel=.004, rot=0)
    for s in (-1, 1):
        cord([(s * .3, -.14, .32), (s * .5, -.4, .3), (s * .34, -.66, .24), (s * .1, -.8, .2)], .036)
    box(0, -.84, .16, .34, .12, .18, 'dark', bevel=.03)
    bolts([(-.1, -.84), (.1, -.84)], .27, .03, 'brass')


@item('cistern')
def _():
    poly(rr(1.76, 1.76, .22), .06, .12, 'dark', bevel=.045)
    bolts([(sx * .77, sy * .77) for sx in (-1, 1) for sy in (-1, 1)], .15, .05, 'brass')
    for x, h, m in ((-.46, 1.24, 'soup'), (.46, 1.24, 'soup')):  # twin tanks
        vessel([(.26, 0), (.34, .06), (.34, h - .1), (.24, h)], x, -.62, .26, m, .8 if x < 0 else .62)
        for y in (-.56, .52):
            cyl(x, y, .26, .37, .11, 'tealD', axis='y', bevel=.03)
            rivets([(x - .18, y), (x, y), (x + .18, y)], .64, .026, 'brass')
        for k in range(4):
            r = .03 + .012 * (k % 3)
            ball(x + (-.12, .1, -.04, .14)[k], -.36 + k * .2, .52, r, 'butter')
        cyl(x, .7, .26, .12, .16, 'brass', axis='y', bevel=.02)
    tube([(-.46, .78, .28), (-.4, .88, .3), (.4, .88, .3), (.46, .78, .28)], .05, 'copper')
    tube([(-.46, -.7, .28), (-.36, -.84, .3), (.36, -.84, .3), (.46, -.7, .28)], .05, 'copper')
    valve(0, .86, .38, .13, 'red')
    cyl(0, 0, .3, .17, .3, 'steel', bevel=.03)
    gauge(0, .0, .47, .17, 'brass', a=60)
    for y in (.34, -.34):
        lens(0, y, .3, .07, 'gCyan', 'brass')
    veg(-.5, .28, .6, .42, 60)
    tor(.42, -.1, .6, .06, .022, 'lime')


@item('riptide')
def _():
    cyl(0, 0, .1, .9, .2, 'tealD', bevel=.06, seg=72)
    tor(0, 0, .22, .84, .06, 'steel')
    cyl(0, 0, .2, .76, .04, 'navy', bevel=.005, seg=64)
    for i in range(6):  # impeller drives the whirl
        a = math.tau * i / 6
        pts = [((.18 + .1 * k) * math.cos(a + k * .19), (.18 + .1 * k) * math.sin(a + k * .19), .3 - k * .012) for k in range(6)]
        tube(pts, .075, 'chrome' if i % 2 else 'gCyan', r_end=.02, flat=.5)
    for k in range(3):
        r = .34 + k * .15
        tor(0, 0, .26, r, .012, 'ice', arc=200, start=k * 110)
    for i in range(12):
        a = math.tau * i / 12
        bolts([(.84 * math.cos(a), .84 * math.sin(a))], .29, .034, 'brass')
    cyl(0, 0, .32, .2, .16, 'dark', bevel=.035)
    lens(0, 0, .42, .13, 'gCyan', 'steel', 6)
    for x, y, r in ((-.56, .3, .07), (.5, .42, .08), (.44, -.48, .06), (-.4, -.5, .08), (.02, .62, .05)):
        rock(x, y, .29, r, 'ice', jitter=.25)
    for s in (-1, 1):
        hose([(s * .7, .62, .22), (s * .92, .7, .2), (s * .93, .1, .16), (s * .88, -.3, .18)], .05, 'dark', 'brass')
    poly(soft([(-.3, -.02), (0, .1), (.3, .02), (.4, .12), (.38, -.08), (.28, -.04), (0, -.1)], 4), .3, .05, 'salmon', x=.06, y=-.5, rot=18, bevel=.015)


def icon(name):
    def deco(fn):
        ICONS[name] = fn
        return fn
    return deco


def _drop(m, core):
    lathe([(.004, .47), (.07, .33), (.2, .1), (.31, -.1), (.3, -.28), (.17, -.42), (.004, -.46)][::-1], m, z=.2, soft=True)
    ball(.06, -.2, .42, (.14, .14, .06), core)
    shine(-.14, -.1, .46, .05, .12, -14)


@icon('spice')
def _():
    fuse('pepper', ([(-.16, .16, .2), (-.24, -.08, .24), (-.06, -.3, .24), (.38, -.36, .16)], .2, .04), (-.14, .16, .2, (.2, .14, .18)), voxel=.02)
    poly(soft([(-.2, -.04), (-.06, -.1), (.06, -.1), (.2, -.02), (.12, .1), (-.12, .1)], 3), .36, .08, 'leaf', x=-.12, y=.26, bevel=.03)
    tube([(-.1, .3, .38), (-.04, .42, .38), (.1, .46, .36)], .055, 'leafD')
    tube([(-.27, .06, .42), (-.33, -.1, .42), (-.22, -.27, .38)], .032, 'gWhite', r_end=.012)


@icon('sizzle')
def _():
    flame(0, -.14, 1.1, .14)


@icon('lock')
def _():
    tor(0, 0, .16, .31, .065, 'gRed')
    for a in range(4):
        box(.35 * math.cos(a * 1.5708), .35 * math.sin(a * 1.5708), .2, .26, .09, .12, 'gRed', rot=a * 90, bevel=.02)
    ball(0, 0, .2, .085, 'gWhite')


@icon('broth')
def _():
    _drop('syrup', 'butter')


@icon('mend')
def _():
    poly(rr(.86, .34, .07), .12, .18, 'leafD', bevel=.04)
    poly(rr(.34, .86, .07), .121, .18, 'leafD', bevel=.04)
    poly(rr(.72, .2, .04), .22, .06, 'gGreen', bevel=.02)
    poly(rr(.2, .72, .04), .221, .06, 'gGreen', bevel=.02)


@icon('barbs')
def _():
    for i in range(8):
        a = i * 45
        r = math.radians(a)
        cone(.33 * math.cos(r), .33 * math.sin(r), .18, .1, .3, 'chrome', rot=a - 90, seg=12)
    ball(0, 0, .22, .25, 'plum')
    cone(0, 0, .52, .09, .24, 'chrome', axis='z', seg=12)
    shine(-.12, .13, .42, .05, .03, 40)


@icon('leech')
def _():
    _drop('jam', 'pepper')


@icon('ash')
def _():
    poly(soft([(-.46, 0), (-.2, .23), (.2, .23), (.46, 0), (.2, -.23), (-.2, -.23)], 5), .12, .14, 'white', bevel=.05)
    ball(0, 0, .2, (.17, .18, .06), 'gViolet')
    ball(0, 0, .26, (.08, .09, .03), 'ink')
    box(0, 0, .36, 1.02, .13, .08, 'red', rot=42, bevel=.03)


@icon('frost')
def _():
    for a in range(6):
        with at(0, 0, .14, rot=a * 60):
            box(0, .25, 0, .085, .46, .1, 'gCyan', bevel=.02)
            for s in (-1, 1):
                box(s * .075, .31, 0, .07, .2, .09, 'gCyan', rot=-s * 48, bevel=.015)
    cyl(0, 0, .2, .13, .1, 'gWhite', seg=6, bevel=.02)


@icon('rot')
def _():
    fuse('lime', (0, .1, .18, (.38, .33, .24)), (0, -.22, .18, (.22, .16, .18)), voxel=.022)
    for s in (-1, 1):
        ball(s * .16, .06, .38, (.11, .12, .06), 'ink')
        ball(s * .15, .05, .44, .035, 'gGreen')
        box(s * .09, -.33, .32, .035, .14, .04, 'ink', bevel=0)
    poly([(-.05, -.05), (.05, -.05), (0, .06)], .41, .03, 'ink', y=-.1, bevel=0)


@icon('armor')
def _():
    p = [(-.4, .34), (0, .46), (.4, .34), (.36, -.08), (0, -.47), (-.36, -.08)]
    poly(p, .1, .18, 'steel', bevel=.05)
    poly([(px * .74, py * .74) for px, py in p], .2, .08, 'navy', bevel=.025)
    poly([(px * .74, py * .74) for px, py in ((-.4, .34), (0, .46), (0, -.47), (-.36, -.08))], .22, .07, 'berryL', bevel=.02)


@icon('charge')
def _():
    b = [(.14, .48), (-.36, -.07), (-.05, -.07), (-.16, -.48), (.36, .1), (.05, .1)]
    poly(b, .08, .12, 'brass', bevel=.02)
    poly([(px * .8, py * .84) for px, py in b], .16, .08, 'gAmber', bevel=.02)


@icon('hull')
def _():
    fuse('pepper', ([(-.21, .15, .2), (-.12, -.12, .2), (0, -.38, .18)], .23, .05), ([(.21, .15, .2), (.12, -.12, .2), (0, -.38, .18)], .23, .05), voxel=.02, smooth=3)
    shine(-.24, .24, .4, .08, .045, 40)


@icon('stun')
def _():
    tube([(.42 * math.cos(a / 4), .2 * math.sin(a / 4), .12 - .1 * math.sin(a / 4)) for a in range(26)], .04, 'berryL', closed=True)
    for x, y, r, a in ((-.26, .06, .21, 10), (.27, .12, .18, -14), (.02, -.2, .25, 0)):
        poly(star_pts(r, r * .46), .24, .08, 'brass', x=x, y=y, rot=a, bevel=.015)
        poly(star_pts(r * .72, r * .33), .29, .05, 'gAmber', x=x, y=y, rot=a, bevel=.012)


@icon('scrap')
def _():
    gear(0, 0, .12, .46, 9, 'brass', .16, hub=None)
    cyl(0, 0, .2, .28, .06, 'copper', bevel=.015)
    cyl(0, 0, .24, .17, .06, 'amber', bevel=.015)
    cyl(0, 0, .27, .1, .04, 'ink', seg=6, bevel=.01)


@icon('life')
def _():
    cyl(0, 0, .1, .45, .18, 'steel', seg=8, rot=22.5, bevel=.04)
    cyl(0, 0, .19, .34, .06, 'ink', bevel=.01)
    ball(0, 0, .2, (.27, .27, .16), 'gCyan')
    shine(-.09, .1, .36, .07, .04, 40)


@icon('dead')
def _():
    cyl(0, 0, .1, .45, .18, 'dark', seg=8, rot=22.5, bevel=.04)
    cyl(0, 0, .19, .34, .06, 'ink', bevel=.01)
    for a in (45, -45):
        box(0, 0, .25, .56, .11, .08, 'rust', rot=a, bevel=.02)


@icon('medal')
def _():
    poly([(-.28, .48), (-.06, .48), (.14, .04), (-.06, .0)], .08, .08, 'red', bevel=.015)
    poly([(.06, .48), (.28, .48), (.06, .0), (-.14, .04)], .1, .08, 'navy', bevel=.015)
    cyl(0, -.17, .18, .3, .12, 'brass', bevel=.03)
    tor(0, -.17, .24, .25, .025, 'copper')
    poly(star_pts(.19, .085), .26, .05, 'gAmber', y=-.17, bevel=.01)


@icon('nomedal')
def _():
    cyl(0, -.17, .12, .3, .12, 'dark', bevel=.03)
    cyl(0, -.17, .18, .21, .04, 'ink', bevel=.01)


def _cutlery(outline, m, dark, collar):
    """What an item reaches into its neighbour with: cutlery on the end of a feed hose. It points up and to the right; the bench turns it."""
    n = len(outline)
    way = [Vector((outline[(i + 1) % n][1] - outline[i - 1][1], outline[i - 1][0] - outline[(i + 1) % n][0])).normalized() for i in range(n)]
    with at(-.035, -.035, 0, rot=-45, s=.82):
        poly([(x + w.x * .07, y + w.y * .07) for (x, y), w in zip(outline, way)], .04, .1, 'ink', bevel=.02)
        poly(outline, .16, .16, m, bevel=.035)
        tube([(0, -.06, .25), (0, -.4, .25)], .022, dark, smooth=False)
        cyl(0, -.5, .2, .13, .2, 'gun', axis='y', bevel=.03)
        for y in (-.42, -.58):
            tor(0, y, .2, .13, .035, collar, axis='y')


@icon('star')
def _():  # a fork: three long tines on a round shoulder, still readable at 17 pixels
    half = [(.085, -.46), (.085, -.12), (.2, -.05), (.275, .06), (.295, .2), (.295, .54), (.235, .64), (.175, .54), (.168, .22), (.12, .165), (.072, .22), (.066, .56)]
    _cutlery(half + [(0, .67)] + [(-x, y) for x, y in half[::-1]], 'forkY', 'crustD', 'brass')


@icon('dia')
def _():  # a spoon
    half = [(.085, -.46), (.085, -.1)] + [(.27 * math.cos(math.radians(v)), .33 + .33 * math.sin(math.radians(v))) for v in range(-64, 90, 14)]
    _cutlery(half + [(0, .665)] + [(-x, y) for x, y in half[::-1]], 'spoonC', 'spoonD', 'chrome')
    with at(-.035, -.035, 0, rot=-45, s=.82):
        poly([(.165 * math.cos(math.tau * i / 24), .345 + .22 * math.sin(math.tau * i / 24)) for i in range(24)], .25, .03, 'spoonD', bevel=.01)
        shine(-.05, .44, .28, .03, .07, -20)


@icon('damage')
def _():
    with at(-.04, -.04, 0, rot=-45):
        ground([(-.11, -.12), (-.11, .4), (0, .62)], [(.11, -.12), (.11, .4), (.004, .625)], .1, .12, 'steel', 'chrome', .5)
        box(0, -.16, .16, .46, .1, .18, 'brass', bevel=.03)
        cyl(0, -.32, .16, .065, .24, 'leather', axis='y')
        ball(0, -.47, .16, .085, 'brass')


@icon('time')
def _():
    cyl(0, 0, .1, .44, .18, 'brass', bevel=.04)
    cyl(0, 0, .19, .34, .04, 'white', bevel=.008)
    for i in range(4):
        box(.28 * math.cos(i * 1.5708), .28 * math.sin(i * 1.5708), .22, .08, .05, .02, 'ink', rot=i * 90, bevel=0)
    box(0, .1, .235, .07, .24, .03, 'ink', bevel=.01)
    box(.08, 0, .24, .2, .07, .03, 'red', bevel=.01)
    cyl(0, .46, .14, .07, .08, 'brass', axis='y', bevel=.015)


@icon('fuse')
def _():
    box(0, 0, .14, .4, .12, .1, 'chrome', bevel=.02)
    for s, m in ((-1, 'gCyan'), (1, 'gAmber')):
        cyl(s * .26, 0, .12, .21, .14, 'dark', bevel=.03)
        ball(s * .26, 0, .2, (.14, .14, .1), m)
