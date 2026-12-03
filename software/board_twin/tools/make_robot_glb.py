"""Robot stand-in for the twin app: the RoboCore robot (lift level) as one small file in the board model's frame.

    /Applications/Blender.app/Contents/MacOS/Blender -b --python <ABSOLUTE>/make_robot_glb.py -- [in.glb] [out.glb] [triangles]

The source is the publications' web model source (RoboCore_V3_Renders/tools/export_glb.py writes it). This script:
  - checks that the board inside the robot lies exactly as web/models/board.glb does (same axes, only moved), so the
    board's orientation turns the robot unchanged: -z = the antenna end = the robot's front, -x = its left side;
  - gives the board the twin's finishes (make_board_glb.py) and leaves out the copper under the mask;
  - keeps the parts that move as their own nodes, each with its origin on its pivot:
      `wheel_L`, `wheel_R`   the driven wheels (wheel + tyre), turning about local x;
      `lift_arm`, `lift_link` the lift's driven arms and follower links, turning about local x;
      `lift_head`            the gripper head with its servo (origin on the links' head pivot); it only translates;
      `jaw_L`, `jaw_R`       the geared jaws, children of `lift_head`, turning about local y (up);
    `lift_head` carries `close_deg`, the jaw angle that brings the finger tips together;
  - marks the RGB LED's place with an empty named `led`, and the ultrasonic sensor's (the middle of its transducers'
    faces, facing the front) with one named `sonar`;
  - joins the rest into `robot_body`, thins the big parts to about [triangles] and Draco-compresses the file.
"""
import bpy, json, math, os, re, struct, sys
import numpy as np
from mathutils import Matrix, Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = ARGS[0] if ARGS else os.path.expanduser('~/RoboCoreProjects/RoboCore_V3_Renders/renders/robocore_v3_full.glb')
OUT = ARGS[1] if len(ARGS) > 1 else os.path.join(ROOT, 'web', 'models', 'robot.glb')
TARGET = int(ARGS[2]) if len(ARGS) > 2 else 150000
BOARD = os.path.join(ROOT, 'web', 'models', 'board.glb')

MASK = (0.012, 0.13, 0.035)            # the twin board's finishes (make_board_glb.py)
FR4 = (0.36, 0.29, 0.15)
BOARD_LOOKS = {'mat_40': MASK, 'mat_41': MASK, 'mat_42': FR4}
COPPER = 'mat_36'                      # traces and zones: under the opaque mask
LED_REF = 'D201'
LUG_R = 0.0055                         # lug radius round each pivot hole of a lift bar (RoboCore_V3_Renders scene.py)
FRONT_Y = 0.040                        # only lift and gripper parts are centred this far forward (Blender +y = front)
TIP_GAP = 0.0006                       # what is left between the finger tips when the jaws are closed


def board_positions(path):
    """Part positions in the twin's board model, in Blender's axes (glTF x, y, z -> x, -z, y)."""
    with open(path, 'rb') as f:
        f.read(12)
        size, _ = struct.unpack('<I4s', f.read(8))
        gltf = json.loads(f.read(size))
    root = gltf['nodes'][gltf['scenes'][0]['nodes'][0]]
    if any(k in root for k in ('translation', 'rotation', 'scale', 'matrix')):
        sys.exit('STOP: board.glb has a moved root node; its part positions cannot be read as they are')
    out = {}
    for i in root.get('children', []):
        node = gltf['nodes'][i]
        x, y, z = node.get('translation', (0, 0, 0))
        out[node.get('name')] = Vector((x, -z, y))
    return out


