"""Plot reported individual regression outcomes for two conditions in Maoz et al. 2019."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else here/"F-07-fig7-maoz.svg"
# Published counts, eLife 8:e39787, EEG results: Readiness Potential (RP).
n=18
rows=[("Произвольный выбор",14,"#176486"),("Обдуманный выбор",5,"#9a4f18")]
assert all(0<=count<=n for _,count,_ in rows)
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-maoz-2019-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,3.8))
f.subplots_adjust(left=.075,right=.915,bottom=.28,top=.75)
f.text(.038,.935,"Перед нажатием: два задания",fontsize=16,fontweight="bold",color="#203243")
f.text(.038,.88,"Участники со значимым снижением сигнала ЭЭГ",fontsize=9.6,color="#3c5265")
for y,(label,count,color) in zip((1,0),rows):
 ax.barh(y,n,height=.28,color="#e7edf0")
 ax.barh(y,count,height=.28,color=color)
 ax.text(0,y+.24,label,va="bottom",fontsize=10,color="#203243")
 ax.text(count+.32,y,f"{count} из {n}",va="center",fontsize=9.6,color="#203243")
ax.set_ylim(-.35,1.58);ax.set_xlim(0,18)
ax.set_xticks(range(0,19,3));ax.set_yticks([])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.25)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Число участников из 18",labelpad=6,color="#203243")
f.text(.038,.108,"Те же участники в обоих заданиях; наклон в последнюю секунду.",fontsize=8,color="#3c5265")
f.text(.038,.063,"Источник: Maoz et al., eLife, 2019, раздел EEG results.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Перед нажатием: два задания"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)