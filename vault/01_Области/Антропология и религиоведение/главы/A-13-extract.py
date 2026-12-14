"""Reproduce the nine English regional fractions from official ONS data.
Run with no arguments to download the versioned inputs, or pass
a previously downloaded TS027 CSV and ArcGIS lookup JSON.
"""
from pathlib import Path
import collections,csv,io,json,sys,urllib.request,urllib.parse
HERE=Path(__file__).resolve().parent
TS="https://download.ons.gov.uk/downloads/datasets/TS027/editions/2021/versions/3.csv"
LOOKUP="https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LAD21_RGN21_EN_LU_e39114ca0d934551b012bba304cdd11f/FeatureServer/0/query?"+urllib.parse.urlencode(dict(where="1=1",outFields="LAD21CD,RGN21CD,RGN21NM",returnGeometry="false",f="json"))
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=30) as r:
        return r.read()
assert len(sys.argv) in (1,3)
if len(sys.argv)==3:
    raw=Path(sys.argv[1]).read_bytes()
    lookup=json.loads(Path(sys.argv[2]).read_bytes())
else:
    raw=get(TS)
    lookup=json.loads(get(LOOKUP))

if "features" in lookup:
    assert not lookup.get("exceededTransferLimit") and not lookup.get("error")
    records=[feature["attributes"] for feature in lookup["features"]]
    mapping={record["LAD21CD"]:(record["RGN21CD"],record["RGN21NM"]) for record in records}
else:
    assert not lookup.get("error")
    mapping=lookup
assert len(mapping)==309
groups=collections.defaultdict(collections.Counter)
seen=set()
stream=csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
header=next(stream)
assert header[0]=="Lower Tier Local Authorities Code" and header[-1]=="Observation",header
for lad,name,cat,label,n in stream:
    if not lad.startswith("E"):
        continue
    assert (lad,cat) not in seen,(lad,cat)
    seen.add((lad,cat)); groups[tuple(mapping[lad])][cat]+=int(n)
assert {x for x,c in seen}==set(mapping)
assert len(groups)==9 and all(set(c)=={"-8",*map(str,range(1,17))} for c in groups.values()),[(x,sorted(c)) for x,c in groups.items()]
fields=("region_code","region_name","population","british_only","english_only","english_and_british_only","english_only_pct")
stats=[]
for key,val in sorted(groups.items()):
    total=sum(val.values())
    stats.append((*key,total,val["1"],val["2"],val["3"],f'{100*val["2"]/total:.4f}'))
assert sum(x[2] for x in stats)==56_490_041
with (HERE/"A-13-english-regions.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f,lineterminator="\n");w.writerow(fields);w.writerows(stats)
