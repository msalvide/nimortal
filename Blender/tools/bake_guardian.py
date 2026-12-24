"""Bake the Guardian's white marble for the game (Task 23, 2026-12-24).

Run on the file that carries the Guardian materials (guardian_material.py):

    blender -b Blender/NimortalCarved_copy.blend --python Blender/tools/bake_guardian.py -- [samples]

- helmet, neckdress: new UV map "bake" (smart project); the faces around the
  symbol become one planar island with SYMBOL_DENSITY × the texel density of
  the rest, so the symbol stays sharp in a 1024² texture;
- head: baked on its own UV map, which the game's low-poly head shares
  (decimation kept it: median difference 0.0004, checked 2026-12-24);
- DIFFUSE bake (direct + indirect + colour, no view-dependent gloss; the
  pieces cast no shadows, see below) at
  2 × TEX, times a short ambient occlusion (relief), saved through the scene's colour management (as bake_carved.py),
  then scaled to TEX for the game;
- helmet / neckdress exported as triangulated OBJ in their own local space
  (the Godot nodes keep their transforms), "bake" as the only UV map.

The .blend is not saved.
"""
import math
import os
import sys

import bmesh
import numpy as np
import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(ARGS[0]) if ARGS and ARGS[0].isdigit() else 128
TEX = 1024
SYMBOL_DENSITY = 4.0
AO_DISTANCE = 0.06                 # m
AO_STRENGTH = 0.6
ROOT = bpy.path.abspath("//..")
APP_TEX = os.path.join(ROOT, "app", "textures")
APP_MESH = os.path.join(ROOT, "app", "meshes", "guardian")
BAKED = os.path.join(ROOT, "Blender", "textures", "baked")
OUT_TEX = {"nimGuardian": "guardianMaterial.png", "helmet": "helmetMaterial.png",
           "neckdress": "neckdressMaterial.png"}

