"""The heavy beasts, after picture 35: slow support machines that stand on the ground, and a roast on a hovering tray."""
from drones import *  # noqa: F401,F403
from drones import S, TAU, V, aim, at, ball, blob, body, bolt, box, bracket, chain, cyl, flex, hull, jet, joint, lamp, lathe, leaf, lens, limb, mark, math, node, on, pair, part, plate, random, rect, slit, strap, swell, taper, torch, tube, turn, visor, walks
from organic import fan as spread
from tissue import lump
from vermin import lathe_y, limb3


def toadbody(flesh, k=1.):
    """Squat, wide, with a flat head."""
    blob((0, .35, 1.35), 1.0, flesh, (1.18 * k, 1.25, .92), .1, 3, 3)
    blob((0, -.45, .95), 1.0, 'ivory', (.95 * k, .72, .66), .02, 5, 3)
    hull([(x * k, y, z) for x, y, z in ((-.9, .9, .6), (.9, .9, .6), (-1.0, -.2, .7), (1.0, -.2, .7), (-.7, 1.3, 1.0), (.7, 1.3, 1.0), (-.95, .3, 1.1), (.95, .3, 1.1))], 'dark', .04, 2)


def toadlegs(k=1., main='olive'):
    me = S.node

    def front():
        limb3((.98 * k, -.55, 1.15), (1.5 * k, -.85, .85), (1.5 * k, -1.1, 0), main, .17)
        for i in (-1, 0, 1):
            hull([(1.5 * k + i * .2 + x, y, z) for x in (-.08, .08) for y, z in ((-1.1, .0), (-1.65, .0), (-1.1, .22), (-1.5, .14))], 'gun', .02)
    pair('leg1', (.98 * k, -.55, 1.15), front, me)

    def hind():  # folded springs
        h, n, f = V((1.0 * k, .7, 1.05)), V((1.65 * k, -.05, 1.15)), V((1.5 * k, .95, .25))
        limb3(h, n, V((1.5 * k, .75, .05)), main, .2)
        hull([(x * k, y, z) for x, y, z in ((1.05, .75, 1.35), (1.7, -.05, 1.45), (1.8, .1, 1.1), (1.2, .9, 1.0), (1.85, -.1, 1.25), (1.1, .5, 1.5))], main, .035, 1)
        with at(1.76 * k, .16, 1.22, rz=60):
            lamp(.26, .07)
        for i in (-1, 0, 1):
            hull([(1.5 * k + i * .2 + x, y, z) for x in (-.08, .08) for y, z in ((.7, .0), (.1, .0), (.7, .22), (.26, .14))], 'gun', .02)
    pair('leg2', (1.0 * k, .7, 1.05), hind, me)


def toadhead(main='olive', low='ivory', domes=True, wide=1.):
    me = S.node
    node('head', (0, -.6, 1.7), me)
    with part('head'):
        hull([(x * wide, y, z) for x, y, z in ((-.95, -.3, 1.6), (.95, -.3, 1.6), (-1.0, -.9, 1.66), (1.0, -.9, 1.66), (-.5, -1.6, 1.6), (.5, -1.6, 1.6), (-.8, -.3, 2.0), (.8, -.3, 2.0), (-.7, -.95, 2.02), (.7, -.95, 2.02), (-.36, -1.45, 1.86), (.36, -1.45, 1.86))], main, .04, 2)
        hull([(x * wide, y, z) for x, y, z in ((-.92, -.35, 1.56), (.92, -.35, 1.56), (-.96, -.9, 1.6), (.96, -.9, 1.6), (-.48, -1.55, 1.54), (.48, -1.55, 1.54), (-.6, -.4, 1.3), (.6, -.4, 1.3), (-.5, -1.1, 1.3), (.5, -1.1, 1.3))], low, .04, 2)
        for s in (-1, 1):
            with at(s * .74 * wide, -1.28, 1.58, rz=s * 38):
                slit(.62, .07)
        if domes:
            for s in (-1, 1):
                with at(s * .52 * wide, -.62, 2.0):
                    lathe([(.24, -.04), (.36, .0), (.36, .14), (.29, .2)], 'gun', 20, bevel=.014)
                    blob((0, 0, .17), .27, 'coolant', sub=3)
                    for a in (52, 128, 232, 308):  # never across the middle, or it looks like a pupil
                        strap([turn(a, .3, .1), turn(a, .27, .33), turn(a, .08, .46)], .07, .04, 'dark', turn(a, 1) + V((0, 0, .6)))
        mark('eye', (0, -.7, 2.4), (0, -.4, 1), 'head')
        mark('muzzle', (0, -1.7, 1.58), (0, -1, 0), 'head')


