"""Statutory weekday limits in covered British factories, 1844–1850."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("F-19-fig6-factory-hours.svg")
labels=["Акт 1844 года","С 1 июля 1847","С 1 мая 1848","Акт 1850 года"]
vals=[12,11,10,10.5]
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-factory-hours-1850","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,4.0))
f.subplots_adjust(left=.245,right=.93,bottom=.245,top=.75)
f.text(.038,.937,"Как менялся предел рабочего дня",fontsize=15,fontweight="bold",color="#203243")
f.text(.038,.881,"Женщины и молодые работники на охваченных фабриках",fontsize=9.4,color="#3c5265")
ax.barh(range(4),vals,height=.53,color=["#224d68","#224d68","#224d68","#975426"])
ax.set_xlim(0,14);ax.set_xticks(range(0,15,2));ax.set_yticks(range(4),labels)
ax.invert_yaxis();ax.set_axisbelow(True);ax.grid(axis="x",alpha=.22)
ax.tick_params(length=0,pad=7,colors="#203243")
for y,n in enumerate(vals):
 ax.text(n+.24,y,f"{n:g}".replace(".",","),va="center",fontsize=10,color="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Законодательный предел, часы работы в будний день",labelpad=7,color="#203243",fontsize=9)
f.text(.038,.09,"Не фактически отработанное время. В 1850 г. в субботу — 7½ часа.",fontsize=8,color="#3c5265")
f.text(.038,.05,"Источники: UK Parliament и К. Маркс, «Капитал», т. I, раздел 6 главы о рабочем дне.",fontsize=7.6,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Как менялся предел рабочего дня"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)
