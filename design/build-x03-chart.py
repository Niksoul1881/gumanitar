"""Plot historical WDI observations without pretending unlike percentages share a denominator."""
import csv,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

source=Path(sys.argv[1])
output=Path(sys.argv[2])
with source.open(encoding='utf-8-sig',newline='') as f:
    fields,*rows=list(csv.reader(f))
values={int(y):(float(g),float(r)) for y,g,r in rows}
assert sorted(values)==list(range(2000,2022))
years=sorted(values)
growth,rents=zip(*(values[y] for y in years))
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x03'})
fig,(a,b)=plt.subplots(2,1,sharex=True,figsize=(10.5,6.6),facecolor='#f6f0e2')
fig.subplots_adjust(left=.1,right=.96,top=.858,bottom=.18,hspace=.34)
for ax in (a,b):
    ax.set_facecolor('#fffbf3')
    ax.set_xlim(1999.45,2021.65)
    ax.grid(axis='y',color='#cfc3ae',linewidth=.65,alpha=.72)
    ax.set_axisbelow(True)
    ax.spines[['right','top']].set_visible(False)
    ax.spines[['left','bottom']].set_color('#a39680')
    ax.tick_params(colors='#344954',length=3,labelsize=10)
a.bar(years,growth,color=['#ae4f3d' if x<0 else '#246780' for x in growth],width=.72)
a.axhline(0,color='#635953',lw=.8)
a.set_ylim(-9,12)
a.set_yticks([-8,-4,0,4,8,12])
a.set_title('Рост реального ВВП, % к предыдущему году',loc='left',color='#173d43',fontsize=12,weight='semibold')
b.plot(years,rents,marker='o',ms=4,color='#8b5630',lw=1.8)
b.set_ylim(0,20)
b.set_yticks([0,5,10,15,20])
b.set_xticks([2000,2004,2008,2012,2016,2021])
b.set_title('Нефтяная рента, % ВВП',loc='left',color='#563728',fontsize=12,weight='semibold')
for y in (2009,2015,2020):
    a.annotate(f'{values[y][0]:.1f}'.replace('.',','),(y,values[y][0]),xytext=(0,-11),textcoords='offset points',ha='center',color='#91362c',fontsize=9)
fig.text(.53,.938,'Россия: выпуск и нефтяная рента, 2000–2021',ha='center',fontsize=17,weight='semibold',color='#173d43')
fig.text(.51,.095,'У панелей разные знаменатели. Сходство направлений не показывает, что один ряд вызвал другой.',ha='center',fontsize=9.4,color='#344954')
fig.text(.51,.056,'World Development Indicators · NY.GDP.MKTP.KD.ZG и NY.GDP.PETR.RT.ZS · срез данных 11.11.2026',ha='center',fontsize=8.7,color='#536a70')
fig.savefig(output,format='svg',metadata={'Date':None,'Creator':'Элитный гуманитарий','Description':'Две панели с рядами Всемирного банка. Рост реального ВВП и нефтяная рента в доле ВВП.'})

normalized='\n'.join(line.rstrip() for line in output.read_text(encoding='utf-8').splitlines())+'\n'
output.write_text(normalized,encoding='utf-8')
