"""The paper theatre of the title and end screens: scenery, curtains, hanging letters and the paper the interface is written on.

    blender -b --factory-startup -P tools/blender/paper_title.py [-- --only far,mid] [--scale 1] [--samples 24] [--out folder]

Everything is a sheet of card: a flat outline with thickness, a printed face and a pale cut edge. Every entry of LAYERS becomes
assets/title/<name>.webp, a picture with its own soft shadow, so that src/ui/theatre.js can move the layers one by one.
Outlines are in screen pixels of the 1600 x 900 stage, y down; 100 pixels to a unit. Keep the places in step with theatre.css.
The lettering comes from art/scissor.ttf (tools/cutfont.py).
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402
import kit  # noqa: E402
import pixel  # noqa: E402
from surfaces import Graph, scaled, srgb  # noqa: E402

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda k, d=None: ARGS[ARGS.index(k) + 1] if k in ARGS else d
bpy.ops.wm.read_factory_settings(use_empty=True)

# ------------------------------------------------------------------ paper
CORE = 'f3ead2'
SHEETS = {  # printed colour, and what else is printed on it
    'teal0': ('1b3133', None), 'teal1': ('264a4c', None), 'teal2': ('3b6c6a', None), 'teal3': ('5d938a', None), 'teal4': ('8fbbab', None), 'teal5': ('b7d6c6', None),
    'cream': ('efe3c2', None), 'creamD': ('d8c79c', None), 'butter': ('ffd35f', None), 'violet': ('a07cc4', None), 'amber': ('f0a238', None), 'orange': ('e47a38', None), 'rust': ('b94c2c', None),
    'red': ('b7342a', None), 'redD': ('7c2420', None), 'kraft': ('b48755', 'grain'), 'kraftL': ('cda36d', 'grain'), 'kraftM': ('a27546', 'grain'), 'kraftD': ('77532f', 'grain'),
    'ink': ('1c2625', None), 'face': ('f6ecd0', 'dots'), 'night': ('16282a', None), 'leaf': ('5c8a3e', None), 'gold': ('d99a34', None),
    'velvet': ('a92c24', 'fold'), 'velvetD': ('e6b04a', 'fold'), 'rayA': ('f3ab40', None), 'rayB': ('ffd061', None), 'board': ('213e40', 'rule'),
}


def sheet(name):
    hexa, printed = SHEETS[name]
    m = bpy.data.materials.new('ap.' + name)
    g, c = Graph(m), srgb(hexa)
    m.diffuse_color = c
    blot, fibre, fine = g.noise(1.7, 4, .6), g.noise(30, 2, .6, warp=.8), g.noise(70, 2, .7)
    col = g.mix(g.step(blot, .3, .7), scaled(c, .86), scaled(c, 1.06))
    col = g.mix(g.mul(g.step(fibre, .56, .72), .22), col, scaled(c, 1.5))  # pale fibres
    col = g.mix(g.mul(g.step(fibre, .44, .30), .30), col, scaled(c, .62))
    raw = g.node('SeparateXYZ', {0: g.node('TexCoord').outputs['Object']}).outputs
    if printed == 'dots':  # halftone that thickens towards the bottom of a letter
        n = g.node('TexVoronoi', {'Vector': g.node('Mapping', {'Vector': g.node('TexCoord').outputs['Object'], 'Rotation': (0, 0, .5)}).outputs[0], 'Scale': 12., 'Randomness': 0.}, feature='F1', voronoi_dimensions='2D')
        size = g.math('SUBTRACT', .30, g.mul(g.math('ADD', raw['Y'], .43), .62))
        col = g.mix(g.math('LESS_THAN', n.outputs['Distance'], size), col, srgb('eda03a'))
    if printed == 'grain':
        n = g.noise(5, 3, .6, stretch=True)
        col = g.mix(g.mul(g.step(n, .5, .62), .35), col, scaled(c, .6))
    if printed == 'rule':  # squared paper, for the front board
        for axis in 'XY':
            line = g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.mul(raw[axis], 2.5)), .5))
            col = g.mix(g.mul(g.step(line, .475, .49), .16), col, srgb('8fbbab'))
    lost = g.mul(g.step(fine, .66, .70), g.step(blot, .45, .7))  # specks where the print did not take
    col = g.mix(g.mul(lost, .55), col, g.mix(.5, c, srgb(CORE)))
    up = g.node('SeparateXYZ', {0: g.node('NewGeometry').outputs['True Normal']}).outputs['Z']
    if printed != 'fold':
        col = g.mix(g.step(up, .80, .97), g.mix(.72, scaled(c, 1.1), srgb(CORE)), col)  # the cut edge shows the core of the card
    g.finish(col, .86, 0, g.math('ADD', g.mul(blot, .5), g.mul(fibre, .10)), .05)


for k in SHEETS:
    sheet(k)
for k, c, rough in (('brass', 'd08c2f', .28), ('twine', 'dccba0', .9)):
    m = bpy.data.materials.new('ap.' + k)
    g = Graph(m)
    g.finish(srgb(c), rough, .85 if k == 'brass' else 0)

# ------------------------------------------------------------------ cutting
X, Y = lambda x: (x - 800) / 100, lambda y: (450 - y) / 100
seeds = iter(range(1, 100000))


def area(c):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) / 2


def hand(pts, amp=1.2, step=58):
    """No long cut is quite straight."""
    r, out = random.Random(next(seeds)), []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(math.dist(a, b) / step))
        for i in range(n):
            k = i / n
            j = amp if i else amp * .7
            out.append((a[0] + (b[0] - a[0]) * k + r.uniform(-j, j), a[1] + (b[1] - a[1]) * k + r.uniform(-j, j)))
    return out


def wider(pts, by):
    """The outline moved outwards (inwards when negative) by some pixels."""
    s = 1 if area(pts) > 0 else -1
    out, n = [], len(pts)
    for i in range(n):
        (ax, ay), (bx, by_), (cx, cy) = pts[i - 1], pts[i], pts[(i + 1) % n]
        u, v = (bx - ax, by_ - ay), (cx - bx, cy - by_)
        lu, lv = math.hypot(*u) or 1, math.hypot(*v) or 1
        n1, n2 = (u[1] / lu, -u[0] / lu), (v[1] / lv, -v[0] / lv)
        k = by * s / max(.45, (1 + n1[0] * n2[0] + n1[1] * n2[1]))
        out.append((bx + (n1[0] + n2[0]) * k, by_ + (n1[1] + n2[1]) * k))
    return out


def card(cuts, z, m, d=.05, amp=1.2, x=0, y=0):
    """A sheet: one outline, or an outline and its holes."""
    cuts = [cuts] if isinstance(cuts[0][0], (int, float)) else cuts
    cu = bpy.data.curves.new('card', 'CURVE')
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = '2D', 'BOTH', d / 2, .006, 1
    for c in cuts:
        c = [(px + x, py + y) for px, py in (hand(c, amp) if amp else c)]
        s = cu.splines.new('POLY')
        s.points.add(len(c) - 1)
        for p, (px, py) in zip(s.points, c):
            p.co = (X(px), Y(py), 0, 1)
        s.use_cyclic_u = True
    return solid(cu, z, m)


def solid(cu, z, m, at=(0, 0), rot=0):
    tmp = bpy.data.objects.new('tmp', cu)
    bpy.context.scene.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return kit._emit(bm, m, Matrix.Translation((*at, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z'), name='card', flat=True)


FONT = bpy.data.fonts.load(os.path.join(ROOT, 'art', 'scissor.ttf'))


def tall():
    """Height of a capital at size 1: Blender scales a font by its own rules."""
    cu = bpy.data.curves.new('words', 'FONT')
    cu.body, cu.font = 'H', FONT
    ob = bpy.data.objects.new('tmp', cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    h = ob.dimensions.y
    bpy.data.objects.remove(ob)
    return h


TALL = tall()


def words(s, px, py, cap, z, m, grow=0, d=.05, rot=0):
    """Lettering, centred on a pixel; cap is the height of a capital and grow widens every stroke, both in pixels."""
    cu = bpy.data.curves.new('words', 'FONT')
    cu.body, cu.font, cu.size, cu.align_x, cu.align_y = s, FONT, 1, 'CENTER', 'BOTTOM_BASELINE'
    k = cap / 100 / TALL
    cu.offset, cu.extrude, cu.bevel_depth, cu.bevel_resolution = grow / 100 / k, d / 2 / k, .005 / k, 1
    ob = solid(cu, z, m, (X(px), Y(py) - cap / 200), rot)
    ob.data.transform(Matrix.Scale(k, 4))
    return ob


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def slab(x0, y0, x1, y1, z, m, d=.05, amp=1.2):
    return card(box(x0, y0, x1, y1), z, m, d, amp)


def disc(px, py, r, z, m, d=.05, n=40, ry=None):
    return card([(px + r * math.cos(math.tau * i / n), py + (ry or r) * math.sin(math.tau * i / n)) for i in range(n)], z, m, d, .5 if r > 12 else 0)


def strip(a, b, w, z, m, d=.04, amp=.6):
    k = w / 2 / (math.dist(a, b) or 1)
    nx, ny = (b[1] - a[1]) * k, (a[0] - b[0]) * k
    return card([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], z, m, d, amp)


def thread(pts, z, r=1.4, m='twine'):
    kit.tube([(X(x), Y(y), z) for x, y in pts], r / 100, m)


def pin(px, py, z, r=6):
    """A split pin, as in the pilots' joints."""
    kit.cyl(X(px), Y(py), z, r / 100, .03, 'brass', seg=24, bevel=.012)
    kit.ball(X(px), Y(py), z + .012, (r * .78 / 100, r * .78 / 100, .03), 'brass')


