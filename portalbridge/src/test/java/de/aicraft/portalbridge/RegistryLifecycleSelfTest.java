package de.aicraft.portalbridge;

import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.List;
import org.geysermc.geyser.platform.spigot.shaded.net.kyori.adventure.key.Key;
import org.geysermc.api.Geyser;
import org.geysermc.geyser.api.GeyserApi;
import org.geysermc.geyser.api.entity.custom.CustomEntityDefinition;
import org.geysermc.geyser.api.event.lifecycle.GeyserDefineEntitiesEvent;
import org.geysermc.geyser.api.util.Identifier;
import org.geysermc.geyser.entity.CustomBedrockEntityDefinition;
import org.geysermc.geyser.entity.properties.GeyserEntityProperties;
import org.geysermc.geyser.impl.IdentifierImpl;
import org.geysermc.geyser.registry.java.JavaRegistryKey;
import org.geysermc.geyser.registry.java.SimpleJavaRegistry;
import org.geysermc.geyser.entity.GeyserEntityType;
import org.geysermc.mcprotocollib.protocol.data.game.entity.type.EntityType;

/** Exercise the actual b1351 mutable registry and the real define callback, without a network or server. */
public final class RegistryLifecycleSelfTest {
    private static void check(boolean b,String message){if(!b)throw new AssertionError(message);}
    public static void main(String[] args) throws Exception {
        GeyserApi api=(GeyserApi)Proxy.newProxyInstance(GeyserApi.class.getClassLoader(),new Class<?>[]{GeyserApi.class},(p,m,a)->{
            if(!m.getName().equals("provider"))throw new AssertionError("Unexpected Geyser API method "+m.getName());
            Class<?> type=(Class<?>)a[0];Object[] values=(Object[])a[1];
            if(type==Identifier.class)return IdentifierImpl.of((String)values[0],(String)values[1]);
            if(type==CustomEntityDefinition.class)return new CustomBedrockEntityDefinition((Identifier)values[0],new GeyserEntityProperties());
            throw new AssertionError("Unexpected API provider "+type);
        });
        Geyser.set(api);
        // Recreate exactly the original failure against the real Geyser registry.
        boolean originalFailure=false;
        try {GeyserEntityType.ofVanilla(EntityType.ITEM_DISPLAY).definition();}
        catch(IllegalStateException expected){originalFailure=expected.getMessage().contains("must be frozen");}
        check(originalFailure,"original fault reproduced");
        PortalBridge bridge=new PortalBridge();
        bridge.initialize(null);
        List<CustomEntityDefinition> registered=new ArrayList<>();
        GeyserDefineEntitiesEvent event=(GeyserDefineEntitiesEvent)Proxy.newProxyInstance(GeyserDefineEntitiesEvent.class.getClassLoader(),new Class<?>[]{GeyserDefineEntitiesEvent.class},(p,m,a)->{
            if(m.getName().equals("register")){registered.add((CustomEntityDefinition)a[0]);return null;}
            if(m.getName().equals("entities")||m.getName().equals("customEntities"))return registered;
            throw new AssertionError("Unexpected definition event method "+m.getName());
        });
        bridge.define(event);
        check(registered.size()==1,"define callback registers one custom entity before freeze");
        check(registered.get(0).identifier().toString().equals("aicraft:portal_display"),"custom entity identifier");
        // Verify a separate actual mutable registry rejects duplicate registration without overwriting,
        // and that lookup works only after freeze (the server owns freeze).
        var registry=new SimpleJavaRegistry<String>(new JavaRegistryKey<>(Key.key("minecraft:entity_type")));
        Key key=Key.key("minecraft:item_display");
        registry.register(10,key,"first");
        boolean duplicate=false;
        try{registry.register(10,key,"second");}catch(IllegalStateException expected){duplicate=expected.getMessage().contains("Duplicate entry");}
        check(duplicate,"duplicate entry refused");
        registry.freeze();
        check(registry.get(10).orElseThrow().equals("first"),"original definition preserved");
        System.out.println("PASS: reproduced original b1351 pre-freeze exception; corrected define callback registered once; actual registry duplicate protection verified");
    }
}
