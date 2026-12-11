"""Generate E-16 charts from worked tax examples and the OECD 2026 release."""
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

s=text(30,40,"Налог создаёт две цены одной сделки",28)
s+=text(30,68,"Учебный рынок: 88 продаж вместо 100",17,fill=muted)
x=lambda q: 104+(q-60)*9.1
y=lambda p: 353-(p-80)*5.8
for tick in (80,90,100,110,120):
    s+=line(x(60),y(tick),x(120),y(tick))+text(91,y(tick)+6,str(tick),16,"end",muted)
for q in (60,70,80,88,100,110,120):
    s+=line(x(q),353,x(q),359,dark)+text(x(q),380,str(q),16,"middle",muted)
s+=line(x(60),y(120),x(120),y(90),blue,4)
s+=line(x(60),y(260/3),x(120),y(320/3),"#3e7561",4)
s+=line(x(60),y(260/3+10),x(120),y(320/3+10),amber,4)
s+=line(x(88),y(96),x(88),y(106),dark,3)
for p,q,col in ((106,88,amber),(96,88,"#3e7561"),(100,100,dark)):
    s+=dots(x(q),y(p),6,col)
s+=text(x(88)-12,y(106)-12,"106",19,"end",amber)
s+=text(x(88)-11,y(96)+23,"96",19,"end","#3e7561")
s+=text(x(100)+10,y(100)-10,"100 до налога",17,fill=dark)
for x0,col,label in ((76,blue,"Спрос"),(240,"#3e7561","Предложение"),(456,amber,"С налогом")):
    s+=rect(x0,412,18,14,col,2)+text(x0+26,425,label,17)
s+=text(30,461,"Оси показаны не с нуля. Клин на 88-й единице — 10.",17,fill=muted)
write("E-16.svg","Равновесие до налога и клин между 106 и 96 при объёме 88",s,480)

s=text(30,41,"НДС: начисление не равно перечислению",27)
s+=text(30,69,"Учебная цепочка с допустимым зачётом, ставка 20%",17,fill=muted)
for i,(head,base,accrual,pay) in enumerate((("Мельница","База 40","Начисление 8","Платёж 8"),("Пекарня","База 70","Начисление 14","Платёж 6 после зачёта 8"))):
    x0=37+347*i
    s+=rect(x0,102,327,168,"#e8eef9",11)+text(x0+22,135,head,22,fill=blue)
    s+=text(x0+22,171,base,18)+text(x0+22,202,accrual,18)+text(x0+22,236,pay,18)
s+=text(380,325,"8 + 6 = 14 поступлений",25,"middle",blue)
s+=text(30,370,"Покупка хлеба: 70 до начисления, 84 с начисленным налогом.",17,fill=muted)
write("E-16-fig3-vat-credit.svg","Два звена начисляют 8 и 14, перечисляют 8 и 6",s,400)

with (root/"E-16-oecd-tax-to-gdp-2024.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["label"],float(d["percent_gdp"])) for d in csv.DictReader(file)]
assert rows==[("Дания",44.0),("Франция",43.3),("Австрия",43.3),("Среднее ОЭСР",33.9)]
assert (300-2*106)==(3*96-200)==88 and (106-96)*88==880 and (100-88)*(106-96)/2==60
s=text(30,40,"Налоги к ВВП, финальные данные за 2024",28)
s+=text(30,68,"Выборка стран и среднее ОЭСР, % ВВП",17,fill=muted)
for q in (0,10,20,30,40,50):
    x0=191+q*9.5
    s+=line(x0,92,x0,340)+text(x0,367,str(q),16,"middle",muted)
for i,(name,v) in enumerate(rows):
    y0=101+i*60
    shade=amber if i==3 else blue
    s+=text(27,y0+27,name,18)+rect(191,y0,v*9.5,35,shade,4)
    s+=text(204+v*9.5,y0+25,f"{v:.1f}".replace(".",","),18,fill=shade)
s+=text(30,411,"Источник: OECD Revenue Statistics 2026. Ставки отдельных налогов не показаны.",16,fill=muted)
write("E-16-fig5-oecd-tax-to-gdp.svg","Налоги к ВВП ОЭСР, Дании, Франции и Австрии в 2024 году",s,438)
