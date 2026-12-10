from csv import DictReader
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-13-gsdb-releases.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(DictReader(f))
a,inc,dec,b=[int(r['total']) for r in rows]
assert a+inc+dec==b

def fmt(n):
    return f'{n:,}'.replace(',',' ').replace('-','−')

bottom=312
scale=.105
x=[72,218,364,510]
def rect(i,low,high,color):
    return f'<rect x="{x[i]}" y="{bottom-high*scale:.1f}" width="88" height="{(high-low)*scale:.1f}" rx="3" fill="{color}"/>'

img=f'''<svg xmlns="http://www.w3.org/2000/svg" width="674" height="486" viewBox="0 0 674 486" role="img" aria-labelledby="heading description">
<title id="heading">Изменение числа эпизодов между выпусками GSDB</title>
<desc id="description">К 1547 эпизодам четвёртого выпуска прибавили 283, а 36 прежних исключили или объединили. В пятом выпуске 1794 эпизода.</desc>
<rect width="674" height="486" rx="16" fill="#fbf8ee"/>
<g font-family="system-ui,sans-serif">
<text x="29" y="46" font-size="25" font-weight="750" fill="#223b33">Почему вырос объём базы GSDB</text>
<text x="29" y="79" font-size="17" fill="#485c52">Число записанных эпизодов, переход от R4 к R5</text>
<path d="M56 {bottom}H622" stroke="#99a79e"/>
<path d="M160 {bottom-a*scale:.1f}H218 M306 {bottom-(a+inc)*scale:.1f}H364 M452 {bottom-b*scale:.1f}H510" stroke="#778981" stroke-dasharray="4 4"/>
{rect(0,0,a,'#3e6f80')}{rect(1,a,a+inc,'#39745e')}{rect(2,b,a+inc,'#a14940')}{rect(3,0,b,'#3e6f80')}
<g font-size="19" font-weight="730" text-anchor="middle" fill="#243f35">
<text x="116" y="{bottom-a*scale-13:.1f}">{fmt(a)}</text>
<text x="262" y="{bottom-(a+inc)*scale-13:.1f}">+{fmt(inc)}</text>
<text x="408" y="{bottom-(a+inc)*scale-13:.1f}">{fmt(dec)}</text>
<text x="554" y="{bottom-b*scale-13:.1f}">{fmt(b)}</text>
</g>
<g font-size="15" text-anchor="middle" fill="#43594d">
<text x="116" y="340">Выпуск 4</text>
<text x="262" y="340">Добавлено</text>
<text x="408" y="340">Исключено</text><text x="408" y="362">или объединено</text>
<text x="554" y="340">Выпуск 5</text>
</g>
<rect x="28" y="391" width="618" height="48" rx="7" fill="#e8eee8"/>
<text x="44" y="422" font-size="16" fill="#3c5447">Прирост записей не равен числу новых мер за календарный год.</text>
<text x="29" y="465" font-size="14" fill="#485c52">Источник: история выпусков Global Sanctions Data Base.</text>
</g></svg>
'''
(root/'G-13-fig3-gsdb-releases.svg').write_text(img,encoding='utf-8')
