import json, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Rectangle, FancyArrow
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.path import Path
from matplotlib.patches import PathPatch
def MPh(p):
    verts=[];codes=[]
    for r in [p.exterior,*p.interiors]:
        c=list(r.coords)
        if len(c)<3: continue
        verts+=c;codes+=[Path.MOVETO]+[Path.LINETO]*(len(c)-2)+[Path.CLOSEPOLY]
    return PathPatch(Path(verts,codes))
from shapely.geometry import shape, box, Point
from shapely import affinity
plt.rcParams['font.family']='Liberation Sans'
D=json.load(open('/home/user/site/data.json'))
IDX=json.load(open('/home/user/site/index.json'))
OLD=set('AB AD AH AN AP BA BC BF BI BL BN BR BS BT BW CA CB CE CG CH CM CN CO CR CS CU CX DA DC DN DR EA EH EJ EM EP ER ES EX FA FC FE FG FH FI GA GB GC GD GE GI GM GO GR GS GU HA HH HI HS HU IA IN IR IS JH JP KL KP KS KX LA LB LC LG LI LM LW M2 MA MB MC ME MG MK ML MM MO MP MR MS MU NB NC NF NL NR OA OH OI PB PG PI PR PT RB RG RJ RL RM RS RT RU RW SA SB SC SD SF SI SK SM SO SR SS SU TC TF TH TR TT UB UC UP VA VC VI VP WA WB WE WI WO WR WS WT WW WY XG ZC'.split())
LAT0=43.6625; KX=math.cos(math.radians(LAT0))
ANG=-16.7  # rotate so Toronto's street grid is square to the page
def T(g):
    g=affinity.scale(g,xfact=KX*111.32,yfact=111.32,origin=(-79.3965,LAT0))
    return affinity.rotate(g,ANG,origin=(-79.3965,LAT0))
NAVY='#1e3765'; GOLD='#f2b705'
# frame: cover core campus
core=[T(shape(f['geometry'])) for f in D['coded'] if f['properties']['code'] not in ('CN','WR','ED','UY','RU','C1','C2','LH','ZC','BI','M2','JP','RG','ML','DN')]
from shapely.ops import unary_union
U=unary_union(core); x0,y0,x1,y1=U.bounds
pad=0.03; x0-=pad;y0-=pad;x1+=pad;y1+=pad
W_IN=11.0; H_IN=9.9
# fit aspect
w=x1-x0;h=y1-y0;ar=W_IN/H_IN
if w/h<ar: cx=(x0+x1)/2; w=h*ar; x0,x1=cx-w/2,cx+w/2
else: cy=(y0+y1)/2; h=w/ar; y0,y1=cy-h/2,cy+h/2
FRAME=box(x0,y0,x1,y1)
fig=plt.figure(figsize=(17,11))
ax=fig.add_axes([5.7/17,0.5/11,W_IN/17,H_IN/11])
ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.set_aspect('equal');ax.axis('off')
ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='#f4f2ec',ec='none',zorder=0))
def polys(g):
    if g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    if g.geom_type=='MultiPolygon': return list(g.geoms)
    if g.geom_type=='GeometryCollection': return [p for x in g.geoms for p in polys(x)]
    return []
def addpolys(feats,fc,ec,lw,z):
    P=[]
    for g in feats:
        if not g.is_valid: g=g.buffer(0)
        g=g.intersection(FRAME)
        for p in polys(g): P.append(MPh(p))
    ax.add_collection(PatchCollection(P,fc=fc,ec=ec,lw=lw,zorder=z))
gr=[(f['properties']['c'],T(shape(f['geometry']))) for f in D['green']]
addpolys([g for c,g in gr if c=='campus'],'#ebeef5','none',0,1)
addpolys([g for c,g in gr if c!='campus'],'#d5e6c8','none',0,2)
RW={'primary':5.5,'secondary':5,'tertiary':4.2,'residential':3.2,'unclassified':3,'living_street':2.5,'pedestrian':2.5,'service':1.4}
def lines(feats):
    out=[]
    for g in feats:
        g=g.intersection(FRAME)
        gs=[g] if g.geom_type=='LineString' else list(getattr(g,'geoms',[]))
        out+= [list(x.coords) for x in gs if x.geom_type=='LineString' and not x.is_empty]
    return out
rd=[(f['properties'],T(shape(f['geometry']))) for f in D['roads']]
for c,w in RW.items():
    ax.add_collection(LineCollection(lines([g for p,g in rd if p['c']==c]),colors='#cfcabf',linewidths=w+1,capstyle='round',zorder=3))
