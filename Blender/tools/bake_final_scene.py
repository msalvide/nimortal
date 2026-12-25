"""Task 24, session 2: bake the final scene into three projected layers and light meshes.

blender -b --factory-startup <scene.blend> --python Blender/tools/bake_final_scene.py -- <out folder> [percent] [samples]

The camera of the scene moves less than half a metre, so every layer (cave, props, statues) is rendered
once from a projector half way and projected back on reduced meshes. In the game the shader
computes the picture position from the 3D position (values in projector.json), so the meshes
need no UVs. Writes <layer>.png, <layer>.obj (Godot axes), projector.json and check renders.
"""
import bpy, bmesh, json, sys, time
import numpy as np
from math import radians, tan
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:]
OUT, PERCENT = A[0], int(A[1]) if len(A) > 1 else 100
SAMPLES = int(A[2]) if len(A) > 2 else 64
T0 = time.time(); sc = bpy.context.scene
CAMS = [bpy.data.objects['cam_start'], bpy.data.objects['cam_end']]
SIZE = (2048, 1024)
FOV = CAMS[0].data.angle_y * 57.29578 + 11     # picture a little larger than any view of the move
STATUES = ('male_pose1', 'male_pose2', 'female_pose1', 'female_pose2')
# triangles kept per layer (each statue on its own), before the hidden faces are removed
BUDGET = {'cave': 6000, 'props': 9000, 'statues': 8000}


def log(*a):
    print(f'[bake {time.time() - T0:5.1f}s]', *a, flush=True)


def layer_of(o):
    if o.name in STATUES: return 'statues'
    if o.name in ('cave', 'floor'): return 'cave'
    return 'glow' if o.name in ('fountain_shell', 'fountain_core', 'fountain_halo', 'fountain_sparkles') else 'props'


MESHES = [o for o in sc.objects if o.type == 'MESH']
LAYER = {o: layer_of(o) for o in MESHES}
c = bpy.data.cameras.new('projector'); c.sensor_fit = 'VERTICAL'; c.angle_y = radians(FOV); c.clip_start = .05
P = bpy.data.objects.new('projector', c); sc.collection.objects.link(P)
P.location = (CAMS[0].location + CAMS[1].location) / 2
P.rotation_euler = ((CAMS[0].rotation_euler.x + CAMS[1].rotation_euler.x) / 2, 0, 0)
bpy.context.view_layer.update()
TY = tan(radians(FOV / 2)); TX = TY * SIZE[0] / SIZE[1]


def setup():
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'
    if 'cycles' not in bpy.context.preferences.addons: bpy.ops.preferences.addon_enable(module='cycles')
    cp = bpy.context.preferences.addons['cycles'].preferences; cp.compute_device_type = 'CUDA'; cp.get_devices()
    for d in cp.devices: d.use = d.type == 'CUDA'
    sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'


def bleed(path, dark=0.0):
    """Fill the empty parts of a layer with the nearest colours (pull-push), so that edges never sample black."""
    im = bpy.data.images.load(path); im.alpha_mode = 'CHANNEL_PACKED'; w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)
    ok = (a[..., 3] > .95) & (a[..., :3].max(2) > dark)
    for _ in range(3 if dark else 1):              # also drop the soft edge of each hole
        q = np.pad(ok, 1, 'edge'); ok = q[1:-1, 1:-1] & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]
    solid = ok[..., None].astype(np.float32); levels = [(a[..., :3] * solid, solid)]
    while min(levels[-1][0].shape[:2]) > 1:
        c0, m0 = levels[-1]; H, W = c0.shape[0] // 2 * 2, c0.shape[1] // 2 * 2
        f = lambda x: (x[0:H:2, 0:W:2] + x[1:H:2, 0:W:2] + x[0:H:2, 1:W:2] + x[1:H:2, 1:W:2])
        s, n = f(c0), f(m0); k = np.minimum(n, 1); levels.append((s / np.maximum(n, 1e-6) * k, k))
    col = levels[-1][0] / np.maximum(levels[-1][1], 1e-6)
    for c0, m0 in reversed(levels[:-1]):
        up = col.repeat(2, 0).repeat(2, 1); up = np.pad(up, ((0, max(0, c0.shape[0] - up.shape[0])), (0, max(0, c0.shape[1] - up.shape[1])), (0, 0)), 'edge')[:c0.shape[0], :c0.shape[1]]
        for _ in range(2):                         # smooth the filled part, not the picture
            q = np.pad(up, ((1, 1), (1, 1), (0, 0)), 'edge'); up = (q[1:-1, 1:-1] * 2 + q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 6
        col = c0 + up * (1 - m0)
    a[..., :3] = col; a[..., 3] = 1
    n = bpy.data.images.new('bleed', w, h, alpha=False); n.pixels.foreach_set(a.ravel()); n.file_format = 'PNG'; n.filepath_raw = path; n.save()
    bpy.data.images.remove(im); return n


def render_layers():
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = *SIZE, PERCENT
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sc.camera = P
    images = {}
    for l in BUDGET:
        for o in MESHES: o.visible_camera = LAYER[o] == l      # the others still cast light, shadows, reflections
        sc.render.filepath = f'{OUT}/{l}.png'; bpy.ops.render.render(write_still=True)
        images[l] = bleed(f'{OUT}/{l}.png', .012 if l == 'cave' else 0.0); log('layer', l)
    for o in MESHES: o.visible_camera = True
    sc.render.film_transparent = False
    return images


def reduce(objs, budget, name):
    """Joined copy: only faces that one of the cameras can see, then reduced."""
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
        if name == 'props_low':                    # lathes and stalactites are built inside out
            b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    eyes = [(k.matrix_world.translation.copy(), k.matrix_world.inverted()) for k in CAMS]
    def seen(f, margin):
        m = f.calc_center_median()
        for e, inv in eyes:
            q = inv @ m
            if q.z < -.3 and abs(q.x / q.z) < TX * .98 and abs(q.y / q.z) < TY * .98 and f.normal.dot((e - m).normalized()) > margin: return True
        return False
    bm.normal_update()
    if name == 'cave_low':                             # the dome is seen from inside: which way do its normals look?
        s = sum(f.normal.dot(eyes[0][0] - f.calc_center_median()) for f in bm.faces if f.calc_center_median().z > .5)
        if s < 0: bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.dot(eyes[0][0] - f.calc_center_median()) < 0 or f.calc_center_median().z > .5])
        bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not seen(f, -.25)], context='FACES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = min(1, budget / n); m.use_collapse_triangulate = True
    low = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); low.materials.clear(); o.modifiers.clear(); o.data = low
    log(name, n, '->', len(low.polygons), 'triangles')
    return o


