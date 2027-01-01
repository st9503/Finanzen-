# Finanzen: Handbuch

Haushaltsbuch für Home Assistant mit zwei getrennten Bereichen: **Eigene** (nur für dich sichtbar) und
**Gemeinsame** (für alle freigeschalteten Personen). Alle Beispiele hier sind erfunden.

## Erste Schritte

1. Unter **Konfiguration** für jede Person einen Vornamen und den Anmeldenamen von Home Assistant eintragen.
   Mehrere Konten derselben Person trennst du mit Komma:

```yaml
personen:
  - name: Anna
    benutzer: "anna, anna.admin"
  - name: Ben
    benutzer: "ben"
```

2. Speichern und die App starten. Nach jeder Änderung an der Konfiguration neu starten.
3. Auf der Seite „Info“ am besten „Watchdog“ und „In Seitenleiste anzeigen“ einschalten.
4. Die App öffnen und den ersten Monat eintragen oder importieren.

Auf dem Handy schließt du Karten mit einem Strich oben, indem du sie nach unten wischst. Hast du schon etwas eingegeben,
fragt die App vorher nach.

Kennst du den Anmeldenamen nicht, öffne einfach die App: Die Meldung nennt ihn.

Den Vornamen später nicht mehr ändern. Unter ihm sind die eigenen Ausgaben gespeichert, mit einem neuen Namen
beginnt die Person leer.

## Umsätze importieren

Tippe unten rechts auf das Plus und dann auf **Umsätze importieren**. Ist ein Bereich noch leer, steht der Knopf dort auch direkt auf der Seite.

1. Datei auswählen. Die App erkennt die Bank und zeigt Konto, Zeitraum und Anzahl der Buchungen.
2. Festlegen, ob die Buchungen zu „Eigene“, „Gemeinsame“ oder einer Immobilie gehören. Beim nächsten Mal ist das Ziel für dieses Konto
   schon ausgewählt, du kannst es aber immer ändern.
3. Prüfen und übernehmen.

| Bank | Datei | Eigene und Anlagen | Gemeinsame |
|---|---|:---:|:---:|
| DKB | Umsatzliste als CSV | ja | ja |
| C24 | Transaktionen als CSV | ja | ja |
| Revolut | Kontoauszug als CSV, nur Euro | ja | ja |
| Bank Norwegian | Kreditkarte als Excel | nur Eigene | nein |

- **Kein Doppeltzählen:** Schon importierte Buchungen erkennt die App. Du kannst dieselbe Datei beliebig oft einlesen.
- Sind Buchungen schon im anderen Bereich importiert, weist die App darauf hin.
- Die DKB nennt die Kontonummer teils nur im Dateinamen. Benennst du die Datei um, fragt die App jedes Mal nach dem Ziel.
- **Revolut:** Aufladungen per Karte und Überweisungen an dich selbst zählen nicht, sonst wäre dasselbe Geld doppelt
  erfasst. Dich selbst erkennt die App am Vornamen aus der Konfiguration, prüfe den Vorschlag. Weil die Datei kein Konto
  nennt, fragt die App jedes Mal nach dem Ziel. Für „Eigene“ sollte zuerst dein Gehaltskonto importiert sein.
- Buchungen in „Gemeinsame“ sehen alle freigeschalteten Personen.

## Eigene Ausgaben

Je Monat gibt es Einnahmen, Ausgaben und Investieren / Sparen. Über das Plus unten rechts kannst du sie von Hand eintragen oder importieren.

### Von Gehalt zu Gehalt

- **Ein Monat reicht von Gehalt zu Gehalt.** Er heißt nach dem Kalendermonat, in dem seine Mitte liegt. Kommt das Gehalt
  Ende Oktober, zählt dieser Zeitraum also zum November.
- Exportiere vom Tag eines Gehalts bis zum nächsten Gehalt oder bis heute. Mehrere Monate in einer Datei sind möglich.
- Erkennt die App das Gehalt nicht, fragt sie einmal nach dem richtigen Eingang und merkt sich den Absender für dieses Konto.
- Mehrere eigene Konten ergänzen sich im selben Monat.
- **Neue Empfänger** legt dir die App einmal zur Prüfung vor. Beim Übernehmen merkt sie sich deine Zuordnung.
  Ändern kannst du sie unter Einstellungen → Empfänger zuordnen.
