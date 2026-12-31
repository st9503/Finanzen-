# Finanzen für Home Assistant

Haushaltsbuch als App (früher Add-on) für Home Assistant OS: Was bleibt mir im Monat übrig, was kostet uns der Haushalt,
und wird es mehr als im Vorjahr? Alle Daten bleiben lokal auf deinem Home Assistant.

| Eigene | Gemeinsame | Jahresverlauf |
|:---:|:---:|:---:|
| <img src="bilder/eigene.png" width="250" alt="Eigene Ausgaben mit Überschuss und Balken je Monat"> | <img src="bilder/gemeinsame.png" width="250" alt="Gemeinsame Kosten im Monat mit Fixkosten und variablen Kosten"> | <img src="bilder/jahresverlauf.png" width="250" alt="Jahresverlauf im Vergleich zum Vorjahr"> |
| **Fixkosten** | **Einmalig** | **Kontoauszug** |
| <img src="bilder/fixkosten.png" width="250" alt="Liste der Fixkosten"> | <img src="bilder/einmalig.png" width="250" alt="Urlaube und größere Ausgaben"> | <img src="bilder/import.png" width="250" alt="Kontoauszug prüfen und Kategorien zuordnen"> |
| **Immobilie** | | |
| <img src="bilder/anlagen.png" width="250" alt="Überschuss einer vermieteten Wohnung"> | | |

*Alle Bilder zeigen erfundene Daten.*

## Was die App kann

- **Eigene Ausgaben**, nur für dich sichtbar: von Gehalt zu Gehalt, mit Kategorien und Aufteilung der Kreditkarte
  von Bank Norwegian
- **Gemeinsame Kosten:** variable Ausgaben mit Kategorievorschlag, Fixkosten mit taggenauem Verlauf, Abrechnungen
- **Ein Import für alles:** Die App erkennt DKB, C24 und Revolut (CSV) sowie die Kreditkarte von Bank Norwegian (Excel) und fragt,
  wohin die Buchungen gehören
- **Vermietete Immobilie:** Miete, Kosten, Überschuss und Rücklage aus den Umsätzen des Mietkontos
- **Einmaliges:** Urlaube und größere Ausgaben, getrennt von den monatlichen Kosten
- **Vergleiche:** Monate, Jahresverlauf gegen das Vorjahr, einzelne Kategorien über die Zeit
- **Sicherung** als Datei, auf Wunsch mit Passwort verschlüsselt
- Folgt dem Theme von Home Assistant, für Handy und Computer

Weitere Banken können dazukommen, wenn eine Beispieldatei vorliegt. Alles lässt sich auch von Hand eintragen.

**[Zum ausführlichen Handbuch](finanzen/DOCS.md)**, auch in Home Assistant im Reiter „Dokumentation“.

## Installieren

1. In Home Assistant **Einstellungen → Apps → App Store** öffnen, oben rechts auf die drei Punkte und **Repositories**.
2. `https://github.com/st9503/Finanzen-` einfügen und hinzufügen.
3. **Finanzen** installieren, unter „Konfiguration“ Vornamen und Anmeldenamen eintragen, starten.

## Datenschutz

Bankdateien werden im Browser gelesen und nicht hochgeladen. Gespeichert werden nur die Angaben, die die App braucht.
Zugriff haben nur freigeschaltete Personen, und deine eigenen Ausgaben sieht in der App nur du. Ein Admin von Home Assistant
kommt technisch an alle gespeicherten Daten.

Privates Projekt ohne Gewähr. Die Auswertungen sind keine Finanzberatung.

## Entwickeln

Der Quellcode der Seite liegt in `src/`. `finanzen/web/index.html` wird daraus gebaut und nicht von Hand geändert.

```
python3 bauen.py
python3 -m unittest discover tests
```

**Neue Bank:** ein Leser in `src/app/07a-banken.js`. Beide Bereiche nutzen ihn dann automatisch.

Die Tests brauchen `cryptography`. Der Browsertest braucht `playwright` und wird sonst übersprungen. Eine neue Version erscheint in Home Assistant,
sobald `version` in `finanzen/config.yaml` steigt. Dazu gehören ein Eintrag in
`finanzen/CHANGELOG.md` und bei neuen Funktionen der passende Absatz im Handbuch `finanzen/DOCS.md`.

Die Bilder dieser Seite entstehen mit `python3 tests/bilder.py` aus erfundenen Daten.

**Keine echten Bankdateien oder Exporte einchecken.** Tests, Bilder und Beispiele verwenden nur erfundene Daten.