def principled(material):
    if not material or not material.node_tree:
        return None
    return next((n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def points(o):
    """The object's vertices in world coordinates."""
    m = np.array(o.matrix_world)
    v = np.array([x.co[:] for x in o.data.vertices])
    return v @ m[:3, :3].T + m[:3, 3]


def box(o):
    w = points(o)
    return Vector(w.min(0)), Vector(w.max(0))


def centre(o):
    lo, hi = box(o)
    return (lo + hi) / 2


def bar_holes(o):
    """Pivot hole centres of a lift bar (frame end, head end): the long axis of its vertices, ends pulled in by the lug."""
    w = points(o)
    yz = w[:, 1:]
    c = yz.mean(0)
    d = np.linalg.svd(yz - c, full_matrices=False)[2][0]
    t = (yz - c) @ d
    a, b = c + d * (t.min() + LUG_R), c + d * (t.max() - LUG_R)
    pa, pb = Vector((0, a[0], a[1])), Vector((0, b[0], b[1]))
    return (pa, pb) if pa.y < pb.y else (pb, pa)


def join(objects, active):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active
    if len(objects) > 1:
        bpy.ops.object.join()
    return bpy.context.view_layer.objects.active


def part(objects, name, origin=None):
    """Joins the objects into one named part with no rotation or scale; its origin goes to `origin` (world)."""
    o = join(objects, objects[0])
    o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if origin is not None:
        o.data.transform(Matrix.Translation(-Vector(origin)))
        o.location = origin
    return o


def named(objects, pattern):
    return [o for o in objects if re.search(pattern, o.name)]


def mm(v):
    return [round(float(x) * 1000, 2) for x in v]


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
bpy.context.view_layer.update()
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
print('IMPORTED', len(meshes), 'parts,', sum(tris(o) for o in meshes), 'triangles')

# 1. The board inside the robot against the twin's board model: the same axes, only moved.
board = board_positions(BOARD)
refs = [k for k in board if k and re.fullmatch(r'[A-Z]+\d+', k) and k in bpy.data.objects]
if len(refs) < 6 or LED_REF not in board:
    sys.exit(f'STOP: only {len(refs)} board parts found in the robot model; the board frame cannot be checked')
shifts = [bpy.data.objects[k].matrix_world.translation - board[k] for k in refs]
shift = sum(shifts, Vector()) / len(shifts)
spread = max((s - shift).length for s in shifts)
print('BOARD', len(refs), 'parts matched; moved by', mm(shift), 'mm; spread', round(spread * 1e6, 1), 'um')
if spread > 1e-4:
    sys.exit('STOP: the board in the robot is turned against board.glb, not only moved. Turn the robot model first.')

# 2. The lift and the gripper, measured before anything is thinned. The lift is a parallel four-bar: arms about P1 (the
#    servo axis), links about P2, both on the frame; the head only translates. The jaws are two meshing gears.
arms, links = named(meshes, r'\|Lift arm [LR]$'), named(meshes, r'\|Lift link [LR]$')
jaws = {side: named(meshes, rf'\|Jaw {side}$') for side in 'LR'}
if len(arms) != 2 or len(links) != 2 or any(len(j) != 1 for j in jaws.values()):
    sys.exit('STOP: the lift arms, links or jaws were not found by name')
p1, h1 = bar_holes(next(o for o in arms if o.name.endswith('L')))
p2, h2 = bar_holes(links[0])
if abs((h1 - p1).length - (h2 - p2).length) > 2e-4 or abs((h2 - p2).z) > 2e-4:
    sys.exit(f'STOP: the lift is not a level parallelogram in this model (arm {mm(h1 - p1)}, link {mm(h2 - p2)})')
bars = set(arms) | set(links)
rides = [o for o in meshes if o not in bars and centre(o).y > FRONT_Y]             # the head and all it carries
shafts = [o for o in rides if o.name.startswith('axe') and box(o)[1].z - box(o)[0].z > 0.008]   # the gripper servo's shaft
if len(shafts) != 1:
    sys.exit(f'STOP: expected one upright servo shaft on the gripper head, found {len(shafts)}')
shaft = centre(shafts[0])
pivots = {}
for side, (jaw,) in jaws.items():
    c = centre(jaw)                                         # the gear is the widest part of a jaw and sits on its pivot
    pivots[side] = Vector((c.x, shaft.y, c.z))
if abs(pivots['R'].x - shaft.x) > 5e-4 or abs(pivots['L'].x + pivots['R'].x) > 5e-4:
    sys.exit(f'STOP: the jaw pivots are not where the servo shaft says ({mm(pivots["L"])}, {mm(pivots["R"])}, shaft {mm(shaft)})')
w = points(jaws['R'][0])
tip_y = w[:, 1].max()
inner = w[w[:, 1] > tip_y - 0.003][:, 0].min()              # the finger's inner face at its tip
dx, dy = inner - pivots['R'].x, tip_y - pivots['R'].y
close_deg = math.degrees(math.atan2(dx, dy) + math.asin((pivots['R'].x - TIP_GAP / 2) / math.hypot(dx, dy)))
horns = [o for o in rides if re.search(r'horn:\d', o.name)]   # the servo horn drives jaw R, with the two screws through it
drive = list(horns)
for horn in horns:
    lo, hi = box(horn)
    drive += [o for o in rides if 'self-tapper' in o.name and lo.x - 0.001 < centre(o).x < hi.x + 0.001
              and lo.y - 0.001 < centre(o).y < hi.y + 0.001]
print('LIFT P1', mm(p1), 'P2', mm(p2), 'bar', round((h2 - p2).length * 1000, 2), 'mm;', len(rides), 'parts ride on the head')
print('JAWS pivots', mm(pivots['L']), mm(pivots['R']), 'fingers', round(2 * inner * 1000, 1), 'mm apart; closed at',
      round(close_deg, 1), 'deg;', len(drive), 'parts turn with jaw R')

# 3. Finishes: the twin board's opaque mask and FR-4; no clear coat and nothing see-through (one cheap material type).
for m in bpy.data.materials:
    p = principled(m)
    if p is None:
        continue
    if m.name in BOARD_LOOKS:
        for link in list(p.inputs['Base Color'].links):
            m.node_tree.links.remove(link)
        p.inputs['Base Color'].default_value = (*BOARD_LOOKS[m.name], 1.0)
    for link in list(p.inputs['Alpha'].links):
        m.node_tree.links.remove(link)
    p.inputs['Alpha'].default_value = 1.0
    # No clear coat. The exporter leaves the extension out only when the coat roughness is also Blender's default.
    for coat, value in (('Coat Weight', 0.0), ('Coat Roughness', 0.03)):
        if coat in p.inputs:
            p.inputs[coat].default_value = value
for o in list(meshes):
    slots = [s.material for s in o.material_slots if s.material]
    if len(slots) == 1 and slots[0].name == COPPER:
        print('DROPPING', o.name, tris(o), 'triangles (copper under the mask)')
        meshes.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)

# 4. One material per look (base colour, metallic, roughness).
def look(m):
    p = principled(m)
    if p is None:
        return (m.name if m else 'none',)
    c = p.inputs['Base Color'].default_value
    return (round(c[0], 2), round(c[1], 2), round(c[2], 2),
            round(p.inputs['Metallic'].default_value, 1), round(p.inputs['Roughness'].default_value, 1))
keep = {}
for o in meshes:
    for s in o.material_slots:
        k = look(s.material)
        keep.setdefault(k, s.material)
        s.material = keep[k]
print('MATERIALS', len(keep))

# 5. Thin the big parts so the whole robot lands near the target; small parts stay exact.
total = sum(tris(o) for o in meshes)
small = sum(tris(o) for o in meshes if tris(o) < 1500)
ratio = min(1.0, max(0.05, (TARGET - small) / max(1, total - small)))
print('TOTAL', total, 'SMALL', small, 'RATIO', round(ratio, 3))
if ratio < 1:
    for o in meshes:
        if tris(o) >= 1500:
            bpy.context.view_layer.objects.active = o
            o.modifiers.new('thin', 'DECIMATE').ratio = ratio
            bpy.ops.object.select_all(action='DESELECT')
            o.select_set(True)
            bpy.ops.object.modifier_apply(modifier='thin')

# 6. The parts that move, each with its origin on its pivot.
rolling = named(meshes, r'^(Wheel|Tyre) \(')
if len(rolling) != 4:
    sys.exit(f'STOP: expected 2 wheels and 2 tyres, found {len(rolling)}: {[o.name for o in rolling]}')
sides = {side: [o for o in rolling if o.matrix_world.translation.x * sign > 0]
         for side, sign in (('L', -1), ('R', 1))}        # the board's left edge is -x
head_parts = [o for o in rides if o not in drive and o not in (jaws['L'][0], jaws['R'][0])]
jaw_parts = {'L': jaws['L'], 'R': jaws['R'] + drive}
moving = set(rolling) | bars | set(rides)
meshes = [o for o in meshes if o not in moving]

wheels = []
for side, group in sides.items():
    hub = next(o for o in group if o.name.startswith('Wheel'))
    wheel = join(group, hub)
    wheel.name = f'wheel_{side}'
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)    # the origin stays on the axle
    d = wheel.dimensions
    print('WHEEL', side, 'at', mm(wheel.location), 'mm; size', mm(d))
    if not (d.x < 0.6 * d.y and abs(d.y - d.z) < 0.001):
        sys.exit(f'STOP: wheel_{side} does not turn about x (size {tuple(d)})')
    wheels.append(wheel)

