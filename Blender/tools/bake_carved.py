"""Task 16: bake the carved scene for the game (decisions of 2026-12-18).

Reads Blender/NimortalCarved.blend (never saves it) and writes:
  Blender/textures/baked/cliff_card_master.png   what the game camera sees of the
                                                cliff, ledge and sand (wide master)
  Blender/textures/baked/temple_master.png       temple colour with lighting (UV bake)
  app/textures/mountainMaterial.png               cliff card texture, 2048 x 2048
  app/textures/templeMaterial.png                 temple texture, 1024 x 1024
  app/meshes/carved/mountain_card.obj                cliff card mesh (game world space)
  app/meshes/carved/temple_carved.obj                temple mesh (temple node's local space)

Cliff (decision 1 A): a camera-facing card. A grid of rays from the game camera
finds the cliff, ledge and sand; the hit points make a low-poly sheet that keeps
the rough depth (for the win-sequence camera moves), and its UVs are the screen
position, so a render from the game camera is its texture. Everything in front
(temple, stairs, vessels, Guardian) is hidden from the camera but still casts
shadows. The frame is wider and taller than the game's (wide phones, aspect
expand; Guardian and entry camera moves).
Temple (decision 2 A): low-poly mesh joined, door tunnel opened through to the
game's mountainEntry quad, new UV map, Cycles "Combined" bake (decision 4).

Run (repository root, Blender closed):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup Blender/NimortalCarved.blend \
      --python Blender/tools/bake_carved.py -- [samples] [--cliff-only | --temple-only]
"""
import math
import os
import sys
import time

T0 = time.time()


def step(msg):
    print(f"STEP {time.time() - T0:7.1f}s {msg}", flush=True)

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BAKED = os.path.join(ROOT, "Blender", "textures", "baked")
APP_TEX = os.path.join(ROOT, "app", "textures")
APP_MESH = os.path.join(ROOT, "app", "meshes", "carved")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CLIFF_ONLY = "--cliff-only" in args             # Task 16, 2026-12-19: keep the temple bake
TEMPLE_ONLY = "--temple-only" in args           # Task 17, 2026-12-19: keep the cliff card
nums = [a for a in args if not a.startswith("--")]
SAMPLES = int(nums[0]) if nums else 16      # Cycles on the GPU via CUDA (timing 2026-12-19)
TEX = 1024                                   # temple: 1024 x 1024 (docs/en/06)
CARD_TEX = 2048                              # cliff: 2048 x 2048 (user, 2026-12-19: sharper edges)

# Game camera (main.tscn, Task 16 zoom 2026-12-19): Godot (71, 14, 0), pitch -9.48 deg,
# vertical fov 10.01 deg (was -10 / 12).
CAM_POS = Vector((71.0, 0.0, 14.0))          # Blender coordinates
CAM_ROT = (math.radians(90 - 9.48), 0.0, math.radians(90))
CARD_FOV = math.radians(12.5)                # 25 % taller than the game (10.01): close-ups
CARD_ASPECT = 2.4                            # wider than 19.5:9 phones
CARD_RES = (4915, 2048)                      # 2.4:1, 2048 rows for the 2048 texture
GRID = (64, 28)                              # card resolution (quads)
# Temple node in main.tscn: scale 1.3 at Godot (6.2991495, 4.864323, 0).
TEMPLE_NODE = Matrix.Translation((6.2991495, 0.0, 4.864323)) @ Matrix.Scale(1.3, 4)
# Door tunnel: from the doors back to just behind the game's mountainEntry (x 4.6).
DOOR_FRONT_X, DOOR_HALF_W, DOOR_BOTTOM, DOOR_TOP = 7.09, 0.61, 2.89, 5.56
TUNNEL_BACK_X = 4.5

CARD_SOURCES = ("cliff", "ledge", "ground")
TEMPLE_PARTS = ("temple_facade", "gate_frame", "gate_cornice", "pylon_cornices")

