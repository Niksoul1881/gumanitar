from csv import DictReader
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

p = Path(__file__).resolve().parent
rows = list(DictReader((p / 'H-04-corn-stocks.csv').open(encoding='utf-8', newline='')))
x = range(len(rows))
on = [int(r['on_farm_t']) / 1e6 for r in rows]
off = [int(r['off_farm_t']) / 1e6 for r in rows]
total = [int(r['total_t']) / 1e6 for r in rows]
assert all(abs(a+b-t)<1e-8 for a,b,t in zip(on,off,total))
fig, ax = plt.subplots(figsize=(8.5, 4.65))
fig.patch.set_facecolor('#faf6ec')
ax.set_facecolor('#faf6ec')
ax.bar(x, on, 0.62, color='#17645d', label='На фермах', zorder=3)
ax.bar(x, off, 0.62, bottom=on, color='#c88a3a', label='Вне ферм', zorder=3)
for i, t in zip(x, total):
    ax.text(i, t+7, f'{t:.1f}'.replace('.', ','), ha='center', color='#27231e', fontsize=10)
ax.set_xticks(list(x), ['01.03.24','01.06.24','01.09.24','01.12.24','01.03.25'])
ax.set_ylim(0,350)
ax.set_ylabel('Млн метрических тонн', labelpad=10)
ax.yaxis.set_major_locator(MultipleLocator(50))
ax.grid(axis='y', color='#ded5c5', linewidth=.65, zorder=0)
ax.spines[['top','right','left']].set_visible(False)
ax.spines['bottom'].set_color('#76695a')
ax.tick_params(axis='both', length=0, pad=7, colors='#282722')
fig.suptitle('Запас кукурузы в США на пять отчётных дат', fontsize=17, color='#24211c', x=.1, y=.96, ha='left')
ax.legend(loc='upper left', frameon=False, bbox_to_anchor=(-.01,1.1), fontsize=10, ncol=2)
fig.subplots_adjust(left=.1, right=.97, top=.78, bottom=.16)
fig.text(.1,.025,'USDA NASS, Grain Stocks, 31.03.2025, стр. 5. Высота столбца — весь запас.',color='#53493d',fontsize=8)
plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['svg.hashsalt'] = 'gumanitar-h04-stock'
target = p / 'H-04-fig6-corn-stocks.svg'
fig.savefig(target, metadata={'Date':None,'Title':'Запасы кукурузы на фермах и вне ферм'})
target.write_text('\n'.join(line.rstrip() for line in target.read_text(encoding='utf-8').splitlines()) + '\n', encoding='utf-8', newline='\n')