lift_arm = part(arms, 'lift_arm', p1)
lift_link = part(links, 'lift_link', p2)
lift_head = part(head_parts, 'lift_head', h2)
lift_head['close_deg'] = round(close_deg, 2)
jaw_nodes = [part(jaw_parts[side], f'jaw_{side}', pivots[side]) for side in 'LR']
bpy.context.view_layer.update()
for jaw in jaw_nodes:                                       # the jaws go where the head goes
    jaw.parent = lift_head
    jaw.matrix_parent_inverse = lift_head.matrix_world.inverted()
movers = [*wheels, lift_arm, lift_link, lift_head, *jaw_nodes]

# The ultrasonic sensor (HC-SR04) faces the front: an empty `sonar` at the middle of its transducers' faces, where
# the twin draws its beam from (the Sonar test).
sonar_parts = named(meshes, r'^HCSR04')
if not sonar_parts:
    sys.exit('STOP: no HCSR04 parts in the model')
s_lo = Vector([min(box(o)[0][i] for o in sonar_parts) for i in range(3)])
s_hi = Vector([max(box(o)[1][i] for o in sonar_parts) for i in range(3)])
print('SONAR', len(sonar_parts), 'parts; size', mm(s_hi - s_lo), 'mm (x across, y front to back, z up)')
if not (s_hi - s_lo).x > (s_hi - s_lo).y:
    sys.exit(f'STOP: the HC-SR04 does not face the front (size {tuple(s_hi - s_lo)})')

