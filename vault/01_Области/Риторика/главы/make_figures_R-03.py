"""Plot three windows disclosed in the same ONS bulletin."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
with (HERE/"R-03-ons-retail-vintage.csv").open(newline="",encoding="utf-8") as file:
    rows=[(r["window_ru"],float(r["change_percent"])) for r in csv.DictReader(file)]
assert [v for _,v in rows] == [0.4,-0.3,2.5]

def t(x,y,v,*,size=17,weight=500,anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="#243f45" font-weight="{weight}">{escape(str(v))}</text>'

s=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="420" viewBox="0 0 840 420" role="img" aria-labelledby="t d">',
    '<title id="t">Розничные продажи Великобритании, разные окна сравнения</title>',
    '<desc id="d">Выпуск ONS от 23 января 2026 года: плюс 0,4 за месяц, минус 0,3 за квартал, плюс 2,5 за год, проценты.</desc>',
    '<rect width="840" height="420" rx="20" fill="#eef4f3"/><g font-family="system-ui, sans-serif">',
    t(31,43,"Розничные продажи: один выпуск, три окна",size=26,weight=760),
    t(31,75,"Изменение реального объёма, %, с сезонной корректировкой.",size=17),
    '<line x1="386" y1="110" x2="386" y2="313" stroke="#69837c" stroke-width="1.5"/>',
    t(386,105,"0",size=15,anchor="middle"),
]
for i,(label,v) in enumerate(rows):
    y=128+i*64
    w=abs(v)*140
    x=386-w if v<0 else 386
    fill="#a14e38" if v<0 else "#31786d"
    val=f"{v:+.1f}".replace(".",",").replace("-","−")
    s.extend([t(31,y+22,label,weight=670),
              f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="28" rx="4" fill="{fill}"/>',
              t(396+w if v>0 else x-9,y+21,val,size=17,weight=730,anchor="start" if v>0 else "end")])
s += [t(31,353,"Показатели нельзя складывать: у них разные базы сравнения.",size=16),
      t(31,390,"Источник: ONS, Retail sales, Great Britain: December 2025, 23.01.2026.",size=16),"</g></svg>"]
(HERE/"R-03-fig5-ons-comparison.svg").write_text("\n".join(s)+"\n",encoding="utf-8")
