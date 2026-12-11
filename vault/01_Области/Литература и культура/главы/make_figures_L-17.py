"""Generate the Pushkin stress and line-break teaching diagrams."""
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
with (root/"L-17-iamb.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert [int(a["position"]) for a in rows if a["strong"]=="1"]==[2,4,6,8]
s=t(32,43,"Девять слогов, четыре ямбические стопы",27)
for i,row in enumerate(rows):
    x=33+i*77
    strong=row["strong"]=="1"
    s+=r(x,100,66,72,"#dbe8ff" if strong else "#f0ece9",8)
    s+=t(x+19,137,row["syllable"],17,blue if strong else muted)+t(x+28,159,row["position"],15,muted)
for i in range(4):
    x=33+i*154
    s+=r(x,186,143,6,"#245abb",3)+t(x+24,218,f"Стопа {i+1}",16,blue)
s+=t(622,218,"Окончание",15,rust)
s+=t(32,264,"Сильные места: 2, 4, 6, 8. Девятый слог безударен.",16,muted)
write("L-17.svg","Разметка девяти слогов первой строки Зимнего утра",296,s)
s=t(32,43,"Строка завершилась, фраза продолжается",26)
for i,(label,val) in enumerate((
 ("Первая строка","Появляется пространство под небом."),
 ("Вторая строка","Появляется образ ковров."),
 ("Третья строка","Становится ясно, что это лежащий снег."),
)):
    y=72+i*64
    s+=r(32,y,696,52,"#f7ece4" if i==2 else "#e8effb")
    s+=t(49,y+32,label,18,rust if i==2 else blue)
    s+=t(300,y+32,val,16)
s+=t(32,288,"Первые три строки третьей строфы «Зимнего утра».",16,muted)
write("L-17-fig3-lines.svg","Три стиховые строки и позднее появление грамматической основы",315,s)
