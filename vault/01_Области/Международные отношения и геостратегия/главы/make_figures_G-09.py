from csv import DictReader
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-09-seasonal-flow.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(DictReader(f))

def components(r):
    y=154+int(r['week'])*64
    total=int(r['inflow'])
    reserve=int(r['minimum_downstream'])
    scale=19
    x=122
    upper=x+reserve*scale
    available=x+total*scale
    ts=f'<text x="30" y="{y+17}" fill="#243f35" font-size="17">Неделя {r["week"]}</text><rect x="{x}" y="{y}" width="{reserve*scale}" height="22" rx="3" fill="#336c85"/><rect x="{upper}" y="{y}" width="{(total-reserve)*scale}" height="22" fill="#759b77"/>'
    if r['target_upstream']:
        target=int(r['target_upstream'])+reserve
        ts+=f'<rect x="{available}" y="{y}" width="{(target-total)*scale}" height="22" fill="url(#gap)" stroke="#97483e" stroke-dasharray="4 3"/><text x="{x+target*scale+11}" y="{y+16}" fill="#8a3c30" font-size="16" font-weight="700">дефицит {target-total}</text>'
        ts+=f'<text x="{available-5}" text-anchor="end" y="{y-7}" fill="#354430" font-size="15">{total}</text>'
    else:
        ts+=f'<text x="{available+9}" y="{y+16}" fill="#354430" font-size="16">{total}</text>'
    return ts

img=f'''<svg xmlns="http://www.w3.org/2000/svg" width="660" height="461" viewBox="0 0 660 461" role="img" aria-labelledby="heading description">
<title id="heading">Недельное ограничение в учебном примере с рекой</title>
<desc id="description">Приток равен 20, 12 и 16 единицам. Недельный минимум внизу реки 8. Во второй неделе дополнительная потребность 10, поэтому без хранения не хватает 6.</desc>
<defs><pattern id="gap" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#f3dfd7"/><path d="M1 7L7 1" stroke="#ba8478"/></pattern></defs>
<rect width="660" height="461" rx="16" fill="#fbf8ee"/>
<g font-family="system-ui, sans-serif">
<text x="30" y="46" font-size="25" font-weight="750" fill="#223b33">Где возникает дефицит</text>
<text x="30" y="80" font-size="17" fill="#485c52">Учебные значения, условные единицы воды за неделю</text>
<rect x="30" y="115" width="20" height="15" rx="2" fill="#336c85"/><text x="58" y="128" font-size="15" fill="#344c42">Минимум для нижней стороны</text>
<rect x="325" y="115" width="20" height="15" rx="2" fill="#759b77"/><text x="353" y="128" font-size="15" fill="#344c42">Приток сверх минимума</text>
<rect x="30" y="149" width="20" height="15" fill="url(#gap)" stroke="#97483e"/><text x="58" y="162" font-size="15" fill="#344c42">Недостающий объём во вторую неделю</text>
{''.join(components(r) for r in rows)}
<path d="M122 380H502" stroke="#81908a" stroke-width="1"/>
<g fill="#4a6055" font-size="14" text-anchor="middle">
<text x="122" y="403">0</text><text x="217" y="403">5</text><text x="312" y="403">10</text><text x="407" y="403">15</text><text x="502" y="403">20</text>
</g>
<text x="30" y="437" font-size="14" fill="#485c52">Штриховка показывает нехватку, а не доступную воду.</text></g></svg>
'''
(root/'G-09-fig3-seasonal-flow.svg').write_text(img,encoding='utf-8')