def lobes(px, py, rx, ry, n, seed, bump=.16, start=0):
    """A cloud-cut edge around an ellipse: rounded lobes of uneven size."""
    r, out = random.Random(seed), []
    ends = [start + math.tau * (i + r.uniform(-.24, .24)) / n for i in range(n)]
    ends.append(ends[0] + math.tau)
    for a, b in zip(ends, ends[1:]):
        for i in range(10):
            t = i / 10
            q = 1 + bump * (math.sin(math.pi * t) ** .75) * (b - a) * n / math.tau
            w = a + (b - a) * t
            out.append((px + rx * q * math.cos(w), py + ry * q * math.sin(w)))
    return out


def bits(px, py, cols, rows, dx, dy, w, h, z, m='butter', skip=0, seed=1):
    """A grid of small pasted bits: windows, portholes."""
    r = random.Random(seed)
    for i in range(cols):
        for j in range(rows):
            if r.random() >= skip:
                x, y = px + i * dx, py + j * dy
                slab(x, y, x + w, y + h, z, m, .025, .7)


# ------------------------------------------------------------------ the sky
SUN = (800, 330)


def rays():
    """Turns behind the clouds, about its middle."""
    x, y = SUN
    disc(x, y, 560, 0, 'rayA', n=90)
    for i in range(16):
        a, w = math.tau * i / 16, math.tau / 64
        card([(x + 60 * math.cos(a), y + 60 * math.sin(a)), (x + 552 * math.cos(a - w), y + 552 * math.sin(a - w)), (x + 552 * math.cos(a + w), y + 552 * math.sin(a + w))], .07, 'rayB')


def sun():
    x, y = SUN
    disc(x, y, 176, 0, 'orange', n=64)
    disc(x - 2, y - 2, 158, .08, 'butter', n=64)
    card([(x - 118, y - 6), (x - 108, y - 56), (x - 74, y - 96), (x - 30, y - 116), (x - 36, y - 100), (x - 68, y - 74), (x - 90, y - 40), (x - 98, y - 4)], .14, 'cream')


def clouds():
    """Five sheets with a cloud-cut opening, the darkest in front."""
    edge = box(-60, -60, 1660, 960)
    for i, (m, rx, ry, n) in enumerate((('orange', 402, 296, 15), ('rust', 486, 356, 16), ('teal2', 580, 424, 17), ('teal1', 690, 500, 17), ('teal0', 812, 590, 16))):
        card([edge, lobes(800, 372, rx, ry, n, 40 + i, start=i * .7)], .14 * i, m, amp=0)


# ------------------------------------------------------------------ buildings made of tableware
def tin(x, y, w, h, z, m, rim, band=None):
    slab(x - w / 2, y - h, x + w / 2, y, z, m)
    for k in (.0, .30, .62):
        slab(x - w / 2 - 4, y - h * (1 - k) - 5, x + w / 2 + 4, y - h * (1 - k) + 5, z + .06, rim)
    if band:
        slab(x - w / 2 - 1, y - h * .58, x + w / 2 + 1, y - h * .40, z + .05, band)


def shaker(x, y, w, h, z, m, cap, dots='teal2'):
    card([(x - w * .40, y - h * .78), (x + w * .40, y - h * .78), (x + w / 2, y), (x - w / 2, y)], z, m)
    dome = [(x + w * .47 * math.cos(math.pi * i / 16), y - h * .78 - h * .22 * math.sin(math.pi * i / 16)) for i in range(17)]
    card(dome + [(x - w * .47, y - h * .70), (x + w * .47, y - h * .70)], z + .06, cap)
    for dx, dy in ((-.18, .86), (0, .88), (.18, .86), (-.09, .93), (.09, .93)):
        disc(x + dx * w, y - h * dy, w * .045, z + .10, dots, .02, 12)


def mill(x, y, w, h, z, m, dark):
    prof = [(.5, 0), (.5, .06), (.36, .12), (.27, .30), (.30, .44), (.40, .50), (.40, .55), (.26, .60), (.34, .68), (.42, .76), (.34, .86), (.14, .90), (.10, .93), (.15, .96), (.09, 1)]
    card([(x + w * a, y - h * b) for a, b in prof] + [(x - w * a, y - h * b) for a, b in reversed(prof)], z, m, amp=.6)
    for b, a in ((.09, .46), (.525, .41), (.76, .42)):
        slab(x - w * a, y - h * b - 4, x + w * a, y - h * b + 4, z + .05, dark)


def bottle(x, y, w, h, z, m, cap, label):
    prof = [(.5, 0), (.5, .56), (.42, .66), (.20, .76), (.17, .92)]
    card([(x + w * a, y - h * b) for a, b in prof] + [(x - w * a, y - h * b) for a, b in reversed(prof)], z, m, amp=.7)
    slab(x - w * .22, y - h, x + w * .22, y - h * .90, z + .05, cap)
    slab(x - w * .46, y - h * .48, x + w * .46, y - h * .22, z + .05, label)


def chimney(x, y, w, h, z, m, band):
    card([(x - w * .34, y - h), (x + w * .34, y - h), (x + w / 2, y), (x - w / 2, y)], z, m)
    for b in (.98, .84):
        slab(x - w * .42, y - h * b - 6, x + w * .42, y - h * b + 6, z + .05, band)


def fork(x, y, h, z, m, spoon=False):
    """A pylon: a fork or spoon stuck in the ground, handle down."""
    w = h * .085
    head = y - h * .66
    card([(x - w * .35, head), (x + w * .35, head), (x + w * .62, y), (x - w * .62, y)], z, m)
    if spoon:
        disc(x, y - h * .83, w * 1.35, z, m, ry=h * .18)
        disc(x, y - h * .835, w * .95, z + .05, 'teal3', .03, ry=h * .135)
        return
    t = w * .30
    pts = [(x - w * .4, head + 4), (x - w * 1.35, y - h * .74)]
    for i in range(4):
        c = x + (i - 1.5) * w * .78
        pts += [(c - t, y - h * (.99 if i in (0, 3) else 1)), (c + t, y - h * .99)]
        if i < 3:
            pts += [(c + t, y - h * .79), (c + w * .78 - t, y - h * .79)]
    card(pts + [(x + w * 1.35, y - h * .74), (x + w * .4, head + 4)], z, m, amp=.5)


def bunting(a, b, sag, z, cols, n, size=17):
    r = random.Random(n)
    line = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)) for t in (i / 24 for i in range(25))]
    thread(line, z, 1.2)
    for i in range(n):
        t = (i + .7) / (n + .4)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)
        s = r.uniform(-3, 3)
        card([(x - size * .5, y - 1), (x + size * .5, y - 1), (x + s, y + size * 1.15)], z + .02, cols[i % len(cols)], .025, .6)


def torn(x, y, w, h, z, seed, hole='night', rim='cream'):
    """A hole ripped in the card: a ragged pale lip round the dark."""
    r = random.Random(seed)
    edge = [(x + w * .5 * r.uniform(.72, 1.18) * math.cos(math.tau * i / 14), y + h * .5 * r.uniform(.72, 1.18) * math.sin(math.tau * i / 14)) for i in range(14)]
    card(wider(edge, 4.5), z, rim, .015, .8)
    card(edge, z + .015, hole, .012, .4)


def patch(x, y, w, h, rot, z, m='kraftL', line='ink'):
    """A repair, stitched on."""
    with kit.at(X(x), Y(y), z, rot=rot):
        card(box(800 - w / 2, 450 - h / 2, 800 + w / 2, 450 + h / 2), 0, m, .025, 1)
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            n = round((w if a[1] == b[1] else h) / 9)
            for i in range(n):
                p = [(800 + (a[0] + (b[0] - a[0]) * t) * (w / 2 - 4), 450 + (a[1] + (b[1] - a[1]) * t) * (h / 2 - 4)) for t in ((i + .25) / n, (i + .75) / n)]
                strip(*p, 1.8, .02, line, .008, 0)


def far():
    """The Ark on the horizon, between towers of tableware."""
    card([(404, 418), (500, 452), (1080, 452), (1196, 404), (1166, 560), (1120, 760), (520, 760), (462, 580)], .0, 'teal4')  # hull
    card([(418, 452), (506, 484), (1080, 484), (1189, 440), (1186, 458), (1084, 502), (504, 502), (424, 472)], .06, 'red')
    for i in range(13):
        disc(520 + i * 46, 530, 9, .05, 'butter', .03, 18)
    slab(590, 410, 1000, 456, -.06, 'teal5')
    slab(650, 366, 936, 414, -.12, 'teal4')
    slab(706, 326, 884, 370, -.18, 'teal5')
    slab(692, 318, 898, 330, -.10, 'teal3')
    bits(716, 338, 7, 1, 23, 0, 17, 17, -.13)
    bits(664, 380, 11, 1, 24, 0, 13, 19, -.07, skip=.15, seed=3)
    bits(604, 422, 15, 1, 26, 0, 13, 17, -.01, skip=.2, seed=5)
    for x, lean in ((640, -10), (962, 12)):  # funnels
        card([(x - 25 + lean, 292), (x + 25 + lean, 292), (x + 30, 414), (x - 30, 414)], -.14, 'teal3')
        card([(x - 27 + lean, 308), (x + 27 + lean, 308), (x + 27 + lean * .8, 332), (x - 27 + lean * .8, 332)], -.08, 'red')
    bunting((432, 428), (700, 322), 22, -.02, ('red', 'cream', 'butter'), 11)
    bunting((892, 322), (1170, 416), 22, -.02, ('butter', 'red', 'cream'), 11)
    torn(822, 388, 30, 22, -.05, 21)
    patch(952, 436, 44, 26, -7, .03)
    patch(700, 389, 30, 24, 9, -.04, 'red', 'cream')
    # left bank
    chimney(438, 760, 52, 452, -.20, 'teal3', 'teal2')
    shaker(344, 760, 104, 520, -.10, 'teal4', 'cream')
    bits(316, 420, 3, 5, 21, 40, 13, 22, -.05, skip=.25, seed=8)
    tin(236, 760, 122, 430, 0, 'teal3', 'teal2', 'cream')
    bits(192, 384, 4, 2, 25, 36, 14, 22, .06, skip=.2, seed=9)
    tin(132, 760, 116, 548, -.12, 'teal4', 'teal3', 'red')
    torn(252, 356, 58, 34, .08, 5)
    patch(350, 520, 50, 40, 12, .02)
    bits(92, 260, 3, 3, 28, 38, 15, 23, -.06, skip=.2, seed=11)
    # right bank
    chimney(1166, 760, 48, 420, -.22, 'teal3', 'teal2')
    bottle(1262, 760, 104, 546, -.10, 'teal4', 'red', 'cream')
    mill(1372, 760, 128, 500, 0, 'teal3', 'teal2')
    bits(1351, 520, 2, 4, 25, 38, 15, 22, .05, skip=.1, seed=13)
    tin(1478, 760, 124, 560, -.12, 'teal4', 'teal3', 'butter')
    torn(1384, 356, 34, 44, .10, 9)
    patch(1262, 372, 40, 46, -10, .02, 'kraftL')
    bits(1436, 250, 3, 3, 29, 38, 15, 23, -.06, skip=.2, seed=14)


