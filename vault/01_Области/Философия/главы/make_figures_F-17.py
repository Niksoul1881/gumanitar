"""Transport Scotland: first-year official uptake by age, April 2023."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("F-17-fig6-scotland-buses.svg")
rows=[("5–15 лет",53,"","#234d6a"),("16–21 год",70,"","#234d6a"),("Все 5–21 лет",59,"Обе группы вместе","#657889")]
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-scotland-bus-2023","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,3.8))
f.subplots_adjust(left=.07,right=.95,bottom=.22,top=.75)
f.text(.038,.939,"Бесплатный автобус: кто подключился",fontsize=15,fontweight="bold",color="#203243")
f.text(.038,.88,"Шотландия, к концу апреля 2023 года",fontsize=9.6,color="#3c5265")
for y,(title,n,unit,ink) in zip((2,1,0),rows):
 ax.text(0,y+.34,title,va="bottom",fontsize=11,fontweight="bold",color="#203243")
 ax.barh(y,n,height=.23,color=ink)
 ax.text(n-1.6,y,f"{n} %",ha="right",va="center",fontsize=10,color="white",fontweight="bold")
 ax.text(0,y-.20,unit,va="top",fontsize=9,color="#3c5265")
ax.set_ylim(-.48,2.58);ax.set_xlim(0,100)
ax.set_xticks(range(0,101,20));ax.set_yticks([])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.20)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Доля подключившихся в подходящей группе, %",labelpad=7,color="#203243",fontsize=9)
f.text(.038,.055,"Источник: Transport Scotland, оценка первого года программы.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Бесплатный автобус: кто подключился"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)
