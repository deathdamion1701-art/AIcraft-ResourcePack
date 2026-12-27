# AIcraft 0.9.15 – Java Equipment (abgeschirmte Testfreigabe)

## 1. Dateien
Nur für Paper 26.3 und den vorhandenen Geyser-Spigot 2.12.2-b1351 (58c6313).
- [PacketEvents 2.15.0 (offizielle Spigot-JAR)](https://github.com/retrooper/packetevents/releases/download/v2.15.0/packetevents-spigot-2.15.0.jar) → `plugins/`. SHA256: `dbb8c7220f8ba5ef693e1d3c2296d42845d6a6d707a39ad5ab8599cceee92295`.
- [AIcraft-EquipmentBridge-1.0.0-TEST.jar](AIcraft-EquipmentBridge-1.0.0-TEST.jar) → `plugins/`.
- [AIcraft-PortalBridge-1.0.2-Geyser-2.12.2-b1351.jar](AIcraft-PortalBridge-1.0.2-Geyser-2.12.2-b1351.jar) → `plugins/Geyser-Spigot/extensions/`. Vorher die alte PortalBridge 1.0.1 aus diesem Ordner entfernen (sichern), nicht beide gleichzeitig installieren.
- Minecraft lädt das Java-Pack über die feste server-pack.zip-URL unten. Die versionierte Test-URL enthält dieselbe Datei. Die ZIP nicht in den Geyser-Packs-Ordner legen.
- Alle anderen vorhandenen Plugins, MCXboxBroadcast, AIcraft-ElytraBridge, Bedrock-Packs, Geyser-Konfiguration, Mappings und bisherigen Java- und Bedrock-Pakete bleiben unverändert.

## 2. Konfiguration vor dem einmaligen Neustart
Sicherung der vorhandenen server.properties und Nexus-config.yml erstellen. In server.properties nur diese Werte anpassen; andere Zeilen belassen:

```properties
resource-pack=https\://raw.githubusercontent.com/deathdamion1701-art/AIcraft-ResourcePack/main/server-pack.zip
resource-pack-id=bc109b89-d67a-3614-a86a-e994aaf34c67
resource-pack-sha1=5c8dc3866db88cc56d1625c54d2f91bdde85e874
require-resource-pack=false
```

In plugins/AIcraft-Nexus/config.yml nur die betreffenden drei Einstellungen bearbeiten:

```yaml
resource-pack-models: true
resource-pack-id: 'bc109b89-d67a-3614-a86a-e994aaf34c67'
resource-pack-sha1: '5c8dc3866db88cc56d1625c54d2f91bdde85e874'
```

Die feste URL verweist jetzt auf 0.9.15 und die SHA1 stimmt mit der Serverkonfiguration überein. Das alte 0.9.14-Paket bleibt separat archiviert. PortalBridge 1.0.2 akzeptiert beide konkreten SHA1-Werte, Bedrock-Packs bleiben identisch. Ein vollständiger Neustart im Wartungsfenster; kein /reload.

## 3. Test (noch nicht für alle)
Im Log muss AIcraft-EquipmentBridge "Sicherer Testmodus" anzeigen. Bei Fehler keine Freigabe.
- Java 26.3 als OP mit angenommenem Ressourcenpaket anmelden.
- `/equipmentbridge` → Java=true, Pack angeboten=true, geladen=true, Fehler=false.
- Im Survival `/equipmentbridge test` ausführen. Die Veränderung ist zunächst nur für den eigenen empfangenden Client aktiv, kein tatsächliches Item wird durch das Plugin ersetzt.
- Sechs Elytren am Körper und an Rüstungsständern ansehen. Hexenhut am Kopf anschauen, Mithril-Farbe ansehen. Falls eine Änderung nicht direkt sichtbar ist, einmal aus- und wieder einrüsten bzw. aus Sichtweite gehen.
- In Survival mit unkritischen normalen Gegenständen sowie den Relikten (unter Beachtung der Besitzerbindung) Inventar öffnen, Anklicken, Umlegen, Rüstungsständer, Aus- und Einloggen testen. Keine Relikte neu craften oder neu erzeugen. Das Plugin ändert niemals Inventar-Click-Pakete vom Client zum Server. Für die optische Eigendarstellung im Survival werden ausschließlich clientseitige Kopien ausgewählter Gegenstände in Ausrüstungs-/Inventarpaketen verändert. Mögliche Client-Synchronisationsfehler müssen praktisch ausgeschlossen werden.
- Im Creative wird das eigene Inventar absichtlich nicht umgeschrieben, um Creative-Item-Rückschreiben zu vermeiden; andere Spieler/Rüstungsständer können korrekt dargestellt werden. Eigendarstellung daher im Survival testen.
- Java mit abgelehntem Pack ebenfalls als OP testen: Status Pack angeboten=true, geladen=false, /equipmentbridge test, Vanilla-Ausrüstung prüfen.
- PS5: Werkzeug, Baubrustplatte, leerer Krug, Blumentopf, Stargate und Nexus, vorhandene Bedrock-Elytren testen. Java-Filter wird für Geyser/Floodgate-Clients nicht aktiviert.
- Erst nach allen erfolgreichen Tests `/equipmentbridge all on` ausführen. Das ist live möglich; kein weiterer Neustart. Die Einstellung wird gespeichert.

## 4. Abbruch/Rollback
Bei Problemen `/equipmentbridge all off` (deaktiviert auch Testfreigaben), neu verbinden; echte Items bleiben unverändert. Wenn ein Fehlerstatus erscheint, nicht erneut aktivieren.
Bei allgemeinen Pack-/Geyser-Problemen alte URL, SHA1 und Nexus-SHA1 wiederherstellen und beim nächsten vollständigen Neustart EquipmentBridge und PacketEvents entfernen (falls keine andere Abhängigkeit). Die aktualisierte PortalBridge akzeptiert auch das alte Pack; alternativ die gesicherte Version wiederherstellen. Rollback-URL: https://raw.githubusercontent.com/deathdamion1701-art/AIcraft-ResourcePack/main/AIcraft-ResourcePack-0.9.14-Nexus-Runentor.zip ; alter SHA1: fb4ac4bc95eb1f5378442bce9de0607c504359d9.

## 5. Prüfstatus
- Java-Bridge gegen 26.3-API und das offizielle, SHA256-geprüfte PacketEvents-Release kompiliert.
- Offline-Tests für sieben Varianten: exakte Erkennung, unveränderte Vanilla-/Fremditems, alter Stack unverändert, EQ- und Item-Model-Umstellung, NBT/Owner-Daten und Schaden, echter 26.3-Wire-Codec, Pack-Gate.
- Geyser-PortalBridge gegen den originalen Server-Geyser-Build kompiliert; Test für beide Java-SHA1-Werte und unverändertes Bedrock-Pack, Registry-Lifecycle-Test bestanden.
- Java-ZIP: unveränderte Asset-Dateien bis auf drei Mithril-Texturen, Hexenhut-CMD-Modelldispatch und Packbeschreibung; Alpha/UV-Mapping unverändert.
- Kein Test mit laufendem Minecraft-Client, Live-Server, PS5 oder tatsächlichen Spieler-Inventaren möglich. Nicht als garantierte Produktionsfreigabe deklarieren. Insbesondere Rüstungsständer-Rendering, Eigendarstellung und Click-Synchronisation müssen praktisch bestätigt werden. Die Testfreigabe bleibt standardmäßig aus.
