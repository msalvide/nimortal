"""Task 24, session 2: draft of the final scene (cave, fountain, floor, four statues).

blender -b --factory-startup --python Blender/tools/build_final_scene.py -- <statue folder> <out.blend> <render folder> [percent] [lens]

<statue folder> holds the meshes written by statue_join.py. Units are metres; the fountain
stands at the origin and the camera looks along +Y (Blender Z up).
Decisions (user, 2026-12-25, second round): grey rock and cool white light as in the old clip,
statues in lightly weathered stone, no stalagmites, wet floor. The lens is a vertical angle in degrees.
"""
import bpy, random, sys, time
import numpy as np
from math import cos, pi, radians, sin
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree


A = sys.argv[sys.argv.index('--') + 1:]
STATUES, OUT, RENDERS = A[:3]
PERCENT = int(A[3]) if len(A) > 3 else 50
LENS = int(A[4]) if len(A) > 4 else 35
T0 = time.time()
random.seed(24)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

LIGHT = (.80, .91, 1.0)
# Per lens: end of the move (distance, height, pitch up), length of the move, front statue (x, y), rear statue (x, y).
# A wider lens stands closer, so that the figures keep their size and tower more.
LAYOUTS = {35: ((5.40, .37, 7.5), .45, (1.80, -1.05), (1.42, 1.70)),
           45: ((4.05, .36, 10.0), .38, (1.76, -.80), (1.30, 1.30)),
           48: ((3.75, .35, 11.0), .35, (1.73, -.65), (1.25, 1.10))}
(DIST, HEIGHT, PITCH), MOVE, FRONT, REAR = LAYOUTS[LENS]
FOV = float(LENS)
# the camera moves towards the fountain: start = far, end = near
CAMERAS = {'cam_start': ((0, -DIST - MOVE, HEIGHT + .05), PITCH - .5), 'cam_end': ((0, -DIST, HEIGHT), PITCH)}
# name: x, y, direction the statue faces
PLACES = {'male_pose1': (-FRONT[0], FRONT[1], (1, -.38)), 'female_pose1': (FRONT[0], FRONT[1], (-1, -.38)),
          'female_pose2': (-REAR[0], REAR[1], (.55, -1)), 'male_pose2': (REAR[0], REAR[1], (-.55, -1))}


def log(*a):
    print(f'[cave {time.time() - T0:5.1f}s]', *a, flush=True)


def obj(name, verts, faces, mat=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o


def lathe(name, profile, seg, mat, smooth=False, jitter=None):
    V = [(r * cos(2 * pi * i / seg), r * sin(2 * pi * i / seg), z) for r, z in profile for i in range(seg)]
    if jitter: V = [jitter(Vector(v)) for v in V]
    F = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)
         for j in range(len(profile) - 1) for i in range(seg)]
    return obj(name, V, F, mat, smooth)


# ---------------------------------------------------------------- materials
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    def N(kind, props=None, **inputs):
        n = nt.nodes.new('ShaderNode' + kind)
        for k, v in (props or {}).items(): setattr(n, k, v)
        for k, v in inputs.items():
            s = n.inputs[k.replace('_', ' ')]
            if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, s)
            else: s.default_value = v
        return n
    return m, nt, N


