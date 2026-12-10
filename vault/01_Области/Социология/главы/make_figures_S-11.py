"""Build the S-11 figures from BLS 2023 Chart 1 and Kleven et al. Figure 1."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S11',
 'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
def read(name):
    with (here/f'S-11-{name}.csv').open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))

series=read('bls')
years=[int(r['year']) for r in series]
pcts=[float(r['ratio_pct']) for r in series]
assert years==list(range(1979,2024)) and (pcts[0],pcts[-1])==(62.3,83.6)
fig,ax=plt.subplots(figsize=(7.1,4.35))
ax.plot(years,pcts,color=blue,lw=2.7)
ax.scatter([1979,2023],[62.3,83.6],color=blue,s=32,zorder=3)
ax.annotate('62,3%',(1979,62.3),xytext=(8,8),textcoords='offset points',color=ink,fontsize=12)
ax.annotate('83,6%',(2023,83.6),xytext=(-42,10),textcoords='offset points',color=ink,fontsize=12)
ax.set(title='Недельные заработки в США',xlim=(1978,2024),ylim=(58,91),
       xticks=[1979,1990,2000,2010,2023],yticks=[60,70,80,90],
       ylabel='Медиана женщин / медиана мужчин')
ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
ax.title.set(fontweight='bold',color=ink,fontsize=16)
ax.grid(axis='y',alpha=.18)
fig.text(.06,.035,'Источник: BLS, отчёт за 2023 год, график 1. Полная занятость.',color=ink,fontsize=10)
fig.subplots_adjust(left=.16,right=.97,bottom=.17,top=.89)
fig.savefig(here/'S-11.svg',metadata={'Date':None})
plt.close(fig)

series=read('denmark')
assert [r['outcome'] for r in series]==['earnings','hours','participation','wage_rate']
assert [r['conditional_on_participation'] for r in series]==['false','true','false','true']
vals=[float(r['long_run_penalty_pct']) for r in series]
fig,ax=plt.subplots(figsize=(7.1,4.35))
bars=ax.barh(range(4),vals,height=.53,color=[blue,rust,blue,rust])
ax.bar_label(bars,labels=[f'{v:.1f}%'.replace('.',',') for v in vals],padding=4,color=ink,fontsize=11)
ax.set_yticks(range(4),['Заработок','Часы работы*','Участие в работе','Часовая ставка*'])
ax.invert_yaxis()
ax.set(title='Дания: спустя 10 лет',xlim=(0,23),xticks=[0,5,10,15,20],
       xlabel='Долгосрочная оценка после первого рождения')
ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
ax.title.set(fontweight='bold',color=ink,fontsize=16)
ax.set_axisbelow(True)
ax.grid(axis='x',alpha=.18)
fig.text(.05,.037,'* Среди участвующих. Оценки не складываются. Kleven et al., рис. 1.',color=ink,fontsize=10)
fig.subplots_adjust(left=.23,right=.97,bottom=.21,top=.89)
fig.savefig(here/'S-11-fig2-denmark.svg',metadata={'Date':None})
plt.close(fig)

# Matplotlib emits spaces before path-data line breaks. Normalize without
# changing the SVG geometry, so regenerated files pass git diff --check.
for filename in ('S-11.svg','S-11-fig2-denmark.svg'):
    svg=here/filename
    raw=svg.read_text(encoding='utf-8')
    svg.write_text('\n'.join(line.rstrip() for line in raw.splitlines())+'\n',
                   encoding='utf-8',newline='\n')