"""The pop-up storybook of the opening: the book, what pops up on its pages, and Toast before the war.

    blender -b --factory-startup -P tools/blender/paper_book.py [-- --only hero*,lamp] [--scale 1] [--samples 24] [--out folder]

Cut from the same card as the title (paper_title.py), at places in the 1600 x 900 stage, y down. Every entry of LAYERS becomes
assets/book/<name>.webp. Pictures with frames have them side by side; src/ui/storybook.js knows how many, and where they stand.
What stands on the pages is one cut-out: its parts are printed with a line round them, and the margin of cream card is added to
the finished picture, as it is for the pilots.
"""
import itertools
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402
import kit  # noqa: E402
import pixel  # noqa: E402
import paper_title as P  # noqa: E402  (it empties Blender, so it comes first)
from paper_title import box, card, disc, lobes, loop, pin, slab, strip, thread, wider, words  # noqa: E402
from surfaces import Graph, scaled, srgb  # noqa: E402

# ------------------------------------------------------------------ more paper
DYES = {  # printed colour, and what else is printed on it
    'sepia': ('38281c', None), 'crust': ('c98434', 'baked'), 'crumb': ('f4e4bd', 'crumb'), 'crustT': ('8c4d22', 'baked'), 'crumbT': ('dd9a45', 'toast'),
    'skin': ('6d9e3c', 'warts'), 'skinD': ('46702c', 'warts'), 'wart': ('86b551', None), 'eye': ('fdf8e8', None), 'iris': ('eda02c', None), 'lip': ('7c2420', None),
    'flesh': ('f3c39a', None), 'blush': ('e8967a', None), 'white': ('fbf4e0', None), 'plate': ('f7f1df', None), 'plateD': ('ddd3ba', None), 'apron': ('f0e3c0', None),
    'navy': ('2f5563', None), 'brown': ('7d5433', None), 'brownD': ('563720', None), 'grey': ('b9b2a0', None), 'greyD': ('8b8a80', None), 'ginger': ('a5622c', None),
    'spots': ('b7342a', 'spots'), 'cloth': ('a8322b', 'cloth'), 'clothD': ('7f2622', 'cloth'), 'steel': ('c9cdc4', None),
    'leafy': ('ecd8a8', None), 'leafyD': ('d6bd86', None), 'wall': ('f0e0ba', None), 'wallD': ('ddc99c', None), 'roof': ('c04432', None), 'roofL': ('cf5a40', None), 'roofD': ('a13428', None),
    'hill1': ('4d827c', None), 'hill2': ('3f706c', None), 'hill3': ('74904f', None), 'hill4': ('94a052', None), 'wheat': ('e6b23f', None), 'furrow': ('cd9330', None), 'bush': ('47766b', None), 'bushD': ('35605a', None),
    'night0': ('1c4552', None), 'night1': ('24535c', None), 'night2': ('2b5f60', None), 'glow1': ('6b4a52', None), 'glow2': ('b8603f', None), 'cloudN': ('3f6f78', None),
    'stone': ('8b8f86', None), 'stoneD': ('6d7571', None), 'glass': ('6f9b98', None), 'dark': ('27393c', None), 'moon': ('e9dfbd', None), 'day': ('ef8b35', None), 'blue': ('4b5fae', None), 'blueD': ('34427f', None), 'plum': ('6a4f92', None), 'salmon': ('ee8558', None), 'hare': ('c4935c', None), 'truffle': ('4f382c', 'warts'), 'snout': ('d98f7c', None),
    'chili': ('cf3f2a', None), 'chiliD': ('a32d1f', None), 'lemon': ('f3cf3e', None), 'lemonD': ('d9a92c', None), 'stem': ('6f9a3f', None), 'paper': ('f7efd8', None), 'sea1': ('2f6d6d', None), 'sea2': ('3f8580', None), 'sea3': ('5b9c92', None), 'ship': ('8d9491', None), 'shipD': ('5f6a6a', None), 'shipL': ('b3b7ae', None),
    'bone': ('e3d3ab', None), 'boneD': ('c9b689', None), 'mech': ('36565d', None), 'mechD': ('263f45', None), 'bake': ('b0622a', 'baked'), 'hot': ('ff9a2e', None), 'cabin': ('6d3a22', None),
    'ash0': ('1f3c44', None), 'ash1': ('19313a', None), 'ash2': ('34505a', None), 'ash3': ('45606a', None), 'ash4': ('566a6e', None), 'iron': ('2c3334', None), 'butterM': ('ffdc62', None), 'butterD': ('f0b53a', None),
}


def dye(name):
    """Card with a fibre in it, printed on one side. A lit window ('lit') shines."""
    hexa, printed = DYES[name]
    m = bpy.data.materials.new('ap.' + name)
    g, c = Graph(m), srgb(hexa)
    m.diffuse_color = c
    # each piece is cut from another part of the sheet: by its number, not at random, so it is the same in every frame
    nr = g.node('ObjectInfo').outputs['Object Index']
    g.memo['co0'] = g.node('VectorMath', {0: g.node('TexCoord').outputs['Object'], 1: g.node('CombineXYZ', {0: g.mul(nr, 3.7), 1: g.mul(nr, 9.1), 2: g.mul(nr, 5.3)}).outputs[0]}, operation='ADD').outputs[0]
    blot, fibre = g.noise(1.9, 4, .6), g.noise(30, 2, .6, warp=.8)
    col = g.mix(g.step(blot, .3, .7), scaled(c, .87), scaled(c, 1.06))
    col = g.mix(g.mul(g.step(fibre, .56, .72), .16), col, scaled(c, 1.5))
    col = g.mix(g.mul(g.step(fibre, .44, .30), .24), col, scaled(c, .62))
    if printed == 'baked':
        col = g.mix(g.mul(g.step(g.noise(7, 4, .65), .5, .66), .6), col, scaled(c, .6))
    if printed in ('crumb', 'toast'):  # pores, and for toast the browner patches
        if printed == 'toast':
            col = g.mix(g.mul(g.step(g.noise(2.6, 4, .6), .42, .66), .75), col, srgb('b96a2a'))
            col = g.mix(g.mul(g.step(g.noise(16, 3, .6), .56, .68), .5), col, srgb('9a5422'))
        pores = g.step(g.voronoi(5.4), .24, .16)
        col = g.mix(g.mul(pores, g.step(g.noise(3.1, 2, .5),  .38, .48), .85), col, srgb('dcbf86') if printed == 'crumb' else scaled(c, .5))
    if printed == 'warts':
        col = g.mix(g.mul(g.step(g.voronoi(11), .30, .12), .5), col, scaled(c, 1.35))
        col = g.mix(g.mul(g.step(g.noise(20, 3, .6), .55, .68), .35), col, scaled(c, .62))
    if printed == 'spots':
        n = g.node('TexVoronoi', {'Vector': g.node('Mapping', {'Vector': g.node('TexCoord').outputs['Object'], 'Rotation': (0, 0, .5)}).outputs[0], 'Scale': 7., 'Randomness': .15}, feature='F1', voronoi_dimensions='2D')
        col = g.mix(g.step(n.outputs['Distance'], .30, .26), col, srgb('f6ecd0'))
    if printed == 'cloth':
        raw = g.node('SeparateXYZ', {0: g.node('TexCoord').outputs['Object']}).outputs
        weave = g.math('ADD', *(g.step(g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.mul(raw[a], 22.)), .5)), .30, .5) for a in 'XY'))
        col = g.mix(g.mul(weave, .28), col, scaled(c, .55))
    up = g.node('SeparateXYZ', {0: g.node('NewGeometry').outputs['True Normal']}).outputs['Z']
    if name != 'sepia':
        col = g.mix(g.step(up, .80, .97), g.mix(.5, scaled(c, 1.1), srgb(P.CORE)), col)
    g.finish(col, .86, 0, g.math('ADD', g.mul(blot, .5), g.mul(fibre, .10)), .05)


