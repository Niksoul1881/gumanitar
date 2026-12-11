from pathlib import Path
from html import escape
import csv

root = Path(__file__).resolve().parent
def label(x, y, msg, size=22, fill="#ecf1f8", anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{fill}">{escape(msg)}</text>'

def rect(x,y,w,h,fill,rx=9):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'

def line(x,y,end_x,end_y,col="#687d98"):
    return f'<path d="M {x} {y} L {end_x} {end_y}" fill="none" stroke="{col}" stroke-width="2"/>'

def svg(filename, height, title, description, body):
    frame=rect(0,0,840,height,"#162233",18)
    image=f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img" aria-labelledby="tit desc"><title id="tit">{escape(title)}</title><desc id="desc">{escape(description)}</desc>{frame}<g font-family="system-ui, sans-serif">{body}</g></svg>'
    root.joinpath(filename).write_bytes((image+"\n").encode())


s=label(38,51,"Как решение доходит до цен",31)
s+=label(39,87,"Цепочка возможных связей, а не мгновенная формула.",20,"#c0cce1")
panels=[("Ориентир","Решение и новости","#f0c48b"),("Финансы","Ставки и ожидания","#a9d8e5"),("Договоры","Кредит, депозиты","#c2b9eb"),("Экономика","Траты и цены","#a9d8b8")]
for i,(title,sub,col) in enumerate(panels):
    x=33+194*i
    s+=rect(x,120,181,101,"#29405a")+label(x+11,160,title,19,col)+label(x+11,197,sub,16)
    if i<3:
        s+=line(x+181,172,x+194,172)
s+=label(39,263,"У каждого звена свой срок и дополнительные причины.",20,"#c0cce1")
svg("E-08.svg",295,"Механизм передачи денежной политики","Решение и ожидания, финансовые условия, договоры, траты и цены.",s)

values=[100/(1+r)**2 for r in (.05,.10)]
assert [round(x,2) for x in values]==[90.70,82.64]
s=label(38,51,"Сколько стоят сегодня будущие 100",31)
s+=label(39,87,"Учебный проект: единый платёж через два года, затраты сегодня 85.",20,"#c0cce1")
x0,step=240,5.4
for n in (0,20,40,60,80,100):
    x=x0+n*step
    s+=line(x,128,x,291,"#8198b6" if n==0 else "#42536c")+label(x,323,str(n),17,"#c0cce1","middle")
for i,value in enumerate(values):
    y=153+i*78
    fill=("#f0c48b","#a9d8e5")[i]
    s+=label(40,y+28,("Ставка 5%","Ставка 10%")[i],23)
    s+=rect(x0,y,step*value,40,fill,5)+label(x0+step*value-14,y+28,f"{value:.2f}".replace(".",","),20,"#162233","end")
cut=x0+85*step
s+=line(cut,128,cut,291,"#e6806e")
s+=label(cut-7,118,"Затраты 85",17,"#eba48a","end")
s+=label(40,369,"При 5% оценка выше 85. При 10% — ниже.",20,"#c0cce1")
svg("E-08-fig3-present-value.svg",401,"Приведённая стоимость ста через два года","90,70 при 5 процентах и 82,64 при 10 процентах, порог затрат 85.",s)

with root.joinpath("E-08-us-rates-snapshots.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["date"],float(r["effr_percent"]),float(r["ten_year_treasury_percent"])) for r in csv.DictReader(f)]
assert rows==[("2022-01-03",.08,1.63),("2022-12-30",4.33,3.88),("2023-12-29",5.33,3.88)]
s=label(39,51,"Короткая ставка и длинная доходность",31)
s+=label(40,88,"США. Три дневных снимка, процентов годовых.",20,"#c0cce1")
x0,step=238,88
for n in range(7):
    x=x0+n*step
    s+=line(x,130,x,416,"#8198b6" if n==0 else "#42536c")+label(x,446,str(n),17,"#c0cce1","middle")
for i,(stamp,a,b) in enumerate(rows):
    y=145+i*88
    s+=label(40,y+31,("03.01.2022","30.12.2022","29.12.2023")[i],22)
    for j,value in enumerate((a,b)):
        yy=y+j*32
        fill=("#f0c48b","#a9d8e5")[j]
        s+=rect(x0,yy,value*step,23,fill,4)
        s+=label(x0+value*step+10,yy+18,f"{value:.2f}".replace(".",","),18,fill)
s+=rect(40,472,20,15,"#f0c48b",3)+label(71,485,"Эффективная ставка федеральных фондов",16,"#c0cce1")
s+=rect(463,472,20,15,"#a9d8e5",3)+label(494,485,"10-летний ориентир Казначейства",16,"#c0cce1")
s+=label(40,523,"Источники: FRED EFFR и DGS10. Между датами значения не показаны.",17,"#9eb1ca")
svg("E-08-fig5-us-rates.svg",554,"Ставка на одну ночь и десятилетняя доходность в три даты","0,08 и 1,63 в январе 2022, 4,33 и 3,88 в декабре 2022, 5,33 и 3,88 в декабре 2023.",s)
