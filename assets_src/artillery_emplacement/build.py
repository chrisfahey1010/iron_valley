#!/usr/bin/env python3
"""Build the Iron Valley WWII 10.5 cm leFH 18/36-style howitzer.

Outputs:
  assets_src/artillery_emplacement/artillery_emplacement.blend
  public/models/artillery_emplacement.glb

Authoring convention (Blender is Z-up, export_yup=True):
  - Blender X = game X (left/right)
  - Blender Y = -game forward (with export_yup, glTF forward +Z = Blender -Y)
  - Blender Z = up

Origin at the ground-centre of the artillery's footprint. The whole vehicle is
grey/olive-grey, matching the Panzer IV. A `Artillery_GunPivot` empty sits at
the bore axis; it owns the breech, barrel and muzzle brake. A dead state can
rotate that pivot downward and darken the meshes without re-exporting.
"""
import bpy
import math
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(SCRIPT_DIR, '..', '..'))
BLEND_OUT = os.path.join(SCRIPT_DIR, 'artillery_emplacement.blend')
GLB_OUT = os.path.join(PROJECT, 'public', 'models', 'artillery_emplacement.glb')

BARREL_ANGLE_DEG = 58.0  # high-angle elevation
BARREL_LENGTH = 2.75
MARK_Z = 0.62
PIVOT = (0.0, 0.02, 1.18)

bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, color, rough=0.78, metal=0.20):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*color, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    try:
        m.use_backface_culling = False
    except Exception:
        pass
    return m

M_HULL = mat('Artillery_Grey', (0.18, 0.21, 0.165), 0.84, 0.12)
M_DARK = mat('Artillery_Dark', (0.13, 0.15, 0.12), 0.90, 0.08)
M_METAL = mat('Artillery_Metal', (0.26, 0.27, 0.25), 0.58, 0.48)
M_WOOD = mat('Artillery_Trailwood', (0.19, 0.15, 0.11), 0.88, 0.02)
M_TIRE = mat('Artillery_Tire', (0.08, 0.08, 0.075), 0.95, 0.05)

def flat_shade(o):
    for p in o.data.polygons:
        p.use_smooth = False

