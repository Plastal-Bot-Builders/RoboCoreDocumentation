"""q6: hardware STEP extents (native) and the robot-frame extent of the rear lift tab self-tapper and the front
upper-bridge M3x10 screws (bc + s18), from pc_hw*.json (after 19e) with the pc_check transform."""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *
for fn in ('Screw_MG90S_kit_tab_PWA2.0x8_selftap.step', 'Screw_ISO7380_M3x10_button.step', 'Screw_ISO7045_M2x6_pan.step'):
    s = load_native(HWD + fn)
    print('%-45s native %s vol %.2f' % (fn, bbs(s.BoundingBox()), s.Volume()), flush=True)
for robot in ('bc', 's18'):
    _, _, hj = state_paths('after', robot)
    H = json.load(open(hj))
    for h in H['hw']:
        if ('72.6,77.0' in h['label'] and 'tab' in h['label']) or ('-25.1,44.5' in h['label']) or ('M2x6' in h['label'] and '-2' in h['label']):
            s = apply(load_native(HWD + h['step']), trsf_from(h['world'], robot))
            print('%-4s %-50s robot %s' % (robot, h['label'][:50], bbs(s.BoundingBox())), flush=True)
