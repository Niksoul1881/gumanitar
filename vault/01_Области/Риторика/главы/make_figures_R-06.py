"""Plot a disclosed practice case for a two-minute speech."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
with (HERE/"R-06-training-queues.csv").open(newline="",encoding="utf-8") as file:
    rows={r["metric"]:(int(r["base_minutes"]),int(r["pilot_minutes"])) for r in csv.DictReader(file)}
assert rows["consult_p90"][1]-rows["consult_p90"][0]==8

def t(x,y,v,*,size=17,weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="#243f45" font-weight="{weight}">{escape(str(v))}</text>'

def r(x,y,w,h,fill):
    return f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="3" fill="{fill}"/>'

s=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="463" viewBox="0 0 840 463" role="img" aria-labelledby="t d">',
    '<title id="t">Учебные результаты испытания очереди самовывоза</title>',
    '<desc id="d">Медиана самовывоза 18 и 12 минут, медиана консультаций 10 и 12, 90-й процентиль консультаций 20 и 28. Последний рост на 8 минут превышает порог в 4.</desc>',
    '<rect width="840" height="463" rx="20" fill="#eef4f3"/><g font-family="system-ui, sans-serif">',
    t(31,43,"Пилот ускорил выдачу, но выросло долгое ожидание",size=24,weight=760),
    t(31,76,"Учебные результаты. Сопоставимые пиковые часы, минуты.",size=17),
    r(31,96,20,10,"#6e87a1"),t(58,107,"База",size=15),
    r(145,96,20,10,"#28776e"),t(172,107,"Пилот",size=15),
]
for i,(key,label) in enumerate([("pickup_median","Самовывоз: медиана"),("consult_median","Консультации: медиана"),("consult_p90","Консультации: 90-й процентиль")]):
    y=137+i*73
    s.append(t(31,y+22,label,weight=680))
    for j,(v,fill) in enumerate(zip(rows[key],["#6e87a1","#28776e"])):
        w=v*15
        s += [r(344,y+j*25,w,21,fill),t(354+w,y+j*25+17,v,size=16,weight=720)]
s += [t(31,379,"Порог для долгих ожиданий: рост не более чем на 4 минуты.",size=17,weight=720),
      t(31,423,"Фактический в сценарии рост: +8 минут. Текущий вариант не расширяем.",size=17),"</g></svg>"]
(HERE/"R-06-fig5-queues.svg").write_text("\n".join(s)+"\n",encoding="utf-8")
