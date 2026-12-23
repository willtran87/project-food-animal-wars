"""What each drone carries: weapons to fit its part in a battle, thrusters, and angular armour over its food. The parts are in outfit.py."""
from outfit import *  # noqa: F401,F403
from outfit import Loadout, arm, at, booster, box, coil, fin, hull, lamp, lathe, part, prow, pushers, shell, skirt, slant, slit, tails, vent


# ------------------------------------------------------------------ in the air
def pod(kind, main='enamel', second='tide', R=1.62, z=-.12, x=2.15, y=-.15, up=0., glow=None, both=True, fins=True, low=.66, k=1., wide=0.):
    """A dumpling: a faceted hull in place of a round bowl, a weapon on each side, two thrusters behind."""
    skirt(R, z, z - low, 8, main, second, skip=(-45,), turn0=22.5)
    for s in (-1, 1):  # cheeks over the dough
        shell((s * (1.3 + wide), .35, z + .75), 1.05, .95, .6, main, second, rx=-16, rz=s * 98, stripe=s > 0)
        booster((s * .78, 1.5, z + .12), (s * .22, 1, -.3), .33, main, 'dark')
    if fins:
        tails(.75, 1.25, z + .55, 1.15, .3, .75, .26, main, second)
    arm(kind, (x + wide, y, z + .12 + up), (1.35 + wide * .6, .15, z + .05) if both else None, main, 'dark', glow, both=both, k=k)


def flyer(kind, main='enamel', second='tide', glow=None, bumper=True):
    """A dim sum carrier: rockets at its stern, a gun under its chin, plates between its fans."""
    if bumper:
        for s in (-1, 1):
            shell((s * 2.72, .1, .1), 1.7, .75, .8, main, second, rx=-8, rz=s * 90, stripe=True)
            fin((s * 1.25, 2.35, .3), (s * 1.75, 3.35, 1.55), .36, main, second, (s, 0, -.3))
            booster((s * .75, 2.6, -.12), (s * .1, 1, -.12), .4, main, 'dark')
    arm(kind, (1.0, 1.55, 1.15), (.8, 1.7, .5), main, 'dark', glow)
    arm('short', (0, -2.75, -.75), None, main, 'dark', both=False, name='chin', fires=False)
    with at(0, -2.4, -.5):
        slant(.6, .7, .4, 'dark')


def incubator(kind, main='enamel', second='tide', glow=None):
    """An egg: half shut in by plates, like a reactor behind blast doors."""
    for s in (-1, 1):
        shell((s * 1.42, .1, 1.25), 1.5, 1.9, .55, main, second, rx=-10, rz=s * 74)
        shell((s * 1.5, .25, -.05), 1.4, 1.1, .7, second, 'dark', rx=6, rz=s * 80, stripe=True)
        booster((s * 1.15, 1.25, -.55), (s * .3, 1, -.45), .42, main, 'dark')
    shell((0, 1.15, 1.2), 1.7, 2.1, .6, main, second, rx=-8, rz=180)
    prow((0, -1.25, -1.0), 1.7, .9, main, second, .5)
    tails(1.1, 1.0, 1.7, 1.2, .3, .6, .3, main, second)
    arm(kind, (2.65, -.35, .35), (1.9, .1, .1), main, 'dark', glow)


def wings(kind, main='enamel', second='tide', glow=None, k=.8, x=.95, y=-.1, z=-.5):
    """A bird: weapons on pylons under its belly, two engines beside its tail, plates on its shoulders."""
    arm(kind, (x, y, z), (.42, .1, -.2), main, 'dark', glow, k=k, r=.1)
    for s in (-1, 1):
        booster((s * .5, 1.35, .22), (s * .1, 1, .02), .32, main, 'dark')
        shell((s * .62, -.45, .6), .8, .7, .6, main, second, rx=-38, rz=s * 70)
    fin((0, 1.0, .55), (0, 1.9, 1.5), .3, main, second, (1, 0, 0))


