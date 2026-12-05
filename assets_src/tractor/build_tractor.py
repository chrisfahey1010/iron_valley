#!/usr/bin/env python3
"""Build the Iron Valley 1930s-40s European farm tractor.

Outputs:
  assets_src/tractor/tractor.blend
  public/models/tractor.glb

Authoring convention (Blender is Z-up, export_yup=True):
  - Blender X = game X (left/right)
  - Blender Y = -game forward (with export_yup, glTF forward +Z = Blender -Y)
  - Blender Z = up

Origin at the ground-centre of the tractor's footprint. Olive body, black
tires, steel rims — a vintage European farm tractor silhouette. Flat-shaded,
low-poly, consistent with the other Blender-built assets in this repo.
The whole vehicle is one `Tractor_Root` empty; the `Tractor_Tilt` group can
be darkened and tilted in-engine on destruction without re-exporting.
"""
import bpy
import math
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(SCRIPT_DIR, '..', '..'))
BLEND_OUT = os.path.join(SCRIPT_DIR, 'tractor.blend')
GLB_OUT = os.path.join(PROJECT, 'public', 'models', 'tractor.glb')

bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, color, rough=0.72, metal=0.15):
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

M_BODY = mat('Tractor_Olive', (0.24, 0.29, 0.16), 0.74, 0.12)   # olive drab
M_DARK = mat('Tractor_Dark', (0.13, 0.13, 0.11), 0.88, 0.08)
M_METAL = mat('Tractor_Steel', (0.52, 0.52, 0.50), 0.45, 0.62)
M_TIRE = mat('Tractor_Tire', (0.09, 0.09, 0.085), 0.96, 0.03)
M_SEAT = mat('Tractor_Seat', (0.20, 0.15, 0.10), 0.85, 0.04)
M_GLASS = mat('Tractor_Lamp', (0.85, 0.78, 0.55), 0.30, 0.10)

def flat_shade(o):
    for p in o.data.polygons:
        p.use_smooth = False

def box(name, loc, size, material, rot=None, parent=None, bevel=0.0, segments=1):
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
        o.modifiers.get('Bevel').segments = segments
        bpy.ops.object.modifier_apply(modifier='Bevel')
    flat_shade(o)
    if parent:
        o.parent = parent
    return o

def cyl(name, loc, radius, depth, material, axis='z', segments=14, parent=None, rot=None):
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

def torus(name, loc, radius, tube, material, segments=18, parent=None, rot=None, major=14):
    bpy.ops.mesh.primitive_torus_add(major_segments=major, minor_segments=segments,
                                     major_radius=radius, minor_radius=tube, location=loc)
    o = bpy.context.active_object
    o.name = name
    if rot:
        o.rotation_euler = rot
    o.data.materials.append(material)
    flat_shade(o)
    if parent:
        o.parent = parent
    return o

def wheel(name, loc, outer_r, tube, rim_r, rim_depth, spokes):
    """Wheel with axle along X. `loc` is the axle centre in Blender coords."""
    grp = bpy.data.objects.new(name + '_Grp', None)
    grp.location = loc
    bpy.context.collection.objects.link(grp)
    # Tire: torus ring in the YZ plane (normal along X)
    torus(name + '_Tire', (0, 0, 0), outer_r - tube / 2, tube, M_TIRE,
          segments=16, parent=grp, rot=(0, math.radians(90), 0), major=22)
    # Spokes: full-length thin cylinders through the centre, in the YZ plane
    for i in range(spokes):
        ang = math.radians(i * (180.0 / spokes))
        cyl(name + f'_Spoke_{i}', (0, 0, 0), 0.045, (rim_r * 2.0), M_METAL,
            axis='z', segments=6, parent=grp, rot=(ang, 0, 0))
    # Rim ring (short cylinder, hole via two side rings faked by rim + hub)
    cyl(name + '_Rim', (0, 0, 0), rim_r, rim_depth * 0.85, M_METAL,
        axis='x', segments=20, parent=grp)
    # Hub
    cyl(name + '_Hub', (0, 0, 0), rim_r * 0.32, rim_depth * 1.35, M_DARK,
        axis='x', segments=12, parent=grp)
    # Tire lugs: small boxes around the outer band (visual tread)
    for i in range(10):
        ang = math.radians(i * 36.0)
        ly = math.sin(ang) * (outer_r - tube * 0.35)
        lz = math.cos(ang) * (outer_r - tube * 0.35)
        box(name + f'_Lug_{i}', (0, ly, lz), (0.34, 0.17, 0.11), M_TIRE,
            rot=(ang, 0, 0), parent=grp)
    return grp

