"""Build the lesson E-31 figures. Two teaching models and one historical comparison."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-E31',
 'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
def model(title,x,y,note):
    fig,ax=plt.subplots(figsize=(7,4.2))
    ax.set(title=title,xlabel=x,ylabel=y)
    ax.title.set(fontweight='bold',fontsize=15,color=ink)
    ax.set_axisbelow(True)
    ax.grid(axis='y',alpha=.2)
    fig.text(.05,.024,note,fontsize=9.6,color=ink)
    return fig,ax
def save(fig,title,name):
    fig.tight_layout(rect=(0,.06,1,1))
    path=here/name
    fig.savefig(path,facecolor='white',metadata={'Date':None,'Title':title})
    path.write_text('\n'.join(x.rstrip() for x in path.read_text(encoding='utf-8').splitlines())+'\n',
                    encoding='utf-8',newline='\n')
    plt.close(fig)
title='Выпуск и пригодные посылки'
fig,ax=model(title,'','Посылок за 40 человеко-часов','Учебные числа. На переупаковку вернули 10 посылок до и 60 после.')
for delta,values,colour,legend in [(-.18,[400,520],rust,'Собрали'),(.18,[390,460],blue,'Приняли')]:
    bars=ax.bar([delta,1+delta],values,width=.34,color=colour,label=legend)
    ax.bar_label(bars,padding=3,fontsize=11)
ax.set(xticks=[0,1],xticklabels=['До специализации','После специализации'],ylim=(0,640))
ax.legend(ncols=2,loc='upper left',frameon=False)
save(fig,title,'E-31.svg')
title='Наём и ожидаемая выручка'
fig,ax=model(title,'Число работников','Выручка, условные единицы','Учебная модель. Точка пересечения — 40 работников и 110 единиц.')
ax.plot([20,40,60],[70,110,155],'s--',color=rust,label='Требуется для такого найма')
ax.plot([20,40,60],[85,110,125],'o-',color=blue,label='Ожидается от продаж')
ax.vlines(40,61,110,linestyle=':',color=ink)
ax.annotate('40; 110',(40,110),xytext=(8,-23),textcoords='offset points',color=ink)
ax.set(xticks=[20,40,60],ylim=(61,185))
ax.legend(loc='upper left',frameon=False)
save(fig,title,'E-31-fig2-keynes.svg')
with (here/'E-31-us-macro.csv').open(encoding='utf-8-sig',newline='') as stream:
    rows=list(csv.DictReader(stream))
x=[int(r['year']) for r in rows]
title='США: инфляция и безработица'
fig,ax=model(title,'Год','Проценты','Всемирный банк / FRED (инфляция) · BLS (безработица).')
ax.plot(x,[float(r['consumer_price_inflation_annual_pct']) for r in rows],
        'o-',color=rust,label='Инфляция потребительских цен',linewidth=2,markersize=3.5)
ax.plot(x,[float(r['unemployment_annual_avg_pct']) for r in rows],
        's--',color=blue,label='Среднегодовая безработица',linewidth=2,markersize=3.2)
ax.legend(loc='upper left',frameon=False)
ax.set(ylim=(0,16),xticks=[1965,1970,1975,1980,1985])
save(fig,title,'E-31-fig3-macro.svg')