# ------------------------------------------------------------------ on the ground
def rooster(kind, main='enamel', second='tide', k=1., glow=None, top=True):
    """A cockatrice: a sharp breast plate, thigh thrusters, a weapon on its back."""
    prow((0, -1.12 - .28 * (k - 1), 2.95), 1.35 * k, 1.35, main, second, .55)
    for s in (-1, 1):
        shell((s * (.98 * k + .1), -.62, 3.5), 1.0, .85, .7, main, second, rx=-24, rz=s * 72, stripe=s > 0)
        booster((s * (.78 * k + .22), .95, 2.55), (s * .25, 1, -.35), .3, main, 'dark')
        shell((s * (.86 * k), .1, 2.35), .85, .9, .5, main, 'dark', rx=4, rz=s * 84)
    if top:
        with at(0, .15, 3.95):
            slant(.7, .8, .34, 'dark')
        if kind in ('gun', 'rail', 'long', 'short'):
            arm(kind, (.42, .1, 4.3), None, main, 'dark', glow, k=.85)
        else:
            arm(kind, (0, .2, 4.35), None, main, 'dark', glow, both=False)


def pack(kind, main='enamel', second='tide', glow=None, heavy=False, both=False, k=1., z=3.35):
    """A hound: a weapon on a mount over its shoulders, thrusters on its hips, blades behind."""
    with at(0, -.05, z - .2):
        slant(.8, 1.0, .36, 'dark')
        lathe([(.34, .1), (.42, .14), (.42, .26), (.3, .3)], 'gun', 20, bevel=.014)
    if both:
        arm(kind, (.58, .0, z + .22), None, main, 'dark', glow, k=k)
    else:
        arm(kind, (0, -.05, z + .3), None, main, 'dark', glow, both=False, k=k)
    for s in (-1, 1):
        shell((s * .82, -1.15, 2.5), 1.15, 1.15, .7, main, second, rx=-18, rz=s * 80, stripe=heavy)
        shell((s * .78, 1.3, 2.45), .95, .95, .6, main, second, rx=-16, rz=s * 98)
        booster((s * .72, 1.85, 2.62), (s * .22, 1, -.1), .3, main, 'dark')
        fin((s * .72, .55, 2.85), (s * 1.25, 1.75, 3.55), .3, main, second, (s, 0, .6))


def burrower(kind, main='olive', second='dark', x=1.05, y=.1, z=1.45, glow=None, k=.8, rear=1.35, zb=1.15, plates=True):
    """A low machine: plates along its flanks, a weapon on each, two thrusters behind."""
    arm(kind, (x, y, z), (.55, .1, z - .2), main, 'dark', glow, k=k)
    for s in (-1, 1):
        booster((s * .42, rear, zb), (s * .15, 1, -.05), .26, main, 'dark')
        if plates:
            shell((s * .74, -.95, 1.12), .95, .8, .6, main, second, rx=-14, rz=s * 74)
            shell((s * .8, .85, 1.02), .95, .8, .6, main, second, rx=-14, rz=s * 100, stripe=True)


def gunface(p, w=.5, main='enamel'):
    """Armour with a single slit, to put in front of anything that looks too friendly."""
    with at(*p):
        hull([(x * w, y, z) for x in (-1, 1) for y, z in ((.05, .22), (-.16, .16), (-.24, .02), (-.1, -.2), (.05, -.22))], main, .03, 1)
        with at(0, -.22, .03):
            slit(w * 1.3, .06, 'coolant')


# ------------------------------------------------------------------ one by one
def otter():
    pushers(1.2, 1.75, .35, .4, (.15, 1, -.08))
    arm('rail', (1.75, -.75, .55), (1.0, -.5, .35), 'enamel', 'tide', k=.85)
    tails(.8, 1.35, .75, 1.15, .4, .8, .3, 'enamel', 'tide')


def koi():
    pushers(.62, 1.25, .75, .32, (.25, 1, -.35), 'lacquer', 'dark')
    arm('rail', (1.25, -.35, .15), (.4, .1, .35), 'lacquer', 'dark', k=.75)
    for s in (-1, 1):
        shell((s * .55, .15, 1.35), .9, 1.0, .6, 'lacquer', 'slate', rx=-18, rz=s * 80)


def heron():
    wings('rail', 'enamel', 'slate', k=.7)


def kingling():
    for s in (-1, 1):
        booster((s * 1.0, 1.7, .0), (s * .22, 1, -.3), .42, 'gilt', 'dark')
        shell((s * 1.75, -.9, .35), 1.2, 1.1, .8, 'gilt', 'scarlet', rx=-14, rz=s * 52, stripe=True)
    skirt(1.7, -.25, -.95, 8, 'gilt', 'scarlet', skip=(-45,), turn0=22.5)
    arm('pods', (2.35, -.7, -.35), (1.4, .1, -.4), 'gilt', 'dark')


