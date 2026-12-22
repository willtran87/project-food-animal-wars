"""Hard-surface modelling kit for the mechs. Units are metres; +Z up, the mech faces -Y.

Parts are modelled in world space in the neutral pose and assigned to a rig node with `part(node)`.
`finish()` joins everything per node, so each node becomes one mesh that turns around its own pivot.
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, geometry, kdtree

TAU = math.tau
V = Vector


class S:  # modelling state
    nodes, meshes, mirrors, flips = {}, {}, {}, {}
    node, xf, rnd, pid = None, Matrix.Identity(4), random.Random(1), 0
    apart = {}  # node -> offset: parts that nearly touch in the rest pose are moved away while their shading is baked
    lite = False  # lighter geometry for scenes that show two mechs at once


# ------------------------------------------------------------------ rig and transforms
def node(name, at, parent=None, mirror=None, flip=(-1, 1, 1)):
    """A pivot. `mirror` names another node whose mesh this one reuses, flipped in X or as given."""
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = .4
    bpy.context.collection.objects.link(e)
    e['at'] = tuple(at)
    if parent:
        e.parent = S.nodes[parent]
        e.location = V(at) - V(S.nodes[parent]['at'])
    else:
        e.location = at
    S.nodes[name], S.meshes[name] = e, []
    if mirror:
        S.mirrors[name], S.flips[name] = mirror, flip
    return e


class part:
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        self.old, S.node = S.node, self.name

    def __exit__(self, *a):
        S.node = self.old


class at:
    """Local frame: move, then rotate by degrees (rz, then rx, then ry)."""

    def __init__(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1, m=None):
        r = [Matrix.Rotation(math.radians(a), 4, k) for a, k in ((rz, 'Z'), (rx, 'X'), (ry, 'Y'))]
        self.m = Matrix.Translation((x, y, z)) @ (m if m is not None else r[0] @ r[1] @ r[2]) @ Matrix.Scale(s, 4)

    def __enter__(self):
        self.old, S.xf = S.xf, S.xf @ self.m

    def __exit__(self, *a):
        S.xf = self.old


def aim(a, b, up=(0, -1, 0)):
    """Frame at a with +Z towards b and -Y as close to `up` as possible."""
    z = (V(b) - V(a)).normalized()
    y = -(V(up) - z * V(up).dot(z)).normalized()
    x = y.cross(z)
    return at(*a, m=Matrix((x, y, z)).transposed().to_4x4())


# ------------------------------------------------------------------ output
FLAT = ('fx', 'fy', 'fz', 'nx', 'ny', 'nz')  # bread position and normal before bending, used to unwrap it


def emit(bm, mat, smooth=True, attrs=None):
    if S.xf.determinant() < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.transform(S.xf)
    me = bpy.data.meshes.new('p')
    bm.to_mesh(me)
    bm.free()
    S.pid += 1
    n = len(me.vertices)
    me.attributes.new('pid', 'FLOAT', 'POINT').data.foreach_set('value', np.full(n, S.rnd.random(), np.float32))
    for k in ('crust', 'deep', *FLAT):
        a = (attrs or {}).get(k)
        me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', np.zeros(n, np.float32) if a is None else np.asarray(a, np.float32))
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), smooth))
    S.meshes[S.node].append((me, mat))


def sharp_edges(bm, deg=24):
    lim = math.radians(deg)
    return [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > lim]


def basis(f):
    """Frame of a face: u along its longest edge, v across, n out."""
    e = max(f.edges, key=lambda e: e.calc_length())
    u = (e.verts[1].co - e.verts[0].co).normalized()
    n = f.normal.copy()
    return u, n.cross(u), n


def extent(f, d):
    p = [v.co.dot(d) for v in f.verts]
    return min(p), max(p)


def in_face(f, p, u, v, pad=0):
    q = [(w.co.dot(u), w.co.dot(v)) for w in f.verts]
    x, y = p.dot(u), p.dot(v)
    odd, near = False, 1e9
    for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            odd = not odd
        a, b = V((x1 - x0, y1 - y0)), V((x - x0, y - y0))
        t = max(0, min(1, a.dot(b) / max(a.length_squared, 1e-9)))
        near = min(near, (b - a * t).length)
    return odd and near > pad


def solid(bm, mat, bevel=.03, panel=0, seg=1, trim=None):
    """Finish a hard-surface shape: chamfer its edges, then split large faces into raised panels with fittings.

    panel: 0 plain, 1 split into panels, 2 panels plus hatches and bolts. trim: material for the fittings.
    """
    if S.lite and max(max(v.co[i] for v in bm.verts) - min(v.co[i] for v in bm.verts) for i in range(3)) < .55:
        bevel = 0  # too small to show its chamfer at battle distance
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.8), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        bmesh.ops.bevel(bm, geom=sharp_edges(bm), offset=bevel, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
        bm.normal_update()
    fittings = []
    if panel:
        big = [f for f in bm.faces if f.calc_area() > .16]
        todo, done = list(big), []
        while todo:
            f = todo.pop()
            u, v, n = basis(f)
            (a0, a1), (b0, b1) = extent(f, u), extent(f, v)
            d, lo, hi = (u, a0, a1) if a1 - a0 >= b1 - b0 else (v, b0, b1)
            if hi - lo < 1.05 or f.calc_area() < .5:
                done.append(f)
                continue
            t = lo + (hi - lo) * S.rnd.uniform(.34, .66)
            tilt = (d + (v if d is u else u) * S.rnd.choice((0, 0, 0, .25, -.25))).normalized()
            mid = f.calc_center_median()
            p = mid + d * (t - mid.dot(d))
            r = bmesh.ops.bisect_plane(bm, geom=[f, *f.edges, *f.verts], plane_co=p, plane_no=tilt)
            cut = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
            halves = dict.fromkeys(g for e in cut for g in e.link_faces)  # ordered, so every build is identical
            (todo if len(halves) == 2 else done).extend(halves or [f])
        done = [f for f in done if f.is_valid]
        bmesh.ops.inset_individual(bm, faces=done, thickness=.02, depth=.016, use_even_offset=True)
        bm.normal_update()
        if panel > 1:
            for f in done:
                u, v, n = basis(f)
                (a0, a1), (b0, b1) = extent(f, u), extent(f, v)
                w, h, c = a1 - a0, b1 - b0, f.calc_center_bounds()
                m = Matrix((u, -n, v)).transposed().to_4x4()
                if m.determinant() < 0:
                    m = Matrix((-u, -n, v)).transposed().to_4x4()
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        p = c + u * sx * (w / 2 - .1) + v * sy * (h / 2 - .1)
                        if S.rnd.random() < .7 and in_face(f, p, u, v, .05):
                            fittings.append(('bolt', p, m))
                if f.calc_area() > .3 and S.rnd.random() < .75:
                    p = c + u * S.rnd.uniform(-.22, .22) * w + v * S.rnd.uniform(-.2, .2) * h
                    hw, hh = min(.34, w * .2), min(.16, h * .18)
                    if in_face(f, p, u, v, math.hypot(hw, hh) * .9):
                        fittings.append((S.rnd.choice(('hatch', 'slot', 'slot', 'handle')), p, m, hw, hh))
    emit(bm, mat)
    for k, p, m, *wh in fittings:
        with at(*p, m=m):
            if k == 'bolt':
                bolt(0, 0, 0, .032)
            elif k == 'hatch':
                rect(0, -.012, 0, wh[0] * 2, wh[1] * 2, .03, trim or mat, .012)
                bolt(wh[0] * .7, -.03, 0, .02)
            elif k == 'slot':
                rect(0, -.004, 0, wh[0] * 1.5, .06, .012, 'gap', 0)
            else:
                box(0, -.05, 0, wh[0] * 1.2, .03, .035, 'steel', .008)
                for s in (-1, 1):
                    box(s * wh[0] * .56, -.025, 0, .03, .05, .035, 'steel', 0)


# ------------------------------------------------------------------ solid shapes
def hull(pts, mat, bevel=.035, panel=0, seg=1, trim=None):
    """Convex block around the points. The workhorse for angular armour."""
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')
    solid(bm, mat, bevel, panel, seg, trim)


def box(x, y, z, w, d, h, mat, bevel=.02, panel=0, taper=(1, 1), shift=(0, 0), trim=None):
    """Centred box; `taper` scales the top in x and y, `shift` slides it."""
    p = [(x + sx * w / 2, y + sy * d / 2, z - h / 2) for sx in (-1, 1) for sy in (-1, 1)]
    p += [(x + shift[0] + sx * w / 2 * taper[0], y + shift[1] + sy * d / 2 * taper[1], z + h / 2) for sx in (-1, 1) for sy in (-1, 1)]
    hull(p, mat, bevel, panel, trim=trim)


def inset2(poly, d):
    out, n = [], len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    k = d if area > 0 else -d
    for i in range(n):
        a, b, c = V(poly[i - 1]), V(poly[i]), V(poly[(i + 1) % n])
        e, f = (b - a).normalized(), (c - b).normalized()
        n1, n2 = V((-e.y, e.x)), V((-f.y, f.x))
        m = n1 + n2
        out.append(tuple(b + m * (k / max(.35, 1 + n1.dot(n2)))))
    return out


def loft(rings, mat, bevel=.03, panel=0, seg=1, trim=None):
    """Skin over rings with the same number of points, capped at both ends."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    for a, b in zip(vs, vs[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    solid(bm, mat, bevel, panel, seg, trim)


