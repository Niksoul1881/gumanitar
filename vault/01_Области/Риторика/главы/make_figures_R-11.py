from pathlib import Path
from html import escape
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

s=t(40,55,"Что переносим из образа?",32)+t(40,88,"Воронка покупок — полезный, но не полный чертёж",22,"#abbad1")
boxes=[
    (40,"1. Образ","Воронка","#f3ab7c"),
    (302,"2. Отношение","Сужение потока","#e3d592"),
    (564,"3. Граница","Возврат возможен","#95cde4"),
]
for x,head,sub,color in boxes:
    s+=rect(x,128,231,123,"#26364b")+t(x+18,172,head,25,color)+t(x+18,212,sub,21)
for x in (275,537):
    s+=line(x,190,x+22,190)+line(x+15,183,x+22,190)+line(x+15,197,x+22,190)
s+=t(40,303,"Проверка: сравни корзины в одинаковых окнах времени.",22,"#abbad1")
put("R-11.svg",337,"Образ, отношение, граница, буквальная проверка",s)

with root.joinpath("R-11-training-payment-windows.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["cohort"],int(r["created_carts"]),int(r["paid_by_24h"]),int(r["paid_by_7days"])) for r in csv.DictReader(f)]
assert rows==[("A",500,200,260),("B",500,160,260)]
s=t(40,55,"Ранняя доля снизилась, недельная — нет",30)+t(40,88,"Оплаты, накопленные к границе окна; 500 корзин в каждой группе",20,"#abbad1")
x0=215
scale=8.5
for value in range(0,61,10):
    x=x0+scale*value
    s+=line(x,117,x,339,"#40516d",1)+t(x,365,f"{value} %",18,"#c0cce1",'text-anchor="middle"')
for i,name in enumerate(("24 часа","7 суток")):
    y=128+i*112
    s+=t(40,y+41,name,23)
    for j,row in enumerate(rows):
        value=100*row[2+i]/row[1]
        w=value*scale
        color=("#e1c582","#95cde4")[j]
        s+=rect(x0,y+42*j,w,30,color,6)+t(x0+w+9,y+42*j+22,f"{value:g} %",19,color)
s+=rect(40,398,21,17,"#e1c582",3)+t(69,413,"Когорта А",19)+rect(208,398,21,17,"#95cde4",3)+t(237,413,"Когорта Б",19)+t(422,413,"Данные учебные",19,"#abbad1")
put("R-11-fig4-payment-windows.svg",444,"Четыре доли оплат для двух учебных когорт и двух окон",s)
