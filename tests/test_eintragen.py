"""Ein einziger Knopf zum Eintragen, er richtet sich nach dem gewählten Monat. Alle Daten sind erfunden."""
import unittest
from hilfe import Server
from test_seite import sync_playwright


@unittest.skipIf(sync_playwright is None, "playwright ist nicht installiert")
class EintragenTest(unittest.TestCase):
    def test_knopf(self):
        s = Server(18219)
        try:
            s.ruf("api/merge", "anna", {"pfad": "eigene/2031", "daten": {"jahr": 2031, "m": {"03": {"ein": 100, "aus": 40, "inv": 0}, "05": {"ein": 100, "aus": 50, "inv": 0}}}})
            s.ruf("api/merge", "anna", {"pfad": "gemeinsam/2031", "daten": {"jahr": 2031, "m": {"03": {"supermarkt": 100}, "05": {"supermarkt": 90}}}})
            with sync_playwright() as p:
                b = p.chromium.launch()
                t = b.new_page(viewport={"width": 390, "height": 844}, extra_http_headers={"X-Remote-User-Id": "anna", "X-Remote-User-Name": "anna"})
                fehler = []
                t.on("pageerror", lambda e: fehler.append(str(e)))
                t.clock.set_fixed_time("2031-05-10T12:00:00")
                t.goto(s.url)
                for reiter in ("#te", "#tg"):
                    t.click(reiter)
                    for monat, offen in ((4, True), (3, False), (5, False)):
                        t.click(f"[data-m='{monat}']")
                        self.assertEqual(t.locator("#out .pill[data-ed]").count(), 0 if offen else 1)
                        self.assertEqual(t.locator("#out button:has-text('Eintragen')").count(), 0)
                        t.click("#add")
                        # Leerer Monat: genau dieser. Sonst wie bisher der laufende
                        self.assertEqual(t.input_value('#i-y') + '-' + t.input_value('#i-m'), f"2031-{4 if offen else 5}")
                        t.click("#f [data-x]")
                    t.click("[data-m='3']")
                    t.click("#out .pill[data-ed]")
                    self.assertEqual(t.input_value('#i-m'), '3')
                    t.click("#f [data-x]")
                self.assertEqual(fehler, [])
                b.close()
        finally:
            s.stopp()


if __name__ == "__main__":
    unittest.main()
