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

s=t(40,54,"Три слоя одного заголовка",32)+t(40,88,"Каждый слой требует своего вида проверки",21,"#abbad1")
blocks=(("Факт","2 жалобы → 3","#f3ab7c"),("Чтение","Сервис ухудшился?","#e3d592"),("Намерение","Не знаем без опоры","#95cde4"))
for i,(head,sub,color) in enumerate(blocks):
    x=39+i*264
    s+=rect(x,132,232,113,"#26364b")+t(x+14,175,head,23,color)+t(x+14,215,sub,19)
    if i<2:
        s+=line(x+236,189,x+260,189)+line(x+254,181,x+260,189)+line(x+254,197,x+260,189)
s+=t(40,292,"Верни знаменатель: 2 из 100 и 3 из 150 — в обеих группах 2 %.",21,"#abbad1")
put("R-16.svg",327,"Буквальный факт, напрашивающийся вывод и намерение",s)

with root.joinpath("R-16-tversky-kahneman-framing.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["description"],*(int(r[k]) for k in ("n","certain_pct","risky_pct"))) for r in csv.DictReader(f)]
assert rows==[("saved_lives",152,72,28),("lost_lives",155,22,78)]
s=t(40,55,"Выбор определённого исхода",32)+t(40,90,"Одинаковые альтернативы в двух описаниях, разные группы",20,"#abbad1")
x0=283
scale=4.75
for v in range(0,101,20):
    x=x0+scale*v
    s+=line(x,128,x,333,"#40516d",1)+t(x,358,f"{v} %",18,"#c0cce1",'text-anchor="middle"')
for i,(_,n,value,risky) in enumerate(rows):
    assert value+risky==100
    y=153+i*91
    s+=t(40,y+26,("Через спасение","Через потери")[i],21)+t(40,y+51,f"{n} участников",18,"#abbad1")
    w=value*scale
    s+=rect(x0,y,w,42,("#e1c582","#95cde4")[i],6)+t(x0+w+9,y+29,f"{value} %",21)
s+=t(40,408,"Тверски и Канеман, 1981, задачи 1–2. Доли округлены.",20,"#abbad1")
put("R-16-fig5-framing-choice.svg",431,"Выбор определённого исхода по двум формулировкам задачи",s)
