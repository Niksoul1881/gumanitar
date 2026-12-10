from pathlib import Path
from html import escape

root=Path(__file__).resolve().parent

def t(x,y,label,size=23,color="#ecf1f8",extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{escape(label)}</text>'

def rect(x,y,w,h,fill,rx=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'

def line(a,b,c,d, color="#aebfd8", width=2):
    return f'<path d="M {a} {b} L {c} {d}" fill="none" stroke="{color}" stroke-width="{width}"/>'

s=t(40,54,"Что можно узнать по плакату?",32)+t(40,88,"Каждый следующий вывод требует новых свидетельств",21,"#abbad1")
blocks=(("Предмет","Что видно?","#f3ab7c"),("Обращение","Что просят?","#e3d592"),("Канал","Кто видел?","#95cde4"),("Отклик","Что понял?","#c2b9eb"),("Результат","Что изменилось?","#a9d8b8"))
for i,(head,sub,color) in enumerate(blocks):
    x=33+i*158
    s+=rect(x,132,142,113,"#26364b")+t(x+11,176,head,20,color)+t(x+11,214,sub,15)
    if i<4:
        s+=line(x+144,190,x+156,190)+line(x+151,184,x+156,190)+line(x+151,196,x+156,190)
s+=t(40,292,"Плакат показывает послание. Он не измеряет реакцию зрителей.",21,"#abbad1")
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="327" viewBox="0 0 840 327" role="img"><title>Предмет, обращение, канал, отклик и результат</title>{rect(0,0,840,327,"#162233",18)}<g font-family="system-ui, sans-serif">{s}</g></svg>'
root.joinpath("R-17.svg").write_text(svg+"\n",encoding="utf-8")
