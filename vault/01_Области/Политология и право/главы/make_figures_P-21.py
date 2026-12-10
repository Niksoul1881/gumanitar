from pathlib import Path

# Card & Krueger, American Economic Review (1994), table 3, row 3.
# The difference uses unrounded values in the source.
series = [("Нью-Джерси", 0.59, "#0e766a"), ("Пенсильвания", -2.16, "#ae4c37")]
x0, scale = 578, 126
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="307" viewBox="0 0 760 307" role="img" aria-labelledby="title description">','<title id="title">Средний FTE на ресторан, изменение до и после</title>','<desc id="description">Нью-Джерси: плюс 0,59. Пенсильвания: минус 2,16. Опубликованная разность плюс 2,76.</desc>','<rect width="760" height="307" rx="18" fill="#fbfaf6"/>','<g font-family="system-ui, sans-serif" fill="#202c39">','<text x="30" y="46" font-size="26" font-weight="700">Как изменилась занятость на точку</text>','<text x="30" y="76" font-size="19">FTE на ресторан, 1992 год</text>']
for tick in (-2,-1,0,1):
    x=x0+scale*tick
    parts.append(f'<path d="M{x} 102V229" stroke="{("#6c7477" if not tick else "#dde2df")}"/><text x="{x}" y="251" text-anchor="middle" font-size="17">{str(tick).replace("-", "−")}</text>')
for i,(label,v,color) in enumerate(series):
    y=130+64*i
    x=x0+scale*v
    value=f"{v:+.2f}".replace(".",",").replace("-","−")
    parts.append(f'<text x="30" y="{y+7}" font-size="21">{label}</text><rect x="{min(x0,x)}" y="{y-15}" width="{abs(scale*v)}" height="30" rx="5" fill="{color}"/><text x="{x+(8 if v>0 else -8)}" y="{y+7}" text-anchor="{("start" if v>0 else "end")}" font-size="20" font-weight="650">{value}</text>')
parts.append('<text x="30" y="280" font-size="18">Опубликованная разность изменений: +2,76 FTE</text></g></svg>')
Path(__file__).with_name("P-21-fig4-fte.svg").write_text("\n".join(parts)+"\n",encoding="utf-8")
