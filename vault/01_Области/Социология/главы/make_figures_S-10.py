"""Reproduce the S-10 economic-connectedness figure using Nature Fig. 3a."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).parent
ink,blue,rust='#152539','#155a84','#99451b'
with (here/'S-10-connection.csv').open(encoding='utf-8-sig',newline='') as stream:
    rows=list(csv.DictReader(stream))
assert [r['scenario'] for r in rows]==[
    'lower_ses_reference','same_friending_settings','plus_equal_exposure',
    'plus_equal_friending_bias','higher_ses_reference']
values=[float(r['index_value']) for r in rows]
labels=['Ниже медианы','Те же места знакомства','Те же места и состав',
        'Те же места и связи','Выше медианы']
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S10',
 'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':ink})
fig,ax=plt.subplots(figsize=(7.1,4.35))
ax.set_title('Доступ к встречам и образование связей',fontweight='bold',color=ink,fontsize=14)
bars=ax.barh(range(5),values,height=.54,color=[blue,rust,rust,rust,blue])
ax.set_yticks(range(5),labels)
ax.invert_yaxis()
ax.set(xlabel='Индекс экономической связанности',xlim=(0,1.76))
ax.bar_label(bars,labels=[f'{v:.3f}'.replace('.',',') for v in values],padding=4,fontsize=10)
ax.axvline(1,color='#586b82',linestyle='--',linewidth=1,zorder=0)
ax.grid(axis='x',alpha=.16)
ax.set_axisbelow(True)
fig.text(.05,.024,'Nature, рис. 3a. Синие — опорные группы, оранжевые — расчётные сценарии.',
         fontsize=9.6,color=ink)
fig.tight_layout(rect=(0,.06,1,1))
p=here/'S-10.svg'
fig.savefig(p,facecolor='white',metadata={'Date':None,'Title':'Доступ к встречам и образование связей'})
p.write_text('\n'.join(x.rstrip() for x in p.read_text(encoding='utf-8').splitlines())+'\n',
             encoding='utf-8',newline='\n')
with (here/'S-10-area.csv').open(encoding='utf-8-sig',newline='') as stream:
    area=list(csv.DictReader(stream))
values=[int(r['share_pct']) for r in area]
assert [r['component'] for r in area]==['exposure','within_setting_friending','settings_composition']
assert sum(values)==100
fig,ax=plt.subplots(figsize=(7.1,4.0))
ax.set_title('Из чего складывается различие зон',fontweight='bold',color=ink,fontsize=15)
bars=ax.barh(range(3),values,color=[blue,rust,'#6d8198'],height=.54)
ax.set_yticks(range(3),['Состав окружения','Связи внутри среды','Разные типы среды'])
ax.invert_yaxis()
ax.set(xlabel='Доля расчётного разрыва, %',xlim=(0,100))
ax.bar_label(bars,labels=[f'{v}%' for v in values],padding=4,fontsize=12)
ax.grid(axis='x',alpha=.16)
ax.set_axisbelow(True)
fig.text(.05,.024,'Nature, рис. 3b и текст. Сравнение крайних пятых почтовых зон.',fontsize=9.6,color=ink)
fig.tight_layout(rect=(0,.06,1,1))
p=here/'S-10-fig2-areas.svg'
fig.savefig(p,facecolor='white',metadata={'Date':None,'Title':'Из чего складывается различие зон'})
p.write_text('\n'.join(x.rstrip() for x in p.read_text(encoding='utf-8').splitlines())+'\n',
             encoding='utf-8',newline='\n')
