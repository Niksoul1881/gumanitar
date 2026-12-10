"""Reproduce the WDI charts in E-29 from the adjacent historical snapshot."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
plt.rcParams.update(dict([
    ('font.family','DejaVu Sans'),('svg.hashsalt','gumanitar-E29'),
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
def label(ax,x,y,txt,offset):
    ax.annotate(txt,(x,y),xytext=offset,textcoords='offset points',ha='center',color=rust,fontweight='bold')
def read(series):
    with (here/f'E-29-{series}.csv').open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
a=read('wdi')
x=[int(r['year']) for r in a]
v=[float(r['gdp_growth_annual_pct']) for r in a]
title='Годовые темпы реального ВВП России'
fig,ax=frame(title,'Всемирный банк · WDI · 1990–2009','Изменение к предыдущему году, %')
ax.bar(x,v,width=.7,color=[blue if n>=0 else '#ae6949' for n in v])
ax.axhline(0,color='#536983',linewidth=1)
ax.set(xticks=[1990,1992,1995,1998,2000,2003,2006,2009],ylim=(-18,13.5))
for y in (1992,1998,2000,2009):
    val=v[x.index(y)]
    label(ax,y,val,('+' if val>0 else '')+f'{val:.1f}'.replace('.',',').replace('-','−'),(0,7 if val>0 else -15))
save(fig,'E-29.svg',title)

a=read('levels')
x=[int(r['year']) for r in a]
v=[float(r['real_gdp_constant_2015_usd']) for r in a]
levels=[100*val/v[0] for val in v]
title='Рост возобновился раньше возврата к базе'
fig,ax=frame(title,'Всемирный банк · WDI · индекс уровня реального ВВП','Индекс · 1990 = 100')
ax.plot(x,levels,'o-',markersize=3.7,linewidth=2.25,color=blue)
ax.axhline(100,color='#536983',linestyle='--',linewidth=1)
ax.set(xticks=[1990,1992,1995,1998,2000,2003,2007,2009],ylim=(47,118))
for y,offset in [(1998,(0,-17)),(2000,(0,9)),(2007,(-1,11))]:
    val=levels[x.index(y)]
    label(ax,y,val,f'{val:.1f}'.replace('.',','),offset)
save(fig,'E-29-fig4-level.svg',title)

points=[(int(r['year']),float(r['cpi_inflation_annual_pct'])) for r in read('inflation')]
xx,vv=zip(*points)
title='Инфляция замедлялась с перебоями'
fig,ax=frame(title,'Всемирный банк · WDI · пропуски до 1993 года не заполнены','Годовая инфляция, %')
ax.plot(xx,vv,'o-',markersize=4,linewidth=2.25,color=blue)
ax.set_yscale('log')
ax.set_yticks([10,20,50,100,200,500,1000],['10','20','50','100','200','500','1000'])
ax.set(xticks=[1993,1995,1997,1999,2002,2005,2009],ylim=(7,1500))
for y,offset in [(1993,(13,7)),(1997,(0,9)),(1999,(3,10))]:
    val=vv[xx.index(y)]
    label(ax,y,val,f'{val:.1f}%'.replace('.',','),offset)
save(fig,'E-29-fig2-cpi.svg',title)
