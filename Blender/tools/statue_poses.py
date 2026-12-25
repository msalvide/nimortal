"""Task 24: arm poses of the final-scene statues (used by build_statue_robes.py).

Preview without robes, source file only read:
blender -b Blender/finalScene_reference_01.blend --python Blender/tools/statue_poses.py -- <pose> <render folder>
Statues face -Y, their left side is +X. Arms are placed in FK from a wrist target.
"""
import bpy, sys
import numpy as np
from math import pi, radians
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

MALE = dict(rig='rig', body='GEO-body_male_realistic', extras=('helmet.001', 'neckdress.001'), cx=-.61,
            collar=('neckdress.001', .72, 1.35, (-.608, .005, 1.580)))
FEMALE = dict(rig='rig.001', body='GEO-body_female_realistic.001', extras=('statue_cap', 'neckdress.002'), cx=.503,
              collar=('neckdress.002', .74, 1.25, (.497, -.010, 1.407)))
WHO = {'male_pose1': MALE, 'male_pose2': MALE, 'female_pose1': FEMALE, 'female_pose2': FEMALE}


class Arm:
    def __init__(self, rig, side, keep=False):
        self.rig, self.s, self.pb = rig, side, rig.pose.bones
        if keep: return                            # leave the arm as it is posed
        self.pb['upper_arm_parent.' + side]['IK_FK'] = 1.0
        for b in self.pb:
            if b.name.endswith('.' + side) and b.name.startswith(('f_', 'thumb', 'upper_arm_fk', 'forearm_fk', 'hand_fk')):
                b.matrix_basis = Matrix()
        self.up()

    def up(self):
        self.rig.update_tag(); bpy.context.view_layer.update()

    def head(self, n):
        return self.rig.matrix_world @ self.pb[f'{n}.{self.s}'].head

    def rotate(self, n, q):
        b = self.pb[f'{n}.{self.s}']; mw = self.rig.matrix_world
        m = mw @ b.matrix; h = Matrix.Translation(m.to_translation())
        b.matrix = mw.inverted() @ h @ q.to_matrix().to_4x4() @ h.inverted() @ m
        self.up()

    def aim(self, n, tip, d):
        self.rotate(n, (self.head(tip) - self.head(n)).rotation_difference(Vector(d)))

    def directions(self, upper, fore):
        self.aim('upper_arm_fk', 'forearm_fk', upper); self.aim('forearm_fk', 'hand_fk', fore)

    def reach(self, wrist, pole):
        """Bend the elbow so that the wrist lands on a point; the elbow goes towards pole."""
        s, e, w = (self.head(n) for n in ('upper_arm_fk', 'forearm_fk', 'hand_fk'))
        a, b = (e - s).length, (w - e).length
        d = Vector(wrist) - s; l = min(d.length, (a + b) * .999); d.normalize()
        x = (a * a - b * b + l * l) / (2 * l); p = Vector(pole); p = (p - d * p.dot(d)).normalized()
        elbow = s + d * x + p * max(0, a * a - x * x) ** .5
        self.directions(elbow - s, s + d * l - elbow)

    def frame(self):
        d = (self.head('f_middle.01') - self.head('hand_fk')).normalized()
        a = self.head('f_index.01') - self.head('f_pinky.01')
        n = d.cross(a) * (1 if self.s == 'L' else -1)
        return d, n.normalized()

    def hand(self, fingers, palm):
        def basis(d, n):
            d = Vector(d).normalized(); n = Vector(n); n = (n - d * n.dot(d)).normalized()
            return Matrix((d, n, d.cross(n))).transposed()
        q = lambda: (basis(fingers, palm) @ basis(*self.frame()).transposed()).to_quaternion()
        # half of the twist goes to the forearm, so that the wrist does not collapse
        ax = (self.head('hand_fk') - self.head('forearm_fk')).normalized()
        d, n = self.frame(); t = Vector(palm)
        n, t = (v - ax * v.dot(ax) for v in (n, t))
        ang = n.angle(t) * (1 if n.cross(t).dot(ax) > 0 else -1)
        self.rotate('forearm_fk', Matrix.Rotation(ang * .5, 3, ax).to_quaternion())
        self.rotate('hand_fk', q())

    def close(self):
        """Fingers side by side, thumb along the hand."""
        d, n = self.frame(); side = n.cross(d)
        if side.dot(self.head('f_index.01') - self.head('f_pinky.01')) < 0: side = -side    # towards the index
        mw = self.rig.matrix_world
        def line(f):
            return (mw @ self.pb[f'{f}.03.{self.s}'].tail - self.head(f + '.01'))
        mid = line('f_middle'); mid = (mid - n * mid.dot(n)).normalized()
        side = (side - mid * side.dot(mid)).normalized()
        for f, inward in (('f_index', -.08), ('f_ring', .08), ('f_pinky', .19)):
            v = line(f); flat = v - n * v.dot(n)
            self.rotate(f + '.01', flat.rotation_difference(mid + side * inward))
        self.rotate('thumb.01', line('thumb').rotation_difference(mid + side * .30 + n * .18))

    def curl(self, deg, fingers=('f_index', 'f_middle', 'f_ring', 'f_pinky')):
        for f in fingers:
            for i in (1, 2, 3):
                b = self.pb[f'{f}.0{i}.{self.s}']; b.matrix_basis = Matrix.Rotation(radians(deg), 4, 'X') @ b.matrix_basis
        self.up()


