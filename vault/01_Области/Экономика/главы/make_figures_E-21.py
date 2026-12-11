"""Generate E-21 SVG charts from the exchange-rate model and BEA external accounts."""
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

s=text(30,40,"Один счёт при двух курсах",28)
s+=text(30,70,"Обе партии стоят 100 долларов. Суммы в местных единицах.",17,fill=muted)
for i,(rate,local,shade) in enumerate(((80,8000,blue),(100,10000,amber))):
    y=112+i*68
    s+=text(30,y+31,f"Курс {rate}",19)+rect(162,y,local*.048,41,shade,5)
    s+=text(174+local*.048,y+28,f"{local:,}".replace(","," "),20)
s+=text(30,286,"Местная стоимость покупки выросла на 25%.",18,fill=muted)
write("E-21.svg","Счёт в 100 долларов стоит 8 000 и 10 000 местных единиц при двух курсах",s,319)

with (root/"E-21-bea-current-account-2026-vintage.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(int(d["year"]),float(d["current_account_usd_bn"]),float(d["goods_and_services_usd_bn"])) for d in csv.DictReader(file)]
assert [year for year,_,_ in rows]==list(range(2013,2026))
assert rows[-2:]==[(2024,-1198.6,-885.5),(2025,-1177.1,-932.0)]
x=lambda year:109+(year-2013)*46.6
y=lambda val:123-val*.184
s=text(30,41,"Два внешних сальдо США",28)
s+=text(30,69,"Млрд долларов, годовые оценки, выпуск BEA — июль 2026",17,fill=muted)
s+=line(112,98,142,98,blue,4)+text(151,104,"Текущий счёт",17)
s+='<path d="M365 98h30" fill="none" stroke="#a55523" stroke-width="4" stroke-dasharray="6 4"/>'
s+=text(404,104,"Товары и услуги",17)
for tick in range(-1200,1,300):
    s+=line(x(2013),y(tick),x(2025),y(tick))+text(97,y(tick)+6,str(tick).replace("-","−"),16,"end",muted)
for year in (2013,2016,2019,2022,2025):
    s+=text(x(year),373,str(year),17,"middle",muted)
for col,shade,dash in ((1,blue,""),(2,amber,' stroke-dasharray="7 5"')):
    points=" ".join(f"{x(row[0]):.1f},{y(row[col]):.1f}" for row in rows)
    s+=f'<polyline points="{points}" fill="none" stroke="{shade}" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"{dash}/>'
    s+=dots(x(2025),y(rows[-1][col]),5,shade)
s+=text(30,410,"Bureau of Economic Analysis, Annual Update 2026, Table A.",16,fill=muted)
write("E-21-fig5-bea-current-account.svg","Сальдо текущего счёта США и сальдо товаров и услуг, 2013–2025",s,441)
