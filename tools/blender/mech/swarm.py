"""The swarm, after picture 36: small insect-like machines with living tissue at their core."""
from drones import *  # noqa: F401,F403
from drones import S, TAU, V, aim, at, blob, body, bolt, box, bracket, chain, cyl, flex, hull, jet, lamp, lathe, lens, limb, mark, math, node, pair, pane, part, random, rect, rib_lamps, roe, slit, strap, swell, taper, torch, tube, turn, walks
from galley import drip, rime


def leechpod():
    """A leech that hovers upright: drill teeth in front, a blood tank in its belly."""
    path = [V(p) for p in ((0, .5, -2.0), (0, .35, -1.2), (0, .3, -.2), (0, .3, .7), (0, .0, 1.45), (0, -.55, 1.8), (0, -.95, 1.8))]
    q = body(path, lambda u, a: swell((0, .2), (.12, .52), (.4, .74), (.62, .68), (.82, .56), (1, .5))(u) * (1 + .055 * math.sin(u * 46) + .02 * math.sin(a * 5 + u * 9)), 'leech', 22, .07)
    # mouth: rings of steel teeth
    with at(0, -.95, 1.8):
        lathe([(.42, -.06), (.62, -.04), (.66, .08), (.6, .18), (.46, .16), (.4, .04), (.42, -.06)], 'gun', 26, 'y', .012)
        lathe([(0, .02), (.4, .05)], 'gap', 18, 'y')
        for r, n, L, k in ((.5, 13, .34, .0), (.36, 9, .26, 14)):
            for i in range(n):
                with at(ry=i * 360 / n + k):
                    taper([(0, -.08, r), (0, -.26, r * .84), (0, -.26 - L * .5, r * .4)], .075, .008, 'steel', 6, .1)
    for i, v in enumerate((.2, .5, .72)):  # steel straps
        p, t = q[int(v * (len(q) - 1))], (q[int(v * (len(q) - 1)) + 1] - q[int(v * (len(q) - 1))]).normalized()
        r = (.66, .8, .68)[i]
        with aim(p, p + t):
            lathe([(r - .06, -.1), (r + .02, -.1), (r + .05, 0), (r + .02, .1), (r - .06, .1)], 'dark', 24, bevel=.012)
            for a in range(0, 360, 60):
                with at(*turn(a, r + .05), rz=a):
                    box(0, 0, 0, .26, .09, .24, 'enamel' if a % 120 else 'gun', .016)
                    if a % 120 == 0:
                        rect(0, -.05, 0, .16, .03, .05, 'lamp', 0)
    with at(0, -.42, -.35):  # the tank
        lathe([(.18, -.52), (.27, -.46), (.27, .46), (.18, .52)], 'butter', 16)
        for h in (-.5, .5):
            lathe([(.1, h - .1), (.31, h - .08), (.31, h + .08), (.1, h + .1)], 'gun', 16, bevel=.012)
        for s in (-1, 1):
            box(s * .28, .0, 0, .07, .12, 1.0, 'dark', .012)
    mark('eye', (0, -.8, -.35), (0, -1, 0))
    mark('muzzle', (0, -1.3, 1.8), (0, -1, 0))
    for z, k in ((.55, 1.), (-.1, 1.05), (-.75, .95), (-1.25, .8)):
        for s in (-1, 1):
            a, b, c = V((s * .6 * k, .2, z)), V((s * 1.05 * k, .05, z + .1)), V((s * 1.15 * k, -.25, z - .28))
            bracket(a, b, .06, 'dark')
            taper([b, c.lerp(b, .4), c], .055, .012, 'crab', 7, .08)
    jet((0, .5, -2.05), .3)
    blob((0, .3, 2.0), .01, 'dark')


def brainlump(c, rad, seed=0):
    """Folded pink tissue."""
    import bmesh
    import numpy as np
    from hs import emit, fbm
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4 if S.lite else 5, radius=1)
    co = np.array([v.co for v in bm.verts])
    f = np.abs(fbm(co * 2.1 + seed * 3.1 + 5, 2) - .5) * 2
    fold = np.clip(f / .16, 0, 1) ** .7
    mid = np.clip(np.abs(co[:, 0]) / .07, 0, 1)
    k = .87 + .13 * np.minimum(fold, mid)
    for v, q, m in zip(bm.verts, co, k):
        v.co = V((q[0] * rad[0], q[1] * rad[1], q[2] * rad[2])) * float(m) + V(c)
    emit(bm, 'brain')


