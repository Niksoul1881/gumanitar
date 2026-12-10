"""Reproduce the three H-39 graphs from the adjacent agency CSVs."""
import csv
from datetime import date
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
plt.rcParams.update(dict([
    ('font.family','DejaVu Sans'),('svg.hashsalt','gumanitar-H39'),
    ('axes.spines.top',False),('axes.spines.right',False),
    ('axes.labelcolor','#203a52'),('xtick.color','#203a52'),('ytick.color','#203a52')
]))
def read(id):
    with (here/f'H-39-{id}.csv').open(encoding='utf-8-sig',newline='') as stream:
        return {date.fromisoformat(r['observation_date']):float(r[id]) for r in csv.DictReader(stream)}
def frame(title,note,ylabel):
    fig,ax=plt.subplots(figsize=(7.1,4.2))
    ax.set_title(title,loc='left',fontsize=16,pad=14,color=ink,fontweight='bold')
    ax.set_ylabel(ylabel,fontsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis='y',alpha=.2)
    ax.axvspan(date(2007,12,1),date(2009,6,30),color='#e3ecf4',zorder=0)
    ax.set_xticks([date(k,1,1) for k in (2007,2009,2011,2013,2014)],['2007','2009','2011','2013','2014'])
    ax.set_xlim(date(2006,11,1),date(2015,2,1))
    fig.text(.045,.018,note,fontsize=10,color='#374a60')
    return fig,ax
def save(fig,path,title):
    fig.tight_layout(rect=(0,.06,1,1))
    path=here/path
    fig.savefig(path,facecolor='#fff',metadata={'Date':None,'Title':title})
    path.write_text('\n'.join(x.rstrip() for x in path.read_text(encoding='utf-8').splitlines())+'\n',
                    encoding='utf-8',newline='\n')
    plt.close(fig)
def line(ax,data):
    ax.plot(list(data),list(data.values()),linewidth=2.35,color=blue,zorder=3)
def mark(ax,data,day,txt,offset):
    val=data[day]
    ax.scatter(day,val,color=rust,s=26,zorder=5)
    ax.annotate(txt,(day,val),xytext=offset,textcoords='offset points',ha='center',color=rust,fontweight='bold')
title='Безработица выросла после дна рецессии'
data=read('UNRATE')
fig,ax=frame(title,'BLS / FRED UNRATE · голубая область: датировка NBER','% рабочей силы')
line(ax,data)
ax.set_ylim(3,11.4)
mark(ax,data,date(2007,12,1),'5,0%',(-14,8))
mark(ax,data,date(2009,6,1),'9,5%',(-20,9))
mark(ax,data,date(2009,10,1),'10,0%',(19,12))
save(fig,'H-39.svg',title)

title='Рабочих мест стало больше не сразу'
data={k:v/1000 for k,v in read('PAYEMS').items()}
fig,ax=frame(title,'BLS / FRED PAYEMS · голубая область: датировка NBER','Млн рабочих мест')
line(ax,data)
ax.set_ylim(126,144)
ax.axhline(data[date(2007,12,1)],color='#566c80',linestyle='--',linewidth=1)
mark(ax,data,date(2007,12,1),'Дек. 2007',(4,10))
mark(ax,data,date(2010,2,1),'Фев. 2010',(0,-17))
mark(ax,data,date(2014,5,1),'Май 2014',(-15,10))
save(fig,'H-39-fig2-payroll.svg',title)

title='Реальный ВВП вернулся к базе раньше'
raw=read('GDPC1')
data={k:100*v/raw[date(2007,10,1)] for k,v in raw.items()}
fig,ax=frame(title,'BEA / FRED GDPC1 · голубая область: датировка NBER','Индекс · IV кв. 2007 = 100')
line(ax,data)
ax.set_ylim(93,113)
ax.axhline(100,color='#566c80',linestyle='--',linewidth=1)
mark(ax,data,date(2010,10,1),'IV кв. 2010',(0,-16))
save(fig,'H-39-fig3-gdp.svg',title)
