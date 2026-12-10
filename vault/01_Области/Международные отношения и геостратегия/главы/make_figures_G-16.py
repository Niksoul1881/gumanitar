"""Regenerate accessible G-16 lesson graphics in this directory."""
from pathlib import Path
from html import escape
import csv

HERE = Path(__file__).parent

def svg(name, title, description, height, body):
    document = f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>
<style>text{{font-family:system-ui,'Segoe UI',sans-serif;fill:#182b37}} .title{{font-size:35px;font-weight:750}} .tag{{font-size:19px;letter-spacing:1.6px;font-weight:750;fill:#246b68}} .heading{{font-size:26px;font-weight:700}} .copy{{font-size:21px}} .muted{{fill:#3d5866}} .rust{{fill:#873e2f}}</style>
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
            + label(114,y+62,detail,"copy muted"))

body = label(36,47,"МЕТОД · СВЯЗЬ ПРИЧИНЫ И ИСХОДА","tag")+label(36,91,"Три звена объяснения","title")
body += box(121,"#e1ece9","01","Что изменилось?","Датируй сдвиг до решения.")
body += box(218,"#e9eee2","02","Какие варианты изменились?","Найди след пересмотра: письмо, протокол, правку.")
body += box(315,"#f1e8db","03","Что выбрали на деле?","Отдели объявление, подпись и исполнение.")
svg("G-16-fig2-claims.svg","Три звена объяснения","Сдвиг, изменение доступных вариантов и наблюдаемое решение требуют разных свидетельств.",432,body)

with (HERE / "G-16-treaties.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
body = label(36,47,"ИСТОРИЧЕСКИЙ КЕЙС · 1950–1954","tag")+label(36,91,"Два договора, разные исходы","title")
y = 120
for project, heading, color in [
    ("ЕОУС","Европейское объединение угля и стали","#e1ece9"),
    ("ЕОС","Европейское оборонительное сообщество","#f1e8db"),
]:
    body += label(36,y+27,heading,"heading")
    y += 43
    for row in rows:
        if row["project"] != project:
            continue
        body += (f'<rect x="36" y="{y}" width="648" height="46" rx="11" fill="{color}"/>'
                 + label(55,y+30,row["date"],"copy muted")
                 + label(190,y+30,row["event"],"copy"))
        y += 54
    y += 20
body += label(36,y+11,"Последовательность событий, не шкала времени.", "copy muted")
svg("G-16-fig3-treaties.svg","Два договора, разные исходы","ЕОУС вступило в силу в 1952 году, проект ЕОС не прошёл ратификацию во Франции в 1954 году.",y+40,body)
