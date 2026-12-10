from csv import DictReader
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-10-icj-votes.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(DictReader(f))

def row(i,r):
    y=153+i*65
    a,b=int(r['in_favour']),int(r['against'])
    assert a+b==15
    x=374
    width=18
    colors=['#377262']*a+['#9b4e43']*b
    dots=''.join(f'<rect x="{x+width*j}" y="{y}" width="13" height="19" rx="2" fill="{c}"/>' for j,c in enumerate(colors))
    return f'<text x="33" y="{y+16}" fill="#243f35" font-size="16"><tspan font-weight="730">{escape(r["paragraph"])}</tspan>  {escape(r["label"])}</text>{dots}<text x="377" y="{y+40}" font-size="14" fill="#43594d">{a} за эту формулировку · {b} против</text>'

img=f'''<svg xmlns="http://www.w3.org/2000/svg" width="680" height="535" viewBox="0 0 680 535" role="img" aria-labelledby="heading description">
<title id="heading">Дело о проекте Габчиково — Надьмарош: голосования по отдельным выводам</title>
<desc id="description">По пяти выбранным выводам пункта 155 Суда: 14 против 1, 9 против 6, 10 против 5, 11 против 4 и 13 против 2.</desc>
<rect width="680" height="535" rx="16" fill="#fbf8ee"/>
<g font-family="system-ui,sans-serif">
<text x="30" y="46" font-size="25" font-weight="750" fill="#223b33">Одно дело, разные голосования</text>
<text x="30" y="79" font-size="17" fill="#485c52">Габчиково — Надьмарош, Международный суд, 1997 год</text>
<rect x="374" y="108" width="16" height="15" rx="2" fill="#377262"/><text x="398" y="121" font-size="15" fill="#344c42">за</text>
<rect x="456" y="108" width="16" height="15" rx="2" fill="#9b4e43"/><text x="480" y="121" font-size="15" fill="#344c42">против</text>
{''.join(row(i,r) for i,r in enumerate(rows))}
<text x="30" y="472" font-size="15" fill="#485c52">Выбраны пять формулировок пункта 155, а не все выводы.</text>
<text x="30" y="500" font-size="14" fill="#485c52">Голоса за отдельный вывод не образуют счёт в пользу государства.</text>
</g></svg>
'''
(root/'G-10-fig3-icj-votes.svg').write_text(img,encoding='utf-8')
