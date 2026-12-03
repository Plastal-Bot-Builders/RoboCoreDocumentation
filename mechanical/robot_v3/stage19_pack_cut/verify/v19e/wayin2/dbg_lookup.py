import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *
S = read_brep(W2 + 'servo_bc_19e.brep')
sols = subshapes(S, TopAbs_SOLID)
print('S loc identity', S.Location().IsIdentity(), [s.Location().IsIdentity() for s in sols][:3])
f0 = subshapes(sols[1], TopAbs_FACE)[0]
print('face0 of solid1 loc identity', f0.Location().IsIdentity())
grp = compound([sols[1]])
C = subshapes(read_brep(W2 + 'crop_bc_19e.brep'), TopAbs_SOLID)[0]
d, D = dist(grp, moved(C, 2.7, 0, -5.0))
print('d', d, 'nsol', D.NbSolution())
sidx = FaceIndex(S, sols)
for i in range(1, D.NbSolution() + 1):
    sup = D.SupportOnShape1(i)
    st = D.SupportTypeShape1(i)
    print(' sol', i, 'type', st, 'shapetype', sup.ShapeType(), 'loc id', sup.Location().IsIdentity(), 'orient', sup.Orientation())
    found = [j for j, f in enumerate(subshapes(S, sup.ShapeType())) if f.IsSame(sup)]
    print('   IsSame matches among S subshapes of that type:', found[:5])
    m = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(S, sup.ShapeType(), m)
    print('   FindIndex in fresh map:', m.FindIndex(sup), 'map size', m.Extent())
    print('   ident face/edge/vertex:', sidx.ident(sup, 'face'), sidx.ident(sup, 'edge'), sidx.ident(sup, 'vertex'))