def loaf(x0, x1, top, base, z, m, scores, slash='teal1', seed=1):
    """A hill with the outline of a loaf, and the baker's cuts across it."""
    r, n = random.Random(seed), 26
    line = [(x0 + (x1 - x0) * i / n, base - (base - top) * (max(0, math.sin(math.pi * i / n)) ** .62) * (1 + r.uniform(-.025, .025))) for i in range(n + 1)]
    card(line + [(x1, 960), (x0, 960)], z, m, amp=0)
    for i in range(scores):
        x = x0 + (x1 - x0) * (i + 1) / (scores + 1)
        k = math.sin(math.pi * (i + 1) / (scores + 1)) ** .62
        y, h = base - (base - top) * k + 16, 46 * k
        card([(x + 20, y), (x + 9, y + h * .52), (x - 15, y + h), (x - 7, y + h * .45)], z + .05, slash, .025, .5)


def mid():
    """Loaf hills, pylons and a crane."""
    for x, h, s in ((300, 250, False), (182, 296, True), (1312, 262, True), (1432, 300, False)):
        fork(x, 640, h, -.12, 'teal1', s)
    for a, b in (((182, 392), (300, 432)), ((300, 432), (476, 452)), ((1312, 424), (1432, 390)), ((1126, 452), (1312, 424))):
        thread([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 60 * t * (1 - t)) for t in (i / 12 for i in range(13))], -.08, 1.5, 'ink')
    for x, way in ((476, 1), (1126, -1)):  # cranes facing each other
        for s in (-13, 13):
            strip((x + s, 418), (x + s * 1.3, 640), 6, -.10, 'teal1')
        for k in range(6):
            strip((x - 13, 430 + k * 34), (x + 13, 462 + k * 34), 4, -.07, 'teal1')
        strip((x - way * 44, 424), (x + way * 118, 408), 9, -.05, 'rust')
        strip((x, 392), (x + way * 118, 408), 4, -.07, 'teal1')
        strip((x, 392), (x - way * 44, 424), 4, -.07, 'teal1')
        slab(x - 17, 414, x + 17, 440, 0, 'rust')
        slab(x - way * 34 - 14, 422, x - way * 34 + 14, 446, 0, 'teal1')
        thread([(x + way * 106, 410), (x + way * 106, 446)], -.04, 1.3, 'ink')
        kit.tor(X(x + way * 106), Y(452), -.04, .055, .016, 'brass', arc=270, start=-180)
    loaf(-80, 520, 528, 640, -.02, 'teal3', 5, 'teal2', 2)
    loaf(1080, 1680, 520, 640, -.02, 'teal3', 5, 'teal2', 3)
    loaf(330, 1270, 556, 640, .06, 'teal2', 8, 'teal1', 4)
    for x, y, w, h in ((396, 584, 58, 40), (1196, 580, 62, 42), (92, 556, 60, 44)):  # huts
        slab(x, y, x + w, y + h, .14, 'kraft')
        card([(x - 9, y + 3), (x + w * .45, y - 25), (x + w + 9, y + 3)], .20, 'red')
        bits(x + 9, y + 12, 2, 1, w * .45, 0, 14, 16, .18)


def wheat(x, y, h, lean, z, m='gold'):
    top = (x + lean, y - h)
    thread([(x, y), (x + lean * .3, y - h * .5), top], z, 1.7, m)
    for i in range(5):
        px, py = x + lean * (.62 + i * .085), y - h * (.66 + i * .085)
        for s in (-1, 1):
            card([(px, py), (px + s * 9, py - 5), (px + s * 8, py - 17), (px + s * 1, py - 10)], z + .02 + i * .004, m, .02, .3)


def near():
    """The dark front of the scenery."""
    r = random.Random(6)
    line = [(-80 + i * 40, 604 + 13 * math.sin(i * .9) + r.uniform(-5, 5) - 60 * abs(i / 22 - 1) ** 3) for i in range(45)]
    card(line + [(1680, 960), (-80, 960)], 0, 'teal0', amp=0)
    line = [(-80 + i * 40, 630 + 7 * math.sin(i * 1.3 + 1) + r.uniform(-3, 3) - 40 * abs(i / 22 - 1) ** 3) for i in range(45)]
    card(line + [(1680, 960), (-80, 960)], .12, 'night', amp=0)
    for x0, x1, n in ((140, 236, 5), (516, 600, 4), (1000, 1080, 4), (1372, 1470, 5)):
        for i in range(n):
            x = x0 + (x1 - x0) * i / (n - 1) + r.uniform(-5, 5)
            wheat(x, 640, r.uniform(64, 98), r.uniform(-16, 16), .08)
    for x, y, a, m in ((452, 616, 14, 'red'), (1150, 614, -16, 'butter'), (772, 622, 9, 'red')):  # tins sunk in the ground
        with kit.at(X(x), Y(y), .06, rot=a):
            for px0, py0, px1, py1, z, c in ((-22, -34, 22, 30, 0, 'creamD'), (-23, -16, 23, 12, .05, m), (-25, -38, 25, -30, .05, 'teal4')):
                card(box(px0 + 800, py0 + 450, px1 + 800, py1 + 450), z, c, .04, .8)
    for k, (x0, x1) in enumerate(((250, 420), (1186, 1352))):  # skewer fence
        for i in range(5):
            x = x0 + (x1 - x0) * i / 4
            strip((x + r.uniform(-5, 5), 560 + r.uniform(-6, 6)), (x, 640), 6, .04, 'kraft')
        thread([(x0 - 14, 582), ((x0 + x1) / 2, 590), (x1 + 14, 580)], .10, 1.5, 'twine')
        thread([(x0 - 14, 602), ((x0 + x1) / 2, 607), (x1 + 14, 603)], .10, 1.5, 'twine')


# ------------------------------------------------------------------ the theatre
def floor():
    """The stage: planks, the corrugated edge of the board under them, and the front of the box."""
    slab(-60, 606, 1660, 680, 0, 'night', amp=0)
    n = 16
    for i in range(n):
        a, b = -60 + i * 1720 / n, -60 + (i + 1) * 1720 / n
        far_ = lambda x: 800 + (x - 800) * .90
        card([(far_(a) + 1.5, 612), (far_(b) - 1.5, 612), (b - 2, 674), (a + 2, 674)], .03 + .03 * (i % 2), ('kraftL', 'kraft', 'kraftM')[i * 5 % 3], amp=.8)
        for x in (a + 12, b - 12):
            disc(800 + (x - 800) * .985, 664, 2.2, .10, 'kraftD', .01, 10)
    slab(-60, 672, 1660, 712, .10, 'kraftD', amp=0)
    wave = [(-60 + i * 2.5, 690 + 9.5 * math.sin(i * 2.5 / 24 * math.tau)) for i in range(690)]
    kit.tube([(X(x), Y(y), .17) for x, y in wave], .017, 'kraftL')
    slab(-60, 668, 1660, 677, .24, 'kraftL', .2)
    slab(-60, 703, 1660, 712, .24, 'kraftL', .2)
    slab(-60, 708, 1660, 960, .12, 'board', amp=0)
    for i in range(43):  # pennants along the edge
        x = -56 + i * 40
        card([(x + 1, 710), (x + 39, 710), (x + 20, 734)], .20 + .02 * (i % 2), ('red', 'cream')[i % 2], .03, .7)
    for x in range(40, 1600, 190):
        pin(x, 884, .16, 5)


def swag(left, right, y0, y1, n, m, rows=48, deep=.24, z=0):
    """Folded paper between two edges, each a function of y."""
    bm, cols = bmesh.new(), n * 2 + 1
    grid = []
    for j in range(rows + 1):
        y = y0 + (y1 - y0) * j / rows
        a, b = left(y), right(y)
        grid.append([bm.verts.new((X(a + (b - a) * i / (cols - 1)), Y(y), z + (deep if i % 2 else 0) * min(1, abs(b - a) / 150))) for i in range(cols)])
    for j in range(rows):
        for i in range(cols - 1):
            bm.faces.new((grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1], grid[j][i]))
    ob = kit._emit(bm, m, Matrix.Identity(4), name='folds', flat=True)
    ob.modifiers.new('card', 'SOLIDIFY').thickness = .015
    return ob


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def drape(side):
    """A curtain, tied back."""
    f = (lambda x: x) if side < 0 else (lambda x: 1600 - x)
    outer = lambda y: f(-46)
    inner = lambda y: f(236 - 178 * ease((y - 20) / 420) if y < 440 else 58 + 84 * ease((y - 440) / 240))
    a, b = (outer, inner) if side < 0 else (inner, outer)
    swag(a, b, -30, 664, 9, 'velvet')
    swag(a, b, 664, 690, 9, 'velvetD', 3)
    x0, x1 = sorted((f(-46), f(68)))
    card([(x0, 426), (x1, 432), (x1, 456), (x0, 452)], .34, 'butter')
    card([(x0, 434), (x1, 439), (x1, 449), (x0, 445)], .39, 'gold', .02)
    x = f(56)
    pin(x, 444, .42, 9)
    for i in range(5):
        strip((x + (i - 2) * 2, 454), (x + (i - 2) * 6, 502 - abs(i - 2) * 3), 6, .40 + .01 * (i % 2), 'butter' if i % 2 else 'gold', .02)


