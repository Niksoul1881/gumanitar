"""Chronological scale for the rediscovery and perihelion of 1P/Halley, 1758–1759."""
from datetime import date
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else here/"F-05-fig4-halley.svg"
origin=date(1758,12,25)
actual=date(1759,3,13)
forecast=date(1759,4,13) # Ground-based Observations, doi:10.1017/S1539299600007474
offset=lambda d:(d-origin).days
assert (offset(actual),offset(forecast),(forecast-actual).days)==(78,109,31)
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-halley-1759-v1","figure.facecolor":"#fffdfa","axes.facecolor":"#fffdfa"})
f,ax=plt.subplots(figsize=(6,3.8))
f.subplots_adjust(left=.085,right=.93,bottom=.23,top=.75)
f.text(.038,.935,"Комета вернулась. Что сверять?",fontsize=16,fontweight="bold",color="#203243")
f.text(.038,.877,"Обнаружение и перигелий — разные события",fontsize=10,color="#3c5265")
ax.hlines(0,-6,121,linewidth=1.5,color="#9bafbf")
for d,y,color in [(origin,.34,"#407381"),(actual,-.30,"#176486"),(forecast,.34,"#9a4f18")]:
 x=offset(d)
 ax.vlines(x,0,y,linewidth=1.3,color=color,linestyle="--" if d==forecast else "-")
 ax.scatter([x],[0],s=46,marker="D" if d==forecast else "o",color=color,zorder=3)
ax.text(0,.40,"25 дек. 1758\nОбнаружение",ha="left",va="bottom",fontsize=10,color="#294e5f")
ax.text(78,-.37,"13 марта 1759\nПеригелий",ha="center",va="top",fontsize=10,color="#164761")
ax.text(109,.40,"13 апреля 1759\nРасчёт перигелия*",ha="right",va="bottom",fontsize=10,color="#74441c")
ax.annotate("",xy=(109,-.13),xytext=(78,-.13),arrowprops={"arrowstyle":"<->","color":"#59463a","lw":1})
ax.text(93.5,-.24,"31 день",ha="center",va="top",fontsize=9,color="#59463a")
ax.set_xlim(-6,121);ax.set_ylim(-.87,.88)
ax.set_xticks([]);ax.set_yticks([])
for spine in ax.spines.values():spine.set_visible(False)
f.text(.038,.127,"* 13 апреля — в версии IAU. Йоманс пишет «середина апреля».",fontsize=8,color="#3c5265")
f.text(.038,.074,"Источники: Йоманс (1985) и наземные наблюдения IAU (1989).",fontsize=8,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Комета вернулась. Что сверять?"})
out.write_text("\n".join(line.rstrip() for line in out.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>2:f.savefig(sys.argv[2],dpi=144)