from pathlib import Path

# Federal Statistical Office, sections 3.2.1–3.2.2.
# The displayed percentages are the published, rounded values.
rows=[
    ("Доля голосов «за»", "Среди действительных голосов «за» и «против»", (33.1,65.7)),
    ("Явка", "Среди мужчин с правом голоса", (66.7,57.7)),
]
out=['''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="585" viewBox="0 0 640 585" role="img" aria-labelledby="tit desc">
<title id="tit">Явка и голоса «за» на двух федеральных референдумах Швейцарии</title>
<desc id="desc">Доля за 33,1 процента в 1959, 65,7 в 1971. Явка 66,7 и 57,7 процента. Два ряда имеют разные знаменатели.</desc>
<rect width="640" height="585" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="27" font-weight="700" fill="#231933">Два показателя, два знаменателя</text>
<text x="35" y="79" font-size="20" fill="#4a4155">Швейцария · референдумы о праве женщин голосовать</text>''']
for i,(title,sub,values) in enumerate(rows):
    y=118+i*185
    out.append(f'<text x="35" y="{y}" font-size="25" font-weight="700" fill="#231933">{title}</text>')
    out.append(f'<text x="35" y="{y+29}" font-size="18" fill="#4a4155">{sub}</text>')
    for j,(value,year,col) in enumerate(zip(values,(1959,1971),("#705178","#287667"))):
        a=y+45+j*43
        count=str(value).replace(".",",")
        out.append(f'<text x="35" y="{a+18}" font-size="19" fill="#231933">{year}</text>')
        out.append(f'<rect x="107" y="{a}" width="390" height="23" rx="5" fill="#e6dedf"/>')
        out.append(f'<rect x="107" y="{a}" width="{value*3.90:.2f}" height="23" rx="5" fill="{col}"/>')
        out.append(f'<text x="{120+value*3.9:.2f}" y="{a+18}" font-size="18" font-weight="700" fill="#231933">{count} %</text>')
    out.append(f'<text x="107" y="{y+151}" font-size="15" fill="#4a4155">0 %</text><text x="497" y="{y+151}" text-anchor="end" font-size="15" fill="#4a4155">100 %</text>')
out.append('''<line x1="35" x2="605" y1="493" y2="493" stroke="#ad9eac"/>
<text x="35" y="523" font-size="19" fill="#4a4155">На обоих голосованиях электорат состоял из мужчин.</text>
<text x="35" y="551" font-size="17" fill="#4a4155">Источник · Федеральное статистическое ведомство Швейцарии</text>
</g></svg>''')
Path(__file__).with_name("P-11-fig3-swiss-votes.svg").write_text("\n".join(out)+"\n",encoding="utf-8")
