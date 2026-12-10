from csv import DictReader
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-15-bis-fx-2025.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(DictReader(f))
total=int(rows[-1]['turnover_usd_millions'])

def row(i,r):
    share=int(r['turnover_usd_millions'])/total*100
    y=151+i*60
    width=share*3.92
    color='#2e665c' if i==0 else '#617d88'
    value=f'{share:.1f}'.replace('.',',')
    return f'<text x="34" y="{y+17}" fill="#243f35" font-size="18">{escape(r["label"])}</text><rect x="204" y="{y}" width="{width:.1f}" height="22" rx="3" fill="{color}"/><text x="{214+width:.1f}" y="{y+17}" fill="#29463c" font-weight="730" font-size="17">{value} %</text>'

img=f'''<svg xmlns="http://www.w3.org/2000/svg" width="670" height="543" viewBox="0 0 670 543" role="img" aria-labelledby="heading description">
<title id="heading">Участие валют в обороте внебиржевого валютного рынка в апреле 2025 года</title>
<desc id="description">Доллар США в 89,1 процента оборота, евро в 28,5, иена в 16,9, фунт в 10,2 и юань в 8,6. В каждой сделке есть две валюты, поэтому доли пересекаются.</desc>
<rect width="670" height="543" rx="16" fill="#fbf8ee"/>
<g font-family="system-ui,sans-serif">
<text x="30" y="46" font-size="25" font-weight="750" fill="#223b33">Одна сделка учитывает две валюты</text>
<text x="30" y="79" font-size="16" fill="#485c52">Апрель 2025 года, доля участия валют в обороте</text>
<path d="M204 134V428 M302 134V428 M400 134V428 M498 134V428 M596 134V428" stroke="#d3dad3"/>
{''.join(row(i,r) for i,r in enumerate(rows[:-1]))}
<path d="M204 436H596" stroke="#95a49a"/>
<g font-size="14" fill="#485c52" text-anchor="middle">
<text x="204" y="460">0</text><text x="302" y="460">25</text><text x="400" y="460">50</text><text x="498" y="460">75</text><text x="596" y="460">100 %</text>
</g>
<text x="30" y="496" font-size="15" fill="#485c52">Показаны отдельные валюты. Сумма всех валютных долей близка к 200 %.</text>
<text x="30" y="522" font-size="14" fill="#485c52">Источник: итоговый обзор БМР, приложение, таблица 1, база net-net.</text>
</g></svg>
'''
(root/'G-15-fig3-bis-fx.svg').write_text(img,encoding='utf-8')
