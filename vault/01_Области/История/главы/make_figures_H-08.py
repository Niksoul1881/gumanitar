from pathlib import Path
p=Path(__file__).resolve().parent
def coord(year):
    # Astronomical indexing avoids adding a fictitious calendar year zero.
    return year+1 if year<0 else year
def x(year):
    return 183 + (coord(year)-coord(-340))/(coord(230)-coord(-340))*625
out=[]
def tx(xx,y,label,size=14,weight=400,align="start",fill="#282723"):
    out.append(f'<text x="{xx:.2f}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{align}" fill="{fill}">{label}</text>')
def line(x1,y1,x2,y2,stroke="#aba08b",width=1):
    out.append(f'<path d="M{x1:.2f} {y1}L{x2:.2f} {y2}" stroke="{stroke}" stroke-width="{width}" fill="none"/>')
def band(y,a,b,fill):
    out.append(f'<rect x="{x(a):.2f}" y="{y}" width="{x(b)-x(a):.2f}" height="26" rx="3" fill="{fill}"/>')
tx(27,39,"Китай и Индия на общей шкале времени",25,700)
tx(27,67,"Одновременность не означает обмен или одинаковое устройство власти.",14,400,fill="#645b4e")
tx(27,161,"Северная Индия",15,700)
tx(27,226,"Китай",15,700)
for yr,label in [(-300,"300 до н. э."),(-200,"200 до н. э."),(-100,"100 до н. э."),(1,"1 н. э."),(100,"100 н. э."),(200,"200 н. э.")]:
    xx=x(yr)
    line(xx,110,xx,273,"#d4c8b7")
    tx(xx,98,label,13,400,"middle")
band(143,-321,-185,"#d1ab71")
tx(x(-246),161,"Маурьи",14,700,"middle")
tx(x(-252),187,"ок. 320–185 до н. э.",12,400,"middle")
band(208,-221,-206,"#775237")
band(208,-206,9,"#6eaa9b")
band(208,25,220,"#91b9ae")
tx(x(-106),226,"Западная Хань",14,700,"middle")
tx(x(124),226,"Восточная Хань",14,700,"middle")
tx(x(-106),253,"206 до н. э. – 9 н. э.",12,400,"middle")
tx(x(124),253,"25–220 н. э.",12,400,"middle")
line(x(-214),207,x(-214),198,"#775237")
tx(x(-214)+10,198,"Цинь · 221–206 до н. э.",13,700,"start")
tx(27,304,"Границы приблизительны. Перерыв между Западной и Восточной Хань показан как разрыв.",12,400,fill="#645b4e")
body="\n".join(out)
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 835 325" role="img" aria-labelledby="t d">\n<title id="t">Цинь, Хань и Маурьи на общей хронологической шкале</title><desc id="d">Маурьи около 320–185 годов до нашей эры. Цинь 221–206 до нашей эры. Западная Хань 206 до нашей эры – 9 нашей эры. Восточная Хань 25–220 нашей эры. Полосы Цинь и Маурьев частично перекрываются по времени.</desc>\n<rect width="835" height="325" rx="15" fill="#faf6ec"/>\n<g font-family="system-ui,sans-serif">\n{body}\n</g>\n</svg>\n'
(p/"H-08-fig2-dynasties.svg").write_text(svg,encoding="utf-8",newline="\n")
