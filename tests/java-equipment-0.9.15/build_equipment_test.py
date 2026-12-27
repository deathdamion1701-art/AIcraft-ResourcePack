"""Build Java equipment test from the established Java pack; uses ImageMagick for palette adjustment."""
import copy, hashlib, io, json, subprocess, sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image

source, target = map(Path, sys.argv[1:3])
wing_palette = {
 "20283a":"20382c", "c3d6e2":"b7d9c4", "dbeaf3":"d3ecdc",
 "ebf5fa":"e9f8ed", "4a67a4":"427d63", "97a2ae":"8ca99a",
}
item_palette = {"a8beca":"9ac7ab", "58707e":"547f66", "5fcdeb":"68d39b", "465c6c":"405d4c"}
def recolor(data, palette):
    cmd = ["convert","png:-","-alpha","off"]
    for old,new in palette.items():
        cmd += ["-fill","#"+new,"-opaque","#"+old]
    # Extract the original alpha separately and composite it back without changing UV or opacity.
    rgb = subprocess.run(cmd+["png:-"],input=data,stdout=subprocess.PIPE,check=True).stdout
    # ImageMagick reads original and recoloured RGB from separate paths, retaining original alpha.
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        orig=Path(d)/"orig.png"; col=Path(d)/"rgb.png"; orig.write_bytes(data); col.write_bytes(rgb)
        result=subprocess.run(["convert",str(col),"(",str(orig),"-alpha","extract",")","-compose","CopyOpacity","-composite","PNG32:-"],stdout=subprocess.PIPE,check=True).stdout
    im=Image.open(io.BytesIO(data)).convert("RGBA"); changed=Image.open(io.BytesIO(result)).convert("RGBA")
    assert im.size==changed.size and im.getchannel("A").tobytes()==changed.getchannel("A").tobytes()
    for before,after in zip(im.get_flattened_data(),changed.get_flattened_data()):
        if before[3]:
            key=bytes(before[:3]).hex()
            assert after[:3]==tuple(bytes.fromhex(palette.get(key,key))), (before,after)
    return result

with ZipFile(source) as z:
    changes={}
    helmet="assets/minecraft/items/netherite_helmet.json"
    h=json.loads(z.read(helmet))
    entry=next(e for e in h["model"]["entries"] if e["threshold"]==250004)
    entry["model"]=json.loads(z.read("assets/aicraft/items/witch_hat.json"))["model"]
    changes[helmet]=(json.dumps(h,indent=2,ensure_ascii=False)+"\n").encode()
    for n in z.namelist():
        if n.endswith("/mithril_elytra.png") and "/textures/" in n:
            changes[n]=recolor(z.read(n),item_palette if "/textures/item/" in n else wing_palette)
    meta=json.loads(z.read("pack.mcmeta")); meta["pack"]["description"]="AIcraft ResourcePack 0.9.15 – Java Equipment Test"
    changes["pack.mcmeta"]=(json.dumps(meta,ensure_ascii=False,separators=(",",":"))+"\n").encode()
    with ZipFile(target,"w",compression=ZIP_DEFLATED,compresslevel=9) as o:
        for i in z.infolist():
            o.writestr(copy.copy(i),changes.get(i.filename,z.read(i.filename)))
    with ZipFile(target) as o:
        assert o.testzip() is None
        assert set(z.namelist())==set(o.namelist())
        assert {n for n in z.namelist() if z.read(n)!=o.read(n)}==set(changes)
        for n in o.namelist():
            if n.endswith(".json"): json.loads(o.read(n))
    print("Changed only:",*changes,sep="\n")
    print(hashlib.sha1(target.read_bytes()).hexdigest())
