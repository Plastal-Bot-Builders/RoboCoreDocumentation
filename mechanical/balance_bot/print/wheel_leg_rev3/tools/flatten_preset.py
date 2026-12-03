"""Resolve a Bambu Studio system preset's 'inherits' chain into one flat JSON (the CLI wants complete settings)."""
import json, os, sys
R = '/Applications/BambuStudio.app/Contents/Resources/profiles/BBL'


def load(kind, name):
    d = json.load(open(os.path.join(R, kind, name + '.json'), encoding='utf-8'))
    if d.get('inherits'):
        base = load(kind, d['inherits'])
        base.update({k: v for k, v in d.items() if k != 'inherits'})
        d = base
    return d


def flat(kind, name, out, **override):
    d = load(kind, name)
    # complete settings, but still marked as a user preset that inherits the system one: the CLI checks compatibility
    # through 'inherits' for user presets
    d['inherits'] = name
    d['from'] = 'User'
    d['name'] = name + ' (flat)'
    if kind == 'machine':
        d['printer_settings_id'] = name + ' (flat)'
    elif kind == 'process':
        d['print_settings_id'] = name + ' (flat)'
    else:
        d['filament_settings_id'] = [name + ' (flat)']
    d.update(override)
    json.dump(d, open(out, 'w', encoding='utf-8'), indent=1)
    return out


if __name__ == '__main__':
    kind, name, out = sys.argv[1:4]
    print(flat(kind, name, out))
