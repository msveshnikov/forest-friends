# Turns the rigged Tripo AI animals (tools/tripo/raw/<name>.glb) into game models
# (assets/models/<name>.glb) with the same conventions as tools/blender/animals.py:
# the animal faces +Y in Blender, feet at z=0, metres, one Armature with NLA tracks
# idle, walk, run, eat, sleep, jump.
#
#   blender -b --factory-startup -P tools/tripo/build_animals.py -- fox wolf bear hare squirrel hedgehog [--render DIR]
#
# Tripo's quadruped skeleton (Root, Spine_0..5, Head_0, Tail_0..2, <0|1>_<Left|Right>_Limb_0..3 and
# some unnamed helper bones) is renamed to the bone names animals.py animates, so the procedural
# animations of animals.py drive the new meshes. Poses there are rotations about the armature axes,
# so they do not depend on how Tripo oriented its bones.
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
RAW = os.path.join(HERE, "raw")
MODELS = os.path.join(ROOT, "assets", "models")

lib = {'__name__': 'animals_lib', '__file__': os.path.join(ROOT, 'tools', 'blender', 'animals.py')}
exec(open(lib['__file__'], encoding='utf-8').read(), lib)

# Size of the previous procedural models (length along Y incl. tail, height incl. ears), metres.
TARGET = {
    'fox': (1.003, 0.621), 'wolf': (1.356, 0.965), 'bear': (1.595, 1.115),
    'hare': (0.435, 0.486), 'squirrel': (0.37, 0.417), 'hedgehog': (0.377, 0.217),
}

# Tripo's bone names are not reliable (on the image-only models a neck can be called a limb and a
# tail a spine), so each animal lists which Tripo bone plays which role, read from the bone positions
# (tools/tripo/inspect_rig.py). Legs are [upper, lower, paw]; left is the animal's own left.
# Bones not listed keep their rest pose and follow their parents.
LEGS = ('fl', 'fr', 'bl', 'br')


def limbs(fl, fr, bl, br):
    out = {}
    for leg, chain in zip(LEGS, (fl, fr, bl, br)):
        for part, b in zip(('up', 'low', 'paw'), chain):
            out[b] = f'leg_{leg}_{part}'
    return out


def tripo_limb(row, side):
    return [f'{row}_{side}_Limb_{i}' for i in range(3)]


STD_LEGS = limbs(tripo_limb(0, 'Left'), tripo_limb(0, 'Right'), tripo_limb(1, 'Left'), tripo_limb(1, 'Right'))
MAPS = {
    'fox': dict(STD_LEGS, Root='root', Spine_0='hips', Spine_2='spine1', Spine_3='spine2', Spine_4='neck',
                Head_0='head', Tail_0='tail1', Tail_1='tail2', Tail_2='tail3', bone_14='ear_l', bone_16='ear_r'),
    'wolf': dict(STD_LEGS, Root='root', bone_1='hips', Spine_0='spine1', Spine_1='spine2', Head_0='neck',
                 Head_1='head', Tail_0='tail1', Tail_1='tail2', Tail_2='tail3'),
    'bear': dict(limbs(['bone_6', '0_Left_Limb_0', '0_Left_Limb_1'], ['bone_11', '0_Right_Limb_0', '0_Right_Limb_1'],
                       tripo_limb(1, 'Left'), tripo_limb(1, 'Right')),
                 Root='root', bone_28='hips', Spine_0='spine1', Spine_1='spine2', Head_0='neck', Head_1='head'),
    'squirrel': dict(limbs(['bone_17', 'bone_18', 'bone_19'], ['bone_12', 'bone_13', 'bone_14'],
                           tripo_limb(0, 'Left'), tripo_limb(1, 'Right')),
                     Root='root', **{'0_Right_Limb_0': 'spine1'}, Head_0='spine2', Head_1='neck', Head_2='head',
                     bone_9='ear_l', Head_3='ear_r', Spine_1='tail1', bone_25='tail2', bone_27='tail3'),
    'hare': dict(limbs(['0_Right_Limb_0', '0_Right_Limb_1', '0_Right_Limb_2'], tripo_limb(1, 'Right'),
                       tripo_limb(0, 'Left'), ['Spine_0', '1_Left_Limb_0']),
                 Root='root', Head_0='hips', Head_1='spine1', Head_2='neck', Head_3='head',
                 Head_4='ear_l', bone_8='ear_r', bone_17='tail1'),
    'hedgehog': dict(limbs(['bone_7', '0_Left_Limb_0', '0_Left_Limb_1'], ['bone_4', '0_Right_Limb_0', '0_Right_Limb_1'],
                           ['bone_12', '1_Left_Limb_0'], ['bone_10', '1_Right_Limb_0']),
                     Root='root', Head_0='spine1', Head_1='neck', Head_2='head'),
}

