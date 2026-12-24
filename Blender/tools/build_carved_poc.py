"""Task 16 proof of concept: temple carved into the mountain.

Builds Blender/NimortalCarved.blend from scratch (Nimortal.blend is only read):
a cliff with volume, a temple facade carved into it, sand ground, warm low sun.
The stairs, vessels and Guardian are appended from Nimortal.blend and placed
where the game has them, as references for scale; they are not changed.

Coordinates are the game's (Godot) world, converted to Blender's Z-up axes:
Blender (x, y, z) = Godot (x, -z, y). The game camera looks along -X.

Run (repository root):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup \
      --python Blender/tools/build_carved_poc.py -- [--cliff-only] [render_dir]
Writes Blender/NimortalCarved.blend and, with render_dir, two preview renders.
--ground-only replaces the ground and its rocks and shrubs (render-only scenery:
help and presentation images; the game has no ground).
--cliff-only opens the existing NimortalCarved.blend and replaces only the cliff
mesh and the cliff material (also used by the ledge),
--temple-only does the same for the temple facade, its mouldings, the gate and
the temple symbol (decal from Blender/textures/images/templeSymbol.png; off since
Task 17, SYMBOL_ON),
keeping every other change made by hand in that file.
Working rule (2026-12-18): Blender closed, or File > Revert, before a run.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector, noise

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SOURCE = os.path.join(ROOT, "Blender", "Nimortal.blend")
OUTPUT = os.path.join(ROOT, "Blender", "NimortalCarved.blend")
TEXTURES = os.path.join(ROOT, "app", "textures")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CLIFF_ONLY = "--cliff-only" in args
TEMPLE_ONLY = "--temple-only" in args
RENDER_DIR = next((a for a in args if not a.startswith("--")), None)

# Task 22 (2026-12-24): the facade in NimortalCarved.blend is hand-edited (the
# user's UV maps for the inscriptions and wall figures, holes moved by
# facade_holes.py). A full build or --temple-only would rebuild it and lose that
# work, so both stop unless --force is given. --cliff-only and --ground-only
# keep the temple and still run.
if (TEMPLE_ONLY or not (CLIFF_ONLY or "--ground-only" in args)) and "--force" not in args \
        and os.path.exists(OUTPUT):
    print("REFUSED: this would rebuild the hand-edited temple facade of NimortalCarved.blend "
          "(Task 22). Add --force only if losing the inscription UV maps is intended.")
    sys.exit(1)


def g2b(x, y, z):
    """Godot world -> Blender world."""
    return Vector((x, -z, y))


# --- Game layout (Godot world, measured in main.tscn on 2026-12-17) ----------
STAIRS_BOX = (Vector((4.2517, -3.0466, -13.9743)), Vector((17.8756, 2.9534, 13.9743)))
GUARDIAN_BOX = (Vector((6.2928, 6.7864, -0.8972)), Vector((7.4713, 8.8158, 0.9010)))
DOOR_FRONT_X = 7.09          # front plane of the doors
DOOR_HALF_W = 0.61           # half width of the gate opening
DOOR_BOTTOM, DOOR_TOP = 2.89, 5.56
PLATFORM_Y = 2.95            # top of the stairs (temple floor)
VASE_ROWS = [
    [(10.2, 3.85, 5.7), (11.4, 3.85, 4.0), (12.0, 3.85, 2.5), (12.5, 3.85, 0.78),
     (12.5, 3.85, -0.78), (12.0, 3.85, -2.5), (11.4, 3.85, -4.0), (10.2, 3.85, -5.7)],
    [(11.0, 2.87, 6.5), (12.2, 2.87, 4.87), (13.0, 2.87, 3.25), (13.5, 2.87, 1.62),
     (13.5, 2.87, 0.0), (13.5, 2.87, -1.62), (13.0, 2.87, -3.25), (12.2, 2.87, -4.87),
     (11.0, 2.87, -6.5)],
    [(13.0, 1.88, 5.7), (13.8, 1.88, 4.0), (14.4, 1.88, 2.32), (14.6, 1.88, 0.78),
     (14.6, 1.88, -0.78), (14.4, 1.88, -2.32), (13.8, 1.88, -4.0), (13.0, 1.88, -5.7)],
    [(13.6, 0.85, 6.5), (14.4, 0.85, 4.87), (15.2, 0.85, 3.25), (15.6, 0.85, 1.62),
     (15.6, 0.85, 0.0), (15.6, 0.85, -1.62), (15.2, 0.85, -3.25), (14.4, 0.85, -4.87),
     (13.6, 0.85, -6.5)],
]
VASE_BELOW_ORIGIN = 0.91     # the vessel mesh reaches this far below its node origin
VASE_HEIGHT = 1.35 * 0.9 / 0.8


# --- helpers ------------------------------------------------------------------
def link(obj, coll):
    coll.objects.link(obj)
    return obj


def world_bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def fit_to_box(objs, lo, hi, uniform_by="z"):
    """Moves (and uniformly scales) a group of objects onto a target box."""
    bpy.context.view_layer.update()
    a, b = world_bbox(objs)
    axis = "xyz".index(uniform_by)
    s = (hi[axis] - lo[axis]) / (b[axis] - a[axis])
    centre_src = (a + b) / 2
    centre_dst = (lo + hi) / 2
    for o in objs:
        o.location = centre_dst + (o.location - centre_src) * s
        o.scale = o.scale * s
    bpy.context.view_layer.update()


def box_mesh(name, coll, lo, hi, taper_top=None):
    """Axis-aligned box; taper_top=(dx_front, dy_sides) pulls the top face in."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((lo.x + (v.co.x + 0.5) * (hi.x - lo.x),
                       lo.y + (v.co.y + 0.5) * (hi.y - lo.y),
                       lo.z + (v.co.z + 0.5) * (hi.z - lo.z)))
        if taper_top and v.co.z > (lo.z + hi.z) / 2:
            dx, dy = taper_top
            if v.co.x > (lo.x + hi.x) / 2:
                v.co.x -= dx
            if dy:
                v.co.y += -dy if v.co.y > (lo.y + hi.y) / 2 else dy
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return link(bpy.data.objects.new(name, me), coll)


