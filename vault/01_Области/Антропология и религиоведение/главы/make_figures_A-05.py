"""Plot first-round mean choices reported in Wiltermuth & Heath (2009), Study 1."""
from pathlib import Path
import csv
from decimal import Decimal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

here = Path(__file__).parent
ink = '#152539'
with (here/'A-05-synchrony.csv').open(encoding='utf-8', newline='') as stream:
    rows = list(csv.DictReader(stream))
keys = [r['group'] for r in rows]
means = [Decimal(r['mean_choice_round_1']) for r in rows]
assert keys == ['usual_walk', 'in_step'] and means == [Decimal('3.6'),Decimal('5.4')]

plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-A05',
                     'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,3.55))
ax.hlines([0,1],1,7,colors='#dbe3eb',linewidth=2,zorder=1)
ax.scatter(list(map(float,means)),[0,1],s=135,c=['#155a84','#99451b'],zorder=3)
for y, v in enumerate(means):
    ax.annotate(f'{v:.1f}'.replace('.',','),(float(v),y),xytext=(0,12),textcoords='offset points',
                ha='center',color=ink,fontsize=12,fontweight='semibold')
ax.set_yticks([0,1],['Обычная ходьба','Ходьба в ногу'])
ax.set(title='Первый выбор в задаче на координацию',xlabel='Среднее выбранное число, шкала от 1 до 7',
       xlim=(.9,7.1),ylim=(1.61,-.58),xticks=[1,2,3,4,5,6,7])
ax.title.set(fontweight='bold',color=ink,fontsize=14)
ax.grid(axis='x',alpha=.15)
ax.set_axisbelow(True)
fig.text(.045,.037,'Wiltermuth & Heath (2009), Study 1. Средние первого раунда без интервалов.',color=ink,fontsize=9)
fig.subplots_adjust(left=.25,right=.96,bottom=.22,top=.88)
out=here/'A-05-fig4-synchrony.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',
               encoding='utf-8',newline='\n')