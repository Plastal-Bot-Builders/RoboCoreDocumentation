from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
import OCP
op = BRepAlgoAPI_Common()
print([m for m in dir(op) if 'rr' in m or 'arn' in m or 'Fuzzy' in m or 'Done' in m or 'Parallel' in m])
print(OCP.__file__)
import cadquery; print(cadquery.__version__)
