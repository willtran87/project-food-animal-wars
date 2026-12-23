"""Bake a mech's procedural materials to textures and write a compressed, rigged GLB for the game.

Painted armour and living food get their own atlases (the food one is called bread, after the first frame). Small bare-metal parts share one tiling texture,
with their colour and contact shadows stored per vertex. Glowing parts stay plain emissive materials.
"""
import math
import os
import time

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ARMOUR = ('cream', 'patch', 'teal', 'ochre', 'red', 'dark', 'hazard', 'gap', 'plate', 'plum', 'wine', 'blade', 'shell', 'worn', 'tide',
          'soot', 'ember', 'scorch', 'olive', 'sand', 'salvage', 'signal', 'iron', 'umber', 'lemon', 'enamel', 'chipped', 'navy',
          'lacquer', 'scarlet', 'amber', 'acid', 'slate', 'coral', 'jade', 'violet', 'gilt')
FOOD = ('bread', 'berry', 'blue', 'vine', 'thorn', 'leaf', 'tendon', 'skin', 'salmon', 'rice', 'nori', 'ice', 'bone', 'cap', 'nut', 'pea', 'pod',
        'chili', 'membrane', 'seed', 'stem', 'jerky', 'oat', 'leather', 'foil', 'rope', 'truffle', 'rind', 'gill', 'moss', 'ivory', 'zest', 'pith', 'pulp', 'clay',
        'hide', 'dough', 'doughred', 'mochi', 'cheese', 'beet', 'doughchili', 'doughgreen', 'potato', 'sourdough', 'popcorn', 'brain', 'leech', 'squid', 'jelly', 'berryskin', 'mercury', 'crab', 'pine', 'wart', 'roast', 'rye', 'pretzel', 'brioche', 'ham', 'salted', 'century', 'teaegg', 'pear', 'charcoal', 'fat', 'eggpink', 'eggspeck', 'ginger', 'wicker')
METAL = {'frame': ((.024, .018, .014), .5), 'gun': ((.13, .10, .08), .42), 'steel': ((.36, .32, .28), .3), 'chrome': ((.62, .62, .64), .14), 'copper': ((.42, .13, .03), .34), 'glaze': ((.58, .30, .06), .26), 'rubber': ((.014, .011, .010), .7), 'blood': ((.21, .014, .010), .45), 'cable': ((.42, .085, .010), .4), 'pink': ((.52, .10, .14), .36)}
HOSE = ('rubber', 'blood', 'cable', 'pink')  # share the metal tiles but are not metallic
T0 = time.time()


def say(*a):
    print('EXPORT %5.1fs' % (time.time() - T0), *a, flush=True)


def get(me, name, n=1):
    a = np.empty(len(me.vertices) * n, np.float32)
    me.attributes[name].data.foreach_get('value', a)
    return a


