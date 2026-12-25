"""Task 24: dress one statue of the final scene.

blender -b Blender/finalScene_reference_01.blend --python Blender/tools/build_statue_robes.py -- <pose> <out.blend> <render folder> [cloth.blend]

cloth.blend keeps the settled skirts (they do not depend on the arms): made if missing,
reused if present; one file per body. Delete it after changing the skirts or the legs.

The source file is only read. Two pleated tubes (skirt, over-skirt) are settled with
the cloth simulation; the upper part (sash or bodice) is cut from the torso and folded
by displacement. The statue faces -Y; its left side is +X.
"""
import bpy, bmesh, os, sys, time
import numpy as np
from mathutils.bvhtree import BVHTree
from math import radians, pi
from mathutils import Vector, noise

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from statue_poses import WHO, pose

ARGS = sys.argv[sys.argv.index('--') + 1:]
NAME, OUT, RENDERS = ARGS[:3]
CACHE = ARGS[3] if len(ARGS) > 3 else None
T0 = time.time()
sc = bpy.context.scene
W = WHO[NAME]
MALE = NAME.startswith('male')
BODY, CX = bpy.data.objects[W['body']], W['cx']
EXTRAS = [bpy.data.objects[n] for n in W['extras']]
NECK = bpy.data.objects[W['collar'][0]]
# belt and hem heights; top of the cloth; height where it starts to follow the skin only;
# point the folds fan out from (beside the neck); height and slope of the over-skirt hem
if MALE:
    BELT_Z, HEM_Z, TOP_Z, SPAN_Z, FAN, HEM2 = 1.13, .045, 1.63, 1.45, (.17, 1.68), (.50, .20, 35)
else:
    BELT_Z, HEM_Z, TOP_Z, SPAN_Z, FAN, HEM2 = 1.02, .040, 1.45, 1.27, (.13, 1.50), (.46, -.17, -35)
ARM_GROUPS = ('upper_arm', 'forearm', 'hand', 'palm', 'thumb', 'f_index', 'f_middle', 'f_ring', 'f_pinky')


def log(*a):
    print(f'[robe {time.time() - T0:5.1f}s]', *a, flush=True)


# ---------------------------------------------------------------- body copy
def frozen_body():
    for m in BODY.modifiers:
        if m.type == 'MULTIRES':
            m.levels = m.render_levels = 1
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(BODY.evaluated_get(dg), depsgraph=dg)
    me.transform(BODY.matrix_world)
    o = bpy.data.objects.new('statue_body', me)
    sc.collection.objects.link(o)
    idx = {g.index for g in BODY.vertex_groups if any(a in g.name for a in ARM_GROUPS)}
    arm = np.array([sum(g.weight for g in v.groups if g.group in idx) for v in me.vertices])
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
    return o, co.reshape(-1, 3), arm


def hull_radius(co, centre, z0, z1, th):
    """Radius of the convex outline of the points in a height slice, per angle."""
    p = co[(co[:, 2] > z0) & (co[:, 2] < z1)][:, :2] - centre
    phi = np.linspace(0, 2 * pi, 181)[:-1]
    h = (p @ np.array([np.cos(phi), np.sin(phi)])).max(0)
    c = np.cos(phi[None] - th[:, None])
    return np.where(c > .05, h[None] / np.maximum(c, .05), 9).min(1)


# ---------------------------------------------------------------- tubes
def tube(name, co, centre, nu, nv, gap, hem, pleats, amp, flare, seed, swirl=0.0, top=BELT_Z):
    th = np.linspace(0, 2 * pi, nu, endpoint=False)
    zs = np.linspace(top, HEM_Z, 60)
    prof, run = [], None
    for z in zs:                                   # never narrower than what is above it
        r = hull_radius(co, centre, z - .03, z + .03, th)
        run = r if run is None else np.maximum(run * .998, r)
        prof.append(run)
    prof = np.array(prof)
    rng = np.random.default_rng(seed)
    warp = sum(rng.uniform(.6, 1.2) / k * np.sin(k * th + rng.uniform(0, 6.28)) for k in (2, 3, 5))
    hem_z = hem(th)
    verts = []
    for j in range(nv):
        v = j / (nv - 1)
        z = top + (hem_z - top) * v
        depth = (top - z) / (top - HEM_Z)
        base = np.array([np.interp(-zi, -zs, prof[:, i]) for i, zi in enumerate(z)])
        ph = pleats * (th + warp / 3) + swirl * depth
        f = np.sin(ph) + .35 * np.sin(2 * ph + 1 + 2 * depth)
        f = np.sign(f) * np.abs(f) ** .8
        a = amp * (.06 + .94 * depth ** .6) * (1 + .4 * np.sin(3 * th + seed))
        r = base + gap + flare * depth + a * (f + 1)
        verts.append(np.stack([centre[0] + r * np.cos(th), centre[1] + r * np.sin(th), z], 1))
    verts = np.concatenate(verts)
    faces = [(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu, j * nu + (i + 1) % nu)
             for j in range(nv - 1) for i in range(nu)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts.tolist(), [], faces)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    g = o.vertex_groups.new(name='pin')
    for j in range(4):
        g.add(list(range(j * nu, (j + 1) * nu)), [1, 1, .7, .3][j], 'REPLACE')
    return o