def bounds(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


SITTERS = ('hare', 'squirrel')


def belly_height(arm, meshes):
    """Lowest point of the torso between the shoulders and the hips, away from the legs."""
    bones = arm.data.bones
    y0 = (bones['leg_bl_up'].head_local.y + bones['leg_br_up'].head_local.y) / 2
    y1 = (bones['leg_fl_up'].head_local.y + bones['leg_fr_up'].head_local.y) / 2
    lo, hi = bounds(meshes)
    half = 0.12 * (hi.x - lo.x)
    zs = [(o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices
          if abs((o.matrix_world @ v.co).x) < half and min(y0, y1) < (o.matrix_world @ v.co).y < max(y0, y1)]
    return min(zs) if zs else 0.0


def sleep_pose(name, g):
    """Lying down: the body sinks until the belly rests on the ground, front paws stretched
    forward, hind legs tucked, head low and turned a little, tail wrapped to one side."""
    R = lib['R']
    sit = name in SITTERS
    drop = -max(0.0, g['belly'] - 0.01)

    def f(p):
        w = 2 * math.pi * p
        br = 0.015 * math.sin(w)
        pose = {'root': ((0, 0, 0), (0, 0, drop + g['zb'] * br * 0.5)),
                'spine1': R(0, 0, 0.1), 'spine2': R(br, 0, 0.14),
                'neck': R(-0.35, 0, 0.3), 'head': R(-0.2 + 0.5 * br, 0.08, 0.3),
                'ear_l': R(-0.35), 'ear_r': R(-0.35),
                'tail1': R(-0.25, 0, 0.55), 'tail2': R(0, 0, 0.6), 'tail3': R(0, 0, 0.5)}
        for leg in ('fl', 'fr'):
            pose.update({f'leg_{leg}_up': R(0.6 if sit else 1.25), f'leg_{leg}_low': R(0.1), f'leg_{leg}_paw': R(0.2)})
        if not sit:
            for leg, side in (('bl', 1), ('br', -1)):
                pose.update({f'leg_{leg}_up': R(0.9, 0, 0.12 * side), f'leg_{leg}_low': R(-1.5), f'leg_{leg}_paw': R(0.9)})
        if name == 'squirrel':
            pose.update({'tail1': R(-0.5, 0, 0.35), 'tail2': R(-0.2, 0, 0.3), 'tail3': R(0, 0, 0.2)})
        return pose
    return f


def build(name, render_dir=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, f"{name}.glb"))
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    for o in list(bpy.data.objects):
        if o != arm and o not in meshes:
            bpy.data.objects.remove(o, do_unlink=True)

    roles = MAPS[name]
    for b in list(arm.data.bones):
        short = b.name.split('::')[-1]
        b.name = roles.get(short, 'x_' + short)
    missing = [r for r in roles.values() if r not in arm.data.bones]
    assert not missing, missing

    # Tripo puts the animal along +X or +Y; ours face +Y. Decide from the root and head bones.
    hd = arm.matrix_world @ arm.data.bones['head'].head_local
    rt = arm.matrix_world @ arm.data.bones['root'].head_local
    fwd = (hd - rt)
    rot = Matrix.Rotation(math.pi / 2 - math.atan2(fwd.y, fwd.x), 4, 'Z')
    arm.matrix_world = rot @ arm.matrix_world
    bpy.context.view_layer.update()
    lo, hi = bounds(meshes)
    L, H = hi.y - lo.y, hi.z - lo.z
    tl, th = TARGET[name]
    s = ((tl / L) * (th / H)) ** 0.5
    arm.matrix_world = Matrix.Translation(Vector((0, 0, -lo.z * s))) @ Matrix.Diagonal((s, s, s, 1)) @ \
        Matrix.Translation(Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, 0))) @ arm.matrix_world
    bpy.context.view_layer.update()

    # Bake the object transforms into the armature rest pose and the mesh.
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    for o in [arm] + meshes:
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in meshes:
        o.parent = arm
        for m in o.modifiers:
            if m.type == 'ARMATURE':
                m.object = arm
        for ca in list(o.data.color_attributes):
            o.data.color_attributes.remove(ca)
        o.name = name
    arm.name = 'Armature'
    arm.data.name = f'{name}_armature'

    if arm.animation_data:
        arm.animation_data_clear()
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)

    P = dict(lib['SPECIES'][name])
    zb = (arm.data.bones['leg_bl_up'].head_local.z + arm.data.bones['leg_br_up'].head_local.z) / 2
    P['L'] = min(P['L'], 0.6 * zb)
    P['rz'] = min(P['rz'], 0.5 * zb)
    g = {'zb': zb, 'tail': 'tail1' in arm.data.bones}
    lib['SPECIES'][name] = P
    bpy.context.view_layer.objects.active = arm
    g['belly'] = belly_height(arm, meshes)
    for an, length, fn in lib['anims'](name, P, g):
        if an == 'sleep':
            fn = sleep_pose(name, g)
        lib['make_action'](arm, an, length, fn, step=2)
    lib['apply_pose'](arm, {})
    bpy.context.scene.frame_set(1)

    mesh = meshes[0]
    lo, hi = bounds(meshes)
    info = dict(name=name, tris=sum(lib['tri_count'](o) for o in meshes), scale=round(s, 3),
                size=tuple(round(x, 3) for x in (hi - lo)), bones=len(arm.data.bones),
                ears=[b.name for b in arm.data.bones if b.name.startswith('ear')],
                actions=[t.name for t in arm.animation_data.nla_tracks])
    export(os.path.join(MODELS, f"{name}.glb"), arm)
    if render_dir:
        os.makedirs(render_dir, exist_ok=True)
        lib['render_previews'](name, arm, mesh, g, render_dir)
    return info


def export(path, arm):
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    for c in arm.children_recursive:
        c.select_set(True)
    bpy.context.view_layer.objects.active = arm
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
              export_animations=True, export_animation_mode='NLA_TRACKS', export_skins=True,
              export_force_sampling=True, export_reset_pose_bones=True, export_optimize_animation_size=False,
              export_image_format='JPEG', export_jpeg_quality=90)
    props = bpy.ops.export_scene.gltf.get_rna_type().properties
    kw = {k: v for k, v in kw.items() if k in props or k == 'filepath'}
    bpy.ops.export_scene.gltf(**kw)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    outdir = argv[argv.index('--render') + 1] if '--render' in argv else None
    names = [a for a in argv if a in TARGET] or list(TARGET)
    for nm in names:
        print("ANIMAL", build(nm, outdir))
