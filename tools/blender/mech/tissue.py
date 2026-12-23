"""Living tissue for the later frames: chili pepper, dried rations, truffle and citrus."""
from hs import S, TAU, V, aim, at, emit, fbm, hull, lathe, vnoise
from organic import blob, fan, path, taper
import math
import random

import bmesh
import numpy as np


def envelope(u, ends, fat):
    if u < fat:
        return ends[0] + (1 - ends[0]) * math.sin(u / fat * math.pi / 2)
    return ends[1] + (1 - ends[1]) * math.sin((1 - u) / (1 - fat) * math.pi / 2)


def muscle(pts, w, t, out, mat, ends=(.35, .25), fat=.45, step=.09, seg=18, shape=None, attr=None, sq=.92):
    """A solid strand along pts. w, t: half width and half thickness; out: where its broad face looks, a direction or a function of the position.

    shape(a, u, d) scales the cross-section at angle a, part u of the way, d metres along. attr gives the material's two values there.
    Returns a function (u, a) -> point and outward direction, for laying things on top. a is 90 degrees on the broad face.
    """
    q = path(pts, step)
    n, seg = len(q), max(8, round(seg * .6)) if S.lite else seg
    d, frames = [0.], []
    for a, b in zip(q, q[1:]):
        d.append(d[-1] + (b - a).length)
    for i, p in enumerate(q):
        tan = (q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized()
        o = V(out(p) if callable(out) else out)
        o = (o - tan * o.dot(tan)).normalized()
        frames.append((p, tan.cross(o), o))

    def pos(i, a):
        p, x, o = frames[i]
        u, c, s = i / (n - 1), math.cos(a), math.sin(a)
        k = envelope(u, ends, fat) * (shape(a, u, d[i]) if shape else 1)
        return p + x * (math.copysign(abs(c) ** sq, c) * w * k) + o * (math.copysign(abs(s) ** sq, s) * t * k)
    bm, rings, one, two = bmesh.new(), [], [], []
    for i in range(n):
        rings.append([bm.verts.new(pos(i, TAU * j / seg)) for j in range(seg)])
        for j in range(seg):
            v = attr(TAU * j / seg, i / (n - 1), d[i]) if attr else (0, 0)
            one.append(v[0])
            two.append(v[1])
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bm.verts.index_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, mat, attrs={'crust': np.array(one), 'deep': np.array(two)})

    def spot(u, a):
        i = min(n - 1, max(0, round(u * (n - 1))))
        p = pos(i, a)
        _, x, o = frames[i]
        return p, (x * (math.cos(a) / w) + o * (math.sin(a) / t)).normalized()
    return spot


# ------------------------------------------------------------------ chili
def pepper(pts, w, t, out=(0, -1, 0), seed=0, lobes=3, ends=(.4, .2), fat=.4, char=(0, 0), step=.09):
    """One pepper as a muscle: taut, with shallow furrows between its lobes. char: how burnt it is at either end."""
    def shape(a, u, d):
        f = max(0, 1 - abs(math.sin((a - .3) * lobes / 2)) * 2.4)
        return (1 - .15 * f) * (1 + .035 * math.sin(d * 7 + seed) + .02 * math.sin(d * 15 + a * 2 + seed * 2))
    return muscle(pts, w, t, out, 'chili', ends, fat, step, 22, shape, lambda a, u, d: (char[0] * max(0, 1 - u / .4) + char[1] * max(0, 1 - (1 - u) / .4), 0))


def bundle(pts, w, t, out=(0, -1, 0), seed=0, n=3, spread=1., **k):
    """Peppers side by side, the middle one on top."""
    q = [V(p) for p in pts]
    for i in range(n):
        e = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        p = []
        for j, c in enumerate(q):
            tan = (q[min(j + 1, len(q) - 1)] - q[max(j - 1, 0)]).normalized()
            o = V(out(c) if callable(out) else out)
            o = (o - tan * o.dot(tan)).normalized()
            m = .45 + .55 * math.sin(math.pi * (j + .5) / len(q))
            p.append(c + tan.cross(o) * (e * w * .62 * spread * m) - o * (abs(e) ** 1.5 * t * .5))
        pepper(p, w * 1.15 / n ** .8, t * .86, out, seed + i * 3.1, **k)


