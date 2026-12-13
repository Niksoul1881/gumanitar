from pathlib import Path
import csv
from html import escape
rows=list(csv.DictReader(Path(__file__).with_name("F-29-claim-channels.csv").open(encoding="utf-8-sig")))
assert [int(r["percent"]) for r in rows]==[54,21,20,3,2]
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="563" viewBox="0 0 650 563" role="img" aria-labelledby="title description">
<title id="title">Как заявители подали заявление на Universal Credit</title>
<desc id="description">Онлайн самостоятельно 54%, онлайн с помощью 21%, в Jobcentre Plus с сотрудником 20%, по телефону 3%, иначе 2%. Первая волна опроса 1 014 заявителей весной 2017 года.</desc>
<rect width="650" height="563" fill="#faf7ed" rx="22"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="30" font-weight="700" fill="#231933">Как подавали заявления</text>
<text x="35" y="78" font-size="22" fill="#4a4155">Universal Credit · Великобритания, весна 2017</text>''']
for i,row in enumerate(rows):
 n=int(row["percent"]); y=110+i*70; x=36; width=n*8.6
 color='#305a51' if i==0 else '#7c4c49' if i in (1,2) else '#655776'
 svg.append(f'''<text x="{x}" y="{y+22}" fill="#231933" font-size="23">{escape(row["label_ru"])}</text>
<rect x="{x}" y="{y+31}" width="{width:.1f}" height="22" fill="{color}" rx="4"/>
<text x="{x+width+10:.1f}" y="{y+50}" fill="#231933" font-weight="700" font-size="22">{n}%</text>''')
svg.append('''<line x1="35" x2="610" y1="473" y2="473" stroke="#afa5aa"/>
<text x="36" y="504" font-size="20" fill="#4a4155">Показано 1 014 ответов первой волны</text>
<text x="36" y="534" font-size="20" fill="#4a4155">DWP, отчёт 2018 года · рисунок 4.1</text>
</g></svg>''')
Path(__file__).with_name("F-29-fig6-claim-channels.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
