from pathlib import Path
from xml.sax.saxutils import escape

target=Path(__file__).parent
yes,no,invalid,blank=3119110,3967579,94594,70660
assert yes+no==7086689 and yes+no+invalid+blank==7251943
ratios=[100*no/(yes+no),100*no/(yes+no+invalid+blank)]
assert [round(x,2) for x in ratios]==[55.99,54.71]
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="490" viewBox="0 0 650 490" role="img" aria-labelledby="tit desc">
<title id="tit">Доля голосов против на чилийском плебисците 1988 года</title>
<desc id="desc">Числитель 3 967 579. Среди двух выраженных ответов 55,99 процента, среди всех подсчитанных бюллетеней 54,71 процента.</desc>
<rect width="650" height="490" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Два способа посчитать долю «против»</text>
<text x="35" y="79" font-size="20" fill="#4a4155">Чили · плебисцит 5 октября 1988 года</text>
<text x="35" y="111" font-size="20" fill="#4a4155">В обоих расчётах 3 967 579 голосов «против»</text>''']
for i,(value,title,denom) in enumerate(zip(ratios,("Среди ответов «за» и «против»","Среди всех подсчитанных бюллетеней"),("7 086 689","7 251 943"))):
    y=154+120*i
    v=f"{value:.2f}".replace(".",",")
    svg.append(f'<text x="35" y="{y}" font-size="22" font-weight="700" fill="#231933">{title}</text>')
    svg.append(f'<text x="35" y="{y+28}" font-size="18" fill="#4a4155">Знаменатель: {denom}</text>')
    svg.append(f'<rect x="35" y="{y+41}" width="500" height="26" rx="5" fill="#e8e1de"/>')
    svg.append(f'<rect x="35" y="{y+41}" width="{value*5:.2f}" height="26" rx="5" fill="#286758"/>')
    svg.append(f'<text x="{48+value*5:.2f}" y="{y+60}" font-size="19" font-weight="700" fill="#231933">{v} %</text>')
    svg.append(f'<text x="35" y="{y+87}" font-size="15" fill="#4a4155">0 %</text><text x="535" y="{y+87}" text-anchor="end" font-size="15" fill="#4a4155">100 %</text>')
svg.append('''<line x1="35" x2="614" y1="399" y2="399" stroke="#ad9eac"/>
<text x="35" y="429" font-size="19" fill="#4a4155">Пустые и недействительные включены только во второй расчёт.</text>
<text x="35" y="458" font-size="17" fill="#4a4155">Источник · итоговый акт электорального трибунала</text>
</g></svg>''')
(target/"P-14-fig3-chile-ballots.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
rows=[
    ("5 ОКТЯБРЯ 1988", "Отклонили продолжение срока", "Итог плебисцита по кандидатуре Пиночета."),
    ("14 ДЕКАБРЯ 1989", "Избрали президента и парламент", "На президентских выборах победил Эйлвин."),
    ("11 МАРТА 1990", "Эйлвин вступил в должность", "Пиночет сохранил командование армией."),
    ("МАРТ 1998", "Сменился главнокомандующий", "Пиночет ушёл из армии и вошёл в Сенат."),
    ("АВГУСТ 2005", "Опубликован закон о поправках", "Убраны назначенные сенаторы и другие ограничения."),
]
t=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="655" viewBox="0 0 650 655" role="img" aria-labelledby="tit desc">
<title id="tit">Пять дат политических изменений в Чили</title>
<desc id="desc">Плебисцит 1988 года, выборы 1989 года, смена президента в 1990 году, смена командования армии в 1998 году и конституционная реформа 2005 года.</desc>
<rect width="650" height="655" rx="20" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="35" y="46" font-size="29" font-weight="700" fill="#231933">Переход не укладывается в одну дату</text>
<text x="35" y="79" font-size="21" fill="#4a4155">Чили · 1988–2005 годы</text>
<line x1="62" x2="62" y1="133" y2="557" stroke="#92779c" stroke-width="2"/>''']
for i,(date,heading,detail) in enumerate(rows):
    y=106+i*101
    t.append(f'''<circle cx="62" cy="{y+30}" r="8" fill="#286758"/>
<rect x="84" y="{y}" width="530" height="88" rx="10" fill="#e8eee6"/>
<text x="100" y="{y+21}" font-size="15" font-weight="700" fill="#543b5b">{escape(date)}</text>
<text x="100" y="{y+49}" font-size="23" font-weight="700" fill="#231933">{escape(heading)}</text>
<text x="100" y="{y+74}" font-size="17" fill="#39313e">{escape(detail)}</text>''')
t.append('''<line x1="35" x2="614" y1="609" y2="609" stroke="#ad9eac"/>
<text x="35" y="633" font-size="17" fill="#4a4155">Источник · Библиотека Национального конгресса Чили</text>
</g></svg>''')
(target/"P-14-fig4-chile-timeline.svg").write_text("\n".join(t)+"\n",encoding="utf-8")
