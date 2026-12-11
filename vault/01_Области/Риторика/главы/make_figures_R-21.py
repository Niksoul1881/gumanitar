from pathlib import Path
from html import escape
import csv

root = Path(__file__).resolve().parent
def label(x, y, msg, size=22, fill="#ecf1f8", anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{fill}">{escape(msg)}</text>'

def rect(x,y,w,h,fill,rx=9):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'

def line(x,y,end_x,end_y,col="#687d98"):
    return f'<path d="M {x} {y} L {end_x} {end_y}" fill="none" stroke="{col}" stroke-width="2"/>'

def svg(filename, height, title, description, body):
    frame=rect(0,0,840,height,"#162233",18)
    image=f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img" aria-labelledby="tit desc"><title id="tit">{escape(title)}</title><desc id="desc">{escape(description)}</desc>{frame}<g font-family="system-ui, sans-serif">{body}</g></svg>'
    root.joinpath(filename).write_bytes((image+"\n").encode())

s=label(37,51,"Как записка ведёт к решению",32)
s+=label(38,88,"Первый экран даёт выбор. Дальше — возможность его проверить.",20,"#c0cce1")
panels=[("Вопрос","Кто решает?","#f0c48b"),("Выбор","Что делаем?","#a9d8e5"),("Опора","Что видели?","#c2b9eb"),("Варианты","С чем сравнили?","#a9d8b8"),("Условие","Что нас остановит?","#eadca7")]
for i,(title,sub,col) in enumerate(panels):
    x=33+157*i
    s+=rect(x,116,146,109,"#29405a")+label(x+11,159,title,21,col)+label(x+11,197,sub,14)
    if i<4:
        s+=line(x+146,171,x+156,171)
s+=label(36,264,"Исполнитель, срок и признак пересмотра — в самом конце.",20,"#c0cce1")
svg("R-21.svg",296,"Пять вопросов аналитической записки","От адресата и решения до вариантов и условия пересмотра.",s)

with root.joinpath("R-21-training-returns.csv").open(newline="",encoding="utf-8") as f:
    rows=list(csv.DictReader(f))
assert all(r["window_days"]=="30" and r["synthetic"]=="true" for r in rows)
values=[100*int(r["orders_returned"])/int(r["delivered_orders"]) for r in rows]
assert values==[8,12] and values[1]-values[0]==4
s=label(40,52,"Две группы, одно 30-дневное окно",32)+label(40,87,"Учебные данные. Доля заказов с возвратом среди доставленных.",20,"#c0cce1")
x0,step=240,36
for n in (0,4,8,12,16):
    x=x0+n*step
    s+=line(x,128,x,292,"#8198b6" if n==0 else "#42536c")+label(x,323,str(n)+"%",18,"#c0cce1","middle")
for i,(r,v) in enumerate(zip(rows,values)):
    y=153+i*78
    fill=("#f0c48b","#a9d8e5")[i]
    s+=label(40,y+26,("Ранняя","Поздняя")[i]+" группа",22)
    s+=rect(x0,y,v*step,35,fill,5)+label(x0+v*step-14,y+25,f"{int(v)}% · {r['orders_returned']} из {r['delivered_orders']}",19,"#162233","end")
s+=label(40,369,"Разница: +4 процентных пункта. Это не эффект теста.",20,"#c0cce1")
svg("R-21-fig5-training-returns.svg",402,"Доля возвратов в двух учебных группах","В ранней группе 32 из 400, в поздней 60 из 500. Доли 8 и 12 процентов.",s)
