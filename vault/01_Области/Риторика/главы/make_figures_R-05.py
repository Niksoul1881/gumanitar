"""Plot a disclosed fictional product-returns example."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
with (HERE/"R-05-training-returns.csv").open(newline="",encoding="utf-8") as file:
    rows={(r["model"],r["period"]):(int(r["delivered"]),int(r["returned"])) for r in csv.DictReader(file)}
assert len(rows)==4

def t(x,y,v,*,size=17,weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="#243f45" font-weight="{weight}">{escape(str(v))}</text>'

def r(x,y,w,h,fill):
    return f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="3" fill="{fill}"/>'

s=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="482" viewBox="0 0 840 482" role="img" aria-labelledby="t d">',
    '<title id="t">Два товара, число и доля возвратов</title>',
    '<desc id="d">У А число возвратов с 40 до 72, доля с 8 до 12 процентов. У Б число с 25 до 40, доля с 10 до 8. Данные учебные.</desc>',
    '<rect width="840" height="482" rx="20" fill="#eef4f3"/><g font-family="system-ui, sans-serif">',
    t(31,43,"Число возвратов и доля — разные выводы",size=26,weight=760),
    t(31,76,"Учебные заказы, окно учёта после доставки одинаковое.",size=17),
    r(31,96,20,10,"#6e87a1"),t(58,107,"До",size=15),
    r(141,96,20,10,"#28776e"),t(168,107,"После",size=15),
    t(192,148,"Возвраты, шт.",size=18,weight=720),
    t(519,148,"Доля доставленных, %",size=18,weight=720),
]
for i,(key,label) in enumerate([("A","Модель А"),("B","Модель Б")]):
    y=179+i*105
    s.append(t(31,y+23,label,weight=710))
    for j,(period,color) in enumerate([("before","#6e87a1"),("after","#28776e")]):
        n,v=rows[key,period]
        a,b=v*3.1,100*v/n*17
        s += [r(192,y+j*31,a,22,color),t(203+a,y+j*31+17,v,size=16,weight=710),
              r(519,y+j*31,b,22,color),t(530+b,y+j*31+17,f"{100*v/n:.0f} %",size=16,weight=710)]
s += [t(31,408,"У модели Б возвратов больше в штуках, но ниже доля.",size=17,weight=650),
      t(31,445,"Учебный пример, не данные магазина и не результат теста новой таблицы.",size=16),"</g></svg>"]
(HERE/"R-05-fig5-returns.svg").write_text("\n".join(s)+"\n",encoding="utf-8")
