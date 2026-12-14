import json, pyarrow.parquet as pq
from shapely import wkb
from shapely.geometry import box, mapping, shape
W='/tmp/work/'
BB=box(-79.4125,43.6535,-79.3825,43.6725)
coded=json.load(open(W+'coded.geojson'))
cid={f['properties']['overture_id'] for f in coded['features']}
def rnd(g,n=6):
    def r(c):
        if isinstance(c[0],(int,float)): return [round(c[0],n),round(c[1],n)]
        return [r(x) for x in c]
    m=mapping(g); return {'type':m['type'],'coordinates':r(m['coordinates'])}
ctx=[];extra=[]
NEW={'Academic Wood Tower','Schwartz Reisman Innovation Campus','Daniels Architecture Commons'}
for b in pq.read_table(W+'bld.parquet').to_pylist():
    if b['id'] in cid: continue
    g=wkb.loads(b['geometry']).intersection(BB)
    if g.is_empty or g.geom_type not in('Polygon','MultiPolygon'): continue
    g=g.simplify(0.000006)
    n=(b['names'] or {}).get('primary')
    p={'u':1} if b['class']=='university' else {}
    if n: p['n']=n
    if n in NEW: p['u']=2
    ctx.append({'type':'Feature','properties':p,'geometry':rnd(g,5)})
roads=[]
keep={'motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street','service','pedestrian','footway'}
for s in pq.read_table(W+'seg.parquet').to_pylist():
    if s['subtype']!='road' or s['class'] not in keep: continue
    g=wkb.loads(s['geometry']).intersection(BB)
    if g.is_empty: continue
    p={'c':s['class']}
    n=(s['names'] or {}).get('primary')
    if n and s['class'] not in('footway','service'): p['n']=n
    roads.append({'type':'Feature','properties':p,'geometry':rnd(g.simplify(0.00001),5)})
green=[]
for l in pq.read_table(W+'lu.parquet').to_pylist():
    if l['subtype']=='education' and l['class'] in ('university','college'):
        pass
    elif l['class'] not in ('park','grass','pitch','garden','recreation_ground','playground','track','stadium','village_green','cemetery'): 
        if l['subtype'] not in ('park','recreation'): continue
    g=wkb.loads(l['geometry'])
    if g.geom_type not in('Polygon','MultiPolygon'): continue
    g=g.intersection(BB)
    if g.is_empty or g.geom_type not in('Polygon','MultiPolygon'): continue
    green.append({'type':'Feature','properties':{'c':l['class'] if l['subtype']!='education' else 'campus'},'geometry':rnd(g.simplify(0.00001),5)})
cf=[{'type':'Feature','properties':{k:f['properties'][k] for k in('code','name','address','group')},'geometry':rnd(shape(f['geometry']).simplify(0.000003))} for f in coded['features']]
json.dump({'coded':cf,'ctx':ctx,'roads':roads,'green':green},open(W+'site/data.json','w'),separators=(',',':'))
import os; print(len(cf),len(ctx),len(roads),len(green), os.path.getsize(W+'site/data.json'))
R=json.load(open(W+'rules.json'))
PTS={'VI':(-79.396225,43.661175),'FS':(-79.390717,43.665516),'MH':(-79.390816,43.665695),'SV':(-79.389961,43.66539)}
for f in cf:
    c=f['properties']['code']
    if c in PTS: f['geometry']={'type':'Point','coordinates':list(PTS[c])}
seen=set();cf2=[]
for f in cf:
    k=(f['properties']['code'],json.dumps(f['geometry']))
    if k not in seen: seen.add(k);cf2.append(f)
d=json.load(open(W+'site/data.json'));d['coded']=cf2
json.dump(d,open(W+'site/data.json','w'),separators=(',',':'))
idx=[{'code':k,'name':v['name'],'address':v['address'],'group':v['group']} for k,v in sorted(R.items())]
json.dump(idx,open(W+'site/index.json','w'),separators=(',',':'),ensure_ascii=False)
# deliverable geojson
json.dump({'type':'FeatureCollection','features':cf2},open(W+'uoft-st-george-buildings.geojson','w'),ensure_ascii=False)
print('idx',len(idx),'coded feats',len(cf2))
