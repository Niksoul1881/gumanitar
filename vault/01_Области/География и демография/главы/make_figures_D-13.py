"""Build the annual NASA GISTEMP chart and a teaching model of flood probabilities."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent

def text(x,y,value,*,size=18,align="start",weight=500,color="#283e43"):
    return f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(value))}</text>'

def svg(title, description):
    return [
        '<svg xmlns="http://www.w3.org/2000/svg" width="780" height="437" viewBox="0 0 780 437" role="img" aria-labelledby="t d">',
        f'<title id="t">{escape(title)}</title><desc id="d">{escape(description)}</desc>',
        '<rect width="780" height="437" rx="18" fill="#f3f5ef"/><g font-family="system-ui, sans-serif">',
    ]

def write(filename,s):
    (HERE/filename).write_text("\n".join(s+["</g></svg>"])+"\n",encoding="utf-8")

def plot(x0,x1,y0,y1, x_label, graduations, x_coord, y_coord):
    out=[]
    for a,label in graduations:
        y=y_coord(a)
        out += [f'<path d="M{x0} {y:.2f}H{x1}" stroke="#b3c4ba" stroke-width="1"/>',text(x0-9,y+5,label,align="end",size=15)]
    for a,b in x_label:
        x=x_coord(a)
        out+=[f'<path d="M{x:.2f} {y1}v5" stroke="#718a7e"/>',text(x,y1+26,b,align="middle",size=16)]
    return out+[f'<path d="M{x0} {y0}V{y1}H{x1}" fill="none" stroke="#718a7e" stroke-width="1.5"/>']

def line(points):
    values=" ".join(f"{x:.2f},{y:.2f}" for x,y in points)
    return f'<polyline points="{values}" fill="none" stroke="#146b6a" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'

with (HERE/"D-13-gistemp.csv").open(newline="", encoding="utf-8") as file:
    annual = [(int(r["year"]),float(r["jan_dec_anomaly_c"])) for r in csv.DictReader(file)]
assert [y for y,_ in annual] == list(range(2004,2026))
assert dict(annual)[2024]==1.28 and dict(annual)[2025]==1.19
left,right,top,bottom=70,708,113,343
x=lambda y:left+(right-left)*(y-2004)/21
y=lambda v:bottom-(bottom-top)*v/1.5
s=svg("Глобальная температурная аномалия NASA, 2004–2025","График годовой аномалии с базой 1951–1980. В 2024 году 1,28, в 2025 году 1,19 градуса.")
s.extend([text(32,44,"Глобальная температура: годовые аномалии",size=26,weight=760),
          text(32,74,"°C относительно среднего 1951–1980 годов",size=16)])
s.extend(plot(left,right,top,bottom,[(a,str(a)) for a in (2004,2009,2014,2019,2025)],[(a,str(a).replace(".",",")) for a in (0,0.3,0.6,0.9,1.2,1.5)],x,y))
s.append(line([(x(a),y(b)) for a,b in annual]))
for a,v in annual:
    s.append(f'<circle cx="{x(a):.2f}" cy="{y(v):.2f}" r="{4 if a>=2024 else 3}" fill="{"#a24634" if a>=2024 else "#146b6a"}"/>')
s.extend([text(x(2024)-6,y(1.28)-11,"1,28",align="end",weight=750,color="#853d31"),
          text(x(2025)+8,y(1.19)-6,"1,19",weight=750,color="#853d31"),
          text(32,411,"Источник: NASA GISS, GISTEMP v4, J–D. 2004–2025.",size=16)])
write("D-13.svg",s)
x=lambda n:left+(right-left)*n/50
y=lambda p:bottom-(bottom-top)*p/.5
prob = lambda n:1-.99**n
s=svg("Вероятность хотя бы одного превышения за несколько лет","Учебная кривая при неизменной ежегодной вероятности 1% и независимых годах. За 30 лет около 26%.")
s.extend([text(32,44,"Хотя бы одно превышение за выбранный срок",size=25,weight=760),
          text(32,74,"Учебная модель: 1 % за год, неизменные и независимые годы",size=16)])
s.extend(plot(left,right,top,bottom,[(a,str(a)) for a in (0,10,20,30,40,50)],[(a,f"{a:.0%}") for a in (0,.1,.2,.3,.4,.5)],x,y))
s.append(line([(x(n),y(prob(n))) for n in range(51)]))
s.extend([f'<path d="M{x(30):.2f} {bottom}V{y(prob(30)):.2f}" stroke="#a24634" stroke-width="2" stroke-dasharray="4 4"/>',
          f'<circle cx="{x(30):.2f}" cy="{y(prob(30)):.2f}" r="5" fill="#a24634"/>',
          text(x(30)-10,y(prob(30))-13,"30 лет: ≈ 26 %",align="end",weight=750,color="#853d31"),
          text(32,411,"Горизонт в годах. Не прогноз для конкретной реки или участка.",size=16)])
write("D-13-fig4-probability.svg",s)
