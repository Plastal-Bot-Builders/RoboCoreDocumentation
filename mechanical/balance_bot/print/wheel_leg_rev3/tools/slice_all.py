"""Slices every plate with the Bambu Studio CLI for Fred's Bambu Lab A1 mini (0.4 nozzle, Textured PEI plate) and his
filament presets (Generic PETG @BBL A1M, Generic TPU @BBL A1M), with the per-plate settings of the print guide.
Writes ../sliced/Plate_N_<name>_A1mini.gcode.3mf (ready to send to the printer) and adds time + grams to ../manifest.json.
A scratch --datadir keeps Fred's own Bambu Studio settings untouched.
Run: python3 slice_all.py"""
import json
import os
import subprocess
import sys
sys.path.insert(0, os.path.dirname(__file__))
from flatten_preset import flat

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
B = '/Applications/BambuStudio.app/Contents/MacOS/BambuStudio'
TMP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad/bambu'
COMMON = {'curr_bed_type': 'Textured PEI Plate', 'sparse_infill_pattern': 'gyroid', 'top_shell_layers': '5', 'bottom_shell_layers': '4'}
SETTINGS = {   # plate id: (filament preset, process overrides)
    '0': ('Generic PETG @BBL A1M', {'wall_loops': '3', 'sparse_infill_density': '30%'}),
    '1': ('Generic PETG @BBL A1M', {'wall_loops': '3', 'sparse_infill_density': '20%'}),
    '2': ('Generic PETG @BBL A1M', {'wall_loops': '4', 'sparse_infill_density': '40%'}),
    '3': ('Generic PETG @BBL A1M', {'wall_loops': '4', 'sparse_infill_density': '30%', 'enable_support': '1',
                                    'support_type': 'normal(auto)', 'support_on_build_plate_only': '1'}),
    '4': ('Generic TPU @BBL A1M', {'wall_loops': '3', 'sparse_infill_density': '20%'}),
}

if __name__ == '__main__':
    os.makedirs(os.path.join(TMP, 'data'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'sliced'), exist_ok=True)
    man = json.load(open(os.path.join(ROOT, 'manifest.json')))
    machine = flat('machine', 'Bambu Lab A1 mini 0.4 nozzle', os.path.join(TMP, 'machine.json'))
    for p in man['plates']:
        fil_name, over = SETTINGS[p['plate']]
        o = dict(COMMON)
        o.update(over)
        proc = flat('process', '0.20mm Standard @BBL A1M', os.path.join(TMP, 'process_%s.json' % p['plate']), **o)
        fil = flat('filament', fil_name, os.path.join(TMP, 'filament_%s.json' % p['plate']))
        out = os.path.join(TMP, 'out_plate_%s' % p['plate'])
        os.makedirs(out, exist_ok=True)
        name = os.path.basename(p['file']).replace('.3mf', '_A1mini.gcode.3mf')
        cmd = [B, '--datadir', os.path.join(TMP, 'data'), '--debug', '2', '--orient', '0', '--arrange', '0',
               '--load-settings', machine + ';' + proc, '--load-filaments', fil, '--slice', '0', '--outputdir', out,
               '--export-3mf', name, os.path.join(ROOT, p['file'])]
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=TMP, timeout=1800)
        res = json.load(open(os.path.join(out, 'result.json')))
        if res.get('return_code') != 0:
            print('plate %s FAILED: %s' % (p['plate'], res.get('error_string')))
            continue
        sp = res['sliced_plates'][0]
        t = sp.get('main_predication', 0)
        g = sum(f.get('total_used_g', 0) for f in sp.get('filaments', []))
        os.replace(os.path.join(out, name), os.path.join(ROOT, 'sliced', name))
        p.update(dict(sliced='sliced/' + name, print_time_min=round(t / 60), filament_g=round(g, 1), filament=fil_name,
                      settings=dict(o, layer_height='0.20 mm', nozzle='0.4 mm')))
        print('plate %s %-40s %4.0f min  %6.1f g  (%s, walls %s, infill %s%s)' % (
            p['plate'], p['name'], t / 60, g, fil_name, o['wall_loops'], o['sparse_infill_density'],
            ', support on plate only' if o.get('enable_support') == '1' else ''))
    json.dump(man, open(os.path.join(ROOT, 'manifest.json'), 'w'), indent=1)
