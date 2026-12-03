import math
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec
t = gp_Trsf(); t.SetTranslation(gp_Vec(1, 2, 3))
RZ = gp_Trsf(); RZ.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.radians(17.0))
t2 = gp_Trsf(); t2.Multiply(t); t2.Multiply(RZ)
p = gp_Pnt(1, 0, 0).Transformed(t2)
print('t*RZ applied to (1,0,0):', round(p.X(), 4), round(p.Y(), 4), round(p.Z(), 4), '(expect 1+cos17, 2+sin17, 3 =', round(1 + math.cos(math.radians(17)), 4), round(2 + math.sin(math.radians(17)), 4), 3, ')')
