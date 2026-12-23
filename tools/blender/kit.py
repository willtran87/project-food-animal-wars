"""Modelling kit for Harvest Friends items.

Everything is authored in *cell units*: 1.0 == one backpack cell, origin at the
centre of the item's footprint, +X right, +Y up, +Z toward the camera.
Each item becomes one collection with a root empty called ``item.<id>``.
"""
import bpy
import bmesh
import math
import random
from mathutils import Matrix, Vector, noise
from surfaces import mat  # noqa: F401

# --------------------------------------------------------------------------
# Item registry
# --------------------------------------------------------------------------
REG = {}
_cur = {'col': None, 'root': None, 'xf': Matrix.Identity(4)}


def item(*ids):
    """Decorator: register a model function for one or more item ids."""
    def deco(fn):
        for i in ids:
            REG[i] = fn
        return fn
    return deco


def begin(name, prefix='item.'):
    col = bpy.data.collections.new(prefix + name)
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new(prefix + name, None)
    root.empty_display_size = .2
    col.objects.link(root)
    _cur.update(col=col, root=root, xf=Matrix.Identity(4))
    random.seed(name)
    return root


class at:
    """Context manager: nested local transform for groups of parts."""

    def __init__(self, x=0, y=0, z=0, rot=0, s=1, rx=0, ry=0):
        self.m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z')
                  @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X')
                  @ Matrix.Diagonal((*((s, s, s) if not hasattr(s, '__len__') else s), 1)))

    def __enter__(self):
        self.old = _cur['xf']
        _cur['xf'] = self.old @ self.m

    def __exit__(self, *a):
        _cur['xf'] = self.old


def pivot(name):
    """Create an animation pivot (empty) at the current transform and parent later parts to it."""
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = .1
    _cur['col'].objects.link(e)
    e.parent = _cur['root']
    e.matrix_local = _cur['xf']
    return e


class under:
    """Parent parts created in this block to ``piv`` instead of the item root."""

    def __init__(self, piv):
        self.p = piv

    def __enter__(self):
        self.old = (_cur['root'], _cur['xf'])
        _cur['root'], _cur['xf'] = self.p, Matrix.Identity(4)

    def __exit__(self, *a):
        _cur['root'], _cur['xf'] = self.old


class dyed:
    """Swap materials for everything built in this block, to make a relative of an item: with dyed(teal='dark'): REG['plating']()"""
    now = {}

    def __init__(self, **m):
        self.m = m

    def __enter__(self):
        self.old, dyed.now = dyed.now, {**dyed.now, **self.m}

    def __exit__(self, *a):
        dyed.now = self.old


# --------------------------------------------------------------------------
# Primitives
# --------------------------------------------------------------------------
_batch = []


def _emit(bm, material, local, bevel=0, seg=3, name='part', flat=False, sharp=38):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(dyed.now.get(material, material)))
    if not flat:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(sharp))
    ob = bpy.data.objects.new(name, me)
    _cur['col'].objects.link(ob)
    ob.parent = _cur['root']
    ob.matrix_local = _cur['xf'] @ local
    # grain and brushing run along the longest side
    size = [max(v.co[a] for v in me.vertices) - min(v.co[a] for v in me.vertices) for a in range(3)] if me.vertices else [1, 1, 1]
    long = size.index(max(size))
    ob['stretch'] = [.1 if a == long else 1.0 for a in range(3)]
    if bevel:
        mod = ob.modifiers.new('bevel', 'BEVEL')
        mod.width, mod.segments, mod.limit_method, mod.angle_limit = bevel, seg, 'ANGLE', math.radians(38)
        mod.harden_normals = not flat
    if _batch:
        _batch[-1].append(ob)
    return ob


class merged:
    """Join everything built in this block into one object: stitches, teeth, crumbs."""

    def __enter__(self):
        _batch.append([])

    def __exit__(self, *a):
        obs = _batch.pop()
        if not obs:
            return
        bm, first = bmesh.new(), obs[0]
        inv = first.matrix_basis.inverted()  # matrix_local is stale until the scene refreshes
        for o in obs:
            tmp = bmesh.new()
            tmp.from_mesh(o.data)
            tmp.transform(inv @ o.matrix_basis)
            me = bpy.data.meshes.new('t')
            tmp.to_mesh(me)
            tmp.free()
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        bm.to_mesh(first.data)
        bm.free()
        for o in obs[1:]:
            bpy.data.objects.remove(o)
        if _batch:
            _batch[-1].append(first)