def shining(name, hexa, power):
    m = bpy.data.materials.new('ap.' + name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    e, o = t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value, e.inputs[1].default_value = srgb(hexa), power
    t.links.new(e.outputs[0], o.inputs[0])


for k in DYES:
    dye(k)
shining('lit', 'ffe06a', 1.15)
shining('litW', 'fff3bd', 1.2)


# ------------------------------------------------------------------ cutting
BENCH = bpy.data.scenes.new('bench')
COUNT = [itertools.count()]


def solid(cu, z, m, at=(0, 0), rot=0):
    """As in paper_title.py, but on an empty scene: there Blender looks at everything made so far again for every piece, and here are thousands.
    No two neighbours lie at quite the same height, or the renderer can't tell which is on top."""
    nr = next(COUNT[0])
    z += nr % 11 * .0008
    tmp, top = bpy.data.objects.new('tmp', cu), BENCH.view_layers[0]
    BENCH.collection.objects.link(tmp)
    top.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(top.depsgraph))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    ob = kit._emit(bm, m, Matrix.Translation((*at, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z'), name='card', flat=True)
    ob.pass_index = nr % 211
    return ob


P.solid = solid


def part(q, m, z, line=1.5, d=.03):
    """A printed part with a line round it."""
    if line:
        card(wider(q, line), z - .004, 'sepia', d, 0)
    card(q, z + .012, m, d, 0)


def oval(x, y, rx, ry=None, n=36, rot=0):
    ry, c, s = ry or rx, math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(x + rx * math.cos(a) * c - ry * math.sin(a) * s, y + rx * math.cos(a) * s + ry * math.sin(a) * c) for a in (math.tau * i / n for i in range(n))]


def arc(x, y, r, a, b, z, w=1.6, m='sepia', ry=None):
    """A line along part of an oval, in degrees, y down."""
    thread([(x + r * math.cos(math.radians(a + (b - a) * i / 10)), y + (ry or r) * math.sin(math.radians(a + (b - a) * i / 10))) for i in range(11)], z, w, m)


def scallops(pts, bulge):
    """Rounded lobes from point to point, bulging to the left of the way."""
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        for i in range(12):
            t = i / 12
            k = bulge * math.sin(math.pi * t) ** .8
            out.append((ax + dx * t + dy * k, ay + dy * t - dx * k))
    return out + [pts[-1]]


def mirrored(pts):
    """The left half of an outline, from the middle line to the middle line or between two edges, with its right half."""
    return pts + [(1600 - x, y) for x, y in reversed(pts) if x != 800]


def slope(f, x0, x1, base, step=16):
    n = int((x1 - x0) / step)
    return [(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)] + [(x1, base), (x0, base)]


def turned(fn, box):
    """The mirror image, and its place in the picture: made that way round, so the light and the shadow stay as they are."""
    def all_():
        fn()
        kit._cur['root'].scale.x = -1
    return all_, (1600 - box[2], box[1], 1600 - box[0], box[3])


def frames(n, w, fn):
    """Pictures side by side. All are cut at the same place and then moved, so what is printed on the paper stays the same."""
    def all_():
        root = kit._cur['root']
        for i in range(n):
            before, COUNT[0] = set(root.children), itertools.count()
            fn(i, 0)
            for ob in set(root.children) - before:
                ob.location.x += i * w / 100
    return all_


# ------------------------------------------------------------------ the theatre, with a lower floor than on the title
def wall():
    slab(-60, -60, 1660, 960, 0, 'teal1', amp=0)


def drape(side):
    f = (lambda x: x) if side < 0 else (lambda x: 1600 - x)
    e = P.ease
    outer = lambda y: f(-46)
    inner = lambda y: f(236 - 178 * e((y - 20) / 420) if y < 440 else 58 + 80 * e((y - 440) / 260))
    a, b = (outer, inner) if side < 0 else (inner, outer)
    P.swag(a, b, -30, 768, 9, 'velvet')
    P.swag(a, b, 768, 796, 9, 'velvetD', 3)
    x0, x1 = sorted((f(-46), f(68)))
    card([(x0, 428), (x1, 434), (x1, 458), (x0, 454)], .34, 'butter')
    card([(x0, 436), (x1, 441), (x1, 451), (x0, 447)], .39, 'gold', .02)
    x = f(56)
    pin(x, 446, .42, 9)
    for i in range(5):
        strip((x + (i - 2) * 2, 456), (x + (i - 2) * 6, 504 - abs(i - 2) * 3), 6, .40 + .01 * (i % 2), 'butter' if i % 2 else 'gold', .02)


# ------------------------------------------------------------------ the book
SKY = [(234, 268), (290, 180), (416, 138), (546, 126), (676, 126), (800, 148)]


def cover():
    """The red cloth of the cover, seen round the pages."""
    q = [(142, 738), (104, 672), (102, 630), (228, 108), (242, 94), (430, 72), (640, 64), (800, 92)]
    card(mirrored(q), 0, 'cloth', .08, amp=.5)


def page():
    """The page with its cloud-cut window: the pictures lie behind it."""
    q = [(118, 676), (122, 640), (246, 120), (262, 106), (440, 84), (640, 78), (800, 104)]
    window = [(160, 640), (170, 560)] + scallops(SKY, .15)
    card([mirrored(q), mirrored(window)], .05, 'leafy', .06, amp=0)
    inner = [(152, 640), (161, 560)] + scallops([(x - 8 if x < 300 else x, y - 9) for x, y in SKY], .15)
    card([mirrored(wider(q, 0)[:1] + [(x + 7, y + 6) if x < 700 else (x, y + 7) for x, y in q[1:]]), mirrored(inner)], .11, 'leafy', .03, amp=0)


def ground():
    """The lower page lies towards us, a curl of paper over the edges of all the others."""
    top = lambda x: 604 - 26 * math.sin(math.pi * min(1, abs(x - 800) / 460)) + 60 * (abs(x - 800) / 680) ** 4
    low = lambda x: 706 - 16 * math.sin(math.pi * min(1, abs(x - 800) / 560)) + 5 * (abs(x - 800) / 660) ** 2
    xs = [128 + i * (1344 / 60) for i in range(61)]
    for k in range(5):
        sag = (4 - k) * 5.2
        card([(x, 660) for x in xs] + [(800 + (x - 800) * (1 + (4 - k) * .003), low(x) - 20 + sag) for x in reversed(xs)], k * .03 - .15, 'leafyD' if k % 2 else 'leafy', .03, amp=0)
    card([(x, top(x)) for x in xs] + [(x, low(x) - 19) for x in reversed(xs)], .03, 'leafy', .04, amp=0)
    for a, b, h, m in ((150, 330, 22, 'hill4'), (520, 700, 16, 'hill4'), (1010, 1150, 15, 'hill4'), (1310, 1452, 24, 'hill4')):  # patches of grass
        mid = (a + b) / 2
        card([(a + (b - a) * i / 14, 664 + 5 * abs(mid - 800) / 600 - h * math.sin(math.pi * i / 14)) for i in range(15)], .06, m, .02, .4)
    r = random.Random(4)
    for x, y in ((226, 670), (540, 660), (1000, 660), (1392, 672)):
        for i in range(5):
            a = (i - 2) * 15 + r.uniform(-3, 3)
            tip = (x + 36 * math.sin(math.radians(a * 1.6)), y - 34 + abs(i - 2) * 7)
            card([(x + (i - 2) * 6 - 4, y), tip, (x + (i - 2) * 6 + 4, y)], .08 + .01 * i, 'hill2' if i % 2 else 'hill1', .02, .2)


def lip():
    """The lower edge of the cover, with the strip that the story is written on."""
    card(mirrored([(800, 802), (640, 790), (158, 797), (145, 784), (147, 728), (160, 713), (400, 706), (640, 706), (780, 718), (800, 722)]), .05, 'cloth', .08, amp=.5)
    notch = lambda x, y, t: [(x, y + t * 12), (x + 3, y + t * 6), (x + 9, y + t * 4), (x + 13, y)]
    card(mirrored([(800, 792), (780, 788), (640, 780)] + notch(184, 782, -1)[::-1] + notch(184, 720, 1) + [(640, 718), (780, 728), (800, 732)]), .12, 'leafy', .03, amp=.3)


def front():
    """The closed cover, on the right half of the book."""
    q = [(800, 92), (960, 64), (1170, 72), (1358, 94), (1374, 110), (1488, 776), (1474, 797), (820, 800), (800, 800)]
    card(q, 0, 'cloth', .10, amp=.5)
    slab(800, 80, 838, 800, .09, 'clothD', .03, .4)
    for x in (846, 852):
        strip((x, 90 - (x - 846) * .2), (x, 796), 2, .10, 'gold', .015, .2)
    a = [(884, 124), (1000, 108), (1170, 116), (1322, 132), (1436, 754), (884, 756)]
    card([a, wider(a, -5)], .09, 'gold', .02, .3)
    card([wider(a, -11), wider(a, -13)], .09, 'gold', .02, .3)
    lines = (('The Loaf', 210, 66), ('that never', 290, 44), ('ran out', 354, 62))
    for s, y, cap in lines:
        words(s, 1106 + (y - 208) * .06, y + 3, cap, .11, 'clothD', 3, .02)
        words(s, 1106 + (y - 208) * .06, y, cap, .14, 'butter', 0, .03)
    # a loaf in a sun, stamped in gold
    x, y = 1150, 560
    for i in range(20):
        t = math.tau * i / 20
        card([(x + 112 * math.cos(t - .05), y + 112 * math.sin(t - .05)), (x + (148 if i % 2 else 134) * math.cos(t), y + (148 if i % 2 else 134) * math.sin(t)), (x + 112 * math.cos(t + .05), y + 112 * math.sin(t + .05))], .10, 'gold', .02, 0)
    b = oval(x, y, 104, n=60)
    card([b, wider(b, -4)], .10, 'gold', .02, 0)
    s = slice_(x + 2, y + 4, .62)
    card(s[0], .10, 'gold', .02, 0)
    card(s[1], .13, 'cloth', .02, 0)
    card(wider(s[1], -4), .15, 'butter', .02, 0)


# ------------------------------------------------------------------ Toast before the war
Z = lambda pts, dx=0: [(600 + x / 2.5 + dx, 320 + y / 2.5) for x, y in pts]
CRUST = [(92, 215), (112, 160), (170, 106), (250, 86), (322, 78), (352, 78), (402, 52), (470, 49), (540, 75), (590, 122), (606, 180), (590, 235), (558, 275), (548, 325), (556, 400), (574, 450), (579, 508), (556, 531), (470, 541), (350, 538), (250, 563), (200, 558), (165, 530), (140, 480), (134, 335), (106, 290)]
CRUMB = [(142, 222), (166, 172), (220, 134), (290, 122), (345, 134), (384, 112), (440, 92), (508, 98), (556, 136), (574, 182), (562, 230), (534, 268), (522, 312), (526, 400), (544, 466), (542, 504), (480, 518), (350, 514), (250, 540), (206, 532), (186, 498), (180, 420), (174, 325), (152, 282)]


def slice_(x, y, k):
    """A slice of bread about a point: crust and crumb."""
    return [loop([(x + (a - 340) / 2.5 * k, y + (b - 305) / 2.5 * k) for a, b in q]) for q in (CRUST, CRUMB)]


def bread(dx, toasted, k=1):
    t = 'T' if toasted else ''
    less = lambda q: [(340 + (x - 340) * k, 552 + (y - 552) * k) for x, y in q]  # shrinks towards its foot
    for i in (3, 2, 1):  # the slices behind
        q = [(x - i * 5.5, y - i * 1.2) for x, y in loop(Z(less(CRUST), dx))]
        part(q, 'crust' + t, .10 - i * .025, 1.2, .02)
    part(loop(Z(less(CRUST), dx)), 'crust' + t, .13)
    part(loop(Z(less(CRUMB), dx)), 'crumb' + t, .165, .7)


def about(pts, at, deg, by=(0, 0)):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(at[0] + (x - at[0]) * c - (y - at[1]) * s + by[0], at[1] + (x - at[0]) * s + (y - at[1]) * c + by[1]) for x, y in pts]


def leg(q, m, nails, z, dx):
    part(loop(Z(q, dx)), m, z)
    for x, y in nails:
        part(oval(600 + x / 2.5 + dx, 320 + y / 2.5, 6, 6.5, 18), 'creamD', z + .035, .8, .02)


HEAD = [(552, 290), (572, 262), (610, 246), (662, 237), (716, 246), (752, 276), (768, 318), (796, 334), (810, 372), (802, 410), (764, 436), (712, 462), (676, 504), (640, 546), (604, 546), (582, 506), (574, 440), (556, 400), (544, 344)]


def toast(dx, toasted, eye='open', mouth='smile', nod=0, by=(0, 0), look=(0, 0), loaf=1, paw=False, gear=False):
    """One pose. nod: the head turned about the neck, in degrees; loaf: how much bread is left."""
    leg([(284, 636), (318, 634), (334, 660), (342, 700), (328, 712), (288, 712), (276, 676)], 'skinD', [(322, 704)], .0, dx)
    leg([(592, 596), (630, 596), (656, 626), (684, 690), (672, 708), (612, 708), (598, 660)], 'skinD', [(640, 700), (666, 696)], .0, dx)
    part(loop(Z([(130, 566), (160, 546), (240, 566), (350, 556), (470, 552), (560, 540), (640, 546), (632, 584), (588, 606), (470, 622), (396, 638), (300, 628), (200, 604), (150, 592)], dx)), 'kraftL', .03)
    for a, b in (((300, 570), (322, 628)), ((400, 566), (400, 636)), ((490, 560), (470, 620)), ((230, 566), (250, 612))):
        strip(*Z((a, b), dx), 1.6, .065, 'kraftD', .01, 0)
    bread(dx, toasted, loaf)
    leg([(126, 698), (134, 664), (156, 622), (186, 590), (224, 580), (262, 588), (284, 618), (276, 656), (274, 700), (262, 720), (200, 722), (140, 718)], 'skin', [(174, 706), (214, 708), (252, 706)], .17, dx)
    if paw:
        leg([(486, 610), (506, 572), (556, 560), (640, 588), (720, 570), (786, 540), (828, 548), (838, 590), (800, 620), (720, 646), (620, 664), (530, 656)], 'skin', [(826, 558), (833, 580), (822, 602)], .17, dx)
    else:
        leg([(472, 690), (478, 636), (496, 586), (530, 562), (564, 566), (590, 600), (594, 650), (602, 696), (590, 716), (530, 722), (478, 716)], 'skin', [(512, 708), (548, 709), (582, 706)], .17, dx)
    for x, y, r in ((232, 624, 13), (204, 656, 9), (538, 612, 12), (520, 584, 8), (562, 640, 8))[:2 if paw else 5]:
        part(oval(600 + x / 2.5 + dx, 320 + y / 2.5, r / 2.5), 'wart', .21, .6, .02)
    neck = Z([(590, 500)], dx)[0]
    T = lambda pts: about(Z(pts, dx), neck, nod, by)
    part(loop(T(HEAD)), 'skin', .22)
    for x, y, r in ((602, 278, 15), (646, 252, 11), (690, 250, 9), (568, 322, 14), (560, 372, 11), (590, 402, 12), (578, 352, 7), (622, 262, 7), (606, 452, 8), (640, 480, 7)):
        part(oval(*T([(x, y)])[0], r / 2.5), 'wart', .255, .6, .02)
    ex, ey = T([(698, 320)])[0]
    if eye in ('open', 'wide'):
        r = 21 if eye == 'wide' else 18.5
        part(oval(ex, ey, r), 'eye', .26, 1.8)
        px, py = ex + 6.5 + look[0], ey - 2 + look[1]
        disc(px, py, 9.5 if eye == 'wide' else 11, .30, 'iris', .015, 24)
        disc(px + .8, py, 5.5 if eye == 'wide' else 7.6, .31, 'sepia', .015, 20)
        disc(px - 2.4, py - 4, 3, .32, 'eye', .015, 14)
    elif eye == 'half':
        part(oval(ex, ey, 18.5), 'eye', .26, 1.8)
        disc(ex + 6, ey + 3, 10, .30, 'iris', .015, 24)
        disc(ex + 6.6, ey + 3, 7, .31, 'sepia', .015, 20)
        part([(ex - 19.5, ey + 1)] + [(ex + 19.5 * math.cos(math.radians(a)), ey + 19.5 * math.sin(math.radians(a))) for a in range(180, 361, 12)] + [(ex + 19.5, ey + 1)], 'skinD', .32, 1)
    else:
        part(oval(ex, ey, 18.5), 'wart', .26, .8)
        up = eye == 'happy'
        arc(ex + 1, ey + (6 if up else -4), 13, *((200, 340) if up else (20, 160)), .31, 2.1)
    disc(*T([(782, 357)])[0], 2.2, .26, 'sepia', .015, 12)
    if mouth == 'o':
        part(oval(*T([(772, 408)])[0], 6, 8, rot=nod), 'lip', .26, 1.4)
    elif mouth == 'grin':
        part(loop(T([(694, 388), (740, 402), (794, 392), (786, 420), (752, 438), (712, 424)])), 'lip', .26, 1.3)
    else:
        pts = {'smile': [(676, 382), (690, 396), (720, 406), (760, 410), (796, 400)], 'flat': [(690, 404), (730, 408), (796, 404)], 'worry': [(690, 418), (724, 402), (760, 400), (796, 408)]}[mouth]
        thread(T(pts), .265, 2, 'sepia')

    if gear:  # an eyepiece on a strap, and a headset: what Toast still wears in the game
        part(loop(T([(548, 334), (562, 298), (640, 264), (720, 258), (732, 280), (652, 294), (580, 326), (558, 356)])), 'brown', .33, 1.3)
        q = T([(752, 262)])[0]
        for r, m, z in ((17, 'gold', .36), (12.5, 'brownD', .39), (11, 'butterM', .41)):
            part(oval(*q, r), m, z, 1.3 if z < .4 else 0)
        strip(*T([(738, 274), (752, 250)]), 2.6, .45, 'white', .01, 0)
        thread(T([(588, 400), (562, 330), (574, 262), (612, 226), (664, 214), (704, 226)]), .37, 3, 'iron')
        q = T([(592, 402)])[0]
        for r, m, z in ((15, 'iron', .38), (10.5, 'steel', .42), (7, 'mech', .44)):
            part(oval(*q, r), m, z, 1 if z < .4 else 0)
        thread(T([(600, 424), (640, 470), (700, 488), (744, 474)]), .40, 1.8, 'iron')
        part(oval(*T([(750, 470)])[0], 6, 5), 'iron', .42, .8)


WHITE = [dict(), dict(eye='shut'), dict(nod=-5, by=(1, -4)), dict(eye='happy', mouth='grin', nod=-4, by=(0, -3)), dict(eye='wide', mouth='worry', nod=5, by=(-3, 3), look=(-9, 1)), dict(eye='wide', mouth='o', nod=-7, by=(2, -7))]
GOLD = [dict(eye='wide', mouth='o', nod=-7, by=(2, -7)), dict(eye='wide', mouth='flat', look=(-9, -5)), dict(look=(0, -6), mouth='flat'), dict(eye='shut', mouth='flat'), dict(), dict(eye='half', mouth='worry', nod=3, by=(-1, 2))]

DOZE = [dict(loaf=.62), dict(loaf=.62, eye='shut')]
WISE = [dict(paw=True, look=(3, 3)), dict(gear=True, look=(2, 0)), dict(gear=True, paw=True, look=(4, 1)), dict(gear=True, eye='happy', mouth='grin', nod=-4, by=(0, -3)), dict(gear=True, eye='wide', mouth='worry', look=(-9, 2)), dict(gear=True, eye='shut', mouth='flat')]


def crumbslice():
    a, b = slice_(800, 450, 1)
    part(a, 'crust', .0)
    part(b, 'crumb', .035, .7)


def knife():
    """A bread knife, blade down, hung from above by two threads."""
    x, y = 800, 0
    for a in (-7, 7):
        thread([(x + a, y - 330), (x + a, y + 30)], -.03, 1.1, 'cream')
    part(loop([(x - 13, y + 26), (x + 11, y + 22), (x + 13, y + 70), (x + 11, y + 124), (x - 12, y + 126), (x - 9, y + 76)]), 'brown', .05)
    for b in (52, 98):
        disc(x + 1, y + b, 4.2, .09, 'gold', .02, 18)
    part(box(x - 13, y + 122, x + 12, y + 134), 'gold', .06, 1.2)
    teeth = [(x - 15 + (0 if i % 2 else -5), y + 142 + i * 8) for i in range(25)]
    part([(x - 10, y + 134), (x + 10, y + 134), (x + 13, y + 300), (x + 8, y + 332), (x - 8, y + 350)] + teeth[::-1], 'steel', .02)
    strip((x + 4, y + 142), (x + 6, y + 316), 4, .055, 'white', .012, .3)


def bulb():
    """Covers a bulb of the valance: out, and lit."""
    def one(i, dx):
        disc(800 + dx, 20, 9.6, 0, 'sepia', .02, 26)
        disc(800 + dx, 20, 8.4, .03, 'litW' if i else 'greyD', .04, 26)
        disc(800 + dx - 2.4, 17, 2.4, .08, 'white' if i else 'grey', .01, 14)
    return frames(2, 40, one)


def butter():
    """A pat that runs: whole, soft, dripping."""
    def one(i, dx):
        x, y = 800 + dx, 50
        if i:
            part(loop([(x - 34, y + 6), (x - 14, y - 2), (x + 20, y - 4), (x + 38, y + 4), (x + 32, y + 18), (x + 12, y + 20), (x + 6, y + 24 + 16 * i), (x - 1, y + 30 + 18 * i), (x - 8, y + 24 + 16 * i), (x - 10, y + 22), (x - 28, y + 22)]), 'butterD', 0, 1.2)
        k = (0, 2, 5)[i]
        part([(x - 30, y - 4 + k), (x - 6, y - 26 + k * 1.6), (x + 34, y - 18 + k * 1.4), (x + 14, y + 8 + k)], 'butterM', .06, 1.4, .05)
        part([(x - 30, y - 4 + k), (x + 14, y + 8 + k), (x + 14, y + 16 + k * .6), (x - 30, y + 5 + k * .6)], 'butterD', .05, 1.4, .04)
        strip((x - 12, y - 17 + k), (x + 2, y - 14 + k), 3, .11, 'white', .01, 0)
    return frames(3, 110, one)


def socket():
    x, y = 800, 50
    part(P.box(x - 24, y - 24, x + 24, y + 24), 'gold', 0, 1.6, .05)
    for a in (-17, 17):
        for b in (-17, 17):
            kit.ball(P.X(x + a), P.Y(y + b), .045, (.03, .03, .02), 'brass')
    part(oval(x, y, 14), 'sepia', .05, 0, .02)
    part(oval(x, y, 11), 'dark', .07, 0, .02)
    for a in (-4.5, 4.5):
        slab(x + a - 1.6, y - 5, x + a + 1.6, y + 5, .10, 'sepia', .01, 0)


def plug():
    """Comes from the left; the pins are on its right."""
    x, y = 800, 40
    for b in (-7, 7):
        part(P.box(x + 26, y + b - 2.6, x + 46, y + b + 2.6), 'steel', 0, 1, .03)
    part([(x - 26, y - 13), (x + 6, y - 20), (x + 28, y - 20), (x + 28, y + 20), (x + 6, y + 20), (x - 26, y + 13)], 'gold', .05, 1.6, .06)
    slab(x + 4, y - 20, x + 10, y + 20, .10, 'brass', .02, 0)
    part(P.box(x - 40, y - 8, x - 24, y + 8), 'iron', .04, 1.2, .05)


# ------------------------------------------------------------------ the people of the town
def person(kind, pose='plate', dx=0):
    """Feet at (800, 236), about 205 tall. Everybody looks to the right; the page turns those round who stand on the right."""
    x, y, cheer, prof = 800 + dx, 236, pose == 'cheer', kind == 6
    who = [('beret', 'navy', 'red', 'man'), ('kerchief', 'red', 'cream', 'woman'), ('chef', 'teal2', 'butter', 'boy'), ('bonnet', 'navy', 'cream', 'woman'), ('baker', 'brown', 'cream', 'man'), ('shawl', 'teal2', 'red', 'woman'), ('chef', 'white', 'cream', 'man')][kind]
    hat, cloth, scarf, build = who
    q = lambda *p: loop([(x + a, y + b) for a, b in p])
    o = lambda a, b, rx, ry=None, rot=0: oval(x + a, y + b, rx, ry, 30, rot)
    lean = -6 if cheer else 0
    # behind the body: the far arm
    if cheer:
        part(q((24, -114), (44, -136), (58, -164), (72, -158), (60, -126), (38, -96)), 'apron', -.02)
        part(o(67, -168, 9.5, 10.5), 'flesh', -.01)
    # legs or skirt
    if build == 'woman':
        for a in (-18, 14):
            part(q((a - 12, -4), (a - 9, -18), (a + 7, -18), (a + 16, -6), (a + 14, 0), (a - 10, 0)), 'brown', .0)
        part(q((-25, -92), (24, -92), (38, -52), (47, -18), (0, -11), (-49, -18), (-38, -56)), cloth, .03)
    else:
        for a in (-20, 13):
            part([(x + a - 11, y - 52), (x + a + 13, y - 52), (x + a + 11, y - 12), (x + a - 10, y - 12)], 'teal0' if kind not in (4, 6) else 'brownD', .0)
            part(q((a - 14, -4), (a - 11, -18), (a + 9, -18), (a + 19, -7), (a + 17, 0), (a - 12, 0)), 'brown', .02)
        part(q((-30, -114), (0, -122), (30, -114), (36, -72), (34, -38), (0, -33), (-36, -38), (-36, -74)), cloth, .03)
    if build == 'woman':
        part(q((-23, -112), (0, -120), (24, -112), (26, -86), (0, -81), (-27, -86)), cloth, .04)
    if prof:  # an open white coat over a waistcoat, and a bow tie
        part(q((2, -116), (24, -114), (28, -62), (14, -42), (0, -62)), 'brown', .07, 1.2)
        for b in (-92, -78, -64):
            disc(x + 14, y + b, 2.2, .11, 'gold', .015, 12)
        part([(x + 1, y - 118), (x - 22, y - 112), (x - 6, y - 86), (x + 6, y - 60)], 'plate', .10, 1.2)
        part(box(x - 28, y - 66, x - 8, y - 48), 'plate', .09, 1.1)
        part([(x + 12, y - 112), (x, y - 120), (x, y - 104)], 'red', .17, 1.1)
        part([(x + 12, y - 112), (x + 25, y - 119), (x + 25, y - 103)], 'red', .17, 1.1)
    else:
        part([(x - 14, y - 92), (x + 24, y - 92), (x + 33, y - 30), (x + 4, y - 25), (x - 22, y - 29)], 'apron', .07, 1.3)
        strip((x - 30, y - 90), (x + 28, y - 90), 5, .11, 'apron', .015, .3)
    # the head
    hx, hy = lean, -160
    H = lambda *p: loop([(x + hx + a, y + hy + b) for a, b in p])
    O = lambda a, b, rx, ry=None, rot=0: oval(x + hx + a, y + hy + b, rx, ry, 30, rot)
    hair = {'beret': 'white', 'kerchief': 'brown', 'chef': 'ginger', 'bonnet': 'ginger', 'baker': 'grey', 'shawl': 'brownD'}[hat] if not prof else 'plateD'
    if hat == 'bonnet':
        part(O(-34, 22, 15, 13), hair, .08)
    if hat in ('kerchief', 'shawl'):
        part(H((-26, 24), (-50, 34), (-44, 46), (-28, 40), (-22, 52), (-12, 40)), 'spots' if hat == 'kerchief' else 'red', .08)
    part(O(-1, -2, 37, 35), hair, .10)
    part(H((-22, -22), (4, -30), (30, -20), (38, 4), (30, 28), (6, 37), (-18, 30), (-28, 8)), 'flesh', .13)
    if hat in ('beret', 'chef', 'baker'):
        part(O(-27, 6, 8, 9.5), 'flesh', .16)
    else:
        part(H((-26, -20), (0, -34), (24, -26), (8, -18), (-6, -6), (-20, 8), (-30, 2)), hair, .16)
    disc(x + hx - 12, y + hy + 15, 7.5, .165, 'blush', .01, 20)
    disc(x + hx + 32, y + hy + 13, 4.5, .165, 'blush', .01, 16)
    part(O(22, 6, 5, 4.4), 'blush' if hat in ('beret', 'baker') else 'flesh', .19, 1)
    for a in (2, 29):
        arc(x + hx + a, y + hy + 2, 6.5, 195, 345, .20, 1.7)
    if hat in ('beret', 'baker'):
        strip((x + hx - 6, y + hy - 14), (x + hx + 7, y + hy - 17), 4, .20, 'grey', .012, 0)
        strip((x + hx + 24, y + hy - 17), (x + hx + 35, y + hy - 12), 4, .20, 'grey', .012, 0)
    if hat == 'baker':  # a beard under the mouth
        part(H((-24, 8), (-10, 16), (12, 14), (36, 8), (37, 28), (22, 46), (4, 50), (-16, 40)), 'grey', .175)
    part(H((2, 16), (18, 18), (33, 14), (31, 28), (17, 34), (5, 28)), 'lip', .20, 1.2)
    part(H((9, 28), (18, 25), (27, 27), (18, 33)), 'blush', .235, 0, .01)
    if hat == 'beret' or prof:
        part(H((-12, 22), (2, 10), (20, 12), (38, 6), (50, -4), (48, 12), (34, 21), (20, 17), (6, 26), (-8, 32), (-16, 28)), 'white', .245)
    if hat == 'baker':
        part(H((-8, 18), (6, 9), (20, 12), (34, 7), (42, 14), (30, 18), (20, 17), (4, 22)), 'greyD', .245)
    # hats
    if hat == 'beret':
        part(H((-38, -14), (-44, -30), (-20, -46), (14, -50), (36, -42), (38, -30), (16, -24), (-10, -20), (-28, -6)), 'brown', .215)
        part(H((10, -30), (38, -36), (46, -26), (30, -21), (12, -22)), 'brownD', .235)
    if hat in ('kerchief', 'shawl'):
        part(H((-34, 28), (-44, 0), (-36, -28), (-10, -46), (20, -44), (36, -26), (18, -28), (-4, -20), (-18, -2), (-22, 24)), 'spots' if hat == 'kerchief' else 'red', .215)
    if hat in ('chef', 'baker'):
        part(H((-30, -20), (-46, -28), (-44, -46), (-26, -48), (-10, -60), (10, -54), (28, -56), (42, -42), (36, -28), (34, -18), (0, -26)), 'white', .215)
        part(H((-32, -20), (0, -30), (34, -22), (34, -12), (0, -20), (-31, -8)), 'apron', .235)
    if hat == 'bonnet':
        part(H((-30, 22), (-44, 2), (-42, -28), (-18, -48), (14, -48), (36, -30), (38, -18), (18, -26), (-4, -20), (-18, -2), (-18, 18)), 'white', .215)
        for a, b in ((-36, 8), (-30, -10), (-18, -24), (0, -32), (20, -34)):
            disc(x + hx + a, y + hy + b, 3.4, .26, 'plateD', .012, 12)
    # the neckerchief
    if scarf != 'cream':
        part(q((-22, -122), (0, -116), (24, -122), (26, -110), (4, -104), (-22, -110)), scarf, .15)
        part([(x + 2, y - 111), (x + 18, y - 96), (x + 4, y - 88), (x - 4, y - 104)], scarf, .165)
    # the near arm
    if cheer:
        part(q((-28, -114), (-14, -98), (-30, -90), (-56, -122), (-74, -150), (-62, -160), (-44, -138)), 'apron', .20)
        part(o(-71, -160, 9.5, 10.5), 'flesh', .19)
        for a, b in ((-79, -166), (-74, -172), (-66, -172)):
            part(o(a, b, 3.6, 5), 'flesh', .185, 1.2)
    elif pose in ('give', 'rest'):  # the hand that holds the biscuit is at (76, -118) or (58, -92)
        part(q((-26, -112), (-12, -112), (20, -106), (62, -124), (70, -110), (26, -86), (-10, -88)) if pose == 'give' else q((-26, -112), (-12, -110), (2, -88), (46, -98), (52, -84), (4, -68), (-20, -80)), cloth, .20)
        part(o(*((76, -118) if pose == 'give' else (58, -92)), 9.5, 9), 'flesh', .21)
    elif pose == 'board':
        part(box(x + 26, y - 116, x + 66, y - 66), 'kraftD', .18, 1.5)
        slab(x + 30, y - 110, x + 62, y - 70, .21, 'paper', .02, .3)
        slab(x + 38, y - 120, x + 54, y - 111, .23, 'steel', .02, .3)
        for i in range(4):
            strip((x + 34, y - 103 + i * 8), (x + 58 - 7 * (i % 2), y - 103 + i * 8), 1.6, .23, 'greyD', .01, 0)
        part(q((-26, -112), (-12, -110), (0, -88), (28, -88), (32, -74), (-2, -68), (-20, -80), (-30, -98)), 'apron', .22)
        part(o(34, -82, 9.5, 8.5), 'flesh', .25)
    else:
        part(q((-26, -112), (-12, -110), (2, -90), (30, -92), (34, -78), (0, -70), (-20, -80), (-30, -98)), 'apron', .20)
        part(o(62, -88, 36, 12.5), 'plateD', .21, 1.6)
        part(o(62, -91, 36, 12), 'plate', .235, .8)
        o2 = o(62, -91, 24, 7.4)
        card(o2, .27, 'plateD', .015, 0)
        card(o(62, -90.2, 23, 6.6), .285, 'plate', .015, 0)
        part(o(36, -82, 10, 8), 'flesh', .29)
    P.slab(x - 17, y - 5, x + 17, y + 15, .32, 'creamD', .03, .5)


def dish():
    """A plate that nobody needs any more."""
    part(oval(800, 25, 36, 13), 'plateD', 0, 1.6)
    part(oval(800, 22, 36, 12.5), 'plate', .03, .8)
    card(oval(800, 22, 24, 7.6), .07, 'plateD', .015, 0)
    card(oval(800, 23, 23, 6.8), .085, 'plate', .015, 0)


# ------------------------------------------------------------------ page 1: the village
def land():
    """Hills behind the window of the page."""
    hill = lambda c, h, w, b: (lambda x: b - h * math.exp(-((x - c) / w) ** 2))
    card(slope(lambda x: min(hill(330, 130, 260, 330)(x), hill(1240, 135, 270, 330)(x)), 60, 1540, 700), 0, 'hill1', amp=0)
    card(slope(lambda x: min(hill(620, 70, 220, 345)(x), hill(1090, 64, 230, 350)(x), hill(180, 60, 160, 360)(x), hill(1460, 60, 160, 360)(x)), 60, 1540, 700), .08, 'hill2', amp=0)
    f = hill(790, 108, 330, 420)
    card(slope(f, 420, 1200, 700), .16, 'wheat', amp=0)
    for i in range(9):  # furrows run to the top of the hill
        a = (760 + (i - 4) * 14, 316 + abs(i - 4) * 3)
        b = (790 + (i - 4) * 104, 480)
        mid = ((a[0] + b[0]) / 2 + (i - 4) * 9, (a[1] + b[1]) / 2 - 22)
        c = [(a[0] * (1 - t) ** 2 + 2 * mid[0] * t * (1 - t) + b[0] * t * t, a[1] * (1 - t) ** 2 + 2 * mid[1] * t * (1 - t) + b[1] * t * t) for t in (k / 10 for k in range(11))]
        c = [p for p in c if p[1] > f(p[0]) + 5]
        if len(c) > 3:
            card([(x - 1 - 5 * k / len(c), y) for k, (x, y) in enumerate(c)] + [(x + 1 + 5 * k / len(c), y) for k, (x, y) in reversed(list(enumerate(c)))], .20, 'furrow', .015, 0)
    for x, y, rx, ry, s in ((925, 352, 34, 30, 3), (962, 358, 28, 22, 4)):
        card(lobes(x, y, rx, ry, 8, s, .15), .15, 'bush', amp=0)
    card(slope(lambda x: min(hill(300, 74, 330, 470)(x), hill(1330, 78, 330, 470)(x)), 60, 1540, 700), .24, 'hill3', amp=0)
    card(slope(lambda x: min(hill(200, 84, 420, 520)(x), hill(1420, 84, 420, 520)(x)), 60, 1540, 700), .32, 'wheat', amp=0)
    card(slope(lambda x: 482 - 34 * math.exp(-((x - 480) / 260) ** 2) - 34 * math.exp(-((x - 1130) / 260) ** 2), 60, 1540, 700), .40, 'hill4', amp=0)
    card(slope(lambda x: 566 + 10 * math.sin(x / 130), 60, 1540, 700), .48, 'wheat', amp=0)


def clouds():
    """The morning sky round the sun, open in the middle."""
    edge = box(60, 40, 1540, 700)
    for i, (m, rx, ry, n) in enumerate((('orange', 330, 250, 13), ('red', 470, 330, 15))):
        card([edge, lobes(800, 300, rx, ry, n, 60 + i, start=i * .6)], .12 * i, m, amp=0)


def shingles(a, b, c, d, rows, cols, z, seed):
    """Rows of tiles between the ridge a-b and the eaves d-c."""
    r = random.Random(seed)
    at = lambda u, v: tuple((1 - v) * ((1 - u) * a[k] + u * b[k]) + v * ((1 - u) * d[k] + u * c[k]) for k in (0, 1))
    part([a, b, c, d], 'roofD', z, 1.5)
    for j in reversed(range(rows)):
        for i in range(-1, cols):
            u0, u1 = max(0, (i + (.5 if j % 2 else 0)) / cols), min(1, (i + 1 + (.5 if j % 2 else 0)) / cols)
            if u1 - u0 < .02:
                continue
            v0, v1 = j / rows, (j + 1.18) / rows
            w = r.uniform(-.008, .012)
            card([at(u0 + .004, v0), at(u1 - .004, v0), at(u1 - .004, v1 + w), at(u0 + .004, v1 + w)], z + .03 + (rows - j) * .008, r.choice(('roof', 'roof', 'roofL', 'roofD')), .02, .5)


def pane(x, y, w, h, z, m='butter', frame='brown', cross=True):
    part(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), frame, z, 1)
    slab(x - w / 2 + 3, y - h / 2 + 3, x + w / 2 - 3, y + h / 2 - 3, z + .035, m, .02, 0)
    if cross:
        strip((x, y - h / 2 + 2), (x, y + h / 2 - 2), 2.4, z + .055, frame, .012, 0)
        strip((x - w / 2 + 2, y), (x + w / 2 - 2, y), 2.4, z + .055, frame, .012, 0)


