"""Fruit tissue for the mechs: berry clusters, bramble, leaves and wing skin. Used by the Berry frame and its weapons."""
from hs import S, TAU, V, aim, at, emit, fbm, lathe, tube, vnoise
import math
import random

import bmesh
import numpy as np
from mathutils import Matrix


def blob(c, r, mat, squash=(1, 1, 1), bumps=0, seed=0, sub=3, hollow=None):
    """A smooth ball, slightly uneven. hollow: direction of a shallow dimple."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=max(1, sub - (1 if S.lite else 0)), radius=1)
    co = np.array([v.co for v in bm.verts])
    k = 1 + bumps * (fbm(co * 1.6 + seed * 3.7 + 9, 2) - .5) * 2
    if hollow is not None:
        d = co @ np.array(V(hollow).normalized())
        k = k - .22 * np.clip((d - .72) / .28, 0, 1) ** 1.5
    for v, q, m in zip(bm.verts, co, k):
        v.co = V(q * m * r * np.array(squash))
    with at(*c):
        emit(bm, mat)


def fan(n, seed=0):
    """n directions spread evenly over a sphere."""
    out = []
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996 + seed
        out.append(V((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)))
    return out


def blackberry(c, rad, n=30, seed=0, face=None, cover=-.35, core=True):
    """A cluster of juice-filled beads over a glowing core. face: only this side is built, the rest is hidden by the frame."""
    rnd = random.Random(seed)
    c, rad = V(c), V(rad) if hasattr(rad, '__len__') else V((rad,) * 3)
    mean = sum(rad) / 3
    if core:
        blob(c, 1, 'juice', [k * .84 for k in rad], sub=3)
    f = V(face).normalized() if face else None
    for d in fan(n, seed):
        if f and d.dot(f) < cover:
            continue
        r = mean * 1.82 / math.sqrt(n) * rnd.uniform(.9, 1.1)
        p = V([d[i] * (rad[i] - r * .18) for i in range(3)])
        blob(c + p, r, 'berry', bumps=.03, seed=rnd.random() * 99)


def blueberry(c, r, look=(0, -1, .3), seed=0):
    """Waxy skin and the little crown at the blossom end."""
    d = V(look).normalized()
    blob(c, r, 'blue', bumps=.02, seed=seed, hollow=d)
    with at(*c, m=d.to_track_quat('Z', 'Y').to_matrix().to_4x4()):
        n = 5
        bm = bmesh.new()
        for i in range(n):
            a = TAU * (i + .5) / n + seed
            q = [(.20, -.52, .80), (.20, .52, .80), (.40, .30, 1.0), (.50, 0, 1.06), (.40, -.30, 1.0)]
            vs = [bm.verts.new((r * (x * math.cos(a) - y * .55 * math.sin(a)), r * (x * math.sin(a) + y * .55 * math.cos(a)), r * z)) for x, y, z in q]
            bm.faces.new(vs)
        g = bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=r * .07)
        del g
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        emit(bm, 'blue')


def path(pts, step):
    from hs import curve
    return curve(pts, step * (1.7 if S.lite else 1))


def taper(pts, r0, r1, mat, seg=10, step=.12, knots=0, seed=0, attrs=None, power=1):
    """A tube that thins out along its path; knots swells it at uneven intervals like a plant stem."""
    q = path(pts, step)
    if S.lite:
        seg = max(5, round(seg * .7))
    bm = bmesh.new()
    t = (q[1] - q[0]).normalized()
    nrm = t.orthogonal().normalized()
    rings, n = [], len(q)
    for i, p in enumerate(q):
        t = (q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        b = t.cross(nrm)
        k = i / (n - 1)
        r = r0 + (r1 - r0) * k ** power
        if knots:
            r *= 1 + knots * (max(0, math.sin(k * n * step * 5.2 + seed)) ** 6 + .5 * (float(vnoise(np.array([[k * 9 + seed, seed, 0.]]))[0]) - .5))
        rings.append([bm.verts.new(p + (nrm * math.cos(TAU * j / seg) + b * math.sin(TAU * j / seg)) * r) for j in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, mat)
    return q


def thorn(p, d, L, r, lean=(0, 0, 0)):
    """A hooked thorn growing out of p along d."""
    d = V(d).normalized()
    a, b = V(p), V(p) + d * L * .55 + V(lean) * L * .12
    taper([a - d * r * .4, a + d * L * .18, b, V(p) + d * L + V(lean) * L * .45], r, r * .06, 'thorn', 7, L / 5, power=.8)


def bramble(pts, r0, r1, thorns=8, seed=0, size=.32, skip=.06):
    """A woody runner with hooked thorns all the way along."""
    rnd = random.Random(seed)
    q = taper(pts, r0, r1, 'vine', 10, .1, .22, seed)
    n = len(q)
    for i in range(thorns):
        k = skip + (1 - skip * 1.6) * (i + rnd.uniform(.25, .75)) / thorns
        j = min(n - 2, max(1, int(k * (n - 1))))
        t = (q[j + 1] - q[j - 1]).normalized()
        a = i * 2.4 + rnd.uniform(-.4, .4)
        u = t.orthogonal().normalized()
        d = u * math.cos(a) + t.cross(u) * math.sin(a)
        r = r0 + (r1 - r0) * k
        thorn(q[j] + d * r * .7, d - t * .15, size * rnd.uniform(.75, 1.2) * (.55 + .45 * r / r0), r * .62, t)
    return q


def leaf(p, tip, face, size=.6, seed=0, cup=.18, mat='leaf'):
    """A serrated bramble leaf from its stalk at p towards tip; face is the way its upper side looks."""
    p, x = V(p), (V(tip) - V(p)).normalized()
    z = (V(face) - x * V(face).dot(x)).normalized()
    y = z.cross(x)
    nu, nv = (12, 6) if not S.lite else (8, 4)
    bm = bmesh.new()
    rows, vals = [], []
    for i in range(nu + 1):
        u = i / nu
        w = (math.sin(math.pi * min(1, u * 1.02) ** .72) ** .85) * .44 * (1 if i % 2 else .84) if 0 < i < nu else .012
        row = []
        for j in range(-nv, nv + 1):
            v = j / nv
            h = cup * abs(v) ** 1.4 * w * 2 - .16 * u * u + .035 * math.sin(u * 17 + abs(v) * 5) * abs(v)
            fwd = u + (.05 if i % 2 else -.01) * abs(v)
            row.append(bm.verts.new(p + (x * fwd + y * v * w + z * h) * size))
            vals.append(abs(v))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(len(a) - 1):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    top = bm.faces[:]
    bmesh.ops.solidify(bm, geom=top, thickness=size * .012)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    n = len(bm.verts)
    emit(bm, mat, attrs={'crust': np.resize(np.array(vals, np.float32), n)})
    taper([p - x * size * .3, p, p + x * size * .5 - z * size * .02, p + x * size * .96 - z * size * .15], size * .028, size * .006, 'vine', 6, size / 6)


class Web:
    """Wing skin stretched between fingers that fan out from one joint, like a bat's hand. The hem is scalloped and torn."""

    def __init__(self, fingers, out=(0, -1, 0), sag=.34, billow=.12, seed=0):
        self.out, self.sag, self.billow, self.seed = V(out).normalized(), sag, billow, seed
        self.fingers = [self.even(f) for f in fingers]

    @staticmethod
    def even(pts, n=33):
        from hs import curve
        q = curve(pts, .05)
        d = [0]
        for a, b in zip(q, q[1:]):
            d.append(d[-1] + (b - a).length)
        out, j = [], 0
        for i in range(n):
            t = d[-1] * i / (n - 1)
            while j < len(q) - 2 and d[j + 1] < t:
                j += 1
            out.append(q[j].lerp(q[j + 1], min(1, max(0, (t - d[j]) / max(1e-6, d[j + 1] - d[j])))))
        return out

    def on(self, i, t):
        f = self.fingers[i]
        t = min(1, max(0, t)) * (len(f) - 1)
        j = min(len(f) - 2, int(t))
        return f[j].lerp(f[j + 1], t - j)

    def at(self, i, s, t):
        """s: across, from finger i to the next. t: from the joint to the hem."""
        t *= 1 - self.sag * (4 * s * (1 - s)) ** .8
        a, b = self.on(i, t), self.on(i + 1, t)
        return a.lerp(b, s) + self.out * self.billow * (b - a).length * math.sin(math.pi * s)

    def skin(self, thick=.03, holes=(0, 1, 1, 0), tatter=.09):
        ns, nt = (9, 12) if S.lite else (18, 24)
        for w in range(len(self.fingers) - 1):
            rnd = random.Random(self.seed * 31 + w)
            gone = [(rnd.uniform(.3, .7), rnd.uniform(.6, .84), rnd.uniform(.045, .085)) for _ in range(holes[w % len(holes)])]
            bm = bmesh.new()
            g, col, mid = {}, [], []
            for side in (0, 1):
                for i in range(ns + 1):
                    k = .15 if i in (0, ns) else 1
                    rag = 1 - tatter * k * float(fbm(np.array([[i * .55 + self.seed * 3.1, w * 7.7, 0.]]), 3)[0] * 1.6)
                    for j in range(nt + 1):
                        s, t = i / ns, .03 + .97 * j / nt * rag
                        for hs_, ht, hr in gone:  # push the mesh open around each hole
                            d = math.hypot(s - hs_, (t - ht) * 1.3)
                            if d < hr * 2.4:
                                m = (hr + d / (hr * 2.4) * hr * 1.4) / max(d, 1e-4)
                                s, t = hs_ + (s - hs_) * m, ht + (t - ht) * m
                        s, t = min(1, max(0, s)), min(1, max(.02, t))
                        g[side, i, j] = bm.verts.new(self.at(w, s, t) + self.out * thick * (1 - .55 * t) * (.5 if side else -.5))
                        col.append(t)
                        mid.append(1 - abs(2 * s - 1))
            keep = {(i, j) for i in range(ns) for j in range(nt) if not any(math.hypot((i + .5) / ns - a, ((j + .5) / nt - b) * 1.3) < c for a, b, c in gone)}
            for i, j in keep:
                q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                bm.faces.new([g[1, a, b] for a, b in q])
                bm.faces.new([g[0, a, b] for a, b in q[::-1]])
                for k, nb in enumerate(((i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j))):
                    if nb not in keep:
                        a, b = q[k], q[(k + 1) % 4]
                        bm.faces.new((g[0, a[0], a[1]], g[0, b[0], b[1]], g[1, b[0], b[1]], g[1, a[0], a[1]]))
            bm.verts.index_update()
            used = np.array([bool(v.link_faces) for v in bm.verts])
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            emit(bm, 'skin', attrs={'crust': np.array(col, np.float32)[used], 'deep': np.array(mid, np.float32)[used]})

    def vein(self, w, s0=.5, s1=.5, t0=.08, t1=.9, r=.04, twigs=4, mat='juice', seed=0):
        """A vein down one panel with side twigs, thick enough to show on both faces."""
        rnd = random.Random(seed + self.seed * 17 + w)
        run = lambda k: (s0 + (s1 - s0) * k + .05 * math.sin(k * 6 + seed + w), t0 + (t1 - t0) * k)
        taper([self.at(w, *run(k / 7)) for k in range(8)], r, r * .3, mat, 7, .16)
        for i in range(twigs):
            k = (i + .5) / (twigs + .5)
            s, t = run(k)
            for side in (-1, 1):
                L = rnd.uniform(.2, .36)
                p = [(min(.96, max(.04, s + side * L * f)), min(.97, t + L * (.5 * f + .35 * f * f))) for f in (0, .35, .7, 1)]
                taper([self.at(w, *q) for q in p], r * .55, r * .16, mat, 5, .16)

    def bones(self, r0=.1, r1=.03, mat='tendon', skip=()):
        """Glossy tendons along the fingers, thicker at the joint and swollen at the knuckles."""
        for i, f in enumerate(self.fingers):
            if i not in skip:
                taper(f[::4], r0, r1, mat, 12, .12, .3, i * 1.7 + self.seed)