def jammers(p, r=.17, gap=.44, mat='spore'):
    """Three lamps in a row, as one block."""
    with at(*p):
        hull([(x, y, z) for x, z in ((-gap - .3, -.12), (-gap - .3, .14), (-gap, .28), (gap, .28), (gap + .3, .14), (gap + .3, -.12), (gap, -.26), (-gap, -.26)) for y in (.16, -.06)], 'dark', .025, 1)
        for i in (-1, 0, 1):
            with at(i * gap, -.05, .0):
                lathe([(r * 1.0, 0), (r * 1.2, .02), (r * 1.15, .12), (r * .9, .12), (r * .84, .04)], 'gun', 18, 'y', .008)
                lathe([(0, .1), (r * .5, .09), (r * .9, .05)], mat, 16, 'y')
        for s in (-1, 1):
            rect(s * (gap + .26), -.06, .0, .05, .03, .14, 'lamp', 0)


@walks
def scrambler():
    """A brain in a clamp on eight cable legs."""
    c = V((0, 0, 1.75))
    brainlump(c + V((0, .1, .12)), (1.02, .95, .66), 2)
    lathe_ring = [(.7, -.5), (1.02, -.36), (1.12, -.1), (1.06, .02), (.9, -.04), (.7, -.2)]
    with at(*(c + V((0, .1, -.05))), s=1):
        lathe(lathe_ring, 'dark', 26, bevel=.015)
        for a in range(20, 341, 40):
            with at(*turn(a, 1.1, -.1), rz=a):
                box(0, 0, 0, .3, .14, .24, 'gun', .02)
                rect(0, -.075, 0, .16, .03, .05, 'lamp', 0)
        for a in (55, 125, 235, 305):
            strap([turn(a, 1.1, 0), turn(a, 1.04, .34), turn(a, .74, .66)], .2, .08, 'dark', turn(a, 1) + V((0, 0, .7)))
            with at(*turn(a, .98, .46), rz=a, rx=-42):
                hull([(x, y, z) for x, z in ((-.2, -.18), (.2, -.18), (.15, .2), (-.15, .2)) for y in (.02, -.1)], 'enamel', .02, 1)
    jammers(c + V((0, -1.0, -.2)))
    mark('eye', c + V((0, -1.25, -.2)), (0, -1, 0))
    for s in (-1, 1):
        q = [c + V((s * .3, -.5, .65)), c + V((s * .45, -.75, 1.2)), c + V((s * .7, -1.05, 1.42))]
        taper(q, .045, .02, 'gun', 6, .1)
        cyl(*q[-1], .05, .16, 'lamp', 'y', 0, 8)
    for i, (y, reach, fwd) in enumerate(((-.62, 1.9, -1.15), (-.22, 2.25, -.5), (.32, 2.25, .45), (.75, 1.9, 1.25))):
        hip = V((1.0, y + .1, 1.62))

        def limb_(hip=hip, reach=reach, fwd=fwd):
            k = V((hip.x + reach * .42, hip.y + fwd * .35, 2.55 - i * .05))
            a = V((hip.x + reach * .86, hip.y + fwd * .8, 1.15))
            f = V((hip.x + reach, hip.y + fwd, .0))
            tube([hip, k, a], .1, 'rubber', 10, rib=.2)
            for u, v in ((hip, k), (k, a)):
                with aim(u.lerp(v, .42), u.lerp(v, .62)):
                    lathe([(.1, 0), (.16, .03), (.16, .2), (.1, .23)], 'dark', 12, bevel=.01)
            with aim(a + V((0, 0, .1)), f):
                lathe([(.1, -.05), (.15, .0), (.13, .24), (.08, .3)], 'gun', 12, bevel=.01)
            taper([a, a.lerp(f, .5) + V((.05, 0, 0)), f], .09, .012, 'steel', 7, .1)
            blob(hip, .17, 'gun', sub=2)
        pair('leg%d' % (i + 1), hip, limb_, 'scrambler')


