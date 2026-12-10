"""Jones & Bergen, PNAS 2026, Table 1, two five-minute studies."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("F-23-fig6-turing-games.svg")
rows=[("С заданной ролью",185,254,"#214d68"),("Без заданной роли",50,141,"#975426")]
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-turing-games-2026","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,3.8))
f.subplots_adjust(left=.085,right=.93,bottom=.30,top=.75)
f.text(.038,.939,"Кого судья принял за человека",fontsize=15,fontweight="bold",color="#203243")
f.text(.038,.88,"Две настройки GPT‑4.5, пятиминутные переписки",fontsize=9.6,color="#3c5265")
ax.axvline(50,color="#6a7981",linestyle="--",linewidth=1.2,zorder=1)
for y,(label,n,total,color) in enumerate(rows):
 p=100*n/total
 ax.barh(y,p,height=.30,color=color,zorder=2)
 ax.text(0,y-.20,label,fontsize=10,color="#203243",va="bottom")
 ax.text(p+1.5,y,f"{p:.1f} %".replace(".",","),ha="left",va="center",fontsize=10,fontweight="bold",color="#203243")
 ax.text(0,y+.19,f"{n} из {total} игр",fontsize=9,color="#3c5265",va="top")
ax.set_ylim(-.54,1.51);ax.invert_yaxis();ax.set_yticks([])
ax.set_xlim(0,100);ax.set_xticks(range(0,101,20));ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Доля игр, в которых судья выбрал модель, %",labelpad=7,color="#203243",fontsize=9)
f.text(.038,.112,"Штрих: 50 % при случайном выборе из двух собеседников.",fontsize=8,color="#3c5265")
f.text(.038,.068,"Источник: Jones & Bergen, PNAS (2026), таблица 1.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Кого судья принял за человека"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)
