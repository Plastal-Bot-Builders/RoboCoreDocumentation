"""Material map for the KiCad board.glb, copied from RoboCore_V2/tools/blender/render_board.py (the board render's
studio renders) so the board on the robot looks the same as in the board renders. finish(m) is called for every
material the glTF import creates."""
import bpy

# ----------------------------------------------------------------------------------------------- materials
# linear RGB. Notes say what KiCad uses each GLB material for on this board.
TIN = dict(base=(0.78, 0.78, 0.76), metal=1, rough=0.30)
GOLD = dict(base=(1.00, 0.77, 0.34), metal=1, rough=0.20)
ENIG = dict(base=(0.95, 0.73, 0.38), metal=1, rough=0.30)
STEEL = dict(base=(0.80, 0.80, 0.80), metal=1, rough=0.30)
SHIELD = dict(base=(0.62, 0.62, 0.63), metal=1, rough=0.38)        # nickel-silver can, satin
CHROME = dict(base=(0.86, 0.86, 0.86), metal=1, rough=0.16)
COPPER = dict(base=(0.95, 0.62, 0.50), metal=1, rough=0.30)
BLACK = dict(base=(0.020, 0.020, 0.020), metal=0, rough=0.42)
EPOXY = dict(base=(0.025, 0.025, 0.027), metal=0, rough=0.55)
MARK = dict(base=(0.45, 0.43, 0.38), metal=0, rough=0.60)
WHITE = dict(base=(0.82, 0.82, 0.80), metal=0, rough=0.40)
CERAMIC = dict(base=(0.80, 0.79, 0.74), metal=0, rough=0.50)
MLCC = dict(base=(0.30, 0.19, 0.10), metal=0, rough=0.50)
FERRITE = dict(base=(0.045, 0.045, 0.048), metal=0, rough=0.65)
NYLON = dict(base=(0.83, 0.77, 0.64), metal=0, rough=0.45)          # JST SH housings (natural)
XT30 = dict(base=(0.955, 0.485, 0.005), metal=0, rough=0.40)        # AMASS yellow
MODPCB = dict(base=(0.018, 0.024, 0.030), metal=0, rough=0.35, coat=0.4)
SILK = dict(base=(0.86, 0.86, 0.84), metal=0, rough=0.55)
MASK = dict(base=(0.009, 0.107, 0.027), metal=0, rough=0.36, coat=0.35, coat_rough=0.14, alpha=0.86)
LEDDIE = dict(base=(0.10, 0.60, 0.15), metal=0, rough=0.30)
MATERIALS = {
    'mat_0': TIN,      # MLCC / resistor / QFN terminations, inductor pads
    'mat_1': MLCC,     # ceramic capacitor bodies
    'mat_2': CERAMIC,  # resistor and fuse bodies, 0603 LED bodies
    'mat_3': EPOXY,    # resistor top coat, fuse top
    'mat_4': BLACK,    # SOT-23 / SOD bodies, 1x14 sockets
    'mat_5': GOLD,     # socket contacts
    'mat_6': BLACK,    # pin-header plastic, QFN/VSON bodies
    'mat_7': MARK,     # pin-1 dots
    'mat_8': TIN,      # leads, JST pins, inductor terminals
    'mat_9': MARK,     # SOT-23 / SOD pin-1 and cathode marks
    'mat_10': GOLD,    # header pins, ESP32 castellations, LED terminals
    'mat_11': LEDDIE,  # LED dies
    'mat_12': STEEL,   # tact-switch top plates
    'mat_13': FERRITE, # L101 body
    'mat_14': COPPER,  # L101 winding
    'mat_15': BLACK, 'mat_16': BLACK, 'mat_17': WHITE,   # buzzer, WS2812 body, slide-switch lever
    'mat_18': NYLON,   # JST SH housings
    'mat_19': BLACK, 'mat_20': CHROME, 'mat_21': GOLD, 'mat_22': BLACK, 'mat_23': BLACK,   # USB-C
    'mat_24': FERRITE, # L102 body
    'mat_25': TIN, 'mat_26': EPOXY, 'mat_27': MARK,      # SMF5.0A TVS
    'mat_28': MODPCB,  # ESP32 module PCB and antenna
    'mat_29': SHIELD,  # ESP32 shield can
    'mat_30': STEEL,   # slide-switch frame
    'mat_31': LEDDIE, 'mat_32': TIN,                     # WS2812
    'mat_33': GOLD, 'mat_34': XT30, 'mat_35': BLACK,     # XT30: contacts, housing, marking
    'mat_36': COPPER,  # copper and vias (under the mask)
    'mat_37': ENIG,    # exposed pads
    'mat_38': SILK, 'mat_39': SILK,
    'mat_40': MASK, 'mat_41': MASK,
}


def principled(m):
    if not m.node_tree:
        m.use_nodes = True
    return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)


def unlink_inputs(m, p):
    for s in p.inputs:          # drop any texture or vertex-colour links from the import
        for l in list(s.links):
            m.node_tree.links.remove(l)


def apply(m, d):
    p = principled(m)
    if p is None:
        return
    unlink_inputs(m, p)
    p.inputs['Base Color'].default_value = (*d['base'], 1.0)
    p.inputs['Metallic'].default_value = float(d['metal'])
    p.inputs['Roughness'].default_value = d['rough']
    p.inputs['Alpha'].default_value = d.get('alpha', 1.0)
    p.inputs['Coat Weight'].default_value = d.get('coat', 0.0)
    p.inputs['Coat Roughness'].default_value = d.get('coat_rough', 0.05)
    p.inputs['Emission Strength'].default_value = 0.0


def fr4(m):
    """Board substrate: tan FR-4 on the cut edges and hole walls, dark under the mask on the faces."""
    p = principled(m)
    nt = m.node_tree
    unlink_inputs(m, p)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.7
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = (0.36, 0.29, 0.15, 1)     # edge: FR-4 glass weave, tan
    mix.inputs['B'].default_value = (0.012, 0.040, 0.016, 1)  # face, seen through the mask
    L = nt.links.new
    L(geo.outputs['Normal'], sep.inputs[0]); L(sep.outputs['Z'], ab.inputs[0]); L(ab.outputs[0], gt.inputs[0])
    L(gt.outputs[0], mix.inputs['Factor']); L(mix.outputs['Result'], p.inputs['Base Color'])
    p.inputs['Metallic'].default_value = 0.0
    p.inputs['Roughness'].default_value = 0.6
    p.inputs['Alpha'].default_value = 1.0



def finish(m):
    if m.name in MATERIALS:
        apply(m, MATERIALS[m.name])
    elif m.name == 'mat_42':
        fr4(m)
        m['rc_fr4'] = 1
