"""Every weapon a mech can carry, each with a model file of its own. One is built at a time:

    blender -b --factory-startup -P tools/blender/mech/build.py -- armoury:saber --export --texture 1024 --lite

Its pivot is a node named after the item. Parts that move by themselves are nodes below it: barrel slides back, <item>Spin turns.
"""
import arsenal
import banquet
import berry
import blight
import ember
import fused
import galley
import guns
import haul
import hs
import livewire
import mats
import melee
import smithy
import sushi
import toast
from hs import at, node, part

MAKE = {**melee.HELD, **melee.SLEEVES, **fused.HELD, **fused.SLEEVES, **galley.HELD, **banquet.HELD, **smithy.HELD, **ember.HELD, **ember.SLEEVES, **ember.SHOULDER, **haul.HELD, **blight.HELD, **livewire.HELD, **haul.SLEEVES, **haul.SHOULDER, **livewire.SHOULDER, **guns.SHOULDER, **guns.HAND,
        'cannon': toast.gun_mount, 'gatling': arsenal.gatling_mount, 'drill': arsenal.drill_sleeve, 'baguette': arsenal.baguette,
        'blaster': berry.blaster, 'bramble': berry.thornblade, 'cryo': sushi.cannon, 'swordfish': sushi.swordfish}
# Moving parts: node, pivot, and the function that models it, unless the weapon's own function does.
MOVES = {**{k: ('barrel', (0, 0, 0), f) for k, f in smithy.STRINGS.items()}, **{k: ('barrel', (0, 0, 0), None) for k in (*guns.SHOULDER, *guns.HAND, *ember.SHOULDER, *haul.SHOULDER, *livewire.SHOULDER)}, **{k: (*v, None) for k, v in {**melee.SPIN, **livewire.SPIN}.items()},
         'cannon': ('barrel', (0, -1.7, 0), toast.gun_barrel), 'gatling': ('gatlingSpin', (0, 0, 0), arsenal.gatling_spin), 'drill': ('drillBit', (0, 0, 0), arsenal.drill_bit), 'rotbore': ('rotboreSpin', (0, 0, 0), fused.rotbore_bit),
         'moltendrill': ('moltendrillSpin', (0, 0, 0), ember.moltenbit), 'blazingdrill': ('blazingdrillSpin', (0, 0, 0), ember.blazingbit),
         'longdrill': ('longdrillSpin', (0, 0, 0), haul.longbit)}
HOME = {'cannon': (5.3, -.9, -7.95)}  # modelled in place on Toast's shoulder


def build(name=None):
    if not name:
        return lineup()
    sub, pivot, make = MOVES.get(name, (None, None, None))
    node(name, (0, 0, 0))
    if sub:
        node(sub, pivot, name)
    for k, f in ((name, MAKE[name]), (sub, make)):
        if f:
            with part(k), at(*HOME.get(name, (0, 0, 0))):
                f()


def alone(name):
    """Build one weapon with nothing else in the way, and return its pivot."""
    hs.S.nodes, hs.S.meshes, hs.S.mirrors, hs.S.flips = {}, {}, {}, {}
    build(name)
    hs.finish(mats.get)
    return hs.S.nodes[name]


def lineup():
    """All of them side by side, to look at and work on in Blender."""
    for i, name in enumerate(MAKE):
        alone(name).location = (i % 8 * 7 - 24, i // 8 * 11, 0)
    hs.S.nodes, hs.S.meshes = {}, {}


def disarm():
    """Take the weapons off a mech that was just built: in battle they come from their own files."""
    import bpy
    for k, o in list(hs.S.nodes.items()):
        if k in MAKE or o.parent and o.parent.name in MAKE:
            hs.S.meshes.pop(k), hs.S.nodes.pop(k)
    for o in [o for o in bpy.data.objects if o.name in MAKE or o.name == 'barrel']:
        bpy.data.objects.remove(o)