# 7. Everything else is one part.
body = part(meshes, 'robot_body')

led = bpy.data.objects.new('led', None)
led.location = board[LED_REF] + shift
bpy.context.scene.collection.objects.link(led)
sonar = bpy.data.objects.new('sonar', None)
sonar.location = ((s_lo.x + s_hi.x) / 2, s_hi.y, (s_lo.z + s_hi.z) / 2)
bpy.context.scene.collection.objects.link(sonar)

solids = [body, *movers]
bpy.ops.object.select_all(action='DESELECT')
for o in solids:
    o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
led.select_set(True)
sonar.select_set(True)
bpy.context.view_layer.update()
lo = [min(box(o)[0][i] for o in solids) for i in range(3)]
hi = [max(box(o)[1][i] for o in solids) for i in range(3)]
print('ROBOT size', mm([hi[i] - lo[i] for i in range(3)]), 'mm (x across, y front to back, z up)')
print('FINAL_TRIS', sum(tris(o) for o in solids), 'LED at', mm(led.location), 'mm; sonar at', mm(sonar.location), 'mm')

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                          export_cameras=False, export_lights=False, export_extras=True,
                          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
                          export_draco_position_quantization=14, export_draco_normal_quantization=10)
print('WROTE', OUT, os.path.getsize(OUT))
