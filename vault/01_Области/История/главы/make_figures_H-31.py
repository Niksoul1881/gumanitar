"""Перестроить два SVG из рядом сохранённого CSV. Нужен matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

here = Path(__file__).parent
with (here / "H-31-us-data.csv").open(newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))
years = [int(x["year"]) for x in rows]
levels = [float(x["gdpca_billions_2017_chained"]) for x in rows]
index = [level / levels[0] * 100 for level in levels]
plt.rcParams.update({"font.family":"DejaVu Sans", "svg.hashsalt":"gumanitar-H31", "axes.spines.top":False, "axes.spines.right":False, "axes.labelcolor":"#24354a", "xtick.color":"#24354a", "ytick.color":"#24354a"})
def save(fig, name, title):
    path = here / name
    fig.savefig(path, facecolor="#ffffff", bbox_inches="tight", metadata={"Date":None,"Title":title})
    path.write_text("\n".join(line.rstrip() for line in path.read_text(encoding="utf-8").splitlines())+"\n", encoding="utf-8", newline="\n")
    plt.close(fig)

fig, ax = plt.subplots(figsize=(8,4.7))
ax.set_title("Реальный ВВП США, 1929–1940", loc="left", fontsize=18, pad=16, color="#172535", fontweight="bold")
ax.set_ylabel("Индекс · 1929 = 100")
ax.set_xticks(years[::2]+[1940])
ax.set_ylim(69,124)
ax.grid(axis="y", alpha=.18)
ax.axhline(100, color="#8f5a00", linestyle="--", linewidth=1.4)
ax.plot(years,index,color="#165a88", linewidth=2.8, marker="o", markersize=4)
for year, offset in [(1933,(0,-15)),(1934,(11,4)),(1936,(-8,12))]:
    value = index[years.index(year)]
    ax.annotate(f"{value:.1f}".replace(".",","), (year,value), xytext=offset, textcoords="offset points", ha="center", color="#163a57", fontweight="bold")
fig.text(.15,.012,"BEA / FRED GDPCA · из годовых уровней, не из округлённых темпов", fontsize=9, color="#374a60")
fig.tight_layout(rect=(0,.06,1,1))
save(fig,"H-31.svg","Реальный ВВП США. Индекс 1929 = 100")

fig, ax = plt.subplots(figsize=(8,4.7))
ax.set_title("Приостановки работы банков США", loc="left", fontsize=18, pad=16, color="#172535", fontweight="bold")
ax.set_ylabel("Число приостановок коммерческих банков")
counts = [int(x["bank_suspensions_fdic"]) for x in rows[:4]]
bars = ax.bar(years[:4],counts,width=.63,color=["#497892","#497892","#a75922","#497892"])
ax.bar_label(bars, labels=[f"{v:,}".replace(","," ") for v in counts], padding=5, color="#172535", fontsize=12)
ax.set_xticks(years[:4])
ax.set_ylim(0,2590)
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}".replace(","," ")))
ax.set_axisbelow(True)
ax.grid(axis="y", alpha=.18)
fig.text(.15,.012,"FDIC, таблица 5, с. 21 · 1933 год исключён из-за изменения учёта", fontsize=9, color="#374a60")
fig.tight_layout(rect=(0,.06,1,1))
save(fig,"H-31-fig2-bank-suspensions.svg","Приостановки банков США, 1929–1932")