def seeds(spots, size=.055, seed=0):
    """Flat round seeds, one per (position, direction)."""
    rnd, bm, tint = random.Random(seed), bmesh.new(), []
    seg = 5 if S.lite else 8
    for p, n in spots:
        n = (V(n).normalized() + V([rnd.uniform(-.35, .35) for _ in range(3)])).normalized()
        x = n.orthogonal().normalized()
        y, r, c = n.cross(x), size * rnd.uniform(.82, 1.15), rnd.random()
        rows = [[bm.verts.new(V(p) - n * r * .25)]]
        for k, h in ((.92, -.05), (1, .16), (.62, .4)):
            rows.append([bm.verts.new(V(p) + (x * math.cos(TAU * j / seg) * 1.12 + y * math.sin(TAU * j / seg)) * k * r + n * h * r) for j in range(seg)])
        rows.append([bm.verts.new(V(p) + n * r * .46)])
        tint += [c] * sum(len(q) for q in rows)
        for a, b in zip(rows, rows[1:]):
            for j in range(seg):
                bm.faces.new(list(dict.fromkeys((a[j % len(a)], a[(j + 1) % len(a)], b[(j + 1) % len(b)], b[j % len(b)]))))
    bm.verts.index_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, 'seed', attrs={'crust': np.array(tint)})


def split(pts, w, t, out=(0, -1, 0), seed=0, n=40, size=.06, ends=(.2, .1), arc=62):
    """The inside of a pepper: pale ribs with seeds crowded between them."""
    ribs = 3

    def shape(a, u, d):
        return 1 + .16 * (abs(math.sin((a + .5) * ribs + math.sin(d * 3 + seed) * .4)) - .5) + .05 * math.sin(d * 11 + a * 3 + seed)
    spot = muscle(pts, w, t, out, 'membrane', ends, .45, .08, 24, shape)
    rnd, spots = random.Random(seed), []
    for _ in range(n * 30):
        if len(spots) >= n * (.6 if S.lite else 1):
            break
        u, a = rnd.uniform(.12, .86), math.radians(90 + rnd.gauss(0, .5) * arc)
        p, d = spot(u, a)
        if all((p - q).length > size * 1.5 for q, _ in spots):
            spots.append((p + d * size * .1, d))
    seeds(spots, size, seed)


def calyx(p, d, r, L=.4, n=5, seed=0, flare=.3, squash=1., up=(0, -1, 0), cap=.35):
    """The green collar of a stem gripping a muscle: a fibrous ring with pointed lobes that lie along d and curl up at their tips."""
    rnd = random.Random(seed)
    with aim(p, V(p) + V(d), up=up):
        m = 9 if S.lite else 16
        ring = lambda k, z: [(r * k * math.cos(TAU * i / m) * (1 + .03 * math.sin(i * 5 + seed)), r * k * squash * math.sin(TAU * i / m) * (1 + .03 * math.sin(i * 5 + seed)), z) for i in range(m)]
        from hs import loft
        loft([ring(.92, -cap * r), ring(1.1, -cap * r * .7), ring(1.14, 0), ring(1.02, r * .14)], 'stem', .012)
        for i in range(n):
            a = TAU * (i + rnd.uniform(-.15, .15)) / n + seed
            e = V((math.cos(a), math.sin(a) * squash, 0))
            h, f = L * rnd.uniform(.75, 1.2), flare * rnd.uniform(.5, 1.3) * r
            muscle([e * r * .98 + V((0, 0, -cap * r * .4)), e * r * 1.05 + V((0, 0, h * .3)), e * (r * 1.04 + f * .25) + V((0, 0, h * .7)), e * (r * 1.02 + f) + V((0, 0, h))], r * TAU / n * .46, .05, e, 'stem', (1, .04), .12, .1, 10)


def coals(c, rad, n=12, r=.14, seed=0, face=(0, -1, 0)):
    """Lumps of charcoal heaped in a grate."""
    rnd, c, f = random.Random(seed), V(c), V(face).normalized()
    for q in fan(n, seed):
        if q.dot(f) > -.25:
            blob(c + V([q[i] * rad[i] for i in range(3)]), r * rnd.uniform(.75, 1.2), 'rind', (1, 1, rnd.uniform(.7, 1)), .3, rnd.random() * 99, 2)


