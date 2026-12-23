"""The hardware that makes a war machine of a drone: guns, missile boxes, boosters, fins and angular plates, and what each drone carries.

fit(name) is called after a drone's own model has been built. Everything points to -Y. Guns get nodes named gun..., which the game aims
and kicks back, and empties named barrel1, barrel2 ... where their shots come from. Rockets sit in boxes on nodes named pod...
"""
import math

from drones import S, TAU, V, aim, at, box, bracket, cyl, hull, jet, lamp, lathe, mark, node, pair, part, rect, slit
from hs import stripes


# ------------------------------------------------------------------ parts, at the origin
def slant(w, d, h, mat, cut=.3, bevel=.025, top=.72):
    """A block with cut corners, wider below than on top and longer in front: the shape everything here is made of."""
    hull([(x * w / 2 * k, y, z * h / 2) for x in (-1, 1) for z, k in ((-1, 1 - cut), (-.35, 1), (.45, 1), (1, top)) for y in (-d / 2 * (1 if z < .5 else .8), d / 2 * (1 if z > -.5 else .86))], mat, bevel, 1)


def autogun(L=1.9, main='enamel', second='dark', glow='lamp', twin=True):
    """Two long barrels in a slotted shroud, a drum of rounds beside them."""
    slant(.52, .95, .5, main)
    slant(.6, .5, .36, second, .2)
    hull([(x, y, z) for x, y, z in ((-.2, -.4, .3), (.2, -.4, .3), (-.13, .4, .36), (.13, .4, .36), (-.2, -.45, .2), (.2, -.45, .2), (-.2, .42, .2), (.2, .42, .2))], second, .02)
    for x in (-.13, .13) if twin else (0,):
        cyl(x, -.72, .02, .1, .55, 'dark', 'y', .015, 12)
        cyl(x, -.45 - L * .4, .02, .062, L * .8, 'gun', 'y', .008, 12)
        for i in range(3):
            cyl(x, -.62 - i * .13, .02, .112, .035, 'steel', 'y', .006, 12)
        lathe([(.06, L * .8 + .36), (.1, L * .8 + .38), (.105, L * .8 + .62), (.07, L * .8 + .64), (.05, L * .8 + .5)], 'steel', 12, 'y', .008)
    box(0, -.45 - L * .34, .02, .36, .12, .12, second, .015)
    with at(.34, .12, -.05):
        lathe([(.1, -.2), (.24, -.17), (.24, .17), (.1, .2)], 'dark', 16, 'y', .015)
        lathe([(.1, .16), (.15, .22), (0, .23)], glow, 10, 'y')
    with at(0, -.48, -.17):
        lamp(.2, .05)


def rotary(L=1.7, main='enamel', second='dark', name=None, p=(0, 0, 0)):
    """The housing of a gun with six barrels; they are on a node of their own, see spinner()."""
    slant(.62, .9, .62, main)
    hull([(x, y, z) for x, y, z in ((-.26, -.38, .36), (.26, -.38, .36), (-.16, .44, .44), (.16, .44, .44), (-.24, -.4, .24), (.24, -.4, .24), (-.24, .44, .24), (.24, .44, .24))], second, .02)
    lathe([(.2, .4), (.3, .44), (.3, .62), (.24, .66)], 'gun', 18, 'y', .014)
    with at(-.36, .1, -.1):
        slant(.26, .6, .4, second, .2)


def spinner(L=1.7):
    for i in range(6):
        x, z = .135 * math.cos(TAU * i / 6), .135 * math.sin(TAU * i / 6)
        cyl(x, -.6 - L / 2, z, .045, L, 'gun', 'y', .006, 8)
    for k in (.35, .72, .98):
        cyl(0, -.6 - L * k, 0, .2, .09, 'steel' if k > .9 else 'dark', 'y', .012, 16)


def rail(L=2.3, main='enamel', second='dark', glow='coolant'):
    """A beam weapon: two rails with light between them, and a capacitor behind."""
    slant(.46, 1.0, .56, main)
    for s in (-1, 1):
        hull([(x * .11, y, s * z) for x in (-1, 1) for y, z in ((-.35, .1), (-.35, .27), (-L * .6, .24), (-L, .13), (-L, .08), (-L * .5, .09))], second, .015, 1)
        hull([(x * .13, y, s * z) for x in (-1, 1) for y, z in ((-.5, .25), (-.5, .31), (-L * .52, .28), (-L * .5, .23))], main, .012)
    rect(0, -.3 - L * .33, 0, .06, .1, L * .62, glow, 0)
    for i in range(4):
        box(0, -.55 - i * L * .15, 0, .25, .06, .3 - i * .025, 'gun', .01)
    for i in range(4):
        box(0, .12 + i * .13, .33, .34 - i * .03, .05, .2, 'steel', .008)


