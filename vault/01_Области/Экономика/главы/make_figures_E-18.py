"""Generate E-18 SVG charts from the worked examples and OECD observations."""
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

s=text(30,40,"Дешевле при покупке не значит дешевле за срок",27)
s+=text(30,68,"Учебная покупка и 4 года обслуживания, условных единиц",17,fill=muted)
for i,(name,price,running) in enumerate((("Вариант А",100,80),("Вариант Б",120,48))):
    y=107+91*i
    x=165
    p=price*2.85
    r=running*2.85
    s+=text(30,y+29,name,20)+rect(x,y,p,44,blue,4)+rect(x+p,y,r,44,amber,4)
    s+=text(x+p/2,y+29,str(price),19,"middle","#fff")+text(x+p+r/2,y+29,str(running),19,"middle","#fff")
    s+=text(x+p+r+12,y+29,str(price+running),20)
s+=rect(120,309,20,16,blue,3)+text(151,323,"Покупка",18)
s+=rect(351,309,20,16,amber,3)+text(382,323,"Обслуживание за четыре года",18)
s+=text(30,372,"Одинаковая услуга, без дисконтирования и разницы в остаточной цене.",16,fill=muted)
write("E-18.svg","Покупка и обслуживание автобусов: А стоит 180, Б стоит 168",s,396)

s=text(30,41,"Заказ, инвестиция и проверка результата",28)
for i,(head,body) in enumerate((("Обязательство города","Понятный срок и требования к услуге"),
    ("Решение фирмы","Обучение механиков за 60"),
    ("Наблюдаемый итог","Исполнение и работа после программы"))):
    x=28+239*i
    s+=rect(x,105,227,137,"#e8eef9",11)+text(x+113,142,head,17,"middle",blue)
    if i==0:
        details=("Понятный срок", "и требования к услуге")
    elif i==1:
        details=("Обучение механиков", "за 60")
    else:
        details=("Исполнение и работа", "после программы")
    s+=text(x+113,184,details[0],17,"middle")+text(x+113,210,details[1],17,"middle")
    if i<2:
        s+=text(x+233,176,"→",17,"middle",muted)
s+=text(30,289,"Учебный пример: 4 года по 15 чистого результата покрывают 60",18,fill=muted)
s+=text(30,319,"до дисконтирования. Причинный вклад заказа проверяют отдельно.",18,fill=muted)
write("E-18-fig2-coordination.svg","Срок заказа влияет на окупаемость обучения; результат проверяется отдельно",s,346)

with (root/"E-18-oecd-procurement-share-gdp.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["year"],float(d["procurement_pct_gdp"])) for d in csv.DictReader(file)]
assert rows==[("2019",12.2),("2021",13.0),("2023",12.7)]
assert round(100+sum(20/1.1**i for i in range(1,5)),2)==163.40
assert round(120+sum(12/1.1**i for i in range(1,5)),2)==158.04
s=text(29,40,"Расходы на госзакупки в странах ОЭСР",28)
s+=text(29,69,"Среднее по ОЭСР, % ВВП",17,fill=muted)
y=lambda v:334-v*16
for tick in (0,5,10,15):
    s+=line(86,y(tick),686,y(tick))+text(74,y(tick)+6,str(tick),16,"end",muted)
for i,(year,v) in enumerate(rows):
    x=140+203*i
    s+=rect(x,y(v),96,334-y(v),blue,4)
    s+=text(x+48,y(v)-11,f"{v:.1f}".replace(".",","),20,"middle")
    s+=text(x+48,365,year,18,"middle",muted)
s+=text(29,409,"Источник: Government at a Glance 2025, глава о размере закупок.",16,fill=muted)
write("E-18-fig5-oecd-procurement.svg","Средние закупочные расходы ОЭСР 12,2%, 13,0% и 12,7% ВВП",s,435)
