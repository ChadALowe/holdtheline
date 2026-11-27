"""Quad bike and pickup 'technical' with a .50 cal. Blender coords: Z up, front = -Y.
Wheels / turret / gun are separate objects built around their own pivot (object origin) so the game can spin/steer/aim them."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import reset, hexcol as C, Mesh, vc_material, export
from weapons import ycyl

OUT = '/home/claude/hold-the-line/game/models'
BLK, DK, STEEL, OD, TAN, GLASS = C('#202224'), C('#3a3d40'), C('#7d8288'), C('#4b5a34'), C('#c9b48a'), C('#2c3f4a')


def wheel(name, loc, r, w, hub=STEEL):
    m = Mesh(name)
    m.cyl(r, r, w, (0, 0, 0), rot=(0, 90, 0), color=BLK, seg=16)
    m.cyl(r * 0.55, r * 0.55, w + 0.02, (0, 0, 0), rot=(0, 90, 0), color=hub, seg=10)
    for k in range(8):  # tread blocks
        a = k * math.pi / 4
        m.box((w * 1.02, 0.07, 0.05), (0, math.cos(a) * r, math.sin(a) * r), rot=(math.degrees(a), 0, 0), color=C('#151515'))
    o = m.to_object(vc_material("Veh", rough=0.7))
    o.location = loc
    return o


reset()
# ---------------- quad bike ----------------
q = Mesh("Quad")
q.box((0.6, 1.3, 0.22), (0, 0, 0.5), color=DK, bevel=0.04)                       # frame
q.box((0.75, 0.75, 0.32), (0, -0.05, 0.72), color=C('#b3261e'), bevel=0.08, smooth=True)  # body / tank
q.box((0.42, 0.62, 0.14), (0, 0.38, 0.82), color=BLK, bevel=0.05, smooth=True)    # seat
q.box((1.15, 0.5, 0.08), (0, -0.62, 0.78), color=C('#b3261e'), bevel=0.03)          # front fenders
q.box((1.15, 0.55, 0.08), (0, 0.66, 0.78), color=C('#b3261e'), bevel=0.03)          # rear fenders
for y in (-0.7, 0.78):                                                               # racks
    q.box((0.9, 0.04, 0.04), (0, y, 0.88), color=BLK)
    q.box((0.04, 0.35, 0.04), (0.42, y, 0.88), color=BLK); q.box((0.04, 0.35, 0.04), (-0.42, y, 0.88), color=BLK)
q.between((0, -0.38, 0.8), (0, -0.48, 1.08), 0.03, color=BLK, seg=8)              # steering column
q.between((-0.36, -0.46, 1.1), (0.36, -0.46, 1.1), 0.02, color=BLK, seg=8)        # bars
for x in (-0.36, 0.36):
    q.between((x * 0.85, -0.46, 1.1), (x, -0.46, 1.1), 0.03, color=C('#111111'), seg=8)  # grips
q.box((0.3, 0.1, 0.1), (0, -0.9, 0.7), color=C('#e8e8d8'), bevel=0.02)             # headlight
q.box((0.25, 0.25, 0.12), (0.22, 0.3, 0.42), color=STEEL)                          # engine
ycyl(q, 0.04, 0.04, 0.4, 0.95, x=-0.2, z=0.45, color=STEEL, seg=8)                 # exhaust
q.to_object(vc_material("Veh", rough=0.6))
for n, x, y in (('QWheelFL', 0.55, -0.62), ('QWheelFR', -0.55, -0.62), ('QWheelRL', 0.55, 0.62), ('QWheelRR', -0.55, 0.62)):
    o = wheel(n, (x, y, 0.3), 0.3, 0.26)

export(os.path.join(OUT, 'quad.glb'))

reset()
# ---------------- pickup technical ----------------
t = Mesh("Truck")
body, trim = C('#d8cfb8'), C('#8b8170')
t.box((1.9, 4.8, 0.3), (0, -0.2, 0.62), color=DK)                                    # chassis
t.box((1.95, 1.2, 0.55), (0, -1.95, 1.02), color=body, bevel=0.06, smooth=True)     # hood
t.box((1.95, 1.4, 1.05), (0, -0.75, 1.32), color=body, bevel=0.07, smooth=True)     # cab
t.box((1.7, 0.06, 0.5), (0, -1.46, 1.58), rot=(-22, 0, 0), color=GLASS)             # windscreen
for x in (-0.98, 0.98):
    t.box((0.05, 0.95, 0.42), (x, -0.75, 1.6), color=GLASS)                           # side windows
t.box((1.7, 0.05, 0.4), (0, -0.04, 1.6), color=GLASS)                                # rear window
t.box((2.05, 0.2, 0.3), (0, -2.6, 0.75), color=C('#555555'), bevel=0.03)            # bumper
for x in (-0.65, 0.65):
    t.box((0.35, 0.06, 0.18), (x, -2.56, 1.08), color=C('#f4f0d8'))                  # headlights
t.box((1.95, 2.3, 0.12), (0, 1.25, 0.85), color=trim)                                # bed floor
for x in (-0.95, 0.95):
    t.box((0.08, 2.3, 0.5), (x, 1.25, 1.1), color=body, bevel=0.02)                  # bed sides
t.box((1.95, 0.08, 0.5), (0, 2.38, 1.1), color=body, bevel=0.02)                     # tailgate
for x in (-0.95, 0.95):
    for y in (-1.75, 1.45):
        t.box((0.18, 1.0, 0.35), (x * 1.02, y, 0.95), color=trim, bevel=0.06, smooth=True)  # wheel arches
t.box((0.5, 0.25, 0.4), (0.6, 2.0, 1.15), color=OD, bevel=0.04)                      # ammo can
t.box((0.5, 0.25, 0.4), (-0.6, 2.0, 1.15), color=OD, bevel=0.04)
t.box((0.12, 0.6, 0.06), (0, -2.2, 1.32), color=C('#2a2a2a'))                        # hood scoop
t.to_object(vc_material("Veh", rough=0.6))
for n, x, y in (('TWheelFL', 0.88, -1.75), ('TWheelFR', -0.88, -1.75), ('TWheelRL', 0.88, 1.45), ('TWheelRR', -0.88, 1.45)):
    wheel(n, (x, y, 0.45), 0.45, 0.32)
# turret pedestal (pivot on the bed) and .50 cal (pivot at the cradle)
tr = Mesh("Turret")
tr.cyl(0.08, 0.1, 0.95, (0, 0, 0.47), color=DK, seg=10)
tr.box((0.9, 0.06, 0.3), (0, -0.3, 0.82), rot=(-8, 0, 0), color=OD, bevel=0.02)  # low gun shield (below the sight line)
tr.box((0.22, 0.22, 0.12), (0, 0, 0.98), color=DK)
o = tr.to_object(vc_material("Veh", rough=0.6)); o.location = (0, 1.1, 0.9)
mg = Mesh("MG")
mg.box((0.16, 0.6, 0.18), (0, 0.05, 0), color=BLK, bevel=0.015)                       # receiver
ycyl(mg, 0.03, 0.03, -0.25, -1.1, z=0.02, color=DK, seg=10)                            # barrel
ycyl(mg, 0.045, 0.045, -0.3, -0.75, z=0.02, color=BLK, seg=10)                         # barrel jacket
ycyl(mg, 0.05, 0.05, -1.1, -1.18, z=0.02, color=DK, seg=10)                            # muzzle
for x in (-0.09, 0.09):
    mg.box((0.035, 0.14, 0.035), (x, 0.42, 0.0), color=C('#3a2a1e'))                   # spade grips
mg.box((0.05, 0.06, 0.08), (0, 0.32, 0.12), color=BLK)                                  # rear sight
mg.box((0.02, 0.02, 0.07), (0, -1.06, 0.08), color=BLK)                                 # front sight
mg.box((0.14, 0.12, 0.22), (0.17, 0.0, -0.04), color=OD, bevel=0.02)                    # ammo box
o = mg.to_object(vc_material("Veh", rough=0.6)); o.location = (0, 1.1, 2.0)
export(os.path.join(OUT, 'truck.glb'))
