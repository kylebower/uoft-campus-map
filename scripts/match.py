import json, re, sys, pyarrow.parquet as pq
from shapely import wkb
from shapely.geometry import Point, mapping
from shapely.strtree import STRtree
W='/tmp/work/'
B=pq.read_table(W+'bld.parquet').to_pylist()
for b in B: b['g']=wkb.loads(b['geometry'])
geoms=[b['g'] for b in B]; tree=STRtree(geoms)
byname={}
for i,b in enumerate(B):
    n=(b['names'] or {}).get('primary')
    if n: byname.setdefault(n.lower(),[]).append(i)
A=pq.read_table(W+'addr.parquet').to_pylist()
ST={'ST':'ST','STREET':'ST','AVE':'AVE','AVENUE':'AVE','CRES':'CRES','CRESCENT':'CRES','RD':'RD','PL':'PL','CIR':'CIR'}
def norm_addr(num,street):
    s=street.upper().replace('.','').replace("'",'')
    s=re.sub(r'\bSAINT\b','ST',s)
    return f"{num.upper()} {s}"
addr={}
for a in A:
    if a['number'] and a['street']:
        addr.setdefault(norm_addr(a['number'],a['street']),[]).append(wkb.loads(a['geometry']))
def bld_at(pt):
    idx=tree.query(pt)
    c=[i for i in idx if geoms[i].contains(pt)]
    if c: return c
    j=tree.nearest(pt)
    return [j] if geoms[j].distance(pt)<0.0002 else []
rules=json.load(open(sys.argv[1]))
feats=[];report=[]
for code,info in rules.items():
    found=set()
    for r in info['match']:
        if r.startswith('@'):
            k=r[1:].upper().replace('.','').replace("'",'')
            pts=addr.get(k,[])
            if not pts: report.append(f'{code}: no address {r}')
            for p in pts: found.update(bld_at(p))
        elif r.startswith('#'):
            lon,lat=map(float,r[1:].split(','))
            found.update(bld_at(Point(lon,lat)))
        else:
            ids=byname.get(r.lower(),[])
            if not ids: report.append(f'{code}: no name {r}')
            found.update(ids)
    if not found: report.append(f'{code}: UNMATCHED {info["name"]}'); continue
    for i in found:
        b=B[i]
        feats.append({'type':'Feature','properties':{'code':code,'name':info['name'],'address':info.get('address',''),'group':info.get('group',''),'osm_name':(b['names'] or {}).get('primary'),'overture_id':b['id'],'height_m':b['height']},'geometry':mapping(b['g'])})
print('\n'.join(report))
# dup buildings
from collections import Counter
c=Counter(f['properties']['overture_id'] for f in feats)
for f in feats:
    if c[f['properties']['overture_id']]>1: print('SHARED',f['properties']['code'],f['properties']['osm_name'])
json.dump({'type':'FeatureCollection','features':feats},open(sys.argv[2],'w'))
print(len(feats),'features', len(set(f['properties']['code'] for f in feats)),'codes')
