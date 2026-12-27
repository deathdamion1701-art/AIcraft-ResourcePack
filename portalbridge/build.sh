#!/usr/bin/env bash
# Build against the exact, user-supplied Geyser-Spigot.jar (not redistributed).
set -euo pipefail
cd "$(dirname "$0")"
GEYSER=$(realpath "${1:?Usage: ./build.sh /path/to/Geyser-Spigot.jar}")
rm -rf build
mkdir -p build/classes build/testclasses
javac --release 21 -encoding UTF-8 -cp "$GEYSER" -d build/classes $(find src/main/java -name '*.java')
cp src/main/resources/extension.yml build/classes/
jar --create --file build/AIcraft-PortalBridge-1.0.1-Geyser-2.12.2-b1351.jar -C build/classes .
javac --release 21 -encoding UTF-8 -cp "$GEYSER:build/classes" -d build/testclasses $(find src/test/java -name '*.java')
echo "Compiled against $GEYSER"
echo "Offline test: java -cp \"$GEYSER:build/classes:build/testclasses\" de.aicraft.portalbridge.BridgeSelfTest ../server-pack.zip ../bedrock-pack.mcpack"
echo "Registry test: java -cp \"$GEYSER:build/classes:build/testclasses\" de.aicraft.portalbridge.RegistryLifecycleSelfTest"