def rock(name, dark, light, scale=1.0, wet=False):
    m, nt, N = nodes(name)
    P = N('NewGeometry').outputs['Position']
    big = N('TexNoise', Vector=P, Scale=.55 * scale, Detail=5.0).outputs['Fac']
    fine = N('TexNoise', Vector=P, Scale=7.0 * scale, Detail=9.0, Roughness=.68).outputs['Fac']
    layers = N('TexNoise', Vector=N('Mapping', Vector=P, Scale=(.5, .5, 5.0)).outputs['Vector'], Scale=scale, Detail=5.0).outputs['Fac']
    t = N('Math', {'operation': 'MULTIPLY_ADD'}); nt.links.new(layers, t.inputs[0]); t.inputs[1].default_value = .5
    nt.links.new(N('Math', {'operation': 'MULTIPLY'}).outputs[0], t.inputs[2])
    half = t.inputs[2].links[0].from_node; nt.links.new(big, half.inputs[0]); half.inputs[1].default_value = .5
    ramp = N('ValToRGB', Fac=t.outputs[0]); e = ramp.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = .36, .64, (*dark, 1), (*light, 1)
    warp = N('Mix', {'data_type': 'RGBA'}); warp.inputs['Factor'].default_value = .22
    nt.links.new(P, warp.inputs['A']); nt.links.new(N('TexNoise', Vector=P, Scale=1.6 * scale, Detail=6.0).outputs['Color'], warp.inputs['B'])
    edge = N('TexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Vector=N('Mapping', Vector=warp.outputs['Result'], Scale=(1, 1, .55)).outputs['Vector'], Scale=1.5 * scale).outputs['Distance']
    crack = N('MapRange', {'interpolation_type': 'SMOOTHSTEP'}, Value=edge, From_Max=.022, To_Min=.0).outputs['Result']
    where = N('MapRange', Value=N('TexNoise', Vector=P, Scale=.8 * scale).outputs['Fac'], From_Min=.46, From_Max=.60).outputs['Result']
    cm = N('Math', {'operation': 'MAXIMUM'}); nt.links.new(crack, cm.inputs[0]); nt.links.new(where, cm.inputs[1]); crack = cm.outputs[0]   # only here and there
    grain = N('MapRange', Value=fine, To_Min=.62, To_Max=1.18).outputs['Result']
    col = N('Mix', {'data_type': 'RGBA', 'blend_type': 'MULTIPLY'}); col.inputs['Factor'].default_value = 1
    nt.links.new(ramp.outputs['Color'], col.inputs['A']); nt.links.new(grain, col.inputs['B'])
    cr = N('Mix', {'data_type': 'RGBA', 'blend_type': 'MULTIPLY'}); cr.inputs['Factor'].default_value = .6
    nt.links.new(col.outputs['Result'], cr.inputs['A']); nt.links.new(N('MapRange', Value=crack, To_Min=.35).outputs['Result'], cr.inputs['B'])
    colour = cr.outputs['Result']
    h = N('Math', {'operation': 'ADD'}); nt.links.new(fine, h.inputs[0]); nt.links.new(layers, h.inputs[1])
    h2 = N('Math', {'operation': 'MULTIPLY_ADD'}); nt.links.new(crack, h2.inputs[0]); h2.inputs[1].default_value = .4; nt.links.new(h.outputs[0], h2.inputs[2]); h = h2
    for s, k in ((2.6, .9), (7.0, .45)):           # broken faces: tilted planes with sharp edges
        v = N('TexVoronoi', Vector=warp.outputs['Result'], Scale=s * scale).outputs['Distance']
        f = N('Math', {'operation': 'MULTIPLY_ADD'}); nt.links.new(v, f.inputs[0]); f.inputs[1].default_value = k; nt.links.new(h.outputs[0], f.inputs[2]); h = f
    strength = .9
    b = N('BsdfPrincipled', Roughness=.9)
    if wet:                                        # shallow puddles: darker, smooth, flat
        pud = N('MapRange', Value=N('TexNoise', Vector=P, Scale=.9, Detail=4.0, Distortion=.6).outputs['Fac'], From_Min=.44, From_Max=.53).outputs['Result']
        nt.links.new(N('MapRange', Value=pud, To_Min=.72, To_Max=.06).outputs['Result'], b.inputs['Roughness'])
        d = N('Mix', {'data_type': 'RGBA', 'blend_type': 'MULTIPLY'}); nt.links.new(pud, d.inputs['Factor'])
        nt.links.new(colour, d.inputs['A']); d.inputs['B'].default_value = (.32, .28, .25, 1); colour = d.outputs['Result']
        strength = N('MapRange', Value=pud, To_Min=.5, To_Max=.03).outputs['Result']
    bump = N('Bump', Height=h.outputs[0], Distance=.17, Strength=strength)
    nt.links.new(colour, b.inputs['Base Color']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], N('OutputMaterial').inputs['Surface'])
    return m


def glow(name, strength, edge=None, halo=None):
    """Light that does not hide what is behind it; edge: only the rim of the shape shines."""
    m, nt, N = nodes(name)
    add = N('AddShader'); em = N('Emission', Color=(*LIGHT, 1), Strength=strength)
    if edge or halo:                               # halo: bright in the middle, nothing at the rim
        face = N('LayerWeight', Blend=.5).outputs['Facing']
        if halo: face = N('MapRange', Value=face, To_Min=1, To_Max=0).outputs['Result']
        f = N('Math', {'operation': 'POWER'}); nt.links.new(face, f.inputs[0]); f.inputs[1].default_value = edge or halo
        s = N('Math', {'operation': 'MULTIPLY'}); nt.links.new(f.outputs[0], s.inputs[0]); s.inputs[1].default_value = strength
        nt.links.new(s.outputs[0], em.inputs['Strength'])
    nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(N('BsdfTransparent').outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], N('OutputMaterial').inputs['Surface'])
    return m


