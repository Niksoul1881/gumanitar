from csv import DictReader
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-08-alliance-decisions.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(DictReader(f))

def pair(i,track,title,color):
    subset=[r for r in rows if r['track']==track]
    assert len(subset)==2
    y=118+i*154
    output=f'<rect x="26" y="{y}" width="614" height="130" rx="8" fill="#ecefe7"/><text x="44" y="{y+29}" font-size="18" font-weight="700" fill="#253b33">{escape(title)}</text>'
    for j,r in enumerate(subset):
        yr=y+51+j*32
        d=date.fromisoformat(r['date']).strftime('%d.%m.%Y')
        output+=f'<circle cx="49" cy="{yr}" r="4" fill="{color}"/><text x="65" y="{yr+5}" font-size="16" font-weight="700" fill="{color}">{d}</text><text x="190" y="{yr+5}" font-size="17" fill="#313f38">{escape(r["stage"])}</text>'
    return output
img=f'''<svg xmlns="http://www.w3.org/2000/svg" width="666" height="465" viewBox="0 0 666 465" role="img" aria-labelledby="heading description">
<title id="heading">Два разных случая: завершение договора и применение статьи</title>
<desc id="description">25 февраля и 1 июля 1991 года — разные протоколы по Варшавскому договору. 12 сентября и 2 октября 2001 года — условное решение и подтверждение применения статьи 5 НАТО.</desc>
<rect width="666" height="465" rx="16" fill="#fbf8ee"/>
<g font-family="system-ui,sans-serif">
<text x="26" y="46" font-size="26" font-weight="750" fill="#223b33">Одной даты не хватает</text>
<text x="26" y="79" font-size="17" fill="#485c52">Две независимые исторические последовательности</text>
{pair(0,'ОВД','Завершение Варшавского договора','#7b4038')}
{pair(1,'НАТО','Решения по статье 5 после 11 сентября','#2f596b')}
<text x="26" y="435" font-size="14" fill="#485c52">Источники: МИД Польши, цифровая библиотека ООН и документы НАТО.</text>
</g></svg>
'''
(root/'G-08-fig3-alliance-decisions.svg').write_text(img,encoding='utf-8')
