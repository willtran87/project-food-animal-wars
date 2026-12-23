"""Pilots fused into their frames: seven playable, four rivals. Builds art/pilots.blend and exports
assets/pilots/<id>.webp sprite sheets, without loss.

    blender -b --factory-startup -P tools/blender/pilots.py [-- --only hare] [--bench]

Sheet layout: one column per pose (POSES), row 0 faces right, row 1 faces left. 288 x 288 px per frame.
With --bench it makes assets/pilots/<id>-bench.webp instead: one row of what the pilot does while you pack (BENCH).
"""
import json
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import pixel  # noqa: E402
import random  # noqa: E402
from parts import *  # noqa: E402,F403
from models_haul import rope, tile  # noqa: E402
from models_galley import mould  # noqa: E402
from models_truffle import marbling, shroom, truffle  # noqa: E402
from models_citrus import wheel, zap  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
bpy.ops.wm.read_factory_settings(use_empty=True)
PILOTS = {}


def pilot(name):
    def deco(fn):
        PILOTS[name] = fn
        return fn
    return deco


def loose(kind, r):
    """A part of an eye that the poses can use: 'gaze' moves with the look, 'shut' is only there while the eye is closed."""
    e = pivot(kind)
    e['r'] = r
    return under(e)


def eye(x, y, z, r=.17, iris='brass', lid=None, white='white', skin=None):
    """Wet eye: sclera, iris with a darker ring, pupil, two highlights and an optional heavy lid."""
    ball(x, y, z - r * .1, (r * 1.14, r * 1.26, r * .5), 'ink')
    ball(x, y, z, (r, r * 1.12, r * .55), white)
    with at(x, y, z), loose('gaze', r):
        ball(r * .24, -r * .04, r * .3, (r * .7, r * .8, r * .32), 'ink')
        ball(r * .25, -r * .06, r * .37, (r * .58, r * .68, r * .3), iris)
        ball(r * .28, -r * .02, r * .52, (r * .34, r * .44, r * .2), 'ink')
        ball(r * .1, r * .3, r * .66, r * .2, 'gWhite', sub=3)
        ball(r * .46, -r * .3, r * .62, r * .1, 'gWhite', sub=3)
    with at(x, y, z), loose('shut', r):
        ball(0, 0, r * .3, (r * 1.08, r * 1.2, r * .72), skin or lid)
        tube([(-r * .92, -r * .1, r * .72), (-r * .1, -r * .5, r * 1.02), (r * .92, -r * .14, r * .72)], r * .13, 'ink')
    if lid:
        tube([(x - r * 1.05, y + r * .5, z + r * .1), (x - r * .1, y + r * 1.1, z + r * .42), (x + r * 1.05, y + r * .7, z + r * .1)], r * .36, lid)


def monocle(x, y, z, r, glow, rim='brass'):
    """Clamped-on targeting optic."""
    cyl(x, y, z - .06, r * 1.42, .16, 'dark', bevel=.03)
    for i in range(6):
        a = math.tau * i / 6 + .3
        cyl(x + r * 1.22 * math.cos(a), y + r * 1.22 * math.sin(a), z + .03, r * .15, .04, 'chrome', seg=6, bevel=.006)
    tor(x, y, z + .04, r * .98, r * .2, rim)
    ball(x, y, z + .03, (r * .9, r * .9, r * .42), glow)
    tor(x, y, z + .03 + r * .3, r * .5, r * .05, 'ink')
    ball(x, y, z + .05 + r * .36, r * .12, 'gWhite', sub=3)
    shine(x - r * .4, y + r * .42, z + .05 + r * .34, r * .2, r * .11, 38)
    with at(x, y, z + .05), loose('shut', r):  # a shutter in front of the glass
        ball(0, 0, 0, (r * .92, r * .92, r * .62), 'dark')
        for i in (-1, 0, 1):
            tube([(-r * (.8 - abs(i) * .16), i * r * .4, r * .4), (0, i * r * .4, r * .68), (r * (.8 - abs(i) * .16), i * r * .4, r * .4)], r * .07, 'steel')


def mouth(pts, z=None, r=.026):
    tube(pts, r, 'ink')


def exhaust(x, y, z, h, rot=0, m='gun', hot='gAmber', r=.12):
    with at(x, y, z, rot=rot):
        lathe([(r, 0), (r, h * .7), (r * 1.3, h * .76), (r * 1.3, h * .94), (r * .9, h)], m)
        for t in (.2, .45):
            tor(0, h * t, 0, r * 1.06, .022, 'brass', axis='y')
        with merged():
            for k in range(3):
                box(0, h * (.8 + k * .05), r * 1.28, r * 1.1, .018, .03, 'ink', bevel=0)
        cyl(0, h * .985, 0, r * .8, .03, hot, axis='y', bevel=.005)


def tank(x, y, z, fluid, h=.8, r=.2, rot=0):
    """Strapped-on fluid bottle with a gauge glass."""
    with at(x, y, z, rot=rot):
        vessel([(r * .7, 0), (r, r * .3), (r, h - r * .3), (r * .7, h)], 0, -h / 2, 0, fluid, .82, wall=.03)
        for s in (-1, 1):
            cyl(0, s * h * .42, 0, r * 1.12, .1, 'steel', axis='y', bevel=.02)
            bolts([(-r * .5, s * h * .42), (r * .5, s * h * .42)], r * 1.02, .03, 'brass')
        cyl(0, h / 2 + .06, 0, r * .36, .14, 'brass', axis='y', bevel=.02)


def arm(shell, tip, glow, r=.2, L=1.0):
    """Shoulder cannon: receiver, shrouded barrel, muzzle, feed hose."""
    poly([(-.36, -.24), (-.36, .2), (-.22, .32), (.2, .32), (.32, .2), (.32, -.24), (.18, -.32), (-.22, -.32)], 0, .46, shell, x=-.12, bevel=.07)
    seam([(-.27, -.18), (-.27, .15), (-.17, .23), (.15, .23), (.23, .15), (.23, -.18), (.13, -.23), (-.17, -.23)], .235, x=-.12)
    cyl(-.12, .0, .26, .15, .08, 'dark', bevel=.02)
    bolts([(-.12, 0)], .32, .08, 'brass')
    screws([(-.33, .17), (.06, .17), (-.33, -.17), (.06, -.17)], .24, .028, 'chrome')
    barrel(.16, L - .1, 0, .02, r, 'gun', bands=(.3, L * .62), band=tip, muzzle=tip, glow=glow, bore=.66)
    with merged():
        for k in range(4):
            box(.4 + k * .07, 0, r * .98 + .02, .03, r * 1.1, .05, 'ink', bevel=.008)
    box(.32, r + .12, .04, .5, .07, .1, 'dark', bevel=.02)
    ball(.55, r + .15, .06, .045, glow)
    hose([(-.3, -.26, .16), (-.12, -.5, .2), (.24, -.46, .2), (.4, -.2, .16)], .05)


# ------------------------------------------------------------------ chassis
def bulwark(shell, trim, glow, tip='brass', stripe='ink'):
    """Wide, low siege frame on hydraulic legs. Returns (body, weapon mount)."""
    for sx, z, far in ((-.78, -.25, 1), (.72, .28, 0)):
        d1, d2 = ('dark', 'gun') if far else ('gun', 'steel')
        with at(sx, 0, z):
            poly([(-.3, .34), (.26, .34), (.3, -.1), (.16, -.36), (-.2, -.36), (-.34, -.06)], 0, .44, d1, y=-1.38, bevel=.07)
            poly([(-.24, .24), (.2, .24), (.23, -.05), (.1, -.24), (-.15, -.24), (-.27, -.03)], .22, .08, shell, y=-1.34, bevel=.03)
            cyl(-.02, -1.62, .2, .19, .3, d2, bevel=.04)
            bolts([(-.02, -1.62)], .37, .09, 'brass')
            for px in (-.17, .17):
                cyl(px, -1.72, .08, .055, .56, 'chrome', axis='y')
                cyl(px, -1.52, .08, .085, .22, d2, axis='y', bevel=.02)
            poly([(-.56, -.24), (.66, -.24), (.68, -.1), (.52, .1), (.24, .26), (-.36, .26), (-.54, .06)], .06, .72, shell, y=-2.02, bevel=.07)
            poly([(-.32, -.02), (.2, -.02), (.3, .06), (.14, .17), (-.26, .17)], .43, .05, trim, y=-2.02, bevel=.02)
            seam([(-.46, -.12), (.56, -.12), (.44, .06), (.2, .19), (-.3, .19), (-.45, .03)], .425, y=-2.02)
            screws([(-.4, -2.05), (.42, -2.06)], .435, .032, 'chrome')
            for px in (.12, .36, .58):
                poly([(-.09, -.13), (.09, -.13), (.09, .02), (0, .09), (-.09, .02)], .42, .14, trim, x=px, y=-2.13, bevel=.025)
            box(.04, -2.27, .06, 1.16, .08, .7, 'rubber', bevel=.025)
            with merged():
                for k in range(8):
                    box(-.48 + k * .15, -2.29, .4, .06, .07, .06, 'ink', bevel=.01)
            hose([(-.36, -1.98, .3), (-.48, -1.7, .3), (-.34, -1.36, .28)], .045, 'copper' if not far else 'dark', 'brass')
    with at(0, -.95):
        body = pivot('body')
    with under(body):
        box(0, .1, .1, 2.24, .96, .86, 'dark', bevel=.18)
        exhaust(-1.12, .34, -.2, .72, 14)
        exhaust(-.86, .42, -.25, .72, 8)
        cyl(0, -.44, .1, .4, .3, 'gun', axis='y', bevel=.05)
        hull = [(-1.2, .62), (1.1, .62), (1.32, .2), (1.05, -.42), (-1.05, -.42), (-1.32, .1)]
        poly(hull, .5, .36, shell, bevel=.09)
        seam([(px * .92, py * .84 + .015) for px, py in hull], .683, r=.016)
        for px in (-.82, .86):  # vertical panel breaks
            tube([(px, .5, .684), (px * .96, -.33, .684)], .013, 'ink', smooth=False)
        bolts([(-1.0, .46), (-1.12, .1), (-.93, -.27), (1.0, .46), (1.1, .18), (.93, -.27)], .7, .05, 'chrome')
        grille = [(-.5, .42), (.6, .42), (.72, .12), (.5, -.26), (-.42, -.26), (-.6, .1)]
        poly(grille, .72, .12, trim, bevel=.035)
        poly([(px * .82 + .01, py * .8 + .015) for px, py in grille], .765, .05, 'ink', bevel=.01)
        with merged():
            for k in range(5):
                box(-.29 + k * .17, .08, .8, .07, .44, .03, glow, rot=-6, bevel=.012)
        with merged():
            for k in range(6):
                box(-.38 + k * .17, .08, .83, .045, .48, .06, 'steel', rot=-6, bevel=.012)
        screws([(-.48, .32), (.58, .32), (.44, -.18), (-.36, -.18)], .79, .03, 'chrome')
        poly([(-.96, -.3), (-.5, -.3), (-.46, -.4), (-.98, -.4)], .69, .03, stripe, bevel=0)
        gauge(-.72, .28, .69, .11, 'brass', a=80)
        box(-1.0, -.12, .69, .2, .12, .03, glow, bevel=.012)
        chevrons(.93, -.05, .69, .22, .3, 2, stripe)
        with merged():  # skirt plates
            for k in range(5):
                poly([(-.19, .07), (.19, .07), (.16, -.11), (-.16, -.11)], .52, .2, 'gun', x=-.8 + k * .4, y=-.46, bevel=.03)
        tube([(-1.12, .64, .56), (0, .68, .64), (1.06, .64, .56)], .06, 'steel')
        with at(1.15, .55, .7):
            gun = pivot('weapon')
        with under(gun):
            arm(shell, tip, glow)
    return body, gun


