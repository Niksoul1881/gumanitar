"""Plot immediate group mean changes reported in Schultz et al. (2007), Fig. 1A."""
from pathlib import Path
import csv
from decimal import Decimal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

here = Path(__file__).parent
ink = '#152539'
with (here / 'S-02-norms.csv').open(encoding='utf-8', newline='') as stream:
    rows = list(csv.DictReader(stream))
keys = [(r['baseline_group'], r['feedback']) for r in rows]
effects = [Decimal(r['followup_kwh_day']) - Decimal(r['baseline_kwh_day']) for r in rows]
assert keys == [('above', 'descriptive'), ('below', 'descriptive'), ('above', 'combined'), ('below', 'combined')]
assert effects == list(map(Decimal, ['-1.22', '0.89', '-1.72', '0.24']))
assert sum(int(r['n']) for r in rows) == 287

plt.rcParams.update({'font.family': 'DejaVu Sans', 'svg.hashsalt': 'gumanitar-S02',
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.labelcolor': ink})
fig, ax = plt.subplots(figsize=(7.1, 4.65))
y = [0, 1, 2.45, 3.45]
ax.barh(y, list(map(float, effects)), height=.54, color=['#155a84', '#155a84', '#99451b', '#99451b'])
ax.axvline(0, color=ink, linewidth=1)
ax.axhline(1.73, color=ink, alpha=.12, linewidth=1)
for height, effect in zip(y, effects):
    label = f'{effect:+.2f}'.replace('.', ',').replace('-', '−')
    value = float(effect)
    ax.annotate(label, (value, height), xytext=(5 if value > 0 else -5, 0), textcoords='offset points',
                va='center', ha='left' if value > 0 else 'right', fontsize=11, color=ink)
ax.set_yticks(y, ['Выше среднего', 'Ниже среднего'] * 2)
ax.set(title='Как изменился расход после обратной связи', xlabel='Изменение, кВт·ч в сутки',
       xlim=(-2.3, 1.50), ylim=(4.58, -.61), xticks=[-2, -1, 0, 1])
ax.text(-2.24, 1.38, 'Только сравнение со средним', color='#155a84', fontsize=9, va='center')
ax.text(-2.24, 4.03, 'Сравнение и знак одобрения / неодобрения', color='#84370f', fontsize=9, va='center')
ax.title.set(fontweight='bold', color=ink, fontsize=14)
ax.grid(axis='x', alpha=.12)
ax.set_axisbelow(True)
fig.text(.04,.04,'Schultz et al., 2007, рис. 1A. Короткий повторный замер; без интервалов.',color=ink,fontsize=9)
fig.subplots_adjust(left=.24, right=.97, bottom=.19, top=.90)
out = here / 'S-02-fig2-norms.svg'
fig.savefig(out, metadata={'Date': None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',
               encoding='utf-8', newline='\n')