def cottage(k, seed, big=True, tree=False):
    """Foot in the middle at (800, 240); the gable is on the left."""
    def fn():
        q = lambda *p: [(800 + a * k, 240 + b * k) for a, b in p]
        r = random.Random(seed)
        if tree:
            x, y = q((-112, 0))[0]
            card(lobes(x, y - 92 * k, 42 * k, 56 * k, 9, seed, .14), -.12, 'hill3', amp=0)
            strip((x, y - 100 * k), (x, y), 9 * k, -.07, 'brown')
            strip((x, y - 62 * k), (x + 20 * k, y - 92 * k), 5 * k, -.07, 'brown')
            strip((x, y - 78 * k), (x - 15 * k, y - 100 * k), 4 * k, -.07, 'brown')
        part(q((-2, -78), (104, -72), (102, 0), (-2, 0)), 'wallD', 0)
        part(q((-94, -74), (-46, -152), (4, -74), (4, 0), (-92, 0)), 'wall', .04)
        part(q((40, -196), (64, -196), (64, -130), (40, -134)), 'kraft', .03)
        part(q((34, -204), (70, -204), (70, -192), (34, -192)), 'kraftD', .07)
        shingles(*q((-46, -168), (82, -152), (122, -62), (8, -66)), 5, 7, .10, seed)
        for a, b, w in (((-46, -170), (-108, -64), 17), ((-46, -170), (12, -62), 13)):
            pts = q(a, b)
            strip(*pts, w * k + 3, .19, 'sepia', .02, 0)
            strip(*pts, w * k, .21, 'roof', .03, .5)
        for a, b in ((-70, -22), (-20, -118), (78, -18), (-82, -58), (22, -46)):
            x, y = q((a + r.uniform(-4, 4), b))[0]
            slab(x - 7 * k, y - 3.5 * k, x + 7 * k, y + 3.5 * k, .08, 'kraftL', .015, .4)
        x, y = q((-46, -52))[0]
        pane(x, y, 26 * k, 32 * k, .09)
        for s in (-1, 1):
            part(box(x + s * 20 * k - 6 * k, y - 16 * k, x + s * 20 * k + 6 * k, y + 16 * k), 'teal2', .10, 1)
        if big:
            x, y = q((38, 0))[0]
            part([(x - 17 * k, y)] + [(x - 17 * k * math.cos(math.radians(a)), y - 32 * k - 17 * k * math.sin(math.radians(a))) for a in range(0, 181, 15)] + [(x + 17 * k, y)], 'red', .06, 2.4)
            for a in (-6, 6):
                strip((x + a * k, y - 44 * k), (x + a * k, y - 1), 1.3, .10, 'redD', .01, 0)
            disc(x + 11 * k, y - 24 * k, 2.4 * k, .11, 'gold', .02, 14)
        x, y = q((78, -40))[0]
        pane(x, y, 24 * k, 28 * k, .06)
        for a, b, rx, m in ((-98, 4, 26, 'bush'), (-62, 8, 24, 'bushD'), (4, 8, 20, 'bush'), (108, 4, 26, 'bush'), (76, 9, 22, 'bushD')):
            x, y = q((a, b))[0]
            card(lobes(x, y, rx * k, 21 * k, 7, int(a) + 200, .16), .24 + (.02 if m == 'bush' else 0), m, amp=0)
    return fn


