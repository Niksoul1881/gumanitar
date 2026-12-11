"""Rebuild E-11 charts from the worked example and a fixed BEA vintage."""
from pathlib import Path
from html import escape
import csv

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
def write(name,title,content,h=460):
    body=f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{h}" viewBox="0 0 760 {h}" role="img" aria-labelledby="figure-title"><title id="figure-title">{escape(title)}</title>{rect(0,0,760,h,"#f8fafc",16)}{content}</svg>\n'
    (root/name).write_bytes(body.encode())

s=text(30,39,"Больше рублей не значит больше хлеба",28)+text(30,66,"Учебный выпуск за год, рублей при указанных ценах",17,fill=muted)
y=lambda v: 332-v*.18
for tick in (0,400,800,1200):
    s+=line(94,y(tick),686,y(tick))+text(82,y(tick)+6,str(tick),17,"end",muted)
for i,(q,p) in enumerate(((100,10),(100,12))):
    x=165+i*275
    for j,(value,fill) in enumerate(((q*p,amber),(q*10,blue))):
        x0=x+80*j
        s+=rect(x0,y(value),62,332-y(value),fill,4)+text(x0+31,y(value)-9,str(value),18,"middle")
    s+=text(x+71,360,f"Год {i+1} · {q} буханок",18,"middle",muted)
s+=rect(120,397,22,17,amber,3)+text(153,413,"Текущие цены",18)+rect(390,397,22,17,blue,3)+text(424,413,"Цены первого года",18)
write("E-11.svg","Текущая стоимость растёт с 1000 до 1200, сопоставимый объём не меняется",s,440)

with (root/"E-11-bea-annual-2022-02-24.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["year"],float(d["real_pct"]),float(d["nominal_pct"])) for d in csv.DictReader(file)]
assert rows==[("2020",-3.4,-2.2),("2021",5.7,10.1)]
assert round(((1.101/1.057)-1)*100,1)==4.2
assert round((1.07**.25-1)*100,1)==1.7
s=text(30,39,"США. Два темпа ВВП из одного выпуска",28)+text(30,67,"Годовой уровень к уровню предыдущего года, %",17,fill=muted)
y=lambda v: 292-v*17
for tick in (-4,0,4,8,12):
    s+=line(91,y(tick),696,y(tick),dark if not tick else "#c4cde0",2 if not tick else 1)
    s+=text(78,y(tick)+6,str(tick).replace("-","−"),17,"end",muted)
for i,(year,real,nominal) in enumerate(rows):
    x=178+i*270
    for j,(val,color) in enumerate(((real,blue),(nominal,amber))):
        x0=x+80*j
        s+=rect(x0,min(y(val),y(0)),64,abs(y(val)-y(0)),color,4)
        value=f"{val:+.1f}".replace(".",",").replace("-","−")
        s+=text(x0+32,y(val)+(22 if val<0 else -8),value,18,"middle")
    s+=text(x+72,388,year,18,"middle")
s+=rect(90,406,20,16,blue,3)+text(123,421,"Реальный",17)+rect(333,406,20,16,amber,3)+text(366,421,"В текущих ценах",17)
s+=text(90,452,"Источник: BEA, выпуск от 24.02.2022, не последние пересчёты.",16,fill=muted)
write("E-11-fig4-bea-gdp-rates.svg","Изменения ВВП в США в 2020 и 2021 в выпуске BEA от 24 февраля 2022",s,470)

s=text(30,43,"Один выпуск, три базы сравнения",28)
for i,(period,denom,amount) in enumerate((
    ("Годовой уровень 2021","к годовому уровню 2020","+5,7%"),
    ("IV квартал 2021","к III кварталу, без пересчёта","≈ +1,7%"),
    ("IV квартал 2021","к III кварталу, в годовом пересчёте","+7,0%")
)):
    y=77+i*91
    s+=rect(30,y,700,76,"#e8eef9",11)+text(55,y+29,period,20)+text(55,y+56,denom,17,fill=muted)+text(704,y+45,amount,24,"end",blue)
s+=text(30,385,"Все три значения относятся к реальному выпуску.",17,fill=muted)
write("E-11-fig5-comparison-bases.svg","Сравнение трёх подписей к темпам роста реального ВВП",s,409)
