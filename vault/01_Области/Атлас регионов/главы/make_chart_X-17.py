"""Воссоздаёт график X-17 из выгрузки World Development Indicators."""
from pathlib import Path
import csv
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
countries={'SAU':'Саудовская Аравия','KWT':'Кувейт','ARE':'ОАЭ','OMN':'Оман','BHR':'Бахрейн','QAT':'Катар'}
colors=['#984832','#25282a','#296c9a','#2e7762','#806098','#aa7023']
shapes=['o','s','^','D','v','P']
with (root/'X-17-oil-wdi.csv').open(encoding='utf-8',newline='') as stream:
    data=list(csv.DictReader(stream))
years=[int(r['year']) for r in data]
assert years==list(range(2010,2022)) and data[-1]['KWT']==''
assert all(r[c] for r in data for c in countries if (int(r['year']),c)!=(2021,'KWT'))
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x17'})
fig,ax=plt.subplots(figsize=(11,6.45),facecolor='#f6f0e2')
fig.subplots_adjust(left=.095,right=.96,top=.75,bottom=.252)
ax.set_facecolor('#fffbf3')
for i,(c,label) in enumerate(countries.items()):
    values=[float(row[c]) if row[c] else math.nan for row in data]
    ax.plot(years,values,label=label,color=colors[i],marker=shapes[i],lw=1.8,ms=4)
ax.set(xlim=(2009.6,2021.4),ylim=(0,70),xticks=years,yticks=range(0,71,10))
ax.grid(axis='y',color='#d9ccad',linewidth=.65)
ax.spines[['top','right']].set_visible(False)
ax.tick_params(colors='#40342b',labelsize=9)
ax.legend(loc='upper left',bbox_to_anchor=(0,-.17),ncol=3,frameon=False,fontsize=9)
fig.text(.093,.913,'Нефтяная рента в странах Залива',fontsize=20,color='#2b2420',weight='bold')
fig.text(.093,.849,'Оценочная доля в ВВП, % · 2010–2021',fontsize=11,color='#5d4b3b')
fig.text(.093,.046,'Всемирный банк · NY.GDP.PETR.RT.ZS · для Кувейта нет наблюдения за 2021 год',fontsize=9,color='#5d4b3b')
p=root/'X-17.svg'
fig.savefig(p,format='svg',metadata={'Date':None})
plt.close(fig)
p.write_text('\n'.join(line.rstrip() for line in p.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
