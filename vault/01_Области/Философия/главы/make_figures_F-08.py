"""Eye indicators compared with button reports in Frässle et al. (2014), p. 1742."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else here/"F-08-fig5-rivalry.svg"
# Published percentages after participant-specific alignment; no recalculation from raw data.
rows=[("Движение глаза",82,88,"#176486"),("Размер зрачка",59,83,"#9a4f18")]
chance=50
assert all(chance<a<=100 and chance<b<=100 for _,a,b,_ in rows)
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-frassle-2014-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,4.7))
f.subplots_adjust(left=.085,right=.91,bottom=.22,top=.75)
f.text(.038,.939,"Глаз и кнопочный ответ",fontsize=16,fontweight="bold",color="#203243")
f.text(.038,.895,"Совпадение после выравнивания по времени",fontsize=9.6,color="#3c5265")
for y,key,index in [(2.6,"Конкуренция",1),(.98,"Контрольный повтор",2)]:
 ax.text(0,y+.34,key,va="bottom",fontsize=10,color="#203243",fontweight="bold")
 for i,row in enumerate(rows):
  yc=y-i*.43; val=row[index]
  ax.barh(yc,val,height=.26,color=row[3],label=row[0] if index==1 else None)
  ax.text(val+1.5,yc,f"{val}%",va="center",fontsize=9.5,color="#203243")
ax.axvline(chance,color="#535b63",linestyle="--",linewidth=1,zorder=4)
ax.text(chance,.039,"Случайный уровень",ha="center",va="top",color="#435366",fontsize=8)
ax.set_ylim(-.23,3.35);ax.set_xlim(0,100)
ax.set_xticks(range(0,101,20));ax.set_yticks([])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.22)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Доля времени совпадения, %",labelpad=7,color="#203243")
f.legend(loc="upper left",bbox_to_anchor=(.026,.86),ncol=2,frameon=False,fontsize=9)
f.text(.038,.087,"Это совпадение показателей, не доля времени с переживанием.",fontsize=8,color="#3c5265")
f.text(.038,.053,"Источник: Frässle et al., J. Neurosci., 2014, с. 1742.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Глаз и кнопочный ответ"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)