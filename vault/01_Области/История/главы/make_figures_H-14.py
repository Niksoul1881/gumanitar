"""Draw the two reported groups of recovered Belitung objects.

Smithsonian Shipwrecked introduction, § Changsha Wares, PDF p. 21:
https://asia.si.edu/wp-content/uploads/2023/06/shipwrecked-01-intro.pdf#page=21
Reported counts are rounded and this graph is not a manifest.
"""
from pathlib import Path
from html import escape
rows=(("Чаши Чанша",55000,"#387468"),("Другие предметы",2500,"#a0623d"))
maximum=60000
p=['<svg xmlns="http://www.w3.org/2000/svg" width="830" height="330" viewBox="0 0 830 330" role="img" aria-labelledby="title description">',
'<title id="title">Белитунг. Две группы поднятых предметов</title>',
'<desc id="description">По двум группам, приведённым в каталоге, поднято 55 тысяч чаш Чанша и около 2,5 тысячи других предметов. Размеры полос показывают число предметов, не вес и не стоимость.</desc>',
'<rect width="830" height="330" rx="18" fill="#faf7ef"/><g font-family="system-ui,Arial,sans-serif">']
def txt(x,y,s,size=18,weight=400,anchor="start",fill="#28352e"):
    p.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" font-size="{size}" fill="{fill}">{escape(str(s))}</text>')
origin=210
length=560
txt(35,47,"Белитунг. Две группы поднятых предметов",29,720)
txt(35,76,"Число предметов, приведённое в каталоге Smithsonian",18,fill="#57594d")
for tick in range(0,60001,10000):
    x=origin+length*tick/maximum
    p.append(f'<line x1="{x}" y1="102" x2="{x}" y2="242" stroke="#ded5c0"/>')
    txt(x,268,f"{tick//1000} тыс." if tick else "0",16,anchor="middle")
for i,(label,n,color) in enumerate(rows):
    y=117+i*64
    txt(origin-14,y+28,label,20,600,"end")
    wide=length*n/maximum
    p.append(f'<rect x="{origin}" y="{y}" width="{wide}" height="40" rx="4" fill="{color}"/>')
    txt(origin+wide+11,y+28,f"{n:,}".replace(","," "),19,700)
txt(35,306,"Восстановленные группы, не полный манифест и не денежная стоимость.",17,fill="#57594d")
p.append("</g></svg>")
Path(__file__).with_name("H-14-fig3-belitungsurvey.svg").write_text("\n".join(p)+"\n",encoding="utf-8")
