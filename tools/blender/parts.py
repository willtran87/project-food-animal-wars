"""Shared building blocks: grips, jars, lenses, flames, bones, toast."""
from kit import *


def soft(pts, n=4):
    """Round a closed outline into a smooth curve."""
    k, out = len(pts), []
    for i in range(k):
        a, b, c, d = (Vector((*pts[(i + o) % k], 0)) for o in (-1, 0, 1, 2))
        for s in range(n):
            t = s / n
            v = .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            out.append((v.x, v.y))
    return out


def grip(y0, y1, r=.1, m='wood', x=0, z=.14, collar='brass', ring=True):
    """Turned handle with ferrule, pommel and hanging ring."""
    n = y1 - y0
    lathe([(r * .82, 0), (r * 1.12, n * .1), (r * 1.22, n * .3), (r * .98, n * .62), (r * .92, n * .8), (r * 1.04, n * .94), (r, n)], m, x=x, y=y0, z=z, soft=True)
    for t in (.24, .3, .36):
        tor(x, y0 + n * t, z, r * 1.2, .012, 'ink', axis='y')
    cyl(x, y1 - .02, z, r * 1.12, .14, collar, axis='y', bevel=.02)
    tor(x, y1 - .07, z, r * 1.14, .02, collar, axis='y')
    tor(x, y1 + .03, z, r * 1.14, .02, collar, axis='y')
    cyl(x, y0 + .02, z, r * 1.1, .1, collar, axis='y', bevel=.025)
    if ring:
        tor(x, y0 - .05, z, r * .62, .022, 'steel')


def femur(x0, y0, x1, y1, r, z=.18, m='bone', knob=1.35, ends=(1, 1)):
    """Bone with a waisted shaft and paired knuckles, melted into one surface."""
    a, b = Vector((x0, y0, z)), Vector((x1, y1, z))
    d = (b - a).normalized()
    s = Vector((-d.y, d.x, 0))
    parts = [([a, a.lerp(b, .5)], r * 1.02, r * .84), ([a.lerp(b, .5), b], r * .84, r * 1.02)]
    for p, on, o in ((a, ends[0], -1), (b, ends[1], 1)):
        if on:
            for k in (-1, 1):
                q = p + s * k * r * .85 + d * o * r * .3
                parts.append((q.x, q.y, q.z, (r * knob, r * knob * 1.05, r * knob * .95)))
    return fuse(m, *parts, voxel=.024, smooth=3, amp=.02, freq=6)


def label(x, y, z, r, h, m='cream', half=58):
    """Paper label wrapped round the front of a jar standing along Y."""
    m = {'cream': 'pCream', 'amber': 'pAmber', 'red': 'pRed', 'redD': 'pRedD', 'butter': 'pButter'}.get(m, m)
    return lathe([(r + .006, -h / 2), (r + .006, h / 2)], m, x=x, y=y, z=z, arc=(270 - half, 270 + half))


def vessel(profile, x=0, y=0, z=.22, fluid=None, level=.8, m='glass', back='glassD', wall=.045):
    """Clear bottle: dark back wall, liquid with a surface ring, clear front. Put contents near z + radius * .6."""
    lathe([(r * .97, h) for r, h in profile], back, x=x, y=y, z=z - .02, arc=(0, 180))
    if fluid:
        h0, h1 = profile[0][1] + wall, profile[0][1] + (profile[-1][1] - profile[0][1]) * level
        inner = [(max(r - wall, .02), max(h, h0)) for r, h in profile if h < h1]
        ra = next((a[0] + (b[0] - a[0]) * (h1 - a[1]) / max(1e-4, b[1] - a[1]) for a, b in zip(profile, profile[1:]) if a[1] <= h1 <= b[1]), profile[-1][0])
        lathe(inner + [(max(ra - wall, .02), h1)], fluid, x=x, y=y, z=z)
        tor(x, y + h1, z, max(ra - wall, .02), .014, 'cream' if fluid in ('soup', 'syrup') else fluid, axis='y')
    lathe(profile, m, x=x, y=y, z=z)


def lens(x, y, z, r, glow, rim='brass', lugs=0):
    """Glowing eyepiece with a stepped bezel and a highlight."""
    cyl(x, y, z, r * 1.3, .1, 'dark', bevel=.02)
    ball(x, y, z + .03, (r, r, r * .42), glow)
    tor(x, y, z + .06, r * 1.08, r * .17, rim)
    for i in range(lugs):
        a = math.tau * (i + .5) / lugs
        cyl(x + r * 1.3 * math.cos(a), y + r * 1.3 * math.sin(a), z + .05, r * .16, .06, 'steel', seg=6, bevel=.006)
    shine(x - r * .34, y + r * .36, z + .03 + r * .4, r * .22, r * .13, 35)


