"""Plot ITF (2019), p. 50/Figure 27, selected European commuting zones."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink='#152539'
with (here/'S-19-hospitals.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
keys=[r['zone'] for r in rows]
values=[float(r['mean_reachable_hospitals']) for r in rows]
assert keys==['Lisbon','Sofia','Tallinn','Bucharest','Glasgow','Ghent','European_commuting_zones']
assert values==[1,2,5.5,7.7,10,13,8.7]
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S19',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,4.6))
bars=ax.barh(range(6),values[:-1],height=.48,color=['#99451b']*4+['#155a84']*2)
ax.set_yticks(range(6),['Лиссабон','София','Таллин','Бухарест','Глазго','Гент'])
ax.bar_label(bars,labels=[f'{p:g}'.replace('.',',') for p in values[:-1]],padding=4,color=ink,fontsize=12)
ax.axvline(values[-1],linestyle='--',linewidth=1.3,color='#526475')
ax.text(values[-1]+.2,-.55,'Европа: 8,7',color=ink,fontsize=10)
ax.set(title='Больницы в пределах 30 минут',xlabel='Среднее число для жителя, поездка на автомобиле',
       xlim=(0,14.4),ylim=(5.65,-.84),xticks=[0,2,4,6,8,10,12,14])
ax.title.set(fontweight='bold',color=ink,fontsize=15)
ax.grid(axis='x',alpha=.15)
ax.set_axisbelow(True)
fig.text(.05,.037,'Пригородные зоны. Источник: ITF (2019), с. 50 и рисунок 27.',color=ink,fontsize=10)
fig.subplots_adjust(left=.18,right=.96,bottom=.22,top=.89)
out=here/'S-19-fig2-hospitals.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
