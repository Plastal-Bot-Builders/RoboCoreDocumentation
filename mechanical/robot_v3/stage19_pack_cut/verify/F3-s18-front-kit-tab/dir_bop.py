from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
print([n for n in dir(BRepAlgoAPI_Common) if not n.startswith('_')])
