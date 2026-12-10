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

s=t(40,54,"Как сделать структуру слышимой",31)+t(40,90,"Один запрос, четыре смысловые опоры",22,"#abbad1")
blocks=(("Запрос","Какое решение?","#f3ab7c"),("Основание","Что известно?","#e3d592"),("Риск","Чего не знаем?","#95cde4"),("Действие","Что дальше?","#c2b9eb"))
for i,(head,sub,color) in enumerate(blocks):
    x=39+i*195
    s+=rect(x,135,174,113,"#26364b")+t(x+12,176,head,23,color)+t(x+12,217,sub,18)
    if i<3:
        s+=line(x+176,191,x+192,191)+line(x+186,184,x+192,191)+line(x+186,198,x+192,191)
s+=t(40,300,"Строй паузы на границах мысли, а не между цифрой и единицей.",21,"#abbad1")
put("R-12.svg",338,"Запрос, основание, риск и действие",s)

with root.joinpath("R-12-sugai-timing.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["condition"],int(r["pause_ms"]),*(Decimal(r[k]) for k in ("articulation_s","total_pause_s","total_s","speech_rate_wpm"))) for r in csv.DictReader(f)]
assert rows==[("faster",450,Decimal(93),Decimal("43.2"),Decimal("136.2"),Decimal("175.3")),("slower",200,Decimal(117),Decimal("19.2"),Decimal("136.2"),Decimal("175.3"))]
art="#e1c582"
pause="#95cde4"
s=t(40,55,"Тот же темп, разные паузы",32)+t(40,89,"Две записи по 136,2 с и 175,3 слова в минуту",22,"#abbad1")
x0=225
scale=3.78
for v in (0,25,50,75,100,125):
    x=x0+scale*v
    s+=line(x,125,x,304,"#40516d",1)+t(x,331,f"{v} с",18,"#c0cce1",'text-anchor="middle"')
for i,(_,ms,a,p,total,wpm) in enumerate(rows):
    assert a+p==total
    y=153+84*i
    aw=float(a)*scale
    pw=float(p)*scale
    s+=t(40,y+24,("Быстрее говорит","Медленнее говорит")[i],18)+t(40,y+49,f"Паузы по {ms} мс",18,"#abbad1")
    s+=rect(x0,y,aw,41,art,0)+rect(x0+aw,y,pw,41,pause,0)
    s+=t(x0+aw/2,y+27,str(a)+" с",21,"#172234",'text-anchor="middle"')
    s+=t(x0+aw+pw/2,y+27,str(p).replace(".",",")+" с",19,"#172234",'text-anchor="middle"')
s+=rect(40,365,22,17,art,3)+t(72,380,"Артикуляция",19)+rect(228,365,22,17,pause,3)+t(260,380,"Паузы",19)+t(416,380,"Сугай и соавторы, таблица 1",19,"#abbad1")
put("R-12-fig5-articulation-and-pauses.svg",409,"Артикуляция и паузы в двух записях одинакового общего темпа",s)
