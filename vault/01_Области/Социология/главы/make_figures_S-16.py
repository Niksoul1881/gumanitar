"""Plot two gross-harvest coefficients from Janssen et al. (2010), table 1."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

here=Path(__file__).parent
ink='#152539'
with (here/'S-16-coefficients.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
keys=[r['condition'] for r in rows]
effects=[float(r['estimate_tokens']) for r in rows]
errors=[float(r['se_tokens']) for r in rows]
assert keys==['current_communication','current_punishment']
assert effects==[92.130,3.862] and errors==[23.157,22.475]
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S16',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,3.5))
labels=['Доступно общение','Доступна санкция']
for i,(est,sd) in enumerate(zip(effects,errors)):
    ax.errorbar(est,i,xerr=1.96*sd,fmt='o',ms=8,lw=2.2,capsize=5,
                color=['#155a84','#99451b'][i])
    ax.annotate(f'{est:+.1f}'.replace('.',','),(est,i),
                xytext=(0,12),textcoords='offset points',ha='center',color=ink,fontsize=12)
ax.axvline(0,color='#586b82',linestyle='--',linewidth=1,zorder=0)
ax.grid(axis='x',alpha=.15)
ax.set_yticks(range(2),labels)
ax.set(title='Как менялся общий сбор жетонов',xlabel='Коэффициент модели, жетоны на группу за период',
       xlim=(-55,151),ylim=(1.68,-.65),xticks=[-50,0,50,100,150])
ax.title.set(fontweight='bold',color=ink,fontsize=14)
fig.text(.05,.037,'Янссен и соавторы, табл. 1. Усы: прибл. 95%-е интервалы.',color=ink,fontsize=10)
fig.subplots_adjust(left=.24,right=.96,bottom=.24,top=.89)
out=here/'S-16-fig2-commons.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
