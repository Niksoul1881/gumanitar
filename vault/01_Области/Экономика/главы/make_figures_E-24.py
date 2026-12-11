"""Generate E-24 charts from the teaching scenarios and Mexico WDI reserves series."""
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

s=text(30,40,"Платёж 100 долларов при двух курсах",27)
s+=text(30,70,"Суммы в местных единицах, без других поступлений",17,fill=muted)
for i,(rate,local,shade) in enumerate(((80,8000,blue),(100,10000,amber))):
    y=112+i*68
    s+=text(30,y+31,f"Курс {rate}",19)+rect(162,y,local*.048,41,shade,5)
    s+=text(174+local*.048,y+28,f"{local:,}".replace(","," "),20)
s+=text(30,286,"Номинал долга в долларах не изменился.",18,fill=muted)
write("E-24.svg","Местная оценка долга 100 долларов при курсах 80 и 100 составляет 8 000 и 10 000",s,319)

s=text(30,40,"Одинаковая сумма, разные даты",27)
s+=text(30,68,"Долларовый платёж 100, обещанное поступление 80",17,fill=muted)
for i,(name,dates,gap,shade) in enumerate((("Вовремя","До платежа поступают 80","Разрыв: 20 долларов",blue),("Позже","В момент платежа поступлений нет","Разрыв: 100 долларов",amber))):
    y=103+i*100
    s+=rect(30,y,700,84,"#e8eef9" if i==0 else "#f8ebdf",11)
    s+=text(50,y+30,name,20,fill=shade)+text(50,y+59,dates,17)
    s+=text(704,y+53,gap,20,"end",shade)
s+=text(30,328,"Одинаковый будущий доход не всегда покрывает ближайший платёж.",17,fill=muted)
write("E-24-fig3-payment-timing.svg","Разрыв 20 долларов при своевременной выручке и 100 при запоздалой",s,356)

with (root/"E-24-mexico-debt-reserves-wdi.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(int(d["year"]),float(d["short_term_debt_pct_total_reserves"])) for d in csv.DictReader(file)]
assert [year for year,pct in rows]==list(range(1990,2001))
assert [round(dict(rows)[year],1) for year in (1993,1994,1995)]==[143.3,610.5,218.8]
s=text(30,39,"Мексика: короткий долг к резервам",28)
s+=text(30,67,"Краткосрочный внешний долг, % совокупных резервов",17,fill=muted)
x=lambda year:109+(year-1990)*55
y=lambda pct:366-pct*.34
for pct in range(0,701,100):
    s+=line(x(1990)-12,y(pct),x(2000)+12,y(pct))+text(85,y(pct)+6,str(pct),16,"end",muted)
for year in range(1990,2001,2):
    s+=text(x(year),393,str(year),16,"middle",muted)
points=" ".join(f"{x(year):.1f},{y(pct):.1f}" for year,pct in rows)
s+=f'<polyline points="{points}" fill="none" stroke="{blue}" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"/>'
for year,offset,anchor in ((1993,-10,"end"),(1994,0,"middle"),(1995,10,"start")):
    pct=dict(rows)[year]
    s+=dots(x(year),y(pct),5,amber)+text(x(year)+offset,y(pct)-10,f"{pct:.1f}".replace(".",","),18,anchor,amber)
s+=text(30,429,"Всемирный банк, World Development Indicators, DT.DOD.DSTC.IR.ZS.",16,fill=muted)
write("E-24-fig5-mexico-debt-reserves.svg","Краткосрочный внешний долг Мексики к запасу резервов в 1990–2000 годах",s,458)
