# AIcraft Portal Bridge 1.0.0

A Geyser extension, **not** a Bukkit plugin. Compiled against the exact
Geyser-Spigot 2.12.2-b1351, commit 58c6313e8fab39991e7463d28e5182e7f98a64c4.
Use a full JDK 21 or newer and the locally supplied Geyser-Spigot.jar to rebuild.

The five supported Java item_model keys are the existing Stargate inactive/active
and Nexus closed/open/gold. Other item displays are kept hidden. Custom
Bedrock entity registration uses the Geyser 2.11+ API; the missing Java
ITEM_DISPLAY registry definition requires Geyser internals, so startup is
locked to the exact build and will not override an existing display translator.

Bedrock pack version, UUID and SHA-256 must match. With forced Bedrock packs,
the Geyser session finishes the Bedrock pack phase before it connects to Java.
For that session, the exact approved Java UUID/SHA receives successful resource
pack status so the existing portal plugins can show their display. Other packs
and Java clients are unaffected. This is equivalent-pack acknowledgement, not
a download of the Java ZIP on Bedrock. Other plugins checking the same status
may assume other Java assets are supported; unsupported displays remain hidden.

No inventory, blocks, world storage or teleports are modified. No Geyser JAR
is replaced or included. Resource pack actual client rendering, transformations,
visibility and closed/open state changes still need a live PS5/Java test.
Elytras remain unchanged on Java; Bedrock flying items deliberately remain vanilla.

Build: ./build.sh /path/to/Geyser-Spigot.jar. The source requires no third-party
extension or dependency besides the supplied Geyser jar and its normal runtime.