root = bpy.data.objects.new('Tractor_Root', None)
root.location = (0, 0, 0)
bpy.context.collection.objects.link(root)

# ---------------- Body / frame ----------------
# Frame: low chassis beam
box('Tractor_Frame', (0, 0.12, 0.70), (0.82, 2.45, 0.26), M_DARK, parent=root, bevel=0.04)

# Rear axle + differential
cyl('Tractor_Axle_R', (0, 0.78, 0.78), 0.10, 1.72, M_METAL, axis='x', segments=10, parent=root)
box('Tractor_Diff', (0, 0.78, 0.70), (0.50, 0.46, 0.44), M_DARK, parent=root, bevel=0.08)

# Front axle (lighter, slightly forward)
box('Tractor_Front_Axle', (0, -1.02, 0.52), (1.62, 0.16, 0.14), M_METAL, parent=root)

# Front weight block at nose
box('Tractor_Weight', (0, -1.32, 0.62), (0.62, 0.26, 0.46), M_DARK, parent=root, bevel=0.05)

# Hood (nose toward -Y): low, tapered-ish box with bevel
box('Tractor_Hood', (0, -0.62, 1.06), (0.62, 1.34, 0.46), M_BODY, parent=root, bevel=0.18, segments=3)
# Hood top spine (raised intake line)
box('Tractor_HoodTop', (0, -0.66, 1.32), (0.30, 1.10, 0.12), M_BODY, parent=root, bevel=0.04)
# Grille at the nose
box('Tractor_Grille', (0, -1.34, 0.94), (0.52, 0.12, 0.48), M_DARK, parent=root, bevel=0.02)
for i in range(4):
    box(f'Tractor_Grille_Slat_{i}', (0, -1.405, 0.80 + i * 0.10), (0.46, 0.03, 0.045), M_METAL, parent=root)

# Headlamps (small steel pod on the hood front edge)
for sx in (-0.24, 0.24):
    cyl(f'Tractor_Lamp_{sx:+.2f}', (sx, -1.30, 1.30), 0.075, 0.16, M_METAL, axis='y', segments=10, parent=root)
    cyl(f'Tractor_LampLens_{sx:+.2f}', (sx, -1.39, 1.30), 0.065, 0.03, M_GLASS, axis='y', segments=10, parent=root)

# Exhaust stack: tall slim vertical pipe with a flared cap
box('Tractor_Muffler', (0.26, -0.66, 1.38), (0.20, 0.52, 0.22), M_DARK, parent=root, bevel=0.04)
cyl('Tractor_Exhaust', (0.26, -0.66, 1.85), 0.055, 0.72, M_DARK, segments=10, parent=root)
cyl('Tractor_Exhaust_Cap', (0.26, -0.66, 2.26), 0.085, 0.12, M_DARK, segments=10, parent=root, rot=(math.radians(12), 0, 0))

# Seat post + seat + backrest
cyl('Tractor_SeatPost', (0, 0.44, 0.95), 0.08, 0.50, M_METAL, segments=8, parent=root)
box('Tractor_Seat', (0, 0.44, 1.22), (0.46, 0.42, 0.09), M_SEAT, parent=root, bevel=0.03)
box('Tractor_SeatBack', (0, 0.66, 1.46), (0.46, 0.08, 0.44), M_SEAT, parent=root, bevel=0.03, rot=(math.radians(-8), 0, 0))
box('Tractor_SeatBack_Bar', (0, 0.62, 1.30), (0.10, 0.05, 0.30), M_METAL, parent=root)

