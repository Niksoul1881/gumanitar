"""Plot the two historical WDI charts for X-05 from the archived CSVs."""
from pathlib import Path
import csv
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(sys.argv[1])
out=Path(sys.argv[2]) if len(sys.argv)>2 else root
def read(name,headers):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        fields,*rows=list(csv.reader(f))
    assert fields==headers
    years=[int(row[0]) for row in rows]
    assert years==list(range(1990,2024))
    return years,list(zip(*[tuple(map(float,row[1:])) for row in rows]))

matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x05'})
COLORS=['#437d91','#bd8650','#785a7e']
def setup(title,subtitle):
    fig,ax=plt.subplots(figsize=(10.5,4.8),facecolor='#f6f0e2')
    fig.subplots_adjust(left=.085,right=.963,top=.75,bottom=.22)
    ax.set_facecolor('#fffbf3')
    ax.set_xlim(1990,2023)
    ax.set_xticks([1990,1995,2000,2005,2010,2015,2020,2023])
    ax.grid(axis='y',color='#cfc3ae',linewidth=.65,alpha=.72)
    ax.set_axisbelow(True)
    ax.spines[['right','top']].set_visible(False)
    ax.spines[['left','bottom']].set_color('#a39680')
    ax.tick_params(colors='#344954',length=3,labelsize=10)
    fig.text(.085,.922,title,fontsize=16,weight='semibold',color='#173d43')
    fig.text(.085,.852,subtitle,fontsize=10,color='#344954')
    return fig,ax
def save(fig,name,foot,desc):
    fig.text(.085,.073,foot,fontsize=9,color='#536a70')
    fig.text(.085,.037,'WDI · Российская Федерация · 1990–2023 · срез данных 11.11.2026',fontsize=8.5,color='#536a70')
    target=out/name
    fig.savefig(target,format='svg',metadata={'Date':None,'Creator':'Элитный гуманитарий','Description':desc})
    clean='\n'.join(line.rstrip() for line in target.read_text(encoding='utf-8').splitlines())+'\n'
    target.write_text(clean,encoding='utf-8')
    plt.close(fig)

y,age=read('X-05-age-wdi.csv',['year','age_0_14_pct','age_15_64_pct','age_65_plus_pct'])
assert all(abs(sum(row)-100)<.01 for row in zip(*age))
fig,ax=setup('Возрастной состав населения России','Доли трёх групп в численности населения, %')
ax.stackplot(y,*age,labels=('0–14 лет','15–64 года','65 лет и старше'),colors=COLORS)
ax.set_ylim(0,100)
ax.set_yticks([0,25,50,75,100])
ax.legend(loc='lower left',bbox_to_anchor=(0,1.015),ncol=3,fontsize=10,frameon=False,borderaxespad=0)
save(fig,'X-05.svg','Толщина слоя показывает долю возрастной группы, а не число людей.','Возрастные доли России 1990–2023. Доля группы 65+ выросла примерно с 10,0 до 16,6 процента.')
y,flow=read('X-05-flow-wdi.csv',['year','births_per_1000','deaths_per_1000','fertility_births_per_woman'])
fig,ax=setup('Рождения и смерти в России','События за год на 1 000 жителей, ‰')
ax.plot(y,flow[0],label='Родившиеся',color=COLORS[0],lw=2.1)
ax.plot(y,flow[1],label='Умершие',color='#a54d40',lw=2.1,linestyle='--')
ax.set_ylim(0,19)
ax.set_yticks([0,4,8,12,16])
ax.legend(loc='lower left',bbox_to_anchor=(0,1.015),ncol=2,fontsize=10,frameon=False,borderaxespad=0)
save(fig,'X-05-fig2-natural-change.svg','Разность этих линий — естественное изменение на 1 000 жителей, не общая динамика населения.','Общие коэффициенты рождений и смертей, без миграции. Ряды приведены к одному масштабу на тысячу жителей.')
