"""Reproduce the four historical E-30 graphs from the adjacent CSVs."""
import csv
from datetime import date
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink,blue,rust,green='#152539','#155a84','#99451b','#4a6342'
plt.rcParams.update(dict([
    ('font.family','DejaVu Sans'),('svg.hashsalt','gumanitar-E30'),
    ('axes.spines.top',False),('axes.spines.right',False),
    ('axes.labelcolor','#203a52'),('xtick.color','#203a52'),('ytick.color','#203a52')
]))
def read(name):
    with (here/f'E-30-{name}.csv').open(encoding='utf-8-sig',newline='') as stream:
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
def label(ax,x,y,txt,offset):
    ax.annotate(txt,(x,y),xytext=offset,textcoords='offset points',ha='center',color=rust,fontweight='bold')
a=read('eia')
x=[int(r['year']) for r in a]
v=[float(r['brent_usd_per_barrel']) for r in a]
title='Brent: годовая спотовая цена'
fig,ax=frame(title,'EIA · Europe Brent Spot Price FOB · 2019–2024','Долларов за баррель')
ax.bar(x,v,width=.58,color=[rust if k in (2020,2022) else blue for k in x])
ax.set(xticks=x,ylim=(0,120))
for k in (2020,2022):
    val=v[x.index(k)]
    label(ax,k,val,f'{val:.2f}'.replace('.',','),(0,7))
save(fig,'E-30.svg',title)

a=read('prices')
x=[int(r['year']) for r in a]
title='Brent, Dubai и WTI в одной таблице'
fig,ax=frame(title,'Всемирный банк · Pink Sheet · годовые номинальные ориентиры','Долларов за баррель')
for key,c,style,desc in [
    ('brent_nominal_usd_per_bbl',blue,'o-','Brent'),
    ('dubai_nominal_usd_per_bbl',rust,'s--','Dubai'),
    ('wti_nominal_usd_per_bbl',green,'^-.','WTI'),
]:
    ax.plot(x,[float(r[key]) for r in a],style,color=c,linewidth=2,markersize=4,label=desc)
ax.set(xticks=x,ylim=(34,113))
ax.legend(loc='upper left',ncols=3,frameon=False)
save(fig,'E-30-fig2-oil.svg',title)

a=read('wti')
x=[date.fromisoformat(r['date']) for r in a]
v=[float(r['wti_front_month_close_usd_per_bbl']) for r in a]
title='Апрель 2020-го: ближайший фьючерс WTI'
fig,ax=frame(title,'EIA · цена закрытия · ряд ближайшего контракта меняет срок','Долларов за баррель')
ax.plot(x,v,'o-',markersize=3.5,linewidth=2,color=blue)
ax.axhline(0,color='#536983',linewidth=1)
d=date(2020,4,20); value=v[x.index(d)]
ax.scatter(d,value,color=rust,s=32,zorder=4)
label(ax,d,value,'−37,63',(0,-17))
ix=[0,4,5,9,14]
ax.set_xticks([x[i] for i in ix],[x[i].strftime('%d.%m') for i in ix])
ax.set_ylim(-50,30)
save(fig,'E-30-fig3-wti.svg',title)

a=read('prices')
x=[int(r['year']) for r in a]
title='Газовые ориентиры расходятся по регионам'
fig,ax=frame(title,'Всемирный банк · Pink Sheet · годовые номинальные ориентиры','Долларов за MMBtu')
for key,c,style,desc in [
    ('eu_gas_nominal_usd_per_mmbtu',blue,'o-','TTF, Европа'),
    ('us_gas_nominal_usd_per_mmbtu',green,'s--','Henry Hub, США'),
    ('japan_lng_nominal_usd_per_mmbtu',rust,'^-.','Импорт СПГ, Япония'),
]:
    ax.plot(x,[float(r[key]) for r in a],style,color=c,linewidth=2.2,markersize=4,label=desc)
ax.set(xticks=x,ylim=(0,47))
ax.legend(loc='upper left',frameon=False)
label(ax,2022,40.34,'40,34',(0,8))
save(fig,'E-30-fig4-gas.svg',title)
