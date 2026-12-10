"""Make one editing diagram and one source-based chart."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
with (HERE/"R-07-sayfi-comprehension.csv").open(newline="",encoding="utf-8") as file:
    rows=[(r["text"],*(float(r[k]) for k in ("mean_diff_pp","ci_low_pp","ci_high_pp"))) for r in csv.DictReader(file)]
assert len(rows)==2 and all(lo<m<hi for _,m,lo,hi in rows)

def text(x,y,value,*,size=17,weight=500,anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="#243f45" font-weight="{weight}">{escape(str(value))}</text>'

def start(title,desc,height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img" aria-labelledby="t d">',
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>',
            f'<rect width="840" height="{height}" rx="20" fill="#eef4f3"/><g font-family="system-ui, sans-serif">']
def write(name,items):
    (HERE/name).write_text("\n".join(items+["</g></svg>"])+"\n",encoding="utf-8")

s=start("Три прохода ясной редакторской правки","Сначала защищаем смысл, затем заменяем слабые слова, затем сверяем исходное утверждение.",396)
s.extend([text(32,44,"Редактура: убрать трение, сохранить смысл",size=26,weight=760),
          text(32,75,"Исходный текст остаётся доступен для сверки.",size=17)])
boxes=[("1  До правки","Кто, что, когда?","Где условие и мера уверенности?"),
       ("2  Во время","Назови действие глаголом.","Убери повтор, а не оговорку."),
       ("3  После","Сверь числа и охват.","Проверь, не появилось обещание.")]
for i,(title,a,b) in enumerate(boxes):
    y=103+i*91
    s += [f'<rect x="31" y="{y}" width="778" height="70" rx="8" fill="{"#d9eae4" if i%2==0 else "#e2e8ee"}"/>',
          text(48,y+29,title,size=20,weight=730),text(285,y+27,a,size=18),text(285,y+53,b,size=17)]
write("R-07.svg",s)
s=start("Различие результатов двух текстов в тесте понимания","Разница в процентных пунктах и 95-процентные интервалы. ВОЗ: плюс 19,8, от 14,7 до 24,9. CDC: плюс 3,9, от минус 0,7 до 8,3.",443)
s.extend([text(31,43,"Ясная версия: правильные ответы в двух сравнениях",size=23,weight=760),
          text(31,76,"Разность средних долей, процентные пункты. Линии — 95 % ДИ.",size=16)])
x=lambda v: 300+18*v
s.extend([f'<line x1="{x(0)}" y1="111" x2="{x(0)}" y2="330" stroke="#69837c" stroke-dasharray="4 4"/>',
          f'<line x1="{x(-5)}" y1="330" x2="{x(28)}" y2="330" stroke="#69837c"/>'])
for val in (-5,0,5,10,15,20,25):
    s.extend([f'<line x1="{x(val)}" y1="330" x2="{x(val)}" y2="336" stroke="#69837c"/>',
              text(x(val),358,str(val).replace("-","−"),size=16,anchor="middle")])
f=lambda v:f"{v:+.1f}".replace(".",",").replace("-","−")
for i,(key,m,lo,hi) in enumerate(rows):
    y=150+i*95
    title="Текст ВОЗ" if key=="WHO" else "Текст CDC"
    s.extend([text(31,y+4,title,weight=750),
            f'<path d="M{x(lo):.2f} {y-8}v16 M{x(lo):.2f} {y}H{x(hi):.2f} M{x(hi):.2f} {y-8}v16" stroke="#28776e" stroke-width="2.5"/>',
            f'<circle cx="{x(m):.2f}" cy="{y}" r="6" fill="#28776e"/>',
            text(31,y+32,f"{f(m)} ({f(lo)} … {f(hi)})",size=15)])
s.append(text(31,410,"Источник: Sayfi и соавторы, Journal of Clinical Epidemiology, 2024.",size=16))
write("R-07-fig5-comprehension.svg",s)
