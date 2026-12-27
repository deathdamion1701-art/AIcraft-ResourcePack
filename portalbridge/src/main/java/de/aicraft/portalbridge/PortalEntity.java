package de.aicraft.portalbridge;

import org.cloudburstmc.math.vector.Vector3f;
import org.cloudburstmc.math.vector.Vector2f;
import org.cloudburstmc.math.imaginary.Quaternionf;
import org.cloudburstmc.protocol.bedrock.data.entity.EntityFlag;
import org.cloudburstmc.protocol.bedrock.packet.AddEntityPacket;
import org.geysermc.geyser.entity.spawn.EntitySpawnContext;
import org.geysermc.geyser.entity.type.Entity;
import org.geysermc.geyser.item.Items;
import org.geysermc.mcprotocollib.protocol.data.game.entity.metadata.EntityMetadata;
import org.geysermc.mcprotocollib.protocol.data.game.entity.metadata.type.ByteEntityMetadata;
import org.geysermc.mcprotocollib.protocol.data.game.item.ItemStack;
import org.geysermc.mcprotocollib.protocol.data.game.item.component.DataComponentTypes;

final class PortalEntity extends Entity {
    private int mode=0;
    private int displayContext=0;
    private Vector3f size=Vector3f.from(1,1,1);
    PortalEntity(EntitySpawnContext context) {
        super(context);
        setFlag(EntityFlag.HAS_GRAVITY,false);
        setFlag(EntityFlag.HAS_COLLISION,false);
        setFlag(EntityFlag.CAN_SHOW_NAME,false);
        setInvisible(true);
        writeYaw();
    }
    static int model(String id) {
        return switch(id) {
            case "aicraft:stargate_ring_inactive" -> 1;
            case "aicraft:stargate_ring_active" -> 2;
            case "aicraft:nexus/closed" -> 3;
            case "aicraft:nexus/open" -> 4;
            case "aicraft:nexus/gold" -> 5;
            default -> 0;
        };
    }
    void item(EntityMetadata<ItemStack,?> m) {
        ItemStack s=m.getValue();int next=0;
        if(s!=null && s.getDataComponentsPatch()!=null &&
           (s.getId()==Items.PAPER.javaId() || s.getId()==Items.LODESTONE.javaId())) {
            Object k=s.getDataComponentsPatch().get(DataComponentTypes.ITEM_MODEL);
            if(k!=null)next=model(k.toString());
            if(next>=3 && s.getId()!=Items.PAPER.javaId())next=0;
        }
        if(!PortalBridge.OFFERED.contains(session))next=0;
        mode=next;
        propertyManager.addProperty(PortalBridge.MODE,mode);
        setInvisible(mode==0);
        writeScale();
    }
    void context(ByteEntityMetadata m){displayContext=m.getPrimitiveValue();writeScale();}
    void scale(EntityMetadata<Vector3f,?> m){size=m.getValue();writeScale();}
    void translation(EntityMetadata<Vector3f,?> m){
        Vector3f v=m.getValue();number("tx",v.getX());number("ty",v.getY());number("tz",v.getZ());
    }
    void left(EntityMetadata<Quaternionf,?> m){rotation("l",m.getValue());}
    void right(EntityMetadata<Quaternionf,?> m){rotation("r",m.getValue());}
    private void writeScale(){
        // Java clamps item-model fixed scale to 4; the original JSON specifies 7.8.
        // The entity transformation is then applied on top, without a second clamp.
        float factor=(mode==1||mode==2)&&displayContext==8?4.0f:1f;
        number("sx",Math.abs(size.getX()*factor));number("sy",Math.abs(size.getY()*factor));number("sz",Math.abs(size.getZ()*factor));
    }
    private void number(String key,float v){
        if(!Float.isFinite(v))return;
        var p=PortalBridge.FLOATS.get(key);
        if(p!=null)propertyManager.addProperty(p,Math.max(p.min(),Math.min(p.max(),v)));
    }
    private void rotation(String prefix,Quaternionf q){
        // XYZ Euler angles for the portal's local rotations; the default gate
        // transformations are identity, with N/S versus E/W encoded by actor yaw.
        if(q==null)return;
        double x=q.getX(), y=q.getY(), z=q.getZ(), w=q.getW();
        double norm=Math.sqrt(x*x+y*y+z*z+w*w);if(norm<1e-8||!Double.isFinite(norm))return;
        x/=norm;y/=norm;z/=norm;w/=norm;
        double rx=Math.atan2(2*(w*x+y*z),1-2*(x*x+y*y));
        double ry=Math.asin(Math.max(-1,Math.min(1,2*(w*y-z*x))));
        double rz=Math.atan2(2*(w*z+x*y),1-2*(y*y+z*z));
        number(prefix+"x",(float)Math.toDegrees(rx));number(prefix+"y",(float)Math.toDegrees(ry));number(prefix+"z",(float)Math.toDegrees(rz));
    }
    private void writeYaw(){number("yaw",-getYaw());}
    @Override public void addAdditionalSpawnData(AddEntityPacket p){
        p.setRotation(Vector2f.ZERO);p.setHeadRotation(0);p.setBodyRotation(0);
    }
    @Override public Vector3f bedrockRotation(){return Vector3f.ZERO;}
    @Override public void moveAbsoluteRaw(Vector3f p,float yaw,float pitch,float headYaw,boolean ground,boolean teleported){
        super.moveAbsoluteRaw(p,yaw,pitch,headYaw,ground,teleported);
        writeYaw();if(isValid())updateBedrockMetadata();
    }
}
