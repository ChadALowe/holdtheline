"""Shared helpers for building stylised low-poly assets in Blender (bpy) and exporting GLB.
Everything is built with bmesh + per-corner vertex colours, so each asset uses ONE material
(cheap on mobile). Blender is Z-up, characters face -Y; glTF export converts to Y-up / +Z forward.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Quaternion, Euler


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def hexcol(h, a=1.0):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    # bmesh float colour layer is linear; convert from sRGB
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (r, g, b, a)  # exporter linearises colour attributes itself


def vc_material(name="VC", rough=0.85, metal=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    attr = nt.nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Col"
    nt.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m


class Mesh:
    """Accumulates primitives into one bmesh with colour + optional bone weights."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.color.new("Col")
        self.deform = self.bm.verts.layers.deform.verify()

    # --- internal: tag freshly created geometry
    def _finish(self, verts, color, smooth, group=None, jitter=0.0):
        faces = set()
        for v in verts:
            for f in v.link_faces:
                faces.add(f)
            if group is not None:
                v[self.deform][group] = 1.0
        for f in faces:
            f.smooth = smooth
            c = color
            if jitter:
                k = 1 + random.uniform(-jitter, jitter)
                c = (min(1, color[0] * k), min(1, color[1] * k), min(1, color[2] * k), 1)
            for l in f.loops:
                l[self.col] = c
        return verts

    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), color=hexcol('#888888'), bevel=0.0, group=None, smooth=False, jitter=0.0):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = r['verts']
        bmesh.ops.scale(self.bm, vec=Vector(size), verts=verts)
        if bevel > 0:
            edges = list({e for v in verts for e in v.link_edges})
            bev = bmesh.ops.bevel(self.bm, geom=edges + verts, offset=bevel, segments=2, affect='EDGES', profile=0.5)
            verts = list({v for f in bev['faces'] for v in f.verts} | set(v for v in verts if v.is_valid))
            verts = [v for v in verts if v.is_valid]
        self._xform(verts, loc, rot)
        return self._finish(verts, color, smooth, group, jitter)

    def sphere(self, radius, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), color=hexcol('#888888'), seg=12, rings=8, group=None, smooth=True, jitter=0.0):
        r = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=radius)
        verts = r['verts']
        bmesh.ops.scale(self.bm, vec=Vector(scale), verts=verts)
        self._xform(verts, loc, rot)
        return self._finish(verts, color, smooth, group, jitter)

    def ico(self, radius, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), color=hexcol('#888888'), sub=1, noise=0.0, group=None, smooth=False, jitter=0.0):
        r = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=radius)
        verts = r['verts']
        if noise:
            for v in verts:
                v.co *= 1 + random.uniform(-noise, noise)
        bmesh.ops.scale(self.bm, vec=Vector(scale), verts=verts)
        self._xform(verts, loc, rot)
        return self._finish(verts, color, smooth, group, jitter)

    def cyl(self, r1, r2, depth, loc=(0, 0, 0), rot=(0, 0, 0), color=hexcol('#888888'), seg=10, group=None, smooth=True, cap=True, jitter=0.0):
        r = bmesh.ops.create_cone(self.bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=depth)
        verts = r['verts']
        self._xform(verts, loc, rot)
        return self._finish(verts, color, smooth, group, jitter)

    def between(self, a, b, r1, r2=None, color=hexcol('#888888'), seg=10, group=None, kind='cyl', smooth=True):
        """Cylinder / ellipsoid spanning point a -> b."""
        a, b = Vector(a), Vector(b)
        d = b - a
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        mid = (a + b) / 2
        if kind == 'cyl':
            r = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2 if r2 else r1, depth=d.length)
        else:  # capsule-ish ellipsoid
            r = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=8, radius=1)
            bmesh.ops.scale(self.bm, vec=Vector((r1, r1, d.length / 2 + r1 * 0.6)), verts=r['verts'])
        verts = r['verts']
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(mid) @ q.to_matrix().to_4x4(), verts=verts)
        return self._finish(verts, color, smooth, group)

    def _xform(self, verts, loc, rot):
        m = Matrix.Translation(Vector(loc)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
        bmesh.ops.transform(self.bm, matrix=m, verts=verts)

    def to_object(self, material=None, collection=None):
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        ca = me.color_attributes.get("Col")
        if ca:
            me.color_attributes.active_color = ca
            me.color_attributes.render_color_index = list(me.color_attributes).index(ca)
        ob = bpy.data.objects.new(self.name, me)
        (collection or bpy.context.scene.collection).objects.link(ob)
        ob.data.materials.append(material or vc_material())
        return ob


def export(path, selection=None):
    bpy.context.view_layer.update()
    kw = dict(filepath=path, export_format='GLB', export_yup=True, export_apply=True,
              export_animations=True, export_animation_mode='ACTIONS', export_vertex_color='ACTIVE', export_all_vertex_colors=False,
              export_skins=True, export_force_sampling=True, export_optimize_animation_size=True,
              export_image_format='NONE')
    bpy.ops.export_scene.gltf(**kw)
    print("exported", path)
