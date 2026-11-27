"""First-person weapon viewmodels + grenade/rocket/crates.
Each viewmodel GLB contains: Gun (body), optional moving part (Mag / Pump / Bolt / Warhead),
ArmR, ArmL, and empties Muzzle, Sight, Eject. Blender coords: Z up, barrel along -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import reset, hexcol as C, Mesh, vc_material, export

OUT = '/home/claude/hold-the-line/game/models'
BLK, DK, TAN, WOOD, OD, STEEL = C('#26282a'), C('#3a3d40'), C('#8c7b5c'), C('#8a4b2a'), C('#4f5a3a'), C('#5d6266')
GLOVE, SLEEVE, CUFF = C('#2b2b26'), C('#a39672'), C('#7e7356')


def empty(name, loc):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    bpy.context.scene.collection.objects.link(e)
    return e


def ycyl(m, r1, r2, y0, y1, x=0.0, z=0.0, color=BLK, seg=12):
    m.between((x, y0, z), (x, y1, z), r1, r2, color=color, seg=seg)


def gun_obj(m):
    return m.to_object(vc_material("Gun", rough=0.6))


def arms(rh, lh, right_style=0):
    """rh/lh: hand positions. Builds ArmR and ArmL as separate objects (ArmL can follow a pump)."""
    rh, lh = Vector(rh), Vector(lh)
    a = Mesh("ArmR")
    re = rh + Vector((-0.1, 0.23, -0.1))
    a.sphere(0.045, rh, scale=(1.1, 1.2, 1), color=GLOVE)
    a.between(rh + Vector((0, 0.01, -0.02)), re, 0.042, color=GLOVE, kind='ell')
    a.between(re, re + Vector((-0.07, 0.29, -0.05)), 0.07, color=SLEEVE, kind='ell')
    a.cyl(0.06, 0.06, 0.04, re + Vector((-0.005, 0.01, 0)), rot=(65, 0, 18), color=CUFF)
    a.to_object(vc_material("Char", rough=0.8))
    b = Mesh("ArmL")
    le = lh + Vector((0.14, 0.25, -0.145))
    b.sphere(0.046, lh, scale=(1.15, 1.3, 0.9), color=GLOVE)
    b.between(lh + Vector((0, 0.01, -0.015)), le, 0.042, color=GLOVE, kind='ell')
    b.between(le, le + Vector((0.12, 0.32, -0.08)), 0.07, color=SLEEVE, kind='ell')
    b.cyl(0.06, 0.06, 0.04, le + Vector((0.005, 0.01, 0)), rot=(60, 0, -25), color=CUFF)
    b.to_object(vc_material("Char", rough=0.8))


def red_dot(g, y=-0.02, z=0.1):
    """Holographic sight (EOTech style): boxy base + rounded-rectangle window frame + glass pane.
    (y, z) = centre of the window. Glass is a separate object so the game can make it see-through."""
    hw, hh, cr, t, depth = 0.04, 0.029, 0.013, 0.0045, 0.012
    fy = y - 0.025  # frame sits at the front of the base
    # base housing (top stays below the window opening)
    g.box((0.05, 0.095, 0.03), (0, y - 0.005, z - hh - 0.017), color=BLK, bevel=0.004)
    g.box((0.044, 0.03, 0.01), (0, y + 0.03, z - hh - 0.002), color=BLK, bevel=0.003)  # rear control pod
    g.box((0.056, 0.05, 0.008), (0, y - 0.005, z - hh - 0.034), color=DK)  # rail clamp
    # rounded-rectangle frame built from short segments around the outline
    pts = []
    corners = [(hw - cr, hh - cr, 0), (-(hw - cr), hh - cr, 90), (-(hw - cr), -(hh - cr), 180), (hw - cr, -(hh - cr), 270)]
    for cx, cz, a0 in corners:
        for k in range(7):
            a = math.radians(a0 + k * 15)
            pts.append((cx + math.cos(a) * cr, cz + math.sin(a) * cr))
    pts.append(pts[0])
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        L = math.hypot(x2 - x1, z2 - z1)
        if L < 1e-5: continue
        th = math.atan2(z2 - z1, x2 - x1)
        nx, nz = -math.sin(th), math.cos(th)  # push frame outward so the opening keeps its size
        g.box((L + 0.0012, depth, t), ((x1 + x2) / 2 + nx * t / 2, fy, z + (z1 + z2) / 2 + nz * t / 2), rot=(0, -math.degrees(th), 0), color=BLK)
    gl = Mesh("Glass")
    gl.box((hw * 2, 0.002, hh * 2), (0, fy, z), color=C('#9fd6d2'))
    gl.to_object(vc_material("Glass"))


# ------------------------------------------------------------------ M4
def m4():
    reset()
    g = Mesh("Gun")
    g.box((0.05, 0.32, 0.085), (0, 0, 0), color=BLK, bevel=0.01)
    g.box((0.056, 0.3, 0.07), (0, -0.3, 0.0), color=TAN, bevel=0.015)
    for y in (-0.2, -0.28, -0.36):
        g.box((0.06, 0.02, 0.02), (0, y, 0.04), color=BLK)
    ycyl(g, 0.011, 0.011, -0.44, -0.66, z=0.005, seg=8)
    ycyl(g, 0.018, 0.018, -0.66, -0.72, z=0.005, color=DK, seg=8)
    g.box((0.012, 0.015, 0.06), (0, -0.44, 0.045), color=BLK)
    g.box((0.045, 0.24, 0.085), (0, 0.27, -0.025), color=TAN, bevel=0.02, smooth=True)
    g.box((0.05, 0.06, 0.1), (0, 0.38, -0.025), color=BLK, bevel=0.01)
    g.box((0.04, 0.05, 0.12), (0, 0.09, -0.085), rot=(-18, 0, 0), color=BLK, bevel=0.01)
    g.box((0.03, 0.06, 0.012), (0, 0.04, -0.045), color=BLK)
    g.box((0.052, 0.07, 0.02), (0.0, -0.02, 0.03), color=DK)  # ejection port cover
    red_dot(g, z=0.1)
    gun_obj(g)
    mg = Mesh("Mag")
    mg.box((0.034, 0.08, 0.17), (0, -0.06, -0.11), rot=(12, 0, 0), color=DK, bevel=0.008)
    gun_obj(mg)
    arms((0, 0.1, -0.1), (0.01, -0.3, -0.055))
    empty("Muzzle", (0, -0.73, 0.005)); empty("Sight", (0, -0.045, 0.1)); empty("Eject", (0.03, -0.02, 0.03))
    export(os.path.join(OUT, 'w_m4.glb'))


# ------------------------------------------------------------------ AK-47 (iron sights)
def ak():
    reset()
    g = Mesh("Gun")
    g.box((0.05, 0.34, 0.085), (0, 0, 0), color=STEEL, bevel=0.008)
    g.box((0.052, 0.18, 0.02), (0, -0.02, 0.05), color=STEEL, bevel=0.005)  # dust cover
    g.box((0.064, 0.24, 0.075), (0, -0.3, -0.005), color=WOOD, bevel=0.02, smooth=True)  # lower handguard
    ycyl(g, 0.018, 0.018, -0.18, -0.44, z=0.05, color=WOOD, seg=10)  # upper handguard
    ycyl(g, 0.011, 0.011, -0.42, -0.68, z=0.005, color=STEEL, seg=8)
    ycyl(g, 0.009, 0.009, -0.44, -0.58, z=0.045, color=STEEL, seg=8)  # gas tube
    g.box((0.03, 0.04, 0.05), (0, -0.6, 0.03), color=STEEL)
    g.box((0.01, 0.012, 0.04), (0, -0.62, 0.068), color=BLK)  # front post (top at z ~0.088)
    g.box((0.04, 0.01, 0.02), (0, -0.62, 0.058), color=BLK)  # post guard base
    for x in (-0.012, 0.012):  # rear sight notch
        g.box((0.012, 0.03, 0.02), (x, -0.12, 0.078), color=BLK)
    g.box((0.05, 0.04, 0.012), (0, -0.12, 0.062), color=STEEL)
    ycyl(g, 0.017, 0.017, -0.68, -0.72, z=0.005, color=DK, seg=8)
    g.box((0.045, 0.3, 0.085), (0, 0.31, -0.04), rot=(-7, 0, 0), color=WOOD, bevel=0.02, smooth=True)
    g.box((0.05, 0.03, 0.11), (0, 0.46, -0.06), rot=(-7, 0, 0), color=BLK, bevel=0.01)
    g.box((0.04, 0.05, 0.12), (0, 0.1, -0.085), rot=(-20, 0, 0), color=WOOD, bevel=0.012, smooth=True)
    g.box((0.03, 0.06, 0.012), (0, 0.04, -0.045), color=STEEL)
    gun_obj(g)
    mg = Mesh("Mag")
    mg.box((0.032, 0.075, 0.1), (0, -0.05, -0.085), rot=(12, 0, 0), color=C('#6a3a20'), bevel=0.006)
    mg.box((0.032, 0.075, 0.1), (0, -0.085, -0.17), rot=(32, 0, 0), color=C('#6a3a20'), bevel=0.006)
    gun_obj(mg)
    arms((0, 0.11, -0.1), (0.01, -0.3, -0.06))
    empty("Muzzle", (0, -0.73, 0.005)); empty("Sight", (0, -0.12, 0.084)); empty("Eject", (0.03, -0.02, 0.035))
    export(os.path.join(OUT, 'w_ak.glb'))


# ------------------------------------------------------------------ LMG
def lmg():
    reset()
    g = Mesh("Gun")
    g.box((0.07, 0.36, 0.1), (0, 0, 0), color=BLK, bevel=0.01)
    g.box((0.072, 0.2, 0.03), (0, -0.02, 0.06), color=DK, bevel=0.008)  # feed cover
    g.box((0.07, 0.2, 0.065), (0, -0.28, -0.005), color=BLK, bevel=0.012)  # handguard
    ycyl(g, 0.026, 0.026, -0.36, -0.58, z=0.005, color=DK, seg=10)  # shroud
    ycyl(g, 0.014, 0.014, -0.58, -0.86, z=0.005, color=BLK, seg=8)
    ycyl(g, 0.02, 0.02, -0.86, -0.91, z=0.005, color=DK, seg=8)
    g.box((0.012, 0.015, 0.06), (0, -0.82, 0.045), color=BLK)
    for x in (-0.012, 0.012):  # folded bipod
        ycyl(g, 0.007, 0.007, -0.6, -0.32, x=x, z=-0.035, color=BLK, seg=6)
    g.box((0.025, 0.2, 0.02), (0, -0.25, 0.115), color=BLK)  # carry handle
    for y in (-0.33, -0.17):
        g.box((0.02, 0.02, 0.05), (0, y, 0.09), color=BLK)
    g.box((0.05, 0.08, 0.1), (0, 0.28, -0.015), color=BLK, bevel=0.01)  # skeleton stock
    g.box((0.04, 0.2, 0.025), (0, 0.33, 0.025), color=BLK)
    g.box((0.04, 0.2, 0.025), (0, 0.33, -0.055), rot=(8, 0, 0), color=BLK)
    g.box((0.055, 0.04, 0.12), (0, 0.45, -0.02), color=DK, bevel=0.01)
    g.box((0.04, 0.05, 0.12), (0, 0.1, -0.09), rot=(-18, 0, 0), color=BLK, bevel=0.01)
    red_dot(g, y=0.06, z=0.135)
    gun_obj(g)
    mg = Mesh("Mag")
    mg.box((0.1, 0.13, 0.12), (0.03, -0.06, -0.1), color=OD, bevel=0.015, smooth=True)
    mg.box((0.06, 0.06, 0.012), (0.03, -0.06, -0.035), color=C('#c8a24a'))
    for i in range(5):  # belt
        mg.box((0.02, 0.012, 0.012), (0.04 - i * 0.012, -0.06, -0.03 + i * 0.012), color=C('#c8a24a'))
    gun_obj(mg)
    arms((0, 0.1, -0.11), (0.01, -0.3, -0.06))
    empty("Muzzle", (0, -0.92, 0.005)); empty("Sight", (0, 0.035, 0.135)); empty("Eject", (0.04, 0.0, 0.02))
    export(os.path.join(OUT, 'w_lmg.glb'))


# ------------------------------------------------------------------ Bolt-action sniper
def sniper():
    reset()
    g = Mesh("Gun")
    g.box((0.05, 0.3, 0.07), (0, 0, 0), color=BLK, bevel=0.01)
    ycyl(g, 0.016, 0.012, -0.15, -0.98, z=0.005, color=BLK, seg=10)
    ycyl(g, 0.02, 0.02, -0.98, -1.04, z=0.005, color=DK, seg=8)
    g.box((0.06, 0.5, 0.06), (0, -0.28, -0.025), color=C('#5b6340'), bevel=0.02, smooth=True)  # fore stock
    g.box((0.055, 0.34, 0.1), (0, 0.3, -0.05), rot=(-5, 0, 0), color=C('#5b6340'), bevel=0.025, smooth=True)
    g.box((0.05, 0.08, 0.03), (0, 0.26, 0.02), color=C('#5b6340'), bevel=0.01)  # cheek rest
    g.box((0.06, 0.03, 0.13), (0, 0.48, -0.06), color=BLK, bevel=0.01)
    g.box((0.04, 0.05, 0.1), (0, 0.1, -0.09), rot=(-25, 0, 0), color=C('#5b6340'), bevel=0.012)
    g.box((0.03, 0.06, 0.06), (0, -0.04, -0.07), color=BLK)  # mag
    # scope
    ycyl(g, 0.02, 0.02, -0.16, 0.12, z=0.085, color=BLK, seg=14)
    ycyl(g, 0.032, 0.022, -0.26, -0.16, z=0.085, color=BLK, seg=14)
    ycyl(g, 0.026, 0.02, 0.18, 0.12, z=0.085, color=BLK, seg=14)
    g.cyl(0.012, 0.012, 0.03, (0, -0.02, 0.115), color=DK, seg=8)
    g.cyl(0.012, 0.012, 0.03, (0.03, -0.02, 0.085), rot=(0, 90, 0), color=DK, seg=8)
    for y in (-0.1, 0.06):
        g.box((0.035, 0.025, 0.05), (0, y, 0.05), color=BLK)
    gun_obj(g)
    b = Mesh("Bolt")
    b.between((0.02, 0.06, 0.02), (0.075, 0.07, -0.0), 0.007, color=STEEL, seg=6)
    b.sphere(0.014, (0.08, 0.07, -0.003), color=STEEL, seg=8, rings=6)
    gun_obj(b)
    arms((0, 0.11, -0.11), (0.01, -0.32, -0.07))
    empty("Muzzle", (0, -1.05, 0.005)); empty("Sight", (0, 0.18, 0.085)); empty("Eject", (0.03, 0.03, 0.03))
    export(os.path.join(OUT, 'w_sniper.glb'))


# ------------------------------------------------------------------ Pump shotgun
def shotgun():
    reset()
    g = Mesh("Gun")
    g.box((0.05, 0.26, 0.08), (0, 0, 0), color=BLK, bevel=0.01)
    ycyl(g, 0.015, 0.015, -0.12, -0.72, z=0.022, color=BLK, seg=10)
    ycyl(g, 0.013, 0.013, -0.12, -0.62, z=-0.018, color=DK, seg=10)
    g.sphere(0.006, (0, -0.71, 0.042), color=C('#d8d8d8'), seg=6, rings=4)  # bead
    g.box((0.045, 0.27, 0.085), (0, 0.27, -0.035), rot=(-6, 0, 0), color=WOOD, bevel=0.02, smooth=True)
    g.box((0.05, 0.03, 0.11), (0, 0.41, -0.05), rot=(-6, 0, 0), color=BLK, bevel=0.01)
    g.box((0.03, 0.06, 0.012), (0, 0.04, -0.045), color=BLK)
    g.box((0.052, 0.06, 0.03), (0, 0.0, 0.02), color=DK)
    for x in (-0.014, 0.014):
        g.box((0.008, 0.012, 0.03), (x, 0.08, 0.055), color=BLK)
    g.box((0.036, 0.012, 0.008), (0, 0.08, 0.042), color=BLK)
    g.sphere(0.006, (0, -0.71, 0.058), color=C('#e8e8e8'), seg=6, rings=4)
    g.box((0.006, 0.01, 0.024), (0, -0.71, 0.046), color=BLK)
    gun_obj(g)
    p = Mesh("Pump")
    p.box((0.058, 0.18, 0.055), (0, -0.33, -0.02), color=WOOD, bevel=0.015, smooth=True)
    for y in (-0.38, -0.33, -0.28):
        p.box((0.06, 0.008, 0.057), (0, y, -0.02), color=C('#6a3a20'))
    gun_obj(p)
    arms((0, 0.1, -0.095), (0.01, -0.33, -0.065))
    empty("Muzzle", (0, -0.73, 0.022)); empty("Sight", (0, 0.08, 0.058)); empty("Eject", (0.03, 0.0, 0.02))
    export(os.path.join(OUT, 'w_shotgun.glb'))


# ------------------------------------------------------------------ RPG-7
def warhead(m, y0=-0.45):
    ycyl(m, 0.028, 0.028, y0, y0 - 0.1, color=OD, seg=10)
    ycyl(m, 0.045, 0.045, y0 - 0.1, y0 - 0.27, color=OD, seg=12)
    ycyl(m, 0.045, 0.012, y0 - 0.27, y0 - 0.4, color=OD, seg=12)
    ycyl(m, 0.01, 0.002, y0 - 0.4, y0 - 0.43, color=DK, seg=6)


def rpg():
    reset()
    g = Mesh("Gun")
    ycyl(g, 0.04, 0.04, -0.45, 0.42, color=C('#4b5145'), seg=14)
    ycyl(g, 0.047, 0.047, -0.16, 0.16, color=WOOD, seg=14)
    ycyl(g, 0.04, 0.062, 0.42, 0.6, color=C('#4b5145'), seg=14)
    g.box((0.035, 0.05, 0.1), (0, -0.06, -0.085), rot=(-10, 0, 0), color=WOOD, bevel=0.01)  # front grip
    g.box((0.035, 0.05, 0.11), (0, 0.18, -0.09), rot=(-15, 0, 0), color=BLK, bevel=0.01)  # trigger grip
    g.box((0.012, 0.014, 0.05), (0, -0.32, 0.06), color=BLK)  # front sight
    g.box((0.03, 0.014, 0.03), (0, 0.05, 0.055), color=BLK)  # rear sight leaf
    gun_obj(g)
    w = Mesh("Warhead")
    warhead(w)
    gun_obj(w)
    arms((0, 0.18, -0.12), (0.01, -0.06, -0.11))
    empty("Muzzle", (0, -0.85, 0.0)); empty("Sight", (0, 0.05, 0.075)); empty("Eject", (0, 0.6, 0.0))
    export(os.path.join(OUT, 'w_rpg.glb'))


# ------------------------------------------------------------------ projectiles + crates
def projectiles():
    reset()
    r = Mesh("Rocket")
    warhead(r, y0=0.0)
    ycyl(r, 0.012, 0.012, 0.0, 0.25, color=DK, seg=8)
    for a in range(4):
        ang = a * 90
        r.box((0.004, 0.08, 0.05), (0, 0.22, 0), rot=(0, ang, 0), color=DK)
    o = r.to_object(vc_material("Gun", rough=0.6))
    gr = Mesh("Grenade")
    gr.sphere(0.035, (0, 0, 0), scale=(1, 1, 1.25), color=C('#4d5a33'), seg=12, rings=8)
    gr.cyl(0.012, 0.012, 0.03, (0, 0, 0.05), color=C('#9a9a9a'), seg=8)
    gr.box((0.01, 0.015, 0.07), (0.022, 0, 0.02), rot=(0, 12, 0), color=C('#9a9a9a'))
    o2 = gr.to_object(vc_material("Gun", rough=0.6))
    o2.location.x = 0.5
    export(os.path.join(OUT, 'projectiles.glb'))


def crates():
    reset()
    a = Mesh("AmmoCrate")
    a.box((0.8, 0.5, 0.42), (0, 0, 0.21), color=C('#4b5a34'), bevel=0.02)
    a.box((0.84, 0.54, 0.06), (0, 0, 0.44), color=C('#3f4c2b'), bevel=0.015)
    a.box((0.6, 0.012, 0.1), (0, -0.256, 0.25), color=C('#e0b62e'))
    for i in range(5):  # stencilled rounds
        a.box((0.03, 0.013, 0.09), (-0.12 + i * 0.06, -0.262, 0.25), color=C('#2a2a20'))
    for x in (-0.42, 0.42):
        a.box((0.04, 0.2, 0.05), (x, 0, 0.3), color=C('#2a2a20'))
    ob = a.to_object(vc_material("Prop"))
    b = Mesh("Armory")
    b.box((1.6, 0.6, 0.5), (0, 0, 0.25), color=C('#3e4a33'), bevel=0.02)
    b.box((1.64, 0.64, 0.05), (0, 0, 0.52), color=C('#34402b'), bevel=0.015)
    b.box((1.2, 0.012, 0.12), (0, -0.306, 0.3), color=C('#e0b62e'))
    b.box((0.08, 0.6, 1.0), (-0.75, 0.1, 1.0), color=C('#5b4a35'))  # rack posts
    b.box((0.08, 0.6, 1.0), (0.75, 0.1, 1.0), color=C('#5b4a35'))
    b.box((1.6, 0.08, 0.08), (0, 0.1, 1.45), color=C('#5b4a35'))
    for i, x in enumerate((-0.45, -0.15, 0.15, 0.45)):  # rifles standing in the rack
        b.box((0.06, 0.05, 0.9), (x, 0.15, 0.98), rot=(0, (i - 1.5) * 3, 0), color=BLK)
        b.box((0.07, 0.08, 0.25), (x, 0.14, 0.65), color=WOOD if i % 2 else BLK)
        b.box((0.03, 0.08, 0.12), (x, 0.08, 0.9), color=DK)
    ob2 = b.to_object(vc_material("Prop"))
    ob2.location.x = 2
    export(os.path.join(OUT, 'crates.glb'))


if __name__ == '__main__':
    for f in (m4, ak, lmg, sniper, shotgun, rpg, projectiles, crates):
        f()
