"""Task 22: replace the 18 random square holes of the temple facade with fixed ones.

Edits Blender/NimortalCarved_copy.blend IN PLACE (no rebuild), so the user's
hand-made UV maps on temple_facade (UVMap_templeInscriptions, UVMap_templeWalls)
are kept:

1. Close the old holes (the 18 cut by build_carved_poc.py, random seed 16):
   their inside faces are deleted and the opening on the stone is filled; the
   filled faces take every UV map from the stone around them (affine fit).
2. Cut one hole behind each marker square (collection "squares", user's red
   planes), same depth as before, with the Boolean modifier (keeps the UVs of
   the faces it cuts). The new inside faces get a black spot of the user's
   images (no mark) and the symbol map's "outside" value.
3. Delete the marker squares; re-make the old bake map "UVMap" (the bake makes
   its own map anyway).

Run (repository root, Blender closed):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b Blender/NimortalCarved_copy.blend \
      --python Blender/tools/facade_holes.py -- [--save] [render_folder]
Without --save the file is not written (dry run). With a render folder, the
game camera view and a close-up are rendered before and after the edit (do not
combine with --save: the render settings would be saved). --debug prints the UV
fit of each filled face.

One-shot tool: applied on 2026-12-24 (Task 22) to NimortalCarved_copy.blend,
which then replaced Blender/NimortalCarved.blend (the earlier master is in Git
history). On the edited file it stops at once (the marker squares are gone).
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in args
DEBUG = "--debug" in args
RENDER_DIR = next((a for a in args if not a.startswith("--")), None)

# geometry of build_carved_poc.py (temple pass)
DOOR_FRONT_X = 7.09
FACE_X = DOOR_FRONT_X + 0.45            # front of the pylons at their base
BASE_Z, TOP_Z = 2.95 - 0.06, 9.6
TAPER_X = 0.55
OLD_HALF = 0.09                         # old holes: 0.18 m square
HOLE_BACK_X = FACE_X - 1.2              # hole depth, as before
USER_MAPS = ("UVMap_templeInscriptions", "UVMap_templeWalls")
SYMBOL_MAP = "UVMap_templeSymbol"
BLACK_UV = (0.005, 0.005)               # a black corner of both user images
EPS = 1e-3


def front_x(z):
    """x of the tapered front face of the pylons at height z."""
    return FACE_X - TAPER_X * (z - BASE_Z) / (TOP_Z - BASE_Z)


def old_holes():
    rng = random.Random(16)             # same sequence as build_carved_poc.py
    out = []
    for side in (-1, 1):
        for _ in range(9):
            y = side * rng.uniform(1.9, 5.6)
            z = rng.uniform(4.0, 8.9)
            out.append((y, z))
    return out


def non_manifold(bm):
    return sum(1 for e in bm.edges if not e.is_manifold)


def render(tag):
    if not RENDER_DIR:
        return
    os.makedirs(RENDER_DIR, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "CUDA"
    sc.cycles.device = "GPU"
    sc.cycles.samples = 48
    sc.render.resolution_x, sc.render.resolution_y = 1560, 720
    sc.render.resolution_percentage = 100
    cam_game = bpy.data.objects["CameraGame"]
    close = bpy.data.objects.get("CameraClose_task22")
    if close is None:
        cd = bpy.data.cameras.new("CameraClose_task22")
        close = bpy.data.objects.new("CameraClose_task22", cd)
        sc.collection.objects.link(close)
        close.location = Vector((22.0, 0.0, 6.6))
        close.rotation_euler = (math.radians(90), 0, math.radians(90))
        cd.angle = math.radians(44)
    for cam, name in ((cam_game, "game"), (close, "close")):
        sc.camera = cam
        sc.render.filepath = os.path.join(RENDER_DIR, f"{tag}_{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDER", sc.render.filepath)


def fit_uvs(bm, new_faces, layers):
    """Give each filled face the UVs of the coplanar stone around it."""
    worst = 0.0
    for f in new_faces:
        nbr = set()
        for e in f.edges:
            for g in e.link_faces:
                if g is not f and g not in new_faces and abs(g.normal.dot(f.normal)) > 0.999:
                    nbr.add(g)
        if not nbr:
            raise RuntimeError(f"filled face at {f.calc_center_median()} has no coplanar neighbour")
        for lay in layers:
            # each neighbour face's own affine map; the island the hole sits in is
            # the one most neighbours agree with (a seam may run past the hole)
            fits = []
            for g in nbr:
                X = np.array([[l.vert.co.x, l.vert.co.y, l.vert.co.z, 1.0] for l in g.loops])
                uv = np.array([[l[lay].uv.x, l[lay].uv.y] for l in g.loops])
                coef, *_ = np.linalg.lstsq(X, uv, rcond=None)
                fits.append((float(np.abs(X @ coef - uv).max()), g.calc_area(), coef, g))
            def agree(c):
                return sum(1 for _, _, c2, g in fits
                           if all(np.abs(np.array([l.vert.co.x, l.vert.co.y, l.vert.co.z, 1.0]) @ c
                                         - np.array(l[lay].uv)).max() < 1e-4 for l in g.loops))
            best = max(fits, key=lambda t: (agree(t[2]), t[1]))
            if DEBUG:
                print(f"    {lay.name[:24]:24} face {tuple(round(k, 2) for k in f.calc_center_median())}: "
                      f"{len(fits)} neighbours, own-fit errors {[round(t[0], 5) for t in fits]}, "
                      f"best agrees with {agree(best[2])}")
            worst = max(worst, best[0])
            for l in f.loops:
                p = l.vert.co
                l[lay].uv = tuple(np.array([p.x, p.y, p.z, 1.0]) @ best[2])
    return worst


scene = bpy.context.scene
facade = bpy.data.objects["temple_facade"]
assert facade.matrix_world == facade.matrix_world.Identity(4), "facade must have an identity transform"
squares = [o for o in bpy.data.objects if o.users_collection and o.users_collection[0].name == "squares"]
assert len(squares) == 4, f"expected 4 marker squares, found {len(squares)}"

render("before")

# --- 1. close the old holes -------------------------------------------------------
bm = bmesh.new()
bm.from_mesh(facade.data)
nm_before = non_manifold(bm)
print("facade before: verts", len(bm.verts), "faces", len(bm.faces), "non-manifold edges", nm_before)
holes = old_holes()


def in_old_hole(co):
    return co.x >= HOLE_BACK_X - EPS and co.x <= front_x(co.z) + EPS and any(
        abs(co.y - y) <= OLD_HALF + EPS and abs(co.z - z) <= OLD_HALF + EPS for y, z in holes)


def on_hole_wall(f):
    """True if the face lies on one side of an old hole's cut box (wall or bottom)."""
    for y, z in holes:
        if not all(abs(v.co.y - y) <= OLD_HALF + EPS and abs(v.co.z - z) <= OLD_HALF + EPS
                   and v.co.x >= HOLE_BACK_X - EPS for v in f.verts):
            continue
        for k, val in ((0, HOLE_BACK_X), (1, y - OLD_HALF), (1, y + OLD_HALF),
                       (2, z - OLD_HALF), (2, z + OLD_HALF)):
            if all(abs(v.co[k] - val) <= EPS for v in f.verts):
                return True
    return False


