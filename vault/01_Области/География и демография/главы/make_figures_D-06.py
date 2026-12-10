"""Plot WDI crude rates and national Korean natural change.
WDI: SP.DYN.CBRT.IN and SP.DYN.CDRT.IN; KOR historical vital-statistics table.
"""
from csv import DictReader
from pathlib import Path

here=Path(__file__).parent
def read(n):
    with (here/n).open(newline="",encoding="utf-8") as f:
        return list(DictReader(f))
def svg(title, subtitle, desc):
    return ['<svg xmlns="http://www.w3.org/2000/svg" width="810" height="476" viewBox="0 0 810 476" role="img" aria-labelledby="t d">',
      f'<title id="t">{title}</title><desc id="d">{desc}</desc>',
      '<rect width="810" height="476" rx="14" fill="#f3f6f1"/>',
      '<g font-family="system-ui, sans-serif" fill="#203936">',
      f'<text x="32" y="46" font-weight="700" font-size="29">{title}</text>',
      f'<text x="32" y="80" font-size="19">{subtitle}</text>']
def save(n,p):
    (here/n).write_bytes(("\n".join(p+['</g></svg>'])+"\n").encode())
rows=read("D-06-wdi-rates.csv")
assert [int(r["year"]) for r in rows]==list(range(1960,2021,10))
p=svg("Республика Корея: рождения и смерти",
      "Грубые коэффициенты, на тысячу жителей",
      "Семь точек WDI. В 1970 году 31,2 рождения и 8 смертей, в 2020 году 5,3 рождения и 5,9 смерти.")
for n in (0,10,20,30,40):
    yy=334-4.9*n
    p.append(f'<path d="M75 {yy:.1f}H740" stroke="#a9bcb7"/><text x="61" y="{yy+6:.1f}" text-anchor="end" font-size="16">{n}</text>')
for i,r in enumerate(rows):
    x=85+106*i
    p.append(f'<text x="{x}" y="363" text-anchor="middle" font-size="17">{r["year"]}</text>')
for k,name,color,dash,lx in (("births_per_thousand","Рождения","#175c6c","",37),("deaths_per_thousand","Смерти","#8e491f",' stroke-dasharray="8 5"',242)):
    coords=[(85+106*i,334-4.9*float(r[k])) for i,r in enumerate(rows)]
    points=" ".join(f"{x:.1f},{y:.1f}" for x,y in coords)
    p.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="4"{dash}/>')
    for i,(x,y) in enumerate(coords):
        p.append(f'<circle cx="{x}" cy="{y:.1f}" r="5" fill="{color}"><title>{rows[i]["year"]}: {rows[i][k]}</title></circle>')
    p.append(f'<path d="M{lx} 396h31" stroke="{color}" stroke-width="4"{dash}/><text x="{lx+41}" y="402" font-size="17">{name}</text>')
p += ['<text x="32" y="444" font-size="16">Данные: WDI. Линии соединяют выбранные точки, не дают точного года пересечения.</text>']
save("D-06.svg",p)
rows=read("D-06-kor-vitals.csv")
values=[(r["year"],int(r["live_births"])-int(r["deaths"])) for r in rows]
assert values==[("2016",125416),("2017",72237),("2018",28002),("2019",7566),("2020",-32611)]
p=svg("Республика Корея: естественное изменение",
      "Рождения минус смерти, человек · национальная годовая статистика",
      "С 125416 человек в 2016 году до минус 32611 в 2020 году. В 2019 году плюс 7566.")
for n in (-50000,0,50000,100000):
    yy=325-n/800
    label=f"{n:,}".replace(","," ").replace("-","−")
    p.append(f'<path d="M105 {yy:.1f}H763" stroke="{("#325954" if n==0 else "#a9bcb7")}"/><text x="90" y="{yy+5:.1f}" text-anchor="end" font-size="16">{label}</text>')
for i,(year,v) in enumerate(values):
    x=120+131*i
    target=325-v/800
    top=min(target,325)
    fill="#24707d" if v>0 else "#8e491f"
    label=(("+" if v>0 else "−")+f"{abs(v):,}").replace(","," ")
    py=target-9 if v>0 else target+19
    p.append(f'<rect x="{x}" y="{top:.1f}" width="88" height="{abs(v)/800:.1f}" rx="3" fill="{fill}"/><text x="{x+44}" y="{py:.1f}" text-anchor="middle" font-size="17" font-weight="700">{label}</text>')
    p.append(f'<text x="{x+44}" y="419" text-anchor="middle" font-size="17">{year}</text>')
p += ['<text x="32" y="453" font-size="16">Источник: национальная статистика. Миграция в этот баланс не включена.</text>']
save("D-06-fig4-natural-change.svg",p)
