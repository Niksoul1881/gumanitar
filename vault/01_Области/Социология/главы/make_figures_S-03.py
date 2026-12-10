"""Reproduce the teaching figure from the counts used in S-03."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S03',
 'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(6.3,4.0))
correct=[8,8]
total=[20,12]
x=[0,1]
ax.bar(x,correct,color='#155a84',width=.54,label='Верно')
ax.bar(x,[n-c for n,c in zip(total,correct)],bottom=correct,color='#c67d52',width=.54,label='Неверно')
for i,c,n in zip(x,correct,total):
    ax.text(i,n+.7,f'{c} из {n} · {c/n:.0%}',ha='center',color='#152539',fontweight='bold',fontsize=12)
ax.set_xticks(x,['Первый день','Через месяц'])
ax.set(ylim=(0,26),title='Восемь верных ответов в обеих группах',ylabel='Наблюдаемые участники')
ax.title.set_weight('bold')
ax.legend(loc='upper right',frameon=False)
ax.set_axisbelow(True)
ax.grid(axis='y',alpha=.2)
fig.text(.05,.022,'Учебный пример. Через месяц восемь человек не наблюдаются.',fontsize=10,color='#34465c')
fig.tight_layout(rect=(0,.06,1,1))
p=Path(__file__).with_name('S-03-fig1-selection.svg')
fig.savefig(p,facecolor='white',metadata={'Date':None,'Title':'Как изменился знаменатель'})
p.write_text('\n'.join(x.rstrip() for x in p.read_text(encoding='utf-8').splitlines())+'\n',
             encoding='utf-8',newline='\n')
