"""Vermietete Immobilie: anlegen, importieren, zuordnen, auswerten. Alle Daten sind erfunden."""
import json, unittest
from hilfe import Server
from test_import import KONTO_A, dkb
from test_seite import sync_playwright

MIETER, ICH = "Mieter Beispiel", "Anna Beispiel"
MAERZ = [("01.03.31", MIETER, "Miete und NK Musterweg", "800,00"), ("02.03.31", "Verwaltung Beispiel", "Wohngeld 12-345", "-250,00"),
         ("05.03.31", "Stadt Beispiel", "Grundbesitzabgaben", "-60,00", "DE99ZZZ"), ("06.03.31", "Muster Invest", "Sparen", "-300,00"),
         ("07.03.31", ICH, "Umbuchung", "-20,00"), ("08.03.31", "Finanzamt Beispiel", "ESt Vorauszahlung", "-90,00"), ("31.03.31", "Bank", "Abschluss", "0")]
APRIL = [("01.04.31", MIETER, "Miete und NK Musterweg", "800,00"), ("02.04.31", "Verwaltung Beispiel", "Wohngeld 12-345", "-250,00"),
         ("10.04.31", MIETER, "NK Abrechnung 2030", "120,00"), ("11.04.31", "Verwaltung Beispiel", "HGA 2030 DE99 0000 0000 0000 0000 99", "50,00"), ("12.04.31", "Kiosk", "VISA Debitkartenumsatz", "-5,00")]


@unittest.skipIf(sync_playwright is None, "playwright ist nicht installiert")
class AnlagenTest(unittest.TestCase):
    def test_immobilie(self):
        s = Server(18208)
        try:
            s.ruf("api/merge", "anna", {"pfad": "eigene/2031", "daten": {"jahr": 2031, "m": {"03": {"ein": 100, "aus": 40, "inv": 0}}}})
            with sync_playwright() as p:
                b = p.chromium.launch()
                t = b.new_page(viewport={"width": 390, "height": 844}, extra_http_headers={"X-Remote-User-Id": "anna", "X-Remote-User-Name": "anna"})
                fehler = []
                t.on("pageerror", lambda e: fehler.append(str(e)))
                t.clock.set_fixed_time("2031-05-10T12:00:00")
                docs = lambda wer="anna": s.ruf("api/daten", wer)["docs"]
                bu = lambda: next((v["b"] for k, v in docs().items() if k.startswith("anlage/a") and v.get("b")), [])
                zeile = lambda x: t.locator(".bu", has_text=x).locator("select")

                def waehle(zeilen):
                    t.click("[data-zimp]")
                    t.set_input_files("#i-zf", [dkb(KONTO_A, *zeilen)])
                    t.wait_for_selector("[data-ziel]")

                def uebernehmen():
                    t.click("#ib button:has-text('übernehmen')")
                    t.wait_for_selector("[data-zimp]")
                    t.wait_for_timeout(300)
                t.goto(s.url)
                # Direkt aus dem Import heraus anlegen
                waehle(MAERZ)
                t.click("[data-animmo]")
                t.click("#f .pri")
                self.assertIn("Namen", t.inner_text("#er"))
                t.fill("#i-name", "Musterwohnung <b>")
                t.click("#f .pri")
                t.wait_for_selector("[data-ziel^='a:'][aria-pressed=true]")
                t.click("#ib button")
                t.wait_for_selector("[data-zaend]")
                self.assertIn("490,00", t.inner_text("#head"))
                self.assertIn("1 Kontoabschlüsse", t.inner_text("#out"))
                self.assertEqual({x: zeile(x).input_value() for x in (MIETER, "Verwaltung", "Stadt", "Muster Invest", ICH, "Finanzamt")},
                                 {MIETER: "miete", "Verwaltung": "hausgeld", "Stadt": "steuer", "Muster Invest": "rueck", ICH: "x", "Finanzamt": "x"})
                uebernehmen()
                self.assertIn("490,00", t.inner_text("#head"))
                self.assertIn("300,00", t.inner_text("#head"))
                # Zweiter Import mit Überschneidung: Ziel gemerkt, nichts doppelt
                waehle(MAERZ + APRIL)
                t.wait_for_selector("[data-ziel^='a:'][aria-pressed=true]")
                t.click("#ib button")
                t.wait_for_selector("[data-zaend]")
                self.assertIn("5 neue Buchungen, 6 bereits importiert", t.inner_text("#head"))
                self.assertIn("Bitte prüfen (1)", t.inner_text("#out"))
                uebernehmen()
                self.assertEqual(len(bu()), 11)
                self.assertNotIn("9900000", json.dumps(docs()).replace(" ", ""))
                self.assertIn("1.210,00", t.inner_text("#head"))  # 1.720 Einnahmen minus 510 Kosten
                # Eine Buchung umsortieren, von Hand eintragen, löschen und zurückholen
                t.locator("[data-ak=x]").last.click()
                t.locator("#f .bu", has_text="Kiosk").locator("select").select_option("sonst")
                t.wait_for_selector("#f .bu:has-text('Kiosk')", state="detached")
                t.click("#dx")
                self.assertIn("1.205,00", t.inner_text("#head"))
                t.click("#add")
                t.fill("#i-name", "Handwerker")
                t.fill("#i-ahb", "105")
                t.click("#f .pri")
                t.wait_for_selector("#dlg", state="hidden")
                self.assertIn("1.100,00", t.inner_text("#head"))
                self.assertIn("Mai", t.inner_text("#out"))
                t.locator("[data-ak=rep]").first.click()
                t.click("[data-ahw]")
                t.wait_for_selector("#dlg", state="hidden")
                self.assertIn("1.205,00", t.inner_text("#head"))
                # Jahresverlauf, dann zurück zum Überblick: eigene Zahlen unverändert
                t.click("[data-cha=j]")
                self.assertIn("Überschuss März bis April 2031", t.inner_text(".vk"))
                t.click("[data-es=m]")
                self.assertEqual(docs()["eigene/2031"]["m"]["03"], {"ein": 100, "aus": 40, "inv": 0})
                self.assertNotIn("Musterwohnung", t.inner_text("#out"))
                # Privat, und der Export enthält alles
                self.assertEqual([k for k in docs("ben") if k.startswith("anlage/")], [])
                export = s.ruf("api/export")
                self.assertEqual(s.ruf("api/import", "anna", export)["docs"], export["docs"])
                # Hinweis, wenn dieselbe Datei in einen anderen Bereich soll
                waehle(APRIL)
                t.click("[data-ziel=g]")
                self.assertIn("schon in „Musterwohnung <b>“ importiert", t.inner_text("#out"))
                t.click("#bk")
                # Löschen mit Rückgängig
                t.click("[data-es=a]")
                t.click("[data-aed]")
                t.click("[data-adel]")
                t.click("[data-adelja]")
                t.wait_for_selector("#head:has-text('Noch leer')")
                self.assertEqual(bu(), [])
                t.click("#toast button")
                t.wait_for_selector("#head:has-text('1.205,00')")
                self.assertEqual(len(bu()), 11)
                self.assertEqual(t.evaluate("document.documentElement.scrollWidth"), 390)
                self.assertEqual(fehler, [])
                b.close()
        finally:
            s.stopp()


if __name__ == "__main__":
    unittest.main()
