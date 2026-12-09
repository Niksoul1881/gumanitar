"""Assemble the two published, simplified CShapes Europe layers without redrawing borders."""
from pathlib import Path
import re,sys
assets=Path(sys.argv[1])
output=Path(sys.argv[2])
def panel(year,x):
    source=(assets/f'atlas-europe-{year}.svg').read_text(encoding='utf-8')
    match=re.fullmatch(r'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 744 468">(.*)</svg>\s*',source,re.S)
    assert match and '<path' in match[1]
    return (f'<text x="{x}" y="90" font-family="sans-serif" font-size="23" fill="#243f49">1 января {year} года</text>'
            f'<svg x="{x}" y="113" width="556" height="350" viewBox="0 0 744 468" overflow="hidden">{match[1]}</svg>')
out=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1190 575" role="img" aria-labelledby="title description">'
     '<title id="title">Европейские границы в двух исторических срезах</title>'
     '<desc id="description">Две карты на одинаковой площади. Границы показаны на первое января 1914 и 1993 годов по CShapes 2.0. Цвета условны и не обозначают союзы.</desc>'
     '<rect width="1190" height="575" fill="#f6f0e2"/>'
     '<text x="32" y="46" font-family="sans-serif" font-size="34" font-weight="bold" fill="#173d43">Европа в двух исторических срезах</text>'
     +panel(1914,32)+panel(1993,601)
     +'<text x="32" y="505" font-family="sans-serif" font-size="19" fill="#254952">Цвета не обозначают союзы и не сопоставляют государства между срезами.</text>'
     +'<text x="32" y="537" font-family="sans-serif" font-size="17" fill="#536a70">CShapes 2.0 · обобщённая карта западной части Евразии · CC BY-NC-SA 4.0</text>'
     +'</svg>\n')
output.write_text(out,encoding='utf-8')