def collider(o, thick=.006):
    m = o.modifiers.new('col', 'COLLISION')
    o.collision.thickness_outer = thick
    o.collision.cloth_friction = 15


def settle(o, frames):
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings
    s.quality = 5; s.mass = .3; s.air_damping = 3
    s.tension_stiffness = s.compression_stiffness = 25; s.shear_stiffness = 8
    s.bending_stiffness = .6
    s.vertex_group_mass = 'pin'
    m.collision_settings.collision_quality = 3
    m.collision_settings.distance_min = .005
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    o.modifiers.clear(); o.data = me
    sc.frame_set(1)
    log('settled', o.name, len(me.vertices), 'verts')


def finish(o, thick, smooth=0):
    if smooth:
        m = o.modifiers.new('smooth', 'SMOOTH'); m.factor = .5; m.iterations = smooth
    if o.name == 'robe_skirt':
        o.modifiers.new('sub', 'SUBSURF').render_levels = 1
    m = o.modifiers.new('solid', 'SOLIDIFY'); m.thickness = thick; m.offset = 1
    for p in o.data.polygons:
        p.use_smooth = True


# ---------------------------------------------------------------- sash and belt
def trim(verts, tris, field):
    """Keep the part of a triangle mesh where field > 0, cut exactly along field = 0."""
    out, cuts, V, F = [], {}, [Vector(v) for v in verts], list(map(float, field))
    def cut(a, b):
        k = (min(a, b), max(a, b))
        if k not in cuts:
            s = F[a] / (F[a] - F[b]); cuts[k] = len(V); V.append(V[a].lerp(V[b], s)); F.append(0.0)
        return cuts[k]
    for tri in tris:
        poly = []
        for a, b in zip(tri, (*tri[1:], tri[0])):
            if F[a] > 0: poly.append(a)
            if (F[a] > 0) != (F[b] > 0): poly.append(cut(a, b))
        out += [(poly[0], poly[i], poly[i + 1]) for i in range(1, len(poly) - 1)]
    used = sorted({i for f in out for i in f}); new = {o: n for n, o in enumerate(used)}
    return [V[i] for i in used], [tuple(new[i] for i in f) for f in out], used