def nightwing(shell, trim, glow, membrane, tip='chrome'):
    """Hovering interceptor with a pair of articulated wings."""
    with at(0, -.35):
        body = pivot('body')
    wings = []
    with under(body):
        for s in (-1, 1):
            with at(s * .55, .1, -.3 if s < 0 else -.2, s=.94):
                w = pivot('wingL' if s < 0 else 'wingR')
            wings.append(w)
            with under(w):
                out = [(0, .16), (s * .34, .56), (s * .7, .95), (s * 1.25, 1.18), (s * 1.8, 1.25), (s * 1.66, .98), (s * 1.62, .7), (s * 1.74, .4), (s * 1.75, .1), (s * 1.48, .22), (s * 1.25, .12), (s * 1.22, -.2), (s * 1.15, -.5), (s * .92, -.24), (s * .72, -.18), (s * .58, -.4), (s * .4, -.62), (s * .16, -.4), (0, -.3)]
                poly(out, -.05, .06, membrane, bevel=.018)
                bones = ([(0, .1, .1), (s * .7, .9, .14), (s * 1.25, 1.12, .12), (s * 1.8, 1.22, .06)], [(s * .7, .9, .12), (s * 1.3, .62, .1), (s * 1.74, .12, .04)], [(s * .7, .9, .12), (s * 1.0, .3, .1), (s * 1.15, -.48, .04)], [(s * .5, .66, .1), (s * .5, .0, .08), (s * .4, -.6, .03)])
                for k, pts in enumerate(bones):
                    tube(pts, .07 if k == 0 else .05, shell, r_end=.022)
                    if k:
                        q = path(pts)
                        for t in (.35, .65):
                            v = q[int(len(q) * t)]
                            cyl(v.x, v.y, v.z + .02, .06, .06, 'dark', bevel=.012)
                for a, b in (((s * .95, .62), (s * 1.5, .5)), ((s * .7, .5), (s * 1.04, .05)), ((s * .2, .2), (s * .48, .2))):  # stretched skin
                    tube([(a[0], a[1], -.015), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .05, -.012), (b[0], b[1], -.015)], .014, 'ink', r_end=.006)
                cyl(s * .7, .9, .16, .15, .16, 'steel', bevel=.03)
                lens(s * .7, .9, .25, .07, glow, 'brass')
                cyl(0, .05, .1, .15, .2, 'dark', bevel=.03)
                bolts([(0, .05)], .22, .07, 'brass')
                for k, (x0, y0, a) in enumerate(((1.76, 1.2, -52), (1.72, .1, -120), (1.14, -.5, -168))):  # blade tips
                    with at(s * x0, y0, .02, rot=s * a):
                        ground([(-.07, -.1), (-.06, .14), (.0, .34)], [(.07, -.1), (.07, .12), (.004, .345)], 0, .05, trim, tip)
        for s in (-1, 1):  # talons
            tube([(s * .3, -.7, .1), (s * .52, -1.0, .2), (s * .42, -1.32, .3)], .1, 'gun')
            cyl(s * .5, -1.0, .26, .13, .16, 'steel', bevel=.03)
            bolts([(s * .5, -1.0)], .36, .06, 'brass')
            cyl(s * .42, -1.34, .3, .14, .16, 'dark', bevel=.03)
            for d in (-.15, 0, .15):
                tube([(s * .42 + d * .6, -1.38, .34), (s * .42 + d * 1.3, -1.52, .42), (s * .42 + d * 1.1, -1.7, .36)], .055, 'chrome', r_end=.01)
            cyl(s * .3, -.82, .22, .035, .4, 'chrome', axis='y', rot=s * 24)
        lathe([(.24, .56), (.38, .5), (.44, .2), (.4, -.1), (.3, -.2)][::-1], 'dark', y=-1.0, z=-.02)
        for h in (-.02, .2, .4):
            tor(0, -1.0 + h, -.02, .43 - abs(h - .2) * .16, .03, 'copper', axis='y')
        flame(0, -1.44, .95, -.16, 180)
        keel = [(-.62, .1), (.62, .1), (.5, -.3), (.2, -.5), (-.2, -.5), (-.5, -.3)]
        poly(keel, .16, .4, shell, y=-.42, bevel=.07)
        seam([(px * .84, py * .82) for px, py in keel], .365, y=-.42)
        vent(0, -.72, .37, .34, .2, 3)
        bolts([(-.44, -.5), (.44, -.5), (-.3, -.72), (.3, -.72)], .375, .035, 'chrome')
        with at(.7, -.42, .5):
            gun = pivot('weapon')
        with under(gun):
            with at(s=.74):
                arm(trim, 'steel', glow, .17, .95)
    return body, gun, wings


def tidewalker(shell, trim, glow, tip='brass'):
    """Rounded pressure hull on long stabiliser legs."""
    for sx, z, far in ((-1.3, -.2, 1), (-.5, .2, 0), (.6, -.2, 1), (1.35, .2, 0)):
        m = 'dark' if far else trim
        tube([(sx * .6, -1.02, z), (sx * .9, -1.12, z + .1), (sx * 1.12, -1.32, z + .16)], .14, m)
        tube([(sx * 1.12, -1.32, z + .16), (sx * 1.1, -1.7, z + .14), (sx * 1.05, -2.08, z + .1)], .1, m, r_end=.075)
        cyl(sx * 1.12, -1.32, z + .24, .17, .2, 'gun' if far else 'steel', bevel=.035)
        bolts([(sx * 1.12, -1.32)], z + .37, .075, 'brass')
        s = 1 if sx > 0 else -1
        cyl(sx * 1.08 + s * .12, -1.7, z + .12, .032, .56, 'chrome', axis='y')
        cyl(sx * 1.08 + s * .12, -1.52, z + .12, .05, .24, 'gun', axis='y', bevel=.012)
        for h in (-1.86, -1.94):
            tor(sx * 1.07, h, z + .11, .1, .02, 'copper', axis='y')
        lathe([(.36, 0), (.36, .06), (.24, .16), (.12, .22)], 'gun', x=sx * 1.06, y=-2.28, z=z + .1)
        tor(sx * 1.06, -2.25, z + .1, .355, .035, 'rubber', axis='y')
        rivets([(sx * 1.06 + k * .14, -2.18) for k in (-1, 0, 1)], z + .1 + .3, .025, 'brass')
    with at(0, -.8):
        body = pivot('body')
    with under(body):
        lathe([(.3, -.72), (.8, -.6), (1.18, -.3), (1.34, .04), (1.2, .34), (.9, .56), (.6, .66)], shell, y=.1, soft=True, seg=88)
        with at(0, .1, 0, rx=8):
            tor(0, .04, 0, 1.33, .1, trim, axis='y')
            for k in range(13):
                a = math.radians(-78 + k * 13)
                x_, z_ = 1.42 * math.sin(a), 1.42 * math.cos(a)
                ball(x_, .04, z_, .035, 'chrome', sub=3)
        for a in (-52, -26, 26, 52):  # hull ribs
            t = math.radians(a)
            tube([(.84 * math.sin(t), -.46, .84 * math.cos(t)), (1.2 * math.sin(t), -.2, 1.2 * math.cos(t)), (1.33 * math.sin(t), .06, 1.33 * math.cos(t))], .02, 'ink')
        with at(0, -.24, 1.16, rx=26):
            lens(0, 0, 0, .23, glow, 'brass', 8)
        for s in (-1, 1):
            with at(s * .74, -.2, .98, ry=s * 36, rx=18):
                cyl(0, 0, 0, .13, .1, 'steel', bevel=.025)
                ball(0, 0, .04, (.09, .09, .05), 'gAmber' if s < 0 else glow)
        hose([(-1.0, .3, .8), (-1.2, -.1, .9), (-.86, -.42, .9)], .055, 'copper', 'brass')
        with at(1.05, .1, .75):
            gun = pivot('weapon')
        with under(gun):
            with at(s=.86):
                arm(trim, tip, glow, .19, .95)
    return body, gun


def emberline(shell, trim, glow, tip='brass'):
    """Crouched sprinter on two sprung legs, with a jet at the end of its tail."""
    for sx, z, far in ((-.74, -.3, 1), (.6, .3, 0)):
        d1, d2, food = ('dark', 'gun', 'redD') if far else ('gun', 'steel', 'pepper')
        hip, knee, hock, toe = (sx, -.72), (sx + .5, -1.3), (sx - .3, -1.72), (sx + .06, -2.2)
        with at(0, 0, z):
            fuse(food, ([(*hip, 0), ((hip[0] + knee[0]) / 2 + .1, (hip[1] + knee[1]) / 2 + .12, .06), (*knee, 0)], .3, .15), voxel=.03)  # thigh: one fat pepper
            tube([(*knee, .02), ((knee[0] + hock[0]) / 2 + .02, (knee[1] + hock[1]) / 2 - .06, .02), (*hock, .02)], .13, d1, r_end=.1)
            tube([(knee[0] - .02, knee[1] - .1, .16), (hock[0] + .1, hock[1] - .06, .16)], .06, food, r_end=.04)
            cyl((knee[0] + hock[0]) / 2 + .02, (knee[1] + hock[1]) / 2 + .13, .06, .045, .56, 'chrome', axis='y', rot=-62)
            tube([(*hock, .02), (*toe, .04)], .12, d2, r_end=.09)
            poly([(-.3, .2), (.2, .26), (.34, .0), (.16, -.2), (-.18, -.12)], .28, .1, shell, x=hip[0] + .16, y=hip[1] - .1, rot=-42, bevel=.03)
            seam([(-.2, .13), (.14, .17), (.23, .01), (.11, -.12), (-.12, -.06)], .335, x=hip[0] + .16, y=hip[1] - .1, rot=-42)
            poly([(-.12, .2), (.14, .14), (.12, -.16), (-.1, -.24)], .2, .1, shell, x=(hock[0] + toe[0]) / 2 + .02, y=(hock[1] + toe[1]) / 2, rot=30, bevel=.025)
            for x, y, r in ((*knee, .17), (*hock, .13)):
                cyl(x, y, .16, r, .2, d2, bevel=.035)
                cyl(x, y, .27, r * .62, .05, trim, bevel=.012)
                bolts([(x, y)], .31, r * .36, 'brass')
            for dx, dy, dz in ((-.36, -.02, .12), (.16, -.07, .3), (.44, -.03, .14), (.6, .02, -.1)):  # splayed toes on sticky pads
                tube([(*toe, .06), (toe[0] + dx * .6, toe[1] + .04, .08 + dz * .6), (toe[0] + dx, toe[1] + dy, .08 + dz)], .07, food if dz > .2 else d2)
                lathe([(.17, 0), (.19, .05), (.14, .12), (.05, .15)], shell, x=toe[0] + dx, y=-2.33, z=.08 + dz)
                tor(toe[0] + dx, -2.31, .08 + dz, .175, .03, 'rubber', axis='y')
            for k in range(4):  # stem that grips the pepper at the hip
                a = math.radians(-100 + k * 38)
                tube([(*hip, .24), (hip[0] + .2 * math.cos(a), hip[1] + .2 * math.sin(a), .3), (hip[0] + .36 * math.cos(a), hip[1] + .36 * math.sin(a), .22)], .06, 'leafD' if far else 'leaf', r_end=.015)
    with at(0, -.35):
        body = pivot('body')
    with under(body):
        with at(-.75, -.12, -.12):  # tail: peppers on a steel spine, bound with iron, and the jet
            tail = [(0, 0, 0), (-.5, -.2, 0), (-1.0, -.12, 0), (-1.36, .24, 0), (-1.5, .72, 0), (-1.36, 1.16, 0)]
            q = path(tail, 6)
            n = len(q) - 1
            fuse('pepper', *[(p.x, p.y, 0, .27 - .13 * i / n + .028 * math.sin(i * 1.25)) for i, p in enumerate(q)], voxel=.03)
            for i in range(3, n - 1, 5):
                t, r = q[i + 1] - q[i - 1], .28 - .13 * i / n
                a = math.degrees(math.atan2(t.y, t.x))
                with at(q[i].x, q[i].y, 0, rot=a):
                    tube([(0, -r * 1.06, .02), (0, -r * .6, r * .9), (0, r * .6, r * .9), (0, r * 1.06, .02)], .055, 'gun')
                    rivets([(0, r * .4), (0, -r * .4)], r * 1.02 + .02, .024, 'brass')
            with at(-1.33, 1.22, 0, rot=-18):
                lathe([(.13, -.14), (.2, -.06), (.2, .14), (.26, .22), (.26, .36), (.18, .42)], 'gun')
                tor(0, .04, 0, .215, .03, 'brass', axis='y')
                for s in (-1, 1):
                    poly([(s * .16, -.02), (s * .46, .2), (s * .42, .46), (s * .2, .3)], .0, .08, shell, bevel=.02)
                cyl(0, .4, 0, .15, .05, glow, axis='y', bevel=.01)
                flame(0, .5, .8, .06, 0)
        hull = [(-.98, .3), (-.3, .62), (.7, .58), (1.12, .18), (.98, -.26), (.3, -.52), (-.62, -.46), (-1.04, -.1)]
        poly(hull, 0, .86, 'dark', bevel=.16)
        poly([(px * .97, py * .96) for px, py in hull], .42, .14, trim, bevel=.05)
        poly([(-.94, .24), (-.28, .56), (.66, .52), (1.02, .18), (.72, .04), (-.6, .02), (-.96, -.02)], .53, .14, shell, bevel=.05)  # back plate
        seam([(-.84, .2), (-.26, .47), (.6, .43), (.86, .18), (.66, .11), (-.56, .1), (-.86, .06)], .605)
        fuse('pepper', ([(-.8, -.16, .5), (-.2, -.26, .6), (.5, -.2, .56)], .17, .1), ([(-.62, -.36, .44), (.0, -.44, .52), (.56, -.36, .46)], .13, .07), voxel=.026)  # belly
        for x in (-.44, .16):
            tube([(x + .05, -.06, .56), (x, -.26, .74), (x + .04, -.5, .5)], .05, 'gun', flat=.6)
            rivets([(x + .01, -.26)], .77, .028, 'brass')
        cyl(.76, -.12, .52, .2, .14, 'dark', bevel=.03)  # firebox
        lens(.76, -.12, .6, .14, glow, 'brass', 6)
        box(-.5, .22, .62, .3, .1, .03, glow, rot=14, bevel=.012)
        with merged():
            for k in range(3):
                box(-.6 + k * .1, .195 + k * .025, .64, .035, .14, .04, 'ink', rot=14, bevel=.006)
        chevrons(.24, .27, .615, .3, .13, 3, 'gun')
        bolts([(-.78, .14), (.72, .24), (.42, .44), (-.24, .44)], .62, .04, 'chrome')
        for k, (x, h) in enumerate(((-.86, .5), (-.62, .62), (-.38, .56))):  # chimneys, with their pilot lights on
            with at(x, .36 + k * .1, -.16 - .02 * k, rot=16 - k * 3):
                exhaust(0, 0, 0, h, 0, 'gun', glow, .1)
                flame(0, h + .04, .4, .04, 0, core=False)
        hose([(.5, -.42, .5), (.86, -.52, .5), (1.04, -.2, .5)], .05, 'copper', 'brass')
        with at(.98, .12, .72):
            gun = pivot('weapon')
        with under(gun):
            with at(s=.86):
                arm(shell, tip, glow, .19, .95)
    return body, gun


