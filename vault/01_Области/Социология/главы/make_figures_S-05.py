"""Reproduce the historical and time-use figures in S-05 from adjacent CSV files."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S05',
 'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
def rows(name):
    with (here/f'S-05-{name}.csv').open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
def frame(title,axis,note):
    fig,ax=plt.subplots(figsize=(7.1,4.15))
    ax.set(title=title,ylabel=axis)
    ax.title.set(fontweight='bold',color=ink,fontsize=15)
    ax.set_axisbelow(True)
    ax.grid(axis='y',alpha=.2)
    fig.text(.05,.024,note,fontsize=9.6,color=ink)
    return fig,ax
def save(fig,title,file):
    fig.tight_layout(rect=(0,.06,1,1))
    path=here/file
    fig.savefig(path,facecolor='white',metadata={'Date':None,'Title':title})
    path.write_text('\n'.join(x.rstrip() for x in path.read_text(encoding='utf-8').splitlines())+'\n',
                    encoding='utf-8',newline='\n')
    plt.close(fig)
def fmt(val,d=1):
    return f'{val:.{d}f}'.replace('.',',')
a=rows('census')
years=[int(r['year']) for r in a]
totals=[float(r['one_person_pct_of_all_households']) for r in a]
title='США: домохозяйства из одного человека'
fig,ax=frame(title,'% всех домохозяйств','Переписи США, рис. 4. В 1940 и 1950 гг. без Аляски и Гавайев.')
ax.plot(years,totals,'o-',color=blue,linewidth=2,markersize=4)
ax.set(xticks=years,ylim=(0,35))
for yr in (1960,1970,1980,2020):
    y=totals[years.index(yr)]
    ax.annotate(fmt(y)+'%',(yr,y),xytext=(0,9),textcoords='offset points',ha='center',color=ink)
save(fig,title,'S-05.svg')
b=[r for r in a if int(r['year']) in (2010,2020)]
title='Два вклада с разной динамикой'
fig,ax=frame(title,'% всех домохозяйств','Переписи США, рис. 4. Знаменатель — все домохозяйства в каждом году.')
for delta,col,lab,c in [
    (-.18,'one_person_aged_15_64_pct_of_all','Один жилец 15–64 лет',blue),
    (.18,'one_person_aged_65_plus_pct_of_all','Один жилец 65+ лет',rust)
]:
    vals=[float(r[col]) for r in b]
    bars=ax.bar([delta,1+delta],vals,.32,label=lab,color=c)
    ax.bar_label(bars,labels=[fmt(v)+'%' for v in vals],padding=4)
ax.set(xticks=[0,1],xticklabels=['2010','2020'],ylim=(0,24))
ax.legend(ncols=2,loc='upper center',frameon=False)
save(fig,title,'S-05-fig2-age.svg')
b=rows('time')
title='Время на бытовые дела в день'
fig,ax=frame(title,'Часов в среднем','США · BLS, ATUS 2024, таблица 1 · основная деятельность.')
for delta,col,lab,c in [
    (-.18,'average_hours_per_day_all','Все',blue),
    (.18,'average_hours_per_day_among_participants','Участвовали в этот день',rust)
]:
    vals=[float(r[col]) for r in b]
    bars=ax.bar([delta,1+delta],vals,.32,label=lab,color=c)
    ax.bar_label(bars,labels=[fmt(v,2) for v in vals],padding=4)
ax.set(xticks=[0,1],xticklabels=['Мужчины','Женщины'],ylim=(0,3.8))
ax.legend(ncols=2,loc='upper center',frameon=False)
save(fig,title,'S-05-fig3-time.svg')