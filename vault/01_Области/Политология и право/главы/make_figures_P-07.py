from pathlib import Path
src="343 U.S. 579, 635–638 (1952) · согласное мнение Р. Джексона"
levels=[
("1","Конгресс разрешил действие","Президент опирается на свои","и делегируемые полномочия.", "#ddeee3", "#2f5c52"),
("2","Нет ни разрешения, ни запрета","Учитываются собственная компетенция","и неопределённость её границ.", "#f5ebd8", "#795932"),
("3","Действие вопреки воле Конгресса","Проверяются собственные полномочия","с учётом компетенции законодателя.", "#f4e3df", "#823e38"),
]
out=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="543" viewBox="0 0 650 543" role="img" aria-labelledby="tit desc">
<title id="tit">Три ситуации исполнительной власти в отдельном мнении Джексона</title>
<desc id="desc">Разрешение Конгресса, отсутствие разрешения и запрета, действие вопреки воле Конгресса. Это отдельное согласное мнение по делу Youngstown 1952 года, а не формулировка всех судей.</desc>
<rect width="650" height="543" rx="22" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Как Джексон проверяет полномочие</text>
<text x="35" y="79" font-size="21" fill="#4a4155">Youngstown · США, 1952 год · отдельное мнение</text>''']
for i,(num,head,first,last,bg,fg) in enumerate(levels):
 y=110+i*119
 out.append(f'''<rect x="34" y="{y}" width="581" height="104" rx="13" fill="{bg}"/>
<circle cx="64" cy="{y+33}" r="16" fill="{fg}"/>
<text x="64" y="{y+40}" text-anchor="middle" fill="#fff" font-size="20" font-weight="700">{num}</text>
<text x="93" y="{y+36}" fill="#231933" font-size="24" font-weight="700">{head}</text>
<text x="93" y="{y+64}" fill="#39313e" font-size="20">{first}</text>
<text x="93" y="{y+87}" fill="#39313e" font-size="20">{last}</text>''')
out.append(f'''<line x1="35" x2="614" y1="472" y2="472" stroke="#ad9eac"/>
<text x="35" y="502" font-size="18" fill="#4a4155">{src}</text>
<text x="35" y="526" font-size="18" fill="#4a4155">Три ситуации, а не доли голосов судей.</text>
</g></svg>''')
Path(__file__).with_name("P-07-fig3-jackson.svg").write_text("\n".join(out)+"\n",encoding="utf-8")
