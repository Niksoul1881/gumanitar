"""Generate E-15 charts from a worked multiplier and five archived US observations."""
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

s=text(30,40,"Первый расход запускает меньшие круги",28)
s+=text(30,68,"Учебный пример: следующий круг сохраняет 60%, денежных единиц",17,fill=muted)
for i,(label,v) in enumerate((("Закупка",100),("Круг 2",60),("Круг 3",36),("Круг 4",21.6))):
    y=102+i*64
    s+=text(24,y+29,label,18)+rect(131,y,5.08*v,40,blue if i==0 else amber,4)
    s+=text(146+5.08*v,y+28,f"{v:g}".replace(".",","),18)
s+=text(30,389,"При фиксированных условиях сумма всех кругов стремится к 250.",17,fill=muted)
write("E-15.svg","Учебный мультипликатор: 100, 60, 36, 21,6 и другие уменьшающиеся расходы",s,414)

with (root/"E-15-us-cpi-unemployment-1979-1983.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["year"],float(d["annual_cpi_pct"]),float(d["average_unemployment_pct"])) for d in csv.DictReader(file)]
assert rows==[("1979",11.3,5.8),("1980",13.5,7.1),("1981",10.3,7.6),("1982",6.1,9.7),("1983",3.2,9.6)]
assert round(rows[3][2]-rows[0][2],1)==3.9
assert 100/(1-.6)==250
s=text(30,40,"США. Инфляция замедлилась раньше",28)
s+=text(30,68,"Рост CPI и безработица, годовые показатели, %",17,fill=muted)
s+=rect(108,342,22,17,amber,3)+text(141,356,"Инфляция CPI",17)
s+=rect(386,342,22,17,blue,3)+text(419,356,"Средняя безработица",17)
y=lambda p:294-p*13.8
xs=(113,249,385,521,657)
for tick in (0,5,10,15):
    s+=line(94,y(tick),686,y(tick))+text(79,y(tick)+6,str(tick),16,"end",muted)
for j,color in ((1,amber),(2,blue)):
    pts=[(x,y(row[j]),row[j]) for x,row in zip(xs,rows)]
    s+='<polyline points="'+" ".join(f"{x},{v:.1f}" for x,v,_ in pts)+f'" fill="none" stroke="{color}" stroke-width="4"/>'
    for i,(x,v,val) in enumerate(pts):
        offset=-12 if j==1 or i==4 else 23
        s+=dots(x,v,7,color)+text(x,v+offset,f"{val:.1f}".replace(".",","),18,"middle",color)
for x,(yr,*_) in zip(xs,rows):
    s+=text(x,322,yr,17,"middle",muted)
s+=text(30,396,"Источники: исторические таблицы Совета управляющих ФРС и BLS.",16,fill=muted)
write("E-15-fig4-us-inflation-unemployment.svg","Годовая инфляция и средняя безработица США, 1979–1983",s,420)

s=text(30,41,"Решение, два спада и разные частоты",28)
for i,(year,rows_) in enumerate((("Октябрь 1979",("Изменение операционной процедуры ФРС",)),
    ("1980",("Первый спад. Годовой рост CPI ещё составил 13,5%.",)),
    ("1981–1982",("Второй спад. В 1982 безработица в среднем 9,7%.",)),
    ("1983",("Годовой рост CPI 3,2%, средняя безработица 9,6%.",)))):
    y=76+i*74
    s+=rect(30,y,700,60,"#e8eef9",9)+text(52,y+25,year,18,fill=blue)+text(229,y+25,rows_[0],17)
s+=text(30,391,"Это время событий, а не оценка эффекта одного решения.",17,fill=muted)
write("E-15-fig5-volcker-timeline.svg","Изменение процедуры в октябре 1979, два спада и показатели в 1983",s,415)
