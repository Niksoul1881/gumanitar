"""Generate two qualitative diagrams for L-04 from the local scene index."""
import csv
from html import escape
from pathlib import Path

root = Path(__file__).resolve().parent
dark = "#17233a"
blue = "#245abb"
rust = "#a34f20"
muted = "#44546d"

def text(x, y, label, size=20, fill=dark):
    return f'<text x="{x}" y="{y}" font-family="system-ui,sans-serif" fill="{fill}" font-size="{size}">{escape(label)}</text>'

def rect(x,y,w,h,fill,rx=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'

def line(x,y,x1,y1,color,width=2):
    return f'<line x1="{x}" y1="{y}" x2="{x1}" y2="{y1}" stroke="{color}" stroke-width="{width}"/>'

def write(name,title,h,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{h}" viewBox="0 0 760 {h}" role="img" aria-labelledby="title"><title id="title">{escape(title)}</title>{rect(0,0,760,h,"#f8fafc",16)}{body}</svg>\n'
    (root/name).write_bytes(svg.encode())

with (root/"L-04-order.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert sorted(int(r["chronology"]) for r in rows)==sorted(int(r["reveal"]) for r in rows)==list(range(1,6))
s=text(32,44,"Две последовательности у Пушкина",28)
s+=text(32,85,"Когда произошло",23,blue)+text(429,85,"Когда мы узнаём",23,rust)
for row in rows:
    a,b=(int(row[k]) for k in ("chronology","reveal"))
    ya,yb=101+(a-1)*65,101+(b-1)*65
    special=a!=b
    s+=line(330,ya+28,422,yb+28,rust if special else "#b1bfce",3 if special else 1)
    s+=rect(32,ya,298,55,"#e8effb")+rect(422,yb,306,55,"#f7ece4")
    s+=text(46,ya+33,f"{a}. {row['label']}",18)+text(436,yb+24,f"{b}. {row['label']}",18)
    s+=text(436,yb+44,row["source"],15,muted)
s+=text(32,453,"Строки обозначают очередность, а не равные интервалы.",17,muted)
write("L-04.svg","Хронология ключевых событий и порядок их раскрытия в Станционном смотрителе",480,s)

s=text(32,45,"Встреча и содержание видения — не одно",26)
for i,(caption,body,color) in enumerate((
    ("Сцена рассказа","Скрудж встречается с духом.",blue),
    ("Внутри сцены","Дух показывает возможное будущее.",rust),
    ("Критический вопрос","Обязано ли это произойти после его выбора?",muted),
)):
    y=78+i*81
    s+=rect(32,y,695,65,"#e8effb" if i==0 else "#f7ece4" if i==1 else "#e9edf0")
    s+=text(49,y+26,caption,20,color)+text(49,y+49,body,18)
s+=text(32,345,"Разметка четвёртой части «Рождественской песни».",16,muted)
write("L-04-fig3-conditional.svg","Разница между сценой встречи с духом и возможным будущим в её видении",370,s)
