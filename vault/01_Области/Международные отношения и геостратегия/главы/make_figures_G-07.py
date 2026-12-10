from csv import DictReader
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-07-cuba-timeline.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(DictReader(f))

def row(i,r):
    dt=date.fromisoformat(r['date']).strftime('%d.%m.%Y')
    y=124+i*75+(24 if i==4 else 0)
    color='#2e596a' if i<4 else '#794a3c'
    return f'''<circle cx="40" cy="{y}" r="6" fill="{color}" stroke="#fcf8ee" stroke-width="2"/>
<text x="58" y="{y+6}" fill="{color}" font-weight="680" font-size="16">{dt}</text>
<text x="164" y="{y+6}" fill="#243f35" font-weight="700" font-size="18">{escape(r['label'])}</text>
<text x="164" y="{y+30}" fill="#3e544b" font-size="15">{escape(r['note'])}</text>'''

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="598" height="535" viewBox="0 0 598 535" role="img" aria-labelledby="h d">
<title id="h">Карибский кризис: даты переговоров и последующего соглашения</title>
<desc id="d">В октябре 1962 года публичное обращение, встреча и объявление советского решения. В ноябре снят карантин. В июне 1963 года подписано соглашение об установлении прямой связи.</desc>
<rect width="598" height="535" fill="#fcf8ee" rx="16"/>
<g font-family="system-ui, sans-serif">
<text x="29" y="46" fill="#233b32" font-size="27" font-weight="750">Кризис и то, что было после</text>
<text x="29" y="77" fill="#42594d" font-size="15">Порядок событий, интервалы не в масштабе</text>
<path d="M40 118V350" stroke="#718f96" stroke-width="2"/>
<path d="M40 358V439" stroke="#a27e6d" stroke-width="2" stroke-dasharray="4 5"/>
<rect x="24" y="413" width="550" height="64" rx="9" fill="#f3e7d8"/>
{''.join(row(i,r) for i,r in enumerate(rows))}
<text x="28" y="507" fill="#465a4f" font-size="13">По документам FRUS, обзору Госдепартамента США и UN Treaty Series.</text>
</g></svg>
'''
(root/'G-07-fig3-cuba-timeline.svg').write_text(svg,encoding='utf-8')
