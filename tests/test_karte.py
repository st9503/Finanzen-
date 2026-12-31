"""Einzelne Kartenzahlungen nicht zählen: von der offenen Zahlung bis zur Abbuchung."""
import os, unittest
from hilfe import Server
from test_seite import C24, KOPF, sync_playwright, xlsx, zeile

BILDER = os.environ.get("FIN_BILDER")
SPALTEN = ["TransactionDate", "Text", "Type", "Amount", "Merchant Category", "BookDate", "ValueDate"]
KARTE = xlsx([SPALTEN,
    ["2031-02-03", "Testkino", "Kauf", -40, "MOTION PICTURE THEATRES", "2031-02-04", "2031-02-28"],
    ["2031-02-05", "Testmarkt", "Kauf", -60, "GROCERY STORES", "2031-02-06", "2031-02-28"],
    ["2031-02-20", "Testkino", "Kauf", -12.5, "MOTION PICTURE THEATRES", "2031-02-21", "2031-03-31"],
    ["2031-02-21", "Testhotel", "Kauf", -30, "HOTELS", "2031-02-22", "2031-03-31"]])
APRIL = "\n".join([KOPF,
    zeile("SEPA-Überweisung", "24.04.2031", "3000,00", "Beispiel GmbH", "TESTIBAN00010001", "Lohn/Gehalt", "Einkommen", "Lohn/ Gehalt"),
    zeile("SEPA-Lastschrift", "31.03.2031", "-42,50", "Bank Norwegian", "TESTIBAN00020002"),
    zeile("SEPA-Überweisung", "24.03.2031", "3000,00", "Beispiel GmbH", "TESTIBAN00010001", "Lohn/Gehalt", "Einkommen", "Lohn/ Gehalt")])


@unittest.skipIf(sync_playwright is None, "playwright ist nicht installiert")
class KartenTest(unittest.TestCase):
    def test_nicht_zaehlen(self):
        s = Server(18205)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch()
                t = b.new_page(viewport={"width": 390, "height": 844}, extra_http_headers={"X-Remote-User-Id": "anna", "X-Remote-User-Name": "anna"})
                fehler = []
                t.on("pageerror", lambda e: fehler.append(str(e)))
                docs = lambda: s.ruf("api/daten")["docs"]
                csv = lambda d: {"name": "c24.csv", "mimeType": "text/csv", "buffer": d.encode()}
                karte = {"name": "karte.xlsx", "mimeType": "application/octet-stream", "buffer": KARTE}

                def bild(n):
                    if BILDER:
                        t.wait_for_timeout(400)
                        t.screenshot(path=f"{BILDER}/{n}.png")

                def importiere(*dateien):
                    t.click("[data-pimp]")
                    t.set_input_files("#i-pcsv", list(dateien))
                    t.wait_for_selector("#ib button:not([disabled])")

                def uebernehmen():
                    t.click("#ib button")
                    t.wait_for_selector("[data-pimp]")
                s.ruf("api/merge", "anna", {"pfad": "eigene/2020", "daten": {"jahr": 2020}})
                t.goto(s.url)
                importiere(csv(C24), karte)
                uebernehmen()
                self.assertIn("42,50", t.inner_text("[data-kko]"))
                # Offene Zahlung markieren
                t.click("[data-kko]")
                t.locator("#f .bu", has_text="Testhotel").locator("select").select_option("x")
                t.wait_for_selector("#f:has-text('davon zählen 30,00 € nicht mit')")
                bild("k1")
                t.click("#dx")
                self.assertIn("12,50", t.inner_text("[data-kko]"))
                # Dieselbe Excel noch einmal: die Markierung bleibt
                importiere(csv(C24), karte)
                self.assertIn("30,00 € zählen nicht mit", t.inner_text("#out"))
                uebernehmen()
                self.assertIn("12,50", t.inner_text("[data-kko]"))
                # Die Abbuchung kommt, ohne neue Excel
                importiere(csv(APRIL))
                self.assertIn("30,00 € zählen nicht mit", t.inner_text("#out"))
                bild("k2")
                uebernehmen()
                d = docs()
                self.assertEqual(d["eigene/2031"]["m"]["04"], {"ein": 3000, "aus": 12.5, "inv": 0})
                ab = next(x for x in d["privat/2031-04"]["b"] if x.get("t"))
                self.assertEqual((ab["a"], {x["h"]: x["c"] for x in ab["t"]}), (-42.5, {"Testkino": "frei", "Testhotel": "x"}))
                self.assertFalse(any(r["n"] == "Testhotel" for r in d.get("privat/regeln", {}).get("c", {}).values()))
                self.assertEqual(t.locator("[data-kko]").count(), 0)
                t.click("[data-eig=aus]")
                f = t.inner_text("#f")
                self.assertIn("Kreditkarte, nicht gezählt", f)
                self.assertNotIn("Von Hand", f)
                bild("k3")
                t.click("#dx")
                t.click("[data-pbuch]")
                self.assertIn("12,50", t.inner_text("#f"))
                self.assertIn("Nicht zählen", t.inner_text("#f"))
                t.click("#dx")
                # Im Import doch wieder zählen
                importiere(csv(APRIL))
                t.evaluate("document.querySelectorAll('.pz input').forEach(x=>{if(!x.checked)x.click()})")
                t.evaluate("document.querySelectorAll('details').forEach(x=>x.open=true)")
                t.locator(".pz .bu", has_text="Testhotel").locator("select").select_option("frei")
                uebernehmen()
                self.assertEqual(docs()["eigene/2031"]["m"]["04"]["aus"], 42.5)
                self.assertEqual(fehler, [])
                b.close()
        finally:
            s.stopp()


if __name__ == "__main__":
    unittest.main()
