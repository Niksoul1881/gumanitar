"""Generate two qualitative diagrams for L-08 from its edition index."""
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
s=t(32,43,"Сначала проверь, есть ли спор",29)
for i,(label,val) in enumerate((
 ("Один вопрос","Сравниваем два ответа или два разных предмета?"),
 ("Общий материал","В обеих версиях есть и трудное место."),
 ("Различающий тест","Что ослабит одну версию, но не другую?"),
 ("Итог","Выбрать, оставить вопрос открытым или развести тезисы."),
)):
    y=67+i*62
    s+=r(32,y,695,53,"#e8effb" if i%2==0 else "#f7ece4")
    s+=t(49,y+32,label,20,blue if i%2==0 else rust)
    s+=t(274,y+32,val,16)
write("L-08.svg","Четыре шага проверки конкурирующих интерпретаций",331,s)
with (root/"L-08-editions.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert len(rows)==4
s=t(32,43,"Один сюжет встречи, разные повороты",27)
s+=t(49,83,"Ранний вариант",21,blue)+t(397,83,"Окончательный текст",21,rust)
for i,row in enumerate(rows):
    y=99+i*61
    s+=r(32,y,696,53,"#e8effb" if i%2==0 else "#f7ece4")
    s+=t(49,y+32,row["early"],16)
    s+=t(397,y+32,row["final"],16)
s+=t(32,373,"По двум редакциям «Толстого и тонкого». Порядок реплик сохранён.",16,muted)
write("L-08-fig3-editions.svg","Сравнение последовательности разговора в двух редакциях Толстого и тонкого",407,s)
