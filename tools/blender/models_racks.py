"""Racks: the containers gear stands in. Floors stay calm and dark so gear reads clearly on top."""
from parts import *


def tray(w, h, floor, line, pad=.86, r=.07, stud='gun'):
    """Floor with one shallow recess per cell, dividers and studs at the crossings."""
    box(0, 0, -.02, w - .08, h - .08, .06, line, bevel=.02)
    for i in range(w):
        for j in range(h):
            poly(rr(pad, pad, r), .02, .05, floor, x=-w / 2 + .5 + i, y=-h / 2 + .5 + j, bevel=.025)
    for i in range(1, w):
        for j in range(h + 1):
            cyl(-w / 2 + i, max(-h / 2 + .14, min(h / 2 - .14, -h / 2 + j)), .045, .035, .03, stud, seg=16, bevel=.008)
    for j in range(1, h):
        for x in (-w / 2 + .14, w / 2 - .14):
            cyl(x, -h / 2 + j, .045, .035, .03, stud, seg=16, bevel=.008)


def rails(w, h, m, t=.1, z=.1, d=.2, inset=.05, bevel=.03):
    for s in (-1, 1):
        box(s * (w / 2 - inset), 0, z, t, h - .06, d, m, bevel=bevel)
        box(0, s * (h / 2 - inset), z, w - .06, t, d, m, bevel=bevel)


