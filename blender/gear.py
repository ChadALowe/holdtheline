"""Deployable gear. Every piece is its own object in gear.glb; moving heads are built around their pivot
(the game re-attaches them at the offsets noted below)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from lib import reset, hexcol as C, Mesh, vc_material, export
from weapons import ycyl

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/home/claude/hold-the-line/game/models'
OD, BLK, DK, STEEL, GRN, RED = C('#4b5a34'), C('#26282a'), C('#3a3d40'), C('#7d8288'), C('#3cff6a'), C('#d9302a')


def obj(m, mat="Prop"):
    o = m.to_object(vc_material(mat))
    return o


reset()
# --- sentry gun: tripod + ammo box. Gun pivot at (0, 0, 1.0) ---
m = Mesh("SentryBase")
for a in range(3):
    ang = a * 2.094 + 0.5
    m.between((0, 0, 0.95), (math.cos(ang) * 0.62, math.sin(ang) * 0.62, 0.02), 0.035, color=DK, seg=6)
m.cyl(0.11, 0.13, 0.12, (0, 0, 0.92), color=STEEL, seg=10)
m.box((0.34, 0.22, 0.2), (0.0, 0.0, 0.5), color=OD, bevel=0.025)       # ammo box between the legs
m.box((0.36, 0.24, 0.03), (0.0, 0.0, 0.62), color=DK)
obj(m)
h = Mesh("SentryHead")  # barrel points -Y in Blender (-> +Z in glTF); pivot at the origin
h.box((0.26, 0.34, 0.2), (0, 0.02, 0.12), color=OD, bevel=0.03)          # receiver
h.box((0.16, 0.2, 0.1), (0, 0.04, 0.27), color=DK, bevel=0.02)           # top cover / sight
ycyl(h, 0.04, 0.04, -0.15, -0.78, z=0.12, color=BLK, seg=10)             # barrel
ycyl(h, 0.06, 0.06, -0.6, -0.78, z=0.12, color=DK, seg=10)               # muzzle brake
h.box((0.1, 0.16, 0.12), (0.17, 0.05, 0.1), color=C('#2f3326'), bevel=0.02)  # side ammo can
h.sphere(0.014, (0.0, -0.16, 0.3), color=RED, seg=6, rings=4)            # status light
obj(h)

# --- radar mast: lattice tower, dish pivot at (0,0,6.2) ---
m = Mesh("RadarBase")
for x in (-0.5, 0.5):
    for y in (-0.5, 0.5):
        m.between((x * 1.6, y * 1.6, 0), (x * 0.4, y * 0.4, 6.0), 0.05, color=STEEL, seg=6, smooth=False)
for z in (1.5, 3.0, 4.5):
    k = 1 - z / 6.0 * 0.75
    for (a, b) in [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]:
        m.between((a[0] * 0.8 * k, a[1] * 0.8 * k, z), (b[0] * 0.8 * k, b[1] * 0.8 * k, z + 0.6), 0.03, color=STEEL, seg=5, smooth=False)
m.box((0.6, 0.6, 0.15), (0, 0, 6.05), color=DK)
m.box((0.8, 0.6, 0.7), (0.9, 0.9, 0.35), color=OD, bevel=0.04)  # generator
obj(m)
d = Mesh("RadarDish")
d.box((2.2, 0.12, 0.5), (0, 0, 0.35), color=C('#c8ccd0'), bevel=0.03)
d.box((0.1, 0.4, 0.1), (0, 0.2, 0.35), color=DK)
d.cyl(0.08, 0.08, 0.3, (0, 0, 0.1), color=DK, seg=8)
obj(d)

# --- motion sensor: spike + box + green LED ---
m = Mesh("Sensor")
m.cyl(0.02, 0.005, 0.35, (0, 0, 0.05), color=STEEL, seg=6)
m.box((0.12, 0.08, 0.14), (0, 0, 0.27), color=OD, bevel=0.015)
m.sphere(0.022, (0, -0.045, 0.3), color=GRN, seg=8, rings=6)
m.cyl(0.004, 0.004, 0.3, (0.04, 0.02, 0.48), color=BLK, seg=4)
obj(m)

# --- claymore: curved face pointing -Y ---
m = Mesh("Claymore")
for i in range(5):
    a = math.radians(-20 + i * 10)
    m.box((0.05, 0.035, 0.09), (math.sin(a) * 0.12, -math.cos(a) * 0.12 + 0.12, 0.12), rot=(0, 0, math.degrees(a)), color=OD)
for x in (-0.07, 0.07):
    for y in (-0.01, 0.03):
        m.between((x, y, 0.08), (x * 1.4, y * 2, 0), 0.006, color=STEEL, seg=4)
m.box((0.09, 0.012, 0.02), (0, -0.02, 0.15), color=C('#d8c84a'))  # "FRONT TOWARD ENEMY"
obj(m)

# --- landmine ---
m = Mesh("Mine")
m.cyl(0.16, 0.15, 0.07, (0, 0, 0.035), color=C('#5a5a3a'), seg=16)
m.cyl(0.05, 0.05, 0.03, (0, 0, 0.08), color=DK, seg=10)
obj(m)

# --- flare stick ---
m = Mesh("Flare")
m.cyl(0.02, 0.02, 0.24, (0, 0, 0), rot=(90, 0, 0), color=RED, seg=8)
m.cyl(0.022, 0.022, 0.04, (0, 0.12, 0), rot=(90, 0, 0), color=C('#e8e0d0'), seg=8)
obj(m)

# --- searchlight: tripod; head pivot at (0,0,1.5) ---
m = Mesh("SearchBase")
for a in range(3):
    ang = a * 2.094
    m.between((0, 0, 1.3), (math.cos(ang) * 0.7, math.sin(ang) * 0.7, 0), 0.03, color=DK, seg=6)
m.cyl(0.05, 0.05, 0.3, (0, 0, 1.4), color=DK, seg=8)
m.box((0.5, 0.35, 0.3), (0.45, 0.45, 0.15), color=OD, bevel=0.03)
obj(m)
h = Mesh("SearchHead")  # beam points -Y (-> +Z glTF)
ycyl(h, 0.24, 0.26, 0.2, -0.25, z=0.0, color=C('#3f4a30'), seg=18)
ycyl(h, 0.22, 0.22, -0.25, -0.26, z=0.0, color=C('#fff6c8'), seg=18)
h.box((0.08, 0.08, 0.2), (0.27, 0, 0), color=DK); h.box((0.08, 0.08, 0.2), (-0.27, 0, 0), color=DK)
obj(h)

# --- UAV: small fixed-wing drone, nose -Y ---
m = Mesh("UAV")
ycyl(m, 0.12, 0.1, -0.9, 0.9, color=C('#9aa0a6'), seg=10)
m.sphere(0.12, (0, -0.95, 0), scale=(1, 1.4, 1), color=C('#9aa0a6'), seg=10, rings=6)
m.box((3.2, 0.35, 0.04), (0, -0.1, 0.06), color=C('#8a9096'))
m.box((1.0, 0.22, 0.03), (0, 0.85, 0.05), color=C('#8a9096'))
m.box((0.03, 0.25, 0.4), (0, 0.85, 0.2), color=C('#8a9096'))
m.box((0.05, 0.05, 0.28), (0, 0.95, 0), color=DK)  # pusher prop
m.sphere(0.08, (0, -0.6, -0.12), color=BLK, seg=8, rings=6)  # sensor ball
obj(m)

export(os.path.join(OUT, 'gear.glb'))
