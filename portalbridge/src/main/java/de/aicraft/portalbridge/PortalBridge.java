package de.aicraft.portalbridge;

import java.util.*;
import java.io.InputStream;
import org.geysermc.event.subscribe.Subscribe;
import org.geysermc.geyser.GeyserImpl;
import org.geysermc.geyser.api.connection.GeyserConnection;
import org.geysermc.geyser.api.entity.custom.CustomEntityDefinition;
import org.geysermc.geyser.api.event.bedrock.SessionLoadResourcePacksEvent;
import org.geysermc.geyser.api.event.lifecycle.*;
import org.geysermc.geyser.api.extension.Extension;
import org.geysermc.geyser.api.util.Identifier;
import org.geysermc.geyser.entity.*;
import org.geysermc.geyser.entity.properties.type.IntProperty;
import org.geysermc.geyser.entity.properties.type.FloatProperty;
import org.geysermc.geyser.registry.Registries;
import org.geysermc.geyser.session.GeyserSession;
import org.geysermc.geyser.translator.protocol.PacketTranslator;
import org.geysermc.mcprotocollib.protocol.data.game.ResourcePackStatus;
import org.geysermc.mcprotocollib.protocol.data.game.entity.metadata.MetadataTypes;
import org.geysermc.mcprotocollib.protocol.data.game.entity.type.EntityType;
import org.geysermc.mcprotocollib.protocol.packet.common.clientbound.ClientboundResourcePackPushPacket;
import org.geysermc.mcprotocollib.protocol.packet.common.serverbound.ServerboundResourcePackPacket;

/** AIcraft's narrow portal-only translator. No server world/inventory changes. */
public final class PortalBridge implements Extension {
    static final String BUILD = "58c6313e8fab39991e7463d28e5182e7f98a64c4";
    static final String JAVA_SHA = "fb4ac4bc95eb1f5378442bce9de0607c504359d9";
    static final String BEDROCK_SHA256 = "ad236cbfb2c4331d24e90b7f0cd023dd9ff8b3133ac0e3cf46e7656e74b03283";
    static final UUID JAVA_UUID = UUID.fromString("bc109b89-d67a-3614-a86a-e994aaf34c67");
    static final UUID BEDROCK_UUID = UUID.fromString("23fdc074-b77d-4c62-9bed-1efa323f0255");
    static Identifier ENTITY;
    static final Map<String,FloatProperty> FLOATS = new LinkedHashMap<>();
    static IntProperty MODE;
    static final Set<GeyserConnection> OFFERED = Collections.synchronizedSet(Collections.newSetFromMap(new WeakHashMap<>()));
    private BedrockEntityDefinition definition;
    private boolean exact, ready;

