#!/usr/bin/env python3
"""Packs the robot's CAD shapes into web/model.bin, the file the app's 3D view loads.

    python3 tools/make_model.py

Source: model_src/ (probe.json, meshes.json, meshes.bin), a read-only export of the Fusion document
"RoboCore Wheel-Leg Bot v2.1" made by the two scripts in tools/fusion/. Re-run them when the CAD changes.

What happens here:
  1. every exported body goes to one of nine moving pieces, by the model's own rigid groups;
  2. each part is taken at "normal" or "low" detail (round, visible parts get more);
  3. corners that are the same are joined, positions are rounded to 0.01 mm and stored compactly;
  4. the joint positions are read from the model's joints, so the app moves the pieces as the CAD does.

File layout (little-endian): 'RCM1', uint32 length of the JSON header, the header (padded with spaces to 4 bytes),
then the data. The header lists the pieces and, for each chunk, where its data starts. One chunk holds:
    int16 x[verts], y[verts], z[verts]   each value is the step from the corner before, in units of frame.unit mm
    uint8 paint[verts]                   number of the material in header.materials
    int8  nx[verts], ny[verts], nz[verts] the surface direction, scaled to 127
    (one pad byte if needed to reach an even offset)
    uint16 index[3 * tris]               corners are numbered in order of first use; each value is
                                         (number of corners used so far) - (corner number), so 0 means "a new corner"
web/js/model3d.js reads this (decodeModel).

Written as plain top-level code on purpose: with Python 3.14 and numpy 2.2 array arithmetic inside functions can
overwrite local arrays.
"""
import datetime
import gzip
import json
import pathlib
import sys

import numpy as np
from scipy.spatial import ConvexHull

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "model_src", ROOT / "web" / "model.bin"
UNIT = 0.01                      # mm for one step of a stored position
CHUNK = 60000                    # most corners in one chunk (the index is 16 bits)
BOARD = "RoboCore V2 (STEP)"
BOARD_SMALLEST = 2.2             # mm: board parts smaller than this (0402 to 0805 chips) are left out

meta = json.loads((SRC / "meshes.json").read_text())
probe = json.loads((SRC / "probe.json").read_text())
blob = np.fromfile(SRC / "meshes.bin", dtype=np.uint8)

# ---------------------------------------------------------------- which piece each part belongs to
GROUPS = {"RG crank": "crank", "RG rocker": "rocker", "RG leg plate": "shin", "RG wheel": "wheel"}
link_of = {}
for group in probe["rigid"]:
    words = group["name"].split(" (")[0].rsplit(" ", 1)
    if words[0] in GROUPS and words[-1] in ("L", "R"):
        for member in group["members"]:
            link_of[member] = f"{GROUPS[words[0]]}_{words[-1].lower()}"
LINKS = ["body", "crank_l", "crank_r", "rocker_l", "rocker_r", "shin_l", "shin_r", "wheel_l", "wheel_r"]

# ---------------------------------------------------------------- how much detail each part gets
NORMAL = ("Wheel 80", "Tyre 80", "Wheel clamp ring", "Red motor", "Battery18650", "Crank", "Rocker", "Deck", "Skid",
          "MG90S Servo Horn", "Leg plate", "R5 Side plate", "R5 Core", "R5 Pivot spacer")
LEFT_OUT = ("Bearing 683ZZ",)    # sit inside the knee bosses behind screw heads


def detail(comp):
    return "normal" if comp.startswith(NORMAL) else "low"


# ---------------------------------------------------------------- materials: colours as in the CAD, a few merged
palette = []                     # [r, g, b, gloss, metal, name, area]


def paint(rgba, name, comp):
    """The palette number for a CAD colour. Near-identical colours share one entry, so 31 are enough."""
    rgb = [int(v) for v in (rgba or [128, 128, 128])[:3]]
    spread = max(rgb) - min(rgb)
    if name.startswith("Tyre"):
        kind = (0.06, 0)
    elif "Steel" in name or (spread < 14 and 120 <= rgb[0] <= 222 and not name.startswith("RoboCore")):
        kind = (0.55, 1)         # screws, pins and cans: grey and shiny
    elif rgb[0] > 200 and rgb[1] > 170 and rgb[2] < 160 and spread > 60:
        kind = (0.6, 1)          # gold contacts
    else:
        kind = (0.3, 0)
    for number, entry in enumerate(palette):
        if (entry[3], entry[4]) == kind and max(abs(a - b) for a, b in zip(entry[:3], rgb)) <= MERGE:
            return number
    palette.append([*rgb, *kind, name])
    return len(palette) - 1


