"""Plot the main river courses on generalized Natural Earth 1:50m physical vectors."""
from pathlib import Path
import tempfile,json,hashlib,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import PathPatch
from matplotlib.path import Path as PlotPath

sha={
    'land':'E874B27A51D146452BE360CAFB3CC50C86001074A67D534113E6534682F9826B',
    'rivers_lake_centerlines':'F286E0CE978FDE999CA2D7A78C764BE08542E19B63CDED52B05C12D5173CCC51',
    'lakes':'D350B75978B26FE839B797C2C529B2FB8F47FB3983C03F4964E36D5DF9378A52',
}
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(tempfile.gettempdir())
out=Path(sys.argv[2]) if len(sys.argv)>2 else p/'X-01.svg'
def data(n):
    raw=(p/f'gumanitar-x01-ne_50m_{n}.json').read_bytes()
    if hashlib.sha256(raw).hexdigest().upper()!=sha[n]:
        raise ValueError(f'Unexpected source digest for {n}')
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
        if max(x for x,y in layer)<23 or min(x for x,y in layer)>143 or max(y for x,y in layer)<39 or min(y for x,y in layer)>80:
            continue
        vertices=[]; codes=[]
        for ring in rings:
            vertices.extend(ring)
            codes.extend([PlotPath.MOVETO]+[PlotPath.LINETO]*(len(ring)-2)+[PlotPath.CLOSEPOLY])
        ax.add_patch(PathPatch(PlotPath(vertices,codes),facecolor=face,edgecolor=edge,linewidth=0.36,zorder=z))
def lines(geom):
    if geom['type']=='MultiLineString': return geom['coordinates']
    if geom['type']=='LineString': return [geom['coordinates']]
    raise ValueError(geom['type'])

matplotlib.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'gumanitar-x01'})
fig,ax=plt.subplots(figsize=(11.2,5.6),facecolor='#f6f0e2')
fig.subplots_adjust(left=.055,right=.968,top=.88,bottom=.18)
ax.set(xlim=(23,143),ylim=(39,80),xticks=[25,50,75,100,125],yticks=[40,50,60,70,80],facecolor='#d3eaf0')
ax.set_aspect(1.7)
ax.set_xticklabels(['25° в. д.','50°','75°','100°','125°'])
ax.set_yticklabels(['40° с. ш.','50°','60°','70°','80°'])
ax.tick_params(colors='#405961',size=0,labelsize=9)
for spine in ax.spines.values(): spine.set_color('#aabfc0')
ax.set_axisbelow(False)
ax.grid(color='#635e48',alpha=.20,linewidth=.55,linestyle=':')
area(ax,polygons(data('land')),'#f3d9a6','#9a8b6c',1)
area(ax,polygons(data('lakes')),'#d3eaf0','#789da3',2)
selected={'Volga':'#00537b','Don':'#00537b','Pechora':'#00537b','Severnaya Dvina':'#00537b','Ob':'#00537b','Yenisey':'#00537b','Lena':'#00537b'}
used=set()
for f in data('rivers_lake_centerlines'):
    name=f['properties'].get('name_en')
    if name not in selected: continue
    used.add(name)
    ax.add_collection(LineCollection(lines(f['geometry']),linewidths=1.6,colors=selected[name],capstyle='round',zorder=4))
assert used==set(selected),(used,set(selected)-used)
label={'Волга':(45,53),'Дон':(37.4,47),'Северная Двина':(43.2,63),'Печора':(56.7,64.5),'Обь':(73.5,58.4),'Енисей':(87,58),'Лена':(119.5,62),'Каспийское\nморе':(49.0,41.8),'Карское море':(78,75.2),'Море Лаптевых':(118,75.5)}
for n,(x,y) in label.items():
    ax.text(x,y,n,ha='center',va='center',fontsize=9.4,color='#164254',zorder=5,bbox=dict(facecolor='#f9f4e9',edgecolor='none',alpha=.94,pad=1.5))
fig.text(.53,.937,'Крупные реки европейской части России и Сибири',ha='center',fontsize=14.5,weight='semibold',color='#173d43')
fig.text(.53,.112,'Синим выделены семь рек. Государственные границы, ледовый режим и судоходность не показаны.',ha='center',fontsize=9.1,color='#254952')
fig.text(.53,.073,'Долгота 23–143° в. д. · Natural Earth 1:50 млн · общественное достояние',ha='center',fontsize=8.5,color='#536a70')
fig.savefig(out,format='svg',metadata={'Date':None,'Creator':'Элитный гуманитарий','Description':'Обзорная карта рек на основе физических векторов Natural Earth, без государственных границ.'})

fig.savefig(out.with_name('X-01-map.png'),format='png',dpi=155,metadata={'Title':'Крупные реки европейской части России и Сибири','Source':'Natural Earth, public domain'})
