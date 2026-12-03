"""Top-view silhouette of the robot at a known scale (0.25 mm per pixel, 320 mm square centred on the robot origin),
for the box insert pocket. Workbench, a few seconds.
    Blender -b --python <ABS>/tools/silhouette_top.py -- <lift_deg> <out.png>"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scene
A = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
objs = scene.build(verbose=False)
scene.set_lift(float(A[0]), verbose=False)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 0.32
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, 0, 1.0); cam.rotation_euler = (0, 0, 0)
sc.render.resolution_x = sc.render.resolution_y = 1280
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.film_transparent = True
sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = A[1]
bpy.ops.render.render(write_still=True)
print('WROTE', A[1])
