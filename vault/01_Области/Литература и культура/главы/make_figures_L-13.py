"""Generate the publication timeline and Woolf reading diagram."""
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
with (root/"L-13-publications.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert [int(a["year"]) for a in rows]==[1890,1922,1925]
s=t(32,43,"От метафоры к литературным экспериментам",27)
for i,row in enumerate(rows):
    y=67+i*78
    s+=r(32,y,695,64,"#f7ece4" if i==0 else "#e8effb")
    s+=t(49,y+39,row["year"],22,rust if i==0 else blue)
    s+=t(157,y+39,row["work"],21)
    s+=t(501,y+39,row["detail"],16,muted)
s+=t(32,319,"Даты публикаций, а не схема прямого влияния.",16,muted)
write("L-13.svg","1890 Джеймс, 1922 Джойс, 1925 Вулф",345,s)
s=t(32,43,"Как внимание меняется в начале романа",27)
for i,(label,val) in enumerate((
 ("Лондон сейчас","Утро и намерение купить цветы."),
 ("Бортон прежде","Воздух, окно и вспоминаемый скрип."),
 ("Мысль о будущем","Кларисса думает о возвращении Питера."),
 ("Лондон сейчас","Фургон у тротуара и взгляд Пёрвиса."),
)):
    y=72+i*64
    s+=r(32,y,696,52,"#f7ece4" if i in (1,2) else "#e8effb")
    s+=t(49,y+32,label,18,rust if i in (1,2) else blue)
    s+=t(300,y+32,val,16)
write("L-13-fig2-woolf.svg","Внешнее настоящее, память и ожидание в первых абзацах Миссис Дэллоуэй",340,s)
