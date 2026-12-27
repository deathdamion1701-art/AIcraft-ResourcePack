#!/usr/bin/env python3
"""Build a separate Geyser resource pack from the project's published Java pack."""
import argparse, hashlib, json, zipfile, shutil, tempfile, struct
from collections import defaultdict
from pathlib import Path
from uuid import UUID

RELEASE = (0, 9, 13)
HEADER_UUID = "23fdc074-b77d-4c62-9bed-1efa323f0255"
MODULE_UUID = "131486f2-5601-4add-a411-e6c2588e548b"
NAMES = {
    "citizentrial_pickaxe": "Hammer des vergessenen Steins",
    "citizentrial_axe": "Axt der alten Wurzeln",
    "citizentrial_sword": "Klinge der ersten Glut",
    "citizentrial_shovel": "Spaten der vergessenen Erde",
    "citizentrial_ancient_hoe": "Antike Hacke",
    "morning_blade": "Morningblade", "ascension_pickaxe": "Ascension Pickaxe",
    "witch_hat": "Hexenhut", "birthday_medal_2026": "Geburtstagsmedaille",
    "antique_ringstone": "Antiker Ringstein",
    "stargate_ring_active": "Aktiver Stargate-Ring",
    "stargate_ring_inactive": "Inaktiver Stargate-Ring",
}
ARMOR = {"iron": 6, "copper": 4, "golden": 5, "diamond": 8, "netherite": 8}
TOOL_SUFFIXES = ("_axe", "_pickaxe", "_sword", "_shovel", "_hoe")

def name_for(model):
    for key, name in NAMES.items():
        if model == key or model.startswith(key + "_"):
            return name
    if model.startswith("seraph_"):
        return "Seraph-Brustplatte (" + model.split("_", 1)[1] + ")"
    return model.replace("_", " ").title()

def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def walk(obj):
    if isinstance(obj, dict):
        if obj.get("type") == "minecraft:range_dispatch" and obj.get("property") == "minecraft:custom_model_data" and obj.get("index", 0) == 0:
            yield from obj.get("entries", [])
        for v in obj.values():
            yield from walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk(v)

def png_dimensions(path):
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", path
    return struct.unpack(">II", data[16:24])

