"""Mechanical parts the later frames share. Glow and paint are chosen by each frame."""
from hs import S, V, aim, at, bolt, box, cyl, greeble, hull, joint, lathe, loft, piston, rect, slab, tube
import math


def pipe(pts, r=.06, mat='rubber'):
    """Ribbed hose in machined collars."""
    tube(pts, r, mat, 10, rib=.16)
    for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        with aim(p, q):
            lathe([(r * 1.15, -r * .4), (r * 1.55, -r * .2), (r * 1.55, r * 1.1), (r * 1.15, r * 1.5)], 'gun', 12, bevel=.008)


def slot(w, h=.07, mat='lamp', frame='dark'):
    """A lit slot in a steel frame, facing -Y."""
    box(0, 0, 0, w + .07, .07, h + .07, frame, .012)
    rect(0, -.035, 0, w, .03, h, mat, .004)


def louvre(w, h, n=4, mat='lamp', frame='gun'):
    """Slits glowing between slanted bars, facing -Y."""
    rect(0, .0, 0, w, .02, h, mat, 0)
    for i in range(n + 1):
        with at(0, -.04, h * (i / n - .5), rx=-30):
            box(0, 0, 0, w + .04, .09, h * .34 / n, 'dark', .008)
    for s in (-1, 1):
        box(s * (w / 2 + .03), -.03, 0, .06, .12, h + .08, frame, .01)


def facet(pts, mat, t=.1, c=.05, panel=1, bolts=(), y=0, bevel=.018):
    """Angular plate facing -Y, with a crisp chamfer and bolts where given."""
    slab(pts, t, mat, c, bevel, panel, y=y, trim='gun')
    for a, b in bolts:
        bolt(a, y - t, b, .034)


def octa(w, d, z, c=.3, y=0, x=0):
    """Ring of eight points: a w by d rectangle (half sizes) with its corners cut."""
    c = min(w, d) * c
    return [(x + sx * a, y + sy * b, z) for sx, sy, a, b in ((1, -1, w, d - c), (1, 1, w, d - c), (1, 1, w - c, d), (-1, 1, w - c, d), (-1, 1, w, d - c), (-1, -1, w, d - c), (-1, -1, w - c, d), (1, -1, w - c, d))]


def coil(a, b, r, wire, turns, mat='steel'):
    """Compression spring between two cups."""
    L = (V(b) - V(a)).length
    with aim(a, b):
        n = round(turns * (12 if S.lite else 20))
        tube([(r * math.cos(math.tau * turns * i / n), r * math.sin(math.tau * turns * i / n), wire + (L - 2 * wire) * i / n) for i in range(n + 1)], wire, mat, 9, straight=True)
        for z, k in ((0, 1), (L, -1)):
            lathe([(r + wire * 1.5, z - .05 * k), (r + wire * 1.6, z + .04 * k), (r + wire * 1.3, z + .05 * k), (r * .5, z + .05 * k), (r * .5, z - .05 * k), (r + wire * 1.5, z - .05 * k)], 'gun', 24)


def socket(r=.3):
    """Empty weapon mount: a bolted ring looking up."""
    lathe([(r * .62, -.02), (r * .62, .09), (r * .72, .12), (r * .95, .12), (r, .08), (r, -.02)], 'gun', 28, bevel=.01)
    lathe([(r * .6, .02), (0, .02)], 'gap', 20)
    for i in range(0 if S.lite else 8):
        a = math.tau * i / 8
        with at(r * .83 * math.cos(a), r * .83 * math.sin(a), .12, rx=-90):
            bolt(0, 0, 0, .03)


def handle(y0, z=-.15, arms='dark', plate='gun', gap=.62, reach=1.05):
    """The back of a shield: two rails from y0 on, and between them the bar in the fist."""
    for s in (-1, 1):
        hull([(s * gap + a, y, z + h) for a in (-.13, .13) for y, h in ((y0, -1.35), (y0, 1.5), (y0 + .36, -.95), (y0 + .36, 1.15))], arms, .035, 1, trim='gun')
        hull([(s * gap + a, y, z + h) for a in (-.09, .09) for y, h in ((y0 + .3, -.5), (y0 + .3, .45), (reach + .13, -.17), (reach + .13, .17))], plate, .03, 1)
        joint(s * gap, reach, z, .17, .28, 'x', 'gun')
        piston((s * gap, y0 + .36, z + .95), (s * gap, reach - .09, z + .13), .065)
    cyl(0, reach, z, .075, gap * 2 - .04, 'steel', 'x', .01, 16)
    greeble((-.5, y0, z + .45), (.5, y0 + .26, z + 1.35), 24, 71, size=(.1, .3))
    greeble((-.5, y0, z - 1.15), (.5, y0 + .26, z - .45), 18, 72, size=(.1, .28))
