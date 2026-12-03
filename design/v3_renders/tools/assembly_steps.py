"""Build-guide step pictures (RC-AS-01) for the RoboCore V3 Stage 18 V-wheel robot.

  Blender -b --python <ABS>/tools/assembly_steps.py -- <step ids, e.g. 1,2,3,4 or all> [out_dir] [px]

Each step draws the robot as built so far: parts fitted in earlier steps as pale grey lines, the parts of this step as
navy lines with a light yellow fill, pulled out along the way they go in ("explode"). Next to every PNG it writes a JSON
with the pixel positions of each moved part (exploded and fitted), so the Figma builder can draw the arrows; a quick
preview with arrows is made by tools/assembly_preview.py.
Uses the same export and scene as lineart_v3.py (fusion_export/index.json, Stage 18 after 19e).
"""
import bpy, sys, os, re, math, json, time
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
WANT = ARGS[0] if ARGS else 'all'
OUT = ARGS[1] if len(ARGS) > 1 else os.path.join(os.path.dirname(HERE), 'renders', 'assembly')
PX = int(ARGS[2]) if len(ARGS) > 2 else 1600
os.makedirs(OUT, exist_ok=True)
MM = 0.001
SEP = scene.SEP if hasattr(scene, 'SEP') else '/'

# ---- part groups: regex on rc_path, optional position test on the centre in mm ----
def at(**k):
    """position test in mm: at(x=-25.8, y=15.5, tol=2) or with lambdas: at(xs=lambda x: x < 0)"""
    tol = k.pop('tol', 2.5)
    def f(c):
        m = c * 1000
        for ax in 'xyz':
            if ax in k and abs(getattr(m, ax) - k[ax]) > tol:
                return False
            if ax + 's' in k and not k[ax + 's'](getattr(m, ax)):
                return False
        return True
    return f


L = r'^Stage 10 Lift \+ gripper.* >> '
G = {
    'frame': (r'^Stage 18 Frame', None), 'inserts': (r'^Heat-set insert', None),
    'vwheel_f': (r'^V-slot wheel POM', at(ys=lambda y: y > 0)), 'vwheel_r': (r'^V-slot wheel POM', at(ys=lambda y: y < 0)),
    'm5nut_f': (r'^Nut ISO 4032 M5', at(ys=lambda y: y > 0)), 'm5nut_r': (r'^Nut ISO 4032 M5', at(ys=lambda y: y < 0)),
    'm5_f': (r'^Screw ISO 7380 M5x25', at(ys=lambda y: y > 0)), 'm5_r': (r'^Screw ISO 7380 M5x25', at(ys=lambda y: y < 0)),
    'bridge': (r'^Stage 18 Upper bridge', None), 'bridge_scr': (r'^Screw ISO 7380 M3x10 button \(STEP; Stage 11: upper bridge', None),
    'motor': (r'^DG01D-E motor', None), 'motor_scr': (r'^Screw ISO 7380 M3x25', None),
    'cradle': (r'^Stage 11 Battery cradle', None), 'cells': (r'^Battery cells', None),
    'cradle_scr': (r'^Screw ISO 7380 M3x10 button \(STEP; thread-forming', at(zs=lambda z: z < 12)),
    'line': (r'^RoboCore_LineSensor', None), 'line_scr': (r'^Screw ISO 7380 M3x10 button \(STEP; thread-forming', at(y=-8.4, z=14.5)),
    'sonar': (r'^HCSR04', None),
    'board': (r'^RoboCore_V2', None), 'pcb_scr': (r'^Screw ISO 7045 M2x6', None),
    'deck': (r'^Stage 18 Rear deck', None), 'deck_scr': (r'^Screw ISO 7380 M3x10 button \(STEP; thread-forming', at(zs=lambda z: z > 25)),
    'wheel': (r'^Wheel \(3\)', None), 'tyre': (r'^Tyre \(2\)', None),
    # lift and gripper (bearings and the jaw R horn are fitted by the workshop)
    'head': (L + r'Stage 10 Gripper head', None),
    'jawL': (L + r'Stage 10 Jaw L', None), 'jawR': (L + r'Stage 10 Jaw R', None),
    'jaw_brgL': (L + r'Bearing 683ZZ', at(x=-10, y=100.5)), 'jaw_brgR': (L + r'Bearing 683ZZ', at(x=10, y=100.5)),
    'horn': (L + r'Shoulder horn', None), 'horn_scr': (L + r'.*2 mm self-tapper', None),
    'stub_low': (L + r'.*M3x10 button', at(z=53.5)), 'stub_up': (L + r'.*M3x10 button', at(z=78.7)),
    'gservo': (L + r'MG90S:4', None), 'gtab': (L + r'.*kit tab', at(ys=lambda y: y > 60)),
    'lservo': (L + r'MG90S:3', None), 'ltab': (L + r'.*kit tab', at(ys=lambda y: y < 60)),
    'horn_m25': (L + r'.*kit horn', None),
    'armL': (L + r'Stage 10 Lift arm L', None), 'armR': (L + r'Stage 10 Lift arm R', None),
    'linkL': (L + r'Stage 10 Lift link L', None), 'linkR': (L + r'Stage 10 Lift link R', None),
    'brg_armL': (L + r'Bearing 683ZZ', at(x=-30.5, z=72.5)), 'brg_armR': (L + r'Bearing 683ZZ', at(x=30.5, z=72.5)),
    'brg_links': (L + r'Bearing 683ZZ', at(xs=lambda x: abs(x) > 25, z=54.5)),
    'p1_scr': (L + r'.*M3x14 button', at(x=-25.8, y=15.5, z=72.5)), 'p1_nut': (L + r'.*M3 nyloc', at(x=-21.5, y=15.5, z=72.5)),
    'p2_scr': (L + r'.*M3x14 button', at(y=16.4, z=54.5)), 'p2_nut': (L + r'.*M3 nyloc', at(y=16.4, z=54.5)),
    'h_scr': (L + r'.*M3x14 button', at(ys=lambda y: y > 70)), 'h_nut': (L + r'.*M3 nyloc', at(ys=lambda y: y > 70)),
}
HEAD_ASSY = ['head', 'jawL', 'jawR', 'jaw_brgL', 'jaw_brgR', 'horn', 'horn_scr', 'stub_low', 'stub_up', 'gservo', 'gtab']

