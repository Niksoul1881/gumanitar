"""Generate E-27 Lorenz curves and World Bank household Gini series."""
import csv
from html import escape
from pathlib import Path

root=Path(__file__).resolve().parent
dark="#17233a"
blue="#245abb"
amber="#a55523"
muted="#44546d"
def text(x,y,value,size=19,anchor="start",fill=dark):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" font-family="system-ui,sans-serif" font-size="{size}">{escape(value)}</text>'
def rect(x,y,w,h,fill,rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'
def line(x,y,x1,y1,color="#c4cde0",width=1):
    return f'<line x1="{x}" y1="{y}" x2="{x1}" y2="{y1}" stroke="{color}" stroke-width="{width}"/>'
def dots(x,y,r,color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'
def write(name,title,content,h=460):
    body=f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{h}" viewBox="0 0 760 {h}" role="img" aria-labelledby="figure-title"><title id="figure-title">{escape(title)}</title>{rect(0,0,760,h,"#f8fafc",16)}{content}</svg>\n'
    (root/name).write_bytes(body.encode())

s=text(30,40,"Одно среднее, две формы распределения",27)
s+=text(30,68,"Доля людей и накопленная доля дохода, %",17,fill=muted)
x=lambda pct:108+pct*5.25
y=lambda pct:363-pct*2.35
for t in range(0,101,20):
    s+=line(x(0),y(t),x(100),y(t))
    s+=text(95,y(t)+5,str(t),16,"end",muted)
    s+=text(x(t),387,str(t),16,"middle",muted)
s+=line(x(0),y(0),x(100),y(100),"#7890b4",2)
for label,values,shade,dash,lx in (
 ("Группа A",[10,20,30,40,50],blue,"",100),
 ("Группа Б",[10,15,15,20,90],amber,' stroke-dasharray="6 4"',310),
):
    total=sum(values)
    shares=[0]+[sum(values[:i])*100/total for i in range(1,6)]
    points=" ".join(f"{x(i*20):.2f},{y(value):.2f}" for i,value in enumerate(shares))
    s+=f'<polyline points="{points}" fill="none" stroke="{shade}" stroke-width="3"{dash}/>'
    s+=line(lx,95,lx+25,95,shade,3)+text(lx+34,101,label,17)
s+=line(515,95,540,95,"#7890b4",2)+text(549,101,"Равенство",17)
s+=text(30,425,"У обоих рядов средний доход 30. Кривые различаются.",16,fill=muted)
write("E-27.svg","Кривые Лоренца для двух учебных распределений с одинаковым средним",s,454)

with (root/"E-27-gini-wdi.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["iso3"],int(d["year"]),float(d["gini_0_100"])) for d in csv.DictReader(file)]
series={key:{year:value for code,year,value in rows if code==key} for key in ("USA","FRA")}
assert all(list(d)==list(range(2000,2024)) for d in series.values())
assert [series[key][year] for key in ("USA","FRA") for year in (2000,2023)]==[40.1,41.8,32.6,31.8]
s=text(30,40,"Индекс Джини: США и Франция",28)
s+=text(30,68,"Пункты индекса. Шкала индекса 0–100; ось здесь до 50.",17,fill=muted)
s+=line(110,96,135,96,blue,4)+text(145,102,"США",17)
s+='<path d="M365 96h25" stroke="#a55523" stroke-width="4" stroke-dasharray="6 4"/>'
s+=text(400,102,"Франция",17)
x=lambda year:109+(year-2000)*24.1
y=lambda v:363-v*4.6
for tick in range(0,51,10):
    s+=line(x(2000),y(tick),x(2023),y(tick))+text(97,y(tick)+6,str(tick),16,"end",muted)
for year in (2000,2005,2010,2015,2020,2023):
    s+=text(x(year),391,str(year),16,"middle",muted)
for key,shade,dash in (("USA",blue,""),("FRA",amber,' stroke-dasharray="6 4"')):
    points=" ".join(f"{x(year):.1f},{y(v):.1f}" for year,v in series[key].items())
    s+=f'<polyline points="{points}" fill="none" stroke="{shade}" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"{dash}/>'
    v=series[key][2023]
    s+=dots(x(2023),y(v),4.5,shade)+text(x(2023)+11,y(v)+5,f"{v:.1f}".replace(".",","),18,fill=shade)
s+=text(30,427,"Всемирный банк, Poverty and Inequality Platform, SI.POV.GINI.",16,fill=muted)
write("E-27-fig5-gini.svg","Индекс Джини во Франции и США, 2000–2023 годы",s,455)