# ---------------------------------------------------------------- gather the triangles of every piece
chosen = []
skipped = {"small board parts": 0, "left out": 0}
for body in meta["bodies"]:
    path, comp = body["path"], body["comp"]
    if comp.startswith(LEFT_OUT):
        skipped["left out"] += 1
        continue
    size = max(h - l for l, h in zip(body["lo"], body["hi"]))
    if path.startswith(BOARD) and size < BOARD_SMALLEST:
        skipped["small board parts"] += 1
        continue
    chosen.append(body)

for MERGE in (6, 10, 14, 18, 24):            # widen the colour merge until the palette fits
    palette.clear()
    piles = {name: [] for name in LINKS}
    for body in chosen:
        path, comp = body["path"], body["comp"]
        link = link_of.get(path) or link_of.get(path.split("+")[0]) or "body"
        level = detail(comp)
        for piece in body["pieces"]:
            part = piece.get(level) or piece["low"]
            if not part["tris"]:
                continue
            n, t, at = part["nodes"], part["tris"], part["at"]
            xyz = blob[at:at + n * 12].view("<f4").reshape(n, 3)
            nrm = blob[at + n * 12:at + n * 24].view("<f4").reshape(n, 3)
            tri = blob[at + n * 24:at + n * 24 + t * 12].view("<i4").reshape(t, 3)
            piles[link].append((xyz, nrm, tri, paint(piece["rgba"], piece["ap"], comp), comp))
    if len(palette) <= 31:                    # number 31 is the test stand, drawn by the app
        break
else:
    sys.exit(f"{len(palette)} colours do not fit the palette of 31")

# ---------------------------------------------------------------- pack
data = bytearray()
links_out, totals = [], {"tris": 0, "verts": 0}
lo_all, hi_all = np.full(3, 1e9), np.full(3, -1e9)
top_z = -1e9
for name in LINKS:
    chunks, batch, count = [], [], 0
    groups = []
    for item in piles[name]:
        if count + len(item[0]) > CHUNK and batch:
            groups.append(batch)
            batch, count = [], 0
        batch.append(item)
        count += len(item[0])
    if batch:
        groups.append(batch)
    for batch in groups:
        offset, rows, tris = 0, [], []
        for xyz, nrm, tri, number, comp in batch:
            q = np.rint(xyz.astype(np.float64) / UNIT).astype(np.int64)
            length = np.linalg.norm(nrm.astype(np.float64), axis=1, keepdims=True)
            length[length == 0] = 1.0
            unit_n = np.rint(nrm.astype(np.float64) / length * 127).astype(np.int64)
            rows.append(np.hstack([q, unit_n, np.full((len(q), 1), number, dtype=np.int64)]))
            tris.append(tri.astype(np.int64) + offset)
            offset += len(q)
        rows, tris = np.vstack(rows), np.vstack(tris)
        if np.abs(rows[:, :3]).max() > 32767:
            sys.exit(f"{name}: a position does not fit 16 bits at {UNIT} mm")
        lo_all, hi_all = np.minimum(lo_all, rows[:, :3].min(axis=0) * UNIT), np.maximum(hi_all, rows[:, :3].max(axis=0) * UNIT)
        if name == "body":
            top_z = max(top_z, rows[:, 2].max() * UNIT)
        # join corners that are the same in place, direction and paint
        unique, inverse = np.unique(rows, axis=0, return_inverse=True)
        tris = inverse.reshape(-1)[tris]
        keep = (tris[:, 0] != tris[:, 1]) & (tris[:, 1] != tris[:, 2]) & (tris[:, 0] != tris[:, 2])
        tris = tris[keep]
        # number the corners in the order the triangles first use them
        flat = tris.reshape(-1)
        _, first = np.unique(flat, return_index=True)
        order = flat[np.sort(first)]
        rank = np.full(len(unique), -1, dtype=np.int64)
        rank[order] = np.arange(len(order))
        verts = unique[order]
        flat = rank[flat]
        seen = np.maximum.accumulate(flat)                      # highest corner number so far
        before = np.concatenate([[-1], seen[:-1]])
        code = (before + 1) - flat                              # 0 = a new corner
        if code.min() < 0 or code.max() > 65535 or len(verts) > 65535:
            sys.exit(f"{name}: a chunk is too large for 16-bit numbers")
        steps = np.diff(verts[:, :3], axis=0, prepend=np.zeros((1, 3), dtype=np.int64))
        steps = ((steps + 32768) % 65536 - 32768).astype("<i2")
        at = len(data)
        for axis in range(3):
            data += steps[:, axis].tobytes()
        data += verts[:, 6].astype(np.uint8).tobytes()
        for axis in range(3, 6):
            data += verts[:, axis].astype(np.int8).tobytes()
        if len(data) & 1:
            data += b"\0"
        data += code.astype("<u2").tobytes()
        chunks.append({"verts": int(len(verts)), "tris": int(len(tris)), "at": at})
        totals["tris"] += len(tris)
        totals["verts"] += len(verts)
    links_out.append({"name": name, "chunks": chunks})

