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

s = t(42,56,"Одна речь — три проверки",33)+t(42,89,"Отдельные функции: они могут совпадать в одной фразе",22,"#abbad1")
for i,(title,one,two,accent) in enumerate((
    ("Этос","Почему доверяем","говорящему?","#f3ab7c"),
    ("Логос","Из чего следует","вывод?","#e3d592"),
    ("Патос","Чья ставка","стала видна?","#a8d7e8"),
)):
    x=42+i*260
    s+=rect(x,132,235,148,"#25364a")+t(x+19,174,title,32,accent)+t(x+19,219,one,24)+t(x+19,250,two,24)
s+=t(42,325,"Впечатление и достоверность проверяют отдельно.",22,"#abbad1")
put("R-09.svg",360,"Этос, логос и патос: три работы убедительной речи",s)

with root.joinpath("R-09-training-notifications.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["group"],int(r["orders"]),int(r["orders_with_repeat_requests"])) for r in csv.DictReader(f)]
assert rows==[("current",100,26),("notice",100,18)]
s=t(40,56,"Повторные обращения",33)+t(40,89,"Учебный пример, доля заказов, по которым обратились снова",22,"#abbad1")
x0=265
scale=15
for value in range(0,31,5):
    x=x0+scale*value
    s+=line(x,128,x,291,"#40516d",1)+t(x,319,f"{value} %",20,"#c0cce1",'text-anchor="middle"')
for i,(_,n,k) in enumerate(rows):
    y=153+78*i
    share=100*k/n
    color=("#e1c582","#95cde4")[i]
    s+=t(40,y+27,("Обычный режим","Новое сообщение")[i],23)
    s+=rect(x0,y,share*scale,45,color,5)+t(x0+share*scale+11,y+30,f"{share:g} %",22,color)
    s+=t(40,y+54,f"{k} из {n}",19,"#aebfd8")
s+=t(40,370,"Наблюдаемая разница: минус 8 процентных пунктов.",22,"#abbad1")
put("R-09-fig4-repeat-requests.svg",405,"Повторные обращения при двух режимах в учебном примере",s)
