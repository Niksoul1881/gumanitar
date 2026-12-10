"""Reproduce the selected effects from Bhargava and Manoli (2015), table 5."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink='#152539'
with (here/'S-13-letters.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
keys=[r['variant'] for r in rows]
assert keys==['complex_notice','complex_worksheet','benefit_display','envelope_message']
b=[float(r['estimate_pp']) for r in rows]
se=[float(r['se_pp']) for r in rows]
assert b==[-6.1,-4.0,7.7,-0.7]
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S13',
                    'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,4.35))
labels=['Сложное письмо','Сложная форма','Указана сумма','Надпись на конверте']
for i,(est,sd) in enumerate(zip(b,se)):
    color='#155a84' if i==2 else '#99451b' if i<2 else '#64748b'
    ax.errorbar(est,i,xerr=1.96*sd,fmt='o',ms=7,lw=2.2,capsize=4,color=color)
    ax.annotate(f'{est:+.1f}'.replace('.',',').replace('-','−'),(est,i),
                xytext=(0,12),textcoords='offset points',ha='center',color=ink,fontsize=11)
ax.axvline(0,color='#586b82',linestyle='--',linewidth=1,zorder=0)
ax.grid(axis='x',alpha=.15)
ax.set_yticks(range(4),labels)
ax.set(title='Как содержание письма меняло отклик',xlabel='Изменение вероятности ответа, п. п.',
       xlim=(-9.5,10.5),ylim=(3.55,-.65),xticks=[-8,-4,0,4,8])
ax.title.set(fontweight='bold',color=ink,fontsize=14)
fig.text(.05,.037,'Bhargava и Manoli, таблица 5. Усы: прибл. 95%-е интервалы.',color=ink,fontsize=10)
fig.subplots_adjust(left=.26,right=.96,bottom=.20,top=.89)
out=here/'S-13-fig2-letters.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
