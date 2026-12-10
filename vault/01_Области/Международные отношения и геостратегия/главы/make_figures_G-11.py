from csv import DictReader
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-11-imf-sri-lanka.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(DictReader(f))

def row(i,r):
    dt=date.fromisoformat(r['date']).strftime('%d.%m.%Y')
    y=153+i*82
    amount=int(r['cumulative_sdr_millions'])
    total=int(r['approved_sdr_millions'])
    width=360*amount/total
    label=f'{amount:,}'.replace(',',' ')
    return f'''<text x="30" y="{y+10}" fill="#243f35" font-size="16" font-weight="680">{escape(r['label'])}</text>
<text x="30" y="{y+34}" fill="#43594d" font-size="15">{dt}</text>
<rect x="250" y="{y}" width="360" height="23" rx="4" fill="#dfe7df"/>
<rect x="250" y="{y}" width="{width:.1f}" height="23" rx="4" fill="#367363"/>
<text x="{258+width:.1f}" y="{y+17}" fill="#263e35" font-size="17" font-weight="680">{label}</text>'''

img=f'''<svg xmlns="http://www.w3.org/2000/svg" width="662" height="494" viewBox="0 0 662 494" role="img" aria-labelledby="heading description">
<title id="heading">Шри-Ланка: одобренная программа и накопленный объём финансирования</title>
<desc id="description">Из одобренных 2 286 миллионов СДР на выбранные даты предоставлено с начала программы 254, 508 и 1 778 миллионов соответственно.</desc>
<rect width="662" height="494" rx="16" fill="#fbf8ee"/>
<g font-family="system-ui,sans-serif">
<text x="30" y="46" font-size="24" font-weight="750" fill="#223b33">Одобрено не значит уже предоставлено</text>
<text x="30" y="79" font-size="17" fill="#485c52">Шри-Ланка, программа МВФ, млн СДР</text>
<text x="250" y="121" font-size="15" font-weight="680" fill="#343f37">Общий одобренный объём: 2 286</text>
{''.join(row(i,r) for i,r in enumerate(rows))}
<rect x="30" y="390" width="18" height="15" rx="3" fill="#367363"/>
<text x="58" y="402" font-size="15" fill="#485c52">Предоставлено с начала программы на выбранную дату</text>
<text x="30" y="441" font-size="15" fill="#485c52">Столбцы накопительные, их не надо складывать.</text>
<text x="30" y="469" font-size="14" fill="#485c52">Источник: решения и сообщения Исполнительного совета МВФ.</text>
</g></svg>
'''
(root/'G-11-fig3-imf-sri-lanka.svg').write_text(img,encoding='utf-8')
