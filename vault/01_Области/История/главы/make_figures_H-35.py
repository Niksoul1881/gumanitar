"""Воспроизведение двух графиков главы H-35. CSV лежат рядом, нужен matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

here = Path(__file__).parent
def read(name):
    with (here/name).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
plt.rcParams.update({
    'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-H35-v1',
    'axes.spines.top':False, 'axes.spines.right':False,
    'axes.labelcolor':'#24354a','xtick.color':'#24354a','ytick.color':'#24354a'
})
blue, orange, ink = '#155a84','#ab5a27','#172535'
def decimal(v):
    return f'{v:.1f}'.replace('.',',')
def frame(title, label, ylimit):
    fig,ax=plt.subplots(figsize=(8,4.7))
    ax.set_title(title,loc='left',fontsize=17,pad=15,color=ink,fontweight='bold')
    ax.set_ylabel(label)
    ax.set_ylim(*ylimit)
    ax.set_axisbelow(True)
    ax.grid(axis='y',alpha=.16)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_: str(int(x)) if x.is_integer() else decimal(x)))
    return fig,ax
def save(fig,name,title,note):
    fig.text(.13,.01,note,fontsize=9,color='#374a60')
    fig.tight_layout(rect=(0,.06,1,1))
    path=here/name
    fig.savefig(path,facecolor='#fff',bbox_inches='tight',metadata={'Date':None,'Title':title})
    path.write_text('\n'.join(line.rstrip() for line in path.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
    plt.close(fig)
power=read('H-35-power.csv')
x=[int(r['year']) for r in power]
a=[float(r['total_generation_gwh']) for r in power]
b=[float(r['capacity_mw']) for r in power]
title='Электростанции СССР, 1928–1937'
fig,ax=frame(title,'Индекс · 1928 = 100',(0,810))
for vals,c,label,style in [(a,blue,'Годовая выработка, кВт·ч','o-'),(b,orange,'Мощность, кВт','s--')]:
    series=[100*v/vals[0] for v in vals]
    ax.plot(x,series,style,color=c,linewidth=2.6,markersize=5,label=label)
    ax.annotate(f'{series[-1]:.0f}',(x[-1],series[-1]),xytext=(8,0),textcoords='offset points',va='center',color=c,fontweight='bold')
ax.set_xlim(1927.8,1937.8)
ax.set_xticks(x[::2]+[1937])
ax.legend(loc='upper left',frameon=False)
save(fig,'H-35-fig2-power.svg',title,'ЦСУ СССР, ежегодник за 1960 год, с. 269 · у каждого ряда своя база')

growth=read('H-35-growth.csv')
x=list(range(len(growth)))
title='Две оценки темпов роста СССР'
fig,ax=frame(title,'Среднегодовой темп, %',(0,9))
for k,offset,c,label in [
    ('official_nmp_avg_pct',-.18,blue,'Официальный ЧМП'),
    ('cia_gnp_avg_pct',.18,orange,'ВНП · внешняя оценка')]:
    values=[float(r[k]) for r in growth]
    bars=ax.bar([i+offset for i in x],values,width=.33,color=c,label=label)
    ax.bar_label(bars,labels=[decimal(v) for v in values],padding=4,color=c,fontsize=10)
ax.set_xticks(x,[r['period'].replace('-','–') for r in growth])
ax.legend(loc='upper right',frameon=False)
save(fig,'H-35-fig3-growth.svg',title,'Совместное исследование МВФ и др. · отчёт ЦРУ и РУМО, табл. 1 · охват различается')
