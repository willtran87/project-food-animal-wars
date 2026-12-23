"""The mess rat that lives in the shop room, and the drain pipe it comes out of. Rendered by pack_art.py -- rat.

It looks to the left. The interface (src/ui/rat.js) plays the pictures and turns it around, so keep FRAMES and SIZE in step with it.
A unit is SCALE pixels. The floor is at y = 0.
"""
from parts import *

SIZE, SCALE = (150, 100), 62  # of one picture, in pixels
FRAMES = [('run', i / 6) for i in range(6)] + [('sniff', 0), ('sniff', 1), ('eat', 0), ('eat', 1), ('jump', 0)]
PIPE = (128, 84)


def head(x, y, z, rot=0, ears=0, wide=1):
    with at(x, y, z, rot=rot):
        fuse('furAsh', (0, 0, 0, (.27, .235, .22)), (-.2, -.06, .02, (.16, .125, .14)), (-.31, -.075, .03, (.075, .07, .08)), voxel=.018, amp=.03, freq=8)
        fuse('furCream', (-.22, -.13, .05, (.13, .075, .12)), (-.04, -.15, .06, (.13, .08, .13)), voxel=.016)
        ball(-.385, -.05, .05, (.05, .045, .05), 'fleshL')
        shine(-.395, -.03, .095, .014, .009, 20)
        for s, z0 in ((1, -.12), (-1, .08)):  # the far ear, then the near one
            with at(.1 - s * .07, .2, z0, rot=-14 - ears * 16 - s * 8):
                cyl(0, .12, 0, .155, .045, 'furAsh', bevel=.018)
                cyl(-.006, .118, .026, .112, .02, 'fleshL', bevel=.008)
        ball(-.1, .055, .17, (.068 * wide, .078 * wide, .05), 'ink')
        ball(-.118, .088, .213, .021, 'gWhite', sub=3)
        ball(-.08, .03, .213, .01, 'gWhite', sub=3)
        for a in (-1, 0, 1):
            tube([(-.28, -.08, .13), (-.32, -.09 + a * .05, .22), (-.35, -.1 + a * .11, .27)], .007, 'cream')
        with at(.03, .215, .05, rot=-10):  # a bottle cap for a helmet
            cyl(0, .045, 0, .135, .075, 'red', axis='y', bevel=.02)
            tor(0, .012, 0, .14, .022, 'red', axis='y')
            for i in range(16):
                a = math.tau * i / 16
                ball(.15 * math.cos(a), .008, .15 * math.sin(a), .021, 'chrome', sub=3)
            tube([(.02, .0, .14), (.03, -.2, .17), (-.02, -.26, .12)], .014, 'leatherD', flat=.6)


def leg(x, y, z, a, long, m):
    """One leg from the hip, swung by `a` degrees. The foot stays flat."""
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    kx, ky, fx, fy = x + s * long * .45 + .04, y - c * long * .45, x + s * long, y - c * long
    tube([(x, y, z), (kx, ky, z), (fx, fy + .02, z)], .05, m, r_end=.032)
    ball(fx - .05, fy, z + .02, (.085, .032, .05), 'fleshL')


def tail(pts):
    tube(pts, .042, 'fleshL', r_end=.012)


def scarf(x, y, z, rot):
    with at(x, y, z, rot=rot):
        tor(0, 0, 0, .19, .05, 'feltR', axis='x')
        poly(soft([(-.03, .05), (.2, .06), (.36, .1), (.33, -.05), (.18, -.06), (.0, -.07)], 3), .285, .035, 'feltR', x=.02, y=-.02, rot=-24, bevel=.012)


def run(t):
    w = math.tau * t
    y = .4 + .045 * math.sin(w * 1 + .6)
    with at(0, 0, 0):
        for z, ph, m in ((-.13, .55, 'fleshD'), (.13, 0, 'furAsh')):
            leg(-.22, y - .08, z, 52 * math.sin(w + ph), .3, m)
            leg(.4, y - .06, z, 50 * math.sin(w + ph + 2.5), .32, m)
        with at(.08, y, 0, rot=5 * math.sin(w + 1.2)):
            k = .04 * math.sin(w + 2.4)  # the back arches and stretches
            fuse('furAsh', (.27 - k, .02 + k, 0, (.34, .285, .26)), (-.02, .05 + k * 1.4, 0, (.3, .25, .24)), (-.3 + k, 0, 0, (.24, .215, .21)), voxel=.024, amp=.035, freq=8)
            fuse('furCream', (.0, -.13, .06, (.36, .1, .17)), voxel=.02)
            scarf(-.42 + k, .06, 0, 14)
            head(-.62 + k, .13, .02, 4 * math.sin(w + 2))
        tail([(.6, y + .02, 0), (.84, y + .1 + .05 * math.sin(w), -.02), (1.05, y + .02 + .08 * math.sin(w + 1), 0), (1.2, y + .13 + .09 * math.sin(w + 2), .02)])


