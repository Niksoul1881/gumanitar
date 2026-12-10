"""Rebuild H-28's 1911 composition chart from the adjacent Statbel transcription."""
import csv
from decimal import Decimal
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, StrMethodFormatter

here = Path(__file__).parent
rows = list(csv.DictReader((here / 'H-28-congo-exports.csv').open(encoding='utf-8-sig', newline='')))
values = [Decimal(r['francs']) for r in rows]
total = values.pop()
labels = [r['label_ru'] for r in rows[:-1]]
remainder = total - sum(values)
assert total == Decimal('54052426.49') and remainder == Decimal('7274695.49')
values.append(remainder)
labels.append('Прочие товары')
bars = [v / total * 100 for v in values]
assert abs(sum(bars) - Decimal(100)) < Decimal('0.00001')

plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'path','svg.hashsalt':'gumanitar-h28-congo-1911','axes.unicode_minus':False})
paper, ink, muted = '#faf4e9','#132d2b','#3e5a56'
fig, ax = plt.subplots(figsize=(8,4.7),facecolor=paper)
ax.set_facecolor(paper)
fig.subplots_adjust(left=.30,right=.95,top=.75,bottom=.22)
fig.text(.065,.914,'Что вывозили из Бельгийского Конго',fontsize=18,fontweight='bold',color=ink)
fig.text(.065,.844,'1911 · Доля в специальном экспорте по стоимости',fontsize=12,color=muted)
ax.barh(range(len(bars)),[float(v) for v in bars],height=.62,color=['#a2412d','#22655b','#22655b','#22655b','#677875'],zorder=3)
ax.set_yticks(range(len(labels)),labels,fontsize=11,color=ink)
ax.invert_yaxis()
ax.set_xlim(0,75)
ax.xaxis.set_major_locator(MultipleLocator(10))
ax.xaxis.set_major_formatter(StrMethodFormatter('{x:.0f}%'))
ax.tick_params(axis='x',labelsize=9,colors=muted,length=0,pad=7)
ax.tick_params(axis='y',length=0,pad=9)
ax.grid(axis='x',color='#d9d3c7',linewidth=.8,zorder=1)
for spine in ax.spines.values(): spine.set_visible(False)
for i,v in enumerate(bars):
    ss=f'{v:.1f}'.replace('.',',')
    ax.text(float(v)+1.2,i,f'{ss}%',va='center',color=ink,fontsize=11,fontweight='bold')
fig.text(.065,.105,'Итог учёта 54,05 млн франков. «Прочие» — остаток до итога.',fontsize=9.5,color=muted)
fig.text(.065,.055,'Бельгийский статистический ежегодник за 1912 год, с. XC.',fontsize=9.5,color=muted)
out=here/'H-28-fig3-congo-exports.svg'
fig.savefig(out,format='svg',facecolor=paper,metadata={'Title':'Специальный экспорт Бельгийского Конго, 1911','Date':None,'Description':'Доли товаров по стоимости, по данным Annuaire statistique 1912, с. XC.'})
out.write_text('\n'.join(x.rstrip() for x in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
print(f'{bars[0]:.4f}% ; остаток {remainder}')
