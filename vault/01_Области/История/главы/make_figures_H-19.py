"""Rebuild two H-19 SVGs from the cited statute and Fritschy table A1."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).parent
INK = '#241f1a'
BG = '#fbf5e9'
WOOL = '#a14736'
WATER = '#26665e'
MUTE = '#5c5144'

def start(title, desc, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{height}" viewBox="0 0 640 {height}" role="img" aria-labelledby="title description">',
            f'<title id="title">{escape(title)}</title><desc id="description">{escape(desc)}</desc>',
            f'<rect width="640" height="{height}" rx="16" fill="{BG}"/>',
            f'<g font-family="system-ui, sans-serif" fill="{INK}">']

def label(x, y, value, size=20, color=INK, bold=False, align='start'):
    return f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{escape(value)}</text>'

def line(x1, y1, x2, y2, color, width=1, dash=''):
    stroke = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" fill="none" stroke="{color}" stroke-width="{width}"{stroke}/>'

def save(path, markup):
    (ROOT / path).write_text('\n'.join(markup + ['</g></svg>', '']), encoding='utf-8')

with (ROOT / 'H-19-holland-a1.csv').open(encoding='utf-8', newline='') as f:
    rows = [{k: int(v) for k, v in row.items()} for row in csv.DictReader(f)]
assert [row['year'] for row in rows] == list(range(1606, 1613))
assert all(0 <= row[k] < 7_000_000 for row in rows for k in ('war_florins','interest_florins'))

def x(year):
    return 74 + (year - 1606)*86

def y(value):
    return 334 - (value/1_000_000)*(218/7)

g = start('Голландия: расходы и проценты, 1606–1612',
          'Реконструкция таблицы A1 Фритсхи. Военные расходы снизились с 6,12 млн флоринов в 1608 году до 4,15 млн в 1610 году; процентная нагрузка в обоих годах около 1,4 млн.', 456)
g += [label(26,43,'Голландия: расходы и проценты',31,bold=True),
      label(27,75,'Млн номинальных флоринов · 1606–1612',21,MUTE)]
for number in range(8):
    yy = y(number*1_000_000)
    g += [line(74,yy,590,yy,'#d7cdbb',1),label(58,round(yy+6),str(number),20,MUTE,align='end')]
for row in rows:
    xx=x(row['year'])
    g.append(label(xx,362,str(row['year']),20,MUTE,align='middle'))
g += [line(x(1609),114,x(1609),334,'#7e7567',2,'6 5'),label(x(1609)+11,124,'Начало перемирия',18,MUTE)]
for key,color,dash,title,legend_x in [('war_florins',WOOL,'','Военные расходы',28),('interest_florins',WATER,'6 5','Процентная нагрузка',324)]:
    points=[(x(r['year']),y(r[key])) for r in rows]
    for (x1,y1),(x2,y2) in zip(points,points[1:]):
        g.append(line(x1,y1,x2,y2,color,3,dash))
    for xx,yy in points:
        if dash:
            g.append(f'<rect x="{xx-4}" y="{yy-4:.2f}" width="8" height="8" fill="{color}"/>')
        else:
            g.append(f'<circle cx="{xx}" cy="{yy:.2f}" r="4.7" fill="{color}"/>')
    g += [line(legend_x,394,legend_x+34,394,color,3,dash),label(legend_x+44,401,title,21)]
g += [label(28,435,'Реконструкция: Вантье Фритсхи, таблица A1, с. 82.',18,MUTE)]
save('H-19-fig5-holland.svg', g)

law = start('Закон 1694 года: состав годового фонда',
            'Из 140 тысяч фунтов годового фонда 100 тысяч отведены займу Банка: 96 тысяч процентов и 4 тысячи на управление. 40 тысяч — отдельные пожизненные аннуитеты.', 322)
law += [label(26,47,'Англия: назначение годового фонда',28,bold=True),
        label(27,84,'140 000 фунтов в год · закон 1694 года',22,MUTE)]
total_width=560
for i in range(7):
    color = WATER if i < 5 else '#af7740'
    law.append(f'<rect x="{34+i*80}" y="106" width="77" height="44" rx="4" fill="{color}"/>')
law += [label(34,184,'5/7 · 100 000',28,WATER,bold=True),
        label(434,184,'2/7 · 40 000',26,'#81502e',bold=True),
        label(34,219,'96 000 — проценты',22),
        label(34,249,'4 000 — управление',22),
        label(434,219,'Отдельные',21),label(434,247,'аннуитеты',21),
        label(33,292,'Правило назначения доходов, не выписка поступлений.',18,MUTE)]
save('H-19-fig3-allocation.svg', law)