def gunner():
    """The same tissue, driving a gun."""
    brainlump((0, .75, .0), (.72, .82, .66), 5)
    lathe_c = [(.5, -.72), (.72, -.6), (.78, -.36), (.7, -.26), (.5, -.3)]
    with at(0, .75, 0):
        lathe(lathe_c, 'dark', 24, bevel=.015)
        for a in (90, 180, 270):
            strap([turn(a, .76, -.4), turn(a, .84, .0), turn(a, .66, .45), turn(a, .4, .66)], .2, .08, 'dark', turn(a, 1) + V((0, 0, .5)))
            with at(*turn(a, .84, .05), rz=a):
                box(0, 0, 0, .3, .12, .3, 'enamel', .02)
    jet((0, .75, -.78), .36)
    # the barrel
    with at(0, 0, -.12):
        hull([(x, y, z) for y, w, h in ((.3, .36, .34), (-.9, .32, .3), (-1.1, .24, .24)) for x, z in ((-w, -h * .6), (-w, h * .6), (-w * .5, h), (w * .5, h), (w, h * .6), (w, -h * .6), (w * .5, -h), (-w * .5, -h))], 'enamel', .025, 2)
        for s in (-1, 1):
            for i in range(4):
                with at(s * .36, -.25 - i * .13, .02, rz=s * 90, ry=s * 14):
                    rect(0, 0, 0, .06, .05, .24, 'coolant', 0)
        lathe([(.2, .9), (.3, 1.0), (.33, 1.1), (.33, 1.5), (.26, 1.56), (.24, 1.9), (.3, 1.95), (.33, 2.1), (.3, 2.3), (.2, 2.32), (.17, 2.1)], 'gun', 24, 'y', .014)
        hull([(x, y, z) for y in (-1.14, -1.48) for x, z in ((-.38, -.16), (-.38, .2), (-.2, .4), (.2, .4), (.38, .2), (.38, -.16))], 'violet', .025, 1)
        lathe([(0, 2.14), (.16, 2.16)], 'heat', 16, 'y')
        lathe([(.31, 2.26), (.35, 2.28), (.35, 2.4), (.24, 2.42)], 'copper', 22, 'y', .01)
        for s in (-1, 1):  # fins
            hull([(s * x, y, z) for x, y in ((.2, -1.1), (.75, -1.35), (.7, -.95), (.24, -.6)) for z in (-.34, -.28)], 'enamel', .012)
        with at(0, -.75, .3):
            box(0, 0, .16, .2, .5, .2, 'dark', .02)
            hull([(x, y, z) for x in (-.24, .24) for y, z in ((.35, .24), (-.35, .24), (.25, .46), (-.25, .4))], 'enamel', .02, 1)
            rect(0, -.33, .34, .26, .03, .08, 'coolant', 0)
    mark('muzzle', (0, -2.5, -.12), (0, -1, 0))
    with at(.62, .1, .06, rz=52):
        jammers((0, -.1, 0), .14, .32)
    with at(-.62, .1, .06, rz=-52):
        jammers((0, -.1, 0), .14, .32)
    mark('eye', (0, -.4, .1), (0, -1, 0))
    # the jar of berry juice
    with at(0, .8, .78):
        lathe([(.3, -.2), (.5, -.12), (.52, .0), (.4, .06)], 'dark', 22, bevel=.014)
        lathe([(.3, .0), (.46, .06), (.48, .2), (.48, .62), (.44, .72)], 'juice', 24)
        lathe([(.44, .72), (.48, .74), (.46, .9), (.34, 1.0)], 'ice', 24)
        lathe([(.3, .96), (.42, .98), (.42, 1.14), (.3, 1.16)], 'gun', 22, bevel=.014)
        lathe([(.2, 1.14), (.3, 1.18), (.3, 1.36), (.2, 1.4), (0, 1.4)], 'violet', 18, bevel=.014)
        for a in (45, 135, 225, 315):
            strap([turn(a, .5, .02), turn(a, .54, .4), turn(a, .5, .8), turn(a, .4, 1.0)], .1, .06, 'dark', turn(a, 1))
    tube([(0, .3, 1.0), (0, -.25, 1.1), (0, -.55, .8), (0, -.5, .3)], .12, 'blood', 12, rib=.16)
    tube([(.1, 1.3, 1.5), (.3, 1.85, 1.2), (.3, 1.9, .3), (.1, 1.5, -.35)], .09, 'copper', 10, rib=.16)
    for s in (-1, 1):
        bracket((s * .5, 1.35, -.2), (s * .7, 1.7, -.45), .08)
        jet((s * .75, 1.8, -.5), .17)