- Bei „Investieren“ werden Ein- und Auszahlungen miteinander verrechnet.
- Eine Buchung lässt sich in den Monat davor oder danach verschieben, wenn sie dort hingehört.
- Den laufenden Monat kannst du beliebig oft neu einlesen, es entsteht nichts doppelt.

Die Ausgaben werden auf acht Kategorien verteilt: Gemeinschaftskonto, Haus, Kreditkarte, Einkauf & Alltag,
Freizeit & Restaurant, Verträge, Familie & Geschenke, Sonstiges. Tippe im Monat auf „Ausgaben“, um sie zu sehen.

### Kreditkarte aufteilen

Mit dem Excel-Export von Bank Norwegian wird aus der einen Abbuchung auf dem Konto die Liste der einzelnen Zahlungen.

- Wähle die Excel-Dateien zusammen mit der Umsatzliste aus oder reiche sie später nach.
- Aufgeteilt wird nur, wenn die Summe **auf den Cent** zur Abbuchung passt.
- Du brauchst meist zwei Dateien: den Monat der Abbuchung und den davor.
- Noch nicht abgebuchte Zahlungen merkt sich die App und zeigt sie unter **Kreditkarte offen**. Sie zählen erst mit
  der Abbuchung.
- **Nicht zählen:** Einzelne Zahlungen lassen sich ausnehmen, zum Beispiel eine Urlaubsanzahlung, die schon unter
  „Einmalig“ steht. Die Summe der Kreditkarte und die Ausgaben des Monats sinken um diesen Betrag. Die Ausgaben
  entsprechen dann nicht mehr genau dem Geldabfluss vom Konto.

## Gemeinsame Ausgaben

### Variabel

Die Kategorien sind Supermarkt, DM, Amazon, Restaurant, Sonstige und Katze. Am einfachsten füllst du sie über
**Umsätze importieren**, am besten mit einem ganzen Kalendermonat.

- Fixkosten und Zahlungseingänge erkennt die App und blendet sie aus. Du findest sie unter „Ausgeblendet“.
- Unbekannte Händler stehen unter **Bitte prüfen**. Deine Auswahl gilt auch für die nächsten Importe.
- Rückerstattungen werden von ihrer Kategorie abgezogen.
- „Nicht gemeinsam“ nimmt eine Buchung aus der Summe.
- Weicht eine Fixkosten-Buchung vom hinterlegten Betrag ab, bietet die App an, den Betrag oder eine Abrechnung zu übernehmen.

### Fixkosten

Jeder Posten hat einen Betrag, der monatlich oder jährlich bezahlt wird.

- **Neuer Betrag ab:** Ändert sich ein Preis, gibst du den Tag an. Frühere Monate behalten ihren alten Betrag.
  Wechselt er mitten im Monat, wird nach Tagen aufgeteilt.
- **Nur Korrektur** überschreibt einen Tippfehler ohne neuen Zeitraum.
- **Beenden** lässt einen Posten ab einem Tag wegfallen, die Vorjahre bleiben erhalten. **Ganz löschen** entfernt ihn überall.
- **Abrechnungen:** Nachzahlungen und Erstattungen verteilt die App auf den Zeitraum, für den sie gelten, nicht auf den
  Tag der Zahlung.
- Ist „In gemeinsame Kosten einrechnen“ aus, steht der Posten unter „Sonderfälle“ und zählt nirgends mit.

### Einmalig

- **Urlaube:** ein Gesamtbetrag je Reise für Anreise und Unterkunft. Ausgaben vor Ort gehören zu den variablen Kosten.
- **Größere Ausgaben:** alles, was selten anfällt, zum Beispiel eine Küche, ein Auto oder eine Renovierung. Entweder als
  Gesamtbetrag oder mit Einzelpositionen, auch über mehrere Jahre. „Geld zurück“ wird abgezogen, etwa eine Förderung
  oder ein Verkauf.

Zahlst du so etwas vom Gemeinschaftskonto, wähle beim Kontoauszug „Nicht gemeinsam“, sonst zählt es doppelt.

## Anlagen: vermietete Immobilie

Unter **Eigene → Anlagen** siehst du, was von der Miete übrig bleibt. Den Bereich sieht nur die angemeldete Person.

1. **Immobilie anlegen** und benennen. Mehrere sind möglich.
2. **Umsätze importieren** und die Immobilie als Ziel wählen. Am besten eignet sich ein eigenes Mietkonto.
3. Unbekannte Empfänger einmal zuordnen. Die Auswahl gilt auch für die nächsten Importe.

