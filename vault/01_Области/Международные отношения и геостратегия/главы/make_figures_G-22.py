"""Regenerate the two accessible G-22 chapter figures."""
from pathlib import Path
from html import escape
import csv

HERE = Path(__file__).parent

def svg(name, title, description, height, body):
    document = f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>
<style>text{{font-family:system-ui,'Segoe UI',sans-serif;fill:#182b37}} .title{{font-size:35px;font-weight:750}} .tag{{font-size:19px;letter-spacing:1.3px;font-weight:750;fill:#246b68}} .heading{{font-size:24px;font-weight:700}} .copy{{font-size:21px}} .axis{{font-size:18px;fill:#3d5866}}</style>
<rect width="720" height="{height}" rx="30" fill="#f3f5ef"/>
{body}
</svg>
"""
    (HERE / name).write_text(document, encoding="utf-8")

def label(x, y, value, css, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{css}">{escape(value)}</text>'

body = label(36,47,"УЧЕБНЫЙ СЛУЧАЙ · СТОК И СВЕРКА","tag")+label(36,91,"Две оси, четыре условия","title")
body += label(179,135,"Сверка работает","heading")+label(443,135,"Сверка ждёт","heading")
cards=[
(162,153,"#e1ece9","Обычный сезон","Запас подтверждён."),
(427,153,"#e9eee2","Обычный сезон","Данные запаздывают."),
(162,261,"#f1e8db","Сухой сезон","Резерв можно включить."),
(427,261,"#eadfdb","Сухой сезон","Реакция запаздывает."),
]
for x0,y,c,heading,detail in cards:
    body += f'<rect x="{x0}" y="{y}" width="247" height="93" rx="14" fill="{c}"/>'
    body += label(x0+13,y+35,heading,"heading")+label(x0+13,y+66,detail,"axis")
body += label(36,188,"Сток","heading")+label(36,216,"обычный","axis")
body += label(36,296,"Сток","heading")+label(36,324,"сухой","axis")
body += label(36,398,"Клетки задают условия, а не вероятности.","axis")
svg("G-22.svg","Две оси, четыре условия","Обычный и сухой сезон при работающей и запаздывающей совместной сверке. Клетки не задают вероятностей.",432,body)

with (HERE / "G-22-colorado-2060.csv").open(encoding="utf-8", newline="") as stream:
    values=[(int(r["supply_percentile"]),int(r["demand_percentile"]),float(r["imbalance_maf"])) for r in csv.DictReader(stream)]
assert len(values)==3 and all(0<=v<=7 for _,_,v in values)
x0,x1=50,650
def x(n): return x0+(x1-x0)*n/7
body = label(36,45,"РЕКА КОЛОРАДО · ИСТОРИЧЕСКИЙ РАСЧЁТ","tag")+label(36,89,"Три сопоставления на 2060 год","title")
body += label(x0,121,"Годовой дисбаланс, млн акр-футов","axis")
for k in (0,1,2,3,4,5,6,7):
    body += label(x(k),153,str(k),"axis","middle")+f'<path d="M{x(k):.1f} 163V421" stroke="#c6d3cd"/>'
for i,(supply,demand,amount) in enumerate(values):
    top=191+80*i
    body += label(x0,top,f"Предложение P{supply} · спрос P{demand}","heading")
    units = f"{amount:g}".replace(".",",")
    body += label(x1,top,units,"copy","end")
    if amount:
        body += f'<rect x="{x0}" y="{top+9}" width="{x(amount)-x0:.1f}" height="31" rx="6" fill="{["#146a63","#995034","#3d607a"][i]}"/>'
    else:
        body += f'<circle cx="{x0}" cy="{top+25}" r="5" fill="#146a63"/>'
body += label(x0,455,"P — процентиль отдельной проекции, не дефицита.","axis")
svg("G-22-fig3-colorado-2060.svg","Три сопоставления на 2060 год","При P90 предложения и P10 спроса нет дефицита, при двух P50 он составляет 3,2, при P10 предложения и P90 спроса 6,8 млн акр-футов.",496,body)
