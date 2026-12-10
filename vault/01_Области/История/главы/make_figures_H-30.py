"""Rebuild H-30 figures from the adjacent source-linked transcription."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

here=Path(__file__).parent
rows=list(csv.DictReader((here/'H-30-petrograd.csv').open(encoding='utf-8-sig',newline='')))
def extract(series):
    return [(r['label'],int(r['value'])) for r in rows if r['series']==series]
paper,ink,muted,teal,clay='#faf4e9','#15302c','#47605a','#21675c','#a0412d'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'path','svg.hashsalt':'gumanitar-h30-petrograd','axes.unicode_minus':False})
def make(name,title,sub,rows,foot,source,xmax,step,highlight):
    fig,ax=plt.subplots(figsize=(8,4.4),facecolor=paper)
    fig.subplots_adjust(left=.275,right=.95,top=.75,bottom=.22)
    ax.set_facecolor(paper)
    labels,values=zip(*rows)
    fig.text(.055,.91,title,fontsize=17,fontweight='bold',color=ink)
    fig.text(.055,.83,sub,fontsize=11.2,color=muted)
    colors=[(clay if i==highlight else teal) for i in range(len(values))]
    ax.barh(range(len(values)),values,height=.52,color=colors,zorder=3)
    ax.set_yticks(range(len(labels)),labels,fontsize=11,color=ink)
    ax.invert_yaxis()
    ax.set_xlim(0,xmax)
    ax.xaxis.set_major_locator(MultipleLocator(step))
    ax.tick_params(axis='x',labelsize=9,colors=muted,length=0,pad=6)
    ax.tick_params(axis='y',length=0,pad=9)
    ax.grid(axis='x',color='#d9d3c7',linewidth=.8,zorder=1)
    for spine in ax.spines.values(): spine.set_visible(False)
    for i,v in enumerate(values):
        ax.text(v+xmax*.013,i,str(v),va='center',color=ink,fontsize=11,fontweight='bold')
    fig.text(.055,.105,foot,fontsize=9.4,color=muted)
    fig.text(.055,.05,source,fontsize=9.4,color=muted)
    out=here/name
    fig.savefig(out,format='svg',facecolor=paper,metadata={'Title':title,'Date':None,'Description':sub+'. '+foot+' '+source})
    out.write_text('\n'.join(x.rstrip() for x in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
    plt.close(fig)
stocks=extract('flour')
assert stocks[0][1]-stocks[1][1]==178
make('H-30-fig2-flour.svg','Запас муки в Петрограде','Февраль 1917 · тыс. пудов · даты по старому стилю',stocks,
 'Учётный запас у самоуправления и уполномоченного, не выдача жителям.',
 'Источник: С. А. Нефёдов, Quaestio Rossica, 2017, с. 647.',800,100,1)
e=extract('election')
total=e.pop()[1]
other=total-sum(v for _,v in e)
assert total==942 and other==90
e.append(('Прочие',other))
make('H-30-fig4-election.svg','Как голосовал Петроград','Учредительное собрание · 12–14 ноября 1917 (ст. ст.) · тыс. голосов',e,
 'Округлённые числа. Итого 942 тыс. голосов. «Прочие» — остаток.',
 'Источник: Д. Мандель, «Петроградские рабочие…», табл. 8.1, с. 254.',490,75,0)
