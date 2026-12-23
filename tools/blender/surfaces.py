"""Procedural surfaces for the modelling kit. Every material is built from nodes, so models stay editable
and need no image files. Patterns live in object space: 1.0 == one bench cell.

Each entry in MATS is  name: (family, colour, options).
"""
import bpy

MATS = {
    # bare metal
    'steel':  ('metal', '8d9fa0', dict(rough=.32)),        'dark':   ('metal', '41575d', dict(rough=.45, wear='8fa3a4')),
    'gun':    ('metal', '607a7f', dict(rough=.38)),        'chrome': ('metal', 'd3dcd6', dict(rough=.16, grime=.35)),
    'brass':  ('metal', 'd08c2f', dict(rough=.26, wear='ffdf8a', dirt='4a2a12')),
    'copper': ('metal', 'b8602f', dict(rough=.3, wear='ffb487', dirt='2f5f55')),
    'rust':   ('rust', '8a4a29', {}),
    # painted metal: colour, then what shows through the chips
    'teal':   ('paint', '4c8a84', {}),   'tealD': ('paint', '2c5c5d', {}),  'cream': ('paint', 'e4d9b8', dict(chip='8a4a29')),
    'red':    ('paint', 'bd382b', {}),   'redD':  ('paint', '701f1d', {}),  'amber': ('paint', 'f0ab3f', dict(chip='4b5a5c')),
    'white':  ('enamel', 'f4efdc', {}),  'navy':  ('paint', '2f4f90', {}),  'black': ('rubber', '141c1c', dict(rough=.5)),
    'ink':    ('rubber', '18262a', dict(rough=.45)),
    # bone, wood, hide
    'bone':   ('bone', 'dccda4', {}),    'boneD': ('bone', 'a08c66', {}),
    'wood':   ('wood', '96602f', {}),    'woodD': ('wood', '5f3a20', {}),
    'leather': ('leather', '80492a', {}), 'suede': ('leather', 'bd8148', dict(crease='7a4a26')), 'leatherD': ('leather', '50301f', {}),
    'cloth':  ('cloth', '948460', {}),   'olive': ('cloth', '71703f', {}),  'oliveD': ('cloth', '484a2a', {}),
    'feltT':  ('cloth', '2a5a56', {}),   'feltR': ('cloth', '6e2420', {}),   'feltN': ('cloth', '2a3f70', {}),   'feltD': ('cloth', '33444a', {}),
    'rubber': ('rubber', '2a3335', {}),
    # the Hare's field kit
    'drab':   ('paint', '66744a', dict(chip='b98a5a')), 'sand': ('paint', 'c8ae7c', dict(chip='6a5236')), 'foil': ('metal', 'd9ddd8', dict(rough=.2, grime=.45)),
    'mercury': ('metal', 'c4d4e2', dict(rough=.07, grime=.25, wear='ffffff')), 'jerky': ('meat', '7a2a1a', {}), 'straw': ('cloth', 'd8b970', {}), 'twine': ('cloth', 'e9d9b2', {}), 'twineR': ('cloth', 'b8382a', {}),
    'gold': ('metal', 'f2b63c', dict(rough=.22, grime=.35, wear='fff0b0', dirt='6a3a10')), 'silver': ('gloss', '5f86b4', dict(sss=.12, rough=.05, speck=0, core='a9cbe8')),
    'liningN': ('cloth', '262f40', {}), 'liningR': ('cloth', '472a28', {}), 'liningT': ('cloth', '25413e', {}), 'liningO': ('cloth', '3b3c25', {}), 'felt': ('gloss', '9a6630', dict(sss=.05, rough=.92, speck=.35)), 'feltDk': ('gloss', '5c3a1c', dict(sss=0, rough=.95, speck=.2)),
    'batter': ('crust', 'dd922f', {}), 'onion': ('gloss', 'f3e6c0', dict(sss=.5, rough=.25, speck=.05)), 'kale': ('leaf', '3c7a34', {}), 'kaleL': ('leaf', '86b84c', {}), 'rib': ('gloss', 'dcebb4', dict(sss=.4, rough=.35, speck=.05)),
    # what the Boar digs up
    'truffle': ('crust', '3a2c27', {}), 'marble': ('gloss', '4a3a36', dict(sss=.15, rough=.45, speck=.5)), 'vein': ('gloss', 'e9dcc4', dict(sss=.3, rough=.5, speck=0)), 'soil': ('moss', '4c3526', {}),
    'root': ('wood', 'a67a50', {}), 'iron': ('metal', '5b4a42', dict(rough=.5, wear='a58a74', dirt='7a3a1a')), 'ironD': ('metal', '3b3130', dict(rough=.55, wear='7c6a60', dirt='6a3216')),
    'cap': ('gloss', '9a3a2c', dict(sss=.25, rough=.22, speck=.1)), 'capB': ('gloss', '8a5a34', dict(sss=.25, rough=.4, speck=.3)), 'gill': ('gloss', 'f0dcb8', dict(sss=.4, rough=.6, speck=0)), 'capP': ('gloss', '6f7a3a', dict(sss=.3, rough=.3, speck=.3)),
    'toad': ('leather', '6f6a3c', dict(crease='3a3a22', worn='a8a05c')), 'toadL': ('leather', 'd9cd94', dict(crease='a08c58', worn='f0e8ba')), 'scale': ('leather', '40303a', dict(crease='1e161c', worn='8a6a6e')), 'scaleL': ('leather', 'c8a878', dict(crease='8a6a48', worn='ecd8ac')),
    'risotto': ('rice', '3a3444', {}), 'ferment': ('gloss', '6d8a2c', dict(sss=.35, rough=.05, speck=.3, core='c6e24a')), 'hex': ('gloss', '7a3fb0', dict(sss=.4, rough=.05, speck=.2, core='d08cff')),
    # the Eel's kitchen battery
    'zest': ('gloss', 'f0a800', dict(sss=.2, rough=.3, speck=.3)), 'pith': ('gloss', 'fbf2d2', dict(sss=.4, rough=.6, speck=0)), 'pulp': ('gloss', 'ffae00', dict(sss=.3, rough=.05, speck=.15, core='ffc800')), 'limeZ': ('gloss', '5f9e2c', dict(sss=.25, rough=.3, speck=.35)),
    'citrine': ('gloss', 'ff8a00', dict(sss=.3, rough=.03, speck=0, core='ffb400')), 'gVolt': ('glow', 'ffc400', dict(hot='ffe636')), 'porc': ('enamel', 'eef1ea', {}), 'navyE': ('paint', '223a66', dict(chip='8fa3b8')), 'lemonE': ('paint', 'f0bd1a', dict(chip='4b5a5c')),
    'spud': ('leather', 'bd8d4c', dict(crease='7a5226', worn='dcb877')), 'potato': ('gloss', 'f4dfa0', dict(sss=.45, rough=.45, speck=.15)), 'crisp': ('gloss', 'eda21c', dict(sss=.25, rough=.35, speck=.35)), 'crispD': ('gloss', 'c4701a', dict(sss=.2, rough=.4, speck=.4)),
    'cubeB': ('crust', '7c3a1e', {}), 'cubeF': ('crust', 'd8c094', {}), 'cubeG': ('crust', 'f0b42e', {}), 'cubeV': ('crust', '7f9a38', {}),
    # food
    'cookie': ('crust', 'd79a4e', {}),   'clay': ('bone', 'b9683c', {}), 'smoke': ('gloss', '6f6a68', dict(sss=.5, rough=.85, speck=0)),
    'roast': ('gloss', 'b85a1c', dict(sss=.3, rough=.12, speck=.3, core='f2a23c')),
    'crust':  ('crust', '8f5226', {}),   'crustD': ('crust', '5c3119', {}), 'bread': ('bread', 'e2ab5c', {}), 'crumb': ('bread', 'f5d692', {}),
    'skinG':  ('leather', '78a94a', dict(crease='3a6a2e', worn='b9d878')), 'skinGL': ('leather', 'b3cd6e', dict(crease='78994a', worn='dcebA0')),
    'eelS':   ('leather', '3a5288', dict(crease='1a2746', worn='86a4dc')), 'eelY':   ('leather', 'f2bd2a', dict(crease='b0761a', worn='ffe68a')),
    'skinO':  ('leather', 'e8862c', dict(crease='a8481a', worn='ffc468')), 'skinOL': ('leather', 'f7d28e', dict(crease='d08a4a', worn='fff0c4')),
    'furBrown': ('fur', '9a6232', dict(root='54301a')), 'furAsh': ('fur', 'a59a8a', dict(root='5c5450')), 'furCream': ('fur', 'f0e2c4', dict(root='b79c78')),
    'forkY': ('glow', 'f2a013', dict(hot='ffc93a')), 'spoonC': ('glow', '1fa9bd', dict(hot='6fe6f0')), 'spoonD': ('gloss', '17707e', dict(sss=.1, rough=.3, speck=0)),  # the marks of linked slots
    'furBoar': ('fur', '6e5140', dict(root='2c1c14')), 'furBoarL': ('fur', 'a8876a', dict(root='5c4230')), 'furWhite': ('fur', 'f6f1e2', dict(root='b4b3aa')), 'furPlum': ('fur', '6b4a8c', dict(root='352148')), 'furBerry': ('fur', '4d5bb4', dict(root='272c66')), 'furRice': ('fur', 'ece7da', dict(root='a9a597')),
    'pCream': ('paper', 'efe3c2', {}), 'pAmber': ('paper', 'f2ab38', {}), 'pRed': ('paper', 'c23a2c', {}), 'pRedD': ('paper', '7a2320', {}), 'pButter': ('paper', 'ffd76a', {}),
    'dough':  ('gloss', 'f3e2c4', dict(sss=.35, rough=.38, speck=0)),
    'mochi':  ('gloss', 'f2c3c8', dict(sss=.4, rough=.55, speck=0)), 'snow': ('gloss', 'e8f3f6', dict(sss=.3, rough=.6, speck=0)),
    'butter': ('gloss', 'ffdc72', dict(sss=.35, rough=.3, speck=0)), 'cheese': ('gloss', 'f4b03a', dict(sss=.25, rough=.42, speck=.15)),
    'flesh':  ('flesh', 'd66d66', {}),   'fleshD': ('flesh', '9c3b3c', {}), 'fleshL': ('flesh', 'f2a290', dict(vein=.5)),
    'meat':   ('meat', 'a62f28', {}),    'fat':   ('flesh', 'f4d2ba', dict(vein=.25)),
    'leaf':   ('leaf', '5c923c', {}),    'leafD': ('leaf', '32602f', {}),   'lime': ('gloss', 'a5cf50', dict(sss=.25, speck=.3)),
    'moss':   ('moss', '78a955', {}),    'nori':  ('nori', '24402c', {}),   'rice': ('rice', 'f3eedd', {}),
    'salmon': ('salmon', 'f0764a', {}),  'roe':   ('gloss', 'f2602a', dict(sss=.6, rough=.08, speck=0, core='ffb35a')),
    'berry':  ('gloss', '454c9e', dict(sss=.2, rough=.3, speck=.35, bloom='8f9ad6')), 'berryL': ('gloss', '7d89d4', dict(sss=.2, bloom='c3cbf0')),
    'plum':   ('gloss', '7a569f', dict(sss=.15, rough=.34, speck=.3, bloom='b49bd0')), 'plumD': ('leather', '4e3464', dict(crease='2b1c3a', worn='9a78b8')),
    'jam':    ('gloss', 'a5162c', dict(sss=.3, rough=.07, speck=.2, core='e0303c')), 'pepper': ('gloss', 'db3d28', dict(sss=.3, rough=.1, speck=0)),
    'peach':  ('gloss', 'f6a044', dict(sss=.45, rough=.2, speck=.25, core='ffd07a')),
    # clear
    'gelatine': ('glass', '3f9a3a', dict(tint=(.50, .92, .42), rim=.95)),
    'glass':  ('glass', 'a9dedb', {}),   'glassD': ('gloss', '2f5a5e', dict(sss=0, rough=.12, speck=0)),   'ice':   ('ice', 'b4ecf0', {}),
    # lights
    'gCyan':  ('glow', '4fd2e4', dict(hot='e6ffff')), 'gAmber': ('glow', 'ffa92e', dict(hot='fff3b0')), 'gRed':   ('glow', 'ff4b2b', dict(hot='ffc06a')),
    'gFlame': ('glow', 'ff8410', dict(hot='ffb838')), 'gEmber': ('glow', 'ee2c06', dict(hot='ff7418')), 'gHeart': ('glow', 'ffc040', dict(hot='ffe68c')),  # fire that stays orange in a brightened picture
    'gGreen': ('glow', '93ec48', dict(hot='f2ffb8')), 'gViolet': ('glow', 'ad76f0', dict(hot='f1ddff')), 'gWhite': ('glow', 'fff1c4', dict(hot='ffffff')),
    # liquids
    'soup':   ('gloss', 'd9862a', dict(sss=.2, rough=.05, speck=.5, core='ffc65a')), 'oil': ('gloss', '3a2a18', dict(sss=0, rough=.04, speck=0)),
    'brine':  ('gloss', 'cfe07a', dict(sss=.3, rough=.05, speck=.2)), 'syrup': ('gloss', 'e8891f', dict(sss=.5, rough=.04, speck=.1, core='ffd05a')),
}


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c), 1.0)


