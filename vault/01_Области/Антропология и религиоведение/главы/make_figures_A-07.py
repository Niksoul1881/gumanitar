"""Plot overall question-level shares in Brenner et al., Table 2."""
from pathlib import Path
import csv
from decimal import Decimal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

here = Path(__file__).parent
ink = '#152539'
with (here/'A-07-affiliation.csv').open(encoding='utf-8', newline='') as stream:
    rows = list(csv.DictReader(stream))
keys = [r['question'] for r in rows]
values = [Decimal(r['overall_pct']) for r in rows]
assert keys == ['filter','list'] and values == [Decimal('71.7'),Decimal('80.2')]
assert values[1]-values[0] == Decimal('8.5')

plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-A07',
                     'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,3.55))
bars=ax.barh([0,1],list(map(float,values)),height=.41,color=['#155a84','#99451b'])
ax.bar_label(bars,labels=[f'{v:.1f}%'.replace('.',',') for v in values],padding=4,color=ink,fontsize=12)
ax.set_yticks([0,1],['Вопрос «да или нет»','Выбор из списка'])
ax.set(title='Как формулировка меняет ответы',xlabel='Доля указавших религиозную принадлежность',
       xlim=(0,100),ylim=(1.68,-.68),xticks=[0,25,50,75,100])
ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
ax.title.set(fontweight='bold',color=ink,fontsize=15)
ax.grid(axis='x',alpha=.15)
ax.set_axisbelow(True)
fig.text(.045,.037,'Brenner et al., таблица 2. Обе очередности, 3 424 участника MTurk.',color=ink,fontsize=9)
fig.subplots_adjust(left=.30,right=.95,bottom=.22,top=.89)
out=here/'A-07-fig4-affiliation.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',
               encoding='utf-8',newline='\n')