"""Plot revisions derived from U.S. Census Table 2 and WPP comparison ranges.
The printed household difference is inconsistent; arithmetic uses vintage rows.
Projections are approximate billions from the WPP 2024 summary text.
"""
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
rows=read("D-17-census-vintage.csv")
keys=("household_population","group_quarters_population","resident_population")
assert all(r["reference_date"]=="2020-04-01" for r in rows)
assert all(int(r[keys[0]])+int(r[keys[1]])==int(r[keys[2]]) for r in rows)
d=[int(rows[1][k])-int(rows[0][k]) for k in keys]
assert d==[-477807,478046,239] and d[0]+d[1]==d[2]
p=svg("Пересмотр базы: одна дата, две версии","Выпуск 2022 минус выпуск 2021 · жители на 1 апреля 2020 года",
      "Домохозяйства минус 477807, места коллективного размещения плюс 478046. Чистая сумма плюс 239.",430)
xc,scale=404,0.00057
for n in (-500000,-250000,0,250000,500000):
    xx=xc+scale*n
    lab=f"{n//1000}".replace("-","−")
    p.append(f'<path d="M{xx:.1f} 111V302" stroke="{("#3f6360" if n==0 else "#a9bcb7")}"/>')
    p.append(f'<text x="{xx:.1f}" y="327" font-size="16" text-anchor="middle">{lab}</text>')
for i,(v,k) in enumerate(zip(d,("Частные домохозяйства","Коллективное размещение","Национальный итог"))):
    yy=130+i*57
    lab=(("+" if v>0 else "−")+f"{abs(v):,}").replace(","," ")
    p.append(f'<text x="34" y="{yy-5}" font-size="17">{k}</text>')
    xx=xc if v>=0 else xc+v*scale
    p.append(f'<rect x="{xx:.1f}" y="{yy}" width="{abs(v)*scale:.3f}" height="22" fill="{("#226b74" if v>0 else "#8b5026")}"/>')
    tx=xc+v*scale+(10 if v>0 else -10)
    p.append(f'<text x="{tx:.1f}" y="{yy+17}" text-anchor="{("start" if v>0 else "end")}" font-size="17" font-weight="700">{lab}</text>')
p += ['<text x="32" y="360" font-size="17">Длина — тыс. человек по горизонтальной оси, подписи — человек.</text>',
      '<text x="32" y="395" font-size="16">Данные: Бюро переписи США, пересчёт из двух строк таблицы 2.</text>']
save("D-17.svg",p)
rows=read("D-17-world-projection-2100.csv")
assert all(r["year"]=="2100" for r in rows)
p=svg("Мир в 2100 году: две модельные оценки","95%-е интервалы проекций в рамках разных моделей · млрд человек",
      "WPP 2024: центральное 10,2, от 9,0 до 11,4. IHME 2020: 8,8, от 6,8 до 11,8.",398)
def x(v):
    return 183+(v-6)*94
for num in range(6,13):
    xx=x(num)
    p.append(f'<path d="M{xx} 117V290" stroke="#a9bcb7"/><text x="{xx}" y="315" text-anchor="middle" font-size="17">{num}</text>')
for i,r in enumerate(rows):
    a,c,b=(float(r[k]) for k in ("lower_95_billions","central_billions","upper_95_billions"))
    assert a<c<b
    yy=164+i*74
    col=("#226b74","#8b5026")[i]
    p.append(f'<text x="32" y="{yy+7}" font-size="20" font-weight="650">{r["release"]}</text>')
    p.append(f'<path d="M{x(a):.1f} {yy}H{x(b):.1f}M{x(a):.1f} {yy-8}v16M{x(b):.1f} {yy-8}v16" fill="none" stroke="{col}" stroke-width="4"/>')
    p.append(f'<circle cx="{x(c):.1f}" cy="{yy}" r="7" fill="{col}"/>')
    for v in (a,c,b):
        lab=f"{v:.1f}".replace(".",",")
        p.append(f'<text x="{x(v):.1f}" y="{yy-17}" text-anchor="middle" font-size="17">{lab}</text>')
p += ['<text x="32" y="350" font-size="17">Точка — центральное значение, отрезок — интервал модели.</text>',
      '<text x="32" y="378" font-size="16">Данные: ООН, World Population Prospects 2024, глава IV.</text>']
save("D-17-fig4-projections.svg",p)
