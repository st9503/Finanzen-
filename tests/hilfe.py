"""Startet den Server mit einem leeren Datenordner."""
import json, os, subprocess, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
PERSONEN = [{"name": "Anna", "benutzer": "anna, anna.admin"}, {"name": "Ben", "benutzer": "ben"}]


class Server:
    def __init__(self, port):
        self.url = f"http://127.0.0.1:{port}/"
        self.ordner = tempfile.TemporaryDirectory()
        Path(self.ordner.name, "options.json").write_text(json.dumps({"personen": PERSONEN}))
        self.p = subprocess.Popen([sys.executable, str(WURZEL / "finanzen" / "server.py")], stdout=subprocess.DEVNULL,
                                  env={**os.environ, "FIN_DATA": self.ordner.name, "FIN_PORT": str(port), "FIN_ALLOW": "127.0.0.1"})
        for _ in range(50):
            try:
                urllib.request.urlopen(self.url)
            except urllib.error.HTTPError:
                return
            except OSError:
                time.sleep(0.1)
            else:
                return
        raise RuntimeError("Server startet nicht")

    def ruf(self, pfad, benutzer="anna", daten=None):
        kopf = {"X-Remote-User-Id": benutzer, "X-Remote-User-Name": benutzer, "Content-Type": "application/json"}
        r = urllib.request.Request(self.url + pfad, headers=kopf, data=None if daten is None else json.dumps(daten).encode())
        with urllib.request.urlopen(r) as a:
            return json.load(a)

    def stopp(self):
        self.p.terminate()
        self.p.wait(5)
        self.ordner.cleanup()


def oeffne_import(seite):
    """Import über das Menü am Knopf unten rechts. Das Menü gibt es erst, wenn die Daten geladen sind."""
    seite.click("#add[aria-haspopup]")
    seite.click("#am [data-zimp]")


def importiere(seite, ziel, dateien):
    """Zentraler Import bis zur Prüfung: Dateien wählen, Ziel festlegen, weiter."""
    oeffne_import(seite)
    seite.set_input_files("#i-zf", dateien)
    seite.wait_for_selector(f"[data-ziel={ziel}]")
    seite.click(f"[data-ziel={ziel}]")
    seite.click("#ib button:has-text('Weiter')")
    seite.wait_for_selector("[data-zaend]")