# ------------------------------------------------------------------ sushi
def salmon(pts, w, t, out=(0, -1, 0), seed=0, ends=(.35, .25), fat=.5, skew=.55, step=.09):
    """A muscle cut like sashimi: broad, rounded, with white fat lines slanting from a seam along its middle.

    pts: its path. w, t: half width and half thickness. out: where the broad face looks, a direction or a function of the position.
    """
    q = path(pts, step)
    n, seg = len(q), 10 if S.lite else 18
    d = [0.]
    for a, b in zip(q, q[1:]):
        d.append(d[-1] + (b - a).length)
    L, bm, rings, cr, dp = d[-1], bmesh.new(), [], [], []
    for i, p in enumerate(q):
        tan = (q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized()
        o = V(out(p) if callable(out) else out)
        o = (o - tan * o.dot(tan)).normalized()
        x, u = tan.cross(o), i / (n - 1)
        k = ends[0] + (1 - ends[0]) * math.sin(min(1, u / fat) * math.pi / 2) if u < fat else ends[1] + (1 - ends[1]) * math.sin(min(1, (1 - u) / (1 - fat)) * math.pi / 2)
        r = []
        for j in range(seg):
            a = TAU * j / seg
            c, s = math.cos(a), math.sin(a)
            c, s = math.copysign(abs(c) ** .85, c), math.copysign(abs(s) ** .85, s)
            bump = 1 + .035 * math.sin(d[i] * 17 + abs(c) * 4 + seed)
            r.append(bm.verts.new(p + x * (c * w * k) + o * (s * t * k * bump)))
            cr.append(d[i] - skew * abs(c) * w * k * 2 + seed * 1.37)
            dp.append(abs(c))
        rings.append(r)
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bm.verts.index_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, 'salmon', attrs={'crust': np.array(cr), 'deep': np.array(dp)})
    return L


