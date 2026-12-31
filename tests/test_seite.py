"""Import im Browser mit erfundenen Buchungen: C24-Export und Kreditkarte."""
import io, json, unittest, zipfile
from hilfe import Server

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

KOPF = "Transaktionstyp,Buchungsdatum,Karteneinsatz,Betrag,Zahlungsempfänger,IBAN,BIC,Verwendungszweck,Beschreibung,Kontonummer,Kontoname,Kategorie,Unterkategorie,Bargeldabhebung"


def zeile(typ, tag, betrag, name, iban="", zweck="", kat="Weitere Ausgaben", unter=""):
    return f'{typ},{tag},,"{betrag} €",{name},{iban},,{zweck},,1,Konto,{kat},{unter}'


C24 = "\n".join([KOPF,
    zeile("SEPA-Überweisung", "24.03.2031", "3000,00", "Beispiel GmbH", "TESTIBAN00010001", "Lohn/Gehalt", "Einkommen", "Lohn/ Gehalt"),
    zeile("SEPA-Lastschrift", "28.02.2031", "-100,00", "Bank Norwegian", "TESTIBAN00020002"),
    zeile("Kartenzahlung", "10.03.2031", "-50,00", "Rewe", kat="Lebensmittel"),
    zeile("Echtzeit-Überweisung", "05.03.2031", "-400,00", "Beispiel Invest", "TESTIBAN00030003"),
    zeile("Echtzeit-Überweisung", "04.03.2031", "150,00", "Beispiel Invest", "TESTIBAN00030003"),
    zeile("SEPA-Überweisung", "24.02.2031", "3000,00", "Beispiel GmbH", "TESTIBAN00010001", "Lohn/Gehalt", "Einkommen", "Lohn/ Gehalt")])


def xlsx(zeilen):
    def zelle(v):
        return f"<c><v>{v}</v></c>" if isinstance(v, (int, float)) else f'<c t="inlineStr"><is><t>{v}</t></is></c>'
    blatt = "<worksheet><sheetData>" + "".join("<row>" + "".join(map(zelle, z)) + "</row>" for z in zeilen) + "</sheetData></worksheet>"
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as f:
        f.writestr("xl/worksheets/sheet1.xml", blatt)
    return b.getvalue()


KARTE = xlsx([["TransactionDate", "Text", "Type", "Amount", "Merchant Category", "BookDate", "ValueDate"],
    ["2031-02-03", "Testkino", "Kauf", -40, "MOTION PICTURE THEATRES", "2031-02-04", "2031-02-28"],
    ["2031-02-05", "Testmarkt", "Kauf", -60, "GROCERY STORES", "2031-02-06", "2031-02-28"],
    ["2031-02-20", "Testkino", "Kauf", -12.5, "MOTION PICTURE THEATRES", "2031-02-21", "2031-03-31"]])


@unittest.skipIf(sync_playwright is None, "playwright ist nicht installiert")
class SeiteTest(unittest.TestCase):
    def test_import(self):
        s = Server(18202)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch()
                seite = b.new_context(accept_downloads=True, viewport={"width": 390, "height": 844}, extra_http_headers={
                    "X-Remote-User-Id": "anna", "X-Remote-User-Name": "anna"}).new_page()
                fehler = []
                seite.on("pageerror", lambda e: fehler.append(str(e)))
                # Leere App: Die Einstellungen öffnen sich von selbst, aber nicht über einem begonnenen Import
                seite.goto(s.url)
                seite.wait_for_selector("#dlg[open]")
                seite.goto("about:blank")
                seite.goto(s.url + "#c24")
                seite.wait_for_selector("#i-zf", state="attached")
                seite.wait_for_timeout(700)
                self.assertFalse(seite.evaluate("document.getElementById('dlg').open"))
                seite.set_input_files("#i-zf", [{"name": "c24.csv", "mimeType": "text/csv", "buffer": C24.encode()},
                    {"name": "karte.xlsx", "mimeType": "application/octet-stream", "buffer": KARTE}])
                seite.click("[data-ziel=e]")
                seite.click("#ib button:has-text('Weiter')")
                seite.click("#ib button:has-text('übernehmen')")
                seite.wait_for_selector("[data-eig=aus]")
                seite.wait_for_timeout(400)  # das Ziel des Kontos wird danach gemerkt
                docs = s.ruf("api/daten")["docs"]
                self.assertEqual(docs["eigene/2031"]["m"]["03"], {"ein": 3000, "aus": 150, "inv": 250})
                karte = next(x for x in docs["privat/2031-03"]["b"] if x.get("t"))
                self.assertEqual({t["h"]: t["c"] for t in karte["t"]}, {"Testkino": "frei", "Testmarkt": "alltag"})
                self.assertEqual([o["a"] for o in docs["privat/karte"]["o"]], [-12.5])
                self.assertNotIn("TESTIBAN", str(docs))
                seite.click("[data-eig=aus]")
                seite.click("#dx")
                self.assertFalse(seite.evaluate("document.getElementById('dlg').open"))
                self.assertEqual(seite.evaluate("document.documentElement.scrollWidth"), 390)
                seite.click("#mn")
                seite.click("[data-export]")
                with seite.expect_download() as d:
                    seite.click("[data-offen]")
                with open(d.value.path(), encoding="utf-8") as f:
                    self.assertEqual(json.load(f)["docs"], docs)
                self.assertRegex(d.value.suggested_filename, r"^finanzen-\d{4}-\d\d-\d\d\.json$")
                seite.fill("#i-pw", "Testpasswort 1")
                seite.fill("#i-pw2", "Testpasswort 2")
                seite.click("#f .pri")
                self.assertIn("nicht gleich", seite.inner_text("#er"))
                seite.fill("#i-pw2", "Testpasswort 1")
                with seite.expect_download() as d:
                    seite.click("#f .pri")
                with open(d.value.path(), encoding="utf-8") as f:
                    text = f.read()
                self.assertNotIn("Rewe", text)
                s.ruf("api/merge", "anna", {"pfad": "eigene/2031", "daten": {"m": {"03": None}}})
                seite.click("#dx")
                seite.click("#mn")
                seite.set_input_files("#i-file", {"name": "sicherung.json", "mimeType": "application/json", "buffer": text.encode()})
                seite.fill("#i-epw", "falsches Passwort")
                seite.press("#i-epw", "Enter")
                seite.wait_for_selector("#er:has-text('falsch')")
                seite.fill("#i-epw", "Testpasswort 1")
                seite.click("#imgo")
                seite.wait_for_selector("#imgo:has-text('Daten ersetzen')")
                seite.click("#imgo")
                seite.wait_for_selector("#dlg", state="hidden")
                self.assertEqual(s.ruf("api/daten")["docs"], docs)
                self.assertEqual(fehler, [])
                b.close()
        finally:
            s.stopp()


if __name__ == "__main__":
    unittest.main()
