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
--cliff-only opens the existing NimortalCarved.blend and replaces only the cliff
mesh and the cliff material (also used by the ledge), keeping every other change made by hand in that file.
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
RENDER_DIR = next((a for a in args if not a.startswith("--")), None)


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
    tone.color_ramp.elements[0].color = (0.36, 0.24, 0.13, 1)
    tone.color_ramp.elements[1].color = (0.74, 0.58, 0.38, 1)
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
    L(hsum.outputs["Value"], bmp.inputs["Height"])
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


def render_previews(scene):
    if not RENDER_DIR:
        return
    os.makedirs(RENDER_DIR, exist_ok=True)
    for cam, (w, h), fname in (("CameraGame", (1560, 720), "poc_game.png"), ("CameraWide", (1600, 900), "poc_wide.png")):
        scene.camera = bpy.data.objects[cam]
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.resolution_percentage = 100
        scene.render.filepath = os.path.join(RENDER_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", scene.render.filepath)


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
    bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)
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

# 3. Temple facade, carved: one block of the same stone, then cuts
FACE_X = DOOR_FRONT_X + 0.45          # front of the pylons at their base
BACK_X = FRONT_X - 1.2
TOP_Z = 9.6
temple = box_mesh("temple_facade", coll_new, Vector((BACK_X, -6.4, PLATFORM_Y - 0.06)),
                  Vector((FACE_X, 6.4, TOP_Z)), taper_top=(0.55, 0.45))
# central gate block: cut the pylons apart above the gate block, leaving a lower centre
gap = box_mesh("gap", coll_new, Vector((FACE_X - 1.4, -1.45, 6.82)), Vector((FACE_X + 1, 1.45, TOP_Z + 1)))
boolean(temple, gap)
# door opening (the game's doors sit in it)
door = box_mesh("door_cut", coll_new, Vector((DOOR_FRONT_X - 0.8, -DOOR_HALF_W, DOOR_BOTTOM)),
                Vector((FACE_X + 1, DOOR_HALF_W, DOOR_TOP)))
boolean(temple, door)
# door frame recess (a shallow, wider surround)
frame = box_mesh("frame_cut", coll_new, Vector((FACE_X - 0.12, -1.0, DOOR_BOTTOM)),
                 Vector((FACE_X + 1, 1.0, DOOR_TOP + 0.45)))
boolean(temple, frame)
# vertical channels (flag-pole niches) on each pylon
for y0 in (-4.2, -2.6, 2.6, 4.2):
    ch = box_mesh("channel", coll_new, Vector((FACE_X - 0.85, y0 - 0.18, PLATFORM_Y + 0.2)),
                  Vector((FACE_X + 1, y0 + 0.18, 6.4)))
    boolean(temple, ch)
# small square holes
rng = random.Random(16)
for side in (-1, 1):
    for _ in range(9):
        y = side * rng.uniform(1.9, 5.6)
        z = rng.uniform(4.0, 8.9)
        hole = box_mesh("hole", coll_new, Vector((FACE_X - 1.2, y - 0.09, z - 0.09)),
                        Vector((FACE_X + 1, y + 0.09, z + 0.09)))
        boolean(temple, hole)
# cornice over the gate (the Guardian's lintel)
cornice = box_mesh("cornice", coll_new, Vector((FACE_X - 1.2, -1.75, 6.52)), Vector((FACE_X + 0.25, 1.75, 6.82)))
# dark interior behind the doors
inner = box_mesh("gate_interior", coll_new, Vector((DOOR_FRONT_X - 0.9, -DOOR_HALF_W, DOOR_BOTTOM)),
                 Vector((DOOR_FRONT_X - 0.8, DOOR_HALF_W, DOOR_TOP)))
# the game's two doors (as plain slabs, for the preview)
for name, y0, y1 in (("doorL_preview", -DOOR_HALF_W, 0.0), ("doorR_preview", 0.0, DOOR_HALF_W)):
    box_mesh(name, coll_new, Vector((DOOR_FRONT_X - 0.76, y0, DOOR_BOTTOM)),
             Vector((DOOR_FRONT_X - 0.1, y1, DOOR_TOP)))
# rock ledge under the facade and ground
ledge = box_mesh("ledge", coll_new, Vector((BACK_X, -9.5, -3.2)), Vector((DOOR_FRONT_X + 0.9, 9.5, PLATFORM_Y - 0.05)))
bpy.ops.object.select_all(action="DESELECT")
ground = bpy.data.objects.new("ground", bpy.data.meshes.new("ground"))
coll_new.objects.link(ground)
gbm = bmesh.new()
bmesh.ops.create_grid(gbm, x_segments=60, y_segments=60, size=60.0)
for v in gbm.verts:
    v.co.z = -3.05 + noise.fractal(v.co * 0.15, 0.6, 2.0, 4) * 0.25
    v.co.x += 20.0
gbm.to_mesh(ground.data)
gbm.free()

# 4. Materials
sandstone = stone_material("sandstone_temple", (0.42, 0.29, 0.16), (0.80, 0.64, 0.43), scale=0.8, bump=0.25, crack_dark=0.88)
cliffstone = cliff_material()
sand = stone_material("sand", (0.55, 0.42, 0.27), (0.80, 0.66, 0.46), scale=6.0, bump=0.2)
dark = flat_material("gate_dark", (0.02, 0.015, 0.01))
wood = flat_material("door_wood", (0.16, 0.09, 0.05))
for o in (temple,):
    o.data.materials.clear()
    for p in o.data.polygons:
        p.material_index = 0
for o, m in ((temple, sandstone), (cornice, sandstone), (ledge, cliffstone), (cliff, cliffstone),
             (ground, sand), (inner, dark)):
    o.data.materials.append(m)
for n in ("doorL_preview", "doorR_preview"):
    bpy.data.objects[n].data.materials.append(wood)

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
        d.use = True
    scene.cycles.device = "GPU"
except Exception as e:  # CPU fallback
    print("GPU not used:", e)
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
for o in coll_new.objects:
    if o.type == "MESH":
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        print(f"MESH {o.name}: {tris} tris")
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)
print("SAVED", OUTPUT)

render_previews(scene)
