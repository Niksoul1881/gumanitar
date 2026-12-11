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


with root.joinpath("E-01-atus-worked-days.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["day_type"],float(r["hours_on_days_worked"]),int(r["percent_who_worked"])) for r in csv.DictReader(f) if r["year"]=="2024"]
assert rows==[("weekday",8.4,87),("weekend_or_holiday",5.6,29)]
assert round(rows[0][1]-rows[1][1],1)==2.8
s=label(40,50,"Сколько работали в дни с работой",32)
s+=label(40,87,"США, 2024. Занятые полный день. Часов на отработанный день.",20,"#c0cce1")
x0,step=224,55
for n in (0,2,4,6,8,10):
    x=x0+n*step
    s+=line(x,128,x,291,"#8198b6" if n==0 else "#42536c")+label(x,323,str(n),18,"#c0cce1","middle")
for i,(_,hours,_) in enumerate(rows):
    y=153+i*78
    fill=("#f0c48b","#a9d8e5")[i]
    if i:
        s+=label(40,y+17,"Выходной",21)+label(40,y+42,"или праздник",18)
    else:
        s+=label(40,y+28,"Будний день",22)
    s+=rect(x0,y,hours*step,41,fill,5)+label(x0+hours*step-14,y+28,str(hours).replace(".",","),22,"#162233","end")
s+=label(40,368,"Дни без работы не вошли в эти два средних.",20,"#c0cce1")
s+=label(40,401,"Источник: Bureau of Labor Statistics, ATUS 2024, таблица 4.",18,"#9eb1ca")
svg("E-01-fig5-atus-worked-days.svg",433,"Средние часы на отработанный будний и выходной день","8,4 часа в будни и 5,6 в субботы, воскресенья и праздники, среди работавших в соответствующем дне.",s)