# ---------------------------------------------------------------- the joints, read from the CAD
joints = {j["name"].split(" (")[0]: j for j in probe["joints"]}
side = lambda key: {s.lower(): [round(v, 3) for v in joints[f"{key} {s}"]["origin"]] for s in ("L", "R")}
o1, o2, k1, axle = side("Hip O1"), side("Hip O2"), side("Knee K1"), side("Wheel")
link_length = round(float(np.hypot(o1["r"][1] - k1["r"][1], o1["r"][2] - k1["r"][2])), 3)
for name, j in joints.items():
    if abs(j.get("value") or 0) > 1e-6:
        sys.exit(f"The joint '{name}' is not at zero in the CAD file: export it with the links level")
tyres = [b for b in meta["bodies"] if b["comp"].startswith("Tyre 80")]
wheel_radius = round((tyres[0]["hi"][2] - tyres[0]["lo"][2]) / 2, 1)
core = next(b for b in meta["bodies"] if b["comp"].startswith("R5 Core"))
limits = joints["Hip O1 R"]["limits"]
# The body's outline from the side, as a few corner points: what touches the floor when the robot lies down.
body_points = np.vstack([item[0] for item in piles["body"]]).astype(np.float64)
side_view = body_points[:, 1:3]
outline = side_view[ConvexHull(side_view).vertices]
angles = np.radians(np.arange(0, 360, 15))
picks = sorted({int(np.argmax(outline[:, 0] * np.cos(a) + outline[:, 1] * np.sin(a))) for a in angles})
hull = [[round(float(outline[i, 0]), 1), round(float(outline[i, 1]), 1)] for i in picks]
half_width = round(float(np.abs(body_points[:, 0]).max()), 1)
frame = {
    "unit": UNIT, "link": link_length, "wheelRadius": wheel_radius,
    "o1": o1, "o2": o2, "axle": axle,
    "rest": [0, 0, round(core["lo"][2], 2)],                    # the underside of the body, where a stand holds it
    "top": [0, 0, round(float(top_z), 1)],
    "hipMin": round(float(np.degrees(limits[1])), 1), "hipMax": round(float(np.degrees(limits[3])), 1),
    "hull": hull, "halfWidth": half_width,
}
head = {
    "source": {"document": meta["document"], "timeline": meta["timeline"], "packed": datetime.date.today().isoformat(),
               "triangles": int(totals["tris"])},
    "frame": frame,
    "materials": [{"name": e[5], "rgb": e[:3], "gloss": e[3], "metal": e[4]} for e in palette],
    "links": links_out,
}
text = json.dumps(head, separators=(",", ":")).encode()
text += b" " * (-len(text) % 4)
packed = b"RCM1" + len(text).to_bytes(4, "little") + text + bytes(data)
OUT.write_bytes(packed)

print(f"{meta['document']}, timeline {meta['timeline']}: {len(chosen)} bodies used, left out {skipped}")
for link in links_out:
    print(f"  {link['name']:9s} {sum(c['tris'] for c in link['chunks']):6d} triangles  {sum(c['verts'] for c in link['chunks']):6d} corners  {len(link['chunks'])} chunk(s)")
print(f"  total     {totals['tris']:6d} triangles  {totals['verts']:6d} corners, {len(palette)} colours (merge {MERGE})")
print(f"  size      x {lo_all[0]:.1f}..{hi_all[0]:.1f}  y {lo_all[1]:.1f}..{hi_all[1]:.1f}  z {lo_all[2]:.1f}..{hi_all[2]:.1f} mm")
print(f"  frame     {json.dumps(frame)}")
print(f"web/model.bin  {len(packed) / 1024:.0f} kB, {len(gzip.compress(packed, 9)) / 1024:.0f} kB gzipped")
