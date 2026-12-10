from pathlib import Path
import csv,html
here=Path(__file__).parent
rows=list(csv.DictReader((here/'S-12-callbacks.csv').open(encoding='utf-8',newline='')))
assert [r['location'] for r in rows]==['all','chicago','boston']
white,black=(float(rows[0][key]) for key in ('callback_white_signal_pct','callback_black_signal_pct'))
assert (white,black)==(9.65,6.45)
def label(value):
    return f'{value:.2f}%'.replace('.',',')
def bar(y,v,color):
    return f'<rect x="60" y="{y}" width="{v*46:.2f}" height="31" rx="3" fill="{color}"/><text x="{70+v*46:.2f}" y="{y+22}" fill="#152539" font-size="18" font-weight="600">{html.escape(label(v))}</text>'
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="325" viewBox="0 0 640 325" role="img" aria-labelledby="name details">
<title id="name">Отклики в эксперименте с резюме</title>
<desc id="details">Отклики на два сигнала имени: {label(white)} и {label(black)}. Найм не измерялся.</desc>
<rect width="640" height="325" fill="#ffffff"/>
<g fill="#152539" font-family="DejaVu Sans, Arial, sans-serif">
<text x="60" y="38" font-size="29" font-weight="700">Отклики на резюме</text>
<text x="60" y="66" font-size="18">Доля заявок, на которые ответили</text>
<path d="M60 106V250 M175 106V250 M290 106V250 M405 106V250 M520 106V250" stroke="#d4dce4"/>
<text x="60" y="99" font-size="19">Имена, ассоциированные с белыми американцами</text>
{bar(109,white,'#155a84')}
<text x="60" y="181" font-size="19">Имена, ассоциированные с чернокожими американцами</text>
{bar(191,black,'#99451b')}
<path d="M60 250H520" stroke="#4b5c6e"/>
<g text-anchor="middle" font-size="15"><text x="60" y="269">0%</text><text x="175" y="269">2,5%</text><text x="290" y="269">5%</text><text x="405" y="269">7,5%</text><text x="520" y="269">10%</text></g>
<text x="60" y="301" font-size="16">Бертран и Муллайнатан, 2004, таблица 1. По 2 435 заявок.</text>
</g></svg>
'''
(here/'S-12.svg').write_text(svg,encoding='utf-8',newline='\n')
