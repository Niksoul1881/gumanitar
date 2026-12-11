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


s=label(39,53,"Третья сторона за пределами сделки",32)
s+=rect(40,103,360,61,"#29405a")+rect(440,103,360,61,"#29405a")
s+=label(58,142,"Магазин и перевозчик",22)+label(458,142,"Покупатель получает заказ",22)
s+=line(401,134,439,134)+line(431,128,439,134)+line(431,140,439,134)
s+=line(220,165,220,210)+line(220,210,239,210)+line(239,210,239,234)
s+=rect(40,234,760,71,"#384253")+label(59,278,"Соседи слышат шум, которого нет в накладной",23,"#f0c48b")
s+=label(40,351,"Доставка может быть полезна. Проверяй добавочные пользу и вред.",19,"#c0cce1")
svg("E-02.svg",380,"Доставка и внешний шум","Покупатель и перевозчик заключают сделку, а часть последствий получают соседи.",s)

xp=lambda q:100+34*q
yp=lambda m:402-8.6*m
s=label(40,50,"Почему общественный объём меньше",31)
s+=label(40,83,"Учебный рынок. Цены и добавочные издержки в условных единицах.",19,"#c0cce1")
for k in (0,8,12,16,20,24,28,32):
    yy=yp(k)
    s+=line(xp(0),yy,xp(15),yy,"#3d4d66")+label(86,yy+6,str(k),16,"#c0cce1","end")
for q in range(0,16,4):
    xx=xp(q)
    s+=line(xx,109,xx,402,"#3d4d66")+label(xx,427,str(q),17,"#c0cce1","middle")
s+=line(xp(0),109,xp(0),402,"#8799b4")+line(xp(0),402,xp(15),402,"#8799b4")
s+=f'<path d="M {xp(8)} {yp(20)} L {xp(12)} {yp(16)} L {xp(12)} {yp(24)} Z" fill="#df8366" fill-opacity=".41"/>'
s+=line(xp(8),yp(20),xp(8),402,"#eab485")+line(xp(12),yp(24),xp(12),402,"#bd7f72")
for (a,b,col) in ((28,13,"#afe2ef"),(4,19,"#f0c48b"),(12,27,"#d4aff3")):
    s+=line(xp(0),yp(a),xp(15),yp(b),col)
for q,v,c in ((8,20,"#d4aff3"),(12,16,"#f0c48b")):
    s+=f'<circle cx="{xp(q)}" cy="{yp(v)}" r="6" fill="{c}" stroke="#162233" stroke-width="2"/>'
for i,(txt,col) in enumerate((("Выгода 28 − Q","#afe2ef"),("Частные 4 + Q","#f0c48b"),("Общественные","#d4aff3"),("12 + Q","#d4aff3"))):
    s+=label(630,146+i*32,txt,17,col)
s+=label(630,303,"Q = 8: общество",16)+label(630,335,"Q = 12: рынок",16)
s+=label(40,465,"Площадь между кривыми у Q от 8 до 12 = 16 единиц.",20,"#c0cce1")
svg("E-02-fig3-delivery-model.svg",496,"Рынок ночных доставок с внешним ущербом","Рынок выбирает 12 доставок, а общественная граница проходит через 8. Потери последних четырёх равны 16.",s)

with root.joinpath("E-02-epa-so2-index.csv").open(newline="",encoding="utf-8") as f:
    rows=[(int(r["year"]),int(r["emissions_index_1990_equals_100"]),r["approximate"]) for r in csv.DictReader(f) if r["scope"]=="ARP_or_CSAPR_SO2"]
assert rows==[(1990,100,"false"),(2023,4,"true")]
s=label(40,50,"Годовые выбросы диоксида серы",32)
s+=label(40,87,"США. Источники в программах ARP или CSAPR по SO₂.",21,"#c0cce1")
x0,step=177,5.9
for n in (0,25,50,75,100):
    x=x0+n*step
    s+=line(x,128,x,291,"#8198b6" if n==0 else "#42536c")+label(x,323,str(n),18,"#c0cce1","middle")
for i,(year,v,approx) in enumerate(rows):
    y=153+i*78
    fill=("#f0c48b","#a9d8e5")[i]
    s+=label(40,y+28,str(year),23)
    s+=rect(x0,y,v*step,41,fill,5)
    s+=label(x0+v*step-14 if i==0 else x0+v*step+12,y+28,str(v) if i==0 else "≈ "+str(v),22,"#162233" if i==0 else "#a9d8e5","end" if i==0 else "start")
s+=label(40,370,"Индекс, 1990 = 100. Снижение примерно на 96%.",20,"#c0cce1")
s+=label(40,402,"Источник: EPA, Power Sector Programs, раздел SO₂ Emission Trends.",17,"#9eb1ca")
svg("E-02-fig5-epa-so2.svg",434,"Выбросы SO₂ в пересчёте на уровень 1990 года","Индекс 100 для 1990 года и примерно 4 для 2023 года, источники программ EPA.",s)
