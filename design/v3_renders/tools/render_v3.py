"""Studio renders of the RoboCore V3 robot (Stage 18 V-wheel version) for every publication.
Same look as the V2 event renders (RoboCore_Event_Branding/3d/render_views.py): Cycles, transparent film + shadow
catcher, a softbox rig that turns with the camera, bevel shader, printed-PETG layer lines.

  Blender -b --python <ABS>/tools/render_v3.py -- <views> <out_dir> [px] [samples] [lift_deg] [tag]
    views:    comma list of iso_fl, iso_fr, iso_rl, iso_rr, front, back, left, right, top, bottom, low_fl, hero
              (hero = low front-left perspective, 50 mm lens) or 'all'
    px:       longest image side (default 3000)
    lift_deg: lift angle in degrees from level, + up (default 0 = level; -44 = jaws on the floor; +40 = top)
    tag:      file name prefix (default 'robot') -> <tag>_<view>.png
  env: ONLY / ONLY_MAT = regex on the part path / material name: keep only those parts (kit pictures)
       FRAME_POSES="-44,0,40" frames every view on the union of these lift poses (for pose series at one scale)
       SAVE_BLEND=path writes the scene for inspection; LIGHT, WORLD, EXPOSURE as in render_views.py
"""
import bpy, sys, math, os, time
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
VIEWS = ARGS[0] if ARGS else 'iso_fl'
OUT = ARGS[1] if len(ARGS) > 1 else os.path.join(os.path.dirname(HERE), 'renders', 'raw')
PX = int(ARGS[2]) if len(ARGS) > 2 else 3000
SAMPLES = int(ARGS[3]) if len(ARGS) > 3 else 192
LIFT = float(ARGS[4]) if len(ARGS) > 4 else 0.0
TAG = ARGS[5] if len(ARGS) > 5 else 'robot'
os.makedirs(OUT, exist_ok=True)

ISO = math.degrees(math.atan(1 / math.sqrt(2)))
VIEW = {
    'iso_fl': (-45, ISO), 'iso_fr': (45, ISO), 'iso_rl': (-135, ISO), 'iso_rr': (135, ISO),
    'front': (0, 0.0), 'back': (180, 0.0), 'left': (-90, 0.0), 'right': (90, 0.0), 'top': (0, 89.999),
    'bottom': (0, -89.999), 'low_fl': (-35, 18), 'hero': (-38, 16),
}
FRONT_AZ = 180          # robot front = +Y

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
objs = scene.build(lift=None)

# frame on the union of several lift poses so a pose series shares one scale and one camera
frame_poses = [float(v) for v in os.environ.get('FRAME_POSES', '').split(',') if v.strip()]
if frame_poses:
    lo, hi = None, None
    for p in frame_poses:
        scene.set_lift(p, verbose=False)
        mn, mx = scene.wbox(objs)
        lo = mn if lo is None else Vector(map(min, lo, mn)); hi = mx if hi is None else Vector(map(max, hi, mx))
    scene.set_lift(LIFT)
    mn, mx = lo, hi
else:
    scene.set_lift(LIFT)
    mn, mx = scene.wbox(objs)
# part shots: keep only the objects whose path (ONLY) or material name (ONLY_MAT) matches
only, only_mat = os.environ.get('ONLY'), os.environ.get('ONLY_MAT')
if only or only_mat:
    import re
    keep = []
    for ob in list(sc.objects):
        if ob.type != 'MESH':
            continue
        mats = ' '.join(s.material.name for s in ob.material_slots if s.material)
        if (only and re.search(only, ob.get('rc_path', ''))) or (only_mat and re.search(only_mat, mats)):
            keep.append(ob)
        else:
            bpy.data.objects.remove(ob, do_unlink=True)
    objs = keep
    mn, mx = scene.wbox(objs)                     # set the parts down on the floor, centred
    T = Matrix.Translation(Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)))
    for ob in objs:
        ob.matrix_world = T @ ob.matrix_world
    bpy.context.view_layer.update()
    mn, mx = scene.wbox(objs)
    print('ONLY kept', len(keep), 'objects', flush=True)