# the stone surfaces an old hole can open onto: (test, outward normal)
CHANNEL_YS, CHANNEL_HALF = (-4.2, -2.6, 2.6, 4.2), 0.18
CHANNEL_BACK_X, CHANNEL_TOP_Z = FACE_X - 0.85, 6.4
FRONT_N = Vector((1.0, 0.0, TAPER_X / (TOP_Z - BASE_Z))).normalized()
PLANES = [("front", lambda co: abs(co.x - front_x(co.z)) <= EPS, FRONT_N)]
for yc in CHANNEL_YS:
    def in_channel(co, yc=yc):
        return (abs(co.y - yc) <= CHANNEL_HALF + EPS and co.z <= CHANNEL_TOP_Z + EPS
                and CHANNEL_BACK_X - EPS <= co.x <= front_x(co.z) + EPS)
    PLANES += [
        (f"channel {yc} back", lambda co, f=in_channel: f(co) and abs(co.x - CHANNEL_BACK_X) <= EPS, Vector((1, 0, 0))),
        (f"channel {yc} side-", lambda co, f=in_channel, yc=yc: f(co) and abs(co.y - (yc - CHANNEL_HALF)) <= EPS, Vector((0, 1, 0))),
        (f"channel {yc} side+", lambda co, f=in_channel, yc=yc: f(co) and abs(co.y - (yc + CHANNEL_HALF)) <= EPS, Vector((0, -1, 0))),
        (f"channel {yc} top", lambda co, f=in_channel: f(co) and abs(co.z - CHANNEL_TOP_Z) <= EPS, Vector((0, 0, -1))),
    ]


def boundary_loops(bm):
    """Closed loops of boundary edges, each as an ordered list of verts."""
    left = {e for e in bm.edges if e.is_boundary}
    loops = []
    while left:
        e = left.pop()
        start, cur = e.verts
        loop = [start]
        while cur is not start:
            loop.append(cur)
            nxt = [g for g in cur.link_edges if g in left]
            if len(nxt) != 1:
                raise RuntimeError(f"open boundary at {tuple(cur.co)}")
            left.discard(nxt[0])
            cur = nxt[0].other_vert(cur)
        loops.append(loop)
    return loops