def front_y(who, x, z):
    o = bpy.data.objects[who['body']]; dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg)
    t = BVHTree.FromObject(e, dg); inv = o.matrix_world.inverted()
    best = None
    for dx in (0, .04, .08):                       # from inside the chest outwards: arms cannot be hit first
        h = t.ray_cast(inv @ Vector((x + dx, -.03, z)), (inv.to_3x3() @ Vector((0, -1, 0))).normalized())[0]
        if h: y = (o.matrix_world @ h).y; best = y if best is None else min(best, y)
    return best


def fit_collar(who):
    """Smaller neckpiece, close to the neck; deeper front to back (its local X), so that the back stays outside the body."""
    n, k, depth, loc = who['collar']; o = bpy.data.objects[n]
    o.scale = o.scale * k; o.scale.x *= depth; o.location = loc
    bpy.context.view_layer.update()


def fit_cap():
    """Female cap: frozen copy whose rim runs from the hairline to the nape, above the ears."""
    dg = bpy.context.evaluated_depsgraph_get()
    def frozen(n):
        o = bpy.data.objects[n]
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(o.matrix_world)
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
        return me, co.reshape(-1, 3)
    me, C = frozen('Cylinder'); hm, H = frozen(FEMALE['body']); bpy.data.meshes.remove(hm)
    c = np.array([.503, -.048]); H = H[(H[:, 2] > 1.55) & (np.hypot(*(H[:, :2] - c).T) < .13)]
    th = np.linspace(-pi, pi, 73)
    d = C[:, :2] - c; r = np.hypot(*d.T); a = np.arctan2(d[:, 1], d[:, 0])
    # present rim: lowest height and outer radius per direction
    k = np.clip(np.round((a + pi) / (2 * pi) * 72).astype(int), 0, 72) % 72
    rim_z = np.array([C[k == i, 2].min() for i in range(72)])
    rim_r = np.array([r[(k == i) & (C[:, 2] < rim_z[i] + .012)].max() for i in range(72)])
    phi = np.linspace(-pi, pi, 181)[:-1]
    hull = ((H[:, :2] - c) @ np.array([np.cos(phi), np.sin(phi)])).max(0)
    q = np.cos(phi[None] - th[:72, None]); head = np.where(q > .05, hull[None] / np.maximum(q, .05), 9).min(1) + .008
    def soft(x):
        for _ in range(4): x = (np.roll(x, 1) + 2 * x + np.roll(x, -1)) / 4
        return np.append(x, x[0])
    rim_z, rim_r, head = soft(rim_z), soft(rim_r), soft(head)
    goal = 1.578 + (head * np.sin(th) + c[1] + .145) / .192 * (1.512 - 1.578)
    at = lambda x: np.interp(a, th, x)
    s = np.clip((C[:, 2] - at(rim_z)) / .24, 0, 1); w = 1 - s                # added, not multiplied: keeps the flare
    C[:, :2] = c + d * (1 + at(head - rim_r) * w / np.maximum(r, .02))[:, None]
    C[:, 2] += (at(goal) - at(rim_z)) * w - .012 * (1 - w)
    me.vertices.foreach_set('co', C.ravel()); me.update()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=radians(35))
    o = bpy.data.objects.new('statue_cap', me); bpy.context.scene.collection.objects.link(o)


