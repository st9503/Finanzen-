# Finanzen für Home Assistant

Haushaltsbuch als App (früher Add-on) für Home Assistant OS. Eigene und gemeinsame Ausgaben bleiben getrennt,
alle Daten liegen lokal in Home Assistant.

- **Eigene:** Import des C24-Exports von Gehalt zu Gehalt, Aufteilung der Kreditkarte von Bank Norwegian, Kategorien
- **Gemeinsame:** Import der DKB-Umsatzliste, Fixkosten mit taggenauem Verlauf, Abrechnungen, Urlaube und größere Ausgaben
- Folgt dem Theme von Home Assistant, Zugriff nur für freigeschaltete Personen

Bankdateien werden im Browser gelesen und nicht hochgeladen. Gespeichert werden nur die Angaben, die die App anzeigt.

## Installieren

1. In Home Assistant **Einstellungen → Apps → App Store** öffnen, oben rechts auf die drei Punkte und **Repositories**.
2. `https://github.com/st9503/Finanzen-` einfügen und hinzufügen.
3. **Finanzen** installieren, unter „Konfiguration“ Vornamen und Anmeldenamen eintragen, starten.

## Entwickeln

Der Quellcode der Seite liegt in `src/`. `finanzen/web/index.html` wird daraus gebaut und nicht von Hand geändert.

```
python3 bauen.py
python3 -m unittest discover tests
```

Die Tests brauchen `cryptography`. Der Browsertest braucht `playwright` und wird sonst übersprungen. Eine neue Version erscheint in Home Assistant,
sobald `version` in `finanzen/config.yaml` steigt. Dazu gehört ein Eintrag in `finanzen/CHANGELOG.md`.

**Keine echten Bankdateien oder Exporte einchecken.** Die Tests verwenden nur erfundene Buchungen.
