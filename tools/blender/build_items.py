"""Build every item model into art/items.blend (one collection per item, laid out on a labelled shelf).

    blender -b -P tools/blender/build_items.py

Open art/items.blend to edit a model by hand, save, then run export_items.py to refresh the sprites.
Re-running this script regenerates the .blend from code and discards hand edits.
"""
import inspect
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import kit  # noqa: E402
import models_armour, models_food, models_fused, models_gadgets, models_pilots_gear, models_racks, models_shop, models_weapons  # noqa: E402,E401,F401
import models_citrus, models_cores, models_counter, models_critters, models_ember, models_galley, models_haul, models_orchard, models_smithy, models_table, models_truffle  # noqa: E402,E401,F401

ROOT = os.path.dirname(os.path.dirname(HERE))
FOOT = json.load(open(os.path.join(ROOT, 'art', 'footprints.json'), encoding='utf8'))

bpy.ops.wm.read_factory_settings(use_empty=True)
# newer weapons only exist as the mech carries them, see mech/armoury.py
GEAR = os.path.join(ROOT, 'assets', 'mechs', 'gear')
for i in [i for i in FOOT if i not in kit.REG and os.path.exists(os.path.join(GEAR, i + '.glb'))]:
    del FOOT[i]
missing = [i for i in FOOT if i not in kit.REG]
extra = [i for i in kit.REG if i not in FOOT]
if missing or extra:
    print('MODEL MISMATCH missing', missing, 'extra', extra)
    sys.exit(1)

x = y = rowh = 0
for iid, f in FOOT.items():
    if x + f['w'] > 30:
        x, y, rowh = 0, y - rowh - 1.2, 0
    root = kit.begin(iid)
    fn = kit.REG[iid]
    fn(int(iid[-1])) if inspect.signature(fn).parameters else fn()
    root.location = (x + f['w'] / 2, y - f['h'] / 2, 0)
    root['item_name'] = f['name']
    root['cells'] = [f['w'], f['h']]
    x += f['w'] + .6
    rowh = max(rowh, f['h'])

# every model has to stay inside its cells, or the sprite would be cut off at the edge
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
for iid, f in FOOT.items():
    root = bpy.data.objects['item.' + iid]
    pts = [root.matrix_world.inverted() @ o.matrix_world @ v.co for o in root.children_recursive if o.type == 'MESH' and not o.get('cut')
           for v in o.evaluated_get(deps).data.vertices]
    over = [round(max(abs(p[a]) for p in pts) - f[k] / 2, 3) for a, k in ((0, 'w'), (1, 'h'))]
    if max(over) > -.012:
        k = min(1 - (o + .015) / (f[n] / 2 + o) for o, n in zip(over, 'wh'))
        root.scale = (k, k, k)
        if k < .94:
            print('SHRUNK TO FIT', iid, round(k, 2))

y -= 6
for i, (name, fn) in enumerate(models_cores.ICONS.items()):
    root = kit.begin(name, 'icon.')
    fn()
    root.location = (i * 1.4, y, 0)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'art', 'items.blend'), compress=True)
print('BUILT', len(FOOT), 'items', len(models_cores.ICONS), 'icons', len(bpy.data.objects), 'objects')
