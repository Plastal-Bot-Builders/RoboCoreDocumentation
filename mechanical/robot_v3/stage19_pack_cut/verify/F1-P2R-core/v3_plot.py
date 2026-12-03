"""F1-P2R-core step 3: section plots of the clipped frame around the right P2 pivot (robot mm).
YZ sections at several x, plus the XZ section y = 64.9 and the XY section z = 59 through the screw axis.
Usage: v3_plot.py <variant> [<variant> ...]  -> sec_<variant>.png"""
import math
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cadquery as cq
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.TopoDS import TopoDS
from OCP.GCPnts import GCPnts_UniformDeflection

OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/F1-P2R-core/'
Y0, Z0 = 64.9, 59.0


def section(shape, pnt, nrm):
    sec = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(*pnt), gp_Dir(*nrm)))
    sec.Build()
    ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    segs = []
    while ex.More():
        e = TopoDS.Edge_s(ex.Current())
        c = BRepAdaptor_Curve(e)
        try:
            d = GCPnts_UniformDeflection(c, 0.01)
            pts = [d.Value(i) for i in range(1, d.NbPoints() + 1)]
        except Exception:
            pts = [c.Value(c.FirstParameter()), c.Value(c.LastParameter())]
        segs.append([(p.X(), p.Y(), p.Z()) for p in pts])
        ex.Next()
    return segs


def circle(ax, cx, cy, r, **kw):
    t = [i * 2 * math.pi / 120 for i in range(121)]
    ax.plot([cx + r * math.cos(a) for a in t], [cy + r * math.sin(a) for a in t], **kw)


XS = [16.0, 17.6, 18.2, 18.6, 18.85, 20.0, 22.0, 25.5, 28.2]
for v in sys.argv[1:]:
    clip = cq.Shape.importBrep(OUT + 'clip_%s.brep' % v)
    fig, axs = plt.subplots(3, 4, figsize=(20, 15))
    axs = axs.ravel()
    for i, x in enumerate(XS):
        ax = axs[i]
        for s in section(clip, (x, 0, 0), (1, 0, 0)):
            ax.plot([p[1] for p in s], [p[2] for p in s], 'k-', lw=0.8)
        circle(ax, Y0, Z0, 1.5, color='r', lw=1.2)          # M3 shank
        circle(ax, Y0, Z0, 1.25, color='m', lw=0.6, ls='--')  # pilot core
        circle(ax, Y0, Z0, 1.7, color='g', lw=0.6, ls=':')   # d3.4 clearance
        circle(ax, Y0, Z0, 3.5, color='b', lw=0.6, ls='--')  # Stage 10 rev4 relief r3.5
        # nyloc hex (flats +-y 2.75, corners +-z 2.97)
        hx = [(Y0 + 2.97 * math.sin(math.radians(a)), Z0 + 2.97 * math.cos(math.radians(a))) for a in range(0, 361, 60)]
        if 19.5 <= x <= 23.5:
            ax.plot([p[0] for p in hx], [p[1] for p in hx], 'c-', lw=0.8)
        ax.plot(Y0, Z0, 'r+')
        ax.set_xlim(Y0 - 9, Y0 + 9); ax.set_ylim(Z0 - 9, Z0 + 9); ax.set_aspect('equal'); ax.grid(alpha=0.3)
        ax.set_title('%s  YZ section x = %.2f' % (v, x)); ax.set_xlabel('y'); ax.set_ylabel('z')
    # XZ through the axis
    ax = axs[9]
    for s in section(clip, (0, Y0, 0), (0, 1, 0)):
        ax.plot([p[0] for p in s], [p[2] for p in s], 'k-', lw=0.8)
    ax.add_patch(plt.Rectangle((18.0, Z0 - 1.5), 14.0, 3.0, fill=False, ec='r'))
    ax.add_patch(plt.Rectangle((32.0, Z0 - 2.85), 1.515, 5.7, fill=False, ec='r'))
    ax.add_patch(plt.Rectangle((19.5, Z0 - 2.97), 4.0, 5.94, fill=False, ec='c'))
    ax.add_patch(plt.Rectangle((29.0, Z0 - 3.5), 3.0, 7.0, fill=False, ec='orange'))
    ax.add_patch(plt.Rectangle((17.4, Z0 - 3.5), 1.5, 7.0, fill=False, ec='b', ls='--'))
    ax.set_xlim(12, 36); ax.set_ylim(Z0 - 10, Z0 + 10); ax.set_aspect('equal'); ax.grid(alpha=0.3)
    ax.set_title('%s  XZ section y = %.1f (screw red, nyloc cyan, 683ZZ orange, rev4 relief blue)' % (v, Y0), fontsize=8)
    ax.set_xlabel('x'); ax.set_ylabel('z')
    ax = axs[10]
    for s in section(clip, (0, 0, Z0), (0, 0, 1)):
        ax.plot([p[0] for p in s], [p[1] for p in s], 'k-', lw=0.8)
    ax.add_patch(plt.Rectangle((18.0, Y0 - 1.5), 14.0, 3.0, fill=False, ec='r'))
    ax.add_patch(plt.Rectangle((32.0, Y0 - 2.85), 1.515, 5.7, fill=False, ec='r'))
    ax.add_patch(plt.Rectangle((19.5, Y0 - 2.75), 4.0, 5.5, fill=False, ec='c'))
    ax.add_patch(plt.Rectangle((29.0, Y0 - 3.5), 3.0, 7.0, fill=False, ec='orange'))
    ax.add_patch(plt.Rectangle((17.4, Y0 - 3.5), 1.5, 7.0, fill=False, ec='b', ls='--'))
    ax.set_xlim(12, 36); ax.set_ylim(Y0 - 10, Y0 + 10); ax.set_aspect('equal'); ax.grid(alpha=0.3)
    ax.set_title('%s  XY section z = %.1f' % (v, Z0), fontsize=8); ax.set_xlabel('x'); ax.set_ylabel('y')
    # wide YZ context at x 16.75 (inside the cradle plate)
    ax = axs[11]
    for s in section(clip, (16.75, 0, 0), (1, 0, 0)):
        ax.plot([p[1] for p in s], [p[2] for p in s], 'k-', lw=0.6)
    for s in section(clip, (25.5, 0, 0), (1, 0, 0)):
        ax.plot([p[1] for p in s], [p[2] for p in s], 'g-', lw=0.4)
    circle(ax, Y0, Z0, 1.5, color='r', lw=1.0)
    ax.set_xlim(43, 85); ax.set_ylim(40, 82); ax.set_aspect('equal'); ax.grid(alpha=0.3)
    ax.set_title('%s  context: x 16.75 (black, cradle plate) / x 25.5 (green, upright)' % v, fontsize=8)
    plt.tight_layout()
    plt.savefig(OUT + 'sec_%s.png' % v, dpi=80)
    print('saved', OUT + 'sec_%s.png' % v, flush=True)
