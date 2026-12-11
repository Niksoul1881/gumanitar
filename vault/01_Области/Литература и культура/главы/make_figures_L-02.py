"""Generate L-02 diagrams from analysis of the layers and Tolstoy scene."""
import csv
from html import escape
from pathlib import Path

root=Path(__file__).resolve().parent
dark="#17233a"
blue="#245abb"
amber="#a55523"
muted="#44546d"
def text(x,y,value,size=19,anchor="start",fill=dark):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" font-family="system-ui,sans-serif" font-size="{size}">{escape(value)}</text>'
def rect(x,y,w,h,fill,rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'
def line(x,y,x1,y1,color="#c4cde0",width=1):
    return f'<line x1="{x}" y1="{y}" x2="{x1}" y2="{y1}" stroke="{color}" stroke-width="{width}"/>'
def dots(x,y,r,color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'
def write(name,title,content,h=460):
    body=f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{h}" viewBox="0 0 760 {h}" role="img" aria-labelledby="figure-title"><title id="figure-title">{escape(title)}</title>{rect(0,0,760,h,"#f8fafc",16)}{content}</svg>\n'
    (root/name).write_bytes(body.encode())

s=text(30,40,"Кто говорит и чьё знание доступно",28)
s+=text(30,69,"Рамка рассказа «После бала»",17,fill=muted)
for i,(title,detail,shade) in enumerate((
 ("Внешняя беседа","Участник передаёт общий разговор",blue),
 ("Взрослый Иван","Пересказывает эпизод и знает последствия",amber),
 ("Молодой Иван","Видит и слышит события по мере их развития","#317c6f"),
)):
    y=104+i*80
    s+=rect(30,y,700,65,"#e8eef9",11)+text(47,y+37,title,20,fill=shade)+text(258,y+37,detail,18)
write("L-02.svg","Безымянный собеседник, взрослый Иван и опыт молодого Ивана",s,351)

with (root/"L-02-tolstoy-access.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(int(d["step"]),d["access"],d["observation"]) for d in csv.DictReader(file)]
assert [i for i,_,_ in rows]==list(range(1,6))
s=text(30,40,"Как Иван получает новое знание",28)
s+=text(30,70,"Порядок утреннего эпизода «После бала»",17,fill=muted)
s+=line(47,113,47,385,"#afbbd1",3)
for i,kind,detail in rows:
    y=113+(i-1)*68
    s+=dots(47,y,7,blue if i<4 else amber)
    s+=text(69,y-2,f"{i}. {kind}",19)+text(69,y+23,detail,17,fill=muted)
s+=text(30,432,"Источник: Л. Н. Толстой, «После бала». Разметка сведений — авторская.",16,fill=muted)
write("L-02-fig3-tolstoy-access.svg","Пять шагов: от услышанной музыки и догадки до узнавания знакомого человека",s,465)
