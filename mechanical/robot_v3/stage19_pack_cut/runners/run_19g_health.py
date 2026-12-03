"""Fusion runner (read-only, readOnly: true), after 19e: list every timeline item with a warning (1) or error (2).
The first try wrote an empty file: the item names hold non-ASCII ('–', 'Ø'), so the file is written as UTF-8."""
import adsk.core, adsk.fusion


def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    tl = des.timeline
    out = []
    for i in range(tl.count):
        it = tl.item(i)
        hs = it.healthState
        if hs in (1, 2):
            msg = (it.errorOrWarningMessage or '').replace('\n', ' ')[:110]
            out.append('%d|%s|%d|%s' % (i, it.name[:50], hs, msg))
    s = 'timeline %d, marker %d, modified %s, warnings/errors %d\n' % (tl.count, tl.markerPosition, app.activeDocument.isModified, len(out)) + '\n'.join(out)
    with open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/checks19e/timeline_health_after_19e.txt', 'w', encoding='utf-8') as f:
        f.write(s)
    print(s[:3000])
