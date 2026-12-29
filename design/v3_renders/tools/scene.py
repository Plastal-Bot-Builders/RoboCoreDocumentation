"""Blender scene of the RoboCore V3 robot (Stage 18 V-wheel version) from the Fusion export in ../fusion_export.

    import scene; objs = scene.build(lift=None)        # lift = degrees to raise (+) or lower (-) from the exported pose

Units: metres, robot centred on x/y with the wheels on z = 0, front (sonar, gripper) towards +Y.
The controller board comes from KiCad (board.glb with the board render's material map, board_materials.py), because the
Fusion import of the board carries default steel appearances on most parts. Everything else keeps its Fusion
appearance, mapped to Cycles materials: printed PETG (yellow / navy / cream) with layer lines, metals, vendor plastics.
"""
import bpy, json, math, os
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(os.path.dirname(HERE), 'fusion_export')
V2 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2'
BOARD_GLB = os.path.join(V2, 'tools', 'blender', '.cache', 'board.glb')
CM = 0.01
SEP = ' >> '


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(hexstr):
    h = hexstr.lstrip('#')
    return tuple(lin(int(h[i:i + 2], 16)) for i in (0, 2, 4))


YELLOW, NAVY, CREAM = rgb('F2B01E'), rgb('243A5C'), rgb('F7F1E3')


# ------------------------------------------------------------------------------------------------ materials
def principled(m):
    return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)


