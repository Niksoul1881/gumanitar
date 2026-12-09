"""Plot three aligned event windows with equal distances per year.

Each lane uses its own starting date. Historical source links are in H-09.md.
The nominal year -232 is plotted for the approximate date of Ashoka’s death.
"""
from pathlib import Path
from html import escape

out = Path(__file__).with_name("H-09-fig1-endpoints.svg")
rows = [
    ("Западный Рим", 439, 476, "#995236", [
        (439, "439 · Карфаген", 0), (442, "442 · соглашение", 1), (476, "476 · смещение", 0),
    ]),
    ("Восточная Хань", 184, 220, "#217b71", [
        (184, "184 · восстание", 0), (189, "189 · кризис двора", 1),
        (196, "196 · новый покровитель", 2), (220, "220 · отречение", 0),
    ]),
    ("Маурьи", -232, -185, "#98652a", [
        (-232, "Ок. 232 до н. э. · смерть Ашоки", 0),
        (-185, "Ок. 185 до н. э. · переворот", 0),
    ]),
]
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="493" viewBox="0 0 800 493" role="img" aria-labelledby="title description">',
         '<title id="title">Три окна вокруг политических вех</title>',
         '<desc id="description">Отдельное начало каждой полосы, одинаковый масштаб: 12 пикселей на год. Линии показывают ход времени, не силу государства.</desc>',
         '<rect width="800" height="493" rx="18" fill="#faf7ef"/>',
         '<g font-family="system-ui,Arial,sans-serif" fill="#222520">']
def label(x, y, value, size=17, weight=400, anchor="start", color="#222520"):
    parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(value)}</text>')
label(35, 44, "Три окна вокруг политических вех", 29, 700)
label(35, 71, "Отдельный исходный год для каждой полосы, единый масштаб", 18, color="#54574c")
for i, (name, start, end, color, points) in enumerate(rows):
    y = 161 + 112 * i
    label(35, y-44, name, 23, 700)
    for yr in range(0, 51, 10):
        x = 58 + yr*12
        parts.append(f'<line x1="{x}" y1="{y-10}" x2="{x}" y2="{y+12}" stroke="#c3b9a2"/>')
    parts.append(f'<path d="M58 {y}h{12*(end-start)}" fill="none" stroke="{color}" stroke-width="5"/>')
    for date, value, position in points:
        x = 58 + 12*(date-start)
        parts.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{color}" stroke="#faf7ef" stroke-width="2"/>')
        if position:
            parts.append(f'<path d="M{x} {y+5}v13" stroke="{color}"/>')
        anchor = "middle" if date not in (start, end) else ("end" if date == end else "start")
        xx = x+2 if date==start else (x+24 if date==end else x)
        if position == 2:
            anchor, xx = "start", x+12
        label(xx, y+37 if position else y-15, value, 17, 550, anchor)
label(35, 465, "Шаг вертикальных отметок — 10 лет. Даты Маурьев приблизительны.", 18, color="#54574c")
parts.append("</g></svg>")
out.write_text("\n".join(parts)+"\n", encoding="utf-8")
