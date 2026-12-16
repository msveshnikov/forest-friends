# blender -b --factory-startup -P tools/tripo/measure_old.py
# Prints the size (Blender axes, +Y forward, Z up) of each current animal mesh.
import os
import bpy
from mathutils import Vector

MODELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "models")
for name in ("fox", "wolf", "bear", "hare", "squirrel", "hedgehog"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, f"{name}.glb"))
    pts = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.parent and o.parent.type == 'ARMATURE':
            pts += [o.matrix_world @ v.co for v in o.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    print("SIZE", name, tuple(round(x, 3) for x in lo), tuple(round(x, 3) for x in hi),
          "bones", len(arm.data.bones), [a.name for a in bpy.data.actions])