GRAIN = [(0, -1), (.66, -.8), (1, -.3), (1, .32), (.64, .82), (0, 1)]


def grains(spots, size=.1, seed=0, lie=.35):
    """Rice: plump grains, one per (position, normal), lying roughly along the surface."""
    rnd, bm, tint = random.Random(seed), bmesh.new(), []
    seg = 5 if S.lite else 7
    prof = GRAIN if not S.lite else [GRAIN[0], (.8, -.66), (1, 0), (.8, .66), GRAIN[-1]]
    for p, n in spots:
        n = V(n).normalized()
        a = (n.orthogonal().normalized() * math.cos(b := rnd.random() * TAU) + n.cross(n.orthogonal().normalized()) * math.sin(b) + n * rnd.uniform(-lie, lie)).normalized()
        x = a.orthogonal().normalized()
        y, L, r, bow, c = a.cross(x), size * rnd.uniform(.88, 1.12), size * rnd.uniform(.52, .62), size * rnd.uniform(-.1, .1), rnd.random()
        rings = []
        for k, z in prof:
            rings.append([bm.verts.new(V(p) + a * (z * L) + x * (bow * (1 - z * z)) + (x * math.cos(TAU * j / seg) + y * math.sin(TAU * j / seg)) * (k * r)) for j in range(seg)] if k else [bm.verts.new(V(p) + a * (z * L))])
            tint += [c] * len(rings[-1])
        for u, v in zip(rings, rings[1:]):
            for j in range(seg):
                f = list(dict.fromkeys((u[j % len(u)], u[(j + 1) % len(u)], v[(j + 1) % len(v)], v[j % len(v)])))
                bm.faces.new(f)
    bm.verts.index_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, 'rice', attrs={'crust': np.array(tint)})


