import unittest, urllib.error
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


if __name__ == "__main__":
    unittest.main()
