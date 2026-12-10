from pathlib import Path

rows = [
    ("Территориальный статус", "Июнь 1921: суверенитет Финляндии", "Лига Наций", "#e7f2ef", "#286e68"),
    ("Внутреннее самоуправление", "Гарантии 1921 и акт об автономии 1144/1991", "МИД Финляндии · Finlex", "#edf0f7", "#425c83"),
    ("Международное обязательство", "20 октября 1921: неукрепление и нейтрализация", "Женевская конвенция", "#f7eee2", "#97603c"),
]
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="398" viewBox="0 0 760 398" role="img" aria-labelledby="title description">',
'<title id="title">Три слоя статуса Аландских островов</title>','<desc id="description">Финский суверенитет, внутреннее самоуправление и международное обязательство закреплены разными актами.</desc>',
'<rect width="760" height="398" rx="18" fill="#fbfaf6"/>','<g fill="#202c39" font-family="system-ui, sans-serif">',
'<text x="30" y="46" font-size="26" font-weight="700">Как устроен статус Аландских островов</text>']
for i,(label,record,source,bg,ink) in enumerate(rows):
    y = 67+i*104
    parts.extend([f'<rect x="30" y="{y}" width="700" height="91" rx="9" fill="{bg}"/>',
                  f'<text x="48" y="{y+25}" font-size="20" font-weight="700" fill="{ink}">{label}</text>',
                  f'<text x="48" y="{y+52}" font-size="20">{record}</text>',
                  f'<text x="48" y="{y+76}" font-size="16">{source}</text>'])
parts.append('</g></svg>')
Path(__file__).with_name("G-01-fig4-aland-layers.svg").write_text("\n".join(parts)+"\n",encoding="utf-8")

# A separate map for reading a historical claim, not a reconstruction of borders.
Path(__file__).with_name("G-01.svg").write_text("""<svg xmlns="http://www.w3.org/2000/svg" width="640" height="340" viewBox="0 0 640 340" role="img" aria-labelledby="title description">
<title id="title">Три шага проверки исторического тезиса</title>
<desc id="description">Сначала прочитай договор, затем практику, затем сравни их с поздней моделью.</desc>
<rect width="640" height="340" rx="18" fill="#fbfaf6"/>
<g fill="#202c39" font-family="system-ui, sans-serif">
<text x="30" y="46" font-size="26" font-weight="700">Как проверить тезис о 1648 годе</text>
<path d="M56 100v188" stroke="#90b5ad" stroke-width="4"/>
<g fill="#24796c"><circle cx="56" cy="99" r="20"/><circle cx="56" cy="187" r="20"/><circle cx="56" cy="275" r="20"/></g>
<g fill="#fff" font-size="19" font-weight="700" text-anchor="middle"><text x="56" y="106">1</text><text x="56" y="194">2</text><text x="56" y="282">3</text></g>
<g font-size="22" font-weight="700"><text x="91" y="96">Текст договора</text><text x="91" y="184">Практика после договора</text><text x="91" y="272">Поздняя объяснительная модель</text></g>
<g font-size="18"><text x="91" y="124">Что разрешили, кому и с какими условиями?</text><text x="91" y="212">Какие права и общие органы продолжали действовать?</text><text x="91" y="300">Что упрощает ярлык «Вестфальская система»?</text></g>
</g></svg>
""",encoding="utf-8")
