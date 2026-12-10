from pathlib import Path
import csv
rows=list(csv.DictReader(Path(__file__).with_name("F-30-library-blocks.csv").open(encoding="utf-8-sig")))
assert [float(r["percent"]) for r in rows]==[3.2,5.0,11.2]
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="422" viewBox="0 0 650 422" role="img" aria-labelledby="title description">
<title id="title">Блокировки карт за просрочку до отмены штрафов</title>
<desc id="description">Chinatown 3,2 процента, вся сеть 5 процентов, Bayview 11,2 процента. Только блокировки из-за штрафов за просрочку. Взрослые держатели карт, Сан-Франциско, ноябрь 2018 года.</desc>
<rect width="650" height="422" fill="#faf7ed" rx="22"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Где блокировали карты за просрочку</text>
<text x="35" y="78" font-size="21" fill="#4a4155">Сан-Франциско · ноябрь 2018 года</text>''']
for i,row in enumerate(rows):
 n=float(row["percent"]); label=row["label"]; y=107+i*76; x=35; w=n*41
 color='#594772' if i==1 else '#2f594d'
 label_pct=f"{n:.1f}".replace(".",",")+"%"
 svg.append(f'''<text x="{x}" y="{y+22}" fill="#231933" font-size="24">{label}</text>
<rect x="{x}" y="{y+31}" width="{w:.1f}" height="22" fill="{color}" rx="4"/>
<text x="{x+w+11:.1f}" y="{y+51}" fill="#231933" font-weight="700" font-size="23">{label_pct}</text>''')
svg.append('''<line x1="35" x2="610" y1="339" y2="339" stroke="#afa5aa"/>
<text x="35" y="367" font-size="20" fill="#4a4155">Доля взрослых держателей карт · SFPL, Long Overdue</text>
<text x="35" y="395" font-size="19" fill="#4a4155">Два крайних филиала и показатель всей сети</text>
</g></svg>''')
Path(__file__).with_name("F-30-fig6-library-blocks.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
