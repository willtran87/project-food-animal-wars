"""The shop room behind the bench, and the loose pieces that hang or stand in it. Rendered by pack_art.py -- room.

The interface places its text and gear by screen pixels, so everything here does too: the stage is 1600 x 900, 100 pixels to a unit,
seen from slightly above. Keep the numbers in step with ROOM in src/ui/bench.js and with styles.css.
"""
from parts import *

TILT = 12
CLEAN = ('cream', 'pCream', 'pButter', 'navy', 'red', 'teal', 'pRed')  # goods, gear or words go in front of these
DIM = {'navy': .27, 'cream': .62, 'tealD': .8, 'pCream': 1.12}
S, C = math.sin(math.radians(TILT)), math.cos(math.radians(TILT))


def P(px, py, z=0):
    """World x, y of a screen pixel, for something at depth z."""
    return (px - 800) / 100, ((450 - py) / 100 + z * S) / C


def rect(x0, y0, x1, y1, z, d, m, bevel=.03):
    """Box whose front face, at depth z, covers these pixels."""
    (a, t), (b, u) = P(x0, y0, z), P(x1, y1, z)
    return box((a + b) / 2, (t + u) / 2, z - d / 2, b - a, t - u, d, m, bevel=bevel)


def frame(x0, y0, x1, y1, t, z, d, m, bevel=.035):
    rect(x0 - t, y0 - t, x1 + t, y0, z, d, m, bevel)
    rect(x0 - t, y1, x1 + t, y1 + t, z, d, m, bevel)
    rect(x0 - t, y0, x0, y1, z, d, m, bevel)
    rect(x1, y0, x1 + t, y1, z, d, m, bevel)


def at_px(pts, z):
    return [P(x, y, z) for x, y in pts]


def line(pts, z, r, m, **k):
    """Pipe or cable through screen pixels."""
    tube([(*P(x, y, z), z) for x, y in pts], r, m, **k)


def chain(px, y0, y1, z, m='steel', r=.05):
    n = max(2, round((y1 - y0) / 15))
    for i in range(n):
        x, y = P(px, y0 + (y1 - y0) * (i + .5) / n, z)
        tor(x, y, z, r * 1.25, r * .42, m, squash=.62 if i % 2 else 1.25)


def crust(px, py, z, r, n, seed, m='crust', inner='crumb'):
    """Bread grown over the steel: a cluster of loaves with torn crumb between them."""
    rnd = random.Random(seed)
    x, y = P(px, py, z)
    blobs = []
    for i in range(n):
        a, d = rnd.uniform(0, math.tau), r * rnd.uniform(.1, .9)
        blobs.append((x + d * math.cos(a), y + d * math.sin(a) * .7, z, (r * rnd.uniform(.3, .55), r * rnd.uniform(.26, .42), r * .34)))
    fuse(m, *blobs, voxel=.03, amp=.05, freq=5)
    for i in range(n):
        bx, by, bz, br = blobs[i]
        lump(bx + br[0] * .4, by - br[1] * .5, bz + br[2] * .7, (br[0] * .4, br[1] * .34, br[2] * .4), inner, .2, 5, sub=4)


# ------------------------------------------------------------------ the room
def wall():
    for i in range(7):
        for j in range(4):
            x0, y0 = -30 + i * 240, -40 + j * 228
            rect(x0 + 2, y0 + 2, x0 + 238, y0 + 226, 0, .12, 'tealD' if j < 3 else 'dark', .02)
            pts = [(x0 + dx, y0 + dy) for dx in (16, 120, 224) for dy in (16, 212)]
            rivets(at_px(pts, .01), .01, .035, 'steel')
    rect(-20, 818, 1620, 846, .16, .16, 'rust', .02)  # skirting
    for i in range(9):  # floor plates
        a, b = (-20 + i * 185 - 800) / 100, (-20 + (i + 1) * 185 - 800) / 100
        y = P(0, 846, .16)[1]
        box((a + b) / 2, y - .06, 2.2, b - a - .03, .12, 4.4, 'dark' if i % 2 else 'gun', bevel=.012)
        for z in (.6, 1.6, 2.6):
            for k in (-.5, 0, .5):
                box((a + b) / 2 + k, y + .006, z, .24, .012, .05, 'steel', bevel=0)


