"""Render English regions from ONS generalized boundary data and counts derived from TS027."""
from pathlib import Path
import csv,json,sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
here=Path(__file__).resolve().parent
shape=Path(sys.argv[1]) if len(sys.argv)>1 else here/"A-13-england.geojson"
data=Path(sys.argv[2]) if len(sys.argv)>2 else here/"A-13-english-regions.csv"
out=Path(sys.argv[3]) if len(sys.argv)>3 else here/"A-13-fig4-english-identity.svg"
with data.open(encoding="utf-8-sig",newline="") as stream:
    rows={r["region_code"]:r for r in csv.DictReader(stream)}
features={f["properties"]["RGN21CD"]:f for f in json.loads(shape.read_text(encoding="utf-8-sig"))["features"]}
assert len(rows)==len(features)==9 and rows.keys()==features.keys()
names=["Северо-Восток","Северо-Запад","Йоркшир и Хамбер","Восточный Мидленд","Западный Мидленд","Восточная Англия","Лондон","Юго-Восток","Юго-Запад"]
loc=[(-1.9,54.89),(-2.70,54.12),(-1.23,54.),(-0.88,52.95),(-2.28,52.55),(0.52,52.15),(-0.12,51.51),(-0.50,51.1),(-3.57,50.75)]
def fmt(a):return f"{a:.1f}".replace(".",",")+" %"
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"path","svg.hashsalt":"gumanitar-ts027-english-only-v1","figure.facecolor":"#fffdfa"})
f=plt.figure(figsize=(7.1,5.75))
f.text(.055,.949,"«Только английская» идентичность",fontsize=18,fontweight="bold",color="#203243")
f.text(.055,.899,"Доля обычных жителей региона, перепись 2021 года",fontsize=11,color="#3c5265")
ax=f.add_axes([.055,.16,.51,.69])
ax.set_axis_off()
ax.set_xlim(-5.76,1.93);ax.set_ylim(49.85,56.02);ax.set_aspect(1/np.cos(np.radians(53)))
norm=Normalize(8,19);cmap=plt.colormaps["Blues"]
for i,key in enumerate(sorted(rows),1):
    row=rows[key]; g=features[key]["geometry"]
    n=int(row["english_only"]); tot=int(row["population"])
    value=100*n/tot
    assert abs(value-float(row["english_only_pct"]))<.000051
    poly=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
    for rings in poly:
        points=[];codes=[]
        for ring in rings:
            if len(ring)<4:continue
            points.extend(ring);codes.extend([MplPath.MOVETO]+[MplPath.LINETO]*(len(ring)-2)+[MplPath.CLOSEPOLY])
        if points:ax.add_patch(PathPatch(MplPath(points,codes),facecolor=cmap(norm(value)),edgecolor="#f4f3ef",lw=.55))
    x,y=loc[i-1]
    if i==7:
        ax.annotate("7",xy=(x,y),xytext=(1.03,50.8),textcoords="data",ha="center",va="center",fontsize=8,fontweight="bold",color="#13283c",bbox=dict(boxstyle="circle,pad=.2",fc="#fffdfa",ec="#365c76",lw=.8),arrowprops=dict(arrowstyle="-",color="#365c76",lw=.9))
    else:
        ax.text(x,y,str(i),ha="center",va="center",fontsize=8,fontweight="bold",color="#13283c",bbox=dict(boxstyle="circle,pad=.18",fc="#fffdfa",ec="#365c76",lw=.65))
    yy=.821-.066*(i-1)
    f.text(.56,yy,f"{i}.  {names[i-1]}",fontsize=10,color="#203243")
    f.text(.94,yy,fmt(value),fontsize=10,color="#203243",ha="right",fontweight="bold")
cax=f.add_axes([.58,.192,.36,.027])
cb=f.colorbar(ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation="horizontal",ticks=[8,13.5,19])
cb.set_ticklabels(["8 %","13,5 %","19 %"])
cb.ax.tick_params(labelsize=8,length=0)
cb.outline.set_visible(False)
f.text(.055,.103,"Источник: ONS, TS027 (v3). Девять английских регионов, не вся Великобритания.",fontsize=8.3,color="#3c5265")
f.text(.055,.065,"Contains OS data © Crown copyright and database right 2021.",fontsize=7.6,color="#3c5265")
f.text(.055,.034,"Contains National Statistics data © Crown copyright and database right 2021.",fontsize=7.6,color="#3c5265")
f.savefig(out,metadata={"Date":None,"Title":"Только английская идентичность в девяти регионах Англии, 2021"})
svg=out.read_text(encoding="utf-8")
out.write_text("\n".join(line.rstrip() for line in svg.splitlines())+"\n",encoding="utf-8",newline="\n")
if len(sys.argv)>4:f.savefig(sys.argv[4],dpi=138)
