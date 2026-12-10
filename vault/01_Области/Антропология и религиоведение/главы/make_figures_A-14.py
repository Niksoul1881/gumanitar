"""Plot refusal rates in Hadza strata, from Henrich et al. (2005), Table 2."""
from pathlib import Path
import csv,sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
home=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else home/"A-14-hadza.csv"
out=Path(sys.argv[2]) if len(sys.argv)>2 else home/"A-14-fig4-offers.svg"
with src.open(encoding="utf-8-sig",newline="") as s:
    data={r["sample"]:{k:int(v) for k,v in r.items() if k!="sample"} for r in csv.DictReader(s)}
assert set(data)=={"small","large","all"}
for k in ["pairs","rejections","offers_at_or_below_20pct","rejections_at_or_below_20pct"]:
    assert data["small"][k]+data["large"][k]==data["all"][k]
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-hadza-table2-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6.1,4.55))
f.subplots_adjust(left=.18,right=.93,bottom=.22,top=.75)
f.text(.04,.946,"Когда знаменатель меняет вывод",fontsize=17,fontweight="bold",color="#203243")
f.text(.04,.894,"Отказы в игре «Ультиматум», выборки хадза",fontsize=10,color="#3c5265")
for group,ys,color,label in [("small",[3.24,1.20],"#0b6380","Малые лагеря"),("large",[2.71,.67],"#a94e12","Большие лагеря")]:
    r=data[group]
    pairs=[(r["rejections"],r["pairs"]),(r["rejections_at_or_below_20pct"],r["offers_at_or_below_20pct"])]
    for y,(count,total) in zip(ys,pairs):
        percent=100*count/total
        ax.barh(y,percent,color=color,height=.35,label=label if y==ys[0] else None)
        ax.text(percent+2,y,f"{count}/{total} ({percent:.0f} %)",va="center",fontsize=10,color="#203243")
f.legend(loc="upper left",bbox_to_anchor=(.025,.87),ncol=2,frameon=False,fontsize=9)
ax.text(-14,3.8,"Все предложения",color="#203243",fontsize=10,fontweight="bold")
ax.text(-14,1.76,"Предложения не выше 20% выплаты",color="#203243",fontsize=10,fontweight="bold")
ax.set_ylim(.30,4.2);ax.set_xlim(0,100)
ax.set_yticks([])
ax.set_xticks([0,20,40,60,80,100],["0","20","40","60","80","100%"])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.22)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Доля отказов в указанном наборе предложений",labelpad=7,color="#203243")
f.text(.04,.095,"Подписи показывают число отказов и число предложений. Без интервалов.",fontsize=8,color="#3c5265")
f.text(.04,.055,"Источник: Henrich и соавторы, 2005, таблица 2.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Когда знаменатель меняет вывод"})
svg=out.read_text(encoding="utf-8")
out.write_text("\n".join(line.rstrip() for line in svg.splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>3:f.savefig(sys.argv[3],dpi=144)