def new_mat(name, base, metal=0.0, rough=0.45, coat=0.0, printed=False, bevel=0.0003):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = principled(m)
    p.inputs['Base Color'].default_value = (*base, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value = coat
    nt = m.node_tree
    bev = nt.nodes.new('ShaderNodeBevel'); bev.samples = 6; bev.inputs['Radius'].default_value = bevel
    if printed:
        # FDM layer lines (0.2 mm) in object-local Z plus a fine matte grain, on top of the bevel
        tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 2 * math.pi / 0.02
        sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 40; noise.inputs['Detail'].default_value = 2
        add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 0.6
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.035; bump.inputs['Distance'].default_value = 0.00005
        L = nt.links.new
        # object coordinates are Fusion centimetres (the object matrix carries the 0.01 scale)
        L(tc.outputs['Object'], sep.inputs[0]); L(sep.outputs['Z'], mul.inputs[0]); L(mul.outputs[0], sn.inputs[0])
        L(tc.outputs['Object'], noise.inputs['Vector']); L(noise.outputs['Fac'], add.inputs[0]); L(sn.outputs[0], add.inputs[2])
        L(add.outputs[0], bump.inputs['Height']); L(bev.outputs['Normal'], bump.inputs['Normal'])
        L(bump.outputs['Normal'], p.inputs['Normal'])
    else:
        nt.links.new(bev.outputs['Normal'], p.inputs['Normal'])
    return m


def material_for(o, dims):
    """o = export record, dims = mesh bounding size in mm (sorted ascending)."""
    app = o['app'] or ''
    path = '/'.join(o['path'])
    col = next((c for c in o['colours'] if c[0] in ('opaque_albedo', 'generic_diffuse')), None)
    if 'PETG yellow' in app or o['path'][-1].startswith('Wheel ('):
        return new_mat('PETG yellow', YELLOW, rough=0.42, coat=0.05, printed=True)
    if 'PETG navy' in app:
        return new_mat('PETG navy', NAVY, rough=0.5, coat=0.04, printed=True)
    if 'PETG cream' in app:
        return new_mat('PETG cream', CREAM, rough=0.5, coat=0.04, printed=True)
    if 'POM black' in app:
        return new_mat('POM black', rgb('1A1A1A'), rough=0.38)
    if o['path'][-1].startswith('Tyre'):
        return new_mat('Tyre rubber', rgb('2A2A2C'), rough=0.85)
    if 'etiquette' in path:                                     # MG90S label (decal lost on import)
        return new_mat('Servo label', rgb('111114'), rough=0.5)
    if 'HCSR04' in path:
        if dims[2] > 40:
            return new_mat('HC-SR04 PCB', rgb('1F4E9E'), rough=0.35, coat=0.3)
        return new_mat('Satin aluminium', rgb('C9CCD1'), metal=1.0, rough=0.32)
    if 'RoboCore_LineSensor' in path:
        if 'PCB' in path:
            return new_mat('Solder mask', (0.009, 0.107, 0.027), rough=0.36, coat=0.35)
        if 'silkscreen' in path:
            return new_mat('Silkscreen', (0.86, 0.86, 0.84), rough=0.55)
        return new_mat('Black plastic', rgb('141416'), rough=0.45)
    if 'Battery cells' in path:
        return new_mat('Cell wrap', rgb('1B7FD6'), rough=0.3, coat=0.4)
    low = path.lower()
    if 'insert' in low:
        return new_mat('Brass', rgb('C8A04A'), metal=1.0, rough=0.3)
    if 'steel' in app.lower() or any(s in low for s in ('stainless', 'srew', 'screw', 'nut ', 'bearing', '625zz', 'spacer')):
        return new_mat('Steel', rgb('C4C6C9'), metal=1.0, rough=0.3)
    if col:
        r, g, b = col[2:5]
        name = 'Vendor %d,%d,%d' % (r, g, b)
        if (r, g, b) == (199, 145, 29):                       # servo gears: brass
            return new_mat(name, (lin(r), lin(g), lin(b)), metal=1.0, rough=0.3)
        return new_mat(name, (lin(r), lin(g), lin(b)), rough=0.55 if max(r, g, b) < 70 else 0.42)
    return new_mat('Plastic grey', rgb('9A9A9A'))


# ------------------------------------------------------------------------------------------------ meshes
def load_export():
    idx = json.load(open(os.path.join(EXP, 'index.json')))
    raw = open(os.path.join(EXP, 'meshes.bin'), 'rb').read()
    return idx, raw


def make_mesh(n, rec, raw):
    def arr(k, dt):
        off, cnt = rec[k]
        return np.frombuffer(raw, dtype=dt, count=cnt, offset=off)
    pos = arr('pos', np.float32).reshape(-1, 3)
    nrm = arr('nrm', np.float32).reshape(-1, 3)
    tri = arr('idx', np.uint32).reshape(-1, 3)
    me = bpy.data.meshes.new('mesh%04d' % n)
    me.vertices.add(len(pos)); me.vertices.foreach_set('co', pos.ravel())
    me.loops.add(tri.size); me.loops.foreach_set('vertex_index', tri.ravel().astype(np.int32))
    me.polygons.add(len(tri))
    me.polygons.foreach_set('loop_start', np.arange(0, tri.size, 3, dtype=np.int32))
    me.update()
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
    if len(nrm) == len(pos):
        me.normals_split_custom_set_from_vertices([tuple(v) for v in nrm])
    return me, pos.min(axis=0), pos.max(axis=0)


def fusion_matrix(a):
    return Matrix([a[0:4], a[4:8], a[8:12], a[12:16]])


def wbox(objs):
    ps = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    return (Vector((min(p.x for p in ps), min(p.y for p in ps), min(p.z for p in ps))),
            Vector((max(p.x for p in ps), max(p.y for p in ps), max(p.z for p in ps))))


# ------------------------------------------------------------------------------------------------ board
def load_board(fusion_pcb_box, fusion_usb_c):
    """Import the KiCad board, give it the board render's materials and drop it onto the Fusion PCB position."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('board_materials', os.path.join(HERE, 'board_materials.py'))
    bm = importlib.util.module_from_spec(spec); spec.loader.exec_module(bm)
    before = set(bpy.data.objects); mats_before = set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=BOARD_GLB)
    objs = [o for o in bpy.data.objects if o not in before]
    for m in [m for m in bpy.data.materials if m not in mats_before]:
        bm.finish(m)
    bpy.context.view_layer.update()
    fr4 = [o for o in objs if o.type == 'MESH' and any(s.material and s.material.get('rc_fr4') for s in o.material_slots)]
    mn, mx = wbox(fr4)
    fmn, fmx = fusion_pcb_box
    root = bpy.data.objects.new('Board (KiCad)', None); bpy.context.scene.collection.objects.link(root)
    for o in objs:
        if o.parent is None:
            o.parent = root
        o['rc_path'] = 'RoboCore_V2 board (KiCad)' + SEP + o.name
    off = ((fmn + fmx) / 2) - ((mn + mx) / 2)
    off.z = fmn.z - mn.z
    root.location = off
    bpy.context.view_layer.update()
    usb = bpy.data.objects.get('J101')
    if usb is not None and fusion_usb_c is not None:
        c = sum((usb.matrix_world @ Vector(v) for v in usb.bound_box), Vector()) / 8
        print('BOARD fr4 kicad', tuple(round(v * 1000, 1) for v in (mx - mn)), 'fusion', tuple(round(v * 1000, 1) for v in (fmx - fmn)),
              '| usb-c kicad', tuple(round(v * 1000, 1) for v in c), 'fusion', tuple(round(v * 1000, 1) for v in fusion_usb_c), flush=True)
    return root, objs


# ------------------------------------------------------------------------------------------------ build
def build(lift=None, board=True, verbose=True):
    idx, raw = load_export()
    meshes, boxes = {}, {}
    objs = []
    pcb, usb = [], []
    S = Matrix.Diagonal((CM, CM, CM, 1.0))
    for o in idx['objects']:
        key = o['mesh']
        if key not in meshes:
            meshes[key], mn, mx = make_mesh(len(meshes), idx['meshes'][key], raw)
            boxes[key] = (mn, mx)
        mn, mx = boxes[key]
        M = S @ fusion_matrix(o['matrix'])
        if o['path'][0].startswith('RoboCore_V2:') and board:
            # the KiCad board replaces this; keep the PCB box and the USB-C position for alignment
            leaf = o['path'][-1]
            if leaf.startswith('RoboCore_V2_PCB') or leaf.startswith('USB-C'):
                cs = [M @ Vector((x, y, z)) for x in (mn[0], mx[0]) for y in (mn[1], mx[1]) for z in (mn[2], mx[2])]
                (pcb if leaf.startswith('RoboCore_V2_PCB') else usb).extend(cs)
            continue
        ob = bpy.data.objects.new(o['path'][-1][:48] + '|' + o['body'][:16], meshes[key])
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = M
        if not ob.data.materials:
            ob.data.materials.append(None)
        ob.material_slots[0].link = 'OBJECT'
        ob.material_slots[0].material = material_for(o, sorted((mx - mn) * 10))
        ob['rc_path'] = SEP.join(o['path'])        # occurrence names can contain '/'
        objs.append(ob)
    bpy.context.view_layer.update()
    if board and pcb:
        lo = Vector((min(p.x for p in pcb), min(p.y for p in pcb), min(p.z for p in pcb)))
        hi = Vector((max(p.x for p in pcb), max(p.y for p in pcb), max(p.z for p in pcb)))
        uc = sum(usb, Vector()) / len(usb) if usb else None
        broot, bobjs = load_board((lo, hi), uc)
        objs += [b for b in bobjs if b.type == 'MESH']
    # centre on x/y, wheels on z = 0
    mn, mx = wbox(objs)
    shift = Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))
    for ob in list(bpy.context.scene.objects):
        if ob.parent is None and ob.type in ('MESH', 'EMPTY'):
            ob.location += shift
    bpy.context.view_layer.update()
    if verbose:
        print('BUILT', len(objs), 'objects', len(meshes), 'meshes; size mm',
              tuple(round(v * 1000, 1) for v in (mx - mn)), flush=True)
    if lift:
        pose_lift(lift, verbose=verbose)
    return objs


# ------------------------------------------------------------------------------------------------ lift pose
# The lift is a parallel four-bar: arms about P1 (servo axis), follower links about P2, both on the frame; the
# gripper head only translates. The joint zero (Stage 10 as built) has the links level, so the link angle from
# horizontal = the P1 joint angle (limits -50..+40 in Fusion; the V-wheel firmware floor is about -44).
LUG_R = 0.0055          # lug radius round each pivot hole (Stage 10 rev3)
LIFT = {}


def _bar_holes(o):
    """Pivot hole centres of a lift bar: principal axis of its vertices in YZ, ends pulled in by the lug radius."""
    M = np.array(o.matrix_world)
    v = np.array([x.co[:] for x in o.data.vertices])
    w = v @ M[:3, :3].T + M[:3, 3]
    yz = w[:, 1:]
    c = yz.mean(0)
    d = np.linalg.svd(yz - c, full_matrices=False)[2][0]
    t = (yz - c) @ d
    a, b = c + d * (t.min() + LUG_R), c + d * (t.max() - LUG_R)
    x = float(w[:, 0].mean())
    pa, pb = Vector((x, a[0], a[1])), Vector((x, b[0], b[1]))
    return (pa, pb) if pa.y < pb.y else (pb, pa)       # (frame end, head end)


def lift_parts():
    """Group the lift objects once (links, arms, translating head group) and find P1, P2, H1, H2."""
    if LIFT:
        return LIFT
    lift = [o for o in bpy.data.objects if o.get('rc_path', '').startswith('Stage 10 Lift + gripper')]
    part = lambda o: o['rc_path'].split(SEP)[1] if SEP in o['rc_path'] else ''
    links = [o for o in lift if part(o).startswith('Stage 10 Lift link')]
    arms = [o for o in lift if part(o).startswith('Stage 10 Lift arm')]
    head = [o for o in lift if part(o).startswith('Stage 10 Gripper head')]
    p2, h2 = _bar_holes(links[0])
    p1, h1 = _bar_holes([a for a in arms if 'arm L' in part(a)][0])
    hmn, hmx = wbox(head)
    pad = Vector((0.002, 0.002, 0.002)); hmn, hmx = hmn - pad, hmx + pad
    moving = set(links) | set(arms)
    def touches_head(o):
        mn, mx = wbox([o])
        return all(mn[i] <= hmx[i] and mx[i] >= hmn[i] for i in range(3))
    # whole sub-assemblies move together (the gripper servo's label and cable don't touch the head's box)
    riders = {part(o) for o in lift if o not in moving and touches_head(o) and part(o) != 'MG90S:3'}
    head_grp = [o for o in lift if o not in moving and part(o) in riders]
    LIFT.update(links=links, arms=arms, head=head_grp, p1=p1, p2=p2, h1=h1, h2=h2)
    return LIFT


def lift_angle(g=None):
    g = g or lift_parts()
    d = g['h2'] - g['p2']
    return math.degrees(math.atan2(d.z, d.y))


def pose_lift(delta_deg, verbose=True):
    g = lift_parts()
    a0 = lift_angle(g)
    R = Matrix.Rotation(math.radians(delta_deg), 4, 'X')
    def about(o, p):
        o.matrix_world = Matrix.Translation(p) @ R @ Matrix.Translation(-p) @ o.matrix_world
    for o in g['links']:
        about(o, g['p2'])
    for o in g['arms']:
        about(o, g['p1'])
    r = g['h2'] - g['p2']
    t = (R.to_3x3() @ r) - r
    for o in g['head']:
        o.matrix_world = Matrix.Translation(t) @ o.matrix_world
    g['h1'] = g['h1'] + t
    g['h2'] = g['h2'] + t
    bpy.context.view_layer.update()
    if verbose:
        print('LIFT link angle %.1f -> %.1f deg; head moved %s mm; head group %d objects' % (
            a0, a0 + delta_deg, tuple(round(v * 1000, 1) for v in t), len(g['head'])), flush=True)
    return g


def set_lift(angle_deg, verbose=True):
    """Pose the lift at an absolute link angle (degrees from level, + up)."""
    return pose_lift(angle_deg - lift_angle(), verbose=verbose)