| Kategorie | Zählt als |
|---|---|
| Miete, Nebenkosten-Abrechnung | Einnahme |
| Hausgeld, Grundsteuer & Abgaben, Reparaturen, Sonstiges | Kosten |
| Rücklage | wird angezeigt, zählt aber nicht als Kosten |
| Nicht zählen | gar nicht, zum Beispiel Privates, Umbuchungen oder Einkommensteuer |

- **Überschuss** = Einnahmen minus Kosten, nach dem **Tag der Zahlung**. Eine Nachzahlung für das Vorjahr zählt also in dem
  Jahr, in dem sie eingeht.
- Erstattungen, etwa von der Hausverwaltung, senken die Kosten ihrer Kategorie.
- Zahlungen von einem anderen Konto trägst du über das Plus und **Von Hand eintragen** nach.
- Tippe auf eine Kategorie, um einzelne Buchungen umzusortieren.
- Zusätzlich zu Datum, Name und Betrag wird hier der Verwendungszweck gespeichert, ohne IBAN.

### Mietvertrag und Nebenkosten

Trag unter **Mietvertrag** Kaltmiete und Vorauszahlung für Nebenkosten ein, jeweils gültig ab einem Tag. Ein erfundenes Beispiel:

| | |
|---|---:|
| Vorauszahlung, 12 × 150 € | 1.800 € |
| Nachzahlung des Mieters für dieses Jahr | 240 € |
| **Tatsächliche Nebenkosten** | **2.040 €**, also 170 € pro Monat |

- **Abrechnungen mit dem Mieter** gehören zu „Nebenkosten-Abrechnung“, egal ob Nachzahlung oder Erstattung.
- **Abrechnungen der Hausverwaltung** gehören zu „Hausgeld“, ebenfalls in beide Richtungen.
- **Gilt für:** Steht eine Jahreszahl im Buchungstext, nimmt die App dieses Jahr, sonst das Vorjahr. Ändern kannst du es,
  indem du auf die Kategorie tippst.
- **Nach Zahlung** zeigt, was in dem Jahr auf dem Konto ein- und ausging. **Nach Abrechnung** rechnet Abrechnungen dem Jahr zu,
  für das sie gelten. Bis beide Abrechnungen da sind, ist ein Jahr dort vorläufig.
- **Bleibt an dir hängen** = Hausgeld samt Abrechnung und Abgaben minus tatsächliche Nebenkosten des Mieters.
- **Insgesamt** unter dem Jahresvergleich zählt alle Jahre zusammen, sobald zwei Jahre Buchungen haben: Überschuss, Einnahmen,
  Kosten, Rücklage und die Kosten je Kategorie. Der Schnitt pro Monat rechnet nur Monate mit Buchungen. Die Summe ist nach Zahlung
  und nach Abrechnung gleich, weil Abrechnungen Beträge nur zwischen den Jahren verschieben.
- Fehlt gegenüber dem Vertrag Miete, steht das oben im Banner der Immobilie.

Die Übersicht ist keine Steuerberechnung. Abschreibung und Kreditzinsen kommen darin nicht vor.

## Diagramme

- **Monate:** ein Balken je Monat, aufgeteilt nach Kategorien. Antippen zeigt die Einzelheiten darunter.
- **Jahresverlauf:** die Monate ab Januar aufaddiert, daneben das Vorjahr. Tippst du auf einen Monat, wird bis genau
  dorthin verglichen. Fehlen in einem der Jahre Monate, gibt es keinen Vergleich.
- **Schnitt pro Kategorie:** Antippen zeigt die Kategorie über die letzten 12 abgeschlossenen Monate.

## So wird gerechnet

| Anzeige | Rechnung |
|---|---|
| Überschuss im Schnitt (Eigene) | Einnahmen minus Ausgaben, Schnitt der letzten 12 abgeschlossenen Monate |
| Gespart (Eigene) | Schnitt von Investieren / Sparen im selben Zeitraum, schon im Überschuss enthalten |
| Bleibt übrig (Monat) | Einnahmen minus Ausgaben minus Investieren / Sparen |
| Kosten im Monat (Gemeinsame) | heutige Fixkosten plus Schnitt der variablen Kosten der letzten 12 abgeschlossenen Monate |
| Jährliche Fixkosten | ein Zwölftel je Monat |
| Urlaub im Banner | Urlaube des laufenden Jahres geteilt durch 12, einstellbar: aus, separat oder eingerechnet |
| Gesamtkosten des Jahres | Fixkosten der erfassten Monate samt Abrechnungen, variable Kosten und Urlaube |
| Überschuss einer Immobilie | Einnahmen minus Kosten des gewählten Jahres, ohne Rücklage |
| Größere Ausgaben | nie im Banner, in den Gesamtkosten des Jahres nur auf Wunsch |

