import sys,hashlib,io,json,zipfile
from pathlib import Path
from PIL import Image
def read(p):
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  return {n:z.read(n) for n in z.namelist() if not n.endswith('/')}
base,bedbase,out=map(Path,sys.argv[1:4])
j=read(out/'server-pack.zip');old=read(base);b=read(out/'bedrock-pack.mcpack');ob=read(bedbase)
for path in old:
 if '/nexus/' not in path and path!='pack.mcmeta':assert old[path]==j[path],path
for path in ob:
 if path!='manifest.json':assert ob[path]==b[path],path
for status in ('closed','open','gold'):
 root='assets/aicraft/'
 model=json.loads(j[root+'models/nexus/'+status+'.json'])
 assert len(model['elements'])==(16 if status=='closed' else 37)
 im=Image.open(io.BytesIO(j[root+'textures/item/nexus/'+status+'.png']))
 assert im.size==(128,1536)
 assert json.loads(j[root+'items/nexus/'+status+'.json'])['model']['model']=='aicraft:nexus/'+status
for name,files in [('Java',j),('Bedrock',b)]:
 for p,v in files.items():
  if p.endswith(('.json','.mcmeta')):json.loads(v)
  if p.endswith('.png'):Image.open(io.BytesIO(v)).verify()
entity=json.loads(b['entity/aicraft_portal_display.entity.json'])['minecraft:client_entity']['description']
geos=json.loads(b['models/entity/aicraft_portals.geo.json'])['minecraft:geometry']
assert set(entity['geometry'].values())=={g['description']['identifier'] for g in geos}
for v in entity['textures'].values():assert v+'.png' in b
for g in geos:
 assert len(g['bones'])==5
 for cube in g['bones'][-1]['cubes']:
  assert all(s>=0 for s in cube['size'])
  for face in cube['uv'].values():
   for a,dx,m in zip(face['uv'],face['uv_size'],(g['description']['texture_width'],g['description']['texture_height'])):
    assert min(a,a+dx)>=-0.0001 and max(a,a+dx)<=m+0.0001
for f in ('server-pack','bedrock-pack'):
 p=out/(f+('.zip' if f=='server-pack' else '.mcpack'))
 assert hashlib.sha1(p.read_bytes()).hexdigest()==(out/(f+'.sha1')).read_text().strip()
assert json.loads((out/'aicraft-blocks.json').read_text())['blocks'].keys()=={'minecraft:flower_pot'}
assert json.loads((out/'aicraft-mappings.json').read_text())['format_version']==2
print('PASS: unchanged non-Nexus Java assets, unchanged original Bedrock assets, 3 Nexus models, 16 frame blocks, geometry UVs, textures, JSON, digests and mappings')