def missiles(cols=3, rows=2, main='enamel', second='dark', tip='heat', r=.13):
    """A box with the noses of its rockets showing, a lid above."""
    w, h = cols * r * 2.35 + .16, rows * r * 2.35 + .16
    slant(w + .12, 1.15, h + .12, main, .12, .03, .86)
    box(0, -.56, 0, w, .1, h, 'dark', .02)
    for i in range(cols):
        for j in range(rows):
            x, z = (i - (cols - 1) / 2) * r * 2.35, (j - (rows - 1) / 2) * r * 2.35
            with at(x, 0, z):
                lathe([(r * .8, .5), (r * 1.02, .56), (r * 1.02, .68), (r * .84, .68), (r * .8, .6)], 'gun', 12, 'y', .006)
                lathe([(r * .7, .55), (r * .62, .66), (r * .3, .8), (0, .86)], tip, 10, 'y')
    hull([(x * w * .54, y, z) for x in (-1, 1) for y, z in ((-.5, h * .5 + .08), (.45, h * .5 + .1), (-.95, h * .5 + .3), (-.95, h * .5 + .37), (.45, h * .5 + .17), (-.45, h * .5 + .2))], second, .02, 1)
    for s in (-1, 1):
        box(s * (w / 2 + .08), .1, 0, .08, .5, h * .6, second, .015)
        with at(s * (w / 2 + .13), .1, 0, rz=s * 90):
            lamp(.2, .05)


def tubes(n=2, L=1.1, r=.2, main='olive', second='dark', lift=48):
    """Mortars: short wide barrels that look up."""
    slant(.44 * n + .1, .8, .36, second)
    for i in range(n):
        with at((i - (n - 1) / 2) * r * 2.4, 0, .12, rx=90 - lift):
            lathe([(r * .7, -.12), (r * 1.12, -.08), (r * 1.12, .22), (r * .92, .28), (r * .92, L * .8), (r * 1.14, L * .84), (r * 1.14, L), (r * .78, L), (r * .74, L * .7)], main, 18, bevel=.012)
            lathe([(0, L * .72), (r * .76, L * .72)], 'heat', 12)
            for k in (.4, .55):
                lathe([(r * .92, L * k - .03), (r * 1.02, L * k), (r * .92, L * k + .03)], 'steel', 16)
    for s in (-1, 1):
        box(s * (.22 * n + .06), 0, .1, .08, .5, .4, main, .02)


def coil(h=1.1, r=.3, glow='coolant'):
    """An arc projector: copper rings round a mast, with a ball on top."""
    lathe([(r * 1.2, -.1), (r * 1.3, 0), (r * 1.1, .12), (r * .4, .16), (r * .3, h * .8), (r * .5, h * .84)], 'dark', 18, bevel=.014)
    for i in range(4):
        z = .24 + i * h * .15
        k = r * (1.02 - i * .12)
        lathe([(k * .7, z - .05), (k, z - .04), (k * 1.05, z), (k, z + .04), (k * .7, z + .05)], 'copper', 18)
    lathe([(0, h * .82), (r * .5, h * .88), (r * .62, h), (r * .4, h * 1.12), (0, h * 1.16)], glow, 16)


def booster(p, d=(0, 1, -.2), r=.34, main='enamel', second='dark', fins=True, up=(0, 0, 1)):
    """A thruster in an armoured cowl. d: where it blows. This one takes its place in the drone, not at the origin."""
    p, d = V(p), V(d).normalized()
    with aim(p, p + d, up=up):
        hull([(x * r * a, y * r * b, z * r) for z, a, b in ((-2.6, .5, .7), (-1.6, 1.15, 1.2), (-.1, 1.3, 1.25), (.55, 1.02, 1.0)) for x, y in ((-1, -.55), (-.55, -1), (.55, -1), (1, -.55), (1, .55), (.55, 1), (-.55, 1), (-1, .55))], main, .03, 1)
        for s in (-1, 1):
            hull([(s * r * x, y * r, z * r) for x, z in ((1.12, -1.5), (1.5, -.9), (1.55, .3), (1.2, .5)) for y in (-.4, .4)], second, .02)
            hull([(x * r, s * r * y, z * r) for y, z in ((1.05, -1.4), (1.42, -.7), (1.42, .1), (1.1, .4)) for x in (-.4, .4)], second, .02)
        if fins:
            for s in (-1, 1):
                hull([(s * r * x, y * .05, z * r) for x, z in ((1.3, -.8), (2.5, .5), (2.7, 1.5), (1.4, .4)) for y in (-1, 1)], main, .012)
    jet(p + d * r * .75, r * .84, d, size=r * 1.5)


