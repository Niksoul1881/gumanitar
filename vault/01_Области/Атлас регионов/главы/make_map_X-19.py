"""Build the X-19 orientation map from Natural Earth ne_50m_land.geojson.

Usage: python make_map_X-19.py <ne_50m_land.geojson> <output.svg>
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
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x19'})
fig,ax=plt.subplots(figsize=(10.5,7.3),facecolor='#f6f0e2')
fig.subplots_adjust(left=.065,right=.935,top=.827,bottom=.115)
west,east,south,north=23,61,11,38
ax.set_facecolor('#e7eff0')
ax.set(xlim=(west,east),ylim=(south,north),xticks=[25,30,35,40,45,50,55,60],yticks=[15,20,25,30,35])
ax.set_aspect(1.10)
ax.tick_params(colors='#493a2d',length=3,labelsize=9)
ax.set_xticklabels([f'{x}° в. д.' for x in [25,30,35,40,45,50,55,60]])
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
    (36.28,33.51,'Дамаск',(40.5,35.8)),
    (35.21,31.77,'Иерусалим',(29.7,30.8)),
    (44.21,15.35,'Сана',(46.4,17.1)),
]
for lon,lat,caption,label in markers:
    ax.plot(lon,lat,'o',color='#8c4635',mec='#fff9ef',ms=6,zorder=6)
    ax.annotate(caption,xy=(lon,lat),xytext=label,ha='center',fontsize=12,weight='medium',
                color='#332821',arrowprops={'arrowstyle':'-','color':'#6a5747','linewidth':1},
                bbox={'boxstyle':'round,pad=.15','fc':'#f6eddc','ec':'none','alpha':.88},zorder=7)
for lon,lat,text in [(29,35.8,'Средиземное море'),(51.5,27.0,'Персидский\nзалив'),(50.9,14,'Аравийское море')]:
    ax.text(lon,lat,text,ha='center',va='center',color='#28536a',fontsize=10,style='italic',zorder=5)
fig.text(.1,.938,'География трёх исторических примеров',fontsize=20,color='#2b2420',weight='bold')
fig.text(.1,.893,'Восточное Средиземноморье и Аравийский полуостров · без границ и зон контроля',fontsize=10.4,color='#5d4b3b')
fig.text(.1,.039,'Физическая геометрия: Natural Earth, 1:50m · обзорная карта, не для навигации',fontsize=9,color='#5d4b3b')
fig.savefig(out,format='svg',metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
