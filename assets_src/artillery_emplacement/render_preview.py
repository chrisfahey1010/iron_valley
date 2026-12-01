import bpy
import os
from mathutils import Vector
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND = os.path.join(SCRIPT_DIR, 'artillery_emplacement.blend')
bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.resolution_x = 1300
scene.render.resolution_y = 950
scene.cycles.samples = 48
scene.render.filepath = os.path.join(SCRIPT_DIR, 'preview.png')
scene.view_settings.exposure = -1.45
for name, (loc, tgt) in {
    'Front': ((0.0, -9.2, 4.0), (0.0, 0.28, 1.15)),
    'ThreeQuarter': ((7.7, -7.5, 5.3), (0.0, 0.1, 0.9)),
}.items():
    cam_data = bpy.data.cameras.new('Cam')
    cam = bpy.data.objects.new('Cam', cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = loc
    direction = Vector(tgt) - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    scene.render.filepath = os.path.join(SCRIPT_DIR, f'preview_{name}.png')
    bpy.ops.mesh.primitive_plane_add(size=44, location=(0, 0, 0))
    gnd = bpy.context.active_object
    gnd.name = 'Ground'
    gnd_mat = bpy.data.materials.new('Ground')
    gnd_mat.use_nodes = True
    bsdf = gnd_mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (0.38, 0.44, 0.30, 1.0)
    bsdf.inputs['Roughness'].default_value = 1.0
    gnd.data.materials.append(gnd_mat)
    for i, (loc2, energy) in enumerate([((4, -8, 12), 38), ((-6, 8, 8), 15)]):
        ld = bpy.data.lights.new('L', 'SUN')
        ld.energy = energy
        lo = bpy.data.objects.new('L', ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc2
        lo.rotation_euler = (0.9, 0.4, 0.3)
        lo.data.use_shadow = True
    scene.world = bpy.data.worlds.new('W')
    scene.world.color = (0.6, 0.7, 0.8)
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value = (0.62, 0.72, 0.82, 1.0)
        bg.inputs['Strength'].default_value = 0.36
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    print('rendered', scene.render.filepath)
    for o in list(bpy.data.objects):
        if o.name in ('Ground', 'L', 'Cam'):
            bpy.data.objects.remove(o, do_unlink=True)
    scene.camera = None
