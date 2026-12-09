"""Build the X-24 orientation map from Natural Earth ne_50m_land.geojson.

Usage: python make_map_X-24.py <ne_50m_land.geojson> <output.svg>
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
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x24'})
fig,ax=plt.subplots(figsize=(10.5,7.3),facecolor='#f6f0e2')
fig.subplots_adjust(left=.065,right=.935,top=.827,bottom=.115)
west,east,south,north=62,97,10,38
ax.set_facecolor('#e7eff0')
ax.set(xlim=(west,east),ylim=(south,north),xticks=[65,70,75,80,85,90,95],yticks=[15,20,25,30,35])
ax.set_aspect(1.10)
ax.tick_params(colors='#493a2d',length=3,labelsize=9)
ax.set_xticklabels([f'{x}° в. д.' for x in [65,70,75,80,85,90,95]])
ax.set_yticklabels([f'{y}° с. ш.' for y in [15,20,25,30,35]])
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
    (74.36,31.52,'Лахор · 1999',(69.6,29.9),'#8c4635'),
    (74.80,34.08,'Сринагар',(69.3,36.3),'#315a70'),
    (77.17,31.10,'Симла · 1972',(82.4,32.6),'#8c4635'),
    (67.01,24.86,'Карачи · 1949, 1960',(69.4,23.2),'#8c4635'),
    (90.41,23.81,'Дакка · 1971',(91.4,21.5),'#315a70'),
]
for lon,lat,caption,label,color in markers:
    ax.plot(lon,lat,'o',color=color,mec='#fff9ef',ms=6,zorder=6)
    ax.annotate(caption,xy=(lon,lat),xytext=label,ha='center',fontsize=11.4,weight='medium',
                color='#332821',arrowprops={'arrowstyle':'-','color':'#6a5747','linewidth':1},
                bbox={'boxstyle':'round,pad=.15','fc':'#f6eddc','ec':'none','alpha':.88},zorder=7)
for lon,lat,text in [(69.4,15.2,'Аравийское море'),(88,15.2,'Бенгальский залив')]:
    ax.text(lon,lat,text,ha='center',va='center',color='#28536a',fontsize=10,style='italic',zorder=5)
fig.text(.1,.938,'География соглашений и исторических эпизодов',fontsize=18.5,color='#2b2420',weight='bold')
fig.text(.1,.895,'Коричневые точки — места подписания. Синие — другие ориентиры главы.',fontsize=10.4,color='#5d4b3b')
fig.text(.1,.049,'Физическая геометрия: Natural Earth, 1:50m · государственные границы и линии контроля не показаны',fontsize=8.5,color='#5d4b3b')
fig.savefig(out,format='svg',metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
