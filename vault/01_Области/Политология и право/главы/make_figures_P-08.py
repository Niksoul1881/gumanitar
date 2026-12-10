from pathlib import Path
from xml.sax.saxutils import escape

rows = [
    ("9 ФЕВРАЛЯ 2010", "Суд установил несовместимость", "Расчёт стандартного пособия не отвечает", "конституционному требованию.", "#f5e1dc"),
    ("ПЕРЕХОДНЫЙ ПЕРИОД", "Выплаты не остановлены", "Прежние нормы остаются применимы.", "Особая неизбежная нужда — отдельный вопрос.", "#f1e9d5"),
    ("ДО 31 ДЕКАБРЯ 2010", "Срок для законодателя", "Нужно принять исправленные положения.", "Суд не установил общую ставку пособия.", "#e3eee4"),
]
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="542" viewBox="0 0 650 542" role="img" aria-labelledby="tit desc">
<title id="tit">Хронология решения о Hartz IV</title>
<desc id="desc">Решение от 9 февраля 2010 года. Переходное применение. Срок для новых положений — 31 декабря 2010 года.</desc>
<rect width="650" height="542" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Дефект нормы не остановил выплаты</text>
<text x="35" y="78" font-size="21" fill="#4a4155">Конституционный суд Германии · Hartz IV</text>
<line x1="55" x2="55" y1="134" y2="429" stroke="#84718b" stroke-width="2"/>''']
for i, (date, title, first, second, fill) in enumerate(rows):
    y = 103 + i * 122
    svg.append(f'''<circle cx="55" cy="{y+30}" r="8" fill="#523b60"/>
<rect x="76" y="{y}" width="540" height="112" rx="12" fill="{fill}"/>
<text x="93" y="{y+24}" font-size="15" font-weight="700" fill="#543b5b">{escape(date)}</text>
<text x="93" y="{y+54}" font-size="24" font-weight="700" fill="#231933">{escape(title)}</text>
<text x="93" y="{y+78}" font-size="19" fill="#39313e">{escape(first)}</text>
<text x="93" y="{y+101}" font-size="19" fill="#39313e">{escape(second)}</text>''')
svg.append('''<line x1="35" x2="614" y1="477" y2="477" stroke="#ad9eac"/>
<text x="35" y="508" font-size="19" fill="#4a4155">Источник · 1 BvL 1/09 и др., резолютивная часть</text>
</g></svg>''')
Path(__file__).with_name("P-08-fig3-hartz-timeline.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
