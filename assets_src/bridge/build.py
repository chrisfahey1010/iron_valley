#!/usr/bin/env python3
"""Build the Iron Valley low-poly stone arch bridge.

Outputs:
  assets_src/bridge/bridge.blend   (editable source)
  public/models/bridge.glb        (game asset)

Geometry (meters, origin at ground center, x = span axis, z = width axis):
  - Total deck length 60 m, width 7 m, deck top at y = 2.4 m
  - Arch spans between abutment piers at x = +/-22 m
  - Abutments: 4.5 m x 8 m stone piers from riverbed (y=-2.4) to deck underside
  - Two parabolic arch ribs under the deck
  - Parapets + cap stones + small end wing walls

Run:
  ~/.local/bin/blender --background --factory-startup --disable-autoexec \
    --offline-mode --threads 6 --python-exit-code 1 --python build.py
"""
import bpy
import math
import os
import math

DECK_LEN = 60.0
DECK_TOP = 2.4
DECK_THICK = 0.7
WIDTH = 7.0
HALF_LEN = DECK_LEN / 2.0
APRON_X = 22.0          # abutment center x
RIVER_DEPTH = -2.4      # bottom of abutments
STONE = (0.60, 0.55, 0.46, 1.0)
STONE_DARK = (0.42, 0.38, 0.32, 1.0)
STONE_LIGHT = (0.74, 0.69, 0.58, 1.0)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(SCRIPT_DIR, '..', '..'))
BLEND_OUT = os.path.join(SCRIPT_DIR, 'bridge.blend')
GLB_OUT = os.path.join(PROJECT, 'public', 'models', 'bridge.glb')

bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, color, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = rough
    return m

stone_mat = mat('Stone', STONE)
dark_mat = mat('StoneDark', STONE_DARK)
light_mat = mat('StoneLight', STONE_LIGHT)

def flat(obj):
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj

def box(name, cx, cy, cz, sx, sy, sz, material):
    # (cx, cy) footprint center, sx along x, sy along y (height), sz along z (width)
    x0, x1 = cx - sx / 2, cx + sx / 2
    y0, y1 = cy, cy + sy
    z0, z1 = cz - sz / 2, cz + sz / 2
    verts = [
        (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1),
        (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1),
    ]
    faces = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(2,6,7,3),(1,5,6,2),(0,3,7,4)]
    bm = bpy.data.meshes.new(name + 'Mesh')
    bm.from_pydata(verts, [], faces)
    bm.update()
    obj = bpy.data.objects.new(name, bm)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return flat(obj)

def arch_rib(name, z, material):
    N = 48
    apex_y = DECK_TOP - DECK_THICK - 0.05   # 1.65
    spring_y = -1.7
    half = APRON_X - 0.5
    def rib_y(x):
        t = (x / half) ** 2
        return apex_y + (spring_y - apex_y) * t
    strip_h = 1.05
    sz = 1.6
    # custom segmented mesh: one box per segment, rotated exactly
    for i in range(N):
        xa = -half + (2 * half * i) / N
        xb = -half + (2 * half * (i + 1)) / N
        ya, yb = rib_y(xa), rib_y(xb)
        cx, cy = (xa + xb) / 2, (ya + yb) / 2
        sx = math.hypot(xb - xa, yb - ya) * 1.12
        ang = math.atan2(yb - ya, xb - xa)
        ca, sa = math.cos(ang), math.sin(ang)
        x0 = (-sx / 2, -strip_h / 2)
        x1 = (sx / 2, strip_h / 2)
        def rot(dx, dy):
            return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
        p = {}
        for name_, (dx, dy) in [('a', (-sx/2,-strip_h/2)), ('b',(sx/2,-strip_h/2)),
                               ('c',(sx/2,strip_h/2)), ('d',(-sx/2,strip_h/2))]:
            px, py = rot(dx, dy)
            p[name_] = (px, py)
        z0, z1 = z - sz / 2, z + sz / 2
        verts = [
            (p['a'][0], p['a'][1], z0), (p['b'][0], p['b'][1], z0),
            (p['c'][0], p['c'][1], z0), (p['d'][0], p['d'][1], z0),
            (p['a'][0], p['a'][1], z1), (p['b'][0], p['b'][1], z1),
            (p['c'][0], p['c'][1], z1), (p['d'][0], p['d'][1], z1),
        ]
        faces = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(2,6,7,3),(1,5,6,2),(0,3,7,4)]
        bm = bpy.data.meshes.new(f'{name}_{i:03d}Mesh')
        bm.from_pydata(verts, [], faces)
        bm.update()
        o = bpy.data.objects.new(f'{name}_{i:03d}', bm)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(material)
        flat(o)
    return

# ---- Abutments ----
for sgn in (-1, 1):
    box(f'Abutment_{sgn:+d}', sgn * APRON_X, RIVER_DEPTH, 0.0, 5.4, DECK_TOP - RIVER_DEPTH - DECK_THICK, 9.4, stone_mat)
    # abutment cap
    box(f'AbutmentCap_{sgn:+d}', sgn * APRON_X, DECK_TOP - DECK_THICK - 0.45, 0.0, 6.2, 0.45, 10.2, light_mat)

# ---- Arch ribs (two, near the parapets) ----
arch_rib('ArchRib', -2.95, dark_mat)
arch_rib('ArchRib',  2.95, dark_mat)

# ---- Spandrel fill: thin low walls on each side between arch and deck ----
for sgn in (-1, 1):
    box(f'Spandrel_{sgn:+d}', 0.0, 1.45, sgn * 3.15, APRON_X * 2 - 1.0, 0.7, 0.55, stone_mat)

# ---- Deck ----
box('Deck', 0.0, DECK_TOP - DECK_THICK, 0.0, DECK_LEN, DECK_THICK, WIDTH, stone_mat)
# parapet base + rail
for sgn in (-1, 1):
    box(f'Parapet_{sgn:+d}', 0.0, DECK_TOP, sgn * (WIDTH / 2 - 0.25), DECK_LEN, 0.9, 0.6, stone_mat)
    box(f'ParapetCap_{sgn:+d}', 0.0, DECK_TOP + 0.9, sgn * (WIDTH / 2 - 0.25), DECK_LEN, 0.2, 0.85, light_mat)

# ---- Posts on parapets ----
for x in range(-26, 27, 6):
    for sgn in (-1, 1):
        box(f'Post_{x}_{sgn:+d}', x, DECK_TOP, sgn * (WIDTH / 2 - 0.25), 0.7, 1.1, 0.7, dark_mat)

# ---- Export ----
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)

# glTF export, meshes only, no stage geometry
args = {
    'filepath': GLB_OUT,
    'export_format': 'GLB',
    'export_apply': True,
    'export_yup': False,
    'export_materials': 'EXPORT',
    'export_normals': True,
    'export_tangents': False,
}
try:
    bpy.ops.export_scene.gltf(**args)
except TypeError:
    bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB')

print('EXPORTED', GLB_OUT)
