package de.aicraft.portalbridge;

import java.util.Properties;
import java.nio.file.*;
import java.util.HexFormat;
import java.security.MessageDigest;
import org.geysermc.geyser.GeyserImpl;

public final class BridgeSelfTest {
    private static void check(boolean b,String message){if(!b)throw new AssertionError(message);}
    public static void main(String[] args)throws Exception{
        Properties p=new Properties();
        try(var in=GeyserImpl.class.getResourceAsStream("/git.properties")) {p.load(in);}
        check(PortalBridge.BUILD.equals(p.getProperty("git.commit.id")),"wrong exact Geyser build");
        check(PortalBridge.JAVA_SHA.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-1").digest(Files.readAllBytes(Path.of(args[0]))))),"Java pack digest");
        check(PortalBridge.BEDROCK_SHA256.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(Path.of(args[1]))))),"Bedrock pack digest");
        String[] ids={"","aicraft:stargate_ring_inactive","aicraft:stargate_ring_active","aicraft:nexus/closed","aicraft:nexus/open","aicraft:nexus/gold"};
        for(int i=0;i<ids.length;i++)check(PortalEntity.model(ids[i])==i,"model "+ids[i]);
        check(PortalEntity.model("minecraft:diamond_sword")==0,"unknown item");
        check(PortalEntity.model("aicraft:nexus/invalid")==0,"unknown portal");
        // Do not initialize the server-provided MCProtocolLib/Netty runtime in this offline harness.
        var metadata=Class.forName("org.geysermc.mcprotocollib.protocol.data.game.entity.metadata.MetadataTypes",false,BridgeSelfTest.class.getClassLoader());
        var components=Class.forName("org.geysermc.mcprotocollib.protocol.data.game.item.component.DataComponentTypes",false,BridgeSelfTest.class.getClassLoader());
        check(components.getField("ITEM_MODEL")!=null && metadata.getField("ITEM_STACK")!=null && metadata.getField("VECTOR3")!=null && metadata.getField("QUATERNION")!=null,"metadata signatures");
        System.out.println("PASS: exact build, two pack digests, 5 model IDs, 3 hidden IDs, metadata field signatures (no live server)");
    }
}