@walks
def toad():
    toadbody('wart')
    toadlegs()
    toadhead()
    lump((-.05, .7, 2.12), .66, (.3, -.2, 1), 4, .25)
    lump((.62, 1.0, 1.6), .42, (1, .3, .8), 6, .3)
    lump((-.7, .95, 1.6), .42, (-1, .3, .8), 8, .3)
    for s in (-1, 1):
        flex([(s * .5, -.2, 2.1), (s * .7, .5, 2.4), (s * .45, 1.2, 2.0)], .07)
        flex([(s * .3, -.2, 2.15), (s * .4, .5, 2.6), (s * .2, 1.3, 2.1)], .06)


@walks
def toadking():
    toadbody('wart', 1.14)
    toadlegs(1.14)
    toadhead('olive', 'ivory', False, 1.12)
    lump((0, -.05, 2.42), .56, (0, -1, .35), 4, .3)
    lathe_c = [(.5, 2.06), (.66, 2.1), (.66, 2.26), (.5, 2.3)]
    lathe(lathe_c, 'gun', 24, bevel=.014)
    for i in range(11):  # the crown
        p = turn(360 * i / 11, .62, 2.24)
        with aim(p, p + turn(360 * i / 11, .3) + V((0, 0, 1))):
            lathe([(.06, 0), (.13, .05), (.12, .12), (.03, .6), (0, .66)], 'glaze', 10)
    # the dish behind it
    with at(0, 1.05, 2.3, rx=-12):
        for y, n in ((0, 1),):
            lathe([(.25, -.1), (1.72, .1), (1.86, .14), (1.9, .06), (1.82, -.02), (.25, -.2)], 'scarlet', 36, 'y')
            for i in range(22):
                with at(ry=360 * i / 22):
                    for y0, y1 in ((-.02, -.13), (.22, .02)):
                        taper([(0, y0 + .02, .3), (0, y1, 1.74)], .03, .02, 'glaze', 5, .5)
            for i in range(8):
                with at(ry=45 * i):
                    box(0, -.08, 1.86, .3, .16, .16, 'gun', .02)
    for s in (-1, 1):  # laced pads
        hull([(s * x, y, z) for x, y, z in ((.95, -.95, 1.72), (1.4, -.75, 1.6), (1.42, -.85, .95), (1.02, -1.05, 1.0), (1.0, -.8, 1.7), (1.4, -.6, 1.55))], 'violet', .03)
        for i in range(3):
            for d in (-1, 1):
                taper([(s * (1.2 - .14 * d), -.98 + .01 * i, 1.5 - .16 * i), (s * (1.2 + .14 * d), -.94, 1.36 - .16 * i)], .025, .025, 'rope', 5, .3)
    p = V((-1.62, -1.25, 0))  # and the staff
    lathe_at(p, [(.08, .15), (.09, .3), (.07, .4), (.07, 2.9), (.12, 3.0), (.12, 3.1), (.07, 3.2)], 'glaze')
    with at(p.x, p.y + .1, 3.4):
        lens(.28, .4, 'coolant', 'gilt')


def lathe_at(p, prof, mat, seg=14):
    with at(*p):
        lathe(prof, mat, seg)


