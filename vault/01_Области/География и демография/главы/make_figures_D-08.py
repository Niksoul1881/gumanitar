"""Plot WDI ages 65+ and OECD gross public pension outlays (PAG 2025, Table 8.2)."""
from csv import DictReader
from pathlib import Path
here=Path(__file__).parent
def read(n):
    with (here/n).open(newline="",encoding="utf-8") as f:
        return list(DictReader(f))
def svg(title,subtitle,desc,h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="810" height="{h}" viewBox="0 0 810 {h}" role="img" aria-labelledby="t d">',
        f'<title id="t">{title}</title><desc id="d">{desc}</desc>',
        f'<rect width="810" height="{h}" rx="14" fill="#f3f6f1"/>',
        '<g font-family="system-ui, sans-serif" fill="#203936">',
        f'<text x="32" y="46" font-weight="700" font-size="29">{title}</text>',
        f'<text x="32" y="80" font-size="19">{subtitle}</text>']
def save(n,p):
    (here/n).write_bytes(("\n".join(p+['</g></svg>'])+"\n").encode())
rows=read("D-08-wdi.csv")
assert [int(r["year"]) for r in rows]==[1990,2000,2010,2020,2023]
p=svg("Япония и Италия: возрастная структура","Жители 65+ в населении страны, %",
      "Япония с 12,2 до 29,6 процента, Италия с 15,0 до 24,2 процента. Точки по избранным годам.",454)
for n in (0,10,20,30):
    yy=333-7.5*n
    p.append(f'<path d="M75 {yy:.1f}H688" stroke="#a9bcb7"/><text x="62" y="{yy+6:.1f}" text-anchor="end" font-size="16">{n}</text>')
def x(year):
    return 78+(year-1990)*18.3
for r in rows:
    y=int(r["year"])
    p.append(f'<text x="{x(y):.1f}" y="361" text-anchor="middle" font-size="16">{y}</text>')
for k,name,color,dash,lx in (("japan_age_65_plus_pct","Япония","#175c6c","",36),("italy_age_65_plus_pct","Италия","#8e491f",' stroke-dasharray="8 5"',209)):
    values=[(int(r["year"]),float(r[k])) for r in rows]
    points=" ".join(f"{x(a):.1f},{333-7.5*b:.1f}" for a,b in values)
    p.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="4"{dash}/>')
    for a,b in values:
        p.append(f'<circle cx="{x(a):.1f}" cy="{333-7.5*b:.1f}" r="5" fill="{color}"><title>{name} {a}: {b:.1f}%</title></circle>')
    a,b=values[-1]
    label=f"{b:.1f}".replace(".",",")
    p.append(f'<text x="{x(a)+15:.1f}" y="{339-7.5*b:.1f}" font-size="18" font-weight="700" fill="{color}">{label}%</text>')
    p.append(f'<path d="M{lx} 395h30" stroke="{color}" stroke-width="4"{dash}/><text x="{lx+40}" y="401" font-size="17">{name}</text>')
p += ['<text x="32" y="433" font-size="16">Данные: WDI, выбранные годы. Не доля получателей пенсий.</text>']
save("D-08.svg",p)
rows=read("D-08-oecd-outlays.csv")
pairs=[(r["country"],float(r["gross_public_cash_old_age_survivor_benefits_pct_gdp"])) for r in rows if r["year"]=="2020"]
assert pairs==[("Italy",17.4),("Japan",9.6),("Netherlands",6.8)]
p=svg("Государственные выплаты, 2020 год","Денежные выплаты по старости и потере кормильца, % ВВП",
      "Италия 17,4 процента ВВП, Япония 9,6, Нидерланды 6,8. Валовые государственные расходы.",390)
left, scale=182,27
for n in (0,5,10,15,20):
    xx=left+n*scale
    p.append(f'<path d="M{xx} 109V302" stroke="#a9bcb7"/><text x="{xx}" y="327" font-size="16" text-anchor="middle">{n}</text>')
names=["Италия","Япония","Нидерланды"]
for i,(_,v) in enumerate(pairs):
    y=128+i*56
    label=f"{v:.1f}".replace(".",",")
    p += [f'<text x="32" y="{y+25}" font-size="20" font-weight="650">{names[i]}</text>',
          f'<rect x="{left}" y="{y}" width="{v*scale:.1f}" height="34" rx="3" fill="#216d76"/>',
          f'<text x="{left+v*scale+11:.1f}" y="{y+25}" font-size="19">{label}</text>']
p += ['<text x="32" y="359" font-size="16">Данные: ОЭСР, Pensions at a Glance 2025, таблица 8.2.</text>']
save("D-08-fig4-pension-outlays.svg",p)