size = (mx - mn).length
print('SUBJECT bbox mm', tuple(round(v * 1000, 1) for v in mn), tuple(round(v * 1000, 1) for v in mx), flush=True)

# ---------------------------------------------------------------- floor (shadow catcher), world, lights
bpy.ops.mesh.primitive_plane_add(size=size * 20, location=(0, 0, 0))
floor = bpy.context.object; floor.name = 'ShadowCatcher'; floor.is_shadow_catcher = True
world = bpy.data.worlds.new('studio'); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.82, 0.84, 0.88, 1)
bg.inputs['Strength'].default_value = float(os.environ.get('WORLD', '0.15'))

rig = bpy.data.objects.new('LightRig', None); sc.collection.objects.link(rig)
def area(name, loc, energy, sz, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = sz; l.color = color; l.shape = 'DISK'
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.parent = rig
    o.location = Vector(loc) * size
    o.rotation_euler = (-o.location).to_track_quat('-Z', 'Y').to_euler()
    return o
K = size * size * float(os.environ.get('LIGHT', '0.1'))
area('Key', (-1.1, -1.3, 1.5), 260 * K, 1.4 * size)
area('Fill', (1.5, -0.9, 0.7), 90 * K, 1.8 * size, (0.95, 0.97, 1.0))
area('Rim', (0.4, 1.6, 1.3), 180 * K, 1.0 * size, (1.0, 0.97, 0.92))
area('Top', (0.0, 0.0, 2.2), 70 * K, 2.0 * size)

# ---------------------------------------------------------------- camera
cam_data = bpy.data.cameras.new('cam'); cam_data.clip_end = size * 30
cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
centre = (mn + mx) / 2
corners = [Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]

def place_camera(view):
    az, el = VIEW[view]
    a, e = math.radians(az + FRONT_AZ), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    persp = view == 'hero'
    cam_data.type = 'PERSP' if persp else 'ORTHO'
    cam.location = centre + d * size * (2.2 if persp else 3)
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam_data.shift_x = cam_data.shift_y = 0
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    pts = [inv @ c for c in corners]
    if persp:
        cam_data.lens = 50
        pts = [Vector((p.x / -p.z, p.y / -p.z, 0)) for p in pts]       # project onto the image plane
    w = max(p.x for p in pts) - min(p.x for p in pts); h = max(p.y for p in pts) - min(p.y for p in pts)
    cx = (max(p.x for p in pts) + min(p.x for p in pts)) / 2; cy = (max(p.y for p in pts) + min(p.y for p in pts)) / 2
    if w >= h: rx, ry = PX, max(64, round(PX * h / w))
    else: rx, ry = max(64, round(PX * w / h)), PX
    sc.render.resolution_x, sc.render.resolution_y = round(rx * 1.08), round(ry * 1.08)
    span = max(w, h) * 1.08
    if persp:
        cam_data.sensor_fit = 'AUTO'
        cam_data.lens = cam_data.sensor_width / span
        cam_data.shift_x = cx / span; cam_data.shift_y = cy / span
    else:
        cam_data.ortho_scale = span
        cam_data.shift_x = cx / span; cam_data.shift_y = cy / span
    rig.rotation_euler = (0, 0, a)
    floor.hide_render = el < 0

# ---------------------------------------------------------------- render settings
sc.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for dv in prefs.devices: dv.use = True
    sc.cycles.device = 'GPU'
except Exception as e:
    print('GPU setup failed, using CPU:', e)
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = os.environ.get('VT', 'Standard')
sc.view_settings.exposure = float(os.environ.get('EXPOSURE', '0'))

if os.environ.get('SAVE_BLEND'):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE_BLEND'])

for v in (list(VIEW) if VIEWS == 'all' else VIEWS.split(',')):
    place_camera(v)
    sc.render.filepath = os.path.join(OUT, '%s_%s.png' % (TAG, v))
    t = time.time(); bpy.ops.render.render(write_still=True)
    print('RENDERED', sc.render.filepath, sc.render.resolution_x, 'x', sc.render.resolution_y, round(time.time() - t, 1), 's', flush=True)
