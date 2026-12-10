"""Reproduce the cohort, transition and counterfactual charts for S-09."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S09',
 'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
def read(name):
    with (here/f'S-09-{name}.csv').open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
def frame(title,note,size=(7.1,4.35)):
    fig,ax=plt.subplots(figsize=size)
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
def fmt(val):
    return f'{val:.1f}'.replace('.',',')
coh=read('cohorts')
year=[int(r['child_birth_year']) for r in coh]
overall=[float(r['all_pct']) for r in coh]
assert year==list(range(1940,1985)) and overall[0]==91.5 and overall[-1]==50.3
title='Кто превзошёл доход родителей'
fig,ax=frame(title,'Четти и коллеги, онлайн-таблица 1. Базовые оценки, США.')
ax.plot(year,overall,linewidth=2.3,color=blue)
for y in [1940,1960,1980]:
    v=overall[year.index(y)]
    ax.scatter(y,v,color=rust,s=27,zorder=3)
    ax.annotate(fmt(v)+'%',(y,v),xytext=(0,8),textcoords='offset points',ha='center',color=ink,fontweight='bold')
ax.set(xlabel='Год рождения детей',ylabel='Доля, %',ylim=(0,100),xticks=[1940,1950,1960,1970,1980,1984])
ax.grid(axis='y',alpha=.18)
save(fig,title,'S-09.svg')
m=read('matrix')
matrix=[[float(r[f'child_q{i}_pct']) for i in range(1,6)] for r in m]
assert all(abs(sum(row)-100)<.15 for row in matrix)
title='Доходные переходы между поколениями'
fig,ax=frame(title,'QJE, таблица II, дети 1980–1982 г. р. · каждая строка ≈ 100%.',size=(6.1,5.25))
im=ax.imshow(matrix,cmap='Blues',vmin=0,vmax=40)
ax.set(xlabel='Пятая доходов детей',ylabel='Пятая доходов родителей')
ax.set_xticks(range(5),list(range(1,6)))
ax.set_yticks(range(5),list(range(1,6)))
for y,row in enumerate(matrix):
    for x,v in enumerate(row):
        ax.text(x,y,fmt(v)+'%',va='center',ha='center',
                color='white' if v>=25 else ink,fontsize=12,fontweight='bold' if y==x else 'normal')
fig.colorbar(im,ax=ax,label='Доля из данной строки, %',fraction=.046,pad=.05)
save(fig,title,'S-09-fig2-matrix.svg')
sc={r['scenario']:float(r['absolute_mobility_pct']) for r in read('scenarios')}
keys=['base_1980','higher_growth','broader_distribution','reference_1940']
title='Сценарии для когорты 1980'
fig,ax=frame(title,'Science, рисунок 5. Полосы «сценарий» — расчёты модели, не наблюдения.')
vals=[sc[k] for k in keys]
bars=ax.barh(range(4),vals,color=[blue,rust,rust,'#8294a8'],height=.58)
ax.bar_label(bars,labels=[fmt(v)+'%' for v in vals],padding=4,fontsize=11)
ax.set_yticks(range(4),['База 1980','Сценарий: больше роста','Сценарий: шире распределение','Ориентир 1940'])
ax.set(xlim=(0,106),xlabel='Выше реального дохода родителей, %')
ax.invert_yaxis()
ax.grid(axis='x',alpha=.18)
save(fig,title,'S-09-fig3-scenarios.svg')
