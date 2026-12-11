"""Generate two diagrams for L-05, including the opening of Eugene Onegin."""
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
s=t(32,43,"Род, жанр и форма речи",30)
rows=(
 ("Род","Как устроено целое в крупной классификации?", "Эпос в широком смысле, лирика, драма."),
 ("Жанр","К какой исторической форме относят текст?", "Роман, повесть, элегия, комедия."),
 ("Форма речи","Как устроена речь на странице и на слух?", "Стих или проза. Возможны их сочетания."),
)
for i,(label, question, examples) in enumerate(rows):
    y=67+i*100
    s+=r(32,y,695,86,"#e8effb" if i%2==0 else "#f7ece4")
    s+=t(49,y+26,label,21,blue if i%2==0 else rust)
    s+=t(49,y+51,question,18)
    s+=t(49,y+74,examples,17,muted)
write("L-05.svg","Три независимых вопроса к классификации литературного произведения",372,s)
with (root/"L-05-onegin.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert len(rows)==4
s=t(32,43,"Голоса в начале «Евгения Онегина»",27)
for i,row in enumerate(rows):
    y=72+i*74
    s+=r(32,y,695,62,"#f7ece4" if i==0 else "#e8effb")
    s+=t(49,y+25,row["place"],18,rust if i==0 else blue)
    s+=t(305,y+25,row["voice"],19)
    s+=t(305,y+50,row["function"],16,muted)
write("L-05-fig3-onegin.svg","Меняется голос и функция строф при сохранении стиховой формы",380,s)
