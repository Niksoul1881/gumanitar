"""Regenerate the two accessible G-19 chapter figures."""
from pathlib import Path
from html import escape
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

body = label(36,47,"МЕТОД · РОБЕРТ КОКС","tag")+label(36,91,"Три части исторической структуры","title")
body += box(121,"#e1ece9","01","Возможности","Оборудование, средства и навыки участников.")
body += box(218,"#e9eee2","02","Идеи","Что считают надёжным и кому верят.")
body += box(315,"#f1e8db","03","Институты","Какое правило действует и кто меняет его.")
svg("G-19-fig2-cox.svg","Три части исторической структуры","Возможности, идеи и институты — не этапы, а взаимосвязанные части объяснения.",432,body)

with (HERE / "G-19-zambia-trade.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
values = [(r["period"],float(r["copper_share_pct"]),float(r["commodity_share_pct"])) for r in rows]
assert all(0<=copper<=base<=100 for _,copper,base in values)
x0, x1 = 50, 648
def x(p): return x0+(x1-x0)*p/100
def value(p): return f"{p:.1f}".replace(".",",")+" %"
body = label(36,45,"ЗАМБИЯ · ИСТОРИЧЕСКИЕ ОКНА ЮНКТАД","tag")+label(36,89,"Медь в товарном экспорте","title")
body += label(x0,121,"Доля распределённого товарного экспорта, %","axis")
for k in (0,25,50,75,100):
    body += label(x(k),151,str(k),"axis","middle")+f'<path d="M{x(k):.1f} 163V410" stroke="#c6d3cd"/>'
for i,(period,copper,base) in enumerate(values):
    top=181+124*i
    body += label(x0,top,period,"heading")
    for dy,p,color in [(12,copper,"#146a63"),(56,base,"#995034")]:
        body += (f'<rect x="{x0}" y="{top+dy}" width="{x(p)-x0:.1f}" height="31" rx="6" fill="{color}"/>'
                 +label(x(p)+11,top+dy+23,value(p),"copy"))
body += '<rect x="50" y="431" width="20" height="15" rx="3" fill="#146a63"/>'+label(81,445,"Медь (SITC 682)","axis")
body += '<rect x="332" y="431" width="20" height="15" rx="3" fill="#995034"/>'+label(363,445,"Все сырьевые товары","axis")
body += label(50,478,"Медь входит в сырьевую группу. Доли не складывают.","axis")
svg("G-19-fig3-zambia-trade.svg","Медь в товарном экспорте Замбии","Доля меди — 67,3 и 69,4 процента, доля всех сырьевых товаров — 87,5 и 88,7, по стране и двум историческим периодам.",512,body)
