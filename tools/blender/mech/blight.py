"""What the Truffle Boar cuts and pours with: a hexed knife, two sickles made from a tusk, and a ladle that heals the wrong way.

Same rules as in melee.py: they point along -Y with the grip at the origin, edge down, and look finished from both sides.
Black iron and umber plates; truffle, gills and root threads grow through them, and rot glows green wherever they are open.
"""
from hs import *  # noqa: F401,F403
from hs import S, V, aim, at, bolt, box, curve, cyl, hull, lathe, loft, piston, tube  # noqa: F401
from curved import spline
from galley import drip, hoop_z, scoop
from melee import O, P, both, cheek, grip, hoop, lit, pommel, ring
from organic import blob, taper
from sushi import pipe
from tissue import cushion, gills, lump, threads
import math
import random

TAU = math.tau


# ------------------------------------------------------------------ shared
def along(line, u):
    """Place, direction and outward side at u (0 to 1) of a line of (forwards, up) points that bends downwards."""
    q = curve([V((0, f, z)) for f, z in line], .04)
    i = max(1, min(len(q) - 2, round(u * (len(q) - 1))))
    d = (q[i + 1] - q[i - 1]).normalized()
    p = q[round(u * (len(q) - 1))]
    return (p.y, p.z), (d.y, d.z), (-d.z, d.y)


def crescent(line, out, inn, t, mat, edge=.45, u0=0., u1=1., n=34, thin=.55):
    """A blade bent along a line, sharp on the inside. out, inn: how far it reaches to either side of the line."""
    rings = []
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        (f, z), _, (nf, nz) = along(line, u)
        a, b, k = out(u), inn(u), t * (1 - u * thin)
        m = -b + (a + b) * edge
        at_ = lambda x, o: P(x, f + nf * o, z + nz * o)
        rings.append([at_(-k, a), at_(k, a), at_(k, m), at_(0, -b), at_(-k, m)])
    loft(rings, mat, .007)


def hooks(line, inn, us, size, mat, w=.035):
    """Barbs along the inner edge, leaning back to the hand."""
    for u in us:
        (f, z), (df, dz), (nf, nz) = along(line, u)
        b = inn(u) - .05
        c = (f - nf * b, z - nz * b)
        hull([P(x, c[0] + df * s, c[1] + dz * s) for x in (-w, w) for s in (-size * .7, size * .7)] + [P(0, c[0] - nf * size * 1.15 - df * size * .7, c[1] - nz * size * 1.15 - dz * size * .7)], mat, .006)


def snath(main, second, back=1.15, front=3.5, cord='leather'):
    """The long handle of a sickle: a pole, a grip, and a clamp at the end of it."""
    grip(.75, .75, cord)
    lathe([(.12, -back), (.13, front - .5)], 'gun', 14, 'y')
    lathe([(.1, -back - .24), (.24, -back - .16), (.27, -back + .02), (.2, -back + .14), (.13, -back + .2)], main, 12, 'y', .018)
    cyl(0, back + .25, 0, .08, .05, 'spore', 'y', 0, 12)
    for f in (-.92, .92):
        ring(f, .22, 'gun', .14)
    loft([O(.16, .19, .05, 1.05), O(.23, .29, .08, 1.25), O(.23, .3, .08, 2.15), O(.17, .22, .06, 2.4)], second, .022, 1, trim='gun')
    cheek([(1.32, -.16), (2.02, -.2), (2.2, 0), (2.02, .2), (1.32, .16)], .23, .05, main, .03, bolts=((1.42, 0), (2.04, 0)))
    lit(1.72, 0, .285, .4, .05, 'spore')
    lathe([(.13, 2.3), (.15, front - .4)], 'umber', 14, 'y')
    for f in (2.62, 2.8, 2.98):
        ring(f, .19, 'gun', .08)


def rune(f, z, x, k, s=.1, a=0, mat='spore'):
    """A sign cut into both cheeks of a blade, lit from inside."""
    for fr, sd in both(x, f, z):
        with fr, at(ry=a):
            box(0, -.01, 0, .028, .03, s * 2, mat, 0)
            for i, (px, pz, w, t) in enumerate((((.05, .06, .11, 32), (-.05, -.04, .11, 32)), ((-.05, .05, .11, -32), (-.05, -.05, .11, 32)), ((.05, .0, .11, -32), (.05, .08, .11, -32)), ((0, .09, .13, 0), (.05, -.05, .1, 32)))[k % 4]):
                with at(px, 0, pz, ry=t):
                    box(0, -.01, 0, w, .03, .024, mat, 0)


