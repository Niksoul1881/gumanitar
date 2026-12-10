from pathlib import Path
from xml.sax.saxutils import escape

# SIPRI Trends in World Military Expenditure 2024, April 2025, table 1.
rows = [("США",997,False),("Китай",314,True),("Россия",149,True),("Германия",88.5,False),("Индия",86.1,False)]
x0,w=172,465
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="740" height="405" viewBox="0 0 740 405" role="img" aria-labelledby="title description">',
'<title id="title">Военные расходы в 2024 году</title>',
'<desc id="description">США 997, Китай 314, Россия 149, Германия 88,5, Индия 86,1 миллиарда текущих долларов США.</desc>',
'<rect width="740" height="405" rx="18" fill="#fbfaf6"/>','<g fill="#202c39" font-family="system-ui, sans-serif">',
'<text x="30" y="46" font-size="26" font-weight="700">Пять крупнейших сумм в выпуске SIPRI</text>',
'<text x="30" y="79" font-size="19">2024 год, млрд текущих долларов США</text>']
for tick in range(0,1001,250):
    x=x0+w*tick/1000
    parts.append(f'<path d="M{x:.1f} 100V328" stroke="#d7dddb"/><text x="{x:.1f}" y="352" text-anchor="middle" font-size="17">{tick}</text>')
for i,(name,value,estimate) in enumerate(rows):
    y=128+44*i
    label=(f"{value:g}".replace(".",",")+"*"*estimate)
    parts.extend([f'<text x="30" y="{y+7}" font-size="19">{escape(name)}</text>',f'<rect x="{x0}" y="{y-13}" width="{w*value/1000:.1f}" height="26" rx="4" fill="{("#536e94" if estimate else "#24776a")}"/>',f'<text x="{x0+w*value/1000+8:.1f}" y="{y+7}" font-size="19" font-weight="700">{label}</text>'])
parts.append('<text x="30" y="383" font-size="17">* Оценка SIPRI. Расходы не измеряют все возможности страны.</text></g></svg>')
Path(__file__).with_name("G-03-fig4-spending.svg").write_text("\n".join(parts)+"\n",encoding="utf-8")

Path(__file__).with_name("G-03.svg").write_text("""<svg xmlns="http://www.w3.org/2000/svg" width="700" height="360" viewBox="0 0 700 360" role="img" aria-labelledby="title description">
<title id="title">Три уровня сравнения силы</title>
<desc id="description">Отдельно проверяй доступные ресурсы, структуру центров и наблюдаемое поведение.</desc>
<rect width="700" height="360" rx="16" fill="#fbfaf6"/>
<g fill="#202c39" font-family="system-ui, sans-serif">
<text x="30" y="45" font-size="26" font-weight="700">Что именно мы сравниваем?</text>
<rect x="30" y="69" width="640" height="77" rx="8" fill="#e7f2ef"/>
<rect x="30" y="160" width="640" height="77" rx="8" fill="#edf0f7"/>
<rect x="30" y="251" width="640" height="77" rx="8" fill="#f7eee2"/>
<g font-size="21" font-weight="700"><text x="48" y="98">Ресурсы</text><text x="48" y="189">Структура</text><text x="48" y="280">Поведение</text></g>
<g font-size="18"><text x="48" y="126">Что доступно каждому участнику?</text><text x="48" y="217">Какие центры способны действовать самостоятельно?</text><text x="48" y="308">Что участники реально сделали и почему это важно?</text></g>
</g></svg>
""",encoding="utf-8")
