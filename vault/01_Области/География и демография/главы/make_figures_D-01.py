"""Render D-01 with official 2020 Census values and projected state geometry."""
from pathlib import Path
from html import escape
from math import sqrt
import csv
import json

ROOT=Path(__file__).parent
GEO=json.loads((ROOT/"D-01-boundaries-2020-5070.json").read_text(encoding="utf-8"))
assert GEO["projection"]=="EPSG:5070" and GEO["vintage"]==2020
with (ROOT/"D-01-population-2020.csv").open(encoding="utf-8",newline="") as stream:
    typed=[(r["fips"],r["state"],int(r["population_2020"]),float(r["density_per_land_sqmi_2020"])) for r in csv.DictReader(stream)]
rings=GEO["rings_by_fips"]
assert len(typed)==len(rings)==48 and {f for f,*_ in typed}==set(rings)
raw=[p for polygons in rings.values() for ring in polygons for p in ring]
west=min(p[0] for p in raw)
east=max(p[0] for p in raw)
south=min(p[1] for p in raw)
north=max(p[1] for p in raw)
scale=min(630/(east-west),302/(north-south))
X=45+(630-(east-west)*scale)/2
Y=18+(302-(north-south)*scale)/2
def xy(p):
    return (X+(p[0]-west)*scale,Y+(north-p[1])*scale)
def path(polygons):
    return " ".join("M"+"L".join(f"{x:.1f} {y:.1f}" for x,y in map(xy,ring))+"Z" for ring in polygons if len(ring)>3)
paths={key:path(value) for key,value in rings.items()}

def area_center(ring):
    closed=list(zip(ring,ring[1:]+ring[:1]))
    a=sum(x*v-u*y for (x,y),(u,v) in closed)
    if a==0:
        return 0,ring[0]
    cx=sum((x+u)*(x*v-u*y) for (x,y),(u,v) in closed)/(3*a)
    cy=sum((y+v)*(x*v-u*y) for (x,y),(u,v) in closed)/(3*a)
    return abs(a), (cx,cy)

center={f:xy(max((area_center(r) for r in value if len(r)>3),key=lambda t:t[0])[1]) for f,value in rings.items()}
legend=("Меньше 25","25–<100","100–<250","250–<500","500 и выше")
colors=("#d7eef1","#acd4de","#71acbf","#367d98","#164b67")
thresholds=(25,100,250,500)
def color(v):
    return colors[sum(v>=a for a in thresholds)]
def radius(n):
    return 32*sqrt(n/40000000)
def label(x,y,value,css="small",anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{css}">{escape(value)}</text>'

def svg(name,title,description,height,body):
    content=f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>
<style>text{{font-family:system-ui,'Segoe UI',sans-serif;fill:#1b303a}} .tag{{font-size:18px;font-weight:700;letter-spacing:1.2px;fill:#246b68}} .title{{font-size:37px;font-weight:760}} .section{{font-size:26px;font-weight:730}} .small{{font-size:17px}} .legend{{font-size:15px}}</style>
<rect width="720" height="{height}" rx="28" fill="#f3f5ef"/>
{body}
</svg>
"""
    (ROOT/name).write_text(content,encoding="utf-8")

body=label(37,44,"США · ПЕРЕПИСЬ 2020","tag")+label(37,88,"Одни штаты, два показателя","title")
body+=label(37,129,"1. Численность жителей","section")+label(37,156,"Площадь круга пропорциональна численности.")
body+='<g transform="translate(0 157)" fill-rule="evenodd">'
for f,n,p,d in typed:
    body+=f'<path d="{paths[f]}" fill="#dde7e6" stroke="#f3f5ef" stroke-width="1"><title>{escape(n)}</title></path>'
for f,n,p,d in sorted(typed,key=lambda r:-r[2]):
    x,y=center[f]
    body+=f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius(p):.2f}" fill="#b35438" fill-opacity=".72" stroke="#713624" stroke-width=".75"><title>{escape(n)}: {p:,}</title></circle>'
body+='</g>'
for x0,n,txt in ((100,1_000_000,"1 млн"),(244,10_000_000,"10 млн"),(389,40_000_000,"40 млн")):
    rad=radius(n)
    body+=f'<circle cx="{x0}" cy="499" r="{rad:.2f}" fill="#b35438" fill-opacity=".72" stroke="#713624" stroke-width=".75"/>'+label(x0+rad+10,505,txt,"legend")
body+=label(37,559,"2. Средняя плотность","section")+label(37,586,"Жители на квадратную милю суши; цвет — интервал.")
body+='<g transform="translate(0 588)" fill-rule="evenodd">'
for f,n,p,d in typed:
    body+=f'<path d="{paths[f]}" fill="{color(d)}" stroke="#f3f5ef" stroke-width="1"><title>{escape(n)}: {d:.1f}</title></path>'
body+='</g>'
for i,(c,l) in enumerate(zip(colors,legend)):
    x0=38+138*i
    body+=f'<rect x="{x0}" y="923" width="25" height="17" rx="3" fill="{c}" stroke="#345162" stroke-width=".6"/>'+label(x0+30,938,l,"legend")
body+=label(37,983,"48 смежных штатов. Равновеликая проекция Альберса (EPSG:5070).")
body+=label(37,1012,"Границы и численность: U.S. Census Bureau; геометрия обобщена.")
svg("D-01-fig3-census-maps.svg","Численность и плотность 48 смежных штатов","Два изображения одной географии: круги площади по населению и интервальная заливка плотности на квадратную милю суши. Калифорния имеет больше жителей; средняя плотность выше в Нью-Джерси.",1050,body)
