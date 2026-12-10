"""Generate Kainu Drive infrastructure GeoJSON tiles from OSM PBF extracts.
Usage: pip install osmium
       python scripts/build_drive_tiles.py region.osm.pbf [more.osm.pbf ...]
Publish apps/drive-infrastructure/ with the website.
Data © OpenStreetMap contributors, ODbL: https://www.openstreetmap.org/copyright
"""
import argparse
import collections
import json
import math
from pathlib import Path
import osmium

STEP = 0.1
OUT = Path(__file__).resolve().parents[1] / "apps" / "drive-infrastructure"

class Handler(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.tiles = collections.defaultdict(dict)

    def node(self, n):
        category = {"traffic_signals": "signal", "street_lamp": "street_lamp"}.get(n.tags.get("highway"))
        if not category or not n.location.valid():
            return
        lat, lon = n.location.lat, n.location.lon
        key = f"{math.floor(lat / STEP)}_{math.floor(lon / STEP)}"
        self.tiles[key][str(n.id)] = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]}, "properties": {"category": category, "name": n.tags.get("name", ""), "osm_id": n.id}}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extracts", nargs="+", type=Path)
    args = parser.parse_args()
    h = Handler()
    for pbf in args.extracts:
        h.apply_file(str(pbf))
    OUT.mkdir(parents=True, exist_ok=True)
    for key, features in h.tiles.items():
        (OUT / (key + ".json")).write_text(json.dumps({"type": "FeatureCollection", "features": list(features.values())}, separators=(",", ":")), encoding="utf-8")
    (OUT / "manifest.json").write_text(json.dumps({"step": STEP, "tiles": sorted(h.tiles), "source": "OpenStreetMap contributors", "license": "ODbL", "coverage": [p.name for p in args.extracts]}, separators=(",", ":")), encoding="utf-8")
    (OUT / "LICENSE.txt").write_text("Data © OpenStreetMap contributors, available under ODbL 1.0. https://www.openstreetmap.org/copyright\n", encoding="utf-8")
    print(f"Wrote {len(h.tiles)} tiles, {sum(map(len, h.tiles.values()))} features.")

if __name__ == "__main__":
    main()