def artichoke(a, b, r, seed=0):
    """Scales that overlap down a limb."""
    a, b = V(a), V(b)
    with aim(a, b):
        L = (b - a).length
        lathe([(r * .6, 0), (r * .85, L * .4), (r * .6, L)], 'pod', 12)
        for k in range(4):
            for i in range(7):
                with at(rz=360 / 7 * (i + .5 * (k % 2))):
                    z = L * (.02 + .22 * k)
                    hull([(x, y, h) for x, y, h in ((-.5 * r, -r * .72, z), (.5 * r, -r * .72, z), (-.42 * r, -r * 1.02, z + L * .2), (.42 * r, -r * 1.02, z + L * .2), (0, -r * 1.2, z + L * .4), (0, -r * .8, z + L * .1), (0, -r * 1.02, z + L * .1))], 'pod' if (i + k) % 3 else 'moss', .008)


@walks
def snapper():
    z = 1.25
    hull([(x, y, h) for x, y, h in ((-1.1, -1.2, z), (1.1, -1.2, z), (-1.2, 1.2, z), (1.2, 1.2, z), (-.8, -1.3, z - .4), (.8, -1.3, z - .4), (-.9, 1.3, z - .4), (.9, 1.3, z - .4), (-1.45, 0, z), (1.45, 0, z), (-1.1, 0, z - .45), (1.1, 0, z - .45))], 'dark', .04, 2)
    dome = ball((0, .05, z - .05), (1.5, 1.62, 1.2), 1.5)
    blob((0, .05, z - .05), 1.0, 'umber', (1.42, 1.54, 1.13), 0, 0, 3)
    rows = ((90, 1), (58, 6), (26, 11))  # hexagons of pineapple rind
    for e, n in rows:
        for i in range(n):
            a = 360 * (i + (.5 if e == 26 else 0)) / n
            d = V((math.sin(math.radians(a)) * math.cos(math.radians(e)), -math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))))
            c = V((d.x * 1.5, .05 + d.y * 1.62, z - .05 + d.z * 1.2))
            o = V((d.x / 1.5, d.y / 1.62, d.z / 1.2)).normalized()
            r = .5 if e > 50 else .43
            with aim(c, c + o, up=(0, 0, 1) if e < 80 else (0, 1, 0)):
                hull([(r * k * math.cos(t), r * k * math.sin(t), h) for t in (TAU * j / 6 for j in range(6)) for k, h in ((1., -.14), (.96, .02), (.62, .12))], 'pine', .015)
                lathe([(.09, .1), (.13, .12), (.09, .19), (0, .22)], 'glaze', 10)
    for i in range(14):
        a = 360 * i / 14
        p = V((1.52 * math.sin(math.radians(a)), .05 - 1.64 * math.cos(math.radians(a)), z - .02))
        with at(*p, rz=a):
            box(0, 0, 0, .56, .22, .3, 'gun' if i % 2 else 'soot', .03)
            if i % 2:
                rect(0, -.12, 0, .28, .03, .07, 'lamp', 0)
    me = S.node
    for n, a, b in (('1', (1.0, -.95, 1.05), (1.45, -1.2, .2)), ('2', (1.0, 1.0, 1.05), (1.4, 1.3, .2))):
        def f(a=a, b=b):
            artichoke(a, b, .4)
            hull([(b[0] + x, b[1] + y, h) for x, y, h in ((-.36, -.44, 0), (.36, -.44, 0), (-.36, .3, 0), (.36, .3, 0), (-.28, -.24, .34), (.28, -.24, .34), (-.28, .22, .34), (.28, .22, .34))], 'gun', .03, 1)
            for i in (-1, 0, 1):
                taper([(b[0] + i * .22, b[1] - .4, .12), (b[0] + i * .24, b[1] - .72, .03)], .08, .015, 'steel', 6, .1)
        pair('leg' + n, a, f, me)
    node('head', (0, -1.5, z + .05), me)
    with part('head'):
        artichoke((0, -1.35, z), (0, -2.15, z + .12), .42)
        hull([(x, y, h) for x, y, h in ((-.42, -1.9, z + .46), (.42, -1.9, z + .46), (-.48, -2.4, z + .3), (.48, -2.4, z + .3), (-.44, -2.0, z - .2), (.44, -2.0, z - .2), (-.4, -2.5, z - .1), (.4, -2.5, z - .1))], 'soot', .03, 1)
        with at(0, -2.48, z + .14):
            slit(.5, .09)
        for up in (1, -1):  # the shear
            hull([(x, y, z + .02 + up * h) for x in (-.1, .1) for y, h in ((-2.3, .02), (-2.3, .3), (-2.9, .42), (-3.3, .26), (-3.5, -.02), (-3.0, .1))], 'blade', .015, 1)
            for i in range(4):
                taper([(0, -2.75 - .16 * i, z + .02 + up * .12), (0, -2.75 - .16 * i, z + .02 + up * .0)], .05, .01, 'steel', 5, .1)
        mark('eye', (0, -2.7, z + .15), (0, -1, 0), 'head')
    leaf((.6, 1.1, 2.1), (1.0, 1.4, 2.6), (0, -.3, 1), .6, 2, .1, 'pod')


