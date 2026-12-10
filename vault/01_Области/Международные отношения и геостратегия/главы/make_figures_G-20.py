"""Regenerate the two accessible G-20 graphics in this directory."""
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

def label(x, y, value, css):
    return f'<text x="{x}" y="{y}" class="{css}">{escape(value)}</text>'

def box(y, color, num, heading, detail):
    return (f'<rect x="36" y="{y}" width="648" height="82" rx="18" fill="{color}"/>'
            + label(61,y+35,num,"tag") + label(114,y+33,heading,"heading")
            + label(114,y+62,detail,"copy"))

body = label(36,47,"МЕТОД · СРАВНЕНИЕ ВЕРСИЙ","tag")+label(36,91,"Три силы свидетельства","title")
body += box(121,"#e1ece9","01","Совместимый факт","Его можно ожидать и при другой версии.")
body += box(218,"#e9eee2","02","Необходимое звено","Без него механизм не мог сработать.")
body += box(315,"#f1e8db","03","Различающий след","У конкурирующей версии такой след менее ожидаем.")
svg("G-20-fig2-tests.svg","Три силы свидетельства","Различаются совместимые факты, необходимые звенья и наблюдения, менее ожидаемые при конкурентной версии.",432,body)

with (HERE / "G-20-montreal-timeline.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
assert [r["year"] for r in rows] == sorted(r["year"] for r in rows)
assert all(r["source"].startswith("https://") for r in rows)
body = label(36,47,"ИСТОРИЧЕСКИЙ КЕЙС · 1985–1991","tag")+label(36,91,"От договора к финансовой помощи","title")
y = 120
colors = {"Рамка":"#e7ebf3","Протокол":"#e1ece9","Финансирование":"#f1e8db"}
for row in rows:
    body += (f'<rect x="36" y="{y}" width="648" height="51" rx="11" fill="{colors[row["category"]]}"/>'
             + label(55,y+33,row["year"],"heading")
             + label(144,y+20,row["category"],"axis")
             + label(144,y+42,row["event"],"copy"))
    y += 59
body += label(36,y+16,"Последовательность событий, не шкала времени.", "axis")
svg("G-20-fig3-montreal-timeline.svg","От договора к финансовой помощи","Венская конвенция 1985 года, Протокол 1987 и вступление в силу в 1989 году, Лондон 1990 и запуск временного фонда в 1991 году.",y+42,body)
