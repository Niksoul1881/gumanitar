"""Generate E-20 SVG charts from the trade model and World Development Indicators."""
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

s=text(30,40,"Сколько ткани стоит один станок",27)
s+=text(30,69,"Внутренние альтернативы и цена обмена",17,fill=muted)
x=lambda v:160+450*(v-2)
s+=line(82,160,675,160,"#a4b1c8",3)
s+=line(x(2),160,x(3),160,"#3d8d78",10)
for val,lbl,note,shade in ((2,"2","Север",blue),(2.5,"2,5","Цена обмена","#286d61"),(3,"3","Юг",amber)):
    s+=dots(x(val),160,9,shade)+text(x(val),136,lbl,23,"middle",shade)+text(x(val),197,note,19,"middle")
s+=text(30,251,"С доставкой покупатель сравнивает цену со всеми затратами.",18,fill=muted)
write("E-20.svg","Внутренняя стоимость 2 и 3 ткани. Цена 2,5 между ними",s,283)

s=text(30,40,"Север: производство и потребление",27)
s+=text(30,67,"Производственная граница при десяти рабочих днях",17,fill=muted)
x=lambda a:91+9.3*a
y=lambda b:345-1.92*b
for a in range(0,61,10):
    s+=line(x(a),y(0),x(a),y(120))+text(x(a),369,str(a),16,"middle",muted)
for b in range(0,121,30):
    s+=line(x(0),y(b),x(60),y(b))+text(79,y(b)+5,str(b),16,"end",muted)
s+=text(91,97,"Ткань",16,fill=muted)+text(650,399,"Станки",16,"end",muted)
s+=line(x(0),y(120),x(60),y(0),blue,3)
s+=dots(x(32),y(61),6,"#286d61")+line(x(32),y(61),x(35),y(81),"#286d61",2)
s+=text(x(35)+8,y(81)+4,"После: 32 и 61",17,fill="#286d61")
s+=dots(x(30),y(60),6,amber)+line(x(30),y(60),x(23),y(35),amber,2)
s+=text(x(23)-6,y(35)+5,"До: 30 и 60",17,"end",amber)
write("E-20-fig3-ppf.svg","Возможности Севера и набор после обмена за производственной границей",s,420)

with (root/"E-20-world-trade-wdi.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(int(d["year"]),float(d["trade_pct_gdp"].replace(",","."))) for d in csv.DictReader(file)]
assert [year for year,_ in rows]==list(range(1990,2025))
assert [round(dict(rows)[year],1) for year in (1990,2008,2009,2024)]==[38.1,60.3,51.9,56.7]
with (root/"E-20-world-trade-wdi.csv").open("w",newline="",encoding="utf-8") as file:
    out=csv.writer(file,lineterminator="\n")
    out.writerow(("year","trade_pct_gdp"))
    out.writerows(rows)

s=text(30,39,"Мировая торговля относительно ВВП",28)
s+=text(30,67,"Экспорт и импорт товаров и услуг, % мирового ВВП",17,fill=muted)
x=lambda year:82+(year-1990)*17.3
y=lambda pct:347-pct*3.47
for pct in range(0,71,10):
    s+=line(x(1990),y(pct),x(2024),y(pct))+text(71,y(pct)+6,str(pct),16,"end",muted)
for year in (1990,2000,2010,2020,2024):
    s+=text(x(year),375,str(year),16,"middle",muted)
points=" ".join(f"{x(year):.1f},{y(pct):.1f}" for year,pct in rows)
s+=f'<polyline points="{points}" fill="none" stroke="{blue}" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"/>'
for year,offset,anchor in ((1990,13,"start"),(2008,-9,"end"),(2009,7,"start"),(2024,11,"start")):
    pct=dict(rows)[year]
    s+=dots(x(year),y(pct),4.5,amber)+text(x(year)+offset,y(pct)+(23 if year==2009 else -12),f"{pct:.1f}".replace(".",","),16,anchor,amber)
s+=text(30,414,"Всемирный банк, World Development Indicators, NE.TRD.GNFS.ZS.",16,fill=muted)
write("E-20-fig5-world-trade.svg","Доля мировой торговли в ВВП с 1990 по 2024 год по Всемирному банку",s,444)
