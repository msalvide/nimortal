"""Task 17: bake the dark bronze temple doors (variant v2, user 2026-12-19).

Reads Blender/NimortalCarved.blend (never saves it) and writes:
  Blender/textures/baked/doors_master.png   both door fronts, 1024 x 2048 (left | right)
  app/textures/templeDoorMaterial.png        the same, 512 x 1024
  app/meshes/carved/temple_door.obj          the game door box (templeDoor.tscn local space)

The doors are modelled in detail at the game's door places (bronze slab, frame,
two rails, studs, the temple symbol in gilt relief across both leaves, split at
the seam), lit by the scene's sun, and baked ("Combined", selected to active) onto
one flat quad per leaf. Left leaf -> u 0..0.5, right leaf -> u 0.5..1. Both game
doors use one mesh whose front face maps to u 0..0.5; the right door's material
shifts it by 0.5 (uv1_offset). Every other face of the box maps to a point on the
outer frame bar (plain bronze). The vessel placeholders are hidden: their preview
colour would show in the bronze.

Run (repository root; NimortalCarved.blend is only read):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup Blender/NimortalCarved.blend \
      --python Blender/tools/bake_doors.py -- [samples]
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SYMBOL = os.path.join(ROOT, "Blender", "textures", "images", "templeSymbol.png")
MASTER = os.path.join(ROOT, "Blender", "textures", "baked", "doors_master.png")
APP_TEX = os.path.join(ROOT, "app", "textures", "templeDoorMaterial.png")
APP_OBJ = os.path.join(ROOT, "app", "meshes", "carved", "temple_door.obj")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(args[0]) if args else 128         # 256 took 18.6 min (whole scene lights the doors)
BAKE_W, BAKE_H = 1024, 2048                  # master; the game gets half of each

# Game doors (main.tscn, measured in Godot 2026-12-19), Blender coordinates (x, -z, y).
FRONT, BACK, Z0, Z1 = 7.0907, 6.3272, 2.8917, 5.5634
SEAM_Y = 0.0323
LEAVES = {"L": (-0.5770, SEAM_Y), "R": (SEAM_Y, 0.6414)}
GAP = 0.004                                  # dark line between the leaves
# templeDoor.tscn mesh box (Godot local, before the temple's 1.3 scale)
LOCAL_HALF = Vector((0.293627, 1.027544, 0.234332))
EDGE_UV = (0.004, 0.5)                       # outer frame bar: plain bronze
# Variant v2 layout
BAR_W, BAR_T = 0.07, 0.025
RAILS = (Z0, 3.50, 4.95, Z1 - BAR_W)
STUD_R, STUDS_PER_RAIL = 0.018, 5
SYMBOL_W, SYMBOL_ZC = 1.0, 4.25              # 1 m wide across both leaves
BRONZE = (0.13, 0.075, 0.035)
GILT = (0.62, 0.40, 0.14)

scene = bpy.context.scene
coll = bpy.data.collections.new("doors_bake")
scene.collection.children.link(coll)
for o in bpy.data.objects:
    if o.name in ("doorL_preview", "doorR_preview") or o.name.split(".")[0] == "vase":
        o.hide_render = True


def mesh_object(name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    for m in mats:
        me.materials.append(m)
    return o


def box(name, lo, hi, mat):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(tuple(lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)))
    return mesh_object(name, bm, [mat])


def stud(name, y, z, mat):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=STUD_R)
    for v in bm.verts:
        v.co = Vector((FRONT + BAR_T + v.co.x * 0.55, y + v.co.y, z + v.co.z))
    o = mesh_object(name, bm, [mat])
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def bronze_material():
    """Dark bronze, worn lighter where exposed; temple symbol in gilt relief on the front."""
    m = bpy.data.materials.new("door_bronze")
    m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    N = nt.nodes
    b = N["Principled BSDF"]
    b.inputs["Metallic"].default_value = 1.0
    geo = N.new("ShaderNodeNewGeometry")
    noise = N.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 8.0
    L.new(geo.outputs["Position"], noise.inputs["Vector"])
    ao = N.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.05
    ao.samples = 8
    base = N.new("ShaderNodeMix")
    base.data_type = "RGBA"
    base.inputs[6].default_value = (*[c * 0.55 for c in BRONZE], 1)
    base.inputs[7].default_value = (*BRONZE, 1)
    L.new(ao.outputs["AO"], base.inputs["Factor"])
    rough = N.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = 0.32
    rough.inputs["To Max"].default_value = 0.55
    L.new(noise.outputs["Fac"], rough.inputs["Value"])
    # symbol: planar in (y, z), front faces only; screen right = +y
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Position"], sep.inputs[0])
    s = SYMBOL_W / 0.8                        # the symbol fills 80 % of the image width
    u = N.new("ShaderNodeMath"); u.operation = "MULTIPLY_ADD"
    u.inputs[1].default_value = 1 / s; u.inputs[2].default_value = 0.5 - SEAM_Y / s
    v = N.new("ShaderNodeMath"); v.operation = "MULTIPLY_ADD"
    v.inputs[1].default_value = 1 / s; v.inputs[2].default_value = 0.5 - SYMBOL_ZC / s
    L.new(sep.outputs["Y"], u.inputs[0]); L.new(sep.outputs["Z"], v.inputs[0])
    uv = N.new("ShaderNodeCombineXYZ")
    L.new(u.outputs[0], uv.inputs[0]); L.new(v.outputs[0], uv.inputs[1])
    img = N.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(SYMBOL, check_existing=True)
    img.image.colorspace_settings.name = "Non-Color"
    img.extension = "CLIP"
    L.new(uv.outputs[0], img.inputs["Vector"])
    nrm = N.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Normal"], nrm.inputs[0])
    front = N.new("ShaderNodeMath"); front.operation = "GREATER_THAN"
    front.inputs[1].default_value = 0.9
    L.new(nrm.outputs["X"], front.inputs[0])
    mask = N.new("ShaderNodeMath"); mask.operation = "MULTIPLY"
    L.new(img.outputs["Color"], mask.inputs[0]); L.new(front.outputs[0], mask.inputs[1])
    gilt = N.new("ShaderNodeMix")
    gilt.data_type = "RGBA"
    gilt.inputs[7].default_value = (*GILT, 1)
    L.new(mask.outputs[0], gilt.inputs["Factor"]); L.new(base.outputs[2], gilt.inputs[6])
    r2 = N.new("ShaderNodeMix")
    r2.data_type = "FLOAT"
    r2.inputs[3].default_value = 0.22
    L.new(mask.outputs[0], r2.inputs[0]); L.new(rough.outputs[0], r2.inputs[2])
    L.new(gilt.outputs[2], b.inputs["Base Color"])
    L.new(r2.outputs[0], b.inputs["Roughness"])
    h = N.new("ShaderNodeMath"); h.operation = "MULTIPLY_ADD"
    h.inputs[1].default_value = 0.15
    L.new(noise.outputs["Fac"], h.inputs[0]); L.new(mask.outputs[0], h.inputs[2])
    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.004
    L.new(h.outputs[0], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def build_leaf(side, mat):
    y0, y1 = LEAVES[side]
    a = y0 + (GAP / 2 if side == "R" else 0.0)
    b = y1 - (GAP / 2 if side == "L" else 0.0)
    objs = [box(f"{side}_slab", (BACK, a, Z0), (FRONT, b, Z1), mat)]
    # rails stop at the stiles: overlapping coplanar faces baked black squares
    bars = [((a, Z0), (a + BAR_W, Z1)), ((b - BAR_W, Z0), (b, Z1))] + [((a + BAR_W, z), (b - BAR_W, z + BAR_W)) for z in RAILS]
    for i, ((ya, za), (yb, zb)) in enumerate(bars):
        objs.append(box(f"{side}_bar{i}", (FRONT, ya, za), (FRONT + BAR_T, yb, zb), mat))
    for z in RAILS:
        for k in range(STUDS_PER_RAIL):
            objs.append(stud(f"{side}_stud", a + BAR_W / 2 + (b - a - BAR_W) * k / (STUDS_PER_RAIL - 1), z + BAR_W / 2, mat))
    return objs


def front_quad(side, bake_mat):
    """Bake target: the leaf's front face, UVs in its half of the atlas."""
    y0, y1 = LEAVES[side]
    u0 = 0.0 if side == "L" else 0.5
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("bake")
    corners = [(y0, Z0), (y1, Z0), (y1, Z1), (y0, Z1)]   # seen from +x: y to the right
    vs = [bm.verts.new((FRONT, y, z)) for y, z in corners]
    f = bm.faces.new(vs)
    if f.normal.x < 0:
        f.normal_flip()
    for loop in f.loops:
        y, z = loop.vert.co.y, loop.vert.co.z
        loop[uvl].uv = (u0 + 0.5 * (y - y0) / (y1 - y0), (z - Z0) / (Z1 - Z0))
    return mesh_object(f"{side}_target", bm, [bake_mat])


