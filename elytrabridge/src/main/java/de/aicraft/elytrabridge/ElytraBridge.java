package de.aicraft.elytrabridge;

import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.TimeUnit;
import org.geysermc.event.subscribe.Subscribe;
import org.geysermc.geyser.GeyserImpl;
import org.geysermc.geyser.api.connection.GeyserConnection;
import org.geysermc.geyser.api.entity.property.GeyserEntityProperty;
import org.geysermc.geyser.api.event.bedrock.SessionLoadResourcePacksEvent;
import org.geysermc.geyser.api.event.bedrock.SessionJoinEvent;
import org.geysermc.geyser.api.event.bedrock.SessionDisconnectEvent;
import org.geysermc.geyser.api.event.lifecycle.*;
import org.geysermc.geyser.api.extension.Extension;
import org.geysermc.geyser.api.item.custom.v2.CustomItemBedrockOptions;
import org.geysermc.geyser.api.item.custom.v2.CustomItemDefinition;
import org.geysermc.geyser.api.item.custom.v2.CustomItemIcons;
import org.geysermc.geyser.api.pack.option.PriorityOption;
import org.geysermc.geyser.api.util.Identifier;
import org.geysermc.geyser.entity.type.player.PlayerEntity;
import org.geysermc.geyser.inventory.GeyserItemStack;
import org.geysermc.geyser.item.Items;
import org.geysermc.geyser.session.GeyserSession;
import org.geysermc.mcprotocollib.protocol.data.game.entity.EquipmentSlot;
import org.geysermc.mcprotocollib.protocol.data.game.item.component.DataComponentTypes;

/** Cosmetic only: no inventory changes, gliding flags, Java packets, or world modifications. */
public final class ElytraBridge implements Extension {
    static final String BUILD="58c6313e8fab39991e7463d28e5182e7f98a64c4";
    static final UUID BASE_UUID=UUID.fromString("23fdc074-b77d-4c62-9bed-1efa323f0255");
    static final String BASE_SHA="ad236cbfb2c4331d24e90b7f0cd023dd9ff8b3133ac0e3cf46e7656e74b03283";
    static final UUID WINGS_UUID=UUID.fromString("246902d4-c936-4154-9178-e71eeeef103b");
    static final String WINGS_SHA="e1b127412301e32876fe330ae177a2d244b01124bd1a84dd55b3b108223f30e9";
    static final String PROPERTY="aicraft:elytra_variant";
    private volatile boolean enabledForBuild;
    private volatile GeyserEntityProperty<Integer> property;
    private final Set<GeyserConnection> offered=Collections.synchronizedSet(Collections.newSetFromMap(new WeakHashMap<>()));
    private final Set<GeyserConnection> scanning=Collections.synchronizedSet(Collections.newSetFromMap(new WeakHashMap<>()));

