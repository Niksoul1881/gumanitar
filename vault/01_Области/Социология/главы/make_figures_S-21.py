"""Plot the headline GAO-18-258 school suspension composition comparison."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink='#152539'
with (here/'S-21-school.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
keys=[r['group'] for r in rows]
enrollment=[float(r['enrolled_pct']) for r in rows]
suspended=[float(r['suspended_pct']) for r in rows]
rounded=[r['rounded_suspended']=='true' for r in rows]
assert keys==['black_students','boys','students_with_disabilities']
assert enrollment==[15.5,51.4,11.7] and suspended==[39,69.7,25]
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S21',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,4.0))
y=[0,1.05,2.1]
a=ax.barh([i-.16 for i in y],enrollment,height=.29,color='#155a84',label='Среди всех учащихся')
b=ax.barh([i+.16 for i in y],suspended,height=.29,color='#99451b',label='Среди отстранённых')
def lab(p): return f'{p:g}'.replace('.',',')+'%'
ax.bar_label(a,labels=[lab(v) for v in enrollment],padding=4,color=ink,fontsize=10)
ax.bar_label(b,labels=[('≈' if roundoff else '')+lab(v) for v,roundoff in zip(suspended,rounded)],padding=4,color=ink,fontsize=10)
ax.set_yticks(y,['Чернокожие\nучащиеся','Мальчики','Ученики\nс инвалидностью'])
ax.set(title='Состав учащихся и отстранённых',xlabel='Доля в каждой совокупности',
       xlim=(0,82),ylim=(2.65,-.55),xticks=[0,20,40,60,80],xticklabels=['0%','20%','40%','60%','80%'])
ax.title.set(fontweight='bold',color=ink,fontsize=14)
ax.grid(axis='x',alpha=.15)
ax.set_axisbelow(True)
fig.legend(loc='upper center',bbox_to_anchor=(.56,.97),frameon=False,ncol=2,fontsize=10)
fig.text(.05,.037,'GAO-18-258, государственные школы США, 2013/14. Группы пересекаются.',color=ink,fontsize=9.4)
fig.subplots_adjust(left=.24,right=.96,bottom=.22,top=.78)
out=here/'S-21-fig2-school.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