# ------------------------------------------------------------------ pilots
def longhaul(shell, trim, glow, tip='steel'):
    """Rangy courier on long spring legs: dried meat for thighs, pressed grain for plates, and everything it owns on a frame behind it."""
    for sx, z, far in ((-.52, -.32, 1), (.42, .3, 0)):
        d1, d2 = ('dark', 'gun') if far else ('gun', 'steel')
        hip, knee, hock, toe = (sx, -.52), (sx + .62, -1.0), (sx - .24, -1.62), (sx + .02, -2.16)
        with at(0, 0, z):
            for k, (o, r) in enumerate(((.17, .13), (0, .17), (-.17, .12))):  # thigh: three strands of dried meat
                tube([(hip[0] - o * .5, hip[1] + o * .9, .02), ((hip[0] + knee[0]) / 2 + .1 - o * .5, (hip[1] + knee[1]) / 2 + .12 + o * 1.1, .1 + .05 * (k == 1)), (knee[0] - .02, knee[1] + o * .5, .03)], r, 'jerky', r_end=r * .62)
            rope([(sx + .2, -.46, .12), (sx + .3, -.62, .3), (sx + .24, -.9, .14)], .035)
            tube([(*knee, .02), (*hock, .02)], .1, d1, smooth=False)
            c, L = ((knee[0] + hock[0]) / 2, (knee[1] + hock[1]) / 2), math.hypot(knee[0] - hock[0], knee[1] - hock[1])
            with at(c[0], c[1], .08, rot=math.degrees(math.atan2(knee[1] - hock[1], knee[0] - hock[0])) - 90):  # the spring that makes it jump
                helix(0, -L * .3, L * .3, 0, .19, .045, 5, 'chrome')
                for t in (-1, 1):
                    cyl(0, t * L * .33, 0, .23, .08, d2, axis='y', bevel=.02)
            tube([(*hock, .02), (*toe, .04)], .12, d2, r_end=.09)
            tube([(hock[0] - .13, hock[1] - .02, .1), (toe[0] - .16, toe[1] + .12, .1)], .045, 'chrome', smooth=False)
            poly([(-.13, .3), (.1, .26), (.14, -.18), (0, -.3), (-.12, -.2)], .2, .1, shell if far else 'sand', x=(hock[0] + toe[0]) / 2 + .04, y=(hock[1] + toe[1]) / 2 + .02, rot=22, bevel=.025)
            for x, y, r in ((*knee, .17), (*hock, .15)):
                cyl(x, y, .16, r, .22, d2, bevel=.035), cyl(x, y, .28, r * .62, .05, trim, bevel=.012), bolts([(x, y)], .32, r * .36, 'brass')
            poly([(-.34, -.1), (-.3, .1), (.0, .17), (.5, .1), (.74, -.02), (.74, -.1)], .12, .34, shell if not far else 'dark', x=toe[0] + .02, y=-2.22, bevel=.05)  # long flat foot
            seam([(-.22, -.03), (-.2, .06), (.02, .11), (.44, .05), (.6, -.03)], .295, x=toe[0] + .02, y=-2.22)
            box(toe[0] + .16, -2.33, .12, 1.0, .06, .38, 'rubber', bevel=.015)
            if not far:
                chevrons(toe[0] + .42, -2.2, .3, .26, .09, 3, 'gAmber')
            poly([(-.3, .24), (.22, .3), (.38, .06), (.22, -.22), (-.24, -.2)], .26, .1, shell, x=hip[0] + .06, y=hip[1] + .06, rot=-34, bevel=.03)
            tile(hip[0] + .13, hip[1] - .0, .32, .36, .34, -34, (3, 3), .08)
    with at(0, -.3):
        body = pivot('body')
    with under(body):
        # cargo frame, slung low behind
        with at(-1.12, -.16, -.1, rot=4):
            for y in (-.56, .62):
                tube([(.5, y * .8, .3), (-.54, y, .3), (-.62, y * .5, .3)], .045, 'gun'), tube([(.5, y * .8, -.3), (-.54, y, -.3)], .045, 'dark')
            tube([(-.56, -.56, .3), (-.6, .62, .3)], .045, 'gun', smooth=False)
            for y, r, m in ((.4, .25, 'olive'), (-.02, .2, 'suede')):  # bedrolls
                cyl(-.1, y, .08, r, .86, m, axis='x', bevel=.06)
                for x in (-.4, .2):
                    tor(-.1 + x, y, .08, r + .015, .03, 'leather', axis='x')
                for t in (.45, .75):
                    tor(.33, y, .08, r * t, .014, 'cream', axis='x')
            box(-.12, -.4, .1, .76, .34, .5, 'wood', bevel=.03)  # crate
            for x in (-.44, .2):
                box(x, -.4, .12, .08, .36, .52, shell, bevel=.012)
            cyl(-.12, -.4, .36, .11, .02, 'pCream', bevel=.004), poly(star_pts(.08, .034), .375, .015, 'pepper', x=-.12, y=-.4, bevel=.002)
            rope([(-.5, .66, .2), (-.3, .3, .36), (-.36, -.1, .36), (-.5, -.56, .3)], .04), rope([(.14, .66, .2), (.24, .3, .36), (.2, -.1, .36), (.1, -.56, .34)], .04)
            with at(-.62, -.1, .34, rot=-4):  # a tin mug and a lamp swing from it
                lathe([(.09, -.28), (.1, -.27), (.12, -.06), (.13, -.05)], 'foil'), tor(-.14, -.16, 0, .07, .02, 'foil'), tor(0, -.06, 0, .12, .014, 'steel', axis='y'), tube([(0, .06, 0), (0, -.06, .02)], .018, 'leather')
            tube([(-.6, -.46, .3), (-.52, -.6, .3), (-.44, -.58, .3), (-.44, -.7, .3)], .026, 'gun')
            lathe([(.05, 0), (.1, .03), (.1, .2), (.05, .24)], glow, x=-.44, y=-.98, z=.3), tor(-.44, -.74, .3, .05, .014, 'gun'), cyl(-.44, -.99, .3, .11, .04, 'gun', axis='y', bevel=.01), cyl(-.44, -.75, .3, .09, .04, 'gun', axis='y', bevel=.01)
        hull = [(-.82, .2), (-.4, .56), (.5, .6), (1.02, .3), (.96, -.2), (.4, -.5), (-.46, -.42), (-.84, -.14)]
        poly(hull, 0, .8, 'dark', bevel=.16)
        poly([(px * .97, py * .96) for px, py in hull], .39, .14, trim, bevel=.05)
        poly([(-.76, .18), (-.38, .5), (.46, .54), (.94, .28), (.9, .04), (.2, .1), (-.5, -.02), (-.78, -.02)], .5, .14, shell, bevel=.05)
        seam([(-.66, .15), (-.34, .41), (.42, .44), (.82, .24), (.8, .12), (.2, .18), (-.46, .06), (-.66, .06)], .575)
        for pts, r in (([(-.7, -.12, .46), (-.2, -.1, .54), (.36, -.02, .5)], .1), ([(-.62, -.26, .44), (-.1, -.26, .52), (.46, -.16, .48)], .11), ([(-.44, -.4, .4), (.0, -.42, .46), (.5, -.32, .42)], .09)):  # ribs of dried meat
            tube(pts, r, 'jerky', r_end=r * .7)
        tile(-.4, -.24, .6, .4, .34, 6, (3, 3), .09)
        poly([(-.2, -.13), (.18, -.17), (.22, .12), (-.16, .16)], .585, .03, 'foil', x=.08, y=-.3, rot=-8, bevel=.008)
        rivets([(.2, -.42), (.26, -.2), (-.08, -.18), (-.1, -.4)], .605, .024, 'brass')
        chevrons(.32, .31, .585, .34, .14, 3, 'gAmber')
        box(-.32, .27, .585, .24, .08, .03, glow, rot=20, bevel=.012)
        bolts([(-.6, .1), (.72, .2), (.48, .44), (-.26, .4)], .59, .04, 'chrome')
        cyl(.8, -.14, .48, .2, .16, 'dark', bevel=.03), lens(.8, -.14, .57, .14, glow, 'steel', 6)
        for x, y, h, a in ((-.62, .42, .95, 16), (-.44, .5, .74, 10)):  # whip aerials
            with at(x, y, -.1, rot=a):
                cyl(0, .06, 0, .07, .14, 'gun', axis='y', bevel=.02), tube([(0, .1, 0), (0, h * .6, 0), (.05, h, 0)], .024, shell, r_end=.012), ball(.05, h, 0, .035, glow)
        hose([(.46, -.36, .46), (.86, -.5, .46), (1.02, -.2, .48)], .05, 'rubber', 'steel')
        with at(.98, .1, .72):
            gun = pivot('weapon')
        with under(gun):
            with at(s=.86):
                arm(shell, tip, glow, .18, 1.02)
    return body, gun


