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

s=t(40,54,"Как перепроверить сообщение",32)+t(40,88,"Четыре действия SIFT и отдельная запись результата",21,"#abbad1")
blocks=(("Тезис","Что сказано?","#f3ab7c"),("Источник","Кто сообщил?","#e3d592"),("Сверка","Кто проверил?","#95cde4"),("Оригинал","Что в таблице?","#c2b9eb"),("Результат","Что установили?","#a9d8b8"))
for i,(head,sub,color) in enumerate(blocks):
    x=33+i*158
    s+=rect(x,132,142,113,"#26364b")+t(x+11,176,head,20,color)+t(x+11,214,sub,16)
    if i<4:
        s+=line(x+144,190,x+156,190)+line(x+151,184,x+156,190)+line(x+151,196,x+156,190)
s+=t(40,292,"Воспроизводимый результат: тезис, прямая опора, предел.",21,"#abbad1")
put("R-19.svg",327,"Тезис, источник, сверка, оригинал и результат",s)

with root.joinpath("R-19-japan-population-2024.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["component"],int(r["thousand_people"])) for r in csv.DictReader(f)]
assert rows==[("natural_change",-890),("international_migration_balance",340),("total_change",-550)]
assert rows[0][1]+rows[1][1]==rows[2][1]
s=t(40,55,"Почему население уменьшилось на 550 тыс.",31)+t(40,88,"Япония, октябрь 2023 — сентябрь 2024; тыс. человек",22,"#abbad1")
x0=571
scale=.43
for v in (-900,-600,-300,0,300):
    x=x0+scale*v
    label=str(v).replace("-","−")
    s+=line(x,128,x,347,"#8392a7" if v==0 else "#40516d",2 if v==0 else 1)+t(x,374,label,18,"#c0cce1",'text-anchor="middle"')
for i,(_,value) in enumerate(rows):
    y=137+i*73
    start=min(x0,x0+value*scale)
    w=abs(value)*scale
    color=("#e1c582","#95cde4","#c2b9eb")[i]
    s+=t(40,y+18,("Рождения минус смерти","Прибытия минус выбытия","Общее изменение")[i],18)
    s+=rect(start,y+26,w,23,color,6)
    label=f"{value:+d}".replace("-","−")
    s+=t(start+w/2,y+44,label,17,"#172234",'text-anchor="middle"')
s+=t(40,414,"Баланс: −890 + 340 = −550. Положительное сальдо смягчило убыль.",19,"#abbad1")
s+=t(40,448,"Статистическое бюро Японии, таблица 2, выпуск на 1 октября 2024.",18,"#abbad1")
put("R-19-fig5-japan-population.svg",475,"Две компоненты годового изменения численности населения Японии",s)
