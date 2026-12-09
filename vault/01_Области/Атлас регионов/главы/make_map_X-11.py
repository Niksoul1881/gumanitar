"""Build the X-11 orientation map from Natural Earth ne_50m_land.geojson.

Usage: python make_map_X-11.py <ne_50m_land.geojson> <output.svg>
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
matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x11'})
fig,ax=plt.subplots(figsize=(10.5,8),facecolor='#f6f0e2')
fig.subplots_adjust(left=.065,right=.935,top=.827,bottom=.115)
west,east,south,north=100,127,1,29
ax.set_facecolor('#e7eff0')
ax.set(xlim=(west,east),ylim=(south,north),xticks=[100,105,110,115,120,125],yticks=[5,10,15,20,25])
ax.set_aspect(1.035)
ax.tick_params(colors='#493a2d',length=3,labelsize=9)
ax.set_xticklabels([f'{x}° в. д.' for x in [100,105,110,115,120,125]])
ax.set_yticklabels([f'{y}° с. ш.' for y in [5,10,15,20,25]])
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
for lon,lat,caption in ((111.3,25.9,'Материковый Китай'),(105.4,16.3,'Вьетнам'),(123.7,13.3,'Филиппины'),(115.8,5.6,'Борнео')):
    ax.text(lon,lat,caption,ha='center',va='center',color='#32261e',fontsize=10,zorder=4,
            bbox={'boxstyle':'round,pad=.2','fc':'#f6eddc','ec':'none','alpha':.88})
ax.text(112.6,14.4,'Южно-Китайское\nморе',ha='center',va='center',color='#254c60',fontsize=16,weight='medium',zorder=5)
ax.annotate('Тайвань',xy=(121,23.65),xytext=(124.25,24.5),ha='center',fontsize=11,color='#32261e',
            arrowprops={'arrowstyle':'-','color':'#6a5747','linewidth':1},zorder=5)
ax.annotate('Тайваньский\nпролив',xy=(119.6,24),xytext=(117.6,27.5),ha='center',va='center',fontsize=10,color='#254c60',
            arrowprops={'arrowstyle':'-','color':'#456877','linewidth':1},zorder=5)
fig.text(.1,.938,'Тайвань и Южно-Китайское море',fontsize=23,color='#2b2420',weight='bold')
fig.text(.1,.893,'Географические ориентиры · без морских зон и политических границ',fontsize=11,color='#5d4b3b')
fig.text(.1,.039,'Физическая геометрия: Natural Earth, 1:50m · обзорная карта, не для навигации',fontsize=9,color='#5d4b3b')
fig.savefig(out,format='svg',metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8',newline='\n')
