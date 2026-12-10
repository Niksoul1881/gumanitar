"""Plot two published Trip.com hybrid-work trial outcomes on separate scales."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
with (HERE/"R-04-trip-hybrid-2024.csv").open(newline="",encoding="utf-8") as file:
    rows={r["metric"]:(float(r["control"]),float(r["hybrid"])) for r in csv.DictReader(file)}
assert rows["attrition"]==(7.2,4.8) and rows["work_satisfaction"]==(7.84,8.19)

def t(x,y,v,*,size=17,weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="#243f45" font-weight="{weight}">{escape(str(v))}</text>'

s=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="500" viewBox="0 0 840 500" role="img" aria-labelledby="t d">',
    '<title id="t">Два исхода эксперимента Trip.com с гибридной работой</title>',
    '<desc id="d">Доля ушедших: 7,2 процента в контроле и 4,8 процента в гибридной группе. Оценка удовлетворённости работой: 7,84 и 8,19 из 10.</desc>',
    '<rect width="840" height="500" rx="20" fill="#eef4f3"/><g font-family="system-ui, sans-serif">',
    t(31,43,"Гибридная работа: удержание и удовлетворённость",size=25,weight=760),
    t(31,76,"Эксперимент Trip.com. Показаны разные метрики на отдельных шкалах.",size=16),
]
for key,cap,scale,digits,y0 in [
    ("attrition","А. Доля ушедших, %",10,1,132),
    ("work_satisfaction","Б. Удовлетворённость работой, баллы из 10",10,2,288),
]:
    a,b=rows[key]
    s.append(t(31,y0,cap,size=20,weight=740))
    for j,(label,v,fill) in enumerate([("Контроль",a,"#6e87a1"),("Гибридная группа",b,"#28776e")]):
        y=y0+22+j*38
        w=560*v/scale
        labelv=f"{v:.{digits}f}".replace(".",",")+(" %" if digits==1 else "")
        s.extend([t(31,y+20,label,weight=670),
                  f'<rect x="223" y="{y}" width="{w:.2f}" height="25" rx="4" fill="{fill}"/>',
                  t(232+w,y+19,labelv,size=16,weight=730)])
s += [t(31,459,"Источник: Bloom, Han и Liang, Nature, 2024. Гибрид — два дня дома.",size=16),"</g></svg>"]
(HERE/"R-04-fig5-hybrid-trial.svg").write_text("\n".join(s)+"\n",encoding="utf-8")
