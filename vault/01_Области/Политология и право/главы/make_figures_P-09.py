from pathlib import Path
from xml.sax.saxutils import escape

rows = [
    ("2019 · BATES", "Гражданский процесс", "Суд разобрал, как сбои учётной системы", "могли влиять на остатки отделений.", "#e3eee4"),
    ("АПРЕЛЬ 2021 · HAMILTON", "Уголовная апелляция", "Отменены приговоры в 39 делах.", "Это итог решения по конкретным апелляциям.", "#f5e1dc"),
    ("ИЮНЬ 2021 · HORIZON IT INQUIRY", "Публичное расследование", "Статутная фаза изучала системные причины.", "Комиссия не выносит приговоры.", "#eee4f0"),
    ("2024 · СПЕЦИАЛЬНЫЙ АКТ", "Законодательное исправление", "Отменены приговоры, указанные в законе.", "Критерии и территория заданы актом.", "#f1e9d5"),
]
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="664" viewBox="0 0 650 664" role="img" aria-labelledby="tit desc">
<title id="tit">Четыре правовых пути в истории Horizon</title>
<desc id="desc">Гражданское решение Bates, уголовная апелляция Hamilton, статутное публичное расследование и специальный закон 2024 года.</desc>
<rect width="650" height="664" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Horizon: один скандал, четыре пути</text>
<text x="35" y="78" font-size="21" fill="#4a4155">Полномочие и итог у каждого свои</text>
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
<text x="35" y="626" font-size="17" fill="#4a4155">Источники · Bates, Hamilton, Horizon IT Inquiry и акт 2024 года</text>
</g></svg>''')
Path(__file__).with_name("P-09-fig3-horizon-paths.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
