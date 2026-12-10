"""Rebuild the Panama Canal transit figure from the cited annual report table."""
from pathlib import Path
from xml.sax.saxutils import escape
import csv

HERE = Path(__file__).resolve().parent
DATA = HERE / "D-12-panama-transits.csv"
with DATA.open(encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
total = [int(r["value"]) for r in rows if r["kind"] == "total"]
changes = [(r["label_ru"], int(r["value"])) for r in rows if r["kind"] == "net_change"]
assert len(total) == 2 and len(changes) == 10 and sum(v for _, v in changes) == total[1]-total[0]

def fmt(x):
    return f"{x:,}".replace(",", " ")

def text(x, y, value, *, size=18, fill="#233e40", weight=500, align="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{fill}" font-weight="{weight}">{escape(str(value))}</text>'

s = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="830" height="672" viewBox="0 0 830 672" role="img" aria-labelledby="t d">',
    '<title id="t">Панамский канал: число транзитов и изменение по сегментам</title>',
    '<desc id="d">В финансовом 2024 году 11240, в 2025 году 13404 прохода. Самая крупная прибавка у сухогрузов: 952. Для судов со СПГ число сократилось на 54.</desc>',
    '<rect width="830" height="672" rx="20" fill="#f3f5ef"/>',
    '<g font-family="system-ui, sans-serif">',
    text(32,44,"Панамский канал: проходы, не тонны",size=27,weight=750),
    text(32,76,"Финансовые годы, все категории сопоставимого ряда",size=17),
]
for i,y in enumerate((116,161)):
    x0 = 151
    bar = round(505*total[i]/15000)
    s += [text(32,y+16,f"ФГ {2024+i}",weight=650),
          f'<rect x="{x0}" y="{y}" width="{bar}" height="22" rx="4" fill="#277c75"/>',
          text(x0+bar+14,y+17,fmt(total[i]),weight=700)]
s += [text(32,223,"Изменение числа проходов по сегментам",size=22,weight=760),
      text(32,248,"ФГ 2025 минус ФГ 2024, знак определяет направление",size=16),
      '<line x1="322" y1="264" x2="322" y2="610" stroke="#688680" stroke-width="1.5"/>']
for i,(label,v) in enumerate(changes):
    y = 273+i*33
    w = abs(v)*0.43
    x = 322 if v >= 0 else 322-w
    color = "#277c75" if v >= 0 else "#a54732"
    s += [text(32,y+14,label,size=17),
          f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="18" rx="3" fill="{color}"/>',
          text(322+w+9 if v >= 0 else 322-w-8,y+14,f"{v:+d}".replace("-","−"),size=16,fill=color,weight=750,align="start" if v >= 0 else "end")]
s += [text(32,644,"Источник: Администрация Панамского канала, годовой отчёт 2025.",size=16),"</g></svg>"]
(HERE/"D-12-fig5-panama-transits.svg").write_text("\n".join(s)+"\n",encoding="utf-8")
