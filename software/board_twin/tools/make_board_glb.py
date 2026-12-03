"""Board model for the twin app: KiCad's GLB with real finishes, Draco-compressed, every part still named by its reference.

    /Applications/Blender.app/Contents/MacOS/Blender -b --python <ABSOLUTE>/make_board_glb.py -- [in.glb] [out.glb]

KiCad marks every material fully metallic; the finishes below are the ones the studio renders use
(RoboCore_V2/tools/blender/render_board.py, MATERIALS), simplified for a real-time viewer: no clear coat, and the
solder mask opaque so the FR-4 colour can be the tan of the cut edges and hole walls.
"""
import bpy, os, sys

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = ARGS[0] if ARGS else os.path.expanduser(
    '~/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/tools/blender/.cache/board.glb')
OUT = ARGS[1] if len(ARGS) > 1 else os.path.join(os.path.dirname(HERE), 'web', 'models', 'board.glb')

TIN = ((0.78, 0.78, 0.76), 1, 0.30)
GOLD = ((1.00, 0.77, 0.34), 1, 0.25)
ENIG = ((0.95, 0.73, 0.38), 1, 0.32)
STEEL = ((0.80, 0.80, 0.80), 1, 0.30)
SHIELD = ((0.62, 0.62, 0.63), 1, 0.38)
CHROME = ((0.86, 0.86, 0.86), 1, 0.18)
COPPER = ((0.95, 0.62, 0.50), 1, 0.30)
BLACK = ((0.020, 0.020, 0.020), 0, 0.42)
EPOXY = ((0.025, 0.025, 0.027), 0, 0.55)
MARK = ((0.45, 0.43, 0.38), 0, 0.60)
WHITE = ((0.82, 0.82, 0.80), 0, 0.40)
CERAMIC = ((0.80, 0.79, 0.74), 0, 0.50)
MLCC = ((0.30, 0.19, 0.10), 0, 0.50)
FERRITE = ((0.045, 0.045, 0.048), 0, 0.65)
NYLON = ((0.83, 0.77, 0.64), 0, 0.45)
XT30 = ((0.955, 0.485, 0.005), 0, 0.40)
MODPCB = ((0.018, 0.024, 0.030), 0, 0.35)
SILK = ((0.86, 0.86, 0.84), 0, 0.55)
MASK = ((0.012, 0.13, 0.035), 0, 0.32)
LEDDIE = ((0.10, 0.60, 0.15), 0, 0.30)
FR4 = ((0.36, 0.29, 0.15), 0, 0.60)          # cut edges and hole walls; the faces are under the mask
MATERIALS = {
    'mat_0': TIN, 'mat_1': MLCC, 'mat_2': CERAMIC, 'mat_3': EPOXY, 'mat_4': BLACK, 'mat_5': GOLD, 'mat_6': BLACK,
    'mat_7': MARK, 'mat_8': TIN, 'mat_9': MARK, 'mat_10': GOLD, 'mat_11': LEDDIE, 'mat_12': STEEL, 'mat_13': FERRITE,
    'mat_14': COPPER, 'mat_15': BLACK, 'mat_16': BLACK, 'mat_17': WHITE, 'mat_18': NYLON, 'mat_19': BLACK,
    'mat_20': CHROME, 'mat_21': GOLD, 'mat_22': BLACK, 'mat_23': BLACK, 'mat_24': FERRITE, 'mat_25': TIN,
    'mat_26': EPOXY, 'mat_27': MARK, 'mat_28': MODPCB, 'mat_29': SHIELD, 'mat_30': STEEL, 'mat_31': LEDDIE,
    'mat_32': TIN, 'mat_33': GOLD, 'mat_34': XT30, 'mat_35': BLACK, 'mat_36': COPPER, 'mat_37': ENIG,
    'mat_38': SILK, 'mat_39': SILK, 'mat_40': MASK, 'mat_41': MASK, 'mat_42': FR4,
}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
done = []
for m in bpy.data.materials:
    if m.name not in MATERIALS:
        continue
    base, metal, rough = MATERIALS[m.name]
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
    if p is None:
        continue
    for s in p.inputs:
        for l in list(s.links):
            m.node_tree.links.remove(l)
    p.inputs['Base Color'].default_value = (*base, 1.0)
    p.inputs['Metallic'].default_value = float(metal)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Alpha'].default_value = 1.0
    done.append(m.name)
print('materials set', len(done), 'of', len(bpy.data.materials))

# The copper layer (traces and zones) sits under the opaque mask: invisible here and over a third of the triangles.
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0]
          and o.data.materials[0].name == 'mat_36' and len(o.data.materials) == 1]:
    print('dropping', o.name, len(o.data.polygons), 'faces')
    bpy.data.objects.remove(o, do_unlink=True)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_draco_mesh_compression_enable=True,
                          export_draco_mesh_compression_level=7, export_draco_position_quantization=16,
                          export_draco_normal_quantization=10, export_draco_texcoord_quantization=10,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False)
print('WROTE', OUT, os.path.getsize(OUT))
