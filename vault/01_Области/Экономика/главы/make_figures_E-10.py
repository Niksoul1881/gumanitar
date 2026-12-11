"""Build the three E-10 figures from worked examples and BLS UNRATE via FRED."""
import csv
from html import escape
from pathlib import Path

root = Path(__file__).resolve().parent
dark, muted, blue, amber = "#17233a", "#44546d", "#245abb", "#ae571f"
def label(x,y,s,size=19,anchor="start",color=dark):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-family="system-ui,sans-serif" font-size="{size}">{escape(s)}</text>'
def rect(x,y,w,h,fill,rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'
def line(x,y,x1,y1,color,width=1,extra=""):
    return f'<line x1="{x}" y1="{y}" x2="{x1}" y2="{y1}" stroke="{color}" stroke-width="{width}" {extra}/>'
def dots(x,y,r,color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'
def write(name,title,content,h=460):
    body = f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{h}" viewBox="0 0 760 {h}" role="img" aria-labelledby="figure-title"><title id="figure-title">{escape(title)}</title>{rect(0,0,760,h,"#f8fafc",16)}{content}</svg>\n'
    (root/name).write_bytes(body.encode())

s=label(30,40,"Поток 100, а графики долга разные",28)+label(30,69,"Учебные денежные единицы на одну дату",17,color=muted)
for col,(name,interest,principal) in enumerate((("Хеджевый",30,50),("Спекулятивный",60,70),("Понци",110,40))):
    y=128+col*87
    s+=label(30,y-9,name,18)+rect(208,y-32,interest*3,26,blue)+rect(208+interest*3,y-32,principal*3,26,amber)
    s+=label(208+interest*1.5,y-13,str(interest),16,"middle","#fff")
    s+=label(208+interest*3+principal*1.5,y-13,str(principal),16,"middle","#fff")
s+=line(508,89,508,327,dark,2,'stroke-dasharray="6 6"')+label(508,354,"поток 100",18,"middle")
s+=rect(40,391,21,21,blue,3)+label(72,408,"проценты",18)+rect(242,391,21,21,amber,3)+label(275,408,"основной долг к сроку",18)
write("E-10.svg","Как денежный поток покрывает обязательства в трёх режимах",s,434)

s=label(28,42,"Когда залог усиливает движение",29)
for y,head,steps,base in [(102,"Подъём",("Оценка растёт","Лимит выше","Новые покупки"),blue),(262,"Разворот",("Оценка падает","Лимит ниже","Срочные продажи"),amber)]:
    s+=label(28,y-15,head,21,color=base)
    for i,step in enumerate(steps):
        x=28+236*i
        s+=rect(x,y,205,61,"#e8eef9" if base==blue else "#fae9db",10)+label(x+102,y+37,step,18,"middle")
        if i<2:
            s+=label(x+220,y+36,"→",24,"middle",base)
    s+=label(30,y+94,"Больше спроса может поднять следующие оценки." if base==blue else "Срочные сделки могут снизить следующие оценки.",17,color=muted)
s+=label(30,433,"Нужные условия — работающий лимит и влияние сделок на оценки.",16,color=muted)
write("E-10-fig3-collateral-loop.svg","Две петли цены залога, лимита и сделок",s)

with (root/"E-10-bls-unrate-2007-2010.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["date"],float(d["unemployment_pct"])) for d in csv.DictReader(file)]
lookup=dict(rows)
assert len(rows)==30 and [lookup[k] for k in ("2007-12","2008-09","2009-06","2009-10")]==[5.0,6.1,9.5,10.0]
assert round((9.5-5)/5*100)==90 and round(1100*.7)==770
x=lambda i: 85+i*21
y=lambda v: 341-(v-4)*39
s=label(29,40,"Безработица США продолжила расти",28)+label(29,68,"Доля рабочей силы, %, сезонная корректировка",17,color=muted)
a,b=2,20
s+=rect(x(a),91,x(b)-x(a),250,"#e7edf9")
s+=label((x(a)+x(b))/2,112,"Рецессия по NBER",17,"middle",muted)
for tick in (4,6,8,10):
    s+=line(85,y(tick),695,y(tick),"#c4cde0")+label(72,y(tick)+6,str(tick),16,"end",muted)
points=" ".join(f"{x(i)},{y(v):.1f}" for i,(_,v) in enumerate(rows))
s+=f'<polyline points="{points}" fill="none" stroke="{blue}" stroke-width="4" stroke-linejoin="round"/>'
for i,caption in ((2,"дек. 2007"),(11,"сент. 2008"),(20,"июнь 2009"),(24,"окт. 2009")):
    value=rows[i][1]
    s+=dots(x(i),y(value),6,blue)+label(x(i)+(18 if i==24 else -8),y(value)-(17 if i!=20 else -24),f"{value:.1f}".replace(".",","),18,"middle")
    s+=label(x(i),365 if i!=24 else 393,caption,16,"middle",muted)
s+=label(30,427,"Месячный ряд BLS UNRATE через FRED. Нижняя отметка оси — 4%.",16,color=muted)
write("E-10-fig5-bls-unemployment.svg","Безработица США и интервал рецессии по NBER",s,450)
