from pathlib import Path
from xml.sax.saxutils import escape

target=Path(__file__).parent
rows=[
    ("23 МАРТА 1933", "Чрезвычайные полномочия", "Изменён обычный процесс принятия законов."),
    ("14 ИЮЛЯ 1933", "Монополия партии", "НСДАП закреплена как единственная легальная партия."),
    ("1 ДЕКАБРЯ 1936", "Воспитание молодёжи", "Притязание на единое подконтрольное воспитание."),
    ("МАРТ 1939", "Обязательное участие", "Уточнена правовая обязанность для подпадавших групп."),
]
out=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="555" viewBox="0 0 650 555" role="img" aria-labelledby="tit desc">
<title id="tit">Документальные вехи в нацистской Германии</title>
<desc id="desc">Чрезвычайные полномочия в марте 1933, монополия партии в июле 1933, закон о молодёжной организации в 1936 и конкретизация обязательного участия в 1939.</desc>
<rect width="650" height="555" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="35" y="46" font-size="29" font-weight="700" fill="#231933">Власть и организованное участие</text>
<text x="35" y="79" font-size="21" fill="#4a4155">Нацистская Германия · четыре правовые вехи</text>
<line x1="62" x2="62" y1="130" y2="445" stroke="#92779c" stroke-width="2"/>''']
for i,(date,heading,detail) in enumerate(rows):
    y=104+i*101
    out.append(f'''<circle cx="62" cy="{y+30}" r="8" fill="#655071"/>
<rect x="84" y="{y}" width="530" height="88" rx="10" fill="#eee7ec"/>
<text x="100" y="{y+21}" font-size="15" font-weight="700" fill="#543b5b">{escape(date)}</text>
<text x="100" y="{y+49}" font-size="23" font-weight="700" fill="#231933">{escape(heading)}</text>
<text x="100" y="{y+74}" font-size="17" fill="#39313e">{escape(detail)}</text>''')
out.append('''<line x1="35" x2="614" y1="510" y2="510" stroke="#ad9eac"/>
<text x="35" y="535" font-size="17" fill="#4a4155">Источники · USHMM и German History in Documents and Images</text>
</g></svg>''')
(target/"P-15-fig2-germany-timeline.svg").write_text("\n".join(out)+"\n",encoding="utf-8")
total,pri=500,239
majority=total//2+1
assert majority==251 and majority-pri==12 and pri/total*100==47.8
v=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="418" viewBox="0 0 650 418" role="img" aria-labelledby="tit desc">
<title id="tit">Места PRI и абсолютное большинство в нижней палате Мексики</title>
<desc id="desc">На выборах 1997 года PRI получила 239 из 500 мест. Для абсолютного большинства всех членов необходимо 251 место.</desc>
<rect width="650" height="418" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="35" y="46" font-size="29" font-weight="700" fill="#231933">239 мест не дают большинства</text>
<text x="35" y="79" font-size="21" fill="#4a4155">Мексика · Палата депутатов · выборы 1997 года</text>
<rect x="40" y="148" width="560" height="38" rx="6" fill="#e2dbde"/>''',
f'''<rect x="40" y="148" width="{560*pri/total}" height="38" rx="6" fill="#296c5c"/>
<text x="52" y="174" font-size="22" font-weight="700" fill="#fff">239 · PRI</text>
<text x="588" y="173" text-anchor="end" font-size="21" fill="#231933">261 · остальные</text>
<line x1="{40+560*majority/total}" x2="{40+560*majority/total}" y1="129" y2="229" stroke="#4b3055" stroke-dasharray="6 4" stroke-width="3"/>
<text x="{40+560*majority/total}" y="260" text-anchor="middle" font-size="21" font-weight="700" fill="#4b3055">251 · абсолютное большинство</text>
<text x="40" y="219" font-size="17" fill="#4a4155">0 мест</text><text x="600" y="219" text-anchor="end" font-size="17" fill="#4a4155">500 мест</text>
<text x="35" y="302" font-size="20" fill="#4a4155">До собственного большинства не хватает 12 мест.</text>
<text x="35" y="332" font-size="17" fill="#4a4155">«Остальные» — арифметическая группа, не название коалиции.</text>
<line x1="35" x2="614" y1="359" y2="359" stroke="#ad9eac"/>
<text x="35" y="384" font-size="17" fill="#4a4155">Источник · материалы Палаты депутатов Мексики</text>
</g></svg>''']
(target/"P-15-fig4-mexico-seats.svg").write_text("\n".join(v)+"\n",encoding="utf-8")
