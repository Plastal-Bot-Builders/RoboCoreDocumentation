# Reads the shape of every part of the wheel-leg design as triangles, with the colour of each face.
#
# One of the two read-only Fusion scripts that export the robot for the phone app's 3D view.
# Run order: export_probe.py, then export_meshes.py, then `python3 tools/make_model.py` and `python3 tools/build.py`.
#
# How to run: as a Fusion script (Utilities > Add-Ins > Scripts), or through the Fusion MCP with readOnly: true.
# The document "RoboCore Wheel-Leg Bot v2.1" must be OPEN, but it does not have to be the one in front: the script
# finds it by name and never switches documents, changes or saves anything. Export it with every joint at 0
# (links level); make_model.py stops if a joint is not at zero.
# Writes model_src/meshes.bin and model_src/meshes.json (mm, in the assembly's own axes).
# Run exactly as below on 2026-12-09 (timeline 1305). export_meshes.py takes about two minutes.

import adsk.core, adsk.fusion, json, os, time, array

OUT = '/Users/fred/RoboCoreProjects/RoboCore_WheelLeg_App/model_src'

def seq(v):
    try:
        return [v.item(i) for i in range(v.count)]
    except Exception:
        return list(v)

def want(path, comp):
    top = path.split('+')[0]
    if comp.startswith('Heat-set insert'): return False
    if top.startswith('Frame (printed PETG)') or top.startswith('Battery wiring'): return False
    if comp.startswith('RoboCore_V2_silkscreen'): return False
    if top.startswith('Assembly Micro Servo'):
        return comp.startswith('Middel Part') or comp.startswith('Buttom Part') or comp.startswith('Upper Part')
    if top.startswith('Battery holder 3x18650 (STEP)'):
        return comp.startswith('Battery18650')
    return True

COLOURS = {}
def colour(ap):
    if not ap: return None
    if ap.name in COLOURS: return COLOURS[ap.name]
    out = None
    props = ap.appearanceProperties
    for i in range(props.count):
        p = props.item(i)
        c = adsk.core.ColorProperty.cast(p)
        if c and c.value and p.name == 'Color':
            v = c.value
            out = [v.red, v.green, v.blue, v.opacity]
            break
    COLOURS[ap.name] = out
    return out

class Pile:
    def __init__(self):
        self.co = array.array('f'); self.no = array.array('f'); self.ix = array.array('i'); self.nodes = 0
    def add(self, mesh):
        co = array.array('f', mesh.nodeCoordinatesAsFloat)
        for i in range(len(co)): co[i] *= 10.0
        ix = array.array('i', mesh.nodeIndices)
        if self.nodes:
            n = self.nodes
            for i in range(len(ix)): ix[i] += n
        self.co.extend(co); self.no.extend(array.array('f', mesh.normalVectorsAsFloat)); self.ix.extend(ix)
        self.nodes += mesh.nodeCount
    def put(self, f):
        at = f.tell()
        self.co.tofile(f); self.no.tofile(f); self.ix.tofile(f)
        return {'at': at, 'nodes': self.nodes, 'tris': len(self.ix) // 3}

def run(_context: str):
    app = adsk.core.Application.get()
    doc = None
    for i in range(app.documents.count):
        d = app.documents.item(i)
        if d.name.startswith('RoboCore Wheel-Leg Bot v2.1'): doc = d
    assert doc
    design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    root = design.rootComponent
    Q = adsk.fusion.TriangleMeshQualityOptions
    LEVELS = (('low', Q.LowQualityTriangleMesh), ('normal', Q.NormalQualityTriangleMesh))
    t0 = time.time()
    index = {'document': doc.name, 'front': app.activeDocument.name, 'timeline': design.timeline.count, 'units': 'mm', 'bodies': []}
    tot = {'low': 0, 'normal': 0}
    tmp = OUT + '/meshes.bin.part'
    with open(tmp, 'wb') as f:
        for o in seq(root.allOccurrences):
            comp = o.component.name
            path = o.fullPathName
            if not want(path, comp): continue
            hidden = not o.isVisible
            if hidden and not path.startswith('Battery tray'): continue
            board = path.startswith('RoboCore V2 (STEP)')
            for b in seq(o.bRepBodies):
                if not b.isLightBulbOn: continue
                bb = b.boundingBox
                row = {'path': path, 'comp': comp, 'body': b.name, 'hidden': hidden, 'faces': b.faces.count, 'pieces': [],
                       'lo': [bb.minPoint.x * 10, bb.minPoint.y * 10, bb.minPoint.z * 10], 'hi': [bb.maxPoint.x * 10, bb.maxPoint.y * 10, bb.maxPoint.z * 10]}
                groups = {}
                for face in seq(b.faces):
                    ap = face.appearance
                    groups.setdefault(ap.name if ap else '', [ap, []])[1].append(face)
                levels = LEVELS[:1] if board else LEVELS
                if len(groups) == 1:
                    name = list(groups.keys())[0]
                    piece = {'ap': name, 'rgba': colour(groups[name][0]), 'whole': True}
                    for key, q in levels:
                        pile = Pile()
                        c = b.meshManager.createMeshCalculator(); c.setQuality(q); pile.add(c.calculate())
                        piece[key] = pile.put(f); tot[key] += piece[key]['tris']
                    row['pieces'].append(piece)
                else:
                    for name, (ap, faces) in groups.items():
                        piece = {'ap': name, 'rgba': colour(ap), 'whole': False, 'faces': len(faces)}
                        for key, q in levels:
                            pile = Pile()
                            for face in faces:
                                c = face.meshManager.createMeshCalculator(); c.setQuality(q); pile.add(c.calculate())
                            piece[key] = pile.put(f); tot[key] += piece[key]['tris']
                        row['pieces'].append(piece)
                index['bodies'].append(row)
    index['totals'] = tot
    index['seconds'] = time.time() - t0
    os.replace(tmp, OUT + '/meshes.bin')
    with open(OUT + '/meshes.json', 'w') as f: json.dump(index, f, indent=1)
    print(len(index['bodies']), 'bodies', tot, round(time.time() - t0, 1), 's')
