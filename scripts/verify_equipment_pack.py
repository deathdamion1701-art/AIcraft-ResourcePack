"""Verify the published Java pack equals the prepared equipment candidate and preserves the 0.9.14 assets."""
import hashlib, io, json
from pathlib import Path
from zipfile import ZipFile
from PIL import Image

root=Path(__file__).resolve().parents[1]
old=root/'AIcraft-ResourcePack-0.9.14-Nexus-Runentor.zip'
candidate=root/'tests/java-equipment-0.9.15/AIcraft-ResourcePack-0.9.15-Java-Equipment-Test.zip'
live=root/'server-pack.zip'
sha=lambda p: hashlib.sha1(p.read_bytes()).hexdigest()
assert sha(old)=='fb4ac4bc95eb1f5378442bce9de0607c504359d9'
assert sha(live)==sha(candidate)==(root/'server-pack.sha1').read_text().strip()=='5c8dc3866db88cc56d1625c54d2f91bdde85e874'
assert live.read_bytes()==candidate.read_bytes()
paths={
 'assets/aicraft/textures/entity/elytra/mithril_elytra.png',
 'assets/aicraft/textures/entity/equipment/wings/mithril_elytra.png',
 'assets/aicraft/textures/item/mithril_elytra.png',
 'assets/minecraft/items/netherite_helmet.json','pack.mcmeta'
}
wing={'20283a':'20382c','c3d6e2':'b7d9c4','dbeaf3':'d3ecdc','ebf5fa':'e9f8ed','4a67a4':'427d63','97a2ae':'8ca99a'}
icon={'a8beca':'9ac7ab','58707e':'547f66','5fcdeb':'68d39b','465c6c':'405d4c'}
with ZipFile(old) as a, ZipFile(live) as b:
 assert a.testzip() is None and b.testzip() is None
 assert set(a.namelist())==set(b.namelist())
 assert {n for n in a.namelist() if a.read(n)!=b.read(n)}==paths
 for n in paths:
  if n.endswith('.png'):
   p,q=[Image.open(io.BytesIO(z.read(n))).convert('RGBA') for z in (a,b)]
   assert p.size==q.size and p.getchannel('A').tobytes()==q.getchannel('A').tobytes()
   palette=icon if '/textures/item/' in n else wing
   for x,y in zip(p.getdata(),q.getdata()):
    if x[3]:
     k=bytes(x[:3]).hex()
     assert y[:3]==tuple(bytes.fromhex(palette.get(k,k))),n
  else:
   x,y=map(json.loads,(a.read(n),b.read(n)))
   if n=='pack.mcmeta':
    x['pack']['description']=y['pack']['description']
   else:
    entry=next(e for e in x['model']['entries'] if e['threshold']==250004)
    entry['model']=json.loads(b.read('assets/aicraft/items/witch_hat.json'))['model']
   assert x==y,n
 for n in b.namelist():
  if n.endswith(('.json','.mcmeta')): json.loads(b.read(n))
  if n.endswith('.png'):Image.open(io.BytesIO(b.read(n))).verify()
print('PASS: stable SHA1 and exact test candidate; all other Java assets identical to 0.9.14, Mithril palette/alpha, hat model, PNGs and JSON')