def sash(body, arm, torso, centre):
    # an oversized piece is folded first and trimmed last, so that its edges stay clean
    me = body.data.copy(); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    wl = bm.verts.layers.float.new('arm')
    for v in bm.verts: v[wl] = arm[v.index]
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if arm[v.index] > .97 or not BELT_Z - .06 < v.co.z < TOP_Z], context='VERTS')
    cx = CX
    # upper edge: from the left side of the neck down to the right ribs
    a, b = Vector((cx + .085, 0, 1.56)), Vector((cx - .19, 0, 1.20))
    d = (b - a).normalized(); n = Vector((-d.z, 0, d.x))
    if n.x < 0: n = -n
    if MALE: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=a - n * .05, plane_no=-n, clear_outer=True)
    # the neckpiece lies on top: the cloth ends inside the thickness of its wall
    wall = BVHTree.FromPolygons([NECK.matrix_world @ v.co for v in NECK.data.vertices], [p.vertices[:] for p in NECK.data.polygons])
    axis = Vector((NECK.location.x, NECK.location.y - .01, 0))
    def outside(co):                               # distance from the middle of the wall
        o = Vector((axis.x, axis.y, co.z)); d = co - o; r = d.length; d.normalize()
        near = wall.ray_cast(o, d, .4); far = wall.ray_cast(o + d * .4, -d, .4)
        return .03 if near[0] is None or far[0] is None else r - (near[3] + .4 - far[3]) / 2
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if outside(v.co) < -.025], context='VERTS')
    # keep the piece connected to the belly
    seed = min(bm.verts, key=lambda v: (v.co - Vector((cx, -.15, BELT_Z + .02))).length)
    seen, st = {seed}, [seed]
    while st:
        for e in st.pop().link_edges:
            for w in e.verts:
                if w not in seen: seen.add(w); st.append(w)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in seen], context='VERTS')
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    for _ in range(60):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    skin = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices[:] for p in body.data.polygons])
    for v in bm.verts:                             # cloth never under the skin
        hit, nrm, _, _ = skin.find_nearest(v.co)
        d = (v.co - hit).dot(nrm)
        if d < .004: v.co += nrm * (.004 - d)
    for _ in range(4):
        bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    if not MALE:                                   # bodice: hangs from the bust, gathered at the belt
        th = np.linspace(-pi, pi, 121); zs = np.arange(SPAN_Z, BELT_Z - .07, -.01); prof, run = [], None
        for z in zs:
            h = hull_radius(torso, centre, z - .02, z + .02, th)
            run = h if run is None else np.maximum(h, run)
            k = min(1, max(0, (z - BELT_Z) / .09)); k = k * k * (3 - 2 * k)
            prof.append(h + (run - h) * .85 * k)
        prof = np.array(prof)
        for v in bm.verts:
            if v.co.z < SPAN_Z:
                q = np.array(v.co[:2]) - centre
                j = min(len(zs) - 1, int(round((SPAN_Z - v.co.z) / .01)))
                k = np.interp(np.arctan2(q[1], q[0]), th, prof[j]) / np.hypot(*q)
                w = min(1, (SPAN_Z - v.co.z) / .06)
                if k > 1: v.co.x, v.co.y = centre + q * (1 + (k - 1) * w)
        for _ in range(30):
            bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for v in (bm.verts if MALE else ()):           # cloth spans the hollows of belly and back
        w = min(1, max(0, (SPAN_Z - v.co.z) / .15)) * .85
        if w:
            q = np.array(v.co[:2]) - centre
            k = hull_radius(torso, centre, v.co.z - .02, v.co.z + .02, np.array([np.arctan2(q[1], q[0])]))[0] / np.hypot(*q)
            if k > 1: v.co.x, v.co.y = centre + q * (1 + (k - 1) * w)
    for _ in range(6):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    for _ in range(4):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts:
        mirror = -1 if not MALE and v.co.x < cx else 1   # bodice: one fan from each shoulder
        q = Vector(((v.co.x - cx) * mirror - FAN[0], 0, v.co.z - FAN[1]))
        ang = np.arctan2(q.x, -q.z); dist = q.length
        ph = ang * 40 + 3 * noise.noise(v.co * 5) + (0 if v.co.y < 0 else 2)
        f = (.5 - .5 * np.cos(ph)) ** .8
        v.co += v.normal * (.012 + .016 * f * min(1, .1 + dist * 2.5))
    for _ in range(3):
        bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for _ in range(25):                            # smooth weights give a smooth armhole
        new = [(v, (v[wl] + sum(e.other_vert(v)[wl] for e in v.link_edges) / len(v.link_edges)) / 2) for v in bm.verts if v.link_edges]
        for v, w in new: v[wl] = w
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update()
    V, F = [v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]
    hole = [.60 - v[wl] for v in bm.verts]; bm.free()
    V, F, used = trim(V, F, [min(h, 1) if v.z > BELT_Z + .1 else 1 for h, v in zip(hole, V)])
    if MALE: V, F, _ = trim(V, F, [(v - a).dot(n) for v in V])
    V, F, _ = trim(V, F, [outside(v) for v in V])
    me = bpy.data.meshes.new('robe_sash'); me.from_pydata(V, [], F)
    o = bpy.data.objects.new('robe_sash', me); sc.collection.objects.link(o)
    return o


def belt(co, centre):
    th = np.linspace(0, 2 * pi, 160, endpoint=False)
    r = hull_radius(co, centre, BELT_Z - .03, BELT_Z + .03, th)
    prof = [(-.03, -.036), (.006, -.036), (.013, -.028), (.013, .028), (.006, .036), (-.03, .034), (-.12, .015)]
    V, F, k = [], [], len(prof)
    for i, t in enumerate(th):
        V += [(centre[0] + (r[i] + a) * np.cos(t), centre[1] + (r[i] + a) * np.sin(t), BELT_Z + z) for a, z in prof]
        F += [(i * k + j, ((i + 1) % 160) * k + j, ((i + 1) % 160) * k + j + 1, i * k + j + 1) for j in range(k - 1)]
    me = bpy.data.meshes.new('robe_belt'); me.from_pydata(V, [], F)
    o = bpy.data.objects.new('robe_belt', me); sc.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- render
