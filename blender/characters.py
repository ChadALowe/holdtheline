"""Stylised rigged humans: raider (enemy) and soldier.
11-bone skeleton chosen to map 1:1 onto ragdoll bodies later:
hips, spine, head, upperarm.L/R, forearm.L/R, thigh.L/R, shin.L/R
Each body part is rigidly skinned (weight 1.0) to one bone -> single skinned mesh, one draw call.
"""
import sys, os, math, random, zlib
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector, Euler
from lib import reset, hexcol, Mesh, vc_material, export

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/home/claude/hold-the-line/game/models'

BONES = [  # name, head, tail, parent
    ('hips', (0, 0, 0.92), (0, 0, 1.04), None),
    ('spine', (0, 0, 1.04), (0, 0, 1.46), 'hips'),
    ('head', (0, 0, 1.48), (0, 0, 1.82), 'spine'),
    ('upperarm.L', (0.21, 0, 1.40), (0.25, 0.0, 1.13), 'spine'),
    ('forearm.L', (0.25, 0.0, 1.13), (0.27, -0.02, 0.88), 'upperarm.L'),
    ('upperarm.R', (-0.21, 0, 1.40), (-0.25, 0.0, 1.13), 'spine'),
    ('forearm.R', (-0.25, 0.0, 1.13), (-0.27, -0.02, 0.88), 'upperarm.R'),
    ('thigh.L', (0.1, 0, 0.92), (0.11, 0, 0.5), 'hips'),
    ('shin.L', (0.11, 0, 0.5), (0.11, 0.02, 0.09), 'thigh.L'),
    ('thigh.R', (-0.1, 0, 0.92), (-0.11, 0, 0.5), 'hips'),
    ('shin.R', (-0.11, 0, 0.5), (-0.11, 0.02, 0.09), 'thigh.R'),
]
GI = {b[0]: i for i, b in enumerate(BONES)}