def fin(a, b, w=.32, main='enamel', edge='dark', out=(1, 0, 0), light='lamp'):
    """A tall stabiliser with a dark leading edge and a light at its tip."""
    a, b = V(a), V(b)
    with aim(a, b, up=out):
        L = (b - a).length
        hull([(x * w, y, z * L) for x, z in ((-1, 0), (1, 0), (.95, .55), (.4, 1), (-.1, 1), (-.7, .4)) for y in (-.05, .05)], main, .015, 1)
        hull([(x * w, y, z * L) for x, z in ((-1.2, .02), (-.92, 0), (-.62, .42), (-.02, 1.02), (-.2, 1.04), (-.9, .4)) for y in (-.065, .065)], edge, .012)
        box(0, 0, -.02, w * 2.1, .2, .16, 'gun', .02)
        for s in (-1, 1):
            rect(.42 * w, s * .055, .5 * L, .07, .3, .02, light, 0)


def shell(p, w=.9, h=.9, d=.5, main='enamel', second='tide', rx=0, ry=0, rz=0, mark_='lamp', stripe=False):
    """A shoulder plate in three layers, with its outer face to -Y before it is turned."""
    with at(*p, rx=rx, ry=ry, rz=rz):
        hull([(x * w, y, z * h) for x, z in ((-.42, -.42), (.42, -.42), (.5, .1), (.36, .46), (-.36, .46), (-.5, .1)) for y in (.0, .12)], 'dark', .02)
        hull([(x * w, y, z * h) for x, y, z in ((-.5, .06, .12), (.5, .06, .12), (.4, .04, .52), (-.4, .04, .52), (-.3, -.24 * d, .4), (.3, -.24 * d, .4), (.38, -.34 * d, .1), (-.38, -.34 * d, .1))], main, .03, 1)
        hull([(x * w, y, z * h) for x, y, z in ((-.46, .05, .06), (.46, .05, .06), (.34, -.3 * d, .05), (-.34, -.3 * d, .05), (.26, .04, -.54), (-.26, .04, -.54), (.18, -.2 * d, -.46), (-.18, -.2 * d, -.46))], second, .03, 1)
        if stripe:
            with at(0, -.27 * d, -.12 * h, rx=8):
                stripes([(-w * .24, -.05), (w * .24, -.05), (w * .2, .06), (-w * .28, .06)], .02)
        with at(0, -.31 * d, .24 * h, rx=-18):
            lamp(w * .26, .055) if mark_ == 'lamp' else slit(w * .26, .055, mark_)


def skirt(R, z0, z1, n=8, main='enamel', second='tide', skip=(), k=.78, turn0=0, t=.12):
    """Flat plates round a body, from the height z0 down to z1, closing in by k."""
    for i in range(n):
        a = turn0 + 360 * i / n
        if any(abs((a - b + 180) % 360 - 180) < 180 / n for b in skip):
            continue
        w = math.pi * R / n * .92
        with at(rz=a):
            hull([(x * w * q, -r, z) for x in (-1, 1) for z, r, q in ((z0, R, 1), (z0 - .06, R + t, .94), ((z0 + z1) / 2, R * (1 + k) / 2 + t * 1.5, .84), (z1, R * k + t, .6), (z1, R * k, .64))], main if i % 2 else second, .025, 1)
            with at(0, -(R + t * 1.05), z0 - (z0 - z1) * .3, rx=-22):
                lamp(w * .5, .05) if i % 2 else box(0, .02, 0, w * .9, .06, .1, 'dark', .012)


