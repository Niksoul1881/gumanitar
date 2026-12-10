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

s=t(40,54,"Как событие становится новостью",32)+t(40,88,"На каждом шаге может измениться версия сообщения",21,"#abbad1")
blocks=(("Сигнал","Что известно?","#f3ab7c"),("Отбор","Что берём?","#e3d592"),("Проверка","Чем сверить?","#95cde4"),("Рамка","Что выделить?","#c2b9eb"),("Показ","Что увидят?","#a9d8b8"))
for i,(head,sub,color) in enumerate(blocks):
    x=33+i*158
    s+=rect(x,132,142,113,"#26364b")+t(x+11,176,head,20,color)+t(x+11,214,sub,16)
    if i<4:
        s+=line(x+144,190,x+156,190)+line(x+151,184,x+156,190)+line(x+151,196,x+156,190)
s+=t(40,292,"Публикация может вернуться к проверке после нового сигнала.",21,"#abbad1")
put("R-18.svg",327,"Сигнал, отбор, проверка, рамка и показ новости",s)

with root.joinpath("R-18-training-news-visibility.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["outlet"],*(int(r[k]) for k in ("topic_items","total_items","top_topic_snapshots","total_snapshots"))) for r in csv.DictReader(f)]
assert rows==[("A",6,18,1,6),("B",2,18,2,6)]
s=t(40,55,"Две разные меры заметности",32)+t(40,90,"О библиотеке: учебный поток из двух редакций",21,"#abbad1")
groups=(("Публикации",1,2),("Первые места",3,4))
for j,(label,num,denom) in enumerate(groups):
    left=35+400*j
    s+=rect(left,116,369,285,"#202f43")
    s+=t(left+18,158,label,25)
    x0=left+90
    scale=5.1
    for v in (0,10,20,30,40):
        x=x0+scale*v
        s+=line(x,184,x,342,"#40516d",1)+t(x,371,f"{v} %",14,"#c0cce1",'text-anchor="middle"')
    for i,row in enumerate(rows):
        value=row[num]/row[denom]*100
        label=f"{row[num]}/{row[denom]}"
        w=value*scale
        color=("#e1c582","#95cde4")[i]
        y=207+i*70
        s+=t(left+15,y+25,("А","Б")[i],23)+rect(x0,y,w,35,color,4)+t(x0+w+8,y+24,label,18)
s+=t(40,444,"Слева — все материалы периода. Справа — вечерние снимки главной.",19,"#abbad1")
put("R-18-fig4-library-visibility.svg",471,"Доля материалов и доля первых мест о библиотеке в двух редакциях",s)
