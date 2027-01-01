"""Zentraler Import: Bank und Konto erkennen, Ziel wählen, nichts doppelt zählen. Alle Daten sind erfunden."""
import json, os, unittest
from hilfe import Server, importiere, oeffne_import
from test_seite import C24, KARTE, sync_playwright

BILDER = os.environ.get("FIN_BILDER")
DKB_KOPF = '"Girokonto";"%s"\n""\n"Buchungsdatum";"Wertstellung";"Status";"Zahlungspflichtige*r";"Zahlungsempfänger*in";"Verwendungszweck";"Umsatztyp";"IBAN";"Betrag (€)";"Gläubiger-ID";"Mandatsreferenz";"Kundenreferenz"\n'
KONTO_A, KONTO_B = "DE" + "0" * 16 + "1111", "DE" + "0" * 16 + "2222"


def dkb(konto, *zeilen):
    text = DKB_KOPF % konto
    for tag, name, zweck, betrag, *rest in zeilen:
        von, an = (name, "Anna Beispiel") if not betrag.startswith("-") else ("Anna Beispiel", name)
        text += f'"{tag}";"{tag}";"{rest[1] if len(rest) > 1 else "Gebucht"}";"{von}";"{an}";"{zweck}";"x";"TESTIBAN{name[:4]}";"{betrag}";"{rest[0] if rest else ""}";"";"R{tag}{betrag}"\n'
    return {"name": "umsatz.csv", "mimeType": "text/csv", "buffer": text.encode()}


HAUSHALT = dkb(KONTO_A, ("03.03.31", "Edeka", "VISA Debitkartenumsatz", "-40,00"), ("03.03.31", "Edeka", "VISA Debitkartenumsatz", "-40,00"),
               ("05.03.31", "dm-drogerie markt", "VISA Debitkartenumsatz", "-10,50"), ("06.03.31", "Anna Beispiel", "Haushalt", "300,00"),
               ("07.03.31", "Offen", "VISA Debitkartenumsatz", "-9,00", "", "Vorgemerkt"))
PRIVAT = dkb(KONTO_B, ("24.02.31", "Musterfirma", "Abrechnung 02", "2000,00"), ("01.03.31", "Rewe", "VISA Debitkartenumsatz", "-25,00"),
             ("02.03.31", "Mobilfunk Beispiel", "Tarif", "-15,00", "DE99ZZZ"), ("10.03.31", "Musterfirma", "Bonus", "50,00"),
             ("24.03.31", "Musterfirma", "Abrechnung 03", "2000,00"))
APRIL = dkb(KONTO_B, ("24.03.31", "Musterfirma", "Abrechnung 03", "2000,00"), ("02.04.31", "Rewe", "VISA Debitkartenumsatz", "-30,00"),
            ("24.04.31", "Musterfirma", "Abrechnung 04", "2000,00"))
C24_DATEI = {"name": "c24.csv", "mimeType": "text/csv", "buffer": C24.encode()}