for c,w in RW.items():
    ax.add_collection(LineCollection(lines([g for p,g in rd if p['c']==c]),colors='white',linewidths=w,capstyle='round',zorder=4))
ax.add_collection(LineCollection(lines([g for p,g in rd if p['c']=='footway']),colors='#bdb7aa',linewidths=.35,linestyles=(0,(2,2)),zorder=4))
ctx=[(f['properties'],T(shape(f['geometry']))) for f in D['ctx']]
addpolys([g for p,g in ctx if not p.get('u')],'#dcd9d1','#c9c5bb',.2,5)
addpolys([g for p,g in ctx if p.get('u')],'#b9c6de','#a3b2cf',.2,5)
# street labels
import collections
seen=collections.defaultdict(list)
for p,g in rd:
    n=p.get('n')
    if not n or RW.get(p['c'],0)<3: continue
    g=g.intersection(FRAME.buffer(-0.02))
    gs=[g] if g.geom_type=='LineString' else list(getattr(g,'geoms',[]))
    for s in gs:
        if s.geom_type!='LineString' or s.length<0.18: continue
        m=s.interpolate(0.5,normalized=True)
        if any(m.distance(q)<0.35 for q in seen[n]): continue
        seen[n].append(m)
        a=s.coords[0];b=s.coords[-1];ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        if ang>90: ang-=180
        if ang<-90: ang+=180
        ax.text(m.x,m.y,n.upper(),fontsize=4.6 if RW[p['c']]<4 else 5.6,color='#5c6170',rotation=ang,ha='center',va='center',rotation_mode='anchor',zorder=6,fontweight='bold')
# coded buildings
CF=[(f['properties']['code'],T(shape(f['geometry']))) for f in D['coded']]
inframe={}
for code,g in CF:
    if g.geom_type=='Point':
        if FRAME.contains(g):
            ax.add_patch(plt.Circle((g.x,g.y),0.009,fc=NAVY,ec='white',lw=.6,zorder=8))
            inframe.setdefault(code,[]).append(g)
        continue
    gi=(g if g.is_valid else g.buffer(0)).intersection(FRAME)
    if gi.is_empty: continue
    P=[MPh(p) for p in polys(gi)]
    ax.add_collection(PatchCollection(P,fc=NAVY,ec='#14274a',lw=.3,zorder=7))
    inframe.setdefault(code,[]).append(gi)
# labels at a point inside the largest piece
from shapely.ops import polylabel
for code,gs in inframe.items():
    big=max(gs,key=lambda g:g.area if g.geom_type!='Point' else -1)
    if big.geom_type=='Point': pt=big; c='#14274a'; off=0.022
    else:
        bp=max(polys(big),key=lambda p:p.area); pt=polylabel(bp,0.001); c='white'; off=0
    small=big.geom_type=='Point' or big.area<0.0006
    if small:
        ax.text(pt.x+off+0.012,pt.y,code,fontsize=5.6,fontweight='bold',color=NAVY,ha='left',va='center',zorder=9,
                bbox=dict(boxstyle='square,pad=0.08',fc='white',ec='none',alpha=.85))
    else:
        ax.text(pt.x,pt.y,code,fontsize=6.3,fontweight='bold',color='white',ha='center',va='center',zorder=9)
# grid A-F rows, 1-5 cols like the old map
NC,NR=5,6
gx=[x0+(x1-x0)*i/NC for i in range(NC+1)]; gy=[y1-(y1-y0)*j/NR for j in range(NR+1)]
for x in gx[1:-1]: ax.plot([x,x],[y0,y1],color=NAVY,lw=.4,alpha=.35,zorder=10)
for y in gy[1:-1]: ax.plot([x0,x1],[y,y],color=NAVY,lw=.4,alpha=.35,zorder=10)
ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='none',ec=NAVY,lw=2,zorder=11))
for i in range(NC):
    cx=(gx[i]+gx[i+1])/2
    for yy,va in ((y1,'bottom'),(y0,'top')):
        ax.text(cx,yy+(0.012 if va=='bottom' else -0.012),str(i+1),ha='center',va=va,fontsize=10,fontweight='bold',color=NAVY,clip_on=False)
for j in range(NR):
    cy=(gy[j]+gy[j+1])/2
    for xx,ha in ((x0,'right'),(x1,'left')):
        ax.text(xx+(-0.012 if ha=='right' else 0.012),cy,'ABCDEF'[j],ha=ha,va='center',fontsize=10,fontweight='bold',color=NAVY,clip_on=False)
