from pathlib import Path
from html import escape
from datetime import date
from decimal import Decimal
import csv

root = Path(__file__).resolve().parent
def put(name, height, title, inside):
    img = f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img"><title>{title}</title><rect width="840" height="{height}" rx="18" fill="#162233"/><g font-family="system-ui, sans-serif">{inside}</g></svg>'
    root.joinpath(name).write_text(img+"\n", encoding="utf-8")

def t(x,y,label,size=23,color="#ecf1f8",extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{escape(label)}</text>'

def rect(x,y,w,h,fill,rx=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'

def line(a,b,c,d, color="#aebfd8", width=2):
    return f'<path d="M {a} {b} L {c} {d}" fill="none" stroke="{color}" stroke-width="{width}"/>'

s=t(420,56,"Один смысл, три входа",33,extra='text-anchor="middle"')
s+=rect(96,83,648,100,"#25364a")+t(420,121,"Что сохраняется",24,"#a8d7e8",'text-anchor="middle"')
s+=t(420,156,"Тезис · опора · граница · следующий шаг",26,extra='text-anchor="middle"')
for i,(head,sub,color) in enumerate((
    ("Друг","Общий фон","#f3ab7c"),
    ("Оппонент","Сильный вопрос","#e3d592"),
    ("Зал","Нужный контекст","#95cde4"),
)):
    x=42+i*260
    mid=x+115
    s+=line(420,183,420,211)+line(420,211,mid,211)+line(mid,211,mid,237)
    s+=rect(x,236,230,109,"#25364a")+t(mid,280,head,29,color,'text-anchor="middle"')
    s+=t(mid,319,sub,21,extra='text-anchor="middle"')
put("R-10.svg",377,"Тезис, опора, граница, шаг: три способа войти в один смысл",s)

with root.joinpath("R-10-ons-gdp-vintages.csv").open(newline="",encoding="utf-8") as f:
    rows=[(date.fromisoformat(r["release_date"]),r["observed_quarter"],Decimal(r["quarter_on_quarter_real_gdp_pct"])) for r in csv.DictReader(f)]
assert rows==[(date(2024,5,10),"2024-Q1",Decimal("0.6")),(date(2024,6,28),"2024-Q1",Decimal("0.7"))]
s=t(40,56,"Рост реального ВВП Великобритании",31)+t(40,91,"I квартал 2024 к предыдущему, две даты публикации",22,"#abbad1")
x0=275
scale=540
for i in range(5):
    val=i/5
    x=x0+scale*val
    label=f"{val:g}".replace(".",",")+" %"
    s+=line(x,128,x,291,"#40516d",1)+t(x,319,label,20,"#c0cce1",'text-anchor="middle"')
for i,(_,_,share) in enumerate(rows):
    y=153+78*i
    color=("#e1c582","#95cde4")[i]
    s+=t(40,y+27,("10 мая 2024","28 июня 2024")[i],23)
    w=float(share)*scale
    s+=rect(x0,y,w,45,color,5)+t(x0+w+11,y+30,str(share).replace(".",",")+" %",22,color)
    s+=t(40,y+54,("Первая оценка","Уточнённая оценка")[i],19,"#aebfd8")
s+=t(40,366,"Две версии одной оценки. Источник: ONS, OGL v3.0.",22,"#abbad1")
put("R-10-fig5-gdp-vintages.svg",402,"Рост реального ВВП Великобритании за I квартал 2024: сравнение двух выпусков ONS",s)
