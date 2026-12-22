"""Render art/items.blend to pixel art.

    blender -b art/items.blend -P tools/blender/export_items.py
    ... -- --only fork,skillet      quick upright previews of a few items, atlas untouched

Writes assets/items/<id>.png (upright sprite, 48px per cell), assets/items.png + src/data/atlas.js
(all items in four rotations, each re-lit so the light always comes from the top left) and assets/icons.png.
"""
import json
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import pixel  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
PX, SS, GAP = 48, 4, .8
TMP = tempfile.mkdtemp()
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FOOT = json.load(open(os.path.join(ROOT, 'art', 'footprints.json'), encoding='utf8'))
cam = pixel.stage()
sc = bpy.context.scene

roots = {o.name.split('.', 1)[1]: o for o in bpy.data.objects if o.name.startswith('item.')}
icons = {o.name.split('.', 1)[1]: o for o in bpy.data.objects if o.name.startswith('icon.')}
home = {o: o.location.copy() for o in [*roots.values(), *icons.values()]}


MESH = {r: [o for o in r.children_recursive if o.type == 'MESH' and not o.get('cut')] for r in home}


def meshes(root):
    return MESH[root]


for r in home:
    pixel.tag_ids(meshes(r))


def render_batch(entries, px, ss, sheet):
    """entries: [(key, root, w, h, quarter_turns)] -> {key: rgba}. Many items per render."""
    out, todo = {}, list(entries)
    while todo:
        x = y = rowh = 0
        placed = []
        while todo:
            key, root, w, h, q = todo[0]
            W, H = (h, w) if q % 2 else (w, h)
            if any(p[1] is root for p in placed):
                break
            if x + W + GAP > sheet:
                x, y, rowh = 0, y + rowh + GAP, 0
            if y + H + GAP > sheet:
                break
            root.location = (-sheet / 2 + x + GAP / 2 + W / 2, sheet / 2 - y - GAP / 2 - H / 2, 0)
            root.rotation_euler = (0, 0, -math.pi / 2 * q)
            placed.append((key, root, x + GAP / 2, y + GAP / 2, W, H))
            x += W + GAP
            rowh = max(rowh, H)
            todo.pop(0)
        live = {p[1] for p in placed}
        for r in home:
            for o in meshes(r):
                o.hide_render = r not in live
        cam.data.ortho_scale = sheet
        n = int(sheet * px)
        b = pixel.shoot(os.path.join(TMP, 'b.png'), n * ss, n * ss, 'beauty')
        i = pixel.shoot(os.path.join(TMP, 'i.png'), n, n, 'guide')
        for key, _, x0, y0, W, H in placed:
            c, r, w, h = (int(round(v * px)) for v in (x0, y0, W, H))
            cut = b[r * ss:(r + h) * ss, c * ss:(c + w) * ss].copy()
            # broad light falloff from the top left keeps large flat faces from looking blank
            yy, xx = np.mgrid[0:cut.shape[0], 0:cut.shape[1]]
            t = (xx / cut.shape[1] + yy / cut.shape[0]) / 2
            if not FOOT.get(key[0], {}).get('bag'):
                cut[..., :3] = np.clip(cut[..., :3] * (1.05 - .14 * t)[..., None], 0, 1)
            out[key] = pixel.pixelate(cut, i[r:r + h, c:c + w], ss)
    return out


cells = {iid: [int(v) for v in r['cells']] for iid, r in roots.items()}
if '--only' in ARGS:
    pick = ARGS[ARGS.index('--only') + 1].split(',')
    for (iid, _), im in render_batch([((i, 0), roots[i], *cells[i], 0) for i in pick], PX, SS, 12).items():
        pixel.save(im, os.path.join(ROOT, 'assets', 'items', iid + '.png'))
    print('PREVIEWED', len(pick))
    sys.exit(0)
if '--part' in ARGS:
    k, n, path = ARGS[ARGS.index('--part') + 1:][:3]
    mine = [((iid, q), roots[iid], *cells[iid], q) for q in range(4) if q % int(n) == int(k) for iid in roots]
    pixel.bank(path, {'%s|%d' % key: im for key, im in render_batch(mine, PX, SS, 20).items()})
    sys.exit(0)
# icons first, so the workers have the graphics card to themselves afterwards
IP = 32
ic = render_batch([(k, r, 1, 1, 0) for k, r in icons.items()], IP, 6, 10)
sprites = {(k.split('|')[0], int(k.split('|')[1])): v for k, v in pixel.fan_out(os.path.abspath(__file__), bpy.data.filepath, 4).items()}
for iid in roots:
    pixel.save(sprites[(iid, 0)], os.path.join(ROOT, 'assets', 'items', iid + '.png'))

# shelf-pack the atlas, tallest first
AW, x, y, rowh, spots = 2048, 0, 0, 0, {}
for key, im in sorted(sprites.items(), key=lambda kv: (-kv[1].shape[0], kv[0])):
    h, w = im.shape[:2]
    if x + w > AW:
        x, y, rowh = 0, y + rowh, 0
    spots[key] = (x, y, w, h)
    x += w
    rowh = max(rowh, h)
atlas = np.zeros((y + rowh, AW, 4))
for key, (x, y, w, h) in spots.items():
    atlas[y:y + h, x:x + w] = sprites[key]
pixel.save(atlas, os.path.join(ROOT, 'assets', 'items.png'))

strip = np.zeros((IP, IP * len(ic), 4))
for n, k in enumerate(ic):
    strip[:, n * IP:(n + 1) * IP] = ic[k]
pixel.save(strip, os.path.join(ROOT, 'assets', 'icons.png'))

data = {iid: [list(spots[(iid, q)]) for q in range(4)] for iid in roots}
with open(os.path.join(ROOT, 'src', 'data', 'atlas.js'), 'w', encoding='utf8', newline='\n') as f:
    f.write('// Generated by tools/blender/export_items.py: [x, y, w, h] for rotations 0-3.\n')
    f.write('export const PX = %d;\nexport const ATLAS = %s;\n' % (PX, json.dumps(data, separators=(',', ':'))))
    f.write('export const ICONS = %s;\n' % json.dumps(list(ic)))
print('EXPORTED', len(roots), 'items', atlas.shape, len(ic), 'icons')
