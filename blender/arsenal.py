"""The big arsenal: a parametric gun builder + bespoke pistols, launchers and melee weapons.
Every viewmodel exports: Gun, optional moving part (Mag/Pump/Bolt/Warhead/Cyl), ArmR, ArmL, empties Muzzle/Sight/Eject.
Blender coords: Z up, barrel points -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import reset, hexcol as C, Mesh, vc_material, export
from weapons import arms, red_dot, ycyl, empty, gun_obj, warhead, BLK, DK, TAN, WOOD, OD, STEEL, GLOVE, SLEEVE, CUFF

OUT = '/home/claude/hold-the-line/game/models'
FDE, GREEN, POLY, WOOD2 = C('#9c8562'), C('#3f4a36'), C('#2f3236'), C('#a0612f')


def iron(g, y_rear, y_front, z, post_h=0.035):
    for x in (-0.011, 0.011):
        g.box((0.009, 0.02, 0.018), (x, y_rear, z - 0.004), color=BLK)
    g.box((0.034, 0.02, 0.01), (0, y_rear, z - 0.016), color=BLK)
    g.box((0.008, 0.01, post_h), (0, y_front, z - post_h / 2 + 0.002), color=BLK)
    g.box((0.03, 0.01, 0.01), (0, y_front, z - post_h + 0.004), color=BLK)


def scope(g, y, z, length=0.26, r=0.02, bell=0.03):
    ycyl(g, r, r, y - length / 2 + 0.05, y + length / 2 - 0.04, z=z, seg=14)
    ycyl(g, bell, r, y - length / 2, y - length / 2 + 0.06, z=z, seg=14)
    ycyl(g, r + 0.005, r, y + length / 2, y + length / 2 - 0.05, z=z, seg=14)
    g.cyl(0.011, 0.011, 0.025, (0, y, z + r + 0.008), color=DK, seg=8)
    g.cyl(0.011, 0.011, 0.025, (r + 0.008, y, z), rot=(0, 90, 0), color=DK, seg=8)
    for dy in (-length * 0.25, length * 0.25):
        g.box((0.03, 0.022, z - 0.03), (0, y + dy, (z + 0.03) / 2), color=BLK)


def rifle(name, rec=(0.05, 0.3, 0.085), rec_col=BLK, rec_y=0.0, hg=(0.056, 0.26, 0.07), hg_col=TAN, barrel=0.22, br=0.011,
          muzzle='flash', stock='fixed', stock_col=None, stock_l=0.24, grip_y=0.09, grip_col=BLK, mag='straight', mag_col=DK,
          mag_y=None, mag_l=0.17, sight='holo', sight_y=None, bullpup=False, extra=None, top_rail=True):
    reset()
    g = Mesh("Gun")
    w, l, h = rec
    ztop = h / 2
    g.box(rec, (0, rec_y, 0), color=rec_col, bevel=0.01)
    yf = rec_y - l / 2  # receiver front
    if top_rail:
        g.box((0.026, l * 0.8, 0.012), (0, rec_y, ztop + 0.006), color=BLK)
    if hg:
        g.box(hg, (0, yf - hg[1] / 2, 0), color=hg_col, bevel=0.012)
        yb = yf - hg[1]
    else:
        yb = yf
    ycyl(g, br, br, yb + 0.02, yb - barrel, z=0.005, color=BLK, seg=8)
    ym = yb - barrel
    if muzzle == 'flash':
        ycyl(g, br + 0.007, br + 0.007, ym, ym - 0.06, z=0.005, color=DK, seg=8); ym -= 0.06
    elif muzzle == 'brake':
        g.box((0.06, 0.08, 0.035), (0, ym - 0.04, 0.005), color=DK, bevel=0.005); ym -= 0.08
    elif muzzle == 'supp':
        ycyl(g, 0.022, 0.022, ym, ym - 0.17, z=0.005, color=BLK, seg=12); ym -= 0.17
    # stock
    sc = stock_col or rec_col
    yr = rec_y + l / 2
    if stock == 'fixed':
        g.box((0.045, stock_l, 0.085), (0, yr + stock_l / 2, -0.02), color=sc, bevel=0.02, smooth=True)
        g.box((0.05, 0.03, 0.105), (0, yr + stock_l, -0.025), color=BLK, bevel=0.01)
    elif stock == 'wood':
        g.box((0.045, stock_l, 0.09), (0, yr + stock_l / 2, -0.04), rot=(-7, 0, 0), color=sc, bevel=0.02, smooth=True)
        g.box((0.05, 0.03, 0.11), (0, yr + stock_l, -0.06), rot=(-7, 0, 0), color=BLK, bevel=0.01)
    elif stock == 'skeleton':
        g.box((0.03, stock_l, 0.02), (0, yr + stock_l / 2, 0.02), color=sc)
        g.box((0.03, stock_l, 0.02), (0, yr + stock_l / 2, -0.05), rot=(7, 0, 0), color=sc)
        g.box((0.045, 0.03, 0.11), (0, yr + stock_l, -0.02), color=BLK, bevel=0.01)
    elif stock == 'wire':
        for z in (0.0, -0.045):
            ycyl(g, 0.006, 0.006, yr, yr + stock_l, z=z, color=STEEL, seg=6)
        g.box((0.04, 0.012, 0.07), (0, yr + stock_l, -0.022), color=STEEL)
    # grip + trigger guard
    g.box((0.04, 0.05, 0.12), (0, grip_y, -h / 2 - 0.045), rot=(-18, 0, 0), color=grip_col, bevel=0.01)
    g.box((0.03, 0.06, 0.012), (0, grip_y - 0.05, -h / 2 - 0.005), color=BLK)
    # sight
    sy = sight_y if sight_y is not None else rec_y - 0.03
    if sight == 'holo':
        red_dot(g, y=sy - 0.02, z=ztop + 0.057); s_loc = (0, sy - 0.045, ztop + 0.057)
    elif sight == 'iron':
        iron(g, yr - 0.04, yb + 0.02, ztop + 0.03); s_loc = (0, yr - 0.04, ztop + 0.033)
    elif sight == 'scope':
        scope(g, sy, ztop + 0.055); s_loc = (0, sy + 0.16, ztop + 0.055)
    elif sight == 'carry':  # carry-handle peep (M16 / FAMAS style)
        g.box((0.025, l * 0.6, 0.02), (0, rec_y, ztop + 0.045), color=rec_col)
        for y in (rec_y - l * 0.25, rec_y + l * 0.25):
            g.box((0.02, 0.02, 0.04), (0, y, ztop + 0.02), color=rec_col)
        iron(g, rec_y + l * 0.28, yb + 0.02, ztop + 0.072, post_h=0.06); s_loc = (0, rec_y + l * 0.28, ztop + 0.075)
    if extra:
        extra(g, locals())
    gun_obj(g)
    # moving part
    mgm = Mesh("Mag")
    my = mag_y if mag_y is not None else yf + 0.07
    if mag == 'straight':
        mgm.box((0.032, 0.075, mag_l), (0, my, -h / 2 - mag_l / 2 + 0.01), rot=(10, 0, 0), color=mag_col, bevel=0.006)
    elif mag == 'curved':
        mgm.box((0.032, 0.072, mag_l * 0.55), (0, my, -h / 2 - mag_l * 0.25), rot=(12, 0, 0), color=mag_col, bevel=0.006)
        mgm.box((0.032, 0.072, mag_l * 0.55), (0, my - 0.035, -h / 2 - mag_l * 0.72), rot=(32, 0, 0), color=mag_col, bevel=0.006)
    elif mag == 'drum':
        mgm.cyl(0.075, 0.075, 0.07, (0, my, -h / 2 - 0.08), rot=(0, 90, 0), color=mag_col, seg=18)
        mgm.box((0.034, 0.05, 0.06), (0, my, -h / 2 - 0.02), color=mag_col)
    elif mag == 'box':
        mgm.box((0.1, 0.13, 0.12), (0.03, my, -h / 2 - 0.06), color=mag_col, bevel=0.015, smooth=True)
    elif mag == 'short':
        mgm.box((0.03, 0.06, mag_l), (0, my, -h / 2 - mag_l / 2 + 0.01), rot=(5, 0, 0), color=mag_col, bevel=0.005)
    if mag == 'none': mgm.bm.free()
    else: gun_obj(mgm)
    lh_y = (yf - hg[1] / 2) if hg else yf - 0.04
    if bullpup:
        lh_y = yf - 0.05 if not hg else lh_y
    arms((0, grip_y + 0.01, -h / 2 - 0.06), (0.01, lh_y, -(hg[2] / 2 if hg else h / 2) - 0.025))
    empty("Muzzle", (0, ym - 0.01, 0.005)); empty("Sight", s_loc); empty("Eject", (0.03, rec_y - 0.02, 0.03))
    export(os.path.join(OUT, f'w_{name}.glb'))


# ---------------------------------------------------------------- bespoke shapes via extra()
def p90_extra(g, L):
    g.box((0.07, 0.42, 0.11), (0, 0.04, -0.02), color=POLY, bevel=0.03, smooth=True)  # body shell
    g.box((0.035, 0.08, 0.06), (0, -0.04, -0.09), color=POLY, bevel=0.015)  # thumbhole front
    g.box((0.04, 0.34, 0.03), (0, 0.02, 0.055), color=C('#6a6f66'))  # translucent top mag look


def vector_extra(g, L):
    g.box((0.05, 0.12, 0.12), (0, -0.02, -0.08), color=BLK, bevel=0.015)  # angled lower


def barrett_extra(g, L):
    g.box((0.08, 0.5, 0.05), (0, -0.05, -0.065), color=GREEN, bevel=0.01)
    for x in (-0.03, 0.03):
        g.between((x, -0.45, -0.04), (x * 2, -0.6, -0.13), 0.008, color=BLK, seg=6)  # bipod legs


def aa12_extra(g, L):
    ycyl(g, 0.03, 0.03, -0.2, -0.4, z=0.01, color=BLK, seg=12)  # barrel shroud


def svd_extra(g, L):
    g.box((0.04, 0.06, 0.12), (0, 0.27, -0.06), color=WOOD2, bevel=0.01)  # thumbhole web


def m32_extra(g, L):
    # revolving cylinder
    g.cyl(0.075, 0.075, 0.2, (0, -0.07, -0.02), rot=(90, 0, 0), color=C('#3c4033'), seg=16)
    for a in range(6):
        ang = a * math.pi / 3
        g.cyl(0.022, 0.022, 0.205, (math.cos(ang) * 0.048, -0.07, -0.02 + math.sin(ang) * 0.048), rot=(90, 0, 0), color=BLK, seg=8)
    ycyl(g, 0.026, 0.026, -0.17, -0.38, z=0.0, color=C('#3c4033'), seg=12)
    g.box((0.035, 0.05, 0.1), (0, -0.25, -0.07), rot=(-10, 0, 0), color=BLK)  # fore grip


def javelin():
    reset()
    g = Mesh("Gun")
    ycyl(g, 0.065, 0.065, -0.6, 0.55, color=C('#4d5a3a'), seg=16)
    ycyl(g, 0.075, 0.075, -0.62, -0.5, color=C('#3f4a30'), seg=16)
    ycyl(g, 0.075, 0.075, 0.45, 0.57, color=C('#3f4a30'), seg=16)
    g.box((0.16, 0.22, 0.14), (-0.09, 0.05, -0.02), color=C('#5b6340'), bevel=0.02, smooth=True)  # CLU
    g.box((0.08, 0.06, 0.05), (-0.05, 0.19, 0.02), color=BLK, bevel=0.015)  # eyepiece
    for x in (-0.15, -0.02):
        g.box((0.025, 0.05, 0.1), (x, 0.08, -0.11), rot=(-10, 0, 0), color=BLK)  # handles
    gun_obj(g)
    w = Mesh("Warhead"); ycyl(w, 0.055, 0.055, -0.6, -0.64, color=C('#d8d0b0'), seg=14); gun_obj(w)
    arms((0.0, 0.1, -0.15), (-0.17, 0.08, -0.15))
    empty("Muzzle", (0, -0.65, 0.0)); empty("Sight", (-0.05, 0.22, 0.02)); empty("Eject", (0, 0.6, 0))
    export(os.path.join(OUT, 'w_javelin.glb'))


# ---------------------------------------------------------------- pistols
def pistol(name, kind):
    reset()
    g = Mesh("Gun")
    sl = Mesh("Cyl" if kind == 'rev' else "Slide")  # moving part: slide kicks back / cylinder turns
    if kind == '1911':
        sl.box((0.028, 0.2, 0.034), (0, -0.04, 0.0), color=STEEL, bevel=0.004)
        g.box((0.026, 0.17, 0.02), (0, -0.03, -0.025), color=STEEL)
        g.box((0.03, 0.05, 0.11), (0, 0.04, -0.075), rot=(-14, 0, 0), color=WOOD, bevel=0.008)
        ylen, top = 0.2, 0.017
    elif kind == 'deagle':
        sl.box((0.034, 0.26, 0.045), (0, -0.06, 0.0), color=C('#8a8d90'), bevel=0.004)
        sl.box((0.03, 0.12, 0.012), (0, -0.12, 0.028), color=C('#8a8d90'))
        g.box((0.03, 0.2, 0.025), (0, -0.05, -0.032), color=C('#6e7174'))
        g.box((0.034, 0.055, 0.12), (0, 0.04, -0.085), rot=(-14, 0, 0), color=BLK, bevel=0.008)
        ylen, top = 0.26, 0.023
    elif kind == 'glock':
        sl.box((0.027, 0.18, 0.032), (0, -0.03, 0.0), color=BLK, bevel=0.005)
        g.box((0.028, 0.15, 0.022), (0, -0.02, -0.026), color=POLY, bevel=0.005)
        g.box((0.031, 0.05, 0.11), (0, 0.04, -0.075), rot=(-18, 0, 0), color=POLY, bevel=0.01)
        g.box((0.031, 0.04, 0.04), (0, 0.04, -0.15), color=POLY)  # extended mag base
        ylen, top = 0.18, 0.016
    else:  # revolver
        ycyl(g, 0.012, 0.012, -0.05, -0.24, z=0.005, color=STEEL, seg=10)
        g.box((0.02, 0.18, 0.012), (0, -0.14, 0.023), color=STEEL)
        g.box((0.028, 0.1, 0.05), (0, 0.0, 0.0), color=STEEL, bevel=0.006)
        sl.cyl(0.03, 0.03, 0.06, (0, -0.015, 0.0), rot=(90, 0, 0), color=STEEL, seg=12)
        g.box((0.032, 0.05, 0.1), (0, 0.06, -0.07), rot=(-22, 0, 0), color=WOOD, bevel=0.012, smooth=True)
        ylen, top = 0.24, 0.03
    g.box((0.022, 0.04, 0.008), (0, 0.0, -0.045), color=BLK)  # trigger guard
    for x in (-0.007, 0.007):
        g.box((0.006, 0.012, 0.012), (x, 0.04, top + 0.006), color=BLK)
    g.box((0.005, 0.01, 0.012), (0, -ylen + 0.06 if kind != 'rev' else -0.23, top + 0.006), color=BLK)
    gun_obj(g); gun_obj(sl)
    arms((0, 0.055, -0.07), (0.03, 0.085, -0.125))
    empty("Muzzle", (0, -ylen + 0.01 if kind != 'rev' else -0.25, 0.005)); empty("Sight", (0, 0.04, top + 0.012)); empty("Eject", (0.02, -0.01, 0.02))
    export(os.path.join(OUT, f'w_{name}.glb'))


def double_barrel():
    reset()
    g = Mesh("Gun")
    for x in (-0.016, 0.016):
        ycyl(g, 0.016, 0.016, -0.05, -0.68, x=x, z=0.01, color=STEEL, seg=10)
    g.box((0.06, 0.12, 0.05), (0, 0.02, -0.005), color=STEEL, bevel=0.008)
    g.box((0.05, 0.22, 0.04), (0, -0.2, -0.025), color=WOOD2, bevel=0.012, smooth=True)
    g.box((0.045, 0.3, 0.09), (0, 0.24, -0.045), rot=(-9, 0, 0), color=WOOD2, bevel=0.02, smooth=True)
    g.sphere(0.006, (0, -0.67, 0.032), color=C('#e8e8e8'), seg=6, rings=4)
    g.box((0.025, 0.05, 0.01), (0, 0.06, -0.04), color=STEEL)
    gun_obj(g)
    m = Mesh("Lever"); m.box((0.05, 0.02, 0.03), (0, 0.075, 0.015), color=STEEL); gun_obj(m)  # breach lever
    arms((0, 0.12, -0.09), (0.01, -0.2, -0.06))
    empty("Muzzle", (0, -0.69, 0.01)); empty("Sight", (0, 0.07, 0.04)); empty("Eject", (0.0, 0.05, 0.03))
    export(os.path.join(OUT, 'w_db.glb'))


# ---------------------------------------------------------------- melee (held in the right hand, blade forward/up)
def arm_r_only(rh):
    a = Mesh("ArmR")
    rh = Vector(rh); re = rh + Vector((-0.1, 0.23, -0.12))
    a.sphere(0.047, rh, scale=(1.1, 1.2, 1.1), color=GLOVE)
    a.between(rh + Vector((0, 0.01, -0.02)), re, 0.043, color=GLOVE, kind='ell')
    a.between(re, re + Vector((-0.07, 0.29, -0.06)), 0.07, color=SLEEVE, kind='ell')
    a.cyl(0.06, 0.06, 0.04, re, rot=(65, 0, 18), color=CUFF)
    a.to_object(vc_material("Char", rough=0.8))


def melee(name, kind):
    reset()
    g = Mesh("Gun")
    if kind == 'knife':
        g.box((0.03, 0.12, 0.03), (0, 0.04, 0), color=BLK, bevel=0.008, smooth=True)
        g.box((0.06, 0.012, 0.025), (0, -0.025, 0), color=DK)
        g.box((0.006, 0.17, 0.035), (0, -0.115, 0.004), color=C('#b9bec2'))
        g.box((0.006, 0.04, 0.02), (0, -0.21, 0.012), rot=(-30, 0, 0), color=C('#b9bec2'))
        tip = (0, -0.23, 0.02)
    elif kind == 'machete':
        g.box((0.03, 0.13, 0.032), (0, 0.04, 0), color=C('#3a2a1e'), bevel=0.008, smooth=True)
        g.box((0.005, 0.44, 0.05), (0, -0.25, 0.008), color=C('#9aa0a4'))
        g.box((0.005, 0.08, 0.06), (0, -0.46, 0.013), rot=(-12, 0, 0), color=C('#9aa0a4'))
        tip = (0, -0.5, 0.02)
    elif kind == 'axe':
        ycyl(g, 0.017, 0.02, 0.08, -0.55, color=C('#c99a5b'), seg=8)
        g.box((0.022, 0.06, 0.16), (0, -0.52, 0.04), color=C('#b3241c'), bevel=0.01)
        g.box((0.006, 0.08, 0.19), (0, -0.52, 0.05), color=C('#c8c8c8'))
        g.box((0.03, 0.05, 0.07), (0, -0.52, -0.06), color=C('#b3241c'))
        tip = (0, -0.55, 0.12)
    else:  # bat
        ycyl(g, 0.016, 0.02, 0.08, -0.15, color=C('#2a2a2a'), seg=10)
        ycyl(g, 0.02, 0.038, -0.15, -0.62, color=C('#d4a565'), seg=12)
        g.sphere(0.038, (0, -0.62, 0), scale=(1, 0.5, 1), color=C('#d4a565'), seg=12, rings=6)
        tip = (0, -0.62, 0)
    gun_obj(g)
    arm_r_only((0, 0.05, -0.01))
    empty("Muzzle", tip); empty("Sight", (0, 0, 0.1)); empty("Eject", (0, 0, 0))
    export(os.path.join(OUT, f'w_{name}.glb'))


SPECS = {
    # assault rifles
    'm16': dict(rec=(0.05, 0.32, 0.085), hg=(0.06, 0.3, 0.07), hg_col=BLK, barrel=0.24, stock='fixed', mag='straight', sight='carry'),
    'fal': dict(rec=(0.052, 0.34, 0.09), rec_col=STEEL, hg=(0.062, 0.22, 0.07), hg_col=WOOD2, barrel=0.26, stock='wood', stock_col=WOOD2, stock_l=0.28, mag='straight', mag_l=0.13, sight='iron', grip_col=WOOD2),
    'scar': dict(rec=(0.055, 0.34, 0.09), rec_col=FDE, hg=(0.062, 0.26, 0.075), hg_col=FDE, barrel=0.2, stock='skeleton', stock_col=FDE, mag='straight', mag_l=0.14, mag_col=BLK, sight='holo'),
    'g36': dict(rec=(0.055, 0.3, 0.09), rec_col=C('#2f3a34'), hg=(0.064, 0.2, 0.08), hg_col=C('#2f3a34'), barrel=0.15, stock='skeleton', stock_col=C('#2f3a34'), mag='straight', mag_col=C('#6f7f78'), sight='holo'),
    'aug': dict(rec=(0.06, 0.5, 0.1), rec_col=C('#4a5a3a'), rec_y=0.08, hg=None, barrel=0.3, stock='none', grip_y=-0.13, mag='straight', mag_y=0.12, mag_col=C('#bfc4b8'), sight='holo', sight_y=-0.02, bullpup=True),
    'famas': dict(rec=(0.06, 0.48, 0.1), rec_col=C('#3b3d3a'), rec_y=0.08, hg=None, barrel=0.22, stock='none', grip_y=-0.12, mag='straight', mag_y=0.13, mag_l=0.13, sight='carry', bullpup=True),
    # smgs
    'mp5': dict(rec=(0.048, 0.26, 0.08), hg=(0.058, 0.14, 0.065), hg_col=BLK, barrel=0.05, muzzle='flash', stock='fixed', stock_col=BLK, stock_l=0.18, mag='curved', mag_l=0.2, sight='iron'),
    'mp7': dict(rec=(0.045, 0.22, 0.08), hg=None, barrel=0.08, muzzle='supp', stock='wire', stock_l=0.16, grip_y=0.04, mag='short', mag_y=0.04, mag_l=0.12, sight='holo'),
    'uzi': dict(rec=(0.05, 0.28, 0.07), rec_col=C('#3a3c3e'), hg=None, barrel=0.06, muzzle='none', stock='wire', stock_l=0.18, grip_y=0.0, mag='short', mag_y=0.0, mag_l=0.13, sight='iron', top_rail=False),
    'p90': dict(rec=(0.05, 0.3, 0.06), rec_col=POLY, rec_y=0.06, hg=None, barrel=0.12, muzzle='flash', stock='none', grip_y=-0.07, mag='none', sight='holo', sight_y=0.04, bullpup=True, extra=p90_extra),
    'vector': dict(rec=(0.05, 0.26, 0.09), hg=(0.054, 0.12, 0.06), hg_col=BLK, barrel=0.05, muzzle='flash', stock='skeleton', mag='short', mag_l=0.16, mag_y=-0.07, sight='holo', extra=vector_extra),
    # lmg
    'pkm': dict(rec=(0.06, 0.36, 0.1), rec_col=STEEL, hg=(0.03, 0.1, 0.03), hg_col=STEEL, barrel=0.4, br=0.014, muzzle='flash', stock='wood', stock_col=WOOD2, stock_l=0.3, grip_col=WOOD2, mag='box', mag_col=C('#4f5a3a'), sight='iron'),
    # marksman / sniper
    'm14': dict(rec=(0.055, 0.36, 0.09), rec_col=C('#55593f'), hg=(0.064, 0.24, 0.08), hg_col=C('#55593f'), barrel=0.24, stock='fixed', stock_col=C('#55593f'), stock_l=0.26, mag='straight', mag_l=0.11, sight='scope', sight_y=0.0),
    'svd': dict(rec=(0.05, 0.38, 0.08), rec_col=STEEL, hg=(0.06, 0.2, 0.065), hg_col=WOOD2, barrel=0.42, br=0.01, stock='skeleton', stock_col=WOOD2, stock_l=0.3, mag='straight', mag_l=0.12, sight='scope', sight_y=0.0, grip_col=WOOD2, extra=svd_extra),
    'barrett': dict(rec=(0.075, 0.5, 0.1), rec_col=GREEN, hg=None, barrel=0.55, br=0.018, muzzle='brake', stock='fixed', stock_col=GREEN, stock_l=0.22, grip_y=0.06, mag='short', mag_y=0.15, mag_l=0.09, mag_col=BLK, sight='scope', sight_y=0.0, extra=barrett_extra),
    # shotguns
    'aa12': dict(rec=(0.06, 0.32, 0.1), rec_col=C('#2b2e30'), hg=(0.062, 0.12, 0.08), hg_col=C('#2b2e30'), barrel=0.16, br=0.016, muzzle='flash', stock='fixed', stock_l=0.22, mag='drum', mag_y=-0.07, mag_col=C('#2b2e30'), sight='holo', extra=aa12_extra),
    # launcher
    'm32': dict(rec=(0.05, 0.16, 0.09), rec_col=C('#3c4033'), rec_y=0.06, hg=None, barrel=0.02, br=0.026, muzzle='none', stock='skeleton', stock_col=C('#3c4033'), stock_l=0.22, grip_y=0.09, mag='none', sight='holo', sight_y=0.02, extra=m32_extra, top_rail=False),
}

if __name__ == '__main__':
    only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else None
    for n, sp in SPECS.items():
        if only and n not in only: continue
        rifle(n, **sp)
    jobs = {'javelin': javelin, 'db': double_barrel,
            'm1911': lambda: pistol('m1911', '1911'), 'deagle': lambda: pistol('deagle', 'deagle'),
            'glock': lambda: pistol('glock', 'glock'), 'magnum': lambda: pistol('magnum', 'rev'),
            'knife': lambda: melee('knife', 'knife'), 'machete': lambda: melee('machete', 'machete'),
            'axe': lambda: melee('axe', 'axe'), 'bat': lambda: melee('bat', 'bat')}
    for n, f in jobs.items():
        if only and n not in only: continue
        f()
