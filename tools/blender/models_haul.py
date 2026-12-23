"""The Ration Hare's gear: salvage, swaps, trussing cord, field rations and two racks to carry them."""
from parts import *
from kit import _emit, _skin
from models_critters import feather
from models_ember import hazard
from models_racks import corners, rails, tray
from models_shop import patch, tuning
from models_smithy import basket, family


# ------------------------------------------------------------------ shared
def rope(pts, r, mats=('twine', 'twine', 'twineR'), pitch=5., closed=False, steps=8):
    """Laid rope: strands wound round each other. pitch: length of one turn, in radii."""
    p = path(list(pts) + ([pts[0]] if closed else []), steps) if len(pts) > 2 else [Vector(q if len(q) == 3 else (*q, 0)) for q in pts]
    p = spaced(p, r * pitch / 14)
    n, k = len(p), len(mats)
    turns = max(1, round((n / 14)) if closed else n / 14)
    for j, m in enumerate(mats):
        out = []
        for i, v in enumerate(p):
            t = (p[min(i + 1, n - 1)] - p[max(i - 1, 0)]).normalized()
            side = Vector((-t.y, t.x, 0)).normalized()
            up = t.cross(side)
            a = math.tau * (turns * i / max(1, n - 1) + j / k)
            out.append(v + (side * math.cos(a) + up * math.sin(a)) * r * .5)
        tube(out, r * .58, m, smooth=False)


def tile(x, y, z, w, h, rot=0, holes=(3, 3), d=.07, m='cookie'):
    """A square of hardtack: a scored edge and rows of docking holes."""
    with at(x, y, z, rot=rot):
        poly(rr(w, h, min(w, h) * .12), 0, d, m, bevel=d * .3)
        with merged():
            for i in range(holes[0]):
                for j in range(holes[1]):
                    cyl(w * .72 * ((i + .5) / holes[0] - .5), h * .72 * ((j + .5) / holes[1] - .5), d * .5, min(w, h) * .04, .012, 'crustD', bevel=0, seg=12)
        with merged():
            for s in (-1, 1):
                for i in range(5):
                    box(w * .9 * ((i + .5) / 5 - .5), s * h * .47, d * .3, .012, h * .05, d * .5, 'crust', bevel=0)


