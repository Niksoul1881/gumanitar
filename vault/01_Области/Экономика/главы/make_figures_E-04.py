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


s=label(38,51,"Как можно организовать один отчёт",31)
s+=label(39,87,"Три способа дают один результат, но требуют разной координации.",18,"#c0cce1")
panels=[("Разовый заказ","Поиск и приёмка","#f0c48b"),("Долгий договор","Настройка и условия","#a9d8e5"),("Своя команда","Запуск и очередь","#c2b9eb")]
for i,(title,sub,col) in enumerate(panels):
    x=39+i*259
    s+=rect(x,120,244,103,"#29405a")+label(x+13,162,title,21,col)+label(x+13,197,sub,17)
s+=label(39,261,"Сравниваем качество, период и стоимость изменений.",20,"#c0cce1")
svg("E-04.svg",292,"Три способа организовать работу","Разовая сделка, длительное соглашение и внутренняя организация.",s)

xp=lambda n:100+43*n
yp=lambda c:413-.34*c
s=label(39,51,"Когда выгоднее поменять способ",31)+label(40,84,"Учебные затраты на сопоставимые отчёты, условные единицы.",20,"#c0cce1")
for n in (0,2,4,6,8,10,12):
    xx=xp(n)
    s+=line(xx,123,xx,413,"#43546c")+label(xx,440,str(n),17,"#c0cce1","middle")
for c in (0,120,240,360,480,600,720):
    yy=yp(c)
    s+=line(xp(0),yy,xp(12),yy,"#43546c")+label(90,yy+5,str(c),16,"#c0cce1","end")
for (fixed,rate,color,legend),row_y in zip(((0,60,"#efbb82","Разовый: 60n"),(50,45,"#a5e0eb","Договор: 50 + 45n"),(180,30,"#d4bdf1","Внутри: 180 + 30n")),(155,199,243)):
    s+=line(xp(0),yp(fixed),xp(12),yp(fixed+rate*12),color)
    s+=label(621,row_y,legend,17,color)
for n,c in ((2,120),(6,320),(12,540)):
    s+=f'<circle cx="{xp(n)}" cy="{yp(c)}" r="6" fill="#ecf1f8" stroke="#162233" stroke-width="2"/>'
s+=label(621,393,"n — число отчётов",17,"#c0cce1")
s+=label(40,479,"Минимум: разовый 1–3, договор 4–8, внутри от 9.",20,"#c0cce1")
svg("E-04-fig3-make-or-buy.svg",510,"Учебные затраты на три способа","До 3 отчётов минимален разовый заказ, от 4 до 8 договор, от 9 внутренняя работа.",s)

with root.joinpath("E-04-fisher-body-ownership.csv").open(newline="",encoding="utf-8") as f:
    rows=[(int(r["year"]),int(r["gm_equity_percent"])) for r in csv.DictReader(f)]
assert rows==[(1919,60),(1926,100)] and rows[1][1]-rows[0][1]==40
s=label(39,51,"Доля GM в Fisher Body после сделок",32)
s+=label(40,88,"Две даты в источниках. Доля капитала, не мера управления.",20,"#c0cce1")
x0,step=180,5.75
for n in (0,20,40,60,80,100):
    x=x0+n*step
    s+=line(x,128,x,291,"#8198b6" if n==0 else "#42536c")+label(x,323,str(n)+"%",18,"#c0cce1","middle")
for i,(year,v) in enumerate(rows):
    y=153+i*78
    fill=("#f0c48b","#a9d8e5")[i]
    s+=label(40,y+28,str(year),23)
    s+=rect(x0,y,v*step,41,fill,5)+label(x0+v*step-14,y+28,str(v)+"%",22,"#162233","end")
s+=label(40,370,"В 1926 году куплена оставшаяся доля — 40%.",20,"#c0cce1")
s+=label(40,405,"Источники: Coase; Casadesus-Masanell и Spulber, JLE, 2000.",18,"#9eb1ca")
svg("E-04-fig5-fisher-body.svg",437,"Доля General Motors в Fisher Body в две даты","60 процентов после покупки в 1919 году и 100 после покупки оставшихся 40 процентов в 1926 году.",s)
