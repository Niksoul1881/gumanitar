"""Generate two qualitative diagrams for L-06 from its scene index."""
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
s=t(32,43,"От детали к проверке",30)
steps=(
 ("Деталь","Голос начинает называть учреждение."),
 ("Ожидание","Следом будет его точное название."),
 ("Сдвиг","Голос прерывается и отказывается уточнять."),
 ("Проверка","Без оговорки отсутствие названия не стало бы действием."),
)
for i,(label, val) in enumerate(steps):
    y=67+i*62
    s+=r(32,y,695,53,"#e8effb" if i%2==0 else "#f7ece4")
    s+=t(49,y+32,label,20,blue if i%2==0 else rust)
    s+=t(177,y+32,val,18)
write("L-06.svg","Четыре шага проверки стилевого эффекта в начале Шинели",328,s)
with (root/"L-06-ochumelov.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert [int(a["step"]) for a in rows]==list(range(1,7))
s=t(32,43,"Один случай, повторные решения",28)
s+=t(49,81,"Что известно Очумелову",21,blue)+t(390,81,"Что он делает или говорит",21,rust)
for i,row in enumerate(rows):
    y=96+i*55
    s+=r(32,y,696,47,"#e8effb" if i%2==0 else "#f7ece4")
    s+=t(49,y+30,row["step"]+". "+row["attribution"],17)
    s+=t(390,y+30,row["attitude"],16)
s+=t(32,448,"Очередность по рассказу. Команды не измеряют эмоции.",16,muted)
write("L-06-fig3-changes.svg","Версии о принадлежности собаки и ответные реплики Очумелова",475,s)