def field(seed):
    """Wheat behind a fence. Foot at 200."""
    def fn():
        r = random.Random(seed)
        for i in range(6):
            x = 742 + i * 23 + r.uniform(-4, 4)
            m = 'gold' if i % 2 else 'butter'
            h, y, lean = r.uniform(120, 168), 206, r.uniform(-8, 8)
            thread([(x, y), (x + lean * .3, y - h * .5), (x + lean, y - h)], .02, 2.6, 'gold')
            for j in range(5):
                px, py = x + lean * (.55 + j * .1), y - h * (.58 + j * .095)
                for s in (-1, 1):
                    card(loop([(px, py), (px + s * 13, py - 8), (px + s * 12, py - 24), (px + s * 3, py - 14)], n=3), .05 + j * .006, m, .02, 0)
            card(loop([(x + lean - 5, y - h * 1.04), (x + lean, y - h * 1.04 - 20), (x + lean + 5, y - h * 1.04)], n=3), .09, m, .02, 0)
        for i in range(6):
            x, t = 722 + i * 31, r.uniform(-4, 4)
            part([(x - 8, 210), (x - 8, 146 + t), (x, 134 + t), (x + 8, 146 + t), (x + 8, 210)], 'white', .12, 1.2)
        for y in (160, 188):
            part([(708, y + 2), (892, y - 3), (892, y + 6), (708, y + 11)], 'cream', .15, 1.2)
    return fn


# ------------------------------------------------------------------ page 3: the city
def dusk():
    slab(60, 40, 1540, 700, 0, 'night0', amp=0)
    for i, (m, rx, ry) in enumerate((('night1', 600, 215), ('glow1', 440, 142), ('glow2', 310, 88))):
        card(oval(800, 420, rx, ry, 60), .03 + .03 * i, m, .03, .8)
    for x, y, s in ((284, 186, 11), (588, 146, 10), (630, 120, 12), (828, 200, 11), (936, 134, 12), (478, 210, 7), (1120, 190, 7), (1010, 212, 6)):
        card([p for i in range(4) for p in ((x + s * math.cos(math.pi * i / 2), y + s * math.sin(math.pi * i / 2)), (x + s * .24 * math.cos(math.pi * i / 2 + math.pi / 4), y + s * .24 * math.sin(math.pi * i / 2 + math.pi / 4)))], .10, 'butter', .02, 0)
    for x, y, w in ((372, 170, 62), (766, 160, 76), (1130, 160, 52)):
        base = [(x + w * math.cos(math.radians(a)) * (1 + .06 * math.sin(a / 9)), y - w * .52 * math.sin(math.radians(a)) * (1 + .16 * math.sin(a / 11))) for a in range(0, 181, 9)]
        card(base, .13, 'cloudN', .04, 0)


def bushes():
    """What stands in front of the towers."""
    r = random.Random(12)
    for z, y, m, n, ry in ((0, 432, 'night2', 12, 50), (.10, 478, 'bushD', 11, 58), (.20, 532, 'bush', 10, 62)):
        for i in range(n):
            x = 100 + 1400 * (i + .5) / n + r.uniform(-20, 20)
            card(lobes(x, y + r.uniform(-14, 14), 92, ry, 9, i + int(z * 100), .12), z + (i % 2) * .02, m, amp=0)
        slab(60, y + 20, 1540, 700, z, m, amp=0)
    card(slope(lambda x: 586 + 8 * math.sin(x / 110), 60, 1540, 700), .32, 'hill3', amp=0)


def lights(x, y, cols, rows, dx, dy, w, h, z, on, skip=0, seed=1, round_=False):
    r = random.Random(seed)
    for i in range(cols):
        for j in range(rows):
            if r.random() < skip:
                continue
            a, b = x + i * dx, y + j * dy
            if round_:
                card(oval(a + w / 2, b + h / 2, w / 2, h / 2, 16), z, 'lit' if on else 'dark', .02, 0)
            else:
                slab(a, b, a + w, b + h, z, ('litW' if r.random() < .2 else 'lit') if on else 'dark', .02, .5)


def tower_bottle(on, dx):
    x, y = 800 + dx, 300
    part([(x + a, y + b) for a, b in ((-48, 0), (-48, -136), (-40, -166), (-20, -186), (-18, -226), (18, -226), (20, -186), (40, -166), (48, -136), (48, 0))], 'glass', 0, 1.6)
    part(box(x - 21, y - 252, x + 21, y - 224), 'kraftL', .03, 1.4)
    part(box(x - 22, y - 218, x + 22, y - 208), 'cream', .05, 1)
    strip((x - 38, y - 130), (x - 38, y - 60), 5, .05, 'teal5', .012, .3)
    lights(x - 29, y - 142, 3, 5, 22, 27, 15, 19, .05, on, .08, 3)


def tower_can(on, dx):
    x, y = 800 + dx, 260
    part([(x - 46, y - 142), (x + 46, y - 142), (x + 44, y), (x - 44, y)], 'greyD', 0, 1.6)
    for b in (-126, -30):
        part(box(x - 47, y + b - 4, x + 47, y + b + 4), 'grey', .03, 1)
    part(oval(x, y - 143, 48, 13), 'steel', .05, 1.4)
    part(oval(x, y - 144, 39, 8.5), 'greyD', .08, .8)
    ring = oval(x - 4, y - 168, 27, 13, 40, -28)
    card(wider(ring, 1.6), .10, 'sepia', .02, 0)
    card([ring, oval(x - 4, y - 168, 17, 6, 30, -28)], .13, 'steel', .03, 0)
    lights(x - 31, y - 112, 3, 3, 23, 27, 15, 19, .05, on, 0, 5)


def tower_shaker(on, dx):
    x, y = 800 + dx, 260
    part([(x - 32, y - 118), (x + 32, y - 118), (x + 42, y), (x - 42, y)], 'glass', 0, 1.6)
    part([(x - 34, y - 112), (x - 32, y - 150)] + [(x - 30 * math.cos(math.radians(a)), y - 150 - 26 * math.sin(math.radians(a))) for a in range(0, 181, 15)] + [(x + 34, y - 112)], 'steel', .04, 1.6)
    strip((x - 34, y - 126), (x + 34, y - 126), 5, .08, 'greyD', .012, 0)
    for a, b in ((-13, -160), (0, -164), (13, -160), (-7, -151), (7, -151)):
        disc(x + a, y + b, 3, .08, 'sepia', .01, 12)
    lights(x - 25, y - 96, 3, 3, 19, 28, 12, 19, .05, on, 0, 7)


def tower_clock(on, dx):
    x, y = 800 + dx, 300
    part(box(x - 14, y - 180, x + 14, y), 'wallD', 0, 1.5)
    part([(x - 19, y - 178), (x, y - 256), (x + 19, y - 178)], 'teal2', .03, 1.5)
    kit.ball(P.X(x), P.Y(y - 260), .05, (.045, .045, .03), 'brass')
    part(box(x - 18, y - 184, x + 18, y - 174), 'kraftL', .06, 1.2)
    disc(x, y - 156, 9.5, .05, 'sepia', .02, 22)
    disc(x, y - 156, 7.8, .07, 'lit' if on else 'plateD', .02, 22)
    strip((x, y - 156), (x, y - 162), 1.6, .09, 'sepia', .01, 0)
    strip((x, y - 156), (x + 4, y - 154), 1.6, .09, 'sepia', .01, 0)
    lights(x - 5, y - 134, 1, 4, 0, 28, 10, 17, .05, on, 0, 2)
    # a jar beside it
    x += 58
    part([(x - 24, y), (x - 26, y - 104), (x - 16, y - 124), (x - 15, y - 142), (x + 15, y - 142), (x + 16, y - 124), (x + 26, y - 104), (x + 24, y)], 'glass', .05, 1.5)
    part(box(x - 18, y - 156, x + 18, y - 140), 'red', .09, 1.3)
    lights(x - 17, y - 100, 2, 3, 20, 28, 13, 19, .10, on, 0, 4)


def tower_grater(on, dx):
    x, y = 800 + dx, 300
    a = [(x - 25, y - 204), (x - 22, y - 240), (x + 22, y - 240), (x + 25, y - 204)]
    part(a, 'steel', -.03, 1.6)
    card(wider([(x - 14, y - 200), (x - 12, y - 229), (x + 12, y - 229), (x + 14, y - 200)], 1), .01, 'night0', .02, 0)
    part([(x - 35, y - 206), (x + 35, y - 206), (x + 60, y), (x - 60, y)], 'steel', .02, 1.6)
    part([(x - 36, y - 206), (x + 36, y - 206), (x + 38, y - 192), (x - 38, y - 192)], 'greyD', .05, 1.2)
    part([(x - 57, y - 24), (x + 57, y - 24), (x + 60, y), (x - 60, y)], 'greyD', .05, 1.2)
    for j in range(7):
        n = 3 + (j > 1) + (j > 4)
        half = 24 + j * 3.4
        for i in range(n):
            card(oval(x - half + 2 * half * i / (n - 1), y - 178 + j * 24, 5, 8, 16), .055, 'lit' if on else 'dark', .02, 0)


def houses(on, dx, row):
    """Small houses in front of the towers. Foot at 130."""
    for i, (a, w, h, m) in enumerate((((-92, 66, 60, 'wallD'), (-20, 54, 82, 'wall'), (38, 60, 52, 'stone')), ((-92, 62, 54, 'wall'), (-24, 56, 78, 'wallD'), (36, 68, 58, 'wall')))[row]):
        x, y = 800 + a + dx, 130
        part(box(x, y - h, x + w, y), m, .02 * (i % 2), 1.4)
        if i % 2:
            part([(x - 6, y - h + 2), (x + 8, y - h - 22), (x + w - 8, y - h - 22), (x + w + 6, y - h + 2)], 'roof', .05, 1.4)
        else:
            part([(x - 6, y - h + 2), (x + w / 2, y - h - 28), (x + w + 6, y - h + 2)], ('roof', 'roof', 'teal2', 'roof', 'roofD')[i], .05, 1.4)
        lights(x + 9, y - h + 12, 2, max(1, int((h - 14) / 27)), w - 32, 27, 14, 17, .05, on, 0, i)