def statue_stone(name, veins):
    """Between the Guardian's white marble and aged stone: pale, mottled, darker in the folds."""
    m, nt, N = nodes('stone_' + name)
    def math(op, a, b):
        n = N('Math', {'operation': op})
        for s, v in zip(n.inputs, (a, b)):
            if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, s)
            else: s.default_value = v
        return n.outputs[0]
    def mix(f, a, b, kind='MIX'):
        n = N('Mix', {'data_type': 'RGBA', 'blend_type': kind})
        for k, v in (('Factor', f), ('A', a), ('B', b)):
            if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
            else: n.inputs[k].default_value = v
        return n.outputs['Result']
    P = N('TexCoord').outputs['Object']
    patches = N('MapRange', Value=N('TexNoise', Vector=P, Scale=5.0, Detail=9.0, Roughness=.65, Distortion=.4).outputs['Fac'], From_Min=.42, From_Max=.66).outputs['Result']
    streaks = N('MapRange', Value=N('TexNoise', Vector=N('Mapping', Vector=P, Scale=(9, 9, 1.1)).outputs['Vector'], Detail=6.0, Scale=1.0).outputs['Fac'], From_Min=.5, From_Max=.72).outputs['Result']
    grain = N('TexNoise', Vector=P, Scale=60.0, Detail=6.0, Roughness=.7).outputs['Fac']
    col = mix(patches, (.60, .585, .52, 1), (.34, .34, .275, 1))
    col = mix(math('MULTIPLY', streaks, .45), col, (.20, .20, .165, 1))
    line = math('ABSOLUTE', math('SUBTRACT', N('TexNoise', Vector=P, Scale=2.2, Detail=5.0, Distortion=1.2).outputs['Fac'], .5), 0)
    col = mix(math('MULTIPLY', N('MapRange', Value=line, From_Max=.012, To_Min=1, To_Max=0).outputs['Result'], veins), col, (.24, .17, .10, 1))
    col = mix(1.0, col, N('MapRange', Value=grain, To_Min=.75, To_Max=1.2).outputs['Result'], 'MULTIPLY')
    ao = N('AmbientOcclusion', {'samples': 8}, Distance=.10).outputs['AO']
    col = mix(1.0, col, N('MapRange', Value=ao, From_Min=.2, From_Max=.85, To_Min=.35).outputs['Result'], 'MULTIPLY')
    bump = N('Bump', Height=math('ADD', grain, patches), Distance=.006, Strength=.5)
    b = N('BsdfPrincipled', Roughness=.62); nt.links.new(col, b.inputs['Base Color']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], N('OutputMaterial').inputs['Surface'])
    return m


# ---------------------------------------------------------------- cave
def ridged(p, s):
    return 1 - abs(noise.noise(p * s)) * 2


def cave(mat):
    nu, nv = 620, 220; V = []
    for j in range(nv):
        t = j / (nv - 1); up = t ** .9 * pi / 2
        side, h = cos(up) ** .55, sin(up) ** .85
        for i in range(nu):
            a = 2 * pi * i / nu; d = Vector((cos(a), sin(a), 0))
            ry = 5.0 if d.y > 0 else 9.0
            p = Vector((5.0 * d.x * side, ry * d.y * side, 5.3 * h))
            q = p + Vector((0, 0, 7))
            push = .75 * ridged(q, .42) + .38 * ridged(q + Vector((9, 0, 0)), 1.05) + .26 * ridged(q, 2.3) + .06 * noise.noise(q * 7)
            f = noise.voronoi(q * .95 + .25 * noise.noise_vector(q * 1.7))[0]; push += .55 * min(.5, f[1] - f[0]) + .15 * ridged(q, 4.6)
            inward = (Vector((0, 0, 1.6)) - p).normalized()
            p += inward * push * (.35 + .65 * min(1, h * 3 + .3))
            V.append((p.x, p.y, p.z if j else -.15))
    F = [(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu, j * nu + (i + 1) % nu) for j in range(nv - 1) for i in range(nu)]
    return obj('cave', V, F, mat)