- **Der laufende Monat** zählt nicht in den Schnitt, weil er noch unvollständig ist.
- Sind weniger als 12 Monate erfasst, nimmt die App die vorhandenen und schreibt es dazu.
- **Unvollständige Jahre** zählen nicht in den Schnitt pro Jahr.
- „Eigene“, „Gemeinsame“ und Anlagen werden nirgends zusammengerechnet.
- „p. P.“ heißt pro Person: die Hälfte des gemeinsamen Betrags.

## Sicherung

- **Export** unter Einstellungen → Exportieren. Er enthält die gemeinsamen Daten und nur deine eigenen Ausgaben.
- **Mit Passwort** ist die Datei verschlüsselt (scrypt und AES-256-GCM). Bewahre das Passwort gut auf: Ohne es kann
  niemand die Datei öffnen.
- **Import** ersetzt die vorhandenen Daten. Stammt die Datei von einer anderen Person, werden nur die gemeinsamen Daten übernommen.
- **Backups von Home Assistant** enthalten alle Daten, wenn die App mitgesichert wird. Während des Backups wird sie
  kurz angehalten.

Vor dem Entfernen der App unbedingt exportieren, denn dabei werden ihre Daten gelöscht.

### Verschlüsselte Datei ohne die App öffnen

Mit Python und dem Paket `cryptography`:

```python
import base64, getpass, hashlib, json, sys, unicodedata
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
d = json.load(open(sys.argv[1], encoding="utf-8"))
salz, nonce, daten = (base64.b64decode(d[k]) for k in ("salz", "nonce", "daten"))
pw = unicodedata.normalize("NFC", getpass.getpass("Passwort: ")).encode()
key = hashlib.scrypt(pw, salt=salz, n=2**16, r=8, p=2, maxmem=2**27, dklen=32)
print(AESGCM(key).decrypt(nonce, daten, b"finanzen-2").decode())
```

### Notfall

Die Daten liegen in `/data/finanzen.db`. Die letzten 2.000 Änderungen stehen mit dem vorherigen Stand in der Tabelle `verlauf`.

## Datenschutz

- Bankdateien werden im Browser gelesen und nicht hochgeladen. Gespeichert werden Datum, Name, Betrag und Zuordnung,
  bei gemerkten Empfängern und Konten auch der Verwendungszweck, die letzten vier Stellen der IBAN und eine daraus
  berechnete Kennung.
- Im Betrieb schickt die App nichts ins Internet. Nur für Installation und Updates lädt Home Assistant Dateien herunter.
- In der App sieht niemand die eigenen Ausgaben einer anderen Person. Wer Home Assistant als Admin verwaltet, kommt technisch
  aber an alle gespeicherten Daten.

## Häufige Fragen

**„Der Benutzer ist nicht freigeschaltet“:** Den genannten Anmeldenamen in der Konfiguration eintragen und die App neu starten.

**Die Kreditkarte wird nicht aufgeteilt:** Meist fehlt ein Monat. Lies auch die Excel-Datei des Monats vor der Abbuchung ein.

**Ein Monat fehlt im Schnitt:** Der laufende Kalendermonat zählt erst, wenn er vorbei ist.

**„In der Datei ist kein Gehaltseingang“:** Die Umsatzliste muss am Tag eines Gehalts beginnen oder an einen schon
importierten Zeitraum anschließen.

**„Diese Datei kennt die App nicht“:** Unterstützt werden die Banken aus der Tabelle oben. Speichere die Datei nicht vorher
in Excel um.

**Falscher Bereich gewählt:** Vor dem Übernehmen oben auf „… ändern“ tippen, direkt danach auf „Rückgängig“.

**Eine Buchung ist falsch zugeordnet:** Dieselbe Datei noch einmal einlesen, dort ändern und übernehmen.

**Der Export kommt auf dem Handy nicht an:** Im Ordner „Downloads“ nachsehen. In der Android-App kann die Datei einen
anderen Namen haben, sie endet auf `.json`.