# ------------------------------------------------------------------ rations
def fibres(pts, w, t, out=(0, -1, 0), seed=0, n=11, r=None, twist=.24, ends=(.4, .3), fat=.45, frayed=0):
    """Dried meat: strands twisted round a core like the lay of a rope."""
    rnd, q = random.Random(seed), path(pts, .11)
    m = len(q)
    muscle(pts, w * .72, t * .72, out, 'jerky', ends, fat, .14, 12)
    r = r or math.sqrt(w * t) * 2.3 / n
    if S.lite:
        n, r = round(n * .75), r * 1.3
    for i in range(n):
        a0, w1, line = TAU * i / n + rnd.uniform(-.2, .2), rnd.uniform(.84, 1.08), []
        for j, p in enumerate(q):
            u = j / (m - 1)
            tan = (q[min(j + 1, m - 1)] - q[max(j - 1, 0)]).normalized()
            o = V(out(p) if callable(out) else out)
            o = (o - tan * o.dot(tan)).normalized()
            a, k = a0 + twist * TAU * (u - .5) + .1 * math.sin(u * 9 + i), envelope(u, ends, fat) * w1
            line.append(p + tan.cross(o) * (math.cos(a) * (w - r * .6) * k) + o * (math.sin(a) * (t - r * .6) * k))
        taper(line[::2] + ([line[-1]] if m % 2 == 0 else []), r * rnd.choice((.62, .85, 1.1, 1.4)) * rnd.uniform(.9, 1.1), r * rnd.uniform(.5, .9), 'jerky', 8, .13, .3, i + seed)
    for i in range(frayed):  # a few snapped ends standing off
        j = rnd.randrange(2, m - 3)
        a = rnd.uniform(0, TAU)
        tan = (q[j + 1] - q[j - 1]).normalized()
        o = tan.orthogonal().normalized()
        e = o * math.cos(a) + tan.cross(o) * math.sin(a)
        taper([q[j] + e * w * .8, q[j] + e * w * 1.02 + tan * .12, q[j] + e * w * 1.3 + tan * .2], r * .5, r * .12, 'jerky', 5, .08)


def ration(outline, t, x=0, y=0, z=0, seed=0, flake=.055, rim=True):
    """A block of pressed grain in the XZ plane, facing -Y: oat flakes and split grains baked into a tile."""
    from hs import slab
    from curved import area
    slab(outline, t, 'oat', .03, .012, x=x, y=y, z=z)
    rnd, o = random.Random(seed), [V(p) for p in outline]
    u0, u1, v0, v1 = min(p.x for p in o), max(p.x for p in o), min(p.y for p in o), max(p.y for p in o)
    bm, tint, near = bmesh.new(), [], []
    if S.lite:
        flake *= 1.5
    want, tries = int(abs(area([tuple(p) for p in o])) / (flake * flake * 1.5)), 0
    while len(near) < want and tries < want * 12:
        tries += 1
        p, odd = V((rnd.uniform(u0, u1), rnd.uniform(v0, v1))), False
        edge = 9.
        for a, b in zip(o, o[1:] + o[:1]):
            if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
                odd = not odd
            k = max(0, min(1, (p - a).dot(b - a) / max(1e-9, (b - a).length_squared)))
            edge = min(edge, (p - a.lerp(b, k)).length)
        if not odd or edge < flake * .5 or any((p - q).length < flake * .85 for q in near[-250:]):
            continue
        near.append(p)
        n = V((rnd.uniform(-.4, .4), -1, rnd.uniform(-.4, .4))).normalized()
        e = n.orthogonal().normalized()
        a = rnd.random() * TAU
        e, f = e * math.cos(a) + n.cross(e) * math.sin(a), n.cross(e * math.cos(a) + n.cross(e) * math.sin(a))
        c, L, h = V((x + p.x, y - t + .004, z + p.y)), flake * rnd.uniform(.8, 1.25), flake * rnd.uniform(.3, .5)
        top = bm.verts.new(c + n * h)
        ring = [bm.verts.new(c + e * math.cos(TAU * j / 6) * L + f * math.sin(TAU * j / 6) * L * .62 - n * .01) for j in range(6)]
        mid = [bm.verts.new(c + e * math.cos(TAU * j / 6) * L * .7 + f * math.sin(TAU * j / 6) * L * .44 + n * h * .8) for j in range(6)]
        for j in range(6):
            bm.faces.new((ring[j], ring[(j + 1) % 6], mid[(j + 1) % 6], mid[j]))
            bm.faces.new((mid[j], mid[(j + 1) % 6], top))
        tint += [rnd.random()] * 13
    bm.verts.index_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, 'oat', attrs={'crust': np.array(tint)})