def panel():
    """Half of the closed curtain, for the opening. The page squeezes it together."""
    swag(lambda y: 0, lambda y: 830, -30, 664, 17, 'velvet', 6)
    swag(lambda y: 0, lambda y: 830, 664, 690, 17, 'velvetD', 1)


def valance():
    """The top of the stage: scallops under a row of lamps."""
    w = 104
    for i in range(17):
        x = -84 + i * w
        rim = lambda g: [(x - g + 3, 10), (x + w + g - 3, 10)] + [(x + w / 2 + (w / 2 + g - 2) * math.cos(math.pi * k / 12), 36 + (34 + g) * math.sin(math.pi * k / 12)) for k in range(13)]
        m = ('red', 'cream')[i % 2]
        card(rim(0), .02 * (i % 2), m, amp=.6)
        card(wider(rim(0), -9), .02 * (i % 2) + .045, ('redD', 'creamD')[i % 2], .02, .5)
        card(wider(rim(0), -13), .02 * (i % 2) + .065, m, .02, .5)
    slab(-60, -40, 1660, 20, .16, 'teal0', .08)
    slab(-60, 15, 1660, 22, .22, 'gold', .05)
    for i in range(33):
        disc(i * 50, 2, 8.5, .24, 'butter' if i % 2 else 'cream', .06, 20)


# ------------------------------------------------------------------ what hangs
LETTERS = 'ACDEFGHILNOPRSTUVW'  # HARVEST FRIENDS, TEN WINS, LAST PILOT STANDING, OUT OF CORES
CAP, HANG = 98, 96  # height of a letter, and of the threads above it


def letter(ch):
    """Drawn about pixel 800, with the top of its threads at 0."""
    def fn():
        y = HANG + CAP / 2
        layers = [words(ch, 800, y + 4, CAP, 0, 'teal0', 8, .06), words(ch, 800, y + 1, CAP, .09, 'red', 4, .06), words(ch, 800, y, CAP, .18, 'face', 0, .07)]
        for ob in layers:
            ob.data.transform(ob.matrix_basis)  # the halftone measures from the middle of the letter
            ob.matrix_basis = Matrix.Identity(4)
        wide = layers[2].dimensions.x * 50
        lift = Y(y)
        for ob in layers[2:]:
            ob.data.transform(Matrix.Translation((0, -lift, 0)))
            ob.matrix_basis = Matrix.Translation((0, lift, 0))
        spots = {'A': [(0, 11)], 'I': [(0, 11)], 'L': [(-wide * .62, 11)], 'O': [(-wide * .3, 12), (wide * .3, 12)], **{c: [(-wide * .7, 12), (wide * .7, 12)] for c in 'HNTUVW'}}.get(ch, [(-wide * .5, 11), (wide * .5, 11)])
        for dx, dy in spots:
            pin(800 + dx, HANG + dy, .24, 4.4)
            thread([(800 + dx, HANG + dy), (800 + dx * 1.02, HANG - 20), (800 + dx * 1.05, -20)], .235, 1.5)
    return fn


def ribbon():
    """FOOD WARS, on a folded strip."""
    half = 210  # of the strip, to the fold
    for s in (-1, 1):
        f = lambda x: 800 + s * (half + x)
        card([(f(-36), 34), (f(66), 38), (f(40), 67), (f(66), 98), (f(-36), 94)], -.10, 'redD')
        card([(f(-36), 94), (f(0), 94), (f(0), 80), (f(-36), 80)], -.02, 'ink')
        pin(f(-18), 49, .16, 5)
    card([(800 - half, 16), (800 + half, 16), (800 + half, 82), (800 - half, 82)], .06, 'butter')
    card([(804 - half, 21), (796 + half, 21), (796 + half, 77), (804 - half, 77)], .11, 'red', .03)
    words('Food Wars', 800, 50, 51, .16, 'ink', 2.4, .03)
    words('Food Wars', 799, 48, 51, .21, 'cream', 0, .04)


def cloud(seed, m='cream', back='teal5'):
    def fn():
        r, base = random.Random(seed), 284
        bumps = [(800 - 84 + i * 42 + r.uniform(-6, 6), 8 + 26 * math.sin(math.pi * (i + .5) / 5) + r.uniform(-4, 6), r.uniform(27, 36)) for i in range(5)]
        top = lambda x: max([h + math.sqrt(q * q - (x - c) ** 2) for c, h, q in bumps if abs(x - c) < q] + [0])
        xs = [x for x in range(680, 921, 3) if top(x) > 4]
        pts = [(xs[0] + 8, base), (xs[0], base - 6)] + [(x, base - top(x)) for x in xs] + [(xs[-1], base - 6), (xs[-1] - 8, base)]
        card([(x + 9, y + 11) for x, y in pts], -.08, back, amp=0)
        card(pts, 0, m, amp=0)
        for x in (760, 842):
            thread([(x, -20), (x, base - 44)], .03, 1.2)
            pin(x, base - 44, .035, 3.5)
    return fn


def puff():
    card(lobes(800, 50, 27, 22, 8, 5, .2), 0, 'cream', amp=0)
    card(lobes(803, 54, 15, 11, 7, 6, .2), .05, 'creamD', .02, 0)


# ------------------------------------------------------------------ paper to write on
def ticket(w, h, m, inner, notch=9, dash=None):
    """Punched ends, like a meal ticket."""
    def fn():
        x0, y0, x1, y1 = 800 - w / 2, 0, 800 + w / 2, h
        n = max(2, round(h / 24))
        step = h / n
        side = lambda x, way: [(x + way * notch * .8 * math.sin(math.pi * k / 6), y0 + step * (i + .5) + notch * .8 * -math.cos(math.pi * k / 6)) for i in range(n) for k in range(7)]
        card([(x0, y0), (x1, y0)] + side(x1, -1) + [(x1, y1), (x0, y1)] + side(x0, 1)[::-1], 0, m, .07, .35)
        a = [(x0 + 17, y0 + 7), (x1 - 17, y0 + 7), (x1 - 17, y1 - 7), (x0 + 17, y1 - 7)]
        card([a, wider(a, -2.6)], .045, inner, .02, .3)
    return fn


def tag(m, line):
    """The label at a pilot's feet, pinned to the edge of the stage."""
    def fn():
        x0, x1 = 800 - 88, 800 + 88
        card([(x0 + 13, 6), (x1 - 13, 6), (x1, 19), (x1 - 2, 76), (x0 + 2, 76), (x0, 19)], 0, m, .06)
        a = [(x0 + 17, 12), (x1 - 17, 12), (x1 - 7, 22), (x1 - 8, 70), (x0 + 8, 70), (x0 + 7, 22)]
        card([a, wider(a, -2.2)], .04, line, .02, .3)
        for s in (-1, 1):
            pin(800 + s * 72, 24, .06, 4.5)
    return fn


def tape(x, y, w, h, rot, z, m='butter'):
    r = random.Random(x)
    with kit.at(X(x), Y(y), z, rot=rot):
        zig = lambda s: [(s * w / 2 + (3 if i % 2 else -2), -h / 2 + h * i / 6) for i in range(7)]
        card([(px + 800, py + 450) for px, py in zig(-1)[::-1] + zig(1)], 0, m, .012, r.uniform(.2, .4))


def bill():
    """The card that tells about a pilot."""
    x0, y0, x1, y1 = 800 - 440, 8, 800 + 440, 146
    slab(x0 + 7, y0 + 8, x1 + 5, y1 + 7, -.05, 'creamD')
    card([(x0, y0 + 2), (x1 - 24, y0 + 1), (x1, y0 + 24), (x1 + 1, y1 - 2), (x0 + 2, y1)], 0, 'cream', .06, .9)
    card([(x1 - 25, y0 + 1), (x1 + 1, y0 + 25), (x1 - 23, y0 + 25)], .07, 'creamD', .03, .3)  # dog-ear
    strip((950, 28), (950, 128), 2.4, .035, 'red', .01, 0)
    tape(x0 + 14, y0 + 8, 70, 24, 38, .06)
    tape(x0 + 18, y1 - 6, 70, 24, -40, .06)


def page():
    """Large sheet, stretched from its middle by the page."""
    slab(608, 14, 1000, 312, -.05, 'creamD', amp=.6)
    slab(600, 6, 992, 304, 0, 'cream', .06, .6)
    a = box(613, 19, 979, 291)
    card([a, wider(a, -2.2)], .04, 'red', .02, .2)
    for x in (616, 976):
        for y in (22, 288):
            slab(x - 11, y - 11, x + 11, y + 11, .06, 'cream', .02, .2)
            pin(x, y, .075, 5)


def slip(m, line):
    def fn():
        slab(650, 5, 950, 255, 0, m, .06, .6)
        a = box(659, 14, 941, 246)
        card([a, wider(a, -2)], .04, line, .02, .2)
    return fn


# ------------------------------------------------------------------ the end of a run
HUNG = 200  # length of the threads of the two boards


def hung(back, face, line):
    """A board on two threads: the ration card and the frame round the last pack."""
    def fn():
        y0, y1 = HUNG, HUNG + 344
        slab(800 - 204, y0 + 9, 800 + 216, y1 + 9, -.09, 'creamD' if face == 'cream' else 'kraftD')
        slab(800 - 212, y0, 800 + 212, y1, 0, back, .07, .9)
        if face == 'cream':
            a = box(800 - 199, y0 + 13, 800 + 199, y1 - 13)
            card([a, wider(a, -2.4)], .045, line, .02, .2)
            strip((800 - 180, y0 + 78), (800 + 180, y0 + 78), 2.4, .045, line, .01, 0)
        else:
            slab(800 - 194, y0 + 30, 800 + 194, y1 - 14, .05, face, .02, .3)
            a = box(800 - 197, y0 + 27, 800 + 197, y1 - 11)
            card([a, wider(a, -3)], .08, line, .05, .3)
        for s in (-1, 1):
            pin(800 + s * 186, y0 + 14, .07, 6)
            thread([(800 + s * 186, y0 + 14), (800 + s * 188, y0 - 60), (800 + s * 190, -20)], .08, 1.7)
    return fn


