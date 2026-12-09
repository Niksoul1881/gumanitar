"""Plot three kinds of dated evidence on one proportional timeline."""
from html import escape
from pathlib import Path

lanes=[
    ("Документ", "#726036", [(643, 643, "643 · квитанция", "above-start")]),
    ("Политическая история", "#356a63", [(661,661,"661 · Омейяды","above-start"),
       (750,750,"750 · смена династии","above-end"),(762,762,"762 · основание Багдада","below-end")]),
    ("Чеканка", "#985942", [(697,698,"697–698 · омейядский динар","above-start"),
       (780,780,"780 · динар аль-Махди","below-end")])
]
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="810" height="438" viewBox="0 0 810 438" role="img" aria-labelledby="title description">',
'<title id="title">Три линии по одному календарю</title>',
'<desc id="description">Документ 643 года, политические даты 661, 750 и 762, два выпуска монет 697–698 и 780. Пустое место между точками не означает отсутствие практики.</desc>',
'<rect width="810" height="438" rx="18" fill="#faf7ef"/>','<g font-family="system-ui,Arial,sans-serif">']
def txt(x,y,s,size=18,weight=400,anchor="start",fill="#202720"):
    parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(str(s))}</text>')
def pos(year):
    return int(57+(year-640)*4.85)
txt(32,44,"Три линии по одному календарю",30,720)
txt(32,70,"Документ, политические события и отдельные выпуски монет",18,fill="#55584d")
for yr in range(640,781,20):
    x=pos(yr)
    parts.append(f'<line x1="{x}" y1="110" x2="{x}" y2="365" stroke="#ded5c0"/>')
    txt(x,104,yr,15,anchor="middle")
for i,(lane,color,events) in enumerate(lanes):
    y=163+92*i
    txt(32,y-34,lane,20,700,fill=color)
    parts.append(f'<path d="M{pos(640)} {y}H{pos(785)}" stroke="#bdbaa9" stroke-width="1"/>')
    for start,end,caption,variant in events:
        a,b=pos(start),pos(end)
        if a!=b:
            parts.append(f'<path d="M{a} {y}H{b}" stroke="{color}" stroke-width="10" stroke-linecap="round"/>')
        else:
            parts.append(f'<circle cx="{a}" cy="{y}" r="5.5" fill="{color}"/>')
        above,anchor=variant.split("-")
        shift=9 if anchor=="start" else 0
        txt(a+shift,y-12 if above=="above" else y+28,caption,17,600,anchor,color)
txt(32,410,"Промежуток между точками не означает отсутствия практики.",17,fill="#55584d")
parts.append("</g></svg>")
Path(__file__).with_name("H-11-fig3-clocks.svg").write_text("\n".join(parts)+"\n",encoding="utf-8")
