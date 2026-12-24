"""Task 20: still render of the current temple for the Help legend page.

Reads Blender/NimortalCarved.blend (never saves it), renders the saved
CameraRender view with Cycles (CUDA) and writes app/images/help/legend.webp.

Run (repository root, Blender closed):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup Blender/NimortalCarved.blend \
      --python Blender/tools/render_help.py -- [samples]
"""
import os
import sys

import bpy

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(args[0]) if args else 96
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "app", "images", "help", "legend.webp")

sc = bpy.context.scene
sc.camera = bpy.data.objects["CameraRender"]
sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "CUDA"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "CUDA"
sc.cycles.device = "GPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "WEBP"
sc.render.image_settings.quality = 88
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("WROTE", OUT)