def corners(w, h, m, size=.26, z=.21, bolt=None):
    """L-shaped corner brackets."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            with at(sx * (w / 2 - .03), sy * (h / 2 - .03), 0, s=(-sx, -sy, 1)):
                poly([(0, 0), (size, 0), (size, .1), (.13, .13), (.1, size), (0, size)], z, .05, m, bevel=.014)
                if bolt:
                    bolts([(.06, .06)], z + .03, .028, bolt)
                    rivets([(size - .05, .05), (.05, size - .05)], z + .03, .016, bolt)


@item('crate')
def _():
    tray(2, 2, 'cloth', 'woodD')
    for s in (-1, 1):  # two planks per side, slightly out of line
        for o, t in ((.045, .05), (.105, .055)):
            box(s * (1 - o), random.uniform(-.01, .01), .1 + (.03 if o < .1 else 0), t, 1.94, .2, 'wood', bevel=.014)
            box(random.uniform(-.01, .01), s * (1 - o), .1 + (.03 if o < .1 else 0), 1.94, t, .2, 'wood', bevel=.014)
        rivets([(s * .955, y) for y in (-.5, .5)] + [(x, s * .955) for x in (-.5, .5)], .245, .018, 'steel')
    corners(2, 2, 'gun', .3, .25, 'chrome')
    stitches([(-.86, 0), (.86, 0)], .05, 'bone', .09, .009)
    stitches([(0, -.86), (0, .86)], .05, 'bone', .09, .009)


@item('bandolier')
def _():
    tray(2, 1, 'cloth', 'leatherD')
    rails(2, 1, 'leather', .13, .1, .2, .065, .045)
    for y in (-.435, .435):
        stitches([(-.86, y - .045), (.86, y - .045)], .205, 'bone', .07, .009)
    for i in range(9):
        x = -.8 + i * .2
        shell(x, .335, .22, .155, .038)
        box(x, .42, .235, .1, .06, .05, 'leatherD', bevel=.012)
    box(0, -.43, .21, .26, .13, .05, 'brass', bevel=.02)
    box(0, -.43, .235, .16, .055, .03, 'leatherD', bevel=.008)
    box(.03, -.43, .25, .03, .1, .025, 'steel', bevel=.006)
    corners(2, 1, 'brass', .17, .21)


@item('sling')
def _():
    tray(1, 3, 'olive', 'oliveD')
    rails(1, 3, 'dark', .09, .1, .2, .05)
    for y in (-1.38, -.5, .5, 1.38):  # webbing straps with battery clamps
        box(0, y, .19, .94, .09, .05, 'oliveD', bevel=.012)
        stitches([(-.32, y + .03), (.32, y + .03)], .22, 'cream', .06, .007)
        for s in (-1, 1):
            box(s * .43, y, .23, .11, .15, .08, 'brass', bevel=.018)
            screws([(s * .43, y)], .275, .024, 'chrome')
    for s, g in ((-1, 'gAmber'), (1, 'gCyan')):
        for y in (-.94, 0, .94):
            box(s * .455, y, .205, .035, .34, .02, g, bevel=.006)


@item('ribcage')
def _():
    tray(2, 3, 'fleshD', 'redD', stud='bone')
    rails(2, 3, 'boneD', .1, .1, .18, .05, .045)
    with merged():  # spine down the middle
        for i in range(15):
            y = -1.36 + i * .194
            box(0, y, .07, .1, .13, .07, 'bone', bevel=.025)
    for i in range(15):
        y = -1.36 + i * .194
        for s in (-1, 1):
            cone(s * .075, y, .07, .03, .08, 'bone', rot=-s * 90, seg=10)
    for y in (-1.22, -.74, -.26, .22, .7, 1.18):
        for s in (-1, 1):
            tube([(s * .955, y - .12, .12), (s * .97, y, .27), (s * .84, y + .09, .31), (s * .66, y + .08, .22), (s * .58, y + .02, .12)], .046, 'bone', r_end=.015)
    for s in (-1, 1):
        ball(s * .93, 1.42, .2, (.08, .07, .08), 'bone')
        ball(s * .93, -1.42, .2, (.08, .07, .08), 'bone')


@item('flaskrack')
def _():
    tray(1, 4, 'tealD', 'dark', stud='brass')
    for s in (-1, 1):
        tube([(s * .45, -1.92, .15), (s * .45, 1.92, .15)], .05, 'brass', smooth=False)
        tube([(-.45, s * 1.93, .15), (.45, s * 1.93, .15)], .05, 'brass', smooth=False)
        for y in (-1.93, 1.93):
            ball(s * .45, y, .16, .075, 'copper')
        for y in (-1, 0, 1):
            cyl(s * .45, y, .15, .072, .11, 'copper', axis='y', bevel=.02)
            bolts([(s * .45, y)], .235, .024, 'chrome', 0)
    for y in (-1.5, -.5, .5, 1.5):
        tor(0, y, .055, .3, .014, 'copper')
        box(-.455, y, .21, .03, .3, .02, 'gGreen', bevel=.005)


@item('tin')
def _():
    poly(rr(.92, .92, .2), 0, .1, 'dark', bevel=.02)
    poly(rr(.76, .76, .14), .06, .04, 'gun', bevel=.02)
    seam(rr(.62, .62, .1), .082, 'ink', .008)
    out = [(*p, .15) for p in rr(.85, .85, .18)]
    tube(out, .055, 'chrome', closed=True, smooth=False)
    tube([(*p, .19) for p in rr(.72, .72, .13)], .016, 'steel', closed=True, smooth=False)
    for s in (-1, 1):  # latches
        box(s * .43, 0, .2, .07, .2, .07, 'red', bevel=.018)
        box(s * .43, 0, .24, .04, .09, .03, 'chrome', bevel=.008)
        cyl(s * .2, .43, .22, .035, .06, 'steel', seg=20)
    tube([(-.2, .43, .24), (-.17, .455, .29), (.17, .455, .29), (.2, .43, .24)], .028, 'red')
    box(0, -.425, .2, .24, .05, .04, 'amber', bevel=.01)


@item('shellrack')
def _():
    tray(3, 2, 'cloth', 'crustD', stud='brass')
    rails(3, 2, 'crust', .13, .1, .22, .065, .05)
    for x in (-1.12, -.56, 0, .56, 1.12):  # shell scutes along the long sides
        for s in (-1, 1):
            poly(soft([(-.25, 0), (-.2, .1), (0, .13), (.2, .1), (.25, 0), (.18, -.05), (-.18, -.05)], 4), .23, .08, 'bread', x=x, y=s * .925, rot=0 if s > 0 else 180, bevel=.035)
            tube([(x - .1, s * .92, .275), (x, s * .955, .28), (x + .1, s * .92, .275)], .009, 'crustD')
    for y in (-.45, .1, .6):
        for s in (-1, 1):
            poly(soft([(-.2, 0), (-.16, .08), (0, .1), (.16, .08), (.2, 0), (.14, -.04), (-.14, -.04)], 4), .23, .07, 'crumb', x=s * 1.43, y=y - .08, rot=-s * 90, bevel=.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(sx * 1.4, sy * .9, .23, .1, .1, 'brass', seg=6, bevel=.02)
            screws([(sx * 1.4, sy * .9)], .285, .042, 'steel')


@item('quiver')
def _():
    tray(3, 2, 'plumD', 'ink', stud='chrome')
    rails(3, 2, 'plumD', .12, .1, .2, .06, .045)
    for s in (-1, 1):  # folded wing membranes hug the corners
        for t in (-1, 1):
            with at(s * 1.46, t * .96, 0, s=(-s, -t, 1)):
                poly([(0, 0), (.7, 0), (.5, .1), (.4, .06), (.28, .2), (.2, .14), (.1, .42), (.06, .34), (0, .62)], .22, .04, 'plum', bevel=.012)
                for a, b in ((.68, .01), (.28, .19), (.01, .6)):
                    tube([(.03, .03, .26), (a * .55 + .02, b * .5 + .03, .29), (a, b, .25)], .022, 'steel', r_end=.008)
                ball(.045, .045, .28, .05, 'chrome')
        stitches([(-.7, s * .94), (.7, s * .94)], .205, 'berryL', .07, .009)
    for x in (-.42, 0, .42):
        for s in (-1, 1):
            box(x, s * .945, .215, .13, .075, .03, 'gun', bevel=.012)
            ball(x, s * .945, .235, .02, 'gViolet')


@item('bento')
def _():
    tray(3, 2, 'tealD', 'nori', stud='brass')
    rails(3, 2, 'red', .13, .11, .24, .065, .045)
    tube([(*p, .225) for p in rr(2.76, 1.76, .06)], .014, 'brass', closed=True, smooth=False)
    for x in (-1.05, -.35, .35, 1.05):  # lacquer wave crests
        for s in (-1, 1):
            for r in (.1, .065, .03):
                tor(x, s * .915, .235, r, .009, 'brass', arc=180, start=0 if s > 0 else 180)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(sx * 1.4, sy * .9, .2, .18, .18, .14, 'black', bevel=.03)
            poly(star_pts(.055, .025, 4), .275, .012, 'brass', x=sx * 1.4, y=sy * .9, bevel=.003)
    for s in (-1, 1):
        cyl(s * 1.44, 0, .22, .05, .1, 'brass', axis='y')
        tor(s * 1.42, 0, .22, .07, .018, 'copper')


@item('pantry')
def _():
    tray(4, 2, 'cloth', 'crustD', stud='brass')
    rails(4, 2, 'cream', .13, .1, .22, .065, .05)
    for s in (-1, 1):  # locker doors folded back along the short sides
        box(s * 1.93, 0, .2, .1, 1.5, .24, 'teal', bevel=.025)
        vent(s * 1.93, .4, .325, .07, .5, 5)
        vent(s * 1.93, -.4, .325, .07, .5, 5)
        cyl(s * 1.9, 0, .33, .055, .05, 'brass', bevel=.012)
        for x in (-1.35, -.45, .45, 1.35):  # loaf crusts baked into the rail
            fuse('crust', (x - .16, s * .93, .2, (.17, .075, .1)), (x + .02, s * .93, .21, (.17, .08, .11)), (x + .18, s * .93, .2, (.15, .075, .1)), voxel=.02, amp=.03, freq=8)
            for k in (-.14, .02, .17):
                tube([(x + k - .04, s * .89, .3), (x + k + .04, s * .97, .3)], .012, 'crumb', smooth=False)
        rivets([(x, s * .93) for x in (-1.8, -.9, 0, .9, 1.8)], .22, .03, 'brass')
    corners(4, 2, 'gun', .3, .235, 'chrome')


@item('belfry')
def _():
    tray(4, 2, 'plumD', 'ink', stud='chrome')
    rails(4, 2, 'plumD', .12, .1, .2, .06, .045)
    for s in (-1, 1):
        for x in (-1.5, -.9, -.3, .3, .9, 1.5):  # pointed belfry arches
            tube([(x - .22, s * .93, .23), (x - .12, s * .955, .3), (x, s * .97, .33), (x + .12, s * .955, .3), (x + .22, s * .93, .23)], .03, 'steel', r_end=.018)
            cone(x, s * .955, .37, .03, .1, 'chrome', axis='z', seg=8)
        for x in (-1.2, 0, 1.2):  # little bells in the rail
            lathe([(.022, .1), (.045, .08), (.055, .03), (.075, 0)], 'brass', x=x, y=s * .93 - .04, z=.25)
            ball(x, s * .93 - .05, .28, .022, 'gViolet')
        for t in (-1, 1):
            with at(s * 1.96, t * .96, 0, s=(-s, -t, 1)):
                poly([(0, 0), (.62, 0), (.44, .09), (.35, .05), (.24, .18), (.17, .12), (.09, .38), (.05, .3), (0, .56)], .22, .04, 'plum', bevel=.012)
                for a, b in ((.6, .01), (.24, .17), (.01, .54)):
                    tube([(.03, .03, .26), (a * .55 + .02, b * .5 + .03, .29), (a, b, .25)], .02, 'steel', r_end=.008)
                ball(.045, .045, .28, .05, 'chrome')
        stitches([(s * 1.94, -.4), (s * 1.94, .4)], .205, 'berryL', .07, .009)


@item('icebox')
def _():
    tray(4, 2, 'tealD', 'navy', stud='chrome')
    rails(4, 2, 'white', .13, .11, .24, .065, .045)
    tube([(*p, .225) for p in rr(3.76, 1.76, .06)], .016, 'gCyan', closed=True, smooth=False)
    for s in (-1, 1):
        for x in (-1.2, 1.2):  # latches and frost
            box(x, s * .945, .24, .3, .09, .05, 'steel', bevel=.015)
            box(x, s * .945, .27, .12, .05, .04, 'red', bevel=.01)
        for x, r in ((-1.62, .1), (-.72, .08), (-.5, .11), (-.2, .07), (.34, .09), (.58, .12), (.8, .07), (1.66, .09)):
            rock(x, s * .93, .24, (r, r * .55, r * .7), 'ice', jitter=.2)
        with merged():
            for x, ln in ((-.62, .12), (-.4, .17), (-.1, .1), (.46, .16), (.68, .11)):
                cone(x, s * (.86 - ln / 2), .2, .03, ln, 'ice', rot=0 if s < 0 else 180, seg=8)
        lens(s * 1.93, 0, .22, .05, 'gCyan', 'steel')
        for y in (-.5, .5):
            vent(s * 1.935, y, .24, .06, .36, 4, frame='steel')
    corners(4, 2, 'steel', .24, .24, 'chrome')
