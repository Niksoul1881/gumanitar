"""Regenerate the two G-21 figures from the chapter inputs."""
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
    return (f'<rect x="36" y="{y}" width="648" height="73" rx="18" fill="{color}"/>'
            + label(61,y+34,num,"tag") + label(114,y+29,heading,"heading")
            + label(114,y+56,detail,"copy"))

body = label(36,47,"МЕТОД · ОТ ВОПРОСА К КАРТЕ","tag")+label(36,91,"Четыре опоры анализа","title")
body += box(121,"#e1ece9","01","Решение","Что должно произойти и к какому сроку?")
body += box(206,"#e9eee2","02","Акторы","Кто решает, исполняет и испытывает последствия?")
body += box(291,"#f1e8db","03","Возможности","Что актор может применить на деле?")
body += box(376,"#e6ebf0","04","Проверка","Какой документ отличит две версии?")
svg("G-21.svg","Четыре опоры анализа","Решение и срок, акторы с их ролями, доступные возможности и проверка разных объяснений.",480,body)

with (HERE / "G-21-colorado-2023.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
values = [(r["actor"],int(r["acre_feet"]),int(r["official_share_pct"])) for r in rows]
assert all(0<=amount<=600000 and 0<=share<=100 for _,amount,share in values)
x0, x1 = 50, 650
def x(p): return x0+(x1-x0)*p/600000
body = label(36,45,"РЕКА КОЛОРАДО · ИСТОРИЧЕСКИЙ РЕЖИМ 2023","tag")+label(36,89,"Сокращения и сбережения","title")
body += label(x0,121,"Объявленные объёмы, тыс. акр-футов","axis")
for k in (0,150,300,450,600):
    body += label(x(k*1000),153,str(k),"axis","middle")+f'<path d="M{x(k*1000):.1f} 163V421" stroke="#c6d3cd"/>'
for i,(actor,amount,share) in enumerate(values):
    top=192+82*i
    body += label(x0,top,actor,"heading")
    units = f"{amount:,}".replace(","," ")+" · ≈ "+str(share)+" %"
    body += label(x1,top,units,"copy","end")
    body += f'<rect x="{x0}" y="{top+9}" width="{x(amount)-x0:.1f}" height="31" rx="6" fill="{["#146a63","#995034","#3d607a"][i]}"/>'
body += label(50,455,"Проценты даны от разных баз и не складываются.","axis")
svg("G-21-fig3-colorado-2023.svg","Сокращения и сбережения по объявлению 2022 года","На календарный 2023 год объявлены 592 тысячи акр-футов для Аризоны, 25 тысяч для Невады и 104 тысячи для Мексики. Это не фактические поставки.",496,body)
