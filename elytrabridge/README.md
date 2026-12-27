# AIcraft Elytra Bridge 1.0.0

A separate extension and resource-pack overlay for the exact Geyser build
2.12.2-b1351 (58c6313e8fab39991e7463d28e5182e7f98a64c4). The existing
PortalBridge and both original 0.9.14 packs are untouched.

The six original AIcraft item sprites and wing textures are taken from the
approved project Java pack. No copied vanilla assets: the overlay references
the vanilla client's geometry, material, animation and default texture.
Mappings use the actual six item-model keys and exact historic CMD values.
No item components are altered. Geyser's GliderUtils remains responsible for
the native elytra in the local player's chest slot. A registered integer
minecraft:player property drives the native attachable texture selection.
The per-session check runs on the Geyser event loop every 250ms but only
tracks player entities and sends changes, with a periodic nonzero refresh.
The check stops on disconnect or error. Reuses vanilla flight and inventories.
The overlay is priority HIGH and retains the base item atlas entries.

Build the overlay first:
`python scripts/build_elytra_overlay.py server-pack.zip bedrock-pack.mcpack out`.
The source requires the matching SHA256 embedded in ElytraBridge.java.
Build the extension: `./elytrabridge/build.sh /path/to/Geyser-Spigot.jar`.
Run ElytraSelfTest against the base and overlay packs. The test uses actual
Geyser item-definition builders and the exact binary provided by the server
owner, without starting a server. Real client render behavior, pack stacking,
armor-slot transitions and gliding still need the prescribed in-game test.
