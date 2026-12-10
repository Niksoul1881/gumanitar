"""Plot reported Cal BC center ± reported 2 sigma from Colledge et al. (2004), Table 2.
Source: https://doi.org/10.1086/422086
These are the table's reported values, not newly calibrated dates.
"""
from csv import DictReader
from html import escape
from pathlib import Path

here = Path(__file__).parent
with (here / "D-03-levant-dates.csv").open(newline="", encoding="utf-8") as f:
    rows = list(DictReader(f))
assert len(rows) == 9
sites = {"Iraq ed-Dubb": ("Ирак эд-Дубб", "#176d68"),
         "Tell Aswad": ("Телль-Асвад", "#684d83"),
         "Jericho": ("Иерихон", "#915315")}
rows = sorted(rows, key=lambda a: (list(sites).index(a["site"]), -int(a["cal_bce"]), a["lab_id"]))
def x(year):
    assert 7800 <= year <= 10100
    return 222 + (10100-year)*0.247

p = ['<svg xmlns="http://www.w3.org/2000/svg" width="820" height="650" viewBox="0 0 820 650" role="img" aria-labelledby="t d">',
     '<title id="t">Радиоуглеродные датировки трёх памятников Леванта</title>',
     '<desc id="d">Девять строк из таблицы Колледж и соавторов: центр Cal BC и опубликованная величина 2 сигма в каждую сторону. Часть диапазонов пересекается.</desc>',
     '<rect width="820" height="650" rx="14" fill="#f3f6f1"/>',
     '<g font-family="system-ui,sans-serif" fill="#203936">',
     '<text x="30" y="46" font-size="29" font-weight="700">Как читать датировки трёх памятников</text>',
     '<text x="30" y="80" font-size="21">Точка: Cal BC. Отрезок: плюс-минус табличное 2σ.</text>',
     '<text x="224" y="119" font-size="17">Раньше</text><text x="785" y="119" text-anchor="end" font-size="17">Позже</text>']
for year in (10000, 9500, 9000, 8500, 8000):
    a=x(year)
    p.append(f'<path d="M{a:.2f} 132V539" stroke="#adbfba"/><text x="{a:.2f}" y="564" text-anchor="middle" font-size="16">{year}</text>')
for i, row in enumerate(rows):
    name, color = sites[row["site"]]
    year, k = int(row["cal_bce"]), int(row["reported_2sigma"])
    y = 157 + 44*i
    lab = escape(row["lab_id"])
    if i in (0,3,5):
        p.append(f'<text x="22" y="{y+5}" font-size="17" font-weight="700" fill="{color}">{name}</text>')
    a,b,c = x(year+k),x(year-k),x(year)
    p.extend((f'<text x="125" y="{y+5}" font-size="17">{lab}</text>',
              f'<path d="M{a:.2f} {y}H{b:.2f}M{a:.2f} {y-6}v12M{b:.2f} {y-6}v12" fill="none" stroke="{color}" stroke-width="3"/>',
              f'<circle cx="{c:.2f}" cy="{y}" r="6" fill="{color}"><title>{lab}: {year} ± {k} лет</title></circle>'))
p += ['<text x="784" y="592" text-anchor="end" font-size="17">годы до н. э.</text>',
      '<text x="30" y="622" font-size="17">Данные: Колледж и соавт. (2004), таблица 2. Не длительность выращивания.</text></g></svg>']
(here/"D-03-fig4-levant-dates.svg").write_bytes(("\n".join(p)+"\n").encode())