def boolean(target, cutter, op="DIFFERENCE"):
    m = target.modifiers.new("cut_" + cutter.name, "BOOLEAN")
    m.object = cutter
    m.operation = op
    m.solver = "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def node(nt, kind, loc, **props):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in props.items():
        setattr(n, k, v)
    return n


def stone_material(name, dark, light, strata=0.0, scale=3.0, bump=0.6, crack_dark=0.55):
    """Procedural sandstone: two noise layers, voronoi cracks, optional strata."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (900, 0))
    bsdf = node(nt, "ShaderNodeBsdfPrincipled", (600, 0))
    bsdf.inputs["Roughness"].default_value = 0.92
    coord = node(nt, "ShaderNodeTexCoord", (-900, 0))
    mapping = node(nt, "ShaderNodeMapping", (-700, 0))
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    n1 = node(nt, "ShaderNodeTexNoise", (-450, 200))
    n1.inputs["Scale"].default_value = scale
    n1.inputs["Detail"].default_value = 8.0
    n1.inputs["Roughness"].default_value = 0.6
    nt.links.new(mapping.outputs["Vector"], n1.inputs["Vector"])
    vor = node(nt, "ShaderNodeTexVoronoi", (-450, -150))
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = scale * 1.1
    nt.links.new(mapping.outputs["Vector"], vor.inputs["Vector"])
    ramp = node(nt, "ShaderNodeValToRGB", (-200, 200))
    ramp.color_ramp.elements[0].color = (*dark, 1.0)
    ramp.color_ramp.elements[1].color = (*light, 1.0)
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[1].position = 0.75
    fac = n1.outputs["Fac"]
    if strata > 0:
        wave = node(nt, "ShaderNodeTexWave", (-450, 450))
        wave.bands_direction = "Z"
        wave.inputs["Scale"].default_value = 1.2
        wave.inputs["Distortion"].default_value = 6.0
        nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
        mix = node(nt, "ShaderNodeMix", (-300, 300), data_type="FLOAT")
        mix.inputs["Factor"].default_value = strata
        nt.links.new(n1.outputs["Fac"], mix.inputs["A"])
        nt.links.new(wave.outputs["Fac"], mix.inputs["B"])
        fac = mix.outputs["Result"]
    nt.links.new(fac, ramp.inputs["Fac"])
    # darken the cracks
    crack = node(nt, "ShaderNodeMapRange", (-200, -150))
    crack.inputs["From Min"].default_value = 0.0
    crack.inputs["From Max"].default_value = 0.06
    crack.inputs["To Min"].default_value = crack_dark
    nt.links.new(vor.outputs["Distance"], crack.inputs["Value"])
    mul = node(nt, "ShaderNodeMix", (150, 100), data_type="RGBA", blend_type="MULTIPLY")
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], mul.inputs["A"])
    nt.links.new(crack.outputs["Result"], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])
    bmp = node(nt, "ShaderNodeBump", (350, -200))
    bmp.inputs["Strength"].default_value = bump
    height = node(nt, "ShaderNodeMath", (150, -200), operation="ADD")
    nt.links.new(n1.outputs["Fac"], height.inputs[0])
    nt.links.new(crack.outputs["Result"], height.inputs[1])
    nt.links.new(height.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def flat_material(name, color, rough=0.9):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    return mat


# --- cliff ----------------------------------------------------------------------
FRONT_X = 4.4                 # where the old flat backdrop stood


def cliff_mesh():
    """A displaced sheet facing the camera (+X), with an alcove for the temple.

    Shapes stretched vertically, like the target: broad buttresses, vertical
    fluting, sharp erosion gullies, a few horizontal ledges; leaning back higher up.
    """
    SHEET_Y, SHEET_Z0, SHEET_Z1 = 34.0, -4.0, 30.0
    RES_Y, RES_Z = 220, 130
    bm = bmesh.new()
    verts = []
    for j in range(RES_Z + 1):
        z = SHEET_Z0 + (SHEET_Z1 - SHEET_Z0) * j / RES_Z
        row = []
        for i in range(RES_Y + 1):
            y = -SHEET_Y + 2 * SHEET_Y * i / RES_Y
            big = noise.fractal(Vector((y * 0.07, z * 0.022, 1.0)), 0.6, 2.0, 4) * 4.0
            flute = noise.fractal(Vector((y * 0.45, z * 0.05, 5.0)), 0.5, 2.0, 3) * 1.1
            g = noise.noise(Vector((y * 0.16, z * 0.018, 9.0)))
            gully = -((1.0 - abs(g)) ** 6) * 3.0
            ledge = max(0.0, noise.noise(Vector((y * 0.05, z * 0.6, 13.0)))) * 0.8
            grain = noise.fractal(Vector((y * 1.3, z * 0.5, 17.0)), 0.5, 2.0, 2) * 0.18
            x = FRONT_X + 2.4 + big + flute + gully + ledge + grain - 0.14 * max(0.0, z - 9.0)
            # alcove: the rock is cut back where the facade stands, with a ragged rim
            rim = noise.noise(Vector((y * 0.4, z * 0.4, 7.0))) * 0.6
            if abs(y) < 7.2 + rim and z < 10.6 + rim:
                x = FRONT_X - 1.0 + grain + flute * 0.1
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)
    for j in range(RES_Z):
        for i in range(RES_Y):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    me = bpy.data.meshes.new("cliff")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def cliff_material():
    """Weathered sandstone for the cliff: no crack cells; fine grain, vertical
    stains, two-tone colour variation, and dark crevices from ambient occlusion."""
    mat = bpy.data.materials.new("sandstone_cliff_v2")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = node(nt, "ShaderNodeOutputMaterial", (1200, 0))
    bsdf = node(nt, "ShaderNodeBsdfPrincipled", (900, 0))
    bsdf.inputs["Roughness"].default_value = 0.95
    coord = node(nt, "ShaderNodeTexCoord", (-1100, 0))
    # large colour variation (light / dark sandstone)
    big = node(nt, "ShaderNodeTexNoise", (-800, 300))
    big.inputs["Scale"].default_value = 0.12
    big.inputs["Detail"].default_value = 4.0
    L(coord.outputs["Object"], big.inputs["Vector"])
    tone = node(nt, "ShaderNodeValToRGB", (-550, 300))
    tone.color_ramp.elements[0].color = (0.40, 0.25, 0.12, 1)
    tone.color_ramp.elements[1].color = (0.83, 0.61, 0.36, 1)
    tone.color_ramp.elements[0].position = 0.35
    tone.color_ramp.elements[1].position = 0.65
    L(big.outputs["Fac"], tone.inputs["Fac"])
    # vertical stains: noise squashed along Z
    smap = node(nt, "ShaderNodeMapping", (-800, 0))
    smap.inputs["Scale"].default_value = (1.0, 1.0, 0.08)
    L(coord.outputs["Object"], smap.inputs["Vector"])
    stain = node(nt, "ShaderNodeTexNoise", (-550, 0))
    stain.inputs["Scale"].default_value = 1.6
    stain.inputs["Detail"].default_value = 3.0
    L(smap.outputs["Vector"], stain.inputs["Vector"])
    stainr = node(nt, "ShaderNodeMapRange", (-300, 0))
    stainr.inputs["From Min"].default_value = 0.4
    stainr.inputs["From Max"].default_value = 0.7
    stainr.inputs["To Min"].default_value = 0.78
    L(stain.outputs["Fac"], stainr.inputs["Value"])
    # fine grain
    grain = node(nt, "ShaderNodeTexNoise", (-550, -300))
    grain.inputs["Scale"].default_value = 9.0
    grain.inputs["Detail"].default_value = 10.0
    grain.inputs["Roughness"].default_value = 0.7
    L(coord.outputs["Object"], grain.inputs["Vector"])
    grainr = node(nt, "ShaderNodeMapRange", (-300, -300))
    grainr.inputs["To Min"].default_value = 0.82
    grainr.inputs["To Max"].default_value = 1.1
    L(grain.outputs["Fac"], grainr.inputs["Value"])
    # crevices: ambient occlusion, made stronger
    ao = node(nt, "ShaderNodeAmbientOcclusion", (-550, -600))
    ao.inputs["Distance"].default_value = 2.0
    aor = node(nt, "ShaderNodeMapRange", (-300, -600))
    aor.inputs["From Min"].default_value = 0.25
    aor.inputs["To Min"].default_value = 0.35
    L(ao.outputs["AO"], aor.inputs["Value"])
    col = tone.outputs["Color"]
    for i, fac in enumerate((stainr.outputs["Result"], grainr.outputs["Result"], aor.outputs["Result"])):
        m = node(nt, "ShaderNodeMix", (0 + 200 * i, 200), data_type="RGBA", blend_type="MULTIPLY")
        m.inputs["Factor"].default_value = 1.0
        L(col, m.inputs["A"])
        L(fac, m.inputs["B"])
        col = m.outputs["Result"]
    L(col, bsdf.inputs["Base Color"])
    bmp = node(nt, "ShaderNodeBump", (650, -300))
    bmp.inputs["Strength"].default_value = 0.8
    bmp.inputs["Distance"].default_value = 0.25
    # mid-scale roughness (visible from the game camera) plus the fine grain
    rough = node(nt, "ShaderNodeTexNoise", (200, -500))
    rough.inputs["Scale"].default_value = 1.4
    rough.inputs["Detail"].default_value = 8.0
    rough.inputs["Roughness"].default_value = 0.75
    L(coord.outputs["Object"], rough.inputs["Vector"])
    hsum = node(nt, "ShaderNodeMath", (450, -400), operation="MULTIPLY_ADD")
    hsum.inputs[1].default_value = 0.3
    L(grain.outputs["Fac"], hsum.inputs[0])
    L(rough.outputs["Fac"], hsum.inputs[2])
    # fine detail: small weathered lumps (rounded cells), as in the target
    lumps = node(nt, "ShaderNodeTexVoronoi", (200, -800))
    lumps.feature = "SMOOTH_F1"
    lumps.inputs["Scale"].default_value = 3.5
    lumps.inputs["Randomness"].default_value = 0.9
    L(coord.outputs["Object"], lumps.inputs["Vector"])
    hsum2 = node(nt, "ShaderNodeMath", (450, -800), operation="MULTIPLY_ADD")
    hsum2.inputs[1].default_value = -0.35      # cell centres raised
    L(lumps.outputs["Distance"], hsum2.inputs[0])
    L(hsum.outputs["Value"], hsum2.inputs[2])
    L(hsum2.outputs["Value"], bmp.inputs["Height"])
    mul_r = node(nt, "ShaderNodeMapRange", (450, -650))
    mul_r.inputs["To Min"].default_value = 0.75
    mul_r.inputs["To Max"].default_value = 1.15
    L(rough.outputs["Fac"], mul_r.inputs["Value"])
    mr = node(nt, "ShaderNodeMix", (650, 200), data_type="RGBA", blend_type="MULTIPLY")
    mr.inputs["Factor"].default_value = 1.0
    L(col, mr.inputs["A"])
    L(mul_r.outputs["Result"], mr.inputs["B"])
    L(mr.outputs["Result"], bsdf.inputs["Base Color"])
    L(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    L(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def ensure_render_camera(scene):
    """CameraRender: for help and presentation images (user, 2026-12-18).
    For now the game's view (main.tscn Camera3D: Godot (71, 14, 0), pitch -10°,
    vertical fov 12°) at 1920×1080; it is the scene's active camera, so a plain
    F12 in Blender renders it. Kept if it already exists (it may be moved by hand)."""
    if "CameraRender" not in bpy.data.objects:
        cam = bpy.data.objects.new("CameraRender", bpy.data.cameras.new("CameraRender"))
        bpy.data.collections["carved"].objects.link(cam)
        cam.location = g2b(71.0, 14.0, 0.0)
        cam.rotation_euler = (math.radians(80), 0.0, math.radians(90))
        cam.data.sensor_fit = "VERTICAL"
        cam.data.angle = math.radians(12.0)
        cam.data.clip_end = 500.0
    scene.camera = bpy.data.objects["CameraRender"]
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 100


def save_file():
    ensure_render_camera(bpy.context.scene)
    bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)


def render_previews(scene):
    if not RENDER_DIR:
        return
    os.makedirs(RENDER_DIR, exist_ok=True)
    for cam, (w, h), fname in (("CameraGame", (1560, 720), "poc_game.png"), ("CameraWide", (1600, 900), "poc_wide.png"),
                               ("CameraRender", (1920, 1080), "poc_render.png")):
        scene.camera = bpy.data.objects[cam]
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.resolution_percentage = 100
        scene.render.filepath = os.path.join(RENDER_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", scene.render.filepath)


# --- temple -------------------------------------------------------------------
FACE_X = DOOR_FRONT_X + 0.45          # front of the pylons at their base
BACK_X = FRONT_X - 1.2
TOP_Z = 9.6
TAPER_X, TAPER_Y = 0.55, 0.45         # how much the pylon top is pulled in
TEMPLE_OBJECTS = ("temple_facade", "gate_frame", "gate_cornice", "pylon_cornices",
                  "gate_interior", "doorL_preview", "doorR_preview")
# Temple symbol (the user's image, white symbol on black, no alpha): a decal on
# the back wall of the gap between the pylons, above the Guardian. Placement
# copied from the user's hand-made UV map (2026-12-18): planar, uniform scale.
# Off since Task 17 (user, 2026-12-19): the symbol is on the bronze doors now.
SYMBOL_ON = False
SYMBOL_IMAGE = os.path.join(ROOT, "Blender", "textures", "images", "templeSymbol.png")
SYMBOL_UV = "UVMap_templeSymbol"
BAKE_UV = "UVMap"                     # non-overlapping, for baking
SYMBOL_WALL_X = FACE_X - 1.4          # back wall of the gap (same cut as below)
SYMBOL_ORIGIN = (-1.45, 6.82)         # world (y, z) of ...
SYMBOL_ORIGIN_UV = (0.0624, -0.0379)  # ... this UV
SYMBOL_UV_PER_M = 0.2993
SYMBOL_PIGMENT = 0.5                  # how much of the dark stone colour shows
SYMBOL_DARK = (0.362, 0.251, 0.151, 1.0)


def temple_material():
    """Dressed sandstone: low-contrast colour, faint ashlar joints, worn light
    edges (pointiness) and darker corners (ambient occlusion)."""
    mat = bpy.data.materials.new("sandstone_temple_v2")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = node(nt, "ShaderNodeOutputMaterial", (1400, 0))
    bsdf = node(nt, "ShaderNodeBsdfPrincipled", (1150, 0))
    bsdf.inputs["Roughness"].default_value = 0.9
    coord = node(nt, "ShaderNodeTexCoord", (-1200, 0))
    # colour: soft two-tone noise
    n = node(nt, "ShaderNodeTexNoise", (-900, 300))
    n.inputs["Scale"].default_value = 0.6
    n.inputs["Detail"].default_value = 6.0
    L(coord.outputs["Object"], n.inputs["Vector"])
    tone = node(nt, "ShaderNodeValToRGB", (-650, 300))
    tone.color_ramp.elements[0].color = (0.55, 0.40, 0.24, 1)
    tone.color_ramp.elements[1].color = (0.80, 0.65, 0.45, 1)
    tone.color_ramp.elements[0].position = 0.3
    tone.color_ramp.elements[1].position = 0.7
    L(n.outputs["Fac"], tone.inputs["Fac"])
    # ashlar joints on the facade plane (Blender Y = across, Z = up)
    sep = node(nt, "ShaderNodeSeparateXYZ", (-950, 0))
    L(coord.outputs["Object"], sep.inputs["Vector"])
    comb = node(nt, "ShaderNodeCombineXYZ", (-750, 0))
    L(sep.outputs["Y"], comb.inputs["X"])
    L(sep.outputs["Z"], comb.inputs["Y"])
    brick = node(nt, "ShaderNodeTexBrick", (-550, 0))
    brick.inputs["Scale"].default_value = 0.45
    brick.inputs["Mortar Size"].default_value = 0.012
    brick.inputs["Brick Width"].default_value = 1.4
    brick.inputs["Row Height"].default_value = 0.55
    brick.inputs["Color1"].default_value = (1, 1, 1, 1)
    brick.inputs["Color2"].default_value = (0.93, 0.93, 0.93, 1)
    brick.inputs["Mortar"].default_value = (0.84, 0.84, 0.84, 1)
    L(comb.outputs["Vector"], brick.inputs["Vector"])
    # worn edges: pointiness, broken up by noise
    geo = node(nt, "ShaderNodeNewGeometry", (-950, -350))
    wn = node(nt, "ShaderNodeTexNoise", (-950, -550))
    wn.inputs["Scale"].default_value = 6.0
    L(coord.outputs["Object"], wn.inputs["Vector"])
    wear = node(nt, "ShaderNodeMath", (-700, -400), operation="MULTIPLY")
    L(geo.outputs["Pointiness"], wear.inputs[0])
    L(wn.outputs["Fac"], wear.inputs[1])
    wearr = node(nt, "ShaderNodeMapRange", (-500, -400))
    wearr.inputs["From Min"].default_value = 0.30
    wearr.inputs["From Max"].default_value = 0.42
    wearr.inputs["To Min"].default_value = 1.0
    wearr.inputs["To Max"].default_value = 1.25
    L(wear.outputs["Value"], wearr.inputs["Value"])
    # corners: ambient occlusion
    ao = node(nt, "ShaderNodeAmbientOcclusion", (-700, -700))
    ao.inputs["Distance"].default_value = 0.8
    aor = node(nt, "ShaderNodeMapRange", (-500, -700))
    aor.inputs["From Min"].default_value = 0.2
    aor.inputs["To Min"].default_value = 0.45
    L(ao.outputs["AO"], aor.inputs["Value"])
    col = tone.outputs["Color"]
    for i, fac in enumerate((brick.outputs["Color"], wearr.outputs["Result"], aor.outputs["Result"])):
        m = node(nt, "ShaderNodeMix", (-250 + 250 * i, 200), data_type="RGBA", blend_type="MULTIPLY")
        m.inputs["Factor"].default_value = 1.0
        L(col, m.inputs["A"])
        L(fac, m.inputs["B"])
        col = m.outputs["Result"]
    # temple symbol (off since Task 17): faded dark pigment (white = symbol),
    # clipped outside 0..1, carved by a second bump
    if SYMBOL_ON:
        uvn = node(nt, "ShaderNodeUVMap", (-250, 650), uv_map=SYMBOL_UV)
        img = node(nt, "ShaderNodeTexImage", (0, 650), extension="CLIP")
        img.image = bpy.data.images.load(SYMBOL_IMAGE, check_existing=True)
        img.image.filepath = "//textures/images/templeSymbol.png"
        L(uvn.outputs["UV"], img.inputs["Vector"])
        pig = node(nt, "ShaderNodeMath", (300, 650), operation="MULTIPLY")
        pig.inputs[1].default_value = SYMBOL_PIGMENT
        L(img.outputs["Color"], pig.inputs[0])
        sym = node(nt, "ShaderNodeMix", (550, 450), data_type="RGBA", blend_type="MIX")
        sym.inputs["B"].default_value = SYMBOL_DARK
        L(pig.outputs["Value"], sym.inputs["Factor"])
        L(col, sym.inputs["A"])
        col = sym.outputs["Result"]
    L(col, bsdf.inputs["Base Color"])
    # bump: joints plus a fine grain
    grain = node(nt, "ShaderNodeTexNoise", (400, -400))
    grain.inputs["Scale"].default_value = 12.0
    grain.inputs["Detail"].default_value = 8.0
    L(coord.outputs["Object"], grain.inputs["Vector"])
    h = node(nt, "ShaderNodeMath", (650, -300), operation="MULTIPLY_ADD")
    h.inputs[1].default_value = 0.15
    L(grain.outputs["Fac"], h.inputs[0])
    L(brick.outputs["Fac"], h.inputs[2])
    bmp = node(nt, "ShaderNodeBump", (900, -300))
    bmp.inputs["Strength"].default_value = 0.2
    bmp.inputs["Distance"].default_value = 0.03
    bmp.invert = True
    L(h.outputs["Value"], bmp.inputs["Height"])
    normal = bmp.outputs["Normal"]
    if SYMBOL_ON:   # the symbol is carved: lower where the image is white (user's values)
        cut = node(nt, "ShaderNodeMath", (650, -600), operation="SUBTRACT")
        cut.inputs[0].default_value = 1.0
        L(img.outputs["Color"], cut.inputs[1])
        bmp2 = node(nt, "ShaderNodeBump", (1000, -600))
        bmp2.inputs["Strength"].default_value = 1.0
        bmp2.inputs["Distance"].default_value = 0.15
        L(cut.outputs["Value"], bmp2.inputs["Height"])
        L(normal, bmp2.inputs["Normal"])
        normal = bmp2.outputs["Normal"]
    L(normal, bsdf.inputs["Normal"])
    L(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def join(name, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = objs[0].data.name = name
    return objs[0]


def build_temple(coll):
    """The facade carved from one block, plus its mouldings; returns nothing."""
    temple = box_mesh("temple_facade", coll, Vector((BACK_X, -6.4, PLATFORM_Y - 0.06)),
                      Vector((FACE_X, 6.4, TOP_Z)), taper_top=(TAPER_X, TAPER_Y))
    # central gate block: cut the pylons apart above it
    boolean(temple, box_mesh("gap", coll, Vector((FACE_X - 1.4, -1.45, 6.82)), Vector((FACE_X + 1, 1.45, TOP_Z + 1))))
    # door opening (the game's doors sit in it)
    boolean(temple, box_mesh("door_cut", coll, Vector((DOOR_FRONT_X - 0.8, -DOOR_HALF_W, DOOR_BOTTOM)),
                             Vector((FACE_X + 1, DOOR_HALF_W, DOOR_TOP))))
    # vertical channels (flag-pole niches) on each pylon
    for y0 in (-4.2, -2.6, 2.6, 4.2):
        boolean(temple, box_mesh("channel", coll, Vector((FACE_X - 0.85, y0 - 0.18, PLATFORM_Y + 0.2)),
                                 Vector((FACE_X + 1, y0 + 0.18, 6.4))))
    # small square holes
    rng = random.Random(16)
    for side in (-1, 1):
        for _ in range(9):
            y = side * rng.uniform(1.9, 5.6)
            z = rng.uniform(4.0, 8.9)
            boolean(temple, box_mesh("hole", coll, Vector((FACE_X - 1.2, y - 0.09, z - 0.09)),
                                     Vector((FACE_X + 1, y + 0.09, z + 0.09))))
    # raised frame around the door: two jambs and a lintel
    fx0, fx1 = FACE_X - 0.1, FACE_X + 0.1
    w = DOOR_HALF_W
    frame = [box_mesh("f", coll, Vector((fx0, -w - 0.32, DOOR_BOTTOM)), Vector((fx1, -w, DOOR_TOP))),
             box_mesh("f", coll, Vector((fx0, w, DOOR_BOTTOM)), Vector((fx1, w + 0.32, DOOR_TOP))),
             box_mesh("f", coll, Vector((fx0, -w - 0.42, DOOR_TOP)), Vector((fx1 + 0.04, w + 0.42, DOOR_TOP + 0.38)))]
    join("gate_frame", frame)
    # gate cornice (the Guardian's lintel): roll, then a flared (cavetto-like) band;
    # its top stays at 6.82, as before
    gx = FACE_X - 1.2
    parts = [box_mesh("c", coll, Vector((gx, -1.55, 6.40)), Vector((FACE_X + 0.06, 1.55, 6.48)))]
    for k, (z0, z1, out_x, out_y) in enumerate(((6.48, 6.58, 0.10, 1.60), (6.58, 6.68, 0.18, 1.66),
                                               (6.68, 6.76, 0.26, 1.72), (6.76, 6.82, 0.32, 1.78))):
        parts.append(box_mesh("c", coll, Vector((gx, -out_y, z0)), Vector((FACE_X + out_x, out_y, z1))))
    join("gate_cornice", parts)
    # cornice bands along the top of each pylon, following the taper
    top_front = FACE_X - TAPER_X
    bands = []
    for side in (-1, 1):
        y_in, y_out = 1.45, 6.4 - TAPER_Y
        lo_y, hi_y = (-y_out - 0.12, -y_in) if side < 0 else (y_in, y_out + 0.12)
        for z0, z1, dx in ((TOP_Z - 0.55, TOP_Z - 0.45, 0.06), (TOP_Z - 0.45, TOP_Z - 0.2, 0.14),
                           (TOP_Z - 0.2, TOP_Z, 0.24)):
            bands.append(box_mesh("b", coll, Vector((BACK_X, lo_y, z0)), Vector((top_front + 0.03 + dx, hi_y, z1))))
    join("pylon_cornices", bands)
    # dark interior behind the doors; the game's two doors (plain slabs, preview only)
    inner = box_mesh("gate_interior", coll, Vector((DOOR_FRONT_X - 0.9, -DOOR_HALF_W, DOOR_BOTTOM)),
                     Vector((DOOR_FRONT_X - 0.8, DOOR_HALF_W, DOOR_TOP)))
    doors = [box_mesh(name, coll, Vector((DOOR_FRONT_X - 0.76, y0, DOOR_BOTTOM)),
                      Vector((DOOR_FRONT_X - 0.1, y1, DOOR_TOP)))
             for name, y0, y1 in (("doorL_preview", -DOOR_HALF_W, 0.0), ("doorR_preview", 0.0, DOOR_HALF_W))]
    stone = temple_material()
    dark = flat_material("gate_dark", (0.02, 0.015, 0.01))
    wood = flat_material("door_wood", (0.16, 0.09, 0.05))
    for name in ("temple_facade", "gate_frame", "gate_cornice", "pylon_cornices"):
        o = bpy.data.objects[name]
        o.data.materials.clear()
        for p in o.data.polygons:
            p.material_index = 0
        o.data.materials.append(stone)
        if SYMBOL_ON and o is not temple:   # same material: give the symbol nothing to show here
            uvl = o.data.uv_layers.new(name=SYMBOL_UV)
            for d in uvl.data:
                d.uv = (-1.0, -1.0)
    inner.data.materials.append(dark)
    for d in doors:
        d.data.materials.append(wood)
    # UVs on the facade: a non-overlapping map for baking ...
    temple.data.uv_layers.new(name=BAKE_UV)
    bpy.ops.object.select_all(action="DESELECT")
    temple.select_set(True)
    bpy.context.view_layer.objects.active = temple
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")
    if not SYMBOL_ON:
        return
    # ... and the symbol's planar map, only on the gap's back wall (elsewhere
    # outside 0..1, so the clipped image leaves the stone as it is)
    sym = temple.data.uv_layers.new(name=SYMBOL_UV)
    temple.data.uv_layers.active = temple.data.uv_layers[BAKE_UV]
    y0, z0 = SYMBOL_ORIGIN
    u0, v0 = SYMBOL_ORIGIN_UV
    walls = 0
    for p in temple.data.polygons:
        on_wall = p.normal.x > 0.99 and abs(p.center.x - SYMBOL_WALL_X) < 1e-3
        walls += on_wall
        for li in p.loop_indices:
            co = temple.data.vertices[temple.data.loops[li].vertex_index].co
            sym.data[li].uv = ((u0 + (co.y - y0) * SYMBOL_UV_PER_M, v0 + (co.z - z0) * SYMBOL_UV_PER_M)
                               if on_wall else (-1.0, -1.0))
    print(f"SYMBOL wall faces: {walls}")


# --- ground (render-only: help and presentation images, never in main.tscn) ----
GROUND_OBJECTS = ("ground",)
DRESSING = "ground_dressing"          # collection of rocks and shrubs


def ground_mesh():
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=120, y_segments=120, size=60.0)
    for v in bm.verts:
        p = v.co.copy()
        v.co.z = (-3.05 + noise.fractal(p * 0.15, 0.6, 2.0, 4) * 0.25
                  + noise.noise(p * 0.9) * 0.04)            # small lumps
        v.co.x += 20.0
    me = bpy.data.meshes.new("ground")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def ground_material():
    """Dry packed sand: pale dust over a warmer base, wind ripples, darker grit."""
    mat = bpy.data.materials.new("sand_v2")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = node(nt, "ShaderNodeOutputMaterial", (1200, 0))
    bsdf = node(nt, "ShaderNodeBsdfPrincipled", (950, 0))
    bsdf.inputs["Roughness"].default_value = 0.95
    coord = node(nt, "ShaderNodeTexCoord", (-1100, 0))
    big = node(nt, "ShaderNodeTexNoise", (-850, 300))
    big.inputs["Scale"].default_value = 0.12
    big.inputs["Detail"].default_value = 4.0
    L(coord.outputs["Object"], big.inputs["Vector"])
    tone = node(nt, "ShaderNodeValToRGB", (-600, 300))
    tone.color_ramp.elements[0].color = (0.50, 0.37, 0.23, 1)
    tone.color_ramp.elements[1].color = (0.78, 0.65, 0.48, 1)
    tone.color_ramp.elements[0].position = 0.35
    tone.color_ramp.elements[1].position = 0.65
    L(big.outputs["Fac"], tone.inputs["Fac"])
    # fine grit: dark specks
    grit = node(nt, "ShaderNodeTexVoronoi", (-850, 0))
    grit.inputs["Scale"].default_value = 40.0
    L(coord.outputs["Object"], grit.inputs["Vector"])
    gr = node(nt, "ShaderNodeMapRange", (-600, 0))
    gr.inputs["From Min"].default_value = 0.0
    gr.inputs["From Max"].default_value = 0.12
    gr.inputs["To Min"].default_value = 0.6
    L(grit.outputs["Distance"], gr.inputs["Value"])
    mul = node(nt, "ShaderNodeMix", (-300, 200), data_type="RGBA", blend_type="MULTIPLY")
    mul.inputs["Factor"].default_value = 1.0
    L(tone.outputs["Color"], mul.inputs["A"])
    L(gr.outputs["Result"], mul.inputs["B"])
    L(mul.outputs["Result"], bsdf.inputs["Base Color"])
    # wind ripples (across the view, distorted) plus grain, as bump only
    rip = node(nt, "ShaderNodeTexWave", (-850, -300))
    rip.bands_direction = "Y"
    rip.inputs["Scale"].default_value = 0.9
    rip.inputs["Distortion"].default_value = 8.0
    rip.inputs["Detail"].default_value = 3.0
    L(coord.outputs["Object"], rip.inputs["Vector"])
    fine = node(nt, "ShaderNodeTexNoise", (-850, -550))
    fine.inputs["Scale"].default_value = 25.0
    fine.inputs["Detail"].default_value = 6.0
    L(coord.outputs["Object"], fine.inputs["Vector"])
    h = node(nt, "ShaderNodeMath", (-450, -400), operation="MULTIPLY_ADD")
    h.inputs[1].default_value = 0.4
    L(rip.outputs["Fac"], h.inputs[0])
    L(fine.outputs["Fac"], h.inputs[2])
    bmp = node(nt, "ShaderNodeBump", (600, -300))
    bmp.inputs["Strength"].default_value = 0.6
    bmp.inputs["Distance"].default_value = 0.02
    L(h.outputs["Value"], bmp.inputs["Height"])
    L(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    L(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def rock_mesh(seed):
    """A flattened, lumpy, slightly faceted stone (1 m across before scaling)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5)
    off = Vector((seed * 7.3, seed * 3.1, seed * 5.7))
    for v in bm.verts:
        d = 1.0 + noise.noise(v.co * 2.2 + off) * 0.35 + noise.noise(v.co * 6.0 + off) * 0.08
        v.co *= d
        v.co.z *= 0.55
    me = bpy.data.meshes.new(f"rock_{seed}")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def shrub_mesh(seed):
    """Dry desert shrub: thin tapered twigs branching from one point."""
    rng = random.Random(seed)
    bm = bmesh.new()

    def twig(start, direction, length, radius, depth):
        end = start + direction * length
        # a 3-sided tapered prism from start to end
        side = direction.orthogonal().normalized()
        up = direction.cross(side).normalized()
        ring = lambda c, r: [bm.verts.new(c + (side * math.cos(a) + up * math.sin(a)) * r)
                             for a in (0, 2.09, 4.19)]
        a, b = ring(start, radius), ring(end, radius * 0.35)
        for i in range(3):
            bm.faces.new((a[i], a[(i + 1) % 3], b[(i + 1) % 3], b[i]))
        if depth == 0:
            return
        for _ in range(rng.randint(2, 3)):
            d = (direction + Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), rng.uniform(-0.1, 0.4)))).normalized()
            twig(start + direction * length * rng.uniform(0.5, 1.0), d, length * rng.uniform(0.5, 0.7),
                 radius * 0.55, depth - 1)

    for _ in range(rng.randint(9, 13)):
        ang = rng.uniform(0, math.tau)
        d = Vector((math.cos(ang) * 0.7, math.sin(ang) * 0.7, rng.uniform(0.5, 1.0))).normalized()
        twig(Vector((0, 0, 0)), d, rng.uniform(0.25, 0.4), 0.03, 2)
    me = bpy.data.meshes.new(f"shrub_{seed}")
    bm.to_mesh(me)
    bm.free()
    return me


