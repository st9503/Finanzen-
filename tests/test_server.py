import unittest, urllib.error, urllib.request
from hilfe import Server


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = Server(18201)

    @classmethod
    def tearDownClass(cls):
        cls.s.stopp()

    def docs(self, benutzer="anna"):
        return self.s.ruf("api/daten", benutzer)["docs"]

    def test_unbekannte_person(self):
        with self.assertRaises(urllib.error.HTTPError) as f:
            self.s.ruf("api/daten", "fremd")
        self.assertEqual(f.exception.code, 403)
        f.exception.close()

    def test_eigenes_bleibt_privat(self):
        self.s.ruf("api/merge", "anna", {"pfad": "eigene/2030", "daten": {"jahr": 2030, "m": {"01": {"ein": 10}}}})
        self.s.ruf("api/merge", "anna", {"pfad": "privat/2030-01", "daten": {"von": "2030-01-01", "b": []}})
        self.s.ruf("api/merge", "anna", {"pfad": "gemeinsam/2030", "daten": {"jahr": 2030, "m": {"01": {"dm": 5}}}})
        self.assertIn("eigene/2030", self.docs("anna.admin"))
        self.assertEqual([k for k in self.docs("ben") if k.startswith(("eigene/", "privat/"))], [])
        self.assertEqual(self.docs("ben")["gemeinsam/2030"]["m"]["01"]["dm"], 5)

    def test_null_loescht(self):
        self.s.ruf("api/merge", "ben", {"pfad": "eigene/2031", "daten": {"m": {"01": {"ein": 1, "aus": 2}}}})
        self.s.ruf("api/merge", "ben", {"pfad": "eigene/2031", "daten": {"m": {"01": {"ein": None}}}})
        self.assertEqual(self.docs("ben")["eigene/2031"]["m"]["01"], {"aus": 2})

    def test_fremder_pfad(self):
        with self.assertRaises(urllib.error.HTTPError) as f:
            self.s.ruf("api/merge", "anna", {"pfad": "sonst/was", "daten": {}})
        self.assertEqual(f.exception.code // 100, 4)
        f.exception.close()

    def abgelehnt(self, pfad, benutzer, daten):
        with self.assertRaises(urllib.error.HTTPError) as f:
            self.s.ruf(pfad, benutzer, daten)
        f.exception.close()
        return f.exception.code

    def test_import_einer_anderen_person(self):
        self.s.ruf("api/merge", "anna", {"pfad": "gemeinsam/2032", "daten": {"jahr": 2032}})
        self.s.ruf("api/merge", "anna", {"pfad": "eigene/2032", "daten": {"jahr": 2032}})
        datei = {"format": "finanzen-1", "person": "Ben", "docs": {"eigene/2033": {"jahr": 2033}}}
        self.assertEqual(self.abgelehnt("api/import", "anna", datei), 400)
        self.assertIn("gemeinsam/2032", self.docs())
        datei["docs"]["gemeinsam/2034"] = {"jahr": 2034}
        docs = self.s.ruf("api/import", "anna", datei)["docs"]
        self.assertTrue({"eigene/2032", "gemeinsam/2034"} <= set(docs))
        self.assertFalse({"eigene/2033", "gemeinsam/2032"} & set(docs))

    def test_ungueltige_werte(self):
        for wert in (float("inf"), "\ud800"):
            self.assertEqual(self.abgelehnt("api/merge", "anna", {"pfad": "eigene/2035", "daten": {"x": wert}}), 400)
        self.assertEqual(self.abgelehnt("api/merge", "anna", {"pfad": "eigene/\u0662\u0660\u0662\u0666", "daten": {}}), 400)
        self.assertNotIn("eigene/2035", self.docs())

    def test_verschluesselter_export(self):
        self.s.ruf("api/merge", "ben", {"pfad": "eigene/2036", "daten": {"notiz": "Geheimnis"}})
        a, b = (self.s.ruf("api/export", "ben", {"passwort": "Käse und Brot"}) for _ in range(2))
        self.assertNotIn("Geheimnis", str(a))
        self.assertTrue(all(a[k] != b[k] for k in ("salz", "nonce", "daten")))
        offen = self.s.ruf("api/oeffnen", "ben", {"datei": a, "passwort": "Ka\u0308se und Brot"})
        self.assertEqual(offen["docs"], self.docs("ben"))
        falsch = {**a, "daten": ("A" if a["daten"][0] != "A" else "B") + a["daten"][1:]}
        for datei, pw in ((a, "Käse und Brod"), (falsch, "Käse und Brot"), ({**a, "salz": "AA=="}, "Käse und Brot"), (None, "Käse und Brot"), (a, "")):
            self.assertEqual(self.abgelehnt("api/oeffnen", "ben", {"datei": datei, "passwort": pw}), 400)
        self.assertEqual(self.abgelehnt("api/export", "ben", {"passwort": "kurz"}), 400)

    def test_browser_regeln(self):
        with urllib.request.urlopen(self.s.url) as a:
            regeln = a.headers["Content-Security-Policy"]
        skripte = regeln.split("script-src")[1].split(";")[0]
        self.assertIn("'sha256-", skripte)
        self.assertNotIn("unsafe", skripte)


if __name__ == "__main__":
    unittest.main()
