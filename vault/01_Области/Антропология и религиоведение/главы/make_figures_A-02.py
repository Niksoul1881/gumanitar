"""Plot the two non-overlapping groups reported by Geertz for 57 observed matches."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

here = Path(__file__).parent
ink = '#152539'
with (here/'A-02-observed.csv').open(encoding='utf-8', newline='') as stream:
    rows = list(csv.DictReader(stream))
keys = [r['group'] for r in rows]
counts = [(int(r['favorite_wins']), int(r['matches'])) for r in rows]
assert keys == ['higher_center_bet', 'lower_center_bet']
assert counts == [(12, 23), (21, 34)] and sum(n for _, n in counts)==57
shares=[wins/n for wins,n in counts]
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-A02',
                     'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,3.55))
bars=ax.barh([0,1],shares,height=.39,color=['#155a84','#99451b'])
ax.axvline(.5,linestyle='--',linewidth=1.1,color=ink)
ax.bar_label(bars,labels=[f'{w}/{n} · {q:.1%}'.replace('.',',') for (w,n),q in zip(counts,shares)],
             padding=4,color=ink,fontsize=11)
ax.set_yticks([0,1],['Более высокая\nцентральная ставка','Остальные\nматчи'])
ax.set(title='Как часто выигрывал фаворит',xlabel='Доля побед среди наблюдавшихся матчей',
       xlim=(0,1),ylim=(1.65,-.65),xticks=[0,.25,.5,.75,1])
ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
ax.title.set(fontweight='bold',color=ink,fontsize=15)
ax.grid(axis='x',alpha=.15)
ax.set_axisbelow(True)
fig.text(.045,.037,'Geertz. «Deep Play», с. 69 в переиздании 2005 года. Без интервалов.',color=ink,fontsize=9)
fig.subplots_adjust(left=.26,right=.96,bottom=.22,top=.89)
out=here/'A-02-fig4-observed.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',
               encoding='utf-8',newline='\n')