def cut(ob, *cutters):
    """Carve cutters out of ob (live boolean, applied before the bevel so the cut gets soft edges)."""
    for c in cutters:
        c.hide_render = True
        c.display_type = 'WIRE'
        c['cut'] = True
        m = ob.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation, m.solver = c, 'DIFFERENCE', 'EXACT'
        with bpy.context.temp_override(object=ob):
            ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return ob


def _axis(axis):
    return {'z': Matrix.Identity(4), 'x': Matrix.Rotation(math.pi / 2, 4, 'Y'),
            'y': Matrix.Rotation(-math.pi / 2, 4, 'X')}[axis]


def _rot(r):
    return Matrix.Rotation(math.radians(r), 4, 'Z')


def box(x, y, z, w, h, d, m, rot=0, bevel=.035):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((w, h, d, 1)))
    return _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot), bevel=min(bevel, w * .45, h * .45, d * .45), name='box')


def cyl(x, y, z, r, d, m, axis='z', r2=None, seg=48, rot=0, bevel=.02):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d)
    return _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot) @ _axis(axis), bevel=min(bevel, r * .4, d * .4), name='cyl')


def cone(x, y, z, r, d, m, axis='y', rot=0, seg=24, tip=.0, bend=0):
    """Tapered spike. bend curls the tip sideways (horns, claws, thorns)."""
    bm = bmesh.new()
    n = 9
    rings = []
    for i in range(n):
        t = i / (n - 1)
        rad = max(r * (1 - t) ** .85, tip, .003)
        rings.append([bm.verts.new((rad * math.cos(a * math.tau / seg) + bend * t * t, rad * math.sin(a * math.tau / seg), d * (t - .5))) for a in range(seg)])
    _skin(bm, rings)
    return _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot) @ _axis(axis), name='cone')


def _skin(bm, rings, closed=False):
    k = len(rings[0])
    for A, B in zip(rings, rings[1:] + rings[:1] if closed else rings[1:]):
        for j in range(k):
            bm.faces.new((A[j], A[(j + 1) % k], B[(j + 1) % k], B[j]))
    if not closed:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def ball(x, y, z, r, m, rot=0, sub=4):
    rr = r if hasattr(r, '__len__') else (r, r, r)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=max(sub, 3), radius=1, matrix=Matrix.Diagonal((*rr, 1)))
    return _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot), name='ball', sharp=180)


def lump(x, y, z, r, m, amp=.1, freq=1.6, rot=0, sub=5, ridge=0):
    """Organic ball: meat, dough, moss, stone. amp is relative to the radius; ridge adds sharp creases."""
    rr = r if hasattr(r, '__len__') else (r, r, r)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    off = Vector((random.uniform(-50, 50), random.uniform(-50, 50), random.uniform(-50, 50)))
    for v in bm.verts:
        n = v.co.normalized()
        k = noise.fractal(n * freq + off, 1.0, 2.0, 4) * amp
        if ridge:
            k -= ridge * max(0, .12 - abs(noise.noise(n * freq * 1.4 - off))) * 4
        v.co = Vector((n.x * rr[0], n.y * rr[1], n.z * rr[2])) * (1 + k)
    return _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot), name='lump', sharp=180)


def rock(x, y, z, r, m, rot=0, jitter=.16, sub=2):
    """Faceted lump: crumbs, ice, ore."""
    rr = r if hasattr(r, '__len__') else (r, r, r)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        v.co *= 1 + random.uniform(-jitter, jitter)
        v.co = Vector((v.co.x * rr[0], v.co.y * rr[1], v.co.z * rr[2]))
    return _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot), name='rock', flat=True, bevel=min(rr) * .06, seg=1)