def build_ground(coll):
    ground = link(bpy.data.objects.new("ground", ground_mesh()), coll)
    ground.data.materials.append(ground_material())
    dress = bpy.data.collections.new(DRESSING)
    bpy.context.scene.collection.children.link(dress)
    rock_mat = stone_material("ground_rock", (0.40, 0.29, 0.18), (0.70, 0.56, 0.38), scale=4.0, bump=0.5)
    shrub_mat = flat_material("dry_shrub", (0.33, 0.27, 0.20), 0.95)
    rocks = [rock_mesh(s) for s in range(6)]
    shrubs = [shrub_mesh(s) for s in range(4)]
    for m in rocks:
        m.materials.append(rock_mat)
    for m in shrubs:
        m.materials.append(shrub_mat)
    bpy.context.view_layer.update()
    inv = ground.matrix_world.inverted()
    rng = random.Random(42)

    def free(x, y, margin):
        # not under the stairs or the ledge, not inside the cliff
        if x < DOOR_FRONT_X + 1.2 + margin:
            return False
        if x < STAIRS_BOX[1].x + 0.8 + margin and abs(y) < STAIRS_BOX[1].z + 0.8 + margin:
            return False
        return True

    def drop(x, y):
        hit, loc, nrm, _ = ground.ray_cast(inv @ Vector((x, y, 20.0)), Vector((0, 0, -1)))
        return (ground.matrix_world @ loc, nrm) if hit else (None, None)

    counts = {"rock": 0, "shrub": 0}
    # stones: many small, few large; denser near the cliff foot and the stairs
    for i in range(900):
        x, y = rng.uniform(DOOR_FRONT_X, 48.0), rng.uniform(-28.0, 28.0)
        size = 0.12 + rng.random() ** 3 * 1.1
        if not free(x, y, size) or rng.random() < min(0.85, (x - 9.0) / 30.0):
            continue
        p, n = drop(x, y)
        if p is None:
            continue
        o = link(bpy.data.objects.new(f"rock.{i:03d}", rng.choice(rocks)), dress)
        o.location = p - Vector((0, 0, size * 0.12))
        o.rotation_euler = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, math.tau))
        o.scale = (size * rng.uniform(0.8, 1.3), size * rng.uniform(0.8, 1.3), size)
        counts["rock"] += 1
    for i in range(90):
        x, y = rng.uniform(DOOR_FRONT_X, 45.0), rng.uniform(-26.0, 26.0)
        size = rng.uniform(0.6, 1.4)
        if not free(x, y, 0.6):
            continue
        p, n = drop(x, y)
        if p is None:
            continue
        o = link(bpy.data.objects.new(f"shrub.{i:03d}", rng.choice(shrubs)), dress)
        o.location = p
        o.rotation_euler.z = rng.uniform(0, math.tau)
        o.scale = (size, size, size * rng.uniform(0.7, 1.0))
        counts["shrub"] += 1
    tris = sum(len(p.vertices) - 2 for p in ground.data.polygons)
    print(f"GROUND: {tris} tris, {counts['rock']} rocks, {counts['shrub']} shrubs")


