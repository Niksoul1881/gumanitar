from pathlib import Path

# IFES ElectionGuide, second round of Iran's 2024 presidential election.
votes = [("Масуд Пезешкиан", 16384403, "#24776a"), ("Саид Джалили", 13538179, "#536e94")]
total = sum(n for _, n, _ in votes)
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="740" height="310" viewBox="0 0 740 310" role="img" aria-labelledby="title description">','<title id="title">Иран: второй тур, 5 июля 2024</title>','<desc id="description">Из голосов за двух кандидатов Пезешкиан получил 54,76 процента, Джалили 45,24 процента.</desc>','<rect width="740" height="310" rx="18" fill="#fbfaf6"/>','<g font-family="system-ui, sans-serif" fill="#202c39">','<text x="30" y="46" font-size="26" font-weight="700">Как разделились голоса двух кандидатов</text>','<text x="30" y="77" font-size="19">Иран, президентские выборы, 5 июля 2024 года</text>']
for i,(name,n,color) in enumerate(votes):
    y=118+76*i
    frac=n/total
    spaced=f"{n:,}".replace(","," ")
    pct=f"{frac*100:.2f}".replace(".",",")
    parts.extend([f'<text x="30" y="{y}" font-size="20">{name}</text>',f'<text x="710" y="{y}" font-size="20" text-anchor="end" font-weight="700">{spaced} · {pct} %</text>',f'<rect x="30" y="{y+12}" width="680" height="24" rx="6" fill="#e1e7e8"/>',f'<rect x="30" y="{y+12}" width="{680*frac:.1f}" height="24" rx="6" fill="{color}"/>'])
parts.extend(['<text x="30" y="274" font-size="17">Доли среди голосов за двоих, не среди всех бюллетеней</text>','</g></svg>'])
Path(__file__).with_name("P-23-fig3-iran-runoff.svg").write_text("\n".join(parts)+"\n",encoding="utf-8")
