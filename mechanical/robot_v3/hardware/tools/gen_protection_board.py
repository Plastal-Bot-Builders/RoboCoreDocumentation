"""PLACEHOLDER STEP of the 1S Li-ion protection board Fred sent a photo of (2026-11-17): DW01-type controller (SOT-23-6) +
4 x 8205A dual MOSFETs (TSSOP-8), B-/B+ nickel tabs at the ends of the underside, P-/P+ solder pads on the underside.
Not measured (Fred did not have the board): length/width read from the photo against the standard package sizes
(TSSOP-8 body 3.0 x 4.4 mm, leads 6.4 mm; SOT-23-6 2.9 x 1.6 mm). Replace the numbers below once the board is measured.
Frame: x along the board, y across, PCB underside at z 0 (components up +z, nickel tabs below z 0).
Run: uv run --no-project --python 3.12 --with cadquery python -I gen_protection_board.py <out_dir>"""
import sys, os, json
import cadquery as cq

L, W, T = 40.0, 8.0, 1.0            # PCB length, width, thickness (PLACEHOLDER)
TAB, TAB_T = 6.0, 0.15              # nickel tabs B- / B+ (square, on the underside at the ends)
out = sys.argv[1] if len(sys.argv) > 1 else '.'

pcb = cq.Workplane('XY').box(L, W, T, centered=(True, True, False))
parts = [('pcb', pcb)]
BOXES = {'pcb': [(0.0, 0.0, 0.0, L, W, T)], 'components': [], 'nickel_tabs_B-_B+': [], 'solder_pads_P-_P+': []}   # (cx, cy, z0, lx, ly, lz)
_group = ['components']
def blk(x, y, z0, lx, ly, lz):
    BOXES[_group[0]].append((x, y, z0, lx, ly, lz))
    return cq.Workplane('XY').box(lx, ly, lz, centered=(True, True, False)).translate((x, y, z0))
top = T
comps = cq.Workplane('XY')
for x in (-2.5, 2.0, 6.5, 11.0):                      # 4 x 8205A, body 3.0 x 4.4 x 1.1, gull-wing leads to 6.4 across
    comps = comps.union(blk(x, 0, top, 3.0, 4.4, 1.1))
    for k in range(4):
        for sy in (1, -1):
            comps = comps.union(blk(x - 0.975 + 0.65 * k, sy * 2.75, top, 0.25, 0.9, 0.25))
comps = comps.union(blk(-12.0, 0, top, 1.6, 2.9, 1.1))   # DW01 SOT-23-6 (long side across the board)
for k in range(3):
    for sx in (1, -1):
        comps = comps.union(blk(-12.0 + sx * 1.15, -0.95 + 0.95 * k, top, 0.6, 0.35, 0.25))
comps = comps.union(blk(-17.0, 1.6, top, 1.6, 0.8, 0.45))   # R1 0603
comps = comps.union(blk(-17.0, -1.6, top, 1.6, 0.8, 0.8))   # C1 0603
comps = comps.union(blk(-7.0, 0.0, top, 2.0, 1.25, 0.5))    # R2 0805
_group[0] = 'nickel_tabs_B-_B+'
tabs = blk(-(L - TAB) / 2, 0, -TAB_T, TAB, TAB, TAB_T).union(blk((L - TAB) / 2, 0, -TAB_T, TAB, TAB, TAB_T))
_group[0] = 'solder_pads_P-_P+'
pads = blk(5.0, 2.0, -0.3, 2.4, 1.6, 0.3).union(blk(8.5, -2.0, -0.3, 2.4, 1.6, 0.3))   # P- / P+ solder blobs (approx.)
asm = cq.Assembly(name='Protection_board_1S_DW01_4x8205A_PLACEHOLDER')
asm.add(pcb, name='pcb', color=cq.Color(0.10, 0.45, 0.20))
asm.add(comps, name='components', color=cq.Color(0.08, 0.08, 0.08))
asm.add(tabs, name='nickel_tabs_B-_B+', color=cq.Color(0.75, 0.75, 0.72))
asm.add(pads, name='solder_pads_P-_P+', color=cq.Color(0.85, 0.85, 0.85))
fn = os.path.join(out, 'Protection_board_1S_DW01_4x8205A_PLACEHOLDER.step')
asm.save(fn)
# the same boxes as JSON: Stage 20 builds the Fusion bodies from it (Fusion's STEP import only works in the active document)
json.dump({'note': 'board-local mm: x along, y across, PCB underside z 0; box = centre x, centre y, bottom z, size x, y, z', 'boxes': BOXES},
          open(fn.replace('.step', '_boxes.json'), 'w'), indent=1)
bb = pcb.union(comps).union(tabs).union(pads).val().BoundingBox()
print('wrote', fn, 'envelope %.1f x %.1f x %.2f mm (z %.2f..%.2f)' % (bb.xlen, bb.ylen, bb.zlen, bb.zmin, bb.zmax))
