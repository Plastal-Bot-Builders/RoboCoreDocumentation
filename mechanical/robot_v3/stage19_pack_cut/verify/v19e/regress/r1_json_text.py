"""Stage 19e regression, part 1 (plain Python, no CAD kernel):
  a. pc_after_transforms*.json 19d vs 19e: path, component, world matrix (exact), bodies, children, volume;
  b. every exported STEP 19d vs 19e: DATA section compared after blanking Fusion's export time stamps
     (PRODUCT / PRODUCT_DEFINITION ids 'YYYY-MM-DD-hh-mm-ss-mmm'); for changed files: entity-level diff size;
  c. pc_hw_dump.json (and the derived pc_hw.json / pc_hw_s18.json) 19d vs 19e, entry by entry.
Output: r1_json_text_out.txt"""
import hashlib
import json
import os
import re

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'verify/v19e/regress/'
B = PC + 'before_19e/'
log = open(OUT + 'r1_json_text_out.txt', 'w')


def w(s=''):
    print(s, flush=True)
    log.write(s + '\n')


w('=== a. world matrices / metadata (pc_after_transforms*.json)')
for tj in ('pc_after_transforms.json', 'pc_after_transforms_s18.json'):
    A, E = json.load(open(B + tj)), json.load(open(PC + tj))
    w('%s: keys 19d %d, 19e %d, same key set %s' % (tj, len(A), len(E), set(A) == set(E)))
    for k in A:
        a, e = A[k], E[k]
        dm = max(abs(x - y) for x, y in zip(a['world'], e['world']))
        same = {f: a[f] == e[f] for f in ('path', 'component', 'world', 'bodies', 'children')}
        w('  %-14s world identical %s (max |diff| %.3g)  path %s comp %s bodies %s children %s  vol 19d %.4f 19e %.4f diff %+.4f' % (
            k, same['world'], dm, same['path'], same['component'], same['bodies'], same['children'], a['volume_mm3'],
            e['volume_mm3'], e['volume_mm3'] - a['volume_mm3']))

w()
w('=== b. STEP DATA sections with export time stamps blanked')
TS = re.compile(r"'\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}-\d{3}'")


def data_section(fn):
    txt = open(fn, encoding='latin-1').read()
    i = txt.index('\nDATA;')
    return TS.sub("'<ts>'", txt[i:])


def entities(txt):
    """'#n=...;' records joined over line breaks -> dict n -> text"""
    out = {}
    for m in re.finditer(r'#(\d+)\s*=\s*(.*?);\s*(?=\n#|\nENDSEC)', txt, re.S):
        out[int(m.group(1))] = re.sub(r'\s+', ' ', m.group(2))
    return out


for sd in ('step_after', 'step_after_s18'):
    for fn in sorted(os.listdir(PC + sd)):
        if not fn.endswith('.step'):
            continue
        da, de = data_section(B + sd + '/' + fn), data_section(PC + sd + '/' + fn)
        ha, he = hashlib.sha256(da.encode('latin-1')).hexdigest()[:12], hashlib.sha256(de.encode('latin-1')).hexdigest()[:12]
        line = '  %-16s %-30s 19d %s 19e %s %s' % (sd, fn, ha, he, 'IDENTICAL' if da == de else 'DIFFERENT')
        if da != de:
            ea, ee = entities(da), entities(de)
            va, ve = set(ea.values()), set(ee.values())
            line += ' | entities 19d %d 19e %d; texts only in 19d %d, only in 19e %d' % (len(ea), len(ee), len(va - ve), len(ve - va))
        w(line)

w()
w('=== c. hardware dumps')
for fn in ('pc_hw_dump.json', 'pc_hw.json', 'pc_hw_s18.json', 'pc_counts.json'):
    ra, re_ = open(B + fn, 'rb').read(), open(PC + fn, 'rb').read()
    w('%s: bytes 19d %d 19e %d, sha256 19d %s 19e %s, byte-identical %s; mtime 19d %s 19e %s' % (
        fn, len(ra), len(re_), hashlib.sha256(ra).hexdigest()[:16], hashlib.sha256(re_).hexdigest()[:16], ra == re_,
        __import__('time').strftime('%H:%M:%S', __import__('time').localtime(os.path.getmtime(B + fn))),
        __import__('time').strftime('%H:%M:%S', __import__('time').localtime(os.path.getmtime(PC + fn)))))
A, E = json.load(open(B + 'pc_hw_dump.json')), json.load(open(PC + 'pc_hw_dump.json'))
w('pc_hw_dump entries 19d %d 19e %d' % (len(A), len(E)))
ka = {a['path']: a for a in A}
ke = {e['path']: e for e in E}
w('  unique paths 19d %d 19e %d; only in 19d %d; only in 19e %d' % (len(ka), len(ke), len(set(ka) - set(ke)), len(set(ke) - set(ka))))
nd, maxd, comp_diff, vis_diff = 0, 0.0, 0, 0
for p in ka:
    if p not in ke:
        continue
    a, e = ka[p], ke[p]
    d = max(abs(x - y) for x, y in zip(a['world'], e['world']))
    maxd = max(maxd, d)
    nd += d > 0
    comp_diff += a['component'] != e['component']
    vis_diff += a['visible'] != e['visible']
w('  same path: %d; matrices differing %d (max |diff| %.3g, translation in cm); component differs %d; visibility differs %d' % (
    len(set(ka) & set(ke)), nd, maxd, comp_diff, vis_diff))
w('  order identical %s; visible 19e %d / hidden %d' % ([a['path'] for a in A] == [e['path'] for e in E],
                                                      sum(1 for e in E if e['visible']), sum(1 for e in E if not e['visible'])))
for fn in ('pc_hw.json', 'pc_hw_s18.json'):
    A, E = json.load(open(B + fn)), json.load(open(PC + fn))
    la, le = {h['label']: h for h in A['hw']}, {h['label']: h for h in E['hw']}
    dm = max([max(abs(x - y) for x, y in zip(la[k]['world'], le[k]['world'])) for k in la if k in le] or [0])
    w('%s: hw 19d %d 19e %d, labels equal %s, max world |diff| %.3g, pose equal %s, groups equal %s, contact_ok equal %s' % (
        fn, len(A['hw']), len(E['hw']), set(la) == set(le), dm, A['pose'] == E['pose'], A['groups'] == E['groups'],
        A['contact_ok'] == E['contact_ok']))
log.close()
