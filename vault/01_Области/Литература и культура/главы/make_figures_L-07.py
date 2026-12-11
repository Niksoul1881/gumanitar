"""Generate two diagrams for L-07 from an annotated scene index."""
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
s=t(32,43,"От поля страницы к проверяемому тезису",28)
rows=[
 ("Место","Где именно меняется ожидание?"),
 ("Вопрос","Что вызывает сдвиг или остаётся неясным?"),
 ("Версия","Как деталь поддерживает объяснение?"),
 ("Проверка","Помогает ли соседняя сцена или возражение?"),
 ("Граница","О чём эти данные ещё не говорят?"),
]
for i,(label,val) in enumerate(rows):
    y=67+i*59
    s+=r(32,y,695,48,"#e8effb" if i%2==0 else "#f7ece4")
    s+=t(49,y+30,label,20,blue if i%2==0 else rust)
    s+=t(190,y+30,val,18)
write("L-07.svg","Пять шагов медленного чтения",380,s)
with (root/"L-07-student.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert [int(a["step"]) for a in rows]==list(range(1,6))
s=t(32,43,"Два огня и одна холодная ночь",27)
for i,row in enumerate(rows):
    y=70+i*59
    s+=r(32,y,696,49,"#f7ece4" if i==2 else "#e8effb")
    s+=t(49,y+31,row["step"]+". "+row["place"],18,blue)
    s+=t(321,y+31,row["observation"],17)
s+=t(32,393,"Третья строка относится к рассказу Ивана внутри сцены.",16,muted)
write("L-07-fig3-student.svg","Очередность мест, наблюдений и пересказа в Студенте",420,s)