# ---- steps. new = [(group, move)], move in mm; ('sx', d, y, z) = d along x away from the centre ('-sx' toward it).
# view = (azimuth, elevation), lineart_v3 convention: -45 = front-right, 45 = front-left, -135 = rear-right,
# 135 = rear-left; negative elevation = from below, drawn turned over. 'alone' = draw only these earlier groups
# (sub-assemblies on the table) instead of the robot built so far.
STEPS = {
    1: dict(title='Front V-wheels', new=[('vwheel_f', (0, 0, -30)), ('m5nut_f', ('-sx', 16, 0, 0)), ('m5_f', ('sx', 34, 0, 0))], view=(-35, -25)),
    2: dict(title='Rear V-wheels', new=[('vwheel_r', (0, 0, -30)), ('m5nut_r', ('-sx', 16, 0, 0)), ('m5_r', ('sx', 34, 0, 0))], view=(-145, -25)),
    3: dict(title='Upper bridge', new=[('bridge', (0, 0, 40)), ('bridge_scr', ('sx', 26, 0, 0))], view=(-135, 30)),
    4: dict(title='Motors', new=[('motor', ('sx', 46, 0, 0)), ('motor_scr', ('sx', 80, 0, 0))], view=(-40, 28)),
    5: dict(title='Battery cradle', new=[('cradle', (0, 0, 42)), ('cells', (0, 0, 70)), ('cradle_scr', (0, 0, -1))], view=(135, 35)),
    6: dict(title='Line sensor', new=[('line', (0, 0, -26)), ('line_scr', (0, 0, -48))], view=(-30, -28)),
    7: dict(title='Ultrasonic sensor', new=[('sonar', (0, 0, 40))], view=(-30, 30)),
    8: dict(title='Controller', new=[('board', (0, 0, 38)), ('pcb_scr', (0, 0, 62))], view=(-40, 38)),
    9: dict(title='Rear deck', new=[('deck', (0, 0, 30)), ('deck_scr', (0, 0, 52))], view=(-140, 35)),
    10: dict(title='Drive wheels', new=[('wheel', ('sx', 30, 0, 0)), ('tyre', ('sx', 56, 0, 0))], view=(-40, 22)),
    11: dict(title='Jaws into the gripper head', alone=['head'],
             new=[('jawL', (0, 34, 0)), ('jaw_brgL', (0, 34, 0)), ('jawR', (0, 34, 0)), ('jaw_brgR', (0, 34, 0)), ('horn', (0, 34, 0)),
                  ('horn_scr', (0, 34, 0)), ('stub_low', (0, 0, -20)), ('stub_up', (0, 0, 22))], view=(40, 28)),
    12: dict(title='Gripper servo', alone=['head', 'jawL', 'jawR', 'jaw_brgL', 'jaw_brgR', 'horn', 'horn_scr', 'stub_low', 'stub_up'],
             new=[('gservo', (0, 0, 24)), ('gtab', (0, 0, 42))], view=(40, 30)),
    13: dict(title='Left lift arm', new=[('armL', ('sx', 26, 0, 0)), ('brg_armL', ('sx', 26, 0, 0)), ('p1_scr', ('sx', 50, 0, 0)), ('p1_nut', ('-sx', 12, 0, 0))],
             view=(50, 25)),
    14: dict(title='Lift servo', new=[('lservo', (-3, 0, 36)), ('ltab', (-3, 0, 60))], view=(-45, 40)),
    15: dict(title='Right lift arm', new=[('armR', ('sx', 26, 0, 0)), ('brg_armR', ('sx', 26, 0, 0)), ('horn_m25', ('sx', 48, 0, 0))], view=(-50, 25)),
    16: dict(title='Lift links', new=[('linkL', ('sx', 24, 0, 0)), ('linkR', ('sx', 24, 0, 0)), ('brg_links', ('sx', 24, 0, 0)),
                                      ('p2_scr', ('sx', 46, 0, 0)), ('p2_nut', ('-sx', 12, 0, 0))], view=(-50, 25)),
    17: dict(title='Gripper on the lift', new=[(g, (0, 40, 0)) for g in HEAD_ASSY] + [('h_scr', ('sx', 26, 0, 0)), ('h_nut', ('-sx', 0, 40, 0))],
             view=(-55, 25)),
}
SUBASSEMBLY = {11, 12}      # built on the table; their parts join the robot in step 17


