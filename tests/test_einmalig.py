"""Reiter „Einmalig“: Urlaube und größere Ausgaben mit erfundenen Zahlen."""
import os, time, unittest
from hilfe import Server

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

BILDER = os.environ.get("FIN_BILDER")


@unittest.skipIf(sync_playwright is None, "playwright ist nicht installiert")
class EinmaligTest(unittest.TestCase):
    def test_groessere_ausgaben(self):
        s, y = Server(18203), time.localtime().tm_year
        try:
            s.ruf("api/merge", "anna", {"pfad": "fix/posten", "daten": {"p": {"p1": {"name": "Internet", "betrag": 40, "turnus": "monat", "gemeinsam": True, "konto": True, "pos": 1}}}})
            s.ruf("api/merge", "anna", {"pfad": "gemeinsam/%d" % (y - 1), "daten": {"jahr": y - 1, "m": {"12": {"dm": 100}}}})
            s.ruf("api/merge", "anna", {"pfad": "fix/urlaub", "daten": {"u": {"u1": {"name": "Testreise", "jahr": y, "kosten": 1200, "pos": 1}}}})
            with sync_playwright() as p:
                b = p.chromium.launch()
                t = b.new_page(viewport={"width": 390, "height": 844}, extra_http_headers={"X-Remote-User-Id": "anna", "X-Remote-User-Name": "anna"})
                fehler = []
                t.on("pageerror", lambda e: fehler.append(str(e)))
                bild = lambda n: BILDER and t.screenshot(path=f"{BILDER}/{n}.png")
                daten = lambda: s.ruf("api/daten")["docs"].get("fix/einmalig", {}).get("e", {})
                eintrag = lambda n: next(e for e in daten().values() if e["name"] == n)

                def speichern():
                    t.click("#f .pri")
                    t.wait_for_selector("#dlg", state="hidden")
                t.goto(s.url)
                t.click("#tg")
                t.wait_for_selector("#head .big:has-text('€')")  # erst wenn die Daten geladen sind
                kopf = t.inner_text("#head .big")
                t.click("[data-sub=u]")
                bild("1-leer")
                # Einfacher Betrag, über den Knopf unten und den Umschalter
                t.click("#add")
                t.fill("#i-name", "Küche")
                t.click("[data-xart=x]")
                self.assertEqual(t.input_value("#i-name"), "Küche")
                t.click("#f .pri")
                self.assertIn("Gesamtbetrag", t.inner_text("#er"))
                t.fill("#i-k", "5.000")
                t.fill("#i-z", "500")
                self.assertIn("4.500,00", t.inner_text("#xs"))
                bild("2-einfach")
                speichern()
                self.assertEqual({k: v for k, v in eintrag("Küche").items() if k != "pos"}, {"name": "Küche", "jahr": y, "kosten": 5000, "zurueck": 500})
                self.assertEqual(t.locator("[data-xd] path").first.get_attribute("d")[:6], "M4 10h")  # Topf, nach dem Namen
                # Umstieg auf Positionen, zwei Jahre
                t.click("[data-xd]")
                t.click("[data-xed]")
                t.click("[data-xauf]")
                self.assertEqual([t.input_value("#i-n0"), t.input_value("#i-b0"), t.input_value("#i-b1")], ["Gesamtbetrag", "5.000,00", "500,00"])
                t.click(".xi summary")
                t.wait_for_timeout(BILDER and 400 or 0)
                bild("7-symbole")
                t.click("[data-xi=sofa]")
                self.assertEqual(t.inner_text("#xin"), "Möbel")
                t.fill("#i-n0", "Schränke <b>weiß</b>")
                t.fill("#i-n1", "Verkauf")
                t.click("[data-xplus='']")
                t.fill("#i-n2", "Planung")
                t.click("#f .pri")
                self.assertIn("Planung", t.inner_text("#er"))
                t.fill("#i-b2", "250,50")
                t.select_option("#i-j2", str(y - 1))
                self.assertIn("4.750,50", t.inner_text("#xs"))
                bild("3-positionen")
                speichern()
                e = eintrag("Küche")
                self.assertEqual(e["i"], "sofa")
                self.assertEqual(e["p"], [{"n": "Schränke <b>weiß</b>", "b": 5000, "j": y}, {"n": "Verkauf", "b": -500, "j": y}, {"n": "Planung", "b": 250.5, "j": y - 1}])
                self.assertFalse({"kosten", "jahr", "zurueck"} & set(e))
                self.assertIn("4.500,00", t.inner_text("[data-xd]"))
                bild("4-uebersicht")
                t.click("[data-xd]")
                self.assertIn("4.750,50", t.inner_text("#f"))
                self.assertIn("<b>weiß</b>", t.inner_text("#f"))
                t.wait_for_timeout(BILDER and 500 or 0)
                bild("5-detail")
                t.click("#dx")
                # Rückgängig stellt den einfachen Betrag wieder her
                t.click("#toast button")
                t.wait_for_selector("#toast:has-text('Rückgängig gemacht')")
                self.assertEqual({k: v for k, v in eintrag("Küche").items() if k != "pos"}, {"name": "Küche", "jahr": y, "kosten": 5000, "zurueck": 500})
                # Nur im Vorjahr
                t.click("[data-xd]")
                t.click("[data-xed]")
                t.select_option("#i-xj", str(y - 1))
                speichern()
                self.assertEqual(t.inner_text("#years span"), str(y - 1))
                t.click("[data-sub=v]")
                t.locator(".jahr").scroll_into_view_if_needed()
                bild("6-jahr")
                self.assertIn("4.500,00", t.inner_text(".jahr .sum"))
                self.assertNotIn("4.5", t.inner_text(".jahr .jz"))
                self.assertEqual(t.inner_text("#head .big"), kopf)
                # In die Gesamtkosten einrechnen, das Banner bleibt gleich
                t.click("#mn")
                t.wait_for_timeout(BILDER and 400 or 0)
                bild("8-einstellung")
                t.click("[data-xges='1']")
                t.wait_for_selector("[data-xges='1'][aria-pressed=true]")
                t.click("#dx")
                self.assertIn("4.6", t.inner_text(".jahr .jz"))
                self.assertEqual(t.locator(".jahr .sum").count(), 0)
                self.assertEqual(t.inner_text("#head .big"), kopf)
                t.locator(".jahr").scroll_into_view_if_needed()
                t.wait_for_timeout(BILDER and 400 or 0)
                bild("9-eingerechnet")
                t.click("#mn")
                t.click("[data-xges='']")
                t.wait_for_selector("[data-xges=''][aria-pressed=true]")
                t.click("#dx")
                self.assertEqual(t.locator(".jahr .sum").count(), 1)
                # Löschen und zurückholen
                t.click("[data-sub=u]")
                t.click("[data-xd]")
                t.click("[data-xed]")
                t.click("[data-xdel]")
                t.wait_for_selector("#dlg", state="hidden")
                self.assertEqual(daten(), {})
                t.click("#toast button")
                t.wait_for_selector("#toast:has-text('Rückgängig gemacht')")
                self.assertEqual(eintrag("Küche")["kosten"], 5000)
                # Sicherung enthält alles, Urlaub unverändert, nichts ragt über den Rand
                export = s.ruf("api/export")
                self.assertEqual(s.ruf("api/import", "anna", export)["docs"], export["docs"])
                self.assertEqual(export["docs"]["fix/urlaub"]["u"]["u1"]["kosten"], 1200)
                self.assertEqual(t.evaluate("document.documentElement.scrollWidth"), 390)
                self.assertEqual(fehler, [])
                b.close()
        finally:
            s.stopp()


if __name__ == "__main__":
    unittest.main()