def rice(c, rad, seed=0, face=None, cover=-.2, size=.1, dense=1.):
    """A pressed lump of rice. face: only this side gets grains."""
    c, rad = V(c), V(rad) if hasattr(rad, '__len__') else V((rad,) * 3)
    blob(c, 1, 'rice', [k * .93 for k in rad], bumps=.05, seed=seed, sub=3)
    a, b, d = rad
    skin = 4 * math.pi * (((a * b) ** 1.6 + (a * d) ** 1.6 + (b * d) ** 1.6) / 3) ** (1 / 1.6)
    n = int(skin / (size * size * 1.25) * dense)
    f, rnd, spots = V(face).normalized() if face else None, random.Random(seed), []
    for q in fan(n, seed):
        if f and q.dot(f) < cover:
            continue
        nn = V([q[i] / rad[i] for i in range(3)]).normalized()
        spots.append((c + V([q[i] * rad[i] for i in range(3)]) + nn * rnd.uniform(-.25, .3) * size, nn))
    grains(spots, size, seed)


def ricebed(surf, outline, lift=0., seed=0, size=.1, dense=1., high=.12):
    """Rice pressed onto a curved surface, heaped towards the middle of its outline."""
    from curved import area, frame, plate
    o = [V(q) for q in outline]
    plate(surf, outline, .06, 'rice', lift, c=.04, back=False)
    rnd, spots = random.Random(seed), []
    u0, u1, v0, v1 = min(q.x for q in o), max(q.x for q in o), min(q.y for q in o), max(q.y for q in o)
    want, tries, near = int(abs(area([tuple(q) for q in o])) / (size * size * 1.2) * dense), 0, []
    while len(spots) < want and tries < want * 40:
        tries += 1
        p = V((rnd.uniform(u0, u1), rnd.uniform(v0, v1)))
        odd, edge = False, 1e9
        for a, b in zip(o, o[1:] + o[:1]):
            if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
                odd = not odd
            k = max(0, min(1, (p - a).dot(b - a) / max(1e-9, (b - a).length_squared)))
            edge = min(edge, (p - a.lerp(b, k)).length)
        if not odd or any((p - q).length < size * .86 for q in near[-400:]):
            continue
        near.append(p)
        q, _, _, n = frame(surf, p.x, p.y)
        spots.append((q + n * (lift + .06 + high * min(1, edge / .3) ** .6 + rnd.uniform(-.02, .03)), n))
    grains(spots, size, seed)


def roe(c, rad, n=14, r=.17, seed=0, face=(0, -1, 0), cover=-.15):
    """Salmon roe: glowing beads heaped in a pocket."""
    rnd, c = random.Random(seed), V(c)
    rad, f = V(rad) if hasattr(rad, '__len__') else V((rad,) * 3), V(face).normalized()
    for q in fan(n, seed):
        if q.dot(f) < cover:
            continue
        k = r * rnd.uniform(.86, 1.08)
        blob(c + V([q[i] * rad[i] for i in range(3)]), k, 'roe', bumps=.02, seed=rnd.random() * 99, sub=3)