def tram(on, dx):
    x, y = 800 + dx, 116
    thread([(x - 24, y - 72), (x - 4, y - 92), (x - 28, y - 104)], .02, 2, 'iron')
    thread([(x + 6, y - 72), (x + 18, y - 90), (x - 10, y - 102)], .02, 2, 'iron')
    strip((x - 46, y - 105), (x + 16, y - 101), 5, .04, 'red', .02, .3)
    part(loop([(x - 74, y - 62), (x - 60, y - 73), (x + 66, y - 73), (x + 80, y - 62), (x + 78, y - 58), (x - 72, y - 58)]), 'redD', .03)
    part([(x - 84, y - 60), (x + 86, y - 60), (x + 86, y - 8), (x + 80, y), (x - 80, y), (x - 86, y - 10)], 'red', .05, 1.6)
    part(box(x - 85, y - 26, x + 86, y - 20), 'cream', .09, .8)
    for i in range(7):
        slab(x - 76 + i * 23.5, y - 54, x - 60 + i * 23.5, y - 30, .09, 'lit' if on else 'dark', .02, .4)
    disc(x - 74, y - 12, 6, .10, 'sepia', .02, 18)
    disc(x - 74, y - 12, 4.6, .12, 'litW' if on else 'plateD', .02, 18)
    for a in (-52, -28, 30, 54):
        disc(x + a, y + 4, 8, .02, 'iron', .04, 18)
        disc(x + a, y + 4, 3, .05, 'grey', .02, 12)


def bridge():
    """Carries the tram. Rails at 40, foot at 130."""
    top = [(560 + i * 24, 40 + 3 * math.sin(i / 3)) for i in range(20)]
    outer = top + [(1016, 130), (560, 130)]
    holes = [[(cx - 32, 131)] + [(cx - 32 * math.cos(math.radians(a)), 100 - 34 * math.sin(math.radians(a))) for a in range(0, 181, 12)] + [(cx + 32, 131)] for cx in (640, 740, 840, 940)]
    q = [(560, 130)] + top + [(1016, 130)]
    for h in reversed(holes):
        q += h[::-1]
    part(q, 'kraftL', 0, 1.6)
    strip((560, 41), (1016, 42), 6, .05, 'kraftD', .02, .4)
    for i in range(10):
        part(box(578 + i * 45, 22, 584 + i * 45, 42), 'kraftL', -.03, 1)
    strip((560, 22), (1016, 23), 4, -.01, 'kraft', .02, .4)


def wheel():
    """The big wheel, without its stand; the page turns it. Its middle is at (800, 450)."""
    def one(on, dx):
        x, y = 800 + dx, 450
        for r in (96, 78):
            q = oval(x, y, r, n=72)
            card([wider(q, 1.4), wider(q, -5.4)], .02, 'sepia', .02, 0)
            card([q, wider(q, -4)], .04, 'gold', .03, 0)
        for i in range(6):
            a = math.tau * i / 6 + .26
            strip((x + 95 * math.cos(a), y + 95 * math.sin(a)), (x - 95 * math.cos(a), y - 95 * math.sin(a)), 4, .0, 'gold', .02, 0)
        for i in range(30):
            a = math.tau * i / 30
            disc(x + 94 * math.cos(a), y + 94 * math.sin(a), 4.2, .09, 'litW' if on else 'plateD', .03, 14)
        part([(x + (22 if i % 2 == 0 else 10) * math.cos(math.pi * i / 5 - math.pi / 2), y + (22 if i % 2 == 0 else 10) * math.sin(math.pi * i / 5 - math.pi / 2)) for i in range(10)], 'lit' if on else 'butter', .10, 1.4)
    return frames(2, 220, one)


def gondola(on, dx):
    x, y = 800 + dx, 8
    part([(x - 17, y + 12), (x - 11, y), (x + 11, y), (x + 17, y + 12)], 'roof', .05, 1.4)
    part([(x - 14, y + 12), (x + 14, y + 12), (x + 12, y + 38), (x - 12, y + 38)], 'red', 0, 1.4)
    slab(x - 9, y + 15, x + 9, y + 26, .04, 'lit' if on else 'dark', .02, .3)


def stand():
    """Two legs for the wheel. Its axle is at (800, 20)."""
    for s in (-1, 1):
        strip((800, 14), (800 + s * 62, 166), 15, 0, 'sepia', .03, .3)
        strip((800, 14), (800 + s * 62, 166), 12, .03, 'kraftL', .03, .3)
    part(box(728, 158, 872, 172), 'kraft', .05, 1.4)
    disc(800, 20, 9, .07, 'gold', .03, 20)


def lamp(on, dx):
    """A street lamp. Foot at 214."""
    x, y = 800 + dx, 214
    part([(x - 3, y - 142), (x + 3, y - 142), (x + 4.5, y - 14), (x + 10, y - 6), (x + 10, y), (x - 10, y), (x - 10, y - 6), (x - 4.5, y - 14)], 'iron', 0, 1)
    part(box(x - 7, y - 92, x + 7, y - 87), 'iron', .02, 1)
    part([(x - 10, y - 144), (x + 10, y - 144), (x + 18, y - 184), (x - 18, y - 184)], 'lit' if on else 'glass', .03, 2.4)
    for a, b in ((-4, -6), (4, 6)):
        strip((x + a, y - 145), (x + b, y - 183), 2.2, .07, 'iron', .012, 0)
    part([(x - 22, y - 183), (x + 22, y - 183), (x + 9, y - 200), (x - 9, y - 200)], 'iron', .06, 1)
    kit.ball(P.X(x), P.Y(y - 204), .07, (.05, .06, .03), 'iron')
    part(box(x - 12, y - 146, x + 12, y - 141), 'iron', .06, 1)


def clamp():
    part(box(786, 14, 814, 26), 'gold', 0, 1.3, .06)
    part(box(792, 8, 808, 32), 'gold', .05, 1.3, .06)
    kit.ball(P.X(800), P.Y(20), .11, (.045, .045, .03), 'brass')


# ------------------------------------------------------------------ the label, and what is pasted over it
def board():
    x0, y0, x1, y1 = 632, 14, 968, 84
    card([(x0 + 12, y0), (x1 - 12, y0 + 2), (x1 - 8, y0 + 14), (x1, y0 + 16), (x1, y1 - 14), (x1 - 9, y1 - 12), (x1 - 12, y1), (x0 + 12, y1 - 2), (x0 + 9, y1 - 14), (x0, y1 - 12), (x0, y0 + 14), (x0 + 9, y0 + 12)], 0, 'kraft', .07, 1.2)
    for s in (-1, 1):
        pin(800 + s * 144, 49, .06, 8)
    words('Food', 800, 53, 52, .05, 'kraftD', 2, .02)
    words('Food', 799, 50, 52, .08, 'cream', 0, .06)


def label(s, wide, cap, m, dark, ink='cream'):
    def fn():
        a, b = 800 - wide / 2, 800 + wide / 2
        card([(a - 2, 16), (a + 50, 12), (800, 15), (b - 52, 10), (b, 13), (b - 3, 40), (b + 2, 84), (b - 64, 88), (790, 85), (a + 46, 90), (a - 4, 86), (a, 52)], 0, m, .03, 1.6)
        words(s, 801, 53, cap, .04, dark, 2, .02)
        words(s, 800, 50, cap, .07, ink, 0, .05)
    return fn


def slip():
    q = [(688, 16), (740, 12), (800, 15), (862, 10), (914, 13), (911, 40), (916, 84), (850, 88), (790, 85), (736, 90), (686, 86), (690, 52)]
    card(q, 0, 'orange', .03, 1.6)
    words('Fuel', 801, 53, 54, .04, 'rust', 2, .02)
    words('Fuel', 800, 50, 54, .07, 'cream', 0, .05)