def fondue():
    pod('tube', 'scarlet', 'dark', 1.72, -.25, 2.45, .5, .2, fins=False)


def mother():
    for s in (-1, 1):
        shell((s * 2.05, 0, .55), 1.5, 1.7, .6, 'enamel', 'tide', rx=-8, rz=s * 90, stripe=True)
        booster((s * 1.3, 1.15, -.9), (s * .3, 1, -.4), .42, 'enamel', 'dark')
        tails_ = (s * 1.35, .6, 1.5)
        fin(tails_, (s * 2.0, 1.4, 2.7), .34, 'enamel', 'tide', (s, 0, -.3))
    arm('tube', (2.55, -.1, 1.25), (2.0, .1, .9), 'enamel', 'dark')
    prow((0, -1.1, -1.55), 1.7, 1.0, 'enamel', 'tide', .5)


def jelly():
    for s in (-1, 1):
        for y in (-1, 1):
            shell((s * 1.42, y * 1.42, .55), 1.05, 2.1, .5, 'slate', 'dark', rz=s * (45 if y < 0 else 135), stripe=y < 0)
        booster((s * 1.05, 1.75, -1.0), (s * .2, 1, -.3), .4, 'slate', 'dark')
    arm('tube', (2.15, .1, .75), (1.5, .1, .4), 'slate', 'dark', 'spore')
    prow((0, -1.62, -1.15), 2.1, .9, 'slate', 'dark', .5, 'spore')


def thing():
    for s in (-1, 1):
        booster((s * 1.0, 2.15, .1), (s * .15, 1, -.1), .42, 'enamel', 'dark')
        shell((s * 1.45, .9, .0), 1.7, 1.3, .6, 'enamel', 'violet', rz=s * 90, stripe=True)
        fin((s * 1.2, 1.6, .7), (s * 1.8, 2.6, 1.9), .36, 'enamel', 'violet', (s, 0, -.3))
    arm('rail', (2.1, -.9, -.15), (1.3, -.4, -.3), 'enamel', 'dark', 'spore')


def aspic():
    skirt(2.0, -.25, -1.05, 8, 'olive', 'dark', skip=(), turn0=22.5)
    for s in (-1, 1):
        booster((s * .95, 1.95, -.4), (s * .2, 1, -.2), .42, 'olive', 'dark')
    arm('rotary', (0, -1.75, -.95), None, 'olive', 'dark', both=False)
    arm('gun', (2.35, -.1, -.15), (1.6, .1, -.4), 'olive', 'dark')


def popimp():
    skirt(1.15, -.5, -1.45, 6, 'scarlet', 'dark', turn0=30)
    gunface((0, -1.2, .35), .62, 'dark')
    for s in (-1, 1):
        booster((s * .65, 1.15, -.55), (s * .2, 1, -.3), .36, 'scarlet', 'dark')
        shell((s * 1.02, .25, .85), 1.1, .9, .6, 'scarlet', 'dark', rx=-14, rz=s * 90, stripe=True)
    arm('box', (1.95, -.35, -.25), (1.0, .0, -.3), 'scarlet', 'dark')


def larder():
    for s in (-1, 1):
        shell((s * 1.3, .0, 3.55), 1.25, 1.1, .8, 'olive', 'dark', rx=-30, rz=s * 90, stripe=True)
        booster((s * .55, 1.25, 2.95), (s * .2, 1, -.35), .42, 'olive', 'dark')
        fin((s * .8, 1.0, 3.3), (s * 1.3, 1.75, 4.7), .3, 'olive', 'dark', (s, 0, -.3))
    prow((0, -1.05, 1.75), 1.4, .9, 'olive', 'dark', .4, 'heat')
    arm('long', (.95, .55, 4.2), (.8, .75, 3.5), 'olive', 'dark', both=True, k=.8)