def bench(x0=34, y0=40, c=68):
    """Pegboard where the racks hang: 9 x 7 pegs."""
    x1, y1 = x0 + 9 * c, y0 + 7 * c
    rect(x0, y0, x1, y1, .06, .1, 'navy', .0)
    frame(x0, y0, x1, y1, 13, .3, .34, 'steel')
    frame(x0 + 3, y0 + 3, x1 - 3, y1 - 3, 3, .12, .1, 'brass', .01)
    for i in range(10):
        for j in range(8):
            if 0 < i < 9 and 0 < j < 7:
                x, y = P(x0 + i * c, y0 + j * c, .08)
                cyl(x, y, .08, .022, .06, 'steel', seg=12, bevel=.005)
    for i in range(9):
        for j in range(7):
            x, y = P(x0 + (i + .5) * c, y0 + (j + .5) * c, .062)
            cyl(x, y, .062, .05, .01, 'ink', seg=20, bevel=0)
    for x in (x0 - 6, x1 + 6):
        for y in (y0 - 6, y1 + 6):
            px, py = P(x, y, .34)
            box(px, py, .22, .36, .36, .34, 'gun', bevel=.05)
            bolts([(px, py)], .4, .07, 'brass')
    crust(x0 - 4, y1 - 20, .3, .4, 6, 4)
    crust(x1 - 40, y0 - 6, .32, .3, 5, 9)
    for k in (.25, .75):  # brackets
        px, py = P(x0 + (x1 - x0) * k, y0 - 12, .36)
        box(px, py, .26, .5, .16, .3, 'gun', bevel=.04)
        bolts([(px - .15, py), (px + .15, py)], .42, .04, 'chrome')


SHELVES = (226, 410, 594)
HATCH = (950, 62, 1578, 606)


def hatch():
    """The serving hatch: a lit cupboard with three shelves under a rolled-up shutter."""
    x0, y0, x1, y1 = HATCH
    depth = 1.0
    rect(x0, y0, x1, y1, .1, .1, 'cream', .0)
    for i in range(1, 7):  # tiled back
        line([(x0 + i * (x1 - x0) / 7, y0), (x0 + i * (x1 - x0) / 7, y1)], .105, .009, 'rust', smooth=False)
    for k in range(1, 6):
        line([(x0, y0 + k * (y1 - y0) / 6), (x1, y0 + k * (y1 - y0) / 6)], .105, .009, 'rust', smooth=False)
    for s, e in ((x0 - 16, x0), (x1, x1 + 14)):
        rect(s, y0 - 30, e, y1 + 18, depth, depth, 'steel')
    for k, y in enumerate(SHELVES):
        w0 = x0 if k else x0 + 312  # the restock chain hangs where the top shelf would start
        a, b = P(w0, y, .5)[0], P(x1, y, .5)[0]
        yy = P(0, y, .5)[1]
        box((a + b) / 2, yy - .05, .52, b - a, .1, .94, 'wood', bevel=.015)
        rect(w0, y + 9, x1, y + 33, depth, .06, 'dark', .012)  # label rail
        rect(w0, y + 7, x1, y + 11, depth + .02, .06, 'brass', .008)
        rect(w0, y + 31, x1, y + 35, depth + .02, .06, 'brass', .008)
        if not k:
            rect(w0 - 12, y - 8, w0 + 2, y + 36, depth, depth, 'steel', .02)
        rect(w0 + 16, y + 37, x1 - 16, y + 41, .78, .05, 'gAmber', .008)  # strip light under the shelf
    rect(x0 + 20, y0 + 2, x1 - 20, y0 + 7, .8, .06, 'gAmber', .01)
    rect(x0 - 16, y1 + 36 - 18, x1 + 14, y1 + 30, depth + .05, depth, 'steel', .02)
    # shutter rolled up on top
    n = 26
    for i in range(n):
        t = math.radians(-70 + i * 8)
        y, z = P(0, 34, 1.1)[1] + .2 * math.sin(t), .95 + .2 * math.cos(t)
        cyl((P(x0, 0)[0] + P(x1, 0)[0]) / 2, y, z, .026, (x1 - x0 + 10) / 100, 'steel' if i % 2 else 'gun', axis='x', seg=10, bevel=0)
    for x in (x0 - 9, x1 + 7):
        px, py = P(x, 34, 1.24)
        cyl(px, py, 1.0, .25, .5, 'rust', bevel=.05)
        bolts([(px, py)], 1.27, .08, 'brass')
    hose([(*P(x0 - 26, 120, .8), .8), (*P(x0 - 44, 240, .7), .7), (*P(x0 - 34, 380, .8), .8), (*P(x0 - 20, 470, .9), .9)], .07, 'redD', 'brass')
    crust(x1 + 2, 612, 1.06, .3, 6, 2)
    crust(x0 - 6, 584, .94, .36, 7, 7)
    for x, y, a in ((x1 - 4, 588, 130), (x0 + 10, 566, 60)):
        veg(*P(x, y, 1.15), 1.15, .9, a)