def shell(x, y, z, n, r, rot=0, tip='copper'):
    """Cartridge lying on the bench, pointing up before rotation."""
    with at(x, y, z, rot=rot):
        lathe([(r * 1.08, 0), (r * 1.08, .025), (r * .86, .035), (r * .98, .055), (r, n * .66), (r * .74, n * .74)], 'brass', bevel=.004)
        lathe([(r * .72, n * .72), (r * .7, n * .82), (r * .42, n * .95), (r * .1, n)], tip, soft=True)


def flame(x, y, s=1, z=.3, lean=0, core=True):
    """Three nested tongues of fire."""
    with at(x, y, 0, rot=lean):
        for k, m, dz in ((1, 'gRed', 0), (.7, 'gAmber', .06), (.4, 'gWhite', .11)):
            if k < .5 and not core:
                continue
            q = s * k
            o = -.2 * s * (1 - k)
            pts = [(0, -.3), (.2, -.24), (.27, -.04), (.2, .12), (.24, .3), (.1, .18), (.07, .32), (.0, .56), (-.08, .3), (-.13, .16), (-.22, .26), (-.27, .02), (-.2, -.22)]
            poly(soft([(px * q, py * q + o) for px, py in pts], 3), z + dz * s, .1 * s, m, bevel=.03 * q)


def egg(x, y, z=.2, s=1, rot=0):
    """Fried egg with a crisp frilled edge."""
    pts = [(r * math.cos(a), r * .86 * math.sin(a)) for a, r in ((i * math.tau / 11, .3 + .05 * math.sin(i * 2.6) + .03 * math.cos(i * 4.1)) for i in range(11))]
    with at(x, y, z, rot=rot, s=s):
        poly(soft([(px * 1.05, py * 1.05) for px, py in pts], 5), 0, .035, 'crust', bevel=.012)
        poly(soft(pts, 5), .025, .05, 'white', bevel=.022)
        for a in (.6, 2.4, 4.4):
            ball(.2 * math.cos(a), .17 * math.sin(a), .05, (.045, .035, .015), 'white')
        ball(.02, .01, .06, (.14, .14, .1), 'syrup')
        shine(-.03, .06, .155, .035, .022, 30)


def slice_(x, y, z, s, d=.14, rot=0, burnt='crust', crumb='bread'):
    """Slice of toast: domed crust, open crumb, scorch marks."""
    pts = [(-.38, -.44), (.38, -.44), (.4, -.1), (.38, .12), (.47, .24), (.44, .4), (.26, .47), (-.26, .47), (-.44, .4), (-.47, .24), (-.38, .12), (-.4, -.1)]
    with at(x, y, z, rot=rot, s=s):
        poly(soft(pts, 4), 0, d, burnt, bevel=.04)
        poly(soft([(px * .84, py * .84) for px, py in pts], 4), d / 2, .05, crumb, bevel=.018)


def barrel(x0, x1, y, z, r, m='gun', bands=(), band='steel', muzzle=None, glow=None, bore=.62):
    """Gun barrel along X with reinforcing bands, a flared muzzle and a lit bore."""
    cyl((x0 + x1) / 2, y, z, r, x1 - x0, m, axis='x', bevel=.02)
    for b in bands:
        cyl(b, y, z, r * 1.16, .09, band, axis='x', bevel=.02)
        for a in (-1, 0, 1):
            ball(b, y + a * r * .72, z + r * 1.12 * math.cos(a * .72), .022, 'chrome', sub=3)
    if muzzle:
        lathe([(r * 1.05, 0), (r * 1.3, .05), (r * 1.34, .2), (r * 1.12, .24), (r * 1.12, .27), (r * 1.38, .3), (r * 1.38, .36), (r * bore, .37), (r * bore, .30)], muzzle, x=x1 - .06, y=y, z=z, axis='x', bevel=.01)
        cyl(x1 + .255, y, z, r * bore, .03, glow or 'ink', axis='x', bevel=.005)


def valve(x, y, z, r, m='red'):
    """Hand wheel with spokes."""
    tor(x, y, z, r, r * .17, m)
    for a in (0, 60, 120):
        box(x, y, z, r * 1.9, r * .17, r * .14, m, rot=a + 15, bevel=.01)
    cyl(x, y, z + .02, r * .27, r * .3, 'brass', seg=6, bevel=.01)


def veg(x, y, z, s=1, rot=0, kind='leaf'):
    """Herb leaf with a midrib."""
    with at(x, y, z, rot=rot, s=s):
        poly(soft([(0, -.2), (.1, -.08), (.11, .06), (0, .24), (-.11, .06), (-.1, -.08)], 4), 0, .035, kind, bevel=.015)
        tube([(0, -.26, .015), (0, 0, .032), (0, .2, .022)], .011, 'lime')