def spark():
    """Short strokes of joy, and the light when the plug goes in."""
    for a, l in ((-150, 26), (-118, 34), (-90, 28), (-62, 34), (-30, 26)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        strip((800 + 24 * c, 60 + 24 * s), (800 + (24 + l) * c, 60 + (24 + l) * s), 6, 0, 'butter', .03, .3)


# ------------------------------------------------------------------ page 2: day and night
def star(x, y, s, z, m='butter'):
    card([p for i in range(4) for p in ((x + s * math.cos(math.pi * i / 2), y + s * math.sin(math.pi * i / 2)), (x + s * .24 * math.cos(math.pi * i / 2 + math.pi / 4), y + s * .24 * math.sin(math.pi * i / 2 + math.pi / 4)))], z, m, .02, 0)


def cloud(x, y, w, z, m='white'):
    card([(x + w * math.cos(math.radians(a)) * (1 + .06 * math.sin(a / 9)), y - w * .52 * math.sin(math.radians(a)) * (1 + .16 * math.sin(a / 11))) for a in range(0, 181, 9)], z, m, .04, 0)


def crescent(x, y, r, z, m='moon'):
    out = [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in range(50, 311, 10)]
    card(out + [(x + r * .42 + r * .80 * math.cos(math.radians(a)), y + r * .80 * math.sin(math.radians(a))) for a in range(286, 73, -10)], z, m, .04, 0)


def dial():
    """Day on the upper half, night upside down on the lower one: the page turns it. Its middle is at (800, 300)."""
    R = 250
    half = lambda a: [(800 + R * math.cos(math.radians(t)), 300 + R * math.sin(math.radians(t))) for t in range(a, a + 181, 5)]
    card(half(180), 0, 'day', .05, 0)
    for i in range(7):
        t = math.radians(180 + 180 * (i + .5) / 7)
        card([(800, 300 - 90), (800 + R * .985 * math.cos(t - .13), 300 + R * .985 * math.sin(t - .13)), (800 + R * .985 * math.cos(t + .13), 300 + R * .985 * math.sin(t + .13))], .035, 'butter', .02, 0)
    disc(800, 170, 66, .06, 'orange', .02, 44)
    disc(800, 170, 58, .09, 'butter', .04, 44)
    cloud(660, 236, 60, .11)
    cloud(950, 214, 52, .11)
    card(half(0), .002, 'night1', .05, 0)
    with kit.at(0, 1.5, 0, rot=180):  # everything in the night is drawn as it is seen when it is on top
        up = lambda x, y: (x, y + 150)
        crescent(*up(812, 170), 58, .07)
        for x, y, s in ((690, 150, 15), (900, 108, 12), (936, 190, 15), (640, 226, 10), (742, 96, 9)):
            star(*up(x, y), s, .06, 'moon')
        cloud(*up(650, 262), 58, .09, 'cloudN')
        cloud(*up(938, 262), 54, .09, 'cloudN')
    strip((800 - R, 300), (800 + R, 300), 4, .12, 'cream', .02, 0)


def ring():
    """Holds the dial. Its middle is at (800, 310)."""
    q = lambda r: oval(800, 310, r, n=90)
    card([q(266), q(247)], 0, 'cream', .06, 0)
    card([q(262), q(258)], .05, 'creamD', .02, 0)
    part([(780, 30), (820, 30), (820, 62), (808, 74), (792, 74), (780, 62)], 'cream', .08, 1.4)
    pin(800, 50, .13, 9)
    for s in (1, -1):  # which way it turns
        t = lambda a, r: (800 + r * math.cos(math.radians(a)), 310 + r * math.sin(math.radians(a)))
        a0, a1 = (202, 232) if s > 0 else (308, 338)
        body = [t(a0 + (a1 - a0) * i / 10, 300) for i in range(11)] + [t(a1 - (a1 - a0) * i / 10, 288) for i in range(11)]
        part(body, 'cream', .02, 1.6)
        part([t(a1 - 1, 314), t(a1 + 9, 294), t(a1 - 1, 274)], 'cream', .04, 1.6)


def bank():
    """Two hills with a road down each, and the green between them."""
    up = lambda x: 560 - 200 * P.ease((520 - x) / 400) if x <= 800 else up(1600 - x)
    card(slope(lambda x: up(x) - 26 + 8 * math.sin(x / 40), 60, 1540, 700), 0, 'hill2', amp=0)
    card(slope(up, 60, 1540, 700), .06, 'hill3', amp=0)
    for f in (lambda x: x, lambda x: 1600 - x):  # the road
        mid = [(150, 392, 7), (260, 408, 9), (330, 440, 12), (300, 478, 16), (330, 520, 22), (450, 556, 30), (600, 590, 40)]
        q = [(f(x), y - w * .5) for x, y, w in mid] + [(f(x), y + w * .9) for x, y, w in reversed(mid)]
        card(loop(q, n=5), .12, 'leafyD', .03, 0)
    card(slope(lambda x: 596 - 22 * math.cos((x - 800) / 260), 60, 1540, 700), .18, 'hill4', amp=0)


def town():
    """Tall narrow houses, one with a turret. Foot at 270."""
    for i, (x, w, tall, m, roof) in enumerate(((692, 62, 120, 'wall', 'roof'), (752, 54, 176, 'wallD', 'roofL'), (806, 66, 138, 'wall', 'roof'), (872, 48, 104, 'wallD', 'roofD'))):
        z, y = .03 * (i % 2), 270 - tall
        part(box(x, y, x + w, 276), m, z, 1.5)
        if i == 1:
            part([(x - 8, y + 4), (x + w / 2, y - 62), (x + w + 8, y + 4)], 'teal2', z + .06, 1.5)
            kit.ball(P.X(x + w / 2), P.Y(y - 65), z + .06, (.045, .045, .03), 'brass')
        else:
            slab(x + w * .62, y - 44, x + w * .62 + 14, y - 8, z - .02, 'kraft', .04, .4)
            part([(x - 8, y + 4), (x + 12, y - 34), (x + w - 12, y - 34), (x + w + 8, y + 4)], roof, z + .06, 1.5)
            for k in range(3):
                strip((x + 2 + k * 3, y - 6 - k * 9), (x + w - 2 - k * 3, y - 6 - k * 9), 1.6, z + .10, 'roofD', .01, 0)
        for r in range(int((tall - 34) / 36)):
            for c in (0, 1):
                pane(x + w * (.3 + .4 * c), y + 24 + r * 36, 14, 19, z + .05)
        part([(x + w / 2 - 8, 276), (x + w / 2 - 8, 250)] + [(x + w / 2 - 8 * math.cos(math.radians(a)), 250 - 8 * math.sin(math.radians(a))) for a in range(0, 181, 30)] + [(x + w / 2 + 8, 276)], 'red', z + .05, 1.2)
    for x, rx, m in ((690, 26, 'bush'), (730, 20, 'bushD'), (820, 22, 'bush'), (880, 26, 'bushD'), (920, 22, 'bush')):
        card(lobes(x, 272, rx, 17, 7, int(x), .16), .16, m, amp=0)


def stitch():
    """Where the bread was: a dashed line."""
    q = slice_(800, 450, 1)[0]
    line = [p for a, b in zip(q, q[1:] + q[:1]) for p in ((a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4) for k in range(4))]
    gone, i = 0, 0
    while i < len(line) - 1:
        run = [line[i]]
        while i < len(line) - 1 and sum(math.dist(a, b) for a, b in zip(run, run[1:])) < 12:
            i += 1
            run.append(line[i])
        thread(run, 0, 1.9, 'cream')
        gone = 0
        while i < len(line) - 1 and gone < 9:
            gone += math.dist(line[i], line[i + 1])
            i += 1


def zed():
    for z, m, w in ((0, 'sepia', 14), (.04, 'cream', 10.5)):
        for a, b in (((783, 19), (822, 16)), ((819, 19), (786, 51)), ((783, 53), (824, 49))):
            strip(a, b, w, z, m, .03, 0)


# ------------------------------------------------------------------ page 4: the shelves
def cell(on, dx):
    """One box of the shelf, with its lamp. 112 x 116."""
    x0, y0 = 744 + dx, 0
    slab(x0, y0, x0 + 112, y0 + 116, 0, 'kraftL', .06, .3)
    slab(x0 + 5, y0 + 6, x0 + 107, y0 + 106, .04, 'teal1' if on else 'dark', .02, .2)
    if on:
        disc(x0 + 88, y0 + 24, 18, .06, 'teal3', .01, 28)
    disc(x0 + 88, y0 + 24, 11, .08, 'sepia', .02, 24)
    disc(x0 + 88, y0 + 24, 9.4, .10, 'litW' if on else 'greyD', .03, 24)
    part(box(x0 + 84, y0 + 62, x0 + 104, y0 + 84), 'gold', .08, 1.2)
    disc(x0 + 94, y0 + 73, 5.5, .12, 'sepia', .015, 18)
    thread([(x0 + 94, y0 + 74), (x0 + 97, y0 + 92), (x0 + 84, y0 + 100), (x0 + 62, y0 + 100)], .14, 2.6, 'iron')


def eyes(x, y, gap, r, z, look=1):
    for a in (-gap, gap):
        disc(x + a, y, r, z, 'sepia', .015, 18)
        disc(x + a + look, y - r * .35, r * .34, z + .02, 'white', .01, 10)


def pets():
    """The other pilots, long before they were pilots. Feet at 96."""
    def one(i, dx):
        x, y = 800, 96
        q = lambda *p: loop([(x + a, y + b) for a, b in p])
        o = lambda a, b, rx, ry=None, rot=0: oval(x + a, y + b, rx, ry, 30, rot)
        smile = lambda a, b, r=5: arc(x + a, y + b, r, 20, 160, .22, 1.3)
        if i == 0:  # blueberry bat
            for s in (-1, 1):
                part([(x + s * a, y + b) for a, b in ((14, -48), (30, -66), (52, -74), (50, -54), (54, -36), (42, -42), (36, -28), (27, -36), (16, -26))], 'plum', 0, 1.4)
                strip((x + s * 16, y - 46), (x + s * 48, y - 68), 1.6, .04, 'blueD', .01, 0)
                part(o(s * 9, -5, 6, 4), 'blueD', .02, 1.1)
            part(o(0, -34, 28, 28), 'blue', .06)
            part([(x + 15 * (1 if k % 2 == 0 else .5) * math.cos(math.pi * k / 5 - math.pi / 2), y - 59 + 11 * (1 if k % 2 == 0 else .5) * math.sin(math.pi * k / 5 - math.pi / 2)) for k in range(10)], 'blueD', .11, 1)
            eyes(x + 3, y - 38, 9, 4.6, .13)
            smile(3, -30)
            for a in (-1, 6):
                card([(x + a, y - 25.5), (x + a + 4, y - 25.5), (x + a + 2, y - 20)], .24, 'white', .01, 0)
        elif i == 1:  # seal under a slice of salmon
            part(q((-44, -4), (-50, -14), (-36, -18), (-30, -8)), 'plateD', 0)
            part(q((-40, -6), (-38, -34), (-20, -50), (10, -56), (34, -48), (42, -28), (38, -6), (20, 0), (-24, 0)), 'white', .03)
            part(q((-40, -34), (-34, -58), (-8, -72), (22, -68), (34, -56), (30, -48), (0, -54), (-26, -44), (-36, -30)), 'salmon', .08)
            for a in (-22, -6, 10):
                strip((x + a, y - 52 + abs(a) * .1), (x + a + 9, y - 65), 2.6, .12, 'cream', .01, 0)
            eyes(x + 18, y - 34, 9, 3.6, .09)
            part(o(20, -26, 4.4, 3), 'sepia', .10, 0)
            for s in (-1, 1):
                for b in (-24, -20):
                    strip((x + 20 + s * 7, y + b), (x + 20 + s * 18, y + b + (b + 22)), 1, .11, 'greyD', .008, 0)
            part(q((4, 0), (8, -12), (20, -12), (24, 0)), 'plateD', .12, 1.1)
        elif i == 2:  # hare
            for a, rot in ((-9, -12), (9, 9)):
                part(o(a, -70, 6.5, 19, rot), 'hare', 0)
                card(o(a + .5, -69, 3, 13, rot), .03, 'blush', .01, 0)
            part(q((-26, 0), (-30, -20), (-16, -38), (12, -38), (24, -18), (22, 0)), 'hare', .03)
            part(o(-30, -10, 7, 7), 'white', .02)
            part(o(4, -14, 12, 13), 'cream', .07, .8)
            part(o(4, -46, 21, 18), 'hare', .08)
            part(o(9, -38, 11, 7.5), 'cream', .12, .7)
            eyes(x + 6, y - 49, 9, 3.8, .14)
            part(o(9, -41, 3, 2.2), 'chiliD', .16, 0)
            smile(9, -39, 3.4)
            for a in (-10, 12):
                part(o(a, -3, 10, 5), 'hare', .12)
        elif i == 3:  # boar with a truffle on its back
            for a in (-22, -8, 12, 24):
                part(box(x + a - 5, y - 12, x + a + 5, y), 'brownD', .0, 1.2)
            part(o(-2, -30, 38, 25), 'brown', .03)
            part(lobes(x - 8, y - 46, 32, 18, 9, 5, .16), 'truffle', .07)
            part(o(24, -30, 19, 18), 'brown', .09)
            for a in (14, 32):
                part([(x + a - 6, y - 42), (x + a, y - 56), (x + a + 6, y - 42)], 'brownD', .11, 1.1)
            part(o(30, -23, 11, 8.5), 'snout', .13)
            for a in (26, 33):
                disc(x + a, y - 23, 1.9, .17, 'sepia', .01, 10)
            eyes(x + 25, y - 36, 7, 3.2, .14)
            for a in (18, 42):
                part([(x + a - 3, y - 16), (x + a + 3, y - 16), (x + a + (3 if a > 20 else -3), y - 27)], 'cream', .17, 1)
        elif i == 4:  # chilli gecko
            part(q((-14, -4), (-34, -2), (-46, -16), (-40, -32), (-32, -28), (-36, -16), (-26, -12), (-12, -18)), 'chiliD', 0)
            part(q((-16, 0), (-20, -20), (-8, -44), (8, -46), (14, -24), (12, 0)), 'chili', .04)
            part(q((0, -4), (-2, -22), (6, -38), (11, -24), (10, -4)), 'cream', .08, .8)
            part(q((-14, -44), (-12, -64), (8, -70), (30, -60), (36, -50), (24, -42), (2, -38)), 'chili', .09)
            part(q((-16, -62), (-4, -76), (10, -74), (6, -66), (-4, -60), (-14, -54)), 'stem', .13, 1.1)
            strip((x - 3, y - 72), (x - 8, y - 86), 4, .12, 'stem', .02, 0)
            disc(x + 10, y - 56, 7, .14, 'white', .015, 20)
            disc(x + 12, y - 56, 4.2, .16, 'sepia', .015, 16)
            thread([(x + 16, y - 46), (x + 24, y - 45), (x + 33, y - 49)], .14, 1.2, 'sepia')
            for a in (-10, 10):
                part(o(a, -2, 9, 4), 'chiliD', .12, 1.1)
        else:  # lemon eel
            body = [(24, -4), (-4, -2), (-26, -10), (-28, -28), (-8, -36), (10, -40), (10, -52), (-2, -60)]
            k = [(x + a, y + b) for a, b in body]
            mid = [tuple(.5 * (2 * k[j][e] + (k[min(j + 1, 7)][e] - k[max(j - 1, 0)][e]) * t + (2 * k[max(j - 1, 0)][e] - 5 * k[j][e] + 4 * k[min(j + 1, 7)][e] - k[min(j + 2, 7)][e]) * t * t + (3 * k[j][e] - k[max(j - 1, 0)][e] - 3 * k[min(j + 1, 7)][e] + k[min(j + 2, 7)][e]) * t ** 3) for e in (0, 1)) for j in range(7) for t in (0, .25, .5, .75)]
            for w, m, z in ((23, 'sepia', 0), (20, 'lemon', .02)):
                for j, p in enumerate(mid):
                    disc(*p, w / 2 * (.35 + .65 * min(1, (j + 2) / 12)), z + j * .001, m, .02, 18)
            part(q((-20, -62), (-10, -78), (12, -80), (30, -68), (32, -58), (14, -52), (-10, -52)), 'lemon', .09)
            part(q((-14, -74), (-26, -88), (-8, -86), (-2, -78)), 'stem', .12, 1.1)
            disc(x + 9, y - 69, 6, .13, 'white', .015, 20)
            disc(x + 11, y - 69, 3.6, .15, 'sepia', .015, 16)
            thread([(x + 14, y - 59), (x + 22, y - 58), (x + 30, y - 62)], .13, 1.2, 'sepia')
            for a, b in ((-18, -8), (-24, -22), (0, -37)):
                disc(x + a, y + b, 2, .09, 'lemonD', .01, 10)
    return frames(6, 120, one)


def skyline():
    """The town at the end of the cables, all lit. Foot at 170."""
    r = random.Random(3)
    x = 330
    while x < 1270:
        w, tall = r.choice((40, 48, 56)), r.uniform(46, 104) * (1 - .35 * abs(x - 800) / 470)
        if abs(x + w / 2 - 800) > 84:
            part(box(x, 170 - tall, x + w, 176), r.choice(('wallD', 'stone', 'wall')), .02 * r.random(), 1.4)
            part([(x - 5, 172 - tall), (x + w * .28, 170 - tall - 20), (x + w * .72, 170 - tall - 20), (x + w + 5, 172 - tall)], r.choice(('roof', 'roofD', 'teal2')), .05, 1.4)
            for a in (.3, .7):
                for b in range(max(1, int((tall - 12) / 26))):
                    slab(x + w * a - 6, 180 - tall + b * 25, x + w * a + 6, 196 - tall + b * 25, .05, 'litW' if r.random() < .3 else 'lit', .02, .4)
        x += w + 3
    part(box(722, 84, 878, 176), 'wall', .06, 1.6)
    part([(744, 86)] + [(800 - 56 * math.cos(math.radians(a)), 86 - 52 * math.sin(math.radians(a))) for a in range(0, 181, 12)] + [(856, 86)], 'roof', .10, 1.6)
    part(box(714, 78, 886, 90), 'cream', .12, 1.3)
    strip((800, 36), (800, 4), 2.4, .08, 'brown', .02, 0)
    part([(801, 4), (826, 11), (801, 19)], 'red', .10, 1.1)
    for x in (742, 771, 800, 829, 858):
        part([(x - 9, 176), (x - 9, 118)] + [(x - 9 * math.cos(math.radians(a)), 118 - 9 * math.sin(math.radians(a))) for a in range(0, 181, 30)] + [(x + 9, 176)], 'litW' if x == 800 else 'lit', .12, 1.1)


def ladder():
    """Foot at 270, leans to the right."""
    for a in (-22, 22):
        strip((790 + a, 272), (814 + a, 6), 9, .03, 'sepia', .03, .3)
        strip((790 + a, 272), (814 + a, 6), 6.5, .05, 'kraftL', .03, .3)
    for i in range(9):
        y = 254 - i * 29
        x = 790 + 24 * (272 - y) / 266
        strip((x - 22, y), (x + 22, y), 6, .08, 'kraft', .02, .3)


# ------------------------------------------------------------------ page 5: the lesson
def little(kind, x, y, k, z=.05):
    """A tank, a plane, a tower or a ship about a point, about 80 k wide."""
    q = lambda *p: [(x + a * k, y + b * k) for a, b in p]
    o = lambda a, b, rx, ry=None: oval(x + a * k, y + b * k, rx * k, (ry or rx) * k, 24)
    w = min(1.5, max(.8, k))
    if kind == 'tank':
        part(q((-38, 8), (-32, 0), (32, 0), (38, 8), (30, 24), (-30, 24)), 'shipD', z, w)
        for a in (-24, -12, 0, 12, 24):
            part(o(a, 15, 5.4), 'shipL', z + .03, w * .6)
        part(q((-30, 0), (-24, -10), (26, -10), (34, 0)), 'ship', z + .02, w)
        part(q((4, -19), (42, -27), (43, -23), (6, -13)), 'shipD', z + .01, w * .8)
        part(q((-16, -10), (-11, -24), (8, -24), (14, -10)), 'ship', z + .04, w)
    elif kind == 'plane':
        part(q((-40, -14), (-32, -16), (-22, -3), (24, -7), (31, 0), (24, 8), (-22, 5), (-36, 0)), 'red', z, w)
        part(q((-14, -19), (18, -22), (20, -17), (-12, -14)), 'red', z + .04, w)
        part(q((-12, 6), (20, 4), (22, 10), (-10, 12)), 'redD', z + .04, w)
        for a in (-6, 12):
            strip(*q((a, -17), (a + 2, 7)), 1.8 * k, z + .03, 'sepia', .01, 0)
        part(o(33, 0, 2.4, 15), 'kraftL', z + .03, w * .6)
        for a in (0, 14):
            part(o(a, 19, 4.4), 'iron', z + .02, w * .6)
    elif kind == 'tower':
        part(q((-14, 30), (-10, -14), (10, -14), (14, 30)), 'grey', z, w)
        part(q((-14, -14), (-14, -24), (-8, -24), (-8, -20), (-3, -20), (-3, -24), (3, -24), (3, -20), (8, -20), (8, -24), (14, -24), (14, -14)), 'greyD', z + .03, w)
        strip(*q((0, -22), (0, -42)), 1.8 * k, z + .01, 'sepia', .01, 0)
        part(q((1, -42), (15, -37), (1, -32)), 'red', z + .03, w * .7)
        for b in (-4, 12):
            part(q((-3, b + 5), (-3, b - 4), (3, b - 4), (3, b + 5)), 'dark', z + .03, 0)
    else:
        for a, b, a2, b2, m in ((-2, -40, 2, -6, 'shipD'), (-8, -32, 8, -29, 'shipD'), (-7, -24, 9, -10, 'ship'), (-13, -12, 15, -2, 'shipL'), (-20, -4, 24, 6, 'ship')):
            part(q((a, b), (a2, b), (a2, b2), (a, b2)), m, z + .02, w)
        for a, s in ((-28, -1), (29, 1)):
            for b in (-4, -1):
                strip(*q((a, b + 1), (a + s * 17, b - 4)), 2 * k, z + .03, 'shipD', .015, 0)
            part(q((a - 7, 5), (a - 5, -6), (a + 5, -6), (a + 7, 5)), 'shipL', z + .05, w)
        part(q((-50, 3), (-30, 5), (20, 5), (54, -1), (45, 24), (-42, 24)), 'ship', z + .07, w)
        part(q((-46, 13), (49, 12), (45, 24), (-42, 24)), 'shipD', z + .10, 0)
        for a in (-30, -20, -10, 24, 34):
            card(o(a, 9, 1.5), z + .11, 'dark', .01, 0)


def coast():
    """Teal hills on the left, the open sea on the right."""
    hill = lambda c, h, w, b: (lambda x: b - h * math.exp(-((x - c) / w) ** 2))
    card(slope(lambda x: min(hill(1100, 90, 260, 360)(x), hill(1420, 120, 200, 360)(x)), 60, 1540, 700), 0, 'hill1', amp=0)
    card(slope(lambda x: 404 + 3 * math.sin(x / 30), 700, 1540, 700), .06, 'sea1', amp=0)
    card(slope(lambda x: min(hill(470, 330, 420, 560)(x), 620), 60, 1000, 700), .12, 'teal1', amp=0)
    card(slope(lambda x: 588 - 14 * math.sin(x / 210), 60, 1540, 700), .20, 'hill4', amp=0)


def cards():
    """The board with the lesson. 340 x 160."""
    part(box(634, 24, 966, 152), 'kraft', 0, 1.8)
    slab(642, 32, 958, 144, .04, 'kraftD', .02, .3)
    for i, kind in enumerate(('tank', 'plane', 'tower')):
        x = 696 + i * 104
        part(box(x - 46, 34, x + 46, 142), 'paper', .07, 1.3)
        part(box(x - 11, 18, x + 11, 42), 'kraftL', .12, 1.2)
        little(kind, x, 92 if kind != 'tower' else 98, .92, .10)


def globe():
    """On a shelf, with books. Foot at 190."""
    x, y = 830, 84
    arc(x, y, 62, 70, 268, .0, 4, 'gold')
    part(box(x - 5, y + 58, x + 5, y + 80), 'gold', .02, 1.2)
    part(box(x - 26, y + 76, x + 26, y + 86), 'gold', .04, 1.2)
    part(oval(x, y, 53), 'sea3', .05)
    for q in ([(-34, -30), (-8, -40), (4, -24), (-12, -8), (-6, 10), (-20, 30), (-32, 8), (-40, -8)], [(14, -38), (34, -28), (44, -4), (30, 10), (16, -2), (20, -18)], [(8, 16), (26, 18), (22, 36), (8, 38)]):
        card(loop([(x + a, y + b) for a, b in q]), .09, 'cream', .02, 0)
    part(box(712, 170, 896, 182), 'kraftL', .06, 1.5)
    for i, (w, tall, m) in enumerate(((16, 74, 'red'), (13, 62, 'gold'), (17, 80, 'mech'), (13, 66, 'hill4'))):
        a = 716 + (0, 17, 31, 49)[i]
        part(box(a, 170 - tall, a + w, 170), m, .08, 1.3)
        for b in (10, tall - 14):
            strip((a + 2, 170 - tall + b), (a + w - 2, 170 - tall + b), 2, .115, 'cream', .01, 0)


def easel():
    """Frames: a tank, a plane, a ship. Foot at 206."""
    def one(i, dx):
        for a, b in (((776, 60), (736, 208)), ((824, 60), (864, 208)), ((800, 50), (800, 200))):
            strip(a, b, 11, 0, 'sepia', .03, .3)
            strip(a, b, 8.5, .03, 'kraftL', .03, .3)
        part(box(736, 40, 864, 156), 'paper', .07, 1.6)
        part(box(728, 156, 872, 167), 'kraft', .10, 1.4)
        part(box(786, 14, 814, 50), 'kraftL', .12, 1.4)
        little(('tank', 'plane', 'ship')[i], 800, 104, 1.12, .10)
        if i == 2:
            thread([(746 + a * 6, 134 + (3 if a % 2 else -1)) for a in range(19)], .24, 2.2, 'sea2')
    return frames(3, 160, one)


def target():
    for r, m in ((210, 'cream'), (202, 'red'), (152, 'cream'), (104, 'red'), (56, 'cream')):
        disc(800, 230, r, .04 * (210 - r) / 50, m, .03, 80)


def warship():
    little('ship', 800, 200, 4, 0)


def waves():
    """A row of breakers; two of these slide against each other."""
    r = random.Random(8)
    q, x = [], 560
    while x < 1040:
        for t in range(12):
            a = t / 11
            q.append((x + 80 * a, 60 - 36 * math.sin(math.pi * a) ** 1.4 + (10 if t in (0, 11) else 0)))
        x += 80
    card(q + [(1040, 140), (560, 140)], 0, 'sea2', .05, 0)
    for i in range(6):  # their curls
        x = 560 + i * 80
        spiral = [(x + 50 + (22 - k * .95) * math.cos(-2.6 + k * .40), 46 + (18 - k * .8) * math.sin(-2.6 + k * .40)) for k in range(17)]
        thread(spiral, .05, 3.6, 'cream')
    for i in range(9):
        a = 570 + i * 52 + r.uniform(-6, 6)
        thread([(a, 92 + 14 * (i % 2)), (a + 13, 86 + 14 * (i % 2)), (a + 27, 92 + 14 * (i % 2))], .05, 2, 'sea3')


def blast():
    for k, (r, m, n) in enumerate(((78, 'cream', 9), (68, 'orange', 9), (47, 'butterM', 8), (25, 'white', 7))):
        card(lobes(800, 90, r, r * .95, n, 20 + k, .26), .05 * k, m, amp=0)


def biscuit():
    part(lobes(800, 25, 20, 17, 12, 4, .10), 'butterD', 0, 1.4)
    for a, b in ((-8, -5), (4, -8), (9, 3), (-4, 6), (-12, 3), (1, 0)):
        disc(800 + a, 25 + b, 1.7, .05, 'kraftD', .01, 10)


# ------------------------------------------------------------------ page 6: the machine. Its parts are drawn where they stand on the page
def both(fn):
    for s in (-1, 1):
        fn(lambda a, b: (800 + s * a, b), s)


def crustplate(q, z, deep=13):
    """A piece of armour baked like a loaf: crumb below, crust on top."""
    low = [(x, y + deep) for x, y in q]
    part(loop(low, n=4), 'crumb', z, 1.8)
    part(loop(q, n=4), 'bake', z + .05, 1.2)
    cx, cy = sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q)
    card(loop([(cx + (x - cx) * .74, cy + (y - cy) * .66 - 2) for x, y in q], n=4), z + .09, 'crust', .02, 0)


