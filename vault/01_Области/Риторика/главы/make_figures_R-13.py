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

s=t(40,54,"Как удержать предмет спора",32)+t(40,90,"Итог должен быть понятен тому, кто слушал со стороны",21,"#abbad1")
blocks=(("Рамка","О чём решаем?","#f3ab7c"),("Возражение","Что мешает?","#e3d592"),("Критерий","Что изменит итог?","#95cde4"),("Итог","Что принято?","#c2b9eb"))
for i,(head,sub,color) in enumerate(blocks):
    x=39+i*195
    s+=rect(x,135,174,113,"#26364b")+t(x+12,176,head,22,color)+t(x+12,217,sub,17)
    if i<3:
        s+=line(x+176,191,x+192,191)+line(x+186,184,x+192,191)+line(x+186,198,x+192,191)
s+=t(40,300,"Согласие необязательно. Точная запись результата обязательна для разбора.",19,"#abbad1")
put("R-13.svg",338,"Рамка, возражение, критерий и итог публичного спора",s)

with root.joinpath("R-13-matias-moderation.csv").open(newline="",encoding="utf-8") as f:
    rows={r["measure"]:Decimal(r["value_pct_or_pp"]) for r in csv.DictReader(f)}
assert rows=={"control_probability_pct":Decimal("52.5"),"estimated_increase_pp":Decimal("8.4")}
control=rows["control_probability_pct"]
diff=rows["estimated_increase_pp"]
s=t(40,56,"Сохранение комментария новичка",32)+t(40,90,"r/science, рандомизированное объявление правил по обсуждениям",21,"#abbad1")
x0=235
scale=7.1
for v in (0,10,20,30,40,50,60,70):
    x=x0+scale*v
    s+=line(x,125,x,295,"#40516d",1)+t(x,322,f"{v} %",18,"#c0cce1",'text-anchor="middle"')
for i,value in enumerate((control,control+diff)):
    y=153+78*i
    w=float(value)*scale
    color=("#e1c582","#95cde4")[i]
    s+=t(40,y+28,("Без объявления","С объявлением")[i],21)
    s+=rect(x0,y,w,42,color,6)+t(x0+w+9,y+29,str(value).replace(".",",")+" %",22,color)
s+=t(40,368,"Разница: +8,4 процентного пункта. Вторая оценка расчётная.",20,"#abbad1")
s+=t(40,399,"Источник: Матиас, 2019, раздел Results.",19,"#abbad1")
put("R-13-fig5-moderation-estimates.svg",429,"Оценка сохранения комментария новичка: база и опубликованный эффект объявления правил",s)