# ------------------------------------------------------------------ hexed paring knife
def hexknife():
    """Hexed paring knife: a small black blade, signs that will not stop glowing, and an eye in the guard."""
    grip(.85, .5, 'leather')
    pommel(.85, .24, 'umber', 'spore')
    lump(P(0, -1.12, .0), (.27, .3, .27), (-.7, .3, .5), 3, .34)
    threads([P(0, -.95, .12), P(.12, -.5, .2), P(.05, 0, .2), P(0, .5, .26)], 5, .09, .028, 2)
    # the guard: two short tusks, and what looks out between them
    loft([O(.15, .3, .06, .46), O(.26, .46, .1, .62), O(.25, .46, .1, .98), O(.14, .36, .05, 1.16)], 'iron', .022, 1, trim='gun')
    for s in (-1, 1):
        for z in (-1, 1):
            taper([P(s * .1, .7, z * .4), P(s * .17, .86, z * .74), P(s * .1, 1.32, z * .86), P(s * .03, 1.72, z * .7)], .125, .012, 'ivory', 12, .07, .05, z + s)
        lathe_at = P(s * .27, .8, 0)
        with aim(lathe_at, lathe_at + V((s, 0, 0)), (0, 0, 1)):
            lathe([(.3, -.04), (.31, .04), (.22, .08), (.2, .02)], 'umber', 22, bevel=.012)
        blob(P(s * .28, .8, 0), .2, 'spore', (.45, 1, 1), sub=3)
        hull([P(s * .375, .8 + a, b) for a, b in ((-.035, -.14), (.035, -.14), (.045, 0), (.035, .14), (-.035, .14), (-.045, 0))] + [P(s * .33, .8 + a, b) for a, b in ((-.03, -.13), (.03, -.13), (.03, .13), (-.03, .13))], 'gap', .004)
    top, low = spline([(0, .34), (.35, .44), (.7, .3), (1, -.06)]), spline([(0, -.32), (.35, -.46), (.72, -.4), (1, -.1)])
    n, f0, L, rings, bevel = 22, 1.08, 3.1, [], []
    for i in range(n + 1):
        u = i / n
        a, b, k = max(top(u), low(u) + .03), low(u), .115 * (1 - u * .5)
        m, f = b + (a - b) * .36, f0 + L * u
        rings.append([P(-k, f, a), P(k, f, a), P(k, f, m), P(-k, f, m)])
        bevel.append([P(-k * 1.01, f, m + .012), P(k * 1.01, f, m + .012), P(0, f, b)])
    loft(rings, 'soot', .007), loft(bevel, 'blade', .006)
    for i, (f, z) in enumerate(((1.5, .1), (1.95, .12), (2.4, .12), (2.85, .07), (3.26, .0))):
        rune(f, z, .118 - .012 * i, i, .1 - .01 * i)
    for i, u in enumerate((.18, .3, .44, .58, .7)):  # chips out of its back, with something green in them
        with at(0, -(f0 + L * u), top(u)):
            hull([(x, y, z) for x in (-.05, .05) for y, z in ((-.1, -.02), (.08, -.02), (.02, .1 + .03 * (i % 2)))], 'iron', .008)


# ------------------------------------------------------------------ sickles
HOOK = ((3.1, .02), (3.8, .16), (4.5, .06), (5.0, -.42), (5.16, -1.15), (5.0, -1.95), (4.62, -2.75), (4.12, -3.3))