def glowbars(q, n, z, w=7):
    """Lit slots across a four-sided field."""
    for i in range(n):
        t = (i + .5) / n
        at = lambda a, b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        strip(at(q[0], q[1]), at(q[3], q[2]), w + 3, z, 'sepia', .02, 0)
        strip(at(q[0], q[1]), at(q[3], q[2]), w, z + .02, 'hot', .02, 0)


def legs():
    part([(690, 430), (910, 430), (930, 500), (860, 540), (740, 540), (670, 500)], 'mechD', -.02)
    def one(f, s):
        q = lambda *p: [f(a, b) for a, b in p]
        thread(q((70, 520), (110, 566), (170, 580), (206, 552)), .02, 6, 'red')
        part(q((90, 450), (220, 452), (292, 520), (256, 584), (170, 566), (100, 512)), 'mech', .03, 1.8)
        part(q((214, 556), (302, 548), (312, 616), (206, 618)), 'iron', .02, 1.6)
        part(q((226, 560), (292, 554), (298, 604), (222, 606)), 'bone', .06, 1.4)
        part(q((160, 652), (176, 612), (226, 592), (306, 600), (350, 652)), 'mech', .08, 1.8)
        part(q((184, 622), (228, 603), (296, 610), (318, 632), (180, 634)), 'bone', .13, 1.3)
        glowbars(q((200, 640), (314, 640), (318, 648), (196, 648)), 3, .14, 12)
        crustplate(q((132, 436), (216, 424), (290, 470), (318, 528), (262, 520), (190, 488), (136, 480)), .12)
        for x, y, r in ((246, 570, 17), (120, 500, 14)):
            part(oval(*f(x, y), r), 'gold', .22, 1.6, .05)
            disc(*f(x, y), r * .5, .26, 'brass', .03, 20)
    both(one)


HATCH = [(-112, 316), (-96, 300), (96, 300), (112, 316), (112, 446), (96, 462), (-96, 462), (-112, 446)]


def cabin():
    slab(680, 292, 920, 470, 0, 'cabin', .04, 0)
    slab(700, 306, 900, 456, .03, 'brownD', .02, 0)
    for s in (-1, 1):
        for i in range(3):
            strip((800 + s * 92, 322 + i * 34), (800 + s * 70, 330 + i * 34), 9, .06, 'hot', .02, .3)
        thread([(800 + s * 100, 452), (800 + s * 84, 430), (800 + s * 92, 404)], .08, 4.5, 'red')
    slab(690, 444, 910, 466, .10, 'mech', .04, 0)


def hull():
    at = lambda q: [(800 + a, b) for a, b in q]
    out = [(-236, 316), (-176, 246), (176, 246), (236, 316), (250, 400), (206, 484), (112, 532), (-112, 532), (-206, 484), (-250, 400)]
    card([wider(at(out), 1.8), at(HATCH)], 0, 'sepia', .05, 0)
    card([at(out), at(HATCH)], .02, 'bone', .06, .6)
    rim = wider(at(HATCH), 13) if P.area(at(HATCH)) else at(HATCH)
    card([wider(rim, 1.3), at(HATCH)], .07, 'sepia', .02, 0)
    card([rim, at(HATCH)], .09, 'mech', .03, 0)
    def one(f, s):
        q = lambda *p: [f(a, b) for a, b in p]
        part(q((228, 322), (182, 268), (140, 268), (140, 470), (196, 470), (238, 398)), 'mech', .09, 1.4)
        glowbars(q((156, 296), (156, 356), (206, 366), (182, 296)), 3, .13, 9)
        part(q((150, 398), (222, 392), (190, 456), (150, 456)), 'boneD', .13, 1.1)
        for x, y in ((132, 284), (132, 478), (218, 330), (170, 440)):
            part(oval(*f(x, y), 6.5), 'gold', .16, 1.1, .03)
    both(one)
    part(at([(-104, 484), (104, 484), (88, 520), (-88, 520)]), 'mech', .09, 1.4)
    glowbars(at([(-60, 494), (60, 494), (54, 512), (-54, 512)]), 5, .13, 12)


def dome():
    """The shell behind: iron, and the upper row of bread."""
    part([(800 - 262 * math.cos(math.radians(a)), 318 - 170 * math.sin(math.radians(a))) for a in range(0, 181, 9)] + [(1050, 350), (550, 350)], 'mechD', 0, 1.8)
    for s in (-1, 1):
        crustplate([(800 + s * a, b) for a, b in ((8, 158), (12, 124), (70, 116), (136, 132), (164, 164), (90, 166))], .04)
    for s in (-1, 1):
        crustplate([(800 + s * a, b) for a, b in ((96, 204), (112, 158), (176, 152), (232, 196), (256, 248), (190, 232), (130, 222))], .10)


def plates():
    """The lower row of bread, and the shoulders."""
    crustplate([(700, 218), (712, 172), (760, 154), (840, 154), (888, 172), (900, 218), (848, 206), (752, 206)], .04)
    for s in (-1, 1):
        crustplate([(800 + s * a, b) for a, b in ((160, 274), (178, 236), (240, 228), (300, 268), (326, 330), (270, 318), (214, 300))], .08)
        part(oval(800 + s * 176, 262, 11), 'gold', .22, 1.4, .04)


def cannon():
    """The barrel points up to the left from its joint at (610, 356)."""
    at, turn = (610, 356), 14
    A = lambda q: about([(610 - a, 356 + b) for a, b in q], at, turn)
    B = lambda a, b, a2, b2: A([(a, b), (a2, b), (a2, b2), (a, b2)])
    thread(A([(-10, 44), (60, 70), (130, 44)]), -.06, 7, 'red')
    part(B(20, -24, 400, 30), 'iron', 0, 1.8)
    part(A([(-30, -44), (120, -48), (150, -34), (150, 40), (110, 58), (-20, 50)]), 'mech', .05, 1.8)
    part(A([(0, -36), (110, -38), (126, -26), (100, 0), (10, 4)]), 'bone', .10, 1.4)
    crustplate(A([(40, -62), (150, -66), (190, -34), (150, -38), (60, -34)]), .13, 10)
    part(B(160, -34, 214, 40), 'bone', .06, 1.6)
    glowbars(A([(226, -14), (330, -14), (330, 20), (226, 20)]), 4, .06, 13)
    part(B(342, -36, 372, 42), 'mech', .06, 1.6)
    part(B(372, -44, 432, 50), 'bone', .08, 1.8)
    c = A([(432, 3)])[0]
    for rx, ry, m, z in ((24, 49, 'boneD', .12), (17, 38, 'mechD', .15), (12, 28, 'hot', .18), (7, 17, 'litW', .20)):
        part(oval(*c, rx, ry, 40, turn), m, z, 1.6 if z < .16 else 0)
    part(A([(96, -76), (104, -112), (178, -112), (186, -76)]), 'mech', .02, 1.6)
    for a in (124, 158):
        part(oval(*A([(a, -94)])[0], 11), 'hot', .06, 1.6)
    part(oval(610, 356, 30), 'gold', .16, 1.8, .06)
    disc(610, 356, 15, .21, 'brass', .04, 28)


def guard():
    """The shield on the other arm."""
    part([(990, 330), (1070, 322), (1090, 372), (1000, 388)], 'iron', 0, 1.6)
    part(oval(1000, 356, 28), 'gold', .04, 1.8, .05)
    q = [(1052, 214), (1118, 196), (1204, 244), (1242, 330), (1246, 470), (1196, 594), (1136, 566), (1090, 470), (1054, 350)]
    part(q, 'bone', .08, 2)
    part([(1078, 240), (1118, 226), (1186, 264), (1216, 336), (1220, 462), (1184, 556), (1150, 540), (1112, 458), (1080, 346)], 'mech', .13, 1.4)
    for i in range(4):
        a, b = (1106 + i * 5, 356 + i * 42), (1206, 318 + i * 42)
        strip(a, b, 19, .17, 'sepia', .02, 0)
        strip(a, b, 16, .19, 'orange', .02, .3)
    part([(1092, 252), (1122, 240), (1170, 268), (1180, 300), (1104, 318)], 'boneD', .18, 1.3)
    for x, y in ((1068, 226), (1190, 250), (1230, 340), (1232, 466), (1190, 574), (1068, 344), (1102, 466)):
        part(oval(x, y, 7), 'gold', .20, 1.1, .03)


def door():
    """The left one, hung on the right side of the picture's middle."""
    part([(744, 4), (846, 4), (856, 14), (856, 160), (846, 170), (760, 170), (744, 154)], 'bone', 0, 1.8, .05)
    part([(754, 14), (838, 14), (846, 22), (846, 152), (838, 160), (766, 160), (754, 148)], 'mech', .05, 1.2)
    for i in range(5):
        strip((776, 48 + i * 16), (826, 48 + i * 16), 7, .09, 'sepia', .015, 0)
        strip((777, 47 + i * 16), (825, 47 + i * 16), 2.4, .11, 'teal3', .01, 0)
    for y in (30, 142):
        part(box(738, y - 12, 758, y + 12), 'gold', .10, 1.2, .04)
        part(oval(836, y, 5), 'gold', .10, 1, .03)


def flag():
    def one(i, dx):
        strip((784, 92), (792, 6), 4, 0, 'brown', .03, 0)
        part([(793, 8), (838, 20), (798, 40)], ('red', 'butter', 'teal2')[i], .03, 1.4)
    return frames(3, 80, one)


def plane():
    little('plane', 796, 40, 1.25, .04)
    part(box(785, 52, 806, 92), 'kraftL', 0, 1.3)
    pin(795, 82, .03, 5)


