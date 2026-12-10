from pathlib import Path

# Acemoglu, Johnson and Robinson (2001), table 4, panel A.
# Half-width of each segment is one published standard error.
rows=[("База · 64 страны",0.94,0.16),("Без 4 стран · 60",1.28,0.36),
      ("Без Африки · 37",0.58,0.10),("Контроль континентов · 64",0.98,0.30)]
x0,width,hi=305,340,1.8
def x(v): return x0+width*v/hi
def fmt(v): return f"{v:.2f}".replace(".",",")
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="357" viewBox="0 0 760 357" role="img" aria-labelledby="title description">','<title id="title">Четыре оценки из таблицы 4</title>','<desc id="description">База 0,94; без четырёх стран 1,28; без Африки 0,58; с контролем континентов 0,98. Отрезки плюс-минус одна стандартная ошибка.</desc>','<rect width="760" height="357" rx="18" fill="#fbfaf6"/>','<g font-family="system-ui, sans-serif" fill="#202c39">','<text x="30" y="46" font-size="26" font-weight="700">Как меняется оценка в разных колонках</text>','<text x="30" y="76" font-size="19">Коэффициент 2SLS, исход — логарифм ВВП на человека</text>']
for tick in (0,0.4,0.8,1.2,1.6):
    xpos=x(tick)
    parts.append(f'<path d="M{xpos:.1f} 98V273" stroke="#d7dddb"/><text x="{xpos:.1f}" y="295" text-anchor="middle" font-size="17">{str(tick).replace(".",",")}</text>')
for i,(label,v,se) in enumerate(rows):
    y=118+44*i
    parts.append(f'<text x="30" y="{y+7}" font-size="18">{label}</text><path d="M{x(v-se):.1f} {y}H{x(v+se):.1f}" stroke="#3a6e78" stroke-width="4"/><circle cx="{x(v):.1f}" cy="{y}" r="7" fill="#0e615d"/><text x="731" y="{y+7}" text-anchor="end" font-size="18" font-weight="700">{fmt(v)} ± {fmt(se)}</text>')
parts.append('<text x="30" y="334" font-size="17">Длина отрезка: ±1 стандартная ошибка, не 95 %-й интервал</text></g></svg>')
Path(__file__).with_name("P-25-fig4-estimates.svg").write_text("\n".join(parts)+"\n",encoding="utf-8")
