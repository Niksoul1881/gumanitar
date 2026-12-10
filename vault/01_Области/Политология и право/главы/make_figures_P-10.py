from pathlib import Path
from xml.sax.saxutils import escape

rows = [
    ("ШАГ 1 · ИСХОДНАЯ ПРОВЕРКА", "Законодательство", "Ищи применимое положение.", "Если его нет, переходи к обычаю.", "#e3eee4"),
    ("ШАГ 2 · НЕТ ПРИМЕНИМОЙ НОРМЫ", "Обычай", "Проверь, есть ли относящийся обычай.", "Если его нет, ищи следующий источник.", "#f5e1dc"),
    ("ШАГ 3 · НЕТ ПРИМЕНИМОГО ОБЫЧАЯ", "Принципы исламского права", "Обращение предусмотрено статьёй 1.", "Следующий шаг нужен при их отсутствии.", "#eee4f0"),
    ("ШАГ 4 · НЕТ ПРИМЕНИМОГО ПРИНЦИПА", "Естественное право и справедливость", "Последняя ступень в тексте статьи.", "Не заменяет предыдущие при наличии нормы.", "#f1e9d5"),
]
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="664" viewBox="0 0 650 664" role="img" aria-labelledby="tit desc">
<title id="tit">Порядок источников по статье 1 египетского Гражданского кодекса</title>
<desc id="desc">Законодательство, обычай, принципы исламского права, принципы естественного права и правила справедливости.</desc>
<rect width="650" height="664" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">От нормы к восполнению пробела</text>
<text x="35" y="78" font-size="21" fill="#4a4155">Гражданский кодекс Египта · статья 1</text>
<line x1="55" x2="55" y1="134" y2="502" stroke="#84718b" stroke-width="2"/>''']
for i, (date, title, first, second, fill) in enumerate(rows):
    y = 103 + i * 122
    svg.append(f'''<circle cx="55" cy="{y+30}" r="8" fill="#523b60"/>
<rect x="76" y="{y}" width="540" height="112" rx="12" fill="{fill}"/>
<text x="93" y="{y+24}" font-size="15" font-weight="700" fill="#543b5b">{escape(date)}</text>
<text x="93" y="{y+54}" font-size="24" font-weight="700" fill="#231933">{escape(title)}</text>
<text x="93" y="{y+78}" font-size="19" fill="#39313e">{escape(first)}</text>
<text x="93" y="{y+101}" font-size="19" fill="#39313e">{escape(second)}</text>''')
svg.append('''<line x1="35" x2="614" y1="598" y2="598" stroke="#ad9eac"/>
<text x="35" y="626" font-size="17" fill="#4a4155">Источник · египетский Гражданский кодекс, статья 1, по UNEP</text>
</g></svg>''')
Path(__file__).with_name("P-10-fig3-sources-egypt.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
