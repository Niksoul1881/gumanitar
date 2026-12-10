"""Plot long-term UK migration from the ONS release of 27 November 2025.
The net is the released estimate, not the difference of rounded components.
"""
from csv import DictReader
from pathlib import Path

here=Path(__file__).parent
with (here/"D-05-uk-flow.csv").open(newline="",encoding="utf-8") as f:
    data={int(r["year_ending_june"]):[int(r[k]) for k in ("inflow_thousands","outflow_thousands","net_thousands")] for r in DictReader(f)}
assert data == {2024:[1299,650,649],2025:[898,693,204]}
p=['<svg xmlns="http://www.w3.org/2000/svg" width="810" height="460" viewBox="0 0 810 460" role="img" aria-labelledby="t d">',
   '<title id="t">Великобритания: долгосрочный приток, отток и сальдо</title>',
   '<desc id="d">За год к июню 2024 года 1299, 650, 649 тысяч соответственно; за год к июню 2025 года 898, 693, 204 тысячи. Сальдо рассчитано ONS до округления.</desc>',
   '<rect width="810" height="460" rx="14" fill="#f3f6f1"/>',
   '<g font-family="system-ui, sans-serif" fill="#203936">',
   '<text x="32" y="46" font-weight="700" font-size="29">Потоки и сальдо — разные величины</text>',
   '<text x="32" y="79" font-size="20">Великобритания, 12 месяцев к июню · тыс. человек</text>',
   '<rect x="34" y="103" width="22" height="15" rx="3" fill="#577c78"/><text x="63" y="117" font-size="17">2024</text>',
   '<rect x="139" y="103" width="22" height="15" rx="3" fill="#155c71"/><text x="169" y="117" font-size="17">2025, предварительно в этом выпуске</text>']
left=185
step=0.403
for n in (0,250,500,750,1000,1250):
    x=left+n*step
    p.append(f'<path d="M{x:.1f} 139V374" stroke="#a9bcb7"/><text x="{x:.1f}" y="397" text-anchor="middle" font-size="16">{n}</text>')
for i,name in enumerate(("Приток","Отток","Сальдо")):
    y=153+i*77
    p.append(f'<text x="35" y="{y+25}" font-size="21" font-weight="650">{name}</text>')
    for j,(year,color) in enumerate(((2024,"#577c78"),(2025,"#155c71"))):
        a=data[year][i]
        yy=y+j*28
        label=(("+" if i==2 else "")+f"{a:,}").replace(","," ")
        p.append(f'<rect x="{left}" y="{yy}" width="{a*step:.1f}" height="22" rx="4" fill="{color}"/><text x="{left+a*step+8:.1f}" y="{yy+17}" font-size="17">{label}</text>')
p += ['<text x="32" y="432" font-size="16">Источник: ONS, 27.11.2025. Сальдо рассчитано до округления.</text></g></svg>']
(here/"D-05-fig4-uk-flows.svg").write_bytes(("\n".join(p)+"\n").encode())
