"""Generate E-23 schematic and published USITC estimate chart."""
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

s=text(30,40,"От решения к измеримому эффекту",27)
s+=text(30,69,"Пять вопросов перед выводом об успехе меры",17,fill=muted)
labels=[
 ("Правило", "Что изменилось и когда?"),
 ("Прямой эффект", "Цена, доступ, объём операции"),
 ("Следующее звено", "Затраты покупателей и производств"),
 ("Ответ партнёра", "Ограничения, изменившие другие сделки"),
 ("Конечная цель", "Какое наблюдение покажет её достижение?"),
]
s+=line(57,114,57,370,"#b2bfd2",3)
for i,(a,b) in enumerate(labels):
    y=114+i*64
    s+=dots(57,y,7,blue if i<2 else amber)
    s+=text(83,y-3,a,19)+text(83,y+20,b,17,fill=muted)
write("E-23.svg","Правило, прямой эффект, следующее звено, ответ партнёра и проверка конечной цели",s,414)

with (root/"E-23-usitc-section232-2018-2021.csv").open(newline="",encoding="utf-8-sig") as file:
    rows={(d["metric"],d["product"]):float(d["period_average"]) for d in csv.DictReader(file)}
s=text(30,39,"Тарифы на металлы: три разных эффекта",26)
s+=text(30,67,"Расчёт USITC, % к сценарию без тарифов. Среднее за 2018–2021.",16,fill=muted)
s+=rect(40,84,20,12,blue,3)+text(68,96,"Сталь",17)+rect(169,84,20,12,amber,3)+text(197,96,"Алюминий",17)
x=lambda pct:326+(pct+32)*9.15
for tick in (-30,-20,-10,0,5):
    s+=line(x(tick),120,x(tick),376,"#a4b1c8" if tick==0 else "#d2dbe8",2 if tick==0 else 1)
    s+=text(x(tick),399,f"{tick:+d}" if tick else "0",16,"middle",muted)
groups=[
 ("Охваченный импорт, объём","covered_import_quantity",(-24.0,-31.1)),
 ("Средние цены в США","us_average_price",(2.4,1.6)),
 ("Внутренний выпуск, объём","us_production_quantity",(1.9,3.6)),
]
for j,(label,metric,expected) in enumerate(groups):
    y=133+j*82
    s+=text(29,y+27,label,18)
    vals=[rows[(metric,product)] for product in ("steel","aluminum")]
    assert tuple(vals)==expected
    for i,(val,shade) in enumerate(zip(vals,(blue,amber))):
        y1=y+i*26
        s+=rect(min(x(0),x(val)),y1,abs(x(0)-x(val)),19,shade,2)
        value=f"{val:+.1f}".replace(".",",").replace("-","−")
        s+=text(x(val)+(8 if val>=0 else -8),y1+15,value,16,"start" if val>=0 else "end",shade)
s+=text(30,433,"Источник: USITC, таблица ES.1, 2023. Это модельные оценки, а не темпы роста.",16,fill=muted)
write("E-23-fig5-usitc-tariff-effects.svg","Оценки USITC по объёму импорта, средним ценам и производству стали и алюминия",s,463)
