import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parent
land=json.loads((ROOT/'G-04-land.geojson').read_text(encoding='utf-8'))
def xy(lon,lat):
    return 32+(lon+29)*5.97, 94+(57-lat)*4.27
def ring(line):
    return 'M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in (xy(*p[:2]) for p in line))+' Z'
def polys(g):
    return [g['coordinates']] if g['type']=='Polygon' else g['coordinates']
paths=''.join('<path d="'+' '.join(ring(r) for r in p)+'"/>' for f in land['features'] for p in polys(f['geometry']) if any(-30<x<69 and -48<y<58 for x,y,*_ in p[0]))
def routes(points,color,dash=''):
    d='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in (xy(*p) for p in points))
    return f'<path d="{d}" fill="none" stroke="#fcf7ed" stroke-width="8"/><path d="{d}" fill="none" stroke="{color}" stroke-width="4" {dash}/>'
def label(lon,lat,s,extra=''):
    x,y=xy(lon,lat)
    return f'<text x="{x:.0f}" y="{y:.0f}" {extra}>{escape(s)}</text>'
via=[(-12,36),(-5.65,35.86),(2,37.7),(11,37.6),(14,35.8),(24,34.4),(31.9,31.25),(32.4,29.9),(36.7,23),(42.5,13),(45,12),(50,13),(61,15)]
around=[(-12,36),(-17,25),(-20,12),(-18,1),(-7,-12),(6,-23),(14,-34),(21,-37),(33,-35),(43,-29),(52,-17),(61,0),(61,15)]
x,y=xy(32.4,30.5)
defs='<defs><clipPath id="frame"><rect x="32" y="94" width="574" height="437" rx="8"/></clipPath></defs>'
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="638" height="630" viewBox="0 0 638 630" role="img" aria-labelledby="heading description">
<title id="heading">Два пути между Атлантикой и Индийским океаном</title>
<desc id="description">Короткий путь через Суэц и Красное море и обход Африки через мыс Доброй Надежды. Линии условны. Береговая линия Natural Earth 1:110m. Карта не для навигации.</desc>
{defs}
<rect width="638" height="630" rx="15" fill="#fbf8ee"/>
<g font-family="system-ui, sans-serif">
<text x="32" y="38" font-size="24" font-weight="700" fill="#182522">Суэц и обход Африки</text>
<text x="32" y="67" font-size="16" fill="#374c4b">Один груз может пройти разными путями</text>
<rect x="32" y="94" width="574" height="437" rx="8" fill="#dcecf0"/>
<g clip-path="url(#frame)" stroke-linejoin="round" stroke-linecap="round">
<g fill="#e9dcc0" stroke="#948265" stroke-width="1" fill-rule="evenodd">{paths}</g>
{routes(around,'#235579','stroke-dasharray="8 5"')}{routes(via,'#a13120')}
<circle cx="{x:.1f}" cy="{y:.1f}" r="5.8" fill="#a13120" stroke="#fff9ef" stroke-width="2"/>
<path d="M{x+4:.1f} {y-5:.1f} L{x+24:.1f} {y-29:.1f} h32" fill="none" stroke="#873426" stroke-width="1.7"/>
<g font-size="16" font-weight="680" fill="#233e37">
{label(43,38.2,'Суэц','fill="#7a2c20" paint-order="stroke" stroke="#fbf8ee" stroke-width="4"')}
{label(4,8,'АФРИКА','letter-spacing="1.7"')}
{label(2,50,'ЕВРОПА','letter-spacing="1.5"')}
{label(-25,-14,'Атлантический','fill="#28566a" font-size="14"')}
{label(-25,-19,'океан','fill="#28566a" font-size="14"')}
{label(44,-24,'Индийский','fill="#28566a" font-size="14"')}
{label(44,-29,'океан','fill="#28566a" font-size="14"')}
{label(6,-43,'Мыс Доброй Надежды','font-size="14"')}
</g></g>
<rect x="32" y="94" width="574" height="437" rx="8" fill="none" stroke="#95afb3"/>
<path d="M34 562 h42" stroke="#a13120" stroke-width="4"/>
<text x="88" y="567" font-size="15" fill="#283f3a">Через канал</text>
<path d="M297 562 h42" stroke="#235579" stroke-width="4" stroke-dasharray="8 5"/>
<text x="350" y="567" font-size="15" fill="#283f3a">Вокруг Африки</text>
<text x="32" y="601" font-size="14" fill="#425856">Береговая линия: Natural Earth • Маршруты схематичны</text>
</g></svg>'''
(ROOT/'G-04-fig3-suez-map.svg').write_text(svg+'\n',encoding='utf-8')
