"""Reproduce the two author-created SVG figures for H-36."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

here = Path(__file__).parent
plt.rcParams.update(dict([
    ('font.family', 'DejaVu Sans'), ('svg.hashsalt', 'gumanitar-H36'),
    ('axes.spines.top', False), ('axes.spines.right', False),
    ('axes.labelcolor', '#203a52'), ('xtick.color', '#203a52'), ('ytick.color', '#203a52')
]))
blue, orange, ink = '#155a84', '#a64b20', '#172535'
def frame(title, note):
    fig, ax = plt.subplots(figsize=(7.1, 4.1))
    ax.set_title(title, loc='left', fontsize=17, pad=15, color=ink, fontweight='bold')
    ax.set_axisbelow(True)
    fig.text(.045, .023, note, fontsize=11, color='#374a60')
    return fig, ax
def save(fig, name, title):
    fig.tight_layout(rect=(0, .07, 1, 1))
    path = here / name
    fig.savefig(path, facecolor='#fff', metadata={'Date': None, 'Title': title})
    path.write_text('\n'.join(line.rstrip() for line in path.read_text(encoding='utf-8').splitlines())+'\n',
                    encoding='utf-8', newline='\n')
    plt.close(fig)
with (here/'H-36-oil.csv').open(encoding='utf-8', newline='') as stream:
    points = [(int(r['year']), float(r['world_bank_crude_oil_average_nominal_usd_per_bbl']))
              for r in csv.DictReader(stream)]
xs, ys = zip(*points)
title = 'Мировая цена нефти, 1982–1991'
fig, ax = frame(title, 'Всемирный банк · Pink Sheet · годовой номинальный ряд')
ax.set_ylabel('Долларов за баррель', fontsize=12)
ax.set(xlim=(1981.8, 1991.25), ylim=(0, 37), xticks=[1982,1984,1986,1988,1990,1991])
ax.grid(axis='y', alpha=.2)
ax.plot(xs, ys, 'o-', color=blue, linewidth=2.7, markersize=5)
ax.plot(xs[3:5], ys[3:5], 'o-', color=orange, linewidth=3.0, markersize=6)
for x, y, offset in [(1985,27.2,(6,10)),(1986,14.4,(-6,-19)),(1990,22.9,(-15,10)),(1991,19.4,(-6,-19))]:
    ax.annotate(f'{y:.1f}'.replace('.', ','), (x,y), textcoords='offset points', xytext=offset,
                color=orange if x in (1985,1986) else blue, fontsize=11, fontweight='bold')
save(fig, 'H-36.svg', title)

title = 'Две встречи декабря 1991 года'
fig, ax = frame(title, 'Координаты приблизительные · границы не показаны')
ax.set(xlim=(11,88), ylim=(36,60))
ax.set_xlabel('Восточная долгота', fontsize=12)
ax.set_ylabel('Северная широта', fontsize=12)
ax.xaxis.set_major_locator(MultipleLocator(15))
ax.yaxis.set_major_locator(MultipleLocator(5))
ax.xaxis.set_major_formatter(lambda x, pos: f'{x:.0f}°')
ax.yaxis.set_major_formatter(lambda y, pos: f'{y:.0f}°')
ax.grid(alpha=.21)
for x,y,label,offset,align in [
    (23.95,52.62,'Вискули\n8 декабря',(8,5),'left'),
    (76.91,43.25,'Алма-Ата\n21 декабря',(-8,8),'right')
]:
    ax.scatter(x,y,s=51,color=blue,zorder=3)
    ax.annotate(label,(x,y),textcoords='offset points',xytext=offset,ha=align,
                fontsize=13,fontweight='bold',color=blue)
save(fig, 'H-36-fig3-places.svg', title)
