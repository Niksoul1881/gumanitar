from pathlib import Path
from html import escape
import csv

root=Path(__file__).resolve().parent

def t(x,y,label,size=23,color="#ecf1f8",extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{escape(label)}</text>'

def rect(x,y,w,h,fill,rx=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'

def line(a,b,c,d, color="#aebfd8", width=2,extra=""):
    return f'<path d="M {a} {b} L {c} {d}" fill="none" stroke="{color}" stroke-width="{width}" {extra}/>'

def put(name,height,title,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img"><title>{title}</title>{rect(0,0,840,height,"#162233",18)}<g font-family="system-ui, sans-serif">{body}</g></svg>'
    root.joinpath(name).write_text(svg+"\n",encoding="utf-8")

s=t(40,54,"От требований к проверяемому пакету",31)+t(40,90,"Сравниваем с тем, что реально сделаем без соглашения",22,"#abbad1")
blocks=(("Позиция","Что требуют?","#f3ab7c"),("Интерес","Что решают?","#e3d592"),("Пакет","Какие условия?","#95cde4"),("BATNA","А без сделки?","#c2b9eb"))
for i,(head,sub,color) in enumerate(blocks):
    x=39+i*195
    s+=rect(x,135,174,113,"#26364b")+t(x+12,176,head,23,color)+t(x+12,217,sub,18)
    if i<3:
        s+=line(x+176,191,x+192,191)+line(x+186,184,x+192,191)+line(x+186,198,x+192,191)
s+=t(40,300,"Сначала выполнимость условий. Потом — сравнение пакетов.",21,"#abbad1")
put("R-14.svg",338,"Позиция, интерес, пакет и BATNA",s)

with root.joinpath("R-14-training-negotiation.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["package"],int(r["manager_score"]),int(r["analyst_score"])) for r in csv.DictReader(f)]
assert rows==[("full_friday",9,2),("saturday",4,5),("split_versions",8,8),("no_agreement",5,6)]
s=t(40,55,"Три пакета, две личные шкалы",32)+t(40,90,"Учебные оценки: пунктир — собственный план без соглашения",21,"#abbad1")
groups=(("Менеджер",rows[-1][1],"#e1c582"),("Аналитик",rows[-1][2],"#95cde4"))
for j,(person,threshold,color) in enumerate(groups):
    left=35+400*j
    s+=rect(left,116,369,320,"#202f43")
    s+=t(left+18,152,person,24)+t(left+18,179,f"Запасной путь: {threshold}",18,"#abbad1")
    x0=left+125
    scale=20
    s+=line(x0+scale*threshold,198,x0+scale*threshold,379,"#fb594e",2,'stroke-dasharray="6 4"')
    for i,(_,a,b) in enumerate(rows[:3]):
        y=207+i*55
        num=(a,b)[j]
        s+=t(left+13,y+20,("Пятница","Суббота","Две версии")[i],17)
        s+=rect(x0,y,num*scale,25,color,4)+t(x0+num*scale+7,y+20,str(num),18)
    for v in (0,5,10):
        s+=t(x0+v*scale,403,str(v),17,"#c0cce1",'text-anchor="middle"')
s+=t(40,468,"Используй разные шкалы для разных сторон. Не суммируй баллы.",20,"#abbad1")
put("R-14-fig5-batna-packages.svg",500,"Три пакета и два запасных варианта в учебных переговорах",s)