def image(name, size, color):
    im = bpy.data.images.new(name, size, size, alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    return im


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def reroute(m, kind):
    """Send one channel of the material to its output as light, so a bake captures exactly that channel."""
    t, p = m.node_tree, principled(m)
    out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
    if kind == 'normal':
        t.links.new(p.outputs[0], out.inputs[0])
        return
    e = t.nodes.get('bake.e') or t.nodes.new('ShaderNodeEmission')
    e.name = 'bake.e'

    def feed(src, dst):
        if src.is_linked:
            t.links.new(src.links[0].from_socket, dst)
        else:
            v = src.default_value
            dst.default_value = tuple(v) if hasattr(dst.default_value, '__len__') else v
    if kind == 'color':
        for l in list(e.inputs[0].links):
            t.links.remove(l)
        feed(p.inputs['Base Color'], e.inputs[0])
    else:
        c = t.nodes.get('bake.c') or t.nodes.new('ShaderNodeCombineColor')
        c.name = 'bake.c'
        c.inputs[0].default_value = 1
        feed(p.inputs['Roughness'], c.inputs[1])
        feed(p.inputs['Metallic'], c.inputs[2])
        t.links.new(c.outputs[0], e.inputs[0])
    t.links.new(e.outputs[0], out.inputs[0])


def target(mats, im):
    for m in mats:
        t = m.node_tree
        n = t.nodes.get('bake.i') or t.nodes.new('ShaderNodeTexImage')
        n.name, n.image = 'bake.i', im
        for x in t.nodes:
            x.select = False
        n.select, t.nodes.active = True, n


def tile_textures(size=1024):
    """Seamless brushed and stained metal: tint, roughness and normal."""
    rng = np.random.default_rng(3)

    def noise(f, g=None):
        g = g or f
        a = rng.random((g, f))
        y, x = np.mgrid[0:size, 0:size] / size
        y, x = y * g, x * f
        i, j = y.astype(int), x.astype(int)
        u, v = x - j, y - i
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        A = lambda p, q: a[p % g, q % f]
        return (A(i, j) * (1 - u) + A(i, j + 1) * u) * (1 - v) + (A(i + 1, j) * (1 - u) + A(i + 1, j + 1) * u) * v
    big = sum(noise(4 * 2 ** o) * .5 ** o for o in range(6)) / 1.97
    fine = sum(noise(48 * 2 ** o) * .5 ** o for o in range(4)) / 1.87
    line = noise(6, 420) * .6 + noise(14, 700) * .4
    stain = np.clip((big - .54) / .14, 0, 1)
    tint = np.clip(.98 - .35 * stain + (fine - .5) * .22, 0, 1)
    rough = np.clip(.5 + (line - .5) * .28 + (fine - .5) * .3 + stain * .28, 0, 1)
    h = fine * .5 + line * .18 - stain * .2
    dx, dy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0)
    k = 2.2
    nz = 1 / np.sqrt(1 + (dx * k) ** 2 + (dy * k) ** 2)
    out = []
    for name, ch, color in (('metal.color', (tint, tint * .985, tint * .96), True), ('metal.orm', (np.ones_like(tint), rough, np.ones_like(tint)), False), ('metal.normal', (.5 - dx * k * nz * .5, .5 - dy * k * nz * .5, .5 + nz * .5), False)):
        im = image(name, size, color)
        a = np.stack([*ch, np.ones_like(tint)], -1).astype(np.float32)
        im.pixels.foreach_set(a.ravel())
        im.pack()
        out.append(im)
    return out


def gltf_material(name, color=None, orm=None, normal=None, vertex=False, emission=None, strength=1, rough=1., metal=1., bump=1.):
    m = bpy.data.materials.new('mech.' + name)
    m.use_nodes = True
    t = m.node_tree
    p = principled(m)
    img = lambda im: (lambda n: (setattr(n, 'image', im), n)[1])(t.nodes.new('ShaderNodeTexImage'))
    if color:
        src = img(color).outputs[0]
        if vertex:
            mix = t.nodes.new('ShaderNodeMix')
            mix.data_type, mix.blend_type = 'RGBA', 'MULTIPLY'
            mix.inputs[0].default_value = 1
            v = t.nodes.new('ShaderNodeVertexColor')
            v.layer_name = 'Color'
            t.links.new(src, mix.inputs[6])
            t.links.new(v.outputs[0], mix.inputs[7])
            src = mix.outputs[2]
        t.links.new(src, p.inputs['Base Color'])
    elif vertex:
        v = t.nodes.new('ShaderNodeVertexColor')
        v.layer_name = 'Color'
        t.links.new(v.outputs[0], p.inputs['Base Color'])
    if orm:
        s = t.nodes.new('ShaderNodeSeparateColor')
        t.links.new(img(orm).outputs[0], s.inputs[0])
        t.links.new(s.outputs[1], p.inputs['Roughness'])
        t.links.new(s.outputs[2], p.inputs['Metallic'])
        g = bpy.data.node_groups.get('glTF Material Output')
        if not g:
            g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
            g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        o = t.nodes.new('ShaderNodeGroup')
        o.node_tree = g
        t.links.new(s.outputs[0], o.inputs[0])
    else:
        p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = rough, metal
    if normal:
        n = t.nodes.new('ShaderNodeNormalMap')
        n.inputs[0].default_value = bump
        t.links.new(img(normal).outputs[0], n.inputs[1])
        t.links.new(n.outputs[0], p.inputs['Normal'])
    if emission:
        p.inputs['Base Color'].default_value = (*emission, 1)
        p.inputs['Emission Color'].default_value = (*emission, 1)
        p.inputs['Emission Strength'].default_value = strength
    return m


