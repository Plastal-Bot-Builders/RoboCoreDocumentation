"""Does each mating plug fit above its V2.0 board connector in the Stage 18 robot? Envelope boxes (plug body + 8 mm of
wire bend) are filled with points and tested against the frame, bridge and deck. Robot coordinates, mm."""
import numpy as np, trimesh
from c21_scene import load
Z = 45.5
ENV = {  # name: (x0, x1, y0, y1, z0, z1)
    'J102 XT30 female on the male (vertical)': (-16.5, -6.3, -29.0, -23.5, Z, Z + 26.0),
    'J403 ultrasonic 1x4 DuPont':              (-28.3, -17.7, -27.1, -24.4, Z + 2.5, Z + 24.5),
    'J404 line 1x5 DuPont':                    (13.7, 26.9, -27.1, -24.4, Z + 2.5, Z + 24.5),
    'J301 motor 1 SH plug (vertical)':         (-27.3, -19.3, 17.0, 22.0, Z, Z + 16.0),
    'J302 motor 2 SH plug (vertical)':         (19.3, 27.3, 17.0, 22.0, Z, Z + 16.0),
    'J401 servo 1 3-pin DuPont':               (-27.9, -25.3, -1.8, 6.0, Z + 2.5, Z + 24.5),
    'J402 servo 2 3-pin DuPont':               (25.3, 27.9, -1.8, 6.0, Z + 2.5, Z + 24.5),
    'J407 servo 3 3-pin DuPont':               (-27.9, -25.3, -6.5, 1.3, Z + 2.5, Z + 24.5),
    'J408 servo 4 3-pin DuPont':               (25.3, 27.9, -6.5, 1.3, Z + 2.5, Z + 24.5),
}
meshes = {n: load(n) for n in ('frame', 'bridge', 'deck')}
# keep only the robot's own frame bodies (the export carries a few stray bodies far away)
fr = meshes['frame']
parts = [p for p in fr.split(only_watertight=False) if np.all(np.abs(p.bounds[:, 0]) < 120) and np.all(np.abs(p.bounds[:, 1]) < 130)]
meshes['frame'] = trimesh.util.concatenate(parts)
print('frame bodies kept %d, box %s' % (len(parts), np.round(meshes['frame'].bounds, 1).tolist()))
for name, (x0, x1, y0, y1, z0, z1) in ENV.items():
    g = np.mgrid[x0:x1:0.5, y0:y1:0.5, z0:z1:0.5].reshape(3, -1).T
    hits = {}
    for n, m in meshes.items():
        inside = m.contains(g)
        if inside.any():
            p = g[inside]
            hits[n] = (int(inside.sum()), np.round(p.min(0), 1).tolist(), np.round(p.max(0), 1).tolist())
    print('%-42s %s' % (name, 'clear' if not hits else hits))