    static String sha(Path p)throws Exception{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(p)));
    }
    @Subscribe public void initialize(GeyserPreInitializeEvent event) {
        try(var jar=new java.util.jar.JarFile(Path.of(GeyserImpl.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toFile());
            InputStream input=jar.getInputStream(jar.getJarEntry("git.properties"))) {
            Properties p=new Properties();p.load(input);
            if(!BUILD.equals(p.getProperty("git.commit.id"))) {
                logger().warning("Unbekannter Geyser-Build: Elytra-Erweiterung deaktiviert.");
                return;
            }
            Path packs=geyserApi().packDirectory();
            if(!BASE_SHA.equals(sha(packs.resolve("bedrock-pack.mcpack")))||
               !WINGS_SHA.equals(sha(packs.resolve("bedrock-elytra-pack.mcpack")))) {
                logger().warning("Bedrock-Basispaket oder Elytra-Zusatzpaket stimmt nicht: Erweiterung deaktiviert.");
                return;
            }
            if(!GeyserImpl.getInstance().config().gameplay().forceResourcePacks()||
               !GeyserImpl.getInstance().config().gameplay().enableCustomContent()) {
                logger().warning("Elytra-Erweiterung benötigt verpflichtende Bedrock-Packs und Custom-Content.");
                return;
            }
            enabledForBuild=true;
        }catch(Exception|LinkageError failure){
            logger().warning("Elytra-Erweiterung deaktiviert: "+failure.getMessage());
        }
    }

    /** The normal Geyser API registers cosmetic item mappings; no item ID overrides. */
    @Subscribe public void items(GeyserDefineCustomItemsEvent event) {
        if(!enabledForBuild)return;
        Identifier base=Identifier.of("minecraft:elytra");
        // Never compete with a separate mapping/plugin already handling elytras.
        if(!event.customItemDefinitions().getOrDefault(base,List.of()).isEmpty()){
            logger().warning("Vorhandene Elytra-Zuordnung erkannt; AIcraft überschreibt keine fremden Item-Zuordnungen.");
            return;
        }
        try {
            for(Variant v:Variant.values()){
                event.register(base,item(v,"model",Identifier.of(v.id()),false));
                event.register(base,item(v,"cmd",base,true));
            }
            logger().info("AIcraft: 12 Elytra-Zuordnungen (6 Modelle + 6 genaue CMD-IDs) registriert.");
        }catch(RuntimeException|LinkageError error){
            logger().error("Elytra-Item-Zuordnung nicht vollständig eingerichtet",error);
        }
    }

    static CustomItemDefinition item(Variant v,String route,Identifier model,boolean legacy) {
        var builder=CustomItemDefinition.builder(Identifier.of(v.itemId(route)),model)
            .displayName(v.label)
            .bedrockOptions(CustomItemBedrockOptions.builder()
                .icons(CustomItemIcons.builder().defaultIcon(v.icon())));
        if(legacy)builder.predicate(ctx->v.exactCmd(ctx.customModelDataFloat(0)));
        // Inherit vanilla base components. Geyser's GliderUtils still sends the
        // native elytra for the *local* equipped chest slot; flight stays native.
        return builder.build();
    }

    /** Register a player property with the supported lifecycle event, no registry reads. */
    @Subscribe public void properties(GeyserDefineEntityPropertiesEvent event) {
        if(!enabledForBuild)return;
        try{
            property=event.registerIntegerProperty(Identifier.of("minecraft:player"),Identifier.of(PROPERTY),0,6,0);
            logger().info("AIcraft: Elytra-Farbparameter bereit.");
        }catch(RuntimeException|LinkageError error){
            property=null;logger().error("Elytra-Farbparameter nicht eingerichtet",error);
        }
    }

    @Subscribe public void packs(SessionLoadResourcePacksEvent event){
        if(!enabledForBuild)return;
        boolean base=false,wings=false;
        for(var pack:event.resourcePacks()){
            if(BASE_UUID.equals(pack.uuid())&&BASE_SHA.equals(HexFormat.of().formatHex(pack.codec().sha256())))base=true;
            if(WINGS_UUID.equals(pack.uuid())&&WINGS_SHA.equals(HexFormat.of().formatHex(pack.codec().sha256())))wings=true;
        }
        if(base&&wings){
            // Preserve all base atlas entries; overlay gets higher priority.
            try {
                event.registerOptions(WINGS_UUID,PriorityOption.HIGH);
                offered.add(event.connection());
            }catch(RuntimeException|LinkageError failure){
                offered.remove(event.connection());
                logger().error("Elytra-Zusatzpaket-Priorität konnte nicht gesetzt werden",failure);
            }
        }else offered.remove(event.connection());
    }

    @Subscribe public void joined(SessionJoinEvent event) {
        if(property==null||!offered.contains(event.connection()))return;
        if(!(event.connection() instanceof GeyserSession session)||!scanning.add(session))return;
        new Tracking(session).schedule();
    }

    @Subscribe public void disconnected(SessionDisconnectEvent event){
        offered.remove(event.connection());
        scanning.remove(event.connection());
    }

    static int variant(GeyserItemStack stack){
        if(stack==null||stack.isEmpty()||!stack.is(Items.ELYTRA))return 0;
        var eq=stack.getComponent(DataComponentTypes.EQUIPPABLE);
        var m=stack.getComponent(DataComponentTypes.ITEM_MODEL);
        var cmd=stack.getComponent(DataComponentTypes.CUSTOM_MODEL_DATA);
        if(eq==null||eq.slot()!=EquipmentSlot.CHESTPLATE)return 0;
        float f=cmd==null||cmd.floats().isEmpty()?Float.NaN:cmd.floats().get(0);
        return Variant.resolve(eq.model()==null?null:eq.model().toString(),m==null?null:m.toString(),f);
    }

    private record Seen(long runtimeId,int color){}
    /** All access to inventory/entity cache occurs on that session's event loop.
     * Only players are tracked, no mob scans. Send only changes, plus a periodic
     * refresh of nonzero colors for dimension/respawn/skin reload recovery.
     */
    private final class Tracking {
        final GeyserSession session;
        Map<PlayerEntity,Seen> previous=new IdentityHashMap<>();
        Map<PlayerEntity,Seen> current;
        int cycle;
        boolean failureLogged;
        Tracking(GeyserSession session){this.session=session;}
        void schedule(){
            if(!session.isClosed()&&offered.contains(session))
                session.scheduleInEventLoop(this::tick,250,TimeUnit.MILLISECONDS);
        }
        void tick(){
            if(session.isClosed()||!offered.contains(session))return;
            try {
                if(session.isSpawned()){
                    cycle=(cycle+1)%10;
                    current=new IdentityHashMap<>();
                    var self=session.getPlayerEntity();
                    update(self,session.getPlayerInventory().getItem(6));
                    session.getEntityCache().forEachPlayerEntity(p->{
                        if(p!=self&&p.isValid())update(p,p.getItemInSlot(EquipmentSlot.CHESTPLATE));
                    });
                    previous=current;
                }else previous.clear();
            }catch(RuntimeException|LinkageError ex){
                if(!failureLogged){failureLogged=true;logger().error("Elytra-Farbabgleich beendet; Flug und Inventar unverändert",ex);}
                // Fail closed rather than continually throwing each quarter second.
                scanning.remove(session);
                return;
            }
            schedule();
        }
        void update(PlayerEntity p,GeyserItemStack chest){
            if(!p.isValid()||p.getPropertyManager()==null)return;
            int color=variant(chest);long rid=p.geyserId();
            Seen old=previous.get(p);
            current.put(p,new Seen(rid,color));
            if(old==null||old.runtimeId()!=rid||old.color()!=color||(color!=0&&cycle==0)){
                p.updatePropertiesBatched(batch->batch.update(property,color),true);
            }
        }
    }
}
