"""Jahresverlauf und Kategorie über die Zeit mit erfundenen Zahlen und festem Datum."""
import unittest
from hilfe import Server

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


@unittest.skipIf(sync_playwright is None, "playwright ist nicht installiert")
class DiagrammTest(unittest.TestCase):
    def test_ansichten(self):
        s = Server(18204)
        try:
            jahr = lambda y, von, bis, f: {"jahr": y, "m": {f"{m:02}": f(m) for m in range(von, bis + 1)}}
            s.ruf("api/merge", "anna", {"aenderungen": [
                {"pfad": "gemeinsam/2028", "daten": jahr(2028, 5, 12, lambda m: {"dm": 10})},
                {"pfad": "gemeinsam/2029", "daten": jahr(2029, 1, 12, lambda m: {"dm": 100})},
                {"pfad": "gemeinsam/2030", "daten": jahr(2030, 1, 8, lambda m: {"dm": 110, "supermarkt": m * 10})},
                {"pfad": "buchungen/2030-07", "daten": {"b": [{"id": "b1", "d": "2030-07-02", "h": "Testmarkt", "a": 70, "k": "supermarkt"}], "basis": {}}},
                {"pfad": "eigene/2030", "daten": jahr(2030, 1, 2, lambda m: {"ein": 100, "aus": 150, "inv": 20})},
                {"pfad": "fix/posten", "daten": {"p": {}}}]})
            with sync_playwright() as p:
                b = p.chromium.launch()
                t = b.new_page(viewport={"width": 390, "height": 844}, extra_http_headers={"X-Remote-User-Id": "anna", "X-Remote-User-Name": "anna"})
                fehler = []
                t.on("pageerror", lambda e: fehler.append(str(e)))
                t.clock.set_fixed_time("2030-08-15T12:00:00")
                t.goto(s.url)
                t.click("[data-cha=j]")
                self.assertIn("−100,00", t.inner_text(".vz"))
                self.assertIn("keine Werte zum Vergleichen", t.inner_text(".vk"))
                t.click("#tg")
                # August läuft noch: 8 * 110 + 360 = 1.240 gegen 800
                self.assertEqual(t.inner_text(".vz"), "1.240,00 €")
                self.assertIn("440,00 € mehr als 2029 im selben Zeitraum. Der August läuft noch.", t.inner_text(".vk"))
                self.assertEqual(t.locator('.ov s span').all_inner_texts(), ['0', '500', '1.000', '1.500 €'])
                t.click("[data-m='2']")
                self.assertIn("50,00 € mehr als 2029", t.inner_text(".vk"))
                self.assertIn("Februar", t.inner_text("#out h2 >> nth=0"))
                # Die Auswahl bleibt nach dem Neuladen erhalten, 2028 ist lückenhaft
                t.reload()
                t.click("#years button:first-child")
                self.assertIn("Kein Vergleich", t.inner_text(".vk"))
                t.click("#years button:first-child")
                self.assertIn("Mai bis Dezember 2028", t.inner_text(".vk"))
                for _ in range(3):
                    t.click("#years button:last-child")
                self.assertIn("Für 2031 ist noch nichts eingetragen", t.inner_text(".vk"))
                t.click("[data-cha=m]")
                self.assertEqual(t.locator(".vk").count(), 0)
                # Kategorie: Aug 2029 bis Jul 2030, der laufende August zählt nicht
                t.click("[data-trend=supermarkt]")
                f = t.inner_text("#f")
                self.assertIn("23,33", f)
                self.assertIn("Juli 2030", f)
                self.assertIn("60,00", f)
                t.click("[data-tm=supermarkt-0]")
                self.assertIn("23,33 € unter dem Schnitt", t.inner_text("#f .sum"))
                self.assertEqual(t.locator("[data-tk]").count(), 0)
                t.click("[data-tm=supermarkt-11]")
                t.click("[data-tk]")
                self.assertIn("Testmarkt", t.inner_text("#f"))
                self.assertEqual(t.evaluate("document.documentElement.scrollWidth"), 390)
                self.assertEqual(fehler, [])
                b.close()
        finally:
            s.stopp()


if __name__ == "__main__":
    unittest.main()
