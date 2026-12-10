"""Reproduce the observed Zachary network in S-04 using NetworkX 3.5."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import networkx as nx
g=nx.karate_club_graph()
assert (g.number_of_nodes(),g.number_of_edges())==(34,78)
bridges=list(nx.bridges(g))
assert bridges==[(0,11)]
assert sum(g.nodes[u]['club']!=g.nodes[v]['club'] for u,v in g.edges())==11
assert sum(span==3 for _,_,span in nx.local_bridges(g))==10
pos=nx.spring_layout(g,seed=798,weight=None,iterations=250)
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'gumanitar-S04'})
fig,ax=plt.subplots(figsize=(7.1,5.0))
same=[(u,v) for u,v in g.edges() if g.nodes[u]['club']==g.nodes[v]['club'] and (u,v) not in bridges]
other=[(u,v) for u,v in g.edges() if g.nodes[u]['club']!=g.nodes[v]['club']]
nx.draw_networkx_edges(g,pos,ax=ax,edgelist=same,edge_color='#98a6bc',width=1.0,alpha=.72)
nx.draw_networkx_edges(g,pos,ax=ax,edgelist=other,edge_color='#725a99',width=1.3,style='dotted',alpha=.9)
nx.draw_networkx_edges(g,pos,ax=ax,edgelist=bridges,edge_color='#b0353c',width=2.8)
for group,colour,marker in [('Mr. Hi','#155a84','o'),('Officer','#99451b','s')]:
    nx.draw_networkx_nodes(g,pos,ax=ax,nodelist=[i for i in g if g.nodes[i]['club']==group],
                           node_color=colour,node_shape=marker,node_size=205,edgecolors='white',linewidths=.6)
nx.draw_networkx_labels(g,pos,ax=ax,font_size=7.6,font_family='DejaVu Sans',font_color='white')
ax.set_axis_off()
ax.set_title('34 участника клуба карате',fontsize=17,fontweight='bold',color='#152539')
fig.text(.06,.069,'Цвет и форма — группа после раскола. Красное ребро 0–11 — единственный мост.',
         fontsize=10,color='#34465c')
fig.text(.06,.033,'Пунктир — 11 исходных связей между будущими группами. Данные Закари, NetworkX.',
         fontsize=10,color='#34465c')
fig.tight_layout(rect=(0,.10,1,1))
p=Path(__file__).with_name('S-04-fig1-karate.svg')
fig.savefig(p,facecolor='white',metadata={'Date':None,'Title':'Граф участников клуба карате'})
p.write_text('\n'.join(x.rstrip() for x in p.read_text(encoding='utf-8').splitlines())+'\n',
             encoding='utf-8',newline='\n')