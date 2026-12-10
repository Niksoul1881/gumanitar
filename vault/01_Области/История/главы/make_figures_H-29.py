"""Rebuild H-29's calendar timeline from source-linked observations."""
from pathlib import Path
from datetime import date
from xml.sax.saxutils import escape
import csv

here=Path(__file__).parent
rows=list(csv.DictReader((here/'H-29-events.csv').open(encoding='utf-8-sig',newline='')))
dates=[date.fromisoformat(r['date']) for r in rows]
assert dates==sorted(set(dates))
assert [(dates[j]-dates[i]).days for i,j in [(0,3),(3,6),(6,10)]]==[25,5,7]
start=dates[0]
color={'trigger':'#997128','diplomacy':'#17685b','mobilization':'#565da5','war':'#a04035'}
ink,quiet,bg='#192c30','#425b5f','#faf4e9'
def x(d):return 545+(d-start).days*10.2
def t(a,b,s,size=17,fill=ink,weight='normal'):
    return f'<text x="{a}" y="{b}" font-size="{size}" fill="{fill}" font-weight="{weight}">{escape(s)}</text>'
out=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="676" viewBox="0 0 960 676" role="img" aria-labelledby="tg dg">',
 '<title id="tg">Июльский кризис на календарной шкале</title>',
 '<desc id="dg">Даты выбранных событий с 28 июня по 4 августа 1914 года. Точки показывают календарную последовательность, а не причинные связи.</desc>',
 f'<rect width="960" height="676" rx="20" fill="{bg}"/>','<g font-family="system-ui, Segoe UI, sans-serif">',
 t(35,51,'Июльский кризис на календарной шкале',30,ink,'bold'),
 t(35,80,'1914 · одна и та же шкала для всех событий',18,quiet)]
for d,label in [(date(1914,6,28),'28 июня'),(date(1914,7,5),'5 июля'),(date(1914,7,12),'12 июля'),(date(1914,7,19),'19 июля'),(date(1914,7,26),'26 июля'),(date(1914,8,4),'4 авг.')]:
    no=x(d)
    out.append(f'<path d="M{no:.1f} 131V569" stroke="#cec8ba" stroke-dasharray="4 4"/>')
    out.append(t(f'{no-21:.1f}',122,label,13,quiet))
for i,(d,row) in enumerate(zip(dates,rows)):
    y=153+i*39
    if i%2==0:
        out.append(f'<path d="M31 {y+19}H930" stroke="#e8e0d1"/>')
    c=color[row['kind']]
    out.append(f'<circle cx="{x(d):.1f}" cy="{y}" r="6.8" fill="{c}" stroke="{bg}" stroke-width="2"/>')
    out.extend([t(35,y+5,d.strftime('%d.%m'),17,c,'bold'),t(108,y+5,row['event'],17)])
for a,k,label in [(42,'trigger','Повод'),(167,'diplomacy','Дипломатия'),(321,'mobilization','Мобилизация'),(494,'war','Объявление войны')]:
    out.append(f'<circle cx="{a}" cy="600" r="6" fill="{color[k]}"/>')
    out.append(t(a+13,606,label,16))
out.extend([t(35,647,'Выбранные события, а не полный список и не причинные связи.',16,quiet),'</g></svg>'])
(here/'H-29.svg').write_text('\n'.join(out)+'\n',encoding='utf-8',newline='\n')
