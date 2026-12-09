"""Воссоздаёт график X-13 и годовой CSV из сохранённой месячной выгрузки ЕЦБ."""
from collections import defaultdict
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
key=('greece','spain','germany')
years=list(range(2007,2017))
with (root/'X-13-ecb-monthly.csv').open(encoding='utf-8',newline='') as f:
    rows=list(csv.DictReader(f))
assert [r['month'] for r in rows]==[f'{y}-{m:02}' for y in years for m in range(1,13)]
assert [(r['month'],k) for r in rows for k in key if not r[k]]==[('2015-07','greece')]
observations=defaultdict(list)
for row in rows:
    y=int(row['month'][:4])
    for k in key:
        if row[k]:
            observations[(y,k)].append(float(row[k]))
annual=[(y,*(sum(observations[y,k])/len(observations[y,k]) for k in key)) for y in years]
assert [round(x,2) for x in annual[5][1:]]==[22.5,5.85,1.5]
with (root/'X-13-ecb.csv').open('w',encoding='utf-8',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['year',*key])
    writer.writerows((y,*(format(x,'.8f').rstrip('0').rstrip('.') for x in rec)) for y,*rec in annual)
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x13'})
fig,ax=plt.subplots(figsize=(10.5,5.3),facecolor='#f6f0e2')
fig.subplots_adjust(left=.085,right=.97,top=.75,bottom=.18)
ax.set_facecolor('#fffbf3')
for i,(color,label,style) in enumerate(zip(
    ['#8a511f','#316c80','#6c4978'],['Греция','Испания','Германия'],['solid','dashed','dashdot'],
),1):
    ax.plot(years,[r[i] for r in annual],color=color,linewidth=2.7,label=label,linestyle=style)
ax.set(xlim=(2007,2016),ylim=(0,25),xticks=years,yticks=[0,5,10,15,20,25])
ax.grid(axis='y',color='#d9ccad',linewidth=.65)
ax.spines[['top','right']].set_visible(False)
ax.tick_params(colors='#40342b')
fig.text(.087,.91,'Государственные облигации в одной валюте',fontsize=18,color='#2b2420',weight='bold')
fig.text(.087,.849,'Длинные ставки для целей конвергенции, % годовых · средние по месяцам',color='#5d4b3b',fontsize=11)
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.015),ncol=3,frameon=False,fontsize=9)
fig.text(.087,.065,'ЕЦБ, IRS · 2007–2016 · в греческом ряду за 2015 год 11 из 12 месяцев',fontsize=9,color='#5d4b3b')
p=root/'X-13.svg'
fig.savefig(p,format='svg',metadata={'Date':None})
plt.close(fig)
p.write_text('\n'.join(line.rstrip() for line in p.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
