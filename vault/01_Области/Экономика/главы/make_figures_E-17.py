"""Generate E-17 charts from worked examples and archived Treasury statements."""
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

s=text(30,40,"Потребность в деньгах больше дефицита",28)
s+=text(30,68,"Учебный год, денежные единицы",17,fill=muted)
for i,(label,v,shade) in enumerate((("Погасить старые выпуски",30,amber),("Покрыть дефицит",10,blue),("Валовой выпуск",40,muted))):
    y=101+i*79
    s+=text(38,y+24,label,18)+rect(311,y,v*8.15,36,shade,4)+text(324+v*8.15,y+25,str(v),19,fill=shade)
s+=text(30,372,"40 выпустили − 30 погасили = 10 чистого прироста долга.",18,fill=dark)
write("E-17-fig2-gross-financing.svg","Валовой выпуск 40 покрывает погашение 30 и дефицит 10",s,399)

s=text(30,40,"Долг вырос, доля долга снизилась",28)
s+=text(30,68,"Одинаковый пример, разные единицы измерения",17,fill=muted)
for n,(head,value_a,value_b,note) in enumerate((("Номинальный долг","60","66","Денежные единицы"),("Номинальный ВВП","100","120","Денежные единицы"),("Долг к ВВП","60%","55%","Отношение двух величин"))):
    y=91+n*87
    s+=rect(29,y,702,72,"#e8eef9",9)+text(48,y+28,head,21)
    s+=text(48,y+53,note,16,fill=muted)+text(469,y+43,value_a,23,"middle",blue)+text(544,y+43,"→",24,"middle",muted)+text(637,y+43,value_b,23,"middle",blue)
s+=text(30,380,"Сравниваем запас обязательств с годовым номинальным выпуском.",17,fill=muted)
write("E-17.svg","Номинальный долг 60 → 66, номинальный ВВП 100 → 120, отношение 60% → 55%",s,402)

from decimal import Decimal
with (root/"E-17-us-treasury-budget-flows.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["fiscal_year"],*(Decimal(d[k]) for k in ("receipts_bn","outlays_bn","deficit_bn"))) for d in csv.DictReader(file)]
assert len(rows)==2 and all(o-r==d for _,r,o,d in rows)
assert round(65.6/110*100,1)==59.6 and round(65.6/102*100,1)==64.3
s=text(30,40,"Федеральный бюджет США, 2023 и 2024",28)
s+=text(30,68,"Бюджетные потоки, млрд долларов за финансовый год",17,fill=muted)
x=lambda v: 202+float(v)*.068
for tick in (0,1000,3000,5000,7000):
    s+=line(x(tick),102,x(tick),373)+text(x(tick),394,str(tick),16,"middle",muted)
for i,(year,r,o,d) in enumerate(rows):
    y0=109+i*128
    s+=text(30,y0+16,year+" финансовый год",17,fill=muted)
    for j,(label,val,col) in enumerate((("Доходы",r,blue),("Расходы",o,amber),("Дефицит",d,muted))):
        y1=y0+24+j*30
        s+=text(40,y1+17,label,16)+rect(x(0),y1,x(val)-x(0),22,col,3)
        disp=f"{val:,.1f}".replace(","," ").replace(".",",")
        s+=text(x(val)-8,y1+17,disp,15,"end","#fff")
s+=text(30,433,"Источник: финансовый отчёт США за 2024 год, кассовая сверка.",16,fill=muted)
write("E-17-fig5-us-treasury-budget.svg","Бюджетные доходы, расходы и дефицит США, финансовые 2023 и 2024 годы",s,454)
