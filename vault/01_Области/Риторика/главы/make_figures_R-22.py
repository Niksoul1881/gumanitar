from pathlib import Path
from html import escape
import csv

root = Path(__file__).resolve().parent
def label(x, y, msg, size=22, fill="#ecf1f8", anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{fill}">{escape(msg)}</text>'

def rect(x,y,w,h,fill,rx=9):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'

def line(x,y,end_x,end_y,col="#687d98"):
    return f'<path d="M {x} {y} L {end_x} {end_y}" fill="none" stroke="{col}" stroke-width="2"/>'

def svg(filename, height, title, description, body):
    frame=rect(0,0,840,height,"#162233",18)
    image=f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img" aria-labelledby="tit desc"><title id="tit">{escape(title)}</title><desc id="desc">{escape(description)}</desc>{frame}<g font-family="system-ui, sans-serif">{body}</g></svg>'
    root.joinpath(filename).write_bytes((image+"\n").encode())

s=label(37,52,"Что делает возражение с тезисом",32)
s+=label(38,85,"Каждая ветвь оставляет читателю проверяемое объяснение.",20,"#c0cce1")
s+=rect(40,112,760,56,"#29405a")+label(59,148,"Спорный вопрос → тезис → сильное возражение",24)
s+=line(420,169,420,189)+line(220,189,620,189)+line(220,189,220,210)+line(620,189,620,210)
s+=rect(40,211,360,104,"#29405a")+rect(440,211,360,104,"#29405a")
s+=label(57,250,"Возражение меняет тезис",21,"#f0c48b")+label(57,282,"Уточни масштаб или условие.",18)
s+=label(457,250,"Тезис выдерживает проверку",21,"#a9d8e5")+label(457,282,"Покажи опору и причину.",18)
svg("R-22.svg",350,"От тезиса и возражения к уточнённому выводу","Либо сузить исходное утверждение, либо показать силу его опоры.",s)

with root.joinpath("R-22-library-hours-survey.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["employment_group"],int(r["percent_selecting_extended_hours"])) for r in csv.DictReader(f)]
assert rows==[("full_time",45),("not_full_time",25)]
s=label(40,50,"Кто выбирал расширенные часы",32)
s+=label(40,86,"Опрос не пользовавшихся библиотекой в прошлом году",20,"#c0cce1")
x0,step=280,9.8
for n in (0,10,20,30,40,50):
    x=x0+n*step
    s+=line(x,128,x,291,"#8198b6" if n==0 else "#42536c")+label(x,323,str(n)+"%",18,"#c0cce1","middle")
for i,(_,v) in enumerate(rows):
    y=153+i*78
    fill=("#f0c48b","#a9d8e5")[i]
    s+=label(40,y+17,("Работают","Не работают")[i],21)+label(40,y+42,"полный день",19)
    s+=rect(x0,y,v*step,41,fill,5)+label(x0+v*step-14,y+28,f"{v}%",22,"#162233","end")
s+=label(40,366,"Ответ о возможной услуге, не фактическое посещение.",20,"#c0cce1")
s+=label(40,398,"Источник: DCMS, What works to engage library non-users, раздел 7.",17,"#9eb1ca")
svg("R-22-fig5-library-hours-survey.svg",430,"Кто выбирал расширенные часы библиотек","45 процентов среди работающих полный день и 25 среди не работающих полный день.",s)
