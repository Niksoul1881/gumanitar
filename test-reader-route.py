from collections import defaultdict
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from chapter_catalogue import load_catalogue,_fields,_scalar
root=Path(__file__).resolve().parent
site=root/"site"
_,_,_,paths=load_catalogue(root/"vault")
data=json.loads((site/"catalogue.js").read_text(encoding="utf-8").removeprefix("window.CATALOGUE = ").strip().removesuffix(";"))
areas=defaultdict(list)
for row in data["records"]:areas[row["area"]].append(row)
checked=[]
overrides={}
for area in areas.values():
 for index,row in enumerate(area):
  id=row["id"]
  if id not in paths:continue
  meta,_=_fields(paths[id])
  raw=meta["следующий_урок"]
  value="" if raw==[] else _scalar(raw)
  expected=None if value in ("","null","~") else value
  default=area[index+1]["id"] if index+1<len(area) else None
  assert row.get("readerNext",default)==expected, (id,row,expected)
  if "readerNext" in row:
   assert row["readerNext"]!=default,id
   overrides[id]=row["readerNext"]
  checked.append(id)
assert set(checked)==set(paths)
assert overrides["O-07"]=="O-11"
assert overrides["O-08"]=="S-01"
assert overrides["O-15"]=="H-01"
assert len(overrides)==21
print(f"{len(checked)} authored next links verified, {len(overrides)} documented deviations from area order.")
