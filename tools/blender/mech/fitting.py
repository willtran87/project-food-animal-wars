"""Makes the picture of an item fill the slots it takes, and only those.

A sword is much thinner than its slots and a cannon does not have the shape of a T. So before the picture is taken, the model is
reshaped: thin stretches get wider, and each part goes to the slots meant for it. On the mech the model keeps its own shape.
Everything here is measured in slots, with x to the right, y up and z towards the viewer; the lower left corner is 0, 0.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

GAP = .055  # what stays free along the edge of the slots
WIDER = 2.0  # how much wider a thin part may get than its length calls for
EVEN = .58  # 1 keeps the outline of the model, 0 would make every part as wide as the slots


def G(a, b):
    """A stretch of slots, less the free edge."""
    return a + GAP, b - GAP


# item: parts from one end to the other. Each is (from, to: share of the model's length, the slots it goes to: from, to, left, right).
# 'x' first: the parts follow each other from left to right, and the last two numbers are below and above.
def grip(split, head, h, w, left, right):
    """A handle in the slots between left and right, and a head across all of them."""
    return [(0, split, GAP, head, left, right), (split, 1, head, h - GAP, *G(0, w))]


BANDS = {
    'skillet': [(0, .46, GAP, 1.95, .24, .76), (.46, 1, 1.95, 2.97, *G(0, 1))], 'flambe': [(0, .46, GAP, 1.95, .2, .8), (.46, 1, 1.95, 2.97, *G(0, 1))],
    'cleaver': grip(.40, 1.02, 3, 2, .14, .86), 'thunder': grip(.40, 1.02, 3, 2, .14, .86),
    'carrion': [(0, .30, GAP, 1.0, 1.16, 1.84), (.30, 1, 1.0, 3 - GAP, .14, 2.86)], 'crustmaul': [(0, .66, GAP, 2.02, 1.18, 1.82), (.66, 1, 2.02, 3 - GAP, *G(0, 3))],
    'artichoke': [(0, .52, GAP, 1.0, 1.10, 1.90), (.52, .66, 1.0, 1.3, .8, 1.7), (.66, 1, 1.3, 3 - GAP, *G(0, 2))],
    'saw': grip(.36, .5, 2, 2, .5, 1.5), 'gourd': grip(.44, .62, 2, 2, .62, 1.38), 'liondance': grip(.36, .85, 3, 2, .55, 1.45), 'shriek': grip(.45, .75, 2, 2, .4, 1.6),
    'carvingstation': [(0, .33, GAP, 1.0, 1.16, 1.84), (.33, .72, 1.0, 2.0, *G(0, 3)), (.72, 1, 2.0, 3 - GAP, 1.16, 1.84)],
    'mop': grip(.58, 1.9, 4, 1, .24, .76), 'ladle': grip(.72, 2.6, 4, 1, .24, .76), 'venomladle': grip(.72, 2.6, 4, 1, .24, .76), 'fork': grip(.5, .85, 2, 1, .24, .76),
    'cannon': ['x', (0, 1, *G(0, 3), *G(1, 2))], 'cryocannon': ['x', (0, 1, *G(0, 3), *G(1, 2))], 'siege': ['x', (0, 1, *G(0, 4), *G(1, 2))],
    'sporelob': ['x', (0, 1, *G(0, 2), *G(1, 2))], 'cryo': ['x', (0, 1, *G(0, 2), *G(1, 2))],
    'gatling': ['x', (0, .38, GAP, 1.1, *G(0, 2)), (.38, 1, 1.1, 3 - GAP, .3, 1.7)],
}
BANDS['breadhammer'] = grip(.7, .92, 2, 1, .2, .8)
for _k in ('spikedladle', 'brambleladle', 'mochiladle', 'fireladle', 'magpieladle', 'illladle', 'stormladle'):
    BANDS[_k] = BANDS['ladle']
BANDS['chainsaw'] = [(0, .2, GAP, .5, .5, 1.5), (.2, .52, .5, 1.12, *G(0, 2)), (.52, 1, 1.12, 2 - GAP, .42, 1.58)]
BANDS['hexknife'] = grip(.36, .74, 2, 1, .2, .8)
for _k in ('sickle', 'warsickle'):  # the pole in one column, the hook across the top
    BANDS[_k] = [(0, .7, GAP, 2.0, .2, .8), (.7, 1, 2.0, 3 - GAP, *G(0, 2))]
BANDS['splitter'] = [(0, .42, GAP, 1.0, 1.14, 1.86), (.42, 1, 1.0, 3 - GAP, *G(0, 3))]
BOWS = 'longbow', 'urchinbow', 'fourleafbow', 'nightshadebow'  # they stand like a C; whatever lies in its middle looks like the arrow
for _k in BOWS:
    BANDS[_k] = [(0, .32, GAP, 1.0, *G(0, 2)), (.32, .68, 1.0, 2.0, GAP, .95), (.68, 1, 2.0, 3 - GAP, *G(0, 2))]
for _k in ('can', 'peabomb', 'expired', 'flashfry'):  # the peg they are held by stays out of sight
    BANDS[_k] = [(0, .42, .10, .14, .4, .6), (.42, 1, .14, 1 - GAP, *G(0, 1))]
CHUNKY = dict.fromkeys(('blaster', 'peashooter', 'spiker', 'fourleaf', 'nightshade', 'nullknife', 'sausagechain', *BOWS), 3.2) | dict.fromkeys(('saber', 'glaive', 'lash', 'oyster', 'swordfish', 'ghostshiv', 'mutineer', 'bramble', 'knife', 'siphon', 'filleter'), 2.6) | {'swordfish': 3.6, 'oyster': 3.6}
TURN = {k: 90 for k in ('saw', 'chainsaw', 'gourd', 'splicer', 'cleaver', 'thunder', 'skillet', 'flambe', 'liondance', 'shriek', 'mortar', 'talons', 'can', 'peabomb', 'expired', 'flashfry')} | {'sporelob': 0, 'buckler': 0, 'mortar': 62, 'moltenmortar': 62}


def samples(u, edges):
    """Points along every edge, so that the outline has no holes where a model has few corners."""
    a, b = u[edges[:, 0]], u[edges[:, 1]]
    n = np.maximum(2, np.ceil(np.linalg.norm(b - a, axis=1) / (np.ptp(u[:, 1]) / 160)).astype(int))
    i = np.repeat(np.arange(len(n)), n)
    t = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)) / np.maximum(1, np.repeat(n, n) - 1)
    return a[i] + (b - a)[i] * t[:, None]


def smooth(a, r):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    return np.convolve(np.pad(a, r, 'edge'), k, 'valid')


def warp(u, edges, bands, wider=WIDER):
    """Points of a model that stands upright, moved into slots."""
    N = 240
    P = samples(u, edges)
    lo, L = P[:, 1].min(), np.ptp(P[:, 1])
    t = (P[:, 1] - lo) / L
    grid = (np.arange(N) + .5) / N
    side, mid = np.zeros(N), np.zeros(N)
    for v0, v1, y0, y1, x0, x1 in bands:
        on = (t >= v0) & (t <= v1)
        x, i = P[on, 0], np.clip((t[on] * N).astype(int), 0, N - 1)
        c, k = (x.min() + x.max()) / 2, (y1 - y0) / ((v1 - v0) * L)
        rows = (grid >= v0) & (grid <= v1)
        w = np.zeros(N)
        np.maximum.at(w, i, abs(x - c))
        have = np.flatnonzero(w)
        w = np.interp(np.arange(N), have, w[have])
        w = np.maximum(w, smooth(w, 5))
        top = w[rows].max()
        s = np.minimum((x1 - x0) / 2 * (w / top) ** EVEN / w, wider * k)
        side[rows], mid[rows] = s[rows], (x0 + x1) / 2 - c * s[rows]
    side, mid = smooth(side, 6), smooth(mid, 6)
    v = np.clip((u[:, 1] - lo) / L, 0, 1)
    s = np.interp(v, grid, side)
    y = np.interp(v, [bands[0][0]] + [b[1] for b in bands], [bands[0][2]] + [b[3] for b in bands])
    deep = (bands[-1][3] - bands[0][2]) / L
    return np.stack((u[:, 0] * s + np.interp(v, grid, mid), y, u[:, 2] * np.sqrt(deep * side.mean())), 1)


def curl(u, edges):
    """Claws: up the right hand slots, then bent over to the left."""
    p = warp(u, edges, [(0, 1, GAP, 3.0, -.5 + GAP, .5 - GAP)])  # straight, along a line of three slots
    R, start = .62, 2 - .5 - .62
    x, y = p[:, 0], p[:, 1]
    a = np.clip((y - start) / R, 0, math.pi / 2)
    past = np.maximum(0, y - start - R * math.pi / 2) * (1.5 - R - GAP) / (3.0 - start - R * math.pi / 2)
    out = np.stack((1.5 - R + (R + x) * np.cos(a) - past, np.minimum(y, start) + (R + x) * np.sin(a), p[:, 2]), 1)
    return out


def elbow(u, edges):
    """Weapons that were made with a square bend, see crook() in haul.py: pulled straight, then laid into three slots that form a corner."""
    from haul import ARM, C, F0, R
    x, y = u[:, 0], u[:, 1]
    y0 = C - R
    a = np.clip(np.arctan2(y - y0, R - x), 0, math.pi / 2)
    first, last = (y < y0) & (x < R), (x >= R) & (y > y0)
    s = np.where(first, y, np.where(last, y0 + R * math.pi / 2 + x - R, y0 + a * R))
    d = np.where(first, -x, np.where(last, y - C, np.hypot(x - R, y - y0) - R))
    p = curl(np.stack((d, s, u[:, 2]), 1), edges)
    p[:, 0] = 2 - p[:, 0]
    return p


def plus(p):
    """The two arms of a cross are thin upwards, where its upright was widened sideways."""
    far = np.clip((abs(p[:, 0] - 1.5) - .42) / .25, 0, 1)
    p[:, 1] += (p[:, 1] - 1.5) * far * .9
    return p


# ---------------------------------------------------------------- parts that only the picture has
def stand(x0, x1, paint='dark', plate='hazard'):
    """What a big gun is bolted to: fills the slots under its middle."""
    from hs import bolt, box, hull, piston
    c, w = (x0 + x1) / 2, x1 - x0
    hull([(c + s * w * k, y, z) for s in (-1, 1) for k, z in ((.47, .62), (.47, 1.14), (.36, .09)) for y in (-.14, .14)], paint, .025, 1, trim='gun')
    box(c, -.17, .62, w * .58, .08, .26, plate, .012, 1)
    box(c, -.06, .13, w * .8, .34, .13, 'gun', .02, 1)
    for s in (-1, 1):
        bolt(c + s * w * .39, -.15, .84, .045)
        bolt(c + s * w * .31, -.24, .13, .04)
        piston((c + s * w * .2, -.24, .22), (c + s * w * .2, -.24, .52), .055)


def handle(x0, x1, wrap='rubber', cap='steel'):
    """A pistol grip under the back end of a gun, with a magazine in front of it."""
    from hs import bolt, box, hull, tube
    hull([(x0 + .10 + x, y, z) for x, z in ((.05, 1.14), (.40, 1.14), (.30, .14), (-.05, .14)) for y in (-.13, .13)], wrap, .04, 0)
    for i in range(5):
        box(x0 + .19 + .025 * i, -.13, .30 + i * .13, .30, .05, .05, 'dark', .012)
    hull([(x0 + .10 + x, y, z) for x, z in ((-.09, .16), (.33, .16), (.31, .055), (-.09, .055)) for y in (-.16, .16)], cap, .02, 0)
    tube([(x0 + .50, 0, .98), (x0 + .56, 0, .62), (x0 + .44, 0, .52), (x0 + .38, 0, .56)], .03, cap, 8)
    hull([(x, y, z) for x, z in ((x1 - .34, 1.14), (x1 - .06, 1.14), (x1 - .02, .34), (x1 - .30, .30)) for y in (-.12, .12)], 'gun', .025, 1, trim='dark')
    bolt(x1 - .19, -.13, .82, .04)
    box(x1 - .175, -.13, .5, .2, .04, .18, 'butter' if cap == 'steel' else 'coolant', .01)


def bowstring(mat='gun'):
    """Thin, and as far from the middle slot as it can be."""
    from hs import tube
    tube([(1.93, 0, .42), (1.955, 0, 1.5), (1.93, 0, 2.58)], .016, mat, 6)


EXTRA = {**{k: bowstring for k in BOWS}, 'cannon': lambda: stand(1.04, 1.96), 'cryocannon': lambda: stand(1.04, 1.96, 'shell', 'tide'), 'siege': lambda: stand(1.04, 2.96, 'dark', 'hazard'),
         'sporelob': lambda: handle(.05, .95), 'cryo': lambda: handle(.05, .95, 'rubber', 'shell')}


def refit(key, keep, flat, W, H, deps):
    """Replace the meshes in keep by reshaped copies. Returns them, the metres per slot and the way back from slots to the scene."""
    import hs
    import mats
    parts = []
    for o in keep:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps)
        me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        parts.append(me)
    co = [np.empty(len(m.vertices) * 3, np.float32) for m in parts]
    ed = [np.empty(len(m.edges) * 2, np.int32) for m in parts]
    for m, c, e in zip(parts, co, ed):
        m.vertices.foreach_get('co', c)
        m.edges.foreach_get('vertices', e)
    size = [len(m.vertices) for m in parts]
    E = np.concatenate([e.reshape(-1, 2) + o for e, o in zip(ed, np.cumsum([0] + size[:-1]))])
    u = np.concatenate([c.reshape(-1, 3) for c in co]).astype(float) @ np.array(flat)
    bands = list(BANDS.get(key, ()))
    lying = bool(bands) and bands[0] == 'x' or not bands and W > H
    if lying and bands:
        bands = bands[1:]
    unit = np.ptp(u[:, 0 if lying else 1]) / max(W, H)  # metres per slot, so that rust and grain keep their size
    if lying:
        u = u[:, [1, 0, 2]]
    a, b = (H, W) if lying else (W, H)
    p = curl(u, E) if key == 'talons' else elbow(u, E) if key in ('returnrib', 'returnshiv') else warp(u, E, bands or [(0, 1, *G(0, b), *G(0, a))], CHUNKY.get(key, WIDER))
    if lying:
        p = p[:, [1, 0, 2]]
    if key == 'carvingstation':
        p = plus(p)
    p[:, 2] -= p[:, 2].max()
    out = []
    M = np.array(flat)
    q = 0
    for m, n in zip(parts, size):
        m.vertices.foreach_set('co', ((p[q:q + n] * unit) @ M.T).astype(np.float32).ravel())
        m.update()
        q += n
        ob = bpy.data.objects.new(key + '.fit', m)
        bpy.context.collection.objects.link(ob)
        out.append(ob)
    if key in EXTRA:
        hs.S.nodes, hs.S.meshes, hs.S.mirrors, hs.S.flips = {}, {}, {}, {}
        hs.node('mount', (0, 0, 0))
        with hs.part('mount'):
            EXTRA[key]()
        hs.finish(mats.get)
        ob = bpy.data.objects['mount.mesh']
        ob.parent = None
        ob.matrix_world = (flat.to_4x4() @ Matrix.Scale(unit, 4) @ Matrix.Translation((0, 0, -.55)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))))
        out.append(ob)
    return out, unit


# ---------------------------------------------------------------- small gear
TILT = {'whetstone': 27, 'ratking': 14}  # items that were modelled at an angle: how far to turn them back, in degrees
SIZES = {'1': .74, '2': .82, '3': .89, '4': .95, '5': 1.0}  # a gland shows its size


def box_of(root, deps):
    """The bounds of a model on its board, in slots around its middle."""
    inv = np.array(root.matrix_world.inverted())
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for o in root.children_recursive:
        if o.type != 'MESH' or o.get('cut'):
            continue
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        if len(me.vertices):
            c = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get('co', c)
            p = (np.c_[c.reshape(-1, 3), np.ones(len(c) // 3)] @ (inv @ np.array(o.matrix_world)).T)[:, :3]
            lo, hi = np.minimum(lo, p.min(0)), np.maximum(hi, p.max(0))
        ev.to_mesh_clear()
    return lo, hi


def straighten(root, name):
    for o in root.children if name in TILT else ():
        o.matrix_world = root.matrix_world @ Matrix.Rotation(math.radians(-TILT[name]), 4, 'Z') @ root.matrix_world.inverted() @ o.matrix_world


def scale_for(root, name, W, H, deps, uneven=1.42):
    """How to stretch a model from art/items.blend so that it reaches the edges of its slots: scale and middle, in x and y."""
    lo, hi = box_of(root, deps)
    size, mid = np.maximum(hi - lo, 1e-3)[:2], (lo + hi)[:2] / 2
    s = (np.array((W, H)) - 2 * GAP) / size
    s = np.minimum(s, s.min() * uneven)
    if name[:-1] in ('blood', 'rime', 'adrenal', 'venom', 'nerve'):
        s = np.full(2, s.min() * SIZES[name[-1]])
    return s, mid


def check(name, alpha, foot):
    """What is wrong with a picture: slots it hardly fills, slots it should not be in, and edges it does not reach."""
    W, H = foot['w'], foot['h']
    on = alpha > .35
    own = {tuple(c) for c in foot.get('cells') or [(x, y) for x in range(W) for y in range(H)]}
    n = alpha.shape[1] // W
    full = {(x, y): on[y * n:(y + 1) * n, x * n:(x + 1) * n].mean() for x in range(W) for y in range(H)}
    out = ['%s slot %d,%d only %d%%' % (name, *c, full[c] * 100) for c in own if full[c] < .16]
    out += ['%s sticks out into %d,%d' % (name, *c) for c in full if c not in own and full[c] > .05]
    reach = on.any(0).sum() / on.shape[1], on.any(1).sum() / on.shape[0]
    return out + (['%s reaches %d%% x %d%%' % (name, reach[0] * 100, reach[1] * 100)] if min(reach) < .5 else [])
