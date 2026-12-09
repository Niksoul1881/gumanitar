"""Воссоздаёт X-08.svg из снимка ряда WDI, без сетевого доступа."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
with (root/'X-08-gdp-wdi.csv').open(encoding='utf-8',newline='') as f:
    data=[(int(row['year']),float(row['gdp_per_capita_constant_2015_usd'])) for row in csv.DictReader(f)]
assert [year for year,_ in data]==list(range(1978,2006))
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x08'})
fig,ax=plt.subplots(figsize=(10.5,4.8),facecolor='#f6f0e2')
fig.subplots_adjust(left=.085,right=.97,top=.75,bottom=.18)
ax.set_facecolor('#fffbf3')
ax.plot(*zip(*data),color='#316c80',linewidth=3)
for y,label in ((1980,'Первые зоны'),(1992,'Новый импульс'),(2001,'ВТО в декабре')):
    ax.axvline(y,color='#8f7350',linewidth=1,linestyle='--',alpha=.8)
    ax.text(y+.27,3190 if y!=2001 else 600,label,color='#674d36',fontsize=9)
ax.set(xlim=(1978,2005),ylim=(0,3650),xticks=[1978,1985,1992,1999,2005])
ax.grid(axis='y',color='#d9ccad',linewidth=.65)
ax.spines[['top','right']].set_visible(False)
ax.tick_params(colors='#40342b')
fig.text(.087,.888,'Производство на человека · Китай',fontsize=20,color='#2b2420',weight='bold')
fig.text(.087,.809,'Реальный ВВП на душу населения в постоянных долларах 2015 года',color='#5d4b3b',fontsize=11)
fig.text(.087,.06,'Всемирный банк, WDI · NY.GDP.PCAP.KD · 28 годовых наблюдений',fontsize=9,color='#5d4b3b')
fig.savefig(root/'X-08.svg',format='svg',metadata={'Date':None})
plt.close(fig)

target=root/'X-08.svg'
normalized_svg='\n'.join(line.rstrip() for line in target.read_text(encoding='utf-8').splitlines())+'\n'
target.write_text(normalized_svg,encoding='utf-8',newline='\n')
