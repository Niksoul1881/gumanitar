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


s=label(38,51,"Три изменения в представлении выбора",30)
s+=label(39,87,"Проверяй, что действия и последствия действительно сопоставимы.",18,"#c0cce1")
panels=[("Рамка","Иначе описан исход","#f0c48b"),("Якорь","Другой старт оценки","#a9d8e5"),("Умолчание","Другой исход без клика","#c2b9eb")]
for i,(title,sub,col) in enumerate(panels):
    x=39+i*259
    s+=rect(x,120,244,103,"#29405a")+label(x+13,162,title,21,col)+label(x+13,197,sub,17)
s+=label(39,261,"Уведомление о цене или новое условие — не только оформление.",20,"#c0cce1")
svg("E-06.svg",292,"Рамка, якорь и умолчание","Три механизма нужно проверять отдельно, сверяя факты и доступность выбора.",s)

with root.joinpath("E-06-tversky-kahneman-framing.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["wording"],int(r["group_n"]),int(r["certain_option_percent"]),int(r["risky_option_percent"])) for r in csv.DictReader(f)]
assert rows==[("saved",152,72,28),("lost",155,22,78)] and all(a+b==100 for _,_,a,b in rows)
s=label(39,51,"Как часто выбирали гарантию",31)
s+=label(40,88,"Одни исходы, разные формулировки; разные группы участников.",20,"#c0cce1")
x0,step=245,5.25
for n in (0,20,40,60,80,100):
    x=x0+n*step
    s+=line(x,128,x,291,"#8198b6" if n==0 else "#42536c")+label(x,323,str(n)+"%",18,"#c0cce1","middle")
for i,(_,group,a,b) in enumerate(rows):
    y=153+i*78
    s+=label(40,y+18,("Спасённые","Потери")[i],23)+label(40,y+43,str(group)+" участников",17,"#c0cce1")
    s+=rect(x0,y,100*step,41,"#a5dce9",5)+rect(x0,y,a*step,41,"#f0c48b",5)
    s+=label(x0+a*step/2,y+27,str(a)+"%",21,"#162233","middle")
    s+=label(x0+a*step+b*step/2,y+27,str(b)+"%",21,"#162233","middle")
s+=rect(40,355,20,16,"#f0c48b",3)+label(70,369,"Гарантированный исход",18,"#c0cce1")
s+=rect(402,355,20,16,"#a5dce9",3)+label(432,369,"Рискованный исход",18,"#c0cce1")
s+=label(40,408,"Источник: Tversky & Kahneman, Science (1981), задачи 1 и 2.",18,"#9eb1ca")
svg("E-06-fig3-framing-results.svg",439,"Как варианты описания сопровождались разным выбором","Гарантию выбрали 72 процента при описании спасения и 22 процента при описании потерь, в разных группах.",s)

with root.joinpath("E-06-madrian-shea-participation.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["enrollment_regime"],int(r["participation_percent"]),int(r["min_tenure_months"]),int(r["max_tenure_months"])) for r in csv.DictReader(f)]
assert rows==[("opt_in",37,3,15),("automatic_with_opt_out",86,3,15)]
s=label(39,51,"Участие в плане 401(k) в двух когортах",31)
s+=label(40,88,"Одна компания; 3–15 месяцев стажа. Доля участвовавших.",20,"#c0cce1")
x0,step=269,5.0
for n in (0,20,40,60,80,100):
    x=x0+n*step
    s+=line(x,128,x,291,"#8198b6" if n==0 else "#42536c")+label(x,323,str(n)+"%",18,"#c0cce1","middle")
for i,(_,v,_,_) in enumerate(rows):
    y=153+i*78
    fill=("#f0c48b","#a9d8e5")[i]
    s+=label(40,y+19,("По заявлению","Автоматическое")[i],22)
    if i: s+=label(40,y+44,"с возможностью отказа",17,"#c0cce1")
    s+=rect(x0,y,v*step,41,fill,5)+label(x0+v*step-14,y+28,str(v)+"%",22,"#162233","end")
s+=label(40,370,"49 п. п. — разница долей, не прогноз для другой компании.",20,"#c0cce1")
s+=label(40,405,"Источник: Madrian и Shea, авторский обзор результатов.",18,"#9eb1ca")
svg("E-06-fig6-default-participation.svg",438,"Доли участия в двух исторических когортах 401(k)","37 процентов при подключении по заявлению и 86 процентов при автоматическом подключении с отказом.",s)
