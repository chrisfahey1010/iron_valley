#!/usr/bin/env python3
"""Build the Iron Valley low-poly Gothic stone cathedral.

Outputs:
  assets_src/cathedral/cathedral.blend   (editable source)
  public/models/cathedral.glb            (game asset, ~23m long x 13m wide, origin at ground center)

Run:
  ~/.local/bin/blender --background --factory-startup --disable-autoexec \
    --offline-mode --threads 6 --python-exit-code 1 --python build.py
"""
import bpy
import math
import os

WALL_H = 8.6
RIDGE_H = 12.8
TOWER_H = 16.0
TOWER_RIDGE_H = 21.5
TOWER_HALF = 2.5
TOWER_X = 8.9
TOWER_Z = 3.55
NARROW_W = 10.5
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(SCRIPT_DIR, '..', '..'))
BLEND_OUT = os.path.join(SCRIPT_DIR, 'cathedral.blend')
GLB_OUT = os.path.join(PROJECT, 'public', 'models', 'cathedral.glb')

STONE = (0.78, 0.74, 0.66, 1.0)
STONE_DARK = (0.56, 0.52, 0.47, 1.0)
ROOF = (0.22, 0.24, 0.30, 1.0)
ROOF_LIGHT = (0.32, 0.34, 0.42, 1.0)
DARK = (0.09, 0.09, 0.12, 1.0)
GLASS = (0.55, 0.75, 0.85, 1.0)
GOLD = (0.85, 0.70, 0.30, 1.0)

bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, color, rough=0.85, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metallic
    try:
        m.use_backface_culling = False
    except Exception:
        pass
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    return m

stone_mat = mat('Stone', STONE)
stone_dark_mat = mat('StoneDark', STONE_DARK)
roof_mat = mat('Slate', ROOF, 0.8)
roof_light_mat = mat('SlateLight', ROOF_LIGHT, 0.8)
dark_mat = mat('Dark', DARK, 0.5)
glass_mat = mat('RoseGlass', GLASS, 0.35)
gold_mat = mat('Gold', GOLD, 0.45, 0.55)

def flat(obj):
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj

def make_mesh(name, verts, faces, material):
    bm = bpy.data.meshes.new(name + 'Mesh')
    bm.from_pydata(verts, [], faces)
    bm.update()
    obj = bpy.data.objects.new(name, bm)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return flat(obj)

def box(cx, cy, cz_bottom, sx, sy, sz, material):
    # sx along x, sy along z, sz along y; (cx, cy) is footprint center
    x0, x1 = cx - sx/2, cx + sx/2
    y0, y1 = cy - sy/2, cy + sy/2
    z0, z1 = cz_bottom, cz_bottom + sz
    verts = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
             (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    faces = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(2,3,7,6),(1,5,6,2),(0,3,7,4)]
    return make_mesh(name_of(), verts, faces, material)

_counter = [0]
def name_of():
    _counter[0] += 1
    return f'Box{_counter[0]}'

def gable_prism(name, cx, cy, base_z, length, rise, half_span, material):
    x0, x1 = cx - length/2, cx + length/2
    verts = [
        (x0, cy - half_span, base_z), (x1, cy - half_span, base_z),
        (x1, cy + half_span, base_z), (x0, cy + half_span, base_z),
        (x0, cy, base_z + rise), (x1, cy, base_z + rise),
    ]
    faces = [
        (0, 1, 5, 4),
        (2, 3, 4, 5),
        (0, 3, 4),
        (1, 2, 5),
    ]
    return make_mesh(name, verts, faces, material)

def pyramid(name, cx, cy, base_z, half_w, height, material, vertices=4):
    verts = []
    faces = []
    if vertices == 4:
        offs = [(-half_w, -half_w), (half_w, -half_w), (half_w, half_w), (-half_w, half_w)]
        for dx, dy in offs:
            verts.append((cx + dx, cy + dy, base_z))
    else:
        for i in range(vertices):
            ang = (i / vertices) * 2 * math.pi
            verts.append((cx + math.cos(ang) * half_w, cy + math.sin(ang) * half_w, base_z))
    apex = len(verts)
    verts.append((cx, cy, base_z + height))
    n = len(verts) - 1
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, apex))
    faces.append(tuple(reversed(list(range(n)))))
    return make_mesh(name, verts, faces, material)

def arc_wall(name, cx, cy, base_z, radius, height, material, steps=16, start_ang=0, arc=2*math.pi):
    verts = []
    faces = []
    for i in range(steps + 1):
        ang = start_ang + arc * (i / steps)
        verts.append((cx + math.cos(ang) * radius, cy + math.sin(ang) * radius, base_z))
    for i in range(steps + 1):
        ang = start_ang + arc * (i / steps)
        verts.append((cx + math.cos(ang) * radius, cy + math.sin(ang) * radius, base_z + height))
    for i in range(steps):
        faces.append((i, i + 1, i + 1 + steps + 1, i + steps + 1))
    return make_mesh(name, verts, faces, material)

def flat_disc(name, cx, cy, cz, radius, material, thickness=0.16, vertices=20):
    # disc facing ±x, centered (cx, cy, cz)
    n = vertices
    verts = []
    faces = []
    for i in range(n):
        ang = (i / n) * 2 * math.pi
        verts.append((cx - thickness/2, cy + math.cos(ang) * radius, cz + math.sin(ang) * radius))
    for i in range(n):
        ang = (i / n) * 2 * math.pi
        verts.append((cx + thickness/2, cy + math.cos(ang) * radius, cz + math.sin(ang) * radius))
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    faces.append(tuple(reversed(list(range(n)))))
    faces.append(tuple(range(n, 2 * n)))
    return make_mesh(name, verts, faces, material)

