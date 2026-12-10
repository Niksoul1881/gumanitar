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

s=label(37,49,"Один кадр, две отдельные проверки",32)
s+=rect(40,78,760,69,"#2a3a50")+label(59,121,"В чате: «Снято сегодня у вокзала»",24)
s+=line(420,148,420,175)+line(220,175,620,175)+line(220,175,220,199)+line(620,175,620,199)
s+=rect(40,199,360,114,"#2a3a50")+rect(440,199,360,114,"#2a3a50")
s+=label(59,238,"1. Показывает ли это ролик?",23,"#f2c88a")+label(59,276,"Опора: ранняя копия тех же кадров.",18)
s+=label(459,238,"2. Что происходит сейчас?",23,"#a6d9e8")+label(459,276,"Опора: независимые свежие сведения.",18)
s+=label(40,351,"Старая запись не исключает нового происшествия.",21,"#aebed4")
svg("R-20.svg",383,"Две проверки одного кадра","Поиск ранней копии и получение свежих независимых сведений.",s)

with root.joinpath("R-20-twitter-relative-time.csv").open(newline="",encoding="utf-8") as f:
    rows=list(csv.DictReader(f))
assert [(r["classification"],int(r["relative_time"]),r["approximate"]) for r in rows]==[("false",1,"false"),("true",6,"true")]
assert all(r["threshold_users"]=="1500" and r["observation_years"]=="2006-2017" for r in rows)
s=label(40,50,"Время до размера 1 500 участников",32)
s+=label(40,87,"Изученные каскады Twitter, 2006–2017",21,"#abbad1")
x0,step=245,82
for n in range(7):
    x=x0+n*step
    s+=line(x,128,x,283,"#7e94b0" if n==0 else "#42536c")+label(x,313,str(n),18,"#c0cce1","middle")
for i,row in enumerate(rows):
    n=int(row["relative_time"])
    y=153+i*78
    fill=("#f0c48b","#a9d8e5")[i]
    s+=label(40,y+26,("Ложные","Правдивые")[i],23)
    s+=rect(x0,y,n*step,36,fill,5)+label(x0+n*step-14,y+26,("≈ " if row["approximate"]=="true" else "")+str(n),22,"#162233","end")
s+=label(40,356,"Относительное время: у ложных сообщений = 1",21,"#c5d1e4")
s+=label(40,394,"Источник: Vosoughi, Roy & Aral, Science (2018), рис. 2F.",19,"#aebed4")
svg("R-20-fig5-twitter-cascades.svg",430,"Время распространения: относительное сравнение","При пороге 1500 участников ложные каскады приняты за единицу, правдивые — примерно шесть таких единиц.",s)