def build(base, out):
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        with zipfile.ZipFile(base) as z:
            assert z.testzip() is None
            for n in z.namelist():
                assert not Path(n).is_absolute() and ".." not in Path(n).parts
            z.extractall(tmp / "java")
        java = tmp / "java"
        assets = java / "assets"
        pack = tmp / "bedrock"
        pack.mkdir()
        dump(pack / "manifest.json", {
            "format_version": 2,
            "header": {
                "name": "AIcraft – Die Alte Welt (Bedrock)",
                "description": "0.9.13 Bedrock: Holzkrug auch als platzierter Block",
                "uuid": HEADER_UUID, "version": list(RELEASE), "min_engine_version": [1, 21, 0],
            },
            "modules": [{"type": "resources", "uuid": MODULE_UUID, "version": list(RELEASE)}],
        })
        shutil.copyfile(java/"pack.png", pack/"pack_icon.png")
        atlas = {}
        ids = set()
        v1 = defaultdict(list)
        v2 = defaultdict(list)
        inventory = []

        def copy_icon(model):
            # Reuse the original PNG, including its alpha; no new designs or resampling.
            path = assets/"aicraft/models/item"/(model+".json")
            src_id = json.loads(path.read_text(encoding="utf-8"))["textures"]["layer0"]
            ns, loc = src_id.split(":", 1)
            src = assets/ns/"textures"/(loc+".png")
            width, height = png_dimensions(src)
            assert width == height, src
            key = "aicraft_" + model
            dst = pack/"textures/items/aicraft"/(model+".png")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src,dst)
            atlas[key] = {"textures": "textures/items/aicraft/"+model}
            return key, width

        def attach_armor(identifier, model):
            if not model.startswith("seraph_"):
                return
            src = assets/"aicraft/textures/entity/equipment/humanoid"/(model+".png")
            png_dimensions(src)
            path = "textures/models/armor/aicraft/"+model
            target = pack/(path+".png")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src,target)
            # Standard Bedrock humanoid chestplate UV layout; Java source has same proportional 64x32 layout.
            dump(pack/"attachables"/(identifier.replace(":","_")+".json"), {
                "format_version":"1.8.0",
                "minecraft:attachable":{"description":{
                    "identifier":identifier,
                    "materials":{"default":"armor","enchanted":"armor_enchanted"},
                    "textures":{"default":path,"enchanted":"textures/misc/enchanted_actor_glint"},
                    "geometry":{"default":"geometry.humanoid.armor.chestplate"},
                    "scripts":{"parent_setup":"variable.chest_layer_visible = 0.0;"},
                    "render_controllers":["controller.render.armor"]
                }}
            })

        def add_v2(base_id, model, key, *, threshold=None, direct=None):
            # Unique identifier per base and matching rule.
            stem = "aicraft_"+model+"_"+base_id.split(":")[1]
            name = stem + ("_cmd" if threshold is not None else "_model")
            bid = "aicraft:"+name
            assert bid not in ids, bid
            ids.add(bid)
            opts = {"icon": key}
            if base_id.endswith(TOOL_SUFFIXES):
                opts["display_handheld"] = True
            if model.startswith("seraph_"):
                opts["protection_value"] = ARMOR[base_id.split(":")[1].removesuffix("_chestplate")]
            if threshold is not None:
                # Geyser legacy mappings mirror the Java range-dispatch thresholds.
                # Matching higher values is intentional in this format; check for
                # collisions with mappings supplied by other plugins on the server.
                d = {"type":"legacy", "custom_model_data":threshold}
            else:
                d = {"type":"definition","model":direct}
            d.update({"bedrock_identifier":bid,"display_name":name_for(model),"bedrock_options":opts})
            v2[base_id].append(d)
            attach_armor(bid,model)

        for file in sorted((assets/"minecraft/items").glob("*.json")):
            base_id = "minecraft:"+file.stem
            # Bedrock custom item definitions for elytra can prevent client-side gliding.
            if file.stem == "elytra":
                continue
            for entry in walk(json.loads(file.read_text(encoding="utf-8"))):
                ref=entry["model"].get("model","")
                if not ref.startswith("aicraft:item/"):
                    continue
                model=ref.split("/")[-1]
                threshold=int(entry["threshold"])
                key,size=copy_icon(model)
                n="aicraft_"+model+"_"+file.stem
                v1[base_id].append({"name":n,"custom_model_data":threshold,"display_name":name_for(model),"icon":key,"texture_size":size})
                attach_armor("geyser_custom:"+n,model)
                add_v2(base_id,model,key,threshold=threshold)
                if (assets/"aicraft/items"/(model+".json")).is_file():
                    add_v2(base_id,model,key,direct="aicraft:"+model)
                inventory.append((base_id,threshold,model))
        # Stargate item_model overrides: known lodestone carrier. World display entities require additional support.
        for model in ("stargate_ring_active","stargate_ring_inactive"):
            key,_=copy_icon(model)
            add_v2("minecraft:lodestone",model,key,direct="aicraft:"+model)

        # Keep the working inventory icon. The placed empty pot gets a separate custom
        # block and terrain texture; no vanilla Bedrock terrain texture is overwritten.
        vanilla = assets/"minecraft/textures/item/flower_pot.png"
        dst=pack/"textures/items/flower_pot.png"
        shutil.copyfile(vanilla,dst)
        atlas["flower_pot"]={"textures":"textures/items/flower_pot"}
        dump(pack/"textures/item_texture.json",{"resource_pack_name":"aicraft_bedrock","texture_name":"atlas.items","texture_data":atlas})

        # Convert the approved Java wooden jug block, retaining all nine cuboids and
        # their source UV rectangles. Bedrock block origins are centered on X/Z.
        jug = json.loads((assets/"minecraft/models/block/flower_pot.json").read_text())
        texture_id = jug["textures"]["wood"]
        namespace, location = texture_id.split(":",1)
        texture = assets/namespace/"textures"/(location+".png")
        tw,th = png_dimensions(texture)
        jug_path = "textures/blocks/aicraft/wooden_jug"
        target = pack/(jug_path+".png")
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(texture,target)
        geom_id = "geometry.aicraft.wooden_jug"
        terrain_key = "aicraft_wooden_jug"
        cubes = []
        for element in jug["elements"]:
            assert not element.get("rotation"), "rotated jug elements need explicit conversion"
            lo,hi = element["from"],element["to"]
            cube = {"origin":[lo[0]-8,lo[1],lo[2]-8],
                    "size":[hi[i]-lo[i] for i in range(3)],"uv":{}}
            for face, face_data in element["faces"].items():
                assert face_data.get("texture")=="#wood"
                assert not face_data.get("rotation")
                u,v,u_end,v_end=face_data["uv"]
                cube["uv"][face]={"uv":[u*tw/16,v*th/16],"uv_size":[(u_end-u)*tw/16,(v_end-v)*th/16]}
            cubes.append(cube)
        dump(pack/"models/blocks/aicraft_wooden_jug.geo.json",{
            "format_version":"1.12.0","minecraft:geometry":[{
                "description":{"identifier":geom_id,"texture_width":tw,"texture_height":th,
                               "visible_bounds_width":2,"visible_bounds_height":2,"visible_bounds_offset":[0,0.5,0]},
                "bones":[{"name":"jug","pivot":[0,0,0],"cubes":cubes}]
            }]
        })
        dump(pack/"textures/terrain_texture.json",{
            "resource_pack_name":"aicraft_bedrock","texture_name":"atlas.terrain",
            "padding":8,"num_mip_levels":4,"texture_data":{terrain_key:{"textures":jug_path}}
        })
        # Block mappings have their own format (1), independent of custom-item
        # mapping version. On Java, the empty flower pot has exactly one state.
        # only_override_states prevents the block mapping from replacing the item.
        # Every minecraft:potted_* state remains untouched.
        block_mappings = {"format_version":1,"blocks":{
            "minecraft:flower_pot":{
                "name":"aicraft_wooden_jug",
                "display_name":"Holzkrug",
                "geometry":geom_id,
                "material_instances":{"*":{"texture":terrain_key,"render_method":"alpha_test",
                                           "face_dimming":True,"ambient_occlusion":True}},
                "light_dampening":0,
                "interactable":True,
                "only_override_states":True,
                "included_in_creative_inventory":False
            }
        }}
        dump(out/"aicraft-blocks.json",block_mappings)
        assert list(block_mappings["blocks"])==["minecraft:flower_pot"]
        assert len(cubes)==len(jug["elements"])
        assert (pack/(jug_path+".png")).read_bytes()==texture.read_bytes()

        # Include the existing witch-hat shape as separate geometry by texture group.
        # This is an equipment-only attachable, using the original 6 elements and source textures.
        hat = json.loads((assets/"aicraft/models/item/witch_hat_head.json").read_text())
        groups=defaultdict(list)
        scale=0.61
        def conv(v): return [(v[0]-8)*scale,32+(v[1]-6)*scale,(v[2]-8)*scale]
        def rnd(v):return [round(x,4) for x in v]
        for element in hat["elements"]:
            group=element["faces"]["north"]["texture"][1:]
            lo,hi=conv(element["from"]),conv(element["to"])
            cube={"origin":rnd(lo),"size":rnd([b-a for a,b in zip(lo,hi)]),
                  "uv":{face:{"uv":[0,0],"uv_size":[16,16]} for face in ("north","south","east","west","up","down")}}
            if element.get("rotation"):
                rot=element["rotation"];angles=[0,0,0];angles["xyz".index(rot["axis"])]=rot["angle"]
                cube.update({"pivot":rnd(conv(rot["origin"])),"rotation":angles})
            groups[group].append(cube)
        geometries=[]; paths={};controllers={}
        for group,cubes in groups.items():
            ident="geometry.aicraft.witch_hat."+group
            geometries.append({"description":{"identifier":ident,"texture_width":16,"texture_height":16,"visible_bounds_width":3,"visible_bounds_height":4,"visible_bounds_offset":[0,2,0]},
                "bones":[{"name":"head","pivot":[0,24,0],"binding":"q.item_slot_to_bone_name(c.item_slot)","cubes":cubes}]})
            ns,loc=hat["textures"][group].split(":",1)
            dest="textures/models/armor/aicraft/witch_hat_"+group
            shutil.copyfile(assets/ns/"textures"/(loc+".png"),pack/(dest+".png"))
            paths[group]=dest
            controllers["controller.render.aicraft.witch_hat."+group]={"geometry":"Geometry."+group,"materials":[{"*":"Material.default"}],"textures":["Texture."+group]}
        dump(pack/"models/entity/aicraft_witch_hat.geo.json",{"format_version":"1.16.0","minecraft:geometry":geometries})
        dump(pack/"render_controllers/aicraft_witch_hat.render_controllers.json",{"format_version":"1.8.0","render_controllers":controllers})
        hatids=[d["bedrock_identifier"] for d in v2["minecraft:netherite_helmet"] if "witch_hat" in d["bedrock_identifier"]]+["geyser_custom:"+d["name"] for d in v1["minecraft:netherite_helmet"] if "witch_hat" in d["name"]]
        for ident in hatids:
            dump(pack/"attachables"/(ident.replace(":","_")+".json"),{"format_version":"1.8.0","minecraft:attachable":{"description":{
                "identifier":ident,"materials":{"default":"armor"},
                "textures":paths,"geometry":{g:"geometry.aicraft.witch_hat."+g for g in groups},
                "render_controllers":list(controllers)
            }}})
        # File integrity and cross-reference validation.
        for f in pack.rglob("*.json"): json.loads(f.read_text(encoding="utf-8"))
        for e in atlas.values(): assert (pack/(e["textures"]+".png")).is_file()
        for base_id,defs in v2.items():
            for d in defs:
                assert d["bedrock_options"]["icon"] in atlas
                assert base_id!="minecraft:elytra"
                assert d["type"] in ("legacy","definition")
                if d["type"]=="legacy":
                    assert isinstance(d["custom_model_data"],int)
        for base_id,defs in v1.items():
            defs.sort(key=lambda d: d["custom_model_data"],reverse=True)
            assert all(d["icon"] in atlas for d in defs)
        dump(out/"aicraft-mappings.json",{"format_version":2,"items":dict(v2)})
        dump(out/"aicraft-mappings-v1.json",{"format_version":1,"items":dict(v1)})
        dest=out/"bedrock-pack.mcpack"
        with zipfile.ZipFile(dest,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for f in sorted(pack.rglob("*")):
                if f.is_file():
                    entry=zipfile.ZipInfo(f.relative_to(pack).as_posix(),(2026,1,1,0,0,0))
                    entry.compress_type=zipfile.ZIP_DEFLATED
                    z.writestr(entry,f.read_bytes())
        with zipfile.ZipFile(dest) as z:
            assert z.testzip() is None
            assert "manifest.json" in z.namelist() and "pack.mcmeta" not in z.namelist()
        digest=hashlib.sha1(dest.read_bytes()).hexdigest()
        (out/"bedrock-pack.sha1").write_text(digest+"\n",encoding="ascii")
        print(f"Bedrock SHA1 {digest}; {len(inventory)} CMD mappings, {sum(map(len,v2.values()))} v2, {len(atlas)} icons, {len(ids)} unique v2 identifiers.")
        print("Java SHA1",hashlib.sha1(base.read_bytes()).hexdigest())

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--base",type=Path,default=Path("server-pack.zip"))
    p.add_argument("--output",type=Path,default=Path("."))
    args=p.parse_args()
    build(args.base,args.output)