def decor():
    """What hangs between the pegboard and the hatch. Quiet, because item cards open here."""
    for x, r, m in ((684, .09, 'copper'), (712, .06, 'tealD'), (912, .1, 'copper')):
        line([(x, -10), (x, 846)], .14, r, m, smooth=False)
        for y in (250, 520, 700):
            px, py = P(x, y, .14)
            cyl(px, py, .14, r * 1.35, .12, 'brass', axis='y', bevel=.02)
    valve(*P(912, 300, .3), .3, .2, 'red')
    dial(*P(684, 392, .3), .3, .17)  # its needle is drawn by the page, src/ui/room.js
    line([(684, 440), (740, 450), (812, 454), (912, 440)], .12, .05, 'copper')
    line([(720, 252), (904, 252)], .5, .045, 'steel', smooth=False)  # meat rail
    rect(692, 470, 926, 604, .62, .1, 'gun', .04)  # the paper note with the advice is stuck on this plate


def dial(x, y, z, r):
    """The gauge from kit.py without its needle."""
    cyl(x, y, z, r * 1.12, .09, 'brass', bevel=.02)
    cyl(x, y, z + .045, r * .88, .03, 'white', bevel=.004)
    tor(x, y, z + .06, r * .97, r * .13, 'brass')
    for i in range(7):
        t = math.radians(-30 + i * 40)
        box(x + r * .66 * math.cos(t), y + r * .66 * math.sin(t), z + .064, r * .2, r * .08, .012, 'ink', rot=-30 + i * 40, bevel=0)


def crate(x0=612, y0=652, x1=1044, y1=842):
    """Open storage crate. Its inside is where stored gear piles up."""
    depth = 1.5
    for i in range(4):
        h = (y1 - y0) / 4
        rect(x0, y0 + i * h, x1, y0 + (i + 1) * h - 2, .36, .08, 'woodD', .015)
    for s, e in ((x0 - 22, x0), (x1, x1 + 22)):
        rect(s, y0 - 6, e, y1 + 26, depth, depth - .3, 'wood', .03)
        for y in (y0 + 14, y1 - 14):
            rivets(at_px([((s + e) / 2, y)], depth), depth + .01, .05, 'brass')
    a, b = P(x0 - 22, 0)[0], P(x1 + 22, 0)[0]
    yy = P(0, y1 + 12, .9)[1]
    box((a + b) / 2, yy, .9, b - a, .1, 1.2, 'wood', bevel=.02)
    rect(x0 - 22, y1, x1 + 22, y1 + 28, depth + .04, .1, 'steel', .025)
    bolts(at_px([(x0 - 6, y1 + 14), (x0 + 110, y1 + 14), (x1 - 110, y1 + 14), (x1 + 6, y1 + 14)], depth), depth + .05, .05, 'brass')
    x, y = P((x0 + x1) / 2, y1 + 14, depth + .06)
    text(x, y, depth + .05, 'STORAGE', .24, 'white')


