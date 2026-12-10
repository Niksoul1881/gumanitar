"""Show published comparison windows, not reconstructed deaths or land use.
Methods: https://www.nature.com/articles/s41559-021-01652-4.pdf#page=7
"""
from html import escape
from pathlib import Path
out=Path(__file__).with_name("H-15-fig4-pollen-windows.svg")
lo,hi=1250,1451
pairs=[(1250,1350,1351,1450),(1301,1350,1351,1400),(1325,1350,1351,1375)]
p=['<svg xmlns="http://www.w3.org/2000/svg" width="830" height="370" viewBox="0 0 830 370" role="img" aria-labelledby="title description">',
'<title id="title">Три окна сравнения пыльцевых данных</title>',
'<desc id="description">1250–1350 с 1351–1450, 1301–1350 с 1351–1400, 1325–1350 с 1351–1375. Ширина полос показывает длительность окна, не величину изменения.</desc>',
'<rect width="830" height="370" rx="18" fill="#faf7ef"/><g font-family="system-ui,Arial,sans-serif">']
def txt(x,y,s,size=18,weight=400,anchor="start",fill="#26322a"):
    p.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" font-size="{size}" fill="{fill}">{escape(str(s))}</text>')
def pos(date):
    return round(54+(date-lo)*3.58,2)
txt(35,47,"Три окна сравнения пыльцевых данных",30,720)
txt(35,76,"Периоды в методике исследования Издебского и соавторов",18,fill="#57594d")
for tick in range(1250,1451,25):
    x=pos(tick)
    p.append(f'<line x1="{x}" y1="110" x2="{x}" y2="281" stroke="#ded5c0"/>')
    txt(x,104,tick,15,anchor="middle")
for i,(a,b,c,d) in enumerate(pairs):
    y=128+i*53
    for start,end,color in ((a,b,"#42786d"),(c,d,"#996247")):
        x=pos(start)
        x2=pos(end+1)
        p.append(f'<rect x="{x}" y="{y}" width="{x2-x:.2f}" height="31" rx="3" fill="{color}" stroke="#faf7ef"/>')
        txt((x+x2)/2,y+22,f"{start}–{end}",15,700,"middle","#ffffff")
txt(35,322,"Длина полосы показывает период сравнения, а не величину изменения.",17,fill="#57594d")
txt(35,346,"Граница аналитического окна не является датой гибели людей.",17,fill="#57594d")
p.append("</g></svg>")
out.write_text("\n".join(p)+"\n",encoding="utf-8")