def boot(a, b, r0, r1, seed=0, folds=6, mat='leather', up=(0, -1, 0)):
    """A wrinkled sleeve of fruit leather round a joint."""
    L = (V(b) - V(a)).length
    with aim(a, b, up=up):
        prof = []
        m = folds * 2
        for i in range(m + 1):
            u = i / m
            prof.append(((r0 + (r1 - r0) * u) * (1 + (.11 if i % 2 else -.05) + .03 * math.sin(i * 2.1 + seed)), L * u))
        lathe(prof, mat, 20)


# ------------------------------------------------------------------ truffle
def lump(c, rad, cut=(0, -1, 0), seed=0, depth=.3, sub=4):
    """A truffle built into the frame: warty rind, sliced open on one side so that the veined flesh shows. depth: how much is cut off, as a part of its radius."""
    c, rad, d = V(c), V(rad) if hasattr(rad, '__len__') else V((rad,) * 3), V(cut).normalized()
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=max(2, sub - (1 if S.lite else 0)), radius=1)
    co = np.array([v.co for v in bm.verts])
    k = 1 + .32 * (fbm(co * 1.5 + seed * 3.7 + 9, 2) - .5) + .14 * (fbm(co * 5.5 + seed, 2) - .5)
    p = co * k[:, None]
    h = p @ np.array(d)
    lim = 1 - depth
    over = np.clip(h - lim, 0, None)
    p = p - np.outer(over, np.array(d)) * .96
    crust = np.where(h < lim - .02, 1., 0.)
    for v, q in zip(bm.verts, p):
        v.co = V((q[0] * rad[0], q[1] * rad[1], q[2] * rad[2]))
    # the flesh gets its own part, so that its edge stays crisp
    bm.verts.index_update()
    flat = [f for f in bm.faces if all(crust[v.index] < .5 for v in f.verts)]
    flesh, seen = bmesh.new(), {}
    for f in flat:
        for v in f.verts:
            if v.index not in seen:
                seen[v.index] = flesh.verts.new(v.co)
        flesh.faces.new([seen[v.index] for v in f.verts])
    bmesh.ops.delete(bm, geom=flat, context='FACES')
    with at(*c):
        emit(bm, 'rind', attrs=None)
        if flesh.faces:
            emit(flesh, 'truffle')
        else:
            flesh.free()


def flesh(pts, w, t, out=(0, -1, 0), seed=0, ends=(.45, .35), fat=.45):
    """Truffle as muscle: dense, veined, and grown over with rind along its edges."""
    lum = lambda a, u, d: 1 + .08 * math.sin(d * 5 + a * 2 + seed) + .06 * math.sin(d * 9 - a * 3 + seed * 2)
    spot = muscle(pts, w, t, out, 'truffle', ends, fat, .09, 22, lum)
    rnd = random.Random(seed)
    for s in (0, math.pi):
        for i in range(7 if not S.lite else 4):
            p, d = spot((i + .6) / 7.4 if not S.lite else (i + .6) / 4.4, s + rnd.uniform(-.3, .3))
            blob(p - d * .02, min(w, t) * rnd.uniform(.3, .46), 'rind', (1, 1, 1), .4, rnd.random() * 99, 2)
    return spot


