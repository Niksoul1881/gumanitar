from csv import DictReader
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-14-storage-and-scenario.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(DictReader(f))

def row(i,r):
    a=float(r['value'])
    storage=i<2
    y=152+i*61+(81 if not storage else 0)
    width=a*(3.25 if storage else 5.25)
    fill=['#879b88','#387163','#7f5744','#63876d','#a64f42'][i]
    value=f'{a:g}'.replace('.',',')+(' %' if storage else '')
    return f'<text x="34" y="{y+17}" fill="#243f35" font-size="16">{escape(r["metric"])}</text><rect x="280" y="{y}" width="{width:.1f}" height="22" rx="3" fill="{fill}"/><text x="{289+width:.1f}" y="{y+17}" fill="{fill}" font-weight="730" font-size="16">{value}</text>'

img=f'''<svg xmlns="http://www.w3.org/2000/svg" width="695" height="624" viewBox="0 0 695 624" role="img" aria-labelledby="heading description">
<title id="heading">Хранилища ЕС в ноябре 2022 года и отдельный сценарий МЭА</title>
<desc id="description">Цель 80 процентов заполнения хранилищ, наблюдение 94,9 процента. В отдельном сценарии на 2023 год возможный разрыв 57 млрд кубометров, примерно 30 покрываются намеченными изменениями, остаток 27.</desc>
<rect width="695" height="624" rx="16" fill="#fbf8ee"/>
<g font-family="system-ui,sans-serif">
<text x="31" y="46" font-size="25" font-weight="750" fill="#223b33">Факт хранения и сценарий дефицита</text>
<text x="31" y="81" font-size="16" fill="#485c52">Две разные шкалы, не один газовый баланс</text>
<rect x="24" y="102" width="646" height="152" rx="8" fill="#eef0e5"/>
<text x="34" y="128" font-size="17" font-weight="730" fill="#485c52">Заполненность хранилищ, доля ёмкости</text>
<rect x="24" y="275" width="646" height="234" rx="8" fill="#f3ece0"/>
<text x="34" y="303" font-size="17" font-weight="730" fill="#674c3d">Условный стресс-тест на 2023 год, млрд м³</text>
{''.join(row(i,r) for i,r in enumerate(rows))}
<text x="31" y="548" font-size="15" fill="#485c52">Сценарные 57, 30 и 27 нельзя выдавать за фактические итоги 2023 года.</text>
<text x="31" y="579" font-size="14" fill="#485c52">Источники: Еврокомиссия COM(2023) 182, отчёт МЭА декабря 2022 года.</text>
</g></svg>
'''
(root/'G-14-fig3-storage-and-scenario.svg').write_text(img,encoding='utf-8')