def box(name, loc, size, material, rot=None, parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    if rot:
        o.rotation_euler = rot
    o.data.materials.append(material)
    if bevel:
        bpy.ops.object.modifier_add(type='BEVEL')
        o.modifiers.get('Bevel').width = bevel
        o.modifiers.get('Bevel').segments = 2
        bpy.ops.object.modifier_apply(modifier='Bevel')
    flat_shade(o)
    if parent:
        o.parent = parent
    return o

def cyl(name, loc, radius, depth, material, axis='z', segments=12, parent=None, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segments, radius=radius, depth=depth, location=loc)
    o = bpy.context.active_object
    o.name = name
    if axis == 'x':
        o.rotation_euler = (0, math.radians(90), 0)
    elif axis == 'y':
        o.rotation_euler = (math.radians(90), 0, 0)
    if rot:
        o.rotation_euler = rot
    o.data.materials.append(material)
    flat_shade(o)
    if parent:
        o.parent = parent
    return o

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    if parent:
        o.parent = parent
    bpy.context.collection.objects.link(o)
    o.empty_display_type = 'PLAIN_AXES'
    o.empty_display_size = 0.2
    return o

root = empty('Artillery_Root', (0, 0, 0))

# Trails extending rearward (+Y in Blender, game -Z); splayed left/right.
for side, sign in (('L', 1), ('R', -1)):
    box(f'Artillery_Trail_{side}', (sign * 0.76, 1.72, 0.31), (0.28, 3.45, 0.25), M_WOOD,
        rot=(0, 0, sign * math.radians(7.0)), parent=root, bevel=0.045)
    box(f'Artillery_Trail_{side}_Inside', (sign * 0.57, 1.80, 0.53), (0.12, 2.75, 0.16), M_DARK,
        rot=(0, 0, sign * math.radians(7.0)), parent=root)
    box(f'Artillery_Spade_{side}', (sign * 1.38, 3.43, 0.18), (0.75, 0.26, 0.34), M_DARK,
        rot=(0, 0, sign * math.radians(7.0)), parent=root, bevel=0.055)
    cyl(f'Artillery_Wheel_{side}', (sign * 1.26, 0.38, 0.55), 0.55, 0.31, M_TIRE,
        axis='x', segments=18, parent=root)
    cyl(f'Artillery_Rim_{side}', (sign * 1.26, 0.38, 0.55), 0.34, 0.34, M_METAL,
        axis='x', segments=14, parent=root)
    cyl(f'Artillery_Hub_{side}', (sign * 1.26, 0.38, 0.55), 0.15, 0.38, M_DARK,
        axis='x', segments=10, parent=root)

# Axle and central breech pedestal.
box('Artillery_Axle', (0, 0.38, 0.50), (2.50, 0.24, 0.24), M_METAL, parent=root)
box('Artillery_Pedestal', (0, 0.12, 0.56), (1.72, 1.48, 0.64), M_HULL, parent=root, bevel=0.12)
box('Artillery_PedestalRib', (0, 0.12, 0.92), (1.36, 1.08, 0.22), M_DARK, parent=root, bevel=0.05)
box('Artillery_BreechBase', (0, 0.34, 0.98), (0.90, 0.86, 0.48), M_DARK, parent=root, bevel=0.065)

# Gun pivot. Barrel points toward Blender -Y (game +Z) and upward.
gun_pivot = empty('Artillery_GunPivot', PIVOT, parent=root)
barrel_tilt = math.radians(BARREL_ANGLE_DEG)
barrel_rot_x = math.radians(90.0 - BARREL_ANGLE_DEG)
z_dir = (0.0, -math.cos(barrel_tilt), math.sin(barrel_tilt))

def along(t, delta_z=0.0):
    return (0.0, z_dir[1] * t, delta_z + z_dir[2] * t)

def along_x(x, t, delta_z=0.0):
    return (x, z_dir[1] * t, delta_z + z_dir[2] * t)

barrel_half_lower = BARREL_LENGTH * 0.29
barrel_half_upper = BARREL_LENGTH * 0.23
lower_len = barrel_half_lower * 2
upper_len = barrel_half_upper * 2
lower_center = along(barrel_half_lower, 0.02)
upper_center = along(lower_len + upper_len * 0.5, 0.02)

# breech housing and crown
box('Artillery_Breech', (0, 0.03, 0.02), (0.78, 0.94, 0.52), M_DARK,
    parent=gun_pivot, bevel=0.065)
box('Artillery_BreechTop', (0, -0.035, 0.31), (0.50, 0.66, 0.22), M_HULL,
    parent=gun_pivot, bevel=0.035)
box('Artillery_Cradle', (0, 0.12, -0.20), (1.18, 0.36, 0.20), M_DARK,
    parent=gun_pivot, bevel=0.03)

# trunnions / bearings
cyl('Artillery_TrunnionL', (-0.46, 0.02, 0.04), 0.14, 0.22, M_METAL,
    axis='x', segments=12, parent=gun_pivot)
cyl('Artillery_TrunnionR', (0.46, 0.02, 0.04), 0.14, 0.22, M_METAL,
    axis='x', segments=12, parent=gun_pivot)

# recoil guard (two short angled struts behind the housing)
cyl('Artillery_RecoilL', along_x(-0.15, 0.39, 0.09), 0.10, 0.44, M_METAL,
    segments=10, parent=gun_pivot, rot=(barrel_rot_x, 0, 0))
cyl('Artillery_RecoilR', along_x(0.15, 0.39, 0.09), 0.10, 0.44, M_METAL,
    segments=10, parent=gun_pivot, rot=(barrel_rot_x, 0, 0))

# chamber and coherent tapered barrel
cyl('Artillery_Chamber', along(0.22, 0.04), 0.27, 0.42, M_METAL,
    segments=14, parent=gun_pivot, rot=(barrel_rot_x, 0, 0))
cyl('Artillery_BarrelLower', lower_center, 0.21, lower_len, M_HULL,
    segments=16, parent=gun_pivot, rot=(barrel_rot_x, 0, 0))
cyl('Artillery_BarrelUpper', upper_center, 0.13, upper_len, M_HULL,
    segments=16, parent=gun_pivot, rot=(barrel_rot_x, 0, 0))
cyl('Artillery_BarrelCollar', along(lower_len * 0.82, 0.02), 0.26, 0.20, M_DARK,
    segments=16, parent=gun_pivot, rot=(barrel_rot_x, 0, 0))
cyl('Artillery_BarrelBand', along(lower_len + upper_len * 0.58, 0.02), 0.19, 0.13, M_DARK,
    segments=16, parent=gun_pivot, rot=(barrel_rot_x, 0, 0))
cyl('Artillery_Muzzle', along(BARREL_LENGTH + 0.05, 0.06), 0.26, 0.38, M_METAL,
    segments=14, parent=gun_pivot, rot=(barrel_rot_x, 0, 0))
cyl('Artillery_MuzzleCrown', along(BARREL_LENGTH + 0.23, 0.06), 0.19, 0.16, M_DARK,
    segments=14, parent=gun_pivot, rot=(barrel_rot_x, 0, 0))

# Sight/fire table on the pedestal rear.
box('Artillery_FireTable', (0.0, 0.73, 1.06), (0.56, 0.20, 0.20), M_METAL, parent=root, bevel=0.025)
box('Artillery_Sight', (0.0, 0.62, 1.33), (0.13, 0.22, 0.24), M_METAL, parent=root)

for obj in list(bpy.data.objects):
    obj.select_set(True)

bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
bpy.ops.export_scene.gltf(
    filepath=GLB_OUT,
    export_format='GLB',
    use_selection=False,
    export_apply=False,
    export_yup=True,
)
print('Saved', BLEND_OUT)
print('Saved', GLB_OUT)