def gills(root, rim, n, d0, d1, out=(0, 0, -1), mat='gill', thick=.02, seed=0):
    """Mushroom gills: thin blades standing between two curves, hanging down along out. d0, d1: how deep they are at the root and at the rim."""
    from hs import curve
    rnd, o = random.Random(seed), V(out).normalized()
    if S.lite:
        n, thick = round(n * .6), thick * 1.6
    ev = lambda pts, k: (lambda q: q[min(len(q) - 1, round(k * (len(q) - 1)))])(curve(pts, .02))
    bm = bmesh.new()
    m = 5
    for i in range(n):
        k = (i + .5) / n + rnd.uniform(-.12, .12) / n
        a, b = ev(root, min(1, max(0, k))), ev(rim, min(1, max(0, k)))
        x = (b - a).normalized()
        s = x.cross(o).normalized() * thick * rnd.uniform(.7, 1.2)
        long = 1 if i % 2 == 0 else rnd.uniform(.5, .75)
        rows = []
        for j in range(m + 1):
            u = 1 - long * (1 - j / m)
            h = (d0 + (d1 - d0) * u) * (.35 + .65 * math.sin(math.pi * min(1, .25 + u * .62))) * (1 if j < m else .4)
            p = a.lerp(b, u)
            rows.append([bm.verts.new(p + s), bm.verts.new(p - s), bm.verts.new(p + o * h - s * .4), bm.verts.new(p + o * h + s * .4)])
        for r, q in zip(rows, rows[1:]):
            for j in range(4):
                bm.faces.new((r[j], r[(j + 1) % 4], q[(j + 1) % 4], q[j]))
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, mat)


def threads(pts, n=5, spread=.12, r=.03, seed=0, mat='gill', fork=1):
    """Pale root threads that follow one path, wander apart and fork."""
    rnd = random.Random(seed)
    for i in range(n if not S.lite else math.ceil(n * .6)):
        o = V([rnd.gauss(0, 1) for _ in range(3)]) * spread
        q = [V(p) + o * (.35 + .65 * j / (len(pts) - 1)) + V([rnd.gauss(0, 1) for _ in range(3)]) * spread * .35 for j, p in enumerate(pts)]
        taper(q, r * rnd.uniform(.8, 1.3), r * .25, mat, 7, .12, .3, i + seed)
        for _ in range(fork):
            j = rnd.randrange(1, max(2, len(q) - 1))
            e = V([rnd.gauss(0, 1) for _ in range(3)]).normalized()
            taper([q[j], q[j] + e * spread * 1.2, q[j] + e * spread * 2.2 + (q[-1] - q[0]).normalized() * spread * 2], r * .6, r * .12, mat, 5, .1)