scene = bpy.context.scene
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
os.makedirs(BAKED, exist_ok=True)
os.makedirs(APP_MESH, exist_ok=True)

scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "CUDA"          # CUDA only: fastest here (2026-12-19); CPU+GPU stalls
    scene.cycles.device = "GPU"
    step("devices: " + ", ".join(f"{d.name}({d.type},{d.use})" for d in prefs.devices))
except Exception as e:  # CPU fallback
    print("GPU not used:", e)


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def save_png(img, path, size=None):
    """Saves with the scene's colour management (AgX look, as the renders)."""
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    if size:
        tmp = img.copy()
        tmp.scale(*size)
        tmp.save_render(path, scene=scene)
        bpy.data.images.remove(tmp)
    else:
        img.save_render(path, scene=scene)
    print("WROTE", path)


def export_obj(obj, path):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.obj_export(filepath=path, export_selected_objects=True, export_uv=True,
                          export_normals=True, export_materials=False,
                          export_triangulated_mesh=True,   # Godot fans concave n-gons (door hole)
                          forward_axis="NEGATIVE_Z", up_axis="Y")
    print("WROTE", path, tris(obj.data), "tris")


# --- 1. Cliff card -------------------------------------------------------------
if not TEMPLE_ONLY:   # whole cliff card section (Task 17: --temple-only skips it)
    cam = bpy.data.objects.new("CameraCard", bpy.data.cameras.new("CameraCard"))
    scene.collection.objects.link(cam)
    cam.location = CAM_POS
    cam.rotation_euler = CAM_ROT
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle = CARD_FOV
    cam.data.clip_end = 500.0
    bpy.context.view_layer.update()

    sources = [bpy.data.objects[n] for n in CARD_SOURCES]
    cam_m = cam.matrix_world
    half_h = math.tan(CARD_FOV / 2)
    half_w = half_h * CARD_ASPECT


    def hit(u, v):
        """First hit of the camera ray through screen (u, v) in 0..1 on the sources."""
        d = (cam_m.to_3x3() @ Vector(((u * 2 - 1) * half_w, (v * 2 - 1) * half_h, -1.0))).normalized()
        best = None
        for o in sources:
            inv = o.matrix_world.inverted()
            ok, loc, _n, _i = o.ray_cast(inv @ cam_m.translation, (inv.to_3x3() @ d).normalized())
            if ok:
                w = o.matrix_world @ loc
                dist = (w - cam_m.translation).length
                if best is None or dist < best[0]:
                    best = (dist, w)
        return best[1] if best else cam_m.translation + d * 70.0


    step("ray grid")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    nx, ny = GRID
    verts = [[bm.verts.new(hit(i / nx, j / ny)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
            for loop, (di, dj) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                loop[uv_layer].uv = ((i + di) / nx, (j + dj) / ny)
    card_me = bpy.data.meshes.new("mountain_card")
    bm.to_mesh(card_me)
    bm.free()
    card = bpy.data.objects.new("mountain_card", card_me)
    scene.collection.objects.link(card)
    card.hide_render = True

    # render the card texture: only the card sources seen by the camera
    hidden = []
    for o in scene.objects:
        if o.type == "MESH" and o.name not in CARD_SOURCES and o.visible_camera:
            o.visible_camera = False                  # still casts shadows
            hidden.append(o)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = CARD_RES
    scene.render.resolution_percentage = 100
    master = os.path.join(BAKED, "cliff_card_master.png")
    scene.render.filepath = master
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    step("render card")
    bpy.ops.render.render(write_still=True)
    step("card rendered")
    print("WROTE", master)
    for o in hidden:
        o.visible_camera = True
    img = bpy.data.images.load(master)
    img.scale(CARD_TEX, CARD_TEX)
    img.filepath_raw = os.path.join(APP_TEX, "mountainMaterial.png")
    img.file_format = "PNG"
    img.save()
    print("WROTE", img.filepath_raw)
    export_obj(card, os.path.join(APP_MESH, "mountain_card.obj"))

if CLIFF_ONLY:
    print("DONE cliff only (NimortalCarved.blend not saved)")
    sys.exit(0)

# --- 2. Temple ------------------------------------------------------------------
parts = []
for n in TEMPLE_PARTS:
    src = bpy.data.objects[n]
    o = src.copy()
    o.data = src.data.copy()
    scene.collection.objects.link(o)
    parts.append(o)
facade = parts[0]
# door tunnel through the block, so the game's mountainEntry quad shows when the doors open
tbm = bmesh.new()
bmesh.ops.create_cube(tbm, size=1.0)
lo = Vector((TUNNEL_BACK_X, -DOOR_HALF_W, DOOR_BOTTOM))
hi = Vector((DOOR_FRONT_X + 0.01, DOOR_HALF_W, DOOR_TOP))
for v in tbm.verts:
    v.co = Vector(lo[k] + (v.co[k] + 0.5) * (hi[k] - lo[k]) for k in range(3))
cut_me = bpy.data.meshes.new("tunnel")
tbm.to_mesh(cut_me)
tbm.free()
cutter = bpy.data.objects.new("tunnel", cut_me)
scene.collection.objects.link(cutter)
mod = facade.modifiers.new("tunnel", "BOOLEAN")
mod.object = cutter
mod.operation = "DIFFERENCE"
mod.solver = "EXACT"
bpy.context.view_layer.objects.active = facade
step("tunnel boolean")
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(cutter, do_unlink=True)
# join, one fresh non-overlapping UV map for the bake
bpy.ops.object.select_all(action="DESELECT")
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = facade
bpy.ops.object.join()
temple = facade
temple.name = temple.data.name = "temple_carved"
# faces no camera sees (back against the cliff, undersides) waste texture space
dbm = bmesh.new()
dbm.from_mesh(temple.data)
hidden_faces = [f for f in dbm.faces if f.normal.x < -0.5 or f.normal.z < -0.5]
bmesh.ops.delete(dbm, geom=hidden_faces, context="FACES")
dbm.to_mesh(temple.data)
dbm.free()
bake_uv = temple.data.uv_layers.new(name="bake")
temple.data.uv_layers.active = bake_uv
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01, scale_to_bounds=True)
bpy.ops.object.mode_set(mode="OBJECT")
# hide the source temple from the bake (the copy sits in the same place)
for n in TEMPLE_PARTS:
    bpy.data.objects[n].hide_render = True
target = bpy.data.images.new("temple_bake", 2 * TEX, 2 * TEX, float_buffer=True)
mat = temple.data.materials[0]
tex_node = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex_node.image = target
mat.node_tree.nodes.active = tex_node
bpy.ops.object.select_all(action="DESELECT")
temple.select_set(True)
bpy.context.view_layer.objects.active = temple
scene.render.bake.margin = 16
step("bake temple")
bpy.ops.object.bake(type="COMBINED")
step("temple baked")
mat.node_tree.nodes.remove(tex_node)
save_png(target, os.path.join(BAKED, "temple_master.png"))
small = bpy.data.images.load(os.path.join(BAKED, "temple_master.png"))   # a scaled float copy saves black
small.scale(TEX, TEX)
small.filepath_raw = os.path.join(APP_TEX, "templeMaterial.png")
small.file_format = "PNG"
small.save()
print("WROTE", small.filepath_raw, "- now run fix_lintel_band.py (black band behind the Guardian)")
# temple node's local space; only the bake UV map in the export
for uvl in [u for u in temple.data.uv_layers if u.name != "bake"]:
    temple.data.uv_layers.remove(uvl)
temple.data.transform(TEMPLE_NODE.inverted())
export_obj(temple, os.path.join(APP_MESH, "temple_carved.obj"))
print("DONE (NimortalCarved.blend not saved)")
