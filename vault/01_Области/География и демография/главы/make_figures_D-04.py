"""Plot Chicago municipal populations and decadal net differences.
Source: Statistical Abstract of the United States, 1910, Table 23.
Territories are not held constant. The 1889 annotation identifies an event,
not the share of the change that the event can explain.
"""
from csv import DictReader
from pathlib import Path

here = Path(__file__).parent
with (here/"D-04-chicago-census.csv").open(newline="",encoding="utf-8") as f:
    data = [(int(r["year"]),int(r["population"])) for r in DictReader(f)]
assert [y for y,_ in data] == list(range(1840,1920,10))
delta = {b: p1 - p0 for ((_,p0),(b,p1)) in zip(data,data[1:])}
assert delta[1890] == 596665 and delta[1900] == 598725
def label(x):
    return f"{x:,}".replace(","," ")
def xx(year):
    return 102+(year-1840)*9.1

p = ['<svg xmlns="http://www.w3.org/2000/svg" width="820" height="670" viewBox="0 0 820 670" role="img" aria-labelledby="t d">',
     '<title id="t">Чикаго: переписное население и прирост за десятилетие</title>',
     '<desc id="d">Население и абсолютное изменение населения города в границах каждого года. Выделен период между 1880 и 1890 годами, включающий присоединения 1889 года.</desc>',
     '<rect width="820" height="670" rx="14" fill="#f3f6f1"/>',
     '<g font-family="system-ui,sans-serif" fill="#193634">',
     '<text x="30" y="46" font-size="29" font-weight="700">Чикаго в границах каждой переписи</text>',
     '<text x="30" y="81" font-size="20">А · Численность, млн жителей</text>',
     '<text x="30" y="351" font-size="20">Б · Изменение к прошлой переписи, тыс. жителей</text>']
top, bot = 289, 572
ys = lambda n: top-n/1_000_000*76
yb = lambda n: bot-n/1_000*0.265
for n in (0, 1_000_000, 2_000_000):
    y = ys(n)
    p.append(f'<path d="M92 {y}H759" stroke="#a2b9b1"/><text x="77" y="{y+6}" text-anchor="end" font-size="17">{n//1_000_000}</text>')
for n in (0, 200_000, 400_000, 600_000):
    y = yb(n)
    p.append(f'<path d="M92 {y}H759" stroke="#a2b9b1"/><text x="77" y="{y+6}" text-anchor="end" font-size="17">{n//1000}</text>')
points = " ".join(f"{xx(a):.2f},{ys(b):.2f}" for a,b in data)
p.append(f'<polyline points="{points}" fill="none" stroke="#146972" stroke-width="4"/>')
for year,pop in data:
    x,y = xx(year),ys(pop)
    p.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#146972"><title>{year}: {label(pop)} жителей</title></circle>')
    p.append(f'<text x="{x}" y="316" text-anchor="middle" font-size="17">{year}</text>')
for year,v in delta.items():
    center, yy = xx(year), yb(v)
    focus = year == 1890
    fill = "#8b4526" if focus else "#347980"
    p.append(f'<rect x="{center-24}" y="{yy}" width="48" height="{bot-yy}" rx="3" fill="{fill}"><title>{year-10}–{year}: +{label(v)}</title></rect>')
    p.append(f'<text x="{center}" y="599" text-anchor="middle" font-size="17">{year}</text>')
    if year in (1890,1900):
        p.append(f'<text x="{center}" y="{yy-8}" text-anchor="middle" font-size="16" font-weight="700">{label(v)}</text>')
p += ['<rect x="31" y="624" width="17" height="17" rx="2" fill="#8b4526"/>',
      '<text x="57" y="638" font-size="17">1880–1890: присоединения в 1889 г. Источник: Бюро переписи, табл. 23.</text>',
      '</g></svg>']
(here/"D-04-fig4-chicago.svg").write_bytes(("\n".join(p)+"\n").encode())