def grinder(x0=1086, y0=640, x1=1322, y1=858):
    """Sell chute: two toothed rollers over a glowing throat."""
    z, mid = 1.5, (x0 + x1) / 2
    rect(x0 + 14, y0 + 96, x1 - 14, y1, z, 1.2, 'redD', .06)
    rect(x0 + 34, y0 + 112, x1 - 34, y1 - 44, z + .04, .1, 'gun', .03)  # sign plate
    bolts(at_px([(x0 + 44, y0 + 122), (x1 - 44, y0 + 122), (x0 + 44, y1 - 54), (x1 - 44, y1 - 54)], z), z + .06, .045, 'chrome')
    a, t = P(x0, y0, z)
    b, u = P(x1, y0 + 100, z)
    poly([(a, t), (b, t), (b - .2, u), (a + .2, u)], .5, .14, 'dark', bevel=.02)  # hopper back
    for s, x in ((1, a), (-1, b)):
        poly([(x, t), (x + s * .12, t), (x + s * .34, u), (x + s * .2, u)], 1.0, 1.0, 'steel', bevel=.03)
    rect(x0 + 30, y0 + 66, x1 - 30, y0 + 96, .7, .1, 'gRed', .01)
    rect(x0 - 2, y0 - 8, x1 + 2, y0 + 4, z + .02, .12, 'brass', .02)
    for x in (x0 + 20, x1 - 20):
        rect(x - 16, y1, x + 16, y1 + 16, z, 1.1, 'dark', .02)
    rect(mid - 46, y1 - 34, mid + 46, y1 - 8, z + .05, .1, 'ink', .02)
    for i in range(7):
        x, y = P(mid - 36 + i * 12, y1 - 6 + (i % 3) * 4, z + .2)
        rock(x, y, z + .2, .07, ('rust', 'steel', 'brass')[i % 3])
    hose([(*P(x1 - 10, y0 + 120, 1.2), 1.2), (*P(x1 + 16, y0 + 160, 1.1), 1.1), (*P(x1 + 8, y1 - 20, 1.2), 1.2)], .06, 'copper', 'brass')


TURNS = 8  # pictures in one step of the grinder
MILL = (1086, 676, 1322, 864)  # what they cover


def mill(step=0, x0=1086, y0=640, x1=1322, y1=858):
    """The parts of the grinder that turn, a fraction of a step on: the rollers go on by one tooth in a step, against each other, and so do the gears."""
    z, mid = 1.5, (x0 + x1) / 2
    for k, (dy, dz) in enumerate(((70, 1.0), (78, 1.34))):
        cx, cy = P(mid, y0 + dy, dz)
        cyl(cx, cy, dz, .13, 1.7, 'gun', axis='x', bevel=.02)
        for i in range(9):
            for q in range(6):
                t2 = math.radians(q * 60 + i * 22 + k * 30 + (60 if k else -60) * -step)
                with at(cx - .76 + i * .19, cy, dz):
                    with at(0, .16 * math.sin(t2), .16 * math.cos(t2), rx=math.degrees(t2) * -1):
                        cone(0, 0, .02, .05, .14, 'chrome', axis='z', seg=6)
    for s, way in ((x0 + 26, 1), (x1 - 26, -1)):
        gear(*P(s, y1 - 24, z + .1), z + .08, .2, 11, 'steel', .1, s + way * step * 360 / 11, 'brass')


