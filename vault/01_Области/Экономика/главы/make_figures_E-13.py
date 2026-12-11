"""Generate E-13 charts from the example and the archived April 2020 BLS tables."""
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

s=text(30,40,"Занятых столько же, безработица ниже",28)
s+=text(30,68,"Два снимка одного условного города, человек",17,fill=muted)
for i,(label,parts,u) in enumerate((("В начале",(90,10,20),"10,0%"),("Через месяц",(90,5,25),"5,3%"))):
    y=128+i*106
    s+=text(42,y-12,label,20)
    x=42
    for value,shade in zip(parts,(blue,amber,muted)):
        width=value*5.6
        s+=rect(x,y,width,47,shade)+text(x+width/2,y+30,str(value),17,"middle","#fff")
        x+=width
    s+=text(42,y+71,"Безработица: "+u,17,fill=muted)
for x,shade,label in ((42,blue,"Заняты"),(210,amber,"Безработны"),(416,muted,"Вне рабочей силы")):
    s+=rect(x,349,19,17,shade,2)+text(x+29,364,label,17)
s+=text(42,407,"Пять человек вышли из поиска, а новых занятых не появилось.",17,fill=muted)
write("E-13.svg","Число занятых 90, пять безработных перестают искать работу",s,432)

with (root/"E-13-bls-cps-apr2020-vintage.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[tuple(float(d[k]) for k in ("u3_pct","u6_pct","participation_pct","employment_population_pct")) for d in csv.DictReader(file)]
assert rows==[(3.5,7.0,63.4,61.1),(4.4,8.7,62.7,60.0),(14.7,22.8,60.2,51.3)]
assert round(5/95*100,1)==5.3 and round(20/102*100,1)==19.6
assert round(rows[2][0]-rows[1][0],1)==10.3
assert round(rows[2][3]-rows[1][3],1)==-8.7

def series_chart(title,subtitle,keys,lower,upper,ticks,legend,filename,description,credit):
    b=text(30,41,title,28)+text(30,68,subtitle,17,fill=muted)
    y=lambda v: 332-(v-lower)*216/(upper-lower)
    for tick in ticks:
        b+=line(88,y(tick),686,y(tick))+text(76,y(tick)+6,str(tick),16,"end",muted)
    xs=(139,378,622)
    for j,key in enumerate(keys):
        color=(blue,amber)[j]
        pts=[(x,y(row[key]),row[key]) for x,row in zip(xs,rows)]
        b+='<polyline points="'+" ".join(f"{x},{v:.1f}" for x,v,_ in pts)+f'" fill="none" stroke="{color}" stroke-width="4"/>'
        for x,v,val in pts:
            b+=dots(x,v,7,color)+text(x,v+(25 if (key==0 or key==3) else -13),f"{val:.1f}".replace(".",","),18,"middle",color)
    for x,label in zip(xs,("февраль","март","апрель")):
        b+=text(x,365,label,17,"middle",muted)
    for x,c,lbl in zip((86,380),(blue,amber),legend):
        b+=rect(x,390,19,17,c,2)+text(x+29,405,lbl,17)
    b+=text(30,450,credit,16,fill=muted)
    write(filename,description,b,473)

series_chart("Безработица и недоиспользование труда","США, февраль–апрель 2020, сезонная корректировка, %",
             (0,1),0,25,(0,5,10,15,20,25),("U-3, безработица","U-6, широкий показатель"),
             "E-13-fig4-bls-u3-u6.svg","США, U-3 растёт с 3,5 до 14,7%, U-6 с 7,0 до 22,8%",
             "Источник: BLS, архивный выпуск об апреле 2020 года, таблица A-15.")
series_chart("Участие и занятость упали одновременно","США, февраль–апрель 2020, % населения обследования",
             (2,3),48,65,(48,52,56,60,64),("Участие","Доля занятых"),
             "E-13-fig5-bls-participation.svg","США, участие 63,4 → 60,2%, доля занятых 61,1 → 51,3%",
             "Источник: BLS, выпуск об апреле 2020, A-1. Ось начинается с 48%.")
