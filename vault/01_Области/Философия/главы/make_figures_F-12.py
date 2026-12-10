"""Plot the reported point estimates on word shares in Kramer et al. (2014)."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else here/"F-12-fig4-pnas.svg"
rows=[("Меньше положительных публикаций",-0.10,0.04),("Меньше отрицательных публикаций",0.06,-0.07)]
assert tuple(x for _,a,b in rows for x in (a,b))==(-.10,.04,.06,-.07)
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-pnas-2014-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,4.52))
f.subplots_adjust(left=.085,right=.93,bottom=.22,top=.75)
f.text(.038,.939,"Лента и слова в публикациях",fontsize=16,fontweight="bold",color="#203243")
f.text(.038,.89,"Сообщённое различие с контролем, не измерение настроения",fontsize=8.9,color="#3c5265")
for y,(label,positive,negative) in zip((2.44,.86),rows):
 ax.text(-.143,y+.32,label,va="bottom",fontsize=10,color="#203243",fontweight="bold")
 for i,(tag,value,col) in enumerate([("Положительные слова",positive,"#176486"),("Отрицательные слова",negative,"#9a4f18")]):
  yy=y-.43*i
  ax.barh(yy,value,height=.25,color=col,label=tag if y>1 else None)
  sign="+" if value>0 else "−"
  ax.text(value+(.004 if value>0 else -.004),yy,sign+f"{abs(value):.2f}".replace(".",","),ha="left" if value>0 else "right",va="center",fontsize=9.4,color="#203243")
ax.axvline(0,color="#536074",linewidth=1,zorder=3)
ax.set_ylim(-.12,3.18);ax.set_xlim(-.15,.12)
ax.set_xticks([-.10,-.05,0,.05,.10],["−0,10","−0,05","0","+0,05","+0,10"]);ax.set_yticks([])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.22)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Различие доли слов, процентные пункты",labelpad=7,color="#203243")
f.legend(loc="upper left",bbox_to_anchor=(.026,.852),ncol=2,frameon=False,fontsize=8.6)
f.text(.038,.086,"Точечные оценки; интервалы не показаны.",fontsize=8,color="#3c5265")
f.text(.038,.052,"Источник: Kramer et al., PNAS, 2014, с. 8789.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Лента и слова в публикациях"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)