def rootbreaker(shell, trim, glow, tip='iron'):
    """A fortress on tracks: a tusked plough in front, truffle for shoulders, and tanks of rot fermenting on its back."""
    def track(z, far):
        d1, d2 = ('ink', 'ironD') if far else ('ironD', 'iron')
        with at(-.14, -1.86, z):
            wheels = ((-1.02, .03, .27), (-.56, -.18, .2), (0, -.18, .2), (.56, -.18, .2), (1.02, .06, .27))
            loop = [(-1.02 + .3 * math.cos(a), .03 + .3 * math.sin(a)) for a in (math.radians(v) for v in range(90, 226, 15))]
            loop += [(x, -.41) for x in (-.8, -.6, -.4, -.2, 0, .2, .4, .6, .8)] + [(1.02 + .3 * math.cos(a), .06 + .3 * math.sin(a)) for a in (math.radians(v) for v in range(-55, 91, 15))]
            loop += [(x, .35 - .035 * math.sin((x + 1) * 5) ** 2) for x in (.8, .6, .4, .2, 0, -.2, -.4, -.6, -.8)]
            poly(loop, -.02, .5, 'ink', bevel=.03)
            q = spaced([Vector((x, y, 0)) for x, y in loop + loop[:1]], .135)
            with merged():
                for a, b in zip(q, q[1:]):
                    m, t = (a + b) / 2, math.degrees(math.atan2(b.y - a.y, b.x - a.x))
                    box(m.x, m.y, .0, .112, .1, .56, d2, rot=t, bevel=.02)
            for x, y, r in wheels:
                cyl(x, y, .24, r, .14, d1, bevel=.03), tor(x, y, .3, r * .8, .03, d2), cyl(x, y, .32, r * .42, .07, trim if not far else d2, bevel=.02), bolts([(x, y)], .37, r * .22, 'brass')
                rivets([(x + r * .6 * math.cos(k), y + r * .6 * math.sin(k)) for k in (.3, 1.35, 2.4, 3.44, 4.5, 5.55)], .315, .022, 'steel')
            for x in (-.3, .28):  # return rollers
                cyl(x, .2, .22, .1, .12, d1, bevel=.02)
            if not far:  # skirt armour
                poly([(-1.12, .36), (1.02, .4), (.94, .14), (.5, .08), (.34, .16), (-.22, .14), (-.36, .04), (-.96, .1)], .34, .08, shell, bevel=.025)
                screws([(-.98, .27), (-.42, .2), (.2, .27), (.86, .29)], .39, .032, 'chrome'), chevrons(-.08, .27, .386, .36, .11, 3, 'gAmber'), chevrons(.62, .27, .386, .22, .1, 2, 'gAmber')
                mould(-1.0, .4, .36, .1, 3), mould(.9, .42, .36, .07, 5), mould(-.62, .08, .38, .06, 7)
    track(-.42, True), track(.3, False)
    # plough: a curved blade, teeth, and a tusk on either side
    for z, m, far in ((-.34, 'ironD', 1), (.36, shell, 0)):
        with at(1.18, -1.86, z):
            tube([(-.42, .2, .1), (-.1, .16, .1), (.14, .0, .1)], .075, 'chrome', smooth=False), cyl(-.42, .2, .12, .12, .2, 'iron', bevel=.03), bolts([(-.42, .2)], .235, .05, 'brass')
            poly(soft([(.02, .5), (.17, .54), (.1, .24), (.12, -.08), (.28, -.34), (.5, -.44), (.46, -.48), (.12, -.46), (-.06, -.2), (-.1, .16)], 4), 0, .56, m, bevel=.04)
            for y, x in ((.34, .04), (.08, -.01), (-.2, .05)):
                box(x, y, .29, .09, .05, .02, trim, rot=-8, bevel=.006)
            cone(.5, -.46, .12, .07, .2, 'steel', rot=-104, seg=8), cone(.46, -.45, -.12, .07, .2, 'steel', rot=-104, seg=8)
            if not far:
                cyl(.02, .1, .36, .15, .16, 'iron', bevel=.03), tor(.02, .1, .44, .13, .025, 'brass')
                fuse('bone', ([(.04, .08, .42), (.32, .02, .5), (.5, .24, .5), (.5, .58, .44)], .115, .022), voxel=.02, amp=.015, freq=9)
                tube([(.2, .08, .56), (.4, .14, .58)], .01, 'boneD', r_end=.004), tube([(.3, .05, .59), (.47, .24, .58)], .008, 'boneD', r_end=.003)
    # the hull between the tracks, and the ring it all turns on
    poly([(-1.16, -1.62), (-1.06, -1.3), (-.74, -1.12), (.52, -1.12), (.92, -1.32), (1.04, -1.62)], -.05, .74, 'ironD', bevel=.07)
    poly([(-.94, -1.46), (-.86, -1.3), (-.64, -1.2), (.42, -1.2), (.72, -1.34), (.82, -1.46)], .34, .08, shell, bevel=.03)
    for x in (-.5, .3):
        vent(x, -1.34, .4, .3, .13, 3, frame='iron', slat='ironD', back=glow)
    bolts([(-.78, -1.36), (-.1, -1.3), (.62, -1.36)], .39, .04, 'brass')
    for x, y, a in ((-1.0, -1.18, 24), (-.88, -1.12, 8)):  # exhausts, bent back
        with at(x, y, .1, rot=a):
            tube([(0, -.1, 0), (-.05, .12, 0), (-.2, .2, 0)], .07, 'iron'), tube([(-.2, .2, 0), (-.25, .21, 0)], .085, 'rust', smooth=False)
    cyl(-.12, -1.06, 0, .66, .16, 'gun', axis='y', bevel=.04), tor(-.12, -1.02, 0, .64, .045, 'brass', axis='y')
    with at(-.1, -.36):
        body = pivot('body')
    with under(body):
        # what ferments on its back
        for x, y, z, r, h, a in ((-1.12, .34, -.3, .25, 1.0, 10), (-.76, .66, -.34, .31, 1.24, 4)):
            with at(x, y, z, rot=a):
                vessel([(r * .8, 0), (r, .08), (r, h - .12), (r * .7, h)], 0, -h / 2, 0, 'ferment', .8, m='gelatine', wall=.03)
                for t in (-.46, -.04, .4):
                    tor(0, h * t, 0, r * 1.04, .035, 'iron', axis='y')
                for s in (-50, 0, 50):
                    t = math.radians(s)
                    tube([(r * 1.05 * math.sin(t), -h * .46, r * 1.05 * math.cos(t)), (r * 1.05 * math.sin(t), h * .42, r * 1.05 * math.cos(t))], .02, 'iron', smooth=False)
                lathe([(r * .9, 0), (r * .8, .1), (r * .3, .16), (r * .28, .3)], shell, y=h * .46, z=0)
                for k in range(5):
                    ball(r * .5 * math.sin(k * 2.1), -h * .3 + k * h * .14, r * .8, .03 + .012 * (k % 2), 'gGreen', sub=3)
                tube([(0, h * .72, 0), (.06, h * .84, .04), (-.03, h * .96, .02), (.05, h * 1.08, 0)], .05, 'gGreen', r_end=.012)
        hose([(-1.1, .92, -.1), (-1.36, .62, .0), (-1.36, .1, .1), (-1.0, -.16, .2)], .055, 'rubber', 'brass')
        # hull: a hunched barrel of plates over black truffle
        poly([(-1.0, .22), (-.62, .62), (.3, .68), (.86, .4), (.9, -.24), (.5, -.72), (-.6, -.72), (-.98, -.3)], 0, .82, 'ironD', bevel=.16)
        for x, y, r, seed in ((-.72, .32, .36, 3), (-.4, -.42, .3, 5), (.68, -.3, .27, 8)):
            with at(x, y, .3):
                lump(0, 0, 0, (r, r * .92, r * .7), 'truffle', amp=.1, freq=5, sub=4), marbling(r * .72, r * .64, r * .72, .018, seed, 8)
        poly([(-.32, .48), (.4, .54), (.78, .28), (.72, -.08), (.42, -.5), (-.06, -.5), (-.36, -.08)], .46, .22, shell, bevel=.06)
        poly([(-.02, .34), (.34, .36), (.5, .14), (.38, -.3), (.08, -.32), (-.1, .04)], .58, .1, trim, bevel=.035)
        seam([(-.22, .4), (.36, .44), (.66, .24), (.62, -.06), (.36, -.42), (-.02, -.42), (-.26, -.06)], .575)
        vent(.2, .0, .64, .3, .26, 4, rot=-6, frame='iron', slat='ironD', back=glow)
        bolts([(-.2, .32), (.62, .2), (.34, -.42), (-.02, -.4)], .59, .042, 'brass')
        for i in range(13):  # gills breathe under the shoulder
            k = i / 12
            tube([(-1.0 + .7 * k, .0 + .05 * math.sin(k * 3.1), .5), (-1.06 + .74 * k, -.2 - .06 * math.sin(k * 3.1), .52), (-1.0 + .7 * k, -.34 - .05 * math.sin(k * 3.1), .4)], .03, 'gill', r_end=.014, flat=.6)
        poly([(-1.16, .06), (-1.02, .46), (-.58, .64), (-.18, .42), (-.2, .1), (-.6, -.02)], .5, .24, shell, bevel=.07)  # pauldron
        seam([(-1.03, .1), (-.92, .38), (-.58, .52), (-.29, .37), (-.3, .16), (-.6, .07)], .625), cyl(-.62, .3, .62, .17, .1, 'iron', bevel=.03), cyl(-.62, .3, .67, .1, .03, 'ink', bevel=.006)
        chevrons(-.94, .2, .628, .2, .13, 2, 'gAmber', slant=.5), screws([(-.34, .2), (-.5, .46), (-.88, .4)], .625, .032, 'chrome')
        for pts in ([(-.2, -.48, .5), (-.36, -.7, .5), (-.3, -.92, .4)], [(-.04, -.5, .5), (-.1, -.74, .5), (.02, -.96, .4)], [(.4, -.5, .46), (.5, -.72, .46), (.4, -.94, .36)], [(.12, -.5, .5), (.2, -.72, .5), (.14, -.9, .4)]):
            tube(pts, .045, 'gill', r_end=.012)
        shroom(-1.04, .5, .36, .62, 'cap', 16), shroom(-.88, .58, .36, .46, 'capP', -8), mould(.72, .42, .5, .11, 4), mould(-.24, .56, .56, .08, 9)
        with at(.86, .12, .66):
            gun = pivot('weapon')
        with under(gun):
            with at(s=.84):
                arm(shell, tip, glow, .22, 1.0)
    return body, gun


def livewire(shell, trim, glow, tip='copper'):
    """A floater: a ring of citrus cells holds it in the air, and its tail hangs through the middle."""
    with at(0, -.96, 0, rx=17):
        for a in range(180, 360, 30):  # the far side, seen through the ring
            with at(ry=a + 15):
                box(0, 0, 1.28, .62, .4, .16, 'navy', bevel=.03), box(0, -.02, 1.19, .4, .2, .04, glow, bevel=.01)
        lathe([(1.12, -.2), (1.2, -.27), (1.42, -.27), (1.5, -.2), (1.5, .2), (1.42, .27), (1.2, .27), (1.12, .2), (1.12, -.2)], 'navyE', seg=72, bevel=.02)
        tor(0, .28, 0, 1.3, .045, 'steel', axis='y'), tor(0, -.29, 0, 1.32, .05, 'copper', axis='y'), tor(0, -.33, 0, 1.18, .03, glow, axis='y')
        for k, a in enumerate(range(-75, 90, 30)):  # half a slice in every cell
            with at(ry=a):
                with at(0, 0, 1.49):
                    box(0, 0, 0, .64, .44, .06, 'ink', bevel=.03)
                    wheel(0, -.15, .06, .3, 5, 0, .08, a0=0, a1=180, pips=False)
                with at(ry=15), at(0, 0, 1.52):
                    poly([(-.09, -.3), (.09, -.3), (.12, 0), (.09, .32), (-.09, .32), (-.12, 0)], .02, .16, shell if k % 2 else trim, bevel=.03), bolts([(0, .2), (0, -.2)], .11, .035, 'brass')
                    cyl(0, -.36, -.06, .07, .12, 'porc', axis='y', bevel=.02), cyl(0, -.46, -.06, .04, .12, 'copper', axis='y', bevel=.01)
    for a, b, k in (((-1.14, -1.64), (-1.44, -2.38), 1), ((.3, -1.82), (.16, -2.4), 3), ((.72, -1.76), (.98, -2.36), 6), ((1.16, -1.6), (1.36, -2.3), 5)):
        zap(a, b, .9, .032, k, 7, .13, True)
    with at(0, -.1):
        body = pivot('body')
    with under(body):
        # trunk: a dark back and a lemon belly, down through the ring to the tail
        fuse('eelS', ([(.2, .74, .0), (-.24, .38, .02), (-.34, -.16, .04), (-.1, -.66, .02), (.06, -1.1, 0)], .4, .34), ([(.06, -1.1, 0), (.02, -1.6, .06), (-.26, -2.0, .1), (-.7, -2.1, .12), (-1.06, -1.9, .1)], .34, .075), voxel=.036)
        fuse('eelY', ([(.4, .6, .14), (.02, .3, .22), (-.1, -.16, .24), (.1, -.6, .2)], .27, .22), voxel=.032)
        fuse('eelY', ([(.12, -1.5, .22), (-.18, -2.04, .24), (-.66, -2.17, .2)], .16, .05), voxel=.026)
        poly(soft([(-.12, -.04), (-.1, .26), (.06, .5), (.16, .3), (.12, .04)], 4), .12, .06, 'pulp', x=-1.06, y=-1.86, rot=34, bevel=.02)  # tail fin
        for a in (-.08, .02, .1):
            tube([(-1.09, -1.8, .17), (-1.24 + a, -1.42 - abs(a) * .8, .165)], .012, 'pith', r_end=.005)
        for x, y, z in ((-.5, .2, .34), (-.6, -.02, .32), (-.62, -.24, .32), (-.52, -.44, .32), (-.16, -1.66, .3), (-.34, -1.86, .26), (-.56, -1.92, .24)):  # it senses with these
            ball(x, y, z, .035, glow, sub=3)
        # coil on its back
        with at(-.86, .1, -.16, rot=14):
            cyl(0, 0, 0, .3, .16, 'navyE', axis='y', bevel=.03), cyl(0, .42, 0, .15, .72, 'porc', axis='y', bevel=.02)
            for k in range(9):
                tor(0, .16 + k * .062, 0, .175, .032, 'copper', axis='y')
            cyl(0, .78, 0, .22, .07, 'navyE', axis='y', bevel=.02), tor(0, .92, 0, .2, .1, 'chrome', axis='y'), ball(0, .98, 0, .12, 'chrome'), ball(0, 1.1, 0, .06, glow)
            zap((-.04, 1.14), (-.3, 1.5), .06, .032, 7, 5, .12, True), zap((.06, 1.12), (.3, 1.36), .06, .028, 11, 4, .1)
        hose([(-.98, -.02, .1), (-1.12, -.4, .2), (-.8, -.62, .3), (-.5, -.5, .4)], .05, 'rubber', 'brass')
        # harness: plates over the chest, and the cell that feeds the gun
        tube([(-.72, .12, .1), (-.4, .3, .46), (.1, .26, .6), (.56, .06, .46)], .07, 'leather', flat=.6)
        poly([(-.6, .0), (-.34, .26), (.3, .3), (.72, .06), (.66, -.34), (.2, -.62), (-.28, -.56), (-.58, -.3)], .36, .3, 'navyE', bevel=.07)
        poly([(-.5, .0), (-.28, .2), (.26, .24), (.6, .04), (.4, -.02), (-.3, -.04)], .54, .12, trim, bevel=.04)
        poly([(-.52, -.08), (-.3, -.1), (-.18, -.46), (-.26, -.5), (-.5, -.28)], .54, .1, shell, bevel=.03), poly([(.62, -.04), (.42, -.08), (.34, -.4), (.24, -.54), (.58, -.32)], .54, .1, shell, bevel=.03)
        seam([(-.4, .03), (-.24, .14), (.24, .17), (.46, .05), (.34, .03), (-.26, .02)], .605)
        cyl(.08, -.26, .56, .27, .1, 'copper', bevel=.03), wheel(.08, -.26, .62, .22, 8, 10, .06, pips=False)
        for s in (-1, 1):
            tube([(.08 + s * .12, -.26, .7), (.08 + s * .2, -.1, .78), (.08 + s * .3, .02, .66)], .026, 'copper'), ball(.08 + s * .12, -.26, .7, .045, 'brass', sub=3)
        chevrons(-.02, .1, .62, .34, .1, 3, 'navyE'), bolts([(-.36, .06), (.42, .08), (-.42, -.2), (.52, -.22)], .61, .038, 'chrome')
        with at(.98, .0, .7):
            gun = pivot('weapon')
        with under(gun):
            with at(s=.86):
                arm(shell, tip, glow, .19, .95)
    return body, gun


