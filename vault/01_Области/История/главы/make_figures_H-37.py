"""Reproduce the three H-37 figures from local CSVs. Requires matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink,blue,rust='#172535','#155a84','#99451b'
plt.rcParams.update(dict([
    ('font.family','DejaVu Sans'),('svg.hashsalt','gumanitar-H37'),
    ('axes.spines.top',False),('axes.spines.right',False),
    ('axes.labelcolor','#203a52'),('xtick.color','#203a52'),('ytick.color','#203a52')
]))
def read(name):
    with (here/f'H-37-{name}.csv').open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
def frame(title, note, ylabel, ylim):
    fig,ax=plt.subplots(figsize=(7.1,4.3))
    ax.set_title(title,loc='left',fontsize=17,pad=14,color=ink,fontweight='bold')
    ax.set_ylabel(ylabel,fontsize=11)
    ax.set_ylim(*ylim)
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
def label_value(ax,x,y,v):
    ax.annotate(v,(x,y),xytext=(0,7),textcoords='offset points',ha='center',color=rust,fontweight='bold')
gdp=read('gdp')
x=[int(r['year']) for r in gdp]
y=[float(r['gdp_growth_pct']) for r in gdp]
title='Темпы роста ВВП Китая, 1979–1991'
fig,ax=frame(title,'Андрес Солимано, 1992 · табл. 9 · историческая версия оценок','Годовой темп, %',(0,17.5))
ax.bar(x,y,color=[rust if k in (1984,1989) else blue for k in x],width=.66)
ax.set_xticks([1979,1981,1984,1987,1989,1991])
for k in (1984,1989): label_value(ax,k,y[x.index(k)],str(y[x.index(k)]).replace('.',','))
save(fig,'H-37.svg',title)

adopt=read('rollout')
x=[int(r['year']) for r in adopt]
y=[int(r['production_team_hhs_share_pct']) for r in adopt]
title='К семейному подряду перешли не сразу'
fig,ax=frame(title,'Джастин Ифу Линь, 1992 · табл. 3 · доля бригад, не жителей','Производственные бригады, %',(0,114))
ax.plot(x,y,'o-',color=blue,linewidth=2.7)
ax.set_xticks(x)
ax.set_yticks(range(0,101,20))
for k in (1979,1981,1983): label_value(ax,k,y[x.index(k)],str(y[x.index(k)])+'%')
save(fig,'H-37-fig2-rollout.svg',title)

crops=read('crops')
x=[int(r['year']) for r in crops]
title='Выпуск и ресурсы росли по-разному'
fig,ax=frame(title,'Джастин Ифу Линь, 1992 · табл. 4 · у каждого ряда своя база','Индекс · 1978 = 100',(75,224))
for key,color,style,name in [
    ('crop_output_1978_100',blue,'o-','Выпуск культур'),
    ('capital_1978_100','#52623b','s--','Капитал'),
    ('chemical_fertilizers_1978_100',rust,'^-.','Химические удобрения')
]:
    ax.plot(x,[float(r[key]) for r in crops],style,color=color,markersize=4,linewidth=2,label=name)
ax.set_xticks([1978,1980,1982,1984,1986,1987])
ax.legend(loc='upper left',frameon=False,fontsize=10)
save(fig,'H-37-fig3-crops.svg',title)
