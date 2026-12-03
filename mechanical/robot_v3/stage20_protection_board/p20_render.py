"""Stage 20 pictures (offline, from the Fusion exports, robot mm):
  renders/stage20_holder_iso.png      - cradle (after Stage 20) + placeholder board, seen from behind and above
  renders/stage20_holder_section.png  - section x = 0 through the holder: cradle, board, tray floor + rear caster saddle
                                        (ball-caster robot) and the Stage 18 frame outline
Run: uv run --no-project --python 3.12 --with cadquery --with matplotlib python p20_render.py"""
import json
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage20_protection_board/p20_geom.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0])

R = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/renders/'
TR['cradle_after'] = dict(TR['cradle_bc'], step=D + 'step/cradle_after_native.step')
cradle = robot_shape('cradle_after')
board = cq.importers.importStep(D + 'step/p20_board_robot.step').val()
NAVY, GREEN, BLACK, GREY = (0.16, 0.25, 0.40), (0.10, 0.45, 0.20), (0.08, 0.08, 0.08), (0.62, 0.64, 0.66)


def tris(shape, tol=0.05, max_edge=2.0):
    v, t = shape.tessellate(tol, 0.2)
    P = np.array([(p.x, p.y, p.z) for p in v])
    T = P[np.array(t)]
    for _ in range(6):        # split long triangles so the painter's sort works on big flat faces
        e = np.max(np.linalg.norm(T - np.roll(T, 1, axis=1), axis=2), axis=1)
        big = e > max_edge
        if not big.any():
            break
        a, b, c = T[big, 0], T[big, 1], T[big, 2]
        ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
        T = np.concatenate([T[~big], np.stack([a, ab, ca], 1), np.stack([ab, b, bc], 1), np.stack([ca, bc, c], 1), np.stack([ab, bc, ca], 1)])
    return T


def shade(T, rgb, light=np.array([-0.35, -0.75, 0.55])):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    k = 0.45 + 0.55 * np.clip(np.abs(n @ (light / np.linalg.norm(light))), 0, 1)
    return np.clip(np.array(rgb)[None, :] * k[:, None] * 1.25, 0, 1)


# ---- iso
clip = cq.Solid.makeBox(64, 40, 30, cq.Vector(-32, -70, 8))
parts = [(cradle.intersect(clip), NAVY)]
for s in board.Solids():
    bbx = s.BoundingBox()
    col = GREEN if bbx.zlen > 7 and bbx.ylen < 1.1 else (GREY if bbx.ylen < 0.35 else BLACK)
    parts.append((s, col))
fig = plt.figure(figsize=(9, 7), dpi=160)
ax = fig.add_subplot(111, projection='3d')
allT, allC = [], []
for s, col in parts:          # one collection: matplotlib depth-sorts polygons only inside a collection
    T = tris(s)
    allT.append(T)
    allC.append(shade(T, col))
ax.add_collection3d(Poly3DCollection(np.concatenate(allT), facecolors=np.concatenate(allC), edgecolors='none'))
ax.set_xlim(-30, 30); ax.set_ylim(-72, -12); ax.set_zlim(5, 45)
ax.set_box_aspect((60, 60, 40))
ax.view_init(elev=24, azim=-122)
ax.set_axis_off()
ax.set_title('Stage 20: protection board holder on the cradle rear face (board = 40 x 8 placeholder)', fontsize=10)
fig.savefig(R + 'stage20_holder_iso.png', bbox_inches='tight', facecolor='white')
plt.close(fig)


# ---- section x = 0
def section_polys(shape, x=0.0):
    face = cq.Face.makePlane(400, 400, basePnt=cq.Vector(x, 0, 0), dir=cq.Vector(1, 0, 0))
    sec = shape.intersect(face)
    polys = []
    for f in sec.Faces():
        for w in [f.outerWire()] + f.innerWires():
            n = max(8, int(w.Length() / 0.2))
            polys.append(np.array([(p.y, p.z) for p in (w.positionAt(i / n) for i in range(n + 1))]))
    return polys


fig, axs = plt.subplots(1, 2, figsize=(12, 5.4), dpi=160)
win = cq.Solid.makeBox(20, 40, 40, cq.Vector(-10, -95, 5))
for ax, title, neigh in ((axs[0], 'Ball-caster robot (x = 0)', [('tray_bc', '#9aa3ad'), ('saddle_bc', '#c9a227')]),
                         (axs[1], 'Stage 18 robot (x = 0)', [('frame_s18', '#9aa3ad'), ('deck_s18', '#7d8a99')])):
    for key, col in neigh:
        for p in section_polys(robot_shape(key).intersect(win)):
            ax.fill(p[:, 0], p[:, 1], color=col, alpha=0.85, lw=0)
    for p in section_polys(cradle.intersect(win)):
        ax.fill(p[:, 0], p[:, 1], color='#243A5C', lw=0)
    for s in board.Solids():
        for p in section_polys(s):
            ax.fill(p[:, 0], p[:, 1], color='#1a7333', lw=0)
    ax.set_xlim(-80, -44); ax.set_ylim(8, 44); ax.set_aspect('equal')
    ax.set_xlabel('y (mm, robot; rear is left)'); ax.set_ylabel('z (mm)')
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.25)
    ax.annotate('board in its slot', (-65.0, 27.5), (-79, 40), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.8))
    ax.annotate('45 deg gusset\n(prints without support)', (-65.0, 17.5), (-79, 10.5), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.8))
fig.suptitle('Stage 20 holder section: navy = battery cradle, green = placeholder board', fontsize=10)
fig.savefig(R + 'stage20_holder_section.png', bbox_inches='tight', facecolor='white')
print('wrote', R + 'stage20_holder_iso.png', R + 'stage20_holder_section.png')
