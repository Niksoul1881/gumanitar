"""Воссоздаёт X-10.svg из сохранённого снимка WDI."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
with (root/'X-10-wdi.csv').open(encoding='utf-8',newline='') as f:
    names,*rows=list(csv.reader(f))
assert names==['year','household_consumption_share','gross_capital_formation_share','gross_exports_share']
years=[int(row[0]) for row in rows]
assert years==list(range(2000,2025))
traces=list(zip(*[tuple(map(float,row[1:])) for row in rows]))
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x10'})
fig,ax=plt.subplots(figsize=(10.5,5.6),facecolor='#f6f0e2')
fig.subplots_adjust(left=.085,right=.97,top=.75,bottom=.18)
ax.set_facecolor('#fffbf3')
for values,color,label,style in zip(
    traces,['#316c80','#8a511f','#6c4978'],
    ['Потребление домохозяйств и НКО','Валовое накопление','Валовой экспорт'],
    ['solid','dashed','dashdot'],
):
    ax.plot(years,values,color=color,linewidth=2.7,label=label,linestyle=style)
ax.set(xlim=(2000,2024),ylim=(0,52),xticks=[2000,2004,2008,2012,2016,2020,2024],yticks=[0,10,20,30,40,50])
ax.grid(axis='y',color='#d9ccad',linewidth=.65)
ax.spines[['top','right']].set_visible(False)
ax.tick_params(colors='#40342b')
fig.text(.087,.91,'Структура китайской экономики',fontsize=20,color='#2b2420',weight='bold')
fig.text(.087,.849,'Три разных показателя в долях ВВП, %',color='#5d4b3b',fontsize=11)
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.015),ncol=3,frameon=False,fontsize=9)
fig.text(.087,.065,'Всемирный банк, World Development Indicators · 2000–2024 · линии не суммируются',fontsize=9,color='#5d4b3b')
p=root/'X-10.svg'
fig.savefig(p,format='svg',metadata={'Date':None})
plt.close(fig)
p.write_text('\n'.join(line.rstrip() for line in p.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