if "--ground-only" in args:
    # Keep everything else in the existing file (the user's edits included).
    bpy.ops.wm.open_mainfile(filepath=OUTPUT)
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for name in GROUND_OBJECTS:
        if name in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    if DRESSING in bpy.data.collections:
        c = bpy.data.collections[DRESSING]
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    build_ground(bpy.data.collections["carved"])
    save_file()
    print("SAVED", OUTPUT)
    render_previews(bpy.context.scene)
    sys.exit(0)


if TEMPLE_ONLY:
    # Keep everything else in the existing file (the user's edits included).
    bpy.ops.wm.open_mainfile(filepath=OUTPUT)
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")    # file saved in Edit mode
    coll = bpy.data.collections["carved"]
    for name in TEMPLE_OBJECTS + ("cornice",):
        if name in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    build_temple(coll)
    for name in TEMPLE_OBJECTS:
        o = bpy.data.objects[name]
        print(f"MESH {name}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} tris")
    save_file()
    print("SAVED", OUTPUT)
    render_previews(bpy.context.scene)
    sys.exit(0)


if CLIFF_ONLY:
    # Keep everything else in the existing file (the user's edits included).
    bpy.ops.wm.open_mainfile(filepath=OUTPUT)
    cliff = bpy.data.objects["cliff"]
    old = cliff.data
    cliff.data = cliff_mesh()
    rock = cliff_material()
    cliff.data.materials.append(rock)
    if "ledge" in bpy.data.objects:
        bpy.data.objects["ledge"].data.materials.clear()
        bpy.data.objects["ledge"].data.materials.append(rock)
    bpy.data.meshes.remove(old)
    print(f"MESH cliff: {sum(len(p.vertices) - 2 for p in cliff.data.polygons)} tris")
    save_file()
    print("SAVED", OUTPUT)
    render_previews(bpy.context.scene)
    sys.exit(0)


