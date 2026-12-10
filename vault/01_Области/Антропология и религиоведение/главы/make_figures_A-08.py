"""Render four selected Pew 2020 benchmark places on Natural Earth 110m land."""
from pathlib import Path
import csv
import json
from decimal import Decimal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

here=Path(__file__).parent
ink='#17283b'
geo=json.loads((here/'A-08-ne110-land.geojson').read_text(encoding='utf-8-sig'))
assert geo.get('type')=='FeatureCollection'
with (here/'A-08-composition.csv').open(encoding='utf-8',newline='') as stream:
    rows=list(csv.DictReader(stream))
keys=[r['country_key'] for r in rows]
shares=[Decimal(r['share_pct']) for r in rows]
assert keys==['BRA','IND','THA','IDN']
assert shares==list(map(Decimal,['80.7','79.4','94.4','87.0']))
assert all(row['year']=='2020' for row in rows)
land=[]
for feature in geo['features']:
    geom=feature['geometry']
    coords = [geom['coordinates']] if geom['type']=='Polygon' else geom['coordinates']
    assert geom['type'] in {'Polygon','MultiPolygon'}
    land.extend(group[0] for group in coords if group)
assert len(land)>100

plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-A08'})
fig=plt.figure(figsize=(7.8,5.25),facecolor='white')
ax=fig.add_axes([.055,.33,.89,.54])
ax.add_collection(PolyCollection(land,facecolors='#e2e8ee',edgecolors='#a6b7c8',linewidths=.35))
ax.set(xlim=(-178,180),ylim=(-58,81),aspect='equal')
ax.set_axis_off()
colors=['#1b587b','#8b5315','#75466f','#1c6659']
fig.text(.065,.95,'Четыре страны в оценках Pew за 2020 год',fontsize=15,fontweight='bold',color=ink)
fig.text(.065,.902,'Метки — выбранные примеры, не границы религий.',fontsize=10,color='#465a6d')
positions=[(.06,.232),(.52,.232),(.06,.122),(.52,.122)]
for i,(row,share,color,(x,y)) in enumerate(zip(rows,shares,colors,positions),start=1):
    lon,lat=float(row['longitude']),float(row['latitude'])
    ax.scatter(lon,lat,s=192,c=color,edgecolors='white',linewidths=1.2,zorder=3)
    ax.text(lon,lat,str(i),ha='center',va='center',fontsize=9,fontweight='bold',color='white',zorder=4)
    fig.text(x+.055,y,f'{row["country_ru"]} — {share:.1f}%'.replace('.',','),color=ink,fontsize=12,fontweight='bold')
    fig.text(x+.055,y-.039,row['group_ru'],color='#465a6d',fontsize=10)
    fig.text(x+.016,y-.005,str(i),color='white',fontsize=9,fontweight='bold',ha='center',va='center',
             bbox={'boxstyle':'circle,pad=.22','fc':color,'ec':'none'})
fig.text(.065,.035,'Доля от населения каждой страны. Источники: Pew, приложение B; Natural Earth, суша 1:110 млн.',fontsize=8,color='#465a6d')
out=here/'A-08-fig4-composition.svg'
fig.savefig(out,metadata={'Date':None})
out.write_text('\n'.join(line.rstrip() for line in out.read_text(encoding='utf-8').splitlines())+'\n',
               encoding='utf-8',newline='\n')