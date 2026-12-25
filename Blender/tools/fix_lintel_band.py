"""Paints the back of the lintel top and the floor of the niche behind the Guardian (Task 24, 2026-12-25).

blender -b --factory-startup --python Blender/tools/fix_lintel_band.py

Both surfaces lie at the same height, so the bake gives them no light: a black band behind the
bust. They get the same shaded sandstone, copied from the lit front of the lintel. Only these two
places of app/textures/templeMaterial.png change. Run it once after every bake of the temple
(bake_carved.py), which overwrites the texture.
"""
import bpy, os
import numpy as np

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'app', 'textures', 'templeMaterial.png')
# world x and z (Godot) at the two ends, and the uv rectangle of each surface (v from the top), from temple_carved.obj
LINTEL = ((6.34, 7.86), (-1.78, 1.78), (.3946, .4593), (.3298, .4815))
NICHE = ((6.14, 7.218), (-1.45, 1.45), (.3185, .3644), (.1112, .2348))
LIT = (7.26, 7.32)              # the baked picture is good in front of this; soft change in between
PATCH = (447, 468, 345, 383)    # clean lit stone on the lintel: x0, x1, y0, y1 in pixels
SCALE = 43.6                    # pixels per world unit
BACK, FRONT = .50, .95          # shade at the wall of the niche and at the lit part

im = bpy.data.images.load(os.path.abspath(PATH)); n = im.size[0]
a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[::-1].copy()
x0, x1, y0, y1 = PATCH; patch = a[y0:y1, x0:x1, :3].copy()


def mirror(i, size):
    i = np.abs(i.astype(int)) % (2 * size); return np.where(i < size, i, 2 * size - 1 - i)


for (xa, xb), (za, zb), (ua, ub), (va, vb) in (LINTEL, NICHE):
    px = np.arange(int(ua * n) - 2, int(ub * n) + 3); py = np.arange(int(va * n) - 2, int(vb * n) + 3)
    X, Y = np.meshgrid(px, py)
    x = xa + ((X + .5) / n - ua) / (ub - ua) * (xb - xa); z = za + ((Y + .5) / n - va) / (vb - va) * (zb - za)
    stone = patch[mirror(np.floor((z + 5) * SCALE), y1 - y0), mirror(np.floor((x - 5) * SCALE), x1 - x0)]
    t = np.clip((x - 6.14) / (LIT[1] - 6.14), 0, 1); shade = BACK + (FRONT - BACK) * t * t * (3 - 2 * t)
    keep = np.clip((x - LIT[0]) / (LIT[1] - LIT[0]), 0, 1)[..., None] if xb > LIT[1] else 0.0
    a[Y, X, :3] = a[Y, X, :3] * keep + stone * shade[..., None] * (1 - keep)
im.pixels.foreach_set(a[::-1].ravel()); im.filepath_raw = os.path.abspath(PATH); im.file_format = 'PNG'; im.save()
print('painted', PATH)
