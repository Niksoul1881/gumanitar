"""Plot NCEI station USW00012916, 1991–2020 monthly normals.
Source: NOAA NCEI Summary of Monthly Normals, page 2, Precipitation – Mean.
The CSV retains published inches, including the separately published annual line.
"""
from csv import DictReader
from decimal import Decimal as D
from pathlib import Path

here = Path(__file__).parent
with (here / "D-02-msy-normals.csv").open(encoding="utf-8", newline="") as src:
    series = {row["month"]: D(row["precipitation_in"]) for row in DictReader(src)}
keys = [f"{i:02}" for i in range(1, 13)]
assert list(series) == keys + ["annual"]
assert sum(series[k] for k in keys[5:8]) == D("21.32")
assert series["annual"] == D("63.35")
values = [series[k] * D("25.4") for k in keys]
assert max(values) < 200
months = "янв фев мар апр май июн июл авг сен окт ноя дек".split()
p = ['<svg xmlns="http://www.w3.org/2000/svg" width="780" height="510" viewBox="0 0 780 510" role="img" aria-labelledby="t d">',
     '<title id="t">Новый Орлеан: нормы осадков по месяцам</title>',
     '<desc id="d">Станция аэропорта, 1991–2020. Максимум в июне, 193,5 мм. Минимум в октябре, 94,0 мм.</desc>',
     '<rect width="780" height="510" rx="14" fill="#f3f8f6"/>',
     '<g font-family="system-ui, sans-serif" fill="#132c35">',
     '<text x="34" y="46" font-size="29" font-weight="700">Новый Орлеан: месячные нормы осадков</text>',
     '<text x="34" y="79" font-size="20">Станция аэропорта USW00012916 · 1991–2020</text>',
     '<text x="28" y="109" font-size="17">мм</text>']
y0, span = 394, D("1.32")
for n in range(0, 201, 50):
    y = y0 - n * span
    p.append(f'<path d="M66 {y}H746" stroke="#92adb0" stroke-width="1"/><text x="56" y="{y+6}" text-anchor="end" font-size="18">{n}</text>')
for i, (month, v) in enumerate(zip(months, values)):
    x, h = 75 + i * 56, v * span
    color = "#155969" if i in (5, 9) else "#367a85"
    p.append(f'<rect x="{x}" y="{y0-h:.2f}" width="43" height="{h:.2f}" rx="3" fill="{color}"><title>{month}: {v:.1f} мм</title></rect>')
    p.append(f'<text x="{x+21.5}" y="419" text-anchor="middle" font-size="18">{month}</text>')
    if i in (5, 9):
        label = f"{v:.1f}".replace(".", ",")
        p.append(f'<text x="{x+21.5}" y="{y0-h-9:.2f}" text-anchor="middle" font-weight="700" font-size="19">{label}</text>')
p += ['<text x="34" y="456" font-size="18">Данные: NOAA NCEI. Исходные дюймы × 25,4.</text>',
      '<text x="34" y="481" font-size="18">Нормы станции, не наблюдения отдельного года.</text></g></svg>']
(here / "D-02-fig4-msy-normals.svg").write_bytes(("\n".join(p) + "\n").encode("utf-8"))
