"""Generate L-01 close-reading schematics from the annotated Chekhov episode table."""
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

s=text(30,40,"Три слоя внимательного чтения",28)
s+=text(30,69,"Одна сцена, три разных вопроса",17,fill=muted)
for i,(title,detail,shade) in enumerate((
 ("Событие","Что произошло в мире произведения?",blue),
 ("Форма","Как текст выбрал и расположил детали?",amber),
 ("Интерпретация","Что этот порядок позволяет заметить?", "#317c6f"),
)):
    y=104+i*80
    s+=rect(30,y,700,65,"#e8eef9",11)+text(47,y+37,title,20,fill=shade)+text(275,y+37,detail,18)
write("L-01.svg","Событие, форма и интерпретация отвечают на разные вопросы",s,351)

with (root/"L-01-chekhov-episodes.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=[(int(d["episode"]),d["place"],d["detail"]) for d in csv.DictReader(file)]
assert [i for i,_,_ in rows]==list(range(1,6))
s=text(30,40,"Пять обращений Червякова к генералу",26)
s+=text(30,70,"Отдельные попытки разговора, а не количество слов",17,fill=muted)
s+=line(47,113,47,385,"#afbbd1",3)
for i,place,detail in rows:
    y=113+(i-1)*68
    s+=dots(47,y,7,blue if i<4 else amber)
    s+=text(69,y-2,f"{i}. {place}",19)+text(69,y+23,detail,17,fill=muted)
s+=text(30,432,"Источник: А. П. Чехов, «Смерть чиновника». Разметка эпизодов — авторская.",16,fill=muted)
write("L-01-fig3-chekhov-episodes.svg","Пять попыток Червякова объясниться от первого обращения до последнего визита",s,465)
