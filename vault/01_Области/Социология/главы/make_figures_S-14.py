"""Plot the two team-level correlations reported in Edmondson (1999), table 2."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink='#152539'
with (here/'S-14-safety.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
values=[float(row['correlation']) for row in rows]
assert [row['source_of_learning_rating'] for row in rows]==['team_members','external_observers']
assert values==[.80,.60] and all(row['unit']=='team' for row in rows)
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S14',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,3.8))
ax.barh([0,1],values,height=.40,color=['#155a84','#99451b'])
ax.set_yticks([0,1],['Самооценка команды','Оценка наблюдателей'])
for i,v in enumerate(values):
    ax.annotate(f'{v:.2f}'.replace('.',','),(v,i),xytext=(5,0),textcoords='offset points',va='center',color=ink,fontsize=12)
ax.axvline(0,color='#586b82',linewidth=1,zorder=0)
ax.grid(axis='x',alpha=.15)
ax.set_axisbelow(True)
ax.set(title='Безопасность и обучение в команде',xlabel='Коэффициент корреляции',
       xlim=(-1,1.04),ylim=(1.65,-.65),xticks=[-1,-.5,0,.5,1],
       xticklabels=['−1','−0,5','0','0,5','1'])
ax.title.set(fontweight='bold',color=ink,fontsize=14)
fig.text(.05,.037,'Эдмондсон, 1999, таблица 2. Связь между командами, не эффект.',color=ink,fontsize=10)
fig.subplots_adjust(left=.30,right=.95,bottom=.22,top=.89)
out=here/'S-14-fig2-safety.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
