"""B4d: pads trimmed 0.25 mm (they pressed 0.05 mm into the gearbox bosses); the four motor inserts re-seated flush
with the new pad faces. New instances are verified against the intended matrix before the old ones are removed."""
import traceback, time
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())
LOG = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/logs/b4d.log'
NEW_PAD = PAD_OUT - 0.25   # 23.05

def same(m1, m2):
    return all(abs(m1.getCell(i, j) - m2.getCell(i, j)) < 1e-6 for i in range(3) for j in range(4))

def build():
    out = []; t0 = time.time()
    def log(s):
        out.append(s); open(LOG, 'a', encoding='utf-8').write(s + '\n')
    open(LOG, 'w', encoding='utf-8').write('')
    try:
        d = design(); r = root()
        if app().activeDocument.name != 'RoboCore Balance Bot': raise RuntimeError('wrong document')
        fo = occ('Frame'); fc = fo.component; fb = big(fc)
        for s in (1, -1):
            box(fc, s * NEW_PAD, -15, HOLE_Z - 6, s * (PAD_OUT + 0.5), 15, HOLE_Z + 6, CUT, [fb], 'B4 pad faces trimmed to |x| 23.05 (0.25 off the gearbox bosses) %s' % ('R' if s > 0 else 'L')); fb = big(fc)
        mR = [o for o in occs('XRP motor') if o.transform2.translation.x > 0][0]
        case = [b for b in all_bodies(mR) if b.assemblyContext.name.startswith(('Bottom half', 'Upper half'))]
        log('pad/gearbox interference after the trim: %.3f mm3' % inter([fb.createForAssemblyContext(fo)], case))
        ins = occs('Heat-set insert M3')
        motor_ins = [o for o in ins if abs(abs(o.transform2.translation.x * 10) - PAD_OUT) < 0.05]
        log('motor inserts found: %d of %d' % (len(motor_ins), len(ins)))
        comp = motor_ins[0].component
        t_first = r.allOccurrencesByComponent(comp).item(0).transform2.copy()
        new = []
        for o in motor_ins:
            t = o.transform2; s = 1 if t.translation.x > 0 else -1
            want = mat((s * NEW_PAD, t.translation.y * 10, t.translation.z * 10), (0, s, 0), (0, 0, 1), (s, 0, 0))
            got = None
            for label, m in (('direct', want), ('pre-composed', None)):
                if m is None:
                    m = want.copy(); m.transformBy(t_first)      # = t_first * want (stored result is then t_first^-1 * m = want)
                oc = r.occurrences.addExistingComponent(comp, m)
                if same(oc.transform2, want): got = oc; log('  insert %s: %s matrix held' % (o.name.split(':')[-1], label)); break
                tr = oc.transform2.translation; log('  insert %s: %s gave (%.2f, %.2f, %.2f); retry' % (o.name.split(':')[-1], label, tr.x * 10, tr.y * 10, tr.z * 10)); oc.deleteMe()
            if got is None: raise RuntimeError('could not place a motor insert exactly')
            new.append(got)
        grp = next((r.rigidGroups.item(i) for i in range(r.rigidGroups.count) if r.rigidGroups.item(i).name.startswith('RG chassis')), None)
        members = [grp.occurrences.item(k) for k in range(grp.occurrences.count) if grp.occurrences.item(k).assemblyContext is None] if grp else []
        keep = [m for m in members if all(m.entityToken != o.entityToken for o in motor_ins)]
        if grp: grp.deleteMe()
        for o in motor_ins: o.deleteMe()
        c = adsk.core.ObjectCollection.create()
        for o in keep + new: c.add(o)
        g = r.rigidGroups.add(c, True); g.name = 'RG chassis (frame grounded; deck, cradle, cells, board, motors, fasteners)'
        save('B4d: pads trimmed 0.25, motor inserts re-seated flush')
        mb = [b for m_ in occs('XRP motor') for b in all_bodies(m_) if b.assemblyContext.name.startswith(('Bottom half', 'Upper half'))]
        insb = [b for o in new for b in all_bodies(o)]
        log('after: frame/motor cases %.3f mm3, new inserts/motor cases %.3f mm3, new inserts/frame %.3f mm3; timeline %d; %.0f s' % (
            inter([big(fc).createForAssemblyContext(fo)], mb), inter(insb, mb), inter(insb, [big(fc).createForAssemblyContext(fo)]), d.timeline.count, time.time() - t0))
        em = d.exportManager; path = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/export/BalanceBot_Frame.stl'
        opts = em.createSTLExportOptions(fc, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False; em.execute(opts)
        log('frame STL re-exported')
    except Exception:
        log('FAILED:\n' + traceback.format_exc()[-1500:])
    return '\n'.join(out)