def leaf(x, y, l, w, rot, z, m):
    a, out = math.radians(rot), []
    for i in range(20):
        t = i / 20
        u, v = (t * 2, 1) if t < .5 else ((1 - t) * 2, -1)
        px, py = l * u, v * w / 2 * math.sin(math.pi * u ** .8)
        out.append((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)))
    card(out, z, m, .03, 0)


def rose():
    """A rose of beetroot slices."""
    strip((806, 66), (818, 138), 6, 0, 'leaf')
    leaf(812, 100, 40, 20, -28, .03, 'leaf')
    leaf(814, 112, 38, 19, 206, .03, 'teal3')
    for i, (q, m) in enumerate(((36, 'redD'), (29, 'red'), (21, 'rust'), (13, 'red'), (6, 'redD'))):
        card(lobes(800 + i * .8, 46 - i, q, q * .94, 7 - i // 2, 30 + i, .2, i * .6), .06 + .05 * i, m, .035, 0)


def carrots():
    """A bunch of carrots, tied with twine."""
    for i, (rot, m) in enumerate(((-24, 'orange'), (22, 'orange'), (-2, 'amber'))):
        a, z = math.radians(rot), .05 * i
        q = lambda u, v: (800 + u * math.cos(a) - v * math.sin(a), 62 + u * math.sin(a) + v * math.cos(a))
        card([q(-14, 0), q(-9, -7), q(9, -7), q(14, 0), q(9, 36), q(2, 72), q(-2, 72), q(-9, 36)], z, m, .04, .3)
        for k, w in ((14, 8), (30, 7), (44, 4)):
            strip(q(-w, k), q(w * .2, k + 2), 2, z + .035, 'rust', .01, 0)
        for k in (-20, 0, 20):
            leaf(*q(0, -4), 48, 15, rot - 90 + k, z - .02 + abs(k) * .001, 'leaf' if k else 'teal3')
    strip((776, 58), (824, 56), 7, .20, 'cream', .03, .3)


def posy():
    """Herbs and butter flowers in a paper cone."""
    for i, k in enumerate((-46, -28, -10, 10, 28, 46)):
        leaf(800, 84, 74, 22, k - 90, .01 * i, 'leaf' if i % 2 else 'teal3')
    for i, (x, y, m) in enumerate(((774, 40, 'butter'), (826, 38, 'cream'), (800, 24, 'butter'), (800, 54, 'cream'))):
        card(lobes(x, y, 11, 11, 6, 60 + i, .5), .10 + .02 * i, m, .03, 0)
        disc(x, y, 5, .15 + .02 * i, 'orange', .02, 14)
    card([(764, 62), (800, 74), (836, 62), (806, 138), (794, 138)], .20, 'creamD', .04, .5)
    card([(764, 62), (806, 78), (806, 138), (794, 138)], .25, 'cream', .03, .5)
    strip((784, 104), (816, 104), 7, .30, 'red', .03, .2)


# ------------------------------------------------------------------ what the pilots give off, and what flies: several cuts side by side, shown in turn
def bend(a, c, b, n=7):
    """From a to b, pulled towards c."""
    return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1]) for t in (i / n for i in range(n))]


def blaze(x, y, w, h, tips, z, m, grow=0):
    """A flame with some tongues, each (across, up) as a part of its size."""
    q = lambda p: (x + p[0] * w, y - p[1] * h)
    pts = bend((-.20, 0), (-.56, .06), (-.46, .30)) + bend((-.46, .30), (-.42, .46), tips[0])
    for (ax, ay), (bx, by) in zip(tips, tips[1:]):
        low = ((ax + bx) / 2 + (.05 if ay < by else -.05), min(ay, by) * .56)
        pts += bend((ax, ay), (ax * .55 + low[0] * .45, low[1] * 1.2), low, 5) + bend(low, (bx * .55 + low[0] * .45, low[1] * 1.2), (bx, by), 5)
    pts += bend(tips[-1], (.42, .46), (.46, .30)) + bend((.46, .30), (.56, .06), (.20, 0)) + [(.20, 0)]
    pts = [q(p) for p in pts]
    card(wider(pts, grow) if grow else pts, z, m, .035, 0)


TONGUES = (((-.30, .66), (.04, 1), (.33, .60)), ((-.34, .52), (-.06, .90), (.28, .82)), ((-.26, .80), (.10, .94), (.36, .48)))


def flame():
    for i, tips in enumerate(TONGUES):
        x, y = 800 + (i - 1) * 100, 118
        blaze(x, y, 62, 96, tips, 0, 'cream', 5)
        blaze(x, y, 62, 96, tips, .05, 'red')
        blaze(x + 1, y - 2, 47, 72, TONGUES[(i + 1) % 3], .10, 'orange')
        blaze(x, y - 3, 31, 48, TONGUES[(i + 2) % 3], .15, 'butter')
        blaze(x, y - 4, 15, 25, ((-.05, .9), (.2, 1)), .20, 'cream')


def curl():
    """Steam: a strip that winds upwards."""
    for i in range(3):
        x0, wave = 800 + (i - 1) * 60, i * 2.1
        mid = [(x0 + (4 + 13 * u) * math.sin(u * 5.6 + wave) - 4 * math.sin(wave), 104 - 96 * u) for u in (k / 26 for k in range(27))]
        for grow, z, m in ((3.2, 0, 'teal0'), (0, .05, 'cream')):
            side = [[], []]
            for k, (x, y) in enumerate(mid):
                (ax, ay), (bx, by) = mid[max(0, k - 1)], mid[min(26, k + 1)]
                d, w = math.hypot(bx - ax, by - ay), 1.2 + 4.9 * math.sin(math.pi * min(1, .12 + k / 26 * .88)) ** .8 + grow * .5
                for s in (0, 1):
                    side[s].append((x + (1 - 2 * s) * (by - ay) / d * w, y - (1 - 2 * s) * (bx - ax) / d * w))
            card(side[0] + side[1][::-1], z, m, .035, 0)


def gas():
    """A bubble from the boar's still."""
    card(lobes(800, 40, 25, 22, 8, 15, .2), 0, 'leaf', amp=0)
    card(lobes(798, 37, 17, 14, 7, 16, .2), .05, 'teal4', .02, 0)
    disc(791, 32, 5, .08, 'cream', .02, 14)


def flake():
    def star(k):
        pts = []
        for i in range(6):
            for q, a in ((.22, -30), (.30, -13), (.66, -23), (.72, -13), (.46, -7), (1, -6), (1, 6), (.46, 7), (.72, 13), (.66, 23), (.30, 13)):
                b = math.radians(i * 60 + a - 90)
                pts.append((800 + k * q * math.cos(b), 30 + k * q * math.sin(b)))
        return pts
    card(wider(star(22), 2.2), 0, 'teal3', .03, 0)
    card(star(22), .04, 'cream', .03, 0)


def wave():
    """Radio waves: one, two and three arcs."""
    for i in range(3):
        x, y = 800 + (i - 1) * 90, 76
        for j, m in enumerate(('butter', 'orange', 'red')[:i + 1]):
            a, b = 15 + j * 17, 23 + j * 17
            arc = lambda q, way: [(x + q * math.cos(math.radians(d)), y - q * math.sin(math.radians(d))) for d in range(42, 139, 8)][::way]
            card(wider(arc(a, 1) + arc(b, -1), 2), 0, 'cream', .03, 0)
            card(arc(a, 1) + arc(b, -1), .04, m, .03, 0)


def drop():
    pts = [(800 + 9.5 * math.cos(a), 30 + 9.5 * math.sin(a)) for a in (math.radians(d) for d in range(-28, 209, 12))] + [(800, 8)]
    card(wider(pts, 2.4), 0, 'creamD', .03, 0)
    card(pts, .04, 'butter', .04, 0)
    disc(796, 29, 2.6, .07, 'cream', .01, 10)


def bolt():
    """Sparks for a pilot that runs on current."""
    for i in range(3):
        x, r = 800 + (i - 1) * 80, random.Random(90 + i)
        mid = [(x + (-1) ** (k + i) * r.uniform(7, 15) * (0 if k in (0, 5) else 1), 8 + k * 17) for k in range(6)]
        pts = [(px - 1 - 1.5 * k, py) for k, (px, py) in enumerate(mid)] + [(px + 1 + 1.5 * k, py + 3) for k, (px, py) in enumerate(mid)][::-1]
        card(wider(pts, 3), 0, 'orange', .03, 0)
        card(pts, .04, 'butter', .03, 0)


def burst():
    """The flash when a coil lets go."""
    for i in range(2):
        x, r = 750 + i * 100, random.Random(140 + i)
        rim = [(math.tau * (k + .5 * i) / 18, (r.uniform(34, 43) if k % 2 == 0 else r.uniform(17, 22))) for k in range(18)]
        for j, (m, f) in enumerate((('orange', 1), ('butter', .8), ('cream', .5))):
            card([(x + f * q * math.cos(a), 50 + f * q * math.sin(a)) for a, q in rim], .045 * j, m, .03, 0)


