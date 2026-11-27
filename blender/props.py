"""Boats, weapons and beach props. Blender coords: Z up, forward = -Y."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import reset, hexcol, Mesh, vc_material, export

OUT = '/home/claude/hold-the-line/game/models'
C = hexcol


def empty(name, loc):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    bpy.context.scene.collection.objects.link(e)
    return e


# ---------------------------------------------------------------- dinghy
def dinghy():
    reset()
    hull = Mesh("Hull")
    tube, stripe = C('#3b3f44'), C('#e0662a')
    # U-shaped tube path (stern open at +Y, round bow at -Y)
    pts = []
    for i in range(6):  # right side straight
        pts.append((0.78, 2.0 - i * 0.62, 0.32))
    for i in range(1, 12):  # bow arc
        a = math.pi * i / 12
        pts.append((0.78 * math.cos(a), -1.1 - 0.85 * math.sin(a), 0.32 + 0.22 * math.sin(a)))
    for i in range(6):
        pts.append((-0.78, -1.1 + i * 0.62, 0.32))
    for a, b in zip(pts, pts[1:]):
        hull.between(a, b, 0.26, color=tube, seg=12)
        hull.sphere(0.26, b, color=tube, seg=12, rings=8)
    hull.sphere(0.26, pts[0], color=tube, seg=12, rings=8)
    for x in (0.78, -0.78):  # orange rub strake
        hull.box((0.06, 2.6, 0.06), (x * 1.33, 0.6, 0.3), color=stripe, bevel=0.02)
    hull.box((0.12, 0.3, 0.08), (0, -1.95, 0.6), color=stripe, bevel=0.02)  # bow patch
    hull.box((1.4, 3.6, 0.1), (0, 0.15, 0.1), color=C('#2a2c2f'), bevel=0.03)  # floor
    hull.box((1.6, 0.1, 0.5), (0, 2.02, 0.3), color=C('#2a2c2f'), bevel=0.02)  # transom
    for y in (-0.3, 0.8):
        hull.box((1.3, 0.3, 0.07), (0, y, 0.42), color=C('#6b5b45'), bevel=0.02)  # bench seats
    hull.box((0.5, 0.35, 0.2), (0.3, 1.5, 0.25), color=C('#c23b22'), bevel=0.04, smooth=True)  # fuel tank
    hull.to_object(vc_material("Boat", rough=0.6))
    eng = Mesh("Engine")
    eng.box((0.34, 0.46, 0.42), (0, 2.25, 0.72), color=C('#1d1f22'), bevel=0.08, smooth=True)
    eng.box((0.35, 0.47, 0.05), (0, 2.25, 0.72), color=stripe, bevel=0.01)
    eng.box((0.14, 0.16, 0.7), (0, 2.25, 0.2), color=C('#1d1f22'), bevel=0.03)
    eng.cyl(0.07, 0.07, 0.22, (0, 2.2, -0.12), rot=(90, 0, 0), color=C('#1d1f22'), seg=10)
    for a in (0, 120, 240):
        eng.box((0.02, 0.06, 0.3), (0, 2.33, -0.12), rot=(0, a, 0), color=C('#9a9a9a'))
    eng.to_object(vc_material("Boat"))
    empty("Wake", (0, 2.3, 0.0))
    export(os.path.join(OUT, 'dinghy.glb'))


# ---------------------------------------------------------------- rifle viewmodel (with arms)
def rifle_viewmodel():
    reset()
    g = Mesh("Rifle")
    blk, dk, tan = C('#26282a'), C('#3a3d40'), C('#8c7b5c')
    g.box((0.05, 0.32, 0.085), (0, 0, 0), color=blk, bevel=0.01)  # receiver
    g.box((0.056, 0.3, 0.07), (0, -0.3, 0.0), color=tan, bevel=0.015)  # handguard
    for y in (-0.2, -0.28, -0.36):
        g.box((0.06, 0.02, 0.02), (0, y, 0.04), color=blk)
    g.cyl(0.011, 0.011, 0.24, (0, -0.56, 0.005), rot=(90, 0, 0), color=blk, seg=8)  # barrel
    g.cyl(0.018, 0.018, 0.06, (0, -0.69, 0.005), rot=(90, 0, 0), color=dk, seg=8)  # muzzle device
    g.box((0.012, 0.015, 0.06), (0, -0.44, 0.045), color=blk)  # front sight post
    g.box((0.045, 0.24, 0.085), (0, 0.27, -0.025), color=tan, bevel=0.02, smooth=True)  # stock
    g.box((0.05, 0.06, 0.1), (0, 0.38, -0.025), color=blk, bevel=0.01)  # butt pad
    g.box((0.04, 0.05, 0.12), (0, 0.09, -0.085), rot=(-18, 0, 0), color=blk, bevel=0.01)  # grip
    g.box((0.034, 0.08, 0.17), (0, -0.06, -0.11), rot=(12, 0, 0), color=dk, bevel=0.008)  # magazine
    g.box((0.03, 0.06, 0.012), (0, 0.04, -0.045), color=blk)  # trigger guard
    # red-dot optic
    g.box((0.03, 0.06, 0.02), (0, -0.02, 0.055), color=blk)
    g.cyl(0.026, 0.026, 0.07, (0, -0.02, 0.09), rot=(90, 0, 0), color=blk, seg=14, cap=False)  # open tube - see through it when aiming
    g.box((0.008, 0.07, 0.012), (0.0, -0.02, 0.12), color=blk)
    rifle = g.to_object(vc_material("Gun", rough=0.55, metal=0.2))
    a = Mesh("Arms")
    sleeve, glove, cuff = C('#a39672'), C('#2b2b26'), C('#7e7356')
    # right hand on grip, forearm back to camera
    a.sphere(0.045, (0, 0.1, -0.1), scale=(1.1, 1.2, 1), color=glove)
    a.between((0, 0.11, -0.12), (-0.1, 0.33, -0.2), 0.042, color=glove, kind='ell')
    a.between((-0.1, 0.33, -0.2), (-0.17, 0.62, -0.25), 0.07, color=sleeve, kind='ell')
    a.cyl(0.06, 0.06, 0.04, (-0.105, 0.34, -0.2), rot=(65, 0, 18), color=cuff)
    # left hand under handguard, forearm out to the left
    a.sphere(0.046, (0.01, -0.3, -0.055), scale=(1.15, 1.3, 0.9), color=glove)
    a.between((0.01, -0.29, -0.07), (0.15, -0.05, -0.2), 0.042, color=glove, kind='ell')
    a.between((0.15, -0.05, -0.2), (0.27, 0.27, -0.28), 0.07, color=sleeve, kind='ell')
    a.cyl(0.06, 0.06, 0.04, (0.155, -0.04, -0.2), rot=(60, 0, -25), color=cuff)
    a.to_object(vc_material("Char", rough=0.8))
    empty("Muzzle", (0, -0.73, 0.005))
    empty("Sight", (0, -0.02, 0.09))
    export(os.path.join(OUT, 'rifle_vm.glb'))


# ---------------------------------------------------------------- props
def sandbags():
    reset()
    m = Mesh("Sandbags")
    random.seed(3)
    for row, z in enumerate((0.13, 0.36, 0.59)):
        n = 6 - (row == 2)
        off = 0.0 if row % 2 == 0 else 0.25
        for i in range(n):
            x = -1.25 + off + i * 0.5
            m.sphere(1.0, (x, random.uniform(-0.03, 0.03), z), scale=(0.27, 0.19, 0.13), rot=(0, 0, random.uniform(-6, 6)),
                     color=C('#b9a578'), seg=10, rings=6, jitter=0.08)
    m.to_object(vc_material("Prop"))
    export(os.path.join(OUT, 'sandbags.glb'))


def hedgehog():
    reset()
    m = Mesh("Hedgehog")
    rust = C('#5a3a2a')
    m.box((0.14, 0.14, 1.9), (0, 0, 0.55), rot=(45, 0, 0), color=rust, jitter=0.1)
    m.box((0.14, 0.14, 1.9), (0, 0, 0.55), rot=(-45, 0, 90), color=rust, jitter=0.1)
    m.box((0.14, 0.14, 1.9), (0, 0, 0.55), rot=(0, 45, 45), color=rust, jitter=0.1)
    m.to_object(vc_material("Prop", rough=0.95))
    export(os.path.join(OUT, 'hedgehog.glb'))


def rocks():
    reset()
    random.seed(7)
    for i, (s, c) in enumerate([((1.4, 1.1, 0.8), '#7d7a73'), ((0.9, 1.3, 0.6), '#6e6a62'), ((2.2, 1.6, 1.3), '#85817a')]):
        m = Mesh(f"Rock{i}")
        m.ico(1, (0, 0, s[2] * 0.4), scale=s, color=C(c), sub=1, noise=0.22, jitter=0.12)
        m.ico(0.5, (s[0] * 0.5, 0.2, s[2] * 0.2), scale=(1, 0.8, 0.7), color=C(c), sub=1, noise=0.25, jitter=0.12)
        ob = m.to_object(vc_material("Rock", rough=1.0))
        ob.location.x = i * 4
    export(os.path.join(OUT, 'rocks.glb'))


def palm():
    reset()
    random.seed(11)
    m = Mesh("Palm")
    p = Vector((0, 0, 0))
    lean = Vector((0.12, 0.05, 1.0)).normalized()
    r = 0.2
    for i in range(9):
        d = (lean + Vector((0.035 * i, 0, 0))).normalized() * 0.65
        q = p + d
        m.between(p, q, r, r * 0.93, color=C('#8a6a45') if i % 2 else C('#7a5a38'), seg=8)
        p, r = q, r * 0.93
    top = p
    m.sphere(0.2, top, color=C('#5d4a2e'), seg=8, rings=6)
    for k in range(3):
        m.sphere(0.1, top + Vector((math.cos(k * 2.1) * 0.15, math.sin(k * 2.1) * 0.15, -0.15)), color=C('#6b4f2a'), seg=8, rings=6)
    for f in range(8):
        a = f / 8 * math.tau + random.uniform(-0.2, 0.2)
        dirv = Vector((math.cos(a), math.sin(a), 0))
        prev = top
        for s in range(4):
            nxt = top + dirv * (0.55 * (s + 1)) + Vector((0, 0, 0.35 - 0.12 * (s + 1) ** 1.6))
            w = 0.55 - s * 0.1
            mid = (prev + nxt) / 2
            seg_len = (nxt - prev).length
            yaw = math.degrees(a)
            pitch = math.degrees(math.atan2(nxt.z - prev.z, (nxt - prev).xy.length))
            m.box((seg_len * 1.05, w, 0.03), mid, rot=(0, -pitch, yaw), color=C('#3f8a3a') if s % 2 else C('#4c9c42'), jitter=0.08)
            prev = nxt
    m.to_object(vc_material("Prop"))
    export(os.path.join(OUT, 'palm.glb'))


def checkpoint():
    reset()
    m = Mesh("Checkpoint")
    conc, wood, red, white = C('#a8a59c'), C('#7b5d3f'), C('#c0392b'), C('#eeeeee')
    # guard booth at +X side of the road
    m.box((2.2, 2.2, 0.2), (4.2, 0, 0.1), color=conc, bevel=0.03)
    m.box((2.0, 2.0, 2.3), (4.2, 0, 1.35), color=C('#c9bf9f'), bevel=0.05)
    m.box((2.5, 2.5, 0.18), (4.2, 0, 2.6), color=C('#5b5f4b'), bevel=0.04)
    m.box((1.4, 0.05, 0.7), (4.2, -1.01, 1.7), color=C('#2b3a40'))  # window (sea side)
    m.box((0.05, 1.2, 0.7), (3.19, 0, 1.7), color=C('#2b3a40'))
    m.box((0.8, 0.05, 1.9), (4.2, 1.01, 1.15), color=C('#4a3a2a'))  # door
    # boom gate across the road
    m.box((0.35, 0.35, 1.1), (2.8, 0, 0.55), color=conc, bevel=0.03)
    for i in range(10):
        m.box((0.55, 0.12, 0.12), (2.5 - 0.55 * i, 0, 1.0), color=red if i % 2 == 0 else white)
    m.box((0.2, 0.2, 0.9), (-2.9, 0, 0.45), color=C('#555555'))
    # jersey barriers (chicane)
    for x, y in ((-1.6, -4.0), (1.6, -7.0), (-4.6, 0), (6.8, 0)):
        m.box((2.2, 0.6, 0.4), (x, y, 0.2), color=conc, bevel=0.04)
        m.box((2.2, 0.32, 0.5), (x, y, 0.62), color=conc, bevel=0.06, smooth=True)
    # sign
    m.box((0.1, 0.1, 2.4), (-3.6, -1.5, 1.2), color=C('#555555'))
    m.box((1.6, 0.08, 0.7), (-3.6, -1.55, 2.2), color=C('#d4b72c'), bevel=0.02)
    m.box((1.3, 0.09, 0.12), (-3.6, -1.56, 2.3), color=C('#1a1a1a'))
    m.box((1.0, 0.09, 0.1), (-3.6, -1.56, 2.08), color=C('#1a1a1a'))
    # floodlight pole
    m.cyl(0.07, 0.07, 5, (5.6, -1.3, 2.5), color=C('#555555'), seg=8)
    m.box((0.5, 0.3, 0.3), (5.6, -1.45, 5.0), rot=(20, 0, 0), color=C('#333333'), bevel=0.04)
    m.to_object(vc_material("Prop"))
    export(os.path.join(OUT, 'checkpoint.glb'))


def watchtower():
    reset()
    m = Mesh("Watchtower")
    wood, dark = C('#7d5c3a'), C('#5a4128')
    h = 4.5
    for x in (-1.1, 1.1):
        for y in (-1.1, 1.1):
            m.between((x * 1.15, y * 1.15, 0), (x, y, h + 1.2), 0.09, color=wood, seg=6, smooth=False)
    for z in (1.2, 2.8):  # braces
        for (a, b) in [((-1.1, -1.1), (1.1, -1.1)), ((1.1, -1.1), (1.1, 1.1)), ((1.1, 1.1), (-1.1, 1.1)), ((-1.1, 1.1), (-1.1, -1.1))]:
            m.between((a[0], a[1], z), (b[0], b[1], z + 1.0), 0.05, color=dark, seg=5, smooth=False)
    m.box((2.8, 2.8, 0.15), (0, 0, h), color=wood, jitter=0.05)
    for (sx, sy, lx, ly) in [(2.8, 0.08, 0, -1.4), (2.8, 0.08, 0, 1.4), (0.08, 2.8, -1.4, 0), (0.08, 2.8, 1.4, 0)]:
        m.box((sx, sy, 0.9), (lx, ly, h + 0.5), color=C('#b9a578'), jitter=0.06)  # sandbag-lined walls
    m.box((3.2, 3.2, 0.12), (0, 0, h + 2.3), rot=(0, 0, 0), color=C('#5b5f4b'), bevel=0.03)
    for x in (-1.3, 1.3):
        for y in (-1.3, 1.3):
            m.box((0.08, 0.08, 1.3), (x, y, h + 1.65), color=wood)
    # ladder
    for x in (-0.25, 0.25):
        m.box((0.06, 0.06, h + 0.2), (x, 1.5, h / 2), rot=(-12, 0, 0), color=dark)
    for i in range(10):
        z = 0.3 + i * 0.44
        m.box((0.5, 0.05, 0.05), (0, 1.5 + (h / 2 - z) * math.tan(math.radians(12)) * -1 + 0.0, z), color=dark)
    m.to_object(vc_material("Prop"))
    export(os.path.join(OUT, 'watchtower.glb'))


def small_props():
    reset()
    c = Mesh("Crate")
    c.box((0.9, 0.9, 0.9), (0, 0, 0.45), color=C('#8c6d45'), bevel=0.02, jitter=0.05)
    for z in (0.08, 0.82):
        c.box((0.94, 0.94, 0.1), (0, 0, z), color=C('#6a4f30'))
    c.box((0.95, 0.12, 0.95), (0, 0, 0.45), rot=(0, 45, 0), color=C('#6a4f30'))
    c.box((0.12, 0.95, 0.95), (0, 0, 0.45), rot=(45, 0, 0), color=C('#6a4f30'))
    ob = c.to_object(vc_material("Prop"))
    b = Mesh("Barrel")
    b.cyl(0.3, 0.3, 0.9, (0, 0, 0.45), color=C('#2f5d8a'), seg=14)
    for z in (0.15, 0.45, 0.75):
        b.cyl(0.315, 0.315, 0.04, (0, 0, z), color=C('#244a6e'), seg=14)
    b.cyl(0.05, 0.05, 0.03, (0.15, 0, 0.91), color=C('#777777'), seg=8)
    ob2 = b.to_object(vc_material("Prop"))
    ob2.location.x = 2
    w = Mesh("Wreck")  # beached wreck hull - cover for enemies
    for i in range(7):
        y = -2.4 + i * 0.8
        wdt = 1.6 - abs(i - 2.5) * 0.2
        w.box((0.12, 0.85, 1.0), (wdt * 0.6, y, 0.4), rot=(0, -20, 0), color=C('#4f5a5e'), jitter=0.15)
        w.box((0.12, 0.85, 1.0), (-wdt * 0.6, y, 0.4), rot=(0, 20, 0), color=C('#4f5a5e'), jitter=0.15)
    w.box((0.3, 5.2, 0.25), (0, 0, 0.0), color=C('#6b3d2a'), jitter=0.1)
    w.box((1.2, 0.2, 1.1), (0, 2.8, 0.45), rot=(0, 8, 0), color=C('#5c3a2a'), jitter=0.1)
    ob3 = w.to_object(vc_material("Prop"))
    ob3.location.x = 5
    export(os.path.join(OUT, 'props.glb'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in (dinghy, rifle_viewmodel, sandbags, hedgehog, rocks, palm, checkpoint, watchtower, small_props):
        f()
