"""Generate E-26 figures from teaching scenarios and World Bank petroleum rents."""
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

s=text(30,40,"Экспортная выручка та же, остаток меньше",27)
s+=text(30,69,"Учебный контракт на 100 местных единиц",17,fill=muted)
for i,(year,cost,remain) in enumerate((("До бума",80,20),("После бума",95,5))):
    y=112+i*89
    s+=text(30,y+28,year,19)
    s+=rect(166,y,cost*5.45,39,blue,4)+rect(166+cost*5.45,y,remain*5.45,39,amber,3)
    s+=text(180,y+26,f"Затраты {cost}",18,fill="white")
    s+=text(715,y+62,f"Остаток {remain}",18,"end",amber)
s+=text(30,333,"Курс и цена экспортного контракта в этом примере неизменны.",16,fill=muted)
write("E-26.svg","При выручке 100 и росте затрат с 80 до 95 остаток падает с 20 до 5",s,364)

s=text(30,41,"Временный доход, постоянные расходы",27)
s+=text(30,68,"Два бюджета при одной и той же величине расходов",17,fill=muted)
for i,(label,rent,result) in enumerate((("В год бума",50,"Баланс +5"),("После спада",20,"Баланс −25"))):
    y=112+i*94
    s+=rect(30,y,700,76,"#e8eef9" if i==0 else "#f8ebdf",11)
    s+=text(52,y+34,label,20)+text(241,y+31,f"Доходы: 70 + {rent}",18)
    s+=text(241,y+57,"Расходы: 115",17,fill=muted)
    s+=text(704,y+44,result,23,"end",blue if i==0 else amber)
s+=text(30,338,"Падение сырьевого дохода на 30 уменьшает баланс на 30.",17,fill=muted)
write("E-26-fig3-budget.svg","При падении сырьевых поступлений с 50 до 20 баланс меняется с +5 до −25",s,373)

with (root/"E-26-norway-oil-gas-rents-wdi.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(int(d["year"]),float(d["oil_rent_pct_gdp"]),float(d["gas_rent_pct_gdp"])) for d in csv.DictReader(file)]
assert [year for year,_,_ in rows]==list(range(1990,2022))
assert [[round(oil,1),round(gas,1)] for year,oil,gas in rows if year in (2008,2016,2021)]==[[9.9,2.6],[2.6,1.2],[6.1,3.9]]
s=text(30,40,"Норвегия: нефтяная и газовая рента",27)
s+=text(30,70,"Оценка экономической ренты, % ВВП",17,fill=muted)
s+=line(94,103,121,103,blue,4)+text(130,109,"Нефть",17)
s+='<path d="M336 103h27" stroke="#a55523" stroke-width="4" stroke-dasharray="6 4"/>'
s+=text(373,109,"Природный газ",17)
x=lambda year:91+(year-1990)*18.7
cap=(int(max(max(oil,gas) for _,oil,gas in rows)//4)+1)*4
y=lambda v:351-v*(214/cap)
for tick in range(0,cap+1,4):
    s+=line(x(1990),y(tick),x(2021),y(tick))+text(77,y(tick)+6,str(tick),16,"end",muted)
for year in (1990,2000,2010,2021):
    s+=text(x(year),382,str(year),17,"middle",muted)
for col,shade,dash in ((1,blue,""),(2,amber,' stroke-dasharray="7 5"')):
    points=" ".join(f"{x(row[0]):.1f},{y(row[col]):.1f}" for row in rows)
    s+=f'<polyline points="{points}" fill="none" stroke="{shade}" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"{dash}/>'
    end=rows[-1][col]
    s+=dots(x(2021),y(end),4.6,shade)+text(x(2021)+10,y(end)+5,f"{end:.1f}".replace(".",","),17,fill=shade)
s+=text(30,421,"Всемирный банк, World Development Indicators. Не бюджетные доходы.",16,fill=muted)
write("E-26-fig5-norway-rents.svg","Оценки нефтяной и газовой ренты Норвегии в процентах ВВП за 1990–2021 годы",s,449)
