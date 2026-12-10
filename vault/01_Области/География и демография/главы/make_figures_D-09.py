"""Plot rounded 2025 population values from WUP 2025 table 2.2.
Both columns refer to 2025, but come from different definitions and editions.
"""
from csv import DictReader
from pathlib import Path

here=Path(__file__).parent
with (here/"D-09-wup-city-definitions.csv").open(newline="",encoding="utf-8") as f:
    rows=list(DictReader(f))
assert len(rows)==4
names={"Jakarta":"Джакарта","Dhaka":"Дакка","Tokyo":"Токио","New Delhi":"Нью-Дели"}
p=['<svg xmlns="http://www.w3.org/2000/svg" width="810" height="530" viewBox="0 0 810 530" role="img" aria-labelledby="t d">',
   '<title id="t">Население одних и тех же городов по двум сериям</title>',
   '<desc id="d">Джакарта 42 и 12 млн, Дакка 37 и 25, Токио 33 и 37, Нью-Дели 30 и 35. Все числа на 2025 год.</desc>',
   '<rect width="810" height="530" rx="14" fill="#f3f6f1"/>',
   '<g font-family="system-ui, sans-serif" fill="#203936">',
   '<text x="32" y="46" font-weight="700" font-size="29">Один год, разные границы города</text>',
   '<text x="32" y="81" font-size="20">Население на 2025 год, млн человек</text>',
   '<rect x="34" y="108" width="22" height="15" rx="3" fill="#175c6c"/><text x="63" y="122" font-size="17">Выпуск 2025, общая методика</text>',
   '<rect x="34" y="137" width="22" height="15" rx="3" fill="#84613d"/><text x="63" y="151" font-size="17">Прогноз выпуска 2018, определения стран</text>']
left,scale=180,12.6
for n in (0,10,20,30,40):
    x=left+n*scale
    p.append(f'<path d="M{x:.1f} 174V444" stroke="#a9bcb7"/><text x="{x:.1f}" y="469" text-anchor="middle" font-size="17">{n}</text>')
for i,r in enumerate(rows):
    y=183+i*65
    p.append(f'<text x="33" y="{y+28}" font-size="21" font-weight="650">{names[r["city"]]}</text>')
    for j,(k,color) in enumerate((("wup2025_harmonized_millions","#175c6c"),("wup2018_forecast_millions","#84613d"))):
        a=int(r[k])
        yy=y+j*25
        p.append(f'<rect x="{left}" y="{yy}" width="{a*scale:.1f}" height="20" rx="4" fill="{color}"/><text x="{left+a*scale+8:.1f}" y="{yy+16}" font-size="17">{a}</text>')
p += ['<text x="32" y="504" font-size="17">Источник: ООН, World Urbanization Prospects 2025, таблица 2.2.</text></g></svg>']
(here/"D-09-fig4-city-definitions.svg").write_bytes(("\n".join(p)+"\n").encode())

with (here/"D-09-wdi.csv").open(newline="",encoding="utf-8") as f:
    series=list(DictReader(f))
assert series[0]["year"]=="1960" and series[-1]["year"]=="2025"
p=['<svg xmlns="http://www.w3.org/2000/svg" width="810" height="445" viewBox="0 0 810 445" role="img" aria-labelledby="t d">',
   '<title id="t">Бразилия и Индия: городская доля по национальным определениям</title>',
   '<desc id="d">Бразилия с 44,7 до 88,2 процента, Индия с 17,9 до 35,7 процента по серии Всемирного банка.</desc>',
   '<rect width="810" height="445" rx="14" fill="#f3f6f1"/>',
   '<g font-family="system-ui, sans-serif" fill="#203936">',
   '<text x="32" y="46" font-weight="700" font-size="29">Доля городского населения, %</text>',
   '<text x="32" y="80" font-size="19">Бразилия и Индия, национальные определения</text>']
def x(y):
    return 74+(y-1960)*9.4
def y(pct):
    return 331-2.22*pct
for n in (0,25,50,75,100):
    yy=y(n)
    p.append(f'<path d="M74 {yy:.1f}H697" stroke="#a9bcb7"/><text x="62" y="{yy+6:.1f}" text-anchor="end" font-size="16">{n}</text>')
for yy in (1960,1970,1980,1990,2000,2010,2020,2025):
    p.append(f'<text x="{x(yy):.1f}" y="356" text-anchor="middle" font-size="16">{yy}</text>')
for k,name,color,dash in (("brazil_urban_share_pct","Бразилия","#175c6c",""),("india_urban_share_pct","Индия","#8e491f",' stroke-dasharray="8 5"')):
    points=[(int(r["year"]),float(r[k])) for r in series]
    coords=" ".join(f"{x(a):.1f},{y(b):.1f}" for a,b in points)
    p.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="4"{dash}/>')
    for a,b in points:
        p.append(f'<circle cx="{x(a):.1f}" cy="{y(b):.1f}" r="4" fill="{color}"><title>{name}, {a}: {b:.1f}%</title></circle>')
    pct=f"{points[-1][1]:.1f}".replace(".",",")
    p.append(f'<text x="{x(2025)+13:.1f}" y="{y(points[-1][1])+6:.1f}" font-size="19" font-weight="700" fill="{color}">{pct}%</text>')
p += ['<path d="M36 387H66" stroke="#175c6c" stroke-width="4"/><text x="75" y="393" font-size="17">Бразилия</text>',
      '<path d="M201 387H231" stroke="#8e491f" stroke-width="4" stroke-dasharray="8 5"/><text x="242" y="393" font-size="17">Индия</text>',
      '<text x="32" y="423" font-size="16">Источник: World Bank WDI, SP.URB.TOTL.IN.ZS, отдельные годы.</text></g></svg>']
(here/"D-09.svg").write_bytes(("\n".join(p)+"\n").encode())