    @Subscribe public void initialize(GeyserPreInitializeEvent event) {
        try (java.util.jar.JarFile jar=new java.util.jar.JarFile(java.nio.file.Path.of(GeyserImpl.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toFile());
             InputStream input=jar.getInputStream(jar.getJarEntry("git.properties"))) {
            Properties p=new Properties();p.load(input);
            exact=BUILD.equals(p.getProperty("git.commit.id"));
            if(!exact)logger().warning("Unbekannter Geyser-Build. AIcraftPortalBridge bleibt aus; Geyser selbst bleibt unverändert.");
        } catch(Exception e) { logger().warning("Build nicht prüfbar; Bridge deaktiviert."); }
    }
    @Subscribe public void define(GeyserDefineEntitiesEvent event) {
        if(!exact)return;
        // Geyser's Java entity registry is intentionally mutable at both
        // definition events. It cannot be looked up until after freeze().
        // VanillaEntityType.Builder.build() registers atomically and the
        // registry itself refuses duplicate IDs/keys before modifying entries.
        // Never read or freeze Geyser's registry here.
        try {
            ENTITY=Identifier.of("aicraft:portal_display");
            CustomEntityDefinition d=CustomEntityDefinition.of(ENTITY);
            event.register(d);
            definition=(BedrockEntityDefinition)d;
        } catch(RuntimeException|LinkageError e) { definition=null; logger().error("Portal-Definition nicht registriert",e); }
    }

    @Subscribe public void properties(GeyserDefineEntityPropertiesEvent event) {
        if(definition==null)return;
        ready=false;
        try {
            MODE=(IntProperty)event.registerIntegerProperty(ENTITY,Identifier.of("aicraft:mode"),0,5,0);
            for(String k:new String[]{"yaw","lx","ly","lz","rx","ry","rz"})
                FLOATS.put(k,(FloatProperty)event.registerFloatProperty(ENTITY,Identifier.of("aicraft:"+k),-360,360,0f));
            for(String k:new String[]{"tx","ty","tz"})
                FLOATS.put(k,(FloatProperty)event.registerFloatProperty(ENTITY,Identifier.of("aicraft:"+k),-128,128,0f));
            for(String k:new String[]{"sx","sy","sz"})
                FLOATS.put(k,(FloatProperty)event.registerFloatProperty(ENTITY,Identifier.of("aicraft:"+k),0,128,1f));
            // Java 26.3 ITEM_DISPLAY metadata: base 0-7, display 8-22,
            // item stack 23, transform context 24. Others are deliberately ignored.
            var b=VanillaEntityType.builder(PortalEntity::new)
                .type(EntityType.ITEM_DISPLAY).width(0.001f).height(0.001f).offset(0).bedrockDefinition(definition);
            for(int i=0;i<11;i++)b.addTranslator(null);
            b.addTranslator(MetadataTypes.VECTOR3,PortalEntity::translation)
             .addTranslator(MetadataTypes.VECTOR3,PortalEntity::scale)
             .addTranslator(MetadataTypes.QUATERNION,PortalEntity::left)
             .addTranslator(MetadataTypes.QUATERNION,PortalEntity::right);
            for(int i=15;i<23;i++)b.addTranslator(null);
            b.addTranslator(MetadataTypes.ITEM_STACK,PortalEntity::item)
             .addTranslator(MetadataTypes.BYTE,PortalEntity::context).build();
            ready=true;
            logger().info("AIcraft-Portalübersetzung bereit (nur fünf bekannte Modelle).");
        } catch(RuntimeException|LinkageError e) {logger().error("Portal-Übersetzung konnte nicht registriert werden",e);}
    }

    @Subscribe public void packs(SessionLoadResourcePacksEvent e) {
        if(!ready)return;
        // The downstream Java connection is opened only after the forced Bedrock
        // pack phase COMPLETED. Record whether our exact version was offered.
        if(GeyserImpl.getInstance().config().gameplay().forceResourcePacks() &&
           e.resourcePacks().stream().anyMatch(p -> BEDROCK_UUID.equals(p.uuid()) &&
                "0.9.14".equals(p.manifest().header().version().toString()) &&
                BEDROCK_SHA256.equals(java.util.HexFormat.of().formatHex(p.codec().sha256())))) {
            OFFERED.add(e.connection());
        } else OFFERED.remove(e.connection());
    }

    @Subscribe public void finish(GeyserPostInitializeEvent event) {
        if(!ready)return;
        try {
            var old=Registries.JAVA_PACKET_TRANSLATORS.get(ClientboundResourcePackPushPacket.class);
            if(old==null || !old.getClass().getName().equals("org.geysermc.geyser.translator.protocol.java.JavaClientboundResourcePackPushPacket")) {
                logger().warning("Java-Pack-Übersetzer nicht unverändert; keine Registrierung überschrieben.");
                return;
            }
            @SuppressWarnings("unchecked") PacketTranslator<ClientboundResourcePackPushPacket> previous=(PacketTranslator<ClientboundResourcePackPushPacket>)old;
            Registries.JAVA_PACKET_TRANSLATORS.register(ClientboundResourcePackPushPacket.class,
                new PacketTranslator<ClientboundResourcePackPushPacket>() {
                    @Override public void translate(GeyserSession session,ClientboundResourcePackPushPacket p) {
                        if(OFFERED.contains(session) && JAVA_UUID.equals(p.getId()) && JAVA_SHA.equalsIgnoreCase(p.getHash())) {
                            session.sendDownstreamPacket(new ServerboundResourcePackPacket(p.getId(),ResourcePackStatus.ACCEPTED));
                            session.sendDownstreamPacket(new ServerboundResourcePackPacket(p.getId(),ResourcePackStatus.DOWNLOADED));
                            session.sendDownstreamPacket(new ServerboundResourcePackPacket(p.getId(),ResourcePackStatus.SUCCESSFULLY_LOADED));
                        } else previous.translate(session,p);
                    }
                });
            logger().info("Pack-Rückmeldung nur für das geprüfte AIcraft-Paar aktiviert; Java-Packs anderer Server bleiben unverändert.");
        } catch(RuntimeException|LinkageError e){logger().error("Pack-Rückmeldung nicht eingerichtet",e);}
    }
}
