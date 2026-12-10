"""Plot the final June 1989 seat allocation from the IPN and Polish Senate archives."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink='#152539'
with (here/'S-17-seats.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
assert [r['chamber'] for r in rows]==['sejm','senate']
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S17',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,3.8))
for i,r in enumerate(rows):
    total=int(r['total_seats'])
    solid=int(r['solidarity_first_round'])+int(r['solidarity_second_round'])
    reserved=int(r['reserved_seats'])
    other=int(r['remaining_open_seats'])
    assert solid+reserved+other==total
    pct=100*solid/total
    ax.barh(i,pct,color='#155a84',height=.42)
    ax.barh(i,100*reserved/total,left=pct,color='#d4dce4',height=.42)
    ax.barh(i,100*other/total,left=pct+100*reserved/total,color='#99451b',height=.42)
    ax.text(pct/2,i,f'{solid} из {total}',ha='center',va='center',color='white',fontsize=12,fontweight='bold')
    if reserved:
        ax.text(pct+(100-pct)/2,i,'299 мест по соглашению',ha='center',va='center',color=ink,fontsize=11)
ax.set_yticks(range(2),['Сейм','Сенат'])
ax.set(title='Места «Солидарности» в 1989 году',xlabel='Доля всех мест каждой палаты',
       xlim=(0,100),ylim=(1.68,-.65),xticks=[0,25,50,75,100],
       xticklabels=['0%','25%','50%','75%','100%'])
ax.title.set(fontweight='bold',color=ink,fontsize=15)
ax.grid(axis='x',alpha=.14)
ax.set_axisbelow(True)
fig.text(.05,.037,'После обоих туров. В Сенате оставшееся одно место получил другой кандидат.',color=ink,fontsize=9.4)
fig.subplots_adjust(left=.16,right=.95,bottom=.22,top=.89)
out=here/'S-17-fig2-seats.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
