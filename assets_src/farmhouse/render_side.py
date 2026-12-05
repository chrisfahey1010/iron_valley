import bpy, os
from mathutils import Vector
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(SCRIPT_DIR, 'farmhouse.blend'))
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 900; scene.render.resolution_y = 700
scene.render.filepath = os.path.join(SCRIPT_DIR, 'preview_side.png')
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
bpy.context.collection.objects.link(cam)
cam.location = (24, 6, 10)
direction = Vector((0, 0, 4)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
import math
bpy.ops.mesh.primitive_plane_add(size=80, location=(0,0,0))
gnd = bpy.context.active_object
gnd_mat = bpy.data.materials.new('Ground'); gnd_mat.use_nodes = True
bsdf = gnd_mat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.36,0.42,0.30,1.0); bsdf.inputs['Roughness'].default_value = 1.0
gnd.data.materials.append(gnd_mat)
ld = bpy.data.lights.new('L','SUN'); ld.energy = 300
lo = bpy.data.objects.new('L', ld); bpy.context.collection.objects.link(lo); lo.location = (10,-10,14); lo.rotation_euler = (0.9,0.4,0.3); lo.data.use_shadow = True
scene.world = bpy.data.worlds.new('W'); scene.world.color = (0.6,0.7,0.8)
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get('Background')
if bg: bg.inputs['Color'].default_value = (0.62,0.72,0.82,1.0); bg.inputs['Strength'].default_value = 0.5
bpy.context.view_layer.update()
bpy.ops.render.render(write_still=True)
print('rendered')
