# Finanzen

**Erster Start:** Trage unter „Konfiguration“ deinen Vornamen und deinen Anmeldenamen von Home Assistant ein,
speichere und starte das Add-on. Kennst du den Anmeldenamen nicht, öffne die App: Die Meldung nennt ihn.

Daten liegen in `/data/finanzen.db` des Add-ons und sind in Home-Assistant-Backups enthalten,
wenn das Add-on mitgesichert wird. Während des Backups wird es kurz angehalten.

**Zugriff:** Nur Personen aus der Konfiguration. Weitere Person hinzufügen, zum Beispiel:

```yaml
personen:
  - name: Anna
    benutzer: "anna, anna.admin"
  - name: Ben
    benutzer: "ben"
```

Nach jeder Änderung das Add-on neu starten.

**Export und Import:** In der App oben rechts unter „Einstellungen“. Der Export enthält die gemeinsamen
Daten und die eigenen Ausgaben der angemeldeten Person.

**Kontoauszug:** Der Import ist auf die CSV-Umsatzliste der DKB ausgelegt. Andere Banken können
abweichende Spaltennamen haben und werden dann abgelehnt.

**C24-Export:** Unter „Eigene“ importieren. Die Buchungen werden je Person gespeichert und sind für
andere Personen nicht sichtbar.

**Kreditkarte:** Der Excel-Export von Bank Norwegian teilt die Abbuchung bei C24 auf die Kategorien auf,
wenn die Summe auf den Cent passt.

**Notfall:** Die letzten 2.000 Änderungen stehen mit dem vorherigen Stand in der Tabelle `verlauf`
der Datenbank.
