"""Task 24: one dressed statue -> one mesh at the origin (feet on z = 0, facing -Y).

blender -b Blender/finalScene_<pose>.blend --python Blender/tools/statue_join.py -- <name> <out.blend> <triangles>
The source file is only read.
"""
import bpy, sys
from mathutils import Matrix
name, out, tris = sys.argv[sys.argv.index('--') + 1:][:3]
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
cx = -.61 if name.startswith('male') else .503
parts = []
skin, robe = bpy.data.materials.new('skin'), bpy.data.materials.new('robe')   # skin gets almost no veins
for o in [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    me.transform(Matrix.Translation((-cx, .03, 0)) @ o.matrix_world); me.materials.clear()
    me.materials.append(skin if 'body' in o.name else robe)
    me.polygons.foreach_set('material_index', [0] * len(me.polygons))
    n = bpy.data.objects.new(o.name + '_part', me); sc.collection.objects.link(n); parts.append(n)
    print('part', o.name, sum(len(p.vertices) - 2 for p in me.polygons), 'tris')
with bpy.context.temp_override(active_object=parts[0], selected_editable_objects=parts, selected_objects=parts):
    bpy.ops.object.join()
o = parts[0]; o.name = o.data.name = name
total = sum(len(p.vertices) - 2 for p in o.data.polygons)
m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = min(1, int(tris) / total)
me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
o.modifiers.clear(); o.data = me; me.name = name
for p in me.polygons: p.use_smooth = True
me.set_sharp_from_angle(angle=.9)
z = [v.co.z for v in me.vertices]
print(f'{name}: {total} -> {len(me.polygons)} tris, z {min(z):.3f}..{max(z):.3f}')
bpy.data.libraries.write(out, {o})
