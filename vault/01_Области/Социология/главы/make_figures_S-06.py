"""Reproduce the two S-06 coefficient plots from published tables."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S06',
 'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
with (here/'S-06-estimates.csv').open(encoding='utf-8-sig',newline='') as stream:
    rows=list(csv.DictReader(stream))
def plot(study,title,xlabel,models,unit,limits,note,file):
    vals=[r for r in rows if r['study']==study]
    assert [r['model'] for r in vals]==list(models)
    assert all(r['unit']==unit for r in vals)
    fig,ax=plt.subplots(figsize=(7.1,3.8))
    y=list(range(len(vals)))
    ax.set(title=title,xlabel=xlabel,xlim=limits,ylim=(-.53,len(vals)-.47))
    ax.title.set(fontweight='bold',color=ink,fontsize=15)
    ax.set_yticks(y,list(models.values()))
    ax.invert_yaxis()
    ax.axvline(0,color='#586b82',linestyle='--',linewidth=1)
    ax.grid(axis='x',alpha=.16)
    for i,r in enumerate(vals):
        value=float(r['estimate'])
        error=1.96*float(r['standard_error'])
        ax.errorbar(value,i,xerr=error,fmt='o',color=blue if i==0 else rust,capsize=4,linewidth=2,markersize=7)
    fig.text(.05,.024,note,fontsize=9.6,color=ink)
    fig.tight_layout(rect=(0,.06,1,1))
    path=here/file
    fig.savefig(path,facecolor='white',metadata={'Date':None,'Title':title})
    path.write_text('\n'.join(x.rstrip() for x in path.read_text(encoding='utf-8').splitlines())+'\n',
                    encoding='utf-8',newline='\n')
    plt.close(fig)
plot('clark_martorell','Диплом и среднегодовой заработок','Оценка разницы, доллары',
     {'unrestricted':'Разные наклоны','restricted':'Общий наклон'},'usd',(-920,1250),
     'Кларк и Марторелл, табл. 4, все годы вместе. Интервалы ≈ 95%.','S-06.svg')
plot('deming_et_al','Тип вуза и отклик на резюме','Разница, процентные пункты',
     {'for_profit_online':'Коммерческий, онлайн','for_profit_local':'Коммерческий, местный',
      'public_selective':'Государственный, строгий отбор'},'percentage_points',(-4.0,2.4),
     'Деминг и коллеги, табл. 5, столбец 4. Интервалы ≈ 95%.','S-06-fig2-callback.svg')