def game_door_mesh():
    """templeDoor.tscn box in Blender axes (Godot local (x, y, z) -> (x, -z, y));
    the OBJ export (-Z forward, Y up) turns it back. Front (+x) maps to u 0..0.5."""
    hx, hy, hz = LOCAL_HALF
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_cube(bm, size=2.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * hx, v.co.y * hz, v.co.z * hy))
    for f in bm.faces:
        front = f.normal.x > 0.9
        for loop in f.loops:
            by, bz = loop.vert.co.y, loop.vert.co.z
            loop[uvl].uv = (0.5 * (by + hz) / (2 * hz), (bz + hy) / (2 * hy)) if front else EDGE_UV
    return mesh_object("temple_door", bm, [])


# --- render settings ------------------------------------------------------------
scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "CUDA"          # CUDA only: fastest here (2026-12-19)
    scene.cycles.device = "GPU"
except Exception as e:
    print("GPU not used:", e)

# --- build and bake --------------------------------------------------------------
bronze = bronze_material()
high = {side: build_leaf(side, bronze) for side in LEAVES}
target = bpy.data.images.new("doors_bake", BAKE_W, BAKE_H, float_buffer=True)
bake_mat = bpy.data.materials.new("door_bake")
bake_mat.use_nodes = True
tex = bake_mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = target
bake_mat.node_tree.nodes.active = tex
bk = scene.render.bake
bk.use_selected_to_active = True
bk.cage_extrusion = 0.06                      # relief reaches 0.025 + stud in front of the face
bk.max_ray_distance = 0.12
bk.margin = 4
for i, side in enumerate(("L", "R")):
    quad = front_quad(side, bake_mat)
    bpy.ops.object.select_all(action="DESELECT")
    for o in high[side]:
        o.select_set(True)
    quad.select_set(True)
    bpy.context.view_layer.objects.active = quad
    bk.use_clear = i == 0
    bpy.ops.object.bake(type="COMBINED")
    print("BAKED", side, flush=True)

# --- save (scene colour management, as the temple bake) --------------------------
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
target.save_render(MASTER, scene=scene)
print("WROTE", MASTER)
small = bpy.data.images.load(MASTER)          # a scaled float copy saves black
small.scale(BAKE_W // 2, BAKE_H // 2)
small.filepath_raw = APP_TEX
small.file_format = "PNG"
small.save()
print("WROTE", APP_TEX)

door = game_door_mesh()
bpy.ops.object.select_all(action="DESELECT")
door.select_set(True)
bpy.context.view_layer.objects.active = door
bpy.ops.wm.obj_export(filepath=APP_OBJ, export_selected_objects=True, export_uv=True,
                      export_normals=True, export_materials=False, export_triangulated_mesh=True,
                      forward_axis="NEGATIVE_Z", up_axis="Y")
print("WROTE", APP_OBJ)
