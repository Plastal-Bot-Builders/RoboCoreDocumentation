# Reads the structure of the wheel-leg design: parts, rigid groups, joints, colours.
#
# One of the two read-only Fusion scripts that export the robot for the phone app's 3D view.
# Run order: export_probe.py, then export_meshes.py, then `python3 tools/make_model.py` and `python3 tools/build.py`.
#
# How to run: as a Fusion script (Utilities > Add-Ins > Scripts), or through the Fusion MCP with readOnly: true.
# The document "RoboCore Wheel-Leg Bot v2.1" must be OPEN, but it does not have to be the one in front: the script
# finds it by name and never switches documents, changes or saves anything. Export it with every joint at 0
# (links level); make_model.py stops if a joint is not at zero.
# Writes model_src/probe.json.
# Run exactly as below on 2026-12-09 (timeline 1305). export_meshes.py takes about two minutes.

import adsk.core, adsk.fusion, json, os

OUT = '/Users/fred/RoboCoreProjects/RoboCore_WheelLeg_App/model_src'

def mm(p):
    return [round(p.x * 10, 3), round(p.y * 10, 3), round(p.z * 10, 3)]

def colours(ap):
    out = []
    if not ap: return out
    props = ap.appearanceProperties
    for i in range(props.count):
        p = props.item(i)
        c = adsk.core.ColorProperty.cast(p)
        if c and c.value:
            v = c.value
            out.append([p.name, p.id, v.red, v.green, v.blue, v.opacity])
    return out

def seq(v):
    try:
        return [v.item(i) for i in range(v.count)]
    except Exception:
        return list(v)

def run(_context: str):
    app = adsk.core.Application.get()
    doc = None
    names = []
    for i in range(app.documents.count):
        d = app.documents.item(i)
        names.append(d.name)
        if d.name.startswith('RoboCore Wheel-Leg Bot v2.1'): doc = d
    assert doc, names
    front = app.activeDocument.name
    design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    root = design.rootComponent
    data = {'document': doc.name, 'front': front, 'timeline': design.timeline.count, 'occurrences': [], 'rigid': [], 'joints': [], 'appearances': {}}
    for o in seq(root.allOccurrences):
        bb = o.boundingBox
        bodies = []
        for b in seq(o.bRepBodies):
            ap = b.appearance
            an = ap.name if ap else ''
            if ap and an not in data['appearances']:
                data['appearances'][an] = colours(ap)
            bodies.append({'name': b.name, 'on': b.isLightBulbOn, 'vis': b.isVisible, 'ap': an, 'faces': b.faces.count, 'solid': b.isSolid})
        data['occurrences'].append({
            'path': o.fullPathName, 'name': o.name, 'comp': o.component.name,
            'on': o.isLightBulbOn, 'vis': o.isVisible, 'kids': o.childOccurrences.count,
            'lo': mm(bb.minPoint) if bb else None, 'hi': mm(bb.maxPoint) if bb else None,
            'm': [round(v, 6) for v in o.transform2.asArray()], 'bodies': bodies})
    data['root_bodies'] = [{'name': b.name, 'vis': b.isVisible} for b in seq(root.bRepBodies)]
    for g in seq(root.allRigidGroups):
        mem = []
        try:
            for m in seq(g.occurrences): mem.append(m.fullPathName)
        except Exception as e:
            mem.append('ERR ' + str(e))
        data['rigid'].append({'name': g.name, 'suppressed': g.isSuppressed, 'members': mem})
    def joint_info(j, kind):
        info = {'kind': kind, 'name': j.name}
        try: info['suppressed'] = j.isSuppressed
        except Exception: pass
        try:
            info['one'] = j.occurrenceOne.fullPathName if j.occurrenceOne else None
            info['two'] = j.occurrenceTwo.fullPathName if j.occurrenceTwo else None
        except Exception as e:
            info['occ_err'] = str(e)
        try:
            mo = j.jointMotion
            info['type'] = mo.jointType
            rev = adsk.fusion.RevoluteJointMotion.cast(mo)
            if rev:
                info['value'] = rev.rotationValue
                ax = rev.rotationAxisVector
                info['axis'] = [round(ax.x, 5), round(ax.y, 5), round(ax.z, 5)]
                lim = rev.rotationLimits
                info['limits'] = [lim.isMinimumValueEnabled, lim.minimumValue, lim.isMaximumValueEnabled, lim.maximumValue]
        except Exception as e:
            info['motion_err'] = str(e)
        try:
            if kind == 'asbuilt':
                g = j.geometry
                info['origin'] = mm(g.origin) if g else None
            else:
                g1 = j.geometryOrOriginOne
                g2 = j.geometryOrOriginTwo
                info['origin'] = mm(g1.origin) if g1 else None
                info['origin2'] = mm(g2.origin) if g2 else None
        except Exception as e:
            info['geom_err'] = str(e)
        return info
    for j in seq(root.allAsBuiltJoints): data['joints'].append(joint_info(j, 'asbuilt'))
    for j in seq(root.allJoints): data['joints'].append(joint_info(j, 'joint'))
    os.makedirs(OUT, exist_ok=True)
    with open(OUT + '/probe.json', 'w') as f: json.dump(data, f, indent=1)
    print(doc.name, '| front:', front, '| occurrences', len(data['occurrences']), '| rigid', len(data['rigid']), '| joints', len(data['joints']), '| timeline', data['timeline'])
