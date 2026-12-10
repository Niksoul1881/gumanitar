from pathlib import Path

# US House roll call 253, 28 Dec 2020, and Senate roll call 292, 1 Jan 2021.
votes = [("Палата представителей", 322, 87), ("Сенат", 81, 13)]
x0, span = 30, 680
threshold = x0+span*2/3
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="740" height="325" viewBox="0 0 740 325" role="img" aria-labelledby="title description">','<title id="title">Обе палаты США преодолели вето</title>','<desc id="description">Из поданных голосов за и против, Палата 78,7 процента за, Сенат 86,2 процента. Оба результата выше двух третей.</desc>','<rect width="740" height="325" rx="18" fill="#fbfaf6"/>','<g font-family="system-ui, sans-serif" fill="#202c39">','<text x="30" y="46" font-size="26" font-weight="700">Две трети нужны в каждой палате</text>','<text x="30" y="78" font-size="19">Голоса за преодоление вето, H.R. 6395</text>']
for n,(label,yes,no) in enumerate(votes):
    y = 116 + 75*n
    frac = yes/(yes+no)
    pct = f"{100*frac:.1f}".replace(".",",") + " %"
    parts.extend([f'<text x="{x0}" y="{y}" font-size="20">{label}</text>',f'<text x="{x0+span}" y="{y}" text-anchor="end" font-size="20" font-weight="700">{yes} из {yes+no} · {pct}</text>',f'<rect x="{x0}" y="{y+12}" width="{span}" height="22" rx="6" fill="#e2e8e4"/>',f'<rect x="{x0}" y="{y+12}" width="{span*frac:.1f}" height="22" rx="6" fill="#24796c"/>',f'<path d="M{threshold:.1f} {y+8}v30" stroke="#1b2b35" stroke-width="3"/>'])
parts.extend([f'<text x="{threshold:.1f}" y="253" text-anchor="middle" font-size="18">порог ⅔</text>','<text x="30" y="293" font-size="17">Доли среди голосов «за» и «против», не от полного состава</text>','</g></svg>'])
Path(__file__).with_name("P-22-fig3-veto.svg").write_text("\n".join(parts)+"\n",encoding="utf-8")
