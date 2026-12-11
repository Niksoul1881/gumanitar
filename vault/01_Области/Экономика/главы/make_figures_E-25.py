"""Generate E-25 explanation schematic and World Bank GDP chart."""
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

s=text(30,40,"Три механизма — три проверки",28)
s+=text(30,67,"Одно различие в выпуске не устанавливает причину",17,fill=muted)
for i,(title,mechanism,test,shade) in enumerate((
 ("Институты","Исполнение договоров","Срок и исход спора",blue),
 ("География","Издержки доступа к рынку","Цена и время доставки",amber),
 ("Культурные нормы","Ожидания и кооперация","Выбор контрагентов","#317c6f"),
)):
    y=103+i*85
    s+=rect(30,y,700,70,"#e8eef9",11)
    s+=text(50,y+30,title,19,fill=shade)+text(280,y+30,mechanism,18)
    s+=text(280,y+53,test,16,fill=muted)
write("E-25.svg","Институты, география и нормы кооперации требуют разных измерений",s,367)

with (root/"E-25-gdp-ppp-wdi.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["iso3"],int(d["year"]),float(d["gdp_per_capita_ppp_constant_2021"])) for d in csv.DictReader(file)]
assert len(rows)==70
series={key:{year:value/1000 for code,year,value in rows if code==key} for key in ("KOR","GHA")}
assert all(list(d)==list(range(1990,2025)) for d in series.values())
assert [round(series[key][year],1) for key in ("KOR","GHA") for year in (1990,2024)]==[14.4,55.1,2.8,7.1]
s=text(30,40,"Две траектории ВВП на душу",28)
s+=text(30,68,"Тыс. международных долларов 2021 года, ППС",17,fill=muted)
s+=line(102,96,124,96,blue,4)+text(134,102,"Республика Корея",17)
s+='<path d="M385 96h24" stroke="#a55523" stroke-width="4" stroke-dasharray="6 4"/>'
s+=text(419,102,"Гана",17)
x=lambda year:109+(year-1990)*16.2
y=lambda v:363-v*3.65
for tick in range(0,61,10):
    s+=line(x(1990),y(tick),x(2024),y(tick))+text(97,y(tick)+6,str(tick),16,"end",muted)
for year in (1990,2000,2010,2020,2024):
    s+=text(x(year),391,str(year),16,"middle",muted)
for key,shade,dash in (("KOR",blue,""),("GHA",amber,' stroke-dasharray="6 4"')):
    points=" ".join(f"{x(year):.1f},{y(v):.1f}" for year,v in series[key].items())
    s+=f'<polyline points="{points}" fill="none" stroke="{shade}" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"{dash}/>'
    end=series[key][2024]
    s+=dots(x(2024),y(end),4.5,shade)+text(x(2024)+11,y(end)+5,f"{end:.1f}".replace(".",","),18,fill=shade)
s+=text(30,427,"Всемирный банк, World Development Indicators, NY.GDP.PCAP.PP.KD.",16,fill=muted)
write("E-25-fig5-gdp-ppp.svg","ВВП на душу по ППС в Гане и Республике Корея, 1990–2024",s,456)
