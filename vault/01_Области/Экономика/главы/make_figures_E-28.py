"""Reproduce the three E-28 figures. Requires matplotlib and adjacent CSVs."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

here=Path(__file__).parent
ink,blue,rust,green='#152539','#155a84','#99451b','#4a6342'
plt.rcParams.update(dict([
    ('font.family','DejaVu Sans'),('svg.hashsalt','gumanitar-E28'),
    ('axes.spines.top',False),('axes.spines.right',False),
    ('axes.labelcolor','#203a52'),('xtick.color','#203a52'),('ytick.color','#203a52')
]))
def read(name):
    with (here/f'E-28-{name}.csv').open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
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
def plot_index(ax,x,v,index_base,low):
    ratios=[100*y/index_base for y in v]
    ax.plot(x,ratios,'o-',markersize=4,linewidth=2.3,color=blue,zorder=3)
    ax.axhline(100,linestyle='--',linewidth=1,color='#526981')
    ax.scatter(x[low],ratios[low],s=38,color=rust,zorder=5)
    ax.annotate(f'{ratios[low]:.1f}'.replace('.',','),(x[low],ratios[low]),
                xytext=(0,-16),textcoords='offset points',ha='center',color=rust,fontweight='bold')

title='США: реальный ВВП, 1929–1939'
a=read('depression')
x=[int(r['year']) for r in a]
v=[float(r['us_real_gdp_billions_chained_2017_dollars']) for r in a]
fig,ax=frame(title,'BEA / FRED GDPCA · годовые уровни с базой 1929 года','Индекс · 1929 = 100')
plot_index(ax,x,v,v[0],x.index(1933))
ax.set(xticks=x[::2],ylim=(65,116))
save(fig,'E-28.svg',title)

title='Азиатский кризис: три разные траектории'
a=read('asia')
fig,ax=frame(title,'МВФ, 2003 · табл. 3.1 · историческая редакция','Годовой темп реального ВВП, %')
for i,(year,c) in enumerate([(1997,'#7190a6'),(1998,rust),(1999,green)]):
    vals=[float(r[f'real_gdp_growth_{year}_pct']) for r in a]
    bars=ax.bar([j+(i-1)*.23 for j in range(len(a))],vals,width=.21,color=c,label=str(year))
    if year==1998:
        ax.bar_label(bars,labels=[f'{v:.1f}'.replace('-','−').replace('.',',') for v in vals],padding=4,color=rust)
ax.axhline(0,color='#526981',linewidth=.9)
ax.set_xticks(range(len(a)),['Индонезия','Таиланд','Респ. Корея'])
ax.set_ylim(-17,15)
ax.legend(loc='upper left',ncols=3,frameon=False)
save(fig,'E-28-fig2-asia.svg',title)

title='США: квартальные уровни вокруг 2020 года'
a=read('covid')
v=[float(r['real_gdp_billions_chained_2017_dollars_saar']) for r in a]
fig,ax=frame(title,'BEA / FRED GDPC1 · уровень, а не темп в годовом пересчёте','Индекс · IV кв. 2019 = 100')
x=list(range(len(a)))
plot_index(ax,x,v,v[0],2)
chosen=[0,2,4,6,7]
ax.set_xticks(chosen,[f'{a[i]["quarter"][5:]}\n{a[i]["quarter"][:4]}'.replace('Q1','I кв.').replace('Q2','II кв.').replace('Q3','III кв.').replace('Q4','IV кв.') for i in chosen])
ax.set_ylim(87.5,105)
save(fig,'E-28-fig3-covid.svg',title)
