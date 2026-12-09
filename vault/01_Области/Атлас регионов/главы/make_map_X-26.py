"""Build the X-26 orientation map from Natural Earth ne_50m_land.geojson.

Usage: python make_map_X-26.py <ne_50m_land.geojson> <output.svg>
The data layer contains physical land only, not jurisdiction or maritime boundaries.
"""
from pathlib import Path
import json
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as PlotPath
from matplotlib.patches import PathPatch

source,out=map(Path,sys.argv[1:3])
data=json.loads(source.read_text(encoding="utf-8-sig"))
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x26'})
fig,ax=plt.subplots(figsize=(11,8.0),facecolor='#f6f0e2')
fig.subplots_adjust(left=.065,right=.935,top=.827,bottom=.115)
west,east,south,north=-126,-24,-60,35
ax.set_facecolor('#e7eff0')
ax.set(xlim=(west,east),ylim=(south,north),xticks=[-120,-100,-80,-60,-40],yticks=[-60,-45,-30,-15,0,15,30])
ax.set_aspect(1.0)
ax.tick_params(colors='#493a2d',length=3,labelsize=9)
ax.set_xticklabels([f'{abs(x)}° '+('з. д.' if x<0 else 'в. д.') if x else '0°' for x in [-120,-100,-80,-60,-40]])
ax.set_yticklabels([f'{abs(y)}° '+('ю. ш.' if y<0 else 'с. ш.') if y else '0°' for y in [-60,-45,-30,-15,0,15,30]])
ax.grid(color='#91a5a8',linewidth=.45,alpha=.65,zorder=0)
ax.set_axisbelow(True)
for feat in data['features']:
    geom=feat['geometry']
    polys=[geom['coordinates']] if geom['type']=='Polygon' else geom['coordinates']
    if geom['type'] not in {'Polygon','MultiPolygon'}:
        raise ValueError(geom['type'])
    for poly in polys:
        xs,ys=zip(*((p[0],p[1]) for p in poly[0]))
        if max(xs)<west or min(xs)>east or max(ys)<south or min(ys)>north:
            continue
        vertices=[]; codes=[]
        for ring in poly:
            vertices.extend((p[0],p[1]) for p in ring)
            codes.extend([PlotPath.MOVETO]+[PlotPath.LINETO]*(len(ring)-2)+[PlotPath.CLOSEPOLY])
        patch=PathPatch(PlotPath(vertices,codes),facecolor='#e5cdaa',edgecolor='#846950',linewidth=.65,zorder=2)
        ax.add_patch(patch)
markers=[
    (-99.13,19.43,'Мехико · 1982',(-114,23.5),'#8c4635'),
    (-77.04,-12.05,'Лима · 1985–1990',(-92,-12.4),'#8c4635'),
    (-70.67,-33.45,'Сантьяго · с 2001',(-87.5,-32.8),'#3c715b'),
]
for lon,lat,caption,label,color in markers:
    ax.plot(lon,lat,'o',color=color,mec='#fff9ef',ms=6,zorder=6)
    ax.annotate(caption,xy=(lon,lat),xytext=label,ha='center',fontsize=11.4,weight='medium',
                color='#332821',arrowprops={'arrowstyle':'-','color':'#6a5747','linewidth':1},
                bbox={'boxstyle':'round,pad=.15','fc':'#f6eddc','ec':'none','alpha':.88},zorder=7)
for lon,lat,text in [(-107,-23,'Тихий\nокеан'),(-38,-27,'Атлантический\nокеан')]:
    ax.text(lon,lat,text,ha='center',va='center',color='#28536a',fontsize=10,style='italic',zorder=5)
fig.text(.1,.938,'География трёх латиноамериканских примеров',fontsize=19,color='#2b2420',weight='bold')
fig.text(.1,.894,'Долговой кризис Мексики, программа Перу и бюджетное правило Чили',fontsize=10.4,color='#5d4b3b')
fig.text(.1,.049,'Физическая геометрия: Natural Earth, 1:50m · государственные границы и месторождения не показаны',fontsize=8.5,color='#5d4b3b')
fig.savefig(out,format='svg',metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
