from pathlib import Path
from html import escape

events = [
 (1751, "ПУБЛИКАЦИЯ", "Первый текстовый том", "Первый выпуск в июне"),
 (1752, "КОНТРОЛЬ", "Запрет первых двух томов", "Решение королевского совета"),
 (1759, "КОНТРОЛЬ", "Привилегия отозвана", "Уже вышло семь текстовых томов"),
 (1764, "КОНТРОЛЬ", "Дидро обнаруживает правки", "Ле Бретон менял текст до выпуска"),
 (1766, "ПУБЛИКАЦИЯ", "Последние 10 томов текста", "На титульных листах указан 1765 год"),
 (1772, "ПУБЛИКАЦИЯ", "Последние тома иллюстраций", "Завершение исходного проекта"),
]
parts=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="742" viewBox="0 0 650 742" role="img" aria-labelledby="title description">
<title id="title">Текст и контроль. История публикации Энциклопедии</title>
<desc id="description">Шесть событий 1751–1772 годов. Интервалы одинаковые для чтения и не пропорциональны времени.</desc>
<rect x="0" y="0" width="650" height="742" rx="24" fill="#faf7ed"/>
<text x="34" y="52" font-family="Georgia, serif" font-size="33" fill="#231933">Как выходила «Энциклопедия»</text>
<text x="35" y="86" font-family="Arial, sans-serif" font-size="21" fill="#4a4155">Дата на титуле и доступ к тексту — разные вещи</text>
<line x1="124" y1="128" x2="124" y2="655" stroke="#a9a0a9" stroke-width="2"/>
<g font-family="Arial, sans-serif">''']
for idx,(year,kind,head,detail) in enumerate(events):
 y=117+idx*91
 color,bg=("#14564e","#e8f4ed") if kind=="ПУБЛИКАЦИЯ" else ("#793522","#f8eadd")
 parts.append(f'''<text x="32" y="{y+36}" fill="#231933" font-size="26" font-weight="700">{year}</text>
<circle cx="124" cy="{y+29}" r="7" fill="{color}" stroke="#faf7ed" stroke-width="3"/>
<rect x="146" y="{y}" width="470" height="80" rx="12" fill="{bg}"/>
<text x="163" y="{y+20}" fill="{color}" font-size="15" font-weight="700" letter-spacing="1.5">{kind}</text>
<text x="163" y="{y+45}" fill="#231933" font-size="24" font-weight="700">{escape(head)}</text>
<text x="163" y="{y+69}" fill="#453e4d" font-size="19">{escape(detail)}</text>''')
parts.append('''<text x="35" y="701" font-size="18" fill="#4a4155">ARTFL · Чикагский университет · интервалы условны</text>
</g></svg>''')
Path(__file__).with_name("F-27-fig6-encyclopedie.svg").write_text("\n".join(parts)+"\n",encoding="utf-8")
