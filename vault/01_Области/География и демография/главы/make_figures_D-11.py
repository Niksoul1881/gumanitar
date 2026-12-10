"""Plot Ember 2022–2023 coal comparison and selected German 2024 scopes.
Germany's gross-consumption share was described as approximate in the reference.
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
rows=read("D-11-ember.csv")
years=[int(r["year"]) for r in rows]
assert years==[2022,2023]
values=[list(r.values())[1:] for r in rows]
a,b=[[float(v) for v in group] for group in zip(*values)]
assert a==[10288,10434] and b==[35.7,35.4]
p=svg("Уголь: выработка выросла, доля снизилась","Мировая электрогенерация · два показателя с разными шкалами",
      "В 2022 и 2023 году 10288 и 10434 тераватт-часа. Доли 35,7 и 35,4 процента.",504)
for k,(vals,title,maxv,ticks) in enumerate(((a,"Угольная выработка, ТВт·ч",12000,(0,4000,8000,12000)),(b,"Доля угля в выработке, %",40,(0,10,20,30,40)))):
    ox=28+k*400
    p.append(f'<text x="{ox}" y="128" font-size="20" font-weight="650">{title}</text>')
    for n in ticks:
        yy=384-n/maxv*220
        text=f"{n:,}".replace(","," ")
        p.append(f'<path d="M{ox+58} {yy:.1f}h295" stroke="#adbfba"/><text x="{ox+50}" y="{yy+6:.1f}" font-size="15" text-anchor="end">{text}</text>')
    for i,(year,v) in enumerate(zip(years,vals)):
        x=ox+100+132*i
        h=v/maxv*220
        txt=f"{v:,.0f}".replace(","," ") if k==0 else f"{v:.1f}".replace(".",",")+" %"
        p.append(f'<rect x="{x}" y="{384-h:.1f}" width="88" height="{h:.1f}" rx="4" fill="{("#537e79" if i==0 else "#216c77")}"/>')
        p.append(f'<text x="{x+44}" y="{374-h:.1f}" text-anchor="middle" font-size="18" font-weight="650">{txt}</text>')
        p.append(f'<text x="{x+44}" y="412" text-anchor="middle" font-size="17">{year}</text>')
p += ['<text x="32" y="458" font-size="17">Данные: Ember, Global Electricity Review 2024.</text>',
      '<text x="32" y="482" font-size="16">График показывает две исторические точки, а не текущую тенденцию.</text>']
save("D-11.svg",p)
rows=read("D-11-germany-scopes-2024.csv")
assert [float(r["share_pct"]) for r in rows]==[62.7,58.6,59.0,54.0]
p=svg("Германия, 2024: у процентов разный охват","Возобновляемая доля, % по опубликованным определениям",
     "Фраунгофер: 62,7 публичная нетто, 58,6 общая нетто. SMARD 59,0. Примерно 54,0 в валовом потреблении.",500)
left,scale=301,5.9
for n in (0,10,20,30,40,50,60,70):
    x=left+n*scale
    p.append(f'<path d="M{x:.1f} 110V355" stroke="#a9bcb7"/><text x="{x:.1f}" y="378" font-size="16" text-anchor="middle">{n}</text>')
names=["Публичная нетто-выработка","Общая нетто-выработка","Серия SMARD","Валовое потребление"]
for i,(r,name) in enumerate(zip(rows,names)):
    y=128+55*i
    v=float(r["share_pct"])
    lab=("≈ " if i==3 else "")+f"{v:.1f}".replace(".",",")
    p.append(f'<text x="27" y="{y+22}" font-size="18">{name}</text>')
    p.append(f'<rect x="{left}" y="{y}" width="{v*scale:.1f}" height="31" rx="3" fill="{("#216c77" if i<2 else "#906027")}"/><text x="{left+v*scale+8:.1f}" y="{y+22}" font-size="18">{lab}</text>')
p += ['<text x="30" y="423" font-size="17">Верхние две строки: Fraunhofer ISE. Нижние: сетевое агентство и AGEE-Stat.</text>',
      '<text x="30" y="451" font-size="16">Разность столбцов не измеряет рост во времени.</text>']
save("D-11-fig4-germany-scopes.svg",p)
