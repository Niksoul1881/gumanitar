"""Regenerate the two G-23 source- and service-analysis figures."""
from pathlib import Path
from html import escape
import csv

HERE = Path(__file__).parent

def svg(name, title, description, height, body):
    document = f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>
<style>text{{font-family:system-ui,'Segoe UI',sans-serif;fill:#182b37}} .title{{font-size:35px;font-weight:750}} .tag{{font-size:19px;letter-spacing:1.3px;font-weight:750;fill:#246b68}} .heading{{font-size:25px;font-weight:700}} .copy{{font-size:21px}} .axis{{font-size:18px;fill:#3d5866}}</style>
<rect width="720" height="{height}" rx="30" fill="#f3f5ef"/>
{body}
</svg>
"""
    (HERE / name).write_text(document, encoding="utf-8")

def label(x, y, value, css, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{css}">{escape(value)}</text>'

def box(y, color, num, heading, detail):
    return (f'<rect x="36" y="{y}" width="648" height="73" rx="18" fill="{color}"/>'
            + label(61,y+34,num,"tag") + label(114,y+29,heading,"heading")
            + label(114,y+56,detail,"copy"))

body = label(36,47,"МЕТОД · НЕ СМЕШИВАЙ ВОПРОСЫ","tag")+label(36,91,"От сбоя к проверяемому выводу","title")
body += box(121,"#e1ece9","01","Что произошло?","Какой канал, сервис или порядок изменился?")
body += box(206,"#e9eee2","02","Какие события связаны?","Что известно о причине и общей связи?")
body += box(291,"#f1e8db","03","Кто оценил ответственность?","Отдели публичную оценку от проверки.")
body += box(376,"#e6ebf0","04","Что было с людьми?","Измеряй доступность услуг отдельно.")
svg("G-23.svg","От сбоя к проверяемому выводу","Наблюдаемое событие, связь, атрибуция и последствия для людей требуют разных свидетельств.",480,body)

with (HERE / "G-23-nao-2017.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
values = [(r["category"],int(r["trusts"])) for r in rows]
assert len(values)==2 and sum(n for _,n in values)==80
x0,x1=50,650
def x(n): return x0+(x1-x0)*n/50
body = label(36,45,"АНГЛИЯ · NHS · МАЙ 2017","tag")+label(36,89,"Две категории нарушений","title")
body += label(x0,121,"Число организаций NHS trusts в срезе PDF-аудита","axis")
for k in (0,10,20,30,40,50):
    body += label(x(k),153,str(k),"axis","middle")+f'<path d="M{x(k):.1f} 163V354" stroke="#c6d3cd"/>'
for i,(category,n) in enumerate(values):
    top=194+90*i
    body += label(x0,top,category,"heading")+label(x1,top,str(n),"copy","end")
    body += f'<rect x="{x0}" y="{top+9}" width="{x(n)-x0:.1f}" height="31" rx="6" fill="{["#146a63","#995034"][i]}"/>'
body += label(50,390,"80 из 236 — суммарный минимум в этом срезе.","axis")
body += label(50,421,"Это не счётчик пациентов или всех устройств.","axis")
svg("G-23-fig3-nao-2017.svg","Две категории нарушений в аудите WannaCry","34 организации с блокировкой устройств и 46 с иными учтёнными нарушениями по одному срезу отчёта. Это организации, не пациенты.",456,body)
