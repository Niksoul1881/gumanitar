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


s=label(38,51,"Как проверить рыночную власть",31)
s+=label(39,87,"Карточки одной площадки и заменители площадки — разные вопросы.",18,"#c0cce1")
panels=[("Рынок","Товар, место, срок","#f0c48b"),("Участники","Кто решает независимо?","#a9d8e5"),("Замена","Куда можно перейти?","#c2b9eb"),("Результат","Что стало с условиями?","#a9d8b8")]
for i,(title,sub,col) in enumerate(panels):
    x=33+194*i
    s+=rect(x,120,181,101,"#29405a")+label(x+11,160,title,19,col)+label(x+11,197,sub,14)
    if i<3:
        s+=line(x+181,172,x+194,172)
s+=label(39,263,"Доли — часть проверки, а не её финал.",20,"#c0cce1")
svg("E-05.svg",295,"Четыре шага проверки рыночной власти","Рынок, независимые участники, реальные заменители и наблюдаемый результат.",s)

xp=lambda q:97+5.25*q
yp=lambda n:418-2.65*n
s=label(39,51,"Монополия сокращает выпуск",31)
s+=label(40,84,"Учебный спрос P = 100 − Q, предельная издержка 20.",20,"#c0cce1")
for q in range(0,101,20):
    x=xp(q)
    s+=line(x,138,x,418,"#43546c")+label(x,441,str(q),16,"#c0cce1","middle")
for n in range(0,101,20):
    y=yp(n)
    s+=line(xp(0),y,xp(100),y,"#43546c")+label(86,y+5,str(n),16,"#c0cce1","end")
s+=f'<path d="M {xp(40)} {yp(60)} L {xp(40)} {yp(20)} L {xp(80)} {yp(20)} Z" fill="#efbb82" fill-opacity=".29"/>'
s+=line(xp(0),yp(100),xp(100),yp(0),"#a5e0eb")
s+=line(xp(0),yp(100),xp(50),yp(0),"#d4bdf1")
s+=line(xp(0),yp(20),xp(100),yp(20),"#efbb82")
s+=line(xp(40),yp(60),xp(40),yp(0),"#b5c5d9")
for q,n in ((40,60),(80,20),(40,20)):
    s+=f'<circle cx="{xp(q)}" cy="{yp(n)}" r="6" fill="#ecf1f8" stroke="#162233" stroke-width="2"/>'
for i,(txt,col) in enumerate((("Спрос","#a5e0eb"),("Предельная выручка","#d4bdf1"),("Предельная издержка","#efbb82"),("Монополия: 40 по 60","#ecf1f8"),("Конкуренция: 80 по 20","#ecf1f8"))):
    s+=label(626,173+i*43,txt,16,col)
s+=label(635,440,"Q, единиц",17,"#c0cce1")
s+=label(40,483,"Треугольник — 800 единиц чистой потери в этой модели.",20,"#c0cce1")
svg("E-05-fig3-market-structures.svg",515,"Конкурентный и монопольный объём в учебной модели","Монопольный выпуск 40 при цене 60, конкурентный 80 при цене 20. Чистая потеря 800.",s)

with root.joinpath("E-05-kroger-local-market-counts.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["product_definition"],int(r["criteria_edition"]),int(r["identified_local_markets"])) for r in csv.DictReader(f)]
assert rows==[("supermarkets",2010,1574),("supermarkets",2023,1922),("large_format",2010,911),("large_format",2023,1785)]
s=label(40,51,"Сколько рынков достигало критериев",31)
s+=label(40,88,"Дело Kroger–Albertsons. Расчёт эксперта истцов, не результат сделки.",18,"#c0cce1")
x0,step=292,.238
for n in (0,500,1000,1500,2000):
    x=x0+n*step
    s+=line(x,128,x,347,"#8198b6" if n==0 else "#42536c")+label(x,376,str(n),17,"#c0cce1","middle")
for i,(_,yr,value) in enumerate(rows):
    y=142+i*49+(12 if i>=2 else 0)
    fill="#e1ae80" if yr==2010 else "#a5dce9"
    s+=label(223,y+21,str(yr),19,"#c0cce1")
    s+=rect(x0,y,value*step,29,fill,5)+label(x0+value*step-13,y+21,f"{value:,}".replace(","," "),18,"#162233","end")
s+=label(40,183,"Супермаркеты",21)
s+=label(40,283,"Крупный формат",21)
s+=label(40,422,"Сравниваем версии критериев внутри категории, не складываем категории.",18,"#c0cce1")
s+=label(40,453,"Источник: решение окружного суда США от 10 декабря 2024 года, с. 28.",17,"#9eb1ca")
svg("E-05-fig5-kroger-local-markets.svg",484,"Число рынков по критериям 2010 и 2023 годов","Супермаркеты 1574 и 1922, крупный формат 911 и 1785. Оценки эксперта истцов, обе продуктовые группы отдельно.",s)
