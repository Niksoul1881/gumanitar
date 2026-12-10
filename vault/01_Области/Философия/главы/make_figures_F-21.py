"""Blake, Nosko, Tadelis, NBER WP 20171, Table 1, columns 1–2."""
from pathlib import Path
import math,sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("F-21-fig6-ebay-search.svg")
spec=[(-.056,.00861),(-.00529,.0177)]
pct=lambda b:100*math.expm1(b)
est=[pct(b) for b,se in spec]
lo=[pct(b-1.96*se) for b,se in spec]
hi=[pct(b+1.96*se) for b,se in spec]
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-ebay-search","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,3.8))
f.subplots_adjust(left=.085,right=.93,bottom=.30,top=.75)
f.text(.038,.939,"Два расчёта эффекта отключения рекламы",fontsize=13.7,fontweight="bold",color="#203243")
f.text(.038,.88,"eBay, брендовый поиск на площадке Microsoft",fontsize=9.6,color="#3c5265")
ax.axvline(0,color="#6a7981",linestyle="--",linewidth=1.2)
ax.errorbar(est,[0,1],xerr=[[v-n for v,n in zip(est,lo)],[n-v for n,v in zip(hi,est)]],fmt="o",capsize=5,color="#214d68",elinewidth=1.6)
for y,(v,t) in enumerate(zip(est,("До и после","С группой сравнения"))):
 ax.text(-8,y-.22,t,fontsize=9.6,color="#203243",va="bottom")
 ax.text(v-.12 if y else v,y+.13,f"{v:.2f} %".replace(".",",").replace("-","−"),ha="right" if y else "center",va="top",fontsize=9,color="#203243")
ax.set_ylim(-.45,1.42);ax.invert_yaxis();ax.set_yticks([])
ax.set_xlim(-8.2,4.2);ax.set_xticks(range(-8,5,2));ax.tick_params(length=0,pad=6,colors="#203243")
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel("Изменение всех переходов, %",labelpad=7,color="#203243",fontsize=9)
f.text(.038,.112,"Отрезки: приближённые 95%-е интервалы из двух моделей.",fontsize=8,color="#3c5265")
f.text(.038,.068,"Источник: Blake, Nosko, Tadelis, NBER WP 20171, таблица 1.",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Два расчёта эффекта отключения рекламы"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)