def cushion(c, rad, seed=0, n=16):
    """A pad of moss."""
    rnd, c = random.Random(seed), V(c)
    for i in range(n if not S.lite else n // 2):
        a, k = rnd.random() * TAU, math.sqrt(rnd.random())
        blob(c + V((rad[0] * k * math.cos(a), rad[1] * k * math.sin(a), rad[2] * (1 - k) * .6)), min(rad[0], rad[1]) * rnd.uniform(.22, .42), 'moss', (1, 1, .6), .35, rnd.random() * 99, 2)


# ------------------------------------------------------------------ citrus
def wedge(r0, r1, a0, a1, h, gap=.02, y=0, mat='pulp', flat=1.):
    """One segment of a slice in the XZ plane, facing -Y: a cushion between two radii and two angles (degrees)."""
    a0, a1 = math.radians(a0), math.radians(a1)
    nr, na = (5, 5) if S.lite else (9, 9)
    bm, one, two, rows = bmesh.new(), [], [], []
    for i in range(nr + 1):
        row = []
        for j in range(na + 1):
            u, v = i / nr, j / na
            r = r0 + (r1 - r0) * u
            g = min(.45, gap / max(r * (a1 - a0), .03))
            a = a0 + (a1 - a0) * (g + v * (1 - 2 * g))
            edge = (4 * v * (1 - v)) ** .42 * (min(1, u * 5) ** .5) * (min(1, (1 - u) * 6) ** .5)
            rr = r - .1 * (r1 - r0) * (2 * v - 1) ** 4 * u  # rounded outer corners
            row.append(bm.verts.new((rr * math.cos(a), y - h * edge * flat, rr * math.sin(a))))
            one.append(u)
            two.append(v)
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(na):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bm.verts.index_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.y for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    emit(bm, mat, attrs={'crust': np.array(one), 'deep': np.array(two)})


def segment(pts, w, t, out=(0, -1, 0), seed=0, ends=(.2, .15), fat=.5, skin=True):
    """A peeled citrus segment as a muscle: juice sacs running outwards under a clear skin, with pith along its inner edge."""
    muscle(pts, w, t, out, 'pulp', ends, fat, .08, 20, lambda a, u, d: 1 + .02 * math.sin(d * 13 + seed), lambda a, u, d: (.6 + .24 * math.cos(a), d * .8 + .07 * math.cos(a) + seed))
    if skin:
        for s in (0, math.pi):  # pith seams on both edges
            q = path(pts, .1)
            n, line = len(q), []
            for i, p in enumerate(q):
                tan = (q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized()
                o = V(out(p) if callable(out) else out)
                o = (o - tan * o.dot(tan)).normalized()
                k = envelope(i / (n - 1), ends, fat)
                line.append(p + tan.cross(o) * (math.cos(s) * w * k * .98) - o * t * k * .1)
            taper(line[::2] if len(line) > 5 else line, w * .15, w * .1, 'pith', 7, .12, .2, seed + s)


def padding(p, d, r, L, seed=0, mat='pith', squash=1., up=(0, -1, 0)):
    """A thick, uneven collar of pith round a joint."""
    from hs import loft
    with aim(p, V(p) + V(d), up=up):
        m = 12 if S.lite else 26
        rows = []
        for k, z in ((.86, 0), (1.04, .08), (1.1, .3), (1.04, .55), (1.1, .78), (1., .95), (.84, 1)):
            rows.append([((r * k * (1 + .05 * math.sin(i * 1.9 + z * 5 + seed) + .03 * math.sin(i * 4.3 + seed))) * math.cos(TAU * i / m), (r * k * squash * (1 + .05 * math.sin(i * 1.9 + z * 5 + seed) + .03 * math.sin(i * 4.3 + seed))) * math.sin(TAU * i / m), z * L) for i in range(m)])
        loft(rows, mat, .0)


# ------------------------------------------------------------------ a hand they share
def fist(L, plate='soot', tip='steel', palm='dark', k=1.):
    """Four armoured fingers and a thumb, closed round a bar that runs along x, .62 past the wrist at L."""
    from hs import box, cyl, slab
    with at(0, 0, L, s=k), at(0, 0, -L):
        hull([(x, y, z) for x, y, z in ((-.24, -.16, L + .06), (.24, -.16, L + .06), (-.3, -.24, L + .46), (.3, -.24, L + .46), (-.22, .18, L + .06), (.22, .18, L + .06), (-.27, .16, L + .4), (.27, .16, L + .4))], palm, .025, 1)
        slab([(-.17, -.2), (.17, -.2), (.29, .02), (.22, .2), (-.22, .2), (-.29, .02)], .09, plate, .04, .014, y=-.19, z=L + .26)
        box(0, -.3, L + .25, .2, .03, .1, palm, .01)
        for i in range(4):
            x = -.234 + i * .156
            for p, q, r, m in (((x, -.2, L + .44), (x, -.31, L + .66), .07, plate), ((x, -.31, L + .66), (x, -.13, L + .85), .066, plate), ((x, -.13, L + .85), (x, .12, L + .81), .058, tip)):
                with aim(p, q):
                    d = (V(q) - V(p)).length
                    hull([(u, v, w) for w, c in ((.02, .9), (d * .5, 1.08), (d - .01, .82)) for u in (-r * c, r * c) for v in (-r * c, r * c * .8)], m, .014)
                cyl(*p, r * .95, r * 2.15, 'gun', 'x', .006, 12)
            with aim((x, .12, L + .81), (x, .2, L + .62)):
                hull([(u, v, w) for w, c in ((0, 1), (.2, .25)) for u in (-.05 * c, .05 * c) for v in (-.05 * c, .05 * c)], 'gun', .008)
        for p, q, r, m in (((-.28, .02, L + .2), (-.4, .24, L + .4), .078, 'gun'), ((-.4, .24, L + .4), (-.2, .34, L + .62), .07, plate)):
            with aim(p, q):
                d = (V(q) - V(p)).length
                hull([(u, v, w) for w, c in ((0, .9), (d * .5, 1.08), (d, .68)) for u in (-r * c, r * c) for v in (-r * c, r * c)], m, .012)