def make_armature(name):
    arm_data = bpy.data.armatures.new(name + "_Rig")
    arm = bpy.data.objects.new(name, arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in BONES:
        eb = arm_data.edit_bones.new(n)
        eb.head, eb.tail = h, t
        eb.roll = 0
        if p:
            eb.parent = arm_data.edit_bones[p]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
    return arm


def body(m, pal, kind):
    skin, shirt, pants, boots, acc = pal['skin'], pal['shirt'], pal['pants'], pal['boots'], pal['acc']
    g = GI
    # hips / pelvis
    m.box((0.34, 0.22, 0.2), (0, 0, 0.98), color=pants, bevel=0.05, group=g['hips'], smooth=True)
    m.box((0.36, 0.23, 0.05), (0, 0, 1.06), color=acc, bevel=0.015, group=g['hips'])  # belt
    # torso (chunky, slightly tapered via two boxes)
    m.box((0.40, 0.24, 0.26), (0, 0, 1.18), color=shirt, bevel=0.07, group=g['spine'], smooth=True)
    m.box((0.46, 0.27, 0.22), (0, 0, 1.36), color=shirt, bevel=0.08, group=g['spine'], smooth=True)
    m.cyl(0.06, 0.06, 0.1, (0, 0, 1.49), color=skin, group=g['spine'])  # neck
    if kind == 'soldier':
        m.box((0.44, 0.30, 0.30), (0, 0, 1.28), color=acc, bevel=0.04, group=g['spine'], smooth=True)  # plate carrier
        for x in (-0.12, 0, 0.12):
            m.box((0.09, 0.06, 0.11), (x, -0.17, 1.22), color=hexcol('#4b5139'), bevel=0.015, group=g['spine'])  # mag pouches
        m.box((0.30, 0.14, 0.32), (0, 0.2, 1.3), color=hexcol('#4b5139'), bevel=0.04, group=g['spine'], smooth=True)  # pack
    else:
        m.box((0.2, 0.06, 0.05), (0.06, -0.13, 1.3), rot=(0, 35, 0), color=acc, group=g['spine'])  # sling strap
        m.box((0.2, 0.06, 0.05), (-0.05, 0.13, 1.3), rot=(0, -35, 0), color=acc, group=g['spine'])
    if pal.get('role') == 'robe':
        # fictional invader faction: long off-white coat to the knees, dark sash, tall cap
        m.box((0.46, 0.33, 0.56), (0, 0, 0.78), bevel=0.07, color=shirt, group=g['hips'], smooth=True)
        m.box((0.48, 0.35, 0.05), (0, 0, 0.52), bevel=0.02, color=shirt, group=g['hips'])  # hem
        m.box((0.5, 0.36, 0.09), (0, 0.0, 1.07), bevel=0.02, color=acc, group=g['hips'])  # sash
    # head (big stylised)
    hz = 1.64
    m.sphere(0.15, (0, 0, hz), scale=(1, 0.95, 1.08), color=skin, seg=16, rings=10, group=g['head'])
    for x in (-0.055, 0.055):  # eyes
        m.sphere(0.022, (x, -0.135, hz + 0.02), scale=(1, 0.6, 1.3), color=hexcol('#1a1a1a'), seg=8, rings=6, group=g['head'])
    m.box((0.035, 0.04, 0.04), (0, -0.15, hz - 0.03), color=skin, bevel=0.012, group=g['head'], smooth=True)  # nose
    if pal.get('role') == 'robe':
        m.cyl(0.165, 0.165, 0.035, (0, 0.01, hz + 0.075), color=pal['band'], seg=16, group=g['head'])  # band
        m.cyl(0.14, 0.16, 0.13, (0, 0.01, hz + 0.1), color=pal['wrap'], seg=16, group=g['head'])   # cap
        m.cyl(0.11, 0.14, 0.03, (0, 0.01, hz + 0.175), color=pal['wrap'], seg=16, group=g['head'])
    elif pal.get('role') == 'marksman':
        # floppy boonie hat + face veil
        m.cyl(0.25, 0.23, 0.035, (0, 0.01, hz + 0.085), color=pal['helmet'], seg=18, group=g['head'])
        m.cyl(0.15, 0.12, 0.12, (0, 0.01, hz + 0.15), color=pal['helmet'], seg=16, group=g['head'])
        m.box((0.28, 0.14, 0.1), (0, -0.08, hz - 0.09), color=acc, bevel=0.05, group=g['head'], smooth=True)
    elif kind == 'soldier':
        m.sphere(0.175, (0, 0.01, hz + 0.06), scale=(1, 1.05, 0.8), color=pal['helmet'], seg=16, rings=10, group=g['head'])
        m.box((0.36, 0.33, 0.04), (0, 0.01, hz + 0.02), color=pal['helmet'], bevel=0.015, group=g['head'], smooth=True)  # brim
        m.box((0.2, 0.05, 0.06), (0, -0.16, hz + 0.11), color=hexcol('#222222'), bevel=0.02, group=g['head'], smooth=True)  # goggles
    elif kind == 'raider':
        # head wrap + face scarf
        m.sphere(0.162, (0, 0.01, hz + 0.04), scale=(1, 1, 0.85), color=pal['wrap'], seg=16, rings=10, group=g['head'])
        m.box((0.31, 0.2, 0.13), (0, -0.05, hz - 0.08), color=pal['wrap'], bevel=0.06, group=g['head'], smooth=True)
        m.sphere(0.07, (0, 0.15, hz + 0.0), scale=(1, 1.3, 0.8), color=pal['wrap'], group=g['head'])  # knot
    if pal.get('role') == 'gunner':
        # linked ammo belt slung across the chest, ammo drum on the pack, bulky shoulder pads
        for i in range(13):
            t = i / 12
            m.box((0.034, 0.035, 0.1), (-0.19 + 0.38 * t, -0.205, 1.12 + 0.34 * t), rot=(0, 42, 0), color=hexcol('#d9ac3d'), group=g['spine'])
        m.box((0.36, 0.17, 0.2), (0, 0.31, 1.22), color=hexcol('#2f3326'), bevel=0.03, group=g['spine'])
        for s, side in ((1, 'L'), (-1, 'R')):
            m.box((0.17, 0.19, 0.09), (0.23 * s, 0, 1.46), color=acc, bevel=0.035, group=g['upperarm.' + side], smooth=True)
    if pal.get('role') == 'marksman':
        # shaggy camouflage cape over shoulders and back
        tufts = [hexcol(h) for h in ('#6f7a3c', '#8c8350', '#4f5a2e', '#a59560')]
        for i in range(70):
            x, z = random.uniform(-0.27, 0.27), random.uniform(1.1, 1.5)
            y = random.uniform(0.17, 0.24) if z < 1.4 else random.uniform(-0.04, 0.2)
            m.ico(random.uniform(0.045, 0.075), (x, y, z), scale=(1, 0.7, 1.4), color=random.choice(tufts), noise=0.35, group=g['spine'])
    # arms
    for s, side in ((1, 'L'), (-1, 'R')):
        m.sphere(0.09, (0.22 * s, 0, 1.4), color=shirt, group=g['upperarm.' + side])  # shoulder
        m.between((0.215 * s, 0, 1.4), (0.25 * s, 0, 1.14), 0.065, color=shirt, group=g['upperarm.' + side], kind='ell')
        m.between((0.25 * s, 0, 1.14), (0.27 * s, -0.02, 0.92), 0.055,
                  color=(shirt if kind == 'soldier' or pal.get('role') == 'robe' else skin),
                  group=g['forearm.' + side], kind='ell')
        m.sphere(0.06, (0.272 * s, -0.025, 0.86), scale=(0.9, 1, 1.15), color=pal['glove'], group=g['forearm.' + side])
        # legs
        m.between((0.1 * s, 0, 0.92), (0.11 * s, 0, 0.5), 0.088, color=pants, group=g['thigh.' + side], kind='ell')
        m.between((0.11 * s, 0, 0.5), (0.11 * s, 0.02, 0.12), 0.07, color=pants, group=g['shin.' + side], kind='ell')
        if kind == 'soldier':
            m.box((0.11, 0.06, 0.12), (0.11 * s, -0.07, 0.52), color=hexcol('#33362b'), bevel=0.02, group=g['shin.' + side])  # knee pad
        m.box((0.13, 0.27, 0.11), (0.11 * s, -0.04, 0.055), color=boots, bevel=0.04, group=g['shin.' + side], smooth=True)


def build_character(name, pal, kind):
    random.seed(zlib.crc32(name.encode()) & 0xffff)
    arm = make_armature(name)
    m = Mesh(name + "_Body")
    body(m, pal, kind)
    ob = m.to_object(vc_material("Char", rough=0.8))
    for b in BONES:
        ob.vertex_groups.new(name=b[0])
    ob.parent = arm
    mod = ob.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm
    return arm, ob


# ---------------- animation ----------------
def calibrate(arm):
    """For each bone find the euler-X sign that swings its tail forward (-Y in Blender)."""
    sign = {}
    bpy.context.view_layer.update()
    for pb in arm.pose.bones:
        rest = (arm.matrix_world @ pb.tail).copy()
        pb.rotation_euler = (math.radians(30), 0, 0)
        bpy.context.view_layer.update()
        moved = (arm.matrix_world @ pb.tail)
        sign[pb.name] = 1 if moved.y < rest.y else -1
        pb.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
    return sign


def add_action(arm, sign, name, keys, length, hips_bob=None):
    """keys: {frame: {bone: (fwd_deg, twist_deg, side_deg)}} ; fwd>0 swings bone forward."""
    ad = arm.animation_data or arm.animation_data_create()
    act = bpy.data.actions.new(name)
    ad.action = act
    for f, pose in sorted(keys.items()):
        for pb in arm.pose.bones:
            v = pose.get(pb.name, (0, 0, 0))
            if not isinstance(v, (tuple, list)):
                v = (v, 0, 0)
            fwd, tw, side = (list(v) + [0, 0])[:3]
            pb.rotation_euler = (math.radians(fwd * sign[pb.name]), math.radians(tw), math.radians(side))
            pb.keyframe_insert('rotation_euler', frame=f)
        hp = arm.pose.bones['hips']
        hp.location = (0, (hips_bob or {}).get(f, 0), 0)
        hp.keyframe_insert('location', frame=f)
    track = ad.nla_tracks.new()
    track.name = name
    st = track.strips.new(name, 0, act)
    ad.action = None
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
    return act


def mirror(p):
    out = {}
    for k, v in p.items():
        if k.endswith('.L'):
            out[k[:-2] + '.R'] = v
        elif k.endswith('.R'):
            out[k[:-2] + '.L'] = v
        else:
            out[k] = v
    return out


def cycle(a, length):
    b = mirror(a)
    return {0: a, length // 2: b, length: a}


def animate(arm, kind):
    s = calibrate(arm)
    # RUN (raiders sprint up the beach)
    run = {'thigh.L': 42, 'shin.L': -25, 'thigh.R': -30, 'shin.R': -75,
           'upperarm.L': -35, 'forearm.L': 75, 'upperarm.R': 40, 'forearm.R': 70, 'spine': (12, 8, 0), 'head': -8, 'hips': (0, -6, 0)}
    k = cycle(run, 20)
    k[5] = {'thigh.L': 15, 'shin.L': -15, 'thigh.R': -10, 'shin.R': -100, 'upperarm.L': 0, 'forearm.L': 70,
            'upperarm.R': 5, 'forearm.R': 70, 'spine': 12, 'head': -8}
    k[15] = mirror(k[5])
    add_action(arm, s, 'Run', k, 20, hips_bob={0: 0, 5: 0.05, 10: 0, 15: 0.05, 20: 0})
    # SPRINT - bigger, more lean
    spr = {'thigh.L': 60, 'shin.L': -30, 'thigh.R': -40, 'shin.R': -95,
           'upperarm.L': -55, 'forearm.L': 90, 'upperarm.R': 60, 'forearm.R': 85, 'spine': (22, 10, 0), 'head': -18, 'hips': (0, -8, 0)}
    k = cycle(spr, 16)
    k[4] = {'thigh.L': 20, 'shin.L': -20, 'thigh.R': -10, 'shin.R': -120, 'upperarm.L': 0, 'forearm.L': 90,
            'upperarm.R': 5, 'forearm.R': 90, 'spine': 22, 'head': -18}
    k[12] = mirror(k[4])
    add_action(arm, s, 'Sprint', k, 16, hips_bob={0: 0, 4: 0.07, 8: 0, 12: 0.07, 16: 0})
    # IDLE - breathing
    idle_a = {'upperarm.L': (4, 0, 0), 'upperarm.R': (4, 0, 0), 'forearm.L': 12, 'forearm.R': 12, 'spine': 1, 'head': 0}
    idle_b = {'upperarm.L': (6, 0, 0), 'upperarm.R': (6, 0, 0), 'forearm.L': 15, 'forearm.R': 15, 'spine': -2, 'head': 3}
    add_action(arm, s, 'Idle', {0: idle_a, 40: idle_b, 80: idle_a}, 80)
    # SIT in the dinghy (crouched, holding on)
    sit = {'thigh.L': 95, 'shin.L': -110, 'thigh.R': 90, 'shin.R': -105, 'spine': 18, 'head': -12,
           'upperarm.L': 25, 'forearm.L': 50, 'upperarm.R': 30, 'forearm.R': 55}
    sit2 = dict(sit, spine=22, head=-8)
    add_action(arm, s, 'Sit', {0: sit, 30: sit2, 60: sit}, 60)
    # AIM (rifle up) - for gunmen / soldier
    aim = {'upperarm.R': (70, 0, -20), 'forearm.R': 60, 'upperarm.L': (80, 0, 25), 'forearm.L': 20,
           'spine': (4, 25, 0), 'head': (0, -20, 0), 'thigh.L': 15, 'shin.L': -10, 'thigh.R': -10, 'shin.R': -10}
    add_action(arm, s, 'Aim', {0: aim, 30: dict(aim, spine=(6, 25, 0)), 60: aim}, 60)
    # CROUCH behind cover, rifle held low
    cr = {'thigh.L': 85, 'shin.L': -115, 'thigh.R': 70, 'shin.R': -125, 'spine': 28, 'head': -20,
          'upperarm.R': 35, 'forearm.R': 70, 'upperarm.L': 50, 'forearm.L': 55}
    add_action(arm, s, 'Crouch', {0: cr, 40: dict(cr, spine=31, head=-16), 80: cr}, 80, hips_bob={0: -0.42, 40: -0.43, 80: -0.42})
    # MACHETE swing (raider melee)
    up = {'upperarm.R': (150, 0, 0), 'forearm.R': 40, 'spine': (-5, -20, 0), 'upperarm.L': 20, 'forearm.L': 40, 'thigh.L': 20, 'shin.L': -15}
    down = {'upperarm.R': (30, 0, 0), 'forearm.R': 10, 'spine': (25, 25, 0), 'upperarm.L': -20, 'forearm.L': 50, 'thigh.L': 30, 'shin.L': -30, 'thigh.R': -15}
    add_action(arm, s, 'Machete', {0: up, 8: up, 13: down, 24: up}, 24)


PALETTES = {
    'raider_a': dict(skin=hexcol('#c98d63'), shirt=hexcol('#7a4a32'), pants=hexcol('#3e4a3a'), boots=hexcol('#2a2420'),
                     acc=hexcol('#2e2a26'), wrap=hexcol('#b8452f'), glove=hexcol('#c98d63')),
    'raider_b': dict(skin=hexcol('#8d5a3b'), shirt=hexcol('#5f6b45'), pants=hexcol('#2f2d33'), boots=hexcol('#1e1c1a'),
                     acc=hexcol('#3b3026'), wrap=hexcol('#2b2b2b'), glove=hexcol('#8d5a3b')),
    'raider_c': dict(skin=hexcol('#e0b08a'), shirt=hexcol('#2d4b6b'), pants=hexcol('#6b5a43'), boots=hexcol('#2a2420'),
                     acc=hexcol('#222222'), wrap=hexcol('#d8c9a8'), glove=hexcol('#e0b08a')),
    'soldier': dict(skin=hexcol('#d9a37c'), shirt=hexcol('#a39672'), pants=hexcol('#8f8462'), boots=hexcol('#3a3328'),
                    acc=hexcol('#5c6046'), helmet=hexcol('#6b6b4e'), glove=hexcol('#2b2b26')),
    # fictional invader faction (robe + tall cap); mixes into the normal raider pool
    'raider_robe': dict(skin=hexcol('#b07a52'), shirt=hexcol('#ece6d8'), pants=hexcol('#ece6d8'), boots=hexcol('#2a2420'),
                        acc=hexcol('#5e3320'), wrap=hexcol('#6e6a60'), band=hexcol('#3d3a36'), glove=hexcol('#b07a52'), role='robe'),
    # squad recruits: machine gunner (dark green, ammo belt) and marksman (boonie hat, camouflage cape)
    'soldier_mg': dict(skin=hexcol('#a8714c'), shirt=hexcol('#4f6140'), pants=hexcol('#45533a'), boots=hexcol('#26221c'),
                       acc=hexcol('#2f3626'), helmet=hexcol('#34402a'), glove=hexcol('#1f1f1a'), role='gunner'),
    'soldier_dmr': dict(skin=hexcol('#e3b390'), shirt=hexcol('#8a7f52'), pants=hexcol('#75703f'), boots=hexcol('#3a3328'),
                        acc=hexcol('#54602f'), helmet=hexcol('#7d7545'), glove=hexcol('#4a4a30'), role='marksman'),
}


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, pal in PALETTES.items():
        reset()
        kind = 'soldier' if name.startswith('soldier') else 'raider'
        arm, ob = build_character(name, pal, kind)
        animate(arm, kind)
        export(os.path.join(OUT, name + '.glb'))
