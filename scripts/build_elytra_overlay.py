"""Build only Bedrock's cosmetic overlay from the approved AIcraft assets.

Uses client-provided vanilla geometry, material and animation references; does
not include any vanilla texture/model. The existing base pack stays byte-identical.
"""
import json, hashlib, zipfile, sys, io
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
variants=json.loads((ROOT/'elytrabridge/variants.json').read_text())
java,base,out=map(Path,sys.argv[1:4])
out.mkdir(parents=True,exist_ok=True)
assert hashlib.sha1(java.read_bytes()).hexdigest()=="fb4ac4bc95eb1f5378442bce9de0607c504359d9"
assert hashlib.sha256(base.read_bytes()).hexdigest()=="ad236cbfb2c4331d24e90b7f0cd023dd9ff8b3133ac0e3cf46e7656e74b03283"
with zipfile.ZipFile(java) as z, zipfile.ZipFile(base) as b:
    data={}
    def write(path,obj):
        data[path]=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()
    manifest=json.loads(b.read('manifest.json'))
    write('manifest.json',{
        "format_version":2,
        "header":{"name":"AIcraft – Elytren (Bedrock)","description":"1.0.0 – sechs individuelle Flügel, Vanilla-Flugmechanik","uuid":"246902d4-c936-4154-9178-e71eeeef103b","version":[1,0,0],"min_engine_version":[1,21,0]},
        "modules":[{"type":"resources","uuid":"1b60c377-e43a-4f4f-8847-1c279896c643","version":[1,0,0]}],
        "dependencies":[{"uuid":manifest['header']['uuid'],"version":manifest['header']['version']}]
    })
    atlas=json.loads(b.read('textures/item_texture.json'))
    baseAtlas=json.loads(b.read('textures/item_texture.json'))['texture_data']
    wings={"default":"textures/models/armor/elytra","enchanted":"textures/misc/enchanted_actor_glint"}
    def attach(identifier,textures,controller):
        return {"format_version":"1.10.0","minecraft:attachable":{"description":{
            "identifier":identifier,
            "materials":{"default":"elytra","enchanted":"elytra_glint"},
            "textures":textures,
            "geometry":{"default":"geometry.elytra"},
            "animations":{"default_controller":"controller.animation.elytra.default","default":"animation.elytra.default","gliding":"animation.elytra.gliding","sneaking":"animation.elytra.sneaking","sleeping":"animation.elytra.sleeping","swimming":"animation.elytra.swimming"},
            "scripts":{"parent_setup":"v.chest_layer_visible = 0.0;","animate":["default_controller"]},
            "render_controllers":[controller]
        }}}
    for v in variants:
        k=v['key']
        # Existing 64x32 approved UV layout matches the 10x20x2 wing at (22,0).
        src=f'assets/aicraft/textures/entity/equipment/wings/{k}.png'
        assert Image.open(io.BytesIO(z.read(src))).size==(64,32)
        w=f'textures/models/armor/aicraft/elytra/{k}'
        icon=f'textures/items/aicraft/elytra/{k}'
        data[w+'.png']=z.read(src)
        data[icon+'.png']=z.read(f'assets/aicraft/textures/item/{k}.png')
        atlas['texture_data']['aicraft_wings_'+k]={"textures":icon}
        wings[k]=w
        for kind in ('model','cmd'):
            name=f'wings_{k}_{kind}'
            write(f'attachables/aicraft_{name}.json',attach('aicraft:'+name,{"default":w,"enchanted":wings['enchanted']},"controller.render.armor"))
    assert all(atlas['texture_data'][k]==v for k,v in baseAtlas.items())
    write('textures/item_texture.json',atlas)
    # This one native attachable is needed for the local player: Geyser deliberately
    # sends vanilla elytra in their chest slot so Bedrock can actually glide.
    write('attachables/elytra.json',attach('minecraft:elytra',wings,"controller.render.aicraft.elytra_variant"))
    prop="aicraft:elytra_variant"
    # Direct queries handle actor context, owning_entity covers attachable context.
    idx=f"(q.has_property('{prop}') ? math.clamp(q.property('{prop}'), 0, 6) : ((c.owning_entity->q.has_property('{prop}')) ? math.clamp(c.owning_entity->q.property('{prop}'), 0, 6) : 0))"
    write('render_controllers/aicraft_elytra.render_controllers.json',{
        "format_version":"1.8.0",
        "render_controllers":{"controller.render.aicraft.elytra_variant":{
            "arrays":{"textures":{"Array.wings":["Texture.default"]+["Texture."+v['key'] for v in variants]}},
            "geometry":"Geometry.default",
            "materials":[{"*":"q.is_enchanted ? Material.enchanted : Material.default"}],
            "textures":[f"Array.wings[{idx}]","Texture.enchanted"]
        }}
    })
    name=out/'bedrock-elytra-pack.mcpack'
    with zipfile.ZipFile(name,'w',zipfile.ZIP_DEFLATED) as dest:
        for path,content in sorted(data.items()):
            # Deterministic output and stable cache key.
            info=zipfile.ZipInfo(path,(2026,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            dest.writestr(info,content)
    with zipfile.ZipFile(name) as dest:
        assert dest.testzip() is None
        for path in dest.namelist():
            if path.endswith('.json'):json.loads(dest.read(path))
            if path.endswith('.png'):Image.open(io.BytesIO(dest.read(path))).verify()
        # Every non-stock texture reference resolves in the overlay or base.
        for path in dest.namelist():
            if path.startswith('attachables/'):
                d=json.loads(dest.read(path))['minecraft:attachable']['description']
                for t in d['textures'].values():
                    if '/aicraft/' in t:assert t+'.png' in data
        for t in atlas['texture_data'].values():
            textures=t['textures'] if isinstance(t['textures'],list) else [t['textures']]
            for x in textures:
                if isinstance(x,str) and '/aicraft/' in x:assert x+'.png' in data or x+'.png' in b.namelist(),x
    print(name,hashlib.sha1(name.read_bytes()).hexdigest(),hashlib.sha256(name.read_bytes()).hexdigest())
    (out/'bedrock-elytra-pack.sha1').write_text(hashlib.sha1(name.read_bytes()).hexdigest()+'\n')