def comb(surf, u0, u1, v0, v1, r, mat='gun'):
    """Honeycomb walls on a surface."""
    from curved import on
    n = 0
    v = v0
    while v < v1:
        u = u0 + (r * .87 if n % 2 else 0)
        while u < u1:
            with on(surf, u, v, .01):
                for k in range(3):
                    with at(ry=60 * k):
                        box(0, 0, r, r * 1.05, .06, .035, mat, 0)
            u += r * 1.74
        v += r * 1.5
        n += 1


def queen():
    """Hornet: honey behind steel combs, four blades for wings, and a lance."""
    # abdomen: hangs back and down, ends in the sting
    a, b = V((0, .3, -.05)), V((0, 1.9, -1.15))
    shape = [(0, .3), (.3, .66), (.8, .82), (1.3, .72), (1.7, .46), (1.95, .22)]
    with aim(a, b, up=(0, -.5, 1)):
        surf = limb(shape, .8)
        body([(0, 0, h) for h in (0, .4, .8, 1.2, 1.6, 1.95)], swell(*[(z / 1.95, r * .97) for z, r in shape]), 'butter', 22, .1, side=(1, 0, 0))
        comb(surf, -2.4, 2.4, .34, 1.7, .17)
        for i, (z, r) in enumerate(((.12, .5), (.62, .82), (1.08, .82), (1.52, .64), (1.86, .36))):
            m = 'amber' if i % 2 == 0 else 'dark'
            lathe([(r - .08, z - .13), (r + .03, z - .11), (r + .08, z), (r + .03, z + .11), (r - .08, z + .13)], m, 26, bevel=.012)
        lathe([(.3, 1.9), (.26, 2.05), (.14, 2.3), (.1, 2.4)], 'gun', 18, bevel=.012)
        lathe([(.12, 2.2), (.13, 2.3), (.06, 2.42)], 'lamp', 14)
        taper([(0, 0, 2.3), (0, 0, 3.0), (0, 0, 3.9)], .085, .006, 'steel', 8, .2)
        mark('muzzle', (0, 0, 3.8), (0, 0, 1))
        for x, z in ((.3, .9), (-.35, 1.3), (.1, 1.62)):
            drip((x, .74, z), .01, .05, 'butter')
    # thorax
    hull([(x, y, z) for x, y, z in ((-.5, -.7, .1), (.5, -.7, .1), (-.55, .2, .2), (.55, .2, .2), (-.3, -.6, .55), (.3, -.6, .55), (-.32, .3, .55), (.32, .3, .55), (-.3, -.5, -.4), (.3, -.5, -.4), (-.3, .3, -.3), (.3, .3, -.3))], 'dark', .04, 1)
    for s in (-1, 1):
        hull([(s * x, y, z) for x, y, z in ((.05, -.62, .66), (.05, .3, .66), (.36, .24, .62), (.4, -.5, .56), (.58, .1, .36), (.6, -.45, .3), (.05, -.2, .5))], 'amber', .025, 1)
    node('head', (0, -.75, .3), 'queen')
    with part('head'):
        hull([(x, y, z) for x, y, z in ((-.42, -.8, .5), (.42, -.8, .5), (-.5, -.85, .15), (.5, -.85, .15), (-.4, -1.35, .42), (.4, -1.35, .42), (-.42, -1.45, .12), (.42, -1.45, .12), (-.3, -1.3, -.1), (.3, -1.3, -.1), (-.3, -.85, -.1), (.3, -.85, -.1))], 'dark', .03, 1)
        hull([(x, y, z) for x, y, z in ((-.44, -.76, .56), (.44, -.76, .56), (-.4, -1.4, .48), (.4, -1.4, .48), (-.52, -1.0, .36), (.52, -1.0, .36), (-.46, -1.5, .3), (.46, -1.5, .3), (-.3, -.9, .7), (.3, -.9, .7))], 'amber', .025, 1)
        with at(0, -1.47, .16):
            slit(.5, .09)
        for s in (-1, 1):
            q = [V((s * .26, -1.1, .66)), V((s * .42, -1.35, 1.2)), V((s * .75, -1.8, 1.35))]
            taper(q, .05, .025, 'gun', 7, .1)
            with aim(q[1].lerp(q[2], .55), q[2]):
                lathe([(.03, 0), (.06, .05), (.06, .22), (.03, .26)], 'lamp', 9)
            taper([(s * .2, -1.45, -.08), (s * .28, -1.75, -.2), (s * .08, -1.9, -.3)], .07, .015, 'steel', 7, .1)
        for i, x in enumerate((-.3, -.15, 0, .15, .3)):  # a small crown
            taper([(x, -.95, .66), (x * 1.3, -.95, .95 + .12 * (i % 2))], .05, .012, 'glaze', 6, .1)
    mark('eye', (0, -1.5, .16), (0, -1, 0))

    front = [(0, -.1), (.4, -.02), (1.6, .26), (3.0, .5), (3.7, .46), (4.0, .2), (3.7, -.12), (2.6, -.42), (1.4, -.42), (.4, -.22)]
    back = [(0, -.06), (.6, .1), (1.8, .2), (2.6, .12), (2.85, -.14), (2.5, -.42), (1.4, -.52), (.4, -.24)]

    def wing(o, k, ry, rx):
        def f():
            pane([(x * k, z * k) for x, z in o], .035, 'ice', rx=rx, ry=ry, rz=22, at_=V((.42, -.05 if o is front else .2, .5)),
                 veins=[[(.3 * k, -.12 * k), (1.6 * k, .0), (3.1 * k if o is front else 2.3 * k, .1 * k)], [(1.0 * k, -.06 * k), (1.8 * k, -.34 * k)], [(1.7 * k, .0), (2.5 * k, -.3 * k)], [(.8 * k, -.1 * k), (1.8 * k, .2 * k)]],
                 rib=[(x * k, z * k) for x, z in o[:5]], r=.045)
        return f
    pair('wing', (.42, -.05, .5), wing(front, .92, -26, -24), 'queen')
    pair('wing2', (.42, .2, .5), wing(back, .95, 2, -34), 'queen')
    for i, (y, f) in enumerate(((-.5, -.75), (-.15, -.1), (.2, .6))):
        for s in (-1, 1):
            h, k, a, t = V((s * .35, y, -.3)), V((s * 1.0, y + f * .5, -.35)), V((s * 1.25, y + f, -1.2)), V((s * 1.1, y + f * 1.2, -1.95))
            bracket(h, k, .08, 'dark')
            bracket(k, a, .09, 'amber')
            taper([a, a.lerp(t, .5) + V((s * .04, 0, 0)), t], .065, .01, 'steel', 7, .1)
    jet((0, .1, -.42), .24)