scene = bpy.context.scene
os.makedirs(APP_MESH, exist_ok=True)
os.makedirs(BAKED, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "CUDA"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "CUDA"
scene.cycles.device = "GPU"


def symbol_faces(obj):
    """Indices of the faces around the carved symbol (flood over front-facing faces)."""
    mat = obj.material_slots[0].material
    img = [n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"][0].image
    w, h = img.size
    px = img.pixels[:]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    us = bm.loops.layers.uv["UVMap_simbolo"]
    hit = []
    for f in bm.faces:
        for lp in f.loops:
            u, v = lp[us].uv
            if 0 <= u < 1 and 0 <= v < 1 and px[(int(v * h) * w + int(u * w)) * 4] > 0.5:
                hit.append(f)
                break
    centre = sum((f.calc_center_median() for f in hit), Vector()) / len(hit)
    normal = sum((f.normal * f.calc_area() for f in hit), Vector()).normalized()
    limit = max(1.6 * max((f.calc_center_median() - centre).length for f in hit), 0.06)
    region = {f.index for f in hit}
    todo = list(hit)
    while todo:
        f = todo.pop()
        for e in f.edges:
            for g in e.link_faces:
                if (g.index not in region and g.normal.dot(normal) > 0.8
                        and (g.calc_center_median() - centre).length < limit):
                    region.add(g.index)
                    todo.append(g)
    bm.free()
    return region, normal, len(hit)


def unwrap(obj):
    region, normal, nhit = symbol_faces(obj)
    me = obj.data
    bake_uv = me.uv_layers.new(name="bake")
    me.uv_layers.active = bake_uv
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv["bake"]

    def uv_area(f):
        c = [lp[uvl].uv for lp in f.loops]
        return abs(sum(c[i].x * c[i - 1].y - c[i - 1].x * c[i].y for i in range(len(c)))) / 2

    rest = [f for f in bm.faces if f.index not in region]
    density = math.sqrt(sum(uv_area(f) for f in rest) / sum(f.calc_area() for f in rest))
    # planar island for the symbol region: u across, v up (world Z), metres × density × factor
    up = Vector((0, 0, 1))
    u_ax = up.cross(normal).normalized()
    v_ax = normal.cross(u_ax).normalized()
    s = density * SYMBOL_DENSITY
    for i in region:
        for lp in bm.faces[i].loops:
            p = lp.vert.co
            lp[uvl].uv = (p.dot(u_ax) * s, p.dot(v_ax) * s)
    bm.to_mesh(me)
    bm.free()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin=0.004, scale=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    # report the achieved density ratio
    bm = bmesh.new()
    bm.from_mesh(me)
    uvl = bm.loops.layers.uv["bake"]
    def dens(faces):
        a2 = sum(abs(sum(lp[uvl].uv.x * lp.link_loop_prev[uvl].uv.y - lp.link_loop_prev[uvl].uv.x * lp[uvl].uv.y
                         for lp in f.loops)) / 2 for f in faces)
        return math.sqrt(a2 / sum(f.calc_area() for f in faces))
    bm.faces.ensure_lookup_table()
    d_sym = dens([bm.faces[i] for i in region])
    d_rest = dens([f for f in bm.faces if f.index not in region])
    bm.free()
    print(f"{obj.name}: {nhit} symbol faces, region {len(region)} faces; "
          f"{d_rest * TEX:.0f} px/m elsewhere, {d_sym * TEX:.0f} px/m at the symbol ({d_sym / d_rest:.1f}×)")


def bake(obj):
    img = bpy.data.images.new(obj.name + "_bake", 2 * TEX, 2 * TEX, float_buffer=True)
    mat = obj.material_slots[0].material
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = img
    mat.node_tree.nodes.active = node
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    scene.render.bake.margin = 16
    scene.render.bake.use_pass_direct = True
    scene.render.bake.use_pass_indirect = True
    scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    # short ambient occlusion for relief (eyes, nostrils, lips, folds), all
    # pieces occluding; multiplied in at AO_STRENGTH
    ao = bpy.data.images.new(obj.name + "_ao", 2 * TEX, 2 * TEX, float_buffer=True)
    node.image = ao
    for n in OUT_TEX:
        bpy.data.objects[n].visible_shadow = True
    scene.world.light_settings.distance = AO_DISTANCE
    bpy.ops.object.bake(type="AO")
    for n in OUT_TEX:
        bpy.data.objects[n].visible_shadow = False
    col = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)
    occ = np.array(ao.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :1]
    col[:, :3] *= 1.0 - AO_STRENGTH * (1.0 - occ)
    img.pixels.foreach_set(col.ravel())
    bpy.data.images.remove(ao)
    mat.node_tree.nodes.remove(node)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    master = os.path.join(BAKED, "guardian_" + obj.name + ".png")
    img.save_render(master, scene=scene)
    small = bpy.data.images.load(master)          # a scaled float copy saves black (bake_carved.py)
    small.scale(TEX, TEX)
    small.filepath_raw = os.path.join(APP_TEX, OUT_TEX[obj.name])
    small.file_format = "PNG"
    small.save()
    print("WROTE", master, small.filepath_raw)


def export(obj):
    copy = obj.copy()
    copy.data = obj.data.copy()
    scene.collection.objects.link(copy)
    copy.matrix_world.identity()                  # the Godot node keeps the transform
    for uvl in [u for u in copy.data.uv_layers if u.name != "bake"]:
        copy.data.uv_layers.remove(uvl)
    path = os.path.join(APP_MESH, obj.name + ".obj")
    bpy.ops.object.select_all(action="DESELECT")
    copy.select_set(True)
    bpy.context.view_layer.objects.active = copy
    bpy.ops.wm.obj_export(filepath=path, export_selected_objects=True, export_uv=True,
                          export_normals=True, export_materials=False,
                          export_triangulated_mesh=True, forward_axis="NEGATIVE_Z", up_axis="Y")
    print("WROTE", path, sum(len(p.vertices) - 2 for p in copy.data.polygons), "tris")
    bpy.data.objects.remove(copy)


if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
for name in ("helmet", "neckdress"):
    unwrap(bpy.data.objects[name])
# The pieces cast no shadows in the bake: in the game the helmet ring and the
# head leave faces visible that Blender keeps in deep shadow (they baked black),
# and the helmet shaded the whole face flat. Shading comes from the surface
# direction and the sky; the temple still casts its shadow.
for name in ("nimGuardian", "helmet", "neckdress"):
    bpy.data.objects[name].visible_shadow = False
for name in ("nimGuardian", "helmet", "neckdress"):
    bake(bpy.data.objects[name])
for name in ("helmet", "neckdress"):
    export(bpy.data.objects[name])
print("DONE (blend not saved)")
