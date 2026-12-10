from fractions import Fraction
from pathlib import Path
from xml.sax.saxutils import escape

# Final 2023 nationwide party votes from electionresults.govt.nz, before Port Waikato.
rows=[
    ("National",1085851,43,5),
    ("Labour",767540,17,17),
    ("Green",330907,3,12),
    ("ACT",246473,2,9),
    ("New Zealand First",173553,0,8),
    ("Te Pāti Māori",87844,6,0),
]
# Six qualifying parties; divisor sequence and 120 base places for this election.
q=sorted((Fraction(v,2*k+1),n) for n,v,e,l in rows for k in range(120))
counts={n:sum(w==n for a,w in q[-120:]) for n,v,e,l in rows}
assert q[-120][0]>q[-121][0]
assert list(counts.values())==[48,34,15,11,8,4]
assert sum(e for n,v,e,l in rows)==71 and sum(l for n,v,e,l in rows)==51
assert all(l==max(counts[n]-e,0) for n,v,e,l in rows)
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="570" viewBox="0 0 650 570" role="img" aria-labelledby="tit desc">
<title id="tit">122 места общих выборов Новой Зеландии 2023 года</title>
<desc id="desc">Число окружных и списочных мест: National 43 и 5, Labour 17 и 17, Green 3 и 12, ACT 2 и 9, New Zealand First 0 и 8, Te Pāti Māori 6 и 0.</desc>
<rect width="650" height="570" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Как сложились 122 места</text>
<text x="35" y="80" font-size="21" fill="#4a4155">Новая Зеландия · общие выборы 2023 года</text>
<rect x="36" y="107" width="22" height="18" rx="3" fill="#296c5c"/>
<text x="66" y="122" font-size="18" fill="#231933">Округа</text>
<rect x="155" y="107" width="22" height="18" rx="3" fill="#705178"/>
<text x="185" y="122" font-size="18" fill="#231933">Список</text>
<text x="577" y="122" text-anchor="end" font-size="18" fill="#231933">Всего</text>''']
for i,(name,_,elect,list_seats) in enumerate(rows):
    y=147+i*53
    svg.append(f'<text x="35" y="{y+23}" font-size="18" fill="#231933">{escape(name)}</text>')
    svg.append(f'<rect x="233" y="{y+4}" width="300" height="25" rx="4" fill="#e8e1de"/>')
    for offset,count,color in [(0,elect,"#296c5c"),(elect,list_seats,"#705178")]:
        if count:
            svg.append(f'<rect x="{233+offset*6}" y="{y+4}" width="{count*6}" height="25" rx="3" fill="{color}"/>')
    svg.append(f'<text x="577" y="{y+23}" text-anchor="end" font-size="21" font-weight="700" fill="#231933">{elect+list_seats}</text>')
svg.append('''<line x1="35" x2="614" y1="472" y2="472" stroke="#ad9eac"/>
<text x="35" y="504" font-size="19" fill="#4a4155">71 окружное место + 51 списочное = 122 места</text>
<text x="35" y="526" font-size="17" fill="#4a4155">Официальные результаты до довыборов Порт-Уайкато</text>
<text x="35" y="547" font-size="16" fill="#4a4155">Источник · Избирательная комиссия Новой Зеландии</text>
</g></svg>''')
Path(__file__).with_name("P-12-fig3-nz-mmp.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
