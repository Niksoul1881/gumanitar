from pathlib import Path
assert 38-15==23 and round((10200/7400-1)*100)==38
bars=[("Маршрут 28",38,"#296c5c"),("Автобусная система в целом",15,"#705178")]
out=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="454" viewBox="0 0 650 454" role="img" aria-labelledby="tit desc">
<title id="tit">Наблюдаемый рост автобусных поездок в Бостоне</title>
<desc id="desc">Во время пилота 2021 года средние будние посадки выросли на 38 процентов на маршруте 28 и на 15 процентов в автобусной системе. Разница не является причинной оценкой.</desc>
<rect width="650" height="454" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="35" y="46" font-size="29" font-weight="700" fill="#231933">Как изменились будние поездки</text>
<text x="35" y="80" font-size="20" fill="#4a4155">Бостон · сравнение до и во время пилота, 2021</text>
<text x="35" y="109" font-size="18" fill="#4a4155">Рост к исходному периоду, проценты</text>''']
for i,(label,n,c) in enumerate(bars):
    y=143+i*92
    out.append(f'<text x="35" y="{y}" font-size="21" font-weight="700" fill="#231933">{label}</text>')
    out.append(f'<rect x="35" y="{y+14}" width="500" height="28" rx="5" fill="#e1d9e1"/>')
    out.append(f'<rect x="35" y="{y+14}" width="{n*12.5:.2f}" height="28" rx="5" fill="{c}"/>')
    out.append(f'<text x="{44+n*12.5:.2f}" y="{y+36}" font-size="20" font-weight="700" fill="#231933">+{n} %</text>')
out.append('''<text x="35" y="301" font-size="17" fill="#4a4155">0 %</text><text x="535" y="301" text-anchor="end" font-size="17" fill="#4a4155">40 %</text>
<line x1="35" x2="614" y1="330" y2="330" stroke="#ad9eac"/>
<text x="35" y="362" font-size="19" fill="#4a4155">Разница 23 процентных пункта — описание, не эффект.</text>
<text x="35" y="392" font-size="17" fill="#4a4155">Источник · City of Boston, Route 28 Fare-Free Pilot, с. 11</text>
</g></svg>''')
Path(__file__).with_name("P-18-fig3-boston-pilot.svg").write_text("\n".join(out)+"\n",encoding="utf-8")
