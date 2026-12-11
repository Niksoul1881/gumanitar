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


s=label(38,51,"Кто получает деньги в каждой сделке",31)
s+=label(39,87,"Учебная облигация: номинал 1 000, погашение с купоном 1 050.",20,"#c0cce1")
rows=(("Новый выпуск","Инвестор А → эмитент","Цена размещения 1 000"),
      ("Перепродажа","Инвестор Б → инвестор А","Цена сделки 980"),
      ("Погашение","Эмитент → инвестор Б","Обещанный платёж 1 050"))
for i,(head,a,b) in enumerate(rows):
    y=124+i*83
    s+=rect(40,y,760,65,"#29405a")+label(59,y+39,head,21,("#f0c48b","#a9d8e5","#c2b9eb")[i])
    s+=label(254,y+39,a,19)+label(547,y+39,b,17)
s+=label(40,405,"Эмитент не получает цену обычной перепродажи.",20,"#c0cce1")
svg("E-09.svg",437,"Деньги на первичном и вторичном рынке","Выпуск финансирует эмитента, при перепродаже деньги получает прежний держатель.",s)

p1=lambda r:1050/(1+r)
p2=lambda r:50/(1+r)+1050/(1+r)**2
assert round(p1(.1),2)==954.55 and round(p2(.1),2)==913.22 and round(p1(.05),2)==1000 and round(p2(.05),2)==1000
xp=lambda rate:100+47.8*rate
yp=lambda price:425-1.20*(price-860)
s=label(39,51,"Цена при изменении требуемой ставки",31)
s+=label(40,88,"Учебные бумаги, купон 50 в год и номинал 1 000.",20,"#c0cce1")
for n in (0,2,4,6,8,10,12):
    xx=xp(n)
    s+=line(xx,125,xx,425,"#43546c")+label(xx,451,str(n)+"%",17,"#c0cce1","middle")
for n in (880,920,960,1000,1040,1080,1100):
    yy=yp(n)
    s+=line(xp(0),yy,xp(12),yy,"#43546c")+label(90,yy+5,str(n),17,"#c0cce1","end")
for calc,color in ((p1,"#eeb578"),(p2,"#a9d8e5")):
    pts=" ".join(f"{xp(i/10):.3f},{yp(calc(i/1000)):.3f}" for i in range(121) if yp(calc(i/1000))>=125)
    s+=f'<polyline points="{pts}" stroke="{color}" stroke-width="3" fill="none"/>'
for rate,calc,color in ((5,p1,"#eeb578"),(10,p1,"#eeb578"),(10,p2,"#a9d8e5")):
    v=calc(rate/100)
    s+=f'<circle cx="{xp(rate)}" cy="{yp(v)}" r="6" fill="{color}" stroke="#162233" stroke-width="2"/>'
s+=label(xp(5)+9,yp(1000)-11,"1 000",18,"#ecf1f8")
s+=label(687,178,"Один год",17,"#eeb578")+label(687,212,"Два года",17,"#a9d8e5")
s+=label(xp(10)+10,yp(p1(.1))-9,"954,55",17,"#eeb578")
s+=label(xp(10)+10,yp(p2(.1))+22,"913,22",17,"#a9d8e5")
s+=label(40,493,"Горизонт меняет реакцию цены. Вертикальная ось начата с 860.",19,"#c0cce1")
svg("E-09-fig3-bond-pricing.svg",525,"Цена двух облигаций при разных ставках","При 5 процентах обе стоят 1000, при 10 процентах 954,55 и 913,22 соответственно.",s)

with root.joinpath("E-09-nyfed-debt-2023q4.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["category"],float(r["outstanding_trillion_usd"])) for r in csv.DictReader(f) if r["period"]=="2023Q4"]
assert rows==[("mortgage",12.25),("auto",1.61),("student",1.60),("credit_card",1.13)]
s=label(39,51,"Из чего складывается долг домохозяйств",30)
s+=label(40,88,"США. Остатки выбранных категорий на конец 2023 года, трлн долл.",19,"#c0cce1")
x0,step=290,38.2
for n in (0,2,4,6,8,10,12):
    x=x0+n*step
    s+=line(x,128,x,371,"#8198b6" if n==0 else "#42536c")+label(x,401,str(n),17,"#c0cce1","middle")
for i,(_,value) in enumerate(rows):
    y=145+i*55
    fill=("#f0c48b","#a9d8e5","#c2b9eb","#a9d8b8")[i]
    s+=label(40,y+23,("Ипотека","Автокредиты","Студенческие кредиты","Кредитные карты")[i],20)
    s+=rect(x0,y,value*step,32,fill,5)
    s+=label(x0+value*step-12 if i==0 else x0+value*step+12,y+23,f"{value:.2f}".replace(".",","),19,"#162233" if i==0 else fill,"end" if i==0 else "start")
s+=label(40,443,"Четыре столбца не охватывают все статьи долга.",20,"#c0cce1")
s+=label(40,475,"Источник: Federal Reserve Bank of New York, отчёт за IV квартал 2023.",18,"#9eb1ca")
svg("E-09-fig5-household-debt.svg",502,"Остатки отдельных категорий долга домохозяйств США","Ипотечные 12,25; автокредиты 1,61; студенческие 1,60; кредитные карты 1,13 триллиона.",s)
