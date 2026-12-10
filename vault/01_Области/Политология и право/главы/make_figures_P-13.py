from pathlib import Path
assert sum([137,121,33,31,7,7,6,5,1,1,1])==350
assert sum(x*x for x in [137,121,33,31,7,7,6,5,1,1,1])==35622
assert 35622-2*102*19==31746
assert 121+31+7+7+6+5+1+1==179
rows=[("Фейхоо · 27 сентября",172,178),("Санчес · 16 ноября",179,171)]
assert all(y+n==350 for _,y,n in rows)
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="505" viewBox="0 0 650 505" role="img" aria-labelledby="tit desc">
<title id="tit">Две инвеституры в Конгрессе депутатов Испании, 2023 год</title>
<desc id="desc">Первая попытка Фейхоо 172 за, 178 против. Первая попытка Санчеса 179 за, 171 против. Порог первых попыток 176 голосов за.</desc>
<rect width="650" height="505" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="35" y="46" font-size="29" font-weight="700" fill="#231933">Голоса за инвеституру</text>
<text x="35" y="79" font-size="21" fill="#4a4155">Конгресс депутатов Испании, 2023 год</text>
<text x="35" y="113" font-size="19" fill="#4a4155">Сравниваем только первые попытки двух кандидатов</text>''']
for i,(name,yes,no) in enumerate(rows):
    y=141+i*113
    svg.append(f'<text x="35" y="{y+22}" font-size="21" font-weight="700" fill="#231933">{name}</text>')
    svg.append(f'<rect x="35" y="{y+36}" width="560" height="32" rx="6" fill="#ddd0db"/>')
    svg.append(f'<rect x="35" y="{y+36}" width="{yes*1.6:.1f}" height="32" rx="6" fill="#296c5c"/>')
    svg.append(f'<text x="45" y="{y+58}" font-size="18" font-weight="700" fill="#ffffff">{yes} за</text>')
    svg.append(f'<text x="584" y="{y+58}" font-size="18" text-anchor="end" fill="#312238">{no} против</text>')
svg.append('''<line x1="316.6" x2="316.6" y1="168" y2="340" stroke="#382447" stroke-width="2" stroke-dasharray="5 4"/>
<text x="316.6" y="371" text-anchor="middle" font-size="18" font-weight="700" fill="#382447">Порог первой попытки: 176 из 350</text>
<line x1="35" x2="614" y1="408" y2="408" stroke="#ad9eac"/>
<text x="35" y="437" font-size="18" fill="#4a4155">Источник · Конгресс депутатов, Sesiones de Investidura</text>
<text x="35" y="466" font-size="17" fill="#4a4155">Состав правительства проверяется отдельно.</text>
</g></svg>''')
Path(__file__).with_name("P-13-fig3-spain-investiture.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