def papers():
    """Clipboard and note board. The paper on them is the page's own, from tools/blender/paper_title.py."""
    x0, y0, x1, y1 = 20, 546, 346, 878
    rect(x0, y0, x1, y1, 1.5, .14, 'woodD', .05)
    x, y = P((x0 + x1) / 2, y0 + 6, 1.66)
    box(x, y, 1.62, 1.2, .24, .16, 'steel', bevel=.05)
    cyl(x, y + .02, 1.72, .07, .06, 'brass')
    screws([(x - .42, y), (x + .42, y)], 1.71, .05, 'brass')
    x0, y0, x1, y1 = 1352, 640, 1582, 814
    rect(x0, y0, x1, y1, .5, .3, 'wood', .04)


def pad(px=474, py=868):
    """Where the pilot stands."""
    x, y = P(px, py, 1.6)
    cyl(x, y + .02, 1.5, 1.24, .1, 'steel', axis='y', bevel=.03, seg=72)
    tor(x, y + .08, 1.5, 1.1, .035, 'gAmber', axis='y')


def lights():
    """Lamps that belong to the room, on top of the shared hangar light."""
    def area(px, py, z, w, h, e, col, rx=0):
        d = bpy.data.lights.new('room', 'AREA')
        d.shape, d.size, d.size_y, d.energy, d.color = 'RECTANGLE', w, h, e, col
        o = bpy.data.objects.new('room.light', d)
        o.location = (*P(px, py, z), z)
        o.rotation_euler = (math.radians(rx), 0, 0)
        bpy.context.scene.collection.objects.link(o)
    warm = (1, .74, .44)
    for y, x, w in ((72, 1264, 5.6), (270, 1264, 5.8), (454, 1264, 5.8)):
        area(x, y, .8, w, .2, 26, warm, -28)
    area(1264, 330, 5, 5, 4, 60, (1, .82, .6))
    area(340, 280, 5, 5, 4, 60, (.86, .92, 1))
    area(828, 740, 4, 4, 2, 36, warm)
    area(1204, 700, 1.0, 1.6, .5, 14, (1, .25, .08), 180)


def room():
    random.seed(11)
    for f in (wall, bench, hatch, decor, crate, grinder, papers, pad):
        f()


WIDE = (-800, -150, 2400, 1050)  # the pixels of the walls picture: a window of 32:9 or 4:3 around the stage


def tins(x0, x1, y, z, seed):
    """A row of stores on a shelf whose top is at y."""
    rnd = random.Random(seed)
    x = x0 + 26
    while x < x1 - 22:
        r, h = rnd.uniform(15, 23), rnd.uniform(38, 74)
        a, b = P(x, y - 2 - h / 2, z)
        cyl(a, b, z, r / 100, h / 100, rnd.choice(('gun', 'steel', 'tealD', 'rust', 'dark')), axis='y', bevel=.02, seg=28)
        cyl(a, b + h / 200, z, r / 100 * .92, .05, 'brass' if rnd.random() < .4 else 'steel', axis='y', bevel=.01, seg=28)
        x += r * 2 + rnd.uniform(4, 26)


