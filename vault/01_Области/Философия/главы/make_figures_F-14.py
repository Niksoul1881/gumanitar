"""Plot geographic scope in Awad et al., Nature 563 (2018), Figs. 1a and 3a."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("F-14-fig6-moral-machine.svg")
rows=[("География сбора решений",233,"Страны и другие территории","#234d6a"),
      ("Кластерный анализ",130,"Страны с ≥100 респондентами","#975426")]
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-moral-machine-2018","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,3.8))
f.subplots_adjust(left=.07,right=.95,bottom=.22,top=.75)
f.text(.038,.939,"Moral Machine: два разных охвата",fontsize=15,fontweight="bold",color="#203243")
f.text(.038,.88,"Сбор ответов и анализ кластеров — не одно и то же",fontsize=9.6,color="#3c5265")
for y,(title,n,unit,ink) in zip((1,0),rows):
 ax.text(0,y+.34,title,va="bottom",fontsize=11,fontweight="bold",color="#203243")
 ax.barh(y,n,height=.23,color=ink)
 ax.text(n-5,y,str(n),ha="right",va="center",fontsize=10,color="white",fontweight="bold")
 ax.text(0,y-.20,unit,va="top",fontsize=9,color="#3c5265")
ax.set_ylim(-.48,1.58);ax.set_xlim(0,250)
ax.set_xticks(range(0,251,50));ax.set_yticks([])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.20)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Число стран или территорий по определению показателя",labelpad=7,color="#203243",fontsize=9)
f.text(.038,.055,"Источник: Awad и соавторы, Nature 563 (2018), рис. 1а и 3а.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Moral Machine: два разных охвата"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)