inside = [f for f in bm.faces if on_hole_wall(f)]
print("old holes:", len(holes), "inside faces deleted:", len(inside))
bmesh.ops.delete(bm, geom=inside, context="FACES_ONLY")
# edges and verts left with no face (the holes' inner corners) go too
bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
filled = set()
for loop in boundary_loops(bm):
    used = []
    for name, test, n_out in PLANES:
        on = [test(v.co) for v in loop]
        if sum(on) < 3:
            continue
        if all(on):
            verts = loop
        else:                       # the run of loop verts on this plane, in order
            k = on.index(False)
            rot = loop[k:] + loop[:k]
            verts = [v for v, o in zip(rot, on[k:] + on[:k]) if o]
        f = bm.faces.new(verts)
        f.normal_update()
        if f.normal.dot(n_out) < 0:
            f.normal_flip()
        filled.add(f)
        used.append(name)
    print(f"  loop of {len(loop)} verts at y {loop[0].co.y:.2f} z {loop[0].co.z:.2f}: {', '.join(used)}")
leftover = sum(1 for e in bm.edges if e.is_boundary)
if leftover:
    raise RuntimeError(f"{leftover} boundary edges left after filling")
print("filled faces:", len(filled))
layers = [bm.loops.layers.uv[n] for n in bm.loops.layers.uv.keys()]
worst = fit_uvs(bm, filled, layers)
print("UV fit of the filled faces, worst residual:", round(worst, 6))
# merge the filled faces into the stone around where it is the same plane
before = len(bm.faces)
bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.1), use_dissolve_boundaries=False,
                         verts=[], edges=list({e for f in filled for e in f.edges}),
                         delimit={"UV", "MATERIAL", "NORMAL"})
print("faces after merging:", len(bm.faces), "(was", before, ")")
nm_after = non_manifold(bm)
print("non-manifold edges after closing:", nm_after)
bm.to_mesh(facade.data)
bm.free()
facade.data.update()

# --- 2. new holes behind the marker squares ---------------------------------------
cut_boxes = []
for sq in squares:
    vs = [sq.matrix_world @ v.co for v in sq.data.vertices]
    y0, y1 = min(v.y for v in vs), max(v.y for v in vs)
    z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
    cut_boxes.append((y0, y1, z0, z1))
    cbm = bmesh.new()
    bmesh.ops.create_cube(cbm, size=1.0)
    lo, hi = Vector((HOLE_BACK_X, y0, z0)), Vector((FACE_X + 1.0, y1, z1))
    for v in cbm.verts:
        v.co = Vector(lo[k] + (v.co[k] + 0.5) * (hi[k] - lo[k]) for k in range(3))
    me = bpy.data.meshes.new("hole_cut")
    cbm.to_mesh(me)
    cbm.free()
    cutter = bpy.data.objects.new("hole_cut", me)
    scene.collection.objects.link(cutter)
    mod = facade.modifiers.new("hole", "BOOLEAN")
    mod.object = cutter
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    bpy.context.view_layer.objects.active = facade
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    print(f"hole cut: y {y0:.3f}..{y1:.3f}  z {z0:.3f}..{z1:.3f}  size {y1 - y0:.3f} x {z1 - z0:.3f}")

bm = bmesh.new()
bm.from_mesh(facade.data)
user = [bm.loops.layers.uv[n] for n in USER_MAPS]
sym = bm.loops.layers.uv.get(SYMBOL_MAP)
walls = 0
for f in bm.faces:
    c = f.calc_center_median()
    if c.x < front_x(c.z) - EPS and any(y0 - EPS <= c.y <= y1 + EPS and z0 - EPS <= c.z <= z1 + EPS
                                        for y0, y1, z0, z1 in cut_boxes):
        walls += 1
        for l in f.loops:
            for lay in user:
                l[lay].uv = BLACK_UV
            if sym is not None:
                l[sym].uv = (-1.0, -1.0)
print("new hole inside faces:", walls)
print("facade after: verts", len(bm.verts), "faces", len(bm.faces), "non-manifold edges", non_manifold(bm))
bm.to_mesh(facade.data)
bm.free()

# the Boolean adds an empty material slot for the cutter: one stone material only
for p in facade.data.polygons:
    p.material_index = 0
while len(facade.data.materials) > 1 and facade.data.materials[-1] is None:
    facade.data.materials.pop()

# --- 3. marker squares out, old bake map re-made ----------------------------------
coll = bpy.data.collections.get("squares")
for sq in squares:
    bpy.data.objects.remove(sq, do_unlink=True)
if coll is not None and not coll.objects:
    bpy.data.collections.remove(coll)
facade.data.uv_layers.active = facade.data.uv_layers["UVMap"]
bpy.ops.object.select_all(action="DESELECT")
facade.select_set(True)
bpy.context.view_layer.objects.active = facade
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
bpy.ops.object.mode_set(mode="OBJECT")

render("after")
close = bpy.data.objects.get("CameraClose_task22")
if close is not None:                   # render helper only, never saved
    bpy.data.objects.remove(close, do_unlink=True)
scene.camera = bpy.data.objects["Camera"]

if SAVE:
    bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
else:
    print("DRY RUN: file not saved")
