"""Plot two ONS household shares with their original, different denominators."""
from pathlib import Path
import csv
from decimal import Decimal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

here = Path(__file__).parent
ink = '#152539'
with (here/'A-03-ons.csv').open(encoding='utf-8', newline='') as stream:
    rows = list(csv.DictReader(stream))
years = [r['year'] for r in rows]
all_households = [Decimal(r['multigenerational_of_all_households_pct']) for r in rows]
multigenerational = [Decimal(r['with_carer_of_multigenerational_households_pct']) for r in rows]
assert years == ['2011', '2021']
assert all_households == [Decimal('1.8'), Decimal('2.1')]
assert multigenerational == [Decimal('40.3'), Decimal('35.9')]

plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-A03',
                     'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,axs=plt.subplots(2,1,figsize=(7.1,5.6))
fig.suptitle('Англия и Уэльс. Две доли с разной базой',fontsize=15,fontweight='bold',color=ink,y=.97)
for ax, values, title, xmax, xs in [
    (axs[0], all_households, 'Многопоколенные среди всех домохозяйств', 3, [0,1,2,3]),
    (axs[1], multigenerational, 'С ухаживающим среди многопоколенных', 50, [0,10,20,30,40,50]),
]:
    bars=ax.barh([0,1],list(map(float,values)),height=.41,color=['#155a84','#99451b'])
    ax.bar_label(bars,labels=[f'{v:.1f}%'.replace('.',',') for v in values],padding=4,color=ink,fontsize=11)
    ax.set_yticks([0,1],years)
    ax.set(xlim=(0,xmax),ylim=(1.68,-.68),xticks=xs)
    ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    ax.set_title(title,fontweight='semibold',color=ink,fontsize=12,loc='left')
    ax.grid(axis='x',alpha=.15)
    ax.set_axisbelow(True)
fig.text(.08,.06,'ONS, переписи 2011 и 2021 годов. Шкалы панелей разные.',color=ink,fontsize=10)
fig.subplots_adjust(left=.15,right=.94,bottom=.15,top=.86,hspace=.74)
out=here/'A-03-fig4-census-households.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',
               encoding='utf-8',newline='\n')