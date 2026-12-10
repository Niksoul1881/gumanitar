from pathlib import Path
import csv
rows=list(csv.DictReader(Path(__file__).with_name("P-02-referendum.csv").open(encoding="utf-8-sig")))
v={r["indicator"]:int(r["value"]) for r in rows}
assert v["leave"]+v["remain"]+v["rejected"]==v["cast"]
def n(key):
 return f"{v[key]:,}".replace(","," ")
def pct(num,den):
 return f"{num/den*100:.1f}".replace(".",",")+"%"
valid=v["leave"]+v["remain"]
a=568*v["leave"]/valid
b=568*v["cast"]/v["registered"]
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="465" viewBox="0 0 650 465" role="img" aria-labelledby="title description">
<title id="title">Референдум Великобритании 2016 года: два знаменателя</title>
<desc id="description">51,9% за выход и 48,1% за сохранение членства среди действительных голосов. Явка 72,2% среди зарегистрированных, включая отклонённые бюллетени.</desc>
<rect width="650" height="465" rx="22" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Результат и явка — разные доли</text>
<text x="35" y="78" font-size="21" fill="#4a4155">Референдум о членстве в ЕС · 23 июня 2016 года</text>
<text x="40" y="134" font-size="22" font-weight="700" fill="#231933">Действительные голоса: {valid:,}</text>
<rect x="40" y="154" width="568" height="52" rx="10" fill="#8a493e"/>
<rect x="40" y="154" width="{a:.1f}" height="52" rx="10" fill="#275b50"/>
<text x="56" y="188" font-size="22" font-weight="700" fill="#fff">Выход {pct(v["leave"],valid)}</text>
<text x="{54+a:.1f}" y="188" font-size="21" font-weight="700" fill="#fff">Остаться {pct(v["remain"],valid)}</text>
<text x="40" y="264" font-size="22" font-weight="700" fill="#231933">Зарегистрированы: {n("registered")}</text>
<rect x="40" y="285" width="568" height="52" rx="10" fill="#e1d8dd"/>
<rect x="40" y="285" width="{b:.1f}" height="52" rx="10" fill="#51456b"/>
<text x="56" y="319" font-size="22" font-weight="700" fill="#fff">Явка {pct(v["cast"],v["registered"])}</text>
<text x="40" y="376" font-size="20" fill="#4a4155">В явке учтены {n("rejected")} отклонённых бюллетеней.</text>
<text x="40" y="424" font-size="18" fill="#4a4155">Источник: Избирательная комиссия Великобритании</text>
</g></svg>'''.replace(f"{valid:,}",f"{valid:,}".replace(","," "))
Path(__file__).with_name("P-02-fig4-referendum.svg").write_text(svg+"\n",encoding="utf-8")
