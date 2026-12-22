"""Armour that follows a curved body: plates cut to any outline and laid over a surface given as a function of (u, v) in metres."""
from hs import S, V, at, bolt, inset2
from hs import vnoise
import math
import random

import bmesh
import numpy as np
from mathutils import Matrix

from hs import emit


def spline(knots):
    """Smooth curve through (x, y) knots; flat beyond both ends."""
    x, y = (np.array(k, float) for k in zip(*knots))
    n, h = len(x), np.diff(x)
    A, b = np.eye(n), np.zeros(n)
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    m = np.linalg.solve(A, b)

    def f(t):
        t = min(max(t, x[0]), x[-1])
        i = min(n - 2, max(0, int(np.searchsorted(x, t)) - 1))
        a, c = x[i + 1] - t, t - x[i]
        return float((m[i] * a ** 3 + m[i + 1] * c ** 3) / (6 * h[i]) + (y[i] / h[i] - m[i] * h[i] / 6) * a + (y[i + 1] / h[i] - m[i + 1] * h[i] / 6) * c)
    return f


def limb(r, R=.5, squash=1., bend=None, keel=1.):
    """Round surface along +Z. r: radius, a number or knots over z. u runs around it from the front (-Y) towards +X, in metres at radius R.
    keel: above 1 draws the front out to a sharp ridge; split plates along it to keep it crisp."""
    f = spline(r) if hasattr(r, '__len__') else lambda z: r

    def p(u, v):
        a, k = u / R, f(v)
        c = math.cos(a)
        ridge = (keel - 1) * max(0, 1 - abs(math.sin(a))) ** 1.4 if c > 0 else 0
        return V((k * math.sin(a), -k * squash * (c + ridge) + (bend(v) if bend else 0), v))
    return p


def ball(c, r, R=None):
    """Sphere or ellipsoid around c: u around, v up from its middle."""
    r = r if hasattr(r, '__len__') else (r,) * 3
    R = R or sum(r) / 3

    def p(u, v):
        a, e = u / R, v / R
        return V((c[0] + r[0] * math.sin(a) * math.cos(e), c[1] - r[1] * math.cos(a) * math.cos(e), c[2] + r[2] * math.sin(e)))
    return p


def frame(surf, u, v):
    """Point, direction of u, direction of v, and outward normal."""
    e = .01
    p, a, b = surf(u, v), surf(u + e, v) - surf(u - e, v), surf(u, v + e) - surf(u, v - e)
    a, b = a.normalized(), b.normalized()
    n = a.cross(b).normalized()
    return p, a, n.cross(a), n


def on(surf, u, v, lift=0., turn=0.):
    """Local frame lying on the surface: x along u, z along v, -Y outwards."""
    p, a, b, n = frame(surf, u, v)
    m = Matrix((a, -n, b)).transposed().to_4x4() @ Matrix.Rotation(math.radians(turn), 4, 'Y')
    return at(*(p + n * lift), m=m)


def clip(poly, p, d, gap):
    """The part of a polygon to the left of the line through p along d, kept `gap` away from it."""
    n = V((-d[1], d[0])).normalized()
    s = [(V(q) - V(p)).dot(n) - gap for q in poly]
    out = []
    for i, q in enumerate(poly):
        j = (i + 1) % len(poly)
        if s[i] >= 0:
            out.append(tuple(q))
        if (s[i] >= 0) != (s[j] >= 0):
            out.append(tuple(V(q).lerp(V(poly[j]), s[i] / (s[i] - s[j]))))
    return out