def note():
    """Music: a single note, a pair, and a single one in another colour."""
    for i, m in enumerate(('red', 'teal2', 'orange')):
        x, y = 800 + (i - 1) * 60, 56
        def head(cx, cy, k=1.0):
            return [(cx + k * (9.5 * math.cos(a) * .94 + 6.6 * math.sin(a) * .34), cy + k * (6.6 * math.sin(a) * .94 - 9.5 * math.cos(a) * .34)) for a in (math.tau * j / 22 for j in range(22))]
        if i == 1:
            parts = [head(x - 13, y), head(x + 15, y - 4), [(x - 7, y - 2), (x - 7, y - 40), (x + 24, y - 46), (x + 24, y - 6), (x + 20, y - 5), (x + 20, y - 34), (x - 3, y - 29), (x - 3, y - 1)]]
        else:
            parts = [head(x - 5, y), [(x + 1, y - 2), (x + 1, y - 46), (x + 6, y - 46), (x + 18, y - 32), (x + 17, y - 19), (x + 5, y - 32), (x + 5, y)]]
        for j, q in enumerate(parts):
            card(wider(q, 3), .004 * j, 'cream', .03, 0)
        for j, q in enumerate(parts):
            card(q, .06 + .006 * j, m, .03, 0)


def zeppelin():
    """A sausage that flies: two cuts, with the propeller upright and on its side."""
    for i in range(2):
        x, y = 800 + (i - .5) * 290, 172
        body = lambda k: [(x + (100 * k + 0) * math.copysign(abs(math.cos(a)) ** .72, math.cos(a)), y + 36 * k * math.sin(a) + 5 * math.cos(a) ** 2) for a in (math.tau * j / 44 for j in range(44))]
        for dy in (-1, 1):  # tail fins
            card([(x - 82, y + dy * 6), (x - 122, y + dy * 40), (x - 136, y + dy * 38), (x - 126, y + dy * 4)], -.05, 'teal2', .04, .5)
        for dy in (-9, 0, 9):  # a fork for a rudder
            strip((x - 118, y + dy * .8), (x - 142, y + dy), 4.5, -.09, 'creamD', .03, 0)
        for tx in (-58, 62):
            thread([(x + tx, y - 30), (x + tx * 1.03, y - 100), (x + tx * 1.05, -20)], -.02, 1.3)
        card(body(1), 0, 'rust', .08, .5)
        card([(px, py - 5) for px, py in body(.83)], .06, 'orange', .03, .5)
        for gx in (-52, -20, 12, 44):  # marks of the grill
            strip((x + gx - 9, y + 21), (x + gx + 11, y - 25), 6, .10, 'redD', .02, .4)
        disc(x + 102, y + 5, 11, .05, 'gold', .05, 20)
        slab(x - 26, y + 35, x + 34, y + 57, -.03, 'teal1', .06, .6)
        for wx in (-15, 3, 21):
            slab(x + wx - 5, y + 41, x + wx + 5, y + 50, .03, 'butter', .02, .3)
        for sx in (-18, 26):
            strip((x + sx, y + 24), (x + sx, y + 38), 3, .02, 'ink', .02, 0)
        a = (3, 25) if i else (3, 8)
        disc(x - 38, y + 47, a[0] * 1.6, .06, 'ink', .03, 12)
        card([(x - 38 - a[0], y + 47 - a[1]), (x - 38 + a[0], y + 47 - a[1]), (x - 38 + a[0], y + 47 + a[1]), (x - 38 - a[0], y + 47 + a[1])], .02, 'cream', .02, 0)


def gull():
    """A gull on a thread: wings up, level and down."""
    for i, lift in enumerate((-34, -8, 22)):
        x, y = 800 + (i - 1) * 110, 62
        thread([(x, y - 6), (x, -20)], -.06, 1)
        card([(x - 4, y - 4), (x - 24, y + lift * .55 - 4), (x - 46, y + lift + 3), (x - 27, y + lift * .55 + 7), (x - 2, y + 9)], -.03, 'creamD', .03, 0)
        card([(x - 29, y + 3), (x - 12, y - 6), (x + 10, y - 8), (x + 20, y - 11), (x + 28, y - 7), (x + 24, y), (x + 10, y + 7), (x - 10, y + 8)], .02, 'cream', .04, 0)
        card([(x + 26, y - 9), (x + 39, y - 3), (x + 26, y - 2)], 0, 'orange', .03, 0)
        disc(x + 21, y - 6, 1.9, .06, 'ink', .01, 8)
        card([(x - 6, y - 3), (x - 14, y + lift * .6 - 5), (x - 30, y + lift + 1), (x - 10, y + lift * .5 + 9), (x + 8, y + 2)], .07, 'teal5', .03, 0)
        card([(x - 28, y + 1), (x - 42, y - 3), (x - 38, y + 3), (x - 43, y + 8), (x - 27, y + 6)], 0, 'teal3', .03, 0)


def foot():
    """The folded strip that a pilot is glued to."""
    card([(706, 22), (724, 6), (876, 6), (894, 22)], 0, 'kraftL', .04, .6)
    slab(704, 21, 896, 33, .10, 'kraft', .05, .6)


# ------------------------------------------------------------------ the shop room
def loop(pts, x=0, y=0, k=1, n=6):
    """A round outline through these points."""
    out, m = [], len(pts)
    for i in range(m):
        a, b, c, d = (pts[(i + j) % m] for j in (-1, 0, 1, 2))
        for q in range(n):
            t = q / n
            out.append(tuple(o + k * .5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e, o in ((0, x), (1, y))))
    return out


def awning():
    """The market roof over the shelves."""
    w = 57
    for i in range(12):
        x = 918 + i * w
        rim = [(x + 1, 4), (x + w - 1, 4)] + [(x + w / 2 + (w / 2 - 1) * math.cos(math.pi * k / 12), 32 + 23 * math.sin(math.pi * k / 12)) for k in range(13)]
        m = ('red', 'cream')[i % 2]
        card(rim, .02 * (i % 2), m, amp=.5)
        card(wider(rim, -5), .02 * (i % 2) + .045, ('redD', 'creamD')[i % 2], .02, .4)
        card(wider(rim, -7.5), .02 * (i % 2) + .065, m, .02, .4)
    slab(900, -30, 1620, 13, .16, 'teal0', .08)
    slab(900, 10, 1620, 14.5, .22, 'gold', .05)
    for i in range(25):
        disc(930 + i * 28, 1, 5.5, .24, 'butter' if i % 2 else 'cream', .06, 18)


def plate(w, h, m, line):
    """A ticket big enough to be a sign, with a pin for each of its two threads."""
    def fn():
        ticket(w, h, m, line, 9)()
        for s in (-1, 1):
            pin(800 + s * (w / 2 - 46), 15, .08, 5)
    return fn


def stub(m, line):
    """Half a ticket, torn off."""
    def fn():
        r, y0, y1 = random.Random(5), 4, 46
        rip = [(846 + r.uniform(-4.5, 4.5), y0 + (y1 - y0) * i / 9) for i in range(10)]
        left = [(752 + 6 * math.sin(math.pi * k / 6), 14 + 22 * i - 6 * math.cos(math.pi * k / 6)) for i in (0, 1) for k in range(7)]
        card([(752, y0)] + [(x + 3.5, y) for x, y in rip] + [(752, y1)] + left[::-1], -.01, 'cream', .04, .3)
        card([(752, y0)] + rip + [(752, y1)] + left[::-1], .035, m, .04, .3)
        for a, b in (((766, y0 + 5), (838, y0 + 5)), ((766, y1 - 5), (838, y1 - 5)), ((766, y0 + 5), (766, y1 - 5))):
            strip(a, b, 2.2, .065, line, .015, .2)
    return fn


def clipped():
    """The pilot's numbers, under the clamp of the clipboard."""
    slab(36, 566, 340, 874, -.05, 'creamD')
    card([(29, 560), (334, 559), (335, 846), (314, 868), (28, 869)], 0, 'cream', .05, .8)
    card([(335, 845), (313, 868), (313, 845)], .06, 'creamD', .02, .3)


def memo():
    """A word of advice, stuck to its plate."""
    card([(690, 10), (910, 7), (912, 118), (892, 136), (688, 135)], 0, 'butter', .05, .8)
    card([(912, 117), (891, 136), (891, 117)], .06, 'amber', .02, .3)
    tape(800, 9, 74, 22, 3, .07, 'cream')


def gear_card():
    """Sheet for the cards that tell about gear. The page stretches it from its middle."""
    slab(652, 12, 958, 262, -.05, 'creamD', amp=.5)
    card([(645, 6), (930, 5), (951, 27), (951, 255), (645, 255)], 0, 'cream', .05, .5)
    card([(929, 5), (951, 28), (929, 28)], .06, 'creamD', .02, .2)


def pennants():
    """One flag for every rarity."""
    thread([(640, 6), (800, 8), (960, 6)], .05, 1.5)
    for i, m in enumerate(('teal5', 'teal3', 'violet', 'amber', 'orange')):
        x = 657 + i * 58
        card([(x, 6), (x + 53, 6), (x + 53, 36), (x + 26.5, 47), (x, 36)], .01 * (i % 2), m, .04, .5)
        card([(x - 1, 3), (x + 54, 3), (x + 54, 11), (x - 1, 11)], .05, 'cream', .02, .3)


def ham():
    thread([(800, 4), (800, 40)], .05, 1.6)
    body, bone = loop([(-8, 54), (8, 54), (17, 74), (32, 98), (32, 124), (15, 143), (-12, 145), (-31, 129), (-33, 103), (-19, 76)], 800), loop([(-12, 34), (-5, 28), (0, 33), (5, 28), (12, 34), (6, 42), (5, 60), (-5, 60), (-6, 42)], 800)
    for q in (body, bone):
        card(wider(q, 4), 0, 'cream', .04, 0)
    card(bone, .05, 'creamD', .03, 0)
    card(body, .07, 'redD', .03, 0)
    card(loop([(-5, 62), (5, 62), (12, 78), (25, 100), (25, 121), (11, 136), (-10, 138), (-24, 125), (-26, 104), (-13, 80)], 800), .10, 'red', .03, 0)
    for a in ([(-17, 100), (-6, 92), (8, 94), (18, 104), (8, 99), (-6, 97)], [(-20, 118), (-6, 110), (8, 112), (20, 122), (8, 117), (-6, 115)], [(-12, 132), (0, 126), (10, 129), (0, 131)]):
        card(loop(a, 800), .13, 'cream', .02, 0)


