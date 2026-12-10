"""Plot world Christian count alongside the world denominator, Pew 2010 and 2020."""
from pathlib import Path
import csv,sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
here=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else here/"A-15-pew.csv"
out=Path(sys.argv[2]) if len(sys.argv)>2 else here/"A-15-fig2-world-count-share.svg"
with src.open(encoding="utf-8-sig",newline="") as s:
    data=list(csv.DictReader(s))
assert [r["year"] for r in data]==["2010","2020"]
assert sum(int(data[0][k]) for k in ("christian_count","other_count"))==7_020_590_000
assert sum(int(data[1][k]) for k in ("christian_count","other_count"))==7_885_810_000
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-pew-world-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6.1,4.35))
f.subplots_adjust(left=.145,right=.925,bottom=.22,top=.75)
f.text(.038,.947,"Людей больше, доля меньше",fontsize=17,fontweight="bold",color="#203243")
f.text(.038,.89,"Мировые оценки религиозной принадлежности",fontsize=10,color="#3c5265")
def fmt(x,n): return f"{x:.{n}f}".replace(".",",")
for i,r in enumerate(data):
    y=1-i
    christian=int(r["christian_count"])/1e9
    other=int(r["other_count"])/1e9
    total=christian+other
    share=float(r["pew_christian_share_pct"])
    assert round(100*christian/total,1)==share
    ax.barh(y,christian,height=.40,color="#176486",label="Христиане" if i==0 else None)
    ax.barh(y,other,left=christian,height=.40,color="#dfe8ee",label="Остальное население" if i==0 else None)
    ax.text(christian/2,y,f"{fmt(christian,2)} млрд",va="center",ha="center",fontweight="bold",fontsize=8.8,color="#fff")
    ax.text(christian+.12,y,f"из {fmt(total,2)} млрд  •  {fmt(share,1)} %",va="center",ha="left",fontsize=10,color="#203243")
f.legend(loc="upper left",bbox_to_anchor=(.022,.864),ncol=2,frameon=False,fontsize=9)
ax.set_xticks(range(9));ax.set_xlim(0,8.35);ax.set_ylim(-.45,1.52)
ax.set_yticks([1,0],["2010","2020"])
ax.grid(axis="x",alpha=.20)
ax.set_axisbelow(True)
ax.set_xlabel("Население мира, млрд человек",labelpad=7,color="#203243")
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
f.text(.039,.081,"Принадлежность в оценках Pew не измеряет участие в обрядах.",fontsize=8,color="#3c5265")
f.text(.039,.041,"Источник: Pew Research Center, оценки за 2010 и 2020 годы.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Людей больше, доля меньше"})
svg=out.read_text(encoding="utf-8")
out.write_text("\n".join(line.rstrip() for line in svg.splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>3:f.savefig(sys.argv[3],dpi=144)