def bread_shell(s, burnt='crust', crumb='bread', d=.6):
    """A thick slice worn as a carapace: domed crust, airy crumb, bolted corners."""
    pts = [(-.8, -.86), (.8, -.86), (.82, .3), (1.0, .54), (.94, .88), (.56, 1.05), (0, 1.0), (-.56, 1.05), (-.94, .88), (-1.0, .54), (-.82, .3)]
    P_ = soft([(px * s, py * s) for px, py in pts], 5)
    poly(P_, 0, d, burnt, bevel=.12)
    poly([(px * .97, py * .97) for px, py in P_], -.02, d * 1.02, 'crustD', bevel=.05)
    poly([(px * .85, py * .85) for px, py in P_], d * .5, .1, crumb, bevel=.045)
    for _ in range(16):  # air holes
        x, y, r = random.uniform(-.6, .6) * s, random.uniform(-.62, .76) * s, random.uniform(.025, .06)
        ball(x, y, d * .5 + .05, (r, r * random.uniform(.6, 1), .012), 'crust' if crumb != 'crust' else 'crustD')


@pilot('toast')
def _():
    body, gun = bulwark('teal', 'cream', 'gAmber', stripe='red')
    with under(body):
        with at(-.42, 1.35, -.1, rot=8):
            bread_shell(1.18)
            for k, (x, y) in enumerate(((-.62, .72), (-.7, .38))):  # grill marks
                tube([(x, y, .37), (x + .5, y + .16, .37)], .035, 'crust', flat=.4)
            with at(.06, .5, .42, rot=-8):  # melting butter
                box(0, 0, .04, .62, .4, .2, 'butter', bevel=.05)
                fuse('butter', (0, -.16, -.03, (.36, .14, .06)), ([(-.2, -.2, -.02), (-.22, -.46, -.02)], .07, .06), ([(.12, -.2, -.02), (.12, -.62, -.02)], .075, .06), (.12, -.64, -.01, .085), (-.22, -.48, -.01, .075), voxel=.026)
                shine(-.16, .08, .15, .1, .03, 8)
            for x, y in ((-.68, -.72), (.68, -.74), (-.8, .74), (.84, .72)):
                cyl(x, y, .36, .13, .08, 'steel', bevel=.025)
                bolts([(x, y)], .42, .06, 'brass')
            poly(rr(.5, .34, .05), .38, .05, 'copper', x=-.46, y=-.32, rot=-6, bevel=.015)
            rivets([(-.66, -.22), (-.27, -.26), (-.64, -.42), (-.27, -.44)], .42, .028, 'brass')
            hose([(-.62, -.84, .4), (-.1, -.62, .5), (.5, -.8, .46)], .06, 'rubber')
        with at(.78, 1.05, .6):
            head = pivot('head')
        with under(head):
            fuse('skinG', ([(-.72, -.46, -.34), (-.34, -.26, -.14), (0, .04, 0)], .36, .34), (.08, .14, .08, (.6, .52, .48)), voxel=.036)
            fuse('skinGL', (.44, -.08, .16, (.38, .3, .36)), (.24, -.2, .1, (.4, .22, .34)), voxel=.03)
            for x, y, r in ((-.2, .46, .1), (-.38, .24, .09), (.04, .56, .08), (-.36, .02, .07), (-.12, .28, .06)):
                ball(x, y, .46 - abs(x) * .3, (r, r * .75, .03), 'leafD')
            eye(.18, .22, .52, .2, 'peach', 'skinG')
            monocle(.56, .32, .44, .16, 'gAmber')
            for y in (.02, .07):
                ball(.7, y - .02, .4, .018, 'ink', sub=3)
            mouth([(.22, -.16, .5), (.42, -.24, .53), (.62, -.2, .5), (.78, -.08, .38)])
            tube([(-.44, .24, .24), (-.1, .64, .28), (.32, .56, .4), (.42, .42, .5)], .045, 'leather', flat=.6)
            box(-.2, .56, .36, .13, .1, .05, 'brass', rot=38, bevel=.015)
            hose([(.5, .52, .32), (.2, .82, .1), (-.4, .66, -.2)], .045, 'redD', 'brass')


@pilot('butterback')
def _():
    body, gun = bulwark('rust', 'cheese', 'gAmber')
    with under(body):
        tank(-1.08, 1.24, -.1, 'gAmber', 1.3, .26, 6)
        tank(-.56, 1.36, -.2, 'butter', 1.3, .26, 4)
        tube([(-1.14, 1.98, -.1), (-1.0, 2.14, -.1), (-.7, 2.18, -.15), (-.6, 2.08, -.2)], .06, 'copper')
        fuse('furBrown', (-.05, .86, .05, (.92, .42, .44)), (.3, 1.1, .1, (.5, .4, .4)), (-.62, .82, .1, (.34, .34, .36)), voxel=.04)
        for x, r in ((-.66, 4), (-.1, -3), (.46, 5)):  # buttered toast bandolier
            with at(x, .84, .5, rot=r):
                poly(rr(.46, .42, .1), 0, .16, 'crust', bevel=.05)
                poly(rr(.36, .32, .08), .08, .05, 'bread', bevel=.02)
                box(.02, .03, .13, .17, .14, .07, 'butter', rot=12, bevel=.02)
        tube([(-1.0, 1.02, .46), (-.1, 1.08, .56), (.8, 1.04, .46)], .05, 'leather', flat=.6)
        with at(.3, 1.5, .5):
            head = pivot('head')
        with under(head):
            for s in (-1, 1):
                fuse('furBrown', (s * .5, .56, -.1, (.24, .24, .16)), voxel=.03)
                ball(s * .5, .55, .04, (.14, .14, .06), 'fleshL')
            fuse('furBrown', (0, .1, 0, (.76, .67, .5)), (-.42, -.2, .02, (.34, .3, .36)), (.36, -.22, .06, (.34, .28, .36)), voxel=.04)
            fuse('furCream', (.24, -.14, .38, (.36, .27, .26)), (.14, -.3, .32, (.26, .16, .2)), voxel=.03)
            ball(.38, .0, .6, (.15, .1, .08), 'ink')
            shine(.34, .04, .68, .035, .018, 20)
            mouth([(.38, -.08, .64), (.37, -.18, .63)])
            mouth([(.14, -.2, .6), (.28, -.28, .62), (.37, -.18, .63), (.48, -.27, .6), (.6, -.16, .52)])
            eye(-.08, .22, .48, .16, 'crust', 'furBrown')
            monocle(.5, .3, .38, .17, 'gAmber')
            tube([(-.28, .46, .46), (-.06, .5, .52), (.1, .42, .53)], .05, 'crustD')
            with at(.02, .66, .26, rot=-4):  # butter pat hat
                box(0, .06, 0, .68, .26, .5, 'butter', bevel=.06)
                fuse('butter', (0, -.06, .06, (.42, .1, .3)), ([(-.26, -.06, .26), (-.28, -.3, .28)], .075, .06), (-.28, -.32, .28, .085), ([(.2, -.06, .28), (.2, -.2, .3)], .065, .055), voxel=.026)
                shine(-.16, .12, .27, .1, .025, 0)
            tube([(-.74, -.02, .1), (-.5, -.46, .3), (.0, -.6, .36), (.5, -.5, .3)], .05, 'red', flat=.6)


@pilot('cinder')
def _():
    body, gun = bulwark('gun', 'rust', 'gRed', 'copper')
    with under(body):
        with at(-.55, 1.2, -.1, rot=14):
            bread_shell(.98, 'ink', 'crustD', .5)
            for x, y, r in ((-.3, .2, .17), (.34, .4, .13), (.2, -.3, .19), (-.34, -.46, .11), (.02, .62, .1)):  # still burning
                ball(x, y, .3, (r * 1.15, r * 1.05, .035), 'ink')
                ball(x, y, .315, (r * .8, r * .7, .03), 'gRed')
                ball(x + .02, y, .33, (r * .4, r * .36, .02), 'gAmber')
            flame(-.5, 1.06, .5, -.1, 8)
            flame(.1, 1.14, .62, -.1, -4)
            flame(.56, 1.02, .42, -.1, -10)
        fuse('furAsh', ([(.0, .66, .12), (.34, .92, .28)], .4, .36), voxel=.036)
        with at(.6, 1.15, .5):
            head = pivot('head')
        with under(head):
            for x, z in ((-.42, .02), (.14, -.12)):
                ball(x, .56, z, (.3, .33, .08), 'furAsh')
                ball(x + .02, .55, z + .06, (.2, .23, .04), 'fleshL')
                tube([(x - .06, .44, z + .1), (x + .02, .6, z + .1), (x + .04, .7, z + .09)], .012, 'flesh')
            fuse('furAsh', (0, .06, .05, (.58, .5, .46)), ([(.2, .0, .14), (.6, -.05, .18), (.92, -.08, .18)], .36, .13), (-.26, -.2, .06, (.3, .26, .32)), voxel=.032)
            ball(1.0, -.07, .2, .11, 'flesh')
            shine(.97, -.03, .3, .03, .016, 20)
            eye(.14, .2, .47, .16, 'pepper', 'furAsh')
            monocle(.46, .28, .4, .13, 'gRed')
            mouth([(.4, -.2, .46), (.62, -.26, .4), (.86, -.2, .32)])
            for a in (-1, 0, 1):
                tube([(.8, -.1, .34), (.66, -.22 + a * .14, .52), (.44, -.32 + a * .28, .54)], .011, 'cream', r_end=.005)
            for x in (.84, .92):
                box(x, -.24, .26, .06, .13, .04, 'white', bevel=.012)
            tube([(-.5, .2, .22), (-.16, .56, .3), (.26, .5, .38), (.36, .38, .46)], .04, 'leather', flat=.6)
            cyl(-.3, .84, .1, .04, .5, 'steel', axis='y')  # signal funnel
            lathe([(.05, 0), (.09, .06), (.36, .18), (.38, .23), (.3, .2)], 'brass', x=-.3, y=1.02, z=.1)
            tor(-.3, 1.06, .1, .09, .02, 'copper', axis='y')