def garlic():
    thread([(800, 4), (802, 60), (798, 148)], .02, 2.4, 'twine')
    bulb = [(0, -15), (4, -6), (12, 3), (10, 12), (0, 15), (-10, 12), (-12, 3), (-4, -6)]
    spots = [(-13, 38), (13, 50), (-14, 66), (13, 80), (-13, 96), (13, 110), (-2, 132)]
    for dx, y in spots:
        card(loop([(q[0] * 1.32, q[1] * 1.28) for q in bulb], 800 + dx, y), .02, 'cream', .03, 0)
    for i, (dx, y) in enumerate(spots):
        card(loop(bulb, 800 + dx, y), .05, 'creamD', .03, 0)
        card(loop([(-1, -10), (3, 0), (4, 11), (-3, 11), (-5, 0)], 800 + dx - 2, y), .08, 'cream', .02, 0)
        card(loop([(-3, -13), (3, -13), (2, -8), (-2, -8)], 800 + dx, y), .08, 'violet', .02, 0)


def chilli():
    thread([(800, 4), (800, 128)], .02, 2.2, 'twine')
    pod = [(0, 0), (9, 3), (14, 13), (14, 27), (8, 38), (9, 26), (5, 14), (-1, 7)]
    all_ = [(way, 26 + i * 13) for i in range(8) for way in (1, -1) if (i + (way > 0)) % 2]
    for way, y in all_:
        card(wider(loop([(way * a, b) for a, b in pod], 800 + way * 3, y), 3.6), .02, 'cream', .03, 0)
    for i, (way, y) in enumerate(all_):
        card(loop([(way * a, b) for a, b in pod], 800 + way * 3, y), .05 + .004 * i, ('red', 'orange', 'redD')[i % 3], .03, 0)
        disc(800 + way * 4, y + 2, 4.2, .10, 'teal2', .03, 12)


def bubble():
    """What a pilot thinks. Its tail points down to the left."""
    pts = [(800 + 42 * math.cos(a) * (1 + .05 * math.cos(4 * a)), 40 + 32 * math.sin(a) * (1 + .05 * math.cos(4 * a))) for a in (math.tau * i / 40 for i in range(40))]
    i = min(range(40), key=lambda k: math.dist(pts[k], (776, 66)))
    pts[i - 1:i + 2] = [pts[i - 2], (764, 92), pts[i + 2]] if pts[i - 2][0] > pts[i + 2][0] else [pts[i - 2], (764, 92), pts[i + 2]]
    card(pts, 0, 'cream', .05, .3)


def rounded(cx, cy, r, n, inner, start=-90):
    return [(cx + (r if k % 2 == 0 else r * inner) * math.cos(math.radians(start + 180 * k / n)), cy + (r if k % 2 == 0 else r * inner) * math.sin(math.radians(start + 180 * k / n))) for k in range(2 * n)]


def heart_of(x, y, k):
    return [(x + k * 16 * math.sin(t) ** 3, y - k * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (math.tau * i / 36 for i in range(36))]


MOODS = 7
def moods():
    """The signs for the bubble: heart, star, alarm, no scrap, sweat, tune, hunger. Each 60 wide."""
    at = lambda i: 620 + i * 60
    x = at(0)
    card(heart_of(x, 28, 1.25), 0, 'redD', .03, 0), card(heart_of(x, 28, 1.02), .04, 'red', .03, 0)
    card([(x - 12, 22), (x - 9, 15), (x - 5, 14), (x - 8, 19), (x - 9, 25)], .08, 'cream', .01, 0)
    x = at(1)
    card(rounded(x, 30, 24, 5, .5), 0, 'orange', .03, .2), card(rounded(x, 30, 18, 5, .52), .04, 'butter', .03, .2)
    x = at(2)
    for q in ([(x - 7, 6), (x + 7, 6), (x + 4.5, 34), (x - 4.5, 34)], [(x + 6 * math.cos(math.tau * i / 14), 45 + 6 * math.sin(math.tau * i / 14)) for i in range(14)]):
        card(wider(q, 2.6), 0, 'redD', .03, 0), card(q, .04, 'orange', .03, 0)
    x = at(3)
    card(rounded(x, 29, 19, 8, .8, 0), 0, 'kraft', .04, 0), disc(x, 29, 7, .05, 'cream', .02, 18)
    for s in (-1, 1):
        strip((x - 19 * s, 11), (x + 19 * s, 47), 6.5, .09 + .02 * s, 'red', .03, .3)
    x = at(4)
    for dx, dy, k in ((-8, 24, 1.15), (11, 34, .8)):
        tear = [(x + dx + k * 10 * math.cos(math.radians(d)), dy + 8 * k + k * 10 * math.sin(math.radians(d))) for d in range(-28, 209, 12)] + [(x + dx, dy - 16 * k)]
        card(wider(tear, 2), 0, 'teal1', .03, 0), card(tear, .04, 'teal4', .03, 0), disc(x + dx - 3 * k, dy + 9 * k, 2.6 * k, .08, 'cream', .01, 10)
    x = at(5)
    oval = lambda cx, cy: [(cx + 8.5 * math.cos(a) + 2 * math.sin(a), cy + 6 * math.sin(a) - 2.6 * math.cos(a)) for a in (math.tau * i / 20 for i in range(20))]
    for q in (oval(x - 11, 44), oval(x + 13, 40), [(x - 6, 43), (x - 6, 14), (x + 22, 8), (x + 22, 39), (x + 17.5, 40), (x + 17.5, 20), (x - 1.5, 24), (x - 1.5, 43)]):
        card(q, .02, 'teal2', .04, 0)
    x = at(6)
    meat, bone = loop([(-15, 20), (-4, 9), (11, 11), (17, 23), (11, 35), (0, 39), (-12, 33)], x + 3, 0), loop([(-8, 33), (-14, 41), (-21, 41), (-22, 47), (-17, 48), (-16, 53), (-10, 51), (-9, 44), (-2, 37)], x, 0)
    card(bone, 0, 'cream', .03, 0), card(wider(bone, 1.5), -.02, 'kraft', .02, 0), card(meat, .04, 'rust', .04, 0)
    card(loop([(-8, 20), (0, 13), (9, 15), (4, 19), (-3, 23)], x + 3, 0), .09, 'orange', .02, 0)


SAG, FLAGS = 15, 10  # repeated in src/ui/shop.js
def flag_at(i, w=240):
    """The middle of the top edge of a flag, and how far it leans."""
    t = (i + .5) / FLAGS
    return 680 + w * t, 8 + SAG * 4 * t * (1 - t), math.degrees(math.atan(SAG * 4 * (1 - 2 * t) / w))


def wins():
    """Ten flags on a string, one for every win that is still to come."""
    thread([(676 + i * 248 / 24, 8 + SAG * 4 * (i / 24) * (1 - i / 24)) for i in range(25)], .05, 1.3)
    for i in range(FLAGS):
        x, y, lean = flag_at(i)
        c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
        card([(x + a * c - b * s, y + a * s + b * c) for a, b in ((-10, 0), (10, 0), (0, 25))], .01 * (i % 2), 'kraftD' if i % 2 else 'kraft', .03, .2)


def won():
    """A flag for a win, in three colours."""
    for i, (m, star) in enumerate((('red', 'butter'), ('butter', 'red'), ('teal3', 'cream'))):
        x = 760 + i * 40
        card([(x - 12, 6), (x + 12, 6), (x, 36)], 0, 'cream', .03, .2), card([(x - 9.4, 7.5), (x + 9.4, 7.5), (x, 31)], .04, m, .03, .2)
        card(rounded(x, 14.5, 5.6, 5, .5), .08, star, .02, 0)


def butterfly():
    """Wings open, half shut, shut."""
    for i, k in enumerate((1, .62, .22)):
        x = 760 + i * 80 - 40
        for s in (-1, 1):
            top = loop([(2, 26), (12, 8), (30, 5), (33, 15), (22, 28), (6, 31)], 0, 0)
            low = loop([(3, 30), (17, 29), (25, 38), (18, 48), (8, 43)], 0, 0)
            put = lambda pts, g=0: [(x + s * a * k, b) for a, b in (wider(pts, g) if g else pts)]
            card(put(low), .02, 'creamD', .03, 0), card(put(top), .05, 'cream', .03, 0)
            card(put(top, -4.5), .08, 'butter', .02, 0), card(put(low, -4.5), .05, 'orange', .02, 0)
            if k > .3:
                disc(x + s * 23 * k, 14, 3.4 * k, .11, 'rust', .01, 12)
        card(loop([(-3, 18), (0, 14), (3, 18), (3.4, 34), (0, 46), (-3.4, 34)], x, 0), .13, 'kraftD', .05, 0)
        for s in (-1, 1):
            strip((x + s, 17), (x + s * 9, 5), 1.6, .12, 'kraftD', .02, 0)


def sold():
    """Lies on the shelf where something stood."""
    card([(738, 8), (860, 5), (862, 47), (740, 50)], 0, 'creamD', .05, .6)
    a = [(745, 14), (853, 11), (855, 41), (747, 44)]
    card([a, wider(a, -2.2)], .045, 'rust', .02, .2)


def plaster():
    """Tape that holds a torn shop together."""
    tape(800, 28, 116, 34, 0, 0, 'butter')
    for i in range(3):
        strip((752, 18 + i * 10), (848, 18 + i * 10), .8, .02, 'amber', .005, 0)


def green_burst(cx, cy, r, window):
    """Something in the shop goes with something you own. No rarity and no price is green."""
    card(rounded(cx, cy, r, 14, .84), 0, 'cream', .05, .3), card(rounded(cx, cy, r * .9, 14, .84), .05, 'leaf', .05, .3)
    if window:
        disc(cx, cy, window + 3.5, .10, 'teal1', .04), disc(cx, cy, window, .14, 'cream', .02)


def merge():
    """On an offer: a window for what comes out, over a folded strip for a word."""
    for s in (-1, 1):
        f = lambda x: 800 + s * x
        card([(f(40), 88), (f(61), 86), (f(54), 98), (f(61), 110), (f(40), 110)], .06, 'creamD', .04, .4)
    green_burst(800, 48, 46, 30)
    card([(750, 82), (850, 80), (851, 104), (749, 106)], .22, 'butter', .05, .5)


def merge_pin():
    """On your gear: a small one with a plus."""
    green_burst(800, 24, 21, 0)
    card([(796, 13), (804, 13), (804, 20), (811, 20), (811, 28), (804, 28), (804, 35), (796, 35), (796, 28), (789, 28), (789, 20), (796, 20)], .11, 'butter', .04, 0)


# name: model, the pixels it covers, how high it floats over what is behind it (0: no shadow), ink line
VIEW = (-40, -30, 1640, 930)
LAYERS = {
    'rays': (rays, (230, -240, 1370, 900), 0, 0), 'sun': (sun, (600, 130, 1000, 530), 12, 1), 'clouds': (clouds, VIEW, 14, 0),
    'far': (far, (40, 190, 1560, 720), 12, 1), 'mid': (mid, (-40, 320, 1640, 720), 14, 1), 'near': (near, (-40, 520, 1640, 720), 12, 1),
    'floor': (floor, (-40, 600, 1640, 930), 10, 0),
    'drape-l': (lambda: drape(-1), (-40, -30, 260, 710), 20, 1), 'drape-r': (lambda: drape(1), (1340, -30, 1640, 710), 20, 1),
    'panel': (panel, (-10, -30, 850, 710), 16, 0), 'valance': (valance, (-40, -30, 1640, 100), 14, 1),
    **{'letter-' + ch.lower(): (letter(ch), (800 - 80, 0, 800 + 80, 220), 11, 1) for ch in LETTERS},
    'ribbon': (ribbon, (440, 0, 1160, 116), 11, 1), 'cloud1': (cloud(3), (670, 0, 940, 312), 10, 1), 'cloud2': (cloud(8, 'teal5', 'teal3'), (670, 0, 940, 312), 10, 1),
    'puff': (puff, (755, 5, 845, 95), 6, 1),
    'tag': (tag('cream', 'teal2'), (700, 0, 900, 92), 7, 1), 'tag-on': (tag('butter', 'red'), (700, 0, 900, 92), 7, 1),
    'go': (ticket(430, 88, 'amber', 'redD'), (570, -6, 1030, 106), 9, 1), 'stub': (ticket(206, 60, 'teal3', 'cream', 7), (686, -6, 914, 76), 7, 1), 'stub-go': (ticket(206, 60, 'amber', 'redD', 7), (686, -6, 914, 76), 7, 1), 'stop': (ticket(206, 60, 'rust', 'cream', 7), (686, -6, 914, 76), 7, 1),
    'bill': (bill, (340, -10, 1260, 166), 9, 1), 'page': (page, (590, -4, 1014, 326), 12, 1),
    'slip': (slip('creamD', 'teal2'), (640, -4, 966, 270), 6, 1), 'slip-on': (slip('butter', 'red'), (640, -4, 966, 270), 6, 1),
    'foot': (foot, (690, 0, 910, 42), 5, 1),
    'ration': (hung('cream', 'cream', 'red'), (580, 0, 1030, 568), 12, 1), 'pack': (hung('kraft', 'teal0', 'butter'), (580, 0, 1030, 568), 12, 1),
    'flame': (flame, (650, 0, 950, 130), 4, 1), 'curl': (curl, (710, 0, 890, 114), 3, 0), 'gas': (gas, (762, 5, 838, 77), 4, 1), 'flake': (flake, (772, 2, 830, 60), 3, 0),
    'burst': (burst, (700, 0, 900, 100), 2, 0), 'note': (note, (710, 0, 890, 74), 3, 0), 'wave': (wave, (665, 0, 935, 84), 3, 0), 'drop': (drop, (782, 0, 820, 48), 3, 0), 'bolt': (bolt, (680, 0, 920, 104), 3, 0),
    'zeppelin': (zeppelin, (510, 0, 1090, 244), 8, 1), 'gull': (gull, (635, 0, 965, 100), 5, 1),
    'awning': (awning, (908, -10, 1612, 72), 9, 1), 'sign': (plate(214, 98, 'rust', 'cream'), (680, -6, 920, 114), 10, 1), 'restock': (plate(222, 84, 'teal3', 'cream'), (676, -6, 924, 100), 10, 1), 'opener': (plate(222, 84, 'amber', 'redD'), (676, -6, 924, 100), 10, 1),
    'half': (stub('rust', 'cream'), (742, -4, 862, 60), 6, 1), 'salvage': (stub('amber', 'redD'), (742, -4, 862, 60), 6, 1), 'leaf': (gear_card, (636, -4, 972, 276), 8, 1), 'pennants': (pennants, (650, -2, 950, 58), 5, 1),
    'sheet': (clipped, (16, 548, 356, 888), 8, 1), 'memo': (memo, (676, -10, 924, 150), 7, 1),
    'bubble': (bubble, (744, 0, 856, 104), 6, 1), 'moods': (moods, (590, 0, 1010, 60), 2, 0), 'wins': (wins, (670, 0, 930, 56), 4, 1), 'won': (won, (740, 0, 860, 44), 4, 1),
    'butterfly': (butterfly, (680, 0, 920, 56), 4, 1), 'sold': (sold, (728, -4, 872, 62), 5, 1), 'plaster': (plaster, (734, 0, 866, 56), 3, 0),
    'merge': (merge, (736, -2, 864, 116), 6, 1), 'merge-pin': (merge_pin, (776, 0, 824, 48), 4, 1),
    'ham': (ham, (750, 0, 850, 160), 6, 1), 'garlic': (garlic, (750, 0, 850, 160), 6, 1), 'chilli': (chilli, (750, 0, 850, 160), 6, 1),
    'rose': (rose, (740, 0, 870, 150), 6, 1), 'carrots': (carrots, (740, 0, 870, 150), 6, 1), 'posy': (posy, (735, 0, 865, 150), 6, 1),
}


# ------------------------------------------------------------------ pictures
def blur(a, r):
    for ax in (0, 1):
        for _ in range(3):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)]), ax)
            a = (np.take(c, range(2 * r + 1, c.shape[ax]), ax) - np.take(c, range(c.shape[ax] - 2 * r - 1), ax)) / (2 * r + 1)
    return a


