import csv
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-05-japan.csv').open(encoding='utf-8-sig',newline='') as f:
    rows={int(r['year']):r for r in csv.DictReader(f)}
a,b=rows[2023],rows[2024]
def n(r,k): return int(r[k])
diff=lambda k:n(b,k)-n(a,k)
details=[('Все жители',diff('total_thousands'),'#2e5869'),('До 15 лет',diff('under15_thousands'),'#75634b'),('15–64 года',diff('age15to64_thousands'),'#883d49'),('65 лет и старше',diff('age65plus_thousands'),'#2e6652')]
parts=[]
for i,(label,v,color) in enumerate(details):
    y=160+i*62
    x=554
    length=abs(v)*.52
    edge=x-length if v<0 else x
    at=edge-9 if v<0 else edge+length+8
    anchor='end' if v<0 else 'start'
    value=f'{v:+d}'.replace('-','−')
    parts.append(f'<text x="32" y="{y+16}" fill="#24332d" font-size="18">{escape(label)}</text><rect x="{edge:.1f}" y="{y}" width="{length:.1f}" height="22" rx="3" fill="{color}"/><text x="{at:.1f}" y="{y+17}" text-anchor="{anchor}" font-size="17" font-weight="750" fill="{color}">{value}</text>')
s0=a["age15to64_share_pct"].replace('.',',')
s1=b["age15to64_share_pct"].replace('.',',')
out=f'''<svg xmlns="http://www.w3.org/2000/svg" width="678" height="492" viewBox="0 0 678 492" role="img" aria-labelledby="g05age g05desc">
<title id="g05age">Япония: изменение численности с 2023 по 2024 год</title>
<desc id="g05desc">Численность всех жителей уменьшилась на 550 тысяч, людей до 15 лет на 343 тысячи, людей 15–64 лет на 224 тысячи. Группа 65 лет и старше выросла на 16 тысяч. Доля возрастной группы от 15 до 64 выросла с {s0} до {s1} процента.</desc>
<rect width="678" height="492" rx="17" fill="#fbf8ee"/>
<g font-family="system-ui, sans-serif">
<text x="32" y="46" fill="#223630" font-size="26" font-weight="750">Япония: людей меньше, доля выше</text>
<text x="32" y="79" fill="#374c4b" font-size="16">Оценки на 1 октября 2023 и 2024 года</text>
<text x="32" y="122" fill="#374c4b" font-size="16">Изменение числа жителей, тыс. человек</text>
<line x1="554" y1="138" x2="554" y2="383" stroke="#8c9a8f" stroke-width="1.5"/>
<text x="554" y="400" fill="#47554d" font-size="15" text-anchor="middle">0</text>
{''.join(parts)}
<rect x="27" y="414" width="623" height="51" rx="9" fill="#eee2e2"/>
<text x="46" y="447" fill="#6d3340" font-size="19" font-weight="650">Доля группы 15–64 лет: {s0} % → {s1} %</text>
</g></svg>
'''
(root/'G-05-fig3-japan-age.svg').write_text(out,encoding='utf-8')