def tor(x, y, z, R, r, m, axis='z', rot=0, arc=360, start=0, squash=1):
    pts = []
    n = max(10, int(56 * arc / 360))
    for i in range(n + (arc < 360)):
        a = math.radians(start + arc * i / n)
        pts.append((R * math.cos(a), R * math.sin(a) * squash, 0))
    ob = tube(pts, r, m, closed=arc >= 360, smooth=False)
    ob.matrix_local = _cur['xf'] @ Matrix.Translation((x, y, z)) @ _rot(rot) @ _axis(axis)
    return ob


def path(pts, steps=8):
    """Catmull-Rom curve through points."""
    p = [Vector(q if len(q) == 3 else (*q, 0)) for q in pts]
    if len(p) < 3:
        return p
    q = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for s in range(steps):
            t = s / steps
            q.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return q + [p[-1]]


def spaced(p, step):
    """Evenly spaced points along a polyline."""
    out, left = [p[0].copy()], step
    for a, b in zip(p, p[1:]):
        seg = (b - a).length
        at_ = 0
        while seg - at_ >= left:
            at_ += left
            out.append(a.lerp(b, at_ / seg))
            left = step
        left -= seg - at_
    return out


def tube(pts, r, m, closed=False, smooth=True, r_end=None, rib=None, flat=1):
    """Swept round tube through points. Radius can taper to r_end. rib=(depth, spacing) gives a ribbed hose.
    flat squashes the section toward the viewer (straps, ribbons)."""
    p = [Vector(q if len(q) == 3 else (*q, 0)) for q in pts]
    if smooth and len(p) > 2:
        p = path(pts)
    if rib:
        p = spaced(p, rib[1] / 6)
    bm = bmesh.new()
    rings, k = [], 18
    n = len(p)
    up = Vector((0, 0, 1))
    for i, v in enumerate(p):
        nx, pv = p[(i + 1) % n] if closed or i < n - 1 else v, p[i - 1] if closed or i > 0 else v
        t = (nx - pv).normalized()
        side = t.cross(up)
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        nrm = side.cross(t).normalized()
        rad = r if r_end is None else r + (r_end - r) * i / max(1, n - 1)
        if rib:
            rad *= 1 + rib[0] * math.cos(i / 6 * math.tau)
        rings.append([bm.verts.new(v + rad * (math.cos(j * math.tau / k) * side + flat * math.sin(j * math.tau / k) * nrm)) for j in range(k)])
    _skin(bm, rings, closed)
    return _emit(bm, m, Matrix.Identity(4), name='tube', sharp=60)


def poly(pts, z, d, m, bevel=.03, x=0, y=0, rot=0):
    """Extruded polygon: blades, plates, silhouettes."""
    bm = bmesh.new()
    vs = [bm.verts.new((*p, -d / 2)) for p in pts]
    f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, d), verts=[g for g in ex['geom'] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot), bevel=bevel, name='poly')


def blade(pts, z, d, m, x=0, y=0, rot=0, spine=.35):
    """Ground blade: a polygon that rises to a ridge, so it catches light on two planes."""
    bm = bmesh.new()
    c = [sum(p[i] for p in pts) / len(pts) for i in (0, 1)]
    lo = [bm.verts.new((*p, 0)) for p in pts]
    hi = [bm.verts.new((c[0] + (p[0] - c[0]) * spine, c[1] + (p[1] - c[1]) * (1 - (1 - spine) * .35), d)) for p in pts]
    n = len(pts)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bm.faces.new(hi)
    bm.faces.new(lo)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot), bevel=.012, seg=2, name='blade')