def leechpod():
    for s in (-1, 1):
        booster((s * .55, .95, .35), (s * .25, 1, -.35), .34, 'scarlet', 'dark')
        shell((s * .75, .05, .85), .95, 1.2, .6, 'dark', 'scarlet', rx=-8, rz=s * 84)
        fin((s * .5, .8, 1.0), (s * 1.0, 1.7, 2.1), .3, 'dark', 'scarlet', (s, 0, -.3))
    arm('rail', (1.35, -.3, -.45), (.6, .1, -.3), 'dark', 'scarlet', 'juice', k=.7)


def scrambler():
    with at(0, .25, 2.85):
        slant(.9, .9, .3, 'dark')
    arm('coil', (0, .25, 3.0), None, glow='spore', both=False)
    for s in (-1, 1):
        shell((s * .75, -.55, 2.6), 1.0, .9, .6, 'slate', 'acid', rx=-34, rz=s * 60, stripe=True)
        shell((s * .85, .75, 2.55), 1.0, .9, .6, 'slate', 'acid', rx=-34, rz=s * 115)


def gunner():
    for s in (-1, 1):
        booster((s * .7, 1.35, .35), (s * .2, 1, -.15), .36, 'slate', 'dark')
        shell((s * .85, .2, .45), 1.1, .9, .6, 'slate', 'violet', rx=-12, rz=s * 88, stripe=True)
        fin((s * .8, 1.0, .7), (s * 1.6, 2.0, 1.5), .34, 'slate', 'violet', (s, 0, .2))
    arm('short', (1.35, -.5, -.35), (.7, .1, -.2), 'slate', 'dark', k=.85)


def queen():
    for s in (-1, 1):
        booster((s * .45, .55, .35), (s * .25, 1, .1), .26, 'amber', 'dark')
        shell((s * .62, -.35, .45), .8, .75, .6, 'amber', 'dark', rx=-34, rz=s * 66)
    arm('pods', (1.15, -.35, -.35), (.45, .0, -.1), 'amber', 'dark', k=.7)


def moth():
    pushers(.42, 1.0, .1, .26, (.2, 1, -.1), 'enamel', 'violet')
    arm('rail', (.85, -.55, -.45), (.3, -.1, -.15), 'enamel', 'violet', k=.65, r=.09)
    for s in (-1, 1):
        shell((s * .45, -.35, .4), .8, .7, .6, 'enamel', 'violet', rx=-34, rz=s * 66)


def messrat():
    burrower('short', 'olive', 'dark')
    gunface((0, -1.95, .98), .34, 'olive')


def ratking():
    with at(0, 0, 1.75):
        slant(1.0, 1.0, .5, 'dark')
    arm('rotary', (0, .0, 2.25), None, 'olive', 'dark', both=False)
    arm('pods', (.75, .15, 2.35), (.3, .1, 1.9), 'olive', 'dark', k=.8)


def hog(main, second, tip):
    burrower('rack', main, second, x=1.3, y=.25, z=.95, glow=tip, k=.72, rear=1.75, zb=.85)
    prow((0, -1.75, .95), 1.1, .9, main, second, .5, 'lamp')


def crab(kind, main, second, glow=None):
    arm(kind, (.72, .85, 2.75), None, main, 'dark', glow)
    for s in (-1, 1):
        with at(s * .72, .85, 2.5):
            slant(.6, .8, .3, 'dark')
        shell((s * 1.02, .6, 1.75), 1.6, 1.0, .6, main, second, rx=-10, rz=s * 90, stripe=True)
        booster((s * .55, 1.75, 1.35), (s * .15, 1, -.05), .34, main, 'dark')
        shell((s * .7, -1.15, 1.55), .9, .8, .7, main, second, rx=-24, rz=s * 38)


def toad():
    toads('tube', 'olive', 'dark')


def toads(kind, main, second, glow=None):
    arm(kind, (.72, .95, 2.35), (.6, .9, 1.9), main, 'dark', glow)
    for s in (-1, 1):
        booster((s * .55, 1.65, 1.35), (s * .2, 1, -.1), .32, main, 'dark')
        shell((s * 1.12, -.35, 1.85), 1.1, .95, .7, main, second, rx=-22, rz=s * 72, stripe=True)
        shell((s * 1.1, .85, 1.75), 1.0, .95, .7, main, second, rx=-20, rz=s * 104)
        hull([(s * x, y, z) for x, y, z in ((.12, -1.3, 2.05), (.85, -.95, 2.15), (.95, -.5, 2.45), (.2, -.75, 2.62), (.15, -1.35, 2.2), (.8, -1.0, 2.35))], main, .03, 1)  # brows over the domes