# --- scene ----------------------------------------------------------------------
scene = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll_ref = bpy.data.collections.new("reference_game")      # appended, unchanged
coll_new = bpy.data.collections.new("carved")              # the new scenery
scene.collection.children.link(coll_ref)
scene.collection.children.link(coll_new)

# 1. References from Nimortal.blend: stairs, one vessel, the low-poly Guardian
with bpy.data.libraries.load(SOURCE, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in ("stairs", "vase", "nimGuardian", "helmet", "neckdress")]
by_name = {o.name: o for o in dst.objects if o}
for o in by_name.values():
    coll_ref.objects.link(o)
    o.hide_render = False      # hidden in Nimortal.blend
    o.hide_viewport = False
stairs = by_name["stairs"]
fit_to_box([stairs], g2b(STAIRS_BOX[0].x, STAIRS_BOX[0].y, STAIRS_BOX[1].z),
           g2b(STAIRS_BOX[1].x, STAIRS_BOX[1].y, STAIRS_BOX[0].z))
# stairs texture lives in the app
# Preview-only materials: the game keeps its own textures on these objects.
marble = flat_material("preview_marble", (0.82, 0.80, 0.76), 0.5)
for o in [stairs] + [by_name[n] for n in ("nimGuardian", "helmet", "neckdress")]:
    o.data.materials.clear()
    o.data.materials.append(marble)
