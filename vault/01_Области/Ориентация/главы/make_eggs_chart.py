#!/usr/bin/env python3
"""Скачивает полный ряд BLS APU0000708111 (яйца, категория A, крупные, дюжина, США) с FRED,
сверяет с data/O-10-eggs-bls.csv и строит график всего ряда. Нужен доступ в интернет.
Запуск: python make_eggs_chart.py
"""
import csv, io, urllib.request
from datetime import datetime
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=APU0000708111"

raw = urllib.request.urlopen(URL, timeout=30).read().decode("utf-8")
rows = list(csv.DictReader(io.StringIO(raw)))
col = [c for c in rows[0].keys() if c != "observation_date" and c != "DATE"][0]
dcol = "observation_date" if "observation_date" in rows[0] else "DATE"
series = {r[dcol][:7]: float(r[col]) for r in rows if r[col] not in (".", "")}
(HERE / "data" / "O-10-eggs-bls-full.csv").write_text(
    "month,usd_per_dozen\n" + "\n".join(f"{k},{v}" for k, v in sorted(series.items())), encoding="utf-8")

# сверка с ручными данными урока
bad = 0
for r in csv.DictReader(open(HERE / "data" / "O-10-eggs-bls.csv", encoding="utf-8")):
    got = series.get(r["month"])
    if got is None or abs(got - float(r["usd_per_dozen"])) > 0.0015:
        bad += 1
        print("РАСХОЖДЕНИЕ", r["month"], "в уроке", r["usd_per_dozen"], "на FRED", got)
print("сверка завершена, расхождений:", bad)
if bad:
    raise SystemExit(1)

months = sorted(series)
xs = [datetime.strptime(m, "%Y-%m") for m in months if m >= "2019-01"]
ys = [series[m] for m in months if m >= "2019-01"]
fig, ax = plt.subplots(figsize=(10, 4.8))
ax.plot(xs, ys, color="#1F5FBF", lw=2)
ax.set_ylabel("Доллары США за дюжину")
ax.set_title("Яйца категории A, средняя цена в городах США (BLS, APU0000708111)")
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(HERE / "O-10-eggs-full.svg", bbox_inches="tight")
print("график сохранён: figures/O-10-eggs-full.svg")
