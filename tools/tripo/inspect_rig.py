# blender -b --factory-startup -P tools/tripo/inspect_rig.py -- tools/tripo/raw/fox.glb
import sys
import bpy

path = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
for o in bpy.data.objects:
    print("OBJ", o.name, o.type, tuple(round(x, 3) for x in o.location), tuple(round(x, 3) for x in o.rotation_euler),
          tuple(round(x, 3) for x in o.scale), o.parent.name if o.parent else None, tuple(round(x, 3) for x in o.dimensions))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mw = arm.matrix_world


def walk(b, d=0):
    h, t = mw @ b.head_local, mw @ b.tail_local
    print("BONE", "  " * d + b.name, tuple(round(x, 3) for x in h), tuple(round(x, 3) for x in t))
    for c in b.children:
        walk(c, d + 1)


for b in arm.data.bones:
    if b.parent is None:
        walk(b)
me = next(o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm)
print("TRIS", sum(len(p.vertices) - 2 for p in me.data.polygons), "VG", len(me.vertex_groups),
      "MATS", [m.name for m in me.data.materials])
