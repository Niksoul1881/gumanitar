#!/usr/bin/env python3
"""Графики урока O-10. Все числа в рисунках 1–4 учебные (выдуманные для урока).
Рисунок 5 строится по данным data/O-10-eggs-bls.csv (BLS, серия APU0000708111)."""
import csv
from datetime import date
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import matplotlib.dates as mdates

HERE = Path(__file__).resolve().parent
OUT = HERE
OUT.mkdir(exist_ok=True)

for f in fm.findSystemFonts():
    if "Inter" in f and "Display" not in f:
        fm.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": "Inter", "svg.fonttype": "path", "font.size": 12,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#6B645B", "axes.labelcolor": "#14110F",
    "xtick.color": "#6B645B", "ytick.color": "#6B645B",
    "figure.facecolor": "#F7F4EE", "axes.facecolor": "#F7F4EE",
    "savefig.facecolor": "#F7F4EE",
})
BLUE, OCHRE, INK, GREY, RED = "#1F5FBF", "#C7822B", "#14110F", "#6B645B", "#A8324A"


def base(ax, xmax=30, ymax=30, xl="Количество, стаканы", yl="Цена за стакан"):
    ax.set_xlim(0, xmax); ax.set_ylim(0, ymax)
    ax.set_xlabel(xl); ax.set_ylabel(yl)


def dot(ax, x, y, color=INK, label=None, dx=0.6, dy=0.6, ha="left"):
    ax.plot([x], [y], "o", color=color, ms=7, zorder=5)
    if label:
        ax.annotate(label, (x, y), xytext=(x + dx, y + dy), color=color, ha=ha, fontsize=11)


# --- Рис. 1: равновесие, нехватка и излишек
fig, ax = plt.subplots(figsize=(7.2, 5))
q = [0, 30]
ax.plot(q, [30, 0], color=BLUE, lw=2.5); ax.plot(q, [0, 30], color=OCHRE, lw=2.5)
ax.text(2.2, 27.2, "Спрос", color=BLUE, fontsize=13, weight="bold")
ax.text(19.5, 27.2, "Предложение", color=OCHRE, fontsize=13, weight="bold", ha="right")
for p, qd, qs in [(10, 20, 10), (20, 10, 20)]:
    ax.hlines(p, 0, max(qd, qs), color=GREY, lw=1, ls=":")
    ax.annotate("", (qd, p), (qs, p), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.6))
dot(ax, 20, 10, BLUE); dot(ax, 10, 10, OCHRE); dot(ax, 10, 20, BLUE); dot(ax, 20, 20, OCHRE)
ax.text(15, 7.9, "нехватка 10", color=RED, ha="center", fontsize=11)
ax.text(15, 21.4, "излишек 10", color=RED, ha="center", fontsize=11)
dot(ax, 15, 15, INK, "равновесие\nцена 15, количество 15", dx=1.0, dy=-3.6)
base(ax)
fig.savefig(OUT / "O-10-fig1-ravnovesie.svg", bbox_inches="tight"); plt.close(fig)

# --- Рис. 2: сдвиг спроса и сдвиг предложения
fig, axs = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
ax = axs[0]
ax.plot(q, [30, 0], color=BLUE, lw=2.5); ax.plot([0, 34], [34, 0], color=BLUE, lw=2.5, ls="--")
ax.plot(q, [0, 30], color=OCHRE, lw=2.5)
ax.text(3.3, 24.2, "Спрос до", color=BLUE, fontsize=11, rotation=-39); ax.text(24.5, 15.2, "Спрос после\n(жара)", color=BLUE, fontsize=11)
dot(ax, 15, 15, GREY, "было 15 / 15", dx=-10, dy=-3.2); dot(ax, 17, 17, INK, "стало 17 / 17", dx=-8.5, dy=3.2)
ax.set_title("Спрос вырос: цена и количество выросли", fontsize=12, color=INK)
base(ax)
ax = axs[1]
ax.plot(q, [30, 0], color=BLUE, lw=2.5)
ax.plot(q, [0, 30], color=OCHRE, lw=2.5); ax.plot([0, 26], [4, 30], color=OCHRE, lw=2.5, ls="--")
ax.text(24.2, 17.5, "Предложение\nдо", color=OCHRE, fontsize=11); ax.text(0.6, 22.5, "Предложение после\n(лёд подорожал)", color=OCHRE, fontsize=11)
dot(ax, 15, 15, GREY, "было 15 / 15", dx=1.2, dy=-3.6); dot(ax, 13, 17, INK, "стало 13 / 17", dx=-11.5, dy=-4.2)
ax.set_title("Предложение сократилось: цена выросла, количество упало", fontsize=12, color=INK)
base(ax, yl="")
fig.tight_layout(); fig.savefig(OUT / "O-10-fig2-sdvigi.svg", bbox_inches="tight"); plt.close(fig)

