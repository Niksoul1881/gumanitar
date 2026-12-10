"""Regenerate the two accessible G-18 figures from their editable inputs."""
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

body = label(36,47,"МЕТОД · СВИДЕТЕЛЬСТВА О НОРМЕ","tag")+label(36,91,"Одинаковый поступок, разные мотивы","title")
body += box(121,"#e1ece9","01","Давление","Сохранится ли действие без угрозы санкции?")
body += box(218,"#e9eee2","02","Выгода","Сохранится ли оно без прежнего преимущества?")
body += box(315,"#f1e8db","03","Правомерность","Считают ли участники отступление нарушением?")
svg("G-18-fig2-motives.svg","Одинаковый поступок, разные мотивы","Давление, выгода и правомерность дают разные исследовательские вопросы. Это не три обязательных этапа.",432,body)

with (HERE / "G-18-sport-timeline.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
assert [(r["year"],r["channel"]) for r in rows] == sorted((r["year"],r["channel"]) for r in rows)
assert all(r["source"].startswith("https://") for r in rows)
body = label(36,47,"ИСТОРИЧЕСКИЙ КЕЙС · 1964–1992","tag")+label(36,91,"Спортивная изоляция ЮАР","title")
y = 120
colors = {"Олимпийский":"#e1ece9","Содружество":"#f1e8db","ООН":"#e7ebf3"}
for row in rows:
    body += (f'<rect x="36" y="{y}" width="648" height="51" rx="11" fill="{colors[row["channel"]]}"/>'
             + label(55,y+33,row["year"],"heading")
             + label(144,y+20,row["channel"],"axis")
             + label(144,y+42,row["event"],"copy"))
    y += 59
body += label(36,y+16,"Год указан по событию, не по моменту публикации источника.","axis")
svg("G-18-fig3-sport-timeline.svg","Спортивная изоляция ЮАР","Семь событий: неучастие в Токио, отзыв олимпийского признания, решение Содружества, принятие и вступление в силу конвенции ООН, восстановление признания, участие в Барселоне.",y+42,body)