guardian = [by_name[n] for n in ("nimGuardian", "helmet", "neckdress")]
fit_to_box(guardian, g2b(GUARDIAN_BOX[0].x, GUARDIAN_BOX[0].y, GUARDIAN_BOX[1].z),
           g2b(GUARDIAN_BOX[1].x, GUARDIAN_BOX[1].y, GUARDIAN_BOX[0].z))
for o in guardian:
    o.rotation_euler.z += 0.0
vase_src = by_name["vase"]
vase_src.scale = (0.9, 0.9, 0.9)
bpy.context.view_layer.update()
lo, hi = world_bbox([vase_src])
for r, row in enumerate(VASE_ROWS):
    for i, (x, y, z) in enumerate(row):
        v = vase_src.copy()
        coll_ref.objects.link(v)
        p = g2b(x, y, z)
        v.location = v.location + (p - Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))) + Vector((0, 0, -VASE_BELOW_ORIGIN))
        v.rotation_euler.z = random.Random(r * 10 + i).uniform(0, math.tau)
bpy.data.objects.remove(vase_src, do_unlink=True)

# 2. Cliff
cliff = link(bpy.data.objects.new("cliff", cliff_mesh()), coll_new)

# 3. Temple facade, carved
build_temple(coll_new)
# rock ledge under the facade and ground
ledge = box_mesh("ledge", coll_new, Vector((BACK_X, -9.5, -3.2)), Vector((DOOR_FRONT_X + 0.9, 9.5, PLATFORM_Y - 0.05)))
build_ground(coll_new)

