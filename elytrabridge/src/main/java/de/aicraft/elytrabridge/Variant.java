package de.aicraft.elytrabridge;

/** Stable palette shared with the Bedrock overlay. Unknown IDs deliberately stay vanilla. */
enum Variant {
    HIMMEL(1,"himmels_elytra",5001,"Himmelselytra"),
    MITHRIL(2,"mithril_elytra",5002,"Mithrilelytra"),
    DRACHE(3,"drachen_elytra",5003,"Drachenelytra"),
    SCHATTEN(4,"schatten_elytra",5004,"Schattenelytra"),
    SERAPH(5,"netherit_seraph_elytra",5011,"Netherit-Seraph-Elytra"),
    BIRTHDAY(6,"birthday_elytra",250001,"Geburtstagselytra");
    final int index,cmd; final String key,label;
    Variant(int index,String key,int cmd,String label) {
        this.index=index;this.key=key;this.cmd=cmd;this.label=label;
    }
    String id(){return "aicraft:"+key;}
    String itemId(String route){return "aicraft:wings_"+key+"_"+route;}
    String icon(){return "aicraft_wings_"+key;}
    boolean exactCmd(float candidate){return Float.isFinite(candidate)&&candidate==cmd;}
    static int resolve(String equipment,String itemModel,float cmd) {
        // Worn texture first. Fall back to the explicit item model and the six
        // exact, historically assigned CMD values. Unrelated custom item IDs
        // do not inherit an AIcraft color.
        for(Variant v:values()) if(v.id().equals(equipment))return v.index;
        for(Variant v:values()) if(v.id().equals(itemModel))return v.index;
        if(itemModel==null||"minecraft:elytra".equals(itemModel))
            for(Variant v:values())if(v.exactCmd(cmd))return v.index;
        return 0;
    }
}