def floor(mat):
    n = 170; V = []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = -6 + 12 * i / n, -9 + 15 * j / n
            r = max(0, ((x / 5) ** 2 + (y / (5 if y > 0 else 9)) ** 2) ** .5 - .62)
            V.append((x, y, .015 * noise.noise(Vector((x, y, 0)) * 1.5) + r * (.45 + .5 * noise.noise(Vector((x, y, 3)) * 1.3)) - .005))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    return obj('floor', V, F, mat)


def spike(name, at, length, radius, down, mat, lumpy):
    """Stalactite (down) or stalagmite: a cone with drip rings."""
    seed = random.uniform(0, 99); s = -1 if down else 1; prof = []
    for k in range(49):
        t = k / 48
        r = radius * ((1 - t) ** (1.25 if down else .42)) * (1 + lumpy * sin(t * length * 24 + seed) * (1 - t))
        if not down: r *= 1 + .22 * noise.noise(Vector((t * length * 6, seed, 0)))
        prof.append((max(r, .003), 0 if not k else t * length))
    lean = Vector((random.uniform(-.06, .06), random.uniform(-.06, .06), 0))
    def bend(v):
        n = 1 + .35 * noise.noise(Vector((v.x * 7, v.y * 7, v.z * 2 + seed)))
        return tuple(Vector(at) + Vector((v.x * n, v.y * n, v.z * s)) + lean * v.z)
    return lathe(name, prof, 18, mat, True, bend)


def formations(shell, mat):
    dg = bpy.context.evaluated_depsgraph_get(); t = BVHTree.FromObject(shell, dg)
    n = 0
    for x0, y0, count in ((-2.7, .6, 7), (2.8, .4, 7), (-1.7, 2.6, 5), (1.9, 2.8, 5), (-2.3, -1.9, 5), (2.3, -2.0, 5), (.1, 3.4, 4)):
        for k in range(count):
            x, y = random.gauss(x0, .42), random.gauss(y0, .42)
            hit = t.ray_cast(Vector((x, y, 2.0)), Vector((0, 0, 1)))[0]
            if hit is None or hypot2(x, y) < .8: continue
            spike(f'stalactite_{n}', (x, y, hit.z + .12), random.uniform(.35, 1.0) * (1.35 if k == 0 else 1), random.uniform(.07, .16), True, mat, .10); n += 1


def hypot2(x, y):
    return (x * x + y * y) ** .5


def rocks(mat):
    import bmesh
    for k in range(150):
        side = random.choice((-1, 1)); y = random.uniform(-4.0, 3.2)
        x = side * (random.uniform(2.5, 3.6) if y > -2.4 else random.uniform(.95, 2.6))
        if any(hypot2(x - px, y - py) < .62 for px, py, _ in PLACES.values()): continue
        size = random.uniform(.03, .10) if random.random() < .75 else random.uniform(.10, .20)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        planes = [(noise.random_unit_vector(), random.uniform(.55, .85)) for _ in range(11)]; sq = Vector((random.uniform(.8, 1.4), random.uniform(.7, 1.1), random.uniform(.5, .8)))
        for v in bm.verts:
            c = v.co.copy(); cut = min([1] + [d / c.dot(n) for n, d in planes if c.dot(n) > .05])
            v.co = c * (cut + .05 * noise.noise(c * 4 + Vector((k, 0, 0)))) * size; v.co = Vector((v.co.x * sq.x, v.co.y * sq.y, v.co.z * sq.z))
        me = bpy.data.meshes.new(f'rock_{k}'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=.45)
        o = bpy.data.objects.new(f'rock_{k}', me); sc.collection.objects.link(o)
        o.location = (x, y, size * .2); o.rotation_euler = (0, 0, random.uniform(0, 6.28))


