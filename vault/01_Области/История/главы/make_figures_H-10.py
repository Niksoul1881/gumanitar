"""Plot a direct transcription of selected quantities in TCARP16 §5.2.6–5.2.7."""
from pathlib import Path
import csv
from html import escape

work = Path(__file__).parent
with (work / "H-10-tintagel.csv").open(newline="", encoding="utf-8") as inp:
    rows = list(csv.DictReader(inp))
cols = [
    ("LRA1", "LRA1", "#96513c"),
    ("LRA2", "LRA2", "#2c746d"),
    ("LRA3", "LRA3", "#5b70a0"),
    ("LRA", "LRA без уточнения", "#c5a15b"),
]
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="790" height="403" viewBox="0 0 790 403" role="img" aria-labelledby="title description">',
         '<title id="title">Тинтагель. Фрагменты амфор в четырёх контекстах</title>',
         '<desc id="description">Длины четырёх столбцов равны 21, 2, 23 и 2. Сегменты различают три типа позднеримских амфор и фрагменты без уточнения. Контексты не являются временным рядом.</desc>',
         '<rect width="790" height="403" rx="18" fill="#faf7ef"/>',
         '<g font-family="system-ui,Arial,sans-serif" fill="#222520">']
def txt(x,y,s,size=18,weight=400,anchor="start",fill="#222520"):
    parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(str(s))}</text>')
txt(32,44,"Тинтагель. Фрагменты амфор",29,700)
txt(32,72,"Раскоп Tristan, терраса. Четыре выбранных контекста",18,fill="#50554c")
origin, unit = 116, 22
for value in range(0,26,5):
    x=origin+unit*value
    parts.append(f'<line x1="{x}" y1="97" x2="{x}" y2="285" stroke="#ded5c0"/>')
    txt(x,307,value,17,anchor="middle")
for i,row in enumerate(rows):
    y=104+i*46
    txt(origin-25,y+21,row["context"],20,700,anchor="end")
    x=origin
    for key,_,color in cols:
        n=int(row[key])
        if n:
            width=n*unit
            parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="31" fill="{color}" stroke="#faf7ef" stroke-width="1"/>')
            x+=width
    txt(x+11,y+21,(x-origin)//unit,19,700)
x=32
for _,name,color in cols:
    parts.append(f'<rect x="{x}" y="329" width="16" height="16" rx="3" fill="{color}"/>')
    txt(x+24,343,name,17)
    x+=105
txt(32,379,"Контексты не обозначают годы. Посчитаны фрагменты, не сосуды.",17,fill="#50554c")
parts.append("</g></svg>")
(work / "H-10-fig3-tintagel.svg").write_text("\n".join(parts)+"\n", encoding="utf-8")
