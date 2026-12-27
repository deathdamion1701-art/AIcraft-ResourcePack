package de.aicraft.elytrabridge;

import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.util.*;
import java.util.zip.ZipFile;
import org.geysermc.api.Geyser;
import org.geysermc.geyser.GeyserImpl;
import org.geysermc.geyser.api.GeyserApi;
import org.geysermc.geyser.api.item.custom.v2.CustomItemDefinition;
import org.geysermc.geyser.api.item.custom.v2.CustomItemBedrockOptions;
import org.geysermc.geyser.api.item.custom.v2.CustomItemIcons;
import org.geysermc.geyser.api.predicate.context.item.ItemPredicateContext;
import org.geysermc.geyser.api.util.Identifier;
import org.geysermc.geyser.impl.IdentifierImpl;
import org.geysermc.geyser.item.custom.GeyserCustomItemDefinition;
import org.geysermc.geyser.item.custom.GeyserCustomItemBedrockOptions;
import org.geysermc.geyser.item.custom.GeyserCustomItemIcons;
import org.geysermc.geyser.entity.properties.type.IntProperty;

public final class ElytraSelfTest {
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    static ItemPredicateContext context(float cmd){
        return (ItemPredicateContext)Proxy.newProxyInstance(ItemPredicateContext.class.getClassLoader(),new Class<?>[]{ItemPredicateContext.class},(p,m,a)->{
            if(m.getName().equals("customModelDataFloat")){check((Integer)a[0]==0,"CMD index");return cmd;}
            throw new AssertionError("Unexpected predicate method "+m.getName());
        });
    }
    public static void main(String[] args)throws Exception{
        GeyserApi api=(GeyserApi)Proxy.newProxyInstance(GeyserApi.class.getClassLoader(),new Class<?>[]{GeyserApi.class},(p,m,a)->{
            if(!m.getName().equals("provider"))throw new AssertionError("Unexpected Geyser API method "+m.getName());
            Class<?> type=(Class<?>)a[0];Object[] values=(Object[])a[1];
            if(type==Identifier.class)return IdentifierImpl.of((String)values[0],(String)values[1]);
            if(type==CustomItemDefinition.Builder.class)return new GeyserCustomItemDefinition.Builder((Identifier)values[0],(Identifier)values[1]);
            if(type==CustomItemBedrockOptions.Builder.class)return new GeyserCustomItemBedrockOptions.Builder();
            if(type==CustomItemIcons.Builder.class)return new GeyserCustomItemIcons.Builder();
            if(type==CustomItemIcons.class)return new GeyserCustomItemIcons(null,null);
            throw new AssertionError("Unexpected API provider "+type);
        });
        Geyser.set(api);
        Properties p=new Properties();
        try(var in=GeyserImpl.class.getResourceAsStream("/git.properties")) {p.load(in);}
        check(ElytraBridge.BUILD.equals(p.getProperty("git.commit.id")),"exact Geyser build");
        check(ElytraBridge.BASE_SHA.equals(ElytraBridge.sha(Path.of(args[0]))),"base SHA256");
        check(ElytraBridge.WINGS_SHA.equals(ElytraBridge.sha(Path.of(args[1]))),"overlay SHA256");
        var nativeModel=Identifier.of("minecraft:elytra");
        Set<String> ids=new HashSet<>();
        try(ZipFile zip=new ZipFile(args[1])){
            for(Variant v:Variant.values()){
                check(Variant.resolve(v.id(),"minecraft:elytra",0)==v.index,"equipment "+v);
                check(Variant.resolve(null,v.id(),0)==v.index,"item model "+v);
                check(Variant.resolve(null,"minecraft:elytra",v.cmd)==v.index,"CMD "+v);
                var actual=ElytraBridge.item(v,"model",Identifier.of(v.id()),false);
                var legacy=ElytraBridge.item(v,"cmd",nativeModel,true);
                for(var item:List.of(actual,legacy)){
                    check(ids.add(item.bedrockIdentifier().toString()),"unique item identifier");
                    check(item.icon().equals(v.icon()),"right icon");
                    check(item.components().keySet().isEmpty()&&item.removedComponents().isEmpty(),"no component override");
                    check(zip.getEntry("attachables/"+item.bedrockIdentifier().toString().replace(':','_')+".json")!=null,"attachable exists");
                }
                check(actual.predicates().isEmpty(),"direct item model");
                check(legacy.predicates().size()==1,"legacy exact predicate");
                var pred=legacy.predicates().get(0);
                check(pred.test(context(v.cmd)),"actual builder's exact CMD");
                check(!pred.test(context(v.cmd+.5f)),"no range-match leakage");
                check(!pred.test(context(0)),"vanilla does not match");
                for(Variant other:Variant.values())if(other!=v)check(!pred.test(context(other.cmd)),"other variant never matches");
            }
        }
        check(Variant.resolve(null,"minecraft:elytra",0)==0,"vanilla");
        check(Variant.resolve(null,"example:unrelated",5001)==0,"foreign model not overridden");
        check(Variant.resolve(null,"minecraft:elytra",999999)==0,"unknown CMD");
        var property=new IntProperty(Identifier.of(ElytraBridge.PROPERTY),6,0,0);
        check(property.defaultValue(0).getValue()==0,"vanilla property default");
        check(property.createValue(0,6).getValue()==6,"last paletted property");
        System.out.println("PASS: exact original Geyser JAR, both SHA256 digests, 12 real Geyser item definitions with exact legacy match, 6 property values, vanilla fallback, no component overrides.");
    }
}