# --- Рис. 3: потолок цены
fig, ax = plt.subplots(figsize=(7.2, 5))
ax.plot(q, [30, 0], color=BLUE, lw=2.5); ax.plot(q, [0, 30], color=OCHRE, lw=2.5)
ax.text(2.2, 27.2, "Спрос", color=BLUE, fontsize=13, weight="bold")
ax.text(19.5, 27.2, "Предложение", color=OCHRE, fontsize=13, weight="bold", ha="right")
ax.fill([10, 10, 15], [20, 10, 15], color=RED, alpha=0.18, lw=0)
ax.text(9.6, 14.2, "сделки выгодны\nобеим сторонам,\nно не состоятся →", color=RED, fontsize=10, va="center", ha="right")
ax.hlines(10, 0, 30, color=INK, lw=1.6, ls="--"); ax.text(29.5, 10.7, "потолок 10", ha="right", fontsize=11)
ax.annotate("", (20, 5.3), (10, 5.3), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.6))
ax.text(15, 3.6, "нехватка 10", color=RED, ha="center", fontsize=11)
dot(ax, 10, 10, OCHRE); dot(ax, 20, 10, BLUE); dot(ax, 15, 15, GREY)
ax.vlines(10, 10, 20, color=GREY, lw=1, ls=":"); dot(ax, 10, 20, BLUE, "последний покупатель\nготов заплатить 20", dx=0.8, dy=2.4)
base(ax)
fig.savefig(OUT / "O-10-fig3-potolok.svg", bbox_inches="tight"); plt.close(fig)

# --- Рис. 4: эластичность на одной линии спроса Q = 100 - 2P
fig, ax = plt.subplots(figsize=(7.2, 5))
ax.plot([0, 100], [50, 0], color=BLUE, lw=2.5)
for (x, y, l, dx, dy) in [(60, 20, "A: цена 20, количество 60", 1.5, 1.5), (50, 25, "B: цена 25, количество 50", 1.5, 1.5),
                          (20, 40, "C: цена 40, количество 20", 2, 1.5), (10, 45, "D: цена 45, количество 10", 2, 1.5)]:
    dot(ax, x, y, INK, l, dx=dx, dy=dy)
ax.annotate("", (50, 25.6), (60, 20.6), arrowprops=dict(arrowstyle="->", color=RED, lw=1.4))
ax.annotate("", (10, 45.6), (20, 40.6), arrowprops=dict(arrowstyle="->", color=RED, lw=1.4))
ax.text(70, 33, "A → B: цена +25 %,\nколичество −16,7 %\nреакция слабая", color=GREY, fontsize=10.5)
ax.text(10, 21, "C → D: цена +12,5 %,\nколичество −50 %\nреакция сильная", color=GREY, fontsize=10.5)
base(ax, 100, 52, "Количество в день", "Цена")
ax.text(3, 2.5, "Наклон линии один и тот же, а чувствительность к цене разная", fontsize=10.5, color=INK)
fig.savefig(OUT / "O-10-fig4-elastichnost.svg", bbox_inches="tight"); plt.close(fig)

# --- Рис. 5: яйца, BLS
rows = list(csv.DictReader(open(HERE / "data" / "O-10-eggs-bls.csv", encoding="utf-8")))
xs = [date(int(r["month"][:4]), int(r["month"][5:7]), 15) for r in rows]
ys = [float(r["usd_per_dozen"]) for r in rows]
fig, ax = plt.subplots(figsize=(9, 4.8))
ax.axvspan(date(2024, 10, 15), date(2025, 3, 7), color=OCHRE, alpha=0.16, lw=0)
ax.text(date(2024, 12, 12), 2.95, "волна птичьего гриппа\nс середины октября 2024\nдо начала марта 2025", fontsize=10, color="#8A5A3C", ha="center")
ax.plot(xs, ys, "-o", color=BLUE, lw=2.4, ms=6)
for x, y in zip(xs, ys):
    ax.annotate(f"{y:.2f}".replace(".", ","), (x, y), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=10, color=INK)
ax.set_ylim(3, 7); ax.set_xlim(date(2024, 10, 20), date(2025, 7, 10))
ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%m.%y"))
ax.set_ylabel("Доллары США за дюжину (12 шт.)"); ax.set_xlabel("Месяц")
fig.savefig(OUT / "O-10-fig5-yaytsa-bls.svg", bbox_inches="tight"); plt.close(fig)
print("готово:", sorted(p.name for p in OUT.glob("O-10-*.svg")))
