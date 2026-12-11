"""Generate E-19 SVG charts from the examples and OECD demographic series."""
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

s=text(30,40,"Те же пенсии, меньше плательщиков",28)
s+=text(30,68,"Учебный взнос на одного, без других поступлений",17,fill=muted)
for i,(people,amount) in enumerate(((100,20),(80,25))):
    y=116+i*94
    s+=text(30,y+31,f"{people} плательщиков",19)+rect(237,y,amount*17,44,blue if i==0 else amber,4)
    s+=text(251+amount*17,y+31,str(amount),20)
s+=text(30,349,"40 получателей × 50 = 2 000 единиц выплат за период в обоих случаях.",17,fill=muted)
write("E-19.svg","При 100 плательщиках взнос 20, при 80 — 25 при той же сумме 2 000",s,377)

s=text(30,40,"Как взносы и доходность меняют баланс",27)
s+=text(30,68,"Номинальные денежные единицы, учебный пример",17,fill=muted)
for i,(date,val,note) in enumerate((("Начало","100","Исходный остаток"),("Конец года 1","115","100 + 5 + 10"),("Конец года 2","130,75","115 + 5,75 + 10"))):
    x=26+242*i
    s+=rect(x,105,227,144,"#e8eef9",11)+text(x+113,142,date,19,"middle",blue)
    s+=text(x+113,186,val,29,"middle")+text(x+113,223,note,17,"middle",muted)
s+=text(30,304,"Доходность 5% за год. Взнос 10 поступает только в конце каждого года.",17,fill=muted)
write("E-19-fig2-funded-balance.svg","Накопительный остаток 100, 115 и 130,75 с двумя взносами по 10",s,332)

with (root/"E-19-oecd-age-ratio-2025.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["year"],float(d["people_65p_per_100_age_20_64"]),d["status"]) for d in csv.DictReader(file)]
assert rows==[("2024",32.6,"estimate"),("2054",55.2,"projection"),("2084",67.7,"projection")]
assert 40*50/80==25 and 80*125*.2==2000
assert round((100*1.05+10)*1.05+10,2)==130.75
s=text(30,40,"Возрастное отношение растёт в проекции",28)
s+=text(30,68,"ОЭСР: люди 65+ на 100 человек в возрасте 20–64 лет",17,fill=muted)
y=lambda v:329-v*3.1
for tick in (0,20,40,60,80):
    s+=line(88,y(tick),686,y(tick))+text(76,y(tick)+6,str(tick),16,"end",muted)
for i,(year,v,status) in enumerate(rows):
    x=143+190*i
    shade=amber if status=="projection" else blue
    if status=="projection":
        s+=f'<rect x="{x}" y="{y(v)}" width="93" height="{329-y(v)}" rx="4" fill="#fae9db" stroke="{shade}" stroke-width="2" stroke-dasharray="6 4"/>'
    else:
        s+=rect(x,y(v),93,329-y(v),shade,4)
    s+=text(x+46,y(v)-11,f"{v:.1f}".replace(".",","),20,"middle",shade)
    s+=text(x+46,359,year,18,"middle")
    s+=text(x+46,384,"проекция" if status=="projection" else "оценка",16,"middle",muted)
s+=text(30,428,"Источник: Pensions at a Glance 2025. Это возраст, не взносы и выплаты.",16,fill=muted)
write("E-19-fig5-oecd-age-ratio.svg","Возрастное отношение ОЭСР 32,6 в 2024 и проекции 55,2 и 67,7",s,451)