def heel(main, seed=0):
    """Where blade and pole meet: truffle in an iron clamp, gills below it."""
    loft([O(.2, .24, .07, 2.95), O(.29, .4, .1, 3.15), O(.28, .44, .1, 3.75), O(.17, .32, .06, 4.0)], main, .024, 2, trim='gun')
    for s in (-1, 1):
        lump(P(s * .2, 3.45, .06), (.24, .4, .34), (s, .1, .1), 4 + seed + s, .36)
        for f, z in ((3.08, .3), (3.84, .28), (3.08, -.26), (3.84, -.2)):
            bolt(s * .3, -f, z, .05)
        gills([P(s * .22, 3.02, -.34), P(s * .2, 3.4, -.42), P(s * .14, 3.86, -.3)], [P(s * .2, 2.92, -.66), P(s * .24, 3.38, -.8), P(s * .1, 3.92, -.64)], 17, .1, .06, (s, -.5, 0), thick=.03, seed=seed + s)
    cushion(P(0, 3.3, .46), (.24, .4, .1), 3 + seed, 12)


def sickle():
    """Harvest sickle: a boar's tusk with a steel edge let into it, on a pole that has begun to grow."""
    snath('iron', 'umber')
    out, inn = spline([(0, .2), (.25, .36), (.6, .26), (1, .01)]), spline([(0, .12), (.25, .36), (.6, .34), (1, .02)])
    # the tusk is round, the steel in it flat
    q = [along(HOOK, .04 + .96 * i / 40) for i in range(41)]
    taper([P(0, f + nf * .1, z + nz * .1) for (f, z), _, (nf, nz) in q], .27, .02, 'ivory', 16, .06, .05, 3, power=.8)
    crescent(HOOK, lambda u: .02, inn, .075, 'blade', .5, .1, .985)
    hooks(HOOK, inn, [.24 + .07 * i for i in range(8)], .085, 'blade', .026)
    for u in (.14, .32, .5):  # iron bands hold the two together
        (f, z), (df, dz), (nf, nz) = along(HOOK, u)
        r = .3 * (1 - u * .62)
        with aim(P(0, f + nf * .1 - df * .07, z + nz * .1 - dz * .07), P(0, f + nf * .1 + df * .07, z + nz * .1 + dz * .07), (1, 0, 0)):
            lathe([(r * .9, 0), (r * 1.1, .01), (r * 1.1, .13), (r * .9, .14), (r * .9, 0)], 'gun', 22, bevel=.012)
        for s in (-1, 1):
            bolt(s * (r + .02), -(f + nf * .1), z + nz * .1, .042)
    heel('iron')
    for s in (-1, 1):  # threads creep out over the ivory
        threads([P(s * .2, 3.5, .3), P(s * .26, 4.2, .3), P(s * .2, 4.85, .0), P(s * .14, 5.2, -.6)], 4, .07, .03, 5 + s)
        pipe([P(s * .2, 1.0, -.12), P(s * .34, 1.8, -.34), P(s * .3, 2.6, -.36), P(s * .2, 3.1, -.2)], .05, 'spore' if s > 0 else 'rubber')
    drip(P(0, 4.66, -.36), .3, .055, 'spore')


def warsickle():
    """War sickle: the same tusk, ground on every side and armoured, with a stone on its back that keeps it sharp."""
    snath('umber', 'iron', cord='rubber')
    out, inn = spline([(0, .3), (.22, .56), (.6, .42), (1, .02)]), spline([(0, .1), (.22, .42), (.6, .42), (1, .02)])
    crescent(HOOK, lambda u: out(u) * .98, lambda u: -out(u) * .32, .15, 'iron', .3, .02, .93, thin=.5)
    crescent(HOOK, lambda u: out(u) * .36, inn, .125, 'blade', .56, .03, 1.)
    q = [along(HOOK, .12 + .7 * i / 24) for i in range(25)]
    for s in (-1, 1):  # a channel full of rot between iron and steel
        tube([P(s * (.145 - .003 * i), f + nf * .16 * (1 - i / 34), z + nz * .16 * (1 - i / 34)) for i, ((f, z), _, (nf, nz)) in enumerate(q)], .045, 'spore', 8)
    hooks(HOOK, inn, [.2 + .075 * i for i in range(9)], .12, 'ivory', .04)
    for i, u in enumerate((.2, .33, .46, .59, .72)):  # tusks along its back
        (f, z), (df, dz), (nf, nz) = along(HOOK, u)
        o = out(u) - .08
        a = P(0, f + nf * o, z + nz * o)
        taper([a, a + P(0, nf * .24 - df * .06, nz * .24 - dz * .06), a + P(0, nf * .42 - df * .3, nz * .42 - dz * .3)], .11 - .012 * i, .01, 'ivory', 10, .06, .05, i)
        for s in (-1, 1):
            bolt(s * .12, -(f + nf * (o - .1)), z + nz * (o - .1), .045)
    heel('umber', 7)
    # the whetstone, clamped where the pole ends
    hull([P(x, f, z) for x in (-.13, .13) for f, z in ((2.55, .3), (3.0, .34), (3.02, .62), (2.5, .58))], 'clay', .03)
    for f in (2.62, 2.92):
        hull([P(x, f + e, z) for x in (-.17, .17) for e in (-.05, .05) for z in (.18, .66)], 'gun', .015)
    for s in (-1, 1):
        piston(P(s * .24, 2.2, .2), P(s * .26, 3.2, .3), .06)
        pipe([P(s * .2, 1.0, -.12), P(s * .36, 1.8, -.36), P(s * .32, 2.6, -.4), P(s * .22, 3.2, -.24)], .055, 'spore')
    drip(P(0, 4.6, -.44), .36, .06, 'spore'), drip(P(0, 4.76, -1.4), .24, .05, 'spore')


