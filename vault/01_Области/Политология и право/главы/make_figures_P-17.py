from pathlib import Path
total,paper = 164,102
assert total-paper==62 and round(paper/total*100,1)==62.2
bar=540*paper/total
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="415" viewBox="0 0 650 415" role="img" aria-labelledby="tit desc">
<title id="tit">Полный доступ к бумажным материалам в обзоре Windrush</title>
<desc id="desc">В обзоре было 164 выделенных дела. Полный доступ к бумажным материалам отмечен в 102 случаях. Другие 62 не входят в это число; график не говорит, что материалы отсутствовали.</desc>
<rect width="650" height="415" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="35" y="46" font-size="29" font-weight="700" fill="#231933">Материалы проверки Windrush</text>
<text x="35" y="77" font-size="20" fill="#4a4155">Не все пострадавшие, а 164 выделенных дела</text>
<rect x="35" y="127" width="540" height="38" rx="6" fill="#e1d9e1"/>
<rect x="35" y="127" width="{bar:.2f}" height="38" rx="6" fill="#296c5c"/>
<text x="48" y="153" font-size="23" font-weight="700" fill="#fff">102</text>
<text x="558" y="153" text-anchor="end" font-size="23" font-weight="700" fill="#231933">62</text>
<rect x="35" y="207" width="19" height="19" rx="3" fill="#296c5c"/>
<text x="65" y="222" font-size="19" fill="#231933">Полный доступ к бумажным материалам</text>
<rect x="35" y="241" width="19" height="19" rx="3" fill="#e1d9e1"/>
<text x="65" y="256" font-size="19" fill="#231933">Остальные дела в выделенной группе</text>
<line x1="35" x2="614" y1="285" y2="285" stroke="#ad9eac"/>
<text x="35" y="316" font-size="19" fill="#4a4155">62 не означает, что документы отсутствовали.</text>
<text x="35" y="345" font-size="19" fill="#4a4155">Проверяющим был доступен и электронный реестр.</text>
<text x="35" y="385" font-size="17" fill="#4a4155">Источник · Windrush Lessons Learned Review, 2020</text>
</g></svg>'''
Path(__file__).with_name("P-17-fig3-windrush-files.svg").write_text(svg+"\n",encoding="utf-8")