def run(name, root, hs, size, out_name=None, bare=False):
    """bare: leave out the textures for bare metal and hoses, which every mech's file has; the game puts them back."""
    sc = bpy.context.scene
    # the editable file keeps the procedural materials; the baked ones only go into the GLB
    p = os.path.join(root, 'art', 'mechs', name + '.blend')
    if not hs.S.lite:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0  # no .blend1 backups
        bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)
        say('saved', p, round(os.path.getsize(p) / 1e6, 1), 'MB')
    for k in [k for k in hs.S.nodes if k.startswith('copy')]:  # repeated by the game itself, like the links of a track
        bpy.data.objects.remove(bpy.data.objects[k + '.mesh'])
        bpy.data.objects.remove(hs.S.nodes.pop(k))
        del hs.S.meshes[k], hs.S.mirrors[k]
    names = [k for k in hs.S.meshes if k not in hs.S.mirrors and k + '.mesh' in bpy.data.objects]
    # one joined copy, in a known order, for unwrapping and baking
    bm = bmesh.new()
    mats, spans = [], {}
    for k in names:
        ob = bpy.data.objects[k + '.mesh']
        while ob.data.uv_layers:  # lettering arrives with its own unwrap, which would win over ours
            ob.data.uv_layers.remove(ob.data.uv_layers[0])
        slot = []
        for m in ob.data.materials:
            if m not in mats:
                mats.append(m)
            slot.append(mats.index(m))
        f0 = len(bm.faces)
        v0 = len(bm.verts)
        bm.from_mesh(ob.data)
        bm.faces.ensure_lookup_table()
        bm.verts.ensure_lookup_table()
        for f in bm.faces[f0:]:
            f.material_index = slot[f.material_index]
        o = Vector(hs.S.nodes[k]['at']) + Vector(hs.S.apart.get(k, (0, 0, 0)))
        for v in bm.verts[v0:]:
            v.co += o
        spans[k] = (v0, len(bm.verts))
    me = bpy.data.meshes.new('all')
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    al = bpy.data.objects.new('all', me)
    sc.collection.objects.link(al)
    uv = me.uv_layers.new(name='UVMap')
    nl = len(me.loops)
    say('joined', len(me.vertices), 'verts', len(me.polygons), 'faces')

    mi = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('material_index', mi)
    lt = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('loop_total', lt)
    lf = np.repeat(np.arange(len(lt)), lt)
    vi = np.empty(nl, np.int32)
    me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    fn = np.empty(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get('normal', fn)
    fn = fn.reshape(-1, 3)
    area = np.empty(len(me.polygons), np.float32)
    me.polygons.foreach_get('area', area)
    idx = {m.name: i for i, m in enumerate(mats)}
    isA = np.isin(mi, [idx[k] for k in ARMOUR if k in idx])
    isB = mi == idx.get('bread', -1)
    isO = np.isin(mi, [idx[k] for k in FOOD[1:] if k in idx])  # fruit has no flat shape to unwrap, so it is projected like armour
    isM = np.isin(mi, [idx[k] for k in METAL if k in idx])
    say('area m2: armour %.0f bread %.0f fruit %.0f metal %.0f' % tuple(area[k].sum() for k in (isA, isB, isO, isM)))

    # --- unwrap: armour with smart projection
    for o in bpy.context.selected_objects:
        o.select_set(False)
    al.select_set(True)
    bpy.context.view_layer.objects.active = al
    ts = sc.tool_settings
    ts.mesh_select_mode = (False, False, True)

    def pick(mask):
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='DESELECT')
        bpy.ops.object.mode_set(mode='OBJECT')
        me.polygons.foreach_set('select', mask)
        bpy.ops.object.mode_set(mode='EDIT')
    if isO.any():
        pick(isO)
        bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False)
        bpy.ops.uv.average_islands_scale()
    pick(isA)
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale()
    say('armour unwrapped')
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=.0009, shape_method='AABB')
    bpy.ops.object.mode_set(mode='OBJECT')
    say('armour packed')

    # --- unwrap: bread by projecting its flat shape on six sides
    U = np.empty(nl * 2, np.float32)
    me.uv_layers['UVMap'].data.foreach_get('uv', U)
    U = U.reshape(-1, 2)
    F = np.stack([get(me, k) for k in hs.FLAT], 1)
    lb = isB[lf]
    cn = np.zeros((len(lt), 3))
    np.add.at(cn, lf, F[vi][:, 3:])
    ax = np.abs(cn).argmax(1)
    sg = np.sign(np.take_along_axis(cn, ax[:, None], 1)[:, 0])
    q = F[vi][:, :3]
    a = ax[lf]
    puv = np.where((a == 2)[:, None], q[:, :2], np.where((a == 0)[:, None], q[:, 1:], q[:, ::2]))
    pid = get(me, 'pid')[vi]
    # separate the six sides, then let the packer see them as islands
    puv = puv * np.where((a == 2) & (sg[lf] < 0), .35, 1.)[:, None]
    U[lb] = (puv + np.stack([(a * 2 + (sg[lf] > 0)) * 40., np.floor(pid * 9973) * 9], 1))[lb]
    met = isM[lf]
    n = np.abs(fn).argmax(1)[lf]
    p3 = co[vi]
    muv = np.where((n == 2)[:, None], p3[:, :2], np.where((n == 0)[:, None], p3[:, 1:], p3[:, ::2])) / 1.4
    U[met] = muv[met]
    me.uv_layers['UVMap'].data.foreach_set('uv', U.astype(np.float32).ravel())
    isB = isB | isO
    if isB.any():
        pick(isB)
        if isO.any():
            bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=.0012, shape_method='AABB')
        bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers['UVMap'].data.foreach_get('uv', (V := np.empty(nl * 2, np.float32)))
    V = V.reshape(-1, 2)
    for tag, mask in (('armour', isA), ('food', isB)):
        if not mask.any():
            continue
        L = V[mask[lf]]
        tri = np.cumsum(lt) - lt
        s = tri[mask]
        e1, e2 = V[s + 1] - V[s], V[s + 2] - V[s]
        used = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2
        say(tag, 'uv range', L.min(0).round(3), L.max(0).round(3), 'texels per metre %.0f' % (size * math.sqrt(used / max(area[mask].sum(), 1e-6))))

    # --- bake
    w = al.modifiers.new('n', 'WEIGHTED_NORMAL')
    w.keep_sharp, w.weight = True, 60
    for o in bpy.data.objects:
        if o.type == 'MESH' and o is not al:
            o.hide_render = True
    for k in hs.S.mirrors:  # the mirrored half still shades the middle of the body
        bpy.data.objects[k + '.mesh'].hide_render = False
    sc.render.engine = 'CYCLES'
    sc.cycles.use_denoising = False
    b = sc.render.bake
    b.margin, b.use_clear, b.margin_type = 6, False, 'EXTEND'
    dummy = image('dummy', 8, False)
    groups = {'armour': [m for m in mats if m.name in ARMOUR], 'bread': [m for m in mats if m.name in FOOD]}
    groups = {g: ms for g, ms in groups.items() if ms}
    maps = {}
    for kind in ('color', 'orm', 'normal', 'ao'):
        target(mats, dummy)
        for g, ms in groups.items():
            s = size if kind in ('color', 'normal') else size // 2
            s = s // 2 if g == 'bread' and (bare or not isO.any()) else s  # bread is unwrapped at twice the armour's detail
            maps[g, kind] = image('%s.%s' % (g, kind), s, kind == 'color')
            target(ms, maps[g, kind])
        if kind != 'ao':
            for m in mats:
                reroute(m, kind)
        sc.cycles.samples = {'color': 6, 'orm': 4, 'normal': 4, 'ao': 24}[kind]
        if kind == 'ao':
            sc.world = sc.world or bpy.data.worlds.new('w')
            sc.world.light_settings.distance = 2.2
        bpy.ops.object.bake(type={'normal': 'NORMAL', 'ao': 'AO'}.get(kind, 'EMIT'))
        say('baked', kind)
    # contact shadows for the metal parts, per vertex
    ca = me.color_attributes.new('Color', 'BYTE_COLOR', 'POINT')
    me.color_attributes.active_color = ca
    b.target = 'VERTEX_COLORS'
    sc.cycles.samples = 24
    bpy.ops.object.bake(type='AO')
    b.target = 'IMAGE_TEXTURES'
    c = np.empty(len(me.vertices) * 4, np.float32)
    ca.data.foreach_get('color', c)
    ao = c.reshape(-1, 4)[:, 0]
    say('baked vertex shade, mean %.2f' % ao.mean())
    col = np.ones((len(me.vertices), 4), np.float32)
    vm = np.zeros(len(me.vertices), np.int32)
    vm[vi] = mi[lf]
    var = .82 + .36 * get(me, 'pid')
    for k, (rgb, r) in METAL.items():
        if k in idx:
            s = vm == idx[k]
            col[s, :3] = np.clip(np.array(rgb)[None] * (var[s] * (.12 + .88 * ao[s]))[:, None], 0, 1)
    # occlusion goes into the red channel of the roughness map
    for g in groups:
        o, r = maps[g, 'ao'], maps[g, 'orm']
        A, R = np.empty(len(o.pixels), np.float32), np.empty(len(r.pixels), np.float32)
        o.pixels.foreach_get(A)
        r.pixels.foreach_get(R)
        R[0::4] = np.clip(A[0::4] * 1.08, 0, 1)
        r.pixels.foreach_set(R)
        for k in ('color', 'orm', 'normal'):
            maps[g, k].pack()
    say('maps packed')

    # --- hand everything back to the rig nodes
    tiles = (None, None, None) if bare else tile_textures()
    atlas = lambda g: [maps.get((g, k)) for k in ('color', 'orm', 'normal')]
    final = [gltf_material('armour', *atlas('armour')),
             gltf_material('bread', *atlas('bread')),
             gltf_material('metal', *tiles, vertex=True),
             gltf_material('butter', emission=(1., .30, .012), strength=2.2, rough=.12, metal=0.),
             gltf_material('lamp', emission=(1., .42, .05), strength=5., rough=.3, metal=0.),
             gltf_material('juice', emission=(1., .03, .10), strength=2.2, rough=.12, metal=0.),
             gltf_material('coolant', emission=(.01, .62, .66), strength=2.2, rough=.12, metal=0.),
             gltf_material('hose', tiles[0], None, tiles[2], vertex=True, rough=.45, metal=0.),
             gltf_material('spore', emission=(.28, .62, .02), strength=2.2, rough=.12, metal=0.),
             gltf_material('heat', emission=(1., .2, .02), strength=1.7 if (out_name or '').startswith('gear') else 4., rough=.2, metal=0.),
             gltf_material('chilioil', emission=(1., .16, .01), strength=2.2, rough=.12, metal=0.),
             gltf_material('volt', emission=(.1, .4, 1.), strength=4., rough=.2, metal=0.)]
    slot = np.array([0 if m.name in ARMOUR else 1 if m.name in FOOD else 7 if m.name in HOSE else 2 if m.name in METAL else {'butter': 3, 'roe': 3, 'lamp': 4, 'siren': 4, 'juice': 5, 'coolant': 6, 'spore': 8, 'heat': 9, 'flame': 9, 'chilioil': 10, 'volt': 11, 'beam': 4}[m.name] for m in mats])
    v = V.astype(np.float32)
    fpos = lpos = 0
    fire = idx.get('flame', -1)
    for k in names:
        d = bpy.data.objects[k + '.mesh'].data
        nf, n_, (v0, v1) = len(d.polygons), len(d.loops), spans[k]
        d.uv_layers.new(name='UVMap').data.foreach_set('uv', v[lpos:lpos + n_].ravel())
        s_ = slot[mi[fpos:fpos + nf]].astype(np.int32)
        if (mi[fpos:fpos + nf] == fire).any():  # tongues of fire: butter yellow at the root, chili red at the tip
            far, at_ = np.empty(len(d.vertices), np.float32), np.empty(n_, np.int32)
            d.attributes['crust'].data.foreach_get('value', far)
            d.loops.foreach_get('vertex_index', at_)
            start = np.empty(nf, np.int32)
            d.polygons.foreach_get('loop_start', start)
            u, f_ = far[at_[start]], mi[fpos:fpos + nf] == fire
            s_[f_ & (u < .3)], s_[f_ & (u > .68)] = 3, 10
        d.materials.clear()
        for m in final:
            d.materials.append(m)
        d.polygons.foreach_set('material_index', s_)
        ca = d.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
        ca.data.foreach_set('color', col[v0:v1].ravel())
        d.color_attributes.active_color = ca
        d.color_attributes.render_color_index = 0
        for a in [x.name for x in d.attributes if x.name in ('pid', 'crust', 'deep', *hs.FLAT)]:
            d.attributes.remove(d.attributes[a])
        fpos, lpos = fpos + nf, lpos + n_
    bpy.data.objects.remove(al)
    for o in bpy.data.objects:
        o.hide_render = False
        o.select_set(o.type in ('MESH', 'EMPTY'))
    out = os.path.join(root, 'assets', 'mechs', (out_name or name) + '.glb')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=86,
                              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=15, export_draco_normal_quantization=10, export_draco_texcoord_quantization=14,
                              export_vertex_color='MATERIAL', export_animations=False, export_extras=False, export_cameras=False, export_lights=False)
    say('wrote', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
