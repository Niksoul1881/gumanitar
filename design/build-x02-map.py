from pathlib import Path
import tempfile,hashlib,json,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as PlotPath
from matplotlib.patches import PathPatch

# Natural Earth, public domain. The base is deliberately not a reconstruction of past borders.
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path(tempfile.gettempdir())
out=Path(sys.argv[2]) if len(sys.argv)>2 else base/'X-02-map.png'
data_files={
    'land':('gumanitar-x01-ne_50m_land.json','E874B27A51D146452BE360CAFB3CC50C86001074A67D534113E6534682F9826B'),
    'lakes':('gumanitar-x01-ne_50m_lakes.json','D350B75978B26FE839B797C2C529B2FB8F47FB3983C03F4964E36D5DF9378A52'),
    'cities':('gumanitar-x02-ne_10m_populated_places.json','9B8E3DE09048EF00DFC70357DBB9FA324493F214B5E0AE4DAF1AA79A8D10116B'),
}
def data(key):
    name,digest=data_files[key]
    raw=(base/name).read_bytes()
    if hashlib.sha256(raw).hexdigest().upper()!=digest:
        raise ValueError(f'Unexpected data for {key}')
    return json.loads(raw)['features']
def polygons(features):
    for feat in features:
        g=feat['geometry']
        if not g: continue
        if g['type']=='Polygon':
            yield g['coordinates']
        elif g['type']=='MultiPolygon':
            yield from g['coordinates']
def area(ax,polys,face,edge,z):
    for rings in polys:
        layer=rings[0]
        if max(x for x,y in layer)<23 or min(x for x,y in layer)>74 or max(y for x,y in layer)<42 or min(y for x,y in layer)>68:
            continue
        vertices=[]; codes=[]
        for ring in rings:
            vertices.extend(ring)
            codes.extend([PlotPath.MOVETO]+[PlotPath.LINETO]*(len(ring)-2)+[PlotPath.CLOSEPOLY])
        ax.add_patch(PathPatch(PlotPath(vertices,codes),facecolor=face,edgecolor=edge,linewidth=0.36,zorder=z))
selected={
    'Moscow':('Москва',(12,-17)),
    'Saint Petersburg':('Санкт-Петербург',(-12,23)),
    'Veliky Novgorod':('Великий Новгород',(-27,-24)),
    'Arkhangelsk':('Архангельск',(14,-4)),
    'Kazan':('Казань',(12,-14)),
    'Tobolsk':('Тобольск',(-17,15)),
    'Astrakhan':('Астрахань',(16,-3)),
}
matplotlib.rcParams.update({'font.family':'DejaVu Sans'})
fig,ax=plt.subplots(figsize=(11.2,6.1),facecolor='#f6f0e2')
fig.subplots_adjust(left=.075,right=.965,top=.88,bottom=.18)
ax.set(xlim=(23,74),ylim=(42,68),xticks=[25,35,45,55,65],yticks=[45,50,55,60,65],facecolor='#d3eaf0')
ax.set_aspect(1.7)
ax.set_xticklabels(['25° в. д.','35°','45°','55°','65°'])
ax.set_yticklabels(['45° с. ш.','50°','55°','60°','65°'])
ax.tick_params(colors='#405961',size=0,labelsize=9)
for spine in ax.spines.values(): spine.set_color('#aabfc0')
ax.set_axisbelow(False)
ax.grid(color='#635e48',alpha=.20,linewidth=.55,linestyle=':')
area(ax,polygons(data('land')),'#f3d9a6','#9a8b6c',1)
area(ax,polygons(data('lakes')),'#d3eaf0','#789da3',2)
found={}
for row in data('cities'):
    name=row['properties'].get('NAME_EN')
    if name not in selected: continue
    if name in found: raise ValueError(f'Duplicate coordinates for {name}')
    found[name]=row['geometry']['coordinates']
assert found.keys()==selected.keys()
for name,(x,y) in found.items():
    label,(dx,dy)=selected[name]
    ax.scatter([x],[y],s=38,c='#8f342b',edgecolors='#fff3ef',linewidths=.8,zorder=5)
    ax.annotate(label,(x,y),xytext=(dx,dy),textcoords='offset points',ha='left' if dx>0 else 'right',va='center',fontsize=9.7,color='#4c231b',zorder=6,arrowprops=dict(arrowstyle='-',color='#8f342b',lw=.8),bbox=dict(facecolor='#fcf1de',edgecolor='none',alpha=.95,pad=2))
fig.text(.53,.937,'Города на историческом маршруте главы',ha='center',fontsize=15,weight='semibold',color='#173d43')
fig.text(.53,.107,'Показано положение городов, а не территория власти или даты присоединения.',ha='center',fontsize=9.2,color='#254952')
fig.text(.53,.069,'Современная физическая подложка · Natural Earth · общественное достояние',ha='center',fontsize=8.5,color='#536a70')
fig.savefig(out,format='png',dpi=155,metadata={'Title':'Города на историческом маршруте главы','Source':'Natural Earth, public domain'})
