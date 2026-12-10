"""Plot published May 2024 BLS OEWS occupational shares and concentration ratios."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
with (HERE/"D-14-bls-san-jose-2024.csv").open(newline="",encoding="utf-8") as file:
    rows=list(csv.DictReader(file))
shares=[(r["occupation_ru"],float(r["value_san_jose"]),float(r["value_us"])) for r in rows if r["kind"]=="share"]
lq=[(r["occupation_ru"],float(r["value_san_jose"])) for r in rows if r["kind"]=="lq"]
assert len(shares)==4 and len(lq)==5

def t(x,y,v,*,size=17,fill="#283e43",weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}">{escape(str(v))}</text>'

def r(x,y,w,h,fill):
    return f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="3" fill="{fill}"/>'

def n(v,d):
    return f"{v:.{d}f}".replace(".",",")

s=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="860" height="667" viewBox="0 0 860 667" role="img" aria-labelledby="t d">',
    '<title id="t">Профессиональная структура Сан-Хосе, май 2024</title>',
    '<desc id="d">Верхняя панель сравнивает доли профессий в Сан-Хосе и США. Нижняя показывает, во сколько раз местная доля выбранной профессии отличается от национальной.</desc>',
    '<rect width="860" height="667" rx="18" fill="#f3f5ef"/><g font-family="system-ui, sans-serif">',
    t(31,43,"Сан-Хосе: доля профессии и её концентрация",size=26,weight=760),
    t(31,75,"А. Доля всех учтённых рабочих мест, %",size=19,weight=740),
    r(31,90,20,10,"#277c75"),t(58,100,"Агломерация Сан-Хосе",size=14),
    r(252,90,20,10,"#7896af"),t(279,100,"США",size=14),
]
for i,(label,local,us) in enumerate(shares):
    y=125+i*52
    a,b=local*32,us*32
    s += [t(31,y+16,label),r(321,y,a,14,"#277c75"),r(321,y+18,b,12,"#7896af"),
          t(329+a,y+12,n(local,1),size=15,weight=750),
          t(329+b,y+29,n(us,1),size=15)]
s += [t(31,360,"Б. Коэффициент локализации по профессиям",size=19,weight=740),
      t(31,387,"1,00 означает совпадение долей Сан-Хосе и США",size=15),
      '<line x1="386" y1="404" x2="386" y2="609" stroke="#a54732" stroke-width="2" stroke-dasharray="4 4"/>']
for i,(label,v) in enumerate(lq):
    y=412+i*39
    w=v*65
    s += [t(31,y+17,label),r(321,y,w,19,"#277c75"),t(331+w,y+16,n(v,2),size=16,weight=750)]
s += [t(31,640,"Источник: BLS OEWS, май 2024, таблицы A и 1. Выборка профессий.",size=16),"</g></svg>"]
(HERE/"D-14-fig5-bls-occupations.svg").write_text("\n".join(s)+"\n",encoding="utf-8")
