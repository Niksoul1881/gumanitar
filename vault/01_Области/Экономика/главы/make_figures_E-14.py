"""Generate E-14 charts from worked examples and archived BLS growth accounting."""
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

from math import sqrt

s=text(30,40,"Больше капитала и лучше технология",28)
s+=text(30,68,"Учебный выпуск на работника, условные единицы",17,fill=muted)
x=lambda k: 92+k*32.5
y=lambda v: 329-v*43
for k in (0,4,8,12,16):
    s+=line(x(k),329,x(k),334,dark)+text(x(k),354,str(k),16,"middle",muted)
for v in (0,1,2,3,4,5):
    s+=line(92,y(v),650,y(v))+text(79,y(v)+6,str(v),16,"end",muted)
for a,col in ((1.0,blue),(1.25,amber)):
    pts=[(x(k/10),y(a*sqrt(k/10))) for k in range(161)]
    s+='<polyline points="'+" ".join(f"{u:.1f},{v:.1f}" for u,v in pts)+f'" fill="none" stroke="{col}" stroke-width="4"/>'
    for k in (1,4,9,16):
        s+=dots(x(k),y(a*sqrt(k)),5,col)
s+=rect(96,382,22,17,blue,3)+text(130,396,"Исходный процесс",17)
s+=rect(375,382,22,17,amber,3)+text(409,396,"Тот же капитал, выпуск × 1,25",17)
s+=text(30,434,"Горизонтальная ось: капитал на работника.",17,fill=muted)
write("E-14.svg","Убывающая прибавка от капитала и сдвиг выпуска при улучшении технологии",s,453)

s=text(30,40,"Создание идеи и три внедрения",28)
s+=text(30,68,"Учебные затраты и выгоды за один период",17,fill=muted)
s+=rect(221,91,318,82,"#e8eef9",11)+text(380,123,"Разработка маршрута",22,"middle")+text(380,151,"100 один раз",19,"middle",muted)
s+=line(380,173,380,202,blue,2)+line(139,202,621,202,blue,2)
for i,x0 in enumerate((30,271,512)):
    z=x0+109
    s+=line(z,202,z,230,blue,2)+rect(x0,230,218,101,"#fae9db",10)
    s+=text(z,259,f"Склад {i+1}",20,"middle")+text(z,287,"Установка 10",17,"middle")+text(z,313,"Выгода 45",17,"middle",amber)
s+=text(380,367,"135 выгоды − 130 затрат = 5",25,"middle",blue)
s+=text(30,409,"Каждый может применить идею, но каждое внедрение требует ресурсов.",17,fill=muted)
write("E-14-fig3-idea-deployment.svg","Общая разработка за 100, отдельные внедрения по 10 и выгоды по 45",s,433)

with (root/"E-14-bls-table-b-2025-03-21.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["year"],*(float(d[k]) for k in ("output_per_hour_growth_pct","capital_intensity_pp","labor_composition_pp","tfp_pp"))) for d in csv.DictReader(file)]
assert rows==[("2023",2.0,.7,0.0,1.4),("2024",2.7,1.1,.3,1.3)]
assert round(sum(rows[0][2:]),1)==2.1 and round(sum(rows[1][2:]),1)==2.7
assert round(1.08/1.05*100-100,2)==2.86
s=text(30,42,"США. Из чего складывался рост на час",28)
s+=text(30,69,"Частный несельскохозяйственный сектор, вклады в п. п.",17,fill=muted)
y=lambda v:302-v*130
for tick in (0,.5,1.0,1.5):
    s+=line(84,y(tick),686,y(tick))+text(74,y(tick)+6,f"{tick:g}".replace(".",","),16,"end",muted)
for j,name in enumerate(("Капитал на час","Состав труда","TFP")):
    x0=122+j*198
    for i,(_,_,*vals) in enumerate(rows):
        value=vals[j]
        shade=(blue,amber)[i]
        x1=x0+i*64
        s+=rect(x1,y(value),49,302-y(value),shade,3)
        s+=text(x1+25,y(value)-9,f"{value:.1f}".replace(".",","),17,"middle",shade)
    s+=text(x0+57,331,name,17,"middle",muted)
s+=rect(112,355,20,17,blue,3)+text(143,370,"2023: рост на час 2,0%",17)
s+=rect(396,355,20,17,amber,3)+text(427,370,"2024: рост на час 2,7%",17)
s+=text(30,407,"Компоненты округлены отдельно. Источник: BLS, 21.03.2025, таблица B.",16,fill=muted)
write("E-14-fig5-bls-growth-accounting.svg","Вклады капиталоинтенсивности, состава труда и TFP в 2023 и 2024",s,428)
