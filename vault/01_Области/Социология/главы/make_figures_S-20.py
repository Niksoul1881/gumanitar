"""Plot state-level presidential margin errors from AAPOR (2021), table 3."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink='#152539'
with (here/'S-20-polling.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
years=[int(r['year']) for r in rows]
signed=[float(r['signed_state_pp']) for r in rows]
absolute=[float(r['absolute_state_pp']) for r in rows]
assert years==[2000,2004,2008,2012,2016,2020]
assert signed==[-1.9,.8,-.1,-2.3,3,4.3] and absolute==[4.6,3.2,3.4,3.5,5.1,5.1]
assert all(abs(s)<=a for s,a in zip(signed,absolute))
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S20',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,4.6))
b1=ax.bar([i-.17 for i in range(6)],absolute,width=.31,color='#155a84',label='Абсолютная')
b2=ax.bar([i+.17 for i in range(6)],signed,width=.31,color='#99451b',label='Со знаком')
def lab(p): return f'{p:.1f}'.replace('.',',').replace('-','−')
ax.bar_label(b1,labels=[lab(p) for p in absolute],padding=2,color=ink,fontsize=9)
ax.bar_label(b2,labels=[lab(p) for p in signed],padding=2,color=ink,fontsize=9)
ax.axhline(0,color='#586b82',linewidth=1,zorder=0)
ax.grid(axis='y',alpha=.15)
ax.set_axisbelow(True)
ax.set(title='Ошибка отрыва в опросах штатов',ylabel='Средняя ошибка, п. п.',ylim=(-3.1,6.1),xlim=(-.5,5.5),
       xticks=range(6),xticklabels=years)
ax.title.set(fontweight='bold',color=ink,fontsize=15)
fig.legend(loc='upper center',bbox_to_anchor=(.55,.97),frameon=False,ncol=2,fontsize=10)
fig.text(.05,.037,'AAPOR, таблица 3. Плюс — завышен отрыв демократа.',color=ink,fontsize=10)
fig.subplots_adjust(left=.16,right=.97,bottom=.15,top=.81)
out=here/'S-20-fig2-polling.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