@pilot('berry')
def _():
    body, gun, wings = nightwing('gun', 'red', 'gViolet', 'plumD')
    with under(body):
        with at(0, .05, .3):
            head = pivot('head')
        with under(head):
            for s in (-1, 1):  # blueberry-cluster ears
                fuse('furBerry', ([(s * .36, .4, -.06), (s * .54, .76, -.04)], .2, .12), voxel=.03)
                for x, y, r, z in ((0, .02, .25, .08), (-.17, .2, .19, .04), (.18, .2, .19, .06), (0, .36, .19, 0), (-.02, .2, .17, .22)):
                    px, py = s * .55 + x, .68 + y
                    ball(px, py, z, r, 'berry')
                    for q in range(5):
                        b = math.tau * q / 5 + x * 9
                        ball(px + r * .3 * math.cos(b), py + r * .24 + r * .3 * math.sin(b), z + r * .86, r * .13, 'berryL', sub=3)
                    ball(px, py + r * .24, z + r * .88, r * .14, 'ink', sub=3)
            fuse('furBerry', (0, 0, .05, (.8, .72, .6)), (.18, -.24, .3, (.42, .3, .34)), voxel=.042)
            fuse('berryL', (.2, -.2, .52, (.3, .2, .18)), voxel=.026)
            for a, s_, m in ((-64, 1.0, 'leaf'), (-24, 1.15, 'leaf'), (18, 1.2, 'leafD'), (58, 1.0, 'leaf'), (100, .8, 'leafD'), (-104, .8, 'leafD')):  # calyx hat
                with at(0, .62, .36, rot=a):
                    veg(0, .2, 0, s_, 0, m)
            tube([(0, .62, .44), (.05, .86, .46), (.24, .98, .46)], .055, 'leafD', r_end=.04)
            eye(-.08, .1, .6, .22, 'plum', 'furBerry')
            monocle(.46, .14, .54, .18, 'gViolet')
            ball(.24, -.1, .72, (.075, .05, .04), 'ink')
            mouth([(-.08, -.26, .64), (.1, -.34, .68), (.24, -.27, .71), (.38, -.34, .66), (.5, -.24, .58)])
            for x in (.06, .38):
                cone(x, -.4, .68, .045, .16, 'white', rot=180, bend=.01, seg=12)
            tube([(-.74, .2, .2), (-.3, .44, .52), (.2, .42, .6), (.44, .34, .58)], .04, 'leather', flat=.6)
            for x, y in ((-.42, -.28), (-.5, -.16)):
                ball(x, y, .5, .025, 'berryL', sub=3)
        tube([(-.56, -.42, .42), (-.2, -.56, .56), (.3, -.54, .56), (.56, -.4, .42)], .1, 'red', flat=.7)  # scarf
        poly(soft([(-.1, .1), (.1, .08), (.16, -.3), (.04, -.44), (-.06, -.36), (-.18, -.4)], 3), .58, .05, 'red', x=-.3, y=-.7, rot=-12, bevel=.015)
        hose([(-.62, -.1, .3), (-.72, -.5, .34), (-.4, -.78, .34)], .045, 'plum', 'brass')


@pilot('bramble')
def _():
    body, gun, wings = nightwing('leafD', 'plum', 'gRed', 'redD')
    with under(body):
        with at(0, .05, .3):
            head = pivot('head')
        with under(head):
            for s in (-1, 1):
                poly(soft([(s * .16, .3), (s * .3, .84), (s * .54, 1.28), (s * .74, .86), (s * .84, .36)], 4), -.04, .18, 'furPlum', bevel=.05)
                poly(soft([(s * .32, .42), (s * .4, .8), (s * .53, 1.04), (s * .64, .78), (s * .68, .42)], 4), .07, .05, 'flesh', bevel=.02)
                for y in (.6, .76):
                    tube([(s * .4, y, .11), (s * .56, y + .06, .11)], .012, 'fleshD')
            fuse('furPlum', (0, 0, .05, (.75, .67, .56)), (-.5, -.2, .1, (.24, .24, .3)), (.5, -.22, .12, (.24, .22, .3)), voxel=.042)
            for x, y, r in ((-.26, .56, .15), (-.08, .62, .16), (.12, .64, .16), (.3, .56, .15), (-.16, .76, .14), (.04, .8, .15), (.22, .76, .14), (.04, .94, .11)):  # raspberry crest
                ball(x, y, .32, r, 'jam')
                ball(x - r * .1, y + r * .1, .32 + r * .86, r * .16, 'fleshL', sub=3)
            veg(-.36, .74, .3, .7, 50)
            veg(.42, .72, .3, .7, -50, 'leaf')
            fuse('plum', (.2, -.18, .42, (.34, .24, .24)), (.12, -.3, .34, (.28, .16, .2)), voxel=.03)
            ball(.36, -.06, .66, (.11, .08, .06), 'ink')
            shine(.33, -.03, .72, .026, .014, 20)
            eye(-.14, .14, .54, .2, 'pepper', 'furPlum', 'butter')
            monocle(.44, .2, .5, .18, 'gRed', 'copper')
            mouth([(-.06, -.24, .6), (.14, -.32, .66), (.36, -.24, .68), (.56, -.26, .56)])
            with merged():
                for x, h in ((.0, .12), (.1, .17), (.2, .12), (.3, .12), (.4, .17), (.5, .11)):
                    cone(x, -.3 - h / 2, .64 - abs(x - .25) * .2, .038, h, 'white', rot=180, seg=10)
            stitches([(-.52, .34), (-.4, .1), (-.46, -.12)], .46, 'fleshL', .1, .016, cross=.055)
        vine = [(-.86, .1, .2), (-.66, -.4, .4), (-.2, -.62, .5), (.3, -.6, .5), (.72, -.32, .34)]
        tube(vine, .065, 'leaf', r_end=.045)
        q = spaced(path(vine), .22)
        for k in range(1, len(q) - 1):
            d = (q[k + 1] - q[k - 1]).normalized()
            n = Vector((-d.y, d.x, 0)) * (1 if k % 2 else -1)
            cone(q[k].x + n.x * .12, q[k].y + n.y * .12, q[k].z + .03, .035, .15, 'jam', rot=math.degrees(math.atan2(n.y, n.x)) - 90, seg=10)


@pilot('hare')
def _():
    body, gun = longhaul('drab', 'dark', 'gWhite')
    with under(body):
        with at(.3, .86, .28, s=.86):
            head = pivot('head')
        with under(head), at(s=.86):
            fuse('furCream', ([(-.26, .4, -.05), (-.44, 1.0, 0), (-.78, 1.5, .05)], .21, .12), voxel=.03)
            tube([(-.3, .56, .15), (-.44, 1.0, .19), (-.7, 1.38, .16)], .1, 'fleshL', r_end=.035, flat=.5)
            fuse('furCream', ([(.2, .4, -.1), (.3, .95, -.08), (.7, 1.14, 0), (.96, .76, .05)], .2, .12), voxel=.03)
            tube([(.76, 1.02, .12), (.9, .86, .15), (.95, .72, .14)], .06, 'fleshL', r_end=.03, flat=.5)
            with at(.44, 1.06, .1, rot=-60):  # ear clamp radio
                box(0, 0, 0, .26, .36, .32, 'dark', bevel=.05)
                vent(0, -.03, .17, .16, .18, 3)
                ball(0, .13, .17, .035, 'gWhite')
                cyl(.08, .3, .04, .018, .3, 'steel', axis='y')
            fuse('furCream', (0, 0, .05, (.61, .63, .5)), (-.26, -.24, .16, (.3, .26, .3)), (.44, -.24, .2, (.24, .22, .26)), voxel=.036)
            fuse('furWhite', (.14, -.2, .42, (.22, .19, .17)), (.4, -.2, .42, (.2, .18, .16)), (.27, -.34, .34, (.18, .13, .14)), voxel=.026)
            ball(.32, -.08, .6, (.085, .06, .05), 'flesh')
            eye(-.1, .15, .48, .19, 'pepper', 'furCream')
            monocle(.42, .22, .44, .17, 'gWhite', 'steel')
            mouth([(.32, -.13, .62), (.3, -.24, .6)], r=.02)
            for x in (.235, .335):
                box(x, -.37, .52, .085, .17, .05, 'white', bevel=.018)
            for a in (-1, 0, 1):
                for s in (-1, 1):
                    tube([(.28 + s * .14, -.18, .6), (.28 + s * .36, -.2 + a * .1, .6), (.28 + s * .56, -.2 + a * .18, .46)], .009, 'gun')
            lathe([(.5, 0), (.48, .1), (.36, .24), (.14, .32), (.01, .33)], 'drab', x=-.02, y=.36, z=.04, rot=6, soft=True)  # field cap
            tor(-.02, .39, .04, .5, .035, 'leather', axis='y', rot=6)
            poly(star_pts(.11, .05), .54, .03, 'gAmber', x=-.06, y=.5, bevel=.006)
            stitches([(-.5, .1), (-.38, -.04), (-.44, -.2)], .42, 'meat', .09, .015, cross=.05)
            rope([(-.46, -.42, .3), (-.1, -.6, .46), (.36, -.52, .44)], .05), tube([(-.5, -.34, .28), (-.08, -.5, .42), (.4, -.42, .4)], .1, 'olive', flat=.7)  # scarf, tied with cord
            poly(soft([(-.13, .1), (.12, .08), (.02, -.3), (-.1, -.46), (-.2, -.24)], 3), .4, .05, 'olive', x=-.34, y=-.5, rot=-20, bevel=.015)


@pilot('eel')
def _():
    body, gun = livewire('lemonE', 'porc', 'gVolt')
    with under(body):
        with at(.34, .98, .24):
            head = pivot('head')
        with under(head):
            for x, y, r, a, z in ((-.62, -.16, .34, 104, -.16), (-.48, .22, .42, 62, -.12), (-.14, .42, .44, 24, -.08), (.2, .42, .32, -8, -.04)):  # frill: slices of lemon
                with at(x, y, z, rot=a):
                    wheel(0, -.02, 0, r, 6, 0, .08, a0=0, a1=180, pips=False)
            fuse('eelS', ([(-.5, -.52, -.16), (-.26, -.22, -.06), (0, .02, 0)], .38, .4), (.06, .12, .02, (.62, .48, .48)), (.5, .0, .08, (.42, .31, .4)), (.76, -.02, .12, (.24, .2, .28)), voxel=.036)
            fuse('eelY', (.5, -.2, .14, (.46, .16, .34)), (.08, -.26, .1, (.42, .2, .34)), ([(-.08, -.3, .12), (-.22, -.56, .02)], .26, .24), voxel=.03)
            for k in range(4):  # gill slits
                tube([(-.3 - .085 * k, .02 - .02 * k, .43 - .03 * k), (-.35 - .085 * k, -.12, .45 - .03 * k), (-.3 - .085 * k, -.25, .4 - .03 * k)], .017, 'ink', r_end=.008)
            for x, y, z in ((-.2, .44, .32), (-.04, .52, .3), (.14, .54, .28), (-.34, .3, .34)):
                ball(x, y, z, .036, 'gVolt', sub=3)
            eye(.08, .18, .47, .2, 'gAmber', 'eelS', 'lemonE')
            monocle(.5, .2, .4, .155, 'gVolt', 'copper')
            tube([(-.44, .3, .24), (-.16, .46, .4), (.28, .42, .48), (.42, .32, .48)], .042, 'leather', flat=.6)
            ball(.9, .06, .28, .02, 'ink', sub=3), ball(.84, .09, .33, .018, 'ink', sub=3)
            mouth([(.06, -.16, .5), (.24, -.23, .52), (.5, -.17, .54), (.74, -.15, .46), (.94, -.08, .32)], r=.022)
            for x, z in ((.44, .55), (.62, .52)):  # two small teeth
                cone(x, -.215, z, .035, .09, 'bone', rot=180, seg=8)
            for pts in ([(.9, -.04, .34), (1.06, -.14, .44), (1.1, -.34, .46)], [(.8, -.12, .44), (.88, -.28, .54), (.82, -.46, .54)]):  # barbels, live at the tips
                tube(pts, .026, 'eelS', r_end=.012), ball(*pts[-1], .034, 'gVolt', sub=3)
        tube([(-.36, .54, .26), (.0, .3, .56), (.44, .4, .56), (.62, .56, .4)], .09, 'feltT', flat=.7)  # neckerchief
        poly(soft([(-.14, .1), (.12, .08), (.06, -.26), (-.04, -.36), (-.12, -.22)], 3), .66, .05, 'feltT', x=-.02, y=.24, rot=-10, bevel=.015)