def moth():
    """Frosted berry skin on steel ribs, with four pale lamps."""
    # body: a frosted hull with rings
    with aim((0, -.95, .1), (0, 1.5, -.45), up=(0, 0, 1)):
        body([(0, 0, h) for h in (0, .5, 1., 1.6, 2.4)], swell((0, .2), (.2, .42), (.4, .4), (.7, .27), (1, .1)), 'dark', 18, .1)
        surf = limb([(0, .28), (.5, .46), (1.0, .43), (1.6, .32), (2.4, .14)], .45)
        for i, z in enumerate((1.12, 1.42, 1.72, 2.0, 2.24)):
            r = .4 - i * .055
            lathe([(r - .06, z - .1), (r + .02, z - .09), (r + .04, z), (r + .02, z + .08), (r - .06, z + .1)], 'enamel' if i % 2 == 0 else 'ice', 18, bevel=.01)
        for z in (1.27, 1.86):
            lathe([(.3 - z * .06, z - .04), (.38 - z * .06, z), (.3 - z * .06, z + .04)], 'coolant', 16)
        for s in (-1, 1):
            from curved import plate
            plate(surf, [(s * a, b) for a, b in ((.02, .16), (.4, .1), (.62, .4), (.5, .96), (.02, 1.04))], .09, 'enamel', .02, .03, .1, bolts=.02)
        taper([(0, 0, 2.3), (0, 0, 2.7)], .08, .01, 'steel', 7, .1)
    node('head', (0, -.95, .12), 'moth')
    with part('head'):
        hull([(x, y, z) for x, y, z in ((-.24, -.9, .3), (.24, -.9, .3), (-.3, -.95, 0), (.3, -.95, 0), (-.18, -1.5, .16), (.18, -1.5, .16), (-.16, -1.55, -.1), (.16, -1.55, -.1), (-.2, -1.0, -.16), (.2, -1.0, -.16))], 'dark', .025, 1)
        for s in (-1, 1):
            hull([(s * x, y, z) for x, y, z in ((.02, -.86, .42), (.26, -.88, .32), (.34, -1.0, .06), (.24, -1.5, .1), (.02, -1.58, .16), (.02, -1.2, .4), (.2, -1.4, .02))], 'enamel', .02, 1)
        with at(0, -1.56, .0):
            slit(.3, .08)
        for s in (-1, 1):
            q = [V((s * .16, -1.1, .4)), V((s * .5, -1.4, .95)), V((s * 1.0, -1.6, 1.4))]
            taper(q, .035, .012, 'copper', 6, .1)
            for i in range(7):  # combs
                u = .25 + i * .11
                p = q[0].lerp(q[1], u * 2) if u < .5 else q[1].lerp(q[2], u * 2 - 1)
                taper([p, p + V((s * .02, -.05, .24 - i * .015))], .014, .005, 'copper', 5, .2)
    mark('eye', (0, -1.7, .0), (0, -1, 0))

    upper = [(0, -.1), (.5, .3), (1.6, 1.15), (2.9, 1.7), (3.5, 1.62), (3.45, 1.0), (2.9, .2), (1.9, -.35), (.7, -.35)]
    lower = [(0, .1), (.8, .25), (1.8, .1), (2.4, -.4), (2.4, -1.1), (1.9, -1.6), (1.2, -1.45), (.5, -.7)]

    def wing(o, lamps_at, r, rx, rz, root):
        def f():
            with at(*root, rx=rx, rz=rz):
                slab_(o, .06)
                n = len(o)
                for (x, z) in o[2:]:
                    q = [(0, -.02, 0), (x * .5, -.05, z * .5 + .05), (x * .97, -.02, z * .97)]
                    taper(q, .05, .02, 'gun', 6, .2)
                edge = o[1:]
                taper([(x, 0, z) for x, z in edge], .07, .05, 'gun', 8, .15)
                rnd = random.Random(n)
                for (a, b) in zip(edge[1:], edge[2:]):  # rime along the hem, icicles where it hangs
                    for k in range(3):
                        p = V((a[0], 0, a[1])).lerp(V((b[0], 0, b[1])), (k + rnd.random()) / 3)
                        d = (V((p.x, 0, p.z)) - V((o[0][0] + 1.2, 0, .2))).normalized()
                        rime([(p, d)], .2, k + n)
                        if d.z < .3:
                            taper([p, p + V((0, 0, -.2)), p + V((0, 0, -.35 - .3 * rnd.random()))], .05, .006, 'ice', 6, .1)
                for y in (-1, 1):
                    with at(lamps_at[0], y * .04, lamps_at[1], rz=0 if y < 0 else 180):
                        lathe([(r * .9, 0), (r * 1.2, .0), (r * 1.26, .1), (r * 1.1, .16), (r * .92, .1)], 'gun', 22, 'y', .012)
                        lathe([(0, .13), (r * .5, .12), (r * .94, .06)], 'coolant', 20, 'y')
                        for a in range(0, 360, 90):
                            with at(ry=a + 45):
                                box(0, -.1, r * 1.18, .16, .1, .1, 'dark', .01)
        return f

    def slab_(o, t):
        from hs import slab
        slab(o, t, 'berryskin', c=.02, bevel=0, y=t / 2)
    pair('wing', (.3, -.35, .25), wing(upper, (2.45, .95), .34, -16, 26, (.3, -.35, .25)), 'moth')
    pair('wing2', (.3, .1, .1), wing(lower, (1.65, -.65), .3, -16, 30, (.3, .1, .1)), 'moth')
    jet((0, .1, -.4), .2)


MAKE = {f.__name__: f for f in (leechpod, scrambler, gunner, queen, moth)}
