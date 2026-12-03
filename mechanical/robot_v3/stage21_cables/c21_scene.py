"""Stage 21 (cable model, Stage 18 V-wheel robot, V2.0 board) - offline scene in ROBOT/BODY coordinates (mm).
Sources (exported from Fusion earlier, all in body coordinates after the shifts below):
  frame  stage20_protection_board/step/frame_s18_native.step  (17 Nov, with Fred's 76 hand edits)   x + 225.6
  deck   stage20_protection_board/step/deck_s18_native.step   (17 Nov)                              x + 225.6
  bridge stage18_refinement/step/bridge18g_native.step         (3 Nov, Stage 18g)                    x + 225.6
  cradle stage20_protection_board/step/cradle_after_native.step (17 Nov, with the board holder)      y + 10
  pboard stage20_protection_board/step/p20_board_robot.step    (placeholder protection board)        as is
  PCB    V2.0 board outline from the v2.0-as-built KiCad file, z 44.0..45.5 (Stage 18), (kx - 136.3, 91.55 - ky)
  motors envelopes from the DG01D-E drawing, placed on the measured encoder header boxes of the Stage 18 robot
Meshes are cached in work/*.stl.
Run: uv run --no-project --python 3.12 --with cadquery --with trimesh --with numpy --with scipy --with rtree python c21_scene.py"""
import os
import re
import numpy as np
import trimesh

H = os.path.dirname(os.path.abspath(__file__))
V3 = os.path.join(H, '..')
W = os.path.join(H, 'work')
SRC = {
    'frame': (os.path.join(V3, 'stage20_protection_board/step/frame_s18_native.step'), (225.6, 0, 0)),
    'deck': (os.path.join(V3, 'stage20_protection_board/step/deck_s18_native.step'), (225.6, 0, 0)),
    'bridge': (os.path.join(V3, 'stage18_refinement/step/bridge18g_native.step'), (225.6, 0, 0)),
    'cradle': (os.path.join(V3, 'stage20_protection_board/step/cradle_after_native.step'), (0, 10.0, 0)),
    'pboard': (os.path.join(V3, 'stage20_protection_board/step/p20_board_robot.step'), (0, 0, 0)),
}
KICAD_V20 = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad/cables/V2_0.kicad_pcb'
PCB_Z = (44.0, 45.5)


def k2r(kx, ky):
    """KiCad board mm -> robot x, y (Stage 05 mapping, same in Stage 18)."""
    return kx - 136.3, 91.55 - ky


def step_mesh(path, shift, tol=0.08):
    import cadquery as cq
    shp = cq.importers.importStep(path).val()
    v, f = shp.tessellate(tol, 0.3)
    m = trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]) + np.array(shift), np.array(f), process=True)
    return m


def board_outline():
    """Edge.Cuts of the V2.0 board as robot-coordinate points (line ends and arc ends)."""
    s = open(KICAD_V20, encoding='utf-8').read()
    pts = []
    for m in re.finditer(r'\(gr_(line|arc|rect)\s*\(start ([-\d.]+) ([-\d.]+)\)\s*(?:\(mid ([-\d.]+) ([-\d.]+)\)\s*)?\(end ([-\d.]+) ([-\d.]+)\)', s):
        tail = s[m.end():m.end() + 300]
        if '"Edge.Cuts"' not in tail.split('gr_')[0]:
            continue
        a = (float(m.group(2)), float(m.group(3)))
        b = (float(m.group(6)), float(m.group(7)))
        pts += [a, (b[0], a[1]), b, (a[0], b[1])] if m.group(1) == 'rect' else [a, b]
    return np.array([k2r(*p) for p in pts])


def load(name):
    os.makedirs(W, exist_ok=True)
    fn = os.path.join(W, name + '.stl')
    if os.path.exists(fn):
        return trimesh.load(fn, force='mesh')
    if name == 'pcb':
        P = board_outline()
        x0, y0 = P.min(0)
        x1, y1 = P.max(0)
        m = trimesh.creation.box(extents=[x1 - x0, y1 - y0, PCB_Z[1] - PCB_Z[0]])
        m.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (PCB_Z[0] + PCB_Z[1]) / 2])
    elif name == 'lift':
        # shared lift parts (native STEP from the Stage 19 export) placed with their Stage 18 world matrices (lift +27 deg)
        import json
        T = json.load(open(os.path.join(V3, 'stage19_pack_cut/pc_after_transforms_s18.json')))
        parts = []
        for key in ('arm_L', 'arm_R', 'head', 'jaw_R'):
            sp = os.path.join(V3, 'stage19_pack_cut/step_after/%s_native.step' % key)
            if not os.path.exists(sp) or key not in T:
                continue
            m = step_mesh(sp, (0, 0, 0))
            w = np.array(T[key]['world'], float).reshape(4, 4)
            w[:3, 3] = w[:3, 3] * 10 + np.array([676.8, 0.0, 4.5])
            m.apply_transform(w)
            parts.append(m)
        m = trimesh.util.concatenate(parts)
    elif name == 'motors':
        # DG01D-E (blue ROB-16413 and red ROB-24053 share the drawing): measured Stage 18 encoder header boxes
        # x +-(31.6..35.5), y -58.0..-53.3, z 25.6..39.4; gearbox 18.75 x 22.4 centred on the drive axle (y 0, z 32.5);
        # can + encoder block behind it to the encoder end at y -60.
        parts = []
        for s in (1, -1):
            for (xa, xb), (ya, yb), (za, zb) in (((39.1, 57.9), (-36.0, 20.0), (21.3, 43.7)),
                                                 ((35.5, 61.5), (-60.0, -36.0), (19.6, 45.4)),
                                                 ((31.6, 35.5), (-58.0, -53.3), (25.6, 39.4))):
                lo, hi = sorted((s * xa, s * xb))
                b = trimesh.creation.box(extents=[hi - lo, yb - ya, zb - za])
                b.apply_translation([(lo + hi) / 2, (ya + yb) / 2, (za + zb) / 2])
                parts.append(b)
        m = trimesh.util.concatenate(parts)
    else:
        m = step_mesh(*SRC[name])
    m.export(fn)
    return m


SCENE = ['frame', 'deck', 'bridge', 'cradle', 'pboard', 'pcb', 'motors', 'lift']

if __name__ == '__main__':
    for n in SCENE:
        m = load(n)
        print('%-7s %7d faces  box %s' % (n, len(m.faces), np.round(m.bounds, 1).tolist()))
    P = board_outline()
    print('PCB outline robot x %.2f..%.2f y %.2f..%.2f (%d points)' % (P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), len(P)))
