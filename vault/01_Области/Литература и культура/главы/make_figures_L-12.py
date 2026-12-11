"""Generate historical and narrative diagrams for L-12."""
import csv
from html import escape
from pathlib import Path
root=Path(__file__).resolve().parent
dark="#17233a"
blue="#245abb"
rust="#a34f20"
muted="#44546d"
def t(x,y,label,size=20,color=dark):
    return f'<text x="{x}" y="{y}" font-family="system-ui,sans-serif" fill="{color}" font-size="{size}">{escape(label)}</text>'
def r(x,y,w,h,fill,rx=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'
def write(name,title,h,s):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{h}" viewBox="0 0 760 {h}" role="img" aria-labelledby="visual-title"><title id="visual-title">{escape(title)}</title>{r(0,0,760,h,"#f8fafc",16)}{s}</svg>\n'
    (root/name).write_bytes(svg.encode())
with (root/"L-12-publications.csv").open(newline="",encoding="utf-8-sig") as file:
    rows=list(csv.DictReader(file))
assert [int(a["year"]) for a in rows]==[1862,1866,1895]
s=t(32,43,"Два романа и одна повесть",29)
for i,row in enumerate(rows):
    y=67+i*78
    s+=r(32,y,695,64,"#e8effb" if i<2 else "#f7ece4")
    s+=t(49,y+39,row["year"],22,blue if i<2 else rust)
    s+=t(157,y+39,row["work"],21)
    s+=t(617,y+39,row["form"],17,muted)
s+=t(32,319,"Годы первых публикаций, а не даты событий в произведениях.",16,muted)
write("L-12.svg","1862 Отцы и дети, 1866 Преступление и наказание, 1895 Три года",345,s)
s=t(32,43,"Решение становится открытым действием",27)
for i,(label,val) in enumerate((
 ("Приход в контору","Признание ещё не произнесено."),
 ("Выход во двор","Раскольников встречает Соню."),
 ("Возвращение","Он меняет направление и вновь подходит к столу."),
 ("Слова при свидетелях","То, что известно читателю, получает новый адрес."),
)):
    y=72+i*64
    s+=r(32,y,696,52,"#f7ece4" if i==3 else "#e8effb")
    s+=t(49,y+32,label,18,rust if i==3 else blue)
    s+=t(295,y+32,val,16)
write("L-12-fig3-return.svg","Возвращение и признание Раскольникова как изменение адресата",340,s)
