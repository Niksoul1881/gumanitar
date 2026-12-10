"""Reproduce the two S-08 plots from table 2 of the Fed's 2022–2025 SCF report."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S08',
 'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
with (here/'S-08-scf.csv').open(encoding='utf-8-sig',newline='') as stream:
    data={r['income_percentile_group']:r for r in csv.DictReader(stream)}
def frame(title,note):
    fig,ax=plt.subplots(figsize=(7.1,4.35))
    ax.set_title(title,fontsize=15,fontweight='bold',color=ink)
    fig.text(.05,.024,note,fontsize=9.6,color=ink)
    ax.set_axisbelow(True)
    return fig,ax
def save(fig,title,file):
    fig.tight_layout(rect=(0,.06,1,1))
    path=here/file
    fig.savefig(path,facecolor='white',metadata={'Date':None,'Title':title})
    path.write_text('\n'.join(x.rstrip() for x in path.read_text(encoding='utf-8').splitlines())+'\n',
                    encoding='utf-8',newline='\n')
    plt.close(fig)
order=['0-19.9','20-39.9','40-59.9','60-79.9','80-89.9','90-100']
labels=['0–19,9','20–39,9','40–59,9','60–79,9','80–89,9','90–100']
changes=[int(data[k]['median_change_pct']) for k in order]
title='Изменение медианы чистого имущества'
fig,ax=frame(title,'SCF, таблица 2 · перепады между срезами групп, а не траектории одних семей.')
bars=ax.bar(range(6),changes,width=.62,color=[rust if v<0 else blue for v in changes])
ax.bar_label(bars,labels=[f'{v:+d}%' if v else '0%' for v in changes],padding=4,fontsize=10)
ax.axhline(0,color='#586b82',linewidth=1)
ax.set_xticks(range(6),labels)
ax.set(xlabel='Процентиль обычного дохода',ylabel='Изменение, % (2022–2025)',ylim=(-12,39))
ax.grid(axis='y',alpha=.18)
save(fig,title,'S-08.svg')
title='Чистое имущество в 2025 году'
fig,ax=frame(title,'SCF, таблица 2 · выбранные группы обычного дохода · доллары 2025 года.')
order=['0-19.9','40-59.9','90-100']
for i,c,k,desc in [
    (-.14,blue,'median_wealth_2025_k_2025_usd','Медиана'),
    (.14,rust,'mean_wealth_2025_k_2025_usd','Среднее')
]:
    for j,key in enumerate(order):
        ax.plot(float(data[key][k]),j+i,marker='o' if i<0 else 's',linestyle='',color=c,
                label=desc if j==0 else None,markersize=7)
ax.set(xscale='log',xlim=(10,14000),ylim=(2.65,-.65),xlabel='Тысяч долларов, логарифмическая шкала')
ax.set_yticks(range(3),['Нижние 20%','Середина: 40–59,9','Верхние 10%'])
ax.set_xticks([10,100,1000,10000],['10','100','1 000','10 000'])
ax.legend(loc='upper right',frameon=False)
ax.grid(axis='x',alpha=.18)
save(fig,title,'S-08-fig2-wealth.svg')