def ground(spine, edge, z=.1, d=.12, m='steel', hone='chrome', k=.62, n=6):
    """Knife blade lofted between a spine line and a cutting edge: a flat cheek, then a honed bevel."""
    S, E_ = path(spine, n), path(edge, n)
    R = [a.lerp(b, k) for a, b in zip(S, E_)]
    out = []
    for A, B, ha, hb, mm in ((S, R, d, d * 1.0, m), (R, E_, d * .98, .012, hone)):
        bm = bmesh.new()
        rings = [[bm.verts.new((a.x, a.y, 0)), bm.verts.new((a.x, a.y, ha)), bm.verts.new((b.x, b.y, hb)), bm.verts.new((b.x, b.y, 0))] for a, b in zip(A, B)]
        from kit import _skin, _emit
        _skin(bm, rings)
        out.append(_emit(bm, mm, Matrix.Translation((0, 0, z)), name='blade', sharp=24))
    tube([(v.x, v.y, z + d) for v in R], .012, 'chrome', smooth=False)
    return out


def cord(pts, r=.045, m='rubber', plug='brass'):
    """Plain cable with a plug at each end."""
    tube(pts, r, m)
    p = path(pts)
    for a, b in ((p[0], p[1]), (p[-1], p[-2])):
        d = (b - a).normalized()
        tube([a - d * .01, a + d * .09], r * 1.55, plug, smooth=False)


def flutes(profile, y0, z, turns, r, m='chrome', starts=2, n=170):
    """Raised spiral cutting edges that follow a lathe profile standing along Y."""
    lo, hi = profile[0][1], profile[-1][1]
    for k in range(starts):
        pts = []
        for i in range(n):
            h = lo + (hi - lo) * i / (n - 1)
            a, b = next((a, b) for a, b in zip(profile, profile[1:]) if h <= b[1] + 1e-6)
            R = a[0] + (b[0] - a[0]) * (h - a[1]) / max(1e-5, b[1] - a[1]) + r * .3
            t = math.tau * (k / starts + turns * i / (n - 1))
            pts.append((R * math.cos(t), y0 + h, z + R * math.sin(t)))
        tube(pts, r, m, smooth=False, r_end=r * .25)


def fins(x0, x1, y, z, r, n, m='gun'):
    """Cooling fins on a barrel along X."""
    with merged():
        for i in range(n):
            cyl(x0 + (x1 - x0) * i / max(1, n - 1), y, z, r, (x1 - x0) / n * .5, m, axis='x', bevel=.008, seg=40)


def chevrons(x, y, z, w, h, n, m='ink', slant=.35, d=.012):
    """Hazard stripes across a panel."""
    with merged():
        s = w / n
        for i in range(n):
            a = x - w / 2 + i * s
            k = h * slant
            poly([(a + s * .1, y - h / 2), (a + s * .6, y - h / 2), (min(a + s * .6 + k, x + w / 2), y + h / 2), (min(a + s * .1 + k, x + w / 2), y + h / 2)], z, d, m, bevel=0)


def eye(x, y, z, r, iris='gAmber', white='white', look=(0, 0), lid=None, pupil='ink'):
    """An eyeball. look: where it is looking; lid: material of a drooping eyelid."""
    ball(x, y, z, (r, r, r * .7), white)
    ball(x + look[0] * r * .3, y + look[1] * r * .3, z + r * .46, (r * .6, r * .6, r * .32), iris)
    ball(x + look[0] * r * .4, y + look[1] * r * .4, z + r * .68, (r * .3, r * .34, r * .16), pupil)
    shine(x - r * .28, y + r * .34, z + r * .86, r * .2, r * .13, 30)
    if lid:
        lathe([(r * 1.12, -r * .1), (r * .95, r * .5), (r * .4, r * .98), (.01, r * 1.06)], lid, x=x, y=y, z=z, axis='y', soft=True)


def bun(skin, pleats=True, eyes='ink', mouth=True, blush='fleshL', drip='lime', glint='white'):
    """The body every dumpling shares: a sagging ball of dough with a pleated crown and a small face."""
    fuse(skin, (0, -.1, .16, (.84, .68, .3)), (0, .26, .22, (.48, .42, .28)), (0, .56, .24, (.18, .16, .16)), voxel=.034)
    if pleats:
        with at(0, .5, .34):
            for i in range(12):
                a = math.tau * i / 12
                tube([(.05 * math.cos(a + .7), .06 * math.sin(a + .7), .14), (.24 * math.cos(a + .25), .2 * math.sin(a + .25), .1), (.44 * math.cos(a), .36 * math.sin(a) - .08, -.04)], .07, skin, r_end=.055)
            ball(0, 0, .17, (.13, .12, .08), skin)
    for s in (-1, 1):
        ball(s * .26, -.12, .46, (.12, .14, .06), eyes)
        ball(s * .26 - .035, -.06, .515, .04, glint)
        if blush:
            ball(s * .48, -.3, .4, (.09, .055, .03), blush)
    if mouth:
        tube([(-.12, -.32, .46), (0, -.39, .47), (.12, -.32, .46)], .028, 'ink')
    if drip:
        drips(0, -.58, .3, 1.0, [(-.42, .16), (-.12, .24), (.18, .14), (.44, .22)], drip, .07)
