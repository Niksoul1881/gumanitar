"""Convert Natural Earth ne_110m_land.geojson into an offline atlas base map."""
from pathlib import Path
import hashlib
import json
import sys

source = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(source).hexdigest() == "9e0729ee253ca7d7a5c4ae9395fb1902264c5377c52e224d13dd85010e2835d9"
features = json.loads(source)["features"]
rings = []
for feature in features:
    geometry = feature["geometry"]
    coords = geometry["coordinates"]
    assert geometry["type"] in ("Polygon", "MultiPolygon")
    for polygon in ([coords] if geometry["type"] == "Polygon" else coords):
        for ring in polygon:
            rings.append("M" + "L".join(f"{(x+180)*2:.1f},{(90-y)*2:.1f}" for x,y,*_ in ring) + "Z")
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 360"><title>Natural Earth 1:110m land</title><path fill="#978166" stroke="#76674e" stroke-width=".45" fill-rule="evenodd" d="' + "".join(rings) + '"/></svg>'
Path("site/assets/atlas-land.svg").write_text(svg + "\n", encoding="utf-8")
