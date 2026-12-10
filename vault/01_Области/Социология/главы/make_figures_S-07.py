"""Reproduce the two S-07 charts from QJE Tables I and II."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S07',
 'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
with (here/'S-07-support.csv').open(encoding='utf-8-sig',newline='') as stream:
    rows=list(csv.DictReader(stream))
def frame(title,note):
    fig,ax=plt.subplots(figsize=(7.1,4.35))
    ax.set_title(title,fontsize=15,fontweight='bold',color=ink)
    fig.text(.05,.024,note,fontsize=9.6,color=ink)
    ax.set_axisbelow(True)
    return fig,ax
def save(fig,title,file):
    fig.tight_layout(rect=(0,.06,1,1))
    path=here/file
    fig.savefig(path,facecolor='white',metadata={'Date':None,'Title':title})
    path.write_text('\n'.join(x.rstrip() for x in path.read_text(encoding='utf-8').splitlines())+'\n',
                    encoding='utf-8',newline='\n')
    plt.close(fig)
title='Поддержка: сырые средние'
fig,ax=frame(title,'Бриньолфссон, Ли и Реймонд, табл. I. Разницы между группами не равны эффекту.')
pick=[r for r in rows if r['kind']=='raw']
vals=[float(r['estimate']) for r in pick]
assert [r['series'] for r in pick]==['never_access','before_access','after_access']
bars=ax.bar([0,1,2],vals,width=.55,color=['#7891a9',blue,rust])
ax.bar_label(bars,labels=[f'{v:.1f}'.replace('.',',') for v in vals],padding=4,fontsize=11)
ax.set_xticks([0,1,2],['Не было доступа','До доступа','После доступа'])
ax.set(ylim=(0,3.0),ylabel='Решённых обращений в час')
ax.grid(axis='y',alpha=.18)
save(fig,title,'S-07.svg')
title='Оценки эффекта доступа к помощнику'
fig,ax=frame(title,'Та же работа, табл. II. Интервалы ≈ 95%. Модели учитывают разные факторы.')
pick=[r for r in rows if r['kind']=='adjusted']
vals=[float(r['estimate']) for r in pick]
assert [r['series'] for r in pick]==['time_and_location','add_agent','add_tenure']
errors=[1.96*float(r['standard_error']) for r in pick]
for i,(v,e) in enumerate(zip(vals,errors)):
    ax.errorbar(v,i,xerr=e,fmt='o',color=rust if i==2 else blue,capsize=4,linewidth=2,markersize=7)
    ax.annotate(f'+{v:.3f}'.replace('.',','),(v,i),xytext=(0,12),textcoords='offset points',ha='center',color=ink)
ax.set_yticks([0,1,2],['Время и место','Добавлен учёт работника','Добавлен учёт стажа'])
ax.set(xlim=(0,.60),ylim=(2.65,-.65),xlabel='Дополнительных решённых обращений в час')
ax.grid(axis='x',alpha=.18)
save(fig,title,'S-07-fig2-support.svg')