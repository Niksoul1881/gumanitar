"""Count flights in the Rogers Commission report, Volume 1, chapter VI."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else here/"F-13-fig5-challenger.svg"
rows=[("Температура стыка 63 °F и ниже",4,4),("Температура стыка 66 °F и выше",3,20)]
assert sum(x[2] for x in rows)==24
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-rogers-1986-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,4.14))
f.subplots_adjust(left=.085,right=.937,bottom=.24,top=.75)
f.text(.038,.936,"Почему важны полёты без повреждений",fontsize=13.7,fontweight="bold",color="#203243")
f.text(.038,.885,"Группы из сравнения комиссии Роджерса",fontsize=9.6,color="#3c5265")
for y,(label,observed,total) in zip((1,0),rows):
 ax.text(0,y+.24,label,va="bottom",fontsize=10,color="#203243")
 ax.barh(y,total,height=.26,color="#dfe8ef",label="Без отмеченных признаков" if y==1 else None)
 ax.barh(y,observed,height=.26,color="#9a4f18",label="Признаки были" if y==1 else None)
 ax.text((total+.3) if total<10 else total-.25,y,f"{observed} из {total}",ha="left" if total<10 else "right",va="center",fontsize=9.6,color="#203243")
ax.set_ylim(-.35,1.58);ax.set_xlim(0,20.2)
ax.set_xticks(range(0,21,5));ax.set_yticks([])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.22)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Полёты в группе",labelpad=7,color="#203243")
f.legend(loc="upper left",bbox_to_anchor=(.026,.854),ncol=2,frameon=False,fontsize=8.5)
f.text(.038,.102,"Считались признаки на уплотнениях, а не катастрофы.",fontsize=8,color="#3c5265")
f.text(.038,.06,"Источник: комиссия Роджерса, том 1, глава VI, рис. 6–7.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Почему важны полёты без повреждений"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)