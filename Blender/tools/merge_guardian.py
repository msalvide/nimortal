"""One-shot (Task 23, 2026-12-24, user decision A): bring the Guardian from
NimortalCarved_copy.blend into the master NimortalCarved.blend, keeping the
master's Task 22 facade (the copy still had the old 18-hole facade).

Replaces the master's nimGuardian, helmet and neckdress with the copy's
(materials guardianMarble_*, smoothed helmet, positions used by the bake),
adds CameraGuardian, and keeps the owner's earlier Guardian materials
(helmetMaterial, neckdressMaterial, preview_marble) with a fake user.

    blender -b Blender/NimortalCarved.blend --python Blender/tools/merge_guardian.py -- [--save]
"""
import sys

import bpy

SAVE = "--save" in sys.argv
COPY = bpy.path.abspath("//NimortalCarved_copy.blend")
PIECES = ("nimGuardian", "helmet", "neckdress")
OLD_MATS = ("helmetMaterial", "neckdressMaterial", "preview_marble")

# 1. remove the master's Guardian and what only it used
coll = bpy.data.objects["nimGuardian"].users_collection[0]
old_meshes = [bpy.data.objects[n].data for n in PIECES]
for n in PIECES:
    bpy.data.objects.remove(bpy.data.objects[n])
for me in old_meshes:
    if me.users == 0:
        bpy.data.meshes.remove(me)
for name in OLD_MATS:
    m = bpy.data.materials.get(name)
    if m and m.users == 0:
        bpy.data.materials.remove(m)

# 2. append the copy's pieces, camera and the owner's earlier materials
with bpy.data.libraries.load(COPY, link=False) as (src, dst):
    dst.objects = list(PIECES) + ["CameraGuardian"]
    dst.materials = list(OLD_MATS)
for o in dst.objects:
    (coll if o.name in PIECES else bpy.context.scene.collection).objects.link(o)
for m in dst.materials:
    m.use_fake_user = True
for o in dst.objects:
    print("appended", o.name, o.type, [s.material.name for s in o.material_slots] if o.type == "MESH" else "")
print("kept materials", [m.name for m in dst.materials])
# the copy brings its own vaseRelieve.png (same file): use the master's
a, b = bpy.data.images.get("vaseRelieve.png"), bpy.data.images.get("vaseRelieve.png.001")
if a and b and bpy.path.abspath(a.filepath) == bpy.path.abspath(b.filepath):
    b.user_remap(a)
    bpy.data.images.remove(b)
# the master's plain preview_marble stays (the stairs use it): the copy's comes in as preview_marble.001
bpy.data.orphans_purge(do_recursive=True)
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("saved", bpy.data.filepath)