@pilot('boar')
def _():
    with at(-.04, .12, 0, s=(1.15, 1.08, 1.08)):
        body, gun = rootbreaker('iron', 'rust', 'gGreen')
    with under(body):
        with at(.2, .78, .34, s=.95):
            head = pivot('head')
        with under(head), at(s=.95):
            for s, z in ((-1, .06), (1, -.16)):  # ears, one torn long ago
                q = [(s * .2, .4), (s * .34, .86), (s * .56, 1.02), (s * .66, .7), (s * .56, .34)] if s < 0 else [(s * .2, .42), (s * .36, .82), (s * .46, .76), (s * .5, .94), (s * .64, .74), (s * .56, .36)]
                poly(soft(q, 3)[::s], z, .16, 'furBoar', bevel=.05)
                poly([(x * .92 + s * .03, .12 + y * .8) for x, y in soft(q, 3)][::s], z + .1, .04, 'fleshD', bevel=.015)
            tor(-.6, .62, .16, .08, .02, 'brass')
            fuse('furBoar', (0, .06, .02, (.68, .6, .52)), (-.36, -.2, .1, (.34, .32, .34)), (.3, -.16, .16, (.44, .32, .36)), voxel=.036, amp=.03, freq=7)
            fuse('furBoarL', (.32, -.16, .38, (.34, .25, .26)), (.12, -.32, .3, (.34, .17, .22)), voxel=.028)
            with merged():  # a bristling crest
                for i in range(17):
                    a = math.radians(158 - i * 7.6)
                    with at(.62 * math.cos(a) * .9, .1 + .58 * math.sin(a), .1 + .05 * (i % 2), rot=math.degrees(a) - 90 + (8 if i % 2 else -6)):
                        cone(0, .1, 0, .07, .34 + .1 * math.sin(i * 2.3), 'crustD', seg=8)
            for x, y, r, k in ((-.34, .48, .17, 1), (-.12, .58, .13, 2), (.1, .58, .1, 4), (-.5, .28, .1, 6)):  # truffles that never came off
                truffle(x, y, .32, r, k, 20 if k == 1 else None)
            fuse('fleshD', (.5, -.12, .6, (.21, .17, .1)), voxel=.02), tor(.5, -.12, .66, .17, .03, 'flesh', squash=.8)  # snout
            for s in (-1, 1):
                ball(.5 + s * .075, -.115, .71, (.04, .055, .02), 'ink')
            tor(.5, -.24, .7, .075, .02, 'gold')
            eye(-.06, .16, .5, .19, 'gGreen', 'furBoar', 'butter')
            monocle(.42, .22, .46, .165, 'gGreen', 'iron')
            mouth([(-.2, -.3, .5), (.06, -.4, .56), (.34, -.4, .6), (.62, -.32, .54), (.74, -.2, .42)])
            fuse('bone', ([(.12, -.38, .56), (.08, -.24, .7), (-.02, -.08, .72), (-.1, .0, .68)], .085, .018), voxel=.016), fuse('bone', ([(.7, -.3, .5), (.82, -.18, .54), (.86, .02, .5), (.84, .14, .44)], .08, .018), voxel=.016)
            cyl(.1, -.3, .64, .092, .08, 'gold', axis='y', bevel=.015)
            stitches([(-.56, .1), (-.44, -.08), (-.46, -.28)], .44, 'fleshL', .09, .016, cross=.055)
            for x, y in ((-.36, -.12), (-.42, -.22), (-.3, -.24)):
                ball(x, y, .48, .022, 'crustD', sub=3)
            tube([(-.62, .24, .24), (-.3, .42, .48), (.24, .42, .54), (.36, .34, .52)], .042, 'leather', flat=.6)
        tube([(-.4, .24, .56), (.1, .1, .74), (.64, .22, .66)], .1, 'feltR', flat=.7)  # neckerchief
        poly(soft([(-.14, .1), (.12, .08), (.04, -.3), (-.06, -.4), (-.14, -.22)], 3), .72, .05, 'feltR', x=-.2, y=.12, rot=-12, bevel=.015)


@pilot('sushi')
def _():
    body, gun = tidewalker('cream', 'teal', 'gCyan')
    with under(body):
        tank(-1.18, .98, -.15, 'gCyan', 1.0, .21, 14)
        tank(-.8, 1.2, -.25, 'ice', 1.0, .21, 8)
        hose([(-1.3, 1.5, -.1), (-1.1, 1.78, -.1), (-.84, 1.76, -.2)], .045, 'navy', 'brass')
        with at(.1, .62, .35):
            head = pivot('head')
        with under(head):
            fuse('rice', (-.38, .08, -.1, (1.0, .72, .62)), (-.84, -.12, -.1, (.46, .44, .5)), voxel=.044)  # nigiri body
            fuse('furWhite', (.34, .28, .12, (.66, .6, .56)), (.1, .0, .1, (.56, .46, .5)), voxel=.04)
            poly(soft([(-1.26, .4), (-.7, .84), (-.1, .92), (.0, .72), (-.6, .5), (-1.2, .14)], 5), .3, .34, 'salmon', bevel=.1)  # salmon saddle
            for w, x, m, z in ((.13, -.6, 'nori', .52), (.13, -.36, 'nori', .55)):
                tube([(x + .1, -.66, .3), (x, .1, z + .1), (x + .06, .92, .36)], w, m, flat=.5)
                for o in (-.07, .07):
                    tube([(x + .1 + o, -.64, .36), (x + o, .1, z + .165), (x + .06 + o, .9, .42)], .012, 'leafD')
            cyl(-.48, .1, .68, .11, .06, 'brass', bevel=.02)
            poly(star_pts(.07, .032), .72, .02, 'gCyan', x=-.48, y=.1, bevel=.003)
            for x, y, r in ((.02, .86, .13), (.24, .94, .15), (.48, .92, .14), (.68, .82, .11), (.12, 1.06, .13), (.36, 1.12, .14), (.56, 1.04, .11), (.26, 1.24, .1)):  # roe crown
                ball(x, y, .24, r, 'roe')
                ball(x + r * .2, y - r * .2, .24 + r * .72, r * .28, 'pepper')
                shine(x - r * .34, y + r * .38, .24 + r * .88, r * .26, r * .17, 35)
            tube([(-.1, .8, .3), (.3, .8, .48), (.78, .7, .3)], .055, 'nori', flat=.6)
            eye(.26, .4, .58, .18, 'crustD', 'furWhite')
            monocle(.72, .44, .46, .16, 'gCyan')
            fuse('furWhite', (.5, .12, .6, (.18, .15, .13)), (.74, .13, .54, (.16, .14, .12)), voxel=.024)
            ball(.63, .25, .7, (.1, .07, .055), 'ink')
            shine(.6, .28, .75, .025, .013, 20)
            mouth([(.63, .2, .73), (.63, .12, .73)], r=.02)
            mouth([(.42, .04, .68), (.52, .0, .72), (.63, .1, .73), (.74, .0, .68), (.86, .06, .58)], r=.022)
            for s, x in ((-1, .46), (1, .8)):
                for a in (-1, 0, 1):
                    tube([(x, .12, .7), (x + s * .18, .11 + a * .07, .72), (x + s * .34, .06 + a * .13, .62)], .009, 'gun')
            for x, y in ((.44, .16), (.5, .1), (.78, .15), (.84, .1)):
                ball(x, y, .715 if x < .6 else .66, .014, 'gun', sub=3)
            fuse('furWhite', ([(-.1, -.36, .5), (.08, -.56, .66), (.34, -.6, .7)], .16, .09), voxel=.026)  # flipper on the rail


@pilot('maki')
def _():
    body, gun = tidewalker('gun', 'copper', 'gGreen')
    with under(body):
        with at(-.75, .98, -.1):  # maki roll on its back
            cyl(0, 0, .08, .6, .52, 'nori', bevel=.05)
            tor(0, 0, .3, .54, .06, 'leafD')
            lump(0, 0, .3, (.52, .52, .1), 'rice', .03, 6)
            for x, y, w, h, m, a in ((-.12, .1, .17, .12, 'salmon', 20), (.13, .06, .1, .16, 'lime', -10), (-.02, -.14, .16, .09, 'butter', 0)):
                poly(rr(w * 2, h * 2, .05), .39, .06, m, x=x, y=y, rot=a, bevel=.025)
            scatter(0, 0, .42, .44, .44, 14, .02, 'crumb', 'ball')
            tube([(-.5, -.5, .28), (0, .0, .46), (.44, .5, .28)], .05, 'leather', flat=.5)
        fuse('furRice', ([(-.2, .5, .3), (.2, .8, .4)], .44, .38), voxel=.036)
        with at(.35, .85, .4):
            head = pivot('head')
        with under(head):
            fuse('furRice', (0, .1, 0, (.69, .63, .52)), (-.32, -.14, .08, (.32, .28, .32)), (.42, -.12, .12, (.28, .24, .3)), voxel=.04)
            for s, z in ((-1, .1), (1, -.05)):  # nori ears
                poly(soft([(s * .3, .62), (s * .56, .7), (s * .86, .48), (s * .96, .06), (s * .82, -.2), (s * .66, .0), (s * .56, .34)], 4), z + .1, .13, 'nori', bevel=.05)
                tube([(s * .42, .6, z + .2), (s * .74, .46, z + .2), (s * .84, .04, z + .19)], .016, 'leaf')
            poly(soft([(-.52, .4), (-.3, .58), (-.04, .5), (.02, .22), (-.14, .02), (-.4, .04), (-.54, .2)], 4), .44, .08, 'nori', bevel=.035)  # eye patch
            fuse('furWhite', (.28, -.12, .38, (.34, .25, .25)), (.2, -.26, .32, (.26, .16, .2)), voxel=.03)
            ball(.44, .02, .62, (.14, .1, .075), 'ink')
            shine(.4, .06, .69, .034, .017, 20)
            eye(-.14, .24, .5, .18, 'leaf', skin='furRice')
            monocle(.5, .32, .4, .18, 'gGreen', 'copper')
            mouth([(.44, -.04, .66), (.42, -.16, .65)], r=.022)
            mouth([(.18, -.18, .6), (.3, -.25, .63), (.42, -.16, .65), (.54, -.24, .6), (.66, -.14, .5)])
            poly(soft([(-.07, .06), (.07, .06), (.08, -.1), (0, -.17), (-.08, -.1)], 3), .62, .05, 'fleshL', x=.35, y=-.3, bevel=.02)
            tube([(-.6, -.24, .3), (-.1, -.48, .46), (.5, -.44, .42)], .075, 'leather', flat=.6)
            rivets([(-.36, -.38), (-.1, -.47), (.38, -.46)], .5, .03, 'brass')
            cyl(.14, -.6, .52, .1, .05, 'brass', bevel=.018)
            ball(.14, -.6, .55, .05, 'gGreen')
            for s in (-1, 1):  # antennae
                cyl(s * .16, .84, .1, .028, .4, 'steel', axis='y', rot=-s * 10)
                helix(s * .16, .7, .9, .1, .05, .014, 4, 'copper')
                ball(s * .2, 1.06, .1, .075, 'gGreen')


