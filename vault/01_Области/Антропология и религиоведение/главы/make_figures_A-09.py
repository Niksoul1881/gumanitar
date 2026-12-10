"""Produce two distinct charts for A-09 from the accompanying Pew tables."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

here = Path(__file__).parent
ink = '#17283b'
def read(filename):
    with (here/filename).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))
regimes = read('A-09-regimes.csv')
wave = read('A-09-rls.csv')
counts = [int(row['count']) for row in regimes]
shares = [int(row['christian_pct']) for row in wave]
assert [r['category'] for r in regimes]==['official','preferred','neither','hostile_or_strict']
assert counts == [43,40,106,10] and sum(counts)==199
assert [(r['wave'],r['mode']) for r in wave] == [('2007','telephone'),('2014','telephone'),('2023–2024','mainly_web_and_paper')]
assert shares == [78,71,62]
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-A09',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
def save(fig, ax, name, footer):
    title=ax.get_title()
    ax.set_title('')
    fig.text(.055,.923,title,color=ink,fontsize=14,fontweight='bold')
    ax.grid(axis='x',alpha=.15)
    ax.set_axisbelow(True)
    fig.text(.045,.037,footer,color=ink,fontsize=9)
    fig.subplots_adjust(left=.32,right=.96,bottom=.22,top=.88)
    out=here/name
    fig.savefig(out,metadata={'Date':None})
    out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',
                   encoding='utf-8',newline='\n')
    plt.close(fig)

fig,ax=plt.subplots(figsize=(7.1,4.35))
bars=ax.barh(range(4),counts,height=.43,color=['#155a84','#99451b','#64748b','#75466f'])
ax.bar_label(bars,labels=[str(n) for n in counts],padding=4,color=ink,fontsize=12)
ax.set_yticks(range(4),['Официальная религия','Предпочитаемая религия',
                       'Ни той ни другой','Жёсткое регулирование\nили противодействие'])
ax.set(title='Отношения государства с религией',
       xlabel='Число стран и территорий',xlim=(0,120),ylim=(3.67,-.67),xticks=[0,20,40,60,80,100,120])
save(fig,ax,'A-09-fig5-state-regimes.svg','Pew, исследование 2017 года. Срез на 2015 год, 199 юрисдикций.')

fig,ax=plt.subplots(figsize=(7.1,3.8))
bars=ax.barh(range(3),shares,height=.43,color=['#155a84','#155a84','#99451b'])
ax.bar_label(bars,labels=[f'{n}%' for n in shares],padding=4,color=ink,fontsize=12)
ax.set_yticks(range(3),['2007 · телефон','2014 · телефон','2023–2024 · в основном\nинтернет и бумага'])
ax.set(title='Христианская самоидентификация в США',
       xlabel='Процент от взрослых в соответствующем замере',xlim=(0,100),ylim=(2.65,-.65),xticks=[0,25,50,75,100])
ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
save(fig,ax,'A-09-fig6-religious-identity.svg','Pew, Religious Landscape Study. Три волны, не ежегодный ряд.')