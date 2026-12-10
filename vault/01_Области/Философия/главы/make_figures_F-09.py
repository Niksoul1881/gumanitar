"""Plot the counts in O'Kane, Kensinger & Corkin (2004), task 1, pp. 418–419."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else here/"F-09-fig4-hm.svg"
n=35
rows=[("Только имя",18,12,"#176486"),("Имя и содержательная подсказка",33,23,"#9a4f18")]
assert all(0<=a<=n and 0<=b<=n for _,a,b,_ in rows)
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-okane-2004-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,4.7))
f.subplots_adjust(left=.085,right=.90,bottom=.22,top=.75)
f.text(.038,.939,"Назвать фамилию по имени",fontsize=16,fontweight="bold",color="#203243")
f.text(.038,.895,"Два условия исследования H.M., один участник",fontsize=9.6,color="#3c5265")
for y,key,index in [(2.6,"Стали известны до амнезии",1),(.98,"Стали известны после её начала",2)]:
 ax.text(0,y+.34,key,va="bottom",fontsize=10,color="#203243",fontweight="bold")
 for i,row in enumerate(rows):
  yc=y-i*.43; val=row[index]
  ax.barh(yc,val,height=.26,color=row[3],label=row[0] if index==1 else None)
  ax.text(val+.6,yc,f"{val}",va="center",fontsize=9.5,color="#203243")
ax.set_ylim(-.12,3.35);ax.set_xlim(0,35)
ax.set_xticks(range(0,36,5));ax.set_yticks([])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.22)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Названо фамилий из 35 в каждом списке",labelpad=7,color="#203243")
f.legend(loc="upper left",bbox_to_anchor=(.026,.86),ncol=2,frameon=False,fontsize=8.5)
f.text(.038,.087,"Во второй день менялись и подсказка, и инструкция.",fontsize=8,color="#3c5265")
f.text(.038,.053,"Источник: O’Kane et al., Hippocampus, 2004, с. 418–419.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Назвать фамилию по имени"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)