def toadking():
    toads('lance', 'gilt', 'scarlet')


def snapper():
    arm('long', (1.55, -.1, 2.15), (.95, .1, 1.8), 'slate', 'dark')
    for s in (-1, 1):
        shell((s * 1.45, -.75, 1.25), 1.2, .9, .7, 'slate', 'dark', rx=-14, rz=s * 62, stripe=True)
        shell((s * 1.5, .75, 1.25), 1.2, .9, .7, 'slate', 'dark', rx=-14, rz=s * 112)
        booster((s * .7, 1.75, 1.2), (s * .15, 1, -.05), .34, 'slate', 'dark')
    vent((0, 1.0, 2.55), 1.0, 5, rx=-40)


def trufflesnake():
    for s in (-1, 1):
        shell((s * 1.45, -.35, .95), 1.5, 1.2, .6, 'slate', 'dark', rx=-10, rz=s * 72, stripe=True)
        shell((s * 1.35, .95, .95), 1.4, 1.2, .6, 'slate', 'dark', rx=-10, rz=s * 118)
        hull([(s * x, y, z) for x, y, z in ((.32, -.55, 2.2), (1.15, -.25, 2.75), (1.05, -.1, 3.35), (.3, -.45, 3.55), (.3, -.2, 2.3), (1.0, .0, 2.9), (.3, -.2, 3.4))], 'slate', .03, 1)  # a hood
        with at(s * .75, -.42, 2.95, rz=s * 24):
            slit(.36, .07, 'spore')
    arm('tube', (.85, 1.25, 1.85), (.7, 1.1, 1.3), 'slate', 'dark', 'spore')


def jackalope():
    pushers(1.35, 2.0, -.75, .42, (.15, 1, -.1), 'enamel', 'dark')
    arm('rail', (2.25, -.6, -.45), (1.5, -.3, -.85), 'enamel', 'dark')
    prow((0, -2.15, -.95), 1.9, .8, 'enamel', 'tide', .7)
    for s in (-1, 1):
        shell((s * 1.75, .55, -.75), 1.7, .8, .7, 'enamel', 'tide', rx=-10, rz=s * 90, stripe=True)
        shell((s * .72, -.35, -.1), 1.0, .9, .6, 'enamel', 'tide', rx=-18, rz=s * 74)


def potato():
    arm('tubes', (0, 1.25, 3.1), None, 'olive', 'dark', both=False)  # first, so that its shells leave from here
    arm('long', (1.35, .35, 3.0), (1.2, .5, 2.3), 'olive', 'dark', k=1.15)
    for s in (-1, 1):
        shell((s * 1.5, -.2, 1.75), 1.7, 1.1, .6, 'olive', 'dark', rx=-8, rz=s * 90, stripe=True)
        booster((s * .7, 1.7, 1.6), (s * .1, 1, .1), .34, 'olive', 'dark')
    prow((0, -1.35, 1.35), 1.6, .8, 'olive', 'dark', .4)