@unittest.skipIf(sync_playwright is None, "playwright ist nicht installiert")
class ImportTest(unittest.TestCase):
    def setUp(self):
        self.s = Server(18207)
        self.p = sync_playwright().start()
        self.b = self.p.chromium.launch()
        self.t = self.b.new_page(viewport={"width": 390, "height": 844}, extra_http_headers={"X-Remote-User-Id": "anna", "X-Remote-User-Name": "anna"})
        self.fehler = []
        self.t.on("pageerror", lambda e: self.fehler.append(str(e)))
        self.s.ruf("api/merge", "anna", {"pfad": "eigene/2020", "daten": {"jahr": 2020}})
        self.t.goto(self.s.url)
        self.t.wait_for_selector("#add[aria-haspopup]")

    def tearDown(self):
        self.b.close()
        self.p.stop()
        self.s.stopp()
        self.assertEqual(self.fehler, [])

    def docs(self, benutzer="anna"):
        return self.s.ruf("api/daten", benutzer)["docs"]

    def bild(self, name):
        if BILDER:
            self.t.wait_for_timeout(400)
            self.t.screenshot(path=f"{BILDER}/{name}.png", full_page=True)

    def uebernehmen(self):
        self.t.click("#ib button:has-text('übernehmen')")
        self.t.wait_for_selector("#add[aria-haspopup]")
        self.t.wait_for_timeout(300)

    def waehle(self, *dateien):
        oeffne_import(self.t)
        self.t.set_input_files("#i-zf", list(dateien))

    def test_gemeinsame_und_gemerktes_ziel(self):
        t = self.t
        self.waehle(HAUSHALT)
        t.wait_for_selector("[data-ziel]")
        self.assertIn("Konto endet auf 1111", t.inner_text("#out"))
        self.assertEqual(t.locator("[data-ziel][aria-pressed=true]").count(), 0)
        self.assertTrue(t.locator("#ib button").is_disabled())
        t.click("[data-ziel=g]")
        self.bild("i1")
        t.click("#ib button")
        t.wait_for_selector("[data-zaend]")
        self.uebernehmen()
        d = self.docs()
        self.assertEqual((d["gemeinsam/2031"]["m"]["03"]["supermarkt"], d["gemeinsam/2031"]["m"]["03"]["dm"]), (80, 10.5))
        self.assertEqual(len(d["buchungen/2031-03"]["b"]), 3)
        self.assertNotIn(KONTO_A, json.dumps(d))
        self.assertNotIn("privat/regeln", self.docs("ben"))
        # Noch einmal: Ziel ist vorgeschlagen, keine neue Buchung
        self.waehle(HAUSHALT)
        t.wait_for_selector("[data-ziel=g][aria-pressed=true]")
        t.click("#ib button")
        t.wait_for_selector("#head:has-text('Keine neuen Buchungen, 3 bereits importiert')")
        self.uebernehmen()
        self.assertEqual({k: v for k, v in self.docs().items() if k != "privat/regeln"}, {k: v for k, v in d.items() if k != "privat/regeln"})
        # Anderer Bereich: Hinweis auf das bisherige Ziel und doppelte Buchungen
        self.waehle(HAUSHALT)
        t.click("[data-ziel=e]")
        self.assertIn("Bisher gehörte dieses Konto zu „Gemeinsame“", t.inner_text("#out"))
        self.assertIn("3 Buchungen daraus sind schon in „Gemeinsame“ importiert", t.inner_text("#out"))

    def test_dkb_in_eigene(self):
        t = self.t
        self.waehle(PRIVAT)
        t.click("[data-ziel=e]")
        self.assertIn("Welcher Eingang ist dein Gehalt?", t.inner_text("#out"))
        self.assertTrue(t.locator("#ib button").is_disabled())
        t.locator("[data-zl]", has_text="Musterfirma").click()
        self.bild("i2")
        t.click("#ib button")
        t.wait_for_selector("[data-zaend]")
        self.uebernehmen()
        d = self.docs()
        self.assertEqual(d["privat/2031-03"]["von"], "2031-02-24")
        self.assertEqual(d["eigene/2031"]["m"]["03"]["ein"], 2050)
        self.assertEqual(d["eigene/2031"]["m"]["03"]["aus"], 40)
        self.assertEqual({b["h"]: b.get("c") for b in d["privat/2031-03"]["b"] if b["k"] == "aus"}, {"Rewe": "alltag", "Mobilfunk Beispiel": "vertrag"})
        # Das Gehalt ist gemerkt
        importiere(t, "e", [APRIL])
        self.uebernehmen()
        self.assertEqual(self.docs()["eigene/2031"]["m"]["04"], {"ein": 2000, "aus": 30, "inv": 0})
        # Zweites Konto ergänzt denselben Monat, ohne etwas zu verlieren
        vorher = {b["id"] for b in self.docs()["privat/2031-03"]["b"]}
        importiere(t, "e", [C24_DATEI])
        self.assertIn("aus einem früheren Import dazu", t.inner_text("#out"))
        self.bild("i3")
        self.uebernehmen()
        d = self.docs()
        self.assertTrue(vorher < {b["id"] for b in d["privat/2031-03"]["b"]})
        self.assertEqual(d["eigene/2031"]["m"]["03"]["ein"], 5050)
        self.assertEqual(d["eigene/2031"]["m"]["03"]["aus"], 190)

    def test_c24_in_gemeinsame(self):
        t = self.t
        importiere(t, "g", [C24_DATEI])
        self.assertIn("März 2031", t.inner_text("#head"))
        self.uebernehmen()
        d = self.docs()
        self.assertEqual(d["gemeinsam/2031"]["m"]["03"]["supermarkt"], 50)
        self.assertNotIn("2031", json.dumps([k for k in d if k.startswith(("eigene/", "privat/2"))]))

    def test_ziel_aendern_und_fehler(self):
        t = self.t
        self.waehle({"name": "x.csv", "mimeType": "text/csv", "buffer": b"a,b\n1,2"})
        t.wait_for_selector("[role=alert]:has-text('Diese Datei kennt die App nicht')")
        t.set_input_files("#i-zf", [HAUSHALT, C24_DATEI])
        t.wait_for_selector("[role=alert]:has-text('nur eine Umsatzliste')")
        # Kreditkarte nur in Eigene
        t.set_input_files("#i-zf", [C24_DATEI, {"name": "k.xlsx", "mimeType": "application/octet-stream", "buffer": KARTE}])
        t.wait_for_selector("[data-ziel=e][aria-pressed=true]")
        self.assertTrue(t.locator("[data-ziel=g]").is_disabled())
        t.click("#ib button")
        t.wait_for_selector("[data-zaend]")
        self.assertRegex(t.inner_text("[data-zaend]"), "C24 .*in Eigene")
        # Zurück zur Auswahl, andere Datei, anderes Ziel
        t.click("[data-zaend]")
        t.set_input_files("#i-zf", [HAUSHALT])
        t.click("[data-ziel=g]")
        t.click("#ib button")
        t.wait_for_selector("[data-zaend]:has-text('in Gemeinsame')")
        self.assertEqual(self.docs().keys(), {"eigene/2020"})
        # Abbrechen mit dem Pfeil lässt nichts zurück
        t.click("#bk")
        t.wait_for_selector("#add[aria-haspopup]")
        self.assertEqual(self.docs().keys(), {"eigene/2020"})
        self.assertEqual(t.evaluate("document.documentElement.scrollWidth"), 390)


    def test_revolut(self):
        t = self.t
        de = "Art,Produkt,Datum des Beginns,Datum des Abschlusses,Beschreibung,Betrag,Gebühr,Währung,Status,Kontostand\n"
        en = "Type,Product,Started Date,Completed Date,Description,Amount,Fee,Currency,State,Balance\n"
        zeilen = [("Einzahlung", "Topup", "2031-03-01 9:00:00", "Einzahlung von *1234", "Top-Up by *1234", "100", "0", "EUR", "ABGESCHLOSSEN", "COMPLETED"),
                  ("Kartenbezahlung", "Card Payment", "2031-03-02 10:00:00", "Rewe", "Rewe", "-12.5", "0", "EUR", "ABGESCHLOSSEN", "COMPLETED"),
                  ("Kartenbezahlung", "Card Payment", "2031-03-02 11:00:00", "Pizzeria Beispiel", "Pizzeria Beispiel", "-20", "0.5", "EUR", "ABGESCHLOSSEN", "COMPLETED"),
                  ("Transfer", "Transfer", "2031-03-03 10:00:00", "To Anna Beispiel", "To Anna Beispiel", "-30", "0", "EUR", "ABGESCHLOSSEN", "COMPLETED"),
                  ("Kartenbezahlung", "Card Payment", "2031-03-04 10:00:00", "Kiosk", "Kiosk", "-3", "0", "GBP", "ABGESCHLOSSEN", "COMPLETED"),
                  ("Kartenbezahlung", "Card Payment", "2031-03-05 10:00:00", "Offen", "Offen", "-4", "0", "EUR", "AUSSTEHEND", "PENDING"),
                  ("Kartenbezahlung", "Card Payment", "2031-03-05 11:00:00", "Storniert", "Storniert", "-5", "0", "EUR", "ZURÜCKGESETZT", "REVERTED")]
        bau = lambda e: {"name": "a.csv", "mimeType": "text/csv", "buffer": ((en if e else de) + "".join(
            f"{z[1 if e else 0]},{'Current' if e else 'Giro'},{z[2]},{z[2]},{z[4 if e else 3]},{z[5]},{z[6]},{z[7]},{z[9 if e else 8]},0\n" for z in zeilen)).encode()}
        # Gemeinsame: nur die beiden Einkäufe zählen, die Überweisung an sich selbst wird zur Prüfung vorgelegt
        importiere(t, "g", [bau(False)])
        self.assertIn("Anna Beispiel", t.inner_text("#out"))
        self.uebernehmen()
        d = self.docs()
        self.assertEqual({k: v for k, v in d["gemeinsam/2031"]["m"]["03"].items() if v}, {"supermarkt": 12.5, "restaurant": 20.5})
        # Englischer Export derselben Buchungen: nichts Neues
        importiere(t, "g", [bau(True)])
        self.assertIn("Keine neuen Buchungen", t.inner_text("#head"))
        t.click("#bk")
        # Eigene: ergänzt den Monat des Gehaltskontos
        importiere(t, "e", [C24_DATEI])
        self.uebernehmen()
        vorher = self.docs()["eigene/2031"]["m"]["03"]
        importiere(t, "e", [bau(False)])
        self.assertIn("Aufladung per Karte", t.inner_text("#out"))
        self.uebernehmen()
        nachher = self.docs()["eigene/2031"]["m"]["03"]
        self.assertEqual((nachher["ein"], nachher["inv"], round(nachher["aus"] - vorher["aus"], 2)), (vorher["ein"], vorher["inv"], 33))
        self.assertEqual({b["h"]: b["k"] for b in self.docs()["privat/2031-03"]["b"] if b["h"] in ("Anna Beispiel", "Aufladung per Karte")}, {"Anna Beispiel": "x", "Aufladung per Karte": "x"})


if __name__ == "__main__":
    unittest.main()