def render(objs):
    for o in sc.objects:
        if o.type == 'MESH': o.hide_render = o not in objs
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.show_cavity = True; sh.show_shadows = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 1100, 100
    cam = sc.camera; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.15 if NAME != 'male_pose2' else 2.5; cam.rotation_mode = 'QUATERNION'
    for n, d in {'front': (0, -1), 'right': (-.75, -.66), 'left': (.75, -.66), 'back': (.3, 1)}.items():
        v = Vector((*d, .05)).normalized()
        cam.location = Vector((CX, 0, 1.0 if MALE else .95)) + v * 5
        cam.rotation_quaternion = (-v).to_track_quat('-Z', 'Y')
        sc.render.filepath = f'{RENDERS}/{NAME}_{n}.png'; bpy.ops.render.render(write_still=True)


pose(NAME)
body, co, arm = frozen_body()
legs = co[arm < .3]
sl = legs[(legs[:, 2] > BELT_Z - .03) & (legs[:, 2] < BELT_Z + .03)]
centre = (sl[:, :2].max(0) + sl[:, :2].min(0)) / 2
log('body', len(co), 'waist centre', centre)
if CACHE and os.path.exists(CACHE):
    with bpy.data.libraries.load(CACHE) as (src, dst):
        dst.objects = ['robe_skirt', 'robe_overskirt']
    skirt, over = dst.objects
    for o in (skirt, over): sc.collection.objects.link(o)
    log('skirts from', CACHE)
else:
    legs_only = body.copy(); legs_only.data = body.data.copy(); sc.collection.objects.link(legs_only)
    bm = bmesh.new(); bm.from_mesh(legs_only.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > BELT_Z + .1 or arm[v.index] > .3], context='VERTS')
    bm.to_mesh(legs_only.data); bm.free()
    m = legs_only.modifiers.new('dec', 'DECIMATE'); m.ratio = .25
    collider(legs_only)
    skirt = tube('robe_skirt', legs, centre, 288, 60, .010, lambda t: np.full_like(t, HEM_Z), 22, .019, .075, 3)
    settle(skirt, 24)
    for v in skirt.data.vertices:                      # statue-like flare, longer at the back
        d = max(0, (BELT_Z - v.co.z) / (BELT_Z - HEM_Z)) ** 1.6
        v.co.x = centre[0] + (v.co.x - centre[0]) * (1 + .20 * d)
        v.co.y = centre[1] + (v.co.y - centre[1]) * (1 + (.34 if v.co.y > centre[1] else .10) * d)
    bpy.data.objects.remove(legs_only)
    collider(skirt, .008)
    sk = np.array([v.co for v in skirt.data.vertices])
    # hem: high over one thigh, low on the other side of the front
    hem = lambda t: HEM2[0] - HEM2[1] * np.cos(t + radians(HEM2[2]))
    over = tube('robe_overskirt', np.concatenate([legs, sk]), centre, 256, 44, .014, hem, 13, .013, .02, 8, swirl=1.8)
    settle(over, 22)
    for m in list(skirt.modifiers): skirt.modifiers.remove(m)
    if CACHE: bpy.data.libraries.write(CACHE, {skirt, over})
sa, be = sash(body, arm, legs, centre), belt(np.concatenate([legs, [v.co for v in over.data.vertices]]), centre)
for o, t, s in ((skirt, .006, 1), (over, .010, 2), (sa, .012, 0)):
    finish(o, t, s)
for o, size, soft in ((over, .004, 6),):                     # one clean skin: closes pinched folds
    m = o.modifiers.new('remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = size; m.use_smooth_shade = True
    m = o.modifiers.new('soft', 'SMOOTH'); m.factor = .5; m.iterations = soft
finish(be, .001)
# hands and forearms hanging beside the skirt: how deep do they go into it?
cl = np.array([v.co for v in over.data.vertices]); worst = 0
for v in co[(arm > .9) & (co[:, 2] < BELT_Z)]:
    q = v[:2] - centre
    if len(cl[abs(cl[:, 2] - v[2]) < .015]):
        worst = max(worst, hull_radius(cl, centre, v[2] - .015, v[2] + .015, np.array([np.arctan2(q[1], q[0])]))[0] + .01 - np.hypot(*q))
log(f'hand inside skirt outline: {worst * 1000:.0f} mm')
shown = [body, skirt, over, sa, be, *EXTRAS]
render(shown)
for o in sc.objects:
    if o not in shown and o.type in ('MESH', 'ARMATURE', 'LATTICE'): o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True)
log('done')
