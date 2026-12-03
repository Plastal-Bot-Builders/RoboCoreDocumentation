"""Read-only Fusion probe (Stage 21c fix, Fred 2026-11-25: "the cables outlet on the servos is shown on the side and that
the right place to connect them from"). For every MG90S occurrence in the Stage 18 iteration of "RoboCore V3 Robot":
lists its bodies (robot coordinates), measures the wire-stub cylinders (free end centre, axis, radius, colour) and writes
the case meshes for the clearance check. Output: work/servo_probe.json, work/servo_<n>.obj. Runner (MCP, readOnly):
    def run(_context): g = {}; exec(open('<this file>').read(), g); print(g['probe']())"""
import json
import adsk.core
import adsk.fusion

H = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage21_cables/'
DOC = 'RoboCore V3 Robot'
S18 = 'RoboCore V3 – Stage 18 iteration (V-wheel version):1'
OFF = (-676.8, 0.0, -4.5)


def R(p):
    return [round(p.x * 10 - OFF[0], 3), round(p.y * 10 - OFF[1], 3), round(p.z * 10 - OFF[2], 3)]


def walk(occs, acc, depth=0):
    for i in range(occs.count):
        try:
            o = occs.item(i)
            acc.append(o)
            if depth < 5:
                walk(o.childOccurrences, acc, depth + 1)
        except Exception:
            pass
    return acc


def probe():
    app = adsk.core.Application.get()
    d = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name == DOC)
    des = adsk.fusion.Design.cast(d.products.itemByProductType('DesignProductType'))
    it = des.rootComponent.occurrences.itemByName(S18)
    out, lines, n = [], [], 0
    for o in walk(it.childOccurrences, []):
        try:
            cn = o.component.name
        except Exception:
            continue
        if cn != 'MG90S' or o.childOccurrences.count == 0:      # the servo assemblies (screws are separate parts)
            continue
        n += 1
        rec = dict(path=o.fullPathName, bodies=[], stubs=[])
        lines.append('servo %d: %s' % (n, o.fullPathName[-90:]))
        verts, faces = [], []
        allb = []
        for c in walk(o.childOccurrences, []):
            for b in c.bRepBodies:
                allb.append((c.component.name, b))
        for cname_, b in allb:
            bb = b.boundingBox
            lo, hi = R(bb.minPoint), R(bb.maxPoint)
            ap = b.appearance.name if b.appearance else ''
            vol = b.volume * 1000
            rec['bodies'].append(dict(name=cname_ + '/' + b.name, lo=lo, hi=hi, vol=round(vol, 1), appearance=ap))
            lines.append('   %-34s vol %8.1f  %s .. %s  [%s]' % ((cname_ + '/' + b.name)[:34], vol, lo, hi, ap[:24]))
            cyl = [f for f in b.faces if f.geometry.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType]
            if vol < 60 and len(cyl) >= 1 and b.faces.count <= 6:
                c = adsk.core.Cylinder.cast(cyl[0].geometry)
                ends = [R(f.centroid) for f in b.faces if f.geometry.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType]
                rec['stubs'].append(dict(body=cname_ + '/' + b.name, appearance=ap, radius=round(c.radius * 10, 3), axis=[round(v, 4) for v in c.axis.asArray()],
                                         ends=ends))
                lines.append('      STUB r %.2f axis %s ends %s' % (c.radius * 10, [round(v, 3) for v in c.axis.asArray()], ends))
            try:
                mc = b.meshManager.createMeshCalculator()
                mc.setQuality(adsk.fusion.TriangleMeshQualityOptions.LowQualityTriangleMesh)
                m = mc.calculate()
                c0 = m.nodeCoordinatesAsDouble
                base = len(verts)
                for i in range(0, len(c0), 3):
                    verts.append((c0[i] * 10 - OFF[0], c0[i + 1] * 10 - OFF[1], c0[i + 2] * 10 - OFF[2]))
                ix = m.nodeIndices
                for i in range(0, len(ix), 3):
                    faces.append((base + ix[i] + 1, base + ix[i + 1] + 1, base + ix[i + 2] + 1))
            except Exception as ex:
                lines.append('      mesh failed %s' % ex)
        with open(H + 'work/servo_%d.obj' % n, 'w') as f:
            for v in verts:
                f.write('v %.4f %.4f %.4f\n' % v)
            for t in faces:
                f.write('f %d %d %d\n' % t)
        out.append(rec)
    json.dump(out, open(H + 'work/servo_probe.json', 'w'), indent=1)
    lines.append('%d MG90S occurrences with bodies' % n)
    return '\n'.join(lines)


def tray():
    """meshes of every body in the Stage 10 lift tray copy (as placed in Stage 18), except the two servos' internals,
    into work/tray.obj; returns the component list with robot-coordinate boxes."""
    app = adsk.core.Application.get()
    d = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name == DOC)
    des = adsk.fusion.Design.cast(d.products.itemByProductType('DesignProductType'))
    it = des.rootComponent.occurrences.itemByName(S18)
    tr = next(o for o in it.childOccurrences if o.component.name.startswith('Stage 10 Lift + gripper'))
    verts, faces, lines = [], [], []
    for o in [tr] + walk(tr.childOccurrences, []):
        try:
            if 'MG90S' in o.fullPathName.split('+')[-2:][0] and o.component.name != 'MG90S':
                continue                                   # servo internals: in servo_<n>.obj already
        except Exception:
            pass
        if not o.isLightBulbOn:
            continue
        for b in o.bRepBodies:
            if not b.isVisible:
                continue
            bb = b.boundingBox
            lines.append('%-60s %s %s' % ((o.component.name + '/' + b.name)[:60], R(bb.minPoint), R(bb.maxPoint)))
            try:
                mc = b.meshManager.createMeshCalculator()
                mc.setQuality(adsk.fusion.TriangleMeshQualityOptions.LowQualityTriangleMesh)
                m = mc.calculate()
                c0 = m.nodeCoordinatesAsDouble
                base = len(verts)
                for i in range(0, len(c0), 3):
                    verts.append((c0[i] * 10 - OFF[0], c0[i + 1] * 10 - OFF[1], c0[i + 2] * 10 - OFF[2]))
                ix = m.nodeIndices
                for i in range(0, len(ix), 3):
                    faces.append((base + ix[i] + 1, base + ix[i + 1] + 1, base + ix[i + 2] + 1))
            except Exception as ex:
                lines.append('   mesh failed %s' % ex)
    with open(H + 'work/tray.obj', 'w') as f:
        for v in verts:
            f.write('v %.4f %.4f %.4f\n' % v)
        for t in faces:
            f.write('f %d %d %d\n' % t)
    return '\n'.join(lines)
