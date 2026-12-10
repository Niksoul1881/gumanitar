"""Prepare the published 48-state inputs from the two Census Bureau tables."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).parent
BOUNDARY_URL = "https://tigerweb.geo.census.gov/arcgis/rest/services/Generalized_TAB2020/State_County/MapServer/9/query?where=1%3D1&outFields=NAME%2CGEOID&returnGeometry=true&outSR=5070&f=json"
COUNTS_URL = "https://www2.census.gov/programs-surveys/decennial/2020/data/apportionment/population-density-data-table.pdf#page=1"
EXCLUDE = {"02", "11", "15", "72"}  # Alaska, DC, Hawaii, Puerto Rico
raw=json.loads((ROOT / "D-01-census-tiger-20m.json").read_bytes())
assert raw["spatialReference"]["wkid"]==5070
with (ROOT / "D-01-census-density-2020.csv").open(encoding="utf-8",newline="") as stream:
    values={r["state"]:r for r in csv.DictReader(stream)}
states=sorted(raw["features"],key=lambda x:x["attributes"]["GEOID"])
assert len(states)==len(values)==52
assert {x["attributes"]["NAME"] for x in states}==set(values)
rows=[]
boundaries={}
for state in states:
    name=state["attributes"]["NAME"]
    fips=state["attributes"]["GEOID"]
    if fips in EXCLUDE:
        continue
    rows.append({"fips":fips,**values[name]})
    boundaries[fips]=[[[round(x),round(y)] for x,y in ring] for ring in state["geometry"]["rings"]]
assert len(rows)==len(boundaries)==48 and all(isinstance(k,str) and len(k)==2 for k in boundaries)
with (ROOT / "D-01-population-2020.csv").open("w",encoding="utf-8",newline="") as stream:
    writer=csv.DictWriter(stream,fieldnames=("fips","state","population_2020","density_per_land_sqmi_2020"),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
geo={"projection":"EPSG:5070","vintage":2020,"source":BOUNDARY_URL,"population_source":COUNTS_URL,"geometry_unit":"metre, rounded","rings_by_fips":boundaries}
(ROOT / "D-01-boundaries-2020-5070.json").write_text(json.dumps(geo,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