def prow(p, w=1.1, h=1.1, main='enamel', second='tide', ahead=.5, glow='coolant'):
    """Two plates that meet in a sharp edge in front, with a lit slot between them."""
    with at(*p):
        for s in (-1, 1):
            hull([(s * x, y, z) for x, y, z in ((.04, -ahead, h * .1), (.04, -ahead * .7, h * .5), (w * .3, -ahead * .3, h * .58), (w * .52, .1, h * .3), (w * .5, .12, -h * .1), (w * .3, -.05, -h * .5), (.04, -ahead * .5, -h * .4), (.04, -.1, 0))], main, .03, 1)
            hull([(s * x, y, z) for x, y, z in ((.08, -ahead * 1.05, h * .02), (w * .26, -ahead * .66, h * .06), (w * .42, -ahead * .06, -h * .08), (w * .2, -ahead * .6, -h * .42), (.08, -ahead * .7, -h * .36), (.1, -ahead * .5, -.1))], second, .02)
        rect(0, -ahead * .92, h * .1, .05, h * .5, .06, glow, 0)


def vent(p, w=.5, n=4, rx=0, rz=0, mat='steel'):
    with at(*p, rx=rx, rz=rz):
        box(0, 0, 0, w + .1, .3, n * .1 + .06, 'dark', .02)
        for i in range(n):
            box(0, -.12, (i - (n - 1) / 2) * .1, w, .16, .035, mat, .006)


# ------------------------------------------------------------------ mounts
class Loadout:
    barrels = 0


def tipmark(p, parent):
    Loadout.barrels += 1
    mark('barrel%d' % Loadout.barrels, p, (0, -1, 0), parent)


KINDS = {  # what is built, and where its shots come from
    'gun': (lambda a, b, g: autogun(1.9, a, b, 'lamp'), [(-.13, -2.5, .02)]), 'short': (lambda a, b, g: autogun(1.2, a, b, 'lamp'), [(-.13, -1.9, .02)]),
    'long': (lambda a, b, g: autogun(3.0, a, b, 'lamp', False), [(0, -3.5, .02)]), 'rail': (lambda a, b, g: rail(2.3, a, b, g), [(0, -2.4, 0)]), 'lance': (lambda a, b, g: rail(3.2, a, b, g), [(0, -3.3, 0)]),
    'rotary': (lambda a, b, g: rotary(1.7, a, b), [(0, -2.4, 0)]), 'pods': (lambda a, b, g: missiles(3, 2, a, b, g), [(-.2, -.9, .1)]), 'box': (lambda a, b, g: missiles(2, 3, a, b, g), [(0, -.9, .2)]), 'rack': (lambda a, b, g: missiles(4, 2, a, b, g, .12), [(-.3, -.9, .1)]),
    'tubes': (lambda a, b, g: tubes(2, 1.2, .2, a, b), [(0, -.8, 1.0)]), 'tube': (lambda a, b, g: tubes(1, 1.5, .27, a, b), [(0, -1.0, 1.2)]), 'coil': (lambda a, b, g: coil(1.1, .3, g), [(0, 0, 1.15)]),
}


def arm(kind, p, root=None, main='enamel', second='dark', glow=None, both=True, name=None, r=.13, k=1., fires=True):
    """Mount a weapon at p, and its mirror image if both. root: where its arm grows out of the body. k: its scale. fires: whether its light fire leaves from here."""
    make, tips = KINDS[kind]
    tips = tips if fires else []
    glow = glow or ('heat' if kind in ('pods', 'box', 'rack') else 'coolant')
    p, name = V(p), 'gun' + (name or kind)

    def built():
        with at(*p):
            import mathutils
            with at(m=mathutils.Matrix.Scale(k, 4)):
                make(main, second, glow)
    if root:
        for s in (-1, 1) if both else (1,):
            bracket((s * root[0], root[1], root[2]), (s * p.x, p.y + .1, p.z - .06), r, 'dark')
    if both:
        pair(name, p, built)
        for t in tips:
            tipmark(p + V(t) * k, name + 'L')
            tipmark(V((-p.x - t[0] * k, p.y + t[1] * k, p.z + t[2] * k)), name + 'R')
    else:
        node(name, p, S.node)
        with part(name):
            built()
        for t in tips:
            tipmark(p + V(t) * k, name)
        if kind == 'rotary':
            node('roll' + name, p, name)
            with part('roll' + name):
                with at(*p):
                    spinner()


def pushers(x, y, z, r=.34, d=(.12, 1, -.25), main='enamel', second='dark', fins=True):
    for s in (1, -1):
        booster((s * x, y, z), (s * d[0], d[1], d[2]), r, main, second, fins)


def tails(x, y, z, L=1.3, lean=.35, back=.7, w=.3, main='enamel', edge='dark'):
    for s in (1, -1):
        fin((s * x, y, z), (s * (x + lean * L), y + back * L, z + L), w, main, edge, (s, 0, -.3))
