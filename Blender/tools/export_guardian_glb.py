# Exports the Guardian head (mesh "nimGuardian", shape keys, NLA actions) to .glb
# for Godot (Task 9, 2026-12-17). The .blend is not modified.
#
# Usage (Blender 5.3):
#   blender -b Blender/guardian_lowpoly.blend --python Blender/tools/export_guardian_glb.py -- app/glb/guardian/nimGuardian.glb
import bpy
import sys

out = sys.argv[-1]
o = bpy.data.objects["nimGuardian"]
for ob in bpy.context.view_layer.objects:
    ob.select_set(ob == o)
bpy.context.view_layer.objects.active = o

bpy.ops.export_scene.gltf(
    filepath=out,
    export_format='GLB',
    use_selection=True,
    export_materials='PLACEHOLDER',   # Godot uses its own unshaded material with the baked texture
    export_morph=True,
    export_morph_normal=True,
    export_animations=True,
    export_animation_mode='NLA_TRACKS',  # one Godot animation per NLA track: "win", "lose"
    export_force_sampling=True,
)
print("exported", out)
