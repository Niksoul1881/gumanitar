"""Generate the L-11 timeline and a labelled comparison of narrative prices."""
import csv
from html import escape
from pathlib import Path
root=Path(__file__).resolve().parent
dark="#17233a"
blue="#245abb"
rust="#a34f20"
muted="#44546d"
def t(x,y,label,size=20,color=dark):
    return f'<text x="{x}" y="{y}" font-family="system-ui,sans-serif" fill="{color}" font-size="{size}">{escape(label)}</text>'
def r(x,y,w,h,fill,rx=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'
def write(name,title,h,s):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{h}" viewBox="0 0 760 {h}" role="img" aria-labelledby="visual-title"><title id="visual-title">{escape(title)}</title>{r(0,0,760,h,"#f8fafc",16)}{s}</svg>\n'
    (root/name).write_bytes(svg.encode())
s=t(32,43,"Три романа и их первые публикации",29)
rows=(
 ("Отец Горио","1834–1835 — выпуски · 1835 — книга"),
 ("Тяжёлые времена","1854 — журнал и первое книжное издание"),
 ("Анна Каренина","1875–1877 — журнал · 1878 — полный роман в трёх томах"),
)
for i,(label,val) in enumerate(rows):
    y=67+i*78
    s+=r(32,y,695,64,"#e8effb" if i%2==0 else "#f7ece4")
    s+=t(49,y+26,label,21,blue if i%2==0 else rust)
    s+=t(49,y+49,val,17)
s+=t(32,320,"Восьмая часть «Анны Карениной» вышла отдельно в 1877 году.",16,muted)
write("L-11.svg","Книжная и журнальная публикация трёх романов XIX века",346,s)
with (root/"L-11-goriot.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert [int(a["annual_if_constant"]) for a in rows]==[1200,45*12]
s=t(32,43,"Две ставки за пансион Горио",28)
s+=t(32,73,"Франков за год, вторая строка — условный пересчёт",17,muted)
for i,row in enumerate(rows):
    y=103+i*94
    value=int(row["annual_if_constant"])
    width=round(value*500/1200)
    s+=t(45,y+22,row["label"],18)
    s+=r(45,y+34,width,19,blue if i==0 else rust,4)
    s+=t(55+width,y+51,str(value),17)
    s+=t(45,y+74,row["amount"]+" "+row["unit"]+(" × 12 месяцев" if i else ""),16,muted)
s+=t(32,309,"Литературные числа. Комнаты и условия меняются.",16,muted)
write("L-11-fig2-goriot.svg","1200 франков в год и поздняя месячная ставка Горио, условно пересчитанная на год",334,s)
