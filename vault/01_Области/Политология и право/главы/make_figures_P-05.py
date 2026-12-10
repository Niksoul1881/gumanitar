from pathlib import Path
import csv
rows=list(csv.DictReader(Path(__file__).with_name("P-05-certification-za.csv").open(encoding="utf-8-sig")))
assert [r["date"] for r in rows]==["1996-05-08","1996-09-06","1996-10-11","1996-12-04","1997-02-04"]
out=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="576" viewBox="0 0 650 576" role="img" aria-labelledby="tit desc">
<title id="tit">Конституция ЮАР: принятие текста, судебная проверка и вступление в силу</title>
<desc id="desc">8 мая 1996 года принят первый текст. 6 сентября отказ в сертификации. 11 октября принят исправленный текст. 4 декабря сертификация. 4 февраля 1997 года вступление в силу.</desc>
<rect width="650" height="576" rx="22" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="31" font-weight="700" fill="#231933">Как вступила в силу Конституция ЮАР</text>
<text x="35" y="79" font-size="20" fill="#4a4155">Одобрение текста и запуск — разные события</text>
<line x1="140" y1="111" x2="140" y2="502" stroke="#ad9eac" stroke-width="2"/>''']
months=["","янв.","фев.","мар.","апр.","мая","июн.","июл.","авг.","сент.","окт.","нояб.","дек."]
for i,row in enumerate(rows):
 y=108+81*i
 year,month,day=map(int,row["date"].split("-"))
 a,b=("#2d5a50","#e4eee6") if i in (0,2,4) else ("#7b4438","#f4e7df")
 out.append(f'''<text x="33" y="{y+25}" font-size="21" font-weight="700" fill="#231933">{day} {months[month]}</text>
<text x="33" y="{y+53}" font-size="19" fill="#4a4155">{year}</text>
<circle cx="140" cy="{y+36}" r="6" fill="{a}" stroke="#faf7ed" stroke-width="2"/>
<rect x="158" y="{y}" width="455" height="68" rx="12" fill="{b}"/>
<text x="174" y="{y+27}" font-size="23" font-weight="700" fill="#231933">{row["event"]}</text>
<text x="174" y="{y+52}" font-size="18" fill="{a}">{row["organ"]}</text>''')
out.append('''<text x="35" y="546" font-size="18" fill="#4a4155">По решениям Конституционного суда и справке правительства</text>
</g></svg>''')
Path(__file__).with_name("P-05-fig3-za-certification.svg").write_text("\n".join(out)+"\n",encoding="utf-8")