def sniff(k):
    for z, m in ((-.13, 'fleshD'), (.13, 'furAsh')):
        leg(-.24, .3, z, -4, .28, m)
        leg(.36, .32, z, 14, .3, m)
    fuse('furAsh', (.32, .39, 0, (.34, .3, .27)), (.0, .41, 0, (.3, .26, .24)), (-.22, .39 + k * .03, 0, (.24, .22, .21)), voxel=.024, amp=.035, freq=8)
    fuse('furCream', (.04, .24, .06, (.34, .1, .17)), voxel=.02)
    scarf(-.33, .47 + k * .03, 0, 14)
    head(-.5, .58 + k * .05, .02, 2 - 17 * k, ears=k * .6)
    tail([(.62, .36, 0), (.86, .2, 0), (1.02, .16, .02), (1.18, .26 + k * .1, .02)])


def eat(k):
    for z in (-.12, .14):
        ball(-.02, .035, z, (.17, .036, .06), 'fleshL')
    fuse('furAsh', (.2, .3, 0, (.33, .3, .28)), (.12, .52, 0, (.27, .28, .24)), (.02, .72, 0, (.2, .18, .19)), voxel=.024, amp=.035, freq=8)
    fuse('furCream', (-.04, .42, .06, (.15, .24, .18)), voxel=.02)
    scarf(.0, .78, 0, 58)
    head(-.13, .95 - k * .025, .02, 10 + k * 7)
    for z in (-.1, .13):
        tube([(-.02, .6, z), (-.18, .52, z + .05), (-.35, .68 + k * .02, z * .5 + .08)], .042, 'furAsh', r_end=.03)
        ball(-.37, .695 + k * .02, z * .5 + .09, (.045, .036, .04), 'fleshL')
    tail([(.48, .14, 0), (.76, .05, 0), (1.0, .1, .02), (1.14, .28, .02)])


def jump(_):
    for z, a, b, m in ((-.13, -62, 60, 'fleshD'), (.13, -40, 38, 'furAsh')):
        leg(-.2, .62, z, a, .3, m)
        leg(.36, .6, z, b, .32, m)
    with at(.06, .7, 0, rot=-7):
        fuse('furAsh', (.27, .02, 0, (.33, .29, .27)), (-.02, .07, 0, (.3, .26, .24)), (-.27, .02, 0, (.24, .22, .21)), voxel=.024, amp=.06, freq=10)
        scarf(-.38, .08, 0, 10)
        head(-.55, .16, .02, -8, ears=-1, wide=1.3)
    tail([(.6, .68, 0), (.78, .86, 0), (.84, 1.08, 0), (.98, 1.24, .02)])


POSES = {'run': run, 'sniff': sniff, 'eat': eat, 'jump': jump}


def rat(i):
    kind, k = FRAMES[i]
    POSES[kind](k)


def pipe():
    """The end of a drain, turned a little towards us so its dark mouth shows. The rat comes out of that mouth to the left."""
    with at(.0, .62, 0, ry=34):
        lathe([(.46, 2.4), (.46, 0), (.52, 0), (.52, 2.4)], 'gun', x=-.3, axis='x', bevel=.01)
        lathe([(.0, 2.3), (.45, 2.3), (.455, .04)], 'ink', x=-.3, axis='x')
        for x, r in ((-.26, .6), (.5, .57)):
            tor(x, 0, 0, r - .06, .075, 'copper', axis='x')
        for a in [math.tau * i / 9 + .2 for i in range(9)]:
            cyl(-.13, .56 * math.cos(a), .56 * math.sin(a), .045, .06, 'brass', axis='x', seg=6, bevel=.01)
        tube([(.1, .44, .36), (.16, .2, .52), (.13, -.1, .55), (.17, -.3, .5)], .035, 'leafD', r_end=.012)  # something grows on it
        for x, y, z, r in ((.12, .47, .3, .1), (.26, .5, .22, .075), (.02, .5, .24, .07)):
            ball(x, y, z, (r, r * .6, r), 'leafD')
