# AIcraft ResourcePack 0.9.13 – Bedrock Holzkrug-Fix

Separates aktualisiertes Testpaket für Geyser-Spigot (PlayStation, Xbox, Windows Bedrock, Android).
Das vorhandene Java-Paket `server-pack.zip` bleibt unverändert. Dieses Paket ist
kein Ersatz für Java und wird nicht in server.properties als Java-Pack gesetzt.

## Installation auf Nitrado
1. Vor dem Update Geyser-Version in der Serverkonsole prüfen: `geyser version`.
2. Vorhandene Geyser-Dateien sichern. `bedrock-pack.mcpack` in
   `plugins/Geyser-Spigot/packs/` ablegen (nicht entpacken).
3. **Genau eine** Zuordnungsdatei in `plugins/Geyser-Spigot/custom_mappings/` ablegen:
   - ab Geyser **2.9.3** (Build 1062): `aicraft-mappings.json` (Format 2).
   - ältere Geyser-Versionen mit Custom-Item-Unterstützung: `aicraft-mappings-v1.json` (Format 1, nur CMD).
     Besser auf eine zur Server- und Bedrock-Version passende aktuelle Version aktualisieren.
   Nicht beide Item-Mappings gleichzeitig installieren. Existierende Zuordnungen anderer Plugins erhalten;
   vor dem produktiven Einsatz prüfen, ob sie dieselben Gegenstände / CMD-Bereiche beanspruchen.
4. Zusätzlich `aicraft-blocks.json` in den gleichen Ordner `custom_mappings/` legen.
   Diese Datei enthält nur einen Block und ist keine zweite Item-Mapping-Datei.
   Bereits vorhandene Item-Mappings bleiben unverändert.
5. In der Geyser-config.yml die vorhandene Einstellung `enable-custom-content: true`
   kontrollieren (bei älteren Builds kann sie anders heißen).
   `force-resource-packs: true` kontrollieren, falls das Pack verpflichtend sein soll.
6. Beim nächsten geplanten Server-Neustart Geyser laden lassen. Danach den Bedrock-Spieler
   neu verbinden und das Paket akzeptieren. In der Geyser-Konsole auf Fehler prüfen.

## Inhalt und Grenzen
- 24 CitizenTrial-Werkzeugmodelle (4 Typen, 6 Materialstufen), antike Hacke,
  Morningblade, Ascension Pickaxe, Geburtstagsmedaille, Hexenhut, 5 Seraph-Brustplatten,
  Ringstein und Krug als Inventar-Icon. Farben und Texturen stammen aus dem Java-Pack.
- Format 2 enthält zusätzlich explizite item_model-Zuordnungen, soweit die vorhandenen
  Java-Modelle und Träger bekannt sind. Format 1 unterstützt nur Zahlen-CMD.
- Die CMD-Zuordnungen folgen der Java-Range-Dispatch-Semantik; andere Plugins mit
  höheren CMD-Werten auf denselben Basistypen können kollidieren. Bestehende
  Fremd-Mappings nicht blind überschreiben.
- Ausrüstung: Seraph-Attachables und Hexenhut-Geometrie sind enthalten; die Darstellung
  getragen muss auf einem Bedrock-Client überprüft werden. Die Daten sind statisch
  validiert, nicht auf einem echten Geyser-Server bzw. einer Konsole getestet.
- Elytren bleiben auf Bedrock absichtlich Vanilla: eigene Bedrock-Items können das
  Gleiten verhindern. Java-Elytren bleiben unverändert.
- Nexus-Portale und Stargate-Weltringe nutzen Java Display-Entities. Sie benötigen
  gesonderte Geyser-Entity-Unterstützung; das Pack allein zeichnet sie nicht.
- Der Holzkrug verwendet jetzt auch als platzierter leerer Blumentopf das aus Java
  übernommene Modell mit neun Elementen. Nur `minecraft:flower_pot` wird
  in Geyser überschrieben; alle `minecraft:potted_*` Blöcke bleiben unverändert.
  Die Inventar-Grafik bleibt unverändert. In Bedrock bitte Setzen, Bepflanzen,
  Entfernen der Pflanze und erneutes Betreten der Welt testen.
  Geyser sendet für leere Töpfe weiterhin einen FlowerPot-Block-Entity-Tag;
  ob der Bedrock-Client die Geometrie wie gewünscht anzeigt, muss praktisch geprüft werden.
  Falls das Einsetzen einer Pflanze Probleme macht, nur `aicraft-blocks.json`
  entfernen und Geyser beim nächsten Neustart neu laden lassen.
- Neue Relikte, die im aktuellen Java-Pack nicht enthalten sind, werden nicht erfunden.

## Prüfsummen
`server-pack.sha1` gehört weiterhin ausschließlich zum Java-Pack.
`bedrock-pack.sha1` gehört zur neuen Bedrock-Datei. Geyser benötigt für lokal abgelegte
Packs keine manuell eingetragene SHA-1-Prüfsumme; die Datei dient der Kontrolle.

Quellen: https://geysermc.org/wiki/geyser/packs/ und
https://geysermc.org/wiki/geyser/custom-items/ und
https://geysermc.org/wiki/geyser/custom-blocks/ und
https://geysermc.org/wiki/other/rainbow/