def lathe(profile, m, x=0, y=0, z=0, axis='y', rot=0, seg=56, arc=None, bevel=.018, soft=False):
    """Revolve [(radius, height), ...] about an axis: bottles, pots, bells. arc=(from, to) degrees makes a wrapped
    label or an open shell. soft rounds the profile into a curve."""
    if soft:
        profile = [(v.x, v.y) for v in path(profile, 5)]
    bm = bmesh.new()
    if arc:
        a0, a1 = (math.radians(v) for v in arc)
        n = max(6, int(seg * (a1 - a0) / math.tau))
        grid = [[bm.verts.new((r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n), h)) for i in range(n + 1)] for r, h in profile]
        for A, B in zip(grid, grid[1:]):
            for j in range(n):
                bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
        bm.normal_update()
        f = next(iter(bm.faces))  # face outward, or the crevice shading fills it with grime
        c = f.calc_center_median()
        if f.normal.x * c.x + f.normal.y * c.y < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        ob = _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot) @ _axis(axis), name='shell')
        s = ob.modifiers.new('thick', 'SOLIDIFY')
        s.thickness, s.offset = .02, 1
        return ob
    rings = [[bm.verts.new((max(r, .001) * math.cos(a * math.tau / seg), max(r, .001) * math.sin(a * math.tau / seg), h))
              for a in range(seg)] for r, h in profile]
    _skin(bm, rings)
    return _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot) @ _axis(axis), bevel=0 if soft else bevel, seg=2, name='lathe')


def fuse(m, *parts, voxel=.03, smooth=5, amp=0, freq=3):
    """Melt balls and tubes into one continuous skin: organs, creatures, dough.
    Parts: (x, y, z, r) or (x, y, z, (rx, ry, rz)[, rot]) for balls, ([points], r[, r_end]) for limbs."""
    bm = bmesh.new()
    for p in parts:
        if hasattr(p[0], '__len__'):
            pts = path(p[0], 6)
            r0, r1 = p[1], p[2] if len(p) > 2 else p[1]
            for i, v in enumerate(spaced(pts, min(r0, r1) * .5)):
                n = max(1, len(spaced(pts, min(r0, r1) * .5)) - 1)
                bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r0 + (r1 - r0) * i / n, matrix=Matrix.Translation(v))
        else:
            rr = p[3] if hasattr(p[3], '__len__') else (p[3],) * 3
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1,
                                       matrix=Matrix.Translation(p[:3]) @ _rot(p[4] if len(p) > 4 else 0) @ Matrix.Diagonal((*rr, 1)))
    ob = _emit(bm, m, Matrix.Identity(4), name='fuse', sharp=180)
    r = ob.modifiers.new('skin', 'REMESH')
    r.mode, r.voxel_size, r.use_smooth_shade = 'VOXEL', voxel, True
    s = ob.modifiers.new('soften', 'SMOOTH')
    s.iterations, s.factor = smooth, .6
    if amp:
        t = bpy.data.textures.new('lumps', 'CLOUDS')
        t.noise_scale = 1 / freq
        d = ob.modifiers.new('lumps', 'DISPLACE')
        d.texture, d.strength, d.mid_level = t, amp, .5
    return ob


