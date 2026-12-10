"""Build the canton map from the official January 2024 Swiss shapefile ZIP.

Run: python make_figures_P-04.py /path/to/swissboundaries3d_2024-01_2056_5728.shp.zip
Source: https://data.geo.admin.ch/ch.swisstopo.swissboundaries3d/swissboundaries3d_2024-01/swissboundaries3d_2024-01_2056_5728.shp.zip
Boundaries: © swisstopo, open geodata terms, simplified here for the teaching figure.
"""
from pathlib import Path
import hashlib
from struct import unpack_from
import sys
import zipfile

src=Path(sys.argv[1])
with src.open("rb") as f:
    assert hashlib.file_digest(f,"sha256").hexdigest()=="6af048bd2b4ffe126fb228e25847ac31ca0a2df5aa3e4fbbf36f84c8ecf27251"
with zipfile.ZipFile(src) as z:
    db=z.read(next(n for n in z.namelist() if n.endswith("KANTONSGEBIET.dbf")))
    sh=z.read(next(n for n in z.namelist() if n.endswith("KANTONSGEBIET.shp")))
count,first,record=unpack_from("<IHH",db,4)
fields={}
col=1
for off in range(32,first-1,32):
    name=db[off:off+11].split(b"\0",1)[0].decode("ascii")
    size=db[off+16]
    fields[name]=(col,size)
    col+=size
start,length=fields["KANTONSNUM"]
ids=[int(db[first+i*record+start:first+i*record+start+length]) for i in range(count)]
assert len(ids)==26 and set(ids)==set(range(1,27))
parts_by_id={}
offset=100
for cid in ids:
    _,words=unpack_from(">2i",sh,offset)
    base=offset+8
    typ,=unpack_from("<i",sh,base)
    assert typ in (5,15,25)
    np,nv=unpack_from("<2i",sh,base+36)
    starts=list(unpack_from("<"+"i"*np,sh,base+44))+[nv]
    points=[unpack_from("<2d",sh,base+44+4*np+16*i) for i in range(nv)]
    parts_by_id[cid]=[points[a:b] for a,b in zip(starts,starts[1:]) if b-a>=4]
    offset=base+2*words
assert offset==len(sh)

def simplify(ring,tol=160):
    end=len(ring)-1
    stack=[(0,end)]
    keep={0,end}
    lim=tol**2
    while stack:
        a,b=stack.pop()
        x,y=ring[a]; u,v=ring[b]
        dx=u-x; dy=v-y
        den=dx*dx+dy*dy
        peak=lim; pivot=None
        for i in range(a+1,b):
            px,py=ring[i]
            qx,qy=px-x,py-y
            frac=max(0,min(1,(qx*dx+qy*dy)/den)) if den else 0
            d=(qx-dx*frac)**2+(qy-dy*frac)**2
            if d>peak: peak,pivot=d,i
        if pivot is not None:
            keep.add(pivot)
            stack.extend([(a,pivot),(pivot,b)])
    return [ring[i] for i in sorted(keep)]

rings={i:[s for ring in parts_by_id[i] if len(s:=simplify(ring))>=4] for i in ids}
assert all(rings.values())
allpoints=[p for r in rings.values() for g in r for p in g]
lo,hi=min(x for x,y in allpoints),max(x for x,y in allpoints)
low,high=min(y for x,y in allpoints),max(y for x,y in allpoints)
scale=min(576/(hi-lo),338/(high-low))
def xy(x,y): return 36+(576-(hi-lo)*scale)/2+(x-lo)*scale,106+(338-(high-low)*scale)/2+(high-y)*scale
def path(g):
    return "M"+"L".join(f"{a:.1f},{b:.1f}" for a,b in (xy(x,y) for x,y in g[:-1]))+"Z"

focus={2:(1,2610000,1181000),10:(2,2578500,1175500),23:(3,2600000,1118000),18:(4,2770000,1174000)}
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="615" viewBox="0 0 650 615" role="img" aria-labelledby="title description">
<title id="title">Швейцария: официально многоязычные кантоны</title>
<desc id="description">Карта 26 кантонов; отметки 1 Берн, 2 Фрибур, 3 Вале, 4 Граубюнден. Это официальное регулирование на уровне кантона, не карта домашнего языка.</desc>
<rect width="650" height="615" rx="22" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Где кантоны официально многоязычны</text>
<text x="35" y="78" font-size="21" fill="#4a4155">Швейцария · административные границы</text>
<g fill-rule="evenodd" stroke="#faf7ed" stroke-width="1">''']
for cid in ids:
    shade="#cfb4b1" if cid in {2,10,23} else "#a5c9b9" if cid==18 else "#d7d2ca"
    svg.append(f'<path fill="{shade}" d="{"".join(path(g) for g in rings[cid])}"/>')
svg.append("</g>")
for _,(i,x,y) in focus.items():
    a,b=xy(x,y)
    svg.append(f'''<circle cx="{a:.1f}" cy="{b:.1f}" r="12" fill="#342540" stroke="#faf7ed" stroke-width="1.5"/>
<text x="{a:.1f}" y="{b+5:.1f}" fill="#fff" text-anchor="middle" font-size="16" font-weight="700">{i}</text>''')
svg.append('''<rect x="36" y="467" width="19" height="19" rx="3" fill="#cfb4b1"/>
<text x="66" y="483" font-size="21" fill="#231933">Два языка: 1 Берн · 2 Фрибур · 3 Вале</text>
<rect x="36" y="503" width="19" height="19" rx="3" fill="#a5c9b9"/>
<text x="66" y="519" font-size="21" fill="#231933">Три языка: 4 Граубюнден</text>
<text x="36" y="559" font-size="19" fill="#4a4155">Цвет показывает статус, а не речь всех жителей.</text>
<text x="36" y="587" font-size="18" fill="#4a4155">Границы: © swisstopo, январь 2024 · упрощены</text>
</g></svg>''')
Path(__file__).with_name("P-04-fig4-swiss-cantons.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
