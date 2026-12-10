from pathlib import Path
assert 168 + 205 == 373
bars=[("Проверены до выборов",168,"#296c5c"),("Проверены после выборов",205,"#705178")]
out=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="452" viewBox="0 0 650 452" role="img" aria-labelledby="tit desc">
<title id="tit">Муниципалитеты в исследовании бразильских аудитов по времени проверки</title>
<desc id="desc">168 муниципалитетов проверены до местных выборов 2004 года и 205 после. Всего 373 муниципалитета с мэрами первого срока в выборке рисунка I.</desc>
<rect width="650" height="452" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="35" y="46" font-size="29" font-weight="700" fill="#231933">Когда состоялась проверка</text>
<text x="35" y="79" font-size="20" fill="#4a4155">Бразилия · местные выборы 2004 года</text>
<text x="35" y="110" font-size="18" fill="#4a4155">Муниципалитеты с мэрами первого срока в выборке</text>''']
for i,(label,n,c) in enumerate(bars):
    y=145+i*91
    out.append(f'<text x="35" y="{y}" font-size="21" font-weight="700" fill="#231933">{label}</text>')
    out.append(f'<rect x="35" y="{y+14}" width="500" height="28" rx="5" fill="#e1d9e1"/>')
    out.append(f'<rect x="35" y="{y+14}" width="{n*500/220:.2f}" height="28" rx="5" fill="{c}"/>')
    out.append(f'<text x="{44+n*500/220:.2f}" y="{y+36}" font-size="20" font-weight="700" fill="#231933">{n}</text>')
out.append('''<text x="35" y="301" font-size="17" fill="#4a4155">0</text><text x="535" y="301" text-anchor="end" font-size="17" fill="#4a4155">220 муниципалитетов</text>
<line x1="35" x2="614" y1="330" y2="330" stroke="#ad9eac"/>
<text x="35" y="362" font-size="19" fill="#4a4155">Это размер групп, а не число выявленных нарушений.</text>
<text x="35" y="392" font-size="17" fill="#4a4155">Источник · Ферраз и Финан, 2008, рисунок I</text>
</g></svg>''')
Path(__file__).with_name("P-19-fig3-brazil-audits.svg").write_text("\n".join(out)+"\n",encoding="utf-8")
