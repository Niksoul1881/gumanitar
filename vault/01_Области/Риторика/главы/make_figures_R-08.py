from pathlib import Path
from html import escape
import csv

root = Path(__file__).resolve().parent
def put(name, height, title, inside):
    img = f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img"><title>{title}</title><rect width="840" height="{height}" rx="18" fill="#162233"/><g font-family="system-ui, sans-serif">{inside}</g></svg>'
    root.joinpath(name).write_text(img+"\n", encoding="utf-8")

def t(x,y,label,size=23,color="#ecf1f8",extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{escape(label)}</text>'

def rect(x,y,w,h,fill,rx=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'

def line(a,b,c,d, color="#aebfd8", width=2):
    return f'<path d="M {a} {b} L {c} {d}" fill="none" stroke="{color}" stroke-width="{width}"/>'

s = t(45,55,"Три прохода редактуры",33)+t(45,88,"В каждом свой вопрос к тому же черновику",22,"#abbad1")
for i,(title,question,accent) in enumerate((
    ("1. Смысл","Есть опора?","#f3ab7c"),
    ("2. Порядок","Где вывод?","#e3d592"),
    ("3. Вычитка","Что увидят?","#a8d7e8"),
)):
    x = 45 + i*260
    s += rect(x,145,230,110,"#25364a") + t(x+20,190,title,26,accent) + t(x+20,226,question,24)
    if i != 2:
        s += line(x+233,200,x+255,200)+line(x+248,192,x+255,200)+line(x+248,208,x+255,200)
s += '<path d="M 680 255 V 302 H 155 V 265" fill="none" stroke="#f3ab7c" stroke-width="2" stroke-dasharray="7 5"/>'
s += line(146,274,155,264,"#f3ab7c")+line(155,264,164,274,"#f3ab7c")
s += t(420,347,"Меняешь утверждение? Вернись к смыслу.",23,"#f3ab7c",'text-anchor="middle"')
put("R-08.svg",381,"Три прохода и обратная связь при изменении смысла",s)

with root.joinpath("R-08-training-orders.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["week"],int(r["orders"]),int(r["refusals"])) for r in csv.DictReader(f)]
assert rows == [("before",1000,90),("after",1500,105)]
s = t(44,55,"Доля ниже, отказов больше",33)+t(44,88,"Один учебный город, две недели без контроля",22,"#abbad1")
x0=223
scale=50
for value in range(0,11,2):
    x=x0+scale*value
    s+=line(x,128,x,291,"#40516d",1)+t(x,319,f"{value} %",20,"#c0cce1",'text-anchor="middle"')
for i,(_,n,k) in enumerate(rows):
    y=153+78*i
    share=100*k/n
    color=("#e1c582","#95cde4")[i]
    s+=t(44,y+30,("До","После")[i],27)
    s+=rect(x0,y,share*scale,45,color,5)
    s+=t(x0+share*scale+11,y+30,f"{share:g} %",22,color)
    s+=t(44,y+56,f"{k} из {n:,}".replace(","," "),20,"#aebfd8")
s+=t(44,368,"Доля среди оформленных заказов, не эффект порога",22,"#abbad1")
put("R-08-fig5-order-shares.svg",405,"Доля отказов до и после смены порога в учебном примере",s)
