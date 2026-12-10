from pathlib import Path
from html import escape
from decimal import Decimal
import csv

root=Path(__file__).resolve().parent

def t(x,y,label,size=23,color="#ecf1f8",extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{escape(label)}</text>'

def rect(x,y,w,h,fill,rx=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'

def line(a,b,c,d, color="#aebfd8", width=2):
    return f'<path d="M {a} {b} L {c} {d}" fill="none" stroke="{color}" stroke-width="{width}"/>'

def put(name,height,title,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img"><title>{title}</title>{rect(0,0,840,height,"#162233",18)}<g font-family="system-ui, sans-serif">{body}</g></svg>'
    root.joinpath(name).write_text(svg+"\n",encoding="utf-8")

s=t(40,54,"На какой тезис отвечает реплика?",32)+t(40,88,"Отделяем точность пересказа от состоятельности довода",21,"#abbad1")
blocks=(("Исходный тезис","Предмет и границы","#f3ab7c"),("Фактический ответ","Что он доказывает?","#e3d592"),("Связка","Зачем это к тезису?","#95cde4"))
for i,(head,sub,color) in enumerate(blocks):
    x=39+i*264
    s+=rect(x,132,232,113,"#26364b")+t(x+14,175,head,23,color)+t(x+14,215,sub,19)
    if i<2:
        s+=line(x+236,189,x+260,189)+line(x+254,181,x+260,189)+line(x+254,197,x+260,189)
s+=t(40,292,"Отсутствие связи исправляют уточнением, а не новым обвинением.",21,"#abbad1")
put("R-15.svg",327,"Исходный тезис, фактический ответ и недостающее звено",s)

with root.joinpath("R-15-training-search.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["variant"],*(int(r[k]) for k in ("requests","without_useful_result","technical_errors"))) for r in csv.DictReader(f)]
assert rows==[("old",400,34,4),("new",400,22,12)]
s=t(40,55,"У результата поиска две стороны",32)+t(40,90,"Одна категория, учебные данные, по 400 запросов на вариант",20,"#abbad1")
x0=272
scale=49
for v in range(0,11,2):
    x=x0+scale*v
    s+=line(x,128,x,343,"#40516d",1)+t(x,369,f"{v} %",18,"#c0cce1",'text-anchor="middle"')
for i,name in enumerate(("Без полезного","Техническая ошибка")):
    y=145+i*104
    s+=t(40,y+31,name,21)
    if i==0:
        s+=t(40,y+55,"результата",21)
    for j,row in enumerate(rows):
        value=Decimal(row[2+i])*100/row[1]
        w=float(value)*scale
        color=("#e1c582","#95cde4")[j]
        s+=rect(x0,y+42*j,w,29,color,6)+t(x0+w+9,y+42*j+22,f"{value:g}".replace(".",",")+" %",19,color)
s+=rect(40,408,21,17,"#e1c582",3)+t(69,423,"Старая выдача",19)+rect(267,408,21,17,"#95cde4",3)+t(296,423,"Новая выдача",19)
s+=t(40,460,"Исходы могут пересекаться. Их доли нельзя складывать.",19,"#abbad1")
put("R-15-fig5-search-outcomes.svg",486,"Доля запросов без полезного результата и доля технических ошибок",s)
