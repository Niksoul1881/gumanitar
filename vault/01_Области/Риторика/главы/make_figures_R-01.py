"""Plot a disclosed fictional example of a composition-induced change."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
with (HERE/"R-01-training-conversion.csv").open(newline="",encoding="utf-8") as file:
    rows={(r["period"],r["segment"]):(int(r["visits"]),int(r["orders"])) for r in csv.DictReader(file)}

def t(x,y,v,*,size=17,weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="#243f45" font-weight="{weight}">{escape(str(v))}</text>'

def r(x,y,w,h,fill):
    return f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="3" fill="{fill}"/>'

def value(period,key):
    if key=="all":
        verses=[row for (time,_),row in rows.items() if time==period]
        visits,orders=map(sum,zip(*verses))
    else:
        visits,orders=rows[period,key]
    return 100*orders/visits

assert (value("before","all"),value("after","all"))==(10,12)
assert all(value("before",key)>value("after",key) for key in ("interested","other"))
s=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="810" height="465" viewBox="0 0 810 465" role="img" aria-labelledby="t d">',
    '<title id="t">Общая конверсия выросла, а внутри двух групп снизилась</title>',
    '<desc id="d">Учебные значения: всего 10 и 12 процентов, заинтересованные 20 и 18, прочие примерно 3,33 и 3. Изменились доли групп.</desc>',
    '<rect width="810" height="465" rx="20" fill="#eef4f3"/><g font-family="system-ui, sans-serif">',
    t(31,43,"Общий результат и результат внутри групп",size=26,weight=760),
    t(31,75,"Доля заказов от посещений. Учебные числа.",size=17),
    r(31,94,20,10,"#6e87a1"),t(58,104,"До",size=15),
    r(141,94,20,10,"#28776e"),t(168,104,"После",size=15),
]
for i,(key,label) in enumerate([("all","Все посещения"),("interested","Заинтересованные"),("other","Прочие")]):
    y=136+i*79
    s.append(t(31,y+23,label,weight=700))
    for j,(period,color) in enumerate([("before","#6e87a1"),("after","#28776e")]):
        v=value(period,key)
        w=23*v
        s += [r(218,y+j*25,w,21,color),t(227+w,y+j*25+17,f"{v:.2f}".rstrip("0").rstrip(".").replace(".",",")+" %",size=16,weight=720)]
s += [t(31,397,"Доля заинтересованных выросла с 40 % до 60 % посещений.",size=16),
      t(31,433,"Это не наблюдение магазина и не результат теста доставки.",size=16),"</g></svg>"]
(HERE/"R-01-fig4-composition.svg").write_text("\n".join(s)+"\n",encoding="utf-8")
