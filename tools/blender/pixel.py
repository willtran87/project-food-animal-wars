"""Turns Blender renders into palettised pixel art (numpy only, runs inside Blender)."""
import bpy
import math
import os
import numpy as np
from mathutils import Vector

PALETTE = """
101a1d 1a2a2f 26363a 35494d 4b6266 6b8285 93a5a3 c0cabf eef0e4
1d3b3d 2f5f60 4f8580 76ada3 a9d3c5
6e5f4a 9c8a68 c4b48d dfd4b2 f7f1da
2c1a14 4a2a1c 6b3f24 8f5a30 b97a3b dda75c f5d594
8a4d17 c97a22 f0a63c ffcb5c ffe14d fff0a8
45432a 66623c 8d8857
3d1214 6e1f1d a5322a d14b35 f0774a ffb08a
5c2430 8f3a42 c25a58 e88a7c ffc4b2
2e2038 4d3560 75549a a582c9 d6baea
1c2546 2f4080 4a63b5 7f9be0
1d5a6e 2f8ba0 5fc7d4 b7f0ee
1f3322 35602f 5a8c3c 8fbf4f cdea84
"""


def _lin(c):
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def _oklab(rgb):
    l = _lin(rgb)
    m = l @ np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]])
    m = np.cbrt(np.maximum(m, 0))
    return m @ np.array([[.2104542553, 1.9779984951, .0259040371], [.7936177850, -2.4285922050, .7827717662], [-.0040720468, .4505937099, -.8086757660]])


def _unlab(lab):
    m = lab @ np.linalg.inv(np.array([[.2104542553, 1.9779984951, .0259040371], [.7936177850, -2.4285922050, .7827717662], [-.0040720468, .4505937099, -.8086757660]]))
    l = m ** 3 @ np.linalg.inv(np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]]))
    l = np.clip(l, 0, 1)
    return np.where(l <= .0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - .055)


def _ramps():
    """The hand-picked ramps, with one blended step between neighbours for smoother shading."""
    out = []
    for line in PALETTE.strip().split('\n'):
        ramp = np.array([[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] for h in line.split()])
        lab = _oklab(ramp)
        out += [ramp, _unlab((lab[1:] + lab[:-1]) / 2)]
    return np.round(np.concatenate(out) * 255) / 255


PAL = _ramps()
PAL_LAB = _oklab(PAL)
INK = PAL[0]


_TABLE = []


def quantise(rgb):
    """Index of the closest palette colour for every pixel, through a precomputed 64-step colour cube."""
    n = 64
    if not _TABLE:
        g = np.stack(np.meshgrid(*[np.arange(n) / (n - 1)] * 3, indexing='ij'), -1).reshape(-1, 3)
        lab = _oklab(g)
        w = np.array([1.0, 1.55, 1.55])  # hue counts a little more than lightness, so ramps keep their colour
        best = [(((lab[k:k + 8192, None] - PAL_LAB[None]) * w) ** 2).sum(-1).argmin(-1) for k in range(0, len(lab), 8192)]
        _TABLE.append(np.concatenate(best).reshape(n, n, n))
    q = np.round(np.clip(rgb, 0, 1) * (n - 1)).astype(int)
    return _TABLE[0][q[..., 0], q[..., 1], q[..., 2]]


def load(path):
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()