def projected(name, image):
    m = bpy.data.materials.new('projected_' + name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    N = lambda k: nt.nodes.new('ShaderNode' + k)
    tc = N('TexCoord'); tc.object = P; sep = N('SeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    comb = N('CombineXYZ')
    for i, t in ((0, TX), (1, TY)):                # u = 0.5 + x / (-z) / (2 tan)
        d = N('Math'); d.operation = 'DIVIDE'; nt.links.new(sep.outputs[i], d.inputs[0]); nt.links.new(sep.outputs[2], d.inputs[1])
        k = N('Math'); k.operation = 'MULTIPLY_ADD'; nt.links.new(d.outputs[0], k.inputs[0]); k.inputs[1].default_value = -.5 / t; k.inputs[2].default_value = .5
        nt.links.new(k.outputs[0], comb.inputs[i])
    tx = N('TexImage'); tx.image = image; tx.extension = 'EXTEND'; nt.links.new(comb.outputs[0], tx.inputs[0])
    em = N('Emission'); nt.links.new(tx.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], N('OutputMaterial').inputs[0])
    return m


setup(); images = render_layers()
low = {'cave': [reduce([o for o in MESHES if LAYER[o] == 'cave'], BUDGET['cave'], 'cave_low')],
       'props': [reduce([o for o in MESHES if LAYER[o] == 'props'], BUDGET['props'], 'props_low')],
       'statues': [reduce([bpy.data.objects[s]], BUDGET['statues'], s + '_low') for s in STATUES]}
for l, objs in low.items():
    mat = projected(l, images[l])
    for o in bpy.context.view_layer.objects: o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.obj_export(filepath=f'{OUT}/{l}.obj', export_selected_objects=True, export_materials=False, export_uv=False, export_normals=False,
                          export_triangulated_mesh=True, forward_axis='NEGATIVE_Z', up_axis='Y')
    for o in objs: o.data.materials.append(mat)
g = lambda v: [round(v.x, 5), round(v.z, 5), round(-v.y, 5)]       # Blender -> Godot axes
json.dump({'position': g(P.location), 'pitch_up_deg': round(P.rotation_euler.x * 57.29578 - 90, 4), 'tan_half': [round(TX, 6), round(TY, 6)],
           'view_fov_deg': round(CAMS[0].data.angle_y * 57.29578, 3),
           'cameras': {k.name: {'position': g(k.location), 'pitch_up_deg': round(k.rotation_euler.x * 57.29578 - 90, 4)} for k in CAMS}},
          open(f'{OUT}/projector.json', 'w'), indent=1)
# check: the light meshes with the projected pictures, from both ends of the move
for o in MESHES: o.hide_render = LAYER[o] != 'glow'
sc.cycles.samples = 16; sc.cycles.max_bounces = 0; sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1560, 720, 80
for k in CAMS:
    sc.camera = k; sc.render.filepath = f'{OUT}/check_{k.name}.png'; bpy.ops.render.render(write_still=True)
log('checks')
