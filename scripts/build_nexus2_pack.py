"""Add original Nexus portal textures and item-model definitions without altering existing assets."""
from pathlib import Path
from PIL import Image, ImageDraw
import hashlib, io, json, math, random, zipfile, shutil, tempfile, argparse

PALETTE={"open":(54,225,129),"closed":(228,54,60),"gold":(242,188,47)}
SIZE=96
FRAMES=12
def texture(status):
    color=PALETTE[status]; out=Image.new("RGBA",(128,128*FRAMES))
    rng=random.Random(16571)
    stars=[(rng.randrange(10,SIZE-10),rng.randrange(10,SIZE-10),rng.random(),rng.randrange(1,3)) for _ in range(150)]
    for frame in range(FRAMES):
        a=frame/FRAMES*2*math.pi
        im=Image.new("RGBA",(SIZE,SIZE))
        px=im.load()
        for y in range(SIZE):
            for x in range(SIZE):
                dx=x-(SIZE-1)/2;dy=y-(SIZE-1)/2;r=math.hypot(dx,dy);theta=math.atan2(dy,dx)
                if r>47:continue
                if r>=42:
                    # Segmented stone frame with aged bevel.
                    seg=(theta+math.pi)/(math.pi/12)
                    seam=abs(seg-round(seg))<.055
                    b=29+int(14*math.cos(theta*24))+int(9*math.sin(r*2))
                    if seam:b=14
                    px[x,y]=(max(12,b),max(14,b+5),max(16,b+9),255)
                elif status in ("open","gold"):
                    spiral=math.sin(theta*3+r*.22-a)
                    nebula=max(0,spiral)*max(0,1-r/42)
                    rings=.5+.5*math.sin(r*.23-a)
                    px[x,y]=(int(5+10*nebula+3*rings),int(10+27*nebula+6*rings),int(23+60*nebula+15*rings),245)
        d=ImageDraw.Draw(im)
        if status in ("open","gold"):
            for x,y,phase,sz in stars:
                if math.hypot(x-47.5,y-47.5)<40:
                    v=int(100+140*(.5+.5*math.sin(a+phase*6.28)))
                    d.point((x,y),fill=(int(v*.75),int(v*.88),v,255))
                    if sz==2 and v>205:
                        d.line((x-1,y,x+1,y),fill=(110,170,220,220))
                        d.point((x,y),fill=(235,248,255,255))
        pulse=(.65+.35*(.5+.5*math.sin(a))) if status=="gold" else 1
        glow=tuple(int(c*pulse) for c in color)
        d.ellipse((6,6,89,89),outline=glow+(255,),width=2)
        for i in range(8):
            t=i*math.pi/4
            x=47.5+44.5*math.cos(t);y=47.5+44.5*math.sin(t)
            d.polygon([(x,y-3),(x+3,y),(x,y+3),(x-3,y)],fill=(11,15,23,255),outline=glow+(255,))
            d.point((round(x),round(y)),fill=(220,245,255,255))
        out.alpha_composite(im.resize((128,128),Image.Resampling.NEAREST),(0,frame*128))
    b=io.BytesIO();out.save(b,format="PNG",optimize=True);return b.getvalue()

def files():
    for status in PALETTE:
        base=f"nexus/{status}"
        model={"gui_light":"front","ambientocclusion":False,"textures":{"particle":f"aicraft:item/{base}","portal":f"aicraft:item/{base}"},"elements":[{"from":[0,0,7.99],"to":[16,16,8.01],"shade":False,"faces":{"north":{"uv":[16,0,0,16],"texture":"#portal"},"south":{"uv":[0,0,16,16],"texture":"#portal"}}}]}
        yield f"assets/aicraft/models/{base}.json",json.dumps(model,separators=(",",":")).encode()
        yield f"assets/aicraft/items/{base}.json",json.dumps({"model":{"type":"minecraft:model","model":f"aicraft:{base}"}},separators=(",",":")).encode()
        yield f"assets/aicraft/textures/item/{base}.png",texture(status)
        yield f"assets/aicraft/textures/item/{base}.png.mcmeta",json.dumps({"animation":{"frametime":2,"interpolate":True}},separators=(",",":")).encode()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--base",type=Path,default=Path("server-pack.zip"))
    parser.add_argument("--output",type=Path,default=Path("AIcraft-ResourcePack-0.9.12-Nexus2.zip"))
    parser.add_argument("--publish",action="store_true")
    args=parser.parse_args()
    added=dict(files());note=b"AIcraft ResourcePack 0.9.12 - Nexus 2: open, closed, gold."
    added["AIcraft_CHANGELOG_0_9_12_NEXUS2.txt"]=note
    with zipfile.ZipFile(args.base) as src,zipfile.ZipFile(args.output,"w",compression=zipfile.ZIP_DEFLATED) as dest:
        for i in src.infolist():
            if i.filename not in added:dest.writestr(i,src.read(i))
        for path,data in sorted(added.items()):
            info=zipfile.ZipInfo(path,(2026,12,22,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;dest.writestr(info,data)
    with zipfile.ZipFile(args.output) as z:
        assert z.testzip() is None
        for n in z.namelist():
            if n.endswith((".json",".mcmeta")):json.loads(z.read(n))
    if args.publish:
        shutil.copyfile(args.output,"server-pack.zip")
        Path("server-pack.sha1").write_text(hashlib.sha1(args.output.read_bytes()).hexdigest()+"\n")
    print("Nexus overlay built:",args.output,hashlib.sha1(args.output.read_bytes()).hexdigest())
if __name__=="__main__":main()
