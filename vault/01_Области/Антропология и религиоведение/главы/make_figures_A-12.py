"""Plot published condition means from Winawer et al. (2007), table 1.
The data are experimental summary statistics, not reconstructed trial-level observations.
"""
from pathlib import Path
import csv
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

work=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else work/"A-12-winawer.csv"
dst=Path(sys.argv[2]) if len(sys.argv)>2 else work/"A-12-fig2-colours.svg"
rows={}
with src.open(encoding="utf-8-sig",newline="") as f:
    for r in csv.DictReader(f):
        k=(r["group"],r["distance"],r["interference"])
        assert k not in rows
        rows[k]=(int(r["within_ms"]),int(r["between_ms"]))
assert len(rows)==12
def advantages(group,distance):
    return [rows[(group,distance,i)][0]-rows[(group,distance,i)][1] for i in ("none","spatial","verbal")]
assert advantages("ru","near")==[124,108,-65]
assert advantages("en","near")==[14,11,3]

plt.rcParams.update({
    "font.family":"DejaVu Sans","font.size":11,"svg.fonttype":"path",
    "figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa",
    "svg.hashsalt":"gumanitar-winawer-color-v1",
})
fig,ax=plt.subplots(figsize=(6.1,4.4))
fig.subplots_adjust(left=.29,right=.93,bottom=.253,top=.75)
fig.text(.03,.944,"Граница цвета и скорость выбора",fontweight="bold",fontsize=17,color="#202b35")
fig.text(.03,.89,"Близкие оттенки, средние по условиям опыта",fontsize=11,color="#3d5264")
label=("Без помехи","Пространственная","Словесная")
y=np.array([2,1,0])
col={"ru":"#075985","en":"#a54b13"}
legend=[]
for gr,name,offset,mark in [("ru","Русскоязычные",.16,"o"),("en","Англоязычные",-.16,"D")]:
    values=advantages(gr,"near")
    ax.hlines(y+offset,0,values,color=col[gr],lw=3)
    ax.scatter(values,y+offset,c=col[gr],marker=mark,s=45,zorder=3)
    for yy,dx in zip(y+offset,values):
        chars=("+" if dx>0 else "−" if dx<0 else "")+str(abs(dx))
        ax.annotate(chars,(dx,yy),xytext=((7 if dx>=0 else -7),0),textcoords="offset points",va="center",ha="left" if dx>=0 else "right",color=col[gr],fontsize=10)
    legend.append(Line2D([0],[0],color=col[gr],marker=mark,label=name,lw=2))
fig.legend(handles=legend,loc="upper left",bbox_to_anchor=(.015,.87),ncol=2,frameon=False,fontsize=10)
ax.set_yticks(y,label)
ax.set_xticks([-100,-50,0,50,100,150])
ax.set_xlim(-104,154);ax.set_ylim(-.54,2.52)
ax.axvline(0,color="#505f6c",lw=1)
ax.xaxis.grid(True,alpha=.18);ax.set_axisbelow(True)
ax.tick_params(length=0,pad=6,colors="#202b35")
for spine in ax.spines.values():spine.set_visible(False)
ax.set_xlabel("Внутри категории минус между категориями, мс",labelpad=6,color="#202b35")
fig.text(.03,.083,"Плюс означает более быстрый выбор через границу.",fontsize=8.6,color="#425568")
fig.text(.03,.043,"Разности средних без интервалов. Winawer и др., 2007, табл. 1.",fontsize=8.6,color="#425568")
fig.savefig(dst,metadata={"Date":None,"Title":"Граница цвета и скорость выбора","Description":"Близкие оттенки. Разности средних в миллисекундах, без доверительных интервалов."})
svg=dst.read_text(encoding="utf-8")
dst.write_text("\n".join(line.rstrip() for line in svg.splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>3:fig.savefig(sys.argv[3],dpi=144)
