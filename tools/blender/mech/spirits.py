"""The three spirit drones, after pictures 22 to 25: an otter that tends the hull, a koi that aims, a heron that listens."""
from drones import *  # noqa: F401,F403
from drones import V, aim, at, ball, blob, bolt, box, bracket, cyl, fan, feather, fill, flex, fire, hull, joint, lamp, lathe, leaf, lens, limb, loft, mark, math, node, octa, on, pair, part, piston, plate, random, rect, ribs, roe, S, slit, strap, TAU, taper, tube, visor
from curved import band, spline
from organic import salmon


# ------------------------------------------------------------------ otter
def otter():
    """Hull tender: a long body floating on its back, two arms and a scallop dish that throws new plating."""
    along = lambda a, b: aim((0, a, 0), (0, b, 0), up=(0, 0, 1))  # inside: +Z runs back along the body and -Y looks up
    body = limb([(0, .56), (.5, .7), (1.6, .74), (3.0, .72), (4.0, .6), (4.4, .5)], .7, .9)
    with along(-2.2, 2.2):
        for z0, z1, s0 in ((.2, 2.1, 3), (2.0, 4.2, 8)):
            m = (z0 + z1) / 2
            salmon([(0, 0, z0), (0, -.03, m), (0, 0, z1)], .68, .6, (0, -1, 0), s0, (.85, .85))
            for s in (-1, 1):
                salmon([(s * .36, .04, z0), (s * .44, 0, m), (s * .36, .04, z1)], .36, .52, (s, -.6, 0), s0 + 1 + s, (.6, .6))
        band(body, 1.16, 1.6, .7, 'nori', .05, .04, .1, 4)
        band(body, 3.1, 3.42, .7, 'nori', .05, .04, -.08, 7)
        # the shells: saddles that hold the segments together
        for v0, v1, k, m in ((1.72, 2.62, 1.5, 'enamel'), (3.5, 4.3, 1.5, 'enamel')):
            for s in (-1, 1):
                plate(body, [(s * a, b) for a, b in ((.02, v0 + .12), (.5, v0), (.8, v0 + .1), (k, v0 + .2), (k, v1 - .14), (.8, v1), (.02, v1 - .06))], .12, m, .07, .04, .16, bolts=.03)
        for v0 in (1.8, 3.62):
            plate(body, [(-.32, v0 + .12), (.32, v0 + .12), (.4, v0 + .5), (.2, v0 + .66), (-.2, v0 + .66), (-.4, v0 + .5)], .05, 'tide', .19, .03, .16)
        ribs(body, (.14, 1.08, 2.74, 3.02), 'gun', .12, .1, R=.7)
        # keel: the broth tank between two rails
        for s in (-1, 1):
            strap([(s * .42, .6, .1), (s * .48, .74, 1.4), (s * .46, .72, 3.0), (s * .3, .46, 4.3)], .17, .1, 'dark', (s, .7, 0))
        with at(0, .52, 0):
            lathe([(.0, .3), (.3, .34), (.38, .5), (.38, 3.3), (.3, 3.46), (0, 3.5)], 'butter', 18)
            for z in (.42, 1.4, 2.4, 3.36):
                lathe([(.38, z - .1), (.45, z - .08), (.45, z + .08), (.38, z + .1)], 'gun', 18, bevel=.01)
        for z in (.7, 1.9, 2.9, 3.8):
            for s in (-1, 1):
                with on(body, s * 1.14, z, .12):
                    box(0, 0, 0, .2, .12, .4, 'dark', .02)
                    lamp(.05, .16)
    # the dish and the two arms that hold it
    with at(0, -.35, 1.02, rx=-10):
        n, ring = 15, []
        for k, z in ((.3, 0), (.66, .1), (1.0, .32), (1.2, .56), (1.14, .58), (.95, .38), (.62, .18), (.3, .1)):
            ring.append([(k * (1 + (.06 if i % 2 else -.04) * k) * math.cos(TAU * i / (n * 2)), k * (1 + (.06 if i % 2 else -.04) * k) * math.sin(TAU * i / (n * 2)), z + (.04 if i % 2 else 0) * k) for i in range(n * 2)])
        loft(ring, 'blade', 0)
        lathe([(.16, -.26), (.3, -.2), (.34, 0), (.3, .06)], 'gun', 18, bevel=.012)
        lathe([(.34, .12), (.44, .18), (.4, .28), (.28, .24)], 'dark', 20)
        lathe([(0, .3), (.16, .28), (.3, .22)], 'coolant', 18)
    mark('eye', (0, -.45, 1.4), (0, -.3, 1))
    for y, d in ((-1.62, 1), (.98, -1)):
        lathe_c = V((0, y, .66))
        with at(*lathe_c):
            lathe([(.46, -.1), (.46, .04), (.38, .1), (.28, .1), (.26, .22), (.1, .24)], 'dark', 18, bevel=.014)
        p = [lathe_c + V(q) for q in ((0, 0, .16), (.12, -d * .3, .86), (.08, d * .3, 1.3), (.02, d * .66, .98))]
        for a, b, r in zip(p, p[1:], (.15, .13, .09)):
            bracket(a, b, r, 'enamel' if r > .1 else 'gun')
        flex([lathe_c + V((-.1, 0, .1)), p[1] + V((-.24, -d * .1, -.1)), p[2] + V((-.1, 0, .02))], .035, 'blood')
        for s in (-1, 1):
            taper([p[3], p[3] + V((s * .12, d * .12, -.02)), p[3] + V((s * .04, d * .28, -.14))], .055, .015, 'steel', 6, .08)
    # ducted fans on short brackets
    for y, r in ((-1.9, .46), (2.0, .38)):
        for s in (-1, 1):
            bracket((s * .5, y, -.08), (s * (.72 + r), y, -.06), .12)
            fan((s * (.88 + r), y, -.04), r, .46, 'tide', 'enamel')
    # sensor head: blunt and rounded, with one slit
    node('head', (0, -2.2, 0), 'otter')
    with part('head'):
        skull = limb([(0, .66), (.5, .74), (1.0, .66), (1.4, .44), (1.55, .3)], .7, .82)
        with aim((0, -2.05, 0), (0, -3.6, -.12), up=(0, 0, 1)):  # -Y looks up again, X is turned round
            loft([[tuple(skull(TAU * .7 * i / 14, v)) for i in range(14)] for v in (0, .5, 1.0, 1.36)], 'dark', .02)
            for s in (-1, 1):
                plate(skull, [(s * a, b) for a, b in ((.02, .02), (.7, .0), (1.02, .16), (1.0, .8), (.8, 1.2), (.02, 1.36))], .13, 'enamel', .02, .05, .14, bolts=.026)
                plate(skull, [(s * a, b) for a, b in ((1.5, .06), (2.1, .06), (2.1, 1.26), (1.62, 1.22), (1.46, .8))], .1, 'enamel', .02, .04, .14)
                plate(skull, [(s * a, b) for a, b in ((.1, .16), (.5, .1), (.66, .3), (.56, .9), (.1, 1.02))], .05, 'tide', .15, .03, .14)
                with on(skull, s * 1.24, .3, .06):
                    lamp(.1, .28)
                with on(skull, s * 1.24, .86, .02):
                    lathe([(.14, 0), (.16, .06), (.1, .12)], 'gun', 14, 'y', .01)
        with at(0, -3.42, -.06):
            hull([(x * w, y, z) for x in (-1, 1) for y, w, z in ((.12, .62, .24), (.12, .62, -.24), (-.06, .5, .2), (-.06, .5, -.2))], 'dark', .02)
            slit(.8, .1)
        with at(0, -3.36, -.42):
            lamp(.26, .05)
        for s in (-1, 1):
            for i in range(3):
                q = V((s * .56, -2.96, -.18 - i * .1))
                taper([q, q + V((s * .36, -.2, .06 - i * .06)), q + V((s * .74, -.04, -.04 - i * .16))], .022, .008, 'steel', 5, .1)
    # rudder
    node('tail', (0, 2.2, 0), 'otter')
    with part('tail'):
        with along(2.2, 3.4):
            salmon([(0, 0, -.1), (0, 0, .5), (0, 0, 1.0)], .42, .38, (0, -1, 0), 9, (1., .6))
            for z, r in ((.08, .5), (.92, .36)):
                lathe([(r - .04, z - .1), (r, z - .08), (r, z + .08), (r - .04, z + .1)], 'gun', 18, bevel=.012)
        joint(0, 3.26, .02, .2, .5, 'x', 'dark')
        for s in (-1, 1):
            hull([(s * x, y, z) for x, y in ((.03, 3.35), (.36, 3.45), (.72, 4.3), (.6, 5.1), (.03, 5.35)) for z in (.02, .12)], 'enamel', .02, 1)
            hull([(s * x, y, z) for x, y in ((.05, 3.6), (.26, 3.7), (.5, 4.35), (.4, 4.95), (.05, 5.15)) for z in (.1, .17)], 'tide', .012)
        hull([(x, y, z) for x in (-.05, .05) for y, z in ((3.3, .14), (3.3, -.1), (5.2, .1), (5.2, .0), (4.0, .3))], 'gun', .012)


