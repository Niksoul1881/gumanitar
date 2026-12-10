"""Plot Joshua Knobe's 2003 Experiment 1 sample proportions, not population estimates."""
from pathlib import Path
import csv,sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
here=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else here/"F-01-knobe.csv"
out=Path(sys.argv[2]) if len(sys.argv)>2 else here/"F-01-fig5-intention.svg"
with src.open(encoding="utf-8-sig",newline="") as s:
    data={r["condition"]:int(r["intentional_pct"]) for r in csv.DictReader(s)}
assert data=={"harm":82,"help":23}
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-knobe-2003-intent","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6.1,3.8))
f.subplots_adjust(left=.16,right=.91,bottom=.245,top=.75)
f.text(.038,.927,"Когда последствие называют намеренным",fontsize=15,fontweight="bold",color="#203243")
f.text(.038,.866,"Один сценарий, две версии побочного эффекта",fontsize=10,color="#3c5265")
for y,k,c in [(1,"harm","#925019"),(0,"help","#186783")]:
    n=data[k]
    ax.barh(y,n,color=c,height=.37)
    ax.text(n+2.6,y,f"{n} %",va="center",color="#203243",fontsize=12,fontweight="bold")
ax.set_xticks([0,20,40,60,80,100],["0","20","40","60","80","100%"])
ax.set_xlim(0,100);ax.set_ylim(-.48,1.48)
ax.set_yticks([1,0],["Вред","Польза"])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.22)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Доля ответов «намеренно» в каждом условии",labelpad=7,color="#203243")
f.text(.039,.098,"78 участников в двух условиях вместе. Доли округлены, интервалов нет.",fontsize=8,color="#3c5265")
f.text(.039,.052,"Источник: Joshua Knobe, Analysis, 2003, первый эксперимент.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Когда последствие называют намеренным"})
svg=out.read_text(encoding="utf-8")
out.write_text("\n".join(line.rstrip() for line in svg.splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>3:f.savefig(sys.argv[3],dpi=144)
