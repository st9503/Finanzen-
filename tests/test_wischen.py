"""Karten nach unten wischen, mit echten Berührungen über das Chrome-Protokoll. Alle Daten sind erfunden."""
import unittest
from hilfe import Server
from test_seite import sync_playwright


@unittest.skipIf(sync_playwright is None, "playwright ist nicht installiert")
class WischenTest(unittest.TestCase):
    def test_wischen(self):
        s = Server(18223)
        try:
            s.ruf("api/merge", "anna", {"pfad": "eigene/2031", "daten": {"jahr": 2031, "m": {"05": {"ein": 100, "aus": 50, "inv": 0}}}})
            with sync_playwright() as p:
                b = p.chromium.launch()
                k = b.new_context(viewport={"width": 390, "height": 560}, has_touch=True, is_mobile=True, extra_http_headers={"X-Remote-User-Id": "anna", "X-Remote-User-Name": "anna"})
                t = k.new_page()
                fehler = []
                t.on("pageerror", lambda e: fehler.append(str(e)))
                t.goto(s.url)
                c = k.new_cdp_session(t)

                def wisch(x, y, weg, pause=25, schritte=12):
                    punkt = lambda yy: [{"x": x, "y": yy}]
                    c.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": punkt(y)})
                    for i in range(1, schritte + 1):
                        c.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": punkt(y + weg * i / schritte)})
                        t.wait_for_timeout(pause)
                    if pause > 20:
                        t.wait_for_timeout(150)
                    c.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
                    t.wait_for_timeout(450)
                offen = lambda: t.evaluate("document.querySelector('#dlg').open")
                lage = lambda: t.locator("#dlg").bounding_box()

                def auf():
                    t.click("#add[aria-haspopup]")
                    t.click("[data-hand]")
                    t.wait_for_timeout(450)
                auf()
                o = lage()["y"]
                wisch(150, o + 20, 50)  # zu kurz und langsam: federt zurück
                self.assertTrue(offen())
                self.assertAlmostEqual(lage()["y"], o, delta=1)
                wisch(150, o + 20, 320)
                self.assertFalse(offen())
                auf()
                self.assertAlmostEqual(lage()["y"], o, delta=1)
                wisch(150, o + 20, 110, pause=1, schritte=5)  # kurz, aber schnell
                self.assertFalse(offen())
                # Feld löst nichts aus, Eingabe wird geschützt
                auf()
                f = t.locator("#i-ein").bounding_box()
                wisch(f["x"] + 90, f["y"] + 20, 200)
                self.assertTrue(offen())
                t.fill("#i-ein", "123")
                t.evaluate("document.querySelector('#dlg').scrollTop=0")
                wisch(150, lage()["y"] + 20, 320)
                self.assertTrue(offen())
                t.click("[data-vz]")
                self.assertEqual(t.input_value("#i-ein"), "123")
                wisch(150, lage()["y"] + 20, 320)
                t.click("[data-vj]")
                t.wait_for_selector("#dlg", state="hidden")
                # Lange Karte: gescrollt schließt ein Wischer nicht, sondern scrollt hoch
                t.click("#mn")
                t.wait_for_timeout(450)
                self.assertGreater(t.evaluate("(()=>{const d=document.querySelector('#dlg');d.scrollTop=9999;return d.scrollTop})()"), 100)
                vor = t.evaluate("document.querySelector('#dlg').scrollTop")
                wisch(20, 300, 200)
                self.assertTrue(offen())
                self.assertLess(t.evaluate("document.querySelector('#dlg').scrollTop"), vor)
                t.evaluate("document.querySelector('#dlg').scrollTop=0")
                wisch(150, lage()["y"] + 20, 320)
                self.assertFalse(offen())
                self.assertEqual(fehler, [])
                b.close()
        finally:
            s.stopp()


if __name__ == "__main__":
    unittest.main()
