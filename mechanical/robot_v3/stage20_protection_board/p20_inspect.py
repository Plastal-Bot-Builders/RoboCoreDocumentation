"""Stage 20 (protection board on the battery cradle) - read-only survey.
Finds every battery cradle / cells occurrence, its component, world box per robot (robot = world + offset), and every body
near the rear end plate of each cradle (region robot x -30..30, y -80..-55, z 5..45)."""
import adsk.core
import adsk.fusion
import traceback

OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage20_protection_board/logs/p20_inspect.log'
ROBOTS = {'origin (Fred original tray)': (0.0, 0.0, 0.0), 'bc (ball-caster lift robot)': (225.6, 0.0, 0.0),
          's17 (frozen)': (451.2, 0.0, 0.0), 's18 (V-wheel Stage 18)': (676.8, 0.0, 4.5)}


def robot_of(x_world):
    best = min(ROBOTS.items(), key=lambda kv: abs(x_world + kv[1][0]))
    return best


def box(bb, off):
    return '[%.1f..%.1f, %.1f..%.1f, %.1f..%.1f]' % (bb.minPoint.x * 10 + off[0], bb.maxPoint.x * 10 + off[0], bb.minPoint.y * 10 + off[1],
                                                    bb.maxPoint.y * 10 + off[1], bb.minPoint.z * 10 + off[2], bb.maxPoint.z * 10 + off[2])


def walk(occs, acc, depth=0):
    for i in range(occs.count):
        try:
            o = occs.item(i)
            acc.append(o)
            if depth < 6:
                walk(o.childOccurrences, acc, depth + 1)
        except Exception:
            pass
    return acc


def build():
    out = []
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        doc = app.activeDocument
        out.append('doc %s modified %s timeline %d' % (doc.name, doc.isModified, des.timeline.count))
        out.append('root occurrences:')
        for o in root.occurrences:
            try:
                t = o.transform2.translation
                out.append('  %-90s vis %s  t (%.1f %.1f %.1f)' % (o.name[:90], o.isLightBulbOn, t.x * 10, t.y * 10, t.z * 10))
            except Exception as ex:
                out.append('  %-90s vis %s  (transform: %s)' % (o.name[:90], o.isLightBulbOn, str(ex)[:40]))
        out.append('cradles / cells:')
        cradles = []
        occs = walk(root.occurrences, [])
        broken = 0
        for o in occs:
            try:
                n = o.component.name.lower()
            except Exception:
                broken += 1
                continue
            if 'cradle' in n or 'cells' in n or 'protection' in n:
                bb = None
                for b in o.bRepBodies:
                    if bb is None:
                        bb = b.boundingBox
                    else:
                        bb.combine(b.boundingBox)
                if bb is None:
                    continue
                cx = (bb.minPoint.x + bb.maxPoint.x) * 5
                rname, off = robot_of(cx)
                try:
                    m = o.transform2
                    rd = (m.getCell(0, 0), m.getCell(1, 1), m.getCell(2, 2))
                except Exception:
                    rd = (9, 9, 9)
                out.append('  %s\n    comp "%s" | %s | visible %s | robot box %s | rot diag (%.0f %.0f %.0f) | bodies %d' % (
                    o.fullPathName, o.component.name, rname, o.isVisible, box(bb, off), rd[0], rd[1], rd[2],
                    o.bRepBodies.count))
                if 'cradle' in n:
                    cradles.append((o, rname, off))
        out.append('occurrences walked %d, broken references skipped %d' % (len(occs), broken))
        out.append('bodies near each cradle rear end plate (robot x -32..32, y -82..-55, z 4..46):')
        allb = []
        for o in occs:
            try:
                if not o.isVisible:
                    continue
                for b in o.bRepBodies:
                    if b.isVisible:
                        allb.append((o, b))
            except Exception:
                continue
        for o, rname, off in cradles:
            out.append(' %s / %s' % (rname, o.fullPathName))
            for oo, b in allb:
                bb = b.boundingBox
                x0, x1 = bb.minPoint.x * 10 + off[0], bb.maxPoint.x * 10 + off[0]
                y0, y1 = bb.minPoint.y * 10 + off[1], bb.maxPoint.y * 10 + off[1]
                z0, z1 = bb.minPoint.z * 10 + off[2], bb.maxPoint.z * 10 + off[2]
                if x1 > -32 and x0 < 32 and y1 > -82 and y0 < -55 and z1 > 4 and z0 < 46:
                    out.append('   %-70s %-30s %s' % (oo.fullPathName[-70:], b.name[:30], box(bb, off)))
    except Exception:
        out.append('FAILED\n' + traceback.format_exc())
    s = '\n'.join(out)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(s)
    return s
