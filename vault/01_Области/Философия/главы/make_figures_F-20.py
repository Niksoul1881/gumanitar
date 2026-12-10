"""Dyson, Eddington, Davidson (1920), pp. 292 and 331: original probable errors."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("F-20-fig6-eclipse.svg")
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-eclipse-1919","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,4.0))
f.subplots_adjust(left=.30,right=.95,bottom=.310,top=.756)
f.text(.038,.935,"Затмение 1919 года: три оценки",fontsize=15,fontweight="bold",color="#203243")
f.text(.038,.881,"Отклонение звёздного света у видимого края Солнца",fontsize=9.4,color="#3c5265")
ax.axvline(.87,color="#806861",linestyle="--",linewidth=1.5)
ax.axvline(1.75,color="#9b592d",linestyle="--",linewidth=1.5)
ax.errorbar([1.98,1.61],[0,1],xerr=[.12,.30],fmt="o",capsize=5,color="#214d68",elinewidth=1.6)
ax.plot([.93],[2],marker="D",mfc="#fffdfa",mec="#74401b",mew=1.7)
ax.set_yticks([0,1,2],["Собрал, 4 дюйма","Принсипи","Собрал, астрограф"])
ax.set_xlim(0,2.4);ax.set_ylim(-.45,2.45);ax.invert_yaxis()
ax.set_xticks([0,.5,1,1.5,2],["0","0,5","1","1,5","2"])
for x,y,t in [(1.98,0,"1,98"),(1.61,1,"1,61"),(.93,2,"0,93")]:
 ax.text(x,y+.30,t,ha="center",va="top",fontsize=9,color="#203243")
ax.tick_params(length=0,pad=7,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Угловые секунды",labelpad=6,color="#203243",fontsize=9)
f.text(.038,.145,"Штрихи: классический расчёт 0,87 и теория Эйнштейна 1,75.",fontsize=8,color="#3c5265")
f.text(.038,.104,"Отрезки: вероятные ошибки, не 95%-е интервалы. Ромб: малый вес.",fontsize=8,color="#3c5265")
f.text(.038,.063,"Источник: Dyson, Eddington, Davidson (1920), с. 292 и 331.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Затмение 1919 года: три оценки"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)
