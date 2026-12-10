"""Plot WDI AQUASTAT water stress and agriculture withdrawal share in 2022."""
from csv import DictReader
from pathlib import Path
here=Path(__file__).parent
with (here/"D-10-wdi-water-2022.csv").open(newline="",encoding="utf-8") as f:
    rows=list(DictReader(f))
assert all(r["year"]=="2022" for r in rows) and {r["country"] for r in rows}=={"EGY","ESP","BRA"}
p=['<svg xmlns="http://www.w3.org/2000/svg" width="810" height="660" viewBox="0 0 810 660" role="img" aria-labelledby="t d">',
   '<title id="t">Вода: два показателя с разными знаменателями</title>',
   '<desc id="d">Водный стресс Египта, Испании, Бразилии: 141,2, 43,3 и 1,5 процента. Доля сельского хозяйства: 79,2, 65,3 и 60,8 процента соответственно.</desc>',
   '<rect width="810" height="660" rx="14" fill="#f3f6f1"/>',
   '<g font-family="system-ui, sans-serif" fill="#203936">',
   '<text x="32" y="46" font-weight="700" font-size="29">Оба в процентах, но знаменатели разные</text>',
   '<text x="32" y="80" font-size="19">Египет, Испания и Бразилия · 2022 год</text>']
names={"EGY":"Египет","ESP":"Испания","BRA":"Бразилия"}
panels=[
 ("А · Водный стресс, % доступных ресурсов","water_stress_pct",(0,50,100,150),150,"#236b76"),
 ("Б · Сельское хозяйство, % общего забора","agricultural_share_of_withdrawals_pct",(0,25,50,75,100),100,"#936027")
]
left=174
for i,(title,key,ticks,maxval,color) in enumerate(panels):
    oy=113+i*254
    scale=548/maxval
    p.append(f'<text x="32" y="{oy+15}" font-size="20" font-weight="650">{title}</text>')
    for n in ticks:
        x=left+n*scale
        p.append(f'<path d="M{x:.1f} {oy+33}V{oy+184}" stroke="#a9bcb7"/><text x="{x:.1f}" y="{oy+204}" text-anchor="middle" font-size="16">{n}</text>')
    for j,r in enumerate(rows):
        value=float(r[key])
        yy=oy+44+j*44
        label=f"{value:.1f}".replace(".",",")
        p.append(f'<text x="31" y="{yy+21}" font-size="19">{names[r["country"]]}</text>')
        p.append(f'<rect x="{left}" y="{yy}" width="{value*scale:.1f}" height="28" fill="{color}" rx="3"/><text x="{left+value*scale+9:.1f}" y="{yy+20}" font-size="17">{label}</text>')
p += ['<text x="32" y="625" font-size="16">Данные: WDI / AQUASTAT. Шкалы панелей разные, значения округлены.</text></g></svg>']
(here/"D-10-fig4-water-2022.svg").write_bytes(("\n".join(p)+"\n").encode())
