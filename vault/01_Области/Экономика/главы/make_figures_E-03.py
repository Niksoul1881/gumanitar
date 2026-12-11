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


s=label(36,52,"Как разбирать сдвиг на рынке",31)
s+=label(37,88,"Каждый шаг отвечает на новый вопрос.",21,"#c0cce1")
panels=[("Рынок","Товар, место, период","#f0c48b"),("Прежняя цена","Чьи планы иные?","#a9d8e5"),("Новые кривые","Найди пересечение","#c2b9eb"),("Сравнение","Назови границу вывода","#a9d8b8")]
for i,(title,sub,col) in enumerate(panels):
    x=33+194*i
    s+=rect(x,120,181,101,"#29405a")+label(x+11,160,title,19,col)+label(x+11,197,sub,15)
    if i<3:
        s+=line(x+181,172,x+194,172)
s+=label(39,263,"Изменение наблюдения — ещё не изменение кривой.",20,"#c0cce1")
svg("E-03.svg",295,"Четыре шага сравнения рыночных равновесий","Определить рынок, сравнить планы при прежней цене, найти пересечение и проверить вывод.",s)

s=label(38,51,"Одна новая цена, два разных объёма",31)
s+=label(39,87,"Учебный рынок: P — цена, Q — упаковки в неделю.",20,"#c0cce1")
def curve(x0,pts,col,dashes=False):
    pos=[(x0+2.6*x,404-2.36*y) for x,y in pts]
    a,b=pos
    dash=' stroke-dasharray="7 6"' if dashes else ""
    return f'<path d="M {a[0]} {a[1]} L {b[0]} {b[1]}" fill="none" stroke="{col}" stroke-width="2.6"{dash}/>'
for i,x0 in enumerate((70,475)):
    s+=label(x0,128,("Спрос вырос","Предложение сократилось")[i],22)
    for n in (0,20,40,60,80,100):
        x=x0+2.6*n
        y=404-2.36*n
        s+=line(x0,y,x0+286,y,"#43546c")+label(x0-10,y+5,str(n),14,"#c0cce1","end")
        s+=line(x,144,x,404,"#43546c")+label(x,426,str(n),14,"#c0cce1","middle")
    s+=label(x0,151,"P",18,"#c0cce1")+label(x0+283,425,"Q",18,"#c0cce1")
    if i==0:
        s+=curve(x0,[(10,110),(110,10)],"#b3bbd1",True)
        s+=curve(x0,[(30,110),(110,30)],"#afe2ef")
        s+=curve(x0,[(0,0),(110,110)],"#f0c48b")
    else:
        s+=curve(x0,[(0,0),(110,110)],"#b3bbd1",True)
        s+=curve(x0,[(0,20),(90,110)],"#f0c48b")
        s+=curve(x0,[(10,110),(110,10)],"#afe2ef")
    for q,pr,col,r in ((60,60,"#b3bbd1",4),((70,50)[i],70,"#f1a08a",6)):
        s+=f'<circle cx="{x0+2.6*q}" cy="{404-2.36*pr}" r="{r}" fill="{col}" stroke="#162233" stroke-width="2"/>'
    s+=label(x0,461,("Было 60 → стало 70 упаковок","Было 60 → стало 50 упаковок")[i],17)
s+=label(40,508,"Синяя — спрос, охристая — предложение, пунктир — сдвинутая прежняя кривая.",17,"#c0cce1")
svg("E-03-fig3-coffee-shifts.svg",541,"Два сдвига с одной новой ценой","Исходные цена и объём равны 60. Новый спрос даёт 70 и 70, меньшее предложение — 70 и 50.",s)

with root.joinpath("E-03-henry-hub-2021-02.csv").open(newline="",encoding="utf-8") as f:
    rows=[(int(r["date"][-2:]),float(r["usd_per_mmbtu"]) if r["usd_per_mmbtu"] else None) for r in csv.DictReader(f)]
assert len(rows)==15 and dict(rows)[15] is None and dict(rows)[17]==23.86 and dict(rows)[12]==6.12 and dict(rows)[22]==3.16
s=label(42,52,"Спотовая цена газа в Henry Hub",32)
s+=label(42,88,"Дневные значения, 8–26 февраля 2021 года. Долларов за MMBtu.",20,"#c0cce1")
xp=lambda day:103+(day-8)*37
yp=lambda price:397-9.9*price
for n in (0,5,10,15,20,25):
    y=yp(n)
    s+=line(103,y,769,y,"#465878")+label(89,y+6,str(n),18,"#c0cce1","end")
for d in (8,12,15,17,22,26):
    x=xp(d)
    s+=line(x,129,x,397,"#42526a")+label(x,425,str(d),18,"#c0cce1","middle")
for d,v in rows:
    if v is not None:
        fill="#f3b385" if d==17 else "#a5dce9"
        s+=f'<circle cx="{xp(d)}" cy="{yp(v)}" r="{7 if d==17 else 5}" fill="{fill}" stroke="#162233" stroke-width="2"/>'
s+=label(xp(17)+14,yp(23.86)+5,"23,86",21,"#f3b385")
s+=label(xp(12)-7,yp(6.12)-15,"6,12",16,"#a5dce9","end")
s+=label(42,467,"15 февраля значения нет. Дни без точек не равны нулю.",19,"#c0cce1")
s+=label(42,500,"Источник: U.S. Energy Information Administration, дневной ряд Henry Hub.",18,"#9eb1ca")
svg("E-03-fig5-henry-hub.svg",533,"Спотовые цены Henry Hub в феврале 2021 года","Точки дневной цены с 8 по 26 февраля; 23,86 доллара отмечено 17 февраля, 15 февраля значения нет.",s)