# ------------------------------------------------------------------ ladle of ill health
def illladle():
    """Ladle of ill health: it mends whoever holds it and sickens whoever is near. Tusks grew round the bowl."""
    R, (f, z) = scoop('spore', 'umber', 'gun')
    rnd = random.Random(11)
    # medicine turning in the poison
    swirl = [P((.12 + .058 * i) * math.cos(i * .52), f + (.12 + .058 * i) * math.sin(i * .52), z + .1) for i in range(12)]
    taper(swirl, .05, .11, 'juice', 9, .07)
    blob(P(.1, f, z + .1), .16, 'juice', (1, 1, .7), sub=3)
    for i in range(8):
        a, d = rnd.uniform(0, TAU), rnd.uniform(.3, .78)
        blob(P(d * math.cos(a), f + d * math.sin(a), z + .06), rnd.uniform(.06, .15), 'spore', (1, 1, .8), sub=2)
    with at(0, -f, z):
        hoop_z(R * 1.05, -.02, .22, 'iron')
    for s in (-1, 1):  # tusks round the rim, closing in front
        for a, L, r in ((-.5, .95, .13), (.12, 1.2, .16), (.72, 1.35, .17)):
            c, q = math.cos(a), math.sin(a)
            p = P(s * R * 1.02 * c, f + R * 1.02 * q, z - .06)
            taper([p, p + P(s * .34 * c, .34 * q, .1 * L), p + P(s * .42 * c, .42 * q + .1, .5 * L), p + P(s * .2 * c, .2 * q + .24, .86 * L)], r, .012, 'ivory', 12, .07, .06, int(a * 10) + s)
            with aim(p - P(s * .05 * c, .05 * q, 0), p + P(s * .14 * c, .14 * q, .03)):
                lathe([(r * .9, 0), (r * 1.4, .02), (r * 1.3, .15), (r * .9, .18)], 'gun', 16, bevel=.012)
        # gills under the bowl, truffle at the neck
        gills([P(s * .3, f - .7, z - .72), P(s * .72, f - .1, z - .62), P(s * .55, f + .6, z - .6)], [P(s * .3, f - .74, z - 1.04), P(s * .84, f - .1, z - 1.0), P(s * .56, f + .7, z - .96)], 20, .13, .07, (s, -.5, 0), thick=.034, seed=3 + s)
        lump(P(s * .2, 2.72, .04), (.26, .46, .33), (s, .1, .15), 12 + s, .36)
        lump(P(s * .14, 3.62, .2), (.19, .34, .24), (s, -.1, .2), 15 + s, .34)
        threads([P(s * .18, 3.0, .1), P(s * .3, 2.2, .22), P(s * .24, 1.5, .16), P(s * .17, .95, .1)], 5, .08, .032, 6 + s)
    cushion(P(0, 2.7, .32), (.2, .42, .09), 5, 10)
    for i in range(6):
        a = i * 1.06 + .3
        drip(P(1.03 * math.cos(a), f + 1.03 * math.sin(a), z + .1), .3 + .2 * (i % 3), .075, 'spore' if i % 3 else 'juice')


HELD = {'hexknife': hexknife, 'sickle': sickle, 'warsickle': warsickle, 'illladle': illladle}