FIT = {
    'otter': otter, 'koi': koi, 'heron': heron,
    'dumplet': lambda: pod('short', 'olive', 'dark', 1.42, -.12, 1.85, k=.85, wide=-.15), 'dumpling': lambda: pod('tube', 'enamel', 'acid', 1.66, .05, 2.25, .35, .1, 'spore'),
    'bloodling': lambda: pod('rail', 'slate', 'scarlet', glow='juice'), 'ironling': lambda: pod('rotary', 'soot', 'iron', x=0, y=-1.1, up=-.95, both=False, fins=False) or arm('gun', (2.15, -.1, .0), (1.4, .15, -.1), 'soot', 'dark'),
    'mochi': lambda: pod('pods', 'coral', 'slate', k=.9), 'steamling': lambda: pod('gun', 'umber', 'dark', 1.72, .0, 2.35, k=.9), 'kingling': kingling, 'fondue': fondue,
    'beetling': lambda: pod('rail', 'slate', 'violet', wide=.2), 'chililing': lambda: pod('gun', 'scarlet', 'amber', wide=.2), 'greensling': lambda: pod('rail', 'jade', 'dark', wide=.2), 'shroomling': lambda: pod('tube', 'olive', 'dark', wide=.2, y=.3, glow='spore'),
    'goldencrust': lambda: flyer('pods', 'gilt', 'dark'), 'wildberry': lambda: flyer('pods', 'enamel', 'scarlet'), 'deepsea': lambda: flyer('pods', 'tide', 'enamel', 'coolant'),
    'firecracker': lambda: flyer('box', 'scarlet', 'amber'), 'travellersum': lambda: flyer('gun', 'olive', 'umber'), 'blacktruffle': lambda: flyer('box', 'slate', 'dark', 'spore'),
    'devilegg': lambda: incubator('gun', 'scarlet', 'dark'), 'centuryegg': lambda: incubator('rail', 'slate', 'dark', 'spore'), 'teaegg': lambda: incubator('gun', 'umber', 'dark'), 'brineegg': lambda: incubator('rail', 'enamel', 'slate'),
    'cockatrice': lambda: rooster('gun', 'enamel', 'scarlet'), 'centurycock': lambda: rooster('rail', 'slate', 'acid', glow='spore'), 'teacock': lambda: rooster('gun', 'jade', 'umber'), 'brinecock': lambda: rooster('rail', 'enamel', 'slate'),
    'charcoalcock': lambda: rooster('gun', 'soot', 'scarlet'), 'frozencock': lambda: rooster('rail', 'enamel', 'slate'), 'armoredcock': lambda: rooster('box', 'tide', 'slate', 1.1), 'orchardcock': lambda: rooster('gun', 'olive', 'jade'),
    'mochicock': lambda: rooster('pods', 'coral', 'violet'), 'ridercock': lambda: rooster('gun', 'enamel', 'scarlet', top=False) or arm('short', (.98, .1, 3.75), (.6, .1, 3.5), 'enamel', 'dark', k=.8), 'fatcock': lambda: rooster('box', 'umber', 'scarlet', 1.42),
    'rotisserie': lambda: wings('pods', 'scarlet', 'dark', x=1.25, k=.7, z=-.35), 'ragingrotisserie': lambda: wings('pods', 'scarlet', 'amber', x=1.25, k=.7, z=-.35), 'magpie': lambda: wings('short', 'enamel', 'tide'),
    'crow': lambda: wings('pods', 'slate', 'violet', 'spore', k=.7), 'feastbird': lambda: wings('pods', 'gilt', 'scarlet', k=.7),
    'ryehound': lambda: pack('gun'), 'pretzelhound': lambda: pack('rotary'), 'briochehound': lambda: pack('short', both=True, k=.8),
    'platedrye': lambda: pack('pods', 'tide', 'slate', heavy=True, both=True, k=.85, z=3.45), 'platedpretzel': lambda: pack('box', 'tide', 'slate', heavy=True, z=3.55), 'platedbrioche': lambda: pack('long', 'enamel', 'slate', heavy=True, z=3.45),
    'messrat': messrat, 'ratking': ratking, 'hedgehog': lambda: hog('olive', 'jade', 'spore'), 'roasthog': lambda: hog('soot', 'scarlet', 'heat'), 'hermit': lambda: crab('tube', 'olive', 'enamel'), 'rocketcrab': lambda: crab('pods', 'scarlet', 'amber'),
    'potatodumpling': lambda: pod('coil', 'navy', 'enamel', 1.68, -.1, 2.3, .1, -.15, 'lamp'), 'sparkling': lambda: flyer('coil', 'navy', 'lemon', 'lamp'), 'clockmoth': lambda: wings('rail', 'navy', 'enamel', 'lamp', k=.65, x=.8, y=-.45, z=-.5),
    'thundercock': lambda: rooster('coil', 'navy', 'enamel', glow='lamp'), 'autochef': lambda: arm('tube', (.75, 1.05, 4.75), None, 'navy', 'dark', k=.95),
    'toad': toad, 'toadking': toadking, 'snapper': snapper, 'trufflesnake': trufflesnake, 'jackalope': jackalope, 'potato': potato,
    'leechpod': leechpod, 'scrambler': scrambler, 'gunner': gunner, 'queen': queen, 'moth': moth, 'mother': mother, 'jelly': jelly, 'thing': thing, 'aspic': aspic, 'popimp': popimp, 'larder': larder,
}


def fit(name):
    Loadout.barrels = 0
    if name in FIT:
        FIT[name]()
