# AIcraft Bedrock Elytren 1.0.0 – Testfreigabe

Nur zwei neue Dateien für die bereits installierte Java-/Bedrock-Basis 0.9.14
und Geyser-Spigot **2.12.2-b1351 (58c6313)**:

| Neue Datei | Ordner |
|---|---|
| bedrock-elytra-pack.mcpack | plugins/Geyser-Spigot/packs/ |
| AIcraft-ElytraBridge-1.0.0-Geyser-2.12.2-b1351.jar | plugins/Geyser-Spigot/extensions/ |

Das bestehende bedrock-pack.mcpack bleibt im packs-Ordner. Die vorhandene
AIcraft-PortalBridge-1.0.1 und MCXboxBroadcast bleiben unverändert in extensions.
**Keine** zusätzlichen custom_mappings-Dateien, kein neues Java-Paket,
keine Änderung von server.properties, config.yml oder den alten SHA1-Werten.
Die neue Bridge registriert die Elytra-Item-IDs über die Geyser-API selbst.
Nur bei exakt geprüftem Geyser-Build und den beiden passenden Pack-Dateien
sowie verpflichtendem Bedrock-Ressourcenpaket wird die Erweiterung aktiv.

Nach dem Kopieren der beiden Dateien einmal vollständig neu starten.
Im Startlog sollten die beiden AIcraft-Elytra-Meldungen erscheinen:
- AIcraft: 12 Elytra-Zuordnungen (6 Modelle + 6 genaue CMD-IDs) registriert.
- AIcraft: Elytra-Farbparameter bereit.

Bei bereits 66 Custom-Items und ohne weitere Mapping-Änderung werden
78 Custom-Items erwartet. Bei konkurrierenden vorhandenen Elytra-Zuordnungen
werden diese nicht überschrieben; die Bridge protokolliert das.

Die sechs Farben und Icons werden direkt aus dem freigegebenen Java-Paket
übernommen: Himmels (5001), Mithril (5002), Drachen (5003), Schatten (5004),
Netherit-Seraph (5011), Geburtstag (250001). Normale Elytren sind unverändert.
Die Erweiterung ändert keine Items oder Flugmechanik auf dem Java-Server.
Geyser behält im getragenen Brustslot des eigenen Bedrock-Spielers die
native Elytra für die clientseitige Gleitmechanik. Dort kann das Inventaricon
weiter normal aussehen, die Rückenoptik soll per synchronisiertem
Player-Property die passende Farbe zeigen. Im normalen Inventar und in der
Hand sind die benutzerdefinierten Icons vorgesehen. Die Flügel verwenden
die vorhandene Bedrock-Geometrie und Animationen (keine neue dicke Geometrie).

**Live-Test:** auf PS5 neu verbinden, Pack akzeptieren. Normale Elytra,
jede Spezialelytra aus- und anziehen, Rücken in dritter Person anschauen,
fliegen/Feuerwerksrakete verwenden, wechseln und erneut anziehen. Andere
Spieler mit Elytren betrachten, Welt wechseln; auch Stargates und Holzkrug
kurz kontrollieren. Die Darstellung auf einem Live-Bedrock-Client konnte
hier nicht ausgeführt werden. Die JAR ist gegen die konkrete Geyser-JAR
kompiliert; alle zwölf Item-Definitionen, exakte CMD-Zuordnung, Textur-
referenzen, Pack-Hashes und Vanilla-Fallback sind offline geprüft.

**Rückbau:** nur die beiden neuen Dateien entfernen und neu starten. Die
vorherige Basis und die PortalBridge bleiben in beiden Fällen unverändert.

SHA1 des neuen Zusatzpakets (nur zur Dateikontrolle):
67f7ed34c04ceb1344472e99ea70373c29134da5
Nicht in server.properties eintragen.
