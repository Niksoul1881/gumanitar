"""Plot TfL Sixth Annual Impacts Monitoring Report, Table 4.1 (original zone)."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else here/"F-11-fig4-london.svg"
data=[(2003,1.6),(2004,1.6),(2005,1.8),(2006,2.1),(2007,2.3)]
observed_2002=2.5
baseline=2.3
assert round(100*(baseline-data[0][1])/baseline,1)==30.4
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-tfl-2008-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,4.52))
f.subplots_adjust(left=.15,right=.91,bottom=.22,top=.75)
f.text(.038,.94,"Задержки в центре Лондона",fontsize=16,fontweight="bold",color="#203243")
f.text(.038,.89,"Исходная зона платного въезда, часы действия сбора",fontsize=9.6,color="#3c5265")
year,delay=zip(*data)
ax.plot(year,delay,color="#176486",marker="o",linewidth=2,markersize=5,label="После введения платы")
ax.axhline(baseline,color="#876546",linewidth=1.2,linestyle="--",label="База TfL за 2002 г.")
ax.scatter([2002],[observed_2002],s=42,facecolors="#fffdfa",edgecolors="#9a4f18",zorder=4,label="Наблюдение 2002 г.")
ax.text(2002,2.62,"2,5",ha="center",color="#74441c",fontsize=9.5)
for x,y in data:
 ax.text(x,y-.15,f"{y:.1f}".replace(".",","),ha="center",va="top",color="#203243",fontsize=9.6)
ax.set_xticks(range(2002,2008));ax.set_xlim(2001.6,2007.43)
ax.set_ylim(0,2.9)
ax.set_yticks([0,.5,1,1.5,2,2.5],["0","0,5","1","1,5","2","2,5"])
ax.set_ylabel("Лишние минуты на километр",labelpad=9,color="#203243",fontsize=10)
ax.set_axisbelow(True);ax.grid(axis="y",alpha=.22)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
f.legend(loc="upper left",bbox_to_anchor=(.027,.852),ncol=2,frameon=False,fontsize=8.5)
f.text(.038,.086,"Пунктир — выбранная база 2,3, а не наблюдавшиеся 2,5.",fontsize=8,color="#3c5265")
f.text(.038,.052,"Источник: TfL, Sixth Annual Impacts Monitoring Report, 2008, табл. 4.1.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Задержки в центре Лондона"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)