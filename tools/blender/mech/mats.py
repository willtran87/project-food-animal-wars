"""Materials for the mechs: procedural, driven by edge wear, cavities and per-part variation, and baked to textures later."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from surfaces import Graph as Base, srgb  # noqa: E402


WEAR = 1.  # how far paint wears back from an edge; small machines set it lower, or their thin parts would be all rust


class Graph(Base):
    def coords(self, stretch=False):
        """Rig-node space, shifted per part; stretch gives vertical streaks."""
        key = 'co%d' % stretch
        if key not in self.memo:
            co = self.node('TexCoord').outputs['Object']
            if stretch:
                co = self.node('VectorMath', {0: co, 1: (1, 1, .12)}, operation='MULTIPLY').outputs[0]
            r = self.attr('pid')
            self.memo[key] = self.node('VectorMath', {0: co, 1: self.node('CombineXYZ', {0: self.mul(r, 37.), 1: self.mul(r, 91.), 2: self.mul(r, 53.)}).outputs[0]}, operation='ADD').outputs[0]
        return self.memo[key]

    def attr(self, name):
        if name not in self.memo:
            self.memo[name] = self.node('Attribute', attribute_name=name).outputs['Fac']
        return self.memo[name]

    def ridge(self, dist=.09):
        """1 on outward edges, rounded ones included: looks from inside the surface for a neighbouring face."""
        if 'ridge' not in self.memo:
            self.memo['ridge'] = self.step(self.node('AmbientOcclusion', {'Distance': dist * WEAR}, inside=True, samples=8).outputs['AO'], .97, .55)
        return self.memo['ridge']

    def ramp(self, x, *stops):
        """Colour ramp from (position, hex) pairs."""
        out = srgb(stops[0][1])
        for (a, _), (b, c) in zip(stops, stops[1:]):
            out = self.mix(self.step(x, a, b), out, srgb(c))
        return out

    def add(self, a, b):
        return self.math('ADD', a, b)

    def tone(self, col, amount):
        """Shift the value of a whole part a little, so panels do not all match."""
        k = self.node('MapRange', {0: self.attr('pid'), 1: 0, 2: 1, 3: 1 - amount, 4: 1 + amount * .4}).outputs[0]
        return self.mix(1., col, self.node('CombineColor', {0: k, 1: k, 2: k}).outputs[0], 'MULTIPLY')


def painted(g, c, bare, rough, chip=.5, streak='5b4a38', wear_r=.045, grime='15120f', bare_metal=.75, dirt=.85, rust=None, coat=None, pits=.665):
    """Worn paint. rust: colour that bleeds out around chips and runs down. coat: a second paint, flaking off in big patches."""
    big, fine, run = g.noise(.9, 4), g.noise(9, 5, .7), g.noise(4.5, 4, .6, stretch=True)
    base, flake = srgb(c), 0.
    if coat:
        edge = g.add(g.noise(.75, 9, .72), g.mul(g.math('SUBTRACT', fine, .5), .1))
        base = g.mix(g.step(edge, .475, .487), base, srgb(coat))
        flake = g.mul(g.step(g.math('ABSOLUTE', g.math('SUBTRACT', edge, .478)), .03, .0), g.step(fine, .47, .56))
    col = g.tone(base, .14)
    col = g.mix(g.mul(g.step(big, .35, .75), .28), col, g.mix(.5, col, srgb(streak)))
    col = g.mix(g.mul(g.step(run, .58, .8), .42), col, srgb(streak))
    col = g.mix(g.mul(g.step(g.noise(2.4, 7, .72), .5, .68), .22), col, g.mix(.5, col, srgb(streak)))

    # scratches: short straight nicks in two directions
    def nick(sx, sy, sz, lo):
        v = g.node('VectorMath', {0: g.coords(), 1: (sx, sy, sz)}, operation='MULTIPLY').outputs[0]
        return g.step(g.node('TexNoise', {'Vector': v, 'Scale': 1., 'Detail': 1.5}).outputs[0], lo, lo + .03)
    scratch = g.math('MAXIMUM', nick(3.4, 3.4, 60, .745), nick(52, 52, 4.4, .755))
    field, lo = g.add(g.mul(g.ridge(wear_r), .95), g.mul(g.math('SUBTRACT', g.noise(6.5, 7, .76), .5), 1.7)), 1.2 - chip * .5
    pit = g.noise(4.3, 7, .76)
    worn = g.step(field, lo, lo + .05)
    rub = g.mul(g.step(g.add(g.mul(g.ridge(wear_r), .5), g.mul(g.math('SUBTRACT', g.noise(3, 5, .7), .5), 1.2)), .3, .7), .5)
    col = g.mix(rub, col, g.mix(.55, col, srgb(streak)))
    if rust:
        tone = g.mix(g.step(fine, .4, .62), srgb('5e1f08'), srgb(rust))
        halo = g.math('MAXIMUM', g.step(field, lo - .42, lo - .04), g.math('MAXIMUM', g.step(pit, pits - .08, pits - .015), flake), clamp=True)
        drip = g.mul(g.step(run, .5, .61), g.step(g.noise(1.5, 4, .6), .43, .56))
        col = g.mix(g.mul(drip, .82), col, tone)
        col = g.mix(g.mul(halo, .86), col, tone)
    bared = g.math('MAXIMUM', g.math('MAXIMUM', worn, g.mul(g.step(pit, pits, pits + .01), .9)), g.mul(scratch, .8), clamp=True)
    col = g.mix(bared, col, srgb(bare))
    cav = g.cavity(.22)
    col = g.mix(g.mul(cav, dirt), col, srgb(grime))
    rgh = g.math('ADD', rough, g.mul(g.math('SUBTRACT', fine, .5), .35), clamp=True)
    rgh = g.math('ADD', g.mul(rgh, g.math('SUBTRACT', 1., g.mul(bared, .35))), g.mul(cav, .25), clamp=True)
    g.finish(col, rgh, g.mul(bared, bare_metal), g.math('SUBTRACT', g.mul(fine, .12), bared), .006)


def metal(g, c, rough, dark='0e0d0d', grime=.8):
    n, f = g.noise(1.6, 4), g.noise(14, 4, .7)
    col = g.tone(srgb(c), .2)
    col = g.mix(g.mul(g.edge(.04), .55), col, g.mix(.5, col, (1, .97, .92, 1)))
    col = g.mix(g.mul(g.cavity(.22), grime), col, srgb(dark))
    col = g.mix(g.mul(g.step(n, .55, .8), .3), col, srgb('4a3420'))
    g.finish(col, g.math('ADD', rough, g.mul(g.math('SUBTRACT', f, .45), .3), clamp=True), .92, f, .003)


def plain(g, c, rough, metallic=0.):
    g.finish(g.mix(g.mul(g.cavity(.2), .6), srgb(c), srgb('060505')), rough, metallic, g.noise(20, 3), .003)


def hazard(g):
    x = g.node('SeparateXYZ', {0: g.node('TexCoord').outputs['Object']}).outputs
    s = g.math('FRACT', g.mul(g.add(g.add(x[0], x[1]), x[2]), 2.9))
    col = g.mix(g.step(s, .49, .51), srgb('d9950f'), srgb('17140f'))
    col = g.mix(g.step(g.noise(6, 6, .75), .57, .62), col, srgb('8d8375'))
    g.finish(g.mix(g.mul(g.cavity(.2), .7), col, srgb('15120f')), .55, 0, g.noise(12, 4), .003)


def bread(g):
    baked, deep = g.attr('crust'), g.attr('deep')
    n, f, sp = g.noise(1.7, 5, .62), g.noise(7, 5, .7), g.noise(26, 3, .6)
    # crumb: pale and springy, amber inside the bubbles
    crumb = g.ramp(g.noise(3.2, 4), (.3, 'f6d98e'), (.7, 'e6b04e'))
    crumb = g.mix(g.step(deep, .05, .8), crumb, srgb('a8591a'))
    pore = g.voronoi(15)
    crumb = g.mix(g.mul(g.step(pore, .28, .08), .55), crumb, srgb('b8752a'))
    crumb = g.mix(g.mul(g.cavity(.25), .55), crumb, srgb('6b300d'))
    # crust: caramel to near black, blistered
    k = g.add(g.mul(n, .62), g.mul(f, .38))
    crust = g.ramp(k, (.28, 'c98a3e'), (.40, '9a5a22'), (.50, '6b3614'), (.64, '2c150a'))
    blister = g.voronoi(6.5, 'SMOOTH_F1')
    crust = g.mix(g.mul(g.step(blister, .34, .1), .3), crust, srgb('b67432'))
    crust = g.mix(g.mul(g.step(sp, .62, .72), .22), crust, srgb('c08a4a'))
    crust = g.mix(g.mul(g.cavity(.2), .5), crust, srgb('1d0905'))
    m = g.step(g.add(baked, g.mul(g.math('SUBTRACT', f, .5), .55)), .22, .62)
    gold = g.mul(m, g.math('SUBTRACT', 1., m), 2.4)
    col = g.mix(gold, g.mix(m, crumb, crust), srgb('c98330'))
    rough = g.math('ADD', g.mix(m, (.82,) * 3 + (1,), (.74,) * 3 + (1,)), g.mul(g.math('SUBTRACT', f, .5), .35), clamp=True)
    hc = g.math('ADD', g.mul(g.step(pore, .0, .4), .5), g.mul(sp, .35))
    hk = g.math('ADD', g.mul(blister, -1.1), g.math('ADD', g.mul(f, 1.3), g.mul(sp, .8)))
    h = g.node('MapRange', {0: m, 1: 0, 2: 1, 3: 0, 4: 1}).outputs[0]
    bump = g.math('ADD', g.mul(hk, h), g.mul(hc, g.math('SUBTRACT', 1., h)))
    g.finish(col, rough, 0, bump, .035, sss=0)


def berry(g):
    """Drupelets: near-black skin over red juice, brightest where the light of the core leaks out between them."""
    n = g.noise(2.2, 4, .6)
    col = g.ramp(g.add(g.mul(n, .75), g.mul(g.attr('pid'), .3)), (.38, '12071a'), (.54, '230b2c'), (.7, '3e0e2e'), (.86, '5a1230'))
    col = g.mix(g.mul(g.step(g.noise(7, 5, .7), .56, .7), .35), col, srgb('6e4574'))
    col = g.mix(g.mul(g.step(g.cavity(.12), .45, .95), .7), col, srgb('a0103a'))
    g.finish(col, g.math('ADD', .13, g.mul(g.noise(9, 4, .7), .16)), 0, g.noise(3, 3), .012, coat=1)


def blueberry(g):
    n, f = g.noise(2.6, 5, .65), g.noise(12, 5, .7)
    col = g.ramp(g.add(g.mul(n, .7), g.mul(g.attr('pid'), .3)), (.35, '1b2248'), (.55, '33447c'), (.75, '55689e'))
    col = g.mix(g.mul(g.step(g.add(g.mul(n, .6), g.mul(f, .4)), .48, .62), .55), col, srgb('9aa8cc'))  # waxy bloom, rubbed off in places
    col = g.mix(g.mul(g.cavity(.14), .8), col, srgb('1a0a1e'))
    g.finish(col, g.math('ADD', .34, g.mul(f, .25)), 0, f, .008)


def vine(g):
    n, s, f = g.noise(1.6, 4), g.noise(9, 5, .7, stretch=True), g.noise(16, 4, .7)
    col = g.ramp(g.add(g.mul(n, .5), g.mul(s, .5)), (.34, '2c1a18'), (.46, '5a3428'), (.56, '6d5a30'), (.7, '6f7a3c'))
    col = g.mix(g.mul(g.step(n, .52, .66), .5), col, srgb('7a2a3c'))
    col = g.mix(g.mul(g.ridge(.05), .4), col, srgb('b08a5c'))
    col = g.mix(g.mul(g.cavity(.14), .75), col, srgb('140a0a'))
    g.finish(col, .55, 0, g.add(g.mul(s, 1.), g.mul(f, .3)), .03)


def thorn(g):
    n = g.noise(3, 4)
    col = g.mix(g.step(n, .35, .65), srgb('7a3a34'), srgb('c49070'))
    col = g.mix(g.mul(g.ridge(.06), .6), col, srgb('efd2ae'))
    g.finish(g.mix(g.mul(g.cavity(.12), .7), col, srgb('2a1210')), .34, 0, n, .01)


def leaf(g):
    e, n = g.attr('crust'), g.noise(3.5, 5, .65)
    col = g.ramp(g.add(g.mul(e, .6), g.mul(n, .55)), (.2, '6f8a3e'), (.45, '46612c'), (.66, '5a3a30'), (.86, '8a2a3c'))
    v = g.voronoi(7, 'DISTANCE_TO_EDGE')
    col = g.mix(g.mul(g.step(v, .06, .0), .6), col, srgb('a8b06a'))
    col = g.mix(g.mul(g.step(g.noise(6, 5, .7), .6, .7), .6), col, srgb('5a3218'))
    g.finish(g.mix(g.mul(g.cavity(.1), .5), col, srgb('14160a')), .5, 0, g.step(v, .0, .12), .012)


def tendon(g):
    n, s = g.noise(1.8, 4), g.noise(7, 4, .65, stretch=True)
    col = g.ramp(g.add(g.mul(n, .5), g.mul(s, .5)), (.33, '5a1230'), (.48, 'a02a58'), (.62, 'c94f74'), (.74, 'e59a9c'))
    col = g.mix(g.mul(g.cavity(.16), .8), col, srgb('2c0818'))
    g.finish(col, g.math('ADD', .18, g.mul(s, .18)), 0, s, .02, coat=1)


def skin(g):
    """Wing skin: violet at the root, through wine and salmon to a pale torn hem, with veins and old stains."""
    t, mid = g.attr('crust'), g.attr('deep')
    n, f = g.noise(1.3, 5, .65), g.noise(6, 6, .72)
    k = g.add(t, g.mul(g.math('SUBTRACT', n, .5), .55))
    col = g.ramp(k, (.06, '2b1e34'), (.36, '4a3060'), (.6, '74365c'), (.82, '9c4648'), (1., 'c47a5c'), (1.16, 'e0a888'))
    col = g.mix(g.mul(g.step(f, .5, .66), .38), col, srgb('4a3440'))
    v, w = g.voronoi(1.7, 'DISTANCE_TO_EDGE'), g.voronoi(5.5, 'DISTANCE_TO_EDGE')
    vein = g.math('MAXIMUM', g.step(v, .05, .012), g.mul(g.step(w, .055, .01), .5))
    col = g.mix(g.mul(vein, .8), col, srgb('7c1636'))
    col = g.mix(g.mul(g.step(mid, .3, .0), .55), col, srgb('9c2c56'))  # flushed beside the fingers
    col = g.mix(g.mul(g.step(g.noise(2.6, 7, .75), .6, .67), .55), col, srgb('77706e'))
    g.finish(g.mix(g.mul(g.cavity(.18), .5), col, srgb('1c0c16')), g.math('ADD', .34, g.mul(f, .3)), 0, g.add(g.mul(vein, .8), g.mul(f, .35)), .02)


def salmon(g):
    """Fatty fish: coral flesh between slanting white lines, wet on top. crust: distance along the fat lines, deep: 0 in the middle, 1 at the sides."""
    n, f = g.noise(2.2, 4, .6), g.noise(9, 5, .7)
    x = g.math('FRACT', g.add(g.mul(g.attr('crust'), 5.2), g.mul(n, .55)))
    line = g.math('ABSOLUTE', g.math('SUBTRACT', x, .5))  # .5 on a line, 0 between two
    col = g.ramp(g.add(g.mul(n, .7), g.mul(g.attr('pid'), .3)), (.3, 'c8331a'), (.5, 'e4502c'), (.72, 'f4774c'))
    col = g.mix(g.mul(g.step(line, .2, .44), .55), col, srgb('fb9468'))
    white = g.math('MAXIMUM', g.step(g.add(line, g.mul(g.math('SUBTRACT', f, .5), .06)), .425, .462), g.mul(g.step(g.attr('deep'), .1, .03), .9))
    col = g.mix(g.mul(white, .92), col, srgb('fbe3cc'))
    col = g.mix(g.mul(g.cavity(.16), .75), col, srgb('5c1208'))
    g.finish(col, g.math('ADD', .16, g.mul(f, .16)), 0, g.add(g.mul(white, -.7), g.mul(f, .3)), .02, coat=1)


def rice(g):
    n = g.noise(4, 4, .6)
    col = g.ramp(g.add(g.mul(n, .5), g.mul(g.attr('crust'), .5)), (.25, 'd4c5a8'), (.5, 'e8deca'), (.75, 'f3ebdc'))
    col = g.mix(g.mul(g.step(g.cavity(.1), .3, 1.), .75), col, srgb('8a6c48'))
    g.finish(col, g.math('ADD', .24, g.mul(n, .14)), 0, n, .008)


def nori(g):
    """Pressed seaweed: nearly black, olive where it is thin, with fibres and flakes."""
    n, f, s, w = g.noise(3.4, 6, .72), g.noise(22, 6, .78), g.noise(26, 6, .75, stretch=True), g.noise(5.5, 3, .5, 1.6)
    col = g.ramp(g.add(g.mul(n, .5), g.mul(f, .5)), (.34, '070a05'), (.48, '141a0b'), (.58, '262d11'), (.68, '4d4d1e'))
    col = g.mix(g.mul(g.step(s, .58, .7), .45), col, srgb('55562a'))
    col = g.mix(g.mul(g.ridge(.05), .35), col, srgb('5f6230'))
    g.finish(g.mix(g.mul(g.cavity(.12), .6), col, srgb('040503')), g.math('ADD', .26, g.mul(f, .34)), 0, g.add(g.add(g.mul(f, .5), g.mul(s, .4)), g.mul(w, 2.2)), .03)


def bone(g):
    """Old bone: ivory with marrow stains in the hollows and dark pits."""
    n, f = g.noise(1.9, 5, .65), g.noise(13, 5, .72)
    col = g.ramp(g.add(g.mul(n, .7), g.mul(f, .3)), (.32, '8a6a45'), (.46, 'b89d74'), (.6, 'd8c7a2'), (.76, 'eadfc4'))
    col = g.mix(g.mul(g.step(g.noise(17, 4, .8), .62, .7), .7), col, srgb('4a2f1c'))
    col = g.mix(g.mul(g.cavity(.2), .85), col, srgb('2c170c'))
    g.finish(col, g.math('ADD', .36, g.mul(f, .28)), 0, f, .014)


def green(g, lo, mid, hi, rough):
    """Peas and their pods: waxy skin with paler flecks."""
    n, f = g.noise(2.1, 4, .6), g.noise(15, 4, .7, stretch=True)
    col = g.ramp(g.add(g.mul(n, .6), g.mul(f, .4)), (.34, lo), (.52, mid), (.72, hi))
    col = g.mix(g.mul(g.ridge(.05), .45), col, srgb(hi))
    g.finish(g.mix(g.mul(g.cavity(.16), .8), col, srgb('10190a')), g.math('ADD', rough, g.mul(f, .2)), 0, f, .008, coat=.6)


def cap(g):
    """Mushroom skin: russet, cracked and slick."""
    n, f = g.noise(1.8, 5, .65), g.noise(9, 5, .7)
    col = g.ramp(g.add(g.mul(n, .65), g.mul(f, .35)), (.34, '3c1a10'), (.5, '7a3418'), (.64, 'a9552a'), (.8, 'c98a4c'))
    col = g.mix(g.mul(g.step(g.voronoi(5, 'DISTANCE_TO_EDGE'), .05, .0), .6), col, srgb('2a120b'))
    g.finish(g.mix(g.mul(g.cavity(.18), .8), col, srgb('170a06')), g.math('ADD', .28, g.mul(f, .25)), 0, f, .014, coat=.6)


def nut(g):
    n, s = g.noise(3.2, 6, .7), g.noise(8, 5, .7, stretch=True)
    col = g.ramp(g.add(g.mul(n, .5), g.mul(s, .5)), (.34, '3a1c0c'), (.5, '7a4720'), (.68, 'b07c42'))
    g.finish(g.mix(g.mul(g.cavity(.16), .85), col, srgb('140804')), .5, 0, g.add(n, g.mul(s, .6)), .05)


def ice(g):
    n, f = g.noise(3, 5, .65), g.noise(18, 4, .7)
    col = g.ramp(n, (.3, '4a8592'), (.5, '7fb0b8'), (.7, 'c4dde0'))
    g.finish(g.mix(g.mul(g.cavity(.1), .5), col, srgb('2c6a78')), g.math('ADD', .16, g.mul(f, .3)), 0, g.add(n, g.mul(f, .5)), .02, coat=1)


def chili(g):
    """Pepper skin: taut, waxy and red, darker in the furrows, blistered and charred where `crust` is high."""
    n, f, s = g.noise(1.5, 4, .6), g.noise(8, 5, .7), g.noise(5, 3, .5, stretch=True)
    col = g.ramp(g.add(g.mul(n, .6), g.mul(s, .4)), (.32, '5c0503'), (.5, 'a80f06'), (.68, 'd42410'), (.84, 'ee5320'))
    col = g.mix(g.mul(g.step(g.noise(17, 3, .6), .64, .72), .35), col, srgb('ff8a4a'))
    col = g.mix(g.mul(g.cavity(.16), .85), col, srgb('2a0302'))
    k = g.add(g.attr('crust'), g.mul(g.math('SUBTRACT', f, .5), .9))
    burnt, brown = g.step(k, .5, .68), g.step(k, .3, .55)
    col = g.mix(g.mul(brown, .8), col, srgb('3c0a04'))
    col = g.mix(burnt, col, g.ramp(f, (.4, '0c0807'), (.62, '241612'), (.74, '57483f')))
    blister = g.voronoi(9, 'SMOOTH_F1')
    g.finish(col, g.math('ADD', g.math('ADD', .13, g.mul(f, .14)), g.mul(burnt, .5), clamp=True), 0, g.add(g.mul(s, .5), g.mul(g.mul(blister, brown), -1.6)), .016, coat=1)


def membrane(g):
    """The pale ribs inside a pepper, flushed orange towards the skin."""
    n, s = g.noise(2.4, 5, .65), g.noise(8, 4, .65, stretch=True)
    col = g.ramp(g.add(g.mul(n, .55), g.mul(s, .45)), (.32, 'c06a34'), (.46, 'e3b27c'), (.6, 'f0d6a8'), (.76, 'f7e8c8'))
    col = g.mix(g.mul(g.cavity(.2), .85), col, srgb('7a2410'))
    g.finish(col, g.math('ADD', .3, g.mul(n, .2)), 0, g.add(s, g.mul(n, .5)), .02, coat=.4)


def seed(g):
    n = g.noise(5, 3)
    col = g.ramp(g.add(g.mul(n, .5), g.mul(g.attr('crust'), .5)), (.25, 'd19a3c'), (.5, 'ecc468'), (.78, 'f8e2a0'))
    g.finish(g.mix(g.mul(g.cavity(.08), .9), col, srgb('7a3a12')), .34, 0, n, .008, coat=.4)


def jerky(g):
    """Dried meat: long dark fibres, oxblood where the light gets in, with a dull sheen of salt and fat."""
    n, s, f = g.noise(1.5, 5, .65), g.noise(13, 6, .75, stretch=True), g.noise(16, 4, .75)
    col = g.ramp(g.add(g.mul(n, .4), g.mul(s, .6)), (.33, '200906'), (.45, '541a10'), (.56, '8a3220'), (.68, 'b85a38'))
    col = g.mix(g.mul(g.step(s, .57, .68), .6), col, srgb('d8a070'))
    col = g.mix(g.mul(g.step(f, .64, .72), .5), col, srgb('0f0605'))
    g.finish(g.mix(g.mul(g.cavity(.16), .85), col, srgb('120504')), g.math('ADD', .34, g.mul(s, .3)), 0, g.add(g.mul(s, 1.6), g.mul(f, .3)), .035, coat=.25)


def oat(g):
    """Pressed grain, baked hard: golden flakes in dark syrup."""
    n, f = g.noise(2., 4), g.noise(14, 4, .7)
    col = g.ramp(g.add(g.mul(g.attr('crust'), .55), g.mul(n, .45)), (.2, '8a5a28'), (.42, 'b98842'), (.6, 'd8b070'), (.82, 'ecd29c'))
    col = g.mix(g.mul(g.step(f, .6, .7), .35), col, srgb('6a3a18'))
    g.finish(g.mix(g.mul(g.cavity(.1), .95), col, srgb('2e1408')), .6, 0, f, .014)


def leather(g):
    """Dried fruit rolled into a skin: dark amber to plum, wrinkled."""
    n, w, f = g.noise(1.8, 5, .65), g.noise(5, 5, .6, 2.2), g.noise(18, 3, .7)
    col = g.ramp(g.add(g.mul(n, .6), g.mul(w, .4)), (.32, '2c0c10'), (.5, '63201a'), (.66, '9a4420'), (.82, 'c47a34'))
    g.finish(g.mix(g.mul(g.cavity(.14), .85), col, srgb('16060a')), g.math('ADD', .3, g.mul(f, .25)), 0, g.mul(w, 2.4), .04, coat=.3)


def foil(g):
    """Crumpled ration foil: flat facets that catch the light one by one."""
    v, n = g.voronoi(4.5, 'SMOOTH_F1'), g.noise(3.2, 6, .7, 1.2)
    col = g.mix(g.step(n, .4, .62), srgb('8c8f92'), srgb('dfe2e2'))
    col = g.mix(g.mul(g.cavity(.14), .75), col, srgb('2a2622'))
    g.finish(g.mix(g.mul(g.step(g.noise(2, 5, .7), .58, .7), .4), col, srgb('6e5a42')), .24, .95, g.add(g.mul(v, 2.), g.mul(n, 1.4)), .06)


def rope(g):
    n, s = g.noise(3, 4), g.noise(18, 4, .7, stretch=True)
    col = g.ramp(g.add(g.mul(n, .5), g.mul(s, .5)), (.32, '6a4a28'), (.5, 'a8814c'), (.7, 'd0b07a'))
    g.finish(g.mix(g.mul(g.cavity(.08), .9), col, srgb('2a1a0c')), .8, 0, s, .02)


def truffle(g):
    """Sliced black truffle: near-black flesh with fine white veins that branch and meet. crust: 1 on the warty rind, where no veins show."""
    n, f = g.noise(1.7, 5, .65), g.noise(12, 5, .7)
    flesh = g.ramp(g.add(g.mul(n, .6), g.mul(f, .4)), (.34, '120c0a'), (.52, '2a1c16'), (.7, '4a3428'))
    wob = g.node('VectorMath', {0: g.coords(), 1: g.node('CombineXYZ', {0: g.mul(g.noise(2.6, 3), .5), 1: g.mul(g.noise(3.1, 3), .5), 2: g.mul(g.noise(2.2, 3), .5)}).outputs[0]}, operation='ADD').outputs[0]

    def veins(scale, w):
        t = g.node('TexVoronoi', {'Vector': wob, 'Scale': scale}, feature='DISTANCE_TO_EDGE')
        return g.step(t.outputs['Distance'], w, w * .3)
    vein = g.math('MAXIMUM', veins(2.3, .05), g.mul(veins(5.2, .055), g.step(g.noise(1.3, 3), .4, .55)))
    vein = g.mul(vein, g.math('SUBTRACT', 1., g.step(g.attr('crust'), .2, .6)))
    col = g.mix(g.mul(vein, .92), flesh, g.ramp(f, (.35, 'b9a488'), (.6, 'e6dac4')))
    col = g.mix(g.mul(g.cavity(.18), .8), col, srgb('060404'))
    g.finish(col, g.math('ADD', .3, g.mul(f, .3)), 0, g.add(g.mul(vein, .5), f), .016, coat=.35)


def rind(g):
    """The warty black skin of a truffle."""
    n, v = g.noise(9, 5, .75), g.voronoi(8, 'SMOOTH_F1')
    col = g.ramp(g.add(g.mul(n, .6), g.mul(v, .5)), (.3, '0a0706'), (.52, '1e1512'), (.74, '3c2c24'))
    col = g.mix(g.mul(g.ridge(.05), .5), col, srgb('6a5444'))
    g.finish(g.mix(g.mul(g.cavity(.12), .8), col, srgb('030202')), g.math('ADD', .42, g.mul(n, .3)), 0, g.add(g.mul(v, -2.2), n), .04)


def gill(g):
    """Mushroom gills: thin pale blades, brown at the root."""
    n, f = g.noise(2.6, 5, .65), g.noise(15, 4, .7)
    col = g.ramp(g.add(g.mul(n, .6), g.mul(f, .4)), (.34, '7c5a3e'), (.5, 'b8946c'), (.66, 'dcc29a'), (.82, 'efe0c0'))
    g.finish(g.mix(g.mul(g.cavity(.24), .95), col, srgb('24140c')), .55, 0, f, .012)


def ivory(g):
    """Tusk: yellowed enamel with long cracks, worn pale towards the light."""
    n, s_, f = g.noise(1.4, 5, .65), g.noise(5, 5, .7, stretch=True), g.noise(14, 4, .7)
    col = g.ramp(g.add(g.mul(n, .6), g.mul(s_, .4)), (.32, '8a6840'), (.46, 'c9ad7c'), (.6, 'e6d6b2'), (.76, 'f2e9d2'))
    col = g.mix(g.mul(g.step(g.voronoi(2.2, 'DISTANCE_TO_EDGE'), .022, .004), .75), col, srgb('4a3018'))
    g.finish(g.mix(g.mul(g.cavity(.2), .85), col, srgb('2c1a0c')), g.math('ADD', .24, g.mul(f, .22)), 0, g.add(s_, g.mul(f, .3)), .012, coat=.5)


def moss(g):
    n, f = g.noise(6, 5, .7), g.noise(26, 4, .8)
    col = g.ramp(g.add(g.mul(n, .5), g.mul(f, .5)), (.34, '1c260a'), (.5, '46591a'), (.66, '7c8f34'), (.8, 'a9b45a'))
    g.finish(g.mix(g.mul(g.cavity(.08), .8), col, srgb('0a0f04')), .85, 0, g.add(f, g.mul(n, .6)), .05)


def zest(g):
    """Lemon rind: glossy yellow, dimpled with oil pores."""
    n, f = g.noise(1.6, 4), g.noise(9, 4, .7)
    pore = g.step(g.voronoi(15), .3, .05)
    col = g.ramp(g.add(g.mul(n, .7), g.mul(f, .3)), (.32, 'c98a05'), (.5, 'f0b80a'), (.7, 'fbd52a'), (.84, 'fde566'))
    col = g.mix(g.mul(pore, .4), col, srgb('b87a08'))
    col = g.mix(g.mul(g.step(g.noise(2.4, 6, .75), .62, .7), .5), col, srgb('8a6a12'))
    g.finish(g.mix(g.mul(g.cavity(.16), .8), col, srgb('4a2c04')), g.math('ADD', .26, g.mul(f, .14)), 0, g.mul(pore, -1.), .02, coat=.7)


def pith(g):
    n, f = g.noise(3, 5, .65), g.noise(18, 4, .75)
    col = g.ramp(g.add(g.mul(n, .6), g.mul(f, .4)), (.34, 'd8c48c'), (.52, 'f0e6c6'), (.72, 'fbf6e6'))
    g.finish(g.mix(g.mul(g.cavity(.14), .75), col, srgb('8a6424')), .62, 0, f, .02)


def pulp(g):
    """Citrus flesh lit from inside: juice sacs that run out from the core. crust: distance from the core, 0 to 1; deep: angle across the wedge."""
    r, a = g.attr('crust'), g.attr('deep')
    n = g.noise(2.2, 3)
    v = g.node('CombineXYZ', {0: g.mul(r, 2.6), 1: g.mul(a, 9.), 2: g.mul(g.attr('pid'), 31.)}).outputs[0]
    e = g.node('TexVoronoi', {'Vector': v, 'Scale': 1.5, 'Randomness': .85}, feature='DISTANCE_TO_EDGE').outputs['Distance']
    sac = g.step(e, .02, .2)
    col = g.ramp(g.add(g.mul(sac, .6), g.mul(n, .5)), (.2, 'c86a00'), (.5, 'f59a06'), (.72, 'ffc21e'), (.95, 'ffe57a'))
    p = g.finish(col, .14, 0, sac, .02, coat=1)
    lit = g.mix(g.step(r, .1, 1.), g.mix(.3, col, srgb('fff2b0')), g.mix(.35, col, srgb('d06a00')))
    g.put(p.inputs['Emission Color'], lit)
    p.inputs['Emission Strength'].default_value = .9


def clay(g):
    """Sun-baked earth: dry, pitted, darker in its cracks."""
    n, f = g.noise(1.8, 6, .7), g.noise(14, 5, .75)
    col = g.tone(g.ramp(g.add(g.mul(n, .65), g.mul(f, .35)), (.32, '6a2c14'), (.48, 'a4522a'), (.62, 'c8783f'), (.78, 'dea066')), .2)
    col = g.mix(g.mul(g.ridge(.06), .4), col, srgb('e8b882'))
    g.finish(g.mix(g.mul(g.cavity(.14), .85), col, srgb('2a0c04')), .82, 0, g.add(n, g.mul(f, .7)), .03)


def soft(g, lo, mid, hi, deep, rough=.3, coat=.5, speck=None, much=.66, bump=.012):
    """Dough, jelly, skin and other smooth food: three tones, darker in its folds. speck: colour of the flecks in it, much: how rare they are."""
    n, f = g.noise(1.5, 4, .6), g.noise(10, 5, .7)
    col = g.ramp(g.add(g.mul(n, .72), g.mul(f, .28)), (.33, lo), (.5, mid), (.68, hi))
    if speck:
        col = g.mix(g.mul(g.step(g.noise(7.5, 3, .6), much, much + .05), .85), col, srgb(speck))
    col = g.mix(g.mul(g.cavity(.24), .85), col, srgb(deep))
    g.finish(col, g.math('ADD', rough, g.mul(f, .2)), 0, g.add(g.mul(f, .6), g.mul(n, .5)), bump, coat=coat)


def marbled(g, lo, mid, hi, fat, deep, w=.1, rough=.24):
    """Meat with fat running through it."""
    n, f = g.noise(1.9, 5, .62), g.noise(11, 5, .7)
    v = g.math('ABSOLUTE', g.math('SUBTRACT', g.noise(1.5, 6, .66, 1.1), .5))
    col = g.ramp(g.add(g.mul(n, .7), g.mul(f, .3)), (.34, lo), (.5, mid), (.68, hi))
    col = g.mix(g.mul(g.step(v, w * .32, w * .05), .85), col, srgb(fat))
    col = g.mix(g.mul(g.cavity(.2), .85), col, srgb(deep))
    g.finish(col, g.math('ADD', rough, g.mul(f, .2)), 0, f, .014, coat=.8)


def crazed(g, lo, hi, line, deep, scale=1.7, rough=.32):
    """An eggshell or a crust with a web of fine cracks."""
    n, f = g.noise(1.7, 5, .62), g.noise(12, 5, .7)
    col = g.ramp(g.add(g.mul(n, .72), g.mul(f, .28)), (.36, lo), (.62, hi))
    col = g.mix(g.mul(g.step(g.voronoi(scale, 'DISTANCE_TO_EDGE'), .05, .012), .88), col, srgb(line))
    col = g.mix(g.mul(g.cavity(.2), .8), col, srgb(deep))
    g.finish(col, g.math('ADD', rough, g.mul(f, .22)), 0, f, .012, coat=.4)


def lacquer(g):
    """Koi: white enamel with big patches of vermilion and a few of black, chipped along their edges."""
    n, f = g.noise(.62, 3, .5), g.noise(9, 5, .7)
    a = g.add(n, g.mul(g.math('SUBTRACT', g.noise(2.6, 4, .6), .5), .16))
    b = g.add(g.node('TexNoise', {'Vector': g.node('VectorMath', {0: g.coords(), 1: (7.3, 2.9, 5.1)}, operation='ADD').outputs[0], 'Scale': .7, 'Detail': 3}).outputs[0], g.mul(g.math('SUBTRACT', f, .5), .05))
    col = g.mix(g.step(a, .53, .545), srgb('e6e0d2'), srgb('c42412'))
    col = g.mix(g.step(b, .63, .64), col, srgb('141314'))
    worn = g.step(g.add(g.mul(g.ridge(.045), .95), g.mul(g.math('SUBTRACT', g.noise(6.5, 7, .76), .5), 1.7)), .82, .87)
    col = g.mix(worn, col, srgb('4a4038'))
    col = g.mix(g.mul(g.cavity(.22), .75), col, srgb('1c1410'))
    g.finish(col, g.math('ADD', .24, g.mul(f, .2)), g.mul(worn, .7), g.math('SUBTRACT', g.mul(f, .1), worn), .006, coat=.4)


def ginger(g):
    """Pickled ginger: thin, wet and pink, with long pale fibres. crust: 0 at the root and 1 at the hem."""
    t, s, f = g.attr('crust'), g.noise(7, 5, .65, stretch=True), g.noise(5, 5, .7)
    col = g.ramp(g.add(t, g.mul(g.math('SUBTRACT', s, .5), .7)), (.05, 'c4553c'), (.4, 'e88a70'), (.75, 'f6b49a'), (1.05, 'fbd9c4'))
    col = g.mix(g.mul(g.step(s, .56, .68), .5), col, srgb('ffe6d6'))
    g.finish(g.mix(g.mul(g.cavity(.12), .6), col, srgb('7a2418')), g.math('ADD', .2, g.mul(f, .16)), 0, s, .02, coat=.9)


def wicker(g):
    """Bamboo strips, honey-coloured and dark between the weave."""
    n, s = g.noise(2.2, 4, .6), g.noise(12, 5, .7, stretch=True)
    col = g.tone(g.ramp(g.add(g.mul(n, .5), g.mul(s, .5)), (.34, '7a4a20'), (.5, 'b07a3c'), (.66, 'd6a864')), .3)
    g.finish(g.mix(g.mul(g.cavity(.12), .92), col, srgb('2a1408')), .5, 0, s, .016)


def glow(g, lo, hi, k, edge='8a2f00', soft=(.42, .62)):
    n = g.noise(3.4, 5, .65, 1.4)
    rim = g.node('LayerWeight', {'Blend': .35}).outputs['Facing']
    col = g.mix(g.step(n, *soft), srgb(lo), srgb(hi))
    col = g.mix(g.step(rim, .15, .8), col, g.mix(.8, col, srgb(edge)))
    p = g.finish(srgb(lo), .12)
    g.put(p.inputs['Emission Color'], col)
    p.inputs['Emission Strength'].default_value = k
    p.inputs['Coat Weight'].default_value = 1


def flame(g):
    """A tongue of fire: pale at its root and deep red at its tip, `crust` being how far along it is."""
    k = g.add(g.attr('crust'), g.mul(g.math('SUBTRACT', g.noise(2.6, 3, .5), .5), .22))
    col = g.ramp(k, (.0, 'ffcf5a'), (.24, 'ff9a1e'), (.52, 'ff5a08'), (.86, 'd81e02'))
    p = g.finish(srgb('200400'), .5)
    g.put(p.inputs['Emission Color'], col)
    p.inputs['Emission Strength'].default_value = 2.4


CREAM, TEAL = 'dcbd90', '4c6a60'
DEF = {
    # colours sampled from the original Bulwark art: cream over rust, flaking teal, ochre brackets, brown gunmetal
    'cream': lambda g: painted(g, CREAM, '2a1710', .55, .95, '8a5c34', .05, '1c0f09', .3, rust='c4480a', pits=.612),
    'patch': lambda g: painted(g, CREAM, '2a1710', .55, .95, '7d5836', .05, '1c0f09', .3, rust='c4480a', coat=TEAL, pits=.63),
    'teal': lambda g: painted(g, TEAL, '2a1710', .55, 1.0, '4d5a50', .05, '170f0b', .3, rust='c4480a', pits=.63),
    'ochre': lambda g: painted(g, '7c4b22', '1d110b', .5, 1.08, '4a2812', .05, '180d07', .5, rust='8f3a14', pits=.655),
    'red': lambda g: painted(g, '8c2a1e', '1f0f0b', .5, 1.0, '4a1710', .05, '180b08', .4, rust='c4480a', pits=.64),
    'dark': lambda g: painted(g, '3d342f', '8d7a69', .42, .74, '2c1c14', .045, '0d0806', .9, .8, rust='6b3014', pits=.67),
    'frame': lambda g: metal(g, '2b2420', .46),
    'gun': lambda g: metal(g, '5d5149', .4),
    'steel': lambda g: metal(g, '9a9a9c', .3),
    'chrome': lambda g: metal(g, 'd4d4d6', .12, grime=.5),
    'copper': lambda g: metal(g, 'b0652c', .34),
    'rubber': lambda g: plain(g, '1c1715', .62),
    'blood': lambda g: plain(g, '7c1a14', .42),
    'gap': lambda g: plain(g, '0b0a0a', .8),
    'hazard': hazard,
    'bread': bread,
    'butter': lambda g: glow(g, 'ec7000', 'ffb52a', 1.9),
    'lamp': lambda g: glow(g, 'ff7d00', 'ffb02e', 3.2),
    # sampled from the original Nightwing art: rusting grey steel, orange cables, magenta tendons, wings from violet to peach
    'plate': lambda g: painted(g, '857d7c', 'b9b0aa', .38, .48, '4a3830', .04, '120c0c', .88, rust='a85c1e', pits=.672),
    'plum': lambda g: painted(g, '4c3568', 'a89ca6', .32, .56, '241729', .035, '0b070d', .88, rust='8a5020', pits=.69),
    'wine': lambda g: painted(g, '857d7c', 'b9b0aa', .38, .48, '4a3830', .04, '120c0c', .88, rust='a85c1e', coat='4c3568', pits=.675),
    'blade': lambda g: painted(g, 'a69c97', 'efe6df', .26, .5, '6a5048', .05, '1c1214', .92, .75, rust='a05a24', pits=.685),
    'cable': lambda g: painted(g, 'a8420c', '5a2208', .32, .4, '4a1c08', .03, '180802', .1, .8),
    'juice': lambda g: glow(g, 'c00c30', 'ff3a60', 1.5, '4a0014'),
    # sampled from the original Tidewalker art: sandy steel under rust, teal patina, cyan coolant, coral flesh, olive kelp, red lamps
    'shell': lambda g: painted(g, 'bfb3a3', '5a3a26', .42, .84, '8a6748', .045, '1c130d', .6, rust='9a4a1c', pits=.638),
    'worn': lambda g: painted(g, 'bfb3a3', '5a3a26', .42, .9, '8a6748', .045, '1c130d', .6, rust='9a4a1c', coat='4d807b', pits=.648),
    'tide': lambda g: painted(g, '38635e', '6a5442', .4, .86, '2c3a34', .045, '0f110d', .6, rust='8f4319', pits=.65),
    'coolant': lambda g: glow(g, '08b4b6', '7ff6ee', 1.5, '00343c'),
    'roe': lambda g: glow(g, 'c42a02', 'f8640e', 1.15, '6a0f00'),
    'siren': lambda g: glow(g, 'ff0e02', 'ff2a10', 2.6, '7a0500'),
    'pink': lambda g: painted(g, 'c0596a', '5a1c26', .3, .4, '5c1a26', .03, '1a0508', .1, .8),
    'spore': lambda g: glow(g, '5c9a06', 'd2f04a', 1.6, '1c3200'),
    'salmon': salmon, 'rice': rice, 'nori': nori, 'ice': ice, 'bone': bone, 'cap': cap, 'nut': nut,
    'pea': lambda g: green(g, '4d7a22', '79a838', 'a9cc5c', .24), 'pod': lambda g: green(g, '2f5220', '4c7a2c', '7fa24a', .34),
    # Emberline: soot black over burnt steel, chili red, stem green
    'soot': lambda g: painted(g, '2b2826', '8a7d72', .4, .52, '3c2a20', .045, '080605', .9, .8, rust='6a2c10', pits=.695),
    'ember': lambda g: painted(g, '6a150f', '8a7466', .42, .62, '3a0f0a', .045, '100505', .6, rust='8a340e', pits=.675),
    'scorch': lambda g: painted(g, '6a150f', '8a7466', .42, .84, '3a0f0a', .045, '100505', .6, rust='8a340e', coat='2b2826', pits=.67),
    'heat': lambda g: glow(g, 'ff4a00', 'ff9a28', 4.2, 'b02000', (.3, .85)), 'flame': flame,
    'chilioil': lambda g: glow(g, 'ff2e00', 'ff7a18', 2.4, '8a0a00'),
    # Longhaul: olive drab and sand over bare steel, foil, signal orange
    'olive': lambda g: painted(g, '4d5230', '3a332a', .5, .9, '43402a', .05, '12110b', .6, rust='8f4a1c', pits=.645),
    'sand': lambda g: painted(g, 'a8946c', '4a3626', .52, .86, '7c6242', .05, '1a130c', .5, rust='a0521c', pits=.635),
    'salvage': lambda g: painted(g, 'a8946c', '4a3626', .52, .86, '7c6242', .05, '1a130c', .5, rust='a0521c', coat='4d5230', pits=.645),
    'signal': lambda g: painted(g, 'd0560e', '2a1a12', .42, .85, '6a2c0a', .045, '160a05', .5, rust='8a3410', pits=.65),
    'beam': lambda g: glow(g, 'd8e6ff', 'ffffff', 3.4, '6a84a8'),
    # Rootbreaker: black iron and umber, ivory tusks, acid green
    'iron': lambda g: painted(g, '262423', '7a6a5a', .5, .66, '3c2c20', .05, '080605', .85, .8, rust='6a3414', pits=.675),
    'umber': lambda g: painted(g, '3f342a', '85735e', .5, .72, '2e2118', .05, '0e0906', .75, .7, rust='7c4018', pits=.67),
    # Livewire: lemon and white enamel over navy frames
    'lemon': lambda g: painted(g, 'e8b40c', '4a4238', .3, .8, '9a6a14', .04, '1c1408', .6, rust='9a5a1c', pits=.7),
    'enamel': lambda g: painted(g, 'd8d6cc', '5a5450', .3, .78, '8a7c60', .04, '1a1814', .6, rust='9a5a24', pits=.68),
    'chipped': lambda g: painted(g, 'd8d6cc', '5a5450', .3, .8, '8a7c60', .04, '1a1814', .6, rust='9a5a24', coat='e8b40c', pits=.68),
    'navy': lambda g: painted(g, '1c2740', '7c8494', .36, .66, '181c28', .045, '05070c', .85, .8, rust='6a3c1c', pits=.67),
    'volt': lambda g: glow(g, '3c8cff', 'c4e4ff', 3.0, '0a2a9a'),
    'chili': chili, 'membrane': membrane, 'seed': seed, 'jerky': jerky, 'oat': oat, 'leather': leather, 'foil': foil, 'rope': rope,
    'truffle': truffle, 'rind': rind, 'gill': gill, 'moss': moss, 'ivory': ivory, 'zest': zest, 'pith': pith, 'pulp': pulp,
    'clay': clay,
    # food that only drones are made of
    'dough': lambda g: soft(g, 'c4a880', 'dcc8a4', 'ecdcc0', '6e4e30', .42, .18), 'doughred': lambda g: marbled(g, '6a100e', '96231c', 'b8463a', '3a0608', '2a0304', .07),
    'mochi': lambda g: soft(g, 'd68f94', 'eab0b2', 'f6cfcd', '8a4248', .5, .1), 'cheese': lambda g: soft(g, 'b87018', 'd89a30', 'ecbe5c', '7a3c06', .3, .6),
    'beet': lambda g: soft(g, '3c0a2c', '66184c', '8c2c68', '1c0414', .24, .8), 'doughchili': lambda g: soft(g, 'b85e1c', 'd8822e', 'eca658', '6a2a0a', .38, .3, 'a81808', .6),
    'doughgreen': lambda g: soft(g, '365e16', '588622', '80aa3c', '1c3408', .34, .4), 'potato': lambda g: soft(g, '94683a', 'be9254', 'd8b47c', '4a2c12', .55, .1, '5a3818', .62, .03),
    'sourdough': lambda g: soft(g, 'c8b490', 'e2d2b2', 'f2e8d0', '7c6440', .24, .8, None, 0, .03), 'popcorn': lambda g: soft(g, 'e6cc84', 'f4e8c4', 'fcf8ea', 'a86a18', .5, .1, 'e0a838', .64, .03),
    'brain': lambda g: soft(g, 'b05a56', 'd4847a', 'eaaa9c', '6a1c1e', .2, 1.), 'leech': lambda g: soft(g, '3c0606', '6a0e0e', '96201a', '180202', .12, 1.),
    'squid': lambda g: soft(g, '3e2060', '66388e', '9060b4', '1a0a2c', .18, 1.), 'jelly': lambda g: soft(g, '1e5a08', '3c8c10', '6cb828', '0c2c04', .08, 1.),
    'berryskin': lambda g: soft(g, '2c1c50', '4e3480', '7a58a8', '140a28', .3, .6, 'c8c4e0', .6), 'mercury': lambda g: soft(g, '6c80a4', '94a8c4', 'c4d2e2', '2c3a58', .06, 1.),
    'crab': lambda g: soft(g, '8a1a10', 'b83420', 'd85c3c', '3a0806', .3, .7, 'e8a080', .64, .03), 'pine': lambda g: soft(g, '9a5a14', 'c88a24', 'e4b448', '4a2408', .45, .3, '6a3a10', .62, .04),
    'wart': lambda g: soft(g, '2e3018', '4c4c28', '6e6a3c', '141408', .5, .3, '8a8450', .62, .06), 'roast': lambda g: soft(g, '6a2a0c', 'a04c18', 'c87a30', '2a0c04', .16, 1., '3c1406', .64, .02),
    'rye': lambda g: crazed(g, '341a0c', '6e4020', '120804', '0c0502', 1.1, .7), 'pretzel': lambda g: soft(g, '4a1c08', '83380f', 'b0601e', '200a04', .18, .9),
    'hide': lambda g: soft(g, '2a1009', '54230f', '7e3d1f', '140703', .34, .35, bump=.02),
    'brioche': lambda g: soft(g, '8a4210', 'b8661c', 'dc9a4a', '4a1f06', .3, .5), 'ham': lambda g: marbled(g, 'a8403c', 'd0706a', 'e89c92', 'f8dcd0', '4a1212', .12),
    'salted': lambda g: marbled(g, 'c4b4a4', 'e0d4c6', 'f2ebe2', 'f8a890', '6a5044', .07), 'century': lambda g: soft(g, '0e0a06', '24160a', '4a2c0e', '040302', .06, 1.),
    'teaegg': lambda g: crazed(g, 'a4672e', 'dca868', '3c1a08', '4a200a', 1.6), 'pear': lambda g: soft(g, '64801c', '94aa34', 'c0c868', '2c3a08', .26, .6, '4c5c14', .64),
    'charcoal': lambda g: crazed(g, '0c0a09', '262120', '4a4440', '040303', 2.2, .7), 'fat': lambda g: marbled(g, 'd8b488', 'eccfa6', 'f8e6cc', 'e09880', '8a5230', .06),
    'eggpink': lambda g: soft(g, 'cc8284', 'e4a4a2', 'f2c4be', '7a3438', .45, .2, 'b0484c', .67), 'eggspeck': lambda g: soft(g, 'cdd0cc', 'e4e6e2', 'f4f5f2', '7c8c8c', .42, .2, '1c5c58', .6),
    'lacquer': lacquer, 'ginger': ginger, 'wicker': wicker, 'glaze': lambda g: metal(g, 'c8923a', .26),
    # paint for their blades and shells
    'scarlet': lambda g: painted(g, 'a81c12', '6a4a3c', .34, .7, '4a100a', .04, '180504', .6, rust='7a2c10', pits=.69), 'amber': lambda g: painted(g, 'd4840f', '6a4a2c', .36, .7, '7a440c', .04, '1c0d04', .6, rust='8a4210', pits=.69),
    'acid': lambda g: painted(g, '6f9c1c', '4a4a30', .34, .7, '34500e', .04, '0c1404', .6, rust='6a5010', pits=.69), 'slate': lambda g: painted(g, '37506e', '7c8494', .36, .7, '22303f', .04, '080c14', .7, rust='6a3c1c', pits=.68),
    'coral': lambda g: painted(g, 'cc6a48', '6a4a3c', .4, .7, '7a3420', .04, '1c0a06', .6, rust='8a4210', pits=.69), 'jade': lambda g: painted(g, '1c7a68', '6a7a70', .3, .64, '0f4238', .04, '041410', .7, rust='6a4a1c', pits=.69),
    'violet': lambda g: painted(g, '5a2c86', '8a7c9c', .32, .6, '2c1444', .04, '0c0514', .8, rust='6a3c1c', pits=.69), 'gilt': lambda g: painted(g, 'c08a24', 'e4c47c', .26, .5, '6a440c', .04, '1c1004', .7, .9, rust='7a4a10', pits=.7),
    'stem': lambda g: green(g, '1e3a0c', '40691a', '7d9c3c', .42),
    'berry': berry, 'blue': blueberry, 'vine': vine, 'thorn': thorn, 'leaf': leaf, 'tendon': tendon, 'skin': skin,
}
GLOW = ('butter', 'lamp', 'juice', 'coolant', 'roe', 'siren', 'spore', 'heat', 'flame', 'chilioil', 'beam', 'volt')
FOOD = ('bread', 'berry', 'blue', 'vine', 'thorn', 'leaf', 'tendon', 'skin', 'salmon', 'rice', 'nori', 'ice', 'bone', 'cap', 'nut', 'pea', 'pod',
        'chili', 'membrane', 'seed', 'stem', 'jerky', 'oat', 'leather', 'foil', 'rope', 'truffle', 'rind', 'gill', 'moss', 'ivory', 'zest', 'pith', 'pulp', 'clay',
        'hide', 'dough', 'doughred', 'mochi', 'cheese', 'beet', 'doughchili', 'doughgreen', 'potato', 'sourdough', 'popcorn', 'brain', 'leech', 'squid', 'jelly', 'berryskin', 'mercury', 'crab', 'pine', 'wart', 'roast', 'rye', 'pretzel', 'brioche', 'ham', 'salted', 'century', 'teaegg', 'pear', 'charcoal', 'fat', 'eggpink', 'eggspeck', 'ginger', 'wicker')  # share one atlas


def get(name):
    if name not in bpy.data.materials:
        m = bpy.data.materials.new(name)
        DEF[name](Graph(m))
    return bpy.data.materials[name]