def bunt():
    P.bunting((604, 14), (996, 22), 17, 0, ['red', 'butter', 'teal2', 'cream'], 13, 17)


# ------------------------------------------------------------------ page 7: what was left
def ash():
    slab(60, 40, 1540, 700, 0, 'ash0', amp=0)
    crescent(1010, 172, 48, .05)
    r = random.Random(9)
    for x, y, w, m in ((420, 176, 130, 'ash2'), (800, 214, 104, 'ash2'), (1200, 190, 140, 'ash2'), (610, 140, 60, 'ash1')):
        cloud(x, y, w, .08, m)
    for i in range(18):
        x, y = r.uniform(240, 1360), r.uniform(120, 330)
        star(x, y, r.uniform(2.5, 4.5), .04, 'ash4')
    for x, w, tall in ((250, 44, 120), (330, 60, 80), (440, 40, 140), (560, 70, 74), (700, 44, 110), (880, 60, 90), (990, 40, 128), (1080, 66, 70), (1190, 46, 116), (1290, 54, 150)):
        top = 420 - tall
        q = [(x, 460), (x, top + r.uniform(0, 26))] + [(x + w * k / 5, top + r.uniform(-14, 26)) for k in range(1, 5)] + [(x + w, top + r.uniform(10, 40)), (x + w, 460)]
        cuts = [q] + [box(x + w * a, top + b, x + w * a + 9, top + b + 15) for a in (.2, .6) for b in (44, 72) if b + 24 < tall]
        card(cuts, .11, 'ash1', .04, .6)


def rubble():
    """Hills of torn paper: each has a pale ragged edge."""
    r = random.Random(17)
    for z, y, high, m in ((0, 400, 34, 'ash2'), (.12, 462, 30, 'ash3'), (.24, 530, 26, 'ash4')):
        ph = r.uniform(0, 6)
        edge = [(60 + i * 12, y - high * math.sin(i / 11 + ph) - high * .5 * math.sin(i / 5 + ph * 2) + r.uniform(-4, 4)) for i in range(124)]
        card([(x, yy - r.uniform(3, 7)) for x, yy in edge] + [(1548, 700), (60, 700)], z, 'kraftL' if z else 'greyD', .03, 0)
        card(edge + [(1548, 700), (60, 700)], z + .03, m, .04, 0)
    for x, y, s in ((300, 560, 1), (520, 590, .8), (1110, 585, .9), (1310, 560, 1.1), (900, 600, .6)):  # broken boards
        for k in range(3):
            a = r.uniform(-60, 60)
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            part([(x + k * 20 - 26 * s * c, y - 26 * s * d), (x + k * 20 + 26 * s * c, y + 26 * s * d), (x + k * 20 + 26 * s * c - 8 * d, y + 26 * s * d + 8 * c), (x + k * 20 - 26 * s * c - 8 * d, y - 26 * s * d + 8 * c)], 'greyD' if k % 2 else 'stoneD', .32 + k * .03, 1.2)


def cap():
    q = lambda *p: loop([(800 + a, 60 + b) for a, b in p])
    part(q((-58, 14), (-52, -14), (-18, -32), (24, -30), (54, -10), (50, 14), (10, 24), (-34, 24)), 'brown', 0)
    part(q((-14, 10), (22, 2), (58, 8), (68, 22), (36, 32), (0, 26)), 'brownD', .05)
    thread([(800 - 30, 60 + 16), (800 - 26, 60 - 12), (800 - 2, 60 - 29)], .04, 1.2, 'brownD')
    thread([(800 + 10, 60 + 8), (800 + 12, 60 - 14), (800 + 4, 60 - 29)], .04, 1.2, 'brownD')
    kit.ball(P.X(804), P.Y(30), .05, (.05, .05, .03), 'brass')


def scarf():
    q = lambda *p: loop([(800 + a, 60 + b) for a, b in p])
    part(q((-62, 22), (-44, -8), (-14, -22), (16, -28), (42, -10), (60, 20), (26, 26), (0, 16), (-30, 30)), 'spots', 0)
    part(q((-8, 4), (14, -10), (30, 2), (20, 18), (0, 18)), 'spots', .05)
    part([(812, 66), (846, 72), (836, 92), (816, 78)], 'spots', .08)
    part([(802, 70), (786, 92), (774, 82), (796, 66)], 'spots', .08)


# ------------------------------------------------------------------ name: what draws it, what is cut out, shadow, line round it, margin of cream card
TWO = lambda fn, w: frames(2, w, lambda i, dx: fn(bool(i), dx))
LAYERS = {
    'wall': (wall, (-40, -30, 1640, 830), 0, 0, 0), 'drape-l': (lambda: drape(-1), (-40, -30, 260, 830), 20, 1, 0), 'drape-r': (lambda: drape(1), (1340, -30, 1640, 830), 20, 1, 0),
    'cover': (cover, (80, 50, 1520, 690), 14, 1, 0), 'page': (page, (100, 60, 1500, 690), 12, 0, 0), 'ground': (ground, (110, 560, 1490, 730), 10, 1, 0), 'lip': (lip, (130, 690, 1470, 820), 12, 1, 0),
    'front': (front, (790, 50, 1530, 820), 12, 1, 0),
    'land': (land, (80, 180, 1520, 680), 10, 0, 0), 'clouds': (clouds, (80, 60, 1520, 680), 12, 0, 0),
    'dusk': (dusk, (80, 60, 1520, 680), 8, 0, 0), 'bushes': (bushes, (80, 360, 1520, 680), 10, 0, 0),
    'white': (frames(6, 340, lambda i, dx: toast(dx, False, **WHITE[i])), (604, 310, 604 + 340 * 6, 630), 10, 1, 8), 'gold': (frames(6, 340, lambda i, dx: toast(dx, True, **GOLD[i])), (604, 310, 604 + 340 * 6, 630), 10, 1, 8),
    'slice': (crumbslice, (680, 330, 925, 575), 7, 1, 5), 'knife': (knife, (760, -300, 840, 370), 9, 1, 0), 'bulb': (bulb(), (780, 0, 860, 40), 2, 0, 0), 'butter': (butter(), (745, 10, 745 + 330, 130), 5, 0, 0), 'socket': (socket, (770, 20, 830, 80), 4, 0, 0), 'plug': (plug, (750, 10, 850, 70), 7, 0, 0),
    **{('w' if c else 'v') + str(i): (*((lambda f, b: turned(f, b) if i > 2 else (f, b))((lambda i, c: lambda: person(i, 'cheer' if c else 'plate'))(i, c), (700, 0, 900, 270) if c else (720, 0, 920, 270))), 9, 1, 6) for i in range(6) for c in (False, True)},
    'dish': (dish, (750, 0, 850, 50), 6, 1, 4),
    'home0': (cottage(1.12, 3), (650, 0, 960, 280), 9, 1, 0), 'home1': (cottage(.78, 5, False, True), (650, 60, 920, 280), 9, 1, 0), 'home2': (*turned(cottage(.80, 8, False, True), (650, 60, 920, 280)), 9, 1, 0), 'home3': (*turned(cottage(1.16, 11), (640, -20, 960, 280)), 9, 1, 0),
    'field0': (field(2), (690, 10, 910, 226), 7, 1, 0), 'field1': (field(7), (690, 10, 910, 226), 7, 1, 0),
    'bottle': (TWO(tower_bottle, 130), (735, 30, 995, 310), 8, 1, 0), 'can': (TWO(tower_can, 130), (735, 60, 995, 270), 8, 1, 0), 'shaker': (TWO(tower_shaker, 110), (745, 70, 965, 270), 8, 1, 0),
    'clock': (TWO(tower_clock, 130), (765, 20, 1025, 310), 8, 1, 0), 'grater': (TWO(tower_grater, 150), (725, 40, 1025, 310), 8, 1, 0), **{'houses%d' % k: (TWO((lambda k: lambda on, dx: houses(on, dx, k))(k), 230), (690, 0, 1150, 140), 8, 1, 0) for k in (0, 1)},
    'tram': (TWO(tram, 200), (700, 0, 1100, 140), 7, 1, 0), 'bridge': (bridge, (550, 8, 1026, 140), 8, 1, 0), 'wheel': (wheel(), (690, 340, 1130, 560), 6, 0, 0), 'gondola': (TWO(gondola, 50), (775, 0, 875, 56), 4, 0, 0), 'stand': (stand, (710, 0, 890, 184), 7, 1, 0),
    'lamp': (TWO(lamp, 70), (765, 0, 905, 226), 5, 0, 0), 'clamp': (clamp, (776, 0, 824, 40), 5, 0, 0),
    'dial': (dial, (540, 40, 1060, 560), 6, 0, 0), 'ring': (ring, (480, 20, 1120, 600), 9, 1, 0), 'bank': (bank, (80, 320, 1520, 680), 10, 0, 0), 'town': (town, (660, 20, 950, 294), 9, 1, 0),
    'doze': (frames(2, 340, lambda i, dx: toast(dx, False, **DOZE[i])), (604, 310, 604 + 340 * 2, 630), 10, 1, 8), 'stitch': (stitch, (680, 330, 925, 575), 0, 0, 0), 'zed': (zed, (766, 0, 840, 70), 6, 1, 4),
    'cell': (TWO(cell, 112), (744, 0, 968, 116), 0, 0, 0), 'pets': (pets(), (740, 0, 740 + 720, 104), 5, 1, 3.5), 'skyline': (skyline, (320, 0, 1280, 180), 7, 1, 3), 'ladder': (ladder, (740, 0, 860, 280), 7, 1, 0),
    **{'clerk%d' % i: ((lambda i: lambda: person((2, 1)[i], 'board'))(i), (720, 0, 920, 270), 9, 1, 6) for i in (0, 1)},
    'munch': (frames(1, 340, lambda i, dx: toast(dx, True, mouth='grin', nod=-4, by=(0, -3))), (604, 310, 944, 630), 10, 1, 8),
    'wise': (frames(6, 340, lambda i, dx: toast(dx, True, **WISE[i])), (604, 310, 604 + 340 * 6, 630), 10, 1, 8), 'prof': (frames(2, 200, lambda i, dx: person(6, ('rest', 'give')[i])), (720, 0, 720 + 400, 270), 9, 1, 6),
    'coast': (coast, (80, 200, 1520, 680), 10, 0, 0), 'cards': (cards, (620, 0, 980, 170), 9, 1, 0), 'globe': (globe, (700, 0, 910, 200), 8, 1, 0), 'easel': (easel(), (720, 0, 720 + 480, 220), 8, 1, 0),
    'target': (target, (580, 10, 1020, 450), 9, 1, 0), 'warship': (warship, (580, 20, 1036, 316), 9, 1, 6), 'waves': (waves, (560, 10, 1040, 140), 8, 0, 0), 'blast': (blast, (700, -10, 900, 190), 7, 1, 0), 'biscuit': (biscuit, (770, 0, 830, 52), 5, 1, 3),
    'legs': (legs, (430, 400, 1170, 670), 10, 1, 7), 'cabin': (cabin, (676, 288, 924, 474), 0, 0, 0), 'hull': (hull, (530, 230, 1070, 550), 10, 1, 7), 'dome': (dome, (520, 96, 1080, 366), 10, 1, 7), 'plates': (plates, (450, 136, 1150, 366), 10, 1, 7),
    'cannon': (cannon, (140, 100, 670, 450), 10, 1, 7), 'guard': (guard, (950, 176, 1270, 616), 10, 1, 7), 'door': (door, (732, -4, 868, 180), 6, 1, 0), 'flag': (flag(), (770, 0, 770 + 240, 100), 5, 1, 4), 'plane': (plane, (730, 0, 860, 100), 7, 1, 5), 'bunt': (bunt, (590, 0, 1010, 90), 5, 0, 0),
    'ash': (ash, (80, 60, 1520, 680), 8, 0, 0), 'rubble': (rubble, (80, 340, 1520, 680), 10, 0, 0), 'cap': (cap, (724, 14, 880, 102), 8, 1, 5), 'scarf': (scarf, (724, 14, 876, 106), 8, 1, 5),
    'battery': (label('Battery', 286, 50, 'red', 'redD'), (640, 0, 960, 110), 8, 1, 0), 'brains': (label('Brains', 274, 52, 'teal2', 'teal0'), (645, 0, 955, 110), 8, 1, 0), 'pilot': (label('Pilot', 262, 54, 'cream', 'creamD', 'red'), (650, 0, 950, 110), 8, 1, 0),
    'board': (board, (610, 0, 990, 110), 11, 1, 0), 'slip': (slip, (660, 0, 940, 110), 8, 1, 0), 'spark': (spark, (730, 0, 870, 80), 4, 1, 0),
}
SOFT = {'wall': .5, 'land': .8, 'clouds': .62, 'dusk': .7, 'bushes': .8, 'cover': .7, 'bank': .8, 'coast': .75, 'ash': .7, 'rubble': .8}  # pictures that lie at the back can be smaller


# ------------------------------------------------------------------ pictures
def spread(a, r):
    """The shape a, wider by r pixels all round."""
    r = max(1, round(r))
    ring = [(round(q * math.sin(t)), round(q * math.cos(t))) for q in (r, r * .55) for t in (math.tau * i / 24 for i in range(24))]
    return np.max([a] + [pixel._near(a, dy, dx) for dy, dx in set(ring)], 0)


def on_card(im, m):
    """A printed picture cut out of cream card with a margin, and the cut edge of that card."""
    f = P.blur(spread((im[..., 3] > .5).astype(np.float32), m), max(1, round(m * .22)))
    f = np.clip((f - .5) * 4 + .5, 0, 1)
    r = np.random.default_rng(5).random(f.shape).astype(np.float32)
    grain = 1 + .5 * (P.blur(r, 1) - .5) + .25 * (P.blur(r, 5) - .5) * 5
    im = P.under(im, P.blur(im[..., 3], max(1, round(m * .12))) * .28, (.25, .18, .10))
    c = np.array((.955, .915, .80))[None, None] * grain[..., None]
    a = im[..., 3:4]
    im = np.dstack((im[..., :3] * a + c * (1 - a), np.maximum(im[..., 3], f)))
    im[..., 3] = np.where(im[..., 3] > f, np.minimum(im[..., 3], f), f)
    return P.under(im, P.shifted(f, max(1, round(m * .20)), max(1, round(m * .32))), (.55, .47, .32))


if __name__ == '__main__':
    only = P.opt('--only')
    names = [n for n in LAYERS if not only or any(n == o or (o.endswith('*') and n.startswith(o[:-1])) for o in only.split(','))]
    shoot, turn = pixel.shoot, iter(names)

    def shoot_on_card(path, w, h, kind):
        """make() takes one picture of each sheet, in this order; its shadow and ink line go round the margin."""
        im, (_, (x0, _, x1, _), _, _, margin) = shoot(path, w, h, kind), LAYERS[next(turn)]
        return on_card(im, margin * w / (x1 - x0)) if margin else im

    pixel.shoot = shoot_on_card
    P.SOFT.update(SOFT)
    P.make({n: LAYERS[n][:4] for n in names}, P.opt('--out', os.path.join(P.ROOT, 'assets', 'book')), names, float(P.opt('--scale', 2)), int(P.opt('--samples', 64)))
