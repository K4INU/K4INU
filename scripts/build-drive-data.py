"""Build ordinary road infrastructure chunks from a Geofabrik OSM PBF."""
import json, math, sys
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone
import osmium
ROOT=Path("apps/drive-data")
STEP=.25
class Collector(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.tiles=defaultdict(list)
    def node(self,n):
        if not n.location.valid(): return
        t=n.tags
        category={"traffic_signals":"signal","street_lamp":"street_lamp","construction":"construction"}.get(t.get("highway"))
        if t.get("railway")=="level_crossing": category="rail"
        if t.get("amenity")=="charging_station": category="charging"
        if not category: return
        lat,lon=n.location.lat,n.location.lon
        key=f"{math.floor(lat/STEP)}_{math.floor(lon/STEP)}"
        self.tiles[key].append({"type":"Feature","id":str(n.id),"geometry":{"type":"Point","coordinates":[lon,lat]},"properties":{"category":category,"name":t.get("name",""),"source":"OpenStreetMap contributors"}})
h=Collector()
h.apply_file(sys.argv[1])
ROOT.mkdir(parents=True,exist_ok=True)
for key,features in h.tiles.items():
    (ROOT/(key+".json")).write_text(json.dumps({"type":"FeatureCollection","features":features},separators=(",",":")),encoding="utf-8")
(ROOT/"manifest.json").write_text(json.dumps({"step":STEP,"built":datetime.now(timezone.utc).isoformat(),"tiles":sorted(h.tiles),"source":"OpenStreetMap contributors / Geofabrik","license":"ODbL"}),encoding="utf-8")
