"""Rebuild two figures for Japan's official 1 October 2024 population estimate."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
def read(name):
    with (HERE/name).open(newline="",encoding="utf-8") as file:
        return list(csv.DictReader(file))
age=read("D-18-japan.csv")
balance,=read("D-18-japan-balance.csv")

def fmt(num):
    return f"{abs(num):,}".replace(","," ")

def signed(num):
    return ("−" if num<0 else "+")+fmt(num)

def t(x,y,v,*,size=17,weight=500,anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="#243f45" font-weight="{weight}">{escape(str(v))}</text>'

def start(title,desc,height):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="810" height="{height}" viewBox="0 0 810 {height}" role="img" aria-labelledby="t d">',
        f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>',
        f'<rect width="810" height="{height}" rx="20" fill="#eef4f3"/><g font-family="system-ui, sans-serif">',
    ]

def out(name, s):
    (HERE/name).write_text("\n".join(s+["</g></svg>"])+"\n",encoding="utf-8")

population_end=int(balance["population_end_thousands"])
groups=[("0–14 лет",int(age[0]["population_thousands"])),("15–64 года",int(age[1]["population_thousands"])),("65 лет и старше",int(age[2]["population_thousands"]))]
assert sum(v for _,v in groups)==population_end-1
s=start("Возрастная структура Японии, 1 октября 2024","Численность от младшей группы к старшей: 13830, 73728 и 36243 тысячи.",403)
s.extend([t(30,43,"Япония: три возрастные группы",size=27,weight=750),
          t(30,75,"1 октября 2024 года, тысячи человек. Доли от общего итога.",size=17)])
for i,(label,v) in enumerate(groups):
    y=112+i*68
    w=560*v/80000
    part=f"{100*v/population_end:.1f}".replace(".",",")
    s.extend([t(30,y+22,label,weight=670),
              f'<rect x="177" y="{y}" width="{w:.2f}" height="28" rx="4" fill="{"#31786d" if i!=2 else "#526e91"}"/>',
              t(187+w,y+21,f"{fmt(v)} • {part} %",size=16,weight=720)])
s.extend([t(30,338,f"Опубликованный итог: {fmt(population_end)} тыс. Возрастные строки округлены.",size=16),
          t(30,372,"Источник: Статистическое бюро Японии, оценка на 1 октября 2024.",size=16)])
out("D-18.svg",s)
natural=int(balance["births_thousands"])-int(balance["deaths_thousands"])
social=int(balance["border_in_thousands"])-int(balance["border_out_thousands"])
total=population_end-int(balance["population_start_thousands"])
assert (natural,social,total)==(-890,340,-550) and natural+social==total
s=start("Компоненты годового изменения населения Японии","Естественный компонент −890, сальдо движения +340, итог −550 тысяч человек.",419)
s.extend([t(30,44,"Почему население Японии сократилось",size=27,weight=750),
          t(30,76,"Октябрь 2023 — сентябрь 2024, тысячи человек.",size=17),
          '<line x1="551" y1="110" x2="551" y2="305" stroke="#69837c" stroke-width="1.5"/>',
          t(551,105,"0",size=16,anchor="middle")])
for i,(label,v) in enumerate([("Естественное сальдо",natural),("Сальдо движения",social),("Изменение всего",total)]):
    y=132+i*58
    w=abs(v)*.28
    x=551-w if v<0 else 551
    fill="#a14e38" if v<0 else "#31786d"
    if i==2:
        fill="#526e91"
    s.extend([t(30,y+22,label,weight=670),
              f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="28" rx="4" fill="{fill}"/>',
              t(551+w+10 if v>0 else x-9,y+21,signed(v),size=17,weight=730,anchor="start" if v>0 else "end")])
s.extend([t(30,342,"Естественная убыль больше положительного сальдо движения.",size=17,weight=660),
          t(30,384,"Источник: Статистическое бюро Японии, таблица 2.",size=16)])
out("D-18-fig4-balance.svg",s)
