"""Guardian white marble with carved symbols (Task 23, 2026-12-24).

Builds one material per Guardian piece (head, helmet, neckdress) in
NimortalCarved_copy.blend:
- procedural white marble with fine grey veins, in the object space of
  nimGuardian, so veins run on across the three pieces (no UV seams);
  veins fainter on the face;
- carved symbols: the image (through the UV map UVMap_simbolo) drives an
  inverted Bump chained after the marble's own bump, and darkens the groove;
- helmet: shade smooth, edges sharper than SHARP_ANGLE kept sharp.

The previous materials are kept with a fake user (nothing of the owner's is lost).

    blender -b Blender/NimortalCarved_copy.blend --python Blender/tools/guardian_material.py -- [--veins grey|warm|mixed] [--save] [--render DIR]
"""
import math
import sys

import bmesh
import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
RENDER_DIR = ARGS[ARGS.index("--render") + 1] if "--render" in ARGS else None

REF = "nimGuardian"                     # veins live in this object's space
SIGN = "//textures/images/nimGuardianSign_smooth.png"
HELIX = "//textures/images/vaseRelieve.png"
PIECES = {                              # object: (vein strength, symbol image or None)
    "nimGuardian": (0.25, None),
    "helmet": (1.0, SIGN),
    "neckdress": (1.0, HELIX),
}
BASE = (0.80, 0.79, 0.77, 1.0)          # linear; ≈ #E7E5E2
VEIN_COLOURS = {                        # linear (main veins, fine veins); --veins NAME
    "grey": ((0.34, 0.35, 0.37, 1.0), (0.34, 0.35, 0.37, 1.0)),
    "warm": ((0.42, 0.25, 0.10, 1.0), (0.42, 0.25, 0.10, 1.0)),   # golden ochre, as marble_93
    "mixed": ((0.42, 0.25, 0.10, 1.0), (0.34, 0.35, 0.37, 1.0)),
}
VEINS = ARGS[ARGS.index("--veins") + 1] if "--veins" in ARGS else "warm"   # user, 2026-12-24
VEIN_OFFSET = (0.79, -0.69, 4.3)         # chosen by search (2026-12-24): no vein within 25 % of either symbol
VEIN_MAIN, VEIN_FINE = VEIN_COLOURS[VEINS]
GROOVE_DARK = 0.30                      # groove colour = base × (1 - this)
CARVE_DEPTH = 0.004                     # m, Bump distance
SHARP_ANGLE = math.radians(35.0)


def _node(nt, kind, x, y, **props):
    n = nt.nodes.new(kind)
    n.location = (x, y)
    for k, v in props.items():
        setattr(n, k, v)
    return n


def _veins(nt, coord, scale, distortion, width, x, y):
    """Thin vein mask (0..1): ridge of a noise field, |noise - 0.5| < width."""
    noise = _node(nt, "ShaderNodeTexNoise", x, y)
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.55
    noise.inputs["Distortion"].default_value = distortion
    nt.links.new(coord, noise.inputs["Vector"])
    ridge = _node(nt, "ShaderNodeMath", x + 180, y, operation="SUBTRACT")
    nt.links.new(noise.outputs["Fac"], ridge.inputs[0])
    ridge.inputs[1].default_value = 0.5
    absn = _node(nt, "ShaderNodeMath", x + 340, y, operation="ABSOLUTE")
    nt.links.new(ridge.outputs["Value"], absn.inputs[0])
    rng = _node(nt, "ShaderNodeMapRange", x + 500, y, interpolation_type="SMOOTHSTEP")
    rng.inputs["From Min"].default_value = 0.0
    rng.inputs["From Max"].default_value = width
    rng.inputs["To Min"].default_value = 1.0
    rng.inputs["To Max"].default_value = 0.0
    nt.links.new(absn.outputs["Value"], rng.inputs["Value"])
    return rng.outputs["Result"]


