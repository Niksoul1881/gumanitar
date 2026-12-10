"""Plot three explicitly defined ORR passenger service metrics."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
with (HERE/"R-02-orr-punctuality.csv").open(newline="",encoding="utf-8") as file:
    rows=[(r["metric"],float(r["period_2024_25_percent"]),float(r["period_2025_26_percent"])) for r in csv.DictReader(file)]
assert [m for m,_,_ in rows]==["On Time","Time to 3","Passenger cancellations"]

def t(x,y,v,*,size=17,weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="#243f45" font-weight="{weight}">{escape(str(v))}</text>'

def r(x,y,w,h,fill):
    return f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="3" fill="{fill}"/>'

s=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="500" viewBox="0 0 840 500" role="img" aria-labelledby="t d">',
    '<title id="t">Пунктуальность и отмены, инфраструктура Network Rail</title>',
    '<desc id="d">В двух периодах метрика On Time 66,4 и 65,9 процента, Time to 3 — 84,3 и 84,1 процента, показатель отмен — 4,1 и 3,5 процента.</desc>',
    '<rect width="840" height="500" rx="20" fill="#eef4f3"/><g font-family="system-ui, sans-serif">',
    t(31,43,"Пунктуальность и отмены: разные показатели",size=26,weight=760),
    t(31,75,"Великобритания, пассажирские перевозки, сеть Network Rail.",size=17),
    r(31,96,20,10,"#6e87a1"),t(58,107,"Апрель 2024 — март 2025",size=15),
    r(286,96,20,10,"#28776e"),t(313,107,"Апрель 2025 — март 2026",size=15),
]
for i,(label,a,b) in enumerate(rows):
    y=143+i*84
    s.append(t(31,y+23,label if i<2 else "Показатель отмен",weight=700))
    for j,(v,color) in enumerate([(a,"#6e87a1"),(b,"#28776e")]):
        w=5.96*v
        s += [r(232,y+j*25,w,21,color),t(241+w,y+j*25+17,f"{v:.1f}".replace(".",",")+" %",size=16,weight=720)]
s += [t(31,422,"Пунктуальность — учтённые остановки. Отмены — взвешенный показатель рейсов.",size=16),
      t(31,462,"Источник: ORR, Annual assessment of Network Rail 2025 to 2026.",size=16),"</g></svg>"]
(HERE/"R-02-fig5-orr-measures.svg").write_text("\n".join(s)+"\n",encoding="utf-8")
