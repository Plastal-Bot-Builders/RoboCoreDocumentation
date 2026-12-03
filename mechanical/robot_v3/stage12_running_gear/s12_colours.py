"""Colours + textures for the lift robot (tray copy + Stage 10/11/12), RoboCore brand palette (Fred, 2026-11-01).

Printed PETG = 'Powder Coat - Rough' copies (fine bump texture, reads like a matte FDM surface) recoloured:
navy #1B2A41 (frame + base parts), yellow #F2B01E (everything that moves), cream #F7F1E3 (gripper head, upper bridge +
handle). TPU = 'Rubber - Soft' copy. Bought electronics keep their vendor colours. Our own components get body appearances;
components shared with Fred's original robot (wheels, tyres, inserts, balls, servo horn) get occurrence overrides on
this robot only, so his parts keep their look.
"""
import traceback
import adsk.core
import adsk.fusion

PAL = {
    'navy': ('RoboCore PETG navy #1B2A41 (printed, textured)', 'Powder Coat - Rough (Yellow)', (27, 42, 65), 0.35),
    'yellow': ('RoboCore PETG yellow #F2B01E (printed, textured)', 'Powder Coat - Rough (Yellow)', (242, 176, 30), 0.35),
    'cream': ('RoboCore PETG cream #F7F1E3 (printed, textured)', 'Powder Coat - Rough (Yellow)', (247, 241, 227), 0.35),
    'tpu': ('RoboCore TPU black (pads, tyres, textured)', 'Rubber - Soft', (34, 34, 36), None),
    'brass': ('Brass - Matte', 'Brass - Matte', None, None),
    'chrome': ('Chrome', 'Chrome', None, None),
    'horn': ('Plastic - Matte (White)', 'Plastic - Matte (White)', None, None),
}

BODY = [                                   # (parent prefix, component prefix, palette key) - our own components
    (None, 'Ultrasonic housing(Mirror)', 'navy'),
    ('Stage 10', 'Stage 10 Lift arm', 'yellow'),
    ('Stage 10', 'Stage 10 Lift link', 'yellow'),
    ('Stage 10', 'Stage 10 Jaw R', 'yellow'),
    ('Stage 10', 'Stage 10 Jaw L', 'yellow'),
    ('Stage 10', 'Stage 10 Jaw pad', 'tpu'),
    ('Stage 10', 'Stage 10 Gripper head', 'cream'),
    ('Stage 11', 'Stage 11 Battery cradle', 'navy'),
    ('Stage 11', 'Stage 11 Upper bridge', 'cream'),
    ('Stage 12', 'Stage 12 Front caster bridge', 'navy'),
    ('Stage 12', 'Stage 12 Rear caster saddle', 'navy'),
]
OVERRIDE = [                               # shared with the original robot: occurrence override here only
    ('Stage 10', 'Shoulder horn', 'horn'),
    ('Stage 10', 'Heat-set insert', 'brass'),
    ('Stage 11', 'Heat-set insert', 'brass'),
    ('Stage 12', 'Heat-set insert', 'brass'),
    ('Stage 12', 'Ball steel', 'chrome'),
    ('Stage 12', 'Wheel', 'yellow'),
    ('Stage 12', 'Tyre', 'tpu'),
]


def appearance(des, lib, key):
    name, base, rgb, rough = PAL[key]
    a = des.appearances.itemByName(name)
    if a:
        return a
    src = lib.appearances.itemByName(base)
    if rgb is None:
        return des.appearances.addByCopy(src, name)
    a = des.appearances.addByCopy(src, name)
    for p in a.appearanceProperties:
        if p.id == 'opaque_albedo':
            p.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
        elif p.id == 'surface_roughness' and rough is not None:
            p.value = rough
    return a


def apply():
    out = []
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        lib = app.materialLibraries.itemByName('Fusion Appearance Library')
        A = {k: appearance(des, lib, k) for k in PAL}
        tops = {p: next(o for o in root.occurrences if o.component.name.startswith(p)) for p in ('Stage 10', 'Stage 11', 'Stage 12')}
        for parent, prefix, key in BODY:
            occs = [o for o in root.occurrences if o.component.name.startswith(prefix)] if parent is None else \
                   [o for o in tops[parent].component.occurrences if o.component.name.startswith(prefix)]
            if prefix == 'Stage 10 Jaw R' or prefix == 'Stage 10 Jaw L':
                occs = [o for o in occs if 'pad' not in o.component.name]
            n = 0
            for comp in {o.component.name: o.component for o in occs}.values():
                for b in comp.bRepBodies:
                    b.appearance = A[key]
                    n += 1
            out.append('%-28s %-7s bodies %d' % (prefix[:28], key, n))
        for parent, prefix, key in OVERRIDE:
            po = tops[parent]
            n = 0
            for o in po.component.occurrences:
                if o.component.name.startswith(prefix):
                    o.createForAssemblyContext(po).appearance = A[key]
                    n += 1
            out.append('%-28s %-7s overrides %d (%s)' % (prefix[:28], key, n, parent))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return '\n'.join(out)
