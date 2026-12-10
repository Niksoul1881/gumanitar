from pathlib import Path
import csv
rows=list(csv.DictReader(Path(__file__).with_name("P-01-paris-budget.csv").open(encoding="utf-8-sig")))
v={r["indicator"]:int(r["value"]) for r in rows}
assert v["submitted"]==v["eligible"]+v["ineligible"]
assert v["on_ballot"]>=v["selected"]
def n(key):
 return f"{v[key]:,}".replace(","," ")
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="624" viewBox="0 0 650 624" role="img" aria-labelledby="title description">
<title id="title">Бюджет Парижа 2024: предложения и проекты</title>
<desc id="description">{n("submitted")} поступивших предложений, {n("eligible")} из них допустимых и {n("ineligible")} недопущенных. В сентябре {n("on_ballot")} проектов на голосовании и {n("selected")} победитель. Предложения и проекты — разные единицы.</desc>
<rect width="650" height="624" rx="22" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">На каких этапах выбирают проекты</text>
<text x="35" y="78" font-size="21" fill="#4a4155">Партисипаторный бюджет Парижа · 2024 год</text>
<rect x="34" y="105" width="582" height="195" rx="14" fill="#e1efe8"/>
<text x="55" y="141" font-size="20" font-weight="700" fill="#265345">МАЙ · В СВОДКЕ УЧТЕНЫ ПРЕДЛОЖЕНИЯ</text>
<text x="54" y="197" font-size="42" font-weight="700" fill="#231933">{n("submitted")}</text>
<text x="180" y="196" font-size="23" fill="#231933">предложений поступило</text>
<text x="55" y="244" font-size="24" font-weight="700" fill="#231933">{n("eligible")}</text>
<text x="112" y="244" font-size="21" fill="#231933">допустили к экспертизе</text>
<text x="55" y="278" font-size="24" font-weight="700" fill="#231933">{n("ineligible")}</text>
<text x="112" y="278" font-size="21" fill="#231933">не прошли проверку допустимости</text>
<text x="36" y="331" font-size="19" fill="#59393c">Сходные предложения могли объединиться в проект.</text>
<rect x="34" y="350" width="582" height="164" rx="14" fill="#f3e7e1"/>
<text x="55" y="386" font-size="20" font-weight="700" fill="#76413c">СЕНТЯБРЬ · ГОЛОСОВАНИЕ ПО ПРОЕКТАМ</text>
<text x="54" y="436" font-size="32" font-weight="700" fill="#231933">{n("on_ballot")}</text>
<text x="125" y="435" font-size="22" fill="#231933">проектов в бюллетене</text>
<text x="54" y="477" font-size="32" font-weight="700" fill="#231933">{n("selected")}</text>
<text x="125" y="476" font-size="22" fill="#231933">проект победил</text>
<text x="35" y="557" font-size="20" fill="#4a4155">Победа на голосовании ещё не означает выполнения.</text>
<text x="35" y="591" font-size="18" fill="#4a4155">Источники: отчёт комиссии 29 мая и итоги Ville de Paris</text>
</g></svg>'''
Path(__file__).with_name("P-01-fig4-paris-budget.svg").write_text(svg+"\n",encoding="utf-8")