@walks
def trufflesnake():
    """Two and a half turns of truffle, and a neck that rises from them."""
    pts = []
    for i in range(41):
        u = i / 40
        a = math.radians(200 + 760 * u)
        r = 1.45 - .75 * u ** 1.2
        pts.append(V((r * math.sin(a), .1 - r * math.cos(a), .48 + 1.15 * u)))
    pts += [V((.1, .35, 2.1)), V((0, .3, 2.75)), V((0, -.35, 3.15)), V((0, -.95, 3.05))]
    from hs import curve
    q = curve(pts, .06)
    n = len(q)
    rad = lambda u: .16 + .32 * min(1, u / .1) if u < .1 else .48 - .2 * max(0, (u - .72) / .28)
    snake(q, rad)
    m = 19
    for i in range(m):
        u = .06 + .9 * i / (m - 1)
        k = min(n - 2, int(u * (n - 1)))
        r = rad(u)
        with aim(q[k], q[k + 1]):
            lathe([(r - .05, -.1), (r + .04, -.09), (r + .06, 0), (r + .04, .09), (r - .05, .1)], 'gun', 20, bevel=.01)
        c, t = q[k], (q[k + 1] - q[k]).normalized()
        o = V((c.x, c.y - .1, 0))
        o = o.normalized() if o.length > .2 else V((0, 1, 0))
        o = (o - t * o.dot(t)).normalized()
        with aim(c + o * (r + .05), c + o * (r + 1), up=t):
            box(0, 0, 0, .34, .24, .12, 'soot', .02)
            if i % 2:
                box(0, 0, .07, .2, .06, .03, 'lamp', 0)
    me = S.node
    node('head', (0, -.95, 3.05), me)
    with part('head'):
        with at(0, -.9, 3.05, rx=10):
            visor(1.35, .52, .5, 'soot', 'olive', .0001, glow='spore', jaw=True)
            for s in (-1, 1):
                with at(s * .2, -1.24, -.04):
                    slit(.22, .1, 'spore')
        mark('eye', (0, -2.3, 2.85), (0, -1, 0), 'head')
    from dumplings import shroom
    for p, h, r in (((-.7, 1.0, 1.75), .5, .3), ((-.35, 1.25, 1.7), .7, .36), ((-1.0, .7, 1.6), .34, .2)):
        shroom(p, h, r, 'chili', (0, .1), 'gill')


