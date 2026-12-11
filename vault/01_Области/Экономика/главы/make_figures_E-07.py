from pathlib import Path
from html import escape
import csv

root = Path(__file__).resolve().parent
def label(x, y, msg, size=22, fill="#ecf1f8", anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{fill}">{escape(msg)}</text>'

def rect(x,y,w,h,fill,rx=9):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'

def line(x,y,end_x,end_y,col="#687d98"):
    return f'<path d="M {x} {y} L {end_x} {end_y}" fill="none" stroke="{col}" stroke-width="2"/>'

def svg(filename, height, title, description, body):
    frame=rect(0,0,840,height,"#162233",18)
    image=f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img" aria-labelledby="tit desc"><title id="tit">{escape(title)}</title><desc id="desc">{escape(description)}</desc>{frame}<g font-family="system-ui, sans-serif">{body}</g></svg>'
    root.joinpath(filename).write_bytes((image+"\n").encode())


s=label(38,51,"Деньги и расчёты на разных счетах",31)
s+=label(39,87,"Депозит и резерв — встречные записи у разных участников.",20,"#c0cce1")
panels=[("Клиент","Депозит — актив","#f0c48b"),("Коммерческий банк","Депозит — обязательство","#a9d8e5"),("Центральный банк","Резерв — его обязательство","#c2b9eb")]
for i,(title,sub,col) in enumerate(panels):
    x=39+i*259
    s+=rect(x,120,244,103,"#29405a")+label(x+13,162,title,19,col)+label(x+13,197,sub,16)
s+=label(39,261,"У коммерческого банка резерв на счёте центрального — актив.",19,"#c0cce1")
svg("E-07.svg",292,"Депозиты клиентов и резервы банков","Клиентский депозит и резерв банка находятся на разных балансах.",s)

s=label(39,50,"Как меняются депозиты и резервы",31)
s+=label(40,88,"Два учебных банка. Изменения по операциям, условные единицы.",20,"#c0cce1")
rows=(("Выдача 10 000","Кредит А +10 000","Депозит А +10 000","Резервы без изменений"),
      ("Перевод 8 000","Депозит А −8 000","Депозит Б +8 000","Резервы А −8 000, Б +8 000"),
      ("Погашение 2 000","Кредит А −2 000","Депозит А −2 000","Резервы без изменений"))
for i,(head,a,b,c) in enumerate(rows):
    y=132+108*i
    s+=rect(40,y,760,91,"#29405a")+label(59,y+30,head,21,("#f0c48b","#a9d8e5","#c2b9eb")[i])
    s+=label(59,y+61,a,17)+label(289,y+61,b,17)+label(511,y+61,c,17)
s+=label(40,476,"Итог по депозитам А и Б: +8 000 относительно старта.",20,"#c0cce1")
svg("E-07-fig3-bank-balances.svg",506,"От кредита через перевод к погашению","Показаны приращения по банковским балансам, общий прирост депозитов 8000.",s)

with root.joinpath("E-07-h6-may-2020-vintages.csv").open(newline="",encoding="utf-8") as f:
    rows=[(r["publication_date"],r["observation_month"],float(r["m1_billions_seasonally_adjusted"]),float(r["m2_billions_seasonally_adjusted"])) for r in csv.DictReader(f)]
assert rows==[("2021-02-04","2020-05",5035.3,17868.6),("2021-02-23","2020-05",16268.1,17883.2)]
assert round(rows[1][3]-rows[0][3],1)==14.6
s=label(39,51,"Один май 2020 года, два выпуска ФРС",31)
s+=label(40,87,"США. Сезонная корректировка. Трлн долларов.",20,"#c0cce1")
x0,step=246,25.9
for n in (0,5,10,15,20):
    x=x0+n*step
    s+=line(x,128,x,347,"#8198b6" if n==0 else "#42536c")+label(x,376,str(n),17,"#c0cce1","middle")
for i in (0,1):
    for j in (0,1):
        y=142+i*110+j*47
        value=rows[j][i+2]/1000
        fill=("#f0c48b","#a9d8e5")[j]
        s+=label(130,y+23,("4 фев.","23 фев.")[j],18,"#c0cce1")
        s+=rect(x0,y,step*value,30,fill,5)+label(x0+step*value-14,y+22,f"{value:.2f}".replace(".",","),19,"#162233","end")
    s+=label(40,178+i*110,("М1","М2")[i],23)
s+=label(40,422,"Обе даты — даты публикации в феврале 2021 года.",19,"#c0cce1")
s+=label(40,453,"Источник: архивные таблицы H.6 ФРС от 4 и 23 февраля 2021 года.",17,"#9eb1ca")
svg("E-07-fig5-fed-money-vintage.svg",484,"M1 и M2 за один май 2020 года в двух редакциях","M1 5,04 и 16,27 триллиона, M2 17,87 и 17,88; все наблюдения относятся к одному маю.",s)
