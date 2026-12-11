"""Generate historical and comparative reader diagrams for L-09."""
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
s=t(32,43,"Греческие тексты и их анализ",29)
for i,(label,val) in enumerate((
 ("VIII–VII века до н. э.","Приблизительная эпоха гомеровского эпоса."),
 ("V век до н. э.","Трагедия Софокла в классических Афинах."),
 ("IV век до н. э.","Аристотель анализирует эпос и трагедию."),
)):
    y=67+i*78
    s+=r(32,y,695,64,"#e8effb" if i%2==0 else "#f7ece4")
    s+=t(49,y+26,label,21,blue if i%2==0 else rust)
    s+=t(49,y+49,val,17)
s+=t(32,319,"Очередность эпох. Промежутки на схеме не пропорциональны.",16,muted)
write("L-09.svg","Широкая историческая последовательность Гомер, Софокл, Аристотель",346,s)
with (root/"L-09-evidence.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert [int(a["step"]) for a in rows]==list(range(1,5))
s=t(32,43,"Два пути от сомнения к знанию",28)
s+=t(50,84,"Пенелопа",21,blue)+t(395,84,"Эдип",21,rust)
for i,row in enumerate(rows):
    y=101+i*59
    s+=r(32,y,696,49,"#e8effb" if i%2==0 else "#f7ece4")
    s+=t(50,y+30,row["step"]+". "+row["penelope"],16)
    s+=t(395,y+30,row["step"]+". "+row["oedipus"],16)
s+=t(32,371,"Шаги показывают чтение сцен, а не строгие соответствия.",16,muted)
write("L-09-fig4-evidence.svg","Две последовательности раскрытия знания в Одиссее и Царе Эдипе",398,s)