def centre(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(cs, Vector()) / 8


def select(objs, key):
    rx, pred = G[key]
    rx = re.compile(rx)
    out = [o for o in objs if rx.search(o['rc_path'])]
    if key in ('bridge_scr', 'm5_f', 'm5_r', 'm5nut_f', 'm5nut_r', 'motor_scr', 'cradle_scr', 'pcb_scr', 'line_scr', 'deck_scr'):
        out = [o for o in out if SEP not in o['rc_path']]           # top-level hardware only
    if pred:
        out = [o for o in out if pred(centre(o))]
    return out


def occurrence(o):
    p = o['rc_path'].split(SEP)                                     # group sub-bodies (motor, servo parts) by occurrence
    return SEP.join(p[:2]) if p[0].startswith('Stage 10 Lift') else p[0]


def offset(vec, c):
    if vec and isinstance(vec[0], str):
        s = (1 if c.x > 0 else -1) * (-1 if vec[0].startswith('-') else 1)
        return Vector((s * vec[1], vec[2], vec[3])) * MM
    return Vector(vec) * MM


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
ALL = scene.build(lift=None)
scene.set_lift(0.0, verbose=False)
HOME = {o.name: o.matrix_world.copy() for o in ALL}

# materials: old = holdout (transparent, hides what is behind), new = light yellow flat fill
hold = bpy.data.materials.new('Holdout'); hold.use_nodes = True
nt = hold.node_tree; nt.nodes.clear()
nt.links.new(nt.nodes.new('ShaderNodeHoldout').outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
fill = bpy.data.materials.new('NewFill'); fill.use_nodes = True
nt = fill.node_tree; nt.nodes.clear()
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*scene.rgb('FBE9B7'), 1.0); em.inputs['Strength'].default_value = 1.0
nt.links.new(em.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])

col_old = bpy.data.collections.new('old'); col_new = bpy.data.collections.new('new')
sc.collection.children.link(col_old); sc.collection.children.link(col_new)

engines = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = next(e for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'CYCLES') if e in engines)
sc.render.film_transparent = True
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'
sc.render.line_thickness = 1.0
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
vl = bpy.context.view_layer; vl.use_freestyle = True
fs = vl.freestyle_settings; fs.crease_angle = math.radians(140); fs.use_culling = False
for ls in list(fs.linesets):
    fs.linesets.remove(ls)


def lineset(name, coll, hexcol, thick):
    ls = fs.linesets.new(name)
    ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
    ls.select_by_edge_types = True
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; ls.select_external_contour = True
    ls.select_by_collection = True; ls.collection = coll
    st = bpy.data.linestyles.new(name); ls.linestyle = st
    st.color = tuple(scene.rgb(hexcol)); st.thickness = thick; st.caps = 'ROUND'; st.chaining = 'PLAIN'