def tidy(poly, d=.012):
    out = []
    for q in poly:
        if not out or (V(q) - V(out[-1])).length > d:
            out.append(q)
    while len(out) > 2 and (V(out[0]) - V(out[-1])).length < d:
        out.pop()
    return out


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def plate(surf, outline, t, mat, lift=0., c=.05, step=.13, seams=(), bolts=0, gap=.014, back=True, puff=0.):
    """Curved plate with chamfered edges. seams: lines (point, direction) that split it into separate panels. bolts: size of the bolts in its corners.
    puff: how far the middle bulges."""
    outline = [tuple(q) for q in outline]
    if area(outline) < 0:
        outline.reverse()
    parts = [outline]
    for p, d in seams:
        cut = []
        for q in parts:
            for e in (d, (-d[0], -d[1])):
                r = tidy(clip(q, p, e, gap))
                if len(r) > 2 and area(r) > .004:
                    cut.append(r)
        parts = cut
    step *= 2. if S.lite else 1
    for o in parts:
        i = inset2(o, c)
        if area(i) <= 0 or area(i) > area(o):
            i = [tuple(V(q).lerp(sum((V(w) for w in o), V((0, 0))) / len(o), .3)) for q in o]
        bm = bmesh.new()
        lo = [bm.verts.new((*q, t - c * .8)) for q in o]
        hi = [bm.verts.new((*q, t)) for q in i]
        n = len(o)
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
        bm.faces.new(hi)
        for ax in (0, 1):
            a, b = min(q[ax] for q in o), max(q[ax] for q in o)
            m = max(1, math.ceil((b - a) / step))
            for k in range(1, m):
                co, no = [0, 0, 0], [0, 0, 0]
                co[ax], no[ax] = a + (b - a) * k / m, 1
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-5)
        rim = [(l.vert, l.link_loop_next.vert) for e in bm.edges if e.is_boundary for l in e.link_loops]
        low = {}
        for a, b in rim:
            for w in (a, b):
                if w not in low:
                    low[w] = bm.verts.new((w.co.x, w.co.y, 0))
        for a, b in rim:
            bm.faces.new((b, a, low[a], low[b]))
        if back and not S.lite:
            f = bm.faces.new([bm.verts.new((*q, 0)) for q in reversed(o)])
            del f
        size = max(max(q[0] for q in o) - min(q[0] for q in o), max(q[1] for q in o) - min(q[1] for q in o)) / 2
        mid = sum((V(q) for q in o), V((0, 0))) / n
        for w in bm.verts:
            u, v, h = w.co
            p, _, _, nn = frame(surf, u, v)
            if puff and h > 0:
                h += puff * max(0, 1 - ((V((u, v)) - mid).length / size) ** 2)
            w.co = p + nn * (lift + h)
        bm.normal_update()
        emit(bm, mat)
        if bolts and area(o) > .12:
            for k, q in enumerate(inset2(o, c + bolts * 2.2)):
                if (V(q) - V(inset2(o, c + bolts * 2.2)[k - 1])).length > .2:
                    with on(surf, *q, lift + t):
                        bolt(0, 0, 0, bolts)


def sheet(surf, outline, t, mat, lift=0., rag=.035, seed=0, step=.1, wave=.02):
    """A soft sheet laid over the surface: torn edges and a gentle ripple. For seaweed."""
    rnd, out = random.Random(seed), []
    o = [tuple(q) for q in outline]
    if area(o) < 0:
        o.reverse()
    for a, b in zip(o, o[1:] + o[:1]):
        a, b = V(a), V(b)
        m = max(1, int((b - a).length / (step * (1.6 if S.lite else 1))))
        n = V((b.y - a.y, a.x - b.x)).normalized()
        for k in range(m):
            out.append(tuple(a.lerp(b, k / m) + n * (rnd.uniform(-1, .6) * rag if k else 0)))

    def rippled(u, v):
        p = surf(u, v)
        e = .01
        n = (surf(u + e, v) - p).cross(surf(u, v + e) - p).normalized()
        return p + n * (wave * 2 * (float(vnoise(np.array([[u * 5 + seed * 3.3, v * 5, seed * 1.7]]))[0]) - .5))
    plate(rippled, out, t, mat, lift, c=min(.012, t * .5), step=step, back=False)


def band(surf, v0, v1, R, mat='nori', t=.045, lift=0., slope=0., seed=0, rag=.03):
    """Seaweed wound once around a limb, its loose end lying over the start."""
    w = math.pi * R
    s = lambda u: slope * u / w
    n = 7
    us = [-w + 2 * w * i / n for i in range(n + 1)]
    sheet(surf, [(u, v0 + s(u)) for u in us] + [(u, v1 + s(u)) for u in reversed(us)], t, mat, lift, rag, seed)
    sheet(surf, [(w * .55, v0 + s(w * .55) - .02), (w * 1.12, v0 + s(w) - .03), (w * 1.05, v1 + s(w) + .02), (w * .55, v1 + s(w * .55) + .01)], t, mat, lift + t * .7, rag * 1.3, seed + 1)
