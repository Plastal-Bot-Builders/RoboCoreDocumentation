"""Build the RoboCore progress tracker page and its seed files.

    python3 build.py

- tracker.html: src/tracker.template.html with the RoboCore logo and the Copperbelt contours inlined.
- seed/<collection>/<id>.json: one file per document, for the first load into the tracker's store.
  The live store is the record after that; these files are a snapshot, not a sync.
"""
import json
import re
from pathlib import Path

from seed_data import AREAS, ITEMS, MILESTONES

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "RoboCore_Event_Branding" / "assets"


def logo_svg() -> str:
    svg = (ASSETS / "robocore_logo.svg").read_text()
    svg = re.sub(r'\s(width|height)="[^"]*"', "", svg, count=2)
    svg = svg.replace('"black"', '"currentColor"').replace('"#000000"', '"currentColor"').replace('"#000"', '"currentColor"')
    return svg.replace("<svg", '<svg role="img" aria-label="RoboCore"', 1)


def contours_svg() -> str:
    svg = (ASSETS / "contours_copperbelt.svg").read_text()
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S)
    svg = re.sub(r'\s(width|height)="[^"]*"', "", svg, count=2)
    svg = svg.replace("<svg", '<svg class="contours" aria-hidden="true" focusable="false" preserveAspectRatio="xMidYMid slice"', 1)
    return re.sub(r">\s+<", "><", svg).strip()


def build_page() -> Path:
    page = (HERE / "src" / "tracker.template.html").read_text()
    page = page.replace("<!--LOGO-->", logo_svg()).replace("<!--CONTOURS-->", contours_svg())
    out = HERE / "tracker.html"
    out.write_text(page)
    return out


def write_seed() -> dict:
    seed = HERE / "seed"
    counts = {}
    for coll in ("areas", "items", "milestones"):
        d = seed / coll
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*.json"):
            f.unlink()
    for order, (aid, name, color, blurb) in enumerate(AREAS, start=1):
        (seed / "areas" / f"{aid}.json").write_text(json.dumps(
            {"name": name, "order": order, "color": color, "blurb": blurb}, ensure_ascii=False, indent=1))
    area_ids = {a[0] for a in AREAS}
    statuses = {"you", "active", "waiting", "idea", "parked", "done"}
    seen = set()
    for iid, area, status, title, done, nxt, waiting, started, updated in ITEMS:
        assert area in area_ids, iid
        assert status in statuses, iid
        assert iid not in seen, iid
        seen.add(iid)
        (seed / "items" / f"{iid}.json").write_text(json.dumps(
            {"area": area, "status": status, "title": title, "done": done, "next": nxt,
             "waiting": waiting, "started": started, "updated": updated}, ensure_ascii=False, indent=1))
    for n, (date, area, title) in enumerate(sorted(MILESTONES, key=lambda m: m[0]), start=1):
        assert area in area_ids, title
        (seed / "milestones" / f"m{n:03d}.json").write_text(json.dumps(
            {"date": date, "area": area, "title": title}, ensure_ascii=False, indent=1))
    counts = {"areas": len(AREAS), "items": len(ITEMS), "milestones": len(MILESTONES)}
    return counts


if __name__ == "__main__":
    out = build_page()
    counts = write_seed()
    by_status = {}
    for it in ITEMS:
        by_status[it[2]] = by_status.get(it[2], 0) + 1
    print(f"page: {out} ({out.stat().st_size // 1024} KB)")
    print("seed:", counts, "status:", by_status)
