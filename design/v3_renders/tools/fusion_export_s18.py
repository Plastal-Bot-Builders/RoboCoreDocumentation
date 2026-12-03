import adsk.core, adsk.fusion, json, array, os, time

# Read-only export of the Stage 18 V-wheel robot for rendering: native meshes once per body (shared by every
# instance) + one world matrix per instance + the effective appearance. Nothing in the design is changed.
OUT = '/Users/fred/RoboCoreProjects/RoboCore_V3_Renders/fusion_export'
TOP = 'RoboCore V3 – Stage 18 iteration'
# hidden in Fred's working state but part of the robot
FORCE = ('DG01D-E motor with encoder:7', 'DG01D-E motor with encoder:8',
         'Wheel (3):7', 'Wheel (3):8', 'Tyre (2):7', 'Tyre (2):8')


def colours(app):
    out = []
    if app is None:
        return out
    for p in app.appearanceProperties:
        if p.objectType == adsk.core.ColorProperty.classType():
            v = p.value
            if v is not None:
                out.append([p.id, p.name, v.red, v.green, v.blue, v.opacity])
    return out


def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    log = open(os.path.join(OUT, 'log.txt'), 'w', encoding='utf-8')

    def say(*a):
        log.write(' '.join(str(x) for x in a) + '\n')
        log.flush()

    top = [o for o in root.occurrences if o.name.startswith(TOP)][0]
    tinv = top.transform2.copy()
    tinv.invert()
    binf = open(os.path.join(OUT, 'meshes.bin'), 'wb')
    meshes, objs = {}, []
    off = [0]
    t0 = time.time()
    qual = adsk.fusion.TriangleMeshQualityOptions.HighQualityTriangleMesh

    def mesh_of(nb):
        key = nb.entityToken
        if key in meshes:
            return key
        calc = nb.meshManager.createMeshCalculator()
        calc.setQuality(qual)
        m = calc.calculate()
        pos = array.array('f', m.nodeCoordinatesAsFloat)
        nrm = array.array('f', m.normalVectorsAsFloat)
        idx = array.array('I', m.nodeIndices)
        rec = {'pos': [off[0], len(pos)]}
        pos.tofile(binf); off[0] += len(pos) * 4
        rec['nrm'] = [off[0], len(nrm)]
        nrm.tofile(binf); off[0] += len(nrm) * 4
        rec['idx'] = [off[0], len(idx)]
        idx.tofile(binf); off[0] += len(idx) * 4
        meshes[key] = rec
        return key

    def walk(occ, chain):
        for c in occ.childOccurrences:
            on = c.isLightBulbOn or (len(chain) == 0 and c.name in FORCE)
            if not on:
                continue
            ch = chain + [c]
            for b in c.bRepBodies:
                if not b.isLightBulbOn:
                    continue
                nb = b.nativeObject if b.nativeObject else b
                key = mesh_of(nb)
                ov = None
                for o in ch:                       # outermost override first
                    if o.appearance:
                        ov = o.appearance
                        break
                a = ov or b.appearance or (b.material.appearance if b.material else None)
                m = c.transform2.copy()
                m.transformBy(tinv)                # world -> Stage 18 frame
                objs.append({'path': [o.name for o in ch], 'body': b.name, 'mesh': key,
                             'matrix': list(m.asArray()), 'app': a.name if a else None,
                             'override': bool(ov), 'colours': colours(a)})
            walk(c, ch)
            say('done', '/'.join(o.name for o in ch)[:120], len(objs), len(meshes), round(time.time() - t0, 1))

    walk(top, [])
    binf.close()

    # pivots for posing: joints in the root and inside the Stage 10 parent (bc context, world cm)
    joints = []
    def dump_joints(comp, tag):
        for j in comp.asBuiltJoints:
            try:
                g = j.geometry
                joints.append({'tag': tag, 'name': j.name, 'origin': g.origin.asArray() if g else None,
                               'one': j.occurrenceOne.name if j.occurrenceOne else None,
                               'two': j.occurrenceTwo.name if j.occurrenceTwo else None})
            except Exception as e:
                joints.append({'tag': tag, 'name': j.name, 'err': str(e)})
    dump_joints(root, 'root')
    for o in root.allOccurrences:
        if o.component.name.startswith('Stage 10 Lift + gripper'):
            dump_joints(o.component, 'stage10')
            break
    # context transforms of the shared lift in every robot
    lifts = []
    for o in root.allOccurrences:
        if o.name.startswith('Stage 10 Lift + gripper'):
            lifts.append({'path': o.fullPathName, 'matrix': list(o.transform2.asArray())})
    json.dump({'meshes': meshes, 'objects': objs, 'joints': joints, 'lifts': lifts,
               'top_matrix': list(top.transform2.asArray())},
              open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8'))
    say('FINISHED', len(objs), 'objects', len(meshes), 'meshes', off[0], 'bytes', round(time.time() - t0, 1), 's')
    log.close()
    print('FINISHED', len(objs), len(meshes), off[0])