# Foot plate / treadle
box('Tractor_FootPlate', (0, 0.02, 0.88), (0.92, 0.52, 0.06), M_DARK, parent=root)
box('Tractor_FootArm', (0, -0.12, 0.92), (0.07, 0.30, 0.10), M_METAL, parent=root)

# Steering column + wheel
cyl('Tractor_SteerCol', (0, 0.16, 1.30), 0.045, 0.54, M_METAL, segments=8, parent=root, rot=(math.radians(58), 0, 0))
torus('Tractor_SteerWheel', (0, 0.34, 1.52), 0.19, 0.026, M_DARK,
      segments=14, parent=root, rot=(math.radians(58), 0, 0), major=20)
cyl('Tractor_SteerHub', (0, 0.34, 1.52), 0.045, 0.08, M_METAL, segments=8, parent=root, rot=(math.radians(58), 0, 0))

# Rear fenders (arched: several raked thin panels over each rear wheel)
for sx in (-0.98, 0.98):
    for i in range(7):
        a = math.radians(-62 + i * (124.0 / 6))  # -62 (nose side) .. +62 (rear side)
        fw = -math.sin(a) * 0.95
        fz = math.cos(a) * 0.95
        box(f'Tractor_Fender_{sx:+.2f}_{i}', (sx, 0.78 + fw, 0.78 + fz), (0.34, 0.34, 0.06), M_BODY,
            parent=root, bevel=0.02, rot=(a, 0, 0))

# Front weight / hood badge
box('Tractor_Badge', (0, -1.045, 1.24), (0.10, 0.04, 0.16), M_METAL, parent=root)

# ---------------- Wheels ----------------
# Rear wheels (large): outer radius 0.78
wheel('Tractor_RearWheel_L', (-1.00, 0.78, 0.78), 0.78, 0.24, 0.44, 0.30, 9)
wheel('Tractor_RearWheel_R', (+1.00, 0.78, 0.78), 0.78, 0.24, 0.44, 0.30, 9)
for name in ('Tractor_RearWheel_L_Grp', 'Tractor_RearWheel_R_Grp'):
    bpy.data.objects[name].parent = root
# Front wheels (smaller): outer radius 0.50
wheel('Tractor_FrontWheel_L', (-0.88, -1.02, 0.50), 0.50, 0.17, 0.27, 0.22, 8)
wheel('Tractor_FrontWheel_R', (+0.88, -1.02, 0.50), 0.50, 0.17, 0.27, 0.22, 8)
for name in ('Tractor_FrontWheel_L_Grp', 'Tractor_FrontWheel_R_Grp'):
    bpy.data.objects[name].parent = root

# All wheel groups already parented; orphan-check
# (wheel() created groups as linked objects; we parented them to root)

# ---------------- Export ----------------
for o in [root]:
    o.select_set(True)
bpy.ops.object.select_all(action='DESELECT')
root.select_set(True)
bpy.context.view_layer.objects.active = root

for name in ('Tractor_WheelGroups_fix',):
    pass

# Clean up the empty helper groups into a single join-free export:
# keep root as-is; ensure all descendant meshes are linked.
for o in bpy.data.objects:
    if o.type == 'EMPTY' and o.name != 'Tractor_Root':
        o.hide_viewport = False

bpy.ops.export_scene.gltf(
    filepath=GLB_OUT,
    export_format='GLB',
    export_apply=False,
    export_yup=True,
    export_materials='EXPORT',
    export_lights=False,
    use_selection=False,
)

bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print('Exported tractor GLB ->', GLB_OUT)
print('Saved blend ->', BLEND_OUT)
