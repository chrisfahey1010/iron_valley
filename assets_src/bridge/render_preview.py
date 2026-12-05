import bpy, os, math
BLEND = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bridge.blend')
bpy.ops.wm.open_mainfile(filepath=BLEND)
# clear default lights/cameras if any
for o in list(bpy.data.objects):
    if o.type in ('CAMERA','LIGHT'):
        bpy.data.objects.remove(o)
# sun
sun_data = bpy.data.lights.new('Sun', 'SUN'); sun_data.energy = 3.0
sun = bpy.data.objects.new('Sun', sun_data); bpy.context.collection.objects.link(sun)
sun.rotation_euler = (math.radians(55), 0, math.radians(35))
# ambient via hemisphere light
amb_data = bpy.data.lights.new('Ambient', 'AREA'); amb_data.energy = 500
amb = bpy.data.objects.new('Ambient', amb_data); bpy.context.collection.objects.link(amb)
amb.location = (0,0,20); amb.rotation_euler = (math.radians(90),0,0)
# camera looking at bridge
cam_data = bpy.data.cameras.new('Cam'); cam_data.lens = 46
cam = bpy.data.objects.new('Cam', cam_data); bpy.context.collection.objects.link(cam)
target = bpy.data.objects.new('Target', None); bpy.context.collection.objects.link(target)
target.location = (0,0,1.0)
cam.location = (42, -46, 22)
con = cam.constraints.new('TRACK_TO'); con.target = target; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
bpy.context.scene.camera = cam
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 768; scene.render.resolution_y = 512
scene.render.filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preview.png')
scene.render.film_transparent = False
import bpy
bm = bpy.data.meshes.new('Gnd')
import math
bps = [(-80,-80),(80,-80),(80,80),(-80,80)]
bm.from_pydata([(x,y,0) for x,y in bps], [], [(0,1,2,3)])
bm.update()
ground = bpy.data.objects.new('Ground', bm)
bpy.context.collection.objects.link(ground)
gm = bpy.data.materials.new('Ground'); gm.use_nodes = True
bg = gm.node_tree.nodes.get('Background') if False else None
bsdf = gm.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.25, 0.32, 0.18, 1.0)
ground.data.materials.append(gm)
bpy.ops.render.render(write_still=True)
print('RENDERED', scene.render.filepath)
