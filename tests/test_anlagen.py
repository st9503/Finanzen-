"""Vermietete Immobilie: anlegen, importieren, zuordnen, auswerten. Alle Daten sind erfunden."""
import json, unittest
from hilfe import Server, oeffne_import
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
                    oeffne_import(t)
                    t.set_input_files("#i-zf", [dkb(KONTO_A, *zeilen)])
                    t.wait_for_selector("[data-ziel]")

                def uebernehmen():
                    t.click("#ib button:has-text('übernehmen')")
                    t.wait_for_selector("#add[aria-haspopup]")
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
                t.click("[data-hand]")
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

    def test_mietvertrag_und_abrechnungsjahr(self):
        s = Server(18209)
        try:
            b_ = lambda i, d, h, a, c, z="": {"id": i, "d": d, "h": h, "a": a, "c": c, "z": z}
            j30 = [b_(f"m{m}", f"2030-{m:02}-02", MIETER, 650, "miete") for m in range(1, 13)] + [b_(f"w{m}", f"2030-{m:02}-03", "Verwaltung", -200, "hausgeld", "Wohngeld 77-2029") for m in range(1, 13)]
            j31 = [b_(f"n{m}", f"2031-{m:02}-02", MIETER, 650, "miete") for m in (1, 2, 4)] + [
                b_("a1", "2031-03-10", MIETER, 240, "nk", "NK Nachzahlung"), b_("a2", "2031-03-11", "Verwaltung", -90, "hausgeld", "Nachzahlung 2030"),
                b_("a3", "2031-04-12", "Verwaltung", 30, "hausgeld", "Guthaben 2029"), b_("a4", "2031-04-20", "Stadt", -10, "steuer")]
            s.ruf("api/merge", "anna", {"aenderungen": [{"pfad": "eigene/2031", "daten": {"jahr": 2031, "m": {}}},
                {"pfad": "anlage/liste", "daten": {"a": {"awhg": {"name": "Musterwohnung", "art": "immo", "pos": 1}}}},
                {"pfad": "anlage/awhg-2030", "daten": {"b": j30}}, {"pfad": "anlage/awhg-2031", "daten": {"b": j31}}]})
            with sync_playwright() as p:
                b = p.chromium.launch()
                t = b.new_page(viewport={"width": 390, "height": 844}, extra_http_headers={"X-Remote-User-Id": "anna", "X-Remote-User-Name": "anna"})
                fehler = []
                t.on("pageerror", lambda e: fehler.append(str(e)))
                t.clock.set_fixed_time("2031-05-10T12:00:00")
                karte = lambda titel: t.locator(f"section:has(h2:text('{titel}'))").inner_text()
                zurueck = lambda: t.click("#years button:first-child")
                t.goto(s.url)
                t.click("[data-es=a]")
                # Vertrag mit Erhöhung ab März 2031
                t.click("[data-avt]")
                t.click("#f .pri")
                self.assertIn("Kaltmiete", t.inner_text("#er"))
                self.assertEqual(t.input_value("#i-vd"), "2030-01-01")
                t.fill("#i-vk", "500")
                t.fill("#i-vn", "150")
                t.click("#f .pri")
                t.wait_for_selector("#dlg", state="hidden")
                self.assertIn("Bei der Miete fehlen 650,00", t.inner_text("#head"))  # März 2031
                self.assertIn("Die Abrechnung mit dem Mieter für 2031 fehlt noch", karte("Nebenkosten 2031"))
                self.assertIn("170,00 € pro Monat (2030)", karte("Nebenkosten 2031"))
                zurueck()
                k = karte("Nebenkosten 2030")
                for x in ("2.040,00", "170,00 € pro Monat", "20,00 € mehr", "1.800,00", "240,00", "2.490,00", "450,00"):
                    self.assertIn(x, k)
                self.assertNotIn("fehlen", t.inner_text("#head"))
                # Beide Sichten: 7.800 - 2.400 und mit Abrechnungen 8.040 - 2.490
                self.assertIn("5.400,00", karte("Ganzes Jahr"))
                # Alle Jahre: 7.800 + 2.190 Einnahmen, 2.400 + 70 Kosten, 16 Monate
                g = karte("Insgesamt")
                for x in ("Januar 2030 bis April 2031", "7.520,00", "9.990,00", "2.470,00", "470,00 € pro Monat", "2.460,00", "10,00"):
                    self.assertIn(x, g)
                t.click(".ages [data-ak=hausgeld]")
                self.assertIn("Hausgeld insgesamt", t.inner_text("#f"))
                self.assertIn("2030", t.inner_text("#f"))
                self.assertIn("2031", t.inner_text("#f"))
                t.click("#dx")
                t.click("[data-asicht=j]")
                self.assertIn("5.550,00", karte("Ganzes Jahr"))
                self.assertEqual(karte("Insgesamt"), g)
                t.reload()
                zurueck()
                self.assertIn("5.550,00", karte("Ganzes Jahr"))
                self.assertIn("vorläufig", karte("Jahresvergleich"))
                # Jahr einer Abrechnung ändern
                t.locator("section:has(h2:text('Ganzes Jahr')) [data-ak=nk]").click()
                t.select_option("[data-aj=a1]", "2031")
                t.wait_for_selector("#f:has-text('Keine Buchungen mehr')")
                t.click("#dx")
                self.assertIn("Die Abrechnung mit dem Mieter für 2030 fehlt noch", karte("Nebenkosten 2030"))
                self.assertEqual(next(x for x in s.ruf("api/daten")["docs"]["anlage/awhg-2031"]["b"] if x["id"] == "a1")["j"], 2031)
                # Mietvertrag: neuer Betrag, löschen, Umbenennen behält ihn
                t.click("[data-aed]")
                t.fill("#i-name", "Altbau")
                t.click("#f .pri")
                t.wait_for_selector("#dlg", state="hidden")
                self.assertEqual(s.ruf("api/daten")["docs"]["anlage/liste"]["a"]["awhg"]["v"], {"2030-01-01": {"k": 500, "n": 150}})
                t.click("[data-aed]")
                t.click("#f [data-avt]")
                t.click("[data-avw]")
                t.wait_for_selector("#dlg", state="hidden")
                self.assertIn("Mietvertrag eintragen", t.inner_text("#out"))
                self.assertEqual(t.evaluate("document.documentElement.scrollWidth"), 390)
                self.assertEqual(fehler, [])
                b.close()
        finally:
            s.stopp()


if __name__ == "__main__":
    unittest.main()