def under(im, sh, col=(0, 0, 0)):
    """Put a flat colour with the alpha sh behind a picture."""
    c, a = im[..., :3], im[..., 3]
    out = a + sh * (1 - a)
    k = np.maximum(out, 1e-4)[..., None]
    return np.dstack(((c * a[..., None] + np.array(col) * (sh * (1 - a))[..., None]) / k, out))


def shifted(a, dx, dy):
    return np.pad(a, ((max(dy, 0), 0), (max(dx, 0), 0)))[:a.shape[0], :a.shape[1]]


INK = (.075, .105, .105)
SOFT = {'rays': .62, 'clouds': .62, 'panel': .75}  # large sheets that lie at the back or are only seen moving: smaller pictures, so the page is ready sooner
def make(layers, to, names=None, full=2, samples=64):
    """Renders these sheets into a folder, each with its shadow and ink line."""
    names = names or list(layers)
    os.makedirs(to, exist_ok=True)
    raw = os.path.join(bpy.app.tempdir, 'layer.png')
    parts = {}
    for n in names:
        parts[n] = kit.begin(n, 'title.')
        layers[n][0]()
    cam = pixel.stage()
    for name, e, soft in (('key', 3.3, 6), ('rim', .35, 20), ('kick', .5, 25)):
        L = bpy.data.objects['stage.' + name].data
        L.energy, L.angle = e, math.radians(soft)
    bpy.context.scene.cycles.adaptive_threshold = .03
    bpy.context.scene['samples'] = samples
    total = 0
    for n in names:
        _, (x0, y0, x1, y1), lift, line = layers[n]
        for o, root in parts.items():
            for ob in root.children_recursive:
                ob.hide_render = o != n
        w, h, k = x1 - x0, y1 - y0, full * SOFT.get(n, 1)
        cam.location = ((x0 + x1) / 200 - 8, 4.5 - (y0 + y1) / 200, 40)
        cam.data.ortho_scale = max(w, h) / 100
        im = pixel.shoot(raw, round(w * k), round(h * k), 'beauty')
        if line:  # the pilots have an ink line round them, so the scenery has one too
            a, r = im[..., 3], max(1, round(line * k * .6))
            fat = np.max([pixel._near(a, dy, dx) for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dx * dx + dy * dy <= r * r + 1], 0)
            im = under(im, fat, INK)
        if lift:
            a = im[..., 3]
            im = under(im, np.clip(shifted(blur(a, max(1, round(lift * k * .22))), round(lift * k * .55), round(lift * k * .8)) * .50, 0, 1), (.03, .05, .06))
        im = np.clip(im, 0, 1).astype(np.float32)
        pic = bpy.data.images.new(n, im.shape[1], im.shape[0], alpha=True)
        pic.alpha_mode = 'STRAIGHT'
        pic.pixels.foreach_set(im[::-1].ravel())
        pic.filepath_raw, pic.file_format = os.path.join(to, n + '.webp'), 'WEBP'
        pic.save(quality=84)
        bpy.data.images.remove(pic)
        size = os.path.getsize(os.path.join(to, n + '.webp'))
        total += size
        print('SHOT', n, size // 1024, 'KB', flush=True)
    print('TITLE', len(names), total // 1024, 'KB')


if __name__ == '__main__':
    only = opt('--only')
    names = [n for n in LAYERS if not only or any(n == o or (o.endswith('*') and n.startswith(o[:-1])) for o in only.split(','))]
    make(LAYERS, opt('--out', os.path.join(ROOT, 'assets', 'title')), names, float(opt('--scale', 2)), int(opt('--samples', 64)))