def build(name, vein_strength, symbol):
    m = bpy.data.materials.new(f"guardianMarble_{name}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial", 1800, 0)
    bsdf = _node(nt, "ShaderNodeBsdfPrincipled", 1500, 0)
    bsdf.inputs["Roughness"].default_value = 0.3
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = _node(nt, "ShaderNodeTexCoord", -1200, 0, object=bpy.data.objects[REF])
    shift = _node(nt, "ShaderNodeMapping", -1100, 0)
    shift.inputs["Location"].default_value = VEIN_OFFSET
    nt.links.new(tc.outputs["Object"], shift.inputs["Vector"])
    coord = shift.outputs["Vector"]
    big = _veins(nt, coord, 1.6, 0.4, 0.010, -1000, 200)
    fine = _veins(nt, coord, 4.0, 0.6, 0.007, -1000, -100)
    mix_v = _node(nt, "ShaderNodeMath", -350, 100, operation="MULTIPLY_ADD")
    nt.links.new(fine, mix_v.inputs[0])
    mix_v.inputs[1].default_value = 0.45                 # fine veins weaker
    nt.links.new(big, mix_v.inputs[2])
    vein = _node(nt, "ShaderNodeMath", -150, 100, operation="MULTIPLY", use_clamp=True)
    nt.links.new(mix_v.outputs["Value"], vein.inputs[0])
    vein.inputs[1].default_value = vein_strength

    mottle = _node(nt, "ShaderNodeTexNoise", -800, -400)
    mottle.inputs["Scale"].default_value = 5.0
    mottle.inputs["Detail"].default_value = 4.0
    nt.links.new(coord, mottle.inputs["Vector"])
    mot = _node(nt, "ShaderNodeMapRange", -550, -400)
    mot.inputs["To Min"].default_value = 0.96
    mot.inputs["To Max"].default_value = 1.03
    nt.links.new(mottle.outputs["Fac"], mot.inputs["Value"])
    base = _node(nt, "ShaderNodeMix", -150, -250, data_type="RGBA", blend_type="MULTIPLY")
    base.inputs["Factor"].default_value = 1.0
    base.inputs["A"].default_value = BASE
    nt.links.new(mot.outputs["Result"], base.inputs["B"])
    # fine veins first, main veins over them, each in its own colour
    fine_f = _node(nt, "ShaderNodeMath", -150, -50, operation="MULTIPLY")
    nt.links.new(fine, fine_f.inputs[0])
    fine_f.inputs[1].default_value = 0.45 * vein_strength
    col_f = _node(nt, "ShaderNodeMix", 0, -100, data_type="RGBA")
    nt.links.new(fine_f.outputs["Value"], col_f.inputs["Factor"])
    nt.links.new(base.outputs["Result"], col_f.inputs["A"])
    col_f.inputs["B"].default_value = VEIN_FINE
    big_f = _node(nt, "ShaderNodeMath", -150, 250, operation="MULTIPLY")
    nt.links.new(big, big_f.inputs[0])
    big_f.inputs[1].default_value = vein_strength
    col = _node(nt, "ShaderNodeMix", 150, 0, data_type="RGBA")
    nt.links.new(big_f.outputs["Value"], col.inputs["Factor"])
    nt.links.new(col_f.outputs["Result"], col.inputs["A"])
    col.inputs["B"].default_value = VEIN_MAIN

    # veins very slightly recessed
    vbump = _node(nt, "ShaderNodeBump", 600, -350, invert=True)
    vbump.inputs["Strength"].default_value = 0.15
    vbump.inputs["Distance"].default_value = 0.0005
    nt.links.new(vein.outputs["Value"], vbump.inputs["Height"])
    normal = vbump.outputs["Normal"]
    color = col.outputs["Result"]

    if symbol:
        uv = _node(nt, "ShaderNodeUVMap", 150, -650, uv_map="UVMap_simbolo")
        img = _node(nt, "ShaderNodeTexImage", 350, -650, extension="CLIP", interpolation="Cubic")
        img.image = bpy.data.images.load(symbol, check_existing=True)
        img.image.colorspace_settings.name = "Non-Color"
        nt.links.new(uv.outputs["UV"], img.inputs["Vector"])
        dark = _node(nt, "ShaderNodeMath", 650, -100, operation="MULTIPLY")
        nt.links.new(img.outputs["Color"], dark.inputs[0])
        dark.inputs[1].default_value = GROOVE_DARK
        groove = _node(nt, "ShaderNodeMix", 900, 0, data_type="RGBA", blend_type="MULTIPLY")
        nt.links.new(dark.outputs["Value"], groove.inputs["Factor"])
        nt.links.new(color, groove.inputs["A"])
        groove.inputs["B"].default_value = (0.0, 0.0, 0.0, 1.0)
        color = groove.outputs["Result"]
        sbump = _node(nt, "ShaderNodeBump", 1000, -500, invert=True)    # carved, not raised
        sbump.inputs["Distance"].default_value = CARVE_DEPTH
        nt.links.new(img.outputs["Color"], sbump.inputs["Height"])
        nt.links.new(normal, sbump.inputs["Normal"])
        normal = sbump.outputs["Normal"]

    nt.links.new(color, bsdf.inputs["Base Color"])
    nt.links.new(normal, bsdf.inputs["Normal"])
    return m


