"""Plot store-level intent-to-treat estimates reported by Kesavan et al. (2022)."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink='#152539'
with (here/'S-01-scheduling.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
keys=[r['measure'] for r in rows]
effects=[float(r['estimated_effect_pct']) for r in rows]
assert keys==['store_sales','labor_productivity'] and effects==[3.3,5.1]
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S01',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,3.55))
bars=ax.barh([0,1],effects,height=.42,color=['#155a84','#99451b'])
ax.set_yticks([0,1],['Продажи','Продажи\nна час труда'])
ax.bar_label(bars,labels=[f'+{v:.1f}%'.replace('.',',') for v in effects],padding=4,color=ink,fontsize=12)
ax.set(title='Эксперимент с графиками работы',xlabel='Оценка относительного изменения',
       xlim=(0,6.1),ylim=(1.65,-.65),xticks=[0,1,2,3,4,5,6],
       xticklabels=['0%','1%','2%','3%','4%','5%','6%'])
ax.title.set(fontweight='bold',color=ink,fontsize=15)
ax.grid(axis='x',alpha=.15)
ax.set_axisbelow(True)
fig.text(.05,.037,'Kesavan et al., 2022. Оценки по назначенному условию.',color=ink,fontsize=10)
fig.subplots_adjust(left=.19,right=.96,bottom=.22,top=.89)
out=here/'S-01-fig7-scheduling.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
