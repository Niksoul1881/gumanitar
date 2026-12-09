"""Two distinct quantities measured in the Mapping Karakorum survey.
Source: https://doi.org/10.15184/aqy.2021.153 (excluding the authors' maps).
"""
from pathlib import Path
from html import escape
out=Path(__file__).with_name("H-13-fig3-karakorum-data.svg")
area=1.33
fraction=.60
n=259
clusters=222
p=['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="420" viewBox="0 0 800 420" role="img" aria-labelledby="title description">',
'<title id="title">Две меры Каракорума</title>',
'<desc id="description">Из 1,33 квадратного километра внутри стен около 60 процентов определены как застроенные. Из 259 документированных объектов разных периодов 222 классифицированы как скопления артефактов. Эти доли имеют разные основания.</desc>',
'<rect width="800" height="420" rx="18" fill="#faf7ef"/><g font-family="system-ui,Arial,sans-serif">']
def label(x,y,s,size=18,bold=400,fill="#28352e"):
    p.append(f'<text x="{x}" y="{y}" font-weight="{bold}" font-size="{size}" fill="{fill}">{escape(str(s))}</text>')
def bar(y,f,color):
    left=35
    width=730
    p.append(f'<rect x="{left}" y="{y}" width="{width}" height="36" rx="5" fill="#e1d8c3"/>')
    p.append(f'<rect x="{left}" y="{y}" width="{width*f:.2f}" height="36" rx="5" fill="{color}"/>')
label(35,47,"Две меры Каракорума",33,720)
label(35,77,"Археологическое картирование. Площадь и находки — разные показатели.",18,fill="#57594d")
label(35,128,"1,33 км² внутри стен",25,700)
bar(145,fraction,"#366e62")
label(35,210,"≈ 60% определены как застроенные · примерно 0,80 км²",19,600)
label(35,273,"259 задокументированных объектов разных периодов",25,700)
bar(290,clusters/n,"#976444")
label(35,356,"222 из 259 — скопления находок, не число построек",19,600)
label(35,393,"Не население города, не границы одного года.",17,fill="#57594d")
p.append("</g></svg>")
out.write_text("\n".join(p)+"\n",encoding="utf-8")
