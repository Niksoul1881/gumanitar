"""Generate E-22 SVG charts from the historical notes and the Federal Reserve sterling series."""
import csv
from html import escape
from pathlib import Path

root=Path(__file__).resolve().parent
dark="#17233a"
blue="#245abb"
amber="#a55523"
muted="#44546d"
def text(x,y,value,size=19,anchor="start",fill=dark):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" font-family="system-ui,sans-serif" font-size="{size}">{escape(value)}</text>'
def rect(x,y,w,h,fill,rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'
def line(x,y,x1,y1,color="#c4cde0",width=1):
    return f'<line x1="{x}" y1="{y}" x2="{x1}" y2="{y1}" stroke="{color}" stroke-width="{width}"/>'
def dots(x,y,r,color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'
def write(name,title,content,h=460):
    body=f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{h}" viewBox="0 0 760 {h}" role="img" aria-labelledby="figure-title"><title id="figure-title">{escape(title)}</title>{rect(0,0,760,h,"#f8fafc",16)}{content}</svg>\n'
    (root/name).write_bytes(body.encode())

s=text(30,40,"Пять точек на смене валютных режимов",26)
s+=text(30,68,"Хронология без пропорционального масштаба",17,fill=muted)
labels=[
 ("Конец XIX века","Распространение классического золотого стандарта"),
 ("1944","Согласованы правила Бреттон-Вудса"),
 ("Август 1971","США приостанавливают обмен официальных долларов на золото"),
 ("Декабрь 1971","Смитсоновское соглашение пытается сохранить паритеты"),
 ("Март 1973","Ряд крупных валют переходит к плаванию"),
]
s+=line(45,115,45,375,"#b2bfd2",3)
for i,(date,meaning) in enumerate(labels):
    y=115+i*65
    s+=dots(45,y,7,blue if i<2 else amber)
    s+=text(69,y-2,date,18)+text(69,y+21,meaning,17,fill=muted)
write("E-22.svg","Хронология валютных режимов от классического золотого стандарта до 1973 года",s,426)

s=text(30,41,"Защита курса: куда идут деньги",27)
s+=text(30,68,"Учебный пример: 5 местных единиц за доллар США",17,fill=muted)
s+=rect(40,102,680,103,"#e8eef9",13)
s+=text(68,138,"Внешний резерв",20)+text(68,175,"−20 млн долларов США",23,fill=blue)
s+=rect(40,220,680,104,"#f8ebdf",13)
s+=text(68,255,"Получено местных денег",20)+text(68,292,"+100 млн местных единиц у регулятора",22,fill=amber)
s+=text(40,366,"Денежная база сокращается, если эффект не компенсирован.",17,fill=muted)
write("E-22-fig2-peg-balance.svg","Регулятор продаёт 20 млн долларов, получая 100 млн местных единиц",s,394)

with (root/"E-22-sterling-fred-exusuk.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["observation_date"],float(d["EXUSUK"])) for d in csv.DictReader(file)]
assert [date for date,_ in rows]==[f"{year}-{month:02}-01" for year in range(1971,1977) for month in range(1,13)]
rates=dict(rows)
assert [rates[d] for d in ("1972-06-01","1972-07-01","1973-02-01","1973-03-01")]==[2.5691,2.4447,2.4272,2.4724]
assert round(100*(rates["1972-07-01"]/rates["1972-06-01"]-1),1)==-4.8
s=text(30,39,"Цена фунта в период распада паритетов",27)
s+=text(30,70,"Долларов США за фунт, среднее за месяц. Ось начинается с 1,5.",17,fill=muted)
x=lambda i:79+8.8*i
y=lambda v:357-(v-1.5)*199
for i in range(5):
    val=1.5+.3*i
    s+=line(x(0),y(val),x(71),y(val))+text(68,y(val)+6,f"{val:.1f}".replace(".",","),16,"end",muted)
for i in range(0,72,12):
    s+=text(x(i),384,rows[i][0][:4],16,"middle",muted)
points=" ".join(f"{x(i):.1f},{y(v):.1f}" for i,(_,v) in enumerate(rows))
s+=f'<polyline points="{points}" fill="none" stroke="{blue}" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"/>'
a=17
s+=line(x(a),y(rows[a][1]),x(a),280,amber,2)+dots(x(a),y(rows[a][1]),5,amber)
s+=text(x(a)+10,303,"Июнь 1972: объявлено плавание фунта",17,fill=amber)
s+=text(30,427,"ФРС, G.5 Foreign Exchange Rates, ряд EXUSUK через FRED.",16,fill=muted)
write("E-22-fig5-fred-sterling.svg","Курс фунта в долларах по месяцам 1971–1976, отметка июня 1972 года",s,454)
