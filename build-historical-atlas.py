"""Build four non-commercial CShapes 2.0 teaching maps from the upstream GeoJSON."""
import hashlib
import json
import sys
from pathlib import Path

YEARS = (1914, 1924, 1950, 1993)
PALETTE = ("#d1ad76", "#ae9aae", "#a9b69b", "#96adbd", "#c29386", "#bcb28c", "#94b6ae", "#cbab9a")
SOURCE = "https://icr.ethz.ch/data/cshapes/"
LICENSE = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
raw = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest() == "384b1ea90b9419f30a858d7ec237c85a22c60d1b35b5f85f215a1204f9989d42"
features = json.loads(raw)["features"]

def simplify(points, tolerance=0.034):
    if len(points) < 3:
        return points
    ax, ay = points[0][:2]
    bx, by = points[-1][:2]
    dx, dy = bx - ax, by - ay
    length = dx * dx + dy * dy
    def distance(point):
        px, py = point[:2]
        t = min(1, max(0, ((px-ax)*dx+(py-ay)*dy)/length)) if length else 0
        return (px-ax-t*dx)**2 + (py-ay-t*dy)**2
    k = max(range(1, len(points)-1), key=lambda i: distance(points[i]))
    if distance(points[k]) <= tolerance**2:
        return [points[0], points[-1]]
    return simplify(points[:k+1], tolerance)[:-1] + simplify(points[k:], tolerance)

def polygon_path(polygon):
    lon, lat = zip(*[p[:2] for p in polygon[0]])
    if max(lon) < -16 or min(lon) > 46 or max(lat) < 33 or min(lat) > 72:
        return ""
    paths = []
    for ring in polygon:
        points = simplify(ring)
        if len(points) < 4:
            continue
        coords = [f"{(x+16)*12:.1f},{(72-y)*12:.1f}" for x,y,*_ in points]
        paths.append("M"+"L".join(coords)+"Z")
    return "".join(paths)

for year in YEARS:
    date = (year, 1, 1)
    paths = []
    for f in features:
        p = f["properties"]
        start = (p["gwsyear"], p["gwsmonth"], p["gwsday"])
        end = (p["gweyear"], p["gwemonth"], p["gweday"])
        if not start <= date <= end:
            continue
        geo = f["geometry"]
        assert geo["type"] in ("Polygon", "MultiPolygon")
        polygons = [geo["coordinates"]] if geo["type"] == "Polygon" else geo["coordinates"]
        d = "".join(polygon_path(polygon) for polygon in polygons)
        if d:
            color = PALETTE[(p["gwcode"] ^ (p["gwcode"] >> 3)) % len(PALETTE)]
            paths.append(f'<path fill="{color}" d="{d}"/>')
    assert len(paths) >= 20
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 744 468">'
           f'<title>Europe on 1 January {year} — CShapes 2.0</title>'
           f'<desc>Cropped and simplified teaching map. Source {SOURCE}. License {LICENSE}</desc>'
           '<rect width="744" height="468" fill="#e1e9e9"/>'
           '<g fill-rule="evenodd" stroke="#4d473e" stroke-width=".8" stroke-linejoin="round">'
           + "".join(paths) + '</g></svg>\n')
    Path(f"site/assets/atlas-europe-{year}.svg").write_text(svg, encoding="utf-8")
