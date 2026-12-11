"""Generate E-12 SVG charts from the worked example and BLS December releases."""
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

s=text(30,41,"Меньшая ступень, более высокий уровень",27)
s+=text(30,69,"Учебный индекс, исходный уровень 100",17,fill=muted)
y=lambda v: 320-(v-95)*9
for tick in (95,100,105,110,115,120):
    s+=line(94,y(tick),686,y(tick))+text(81,y(tick)+6,str(tick),16,"end",muted)
xs=(130,370,610)
vs=(100,110,115.5)
s+='<polyline points="'+ " ".join(f"{x},{y(v)}" for x,v in zip(xs,vs)) +'" fill="none" stroke="#245abb" stroke-width="4"/>'
for i,(x,v) in enumerate(zip(xs,vs)):
    s+=dots(x,y(v),7,blue)+text(x,y(v)-15,f"{v:g}".replace(".",","),19,"middle")+text(x,349,f"Период {i}",17,"middle",muted)
s+=text(237,242,"+10%",21,"middle",amber)+text(504,159,"+5%",21,"middle",amber)
s+=text(30,390,"Ось начинается с 95. Пункты индекса и проценты — разные шкалы.",16,fill=muted)
write("E-12.svg","Учебный ценовой индекс растёт со 100 до 115,5 при замедлении темпа",s,414)

with (root/"E-12-bls-cpiu-december.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(d["year"],float(d["index_nsa"]),float(d["change_12m_pct"])) for d in csv.DictReader(file)]
assert rows==[("2021",278.802,7.0),("2022",296.797,6.5),("2023",306.746,3.4)]
assert [(round((b[1]/a[1]-1)*100,1),b[2]) for a,b in zip(rows,rows[1:])]==[(6.5,6.5),(3.4,3.4)]
assert round((rows[-1][1]/rows[0][1]-1)*100,1)==10.0
assert round(1.03/1.05*100-100,1)==-1.9
s=text(30,40,"США. Цены всё выше, годовой рост медленнее",27)
s+=text(30,66,"CPI-U, декабрьские наблюдения без сезонной корректировки",17,fill=muted)
s+=text(90,109,"Уровень индекса",18,fill=blue)+text(90,314,"Темп за предыдущие 12 месяцев, %",18,fill=amber)
yidx=lambda v:242-(v-270)*2.65
ypct=lambda v:477-v*17.0
for tick in (270,290,310):
    s+=line(90,yidx(tick),685,yidx(tick))+text(78,yidx(tick)+6,str(tick),16,"end",muted)
for tick in (0,4,8):
    s+=line(90,ypct(tick),685,ypct(tick))+text(78,ypct(tick)+6,str(tick),16,"end",muted)
xs=(151,386,622)
s+='<polyline points="'+" ".join(f"{x},{yidx(v):.1f}" for x,(_,v,_) in zip(xs,rows))+'" fill="none" stroke="#245abb" stroke-width="4"/>'
for x,(year,v,p) in zip(xs,rows):
    s+=dots(x,yidx(v),7,blue)+text(x,yidx(v)-12,f"{v:.3f}".replace(".",","),18,"middle")
    s+=rect(x-34,ypct(p),68,477-ypct(p),amber,4)+text(x,ypct(p)-9,f"{p:.1f}".replace(".",",")+"%",18,"middle")
    s+=text(x,504,year,18,"middle",muted)
s+=text(30,547,"Источник: BLS, три декабрьских выпуска. Уровень показан от 270.",16,fill=muted)
write("E-12-fig4-bls-level-and-rate.svg","Три декабрьских уровня CPI-U и отдельная шкала годовых темпов",s,570)

s=text(30,41,"Декабрь 2022. Три правильных подписи",27)
for i,(name,desc,value) in enumerate((("Последний месяц","К ноябрю, с сезонной корректировкой","−0,1%"),("Последний месяц","К ноябрю, без сезонной корректировки","−0,3%"),("Последние 12 месяцев","К декабрю 2021, без сезонной корректировки","+6,5%"))):
    y=73+i*90
    s+=rect(30,y,700,76,"#e8eef9",11)+text(54,y+28,name,20)+text(54,y+55,desc,17,fill=muted)+text(702,y+46,value,25,"end",blue)
s+=text(30,372,"Источник: BLS, исторический выпуск от 12 января 2023 года.",16,fill=muted)
write("E-12-fig5-bls-periods.svg","Три разных сравнения CPI-U в декабрьском выпуске BLS",s,397)
