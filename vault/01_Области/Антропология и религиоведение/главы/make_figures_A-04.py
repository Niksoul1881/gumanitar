"""Plot letter-level donation shares calculated from Falk (2007), Table I."""
from pathlib import Path
import csv
from fractions import Fraction
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

here = Path(__file__).parent
ink = '#152539'
with (here/'A-04-falk.csv').open(encoding='utf-8', newline='') as stream:
    rows = list(csv.DictReader(stream))
keys = [r['group'] for r in rows]
counts = [(int(r['donations']), int(r['letters'])) for r in rows]
assert keys == ['no_gift', 'one_postcard', 'four_postcards']
assert counts == [(397,3262),(465,3237),(691,3347)]
assert sum(sent for _,sent in counts)==9846
shares = [Fraction(given,sent) for given,sent in counts]
assert [f'{float(rate):.1%}' for rate in shares] == ['12.2%','14.4%','20.6%']

plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-A04',
                     'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,3.8))
bars=ax.barh([0,1,2],list(map(float,shares)),height=.41,color=['#64748b','#155a84','#99451b'])
ax.bar_label(bars,labels=[f'{float(v):.1%}'.replace('.',',') for v in shares],
             padding=4,color=ink,fontsize=12)
ax.set_yticks([0,1,2],['Без открытки','Одна открытка','Четыре открытки'])
ax.set(title='Как часто на письмо отвечали пожертвованием',xlabel='Доля от всех писем в своём варианте',
       xlim=(0,.25),ylim=(2.65,-.65),xticks=[0,.05,.10,.15,.20,.25])
ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
ax.title.set(fontweight='bold',color=ink,fontsize=14)
ax.grid(axis='x',alpha=.15)
ax.set_axisbelow(True)
fig.text(.045,.037,'Falk (2007), таблица I. Вероятность отклика, не величина пожертвования.',color=ink,fontsize=9)
fig.subplots_adjust(left=.25,right=.96,bottom=.22,top=.88)
out=here/'A-04-fig3-mailing.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',
               encoding='utf-8',newline='\n')