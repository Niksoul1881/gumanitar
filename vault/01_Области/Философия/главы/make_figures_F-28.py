from pathlib import Path
import csv
rows=list(csv.DictReader(Path(__file__).with_name("F-28-overtime.csv").open(encoding="utf-8-sig")))
assert [int(r["threshold_hours"]) for r in rows]==[44,42,40]
xs=[173,350,527]
y=lambda h: 364-h*5
colors=['#2f594d','#2f594d','#2f594d']
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="473" viewBox="0 0 700 473" aria-labelledby="title description" role="img">
<title id="title">Порог сверхурочной оплаты по закону США 1938 года</title>
<desc id="description">44 часа в первый год, 42 во второй, 40 часов после второго года. Правовой порог, не средняя фактическая продолжительность работы.</desc>
<rect width="700" height="473" fill="#faf7ed" rx="22"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Когда начиналась сверхурочная оплата</text>
<text x="35" y="77" font-size="21" fill="#4a4155">Закон США 1938 года · часы работы в неделю</text>''']
for tick in range(0,51,10):
 v=y(tick)
 svg.append(f'''<line x1="79" x2="653" y1="{v}" y2="{v}" stroke="#c8c0c6"/>
<text x="65" y="{v+7}" text-anchor="end" font-size="20" fill="#41374a">{tick}</text>''')
for i,row in enumerate(rows):
 n=int(row["threshold_hours"]); x=xs[i]; top=y(n)
 svg.append(f'''<rect x="{x-38}" y="{top}" width="76" height="{n*5}" fill="{colors[i]}" rx="4"/>
<text x="{x}" y="{top-7}" text-anchor="middle" fill="#244138" font-size="26" font-weight="700">{n}</text>
<text x="{x}" y="397" text-anchor="middle" fill="#231933" font-size="21">{row["label"]}</text>''')
svg.append('''<text x="35" y="436" font-size="19" fill="#4a4155">§ 7(a), 52 Stat. 1063 · изображена норма, не фактические часы</text>
</g></svg>''')
Path(__file__).with_name("F-28-fig6-hours.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
