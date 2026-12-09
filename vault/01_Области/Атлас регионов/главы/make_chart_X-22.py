"""Reproduce the X-22 Gini plot from the archived FRED table CSV."""
from pathlib import Path
import csv
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

root=Path(__file__).resolve().parent
csv_file=Path(sys.argv[1]) if len(sys.argv)>1 else root/'X-22-gini-fred.csv'
output=Path(sys.argv[2]) if len(sys.argv)>2 else root/'X-22.svg'
with csv_file.open(encoding='utf-8-sig',newline='') as source:
    data={int(r['year']):float(r['gini']) for r in csv.DictReader(source)}
assert list(data)==list(range(1967,2026))
assert data[1967]==.397 and data[2025]==.490
breaks=(1993,2013,2017)
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x22'})
fig,ax=plt.subplots(figsize=(11,6),facecolor='#f6f0e2')
fig.subplots_adjust(left=.1,right=.963,top=.75,bottom=.18)
ax.set_facecolor('#fffbf3')
ax.set(xlim=(1966,2026),ylim=(.36,.51),xticks=[1967,1975,1985,1995,2005,2015,2025],
       yticks=[.36,.39,.42,.45,.48,.51])
ax.yaxis.set_major_formatter(FuncFormatter(lambda n,_:f'{n:.2f}'.replace('.',',')))
ax.grid(axis='y',color='#d9ccad',linewidth=.65)
ax.spines[['top','right']].set_visible(False)
ax.tick_params(colors='#40342b',labelsize=9)
starts=(1967,*breaks)
ends=(*breaks,2026)
for a,b in zip(starts,ends):
    years=list(range(a,b))
    ax.plot(years,[data[y] for y in years],marker='o',ms=2.7,lw=2.3,color='#316c80',zorder=3)
for y,position in zip(breaks,[(1990,.499),(2009,.412),(2020,.391)]):
    ax.axvline(y-.5,color='#917756',linestyle='--',linewidth=.85,alpha=.72)
    ax.annotate(str(y),xy=(y-.5,data[y]-.004),xytext=position,color='#62472f',ha='center',fontsize=9,
                arrowprops={'arrowstyle':'-','color':'#9a805e','linewidth':.7})
fig.text(.1,.909,'Неравенство денежных доходов домохозяйств США',fontsize=17.6,color='#2b2420',weight='bold')
fig.text(.1,.847,'Индекс Джини · все домохозяйства · 1967–2025 · шкала не начинается с нуля',fontsize=9.8,color='#5d4b3b')
fig.text(.1,.062,'Бюро переписи США через FRED, серия GINIALLRH. Прерывистые переходы — изменения метода.',fontsize=8.5,color='#5d4b3b')
fig.savefig(output,format='svg',metadata={'Date':None})
if len(sys.argv)>3 and sys.argv[3]=='preview': fig.savefig(output.with_suffix('.png'),dpi=115)
plt.close(fig)
output.write_text('\n'.join(line.rstrip() for line in output.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
