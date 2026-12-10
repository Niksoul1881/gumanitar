"""Plot the two reported counts in the 2016 CFPB Wells Fargo consent order."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else here/"F-10-fig4-wellsfargo.svg"
rows=[("Депозитные счета",1_534_280,"#176486"),("Заявки на кредитные карты",565_443,"#9a4f18")]
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-cfpb-2016-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,3.8))
f.subplots_adjust(left=.085,right=.91,bottom=.28,top=.75)
f.text(.038,.939,"Операции с сомнительным согласием",fontsize=14,fontweight="bold",color="#203243")
f.text(.038,.885,"Что анализ банка счёл потенциально несанкционированным",fontsize=8.7,color="#3c5265")
for y,(label,count,color) in zip((1,0),rows):
 val=count/1_000_000
 ax.barh(y,val,height=.29,color=color)
 ax.text(0,y+.23,label,va="bottom",fontsize=10,color="#203243")
 ax.text(val+.035,y,f"{count:,}".replace(",","\u202f"),va="center",fontsize=9.6,color="#203243")
ax.set_ylim(-.35,1.58);ax.set_xlim(0,1.95)
ax.set_xticks([0,.5,1,1.5],["0","0,5","1","1,5"]);ax.set_yticks([])
ax.set_axisbelow(True);ax.grid(axis="x",alpha=.22)
ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Учтённые записи, млн",labelpad=7,color="#203243")
f.text(.038,.112,"Май 2011 — июль 2015. Это не число уникальных клиентов.",fontsize=8,color="#3c5265")
f.text(.038,.066,"Источник: предписание CFPB от 8.09.2016, пункты 16 и 23.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Операции с сомнительным согласием"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)