"""Generate the institutional-mechanism and EMA chronology SVGs."""
from pathlib import Path
from html import escape
from datetime import date
import csv

HERE = Path(__file__).parent

def svg(name, title, description, height, body):
    document = f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>
<style>text{{font-family:system-ui,'Segoe UI',sans-serif;fill:#182b37}} .title{{font-size:35px;font-weight:750}} .tag{{font-size:19px;letter-spacing:1.3px;font-weight:750;fill:#246b68}} .heading{{font-size:26px;font-weight:700}} .copy{{font-size:21px}} .axis{{font-size:18px;fill:#3d5866}}</style>
<rect width="720" height="{height}" rx="30" fill="#f3f5ef"/>
{body}
</svg>
"""
    (HERE / name).write_text(document, encoding="utf-8")

def label(x, y, value, css, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{css}">{escape(value)}</text>'

def box(y, color, num, heading, detail):
    return (f'<rect x="36" y="{y}" width="648" height="82" rx="18" fill="{color}"/>'
            + label(61,y+35,num,"tag") + label(114,y+33,heading,"heading")
            + label(114,y+62,detail,"copy"))

body = label(36,47,"ИНСТИТУТ · ОТ СВЕДЕНИЙ К ДЕЙСТВИЮ","tag")+label(36,91,"Три условия признания","title")
body += box(121,"#e1ece9","01","Доверять чему?","Компетентность и сопоставимость проверены.")
body += box(218,"#e9eee2","02","Что передано?","Отчёт получен и пригоден для сравнения.")
body += box(315,"#f1e8db","03","Что можно сделать?","Правило даёт основание опираться на отчёт.")
svg("G-17-fig2-mechanism.svg","Три условия признания","Сопоставимая компетентность, доступ к отчёту и право опираться на него — разные ступени.",432,body)

with (HERE / "G-17-mra-recognition.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
obs = [(date.fromisoformat(r["date"]), int(r["added"]), int(r["cumulative"])) for r in rows]
assert all(d0 < d1 for (d0,_,_), (d1,_,_) in zip(obs,obs[1:]))
assert all(len(r["states"].split("; ")) == add for r,(_,add,_) in zip(rows,obs))
assert sum(add for _,add,_ in obs)==28 and all(sum(k for _,k,_ in obs[:i+1])==total for i,(_,_,total) in enumerate(obs))
x0, x1, y0, y1 = 76, 655, 335, 130
start, end = obs[0][0], obs[-1][0]
def x(d): return x0+(x1-x0)*(d-start).days/(end-start).days
def y(n): return y0-(y0-y1)*n/28
coords = [(x(d), y(total)) for d,_,total in obs]
path = f"M{coords[0][0]:.1f} {coords[0][1]:.1f}"+"".join(f"H{a:.1f}V{b:.1f}" for a,b in coords[1:])
area = path+f"V{y0}H{x0}Z"
body = label(36,45,"ИСТОРИЧЕСКИЙ РЯД · EMA, 2017–2019","tag")+label(36,89,"Расширение признания FDA","title")
body += label(x0,118,"Страны, накопленным итогом","axis")
for k in (0,7,14,21,28):
    body += f'<path d="M{x0} {y(k):.1f}H{x1}" stroke="#c6d3cd"/>'+label(x0-10,y(k)+6,str(k),"axis","end")
body += f'<path d="{area}" fill="#d2e8df" fill-opacity=".72"/><path d="{path}" fill="none" stroke="#146a63" stroke-width="4" stroke-linejoin="round"/>'
for i, (a,b) in enumerate(coords):
    body += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4" fill="#146a63"/>'
    if i in (0,5,len(coords)-1):
        above = b-12 if i!=len(coords)-1 else b+25
        body += label(a+(0 if i!=len(coords)-1 else 23),above,str(obs[i][2]),"heading","middle")
for d,l in [(start,"ноя 2017"),(date(2018,6,1),"июн 2018"),(date(2018,11,28),"ноя 2018"),(end,"июл 2019")]:
    body += f'<path d="M{x(d):.1f} {y0}v6" stroke="#50656c"/>'+label(x(d),362,l,"axis","middle")
body += label(36,405,"Определённые инспекции площадок лекарств для людей.","axis")
svg("G-17-fig3-mra-recognition.svg","Расширение признания FDA","Восемь стран в ноябре 2017 года, двадцать в ноябре 2018 года, двадцать восемь в июле 2019 года.",432,body)
