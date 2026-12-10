from csv import DictReader
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-12-eu-gas-imports-2024.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(DictReader(f))

def row(i,r):
    y=154+i*59
    value=int(r['share_pct'])
    color='#387063' if r['scope']=='country' else '#8a6343'
    x=210
    bw=value*10.4
    return f'<text x="32" y="{y+17}" fill="#243f35" font-size="18">{escape(r["supplier"])}</text><rect x="{x}" y="{y}" width="{bw:.1f}" height="22" rx="3" fill="{color}"/><text x="{x+bw+9:.1f}" y="{y+17}" fill="{color}" font-size="17" font-weight="700">{value} %</text>'

img=f'''<svg xmlns="http://www.w3.org/2000/svg" width="662" height="505" viewBox="0 0 662 505" role="img" aria-labelledby="heading description">
<title id="heading">Избранные источники импорта газа в Европейский союз в 2024 году</title>
<desc id="description">По округлённым данным сводки Еврокомиссии доли всего импорта: Норвегия 33, Россия 19, США 17 и Северная Африка 14 процентов. Северная Африка является регионом, а не страной.</desc>
<rect width="662" height="505" rx="16" fill="#fbf8ee"/>
<g font-family="system-ui,sans-serif">
<text x="30" y="46" font-size="25" font-weight="750" fill="#223b33">Откуда ЕС ввозил газ в 2024 году</text>
<text x="30" y="79" font-size="17" fill="#485c52">Выбранные строки сводки, доля всего импорта</text>
<path d="M210 145V357 M314 145V357 M418 145V357 M522 145V357" stroke="#d1d9d3"/>
{''.join(row(i,r) for i,r in enumerate(rows))}
<path d="M210 365H575" stroke="#8f9e96"/>
<g fill="#4a6055" font-size="14" text-anchor="middle">
<text x="210" y="389">0</text><text x="314" y="389">10</text><text x="418" y="389">20</text><text x="522" y="389">30 %</text>
</g>
<rect x="30" y="416" width="18" height="14" rx="3" fill="#8a6343"/><text x="58" y="428" font-size="15" fill="#485c52">Региональная группа, не отдельная страна</text>
<text x="30" y="458" font-size="14" fill="#485c52">Округлённые доли, показана лишь часть поставщиков.</text>
<text x="30" y="481" font-size="14" fill="#485c52">Источник: Еврокомиссия, отчёт о газовом рынке за IV квартал 2024 г.</text>
</g></svg>
'''
(root/'G-12-fig3-gas-imports.svg').write_text(img,encoding='utf-8')