def pose(name):
    who = WHO[name]; fit_collar(who)
    if who is FEMALE: fit_cap()
    rig = bpy.data.objects[who['rig']]; cx = who['cx']
    if name == 'female_pose1':
        # as posed by the user in the reference file; hanging arm 4 cm away from the skirt
        pb = rig.pose.bones
        if pb['upper_arm_parent.R']['IK_FK'] < .5:
            b = pb['hand_ik.R']; m = rig.matrix_world @ b.matrix
            b.matrix = rig.matrix_world.inverted() @ Matrix.Translation((-.04, 0, 0)) @ m
        else:
            b = pb['upper_arm_fk.R']; m = rig.matrix_world @ b.matrix; h = Matrix.Translation(m.to_translation())
            b.matrix = rig.matrix_world.inverted() @ h @ Matrix.Rotation(radians(5), 4, 'Y') @ h.inverted() @ m
        bpy.context.view_layer.update()
        Arm(rig, 'R', keep=True).close()           # the raised index of the left hand stays
        return who
    L, R = Arm(rig, 'L'), Arm(rig, 'R')
    if name == 'male_pose1':                       # statue.jpeg
        z = 1.33
        R.reach((cx - .045, front_y(who, cx - .02, z) - .055, z), (-.8, .1, -.6))
        R.hand((1, -.02, .16), (0, 1, 0))
        L.directions((.42, -.25, -.87), (.62, -.62, .48))
        L.hand((.5, -.62, .45), (-.25, .3, 1))
    elif name == 'male_pose2':
        R.directions((-.76, -.32, .56), (-.06, -.14, 1))
        R.hand((-.04, -.05, 1), (.25, -1, 0))
        L.directions((.25, .02, -1), (.15, -.13, -1))
        L.hand((.03, -.10, -1), (-1, .1, 0)); L.curl(8)
    elif name == 'female_pose2':
        y = front_y(who, cx, 1.18) - .10
        for a, s in ((L, 1), (R, -1)):
            a.reach((cx + s * .024, y, 1.155), (s * .75, .25, -.7))
        for a, s in ((L, 1), (R, -1)):
            a.hand((0, -.30, .95), (-s, 0, 0))
    L.close(); R.close()
    return who


def preview(name, out):
    who = pose(name); sc = bpy.context.scene
    show = (who['body'], *who['extras'])
    for o in sc.objects:
        if o.type == 'MESH': o.hide_render = o.name not in show
        for m in o.modifiers:
            if m.type == 'MULTIRES': m.render_levels = 1
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.show_cavity = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 480, 800, 100
    cam = sc.camera; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.4; cam.rotation_mode = 'QUATERNION'
    for n, d in {'front': (0, -1), 'right': (-.75, -.66), 'left': (.75, -.66)}.items():
        v = Vector((*d, .05)).normalized()
        cam.location = Vector((who['cx'], 0, 1.1)) + v * 5
        cam.rotation_quaternion = (-v).to_track_quat('-Z', 'Y')
        sc.render.filepath = f'{out}/{name}_{n}.png'; bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    preview(*sys.argv[sys.argv.index('--') + 1:][:2])