def smooth_helmet():
    me = bpy.data.objects["helmet"].data
    bm = bmesh.new()
    bm.from_mesh(me)
    sharp = 0
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > SHARP_ANGLE:
            e.smooth = False
            sharp += 1
    bm.to_mesh(me)
    bm.free()
    print(f"helmet: shade smooth, {sharp} sharp edges (> {math.degrees(SHARP_ANGLE):.0f}°)")


def render(folder):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "GPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "CUDA"
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.camera = bpy.data.objects["CameraGuardian"]
    sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.render.filepath = f"{folder}/guardian_full.png"
    bpy.ops.render.render(write_still=True)
    cam = bpy.data.cameras.new("closeup")
    cam.lens = 85
    co = bpy.data.objects.new("closeup", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    sc.render.resolution_x = sc.render.resolution_y = 640
    for name in ("helmet", "neckdress"):
        o = bpy.data.objects[name]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        us = bm.loops.layers.uv["UVMap_simbolo"]
        img = [n for n in o.material_slots[0].material.node_tree.nodes if n.type == "TEX_IMAGE"][0].image
        w, h = img.size
        px = img.pixels[:]
        pts, nrm = [], Vector()
        for f in bm.faces:
            for lp in f.loops:
                u, v = lp[us].uv
                if 0 <= u < 1 and 0 <= v < 1 and px[(int(v * h) * w + int(u * w)) * 4] > 0.5:
                    pts.append(o.matrix_world @ f.calc_center_median())
                    nrm += o.matrix_world.to_3x3() @ f.normal
                    break
        c = sum(pts, Vector()) / len(pts)
        nrm.normalize()
        r = max((q - c).length for q in pts)
        co.location = c + nrm * max(r * 7, 0.25)
        co.rotation_euler = (-nrm).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{folder}/closeup_{name}.png"
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co)


def main():
    for obj_name, (strength, sym) in PIECES.items():
        o = bpy.data.objects[obj_name]
        old = o.material_slots[0].material
        if old and not old.name.startswith("guardianMarble_"):
            old.use_fake_user = True
        o.material_slots[0].material = build(obj_name, strength, sym)
        print(f"{obj_name}: {old.name if old else None} -> {o.material_slots[0].material.name}")
    smooth_helmet()

    if RENDER_DIR:
        render(RENDER_DIR)
    if SAVE:
        bpy.ops.wm.save_mainfile()
        print("saved", bpy.data.filepath)


if __name__ == "__main__":
    main()