def sides():
    """What a window sees that is wider or taller than the stage: the same walls and floor go on, with stores along them. Dim and quiet,
    because the game is in the middle. It joins room(), which has to be there too."""
    for i in range(-4, 11):
        for j in range(-1, 4):
            if 0 <= i < 7 and j >= 0:
                continue  # wall() has these
            x0, y0 = -30 + i * 240, -40 + j * 228
            rect(x0 + 2, y0 + 2, x0 + 238, y0 + 226, 0, .12, 'tealD' if j < 3 else 'dark', .02)
            rivets(at_px([(x0 + dx, y0 + dy) for dx in (16, 120, 224) for dy in (16, 212)], .01), .01, .035, 'steel')
    for a, b in ((-990, -20), (1620, 2610)):
        rect(a, 818, b, 846, .16, .16, 'rust', .02)
    y = P(0, 846, .16)[1]
    for i in range(-6, 15):  # floor plates, and in front of the stage as well
        a, b, near = (-20 + i * 185 - 800) / 100, (-20 + (i + 1) * 185 - 800) / 100, 4.4 if 0 <= i < 9 else 0
        box((a + b) / 2, y - .06, (near + 13) / 2, b - a - .03, .12, 13 - near, 'dark' if i % 2 else 'gun', bevel=.012)
        for k in range(13):
            for q in (-.5, 0, .5):
                if k + .6 > near:
                    box((a + b) / 2 + q, y + .006, k + .6, .24, .012, .05, 'steel', bevel=0)
    for x, r, m in ((684, .09, 'copper'), (712, .06, 'tealD'), (912, .1, 'copper')):  # those of decor() end where the stage does
        line([(x, -190), (x, -8)], .14, r, m, smooth=False)
    # on the left: pipes, then shelves with stores and a stack of crates
    for x, r, m in ((-62, .09, 'copper'), (-92, .055, 'steel')):
        line([(x, -190), (x, 846)], .14, r, m, smooth=False)
        for v in (90, 330, 610):
            cyl(*P(x, v, .14), .14, r * 1.35, .12, 'brass', axis='y', bevel=.02)
    dial(*P(-62, 214, .3), .3, .17)
    for k, v in enumerate((150, 320, 490)):
        rect(-520, v, -170, v + 16, .8, .8, 'woodD', .02)
        for x in (-486, -204):
            rect(x - 7, v + 16, x + 7, v + 58, .5, .46, 'steel', .02)
        tins(-520, -170, v, .5, 5 + k)
    for x0, y0, x1, y1, z in ((-470, 700, -300, 850, 1.3), (-290, 716, -140, 850, 1.1), (-420, 566, -262, 698, 1.1), (-760, 640, -540, 850, .9)):
        for i in range(3):
            h = (y1 - y0) / 3
            rect(x0, y0 + i * h, x1, y0 + (i + 1) * h - 3, z, .9, 'woodD', .02)
        for x in (x0 + 9, x1 - 9):
            rect(x - 9, y0 - 3, x + 9, y1, z + .05, .1, 'wood', .02)
    # on the right: pipes, the door of the cold store and more shelves
    for x, r, m in ((1658, .09, 'copper'), (1690, .055, 'tealD')):
        line([(x, -190), (x, 846)], .14, r, m, smooth=False)
        for v in (150, 420, 700):
            cyl(*P(x, v, .14), .14, r * 1.35, .12, 'brass', axis='y', bevel=.02)
    valve(*P(1658, 300, .3), .3, .2, 'red')
    rect(1748, 236, 1992, 838, .34, .3, 'gun', .06)
    rect(1766, 254, 1974, 836, .44, .2, 'steel', .08)
    rect(1790, 284, 1950, 500, .48, .06, 'tealD', .04)
    rect(1790, 540, 1950, 806, .48, .06, 'tealD', .04)
    for v in (330, 740):
        rect(1744, v, 1786, v + 34, .56, .14, 'brass', .03)
    rect(1936, 508, 1986, 526, .7, .12, 'brass', .04)
    for k, v in enumerate((190, 360, 530)):
        rect(2050, v, 2360, v + 16, .8, .8, 'woodD', .02)
        for x in (2084, 2326):
            rect(x - 7, v + 16, x + 7, v + 58, .5, .46, 'steel', .02)
        tins(2050, 2360, v, .5, 15 + k)
    for x0, y0, x1, y1, z in ((2070, 690, 2250, 850, 1.2), (2262, 720, 2390, 850, 1.0)):
        for i in range(3):
            h = (y1 - y0) / 3
            rect(x0, y0 + i * h, x1, y0 + (i + 1) * h - 3, z, .9, 'woodD', .02)
        for x in (x0 + 9, x1 - 9):
            rect(x - 9, y0 - 3, x + 9, y1, z + .05, .1, 'wood', .02)