# ---------------------------------------------------------------- fountain
def fountain(stone):
    lathe('fountain_disc', [(0, .035), (1.02, .035), (1.05, .02), (1.05, -.05)], 96, stone)
    lathe('fountain_base', [(0, .32), (.49, .32), (.51, .30), (.51, .18), (.60, .18), (.62, .16), (.62, 0)], 96, stone)
    shell = lathe('fountain_shell', [(.44, .32), (.40, 5.6)], 96, glow('fountain_glass', 1.1, 5.0), True)
    core = lathe('fountain_core', [(.36, .32), (.32, 5.6)], 64, glow('fountain_haze', .055, halo=.8), True)
    halo = lathe('fountain_halo', [(1.15, .0), (1.15, 5.6)], 64, glow('fountain_aura', .075, halo=5.0), True)
    V, F = [], []
    for k in range(1000):                          # sparkles: small rhombs turned to the camera
        a, r = random.uniform(0, 2 * pi), .37 * random.random() ** .5
        z = .36 + 4.9 * random.random() ** 1.15; s = random.uniform(.012, .034); x, y = r * cos(a), r * sin(a); w = s * random.uniform(.45, .7)
        i = len(V); V += [(x - w, y, z), (x, y, z - s), (x + w, y, z), (x, y, z + s)]; F.append((i, i + 1, i + 2, i + 3))
    m, nt, N = nodes('fountain_sparkle')
    nt.links.new(N('Emission', Color=(.95, .98, 1, 1), Strength=1.6).outputs[0], N('OutputMaterial').inputs['Surface'])
    sp = obj('fountain_sparkles', V, F, m, False)
    for o in (shell, core, halo, sp):
        o.visible_shadow = False; o.visible_diffuse = False
    for z, e in ((.7, 58), (1.4, 68), (2.2, 68), (3.1, 60), (4.1, 46)):
        l = bpy.data.lights.new('fountain_light', 'POINT'); l.energy = e; l.color = LIGHT; l.shadow_soft_size = .33
        o = bpy.data.objects.new('fountain_light', l); o.location = (0, 0, z); sc.collection.objects.link(o)


def lights():
    # weak warm fill from the camera side, so that the fronts of the statues can be read
    l = bpy.data.lights.new('fill', 'AREA'); l.energy = 20; l.color = (.75, .87, 1); l.size = 4
    o = bpy.data.objects.new('fill', l); o.location = (0, -6.2, 3.6); sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 1.0)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new('cave'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.3, .37, .45, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .02


# ---------------------------------------------------------------- statues, cameras, render
def statues(stone):
    for name, (x, y, d) in PLACES.items():
        with bpy.data.libraries.load(f'{STATUES}/{name}.blend') as (src, dst): dst.objects = [name]
        o = dst.objects[0]; sc.collection.objects.link(o)
        o.location = (x, y, .07); o.rotation_euler = (0, 0, Vector((0, -1)).angle_signed(Vector(d)) * -1)
        for s in o.material_slots:                 # faint veins on the robes, none on face and arms
            skin = s.material.name.startswith('skin')
            s.material = statue_stone(name + ('_skin' if skin else '_robe'), 0.0 if skin else .55)
        p = lathe('plinth_' + name, [(0, .07), (.44, .07), (.46, .055), (.46, -.05)], 64, stone); p.location = (x, y, 0)


def cameras():
    for name, (at, pitch) in CAMERAS.items():
        c = bpy.data.cameras.new(name); c.sensor_fit = 'VERTICAL'; c.angle_y = radians(FOV); c.clip_start = .05
        o = bpy.data.objects.new(name, c); o.location = at; o.rotation_euler = (radians(90 + pitch), 0, 0); sc.collection.objects.link(o)


def render():
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'
    prefs = bpy.context.preferences
    if 'cycles' not in prefs.addons: bpy.ops.preferences.addon_enable(module='cycles')
    cp = prefs.addons['cycles'].preferences; cp.compute_device_type = 'CUDA'; cp.get_devices()
    for d in cp.devices: d.use = d.type == 'CUDA'      # CUDA only: fastest here (2026-12-19)
    sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = 'Standard'      # as the unshaded textures of the game
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1560, 720, PERCENT
    for name in CAMERAS:
        sc.camera = bpy.data.objects[name]; sc.render.filepath = f'{RENDERS}/{name}.png'
        bpy.ops.render.render(write_still=True); log('rendered', name)
    sc.camera = bpy.data.objects['cam_start']


wall = rock('cave_rock', (.045, .045, .046), (.46, .45, .43))
shell = cave(wall); log('cave')
floor(rock('cave_floor', (.05, .05, .053), (.22, .22, .22), wet=True))
formations(shell, wall); rocks(wall)
base = rock('fountain_stone', (.018, .019, .021), (.085, .087, .09), 2.0)
fountain(base); lights(); statues(base); cameras(); log('scene', len(sc.objects), 'objects')
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); log('saved')
render()
