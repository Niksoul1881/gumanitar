"""Plot the early continuation outcome in table 2 of Burger (2009)."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink='#152539'
with (here/'S-15-continuation.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
keys=[r['condition'] for r in rows]
counts=[(int(r['continued']),int(r['total'])) for r in rows]
assert keys==['milgram_5','burger_base','burger_modeled_refusal'] and counts==[(33,40),(28,40),(19,30)]
pct=[100*a/b for a,b in counts]
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S15',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,3.8))
ax.barh(range(3),pct,height=.48,color=['#64748b','#155a84','#99451b'])
ax.set_yticks(range(3),['Милгрэм, вариант № 5','Бёргер, основной','Бёргер, пример отказа'])
for i,v in enumerate(pct):
    a,b=counts[i]
    ax.annotate(f'{a}/{b} · {v:.1f}%'.replace('.',','),(v,i),xytext=(5,0),textcoords='offset points',va='center',color=ink,fontsize=11)
ax.set_axisbelow(True)
ax.grid(axis='x',alpha=.15)
ax.set(title='Кто продолжил на раннем этапе',xlabel='Доля участников, %',
       xlim=(0,114),ylim=(2.65,-.65),xticks=[0,25,50,75,100])
ax.title.set(fontweight='bold',color=ink,fontsize=14)
fig.text(.05,.037,'Бёргер, 2009, таблица 2. Сравнение на общем раннем этапе.',color=ink,fontsize=10)
fig.subplots_adjust(left=.30,right=.97,bottom=.22,top=.89)
out=here/'S-15-fig2-continuation.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