lineset('old', col_old, 'A9B1BE', 1.6 * PX / 1600)
lineset('new', col_new, '1B2A41', 2.6 * PX / 1600)

cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'
cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
FRONT_AZ = 180


def relink(o, coll):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)


def fitted_before(n):
    """groups already on the robot before step n (sub-assembly steps only count from step 17 on, through HEAD_ASSY)"""
    out = ['frame', 'inserts']
    for k in sorted(STEPS):
        if k >= n:
            break
        if k in SUBASSEMBLY:
            continue
        out += [g for g, _ in STEPS[k]['new']]
    return out


def render_step(n, spec):
    t0 = time.time()
    for o in ALL:
        o.matrix_world = HOME[o.name]; o.hide_render = True
    before = spec.get('alone') or fitted_before(n)
    old = []
    for key in before:
        old += select(ALL, key)
    new_groups = []
    for key, vec in spec['new']:
        objs = select(ALL, key)
        if not objs:
            print('WARNING step', n, 'group', key, 'matched nothing', flush=True)
        occ = {}
        for o in objs:
            occ.setdefault(occurrence(o), []).append(o)
        for name, parts in occ.items():
            c = sum((centre(p) for p in parts), Vector()) / len(parts)
            d = offset(vec, c)
            for p in parts:
                p.matrix_world = Matrix.Translation(d) @ HOME[p.name]
            new_groups.append(dict(group=key, occurrence=name, fitted=c, exploded=c + d))
    newset = {o.name for g in spec['new'] for o in select(ALL, g[0])}
    for o in old:
        if o.name in newset:
            continue
        o.hide_render = False; relink(o, col_old); o.material_slots[0].material = hold
    for o in ALL:
        if o.name in newset:
            o.hide_render = False; relink(o, col_new); o.material_slots[0].material = fill
    bpy.context.view_layer.update()
    vis = [o for o in ALL if not o.hide_render]
    mn, mx = scene.wbox(vis); size = (mx - mn).length
    az, el = spec['view']
    a, e = math.radians(az + FRONT_AZ), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    ctr = (mn + mx) / 2
    cam.location = ctr + d * size * 3; cam_data.clip_end = size * 30
    q = (-d).to_track_quat('-Z', 'Y')
    if el < 0:          # seen from below = the frame turned over on the table: show it upside down
        q = q @ Quaternion((0, 0, 1), math.pi)
    cam.rotation_euler = q.to_euler()
    cam_data.shift_x = cam_data.shift_y = 0
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    pts = []
    for o in vis:
        pts += [inv @ (o.matrix_world @ Vector(c)) for c in o.bound_box]
    w = max(p.x for p in pts) - min(p.x for p in pts); hh = max(p.y for p in pts) - min(p.y for p in pts)
    cx = (max(p.x for p in pts) + min(p.x for p in pts)) / 2; cy = (max(p.y for p in pts) + min(p.y for p in pts)) / 2
    rx, ry = (PX, max(64, round(PX * hh / w))) if w >= hh else (max(64, round(PX * w / hh)), PX)
    sc.render.resolution_x, sc.render.resolution_y = round(rx * 1.06), round(ry * 1.06)
    span = max(w, hh) * 1.06
    cam_data.ortho_scale = span; cam_data.shift_x = cx / span; cam_data.shift_y = cy / span
    bpy.context.view_layer.update()
    W, H = sc.render.resolution_x, sc.render.resolution_y
    px = lambda v: (lambda q: [round(q.x * W, 1), round((1 - q.y) * H, 1)])(world_to_camera_view(sc, cam, v))
    base = os.path.join(OUT, 'step_%02d' % n)
    sc.render.filepath = base + '.png'
    bpy.ops.render.render(write_still=True)
    meta = dict(step=n, title=spec['title'], width=W, height=H, view=spec['view'], turned_over=el < 0,
                moves=[dict(group=g['group'], occurrence=g['occurrence'], fitted=px(g['fitted']), exploded=px(g['exploded']))
                       for g in new_groups])
    json.dump(meta, open(base + '.json', 'w'), indent=1)
    print('RENDERED', base + '.png', W, 'x', H, len(new_groups), 'moves', round(time.time() - t0, 1), 's', flush=True)


ids = sorted(STEPS) if WANT == 'all' else [int(x) for x in WANT.split(',')]
for n in ids:
    render_step(n, STEPS[n])
