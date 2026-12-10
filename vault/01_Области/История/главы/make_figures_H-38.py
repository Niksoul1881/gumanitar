"""Reproduce the two sourced figures of H-38. Requires Matplotlib."""
import csv
from datetime import date
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
plt.rcParams.update(dict([
    ('font.family','DejaVu Sans'),('svg.hashsalt','gumanitar-H38'),
    ('axes.spines.top',False),('axes.spines.right',False),
    ('axes.labelcolor','#203a52'),('xtick.color','#203a52'),('ytick.color','#203a52')
]))
def frame(title,note,ylabel):
    fig,ax=plt.subplots(figsize=(7.1,4.2))
    ax.set_title(title,loc='left',fontsize=16,pad=14,color=ink,fontweight='bold')
    ax.set_ylabel(ylabel,fontsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis='y',alpha=.2)
    fig.text(.045,.018,note,fontsize=10,color='#374a60')
    return fig,ax
def save(fig,path,title):
    fig.tight_layout(rect=(0,.06,1,1))
    path=here/path
    fig.savefig(path,facecolor='#fff',metadata={'Date':None,'Title':title})
    path.write_text('\n'.join(x.rstrip() for x in path.read_text(encoding='utf-8').splitlines())+'\n',
                    encoding='utf-8',newline='\n')
    plt.close(fig)
title='UNAMIR: решение и развёртывание'
fig,ax=frame(title,'ООН · доклад S/1994/728 · максимум не равен фактическому составу','Человек')
bars=ax.bar([0,1,2],[270,5500,503],color=['#e1ebf2','#e1ebf2',blue],edgecolor=blue,width=.53)
ax.bar_label(bars,labels=['270','до 5 500','503'],padding=5,fontweight='bold',color=ink)
ax.set_xticks([0,1,2],['21 апреля\nРешение','17 мая\nРазрешённый максимум','18 июня\nФактический состав'])
ax.set_ylim(0,6300)
save(fig,'H-38-fig3-unamir.svg',title)

with (here/'H-38-paper.csv').open(encoding='utf-8-sig',newline='') as stream:
    series=[(date.fromisoformat(r['date']),float(r['financial_commercial_paper_outstanding_billions_usd_sa'])) for r in csv.DictReader(stream)]
x,y=zip(*series)
title='Финансовые коммерческие бумаги, 2008'
fig,ax=frame(title,'ФРС / FRED FINCP · запас на конец среды, сезонная корректировка','Млрд долларов')
ax.plot(x,y,'o-',markersize=3.1,linewidth=2.3,color=blue)
ax.axvline(date(2008,10,27),color=rust,linestyle='--',linewidth=1.5)
ax.annotate('27 октября\nСтарт покупок CPFF',(date(2008,10,27),862),ha='left',
            xytext=(5,0),textcoords='offset points',color=rust,fontsize=10)
ax.set_xticks([date(2008,k,1) for k in range(7,13)],['июль','авг.','сент.','окт.','нояб.','дек.'])
ax.set_ylim(480,918)
for time,label,offset in [(date(2008,9,10),'816,9',(0,8)),(date(2008,10,22),'558,8',(-8,-16))]:
    ax.annotate(label,(time,y[x.index(time)]),xytext=offset,textcoords='offset points',
                ha='center',color=blue,fontweight='bold')
save(fig,'H-38-fig4-paper.svg',title)
