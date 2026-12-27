# AIcraft ResourcePack 0.9.14 – Nexus Runentor & Bedrock Portal Bridge

**Testfreigabe für Geyser-Spigot 2.12.2-b1351 (git-master-58c6313).**
Java-Nexus-Portal: eigenständiges, dreidimensionales Runentor. Die bisherigen
Stargate-Ringmodelle, Java-Elytren, Werkzeuge, Relikte, Blumentöpfe und
anderen Java-Dateien bleiben unverändert. Bedrock enthält zusätzlich zu den
bereits vorhandenen Gegenständen den leeren Holzkrug als Block und die fünf
Portalzustände. Bepflanzte Töpfe bleiben Vanilla.

## Bridge-Update 1.0.0 → 1.0.1
Nur die alte PortalBridge-JAR aus dem extensions-Ordner entfernen und durch
1.0.1 ersetzen. Java- und Bedrock-Packs, Mappings, SHA1-Werte und Konfiguration
bleiben unverändert. MCXboxBroadcast bleibt installiert. Die korrigierte
Definition wurde gegen die tatsächliche, noch nicht eingefrorene Geyser-Registry
getestet; der vollständige Server-/PS5-Test steht noch aus.

## Einmalige Installation auf Nitrado
Vorher die vorhandenen Dateien und die zwei Config-Dateien sichern. Das
bisherige Bedrock-Pack und die bisherigen AIcraft-Zuordnungen nicht parallel
aktiv lassen. Fremde Geyser-Mappings und Erweiterungen unverändert lassen.

| Datei | Ordner |
| --- | --- |
| bedrock-pack.mcpack | plugins/Geyser-Spigot/packs/ |
| aicraft-mappings.json | plugins/Geyser-Spigot/custom_mappings/ |
| aicraft-blocks.json | plugins/Geyser-Spigot/custom_mappings/ |
| AIcraft-PortalBridge-1.0.1-Geyser-2.12.2-b1351.jar | plugins/Geyser-Spigot/extensions/ |

**Wichtig:** Die Bridge-JAR gehört in den Geyser-Ordner extensions, nicht in
den Bukkit-Ordner plugins. Geyser-Spigot.jar und die vorhandene
MCXboxBroadcast-Erweiterung bleiben unverändert. Keine zweite
aicraft-mappings-v1.json installieren. Das Item-Mapping ist das bisherige
Format 2; das Block-Mapping ist ein getrennter Eintrag für den leeren Topf.
In der von Damion bereitgestellten Geyser-config.yml sind
enable-custom-content: true und force-resource-packs: true bereits gesetzt.
Diese Einstellungen und alle Netzwerk-/Login-Einstellungen unverändert lassen.

In server.properties nur die Java-SHA1 ersetzen; Adresse und UUID beibehalten:

    resource-pack=https\://raw.githubusercontent.com/deathdamion1701-art/AIcraft-ResourcePack/main/server-pack.zip
    resource-pack-id=bc109b89-d67a-3614-a86a-e994aaf34c67
    resource-pack-sha1=fb4ac4bc95eb1f5378442bce9de0607c504359d9

In plugins/AIcraft-Nexus/config.yml **nur** diese drei vorhandenen
Einstellungen anpassen (nicht die gesamte Datei ersetzen):

    resource-pack-models: true
    resource-pack-id: 'bc109b89-d67a-3614-a86a-e994aaf34c67'
    resource-pack-sha1: 'fb4ac4bc95eb1f5378442bce9de0607c504359d9'

Danach einmal den Server neu starten, Java- und Bedrock-Spieler neu verbinden,
Ressourcenpakete akzeptieren. In der Konsole auf AIcraftPortalBridge und
die Meldungen "AIcraft-Portalübersetzung bereit" sowie "Pack-Rückmeldung
nur für das geprüfte AIcraft-Paar aktiviert" achten.

## Test
1. Java: normaler Stargate-Ring unverändert, Nexus-Tor grün/rot/gold
   entsprechend seinem Zustand, in beiden Himmelsrichtungen sichtbar.
2. Bedrock: Stargate-Ring aus beiden Richtungen, Nexus-Tor aus beiden
   Richtungen, Wechsel des Zustands, Weggehen und Wiederbetreten der Welt.
3. Holzkrug auf Boden setzen, Pflanze einsetzen, entfernen, nochmals setzen.
4. CitizenTrial-Werkzeuge und Brustplatte prüfen.

Die Bridge verwendet genau die Geyser-Buildnummer 1351 und die mitgelieferten
Pack-Hashes. Bei anderen Builds bleibt sie vorsorglich deaktiviert. Sie
verwendet interne Geyser-Registrierung, weil der exakte Build Java-ItemDisplays
sonst nicht übersetzt. Sie bestätigt das äquivalente Bedrock-Pack gegenüber
Java nur für das geprüfte Pack-Paar und nur bei verpflichtendem Bedrock-Pack.
Vanilla-Java-Spieler erhalten weiterhin die bisherige Fallback-Darstellung.
Andere Java-ItemDisplays werden nicht übersetzt. Die Bridge kann keine
komplette Java-Ressourcenpaketkompatibilität für andere Plugins garantieren.

## Prüfsummen
Java server-pack.zip:
fb4ac4bc95eb1f5378442bce9de0607c504359d9
Bedrock bedrock-pack.mcpack:
e031aa3c79e892a38c10e6f1e2b60eb5aa70ba5b

Die Bedrock-SHA1 dient nur der Dateikontrolle, nicht server.properties. Für
die lokal abgelegte mcpack-Datei ist keine zusätzliche SHA1-Einstellung nötig.

## Stand der Prüfung und Rückweg
Die Java- und Bedrock-ZIP-Dateien sind lesbar, JSON-Referenzen und
Änderungsvergleiche sind statisch geprüft. Die Bridge ist gegen die konkrete
Geyser-Spigot.jar kompiliert. Der Offline-Test prüft Build, Hashes und alle
Modell-IDs. Kein laufender Paper-/PS5-Client steht zum Integrationstest bereit.
Position/Skalierung, tatsächliche Bedrock-Renderdarstellung und
Blumentopf-Interaktionen bleiben daher ein gezielter Live-Test.

Falls Geyser beim Start Probleme meldet: Bridge-JAR entfernen und beim
nächsten Start alte Bedrock-Dateien nutzen. Das vorherige Java-Pack ist
AIcraft-ResourcePack-0.9.12-Nexus2.zip (SHA1
8d72380da24f215c4bb23c073a96c46615c79171); bei vollständigem Rückbau
auch die Nexus-Pack-SHA1 und server.properties passend zurücksetzen.
Für den vollständigen Rückbau ohne GitHub-Änderung die Java-Adresse vorübergehend
auf die archivierte Datei setzen:

    resource-pack=https\://raw.githubusercontent.com/deathdamion1701-art/AIcraft-ResourcePack/main/AIcraft-ResourcePack-0.9.12-Nexus2.zip

Die alte Bedrock-Fassung ist unter bedrock/bases/AIcraft-Bedrock-0.9.13.mcpack archiviert.
Wenn zuvor 0.9.12 aktiv war, das lokal angelegte Backup wiederverwenden.
Die eigentliche Gate-Datenbank sowie Welt- und Inventardaten bleiben erhalten.