def slab(outline, t, mat, c=.08, bevel=.02, panel=0, x=0, y=0, z=0, seg=1, trim=None, cd=None):
    """Plate in the XZ plane; the chamfered face looks to -Y. y is the back face."""
    o = [(x + a, z + b) for a, b in outline]
    i = inset2(o, c)
    cd = cd or c * .8
    loft([[(a, y, b) for a, b in o], [(a, y - t + cd, b) for a, b in o], [(a, y - t, b) for a, b in i]], mat, bevel, panel, seg, trim)


def rect(x, y, z, w, h, t, mat, bevel=.01):
    box(x, y, z, w, t, h, mat, bevel)


def lathe(prof, mat, seg=32, axis='z', bevel=0, sharp=30):
    """Turn (radius, height) pairs around an axis. The ends are capped, unless the last point is the first one again: that makes an open ring."""
    if S.lite and seg > 10:
        seg = max(9, round(seg * .55))
    bm = bmesh.new()
    rings = []
    for r, h in prof:
        rings.append([bm.verts.new((r * math.cos(TAU * i / seg), r * math.sin(TAU * i / seg), h)) for i in range(seg)] if r > 1e-5 else [bm.verts.new((0, 0, h))])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            q = list(dict.fromkeys(q))
            if len(q) > 2:
                bm.faces.new(q)
    for r in (rings[0], rings[-1]) if prof[0] != prof[-1] else ():
        if len(r) > 1:
            bm.faces.new(r)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        bmesh.ops.bevel(bm, geom=sharp_edges(bm, sharp), offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
    if axis != 'z':
        bm.transform(Matrix.Rotation(math.pi / 2, 4, 'Y' if axis == 'x' else 'X'))
    emit(bm, mat)


def cyl(x, y, z, r, h, mat, axis='z', bevel=.015, seg=24, r2=None):
    with at(x, y, z):
        lathe([(r, -h / 2), (r2 or r, h / 2)], mat, seg, axis, bevel)


def bolt(x, y, z, r=.04, mat='steel'):
    """Hex bolt facing -Y."""
    with at(x, y, z):
        lathe([(r, -r * .1), (r * .85, r * .7)] if S.lite else [(r, -r * .1), (r, r * .55), (r * .7, r * .8)], mat, 5 if S.lite else 6, 'y')


def curve(pts, step=.12):
    """Catmull-Rom through the points, evenly spaced."""
    p = [V(q) for q in pts]
    if len(p) == 2:
        n = max(2, int((p[1] - p[0]).length / step))
        return [p[0].lerp(p[1], i / n) for i in range(n + 1)]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        n = max(2, int((c - b).length / step))
        for i in range(n):
            t = i / n
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


def tube(pts, r, mat, seg=10, step=.12, rib=0, straight=False):
    """Pipe along a path; rib adds corrugation."""
    k = 1.9 if S.lite else 1
    q = [V(p) for p in pts] if straight else curve(pts, (step if not rib else .05) * k)
    if S.lite:
        seg = max(5, round(seg * .65))
    bm = bmesh.new()
    t0 = (q[1] - q[0]).normalized()
    nrm = t0.orthogonal().normalized()
    rings = []
    for i, p in enumerate(q):
        t = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        b = t.cross(nrm)
        k = r * (1 + (rib if i % 2 else 0))
        rings.append([bm.verts.new(p + (nrm * math.cos(TAU * j / seg) + b * math.sin(TAU * j / seg)) * k) for j in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, mat)


# ------------------------------------------------------------------ mechanical parts
def joint(x, y, z, r, w, axis='x', mat='dark', seg=24):
    """Layered pivot drum with a bolted cap on both ends."""
    with at(x, y, z, ry=90 if axis == 'x' else 0, rx=90 if axis == 'y' else 0):
        h = w / 2
        lathe([(r * .82, -h), (r, -h + r * .12), (r, -h * .3), (r * .86, -h * .22), (r * .86, h * .22), (r, h * .3), (r, h - r * .12), (r * .82, h)], mat, seg, bevel=.012)
        for s in (-1, 1):
            with at(0, 0, s * h, rx=0 if s > 0 else 180):
                lathe([(r * .7, -.02), (r * .7, r * .1), (r * .58, r * .16), (r * .5, r * .16), (r * .46, r * .05), (r * .26, r * .05), (r * .24, r * .2), (r * .12, r * .24), (0, r * .24)], 'steel', seg)
                for i in range(0 if S.lite else 8):
                    a = TAU * i / 8
                    with at(r * .6 * math.cos(a), r * .6 * math.sin(a), r * .16, rx=-90):
                        bolt(0, 0, 0, r * .055, 'frame')


def piston(a, b, r=.1, k=.55, mat='dark'):
    """Hydraulic ram from a to b with clevis ends."""
    L = (V(b) - V(a)).length
    with aim(a, b):
        lathe([(r * .8, r * .8), (r, r), (r, L * k), (r * 1.18, L * k), (r * 1.18, L * k + r * .5), (r * .75, L * k + r * .6)], mat, 20, bevel=.006)
        lathe([(r * .55, L * k), (r * .55, L - r * .6)], 'chrome', 16)
        for z in (0, L):
            cyl(0, 0, z, r * .95, r * 1.7, 'steel', 'x', r * .12, 16)
            cyl(0, 0, z, r * .5, r * 1.95, 'dark', 'x', r * .08, 8)
        tube([(r * 1.1, 0, r * 1.6), (r * 1.7, 0, L * k * .5), (r * 1.1, 0, L * k * .95)], r * .2, 'rubber', 6)


def hose(pts, r=.11, mat='butter', ends='dark', bands=0):
    """Butter line: a glowing pipe held by machined collars."""
    tube(pts, r, mat, 12)
    q = curve(pts)
    spots = [(q[0], q[1]), (q[-1], q[-2])] + [(q[int(len(q) * (i + 1) / (bands + 1))], q[int(len(q) * (i + 1) / (bands + 1)) - 1]) for i in range(bands)]
    for i, (p, n) in enumerate(spots):
        with aim(p, n):
            k = 1.5 if i < 2 else 1.3
            lathe([(r * k * .85, -r * .3), (r * k, -r * .1), (r * k, r * .9), (r * k * .8, r * 1.3)] if i < 2 else [(r * k, -r * .35), (r * k, r * .35)], ends, 10, bevel=.01)


def loom(pts, r=.05, n=3, mat='blood'):
    """Bundle of cables following one path."""
    for i in range(n):
        o = V((S.rnd.uniform(-1, 1), S.rnd.uniform(-1, 1), S.rnd.uniform(-1, 1))) * r * 1.5
        m = [V(p) + o * (1 if 0 < j < len(pts) - 1 else .5) for j, p in enumerate(pts)]
        tube(m, r * S.rnd.uniform(.7, 1.1), mat, 7, rib=.18 if i == 0 else 0)


def vent(x, y, z, w, h, n=4, mat='ochre', glow='lamp', tilt=0):
    """Framed louvre facing -Y with light behind it."""
    with at(x, y, z, ry=tilt):
        rect(0, -.02, 0, w * .86, h * .86, .03, glow, 0)
        f = min(w, h) * .13
        for s in (-1, 1):
            box(s * (w / 2 - f / 2), -.04, 0, f, .12, h, mat, .012)
            box(0, -.04, s * (h / 2 - f / 2), w, .12, f, mat, .012)
        for i in range(n):
            with at(0, -.06, h * (-.36 + .72 * (i + .5) / n), rx=-28):
                box(0, 0, 0, w * .8, .1, h * .26 / n, mat, .006)


def nozzle(r, L, mat='gun', glow='lamp'):
    """Thruster bell opening to -Z."""
    lathe([(r * .55, 0), (r * .6, -L * .25), (r * .82, -L * .6), (r, -L), (r * .9, -L), (r * .72, -L * .6), (r * .45, -L * .25), (0, -L * .2)], mat, 28)
    lathe([(r * .5, -L * .34), (0, -L * .3)], glow, 20)
    for i in range(3):
        lathe([(r * (.66 + i * .13), -L * (.34 + i * .22)), (r * (.72 + i * .13), -L * (.38 + i * .22)), (r * (.68 + i * .13), -L * (.42 + i * .22))], 'steel', 28)


def stripes(outline, t, x=0, y=0, z=0):
    slab(outline, t, 'hazard', .006, 0, x=x, y=y, z=z)


def greeble(lo, hi, n, seed=0, mats=('frame', 'frame', 'dark', 'gun'), size=(.16, .5)):
    """Fill a box with machinery: housings, canisters, pipes and cables. Used behind and between armour."""
    r = random.Random(seed)
    lo, hi = V(lo), V(hi)
    d = hi - lo
    for i in range(n):
        p = V([lo[k] + d[k] * r.random() for k in range(3)])
        w = [min(d[k] * .8, r.uniform(*size)) for k in range(3)]
        w[r.randrange(3)] *= 1.6
        m = r.choice(mats)
        k = r.random()
        if k < .62:
            box(*p, *w, m, .018, taper=(r.uniform(.7, 1), r.uniform(.7, 1)))
            if r.random() < .5:
                box(p.x, p.y - w[1] * .5, p.z, w[0] * .55, .05, w[2] * .4, r.choice(('gun', 'steel', 'frame')), .01)
        elif k < .82:
            ax = r.choice('xyz')
            q, L = min(w) * .5, max(w) * 1.2
            cyl(*p, q, L, m, ax, .015, 14)
            cyl(*p, q * 1.15, L * .2, 'steel', ax, .01, 14)
        else:
            e = V([lo[k] + d[k] * r.random() for k in range(3)])
            c = (p + e) / 2 + V((0, -.12, -.12))
            tube([p, c, e], r.uniform(.025, .05), r.choice(('rubber', 'blood', 'copper')), 7)


def text(s, size, x=0, y=0, z=0, mat='gap'):
    """Stencilled marking lying just off a surface that faces -Y."""
    c = bpy.data.curves.new('t', 'FONT')
    c.body, c.size, c.align_x, c.align_y, c.resolution_u = s, size, 'CENTER', 'CENTER', 2
    ob = bpy.data.objects.new('t', c)
    me = bpy.data.meshes.new_from_object(ob)
    bpy.data.objects.remove(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    emit(bm, mat, smooth=False)


def shard(a, b, out, w, t, mat, bend=.05, belly=.3, base=.5, sweep=0., inlay=None, bolts=2, bevel=.014, panel=None, hip=.62):
    """A long pointed armour blade from a to b: flat facets that meet on a ridge facing `out`, with square-cut sides.

    It widens from base to its belly, narrows a little at the hip and then runs straight to the point. bend arches it outwards,
    sweep sideways; inlay is a second plate riding on the ridge.
    """
    L = (V(b) - V(a)).length
    knots = [(0, base), (belly * .55, .5 + base * .5), (belly, 1), (hip, .74), (.997, .035)]

    def half(u):
        for (p, x), (q, y) in zip(knots, knots[1:]):
            if u <= q:
                return w * (x + (y - x) * (u - p) / (q - p))
        return w * .035

    def ring(u, prof, th):
        k = 4 * u * (1 - u) * L
        return [(x * half(u) + sweep * k, y * th * (1 - .7 * u) - bend * k - lift, u * L) for x, y, lift in prof]
    with aim(a, b, up=out):
        loft([ring(u, [(-1, .06, 0), (-1, -.36, 0), (0, -1, 0), (1, -.36, 0), (1, .06, 0), (0, .2, 0)], t) for u, _ in knots], mat, bevel, (1 if w > .19 else 0) if panel is None else panel)
        if inlay:
            e = min(.035, t * .3)
            top = [(-.6, -.45, 0), (-.5, -.68, e), (0, -1, e), (.5, -.68, e), (.6, -.45, 0), (0, -.2, 0)]
            loft([ring(u, top, t) for u in (belly * .3, belly * .6, belly, hip, .8)], inlay, bevel * .7)
        for i in range(bolts):
            u = .05 + .05 * (i // 2)
            with at(half(u) * (.62 if i % 2 else -.62) + sweep * 4 * u * L, -t * .62 - bend * 4 * u * (1 - u) * L, u * L):
                bolt(0, 0, 0, min(.045, w * .12))


def strap(pts, w, t, mat, out, tip=1., base=1., bevel=.012, step=.16):
    """A flat curved bar whose broad face looks along out: a direction, or a function of the position. tip and base scale its ends."""
    q = curve(pts, step * (1.8 if S.lite else 1))
    n, rings = len(q), []
    for i, p in enumerate(q):
        d = (q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized()
        o = V(out(p) if callable(out) else out)
        o = (o - d * o.dot(d)).normalized()
        x, u = d.cross(o), i / (n - 1)
        k = base + (1 - base) * min(1, u * 3) if u < .34 else tip + (1 - tip) * (1 - (u - .34) / .66)
        rings.append([p + x * (a * w / 2 * k) + o * (b * t * (.4 + .6 * k)) for a, b in ((-1, 0), (-1, .55), (-.6, 1), (.6, 1), (1, .55), (1, 0))])
    loft(rings, mat, bevel)


# ------------------------------------------------------------------ bread
_G = np.random.default_rng(7).random((64, 64, 64)).astype(np.float32)


def vnoise(p):
    i = np.floor(p).astype(int)
    f = p - i
    f = f * f * (3 - 2 * f)
    i &= 63
    j = (i + 1) & 63
    g = lambda a, b, c: _G[a[:, 0], b[:, 1], c[:, 2]]
    x, y, z = f.T
    lerp = lambda a, b, t: a + (b - a) * t
    return lerp(lerp(lerp(g(i, i, i), g(j, i, i), x), lerp(g(i, j, i), g(j, j, i), x), y),
                lerp(lerp(g(i, i, j), g(j, i, j), x), lerp(g(i, j, j), g(j, j, j), x), y), z)


def fbm(p, oct=4):
    s, a, t = 0, .5, 0
    for o in range(oct):
        s, t = s + a * vnoise(p * 2 ** o + o * 17.3), t + a
        a *= .5
    return s / t


def ragged(outline, amp=.05, step=.09, seed=0):
    """Break a clean outline up the way torn or snapped toast does."""
    out, n = [], len(outline)
    for i in range(n):
        a, b = V(outline[i]), V(outline[(i + 1) % n])
        k = max(1, int((b - a).length / step))
        e = (b - a).normalized()
        for j in range(k):
            p = a.lerp(b, j / k)
            q = np.array([[p.x * 3 + seed, p.y * 3, seed * 1.7]])
            q2 = q * 3.1
            d = (float(vnoise(q)[0]) - .5) * 2 + (float(vnoise(q2)[0]) - .5) * .8
            out.append(tuple(p + V((-e.y, e.x)) * d * amp))
    return out


def bread(outline, t, warp, crust=.3, voxel=.04, seed=0, amp=.05, pores=1., keep=.42, sides=.25, dome=.0, peel=.0):
    """A slab of toast. The outline lies in (u, v); h runs from 0 (underside) to t (baked face).

    warp maps arrays (u, v, h) to world positions. crust: how far the baked skin reaches down the sides, in metres.
    peel: width of the strip along the lower edge where the skin has broken off and the crumb shows.
    """
    seed += 11
    bm = bmesh.new()
    o = ragged(outline, amp, seed=seed)
    a, b = [bm.verts.new((x, y, 0)) for x, y in o], [bm.verts.new((x, y, t)) for x, y in o]
    for i in range(len(o)):
        j = (i + 1) % len(o)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _voxel(bm, voxel, t, warp, crust, seed, pores, keep, sides, dome, peel)


def _voxel(bm, voxel, t, warp, crust, seed, pores, keep, sides, dome, peel=0):
    me = bpy.data.meshes.new('bread')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('bread', me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH')
    m.mode, m.voxel_size = 'VOXEL', voxel
    k = ob.modifiers.new('s', 'SMOOTH')
    k.iterations, k.factor = 3, .5
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    n = len(me2.vertices)
    p, nr = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
    me2.vertices.foreach_get('co', p)
    me2.vertices.foreach_get('normal', nr)
    p, nr = p.reshape(-1, 3), nr.reshape(-1, 3)
    # how baked each point is: full on the face, fading down the sides
    h = p[:, 2]
    wob = (fbm(p * 2.3 + seed, 3) - .5)
    baked = np.clip((h - (t - crust) + wob * crust * 2.4) / max(crust * .7, .02), 0, 1) if crust else np.zeros(n)
    face = np.clip(nr[:, 2] * 1.4, 0, 1)
    baked = np.maximum(baked * (sides + (1 - sides) * face), face * (h > t * .6) * np.clip(.55 + wob * 2.2 + (h - t * .6) / t, 0, 1))
    drop = np.zeros(n)
    if peel:
        q = np.stack([p[:, 0] * 1.7 + seed, np.full(n, seed * .7), np.zeros(n)], 1)
        edge = p[:, 1].min() + peel * (.35 + 1.5 * fbm(q, 3) + .5 * (vnoise(q * 4) - .5))
        off = np.clip((edge - p[:, 1]) / .05, 0, 1)
        baked *= 1 - off
        drop = off * np.clip(h / t, 0, 1) * (.09 + .22 * np.clip((edge - p[:, 1]) / max(peel, .1), 0, 1) * t / .45)
    # open bubbles in the crumb
    rng = np.random.default_rng(seed)
    lo, hi = p.min(0), p.max(0)
    vol = float(np.prod(hi - lo))
    cnt = int(vol * 230 * pores)
    deep = np.zeros(n)
    if cnt:
        c = lo + rng.random((cnt, 3)) * (hi - lo)
        r = np.clip(rng.lognormal(-2.55, .48, cnt), .03, .19)
        kd = kdtree.KDTree(cnt)
        for i, q in enumerate(c):
            kd.insert(q, i)
        kd.balance()
        for i in np.nonzero(baked < .75)[0]:
            q, m_ = V(p[i]), V(nr[i])
            best = 0
            for co, j, d in kd.find_n(q, 6):
                rr = r[j]
                if d < rr:
                    w = q - co
                    s = w.dot(m_)
                    best = max(best, s + math.sqrt(max(0, s * s + rr * rr - d * d)))
            deep[i] = min(best, .16)
        deep *= 1 - np.clip(baked * 1.3, 0, 1)
    lump = (fbm(p * 1.5 + seed * 3, 4) - .5) * .13 * baked + (fbm(p * 7 + seed, 3) - .5) * .05 * (.35 + baked)
    crack = np.abs(fbm(p * 2.6 + 31 + seed, 3) - .5)
    lump -= np.clip(.03 - crack, 0, 1) * 1.7 * baked
    if dome:  # swell the middle of the face
        e = p[:, :2] / np.maximum(np.abs(p[:, :2]).max(0), .1)
        lump += dome * np.clip(1 - (e ** 2).sum(1), 0, 1) * (h / t)
    flat = np.concatenate([p, nr], 1).astype(np.float32)
    p = p + nr * (lump - deep)[:, None]
    p[:, 2] -= drop
    w = np.stack(warp(p[:, 0], p[:, 1], p[:, 2]), 1).astype(np.float32)
    me2.vertices.foreach_set('co', w.ravel())
    me2.attributes.new('crust', 'FLOAT', 'POINT').data.foreach_set('value', baked.astype(np.float32))
    me2.attributes.new('deep', 'FLOAT', 'POINT').data.foreach_set('value', (deep / .16).astype(np.float32))
    for i, k in enumerate(FLAT):
        me2.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', flat[:, i].copy())
    ob.modifiers.clear()
    ob.data = me2
    d = ob.modifiers.new('d', 'DECIMATE')
    d.ratio = keep * (.3 if S.lite else 1)
    me3 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    get = lambda k: np.array([x.value for x in me3.attributes[k].data], np.float32) if k in me3.attributes else np.zeros(len(me3.vertices), np.float32)
    at_ = {k: get(k) for k in ('crust', 'deep', *FLAT)}
    out = bmesh.new()
    out.from_mesh(me3)
    for l in [*out.verts.layers.float.values()]:
        out.verts.layers.float.remove(l)
    bmesh.ops.recalc_face_normals(out, faces=out.faces)
    bpy.data.objects.remove(ob)
    emit(out, 'bread', attrs=at_)


def log(a, b, r, seed=0, voxel=.045, squash=(1, 1), keep=.45, crust=0):
    """Crumb muscle: a thick porous strand between two points."""
    L = (V(b) - V(a)).length
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=1, radius2=1, depth=L)
    for v in bm.verts:
        v.co = (v.co.x * r * squash[0], v.co.y * r * squash[1], v.co.z + L / 2)

    def warp(x, y, z):
        k = 1 + .16 * np.sin(np.clip(z / L, 0, 1) * math.pi) + (fbm(np.stack([x, y, z], 1) * .9 + seed, 2) - .5) * .3
        return x * k, y * k, z
    with aim(a, b):
        _voxel(bm, voxel, L, warp, 0, seed, 1.15, keep, 0, 0)


def ellipsoid(c, rad, direction, spin=0, lift=0):
    """Warp that lays flat bread over an ellipsoid, centred on `direction`."""
    c, rad = np.array(c, float), np.array(rad, float)
    d = V([direction[i] / rad[i] for i in range(3)]).normalized()
    up = V((0, 0, 1)) if abs(d.z) < .97 else V((0, 1, 0))
    e1 = up.cross(d).normalized()
    e2 = d.cross(e1)
    q = Matrix.Rotation(math.radians(spin), 3, d)
    e1, e2 = np.array(q @ e1), np.array(q @ e2)
    d = np.array(d)
    R = float(np.cbrt(rad.prod()))

    def warp(u, v, h):
        a = np.sqrt(u * u + v * v) + 1e-6
        k = np.sin(a / R) / a
        n = d[None] * np.cos(a / R)[:, None] + e1[None] * (u * k)[:, None] + e2[None] * (v * k)[:, None]
        s = n * rad
        o = n / rad
        o /= np.linalg.norm(o, axis=1)[:, None]
        w = c + s + o * (h + lift)[:, None]
        return w[:, 0], w[:, 1], w[:, 2]
    return warp


def sheet(x, y, z, rx=0, ry=0, rz=0, bend=0, curl=0):
    """Warp for a near-flat slab standing up: u is right, v is up, the baked face looks to -Y. bend curves it around Z."""
    m = np.array((Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y')))

    def warp(u, v, h):
        q = np.stack([u, bend * u * u + curl * v * v - h, v, np.ones_like(u)], 1) @ m.T
        return q[:, 0], q[:, 1], q[:, 2]
    return warp


# ------------------------------------------------------------------ join
SOFT = ('rice', 'salmon', 'roe', 'ice')


def soften(me):
    """Soft food has no hard edges, however few faces it is made of."""
    soft = [i for i, m in enumerate(me.materials) if m.name in SOFT]
    sharp = me.attributes.get('sharp_edge')
    if not soft or not sharp:
        return
    mi, lt = np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('material_index', mi)
    me.polygons.foreach_get('loop_total', lt)
    vi, ev, s = np.empty(len(me.loops), np.int32), np.empty(len(me.edges) * 2, np.int32), np.empty(len(me.edges), bool)
    me.loops.foreach_get('vertex_index', vi)
    me.edges.foreach_get('vertices', ev)
    sharp.data.foreach_get('value', s)
    on = np.zeros(len(me.vertices), bool)
    on[vi[np.repeat(np.isin(mi, soft), lt)]] = True
    sharp.data.foreach_set('value', s & ~on[ev[::2]])


def finish(get_mat):
    """Join the parts of every node into one mesh, with clean shading normals."""
    tris = {}
    for name, items in S.meshes.items():
        e = S.nodes[name]
        if name in S.mirrors:
            continue
        if not items:
            continue
        mats = list(dict.fromkeys(m for _, m in items))
        bm = bmesh.new()
        for me, m in items:
            k = len(bm.faces)
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            for f in bm.faces[k:]:
                f.material_index = mats.index(m)
            bpy.data.meshes.remove(me)
        bm.transform(Matrix.Translation(-V(e['at'])))
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(get_mat(m))
        ob = bpy.data.objects.new(name + '.mesh', me)
        bpy.context.collection.objects.link(ob)
        ob.parent = e
        me.set_sharp_from_angle(angle=math.radians(50))
        soften(me)
        w = ob.modifiers.new('n', 'WEIGHTED_NORMAL')
        w.keep_sharp, w.weight = True, 60
        tris[name] = sum(len(p.vertices) - 2 for p in me.polygons)
    for name, src in S.mirrors.items():
        ob = bpy.data.objects.new(name + '.mesh', bpy.data.objects[src + '.mesh'].data)
        bpy.context.collection.objects.link(ob)
        ob.parent = S.nodes[name]
        ob.scale = S.flips[name]
        w = ob.modifiers.new('n', 'WEIGHTED_NORMAL')
        w.keep_sharp, w.weight = True, 60
        tris[name] = tris[src]
    return tris