def snake(q, rad):
    """Truffle flesh along a path: warty rind with veined cuts."""
    import bmesh
    import numpy as np
    from hs import emit, fbm
    q = q[::2] if S.lite else q
    seg, n = 14 if S.lite else 22, len(q)
    co, up = [], V((0, 0, 1))
    for i, p in enumerate(q):
        t = (q[min(n - 1, i + 1)] - q[max(0, i - 1)]).normalized()
        x = t.cross(up if abs(t.z) < .95 else V((0, 1, 0))).normalized()
        y = x.cross(t).normalized()
        co += [p + (x * math.cos(a) + y * math.sin(a)) * rad(i / (n - 1)) for a in (TAU * j / seg for j in range(seg))]
    c = np.array(co)
    f = fbm(c * 3.1 + 4, 2)
    vein = fbm(c * 1.1 + 9, 2)
    bm = bmesh.new()
    vs = []
    for i, p in enumerate(co):
        m = q[i // seg]
        vs.append(bm.verts.new(m + (p - m) * float(.92 + .2 * f[i])))
    for i in range(n - 1):
        for j in range(seg):
            k = (j + 1) % seg
            bm.faces.new((vs[i * seg + j], vs[i * seg + k], vs[(i + 1) * seg + k], vs[(i + 1) * seg + j]))
    bm.faces.new(vs[:seg][::-1])
    bm.faces.new(vs[-seg:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    emit(bm, 'truffle', attrs={'crust': np.clip((vein - .5) * 5, 0, .5)})


def jackalope():
    """A roast on a hovering tray."""
    n = 26
    from hs import loft
    ring = lambda k, z: [(1.95 * k * math.sin(TAU * i / n), -2.5 * k * math.cos(TAU * i / n), z) for i in range(n)]
    loft([ring(.7, -1.35), ring(.95, -1.2), ring(1.06, -.98), ring(1.06, -.9), ring(1.0, -.9), ring(.9, -1.08), ring(.66, -1.14)], 'steel', .012)
    for i in range(12):
        a = TAU * i / 12
        with at(1.95 * 1.05 * math.sin(a), -2.5 * 1.05 * math.cos(a), -1.0, rz=math.degrees(math.atan2(math.sin(a) / 1.95, math.cos(a) / 2.5))):
            box(0, 0, 0, .6, .16, .24, 'dark', .02)
            rect(0, -.09, 0, .34, .03, .08, 'lamp' if i % 3 else 'coolant', 0)
    for x, y in ((0, -1.5), (-1.0, .7), (1.0, .7), (0, 1.7)):
        jet((x, y, -1.36), .32)
    body([(0, 1.9, -.45), (0, 1.0, -.2), (0, .1, -.25), (0, -.7, -.35), (0, -1.15, -.1)], swell((0, .3), (.25, .82), (.6, .8), (.85, .55), (1, .36)), 'roast', 24, .09)
    for s in (-1, 1):
        body([(s * .72, 1.2, -.55), (s * .95, .5, -.5), (s * .85, -.1, -.75)], swell((0, .3), (.4, .46), (1, .12)), 'roast', 14, .09)
        bracket((s * .95, .75, -.3), (s * 1.2, .1, -.7), .14)
        hull([(s * x, y, z) for x, y, z in ((.98, .9, .02), (1.3, .5, -.05), (1.42, .2, -.5), (1.1, .1, -.3), (1.2, .9, -.3), (1.05, .4, .0))], 'soot', .03, 1)
        bracket((s * .55, -.7, -.6), (s * .8, -1.45, -.88), .11)
        hull([(s * .8 + x, y, z) for x in (-.15, .15) for y, z in ((-1.3, -.98), (-1.9, -.98), (-1.3, -.74), (-1.75, -.82))], 'soot', .025, 1)
    for k, (y0, y1) in enumerate(((-.7, 0.1), (.1, -.7), (.0, .9), (.9, .0), (.9, 1.6), (1.6, .9))):  # twine
        pts = []
        for i in range(13):
            a = math.radians(-100 + 200 * i / 12)
            y = y0 + (y1 - y0) * i / 12
            r = swell((-1.15, .36), (-.7, .55), (.0, .8), (1.0, .82), (1.9, .3))(y) + .03
            pts.append(V((r * math.sin(a), y, -.27 + .06 * math.cos(y) + r * math.cos(a))))
        tube(pts, .035, 'rope', 6)
    rnd = random.Random(4)
    for i in range(26):  # herbs
        a = TAU * i / 26
        p = V((1.35 * math.sin(a), -1.75 * math.cos(a), -1.05))
        d = V((math.sin(a) * .5 + rnd.uniform(-.5, .5), -math.cos(a) * .5 + rnd.uniform(-.5, .5), .4)).normalized()
        taper([p, p + d * .55], .022, .01, 'pod', 5, .2)
        for j in range(4):
            m = p + d * (.12 + .11 * j)
            for s in (-1, 1):
                taper([m, m + (d * .5 + d.cross(V((0, 0, 1))) * s).normalized() * .17], .018, .004, 'pod', 4, .2)
    me = S.node
    node('head', (0, -1.1, .1), me)
    with part('head'):
        with at(0, -1.0, .32, rx=8):
            visor(1.15, .5, .56, 'soot', 'umber', .4)
        for s in (-1, 1):
            a, b = V((s * .32, -.95, .62)), V((s * .75, -.7, 2.5))
            with aim(a, b, up=(-s * .2, -1, 0)):
                hull([(x, y, z) for z, w in ((0, .08), (.5, .24), (1.2, .25), (1.95, .05)) for x in (-w, w) for y in (0, .1)], 'soot', .02, 1)
                hull([(x, y, z) for z, w in ((.2, .06), (.6, .15), (1.2, .15), (1.7, .03)) for x in (-w, w) for y in (-.04, .02)], 'roast', .015)
            c = V((s * .14, -1.05, .62))
            q = [c, c + V((s * .12, .05, .55)), c + V((s * .1, .1, 1.1)), c + V((s * .3, .05, 1.6))]
            taper(q, .085, .03, 'bone', 8, .1, .1, 3)
            for u, d in ((q[1], (s * .5, -.1, .55)), (q[2], (-s * .12, -.2, .5)), (q[2], (s * .55, .1, .35))):
                taper([u, u + V(d) * .5 + V((0, 0, .06)), u + V(d)], .05, .015, 'bone', 7, .1)
        mark('eye', (0, -2.2, .3), (0, -1, 0), 'head')


@walks
def potato():
    """A baked potato in its armchair, which is a gun carriage."""
    for s in (-1, 1):  # tracks
        prof = [(-1.7, .55), (-1.45, .1), (1.35, .1), (1.75, .6), (1.4, 1.05), (-1.35, .98)]
        hull([(s * x, y * .97, z) for x in (.95, 1.5) for y, z in prof], 'dark', .03)
        per = prof + prof[:1]
        for (y0, z0), (y1, z1) in zip(per, per[1:]):
            L = math.hypot(y1 - y0, z1 - z0)
            k = max(1, round(L / .3))
            for i in range(k):
                u = (i + .5) / k
                with at(s * 1.225, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u, rx=math.degrees(math.atan2(z1 - z0, y1 - y0))):
                    box(0, 0, 0, .74, L / k * .86, .12, 'gun', .015)
        for i, (y, r) in enumerate(((-1.2, .32), (-.4, .27), (.4, .27), (1.2, .34))):  # the wheels turn as it drives
            name = 'wheel%d%s' % (i, 'L' if s > 0 else 'R')
            node(name, (s * 1.52, y, .56), S.node)
            with part(name):
                cyl(s * 1.52, y, .56, r, .1, 'gun', 'x', .02, 18)
                cyl(s * 1.58, y, .56, r * .4, .1, 'glaze', 'x', .015, 12)
                for a in range(0, 360, 60):
                    blob((s * 1.57, y + r * .7 * math.cos(math.radians(a)), .56 + r * .7 * math.sin(math.radians(a))), .045, 'steel', sub=1)
        with at(s * 1.42, -.1, 1.14, rz=s * 90):
            lamp(.5, .08)
    hull([(x, y, z) for x in (-1.0, 1.0) for y, z in ((-1.1, .5), (1.2, .5), (-1.2, 1.1), (1.3, 1.1))], 'dark', .04, 2)
    # the chair
    pad = lambda pts, b=.1: hull(pts, 'hide', b, 0, 2)
    pad([(x, y, z) for x in (-.72, .72) for y in (-1.05, .8) for z in (1.12, 1.55)], .12)
    for s in (-1, 1):
        pad([(s * x, y, z) for x in (.74, 1.36) for y in (-1.12, 1.05) for z in (1.1, 1.95)], .08)
        with aim((s * 1.05, -1.16, 2.0), (s * 1.05, 1.05, 2.0), up=(0, 0, 1)):
            lathe([(.12, -.02), (.34, .0), (.38, .06), (.38, 2.1), (.3, 2.2)], 'hide', 20)
        for i in range(9):
            blob((s * (1.05 + .33 * math.cos(math.radians(-30 + 30 * i))), -1.17, 2.0 + .33 * math.sin(math.radians(-30 + 30 * i))), .035, 'glaze', sub=1)
    for i in range(5):  # a tufted back
        a = math.radians(-60 + 30 * i)
        x = 1.05 * math.sin(a)
        pad([(x + e * .27, y, z) for e in (-1, 1) for y, z in ((.72, 1.5), (1.25, 1.4), (.95, 2.95 + .4 * math.cos(a)), (1.4, 2.95 + .4 * math.cos(a)))], .1)
        for z in (1.95, 2.35, 2.75):
            blob((x + (.13 if z == 2.35 else 0), .78 + (z - 1.5) * .15, z), .045, 'glaze', sub=1)
    # who sits in it
    blob((0, -.12, 2.05), 1.0, 'potato', (.7, .82, .64), .12, 5, 4)
    strap([(-.68, -.3, 1.8), (-.52, -.42, 2.42), (0, -.4, 2.7), (.52, -.3, 2.42), (.7, -.1, 1.8)], .16, .06, 'gun', (0, -.3, 1))
    with at(0, -.9, 1.98):
        hull([(x, y, z) for x in (-.3, .3) for y, z in ((.12, -.16), (.12, .2), (-.12, -.12), (-.1, .14))], 'soot', .03, 1)
        with at(0, -.12, .01):
            slit(.34, .09)
    for x, y, h in ((-.25, 0, .4), (.1, .15, .5), (.32, -.2, .34)):
        p = V((x, y, 2.62))
        taper([p, p + V((.03, 0, h * .5)), p + V((.0, 0, h))], .045, .03, 'spore', 7, .1)
        for s in (-1, 1):
            leaf(p + V((0, 0, h)), p + V((s * .26, -.04, h + .16)), (0, -.4, 1), .3, 3, .1, 'pod')
    # the gun under the seat
    node('roll', (0, -1.3, .85), S.node)
    with part('roll'):
        for i in range(5):
            o = V((.17 * math.cos(TAU * i / 5), 0, .85 + .17 * math.sin(TAU * i / 5)))
            with at(o.x, 0, o.z):
                lathe([(.09, 1.3), (.09, 2.1), (.11, 2.12), (.11, 2.25), (.06, 2.25), (.05, 2.1)], 'gun', 12, 'y')
                lathe([(0, 2.18), (.06, 2.19)], 'heat', 8, 'y')
        for y in (1.6, 2.0):
            lathe_y(-y, [(.18, -.05), (.3, -.05), (.3, .05), (.18, .05)], 'glaze', .85)
    lathe_y(-1.25, [(.2, -.2), (.4, -.16), (.42, .1), (.3, .2)], 'gun', .85)
    mark('muzzle', (0, -2.3, .85), (0, -1, 0))
    mark('eye', (0, -1.2, 2.0), (0, -1, 0))


MAKE = {f.__name__: f for f in (toad, toadking, snapper, trufflesnake, jackalope, potato)}