def save(arr, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    h, w = arr.shape[:2]
    im = bpy.data.images.new('out', w, h, alpha=True)
    im.alpha_mode = 'STRAIGHT'
    im.pixels.foreach_set(arr[::-1].astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = 'WEBP' if path.endswith('.webp') else 'PNG'
    im.save(quality=100)  # without loss
    bpy.data.images.remove(im)


def _near(a, dy, dx):
    """a shifted so each pixel reads its neighbour at (dy, dx); edges repeat."""
    H, W = a.shape[:2]
    return a[np.clip(np.arange(H) + dy, 0, H - 1)][:, np.clip(np.arange(W) + dx, 0, W - 1)]


AROUND = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def _declutter(idx, solid, passes=2):
    """Replace lone pixels with the colour most of their neighbours share, so shading forms clean clusters."""
    for _ in range(passes):
        n = np.stack([np.where(_near(solid, *d), _near(idx, *d), -1) for d in AROUND])
        same = (n == idx).sum(0)
        votes = np.stack([(n == n[k]).sum(0) * (n[k] >= 0) for k in range(8)])
        best = np.take_along_axis(n, votes.argmax(0)[None], 0)[0]
        idx = np.where(solid & (same == 0) & (votes.max(0) >= 4), best, idx)
    return idx


def pixelate(beauty, guide, ss, contrast=1.1, sat=1.12, crisp=.55):
    """beauty: supersampled RGBA render. guide: native-size pass holding (height, id, id) per pixel."""
    H, W = beauty.shape[0] // ss, beauty.shape[1] // ss
    b = beauty[:H * ss, :W * ss].reshape(H, ss, W, ss, 4)
    a = b[..., 3:4]
    alpha = a.mean((1, 3))[..., 0]
    rgb = (b[..., :3] * a).sum((1, 3)) / np.maximum(a.sum((1, 3)), 1e-4)
    solid = alpha > .45
    # local contrast: push each pixel away from its surroundings
    w = np.stack([_near(solid, *d) for d in AROUND]).astype(float)[..., None]
    soft = (np.stack([_near(rgb, *d) for d in AROUND]) * w).sum(0) / np.maximum(w.sum(0), 1)
    rgb = rgb + (rgb - soft) * crisp
    grey = rgb @ np.array([.3, .59, .11])[:, None]
    rgb = grey + (rgb - grey) * sat
    rgb = np.clip((rgb - .45) * contrast + .46, 0, 1)
    out = PAL[_declutter(quantise(rgb), solid)].copy()

    # part edges: a shadow line on whatever lies behind, a lit rim on the near part's upper left
    z, ident = guide[..., 0], guide[..., 1:3]
    dark, lite = np.ones((H, W)), np.ones((H, W))
    for dy, dx in ((-1, 0), (0, -1), (1, 0), (0, 1)):
        other = _near(solid, dy, dx) & solid & (np.abs(_near(ident, dy, dx) - ident).sum(-1) > .01)
        gap = _near(z, dy, dx) - z
        dark = np.where(other & (gap > .012), np.minimum(dark, np.where(gap > .05, .5, .68)), dark)
        if dy < 0 or dx < 0:
            lite = np.where(other & (gap < -.03), 1.2, lite)
    k = np.where(dark < 1, dark, lite)[..., None]
    out = np.where(k != 1, PAL[quantise(np.clip(out * k + (k < 1) * np.array([.0, .008, .016]), 0, 1))], out)

    # silhouette, softer where the light hits
    void = lambda dy, dx: ~np.pad(solid, 2)[2 + dy:H + 2 + dy, 2 + dx:W + 2 + dx]
    # lines one or two pixels wide (wires, sparks, whiskers) keep their own colour
    lit = solid & ((void(-1, 0) & ~void(1, 0) & ~void(2, 0)) | (void(0, -1) & ~void(0, 1) & ~void(0, 2)))
    shade = solid & ((void(1, 0) & ~void(-1, 0)) | (void(0, 1) & ~void(0, -1)))
    for mask, f in ((lit, .42), (shade, .26)):
        out[mask] = PAL[quantise(np.clip(out * f + INK * .34, 0, 1))][mask]
    return np.dstack([out * solid[..., None], solid.astype(float)])


# --------------------------------------------------------------------------
# Scene
# --------------------------------------------------------------------------
def _world(w):
    """A studio for reflections: bright softbox upper left, cool strip on the right, dark floor below."""
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()

    def node(kind, props=None, **ins):
        n = t.nodes.new('ShaderNode' + kind)
        for k, v in (props or {}).items():
            setattr(n, k, v)
        for k, v in ins.items():
            s = n.inputs[int(k[1:])]
            t.links.new(v, s) if isinstance(v, bpy.types.NodeSocket) else setattr(s, 'default_value', v)
        return n.outputs[0]

    d = t.nodes.new('ShaderNodeTexCoord').outputs['Generated']

    def lobe(v, lo, hi):
        n = t.nodes.new('ShaderNodeVectorMath')
        n.operation = 'DOT_PRODUCT'
        t.links.new(d, n.inputs[0])
        n.inputs[1].default_value = v
        return node('MapRange', dict(interpolation_type='SMOOTHSTEP'), _0=n.outputs['Value'], _1=lo, _2=hi, _3=0., _4=1.)

    def mix(f, a, b):
        n = t.nodes.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        for s, v in ((0, f), (6, a), (7, b)):
            t.links.new(v, n.inputs[s]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[s], 'default_value', v)
        return n.outputs[2]

    c = mix(lobe((0, 1, 0), -.9, .9), (.10, .09, .10, 1), (.62, .72, .80, 1))
    c = mix(lobe((0, 0, 1), .80, 1.0), c, (.60, .64, .66, 1))
    c = mix(lobe((.93, -.12, .34), .90, .955), c, (.8, 1.05, 1.15, 1))
    c = mix(lobe((-.56, .62, .55), .74, .88), c, (3.4, 3.2, 2.9, 1))
    path = t.nodes.new('ShaderNodeLightPath').outputs['Is Diffuse Ray']
    c = mix(path, c, mix(lobe((0, 1, 0), -1., 1.), (.22, .20, .24, 1), (.48, .55, .62, 1)))
    bg = t.nodes.new('ShaderNodeBackground')
    t.links.new(c, bg.inputs[0])
    t.links.new(bg.outputs[0], t.nodes.new('ShaderNodeOutputWorld').inputs[0])


def stage(samples=16):  # each sprite pixel averages 16 of these again
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.render.engine = 'CYCLES'
    pref = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('CUDA', 'OPTIX', 'HIP', 'METAL', 'ONEAPI'):  # CUDA first: OptiX spends minutes compiling the edge-wear shaders
        try:
            pref.compute_device_type = kind
        except TypeError:
            continue
        pref.get_devices()
        if any(d.type == kind for d in pref.devices):
            for d in pref.devices:
                d.use = d.type == kind
            sc.cycles.device = 'GPU'
            break
    cy = sc.cycles
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = samples, True, .02
    cy.use_denoising, cy.denoiser, cy.denoising_use_gpu = True, 'OPENIMAGEDENOISE', True
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transparent_max_bounces = 5, 2, 3, 8
    cy.sample_clamp_indirect = 4
    cy.caustics_reflective = cy.caustics_refractive = False
    sc['samples'] = samples
    sc.world = sc.world or bpy.data.worlds.new('w')
    _world(sc.world)
    for name, frm, e, col, soft in (('key', (-.62, .68, .78), 2.7, (1, .95, .86), 9), ('rim', (.85, -.35, .22), 1.5, (.62, .86, 1), 14), ('kick', (-.5, -.8, .3), .5, (1, .72, .5), 20)):
        L = bpy.data.lights.new(name, 'SUN')
        L.energy, L.color, L.angle = e, col, math.radians(soft)
        o = bpy.data.objects.new('stage.' + name, L)
        o.rotation_euler = Vector(frm).to_track_quat('Z', 'Y').to_euler()
        sc.collection.objects.link(o)
    cam = bpy.data.objects.new('stage.cam', bpy.data.cameras.new('cam'))
    cam.data.type = 'ORTHO'
    cam.location = (0, 0, 40)
    cam.data.clip_end = 200
    sc.collection.objects.link(cam)
    sc.camera = cam
    g = bpy.data.materials.new('stage.guide')
    g.use_nodes = True
    t = g.node_tree
    t.nodes.clear()
    pos, info = t.nodes.new('ShaderNodeSeparateXYZ'), t.nodes.new('ShaderNodeSeparateColor')
    t.links.new(t.nodes.new('ShaderNodeNewGeometry').outputs['Position'], pos.inputs[0])
    t.links.new(t.nodes.new('ShaderNodeObjectInfo').outputs['Color'], info.inputs[0])
    com, em = t.nodes.new('ShaderNodeCombineColor'), t.nodes.new('ShaderNodeEmission')
    t.links.new(pos.outputs[2], com.inputs[0])
    t.links.new(info.outputs[0], com.inputs[1])
    t.links.new(info.outputs[1], com.inputs[2])
    t.links.new(com.outputs[0], em.inputs[0])
    t.links.new(em.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return cam


def shoot(path, w, h, kind):
    """kind 'beauty' is the lit render; 'guide' stores height and part id per pixel."""
    sc, cy = bpy.context.scene, bpy.context.scene.cycles
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    beauty = kind == 'beauty'
    im = sc.render.image_settings
    im.file_format = 'PNG' if beauty else 'OPEN_EXR'
    im.color_mode = 'RGBA'
    im.color_depth = '8' if beauty else '32'
    if beauty:
        im.compression = 0
    path = os.path.splitext(path)[0] + ('.png' if beauty else '.exr')
    sc.render.filepath = path
    sc.view_layers[0].material_override = None if beauty else bpy.data.materials['stage.guide']
    cy.samples, cy.use_denoising = (sc['samples'], True) if beauty else (1, False)
    cy.pixel_filter_type, cy.filter_width = ('BLACKMAN_HARRIS', 1.2) if beauty else ('BOX', .01)
    sc.render.dither_intensity = 0
    bpy.ops.render.render(write_still=True)
    return load(path)


def fan_out(script, blend, workers, extra=()):
    """Run this script again in several Blender processes; each renders its share and saves a .npz."""
    import subprocess
    import sys
    import tempfile
    out = tempfile.mkdtemp()
    base = [bpy.app.binary_path, '-b'] + ([blend] if blend else ['--factory-startup']) + ['-P', script, '--', *extra]
    jobs = [subprocess.Popen(base + ['--part', str(k), str(workers), os.path.join(out, '%d.npz' % k)], stdout=subprocess.DEVNULL)
            for k in range(workers)]
    if any(j.wait() for j in jobs):
        print('RENDER WORKER FAILED')
        sys.exit(1)
    merged = {}
    for k in range(workers):
        with np.load(os.path.join(out, '%d.npz' % k)) as z:
            merged.update({key: z[key].astype(np.float32) / 255 for key in z.files})
    return merged


def bank(path, images):
    np.savez(path, **{k: np.round(v * 255).astype(np.uint8) for k, v in images.items()})


def tag_ids(objs):
    """Give every mesh a distinct colour for the guide pass."""
    for i, o in enumerate(objs):
        n = (i * 7919 + 13) % 4913
        o.color = ((n % 17) / 16, (n // 17 % 17) / 16, (n // 289 % 17) / 16, 1)
