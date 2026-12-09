from pathlib import Path
p=Path(__file__).resolve().parent
def x(year):
    return 62+(44-year)*27.8
w,h=820,335
txt=[]
def t(xp,y,label,size=14,weight=400,align="start",fill="#282723"):
    txt.append(f'<text x="{xp:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" text-anchor="{align}" fill="{fill}">{label}</text>')
def line(x1,y1,x2,y2,stroke="#9e8d75",width=1.5):
    txt.append(f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" stroke="{stroke}" stroke-width="{width:g}" fill="none"/>')
t(28,38,"Поздняя республика и оформление принципата",23,700)
t(28,64,"Одна шкала, несколько разных исторических перемен",14,400,fill="#645b4e")
axis=174
line(x(44),axis,x(19),axis,"#b2a08a",2)
for year in [44,40,35,30,25,20,19]:
    line(x(year),axis-5,x(year),axis+5)
for year,dx in [(44,0),(40,0),(35,0),(30,0),(25,0),(20,-6),(19,5)]:
    t(x(year)+dx,axis+25,str(year),12,400,"middle","#645b4e")
for year,yp,anchor,dx,l1,l2 in [
(44,110,"start",0,"44 · убит Цезарь","Не прекращение всех старых органов"),
(31,110,"end",-11,"31 · Акций","Военный итог"),
(30,242,"end",-6,"30 · присоединение Египта","Изменение территории и управления"),
(27,128,"start",12,"27 · имя Август","Политическое оформление"),
(23,242,"end",118,"23 · новая комбинация полномочий","Вместо ежегодного консульства"),
(19,80,"end",0,"20–19 · ауреус из коллекции Met","Монета, не новая должность"),
]:
    xp=x(year)
    if year!=19:
        line(xp,axis,xp,yp+25 if yp<axis else yp-20,"#17645d",1.5)
        txt.append(f'<circle cx="{xp:g}" cy="{axis}" r="4" fill="#17645d"/>')
    else:
        line(x(20),axis-8,x(19),axis-8,"#88612c",3)
        line(x(19),axis-8,x(19),yp+23,"#88612c",1.5)
    t(xp+dx,yp,l1,14,700,anchor)
    t(xp+dx,yp+19,l2,12,400,anchor,"#62594e")
t(28,308,"Все даты — до н. э. Расстояния на оси пропорциональны числу лет.",12,400,fill="#645b4e")
title="Поздняя республика и оформление принципата, 44–19 годы до нашей эры"
desc="44 — убит Цезарь, 31 — Акций, 30 — присоединение Египта, 27 — имя Август, 23 — новое сочетание полномочий, 20–19 — ауреус. Ось пропорциональна времени."
body="\n".join(txt)
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">\n<title id="t">{title}</title><desc id="d">{desc}</desc>\n<rect width="{w}" height="{h}" rx="16" fill="#faf6ec"/>\n<g font-family="system-ui,sans-serif">\n{body}\n</g>\n</svg>\n'
(p/"H-07.svg").write_text(svg,encoding="utf-8",newline="\n")