def scaled(c, k):
    return (*(min(1, v * k) for v in c[:3]), 1.0)


class Graph:
    """Small wrapper that makes node trees read like expressions."""

    def __init__(self, m):
        m.use_nodes = True
        self.t = m.node_tree
        self.t.nodes.clear()
        self.memo = {}

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        elif v is not None:
            sock.default_value = v

    def node(self, kind, inputs=None, **props):
        n = self.t.nodes.new('ShaderNode' + kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            self.put(n.inputs[k], v)
        return n

    def math(self, op, a, b=None, clamp=False):
        n = self.node('Math', {0: a}, operation=op, use_clamp=clamp)
        if b is not None:
            self.put(n.inputs[1], b)
        return n.outputs[0]

    def mul(self, *a):
        out = a[0]
        for v in a[1:]:
            out = self.math('MULTIPLY', out, v)
        return out

    def step(self, x, lo, hi):
        """Smooth 0..1 ramp; lo > hi inverts."""
        a, b, c, d = (lo, hi, 0, 1) if lo < hi else (hi, lo, 1, 0)
        return self.node('MapRange', {0: x, 1: a, 2: b, 3: c, 4: d}, interpolation_type='SMOOTHSTEP').outputs[0]

    def mix(self, f, a, b, mode='MIX'):
        n = self.t.nodes.new('ShaderNodeMix')
        n.data_type, n.blend_type = 'RGBA', mode
        self.put(n.inputs[0], f)
        self.put(n.inputs[6], a)
        self.put(n.inputs[7], b)
        return n.outputs[2]

    def coords(self, stretch=False):
        """Object space, shifted per object so repeated parts differ. stretch: compressed along the part's long axis."""
        key = 'co%d' % stretch
        if key not in self.memo:
            co = self.node('TexCoord').outputs['Object']
            if stretch:
                at = self.node('Attribute', attribute_type='OBJECT', attribute_name='stretch')
                co = self.node('VectorMath', {0: co, 1: at.outputs['Vector']}, operation='MULTIPLY').outputs[0]
            r = self.node('ObjectInfo').outputs['Random']
            self.memo[key] = self.node('VectorMath', {0: co, 1: self.node('CombineXYZ', {0: self.mul(r, 37.), 1: self.mul(r, 91.), 2: self.mul(r, 53.)}).outputs[0]},
                                       operation='ADD').outputs[0]
        return self.memo[key]

    def noise(self, scale, detail=3, rough=.55, warp=0, stretch=False):
        return self.node('TexNoise', {'Vector': self.coords(stretch), 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': warp}).outputs[0]

    def voronoi(self, scale, feature='F1', stretch=False, jitter=1.):
        n = self.node('TexVoronoi', feature=feature)
        self.put(n.inputs['Vector'], self.coords(stretch))
        self.put(n.inputs['Scale'], scale)
        self.put(n.inputs['Randomness'], jitter)
        return n.outputs['Distance']

    def cavity(self, dist=.16):
        """1 deep in creases, 0 in the open."""
        if 'cav' not in self.memo:
            self.memo['cav'] = self.step(self.node('AmbientOcclusion', {'Distance': dist}, samples=8).outputs['AO'], .95, .3)
        return self.memo['cav']

    def edge(self, r=.05):
        """1 along exposed outer edges."""
        if 'edge' not in self.memo:
            bev = self.node('Bevel', {'Radius': r}, samples=8).outputs[0]
            nrm = self.node('NewGeometry').outputs['Normal']
            d = self.node('VectorMath', {0: bev, 1: nrm}, operation='DOT_PRODUCT').outputs['Value']
            self.memo['edge'] = self.mul(self.step(d, .995, .90), self.math('SUBTRACT', 1., self.cavity()))
        return self.memo['edge']

    def finish(self, color, rough=.5, metal=0, bump=None, depth=.02, sss=0, coat=0, emit=None, coat_rough=.08, sss_color=None):
        p = self.node('BsdfPrincipled', {'Base Color': color, 'Roughness': rough, 'Metallic': metal, 'Coat Weight': coat, 'Coat Roughness': coat_rough})
        if sss:
            self.put(p.inputs['Subsurface Weight'], sss)
            self.put(p.inputs['Subsurface Radius'], (.12, .05, .03))
            self.put(p.inputs['Subsurface Scale'], .6)
        if bump is not None:
            self.put(p.inputs['Normal'], self.node('Bump', {'Height': bump, 'Distance': depth, 'Strength': 1.}).outputs[0])
        self.out(p.outputs[0])
        return p

    def out(self, shader):
        self.put(self.node('OutputMaterial').inputs[0], shader)


# --------------------------------------------------------------------------
def metal(g, c, rough=.35, wear=None, dirt='1d1a17', grime=.75):
    blotch = g.noise(2.2, 4, .6)
    brush = g.noise(26, 2, .6, stretch=True)
    scratch = g.step(g.noise(13, 1, .4, warp=.6, stretch=True), .70, .76)
    col = g.mix(g.step(blotch, .35, .7), scaled(c, .78), scaled(c, 1.12))
    col = g.mix(g.mul(brush, .35), col, scaled(c, .62))
    col = g.mix(g.mul(scratch, .7), col, scaled(c, 1.7))
    col = g.mix(g.mul(g.edge(), .9), col, srgb(wear) if wear else scaled(c, 1.9))
    col = g.mix(g.mul(g.cavity(), grime), col, srgb(dirt))
    r = g.math('ADD', rough, g.mul(g.math('SUBTRACT', blotch, .5), .5), clamp=True)
    height = g.math('ADD', g.mul(blotch, .7), g.mul(brush, .12))
    g.finish(col, r, .88, height, .05)


def rust(g, c):
    big, fine = g.noise(4, 5, .7), g.noise(20, 3, .7)
    col = g.mix(g.step(big, .35, .65), scaled(c, .55), scaled(c, 1.25))
    col = g.mix(g.step(fine, .55, .72), col, srgb('c96a2e'))
    col = g.mix(g.mul(g.edge(), .7), col, srgb('b98a6a'))
    g.finish(g.mix(g.mul(g.cavity(), .7), col, srgb('24140f')), .85, .1, g.math('ADD', big, g.mul(fine, .4)), .06)


def paint(g, c, chip='7f9193'):
    blotch, fine = g.noise(3, 4, .6), g.noise(11, 4, .65)
    col = g.mix(g.step(blotch, .3, .7), scaled(c, .72), scaled(c, 1.05))
    col = g.mix(g.mul(g.step(g.noise(7, 2, .5, stretch=True), .58, .8), .35), col, scaled(c, .6))  # run-down streaks
    under = g.mix(g.step(fine, .4, .6), srgb(chip), scaled(srgb(chip), .55))
    lost = g.math('MAXIMUM', g.step(g.math('ADD', g.mul(g.edge(), .75), g.mul(fine, .72)), .66, .74), g.step(fine, .70, .73))
    col = g.mix(g.mul(g.edge(), .4), col, scaled(c, 1.6))
    col = g.mix(lost, col, under)
    col = g.mix(g.mul(g.cavity(), .7), col, g.mix(.6, scaled(c, .3), srgb('1a1512')))
    height = g.math('SUBTRACT', g.mul(blotch, .25), g.mul(lost, .5))
    g.finish(col, g.math('ADD', .34, g.mul(lost, .25)), g.mul(lost, .5), height, .03, coat=.35, coat_rough=.15)


def enamel(g, c):
    col = g.mix(g.step(g.noise(3, 3), .3, .75), scaled(c, .9), c)
    col = g.mix(g.step(g.noise(12, 3), .74, .77), col, srgb('5d6d6e'))
    g.finish(g.mix(g.mul(g.cavity(), .65), col, srgb('6b5a45')), .22, 0, coat=.6, sss=.08)


def paper(g, c):
    """Printed label: flat colour, faint mottling, no grime."""
    g.finish(g.mix(g.step(g.noise(5, 3), .3, .7), scaled(c, .93), c), .75)


def rubber(g, c, rough=.7):
    fine = g.noise(22, 2)
    col = g.mix(g.mul(g.edge(), .6), g.mix(fine, scaled(c, .8), scaled(c, 1.3)), scaled(c, 3.2))
    g.finish(g.mix(g.mul(g.cavity(), .6), col, scaled(c, .4)), rough, 0, fine, .012)


def bone(g, c):
    blotch, fine = g.noise(3.2, 4, .6), g.noise(16, 3, .6, stretch=True)
    crack = g.mul(g.step(g.voronoi(3.4, 'DISTANCE_TO_EDGE'), .035, .0), g.step(blotch, .46, .6))
    pits = g.mul(g.step(g.voronoi(15), .24, .1), g.step(g.noise(5, 2), .5, .62))
    col = g.mix(g.step(blotch, .3, .72), scaled(c, .8), scaled(c, 1.12))
    col = g.mix(g.mul(fine, .35), col, scaled(c, .7))
    col = g.mix(g.math('MAXIMUM', g.mul(crack, .85), g.mul(pits, .7)), col, srgb('5a3f28'))
    col = g.mix(g.mul(g.edge(), .5), col, srgb('fff4d2'))
    col = g.mix(g.mul(g.cavity(), .85), col, srgb('5e3f26'))
    height = g.math('SUBTRACT', g.mul(blotch, .5), g.math('ADD', g.mul(crack, .6), g.mul(pits, .5)))
    g.finish(col, .5, 0, height, .05, sss=.12, coat=.15, coat_rough=.35)


def wood(g, c):
    grain = g.noise(17, 4, .62, warp=.8, stretch=True)
    line = g.step(g.noise(30, 2, .5, warp=.3, stretch=True), .56, .68)
    knot = g.step(g.voronoi(1.5, stretch=True), .13, .05)
    col = g.mix(g.step(grain, .32, .68), scaled(c, .58), scaled(c, 1.32))
    col = g.mix(g.mul(line, .6), col, scaled(c, .38))
    col = g.mix(g.mul(knot, .7), col, scaled(c, .35))
    col = g.mix(g.mul(g.edge(), .55), col, scaled(c, 1.9))
    col = g.mix(g.mul(g.cavity(), .75), col, srgb('20130c'))
    g.finish(col, .55, 0, g.math('SUBTRACT', grain, g.mul(line, .5)), .04, coat=.2, coat_rough=.3)


def leather(g, c, crease=None, worn=None):
    cell, fold = g.voronoi(13, 'DISTANCE_TO_EDGE'), g.noise(4.5, 4, .6, warp=1.2)
    col = g.mix(g.step(fold, .3, .7), scaled(c, .7), scaled(c, 1.2))
    col = g.mix(g.mul(g.step(cell, .12, .0), .55), col, srgb(crease) if crease else scaled(c, .45))
    col = g.mix(g.mul(g.edge(), .7), col, srgb(worn) if worn else g.mix(.35, scaled(c, 1.7), srgb('e0b98a')))
    g.finish(g.mix(g.mul(g.cavity(), .7), col, scaled(c, .22)), .5, 0, g.math('ADD', g.mul(cell, .9), fold), .035, coat=.18, coat_rough=.3)


def fur(g, c, root=None):
    """Short coat: clumped strands over soft patches."""
    strand, patch = g.noise(13, 3, .65, warp=.9, stretch=True), g.noise(2.4, 3)
    col = g.mix(g.step(patch, .3, .7), scaled(c, .84), scaled(c, 1.08))
    col = g.mix(g.step(strand, .36, .66), g.mix(.55, col, srgb(root) if root else scaled(c, .5)), col)
    g.finish(g.mix(g.mul(g.cavity(), .7), col, srgb(root) if root else scaled(c, .35)), .8, 0, strand, .06, sss=.06)


def cloth(g, c):
    sep = g.node('SeparateXYZ', {0: g.node('TexCoord').outputs['Object']})
    x, y = (g.mul(sep.outputs[i], 44.) for i in (0, 1))
    over = g.step(g.math('SINE', g.mul(y, .5)), -.1, .1)  # threads pass over and under
    weave = g.mix(over, g.math('SINE', x), g.math('SINE', g.math('ADD', x, 3.14159)))
    weave, stain = g.math('ADD', g.mul(weave, .5), g.mul(g.noise(18, 2), .6)), g.noise(2.6, 4, .6)
    col = g.mix(g.step(stain, .3, .72), scaled(c, .7), scaled(c, 1.12))
    col = g.mix(g.step(weave, -.2, .6), scaled(c, .68), col)
    col = g.mix(g.mul(g.edge(), .4), col, scaled(c, 1.5))
    g.finish(g.mix(g.mul(g.cavity(), .75), col, scaled(c, .22)), .95, 0, g.math('ADD', g.mul(weave, .3), stain), .03)


def crust(g, c):
    blister, toast = g.voronoi(7, 'SMOOTH_F1'), g.noise(3, 5, .62)
    flour = g.mul(g.step(g.noise(6, 5, .7), .56, .7), .65)
    col = g.mix(g.step(toast, .3, .7), scaled(c, .55), scaled(c, 1.45))
    col = g.mix(g.step(blister, .38, .12), col, scaled(c, 1.7))
    col = g.mix(flour, col, srgb('eac592'))
    col = g.mix(g.mul(g.edge(), .35), col, srgb('e2a35c'))
    g.finish(g.mix(g.mul(g.cavity(), .7), col, scaled(c, .3)), .62, 0, g.math('SUBTRACT', toast, blister), .06, sss=.06, coat=.22, coat_rough=.35)


def bread(g, c):
    pore = g.math('MAXIMUM', g.step(g.voronoi(9), .3, .14), g.mul(g.step(g.voronoi(19), .28, .14), .7))
    toast = g.noise(3.2, 4, .6)
    col = g.mix(g.step(toast, .3, .72), scaled(c, .84), scaled(c, 1.12))
    col = g.mix(g.mul(pore, .62), col, scaled(c, .5))
    g.finish(g.mix(g.mul(g.cavity(), .6), col, srgb('7a4418')), .85, 0, g.math('SUBTRACT', g.mul(toast, .6), pore), .045, sss=.15)


def flesh(g, c, vein=1.):
    blotch = g.noise(3.4, 4, .6)
    v = g.mul(g.step(g.math('ABSOLUTE', g.math('SUBTRACT', g.noise(2.7, 2, .5, warp=1.6), .5)), .022, .0), vein)
    col = g.mix(g.step(blotch, .3, .7), scaled(c, .72), scaled(c, 1.2))
    col = g.mix(g.mul(v, .75), col, g.mix(.5, scaled(c, .35), srgb('5c2440')))
    col = g.mix(g.mul(g.cavity(), .7), col, g.mix(.5, scaled(c, .25), srgb('3d1214')))
    g.finish(col, .38, 0, g.math('ADD', blotch, g.mul(v, .45)), .05, sss=.3, coat=.75, coat_rough=.12)


def meat(g, c):
    fibre, blotch = g.noise(12, 3, .6, warp=.7, stretch=True), g.noise(3, 3, .5)
    marble = g.step(g.math('ABSOLUTE', g.math('SUBTRACT', g.noise(3.3, 3, .55, warp=1.8), .5)), .032, .008)
    col = g.mix(g.step(fibre, .3, .7), scaled(c, .55), scaled(c, 1.35))
    col = g.mix(g.mul(marble, .8), col, srgb('f0b9a0'))
    g.finish(g.mix(g.mul(g.cavity(), .7), col, srgb('2a0c0c')), .35, 0, g.math('ADD', fibre, blotch), .05, sss=.2, coat=.7, coat_rough=.12)


def salmon(g, c):
    sep = g.node('SeparateXYZ', {0: g.coords()})
    band = g.math('SINE', g.math('ADD', g.mul(g.math('ADD', sep.outputs[0], g.mul(sep.outputs[1], .6)), 30.), g.mul(g.noise(3, 2), 9.)))
    col = g.mix(g.step(band, .55, .95), c, srgb('ffd2b5'))
    g.finish(g.mix(g.mul(g.cavity(), .6), col, srgb('8a3420')), .3, 0, band, .012, sss=.35, coat=.7)


def gloss(g, c, sss=.3, rough=.2, speck=.2, bloom=None, core=None):
    blotch = g.noise(3.2, 3, .55)
    col = g.mix(g.step(blotch, .3, .7), scaled(c, .76), scaled(c, 1.16))
    if speck:
        col = g.mix(g.mul(g.step(g.voronoi(13), .2, .1), speck), col, scaled(c, 1.9))
    if core:
        col = g.mix(g.mul(g.step(g.node('LayerWeight', {'Blend': .4}).outputs['Facing'], .0, .55), .55), srgb(core), col)
    if bloom:
        col = g.mix(g.mul(g.step(g.noise(4, 4, .7), .48, .74), .55), col, srgb(bloom))
    col = g.mix(g.mul(g.cavity(), .6), col, scaled(c, .25))
    g.finish(col, rough + .15, 0, blotch, .025, sss=sss, coat=1. if rough < .25 else .55, coat_rough=rough)


def leaf(g, c):
    vein = g.step(g.math('ABSOLUTE', g.math('SUBTRACT', g.noise(4.4, 2, .5, warp=1.), .5)), .03, .0)
    col = g.mix(g.step(g.noise(5, 4, .6), .3, .7), scaled(c, .62), scaled(c, 1.4))
    col = g.mix(g.mul(vein, .5), col, scaled(c, 2.))
    col = g.mix(g.mul(g.edge(), .5), col, scaled(c, 1.8))
    g.finish(g.mix(g.mul(g.cavity(), .7), col, scaled(c, .22)), .4, 0, vein, .02, sss=.15, coat=.35, coat_rough=.2)


def moss(g, c):
    tuft, big = g.voronoi(10, 'SMOOTH_F1'), g.noise(4, 4, .7)
    col = g.mix(g.step(tuft, .5, .1), scaled(c, .42), scaled(c, 1.45))
    g.finish(g.mix(g.mul(g.cavity(), .7), g.mix(g.step(big, .55, .7), col, srgb('c8da6a')), scaled(c, .2)), .9, 0, g.math('SUBTRACT', big, tuft), .1)


def nori(g, c):
    fibre, big = g.noise(24, 3, .7, stretch=True), g.noise(4, 4, .7)
    col = g.mix(g.step(fibre, .35, .7), scaled(c, .55), scaled(c, 1.9))
    col = g.mix(g.step(big, .56, .7), col, scaled(srgb('4f7a4a'), .9))
    g.finish(g.mix(g.mul(g.edge(), .5), col, srgb('7aa56a')), .45, 0, g.math('ADD', fibre, big), .04, coat=.4, coat_rough=.25)


def rice(g, c):
    grain, big = g.voronoi(11, 'SMOOTH_F1'), g.noise(3, 3)
    col = g.mix(g.step(grain, .55, .2), scaled(c, .8), c)
    col = g.mix(g.step(big, .55, .75), col, srgb('dccfae'))
    g.finish(g.mix(g.mul(g.cavity(), .6), col, srgb('8d7a68')), .55, 0, g.mul(grain, -1.), .05, sss=.25, coat=.25, coat_rough=.25)


def glass(g, c, tint=(.90, .98, .97), rim=.55):
    face = g.node('LayerWeight', {'Blend': .35}).outputs['Facing']
    body = g.node('BsdfTransparent', {0: (*tint, 1)}).outputs[0]
    rim = g.node('BsdfPrincipled', {'Base Color': scaled(c, rim), 'Roughness': .05, 'Coat Weight': 1.}).outputs[0]
    shine = g.node('BsdfGlossy', {'Color': (1, 1, 1, 1), 'Roughness': .06}).outputs[0]
    a = g.node('MixShader', {0: g.mul(g.step(face, .5, .98), .85), 1: body, 2: rim}).outputs[0]
    g.out(g.node('MixShader', {0: .08, 1: a, 2: shine}).outputs[0])


def ice(g, c):
    frac = g.mul(g.step(g.voronoi(3.2, 'DISTANCE_TO_EDGE'), .05, .0), .75)
    face = g.node('LayerWeight', {'Blend': .4}).outputs['Facing']
    col = g.mix(g.step(g.noise(3, 3), .3, .7), srgb('63bcd4'), scaled(c, 1.05))
    col = g.mix(frac, col, srgb('f4ffff'))
    col = g.mix(g.math('MAXIMUM', g.mul(g.edge(), .9), g.mul(g.step(face, .6, 1.), .5)), col, srgb('f6ffff'))
    p = g.finish(col, .12, 0, g.noise(4, 2), .03, sss=.4, coat=1., coat_rough=.03)
    g.put(p.inputs['Emission Color'], col)
    g.put(p.inputs['Emission Strength'], .1)


def glow(g, c, hot='ffffff'):
    face = g.node('LayerWeight', {'Blend': .45}).outputs['Facing']
    col = g.mix(g.step(face, .02, .62), srgb(hot), c)
    col = g.mix(g.step(g.noise(6, 3, .6, warp=.6), .42, .72), col, scaled(c, .72))
    cam = g.node('LightPath').outputs['Is Camera Ray']
    seen = g.node('Emission', {0: col, 1: .95}).outputs[0]
    cast = g.node('Emission', {0: c, 1: 3.2}).outputs[0]
    shine = g.node('BsdfGlossy', {'Color': (.5, .5, .5, 1), 'Roughness': .12}).outputs[0]
    lit = g.node('AddShader', {0: seen, 1: g.node('MixShader', {0: .12, 2: shine}).outputs[0]}).outputs[0]
    g.out(g.node('MixShader', {0: cam, 1: cast, 2: lit}).outputs[0])


FAMILY = dict(fur=fur, paper=paper, metal=metal, rust=rust, paint=paint, enamel=enamel, rubber=rubber, bone=bone, wood=wood, leather=leather, cloth=cloth, crust=crust,
              bread=bread, flesh=flesh, meat=meat, salmon=salmon, gloss=gloss, leaf=leaf, moss=moss, nori=nori, rice=rice, glass=glass, ice=ice, glow=glow)


def mat(name):
    m = bpy.data.materials.get('ap.' + name)
    if m:
        return m
    kind, hexa, opt = MATS[name]
    m = bpy.data.materials.new('ap.' + name)
    FAMILY[kind](Graph(m), srgb(hexa), **opt)
    m.diffuse_color = srgb(hexa)
    return m
