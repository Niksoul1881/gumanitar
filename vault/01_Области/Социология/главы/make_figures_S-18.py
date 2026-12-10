"""Plot five 2025 trust measures from the 2026 OECD report, chapter 1."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink='#152539'
with (here/'S-18-trust.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
keys=[r['institution'] for r in rows]
values=[int(r['high_or_moderately_high_pct']) for r in rows]
assert keys==['police','courts','local_government','national_civil_service','national_government']
assert values==[63,54,46,45,40]
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S18',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,4.2))
bars=ax.barh(range(5),values,height=.47,color=['#155a84']*4+['#99451b'])
ax.set_yticks(range(5),['Полиция','Судебная система','Местная власть',
                         'Нац. госслужба','Нац. правительство'])
ax.bar_label(bars,labels=[f'{p}%' for p in values],padding=4,color=ink,fontsize=12)
ax.set(title='Доверие к разным институтам',xlabel='Доля ответов от 6 до 10',
       xlim=(0,100),ylim=(4.65,-.65),xticks=[0,25,50,75,100],
       xticklabels=['0%','25%','50%','75%','100%'])
ax.title.set(fontweight='bold',color=ink,fontsize=15)
ax.grid(axis='x',alpha=.15)
ax.set_axisbelow(True)
fig.text(.05,.037,'ОЭСР, опрос 2025 года. Среднее страновых долей.',color=ink,fontsize=10)
fig.subplots_adjust(left=.25,right=.96,bottom=.22,top=.89)
out=here/'S-18-fig2-trust.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
