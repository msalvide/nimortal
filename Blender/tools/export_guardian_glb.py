# Exports the Guardian head (mesh "nimGuardian", shape keys, actions "win"/"lose") to .glb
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

# Mute the NLA (in memory only; the file is not saved): in ACTIONS mode the channels an
# action does not key are sampled from the scene, so an active NLA track (e.g. "lose")
# would leak into the other action ("win"). Muted, they keep their static value (0).
for ad in (o.animation_data, o.data.shape_keys.animation_data if o.data.shape_keys else None):
    if ad:
        ad.action = None
        for t in ad.nla_tracks:
            t.mute = True
for kb in (o.data.shape_keys.key_blocks[1:] if o.data.shape_keys else []):
    kb.value = 0.0

bpy.ops.export_scene.gltf(
    filepath=out,
    export_format='GLB',
    use_selection=True,
    export_materials='PLACEHOLDER',   # Godot uses its own unshaded material with the baked texture
    export_morph=True,
    export_morph_normal=True,
    export_animations=True,
    export_animation_mode='ACTIONS',  # one Godot animation per action: "win", "lose"
    export_force_sampling=True,
)
print("exported", out)
