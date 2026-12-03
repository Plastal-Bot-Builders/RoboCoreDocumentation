"""Line drawings of the RoboCore V3 robot (box art, IDE welcome art): Freestyle outlines on a transparent background.

  Blender -b --python <ABS>/tools/lineart_v3.py -- <views> <out_dir> [px] [line_px] [lift_deg] [tag]
    views: iso_fl, iso_fr, left, right, front, back, top (orthographic, same cameras as render_v3.py)
  env ONLY = regex on the part path: draw only those parts (kit drawings)
  -> <tag>_<view>.png: navy (#1B2A41) lines, transparent; tools/finish_lineart.py makes the cream copies.

Surfaces are holdouts (transparent but still hiding what is behind them); lines = silhouettes, borders and creases
(sharp CAD edges; the fillets come out smooth because their facets meet at small angles).
"""
import bpy, sys, math, os, time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
VIEWS = ARGS[0] if ARGS else 'iso_fl'
OUT = ARGS[1] if len(ARGS) > 1 else os.path.join(os.path.dirname(HERE), 'renders', 'lineart')
PX = int(ARGS[2]) if len(ARGS) > 2 else 2400
LINE = float(ARGS[3]) if len(ARGS) > 3 else 2.4
LIFT = float(ARGS[4]) if len(ARGS) > 4 else 0.0
TAG = ARGS[5] if len(ARGS) > 5 else 'robot_lineart'
os.makedirs(OUT, exist_ok=True)

ISO = math.degrees(math.atan(1 / math.sqrt(2)))
VIEW = {'iso_fl': (-45, ISO), 'iso_fr': (45, ISO), 'front': (0, 0.0), 'back': (180, 0.0), 'left': (-90, 0.0),
        'right': (90, 0.0), 'top': (0, 89.999)}
FRONT_AZ = 180

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
objs = scene.build(lift=None)
scene.set_lift(LIFT)
only = os.environ.get('ONLY')                  # regex on the part path: draw only those parts (kit drawings)
if only:
    import re
    for ob in list(sc.objects):
        if ob.type == 'MESH' and not re.search(only, ob.get('rc_path', '')):
            bpy.data.objects.remove(ob, do_unlink=True)
    objs = [o for o in sc.objects if o.type == 'MESH']
mn, mx = scene.wbox(objs)
size = (mx - mn).length

hold = bpy.data.materials.new('Holdout'); hold.use_nodes = True
nt = hold.node_tree; nt.nodes.clear()
h = nt.nodes.new('ShaderNodeHoldout'); o = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(h.outputs[0], o.inputs['Surface'])
for ob in sc.objects:
    if ob.type == 'MESH':
        for s in ob.material_slots:
            s.link = 'OBJECT'; s.material = hold
        if not ob.material_slots:
            ob.data.materials.append(hold)

engines = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = next(e for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'CYCLES') if e in engines)
if sc.render.engine == 'CYCLES':
    sc.cycles.samples = 1
sc.render.film_transparent = True
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'
sc.render.line_thickness = LINE
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
vl = bpy.context.view_layer
vl.use_freestyle = True
fs = vl.freestyle_settings
fs.crease_angle = math.radians(140)
fs.use_culling = False
ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('Lines')
ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
ls.select_by_edge_types = True
ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; ls.select_external_contour = True
st = ls.linestyle or bpy.data.linestyles.new('Lines')
ls.linestyle = st
st.color = tuple(scene.rgb('1B2A41'))
st.thickness = 1.0
st.caps = 'ROUND'
st.chaining = 'PLAIN'

cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'; cam_data.clip_end = size * 30
cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
centre = (mn + mx) / 2
corners = [Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
for v in VIEWS.split(','):
    az, el = VIEW[v]
    a, e = math.radians(az + FRONT_AZ), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = centre + d * size * 3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam_data.shift_x = cam_data.shift_y = 0
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    pts = [inv @ c for c in corners]
    w = max(p.x for p in pts) - min(p.x for p in pts); hh = max(p.y for p in pts) - min(p.y for p in pts)
    cx = (max(p.x for p in pts) + min(p.x for p in pts)) / 2; cy = (max(p.y for p in pts) + min(p.y for p in pts)) / 2
    rx, ry = (PX, max(64, round(PX * hh / w))) if w >= hh else (max(64, round(PX * w / hh)), PX)
    sc.render.resolution_x, sc.render.resolution_y = round(rx * 1.04), round(ry * 1.04)
    span = max(w, hh) * 1.04
    cam_data.ortho_scale = span; cam_data.shift_x = cx / span; cam_data.shift_y = cy / span
    sc.render.filepath = os.path.join(OUT, '%s_%s.png' % (TAG, v))
    t = time.time(); bpy.ops.render.render(write_still=True)
    print('RENDERED', sc.render.filepath, sc.render.resolution_x, 'x', sc.render.resolution_y, round(time.time() - t, 1), 's', flush=True)
