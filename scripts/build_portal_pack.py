#!/usr/bin/env python3
"""Build original Nexus architecture and its companion Bedrock portal entity.
Only the Nexus Java models/textures and pack metadata change. Existing Bedrock
items and the placed-jug mapping are copied from the verified 0.9.13 base.
"""
import argparse, io, json, zipfile, hashlib, math, random
from pathlib import Path
from PIL import Image, ImageDraw
VERSION=(0,9,14)
FRAME=("  DRD  "," O   O ","D     D","R     R","D     D"," O   O ","  DRD  ")
COLOURS={"closed":(235,65,58),"open":(76,226,150),"gold":(255,199,75)}
FRAMES=12
def j(o):return (json.dumps(o,ensure_ascii=False,separators=(",",":"))+"\n").encode()
def png(im):
 b=io.BytesIO();im.save(b,format="PNG",optimize=True);return b.getvalue()
def zipread(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  return {n:z.read(n) for n in z.namelist() if not n.endswith("/")}
def zipwrite(path,files):
 with zipfile.ZipFile(path,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(files.items()):
   info=zipfile.ZipInfo(n,(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
 with zipfile.ZipFile(path) as z:assert z.testzip() is None
def sha(p):return hashlib.sha1(p.read_bytes()).hexdigest()
def inside(c,r):return r in range(1,6) and abs(c-3)<=(1 if r in (1,5) else 2)
def rect(c,r):return (8+16*c,8+16*r,8+16*(c+1),8+16*(r+1))
def frames(status):
 glow=COLOURS[status]
 rng=random.Random(921703); noise=[[rng.randint(-7,7) for _ in range(128)] for __ in range(128)]
 stars=[(rng.randrange(8,120),rng.randrange(8,120),rng.random()*math.tau) for _ in range(160)]
 for f in range(FRAMES):
  angle=f*math.tau/FRAMES;im=Image.new("RGBA",(128,128));p=im.load();d=ImageDraw.Draw(im)
  # Ancient dark stone, chamfered brass inlays and asymmetric, original runic symbols.
  for r,row in enumerate(FRAME):
   for c,t in enumerate(row):
    x,y,x2,y2=rect(c,r)
    if t==" ":
     if not inside(c,r) or status=="closed":continue
     for py in range(y,y2):
      for px in range(x,x2):
       dx=px-63.5;dy=py-63.5;rr=math.hypot(dx,dy);th=math.atan2(dy,dx)
       w=(.5+.5*math.sin(3*th-rr*.19+angle))**2
       m=(.5+.5*math.cos(rr*.24-angle))*.4
       # Indigo-violet nebula with state-coloured accent, clearly not a metallic water ring.
       p[px,py]=(min(255,int(17+45*w+glow[0]*m*.2)),min(255,int(10+28*w+glow[1]*m*.18)),min(255,int(39+100*w+glow[2]*m*.2)),255)
     continue
    for py in range(y,y2):
     for px in range(x,x2):
      dist=min(px-x,x2-1-px,py-y,y2-1-py);n=noise[py][px]
      b=38+(5 if t=="R" else 0)+n
      if dist==0:col=(18,23,29)
      elif dist==1:col=(82+n,91+n,99+n)
      elif dist==2:col=(79+n,66+n,45+n)
      else:col=(b,b+6,b+13)
      p[px,py]=(*col,255)
    # Engraved angular glyph; gold inlay with state-coloured inner stroke.
    glyphs=[[(4,11),(4,5),(8,3),(12,5),(12,11)],[(4,4),(12,4),(8,8),(12,12),(4,12)],[(8,3),(4,7),(8,11),(12,7),(8,3)],[(4,3),(4,12),(12,12),(12,3),(8,7)]]
    pts=[(x+a,y+b) for a,b in glyphs[(r*7+c)%len(glyphs)]]
    d.line(pts,fill=(16,18,22,255),width=3)
    d.line(pts,fill=glow+(255,),width=1)
    if t=="R":
     d.point((x+8,y+7),fill=(255,247,205,255))
  # Opaque side stone atlas tile in unused upper-left.
  d.rectangle((8,8,23,23),fill=(42,48,57,255))
  for py in range(9,23):
   for px in range(9,23):
    n=noise[py][px];p[px,py]=(45+n,49+n,57+n,255)
  d.line((8,8,23,8),fill=(91,80,54,255));d.line((8,23,23,23),fill=(21,24,29,255))
  if status!="closed":
   for x,y,phase in stars:
    c=(x-8)//16;r=(y-8)//16
    if 0<=c<7 and inside(c,r):
     v=int(100+145*(.5+.5*math.sin(angle+phase)))
     d.point((x,y),fill=(v,int(v*.88),min(255,v+15),255))
  yield im
def q(x):return round(x,6)
def elements(status):
 elem=[]
 def cell(c,r):return FRAME[r][c]!=" "
 for r,row in enumerate(FRAME):
  for c,t in enumerate(row):
   isframe=t!=" "
   if not isframe and (not inside(c,r) or status=="closed"):continue
   # A seven-block display covers the actual 16-frame block footprint.
   lo=[q(16*c/7),q(16*(6-r)/7),q(8-(1.2 if isframe else .013))]
   hi=[q(16*(c+1)/7),q(16*(7-r)/7),q(8+(1.2 if isframe else .013))]
   # Extend only exposed frame faces by 0.035 model units. Adjacent
   # cells remain flush, and the shell avoids coplanar vanilla side faces.
   if isframe:
    for side,dc,dr,axis,sign in (("west",-1,0,0,-1),("east",1,0,0,1),("down",0,1,1,-1),("up",0,-1,1,1)):
     if not(0<=c+dc<7 and 0<=r+dr<7 and cell(c+dc,r+dr)):
      if sign<0:lo[axis]=q(lo[axis]-.035)
      else:hi[axis]=q(hi[axis]+.035)
   x,y,x2,y2=rect(c,r);u=[v/8 for v in (x,y,x2,y2)]
   faces={"north":{"uv":[u[2],u[1],u[0],u[3]],"texture":"#portal"},"south":{"uv":u,"texture":"#portal"}}
   if isframe:
    for side,dc,dr in (("west",-1,0),("east",1,0),("up",0,-1),("down",0,1)):
     if not(0<=c+dc<7 and 0<=r+dr<7 and cell(c+dc,r+dr)):
      faces[side]={"uv":[1,1,3,3],"texture":"#portal"}
   elem.append({"from":lo,"to":hi,"shade":False,"faces":faces})
 return elem
def java_assets():
 out={}
 for status in COLOURS:
  tex=f"aicraft:item/nexus/{status}"
  path=f"assets/aicraft/textures/item/nexus/{status}.png"
  img=Image.new("RGBA",(128,128*FRAMES))
  for i,fr in enumerate(frames(status)):img.paste(fr,(0,128*i))
  out[path]=png(img);out[path+".mcmeta"]=j({"animation":{"frametime":2,"interpolate":True}})
  out[f"assets/aicraft/models/nexus/{status}.json"]=j({"gui_light":"front","ambientocclusion":False,"textures":{"particle":tex,"portal":tex},"elements":elements(status)})
  out[f"assets/aicraft/items/nexus/{status}.json"]=j({"model":{"type":"minecraft:model","model":f"aicraft:nexus/{status}"}})
 return out
def uv_face(uv,scale=8):
 a,b,c,d=uv;return {"uv":[q(a*scale),q(b*scale)],"uv_size":[q((c-a)*scale),q((d-b)*scale)]}
def geometry(name,elements,tw,th):
 cubes=[]
 for e in elements:
  a,b=e["from"],e["to"]
  cubes.append({"origin":[q(x-8) for x in a],"size":[q(y-x) for x,y in zip(a,b)],"uv":{k:uv_face(v["uv"],tw/16) for k,v in e["faces"].items()}})
 return {"description":{"identifier":"geometry.aicraft."+name,"texture_width":tw,"texture_height":th,"visible_bounds_width":32,"visible_bounds_height":32,"visible_bounds_offset":[0,0,0]},"bones":[{"name":"yaw","pivot":[0,0,0]},{"name":"offset","parent":"yaw","pivot":[0,0,0]},{"name":"left","parent":"offset","pivot":[0,0,0]},{"name":"stretch","parent":"left","pivot":[0,0,0]},{"name":"right","parent":"stretch","pivot":[0,0,0],"cubes":cubes}]}
def ring_geometry(image):
 # Raster extrusion with the original alpha silhouette. One cuboid per occupied
 # contiguous run, not a solid rectangle or a replacement for the Java model.
 alpha=image.convert("RGBA").getchannel("A");w,h=alpha.size;es=[]
 for y in range(h):
  x=0
  while x<w:
   if alpha.getpixel((x,y))==0:x+=1;continue
   a=x
   while x<w and alpha.getpixel((x,y))!=0:x+=1
   b=x
   lo=[16*a/w,16*(h-y-1)/h,7.5];hi=[16*b/w,16*(h-y)/h,8.5]
   uv=[16*a/w,16*y/h,16*b/w,16*(y+1)/h]
   faces={"south":{"uv":uv},"north":{"uv":[uv[2],uv[1],uv[0],uv[3]]}}
   # side faces sample their own edge, preserving the visible thickness.
   faces.update({"west":{"uv":[uv[0],uv[1],uv[0]+16/w,uv[3]]},"east":{"uv":[uv[2]-16/w,uv[1],uv[2],uv[3]]},"up":{"uv":uv},"down":{"uv":uv}})
   es.append({"from":lo,"to":hi,"faces":faces})
 return geometry("stargate",es,w,h)
def bedrock_assets(java,bed):
 b={}
 manifest=json.loads(bed["manifest.json"]);manifest["header"]["version"]=list(VERSION);manifest["header"]["description"]="0.9.14 – Nexus, Stargate-Display und Holzkrug"
 manifest["modules"][0]["version"]=list(VERSION);b["manifest.json"]=j(manifest)
 textures={"empty":"textures/entity/aicraft/portal_empty"}
 b[textures["empty"]+".png"]=png(Image.new("RGBA",(1,1)))
 geos=[geometry("empty",[],1,1)]
 for state in ("inactive","active"):
  src=f"assets/aicraft/textures/item/stargate_ring_{state}.png"
  key=f"ring_{state}";path=f"textures/entity/aicraft/{key}";textures[key]=path;b[path+".png"]=java[src]
  if state=="inactive":geos.append(ring_geometry(Image.open(io.BytesIO(java[src]))))
 for state in COLOURS:
  tex=Image.open(io.BytesIO(java[f"assets/aicraft/textures/item/nexus/{state}.png"]))
  for f in range(FRAMES):
   key=f"nexus_{state}_{f}";path=f"textures/entity/aicraft/{key}";textures[key]=path;b[path+".png"]=png(tex.crop((0,f*128,128,(f+1)*128)))
  if state!="gold":geos.append(geometry("nexus_"+state,elements(state),128,128))
 b["models/entity/aicraft_portals.geo.json"]=j({"format_version":"1.12.0","minecraft:geometry":geos})
 geometry_map={g["description"]["identifier"].split(".")[-1]:g["description"]["identifier"] for g in geos}
 b["entity/aicraft_portal_display.entity.json"]=j({"format_version":"1.10.0","minecraft:client_entity":{"description":{"identifier":"aicraft:portal_display","materials":{"default":"entity_alphatest"},"textures":textures,"geometry":geometry_map,"animations":{"transform":"animation.aicraft.portal_transform"},"scripts":{"animate":["transform"]},"render_controllers":["controller.render.aicraft.portals"]}}})
 # mode: 0 hidden, 1 ring inactive, 2 ring active, 3 Nexus closed, 4 open, 5 gold.
 mode="query.property('aicraft:mode')"
 arrgeo=["Geometry.empty","Geometry.stargate","Geometry.stargate","Geometry.nexus_closed","Geometry.nexus_open","Geometry.nexus_open"]
 arrtex=["Texture.empty","Texture.ring_inactive","Texture.ring_active"]+[f"Texture.nexus_{s}_{f}" for s in ("closed","open","gold") for f in range(FRAMES)]
 b["render_controllers/aicraft_portals.render_controllers.json"]=j({"format_version":"1.8.0","render_controllers":{"controller.render.aicraft.portals":{"arrays":{"geometries":{"Array.models":arrgeo},"textures":{"Array.skins":arrtex}},"geometry":f"Array.models[{mode}]","materials":[{"*":"Material.default"}],"textures":[f"Array.skins[({mode} < 3) ? {mode} : (3 + ({mode} - 3) * {FRAMES} + math.mod(math.floor(query.life_time * 10), {FRAMES}))]"]}}})
 def prop(k):return f"query.property('aicraft:{k}')"
 # All transforms in model-space, with the actor itself left at yaw 0.
 b["animations/aicraft_portals.animation.json"]=j({"format_version":"1.8.0","animations":{"animation.aicraft.portal_transform":{"loop":True,"bones":{"yaw":{"rotation":[0,prop("yaw"),0]},"offset":{"position":[prop("tx")+" * 16",prop("ty")+" * 16",prop("tz")+" * 16"]},"left":{"rotation":[prop("lx"),prop("ly"),prop("lz")]},"stretch":{"scale":[prop("sx"),prop("sy"),prop("sz")]},"right":{"rotation":[prop("rx"),prop("ry"),prop("rz")]}}}}})
 return b
def build(java_path,bed_path,out):
 out.mkdir(parents=True,exist_ok=True)
 orig=zipread(java_path);java=dict(orig);java.update(java_assets())
 meta=json.loads(java["pack.mcmeta"]);meta["pack"]["description"]="AIcraft ResourcePack 0.9.14 – Nexus Runentor";java["pack.mcmeta"]=j(meta)
 java["AIcraft_CHANGELOG_0_9_14.txt"]=b"0.9.14: Original Nexus runic 3D arch, distinct from unchanged Stargate. Open green, closed red, event gold.\n"
 javafile=out/"server-pack.zip";zipwrite(javafile,java)
 changed={k for k in java if java[k]!=orig.get(k)}
 assert all("/nexus/" in k or k in ("pack.mcmeta","AIcraft_CHANGELOG_0_9_14.txt") for k in changed),changed
 bed=zipread(bed_path);bed.update(bedrock_assets(java,bed))
 bedfile=out/"bedrock-pack.mcpack";zipwrite(bedfile,bed)
 for a in (java,bed):
  for k,v in a.items():
   if k.endswith((".json",".mcmeta")):json.loads(v)
 (out/"server-pack.sha1").write_text(sha(javafile)+"\n")
 (out/"bedrock-pack.sha1").write_text(sha(bedfile)+"\n")
 print("Java",sha(javafile),"Bedrock",sha(bedfile),"Java changed",sorted(changed))
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--java",type=Path,required=True);p.add_argument("--bedrock",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();build(a.java,a.bedrock,a.output)