# ------------------------------------------------------------------ koi
def koi():
    """Targeting drone: curled round its lens like the fish round its pearl. The head points at the opponent from the top, the tail comes back underneath."""
    R = 1.5
    ring = lambda a, r=R: V((0, -r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))  # 0 in front, 90 on top, 180 behind
    wide = spline([(40, .3), (72, .52), (110, .6), (150, .54), (190, .42), (230, .3), (262, .2)])

    def girdle(a0, a1, mat, k=1., out=0., n=5, lo=-118, hi=118):
        """An armoured segment laid over the back of the body, open towards the lens."""
        rows = []
        m = 9 if S.lite else 13
        for i in range(n):
            a = a0 + (a1 - a0) * i / (n - 1)
            c, w = ring(a), wide(a) * k * (1 + .05 * math.sin(math.pi * i / (n - 1)))
            o = c.normalized()
            for_ = [math.radians(lo + (hi - lo) * j / (m - 1)) for j in range(m)]
            row = [c + V((1, 0, 0)) * math.sin(b) * w * .86 + o * math.cos(b) * (w + out) for b in for_]
            row += [c + V((1, 0, 0)) * math.sin(b) * (w - .09) * .86 + o * math.cos(b) * (w + out - .09) for b in reversed(for_)]
            rows.append(row)
        loft(rows, mat, .02)

    def flesh(a0, a1, seed):
        c = ring((a0 + a1) / 2)
        w = wide((a0 + a1) / 2)
        roe(c * 1.02, (w * .72, w * .78, w * .78), 26 if S.lite else 40, .15 * (.6 + w * .7), seed, c.normalized(), -.75)

    def spine(a0, a1):
        tube([ring(a) for a in range(a0, a1 + 1, 10)], .16, 'frame', 10)
        for s in (-1, 1):
            tube([ring(a, R - wide(a) * .62) + V((s * wide(a) * .5, 0, 0)) for a in range(a0, a1 + 1, 10)], .06, 'rubber', 7)
        for a in range(a0 + 6, a1, 14):
            c = ring(a)
            with aim(c, ring(a + 4), up=c):
                w = wide(a)
                lathe([(w * .8, -.06), (w * .86, 0), (w * .8, .06)], 'dark', 14)

    # front: from the head to the shoulder of the curve
    spine(62, 140)
    girdle(74, 92, 'lacquer', 1.02)
    flesh(92, 106, 3)
    girdle(105, 126, 'lacquer', 1.04)
    flesh(126, 140, 5)
    for a in (83, 116):
        for s in (-1, 1):
            c = ring(a) + V((s * wide(a) * .84, 0, 0)) - ring(a).normalized() * wide(a) * .3
            with at(*c, rz=s * 90):
                lamp(.18, .07)
    # head: a smooth wedge
    node('head', ring(66), 'koi')
    with part('head'):
        c = ring(66)
        with at(c.x, c.y + .08, c.z, rx=9):
            hull([(x * k, y, z) for x in (-1, 1) for y, k, z in ((.12, .4, .42), (.12, .46, -.34), (-.7, .42, .22), (-.7, .44, -.3), (-1.3, .16, -.1), (-1.3, .16, -.24))], 'dark', .02)
            for s in (-1, 1):
                hull([(s * x, y, z) for x, y, z in ((.015, .22, .56), (.4, .16, .4), (.54, -.1, .04), (.46, -.75, -.04), (.015, -.62, .38), (.015, -1.62, -.1), (.14, -1.58, -.12), (.3, -1.25, -.08))], 'lacquer', .025)
                hull([(s * x, y, z) for x, y, z in ((.015, -1.56, -.2), (.13, -1.52, -.2), (.42, -.7, -.22), (.42, -.1, -.3), (.015, -.1, -.46), (.015, -.9, -.4))], 'lacquer', .02)
                with at(s * .4, -.86, -.12, rz=s * 66):
                    slit(.62, .07)
                q = V((s * .26, -1.2, -.24))
                taper([q, q + V((s * .3, -.12, -.16)), q + V((s * .4, -.5, -.42)), q + V((s * .3, -.8, -.5))], .03, .018, 'steel', 6, .1)
                cyl(*(q + V((s * .3, -.84, -.51))), .035, .16, 'lamp', 'y', 0, 8)
    # the lens in the middle, seen from both sides
    for s in (-1, 1):
        with at(rz=s * 90):
            lathe([(.62, -.02), (.78, -.02), (.82, .06), (.82, .16), (.74, .22), (.64, .2), (.6, .1), (.62, -.02)], 'gun', 30, 'y', .014)
            for i in range(8):
                with at(ry=i * 45):
                    box(0, -.14, .76, .2, .2, .14, 'shell' if i % 2 else 'dark', .02)
                    if i % 2 == 0:
                        rect(0, -.245, .76, .12, .02, .05, 'lamp', 0)
            lathe([(0, .2), (.2, .19), (.44, .14), (.62, .04)], 'coolant', 28, 'y')
            for r in (.2, .36, .5):
                h = .235 - r * .3 if r < .45 else .15
                lathe([(r - .014, h - .05), (r - .014, h), (r + .014, h), (r + .014, h - .05), (r - .014, h - .05)], 'dark', 28, 'y')
    lathe([(.8, -.06), (.88, -.04), (.88, .04), (.8, .06)], 'dark', 30, 'x', .01)
    mark('eye', (0, -.84, .0), (0, -1, 0))
    mark('muzzle', (0, -.84, .0), (0, -1, 0))
    for a, b in ((100, 62), (176, 200)):
        for s in (-1, 1):
            bracket(ring(a, R - .5) + V((s * .2, 0, 0)), ring(b, .84) + V((s * .1, 0, 0)), .055, 'steel')

    def vane(root, tips, out, seed=0, t=.03):
        """A fin of pickled ginger between two steel ribs. root: its two corners, tips: its outer edge."""
        import bmesh
        import numpy as np
        from hs import curve, emit
        nu, nv = (7, 5) if S.lite else (12, 8)
        edge = curve([V(q) for q in tips], .05)
        o = V(out).normalized()
        bm, val, rows = bmesh.new(), [], {}
        for side in (0, 1):
            for i in range(nu + 1):
                e = edge[round(i / nu * (len(edge) - 1))]
                r = V(root[0]).lerp(V(root[1]), i / nu)
                for j in range(nv + 1):
                    v = j / nv
                    p = r.lerp(e, v) + o * (.09 * math.sin(i * 1.9 + v * 2.4 + seed) * v + (t if side else -t) * (1 - v * .7))
                    rows[side, i, j] = bm.verts.new(p)
                    val.append(v)
        for i in range(nu):
            for j in range(nv):
                q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                bm.faces.new([rows[1, a, b] for a, b in q])
                bm.faces.new([rows[0, a, b] for a, b in reversed(q)])
        for i in range(nu):
            bm.faces.new((rows[0, i, nv], rows[0, i + 1, nv], rows[1, i + 1, nv], rows[1, i, nv]))
        for i in (0, nu):
            for j in range(nv):
                bm.faces.new((rows[0, i, j], rows[0, i, j + 1], rows[1, i, j + 1], rows[1, i, j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        emit(bm, 'ginger', attrs={'crust': np.array(val)})

    def rib(pts, r0=.085, r1=.03):
        taper(pts, r0, r1, 'gun', 8, .12)
        for i, p in enumerate(pts[1:-1]):
            with aim(p, pts[i + 2]):
                box(0, 0, 0, .16, .16, .22, 'dark', .02)
        cyl(*pts[-1], .035, .1, 'lamp', 'z', 0, 8)

    # fin on the back
    a, b = ring(100, R + .58), ring(138, R + .56)
    vane((a, b), [ring(114, R + 1.75), ring(130, R + 1.5), ring(146, R + 1.05)], (1, 0, 0), 1)
    rib([a, ring(104, R + 1.1), ring(115, R + 1.82)])

    def side_fin():
        r0, r1 = V((.5, -.62, 1.28)), V((.46, .1, 1.36))
        vane((r0, r1), [(2.05, -.3, .55), (2.0, .4, .6), (1.4, .9, .85)], (0, .2, 1), 2)
        rib([r0, V((1.25, -.62, 1.08)), V((2.1, -.36, .54))])
        with at(1.0, -.1, .92):
            lathe([(.12, .16), (.22, .1), (.22, -.06), (.16, -.12), (.1, -.06)], 'gun', 14, bevel=.01)
            lathe([(0, -.08), (.12, -.09)], 'coolant', 12)
    pair('wing', (.48, -.3, 1.3), side_fin, 'koi')
    for s in (-1, 1):
        fire((s * 1.0, -.1, .82), (0, 0, -1), .26, 'wing' + ('L' if s > 0 else 'R'))
    # the rear half swings by itself
    node('tail', ring(140), 'koi')
    with part('tail'):
        spine(140, 206)
        girdle(140, 160, 'lacquer', 1.04)
        flesh(160, 174, 7)
        girdle(173, 192, 'lacquer', 1.04)
        flesh(192, 206, 9)
    node('tail2', ring(204), 'tail')
    with part('tail2'):
        spine(206, 262)
        girdle(205, 224, 'lacquer', 1.06)
        flesh(224, 238, 11)
        girdle(237, 254, 'lacquer', 1.1)
        e, d = ring(262), (ring(262) - ring(256)).normalized()
        with aim(ring(254), e, up=e):
            lathe([(.24, 0), (.3, .06), (.3, .16), (.2, .24)], 'gun', 16, bevel=.012)
        for s, k in ((1, 1.), (-1, .92)):  # the forked tail, one blade up and one down
            o = e.normalized() * s
            r0, r1 = e + o * .06, e - d * .1 + o * .22
            tip = e + d * 1.9 * k + o * 1.5 * k
            vane((r0, r1), [e + d * 1.5 + o * .35, e + d * 1.62 * k + o * 1.0 * k, tip], (1, 0, 0), 4 + s)
            rib([r1, e + d * .7 + o * 1.05 * k, tip])
    fire(ring(196, R + .5), (0, .3, -1), .3, 'tail')
    with part('tail'), at(*ring(196, R + .42), rx=-14):
        lathe([(.12, .14), (.2, .08), (.2, -.06), (.14, -.12), (.09, -.06)], 'gun', 14, bevel=.01)
        lathe([(0, -.08), (.11, -.09)], 'coolant', 12)


# ------------------------------------------------------------------ heron
def heron():
    """Signal relay: a canister of green tea between two wings of blades, a neck of noodles and a needle for a beak."""
    # the canister, held in a cage
    with aim((0, -1.05, .1), (0, 1.15, .1), up=(0, 0, 1)):
        lathe([(0, .04), (.34, .1), (.46, .3), (.46, 1.9), (.34, 2.1), (0, 2.16)], 'spore', 22)
        rnd = random.Random(4)
        for i in range(16):  # tea leaves against the glass
            a, z = rnd.uniform(-2.2, 2.2), rnd.uniform(.4, 1.8)
            p = V((.455 * math.sin(a), -.455 * math.cos(a), z))
            leaf(p, p + V((rnd.uniform(-.2, .2), rnd.uniform(-.05, .05), .3)), (math.sin(a), -math.cos(a), 0), .3, i, .1)
        for z in (.34, 1.1, 1.86):
            lathe([(.46, z - .1), (.53, z - .08), (.53, z + .08), (.46, z + .1)], 'glaze', 24, bevel=.012)
        for a in (-62, 62, 118, -118):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            tube([(.58 * s, -.58 * c, .0), (.62 * s, -.62 * c, 1.1), (.58 * s, -.58 * c, 2.2)], .05, 'gun', 8)
    for y, k in ((-1.1, 1), (1.2, -1)):  # end caps
        hull([(x * w, y + k * a, z) for x in (-1, 1) for a, w, z in ((0, .5, .56), (0, .56, -.36), (-.42, .34, .4), (-.42, .4, -.3))], 'dark', .03, 1)
        for s in (-1, 1):
            hull([(s * x, y + k * a, z) for x, a, z in ((.06, .12, .74), (.5, .1, .56), (.66, .06, .06), (.52, -.4, .02), (.06, -.5, .5), (.44, -.38, .3))], 'shell' if y < 0 else 'slate', .025, 1)
    # belly with the two thrusters
    hull([(x * w, y, z) for x in (-1, 1) for y, w, z in ((-1.2, .34, -.3), (1.3, .3, -.28), (-.8, .3, -.62), (.9, .26, -.6))], 'dark', .03, 2)
    fill((-.5, -1., -.42), (.5, 1.1, -.2), 14, 5)
    for s in (-1, 1):
        with at(s * .32, -.35, -.68, rx=-24):
            lathe([(.12, .24), (.2, .2), (.24, .02), (.2, -.2), (.15, -.24), (.13, -.12)], 'gun', 18, bevel=.012)
            lathe([(0, -.14), (.14, -.16)], 'coolant', 14)
            lathe([(.24, .08), (.27, .06), (.27, -.04), (.24, -.06)], 'slate', 18)
        fire((s * .32, -.27, -.9), (0, .42, -.9), .34)
        with at(s * .42, .3, -.42, rz=s * 90):
            slit(.4, .06)
        with at(s * .5, -.7, -.34, rz=s * 70):
            lamp(.3, .1)
        # vents that steam behind the canister
        with at(s * .22, 1.18, .74, rx=-20):
            lathe([(.12, 0), (.15, .06), (.15, .24), (.1, .26), (.1, .1)], 'gun', 14, bevel=.01)
        # the long legs, trailing
        q = [V((s * .24, 1.3, -.28)), V((s * .3, 2.5, -.36)), V((s * .28, 4.3, -.55))]
        taper(q, .06, .03, 'gun', 8, .2)
        for a in (.35, .62):
            p = q[0].lerp(q[2], a) + V((0, 0, .0))
            cyl(*p, .075, .16, 'dark', 'y', .01, 10)
        cyl(*(q[2] + V((0, .05, 0))), .045, .22, 'lamp', 'y', 0, 8)
    # neck and head
    node('head', (0, -1.4, .2), 'heron')
    with part('head'):
        S_ = [V(q) for q in ((0, -1.3, .1), (0, -1.75, -.1), (0, -2.1, .28), (0, -2.05, .92), (0, -2.45, 1.22), (0, -2.9, 1.06))]
        rnd = random.Random(2)
        for i in range(9):  # tendons of soba
            a = TAU * i / 9
            o = V((math.cos(a), 0, math.sin(a))) * .15
            taper([p + o * (1 - .3 * j / 5) + V((rnd.uniform(-.02, .02),) * 3) for j, p in enumerate(S_)], .085, .07, 'gill', 8, .12)
        for i in (1, 2, 3, 4):
            with aim(S_[i], S_[i] + (S_[i + 1] - S_[i - 1])):
                lathe([(.2, -.1), (.27, -.08), (.27, .08), (.2, .1)], 'dark', 16, bevel=.012)
        with aim(S_[3] + V((0, .1, .1)), S_[4] + V((0, .0, .26)), up=(0, .3, 1)):
            hull([(x * w, y, z) for x in (-1, 1) for z, w in ((-.1, .16), (.25, .24), (.6, .14)) for y in (-.02, -.12)], 'shell', .02)
        with at(0, -2.85, 1.04, rx=6):
            visor(.92, .3, .34, 'shell', 'slate', .34, jaw=False)
            for s in (-1, 1):
                with at(s * .3, -.34, -.02, rz=s * 90):
                    lens(.1, .12, hood='gun')
            taper([(0, -.8, -.08), (0, -1.6, -.12), (0, -2.9, -.2)], .075, .02, 'steel', 8, .3)
            lathe([(.1, .78), (.12, .84), (.12, .98), (.07, 1.06)], 'gun', 14, 'y', .01)
            cyl(0, -2.92, -.2, .03, .12, 'lamp', 'y', 0, 8)
    mark('eye', (0, -5.7, .6), (0, -1, 0), 'head')

    def wing():
        hip, elbow, wrist = V((.5, -.1, .35)), V((1.5, .1, 1.05)), V((2.5, .2, 1.45))
        joint(*hip, .24, .4, 'y', 'gun')
        for i in range(6):
            a = TAU * i / 6
            o = V((0, math.cos(a), math.sin(a))) * .1
            taper([hip + o, hip.lerp(elbow, .5) + o * 1.3 + V((0, 0, -.06)), elbow + o * .8], .07, .06, 'gill', 7, .14)
        for a, b, w, m in ((hip, elbow, .2, 'shell'), (elbow, wrist, .2, 'slate')):
            with aim(a, b, up=(0, -.5, 1)):
                L = (b - a).length
                hull([(x * w * k, y, z) for z, k in ((.1, .7), (L * .45, 1.1), (L * .95, .7)) for x in (-1, 1) for y in (-.12, -.24)], m, .025, 1)
                hull([(x * w * .5, y, z) for z in (0, L) for x in (-1, 1) for y in (-.1, .1)], 'dark', .015)
        joint(*elbow, .18, .34, 'y', 'dark')
        joint(*wrist, .14, .3, 'y', 'gun')
        for i in range(7):
            u = i / 6
            r = wrist.lerp(elbow, u * .95) + V((0, .06, 0))
            a = math.radians(14 - u * 78)
            L = 3.1 - 1.5 * u ** 1.3
            t = r + V((math.cos(a) * L, .5 + u * .55, math.sin(a) * L + .12))
            with aim(r, t, up=(0, -1, .4)):
                hull([(x, y, z) for z, w in ((-.05, .12), (.42, .17)) for x in (-w, w) for y in (-.09, .05)], 'slate', .015)
            feather(r + (t - r) * .1, t, (0, -1, .4), .19, 'enamel', 'coolant', .09, .04)
    pair('wing', (.5, -.1, .35), wing, 'heron')


MAKE = {'otter': otter, 'koi': koi, 'heron': heron}