def triangle_slab(name, x, cy, z_base, half_span, rise, material):
    verts = [(x, cy - half_span, z_base), (x, cy + half_span, z_base), (x, cy, z_base + rise)]
    faces = [(0, 1, 2)]
    return make_mesh(name, verts, faces, material)

# ---------- Nave ----------
nave_x0, nave_x1 = -7.5, 6.5
nave_cx = (nave_x0 + nave_x1) / 2
nave_len = nave_x1 - nave_x0

box(nave_cx, 0, 0.0, nave_len + 0.6, NARROW_W + 0.6, 0.7, stone_dark_mat)       # plinth
box(nave_cx, 0, 0.35, nave_len, NARROW_W, WALL_H, stone_mat)                    # walls
box(nave_cx, 0, WALL_H + 0.30, nave_len + 0.4, NARROW_W + 0.4, 0.45, stone_dark_mat)  # frieze band
gable_prism('NaveRoof', nave_cx, 0, WALL_H + 0.35, nave_len + 0.8, RIDGE_H - WALL_H - 0.35,
            NARROW_W / 2 + 0.45, roof_mat)
box(nave_cx, 0, RIDGE_H + 0.02, nave_len + 0.8, 0.6, 0.4, roof_light_mat)        # ridge cap

# ---------- Apse (back) ----------
apse_x = -7.5
arc_wall('ApseWall', apse_x, 0, 0.35, 5.25, WALL_H, stone_mat, steps=18,
         start_ang=math.pi / 2, arc=math.pi)  # rear half of disc
pyramid('ApseRoof', apse_x, 0, WALL_H + 0.35, 5.45, RIDGE_H - WALL_H - 0.35, roof_mat, vertices=18)
flat_disc('ApseRose', apse_x - 5.3, 0, 5.15, 1.5, glass_mat, thickness=0.18, vertices=22)
flat_disc('ApseRoseHub', apse_x - 5.32, 0, 5.15, 0.4, gold_mat, thickness=0.2, vertices=12)
box(apse_x - 5.12, 0, 0.35, 0.15, 0.35, WALL_H, stone_dark_mat)                  # seam

# ---------- Twin towers (front) ----------
for side in (-1, 1):
    tz = side * TOWER_Z
    box(TOWER_X, tz, 0.35, TOWER_HALF * 2, TOWER_HALF * 2, TOWER_H, stone_mat)   # shaft
    box(TOWER_X, tz, 0.35, TOWER_HALF * 2 + 0.7, TOWER_HALF * 2 + 0.7, 1.0, stone_dark_mat)  # base
    box(TOWER_X, tz, TOWER_H - 2.4, TOWER_HALF * 2 + 0.5, TOWER_HALF * 2 + 0.5, 0.5, stone_dark_mat)  # belt
    box(TOWER_X, tz, TOWER_H - 1.7, TOWER_HALF * 2 + 0.8, TOWER_HALF * 2 + 0.8, 0.55, stone_dark_mat)  # cornice
    for dx in (-1, 1):
        for dz in (-1, 1):
            box(TOWER_X + dx * (TOWER_HALF - 0.35), tz + dz * (TOWER_HALF - 0.35),
                TOWER_H - 1.15, 0.55, 0.55, 0.75, stone_dark_mat)                # finials
    pyramid(f'TowerSpire{side}', TOWER_X, tz, TOWER_H - 0.6, TOWER_HALF + 0.6,
            TOWER_RIDGE_H - TOWER_H + 0.6, roof_light_mat, vertices=4)
    box(TOWER_X, tz, TOWER_RIDGE_H - 0.35, 0.12, 0.12, 1.35, gold_mat)           # cross v
    box(TOWER_X, tz, TOWER_RIDGE_H + 0.05, 0.7, 0.12, 0.12, gold_mat)            # cross h
    box(TOWER_X + TOWER_HALF + 0.03, tz, TOWER_H - 4.4, 0.1, 1.2, 2.6, dark_mat)  # tower window

# ---------- Nave side buttresses + windows ----------
for x in (-5.5, -1.5, 1.0, 4.0):
    for side in (-1, 1):
        z = side * (NARROW_W / 2 + 0.28)
        box(x, z, 0.35, 0.9, 0.55, WALL_H, stone_dark_mat)
        box(x, z, WALL_H + 0.05, 1.15, 0.75, 0.4, stone_dark_mat)
for x in (-5.5, -2.5, 0.5, 3.5):
    for side in (-1, 1):
        z = side * (NARROW_W / 2 + 0.05)
        box(x, z, 4.4, 0.95, 0.13, 3.6, dark_mat)

# portal on nave front face + gold rose above
box(nave_x1 + 0.08, 0, 0.35, 0.16, 2.7, 5.4, dark_mat)
box(nave_x1 + 0.09, 0, 5.75, 0.24, 2.3, 0.75, stone_dark_mat)
flat_disc('FrontRose', nave_x1 + 0.12, 0, 7.4, 0.85, glass_mat, thickness=0.16, vertices=16)
triangle_slab('FrontGable', nave_x1, 0, WALL_H + 0.35, NARROW_W / 2 + 0.35, 2.1, stone_mat)

# center footprint at origin (bbox is +/-~12m in x, slight offset rearwards)
for obj in list(bpy.data.objects):
    obj.location.x += 0.675

# export
for obj in list(bpy.data.objects):
    obj.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(
    filepath=GLB_OUT,
    export_format='GLB',
    use_selection=False,
    export_apply=False,
)
print('Saved', BLEND_OUT, 'and', GLB_OUT)
