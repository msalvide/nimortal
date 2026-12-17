# Low-poly Guardian with its facial animation (Task 9, 2026-12-17).
#
# Reads the dense Guardian (mesh "nimGuardian" with ARKit shape keys and the
# NLA actions "win"/"lose"), and writes a new .blend where:
#   - only the shape keys used by the actions are kept (20 of 52);
#   - the mesh is decimated (Decimate > Collapse) to the target triangle count;
#   - the kept shape keys are rebuilt on the low mesh. Each key's offsets are
#     stored as point attributes before decimating: the collapse interpolates
#     them along the real topology, so no vertex is bound to the wrong lip;
#   - the NLA tracks (object and shape keys) are moved to the low mesh.
# The source file is not modified (the result is saved as a new file).
#
# Usage (Blender 5.3):
#   blender -b Blender/guardian.blend --python Blender/tools/decimate_guardian.py -- 20000 Blender/guardian_lowpoly.blend
import bpy
import sys
import numpy as np

target, out = int(sys.argv[-2]), sys.argv[-1]

hi = bpy.data.objects["nimGuardian"]
me = hi.data
kbs = me.shape_keys.key_blocks

# 1. Shape keys used by any action.
used = set()
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if fc.data_path.startswith('key_blocks["'):
                        used.add(fc.data_path.split('"')[1])
used = [k.name for k in kbs if k.name in used]
print("shape keys used by the actions:", len(used), "of", len(kbs) - 1)

n = len(me.vertices)


def co_of(kb):
    a = np.empty(n * 3)
    kb.data.foreach_get("co", a)
    return a.reshape(-1, 3)


basis = co_of(kbs[0])

# 2. Copy without shape keys; the offsets of the used keys go into point attributes.
lo = hi.copy()
lo.data = me.copy()
lo.animation_data_clear()
bpy.context.collection.objects.link(lo)
lo.shape_key_clear()
lm = lo.data
lm.vertices.foreach_set("co", basis.ravel())
for k in used:
    attr = lm.attributes.new("sk_" + k, 'FLOAT_VECTOR', 'POINT')
    attr.data.foreach_set("vector", (co_of(kbs[k]) - basis).ravel())

# 3. Decimate.
tris_hi = sum(len(p.vertices) - 2 for p in me.polygons)
mod = lo.modifiers.new("decimate", 'DECIMATE')
mod.ratio = target / tris_hi
mod.use_collapse_triangulate = True
bpy.context.view_layer.objects.active = lo
for o in bpy.context.view_layer.objects:
    o.select_set(o == lo)
bpy.ops.object.modifier_apply(modifier="decimate")
lm = lo.data
m = len(lm.vertices)
print("triangles:", tris_hi, "->", sum(len(p.vertices) - 2 for p in lm.polygons), "; vertices:", n, "->", m)

# 4. Rebuild the shape keys from the carried offsets.
lco = np.empty(m * 3)
lm.vertices.foreach_get("co", lco)
lco = lco.reshape(-1, 3)
lo.shape_key_add(name="Basis", from_mix=False)
for k in used:
    off = np.empty(m * 3)
    lm.attributes["sk_" + k].data.foreach_get("vector", off)
    kb = lo.shape_key_add(name=k, from_mix=False)
    kb.data.foreach_set("co", (lco + off.reshape(-1, 3)).ravel())
    kb.slider_min = kbs[k].slider_min
    kb.slider_max = kbs[k].slider_max
    kb.value = kbs[k].value  # static value as in the source (a new key may not start at 0)
for k in used:
    lm.attributes.remove(lm.attributes["sk_" + k])


# 5. Move the animation (NLA of the object and of its shape keys).
def copy_anim(src_ad, dst_owner):
    if src_ad is None:
        return
    ad = dst_owner.animation_data_create()
    for track in src_ad.nla_tracks:
        nt = ad.nla_tracks.new()
        nt.name = track.name
        nt.mute = track.mute
        for s in track.strips:
            ns = nt.strips.new(s.name, int(s.frame_start), s.action)
            ns.action_slot = s.action_slot
            # strips.new() sizes the strip before the slot is set: copy the timing explicitly
            ns.action_frame_start, ns.action_frame_end = s.action_frame_start, s.action_frame_end
            ns.frame_start, ns.frame_end = s.frame_start, s.frame_end
            ns.blend_type, ns.extrapolation = s.blend_type, s.extrapolation
            ns.scale, ns.repeat = s.scale, s.repeat
    if src_ad.action:
        ad.action = src_ad.action
        ad.action_slot = src_ad.action_slot


copy_anim(hi.animation_data, lo)
copy_anim(me.shape_keys.animation_data, lo.data.shape_keys)

name = hi.name
bpy.data.objects.remove(hi)
lo.name = name
lo.data.name = name
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
print("saved", out)
