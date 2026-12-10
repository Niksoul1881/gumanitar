"""Regenerate the two accessible G-24 strategy figures."""
from pathlib import Path
from html import escape
import csv

HERE = Path(__file__).parent

def svg(name, title, description, height, body):
    document = f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>
<style>text{{font-family:system-ui,'Segoe UI',sans-serif;fill:#182b37}} .title{{font-size:35px;font-weight:750}} .tag{{font-size:19px;letter-spacing:1.3px;font-weight:750;fill:#246b68}} .heading{{font-size:25px;font-weight:700}} .copy{{font-size:21px}} .axis{{font-size:18px;fill:#3d5866}}</style>
<rect width="720" height="{height}" rx="30" fill="#f3f5ef"/>
{body}
</svg>
"""
    (HERE / name).write_text(document, encoding="utf-8")

def label(x, y, value, css, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{css}">{escape(value)}</text>'

def box(y, color, num, heading, detail):
    return (f'<rect x="36" y="{y}" width="648" height="73" rx="18" fill="{color}"/>'
            + label(61,y+34,num,"tag") + label(114,y+29,heading,"heading")
            + label(114,y+56,detail,"copy"))

body = label(36,47,"МЕТОД · ТРИ ВИДА СВИДЕТЕЛЬСТВ","tag")+label(36,91,"Три смысла слова «стратегия»","title")
body += box(121,"#e1ece9","01","План","Какое намерение зафиксировано?")
body += box(206,"#e9eee2","02","Принцип","По какому правилу выбирают в конфликте целей?")
body += box(291,"#f1e8db","03","Рисунок действий","Что повторялось в бюджетах и решениях?")
svg("G-24.svg","Три смысла слова «стратегия»","План фиксирует намерение, принцип направляет выбор, рисунок описывает повторяющееся поведение.",402,body)

with (HERE / "G-24-japan-energy-mix.csv").open(encoding="utf-8", newline="") as stream:
    values=[(r["fiscal_year"],float(r["oil_pct"]),float(r["fossil_pct"])) for r in csv.DictReader(stream)]
assert len(values)==3 and all(0<=o<=f<=100 for _,o,f in values)
x0,x1=56,638
def x(n): return x0+(x1-x0)*n/100
def value(n): return f"{n:.1f}".replace(".",",")+" %"
body = label(36,45,"ЯПОНИЯ · ТРИ ФИНАНСОВЫХ ГОДА","tag")+label(36,89,"Нефть и всё ископаемое топливо","title")
body += label(x0,121,"Доля первичного предложения энергии, %","axis")
for k in (0,25,50,75,100):
    body += label(x(k),151,str(k),"axis","middle")+f'<path d="M{x(k):.1f} 163V437" stroke="#c6d3cd"/>'
for i,(year,oil,fossil) in enumerate(values):
    top=191+91*i
    body += label(x0,top,year,"heading")
    for dy,n,color in [(8,oil,"#146a63"),(39,fossil,"#995034")]:
        body += (f'<rect x="{x0}" y="{top+dy}" width="{x(n)-x0:.1f}" height="22" rx="5" fill="{color}"/>'
                 +label(x(n)+10,top+dy+17,value(n),"axis"))
body += '<rect x="56" y="458" width="20" height="15" rx="3" fill="#146a63"/>'+label(88,472,"Нефть","axis")
body += '<rect x="250" y="458" width="20" height="15" rx="3" fill="#995034"/>'+label(281,472,"Всё ископаемое топливо","axis")
body += label(56,503,"Нефть входит в ископаемую группу. Доли не складывают.","axis")
svg("G-24-fig3-japan-energy-mix.svg","Нефть и ископаемые виды топлива в предложении энергии Японии","Нефть 75,5; 40,3; 36,2 процента. Всё ископаемое топливо 94,0; 81,2; 83,5 процента. Финансовые годы 1973, 2010 и 2022.",536,body)