# 4. Materials
cliffstone = cliff_material()
for o, m in ((ledge, cliffstone), (cliff, cliffstone)):
    o.data.materials.append(m)

# 5. Light: warm low sun from the left-front, warm sky
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
coll_new.objects.link(sun)
sun.data.energy = 4.5
sun.data.color = (1.0, 0.86, 0.66)
sun.data.angle = math.radians(1.5)
sun.rotation_euler = (math.radians(58), 0.0, math.radians(125))   # from +X/-Y, ≈ 32° high
world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.75, 0.62, 0.48, 1.0)
bg.inputs["Strength"].default_value = 0.35

# 6. Cameras: the game's start camera and a wide promotional view
cam_game = bpy.data.objects.new("CameraGame", bpy.data.cameras.new("CameraGame"))
coll_new.objects.link(cam_game)
cam_game.location = g2b(71.0, 14.0, 0.0)
cam_game.rotation_euler = (math.radians(80), 0.0, math.radians(90))
cam_game.data.sensor_fit = "VERTICAL"
cam_game.data.angle = math.radians(12.0)
cam_wide = bpy.data.objects.new("CameraWide", bpy.data.cameras.new("CameraWide"))
coll_new.objects.link(cam_wide)
cam_wide.location = Vector((62.0, -22.0, 6.0))
look = Vector((5.0, 0.0, 8.0)) - cam_wide.location
cam_wide.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
cam_wide.data.sensor_fit = "VERTICAL"
cam_wide.data.angle = math.radians(24.0)

# 7. Render settings and save
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "CUDA"          # CUDA only: fastest here (2026-12-19); CPU+GPU stalls
    scene.cycles.device = "GPU"
except Exception as e:  # CPU fallback
    print("GPU not used:", e)
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
for o in coll_new.objects:
    if o.type == "MESH":
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        print(f"MESH {o.name}: {tris} tris")
save_file()
print("SAVED", OUTPUT)

render_previews(scene)
