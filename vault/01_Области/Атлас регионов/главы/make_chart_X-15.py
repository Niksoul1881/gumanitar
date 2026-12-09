"""Воссоздаёт X-15.svg из сохранённого среза Eurostat migr_asyappctza."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

root=Path(__file__).resolve().parent
with (root/'X-15-eurostat.csv').open(encoding='utf-8',newline='') as f:
    data=[(int(row['year']),int(row['first_time_asylum_applicants'])) for row in csv.DictReader(f)]
assert [year for year,_ in data]==list(range(2014,2026))
years,values=zip(*data)
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x15'})
fig,ax=plt.subplots(figsize=(11,4.9),facecolor='#f6f0e2')
fig.subplots_adjust(left=.11,right=.965,top=.75,bottom=.18)
ax.set_facecolor('#fffbf3')
ax.bar(years,values,color='#316c80',width=.65,alpha=.94)
ax.set(ylim=(0,1320000),xticks=years,yticks=[0,300000,600000,900000,1200000])
ax.yaxis.set_major_formatter(FuncFormatter(lambda n,_:f'{int(n):,}'.replace(',',' ')))
ax.grid(axis='y',color='#d9ccad',linewidth=.65)
ax.set_axisbelow(True)
ax.spines[['top','right']].set_visible(False)
ax.tick_params(colors='#40342b',labelsize=9)
fig.text(.112,.91,'Первое заявление о защите',fontsize=20,color='#2b2420',weight='bold')
fig.text(.112,.83,'Впервые учтённые заявители из стран вне ЕС, страны ЕС-27, человек',color='#5d4b3b',fontsize=10.4)
fig.text(.112,.06,'Eurostat · migr_asyappctza · FRST · выгрузка с отметкой 03.09.2026',fontsize=9,color='#5d4b3b')
p=root/'X-15.svg'
fig.savefig(p,format='svg',metadata={'Date':None})
plt.close(fig)
p.write_text('\n'.join(line.rstrip() for line in p.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
