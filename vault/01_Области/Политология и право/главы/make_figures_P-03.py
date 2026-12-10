from pathlib import Path
import csv
rows=list(csv.DictReader(Path(__file__).with_name("P-03-paye-before.csv").open(encoding="utf-8-sig")))
assert [(r["tax_year"],int(r["above_threshold"]),int(r["chargeable"])) for r in rows]==[
 ("1939–40",10300000,4100000),("1940–41",12000000,6000000)]
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="475" viewBox="0 0 650 475" role="img" aria-labelledby="title description">
<title id="title">Сколько человек облагалось налогом до PAYE</title>
<desc id="description">1939–40: доход выше порога у 10,3 миллиона, подоходным налогом облагались 4,1 миллиона. 1940–41: 12,0 и 6,0 миллиона соответственно. Оценки Казначейства, млн человек.</desc>
<rect width="650" height="475" rx="22" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Обязанность платить до запуска PAYE</text>
<text x="35" y="78" font-size="21" fill="#4a4155">Великобритания · оценки, млн человек</text>
<rect x="36" y="109" width="21" height="20" rx="3" fill="#654975"/>
<text x="66" y="126" font-size="20" fill="#231933">Доход выше порога</text>
<rect x="335" y="109" width="21" height="20" rx="3" fill="#2f594d"/>
<text x="365" y="126" font-size="20" fill="#231933">Облагались налогом</text>''']
for i,row in enumerate(rows):
 y=163+126*i
 svg.append(f'<text x="36" y="{y+17}" font-size="23" font-weight="700" fill="#231933">{row["tax_year"]}</text>')
 for j,(key,color) in enumerate((("above_threshold","#654975"),("chargeable","#2f594d"))):
  n=int(row[key])/1_000_000
  w=n*42
  y0=y+30+j*36
  label=f"{n:.1f}".replace(".",",")
  svg.append(f'''<rect x="36" y="{y0}" width="{w:.1f}" height="23" fill="{color}" rx="5"/>
<text x="{48+w:.1f}" y="{y0+19}" font-size="21" font-weight="700" fill="#231933">{label}</text>''')
svg.append('''<text x="36" y="427" font-size="19" fill="#4a4155">Не число фактически перечисливших налог</text>
<text x="36" y="451" font-size="18" fill="#4a4155">Hansard · ответ Казначейства 18 ноября 1941 года</text>
</g></svg>''')
Path(__file__).with_name("P-03-fig4-paye-before.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")
