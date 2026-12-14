import os, sys, json, pyarrow.fs as pfs, pyarrow.dataset as ds, pyarrow.compute as pc
from urllib.parse import urlparse
p=urlparse(os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy'))
fs=pfs.S3FileSystem(anonymous=True, region='us-west-2', proxy_options={'scheme':p.scheme,'host':p.hostname,'port':p.port, **({'username':p.username,'password':p.password} if p.username else {})})
typ=sys.argv[1]; theme=sys.argv[2]; out=sys.argv[3]
path=f'overturemaps-us-west-2/release/2026-11-18.0/theme={theme}/type={typ}/'
d=ds.dataset(path, filesystem=fs, format='parquet')
xmin,ymin,xmax,ymax=-79.4125,43.6535,-79.3825,43.6725
f=(pc.field('bbox','xmin')<xmax)&(pc.field('bbox','xmax')>xmin)&(pc.field('bbox','ymin')<ymax)&(pc.field('bbox','ymax')>ymin)
cols=[c for c in d.schema.names if c in ('id','geometry','names','height','num_floors','class','subtype','sources','categories','addresses','bbox','level','number','street','unit','subclass')]
t=d.to_table(filter=f, columns=cols)
import pyarrow.parquet as pq; pq.write_table(t,out); print(t.num_rows)