def text(x, y, z, s, size, m, rot=0, d=.02):
    """Raised stencil lettering, centred."""
    cu = bpy.data.curves.new('text', 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.offset = s, size, d / 2, 'CENTER', 'CENTER', size * .022
    tmp = bpy.data.objects.new('text', cu)
    bpy.context.scene.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return _emit(bm, m, Matrix.Translation((x, y, z)) @ _rot(rot), name='text', flat=True)


# --------------------------------------------------------------------------
# Shared details
# --------------------------------------------------------------------------
def rivets(pts, z=.2, r=.045, m='chrome'):
    """Domed rivets, each seated on a washer."""
    for x, y in pts:
        cyl(x, y, z - r * .25, r * 1.35, r * .5, 'gun', seg=20, bevel=.006)
        ball(x, y, z, (r, r, r * .8), m, sub=3)


def bolts(pts, z=.2, r=.055, m='steel', turn=None):
    """Hex bolts on washers, each turned a little differently."""
    for x, y in pts:
        cyl(x, y, z - r * .2, r * 1.5, r * .5, 'gun', seg=24, bevel=.006)
        cyl(x, y, z + r * .25, r, r * .9, m, seg=6, rot=random.uniform(0, 60) if turn is None else turn, bevel=.01)


def screws(pts, z=.2, r=.045, m='steel'):
    """Flat slotted screws."""
    for x, y in pts:
        a = random.uniform(0, 180)
        cyl(x, y, z, r, r * .5, m, seg=20, bevel=.008)
        box(x, y, z + r * .26, r * 1.7, r * .36, .012, 'ink', rot=a, bevel=0)


def seam(pts, z, m='ink', r=.012, closed=True, x=0, y=0, rot=0):
    """Panel line."""
    with at(x, y, 0, rot=rot):
        return tube([(*p, z) for p in pts], r, m, closed=closed, smooth=False)


def vent(x, y, z, w, h, n, rot=0, frame='dark', slat='steel', back='ink'):
    """Louvred grille with real depth."""
    with at(x, y, z, rot=rot):
        box(0, 0, -.03, w, h, .05, back, bevel=.01)
        for sx in (-1, 1):
            box(sx * w / 2, 0, .01, .045, h + .045, .08, frame, bevel=.012)
        for sy in (-1, 1):
            box(0, sy * h / 2, .01, w + .045, .045, .08, frame, bevel=.012)
        with merged():
            for i in range(n):
                with at(0, -h / 2 + h * (i + .5) / n, .02, rx=-16):
                    box(0, 0, 0, w - .04, h / n * .6, .03, slat, bevel=.006)


def gauge(x, y, z, r, rim='brass', face='white', needle='red', a=50, glow=None):
    """Round dial with bezel, ticks and needle."""
    cyl(x, y, z, r * 1.12, .09, rim, bevel=.02)
    cyl(x, y, z + .045, r * .88, .03, glow or face, bevel=.004)
    tor(x, y, z + .06, r * .97, r * .13, rim)
    with merged():
        for i in range(7):
            t = math.radians(-30 + i * 40)
            box(x + r * .66 * math.cos(t), y + r * .66 * math.sin(t), z + .064, r * .2, r * .08, .012, 'ink', rot=-30 + i * 40, bevel=0)
    with at(x, y, z + .075, rot=a):
        poly([(-r * .16, -r * .07), (r * .62, 0), (-r * .16, r * .07)], 0, .014, needle, bevel=0)
    cyl(x, y, z + .085, r * .13, .03, 'dark', bevel=.005)


def gear(x, y, z, r, n, m, d=.08, rot=0, hub='gun', holes=0):
    """Toothed wheel."""
    pts = []
    for i in range(n):
        for a, k in ((-.28, .84), (-.17, 1), (.17, 1), (.28, .84)):
            t = math.tau * (i + a) / n
            pts.append((r * k * math.cos(t), r * k * math.sin(t)))
    ob = poly(pts, z, d, m, x=x, y=y, rot=rot, bevel=.01)
    if holes:
        cut(ob, *[cyl(x + r * .52 * math.cos(math.tau * i / holes), y + r * .52 * math.sin(math.tau * i / holes), z, r * .17, d * 3, 'ink', bevel=0) for i in range(holes)])
    if hub:
        cyl(x, y, z + d * .5, r * .28, d * .7, hub, bevel=.012)
        cyl(x, y, z + d * .9, r * .13, d * .5, 'dark', seg=6, bevel=.008)
    return ob


def helix(x, y0, y1, z, R, r, turns, m, axis='y', flat=1, r_end=None):
    """Coil wound along an axis: springs, windings, grip cord."""
    n = int(turns * 22)
    pts = []
    for i in range(n + 1):
        t, a = i / n, math.tau * turns * i / n
        rad = R if r_end is None else R + (r_end - R) * t
        v = y0 + (y1 - y0) * t
        pts.append((x + rad * math.cos(a), v, z + rad * math.sin(a)) if axis == 'y' else (v, x + rad * math.cos(a), z + rad * math.sin(a)))
    return tube(pts, r, m, smooth=False, flat=flat)


def wrap(y0, y1, r, m, x=0, z=.12, w=.075, ends='brass', core=None):
    """Cord-wrapped grip with metal collars."""
    cyl(x, (y0 + y1) / 2, z, r, y1 - y0, core or m, axis='y')
    helix(x, y0 + .02, y1 - .02, z, r * .97, w * .5, (y1 - y0) / w, m)
    if ends:
        for y in (y0, y1):
            cyl(x, y, z, r * 1.28, .06, ends, axis='y', bevel=.015)


def stitches(pts, z, m='cream', step=.1, r=.013, cross=0):
    """Row of thread stitches along a path. cross > 0 lays them across it, like a sutured wound."""
    p = spaced(path([(*q, z) if len(q) == 2 else q for q in pts]), step)
    with merged():
        for a, b in zip(p, p[1:]):
            d = (b - a).normalized()
            if cross:
                s = Vector((-d.y, d.x, 0)) * cross
                tube([a - s + Vector((0, 0, -.01)), a + Vector((0, 0, .022)), a + s + Vector((0, 0, -.01))], r, m)
            else:
                tube([a + Vector((0, 0, -.004)), a.lerp(b, .32) + Vector((0, 0, .012)), a.lerp(b, .64) + Vector((0, 0, -.004))], r, m)


def hose(pts, r, m='rubber', ends='steel', rib=(.16, .055)):
    """Ribbed hose with a clamp at each end."""
    tube(pts, r, m, rib=rib)
    p = path(pts)
    if ends:
        for a, b in ((p[0], p[1]), (p[-1], p[-2])):
            d = (b - a).normalized()
            tube([a - d * .02, a + d * .07], r * 1.35, ends, smooth=False)


def scatter(x, y, z, rx, ry, n, r, m, kind='rock'):
    """Loose bits: crumbs, seeds, droplets, grit."""
    with merged():
        for _ in range(n):
            a, k = random.uniform(0, math.tau), math.sqrt(random.random())
            s = r * random.uniform(.6, 1.3)
            px, py = x + rx * k * math.cos(a), y + ry * k * math.sin(a)
            if kind == 'rock':
                rock(px, py, z, s, m, jitter=.25, sub=1)
            else:
                ball(px, py, z, (s, s * random.uniform(.6, 1), s * .6), m, rot=random.uniform(0, 180), sub=3)


def drips(x, y, z, w, drops, m, r=.05):
    """Sauce running off an edge: a bead along the top with drops hanging from it. drops = [(offset, length), ...]"""
    parts = [([(x - w / 2, y, z), (x, y + .01, z + .01), (x + w / 2, y, z)], r)]
    for ox, ln in drops:
        parts += [([(x + ox, y, z), (x + ox, y - ln, z)], r * .72, r * .6), (x + ox, y - ln, z, (r * .95, r * 1.25, r * .9))]
    return fuse(m, *parts, voxel=.018, smooth=4)


def shine(x, y, z, w, h, rot=0, m='gWhite'):
    """Small painted highlight for glass and wet surfaces."""
    return ball(x, y, z, (w, h, .012), m, rot=rot, sub=3)


def plate(pts, z, d, m, bevel=.04, x=0, y=0, rot=0, lip=.86, screw=None):
    """Armour plate with a raised inner field and a panel line around it."""
    with at(x, y, 0, rot=rot):
        poly(pts, z, d, m, bevel=bevel)
        c = [sum(p[i] for p in pts) / len(pts) for i in (0, 1)]
        inner = [(c[0] + (p[0] - c[0]) * lip, c[1] + (p[1] - c[1]) * lip) for p in pts]
        seam(inner, z + d / 2, r=.013)
        poly([(c[0] + (p[0] - c[0]) * lip * .96, c[1] + (p[1] - c[1]) * lip * .96) for p in pts], z + d / 2, .03, m, bevel=.012)
        if screw:
            screws(screw, z + d / 2 + .012)


def rr(w, h, r, n=5):
    """Rounded-rectangle outline points centred on the origin."""
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def circ(rx, ry=None, n=24, start=0):
    ry = rx if ry is None else ry
    return [(rx * math.cos(math.tau * i / n + start), ry * math.sin(math.tau * i / n + start)) for i in range(n)]


def star_pts(R, r, n=5, start=math.pi / 2):
    return [((R if i % 2 == 0 else r) * math.cos(start + math.pi * i / n), (R if i % 2 == 0 else r) * math.sin(start + math.pi * i / n))
            for i in range(n * 2)]