def gridref(g):
    p=g if g.geom_type=='Point' else polylabel(max(polys(g),key=lambda p:p.area),0.001)
    i=min(NC-1,int((p.x-x0)/(x1-x0)*NC)); j=min(NR-1,int((y1-p.y)/(y1-y0)*NR))
    return 'ABCDEF'[j]+str(i+1)
GRID={c:gridref(max(gs,key=lambda g:g.area if g.geom_type!='Point' else -1)) for c,gs in inframe.items()}
# north arrow (true north is rotated by ANG)
nx,ny=x1-0.12,y1-0.16
a=math.radians(ANG); L=0.09
ax.annotate('',xy=(nx-L*math.sin(a),ny+L*math.cos(a)),xytext=(nx,ny),arrowprops=dict(arrowstyle='-|>',color=NAVY,lw=1.5),zorder=12)
ax.text(nx-L*1.35*math.sin(a),ny+L*1.35*math.cos(a),'N',ha='center',va='center',fontsize=11,fontweight='bold',color=NAVY,zorder=12)
# scale bar 200 m
sx,sy=x0+0.06,y0+0.05
for k in range(4):
    ax.add_patch(Rectangle((sx+k*0.05,sy),0.05,0.012,fc=NAVY if k%2==0 else 'white',ec=NAVY,lw=.6,zorder=12))
for k,t in ((0,'0'),(2,'100'),(4,'200 m')):
    ax.text(sx+k*0.05,sy+0.02,t,ha='center',va='bottom',fontsize=6.5,color=NAVY,zorder=12)
# title block on map
fig.text(5.7/17+W_IN/17,0.06/11,'Footprints & streets © OpenStreetMap contributors (ODbL) via Overture Maps · Building codes: University of Toronto campus map, Dec. 2026',ha='right',va='bottom',fontsize=6.5,color='#566079')
# legend panel
fig.patches.append(Rectangle((0,0),5.4/17,1,transform=fig.transFigure,fc=NAVY,ec='none',zorder=-1))
fig.text(0.3/17,1-0.35/11,'UNIVERSITY OF TORONTO',fontsize=19,fontweight='bold',color='white',va='top')
fig.text(0.3/17,1-0.72/11,'St. George Campus · Building codes 2026',fontsize=12,color='white',va='top')
rows=sorted(IDX,key=lambda r:r['code'])
y_top=1-1.25/11; lh=0.1095/11*1.0
ncol=2; per=math.ceil(len(rows)/ncol); colw=2.55/17
fig.text(0.3/17,y_top+0.18/11,'CODE   BUILDING',fontsize=6.6,fontweight='bold',color='#c9d3ea',va='bottom')
fig.text(0.3/17+colw,y_top+0.18/11,'CODE   BUILDING',fontsize=6.6,fontweight='bold',color='#c9d3ea',va='bottom')
fig.text(0.3/17+colw-0.06/17,y_top+0.18/11,'GRID',fontsize=6.6,fontweight='bold',color='#c9d3ea',va='bottom',ha='right')
fig.text(0.3/17+2*colw-0.06/17,y_top+0.18/11,'GRID',fontsize=6.6,fontweight='bold',color='#c9d3ea',va='bottom',ha='right')
def short(n,maxc=40):
    return n if len(n)<=maxc else n[:maxc-1].rstrip()+'…'
for k,r in enumerate(rows):
    c,i=divmod(k,per); x=0.3/17+c*colw; y=y_top-i*lh
    new=r['code'] not in OLD
    fig.text(x,y,r['code'],fontsize=6.6,fontweight='bold',color='white',va='top')
    fig.text(x+0.3/17,y,short(r['name']),fontsize=6.3,color='white',va='top')
    fig.text(x+colw-0.06/17,y,GRID.get(r['code'],'inset'),fontsize=6.3,color='#c9d3ea',va='top',ha='right')
yb=y_top-per*lh-0.12/11
fig.text(0.3/17,yb,'"inset": off this sheet, see list below.',fontsize=6.4,color='#c9d3ea',va='top')
off=[r for r in rows if r['code'] not in GRID]
txt='Off sheet: '+';  '.join(f"{r['code']} {r['address']}" for r in off)
import textwrap
fig.text(0.3/17,yb-0.17/11,'\n'.join(textwrap.wrap(txt,118)),fontsize=6.1,color='white',va='top',linespacing=1.3)
fig.savefig('/mnt/project-files/campus-map/uoft-st-george-campus-map.pdf')
fig.savefig('/tmp/work/preview.png',dpi=110)
print('offsheet',[r['code'] for r in off]); print('rows per col',per)
