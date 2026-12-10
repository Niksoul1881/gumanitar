"""Swiss Federal Council, 11 August 1999: one numerator and two denominators."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("F-15-fig6-swiss-vote.svg")
yes=969310
rows=[("Среди засчитанных голосов",100*yes/1638468,"Знаменатель: 1 638 468","#234d6a"),
      ("Среди всех зарегистрированных избирателей",100*yes/4643521,"Знаменатель: 4 643 521","#975426")]
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-swiss-vote-1999","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,3.8))
f.subplots_adjust(left=.07,right=.95,bottom=.22,top=.75)
f.text(.038,.939,"Одна поддержка, две разные доли",fontsize=15,fontweight="bold",color="#203243")
f.text(.038,.88,"В обоих расчётах числитель — 969 310 голосов «за»",fontsize=9.6,color="#3c5265")
for y,(title,n,unit,ink) in zip((1,0),rows):
 ax.text(0,y+.34,title,va="bottom",fontsize=11,fontweight="bold",color="#203243")
 ax.barh(y,n,height=.23,color=ink)
 ax.text(n-1.6,y,f"{n:.2f} %".replace(".",","),ha="right",va="center",fontsize=10,color="white",fontweight="bold")
 ax.text(0,y-.20,unit,va="top",fontsize=9,color="#3c5265")
ax.set_ylim(-.48,1.58);ax.set_xlim(0,100)
ax.set_xticks(range(0,101,20));ax.set_yticks([])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.20)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Доля голосов «за» в указанной группе, %",labelpad=7,color="#203243",fontsize=9)
f.text(.038,.055,"Источник: Федеральный совет Швейцарии, решение от 11.08.1999.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Одна поддержка, две разные доли"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)
