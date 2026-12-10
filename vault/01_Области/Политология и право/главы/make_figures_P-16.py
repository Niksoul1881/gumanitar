from pathlib import Path
from xml.sax.saxutils import escape

target=Path(__file__).parent
rows=[
    ("ВОЗРАСТ", "Пенсионный возраст снижен до 65", "Суд проверял применение меры,", "а не допустимость числа само по себе."),
    ("КРУГ ЛИЦ", "Затронуты действующие судьи", "Изменение влияло на заранее", "существовавшие гарантии несменяемости."),
    ("ПРОДЛЕНИЕ", "Требовалось разрешение президента", "Суд отдельно проверил зависимость", "продолжения службы от усмотрения."),
]
out=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="538" viewBox="0 0 650 538" role="img" aria-labelledby="tit desc">
<title id="tit">Предмет дела C-619/18 о независимости Верховного суда Польши</title>
<desc id="desc">Снижение возраста до 65 лет, затрагивание действующих судей и продолжение службы с разрешения президента.</desc>
<rect width="650" height="538" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="35" y="46" font-size="29" font-weight="700" fill="#231933">Предмет спора был шире возраста</text>
<text x="35" y="79" font-size="21" fill="#4a4155">Суд Евросоюза · C-619/18 · 24 июня 2019 года</text>''']
for i,(date,heading,first,last) in enumerate(rows):
    y=107+i*119
    out.append(f'''<rect x="35" y="{y}" width="581" height="106" rx="11" fill="#e9e9ee"/>
<text x="56" y="{y+22}" font-size="15" font-weight="700" fill="#543b5b">{escape(date)}</text>
<text x="56" y="{y+48}" font-size="23" font-weight="700" fill="#231933">{escape(heading)}</text>
<text x="56" y="{y+74}" font-size="18" fill="#39313e">{escape(first)}</text>
<text x="56" y="{y+96}" font-size="18" fill="#39313e">{escape(last)}</text>''')
out.append('''<line x1="35" x2="614" y1="470" y2="470" stroke="#ad9eac"/>
<text x="35" y="495" font-size="18" fill="#4a4155">Гарантии судебной защиты, статья 19(1) ДЕС.</text>
<text x="35" y="520" font-size="17" fill="#4a4155">Источник · решение по делу C-619/18</text>
</g></svg>''')
(target/"P-16-fig3-poland-c619.svg").write_text("\n".join(out)+"\n",encoding="utf-8")