def frill(root, tip, w, z=.2, m='kale', rib='rib', wave=.07, freq=5, dome=.1, curl=0, seed=0, lobes=0, veins=5):
    """One big leaf from root to tip, ruffled along its margin. curl: how far the tip bends sideways."""
    a, b = Vector((*root, 0)), Vector((*tip, 0))
    d = b - a
    L = d.length
    d.normalize()
    s = Vector((d.y, -d.x, 0))
    nu, nv, ph = 46, 18, seed * 1.7
    bm = bmesh.new()

    def place(u, v):
        half = w * math.sin(math.pi * min(1, .06 + u * .97) ** .72) ** .8 * (1 + (.1 * math.sin(u * lobes * math.tau + ph) if lobes else 0))
        edge = abs(v) ** 2.4
        ru = math.sin(u * freq * math.tau + ph + (1.3 if v > 0 else 0))
        q = a + d * (L * u) + s * (v * half * (1 + edge * .1 * ru) + curl * u * u * L)
        q.z = z + dome * math.sin(math.pi * min(1, u * 1.05)) * (1 - .55 * v * v) + edge * wave * ru + .015 * math.cos(v * 9) * (1 - u) - .02 * u
        return q
    g = [[bm.verts.new(place(i / nu, -1 + 2 * j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for A, B in zip(g, g[1:]):
        for j in range(nv):
            bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    ob = _emit(bm, m, Matrix.Identity(4), name='leaf', sharp=180)
    k = ob.modifiers.new('thick', 'SOLIDIFY')
    k.thickness, k.offset = .022, -1
    lift = Vector((0, 0, .012))
    tube([place(u, 0) + lift for u in (.0, .15, .35, .6, .8, .97)], w * .13, rib, r_end=.008)
    for i in range(1, veins + 1):
        u = .08 + .76 * i / (veins + 1)
        for v in (-1, 1):
            tube([place(u, 0) + lift, place(u + .07, v * .4) + lift, place(min(.99, u + .13), v * .78) + lift], w * .038, rib, r_end=.004)


def buckle(x, y, z, w=.16, rot=0, m='brass'):
    with at(x, y, z, rot=rot):
        tube([(-w / 2, -w * .4, 0), (w / 2, -w * .4, 0), (w / 2, w * .4, 0), (-w / 2, w * .4, 0)], w * .1, m, closed=True, smooth=False)
        tube([(0, -w * .4, .01), (0, w * .42, .02)], w * .07, m, smooth=False)


def strap(pts, z, w, m='leather', thread='pButter'):
    """A stitched strap lying on something."""
    p = [Vector((*q, z)) if len(q) == 2 else Vector(q) for q in pts]
    tube(p, w / 2, m, flat=.3, smooth=len(p) > 2)
    for s in (-1, 1):
        line = []
        for i, v in enumerate(p):
            t = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
            line.append(v + Vector((-t.y, t.x, 0)) * s * w * .34 + Vector((0, 0, w * .1)))
        stitches(line, 0, thread, .055, .008)


def coin(x, y, z, r=.1, m='brass', rot=0, rx=0, ry=0):
    with at(x, y, z, rot=rot, rx=rx, ry=ry):
        cyl(0, 0, 0, r, r * .3, m, bevel=r * .08, seg=32)
        tor(0, 0, r * .15, r * .84, r * .08, m)
        poly(star_pts(r * .5, r * .22), r * .17, r * .08, 'copper' if m == 'brass' else 'gun', bevel=0)


def tag(x, y, z, rot=0, m='pCream', s=1, mark=None):
    """A swing ticket on a loop of thread."""
    with at(x, y, z, rot=rot, s=s):
        poly([(-.1, -.15), (.1, -.15), (.1, .09), (.05, .15), (-.05, .15), (-.1, .09)], 0, .022, m, bevel=.006)
        tor(0, .1, .012, .022, .007, 'brass')
        tube([(0, .1, .02), (.03, .2, .03), (-.02, .27, .01)], .008, 'twine')
        if mark:
            mark()


# ------------------------------------------------------------------ racks
@item('goodwill')
def _():
    tray(3, 2, 'feltD', 'leatherD', stud='brass')
    quilt = ('liningN', 'liningO', 'liningR', 'liningO', 'liningT', 'liningN')
    for k, m in enumerate(quilt):  # every slot lined with whatever was at hand
        with at(-1 + k % 3, .5 - k // 3, .046):
            poly(rr(.78, .78, .06), 0, .02, m, bevel=.008)
            stitches(rr(.7, .7, .05, 3) + [rr(.7, .7, .05, 3)[0]], .012, 'cloth', .075, .009)
    # a hem of old canvas, laced with cord
    for s in (-1, 1):
        tube([(-1.44, s * .93, .15), (1.44, s * .93, .15)], .062, 'suede', smooth=False), tube([(s * 1.43, -.93, .15), (s * 1.43, .93, .15)], .062, 'suede', smooth=False)
    with merged():
        for i in range(20):
            x = -1.27 + i * 2.54 / 19
            for s in (-1, 1):
                tube([(x - .035, s * .93 - .064, .14), (x, s * .93, .222), (x + .035, s * .93 + .064, .14)], .016, 'twine')
        for i in range(12):
            y = -.76 + i * 1.52 / 11
            for s in (-1, 1):
                tube([(s * 1.43 - .064, y - .035, .14), (s * 1.43, y, .222), (s * 1.43 + .064, y + .035, .14)], .016, 'twine')
    for i, (sx, sy, m, b) in enumerate(((-1, 1, 'feltR', 'brass'), (1, 1, 'feltT', 'pepper'), (-1, -1, 'feltN', 'butter'), (1, -1, 'leather', 'teal'))):  # mended corners, no two buttons alike
        with at(sx * 1.36, sy * .86, .2, s=(sx, sy, 1)):
            q = [(-.24, -.02), (-.04, -.26), (.09, -.25), (.095, .08), (.08, .095), (-.24, .09)]
            poly(soft(q, 3), 0, .05, m, bevel=.014)
            stitches([(x * .82, y * .82) for x, y in q + q[:1]], .03, 'twine', .05, .008)
            cyl(.005, .0, .045, .062, .03, b, bevel=.01, seg=28)
            for a in (45, 225, 135, 315):
                cyl(.005 + .02 * math.cos(math.radians(a)), .02 * math.sin(math.radians(a)), .063, .009, .006, 'ink', bevel=0, seg=10)
    # a heart on the flap, and two price tickets
    poly(rr(.44, .15, .05), .225, .03, 'leather', y=.925, bevel=.01)
    poly(soft([(0, -.055), (.062, .012), (.04, .055), (0, .032), (-.04, .055), (-.062, .012)], 4), .25, .04, 'pepper', y=.925, bevel=.014)
    for x, y, r in ((.78, .95, 84), (-.74, -.95, -96)):
        with at(x, y, .25, rot=r, s=.62):
            poly([(-.09, -.17), (.09, -.17), (.09, .1), (.045, .16), (-.045, .16), (-.09, .1)], 0, .025, 'pButter', bevel=.006), tor(0, .11, .014, .022, .008, 'brass')
            text(0, -.04, .018, '1', .17, 'jam', rot=-90 if r > 0 else 90)


@item('repaircase')
def _():
    tray(3, 2, 'dark', 'ink', stud='chrome')
    rails(3, 2, 'drab', .13, .1, .24, .065, .035)
    for s in (-1, 1):  # a rubber seal inside, a rolled lip outside
        tube([(-1.34, s * .845, .2), (1.34, s * .845, .2)], .02, 'rubber', smooth=False), tube([(s * 1.345, -.84, .2), (s * 1.345, .84, .2)], .02, 'rubber', smooth=False)
        box(s * 1.435, 0, .225, .1, .5, .03, 'sand', bevel=.01)  # carrying handles
        tube([(s * 1.4, -.2, .22), (s * 1.44, -.2, .285), (s * 1.44, .2, .285), (s * 1.4, .2, .22)], .026, 'rubber', smooth=False)
        rivets([(s * 1.435, -.23), (s * 1.435, .23)], .245, .018, 'chrome')
    # a folding rule let into the top rail
    box(0, .935, .222, 1.5, .085, .03, 'butter', bevel=.006)
    with merged():
        for i in range(31):
            box(-.72 + i * .048, .962 - (.012 if i % 5 == 0 else 0), .24, .008, .03 if i % 5 else .055, .008, 'ink', bevel=0)
    for x in (-.5, 0, .5):
        cyl(x, .92, .242, .02, .012, 'brass', bevel=.004, seg=16)
    # latches below, with a spanner between them
    for s in (-1, 1):
        with at(s * .8, -.935, .22):
            box(0, 0, 0, .3, .115, .05, 'gun', bevel=.014), box(0, -.005, .035, .16, .075, .035, 'chrome', bevel=.012), cyl(-.1, 0, .035, .02, .02, 'brass', bevel=.004, seg=16), cyl(.1, 0, .035, .02, .02, 'brass', bevel=.004, seg=16)
    with at(0, -.935, .245, rot=90):
        poly([(-.018, -.24), (.018, -.24), (.018, .24), (-.018, .24)], 0, .035, 'steel', bevel=.008)
        for s in (-1, 1):
            tor(0, s * .27, 0, .03, .017, 'steel')
    for s in (-1, 1):  # clips
        box(s * .16, -.935, .25, .04, .11, .05, 'red', bevel=.012)
    hazard(1.05, .935, .236, .34, .08, 5), hazard(-1.05, .935, .236, .34, .08, 5)
    corners(3, 2, 'sand', .34, .24, 'chrome')
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(sx * 1.4, sy * .9, .275, .055, .05, 'rubber', bevel=.018, seg=24)


# ------------------------------------------------------------------ cord
@item('cord')
def _():
    # a hank of butcher's twine, tied round the waist, and the needle that goes with it
    rnd = random.Random(4)
    for k in range(9):
        w, h, t = .19 + .021 * k, .4 - .006 * (k % 3), .1 + .024 * (4 - abs(k - 4)) + .02 * (k % 2)
        pts = [((w + rnd.uniform(-.012, .012)) * math.cos(a) * (1 - .55 * math.exp(-(math.sin(a) * 2.6) ** 2)), h * math.sin(a), t) for a in (math.tau * i / 28 for i in range(28))]
        rope(pts, .027, ('twine', 'twine', 'twineR' if k % 2 else 'twine'), 5, True, 2)
    for i in range(6):
        y = -.1 + i * .04
        rope([(-.2, y - .015, .12), (-.12, y, .25), (0, y + .004, .275), (.12, y + .01, .25), (.2, y + .025, .12)], .026, ('twineR', 'twineR', 'twine'), 5)
    tube([(.06, .08, .28), (.2, .2, .31), (.33, .16, .3), (.38, .02, .26)], .02, 'twine', r_end=.017)
    with at(.08, -.02, .34, rot=-34):  # needle
        tube([(0, -.43, 0), (0, .28, 0)], .021, 'chrome', smooth=False), cone(0, -.44, 0, .021, .09, 'chrome', rot=180, seg=16)
        tor(0, .33, 0, .042, .016, 'chrome', squash=1)
    tube([(.38, .02, .26), (.38, .16, .32), (.27, .25, .345), (.2, .27, .35)], .015, 'twineR')
    shine(-.1, .08, .3, .02, .01)


@item('braidcord')
def _():
    # three strands, plaited: over one, under one
    n = 60
    for j, mats in enumerate((('twine', 'twine', 'twine'), ('pepper', 'twineR', 'twineR'), ('olive', 'straw', 'olive'))):
        pts = []
        for i in range(n + 1):
            t = i / n
            a = math.tau * (2.5 * t + j / 3)
            k = .55 + .45 * math.sin(math.pi * t) ** .5
            pts.append((-.62 + 1.24 * t, .26 * k * math.sin(a), .24 + .1 * math.sin(2 * a)))
        rope(pts, .118, mats, 5.4, steps=2)
    for s in (-1, 1):
        with at(s * .7, 0, .24, rot=90 * s):  # cast sleeves with a swivel hook at one end and an eye at the other
            lathe([(.13, .16), (.2, .13), (.215, .02), (.19, -.06), (.1, -.1)], 'drab', axis='y')
            for y in (.1, .02):
                tor(0, y, 0, .212, .022, 'brass', axis='y')
            bolts([(-.08, .06), (.08, .06)], .19, .03, 'chrome')
            cyl(0, -.12, 0, .055, .08, 'steel', axis='y', bevel=.012)
    tor(.87, 0, .24, .085, .034, 'chrome')
    tube([(-.83, 0, .24), (-.86, .12, .24), (-.93, .1, .24), (-.945, -.02, .24), (-.9, -.13, .24), (-.82, -.12, .24)], .034, 'chrome', r_end=.024)
    tube([(-.83, .06, .27), (-.82, -.1, .28)], .016, 'brass', smooth=False)
    for x, y, a in ((-.42, .42, 30), (.35, -.42, 200), (.1, .43, 80)):  # stray fibres
        t = math.radians(a)
        tube([(x - .1 * math.cos(t), y * .8, .3), (x, y, .3), (x + .12 * math.cos(t), y + .02, .26)], .01, 'twine', r_end=.004)


# ------------------------------------------------------------------ armour
@item('quartershield')
def _():
    # the lid of a ration tin: rolled rim, pressed grain riveted on, and the quartermaster's list
    out = [(-.7, .93), (.7, .93), (.93, .7), (.95, .1), (.86, -.42), (.5, -.82), (0, -.96), (-.5, -.82), (-.86, -.42), (-.95, .1), (-.93, .7)]
    body = soft(out, 4)
    poly(body, .1, .14, 'gun', bevel=.05)
    poly([(x * .93, y * .93) for x, y in body], .18, .08, 'drab', bevel=.03)
    tube([(x * .955, y * .955, .2) for x, y in body], .04, 'steel', closed=True, smooth=False)
    seam([(x * .83, y * .83) for x, y in body], .222, 'ink', .012)
    for i in range(0, len(body), 4):
        rivets([(body[i][0] * .885, body[i][1] * .885)], .22, .026, 'brass')
    for x, y, w, h, a in ((-.47, .4, .58, .5, 0), (-.47, -.14, .58, .46, 0), (-.29, -.55, .46, .28, 24)):  # hardtack
        tile(x, y, .26, w, h, a, (4, 3) if w > .5 else (3, 2), .09)
        with at(x, y, .3, rot=a):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    box(sx * w * .44, sy * h * .42, .01, .1, .08, .03, 'gun', rot=sx * sy * -45, bevel=.01), rivets([(sx * w * .42, sy * h * .4)], .028, .02, 'chrome')
    # foil over a bite taken out of one of them
    fuse('foil', (-.62, -.24, .29, (.13, .09, .035)), (-.5, -.27, .295, (.11, .07, .03)), (-.7, -.14, .29, (.07, .08, .03)), voxel=.014, amp=.05, freq=14, smooth=1)
    # the list
    with at(.42, .36, .27, rot=-5):
        poly(rr(.7, .78, .04), 0, .04, 'wood', bevel=.012), poly(rr(.6, .66, .02), .03, .014, 'pCream', y=-.03, bevel=.003)
        for i in range(5):
            y = .18 - i * .11
            poly(rr(.055, .055, .008), .042, .008, 'ink', x=-.23, y=y, bevel=.001), poly(rr(.036, .036, .005), .046, .008, 'pCream', x=-.23, y=y, bevel=.001)
            box(-.02 - .03 * (i % 2), y, .041, .3 - .06 * (i % 2), .022, .006, 'ink', bevel=0)
            if i < 3:
                tube([(-.255, y, .056), (-.235, y - .022, .056), (-.195, y + .036, .056)], .01, 'pepper', smooth=False)
        box(0, .35, .05, .3, .09, .06, 'steel', bevel=.018), cyl(0, .4, .05, .05, .06, 'brass', bevel=.012, seg=24)
    text(.36, -.66, .23, 'QM 4', .17, 'pCream', 24)
    # a strap across it all, with keys and jerky tucked under
    for i, (x, a) in enumerate(((.3, -16), (.4, -4), (.5, 9))):
        with at(x, -.28, .28, rot=a):
            fuse('jerky', ([(0, -.26, 0), (.015, 0, .02), (-.01, .2, 0)], .048, .036), voxel=.014, amp=.03, freq=12)
    strap([(-.9, -.14, .3), (-.5, -.2, .37), (0, -.3, .33), (.45, -.32, .4), (.84, -.3, .27)], .3, .15, 'leather')
    buckle(.02, -.3, .39, .2, -8)
    with at(.72, -.42, .33, rot=20):
        tor(0, 0, 0, .065, .014, 'brass')
        for a in (-26, 6):
            with at(rot=a):
                tube([(0, -.06, 0), (0, -.26, .01)], .016, 'brass', smooth=False), box(.03, -.24, .01, .05, .03, .022, 'brass', bevel=.004), box(.025, -.19, .01, .04, .022, .022, 'brass', bevel=.004)


@item('heartwall')
def _():
    # living planks in an iron frame; the heart is what the tree grew round
    poly(rr(1.88, 2.88, .22), .07, .16, 'leatherD', bevel=.05)
    rnd = random.Random(12)
    for i in range(5):
        x = -.72 + i * .36
        poly([(-.17, -1.3 - .05 * (i % 2)), (.17, -1.32), (.172, 1.3 + .05 * (i % 2)), (-.17, 1.33)], .19, .14, 'wood' if i % 2 else 'suede', x=x, bevel=.03)
        for k in range(4):  # grain and knots
            u = x + rnd.uniform(-.11, .11)
            tube([(u, rnd.uniform(-1.25, -.2), .262), (u + rnd.uniform(-.03, .03), rnd.uniform(-.1, .3), .262), (u + rnd.uniform(-.02, .02), rnd.uniform(.5, 1.25), .262)], .009, 'woodD')
        y = (-1.0, .98, -.9, 1.05, -.98)[i]
        for r in (.03, .055, .08):
            tor(x, y, .262, r, .008, 'woodD', squash=1)
    for y in (1.12, -1.12):  # iron bands
        box(0, y, .29, 1.86, .24, .06, 'gun', bevel=.02), bolts([(s * k, y) for s in (-1, 1) for k in (.8, .48, .16)], .335, .042, 'brass')
    heart = lambda k, dx=0, dy=0: [(x * k + dx, y * k + dy) for x, y in soft([(0, -.82), (.36, -.44), (.7, -.02), (.72, .36), (.46, .6), (.18, .54), (0, .36), (-.18, .54), (-.46, .6), (-.72, .36), (-.7, -.02), (-.36, -.44)], 6)]
    poly(heart(1.12), .28, .1, 'woodD', bevel=.04)
    for k, m, z in ((1.02, 'wood', .33), (.86, 'suede', .36), (.71, 'wood', .39)):  # growth rings
        tube([(*p, z) for p in heart(k)], .062, m, closed=True, smooth=False)
        tube([(*p, z + .03) for p in heart(k * .925)], .022, 'woodD', closed=True, smooth=False)
    fuse('gEmber', (-.17, .16, .34, (.24, .24, .13)), (.17, .16, .34, (.24, .24, .13)), (0, -.1, .34, (.24, .25, .13)), (0, -.32, .34, (.1, .14, .1)), voxel=.024)
    for pts in ([(.02, .1), (-.12, .2), (-.24, .14), (-.3, .24)], [(.02, .1), (.14, .22), (.27, .2)], [(.02, .1), (0, -.1), (-.08, -.22), (-.02, -.36)], [(0, -.1), (.12, -.16), (.18, -.08)]):  # veins
        tube([(x, y, .475 - .5 * (x * x + y * y * .5)) for x, y in pts], .02, 'gHeart', r_end=.007)
    shine(-.2, .27, .47, .05, .025, 30)
    # shoots
    for s, base in ((-1, -1.34), (1, -1.34)):
        p = [(s * .62, base, .32), (s * .84, -.86, .36), (s * .74, -.3, .36), (s * .87, .24, .34), (s * .76, .74, .36), (s * .84, 1.24, .36)]
        tube(p, .045, 'leafD', r_end=.016)
        for i, (x, y, a, k) in enumerate(((.78, -1.02, 60, .9), (.74, -.6, -50, 1.), (.72, -.08, 48, 1.05), (.85, .42, -60, .9), (.72, .72, 60, 1.05), (.84, 1.06, -30, .95), (.72, 1.3, 40, .8))):
            veg(s * x, y, .39 + .01 * (i % 2), k, s * a, 'leaf' if i % 2 else 'kaleL')
    for x, y in ((-.72, -1.26), (.7, 1.3), (-.6, 1.24)):  # blossom
        for a in range(0, 360, 72):
            ball(x + .062 * math.cos(math.radians(a)), y + .062 * math.sin(math.radians(a)), .42, (.05, .036, .02), 'mochi', rot=a, sub=3)
        ball(x, y, .435, .03, 'butter', sub=3)


@item('quartercoat')
def _():
    # a field coat hung on its rail, every pocket full
    side = [(.2, 1.3), (.52, 1.24), (.8, 1.0), (.94, .4), (.95, -.3), (.9, -.72), (.66, -.74), (.62, -.66), (.68, -1.36), (.02, -1.4), (.02, 1.2)]
    for s in (-1, 1):
        poly([(s * x, y) for x, y in side][::s], .1, .16, 'oliveD', bevel=.05)
        # sleeves lie over the body
        fuse('olive', ([(s * .6, 1.02, .22), (s * .78, .62, .24), (s * .81, .1, .25), (s * .79, -.38, .24)], .19, .155), voxel=.026, amp=.03, freq=5)
        for y in (.42, .12, .2):
            tube([(s * .66, y, .37), (s * .78, y - .05, .42), (s * .93, y - .01, .33)], .014, 'oliveD')
        with at(s * .785, -.5, .25):  # cuff
            box(0, 0, 0, .36, .2, .3, 'leather', bevel=.06), stitches([(-.15, .07), (.15, .07)], .155, 'pButter', .05, .008), cyl(s * -.08, -.02, .155, .035, .02, 'brass', bevel=.006, seg=20)
        # front panels, quilted
        poly([(s * x, y) for x, y in ((.03, 1.02), (.2, 1.12), (.5, .9), (.58, .2), (.57, -1.24), (.03, -1.3))][::s], .2, .1, 'olive', bevel=.035)
        for k in range(3):
            tube([(s * .06, .56 - k * .2, .256), (s * .3, .5 - k * .2, .262), (s * .55, .56 - k * .2, .25)], .012, 'oliveD')
        # shoulder boards
        with at(s * .52, 1.1, .36, rot=-s * 38):
            poly(rr(.4, .2, .05), 0, .05, 'leather', bevel=.014), stitches(rr(.34, .14, .03, 2) + [rr(.34, .14, .03, 2)[0]], .03, 'pButter', .05, .007)
            for x in (-.07, .03):
                poly(star_pts(.05, .022), .036, .02, 'brass', x=x * s, bevel=.003)
            for i in range(7):  # fringe
                tube([(s * .2, -.085 + i * .028, .01), (s * .27, -.09 + i * .03, -.03)], .013, 'brass')
        # big lower pockets with flaps
        with at(s * .315, -.92, .27):
            poly(rr(.48, .52, .06), 0, .12, 'olive', bevel=.035), stitches(rr(.42, .46, .05, 3) + [rr(.42, .46, .05, 3)[0]], .064, 'pButter', .055, .008)
        for y in (.72, .4, .08):
            cyl(s * .1, y, .27, .05, .035, 'brass', bevel=.012, seg=24), tor(s * .1, y, .29, .034, .008, 'copper')
    # collar of fleece over a red scarf
    fuse('furCream', ([(-.2, .86, .32), (-.4, 1.08, .34), (-.28, 1.3, .32), (0, 1.36, .3), (.28, 1.3, .32), (.4, 1.08, .34), (.2, .86, .32)], .12, .1), voxel=.022, amp=.06, freq=9)
    fuse('pepper', ([(-.24, 1.12, .32), (0, 1.0, .38), (.24, 1.12, .32)], .085, .085), ([(-.02, 1.0, .4), (-.06, .82, .36), (-.12, .66, .32)], .07, .05), voxel=.02)
    for y in (.74, .7):
        tube([(-.17, y, .37), (-.06, y + .015, .39)], .01, 'cream')
    # breast pockets: ribbons on one side, a pencil and jerky on the other
    for i, (m, n) in enumerate((('red', 'cream'), ('navy', 'amber'), ('teal', 'white'))):
        box(.25 + i * .1, .68, .28, .095, .08, .025, m, bevel=.004), box(.25 + i * .1, .68, .284, .03, .08, .025, n, bevel=.003)
    with at(.35, .48, .29):
        poly(star_pts(.075, .034), 0, .03, 'brass', bevel=.006), cyl(0, .09, -.005, .02, .012, 'steel', bevel=.003, seg=14)
    for x, a in ((-.27, 5), (-.34, -4)):
        with at(x, .62, .29, rot=a):
            fuse('jerky', ([(0, -.1, 0), (.01, .14, .01)], .036, .028), voxel=.012, amp=.02, freq=14)
    with at(-.46, .58, .29, rot=-7):
        cyl(0, .06, 0, .022, .28, 'butter', axis='y', seg=6, bevel=.003), cone(0, .235, 0, .022, .06, 'crumb', seg=6), cyl(0, -.09, 0, .023, .03, 'pepper', axis='y', bevel=.004)
    poly(rr(.36, .24, .03), .28, .06, 'olive', x=-.36, y=.44, bevel=.018), stitches([(-.52, .53), (-.2, .53)], .313, 'pButter', .05, .008)
    # belt with two pouches and a buckle
    strap([(-.6, -.36, .3), (-.3, -.39, .34), (0, -.4, .35), (.3, -.39, .34), (.6, -.36, .3)], .3, .17, 'leather')
    buckle(0, -.4, .43, .24)
    for s in (-1, 1):
        with at(s * .36, -.42, .4):
            box(0, 0, 0, .26, .3, .14, 'leatherD', bevel=.035), poly([(-.13, .15), (.13, .15), (.13, -.02), (0, -.09), (-.13, -.02)], .08, .04, 'leather', bevel=.012), cyl(0, -.03, .105, .026, .02, 'brass', bevel=.006, seg=18)
    # what the pockets hold
    tile(-.36, -.74, .33, .26, .24, 8, (3, 3), .06), tile(-.24, -.76, .3, .22, .24, -8, (3, 3), .05)
    with at(.24, -.72, .32):
        cyl(0, 0, 0, .1, .2, 'steel', axis='y', bevel=.02), tor(0, .08, 0, .1, .014, 'chrome', axis='y'), label(0, -.02, 0, .1, .1, 'red', 60)
    rope([(.44, -.72, .3), (.5, -.62, .32), (.42, -.56, .32), (.36, -.66, .3)], .026)
    for s in (-1, 1):
        with at(s * .315, -.75, .35):
            poly([(-.25, .06), (.25, .06), (.25, -.08), (0, -.17), (-.25, -.08)], 0, .05, 'leather' if s > 0 else 'olive', y=-.06, bevel=.016), cyl(0, -.155, .035, .035, .02, 'brass', bevel=.006, seg=20)
    # hanger
    tube([(0, 1.3, .16), (0, 1.38, .16), (.05, 1.44, .16), (-.03, 1.455, .16)], .025, 'steel')


# ------------------------------------------------------------------ food
def greenface():
    """The Greens Dumpling itself: a bun with a crown of leaves."""
    bun('lime', pleats=False, eyes='ink', blush='salmon', drip=None)
    for i, (a, L, w, m) in enumerate(((-78, .64, .17, 'kale'), (78, .64, .17, 'kale'), (-46, .56, .17, 'kaleL'), (46, .56, .17, 'kaleL'), (-14, .48, .16, 'kale'), (16, .5, .17, 'kaleL'))):
        t = math.radians(a)
        frill((.05 * math.sin(t), .4), (.05 * math.sin(t) + L * math.sin(t), .4 + L * math.cos(t) * .92), w, .4 + .03 * (i % 3), m, 'rib', .035, 5, .1, seed=i)
    rope([(-.17, .4, .5), (-.06, .34, .57), (.08, .34, .57), (.18, .4, .5)], .034, ('twine', 'twineR', 'twine'))
    for x, y, r in ((-.52, .1, .03), (.5, .14, .035), (.32, -.5, .03), (-.3, -.52, .025)):
        ball(x, y, .36, (r, r, .02), 'leaf', sub=3)


@item('greensling')
def _():
    with at(0, -.05, 0):
        greenface()
    for x, y, a, k in ((-.8, -.62, 120, 1.1), (.8, -.6, -110, 1.1), (-.58, -.82, 160, .9), (.56, -.82, -150, .9)):
        veg(x, y, .1, k, a, 'leaf')
    for x, y, r in ((-.86, .3, .05), (.88, .24, .045), (.8, .84, .035), (-.8, .82, .04)):  # dew
        ball(x, y, .3, r, 'gCyan', sub=3), shine(x - r * .3, y + r * .3, .3 + r * .9, r * .3, r * .2)


@item('travellersum')
def _():
    basket('suede', 'leather', 'woodD', 'kale')
    # strapped up like a trunk
    for s in (-1, 1):
        tube([(s * .94, -.18, .1), (s * .95, 0, .3), (s * .94, .18, .1)], .05, 'leatherD')
    for i, a in enumerate((28, 62, 118, 152, 208, 242, 298, 332)):  # every town it has seen
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        with at(.885 * c, .885 * q, .305, rot=a - 90):
            m = ('red', 'navy', 'butter', 'teal', 'white', 'pepper', 'kaleL', 'amber')[i]
            if i % 2:
                cyl(0, 0, 0, .085, .025, m, bevel=.006, seg=32), poly(star_pts(.055, .025), .02, .014, 'cream', bevel=.002)
            else:
                poly(rr(.25, .12, .025), 0, .025, m, bevel=.006), poly(rr(.21, .08, .015), .015, .012, 'pCream', bevel=.002), box(0, 0, .024, .14, .02, .008, 'ink', bevel=0)
    family(greenface)
    # a compass where they meet
    cyl(0, 0, .46, .2, .1, 'brass', bevel=.025, seg=48), cyl(0, 0, .515, .16, .02, 'pCream', bevel=.004, seg=48), tor(0, 0, .525, .175, .02, 'brass')
    for i in range(8):
        poly([(-.02, .07), (.02, .07), (0, .145 if i % 2 == 0 else .115)], .53, .008, 'ink' if i % 2 else 'jam', rot=i * 45, bevel=0)
    poly([(-.032, 0), (.032, 0), (0, .13)], .545, .016, 'gRed', rot=-32, bevel=.002), poly([(-.032, 0), (.032, 0), (0, -.13)], .545, .016, 'steel', rot=-32, bevel=.002), ball(0, 0, .555, .02, 'brass')
    with at(.62, -.0, .5, rot=74, s=.9):
        tag(0, 0, 0, 0, 'pCream', 1.1, lambda: [box(0, -.02 - k * .045, .014, .13 - .03 * k, .014, .008, 'ink', bevel=0) for k in range(3)])
    tag(-.6, .02, .5, -104, 'pButter', 1., lambda: poly(star_pts(.05, .022), .016, .01, 'pepper', y=-.05, bevel=.002))


@item('ridercock')
def _():
    with at(-.32, 0, 0, s=1.0):
        REG['cockatrice']()
    # the other wing, spread to fill the sky
    for i, (a, L) in enumerate(((-58, .98), (-70, 1.1), (-82, 1.12), (-94, 1.04), (-106, .86))):
        feather(L, .15, ('redD', 'pepper', 'plum', 'pepper', 'redD')[i], 'butter', -.1, .0 - .04 * i, .3 + .025 * i, a)
    for i, (a, L) in enumerate(((-62, .6), (-78, .66), (-94, .62), (-110, .5))):
        feather(L, .12, 'syrup' if i % 2 else 'pepper', 'butter', -.12, .02 - .05 * i, .45 + .02 * i, a)
    # saddle and girth
    fuse('leather', ([(-.52, -.12, .5), (-.3, .0, .6), (-.06, -.02, .56)], .1, .09), (-.5, -.03, .55, (.09, .16, .1)), voxel=.022)
    tube([(-.52, -.02, .52), (-.5, -.3, .53), (-.38, -.5, .42)], .035, 'leatherD', flat=.5), buckle(-.5, -.3, .56, .1, 10)
    # the rider: a dumpling in a flying cap, a skewer under its arm for a lance
    with at(.04, .1, .84, rot=97):
        tube([(0, -1.2, 0), (0, 1.0, 0)], .028, 'wood', smooth=False), cone(0, 1.09, 0, .065, .28, 'chrome', seg=20), cyl(0, .92, 0, .075, .05, 'gold', axis='y', bevel=.012)
        lathe([(.03, -.4), (.13, -.44), (.055, -.6), (.03, -.62)], 'steel')
        for i, (y, m) in enumerate(((.74, 'pepper'), (.58, 'onion'), (.42, 'kaleL'))):  # it was lunch, too
            ball(0, y, 0, (.085, .07, .075), m)
    with at(1.14, .0, .8, rot=9):
        poly([(.0, .02), (-.02, .36), (-.12, .28), (-.24, .38), (-.26, .04)], 0, .02, 'pRed', bevel=.004), poly(star_pts(.07, .03), .015, .012, 'butter', x=-.13, y=.16, bevel=.002)
    with at(.1, .44, .6, s=.46):
        bun('dough', pleats=False, eyes='ink', blush='salmon', drip=None)
        fuse('leather', (0, .32, .26, (.66, .44, .26)), ([(-.7, .2, .2), (-.76, -.1, .2), (-.66, -.36, .2)], .14, .1), ([(.7, .2, .2), (.76, -.1, .2), (.66, -.36, .2)], .14, .1), voxel=.036)
        tube([(-.74, .12, .3), (-.34, .22, .52), (.34, .22, .52), (.74, .12, .3)], .055, 'leatherD', flat=.6)
        for s in (-1, 1):
            cyl(s * .22, .34, .54, .18, .1, 'gold', bevel=.02), ball(s * .22, .34, .58, (.13, .13, .05), 'gCyan')
    fuse('pepper', ([(-.2, .2, .74), (.1, .12, .84), (.38, .2, .74)], .06, .06), ([(.36, .2, .76), (.56, .32, .76), (.74, .26, .74), (.94, .38, .72)], .062, .03), voxel=.016)
    for x, y in ((-.2, .14), (.3, .1)):
        ball(x, y, .86, .06, 'dough')
    # barding
    poly(soft([(-.86, -.02), (-.6, -.16), (-.42, -.04), (-.44, .2), (-.62, .12), (-.82, .16)], 3), .56, .06, 'gun', bevel=.018), rivets([(-.76, .06), (-.52, .1), (-.6, -.06)], .6, .02, 'brass')
    for x, y, r in ((1.2, .62, .025), (1.32, .36, .018), (.9, -.7, .02), (-1.3, .78, .02)):
        ball(x, y, .4, r, 'gAmber', sub=3)
    for x, y in ((.55, .72), (.86, .8), (.2, .82)):  # speed
        tube([(x, y, .2), (x + .34, y - .04, .2)], .012, 'white', r_end=.004)


def ring(m, r=.31, t=.115, seed=0):
    """A ring of onion in batter, fried until it blistered."""
    rnd = random.Random(seed)
    parts = [(r * math.cos(a) * rnd.uniform(.97, 1.03), r * math.sin(a) * rnd.uniform(.97, 1.03), .16, (t * rnd.uniform(.88, 1.12), t * rnd.uniform(.88, 1.12), t * rnd.uniform(.9, 1.1))) for a in (math.tau * i / 30 for i in range(30))]
    parts += [((r + rnd.uniform(-.6, .9) * t) * math.cos(a), (r + rnd.uniform(-.6, .9) * t) * math.sin(a), .16 + rnd.uniform(.02, .085), rnd.uniform(.026, .05)) for a in (rnd.uniform(0, math.tau) for _ in range(46))]
    fuse(m, *parts, voxel=.014, smooth=2, amp=.028, freq=13)
    for h, k, q in ((-.03, .8, .045), (.02, .84, .042), (.065, .8, .034)):  # the onion inside, layer on layer
        tor(0, 0, .16 + h, r - t * k, q, 'onion' if q > .035 else 'rib')


@item('onionring')
def _():
    ring('batter', .325, .125, 3)
    with merged():
        for i in range(26):  # salt
            a = i * 2.4
            q = .325 + .08 * math.sin(i * 1.9)
            with at(q * math.cos(a), q * math.sin(a), .285, rot=i * 40):
                box(0, 0, 0, .018, .018, .014, 'white', bevel=.002)
    for a, k in ((35, .9), (150, .8), (262, .75)):  # parsley
        veg(.33 * math.cos(math.radians(a)), .33 * math.sin(math.radians(a)), .285, .3 * k, a + 40, 'leafD')
    tube([(.33 * math.cos(math.radians(a)), .33 * math.sin(math.radians(a)), .285) for a in (95, 110, 125)], .012, 'gWhite', r_end=.005)


@item('goldring')
def _():
    ring('batter', .325, .1, 8)
    tor(0, 0, .16, .325, .128, 'gold', arc=54, start=63), tor(0, 0, .16, .325, .128, 'gold', arc=54, start=183), tor(0, 0, .16, .325, .128, 'gold', arc=54, start=303)
    for a, m, r in ((90, 'gRed', .082), (210, 'gGreen', .066), (330, 'gCyan', .062)):  # one stone for each taste
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        with at(.325 * c, .325 * s, .27, rot=a - 90):
            lathe([(r * 1.3, 0), (r * 1.42, .02), (r * 1.2, .055)], 'gold', axis='z'), ball(0, 0, .05, (r, r, r * .8), m), shine(-r * .3, r * .35, .05 + r * .74, r * .26, r * .15, 30)
            for k in range(4):
                b = math.radians(45 + 90 * k)
                ball(r * 1.22 * math.cos(b), r * 1.22 * math.sin(b), .06, .02, 'gold', sub=3)
    for a in (30, 150, 270):  # leaves chased along the band
        for k in (-14, 0, 14):
            t = math.radians(a + k)
            with at(.325 * math.cos(t), .325 * math.sin(t), .27, rot=a + k):
                ball(0, 0, 0, (.04, .016, .012), 'gAmber', rot=30, sub=3)
    for x, y, s in ((.35, .38, .1), (-.42, .3, .07), (.3, -.38, .06)):
        poly(star_pts(s, s * .2, 4), .34, .014, 'gWhite', x=x, y=y, bevel=.002)


@item('richesjar')
def _():
    vessel([(.34, 0), (.43, .06), (.45, .7), (.42, 1.12), (.3, 1.3), (.29, 1.38)], 0, -.95, .2, None)
    rnd = random.Random(2)
    for i in range(26):  # coins below
        x = (-.27, .02, .27, -.14, .15)[i % 5] + .02 * math.sin(i * 1.9)
        coin(x, -.8 + (i // 5) * .11, .57 - abs(x) * .5 + (i % 3) * .02, .1, ('gold', 'foil', 'gold')[i % 3], i * 47, -20 + (i % 4) * 11, x * 40)
    for x, y, r, m in ((-.2, -.18, .13, 'gRed'), (.1, -.14, .14, 'gGreen'), (.27, .06, .1, 'gAmber'), (-.02, .1, .13, 'gViolet'), (-.27, .11, .1, 'gCyan'), (.14, .3, .09, 'gRed'), (-.12, .32, .09, 'gAmber')):  # glands above
        z = .52 - abs(x) * .45
        fuse(m, (x, y, z, (r, r * .94, r * .8)), (x + r * .55, y + r * .5, z, r * .42), voxel=.014)
        for a in (200, 250, 310):  # veins climbing from below
            t = math.radians(a)
            tube([(x + r * .95 * math.cos(t), y + r * .9 * math.sin(t), z + r * .15), (x + r * .62 * math.cos(t + .3), y + r * .6 * math.sin(t + .3), z + r * .56), (x + r * .34 * math.cos(t - .1), y + r * .3 * math.sin(t - .1), z + r * .74)], r * .08, 'jam', r_end=.003)
        shine(x - r * .35, y + r * .4, z + r * .72, r * .24, r * .14, 30)
    label(0, -.78, .2, .46, .22, 'butter', 44)
    poly(star_pts(.085, .036), .7, .02, 'jam', y=-.78, bevel=.004)
    # a collar of cord, and a lid with a crown on it
    for h in (.33, .375):
        rope([(.31 * math.cos(a), h, .2 + .31 * math.sin(a)) for a in (math.pi * i / 10 for i in range(11))], .03, ('twine', 'twineR', 'twine'))
    cyl(0, .5, .2, .36, .15, 'gold', axis='y', bevel=.03)
    with merged():
        for i in range(13):
            a = math.radians(-78 + i * 13)
            box(.36 * math.sin(a), .5, .2 + .36 * math.cos(a), .022, .12, .035, 'brass', bevel=.004)
    for i in range(5):
        a = math.radians(-64 + i * 32)
        x, z = .27 * math.sin(a), .2 + .27 * math.cos(a)
        poly([(-.075, 0), (.075, 0), (.05, .1), (0, .24 if i == 2 else .19), (-.05, .1)], z, .05, 'gold', x=x, y=.57, bevel=.012)
        ball(x, .57 + (.25 if i == 2 else .2), z, .035, ('gCyan', 'gRed', 'gGreen')[i % 3])
    tag(.3, .14, .62, -28, 'pCream', .9, lambda: text(0, -.04, .018, 'x2', .12, 'jam'))


@item('supplydrop')
def _():
    # canopy
    n = 7
    poly([(.425 * math.cos(math.pi * i / 24), .1 + .325 * math.sin(math.pi * i / 24)) for i in range(25)], .16, .08, 'pRedD', bevel=.02)
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        x0, x1 = .45 * math.cos(a0), .45 * math.cos(a1)
        side = lambda x, k: (x * math.cos(k * math.pi / 2) ** .8 if k < 1 else 0, .1 + .345 * math.sin(k * math.pi / 2))  # gores meet at the crown
        ks = [j / 7 for j in range(8)]
        poly([side(x0, k) for k in ks] + [side(x1, k) for k in ks[-2::-1]] + [((x0 + x1) / 2, .135)], .22 + .05 * math.sin((a0 + a1) / 2), .09, 'pRed' if i % 2 == 0 else 'pCream', bevel=.018)
        tube([(x0, .11, .22), (x0 * .42, -.12, .24)], .008, 'twine', smooth=False)
    tube([(-.44, .11, .22), (-.185, -.12, .24)], .009, 'twine', smooth=False)
    cyl(0, .445, .27, .04, .05, 'brass', bevel=.012, seg=20)
    # crate
    with at(0, -.27, .0, rot=-5):
        box(0, 0, .16, .48, .36, .26, 'wood', bevel=.02)
        for y in (-.12, 0, .12):
            box(0, y, .295, .46, .105, .03, 'suede', bevel=.008)
        for s in (-1, 1):
            box(s * .195, 0, .32, .06, .37, .03, 'drab', bevel=.008), rivets([(s * .195, y) for y in (-.13, 0, .13)], .338, .014, 'chrome')
        box(0, .175, .3, .5, .035, .06, 'drab', bevel=.01), box(0, -.175, .3, .5, .035, .06, 'drab', bevel=.01)
        cyl(0, 0, .325, .1, .02, 'pCream', bevel=.004, seg=32), poly(star_pts(.08, .034), .342, .018, 'pepper', bevel=.003)
    for s in (-1, 1):  # what is spilling out
        ball(s * .23, -.09, .3, .035, 'gAmber' if s > 0 else 'gGreen', sub=3)
    for x, y in ((-.4, -.2), (.41, -.12), (.38, -.36), (-.36, -.42)):
        tube([(x, y + .08, .1), (x, y, .1)], .011, 'white', r_end=.004)


@item('greens')
def _():
    # a bunch tied at the waist
    for i, (x, y, w, m, c) in enumerate(((-.36, .62, .19, 'kale', -.08), (.37, .64, .19, 'kale', .08), (-.16, .86, .18, 'kaleL', -.03), (.17, .88, .18, 'leaf', .03), (0, .97, .19, 'kale', 0), (-.32, .32, .17, 'kaleL', -.13), (.33, .34, .17, 'kaleL', .13), (.02, .62, .19, 'kaleL', .02))):
        frill((x * .3, -.44), (x * .92, y), w, .12 + .03 * i, m, 'rib', .055, 6, .09, c, i, 3)
    for i, x in enumerate((-.19, -.11, -.03, .05, .13, .2, -.07, .09)):  # stalks
        k = .12 if i < 6 else .22
        tube([(x * .55, -.36, k + .05), (x * .9, -.62, k + .06), (x * 1.5, -.9 + .02 * (i % 3), k)], .05, 'rib', r_end=.062)
        ball(x * 1.5, -.91 + .02 * (i % 3), k, (.055, .02, .055), 'dough', sub=3)
    for k in range(3):
        rope([(-.2, -.45 - .045 * k, .16), (-.12, -.44 - .045 * k, .31), (.02, -.435 - .045 * k, .35), (.14, -.44 - .045 * k, .3), (.21, -.45 - .045 * k, .16)], .03, ('twineR', 'twine', 'twineR'))
    for s in (-1, 1):  # bow
        rope([(0, -.48, .38), (s * .13, -.4, .4), (s * .23, -.47, .38), (s * .12, -.53, .38), (0, -.48, .39)], .022, ('twineR', 'twineR', 'twine')), rope([(0, -.48, .38), (s * .1, -.6, .38), (s * .13, -.72, .34)], .02, ('twineR', 'twineR', 'twine'))
    ball(0, -.48, .4, .04, 'twineR')
    for x, y, r in ((-.2, .62, .026), (.24, .5, .03), (.06, .2, .024), (-.12, .1, .02), (.16, .84, .022)):
        ball(x, y, .47, (r, r, r * .7), 'gCyan', sub=3)


@item('giantgreens')
def _():
    # a head of field greens as big as a hatch, still in its crate band
    for i, (a, L, w, m) in enumerate(((-68, 1.0, .42, 'kale'), (68, 1.0, .42, 'kale'), (-112, .92, .36, 'leafD'), (112, .92, .36, 'leafD'), (-36, 1.5, .44, 'kale'), (36, 1.5, .44, 'kale'), (-12, 1.72, .46, 'leaf'), (14, 1.72, .46, 'leaf'),
                                     (-52, 1.02, .4, 'kaleL'), (52, 1.02, .4, 'kaleL'), (-22, 1.3, .4, 'kale'), (24, 1.28, .4, 'kale'), (0, 1.42, .42, 'kaleL'), (-34, .92, .34, 'leaf'), (36, .9, .34, 'leaf'), (0, 1.0, .36, 'kaleL'))):
        t = math.radians(a)
        frill((.08 * math.sin(t), -.3), (.08 * math.sin(t) + L * math.sin(t) * .86, -.3 + L * math.cos(t)), w, .08 + .03 * i, m, 'rib', .085, 7, .12, 0, i, 3, 6)
    for i, (x, w) in enumerate(((-.5, .17), (.5, .17), (-.28, .19), (.28, .19), (0, .22))):  # thick white stalks
        fuse('rib', ([(x * .35, .1, .36 + .04 * i), (x * .9, -.5, .38 + .04 * i), (x * 1.06, -1.0, .3 + .03 * i)], w * .62, w), (x * .9, -1.18, .28 + .03 * i, (w * .95, w * .9, w * .8)), voxel=.026)
        for k in (-1, 0, 1):
            tube([(x * .5 + k * w * .3, -.1, .37 + .04 * i + w * .62), (x * .92 + k * w * .42, -.6, .38 + .04 * i + w * .78), (x * 1.04 + k * w * .5, -1.08, .3 + .03 * i + w * .84)], .012, 'kaleL', r_end=.018)
    for y, s in ((-.62, 1.), (-.94, 1.1)):  # hoops
        tube([(-.72 * s, y + .06, .22), (-.42 * s, y, .52), (0, y - .02, .7), (.42 * s, y, .52), (.72 * s, y + .06, .22)], .055, 'leather', flat=.5)
        rivets([(k * .3 * s, y - .005) for k in (-1, 1)], .62, .026, 'brass')
    buckle(0, -.64, .75, .17), buckle(0, -.96, .75, .17)
    tag(.46, -.52, .62, 24, 'pCream', 1.5, lambda: (box(0, 0, .014, .12, .014, .008, 'ink', bevel=0), box(-.01, -.045, .014, .1, .014, .008, 'ink', bevel=0), poly(star_pts(.03, .013), .014, .008, 'pepper', y=-.1, bevel=0)))
    for x, y, r in ((-.44, .5, .05), (.4, .72, .045), (.1, .3, .04), (-.16, .92, .04), (.62, .28, .035), (-.66, .1, .035)):
        ball(x, y, .72, (r, r, r * .7), 'gCyan', sub=3), shine(x - r * .3, y + r * .3, .72 + r * .66, r * .3, r * .2)


# ------------------------------------------------------------------ frame cores
@item('marketscale')
def _():
    # foot and column
    lathe([(.42, 0), (.44, .05), (.36, .12), (.16, .17), (.12, .24)], 'gun', y=-.93, z=.2), box(0, -.9, .37, .4, .05, .04, 'brass', bevel=.01)
    lathe([(.12, .2), (.09, .45), (.13, .5), (.13, .55), (.09, .6), (.08, 1.2), (.12, 1.27), (.12, 1.35)], 'brass', y=-.93, z=.2)
    # beam, tipped a little
    with at(0, .5, .26, rot=5):
        poly([(-.74, .02), (-.5, .035), (-.16, .1), (0, .12), (.16, .1), (.5, .035), (.74, .02), (.74, -.035), (.4, -.045), (.12, -.07), (-.12, -.07), (-.4, -.045), (-.74, -.035)], 0, .1, 'copper', bevel=.024)
        with merged():
            for i in range(17):  # notches
                x = -.64 + i * .08
                box(x, .0, .055, .01, .035 if i % 4 else .06, .008, 'ink', bevel=0)
        for s in (-1, 1):
            cyl(s * .72, -.01, .04, .055, .06, 'steel', bevel=.014, seg=24), tor(s * .72, -.06, .06, .035, .012, 'chrome')
    # dial with a needle
    cyl(0, .55, .34, .29, .12, 'dark', bevel=.03, seg=48), cyl(0, .55, .41, .25, .02, 'pCream', bevel=.004, seg=48), tor(0, .55, .42, .265, .03, 'brass')
    for i in range(13):
        a = math.radians(-20 + i * 220 / 12)
        box(.2 * math.cos(a), .55 + .2 * math.sin(a), .424, .05 if i % 3 == 0 else .03, .012, .008, 'jam' if i in (0, 12) else 'ink', rot=math.degrees(a), bevel=0)
    with at(0, .52, .435, rot=5):
        poly([(-.022, -.06), (.022, -.06), (.005, .2), (-.005, .2)], 0, .014, 'pepper', bevel=.002), cyl(0, 0, .012, .035, .02, 'brass', bevel=.006, seg=20)
    lathe([(.05, 0), (.075, .03), (.05, .07), (.07, .1), (.03, .13)], 'brass', y=.83, z=.3)
    # pans on their chains
    for s, dy in ((-1, -.06), (1, .06)):
        x, top, y = s * .66, .44 + dy * 1.0, -.28 + dy * 1.5
        for k in (-1, 0, 1):
            tube([(x + k * .02 + s * .055, top, .3 + .02 * (k == 0)), (x + k * .27, y + .04, .22 + (.2 if k == 0 else .06))], .013, 'steel', smooth=False, rib=(.5, .05))
        lathe([(.03, -.21), (.17, -.19), (.28, -.1), (.31, 0), (.33, .025), (.3, .035), (.26, -.05)], 'gold', x=x, y=y, z=.22)
        tor(x, y + .02, .22, .318, .02, 'copper', axis='y')
        lathe([(.11, -.28), (.13, -.24), (.05, -.19)], 'copper', x=x, y=y, z=.22)
    # broth in one, herbs in the other
    x, y = -.66, -.37
    fuse('soup', (x, y + .06, .26, (.28, .12, .22)), voxel=.02), veg(x + .02, y + .13, .47, .5, 70), ball(x - .1, y + .11, .4, (.05, .035, .03), 'butter'), ball(x + .09, y + .1, .42, (.04, .03, .03), 'butter')
    for i, (dx, sy) in enumerate(((-.08, 1.2), (.08, 1.5))):
        tube([(x + dx, y + .2, .3), (x + dx + .04, y + .29, .3), (x + dx - .03, y + .38, .3), (x + dx + .02, y + .38 + .07 * sy, .3)], .017, 'white', r_end=.005)
    x, y = .66, -.19
    for i, (dx, a, k) in enumerate(((-.17, 40, 1.), (.17, -40, 1.), (-.08, 16, 1.2), (.09, -18, 1.2), (0, 0, 1.3), (.0, 70, .8))):
        veg(x + dx, y + .17, .34 + .02 * i, k, a, 'leaf' if i % 2 else 'kaleL')
    rope([(x - .11, y + .05, .42), (x, y + .02, .47), (x + .11, y + .05, .42)], .026)


@item('banjo')
def _():
    # a skillet for a body, with a drumhead stretched over it
    x = -.92
    lathe([(.42, 0), (.47, .04), (.475, .2), (.455, .24)], 'gun', x=x, z=.05, axis='z', seg=72)
    cyl(x, 0, .27, .43, .05, 'dough', bevel=.012, seg=72), tor(x, 0, .295, .36, .006, 'crust'), tor(x, 0, .29, .44, .03, 'brass')
    for i in range(14):  # tension hooks
        a = math.tau * (i + .5) / 14
        c, s = math.cos(a), math.sin(a)
        if c > .93:
            continue
        with at(x + .462 * c, .462 * s, .26, rot=math.degrees(a)):
            box(-.01, 0, .03, .07, .035, .03, 'steel', bevel=.008), cyl(.01, 0, .0, .02, .1, 'chrome', bevel=.004, seg=12)
    for a, k in ((200, .3), (150, .26), (250, .24)):  # singed by the fire it is played at
        ball(x + k * math.cos(math.radians(a)), k * math.sin(math.radians(a)), .293, (.06, .04, .004), 'crust', rot=a, sub=3)
    flame(x + .05, .0, .36, .31, 0)
    # neck
    poly([(-.52, -.085), (1.02, -.06), (1.02, .06), (-.52, .085)], .27, .13, 'woodD', bevel=.03), poly([(-.5, -.068), (1.0, -.048), (1.0, .048), (-.5, .068)], .35, .03, 'ink', bevel=.008)
    with merged():
        for i in range(12):
            u = -.42 + 1.38 * (1 - .5 ** (i / 7)) / (1 - .5 ** (11 / 7))
            box(u, 0, .37, .012, .13 - .03 * (u + .5) / 1.5, .014, 'brass', bevel=.002)
    for u in (-.2, .12, .42, .66):
        poly(star_pts(.032, .013, 4), .37, .008, 'gWhite', x=u, bevel=0)
    # head with four pegs
    poly(soft([(.98, -.07), (1.12, -.17), (1.38, -.15), (1.45, 0), (1.38, .15), (1.12, .17), (.98, .07)], 3), .25, .13, 'wood', bevel=.035)
    poly(soft([(1.04, -.05), (1.14, -.12), (1.34, -.1), (1.39, 0), (1.34, .1), (1.14, .12), (1.04, .05)], 3), .325, .02, 'redD', bevel=.006)
    for px, s in ((1.14, 1), (1.32, 1), (1.14, -1), (1.32, -1)):
        cyl(px, s * .075, .36, .03, .07, 'chrome', bevel=.008, seg=20), cyl(px, s * .22, .27, .018, .16, 'steel', axis='y', bevel=.004, seg=14), ball(px, s * .32, .27, (.055, .06, .035), 'bone')
    cyl(.28, .1, .32, .03, .06, 'chrome', bevel=.008, seg=20), ball(.28, .17, .3, (.045, .05, .03), 'bone')
    # bridge and strings
    box(x - .12, 0, .33, .035, .24, .07, 'bone', bevel=.01), box(x - .38, 0, .32, .08, .16, .06, 'chrome', bevel=.014)
    for i, w in enumerate((-.036, -.012, .012, .036)):
        tube([(x - .36, w * 2, .35), (x - .12, w * 2, .385), (.99, w, .385), ((1.14 if abs(w) > .02 else 1.32), (1 if w > 0 else -1) * .075, .385)], .0075, 'chrome', smooth=False)
    # strap, notes
    rope([(x - .43, .12, .16), (-.9, .47, .1), (-.4, .42, .12), (.1, .2, .14), (.5, .1, .16)], .026, ('twine', 'twineR', 'twine'))
    for px, py, r in ((.62, .33, 8), (.9, -.33, -12), (-.2, -.34, 6)):
        with at(px, py, .2, rot=r):
            ball(-.05, -.055, 0, (.045, .032, .02), 'gAmber', rot=20, sub=3), ball(.06, -.035, 0, (.045, .032, .02), 'gAmber', rot=20, sub=3)
            tube([(-.015, -.05, 0), (-.015, .08, 0), (.095, .1, 0), (.095, -.03, 0)], .01, 'gAmber', smooth=False)


@item('prospecthat')
def _():
    # a hat that has been slept in, rained on and sat on; a lamp on the band, a pick behind
    with at(.02, .3, .02, rot=-48):
        tube([(0, -1.02, .08), (0, .78, .1)], .045, 'wood', smooth=False)
        tube([(-.56, .5, .08), (-.32, .72, .12), (0, .79, .14), (.32, .72, .12), (.56, .5, .08)], .075, 'steel', r_end=.065)
        for s in (-1, 1):
            cone(s * .61, .43, .08, .065, .2, 'chrome', rot=s * -130, seg=14)
        box(0, .78, .14, .16, .2, .17, 'gun', bevel=.035), rivets([(0, .78)], .23, .035, 'brass')

    def brim(a, u):  # from the band out to the edge
        c, q = math.cos(a), math.sin(a)
        r = .25 + .75 * u
        return Vector((.94 * r * c * (1 - .03 * u), -.33 + .44 * r * q + .3 * u * abs(c) ** 3 - .04 * u * max(0, -q), .26 - .2 * q * r + .1 * u * abs(c) ** 2 + .015 * math.sin(a * 5) * u))
    n, k, bm = 80, 12, bmesh.new()
    g = [[bm.verts.new(brim(math.tau * i / n, j / k)) for j in range(k + 1)] for i in range(n)]
    for A, B in zip(g, g[1:] + g[:1]):
        for j in range(k):
            bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
    ob = _emit(bm, 'felt', Matrix.Identity(4), name='brim', sharp=180)
    t = ob.modifiers.new('thick', 'SOLIDIFY')
    t.thickness, t.offset = .05, 0
    ring_ = lambda u, dz: [brim(math.tau * i / 64, u) + Vector((0, 0, dz)) for i in range(64)]
    tube(ring_(1, 0), .036, 'leather', closed=True, smooth=False)
    stitches([tuple(v) for v in ring_(.88, .034)[30:] + ring_(.88, .034)[:3]], 0, 'pButter', .06, .011)
    # crown: pinched at the front, dented on top
    fuse('felt', (0, -.12, .24, (.5, .3, .3)), (-.05, .2, .24, (.46, .4, .28)), (-.22, .5, .24, (.26, .26, .22)), (.2, .47, .24, (.26, .27, .22)), (-.02, .5, .2, (.24, .22, .2)), voxel=.026, smooth=9, amp=.02, freq=4)
    tube([(-.03, .74, .3), (-.03, .5, .42), (-.05, .26, .5)], .024, 'feltDk', r_end=.008)
    for pts in ([(-.34, .3, .42), (-.24, .14, .5), (-.28, .02, .5)], [(.3, .24, .44), (.2, .1, .52), (.26, .0, .5)]):
        tube(pts, .015, 'feltDk', r_end=.005)
    for y, r, m in ((-.16, .044, 'leatherD'), (-.1, .044, 'pepper'), (-.04, .044, 'leatherD')):
        tube([(.525 * math.cos(q) * (1 - (y + .16) * .25), y - .13 * math.sin(q), .22 + .36 * math.sin(q)) for q in (math.pi * i / 20 for i in range(21))], r, m, smooth=False)
    poly([(-.09, -.09), (.09, -.09), (.09, .1), (0, .17), (-.09, .1)], .56, .03, 'cloth', x=-.05, y=.24, rot=8, bevel=.008), stitches([(-.13, .16), (.03, .18), (.02, .32), (-.06, .4), (-.15, .3), (-.13, .16)], .575, 'pButter', .05, .009)
    # lamp
    with at(0, -.2, .62):
        lathe([(.2, 0), (.24, .03), (.24, .11), (.19, .13)], 'gold', axis='z'), ball(0, 0, .1, (.18, .18, .07), 'gAmber'), ball(0, 0, .135, (.12, .12, .05), 'gHeart'), tor(0, 0, .12, .212, .024, 'brass')
        for i in range(4):
            cyl(.225 * math.cos(math.radians(45 + 90 * i)), .225 * math.sin(math.radians(45 + 90 * i)), .1, .028, .1, 'steel', bevel=.006, seg=12)
    hose([(.2, -.22, .6), (.42, -.16, .5), (.6, -.22, .4), (.7, -.12, .34)], .026, 'rubber', 'brass', rib=(.14, .035))
    box(.68, -.16, .42, .18, .16, .12, 'red', rot=24, bevel=.03), rivets([(.64, -.18), (.72, -.14)], .485, .016, 'brass')
    # feathers in the band, and what the brim has caught
    feather(.74, .1, 'cream', 'leather', -.42, -.1, .5, 22), feather(.56, .085, 'teal', 'butter', -.44, -.12, .52, 44)
    for x, y, r in ((-.36, -.58, .075), (-.22, -.64, .05), (.3, -.62, .06), (-.5, -.5, .045)):
        rock(x, y, .52, (r, r * .85, r * .7), 'gold', rot=x * 300, jitter=.25)
    poly(star_pts(.09, .016, 4), .62, .012, 'gWhite', x=-.35, y=-.53, bevel=.002)


@item('aspic')
def _():
    # turned out of a fluted mould on to a tin plate; whatever it was poured over is still inside
    lathe([(.9, .0), (.95, .05), (.93, .085), (.82, .06), (.7, .05)], 'drab', axis='z', seg=72), tor(0, 0, .08, .925, .024, 'brass'), cyl(0, 0, .05, .74, .03, 'gun', bevel=.008, seg=64)
    def tier(R, z0, h, n, deep, lean=.8, dent=.0):  # one step of the mould: flutes that close over the top
        bm, g = bmesh.new(), []
        N = n * 14
        prof = [(1, 0), (1.02, .12), (1., .4), (.95, .66), (.86, .86), (.72, .97), (.5, 1.), (.25, 1. - dent * .6), (.02, 1. - dent)]
        for r_, q in [(v.x, v.y) for v in path(prof, 4)]:
            row = []
            for i in range(N):
                a = math.tau * i / N
                f = 1 - deep * (1 - abs(math.cos(a * n / 2)) ** .7) * min(1, max(0, (r_ - .3) * 1.8))
                k = R * r_ * f * (1 - (1 - lean) * q)
                row.append(bm.verts.new((k * math.cos(a), k * math.sin(a), h * q)))
            g.append(row)
        _skin(bm, g)
        return _emit(bm, 'silver', Matrix.Translation((0, -.0, z0)), name='jelly', sharp=180)
    tier(.74, .06, .28, 14, .16)
    tier(.53, .3, .22, 10, .15)
    tier(.3, .49, .16, 8, .12)
    fuse('silver', ([(0, .0, .62), (.09, .1, .68), (.05, .22, .7), (-.06, .22, .68), (-.07, .13, .68)], .075, .02), voxel=.013)  # it is still settling
    # its face, on the front of the middle step
    for s in (-1, 1):
        ball(s * .2, -.4, .5, (.088, .11, .05), 'ink'), ball(s * .2 - .028, -.355, .545, .032, 'gWhite', sub=3), ball(s * .2 + .03, -.445, .54, .016, 'gCyan', sub=3)
        ball(s * .36, -.49, .37, (.07, .042, .02), 'mochi', rot=s * 24, sub=3)
    tube([(-.075, -.52, .455), (0, -.565, .44), (.075, -.52, .455)], .02, 'ink')
    # set into it: a key, coins, a star of carrot, peas
    for i, (a, k) in enumerate(((64, 'c'), (103, 'p'), (141, 's'), (193, 'c'), (347, 's'), (25, 'p'), (218, 'p'), (322, 'c'))):
        t = math.radians(a)
        with at(.63 * math.cos(t), .63 * math.sin(t), .335, rot=a - 90, rx=-20):
            if k == 'c':
                coin(0, 0, .0, .085)
            elif k == 's':
                poly(star_pts(.09, .045), 0, .03, 'syrup', bevel=.008), poly(star_pts(.05, .025), .02, .012, 'butter', bevel=.002)
            else:
                [ball(dx, dy, .01, .038, 'lime', sub=3) for dx, dy in ((-.045, 0), (.04, .02), (0, .06))]
    # beads of quicksilver that rolled away
    for x, y, r in ((-.78, .5, .075), (-.66, .64, .04), (.8, -.46, .07), (.7, -.62, .04), (.86, .3, .045), (-.84, -.34, .05)):
        ball(x, y, .1 + r * .7, (r, r, r * .75), 'silver'), shine(x - r * .3, y + r * .35, .1 + r * 1.4, r * .26, r * .16, 30)
    for x, y, z, a in ((-.3, .27, .52, 42), (.42, .12, .5, -70), (-.12, .14, .65, 40)):
        shine(x, y, z, .07, .018, a)


@item('snapper')
def _():
    # legs, tail
    for x, y, a in ((-.42, .33, 140), (-.42, -.33, -140), (.44, .34, 46), (.44, -.34, -46)):
        t = math.radians(a)
        c, s = math.cos(t), math.sin(t)
        fuse('skinG', ([(x * .8, y * .7, .14), (x + .1 * c, y + .06 * s, .16)], .11, .1), voxel=.018, amp=.03, freq=12)
        for k in (-26, 0, 26):
            q = math.radians(a + k)
            cone(x + .19 * math.cos(q), y + .13 * math.sin(q), .14, .03, .1, 'bone', rot=a + k - 90, seg=12)
    fuse('skinG', ([(.5, 0, .14), (.74, .03, .15), (.94, -.04, .13)], .1, .025), voxel=.016, amp=.03, freq=12)
    for i in range(5):
        cone(.6 + i * .075, .02 - .01 * i, .24 - .02 * i, .04 - .005 * i, .09, 'crust', axis='z', seg=10)
    # shell: a loaf left on the stone for forty years
    fuse('crustD', (.08, 0, .14, (.56, .45, .12)), voxel=.022)
    for i in range(16):
        a = math.tau * i / 16
        with at(.08 + .53 * math.cos(a), .425 * math.sin(a), .17, rot=math.degrees(a) - 90):
            poly([(-.09, -.05), (.09, -.05), (.06, .055), (0, .085), (-.06, .055)], 0, .06, 'crust', bevel=.018)
    fuse('crust', (.08, 0, .2, (.5, .385, .2)), voxel=.022, amp=.03, freq=5)
    for row, w in ((0, .17), (1, .125), (-1, .125)):  # scutes, each risen to a point
        for i in range(4 if row == 0 else 3):
            x = (-.27 + i * .235) if row == 0 else (-.13 + i * .22)
            y = row * .215
            z = .2 + .2 * math.sqrt(max(.05, 1 - ((x - .08) / .52) ** 2 - (y / .42) ** 2))
            with at(x, y, z - .015, ry=(x - .08) * 48, rx=-y * 90):
                poly(circ(w * .72, w * .66, 6), 0, .06, 'batter', bevel=.02), poly(circ(w * .48, w * .42, 6), .04, .04, 'crust', bevel=.014), cone(.015, 0, .1, .036, .1, 'bone', axis='z', seg=10)
    for x, y, r in ((.32, .24, .09), (.42, .14, .06), (-.12, -.31, .07), (.2, -.33, .05)):  # moss, and what grows in it
        fuse('moss', (x, y, .36 - abs(y) * .3, (r, r * .8, .04)), (x + r * .7, y - r * .4, .34 - abs(y) * .3, (r * .6, r * .5, .035)), voxel=.013, amp=.03, freq=18)
    for x, y, r in ((.32, .25, .032), (.39, .19, .024)):
        cyl(x, y, .4, r * .35, .07, 'dough', bevel=.003, seg=12), ball(x, y, .44, (r, r, r * .6), 'pepper', sub=3)
    poly([(-.075, -.035), (.075, -.035), (.075, .035), (-.075, .035)], .4, .02, 'steel', x=-.02, y=.14, rot=24, bevel=.006), rivets([(-.07, .118), (.03, .162)], .416, .012, 'brass')
    # head: a beak like a pair of shears
    fuse('skinG', ([(-.36, 0, .2), (-.54, .01, .24), (-.64, .01, .24)], .13, .15), (-.68, .0, .24, (.15, .17, .13)), voxel=.018, amp=.03, freq=12)
    for s in (-1, 1):
        poly(soft([(-.62, s * .15), (-.76, s * .15), (-.92, s * .07), (-.965, s * .015), (-.88, s * .03), (-.74, s * .05)][::s], 3), .27, .1, 'bone', bevel=.026)
        eye(-.68, s * .1, .34, .042, 'gAmber', 'butter', (-.3, 0), pupil='ink')
        tube([(-.74, s * .15, .36), (-.67, s * .16, .385), (-.6, s * .14, .36)], .018, 'leafD', r_end=.008)
        for k in range(3):
            cone(-.5 - .04 * k, s * (.13 + .005 * k), .3, .018, .06, 'crust', rot=s * -20, seg=8)
    fuse('jam', (-.8, 0, .25, (.1, .035, .02)), voxel=.01)


# ------------------------------------------------------------------ tunings and a patch
@tuning('bothhands', 'drab', 'gun')
def _():
    for s in (-1, 1):  # a blade in either fist, crossed
        with at(s * .02, -.0, .22 + .05 * (s > 0), rot=-s * 38):
            if s > 0:
                ground([(-.03, .02), (-.045, .16), (-.02, .33)], [(.04, .02), (.06, .18), (.05, .36)], 0, .05, 'steel', 'chrome')
            else:
                box(0, .08, .03, .03, .2, .03, 'steel', bevel=.006), box(0, .19, .03, .13, .035, .03, 'steel', bevel=.008)
                for k in (-1, 0, 1):
                    tube([(k * .05, .19, .03), (k * .05, .34, .03)], .014, 'chrome', smooth=False, r_end=.006)
            box(0, 0, .03, .13, .035, .06, 'brass', bevel=.01), tube([(0, -.02, .03), (0, -.26, .03)], .03, 'leather', smooth=False), ball(0, -.28, .03, .036, 'brass')
            fuse('cookie', (0, -.13, .06, (.08, .075, .05)), voxel=.012)
            for k in range(4):
                tube([(-.075, -.085 - k * .03, .06), (0, -.08 - k * .03, .115), (.075, -.085 - k * .03, .06)], .0185, 'cookie')
    for s in (-1, 1):
        poly(rr(.05, .12, .01), .17, .02, 'gAmber', x=s * .27, y=-.02, bevel=.004)


@tuning('promotion', 'navy', 'brass')
def _():
    for i, y in enumerate((-.17, -.06, .05)):
        poly([(-.22, -.06), (0, .06), (.22, -.06), (.22, .005), (0, .125), (-.22, .005)], .17 + .015 * i, .05, 'gold' if i < 2 else 'foil', y=y - .03, bevel=.012)
    poly(star_pts(.115, .05), .24, .05, 'gAmber', y=.2, bevel=.012), poly(star_pts(.06, .026), .27, .02, 'gWhite', y=.2, bevel=.002)
    for s in (-1, 1):  # laurel, made of bay
        for k in range(4):
            a = math.radians(-60 + k * 34)
            veg(s * (.17 + .13 * math.cos(a)), .0 + .28 * math.sin(a) - .02, .16, .34, s * (-30 - k * 12 + 60), 'leaf')


@tuning('sleight', 'plum', 'chrome')
def _():
    # three cups, and what is under none of them
    for i, (x, a, m) in enumerate(((-.15, 24, 'pCream'), (-.0, 4, 'pCream'), (.15, -16, 'pCream'))):
        with at(x, .06 + (.02 if i == 1 else 0), .17 + .02 * i, rot=a):
            poly(rr(.22, .34, .025), 0, .014, m, bevel=.004), seam(rr(.18, .3, .015, 2), .01, 'jam', .005)
            if i == 0:
                poly(soft([(0, -.06), (.055, 0), (0, .06), (-.055, 0)], 1), .014, .01, 'pepper', bevel=.001)
            elif i == 1:
                [ball(p, q, .012, (.028, .028, .008), 'ink', sub=3) for p, q in ((0, .03), (-.03, -.005), (.03, -.005))], box(0, -.04, .012, .012, .05, .008, 'ink', bevel=0)
            else:
                poly(star_pts(.075, .032), .014, .012, 'gAmber', bevel=.002)
    tube([(-.28, -.26, .22), (.02, -.02, .33), (.28, .24, .3)], .017, 'pepper', r_end=.011, smooth=False), tube([(-.18, -.3, .22), (.08, -.05, .33), (.3, .18, .3)], .017, 'pepper', r_end=.011, smooth=False)
    coin(.13, .04, .35, .085, rot=20)
    poly(star_pts(.07, .012, 4), .4, .01, 'gWhite', x=.19, y=.1, bevel=.001)
    for x, y in ((-.24, -.12), (.26, -.18), (-.1, -.28)):
        ball(x, y, .18, .014, 'gViolet', sub=2)


@item('patchhare')
def _():
    def badge():  # a hare at full stretch, a parcel on its back
        fuse('cream', (-.02, -.01, .2, (.17, .085, .05)), (.13, .03, .2, (.1, .085, .05)), (-.17, -.03, .2, (.095, .09, .05)), (.24, .11, .2, (.075, .06, .045)), (.3, .095, .2, (.035, .03, .03)),
             ([(.22, .15, .2), (.12, .25, .2), (-.0, .3, .2)], .03, .02), ([(.2, .14, .2), (.07, .19, .2), (-.05, .2, .2)], .028, .018),
             ([(.16, -.03, .2), (.26, -.1, .2), (.34, -.09, .2)], .032, .02), ([(.12, -.05, .2), (.2, -.15, .2), (.29, -.17, .2)], .03, .018),
             ([(-.2, -.07, .2), (-.28, -.15, .2), (-.35, -.2, .2)], .04, .018), ([(-.14, -.09, .2), (-.2, -.2, .2), (-.29, -.26, .2)], .036, .018), (-.27, .03, .2, (.035, .035, .03)), voxel=.011)
        ball(.255, .125, .242, .013, 'ink', sub=2)
        box(-.05, .115, .225, .15, .1, .06, 'suede', rot=6, bevel=.015), box(-.05, .115, .258, .03, .105, .012, 'twineR', rot=6, bevel=.003)
        for y, w in ((.02, .1), (-.1, .13), (-.19, .09)):
            tube([(-.33 + w * .1, y + .05, .18), (-.33 + w * .1 + w, y + .05, .18)], .007, 'gAmber', smooth=False)
    patch('oliveD', 'pButter', badge)
