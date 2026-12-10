"""Plot a disclosed selection from the World Bank Enterprise Survey, 2012."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
with (HERE/"D-16-wb-transport-obstacle-2012.csv").open(newline="", encoding="utf-8") as file:
    rows=[(r["region_ru"],float(r["major_constraint_percent"])) for r in csv.DictReader(file)]
assert len(rows)==6 and len(set(name for name,v in rows))==6

def t(x,y,v,*,size=17,weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="#243f45" font-weight="{weight}">{escape(str(v))}</text>'

s=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="532" viewBox="0 0 840 532" role="img" aria-labelledby="t d">',
    '<title id="t">Транспорт как серьёзное ограничение по ответам фирм, 2012</title>',
    '<desc id="d">Шесть выбранных регионов. От 42,6 процента в Ростовской области до 2,5 процента в Белгородской области. Доля по выборке России в отчёте 19 процентов.</desc>',
    '<rect width="840" height="532" rx="20" fill="#eef4f3"/><g font-family="system-ui, sans-serif">',
    t(31,43,"Транспорт как серьёзное ограничение",size=27,weight=760),
    t(31,74,"Доля фирм по ответам, 2012. Шесть выбранных регионов.",size=17),
]
x0,scale=301,9.3
s += [f'<line x1="{x0+19*scale:.1f}" x2="{x0+19*scale:.1f}" y1="122" y2="410" stroke="#a54732" stroke-width="2" stroke-dasharray="4 4"/>',
      t(x0+19*scale+6,117,"19,0 % по выборке России",size=14,weight=700)]
for k,(region,v) in enumerate(rows):
    y=137+k*45
    s += [t(31,y+20,region,weight=630),
          f'<rect x="{x0}" y="{y}" width="{v*scale:.2f}" height="25" rx="4" fill="#23746e"/>',
          t(x0+v*scale+9,y+19,f"{v:.1f}".replace(".",","),weight=750)]
s += [t(31,458,"Ответы фирм, не измерение качества дорог. Не все регионы опрошены.",size=16),
      t(31,501,"Источник: Всемирный банк, Enterprise Survey, рисунок 18 и таблица 4.",size=16),"</g></svg>"]
(HERE/"D-16-fig5-wb-transport-obstacle.svg").write_text("\n".join(s)+"\n",encoding="utf-8")
