"""Generate two qualitative diagrams for the Dante–Shakespeare comparison."""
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
with (root/"L-10-chronology.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert len(rows)==5
s=t(32,43,"Время истории и время текста",29)
for i,row in enumerate(rows):
    y=67+i*61
    s+=r(32,y,695,52,"#f7ece4" if i==0 else "#e8effb")
    s+=t(49,y+23,row["label"],18,rust if i==0 else blue)
    s+=t(367,y+23,row["date"],19)
    s+=t(367,y+43,row["status"],15,muted)
s+=t(32,396,"Строки обозначают разный статус дат, а не равные интервалы.",16,muted)
write("L-10.svg","Различение времени путешествия Данте, создания поэмы и печатных версий Гамлета",422,s)
s=t(32,43,"Что видят герой, двор и зритель",28)
for i,(label,val) in enumerate((
 ("II.2 · Гамлет","Излагает план и сомнение в словах Призрака."),
 ("III.2 · двор","Видит, что Клавдий прерывает представление."),
 ("III.2 · Горацио","Подтверждает, что заметил реакцию."),
 ("III.3 · зритель","Слышит признание отдельно от спектакля."),
)):
    y=72+i*64
    s+=r(32,y,696,52,"#f7ece4" if i==3 else "#e8effb")
    s+=t(49,y+32,label,18,rust if i==3 else blue)
    s+=t(300,y+32,val,16)
write("L-10-fig4-hamlet.svg","План, публичная реакция и признание в разных сценах Гамлета",340,s)
