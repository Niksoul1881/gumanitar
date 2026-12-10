"""Compare observed and directly standardised rates in the 1973 UCBAdmissions data."""
from pathlib import Path
import csv,sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
here=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else here/"F-03-berkeley.csv"
out=Path(sys.argv[2]) if len(sys.argv)>2 else here/"F-03-fig5-admissions.svg"
with src.open(encoding="utf-8-sig",newline="") as s:
    data=list(csv.DictReader(s))
assert [r["department"] for r in data]==list("ABCDEF")
columns=("men_admitted","men_rejected","women_admitted","women_rejected")
rows=[[int(r[c]) for c in columns] for r in data]
n=sum(sum(row) for row in rows)
assert n==4526
observed=[];standardised=[]
for i in [0,2]:
    observed.append(100*sum(r[i] for r in rows)/sum(r[i]+r[i+1] for r in rows))
    standardised.append(100*sum(sum(r)/n*r[i]/(r[i]+r[i+1]) for r in rows))
assert [round(x,1) for x in observed+standardised]==[44.5,30.4,38.7,43.0]
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-ucbadmissions-1973-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6.1,4.55))
f.subplots_adjust(left=.18,right=.93,bottom=.22,top=.75)
f.text(.038,.945,"Одни заявки, два сравнения",fontsize=17,fontweight="bold",color="#203243")
f.text(.038,.893,"Беркли, шесть подразделений, 1973 год",fontsize=10,color="#3c5265")
for i,(y,color,label) in enumerate([(3.2,"#176486","Заявки мужчин"),(2.67,"#9a4f18","Заявки женщин")]):
 for mode,(dy,rates) in enumerate([(0,observed),(-2.01,standardised)]):
    pct=rates[i]
    ax.barh(y+dy,pct,color=color,height=.35,label=label if mode==0 else None)
    ax.text(pct+1.4,y+dy,f"{pct:.1f}".replace(".",",")+" %",va="center",fontsize=10,color="#203243")
f.legend(loc="upper left",bbox_to_anchor=(.021,.866),ncol=2,frameon=False,fontsize=9)
ax.text(-9,3.8,"Фактические общие доли",color="#203243",fontsize=10,fontweight="bold")
ax.text(-9,1.8,"При одинаковых весах подразделений",color="#203243",fontsize=10,fontweight="bold")
ax.set_ylim(.31,4.21);ax.set_xlim(0,60)
ax.set_xticks([0,10,20,30,40,50,60],["0","10","20","30","40","50","60%"]);ax.set_yticks([])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.22)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Доля принятых заявок",labelpad=7,color="#203243")
f.text(.039,.095,"Нижняя пара — условный пересчёт, а не новые фактические доли.",fontsize=8,color="#3c5265")
f.text(.039,.053,"Источник: R datasets::UCBAdmissions, 4 526 заявок.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Одни заявки, два сравнения"})
svg=out.read_text(encoding="utf-8")
out.write_text("\n".join(line.rstrip() for line in svg.splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>3:f.savefig(sys.argv[3],dpi=144)