@pilot('gecko')
def _():
    body, gun = emberline('redD', 'dark', 'gAmber')
    with under(body):
        with at(.42, .78, .28):
            head = pivot('head')
        with under(head):
            fuse('skinO', ([(-.66, -.34, -.24), (-.34, -.16, -.1), (0, .02, 0)], .34, .34), (.02, .12, .02, (.62, .5, .48)), voxel=.036)
            fuse('skinO', (.4, .0, .1, (.46, .32, .4)), (.62, -.04, .14, (.28, .24, .3)), voxel=.034)
            fuse('skinOL', (.42, -.2, .14, (.42, .16, .34)), (.06, -.22, .1, (.4, .2, .34)), voxel=.03)
            for x, y, r in ((-.3, .38, .09), (-.12, .52, .08), (-.46, .14, .08), (-.4, -.1, .07), (-.24, .14, .06), (.1, .58, .06), (.42, .27, .05), (.56, .2, .04), (-.6, -.16, .06)):  # leopard spots
                ball(x, y, .43 - abs(x + .1) * .34, (r, r * .8, .03), 'roast')
            for k, (x, y, L, a) in enumerate(((-.06, .5, .5, 14), (-.28, .46, .6, 30), (-.48, .28, .52, 50), (-.62, .04, .4, 68))):  # crest: a row of small peppers
                with at(x, y, .08 - k * .02, rot=a):
                    fuse('pepper', ([(0, 0, 0), (.02, L * .5, .02), (.1, L, 0)], .13, .03), voxel=.022)
                    for s in (-1, 0, 1):
                        tube([(s * .05, .02, .08), (s * .1, .12, .12), (s * .12, .2, .08)], .035, 'leaf', r_end=.01)
                    shine(-.05, L * .45, .13, .02, .07, -8)
            eye(.02, .2, .5, .24, 'gAmber', 'skinO', 'peach')
            poly([(-.018, .13), (.018, .13), (.026, 0), (.018, -.13), (-.018, -.13), (-.026, 0)], .7, .03, 'ink', x=.09, y=.19, bevel=.006)  # slit pupil
            monocle(.44, .27, .42, .15, 'gRed')
            tube([(-.5, .24, .26), (-.16, .5, .4), (.24, .46, .48), (.36, .36, .5)], .045, 'leather', flat=.6)
            ball(.82, .02, .3, .02, 'ink', sub=3)
            ball(.78, .06, .34, .018, 'ink', sub=3)
            mouth([(.1, -.12, .52), (.32, -.2, .54), (.56, -.17, .5), (.76, -.13, .4), (.88, -.06, .26)])
            tube([(.74, -.14, .42), (.9, -.2, .46), (1.0, -.12, .46)], .035, 'fleshL', r_end=.02)  # tongue
            tube([(-.5, -.36, .3), (-.08, -.44, .46), (.34, -.4, .44)], .09, 'feltT', flat=.7)  # neckerchief
            poly(soft([(-.14, .1), (.12, .08), (.06, -.3), (-.04, -.4), (-.12, -.24)], 3), .46, .05, 'feltT', x=-.22, y=-.5, rot=-14, bevel=.015)


# ------------------------------------------------------------------ poses
def P(body=(0, 0, 0), head=(0, 0, 0), weapon=(0, 0, 0), wing=0, whole=(0, 0, 0), gaze=(0, 0), shut=False):
    """gaze: how far the pupil moves, in parts of the eye."""
    return dict(body=body, head=head, weapon=weapon, wing=wing, whole=whole, gaze=gaze, shut=shut)


POSES = {
    'idle0': P(), 'idle1': P((0, .05, 0), (0, .02, 1), (0, .02, 0), 9),
    'idle2': P((0, .09, 0), (.02, .05, 2), (0, .04, 1), 16), 'idle3': P((0, .04, 0), (0, .04, 1), (0, .02, 0), 5),
    'wind': P((-.14, -.06, 6), (-.08, 0, 5), (-.32, .06, 14), -7), 'strike': P((.3, -.04, -9), (.16, -.02, -7), (.3, 0, -8), 26),
    'follow': P((.1, 0, -3), (.05, 0, -2), (-.12, .04, 6), 12), 'hurt': P((-.16, -.08, 8), (-.16, .02, 12), (-.1, -.08, 12), -7),
    'down': P((-.1, -.5, 13), (.1, -.34, -22), (.02, -.3, -34), -34),
}

# While you pack. 'back' looks up at the racks, 'up' at the shelves, 'ahead' at the crate and the grinder.
BENCH = {
    'blink': P(shut=True),
    'back0': P((-.07, .02, 4), (-.1, .06, 15), (-.03, .04, 4), 4, gaze=(-.62, .34)), 'back1': P((-.07, .08, 4), (-.09, .09, 16), (-.03, .07, 5), 12, gaze=(-.62, .34)),
    'up0': P((.02, .03, 2), (.02, .06, 10), (0, .03, 2), 4, gaze=(.12, .42)), 'up1': P((.02, .09, 2), (.03, .09, 11), (0, .06, 3), 12, gaze=(.12, .42)),
    'ahead0': P((.1, -.02, -4), (.1, .0, -4), (.05, -.03, -3), 4, gaze=(.26, -.22)), 'ahead1': P((.1, .04, -4), (.11, .03, -3), (.05, 0, -2), 12, gaze=(.26, -.22)),
    'cheer0': P((-.02, -.05, 2), (0, .02, 6), (-.06, .02, 10), -4, gaze=(.1, .3)), 'cheer1': P((-.02, .16, 5), (0, .12, 12), (-.1, .2, 30), 26, shut=True),
    'wince': P((-.15, -.1, 7), (-.16, -.06, 10), (-.1, -.1, 8), -10, shut=True),
    'sleep0': P((.02, -.13, -3), (.05, -.17, -15), (.02, -.15, -12), -14, shut=True), 'sleep1': P((.02, -.08, -2), (.04, -.12, -12), (.02, -.11, -10), -10, shut=True),
}

OFFSET = {'toast': -.3, 'butterback': -.3, 'cinder': -.3}  # the siege frames carry their gun out front, so sit them further back
ALL = {**POSES, **BENCH}
roots, base = {}, {}
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = ARGS[ARGS.index('--only') + 1].split(',') if '--only' in ARGS else list(PILOTS)
for name, fn in PILOTS.items():
    if name not in ONLY:
        continue
    roots[name] = begin(name, 'pilot.')
    fn()
    for o in roots[name].children_recursive:
        if o.type == 'EMPTY':
            base[o] = (o.location.copy(), o.rotation_euler.copy())


def pose(root, p):
    for o in root.children_recursive:
        if o.type != 'EMPTY':
            continue
        loc, rot = base[o]
        key = o.name.split('.')[0]
        if key == 'gaze':
            o.location = (loc.x + p['gaze'][0] * o['r'], loc.y + p['gaze'][1] * o['r'], loc.z)
        if key == 'shut':
            for c in o.children_recursive:
                c.hide_render = not p['shut']
        if key in ('gaze', 'shut'):
            continue
        dx, dy, a = p['body'] if key == 'body' else p['head'] if key == 'head' else p['weapon'] if key == 'weapon' else (0, 0, 0)
        if key.startswith('wing'):
            a = p['wing'] * (1 if key == 'wingR' else -1)
        o.location = (loc.x + dx, loc.y + dy, loc.z)
        o.rotation_euler = (rot.x, rot.y, rot.z + math.radians(a))


for i, r in enumerate(roots.values()):
    r.location = (i % 4 * 6, -(i // 4) * 6, 0)
PX, SS, CELL = 48, 4, 6
part = ARGS[ARGS.index('--part') + 1:][:3] if '--part' in ARGS else None
if not part and '--look' not in ARGS and '--only' not in ARGS:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'art', 'pilots.blend'), compress=True)
F, ROWS = PX * CELL, (len(roots) + 3) // 4


def render(names, faces=(0, 1)):
    """Render poses for every pilot in both facings: {'<pilot>|<pose>|<face>': rgba}."""
    cam = pixel.stage()
    tmp = tempfile.mkdtemp()
    out = {}
    for r in roots.values():
        pixel.tag_ids([o for o in r.children_recursive if o.type == 'MESH'])
    cam.data.ortho_scale = CELL * 4
    for face in faces:
        for i, r in enumerate(roots.values()):
            r.scale.x = -1 if face else 1
            r.location = (-CELL * 1.5 + i % 4 * CELL + OFFSET.get(list(roots)[i], 0) * r.scale.x, (ROWS - 1) / 2 * CELL - i // 4 * CELL, 0)
        for pn in names:
            for r in roots.values():
                pose(r, ALL[pn])
            b = pixel.shoot(os.path.join(tmp, 'b.png'), F * 4 * SS, F * ROWS * SS, 'beauty')
            d = pixel.shoot(os.path.join(tmp, 'i.png'), F * 4, F * ROWS, 'guide')
            for i, n in enumerate(roots):
                x, y = i % 4 * F, i // 4 * F
                cut = b[y * SS:(y + F) * SS, x * SS:(x + F) * SS]
                out['%s|%s|%d' % (n, pn, face)] = pixel.pixelate(cut, d[y:y + F, x:x + F], SS)
    return out


bench = '--bench' in ARGS
order = list(BENCH if bench else POSES)
def points(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get('co', a)
    return np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]


for r in roots.values():  # every pose must stay inside its frame
    r.location = (0, 0, 0)
    parts_ = [(o, points(o)) for o in r.children_recursive if o.type == 'MESH' and 'cut' not in o]
    for pn in order:
        pose(r, ALL[pn])
        bpy.context.view_layer.update()
        pts = np.vstack([p @ np.array(o.matrix_world).T[:, :2] for o, p in parts_])
        off = OFFSET.get(r.name.split('.')[-1], 0)
        (lo, low), (hi, top) = pts.min(0) + (off, 0), pts.max(0) + (off, 0)
        if max(-lo, hi, top, -low) > CELL / 2 - .06:
            print('OUT OF FRAME', r.name, pn, 'x %.2f..%.2f y %.2f..%.2f' % (lo, hi, low, top))
if '--check' in ARGS:
    sys.exit(0)
if '--look' in ARGS:  # quick check sheet of one pose
    im = render([ARGS[ARGS.index('--look') + 1]], (0,))
    names = list(roots)
    blank = np.zeros((F, F, 4))
    pixel.save(np.vstack([np.hstack([im['%s|%s|0' % (n, ARGS[ARGS.index('--look') + 1])] for n in names[k:k + 4]] + [blank] * (4 - len(names[k:k + 4]))) for k in range(0, len(names), 4)]), ARGS[ARGS.index('--look') + 2])
    sys.exit(0)
if part:
    pixel.bank(part[2], render(order[int(part[0])::int(part[1])], (0,) if bench else (0, 1)))
    sys.exit(0)


def drop_specks(img, limit=14):
    """Clear tiny loose islands of pixels."""
    solid, seen = img[..., 3] > 0, set()
    for start in zip(*np.nonzero(solid)):
        if start in seen:
            continue
        stack, isle = [start], []
        seen.add(start)
        while stack:
            y, x = stack.pop()
            isle.append((y, x))
            for n in ((y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                if n not in seen and 0 <= n[0] < F and 0 <= n[1] < F and solid[n]:
                    seen.add(n)
                    stack.append(n)
        if len(isle) <= limit:
            for q in isle:
                img[q] = 0
    return img


shots = pixel.fan_out(os.path.abspath(__file__), None, 3, ('--only', ','.join(roots), *(['--bench'] if bench else [])))
if bench:
    for n in roots:
        strip = np.hstack([drop_specks(shots['%s|%s|0' % (n, pn)]) for pn in order]).astype(np.float32)
        pic = bpy.data.images.new(n, strip.shape[1], strip.shape[0], alpha=True)
        pic.alpha_mode = 'STRAIGHT'
        pic.pixels.foreach_set(strip[::-1].ravel())
        pic.filepath_raw, pic.file_format = os.path.join(ROOT, 'assets', 'pilots', n + '-bench.webp'), 'WEBP'
        pic.save(quality=100)  # without loss
for n in [] if bench else roots:
    sheet = np.zeros((F * 2, F * len(order), 4))
    for p, pn in enumerate(order):
        for face in (0, 1):
            sheet[face * F:(face + 1) * F, p * F:(p + 1) * F] = drop_specks(shots['%s|%s|%d' % (n, pn, face)])
    pixel.save(sheet, os.path.join(ROOT, 'assets', 'pilots', n + '.webp'))
with open(os.path.join(ROOT, 'src', 'data', 'poses.js'), 'w', encoding='utf8', newline='\n') as f:
    f.write('// Generated by tools/blender/pilots.py\nexport const FRAME = %d;\nexport const POSES = %s;\n// While packing, in <id>-bench.webp\nexport const BENCH = %s;\n' % (F, json.dumps(list(POSES)), json.dumps(list(BENCH))))
print('PILOTS', len(roots), 'poses', len(order))
