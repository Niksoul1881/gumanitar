"""Plot two noninterchangeable Arctic shipping metrics from one PAME release."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
with (HERE/"D-15-pame-arctic-shipping.csv").open(newline="", encoding="utf-8") as file:
    rows=list(csv.DictReader(file))
assert [r["year"] for r in rows]==["2013","2025"]

def t(x,y,v,*,size=17,weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="#243f45" font-weight="{weight}">{escape(str(v))}</text>'

s=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="810" height="570" viewBox="0 0 810 570" role="img" aria-labelledby="t d">',
    '<title id="t">Судоходство в зоне Полярного кодекса, два показателя PAME</title>',
    '<desc id="d">В 2013 и 2025 году 1298 и 1812 уникальных судов, пройденные расстояния 6,1 и 11,9 миллиона морских миль. Панели имеют разные шкалы.</desc>',
    '<rect width="810" height="570" rx="20" fill="#eef4f3"/><g font-family="system-ui, sans-serif">',
    t(31,43,"Арктика: число судов и пройденное расстояние",size=26,weight=760),
    t(31,74,"Зона Полярного кодекса. Отдельная шкала для каждого показателя.",size=16),
]
for stem,y0,cap,title in [
    ("unique_ships",129,2000,"А. Уникальные суда, единиц"),
    ("distance_million_nautical_miles",330,13,"Б. Суммарное расстояние, млн морских миль"),
]:
    s.append(t(31,y0,title,size=20,weight=720))
    for k,row in enumerate(rows):
        y=y0+27+k*52
        w=520*float(row[stem])/cap
        label=(f"{int(row[stem]):,}".replace(",", " ") if stem=="unique_ships" else row[stem].replace(".",","))
        s += [t(31,y+20,row["year"],weight=650),
              f'<rect x="122" y="{y}" width="{w:.2f}" height="27" rx="4" fill="{"#7d9bb2" if k==0 else "#23746e"}"/>',
              t(133+w,y+20,label,weight=750)]
s += [t(31,506,"Ни один из этих рядов не измеряет тонны сквозного груза.",size=18,weight=700),
      t(31,541,"Источник: PAME, Arctic Ship Traffic Data, сравнение 2013 и 2025.",size=16),"</g></svg>"]
(HERE/"D-15-fig5-arctic-shipping.svg").write_text("\n".join(s)+"\n",encoding="utf-8")
