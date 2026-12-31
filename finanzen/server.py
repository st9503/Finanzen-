"""Finanzen: kleiner Webserver für Home Assistant (Ingress), Python-Standardbibliothek plus cryptography für verschlüsselte Exporte."""
import base64, hashlib, json, os, re, signal, sqlite3, threading, time, unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

DATA = os.environ.get("FIN_DATA", "/data")
WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
# Nur der Ingress-Proxy des Supervisors darf zugreifen. Er setzt die Benutzer-Header selbst.
ERLAUBT = set(x.strip() for x in os.environ.get("FIN_ALLOW", "172.30.32.2").split(","))
PFAD = re.compile(r"^(?:(?:eigene|gemeinsam|energie)/\d{4}|buchungen/\d{4}-\d{2}|privat/(?:\d{4}-\d{2}|regeln|karte)|anlage/(?:liste|[a-z0-9]{2,20}-\d{4})|fix/(?:posten|kredite|holz|regeln|urlaub|einmalig))$", re.ASCII)
EIGEN = ("eigene/", "privat/", "anlage/")  # gehört nur der angemeldeten Person
MAX = 10_000_000
lock = threading.RLock()


def lade_personen():
    """Anmeldename -> Person"""
    try:
        with open(os.path.join(DATA, "options.json"), encoding="utf-8") as f:
            liste = json.load(f).get("personen") or []
    except FileNotFoundError:
        liste = []
    out = {}
    for p in liste:
        name = str(p.get("name", "")).strip()
        for b in str(p.get("benutzer", "")).split(","):
            if name and b.strip():
                out[b.strip().lower()] = name
    return out


def lade_seite():
    """Die Seite samt Regeln für den Browser: Nur die mitgelieferten Skripte dürfen laufen, erkannt an ihrer Prüfsumme."""
    with open(os.path.join(WEB, "index.html"), "rb") as f:
        html = f.read()
    summen = [base64.b64encode(hashlib.sha256(s).digest()).decode() for s in re.findall(rb"<script>(.*?)</script>", html, re.S)]
    return html, ("default-src 'none'; script-src " + " ".join(f"'sha256-{s}'" for s in summen) + "; style-src 'unsafe-inline'; "
                  "connect-src 'self'; img-src data:; form-action 'none'; base-uri 'none'; frame-ancestors 'self'")


SEITE, REGELN = lade_seite()
PERSONEN = lade_personen()
db = sqlite3.connect(os.path.join(DATA, "finanzen.db"), check_same_thread=False, isolation_level=None)
db.execute("PRAGMA synchronous=FULL")
db.execute("CREATE TABLE IF NOT EXISTS docs(besitzer TEXT, pfad TEXT, daten TEXT, PRIMARY KEY(besitzer,pfad))")
db.execute("CREATE TABLE IF NOT EXISTS verlauf(zeit REAL, person TEXT, besitzer TEXT, pfad TEXT, vorher TEXT)")
db.execute("CREATE TABLE IF NOT EXISTS konten(id TEXT PRIMARY KEY, name TEXT)")
db.execute("CREATE TABLE IF NOT EXISTS stand(id INTEGER PRIMARY KEY CHECK(id=1), rev INTEGER)")
db.execute("INSERT OR IGNORE INTO stand VALUES(1,1)")


KONTEN = dict(db.execute("SELECT id,name FROM konten"))


def besitzer(person, pfad):
    return person.lower() if pfad.startswith(EIGEN) else ""


def rev():
    return db.execute("SELECT rev FROM stand").fetchone()[0]


def alle(person):
    q = db.execute("SELECT pfad,daten FROM docs WHERE besitzer=? OR (besitzer='' AND pfad NOT LIKE 'eigene/%' AND pfad NOT LIKE 'privat/%')", (person.lower(),))
    return {p: json.loads(d) for p, d in q}


def merge(a, b):
    """Objekte werden zusammengeführt, alles andere ersetzt. null löscht den Eintrag."""
    out = dict(a)
    for k, v in b.items():
        if v is None:
            out.pop(k, None)
        elif isinstance(v, dict):
            out[k] = merge(out[k] if isinstance(out.get(k), dict) else {}, v)
        else:
            out[k] = v
    return out


def schreibe(person, pfad, neu):
    b = besitzer(person, pfad)
    alt = db.execute("SELECT daten FROM docs WHERE besitzer=? AND pfad=?", (b, pfad)).fetchone()
    db.execute("INSERT INTO verlauf VALUES(?,?,?,?,?)", (time.time(), person, b, pfad, alt[0] if alt else None))
    db.execute("DELETE FROM verlauf WHERE rowid <= (SELECT MAX(rowid) FROM verlauf) - 2000")
    if neu is None:
        db.execute("DELETE FROM docs WHERE besitzer=? AND pfad=?", (b, pfad))
    else:
        db.execute("INSERT OR REPLACE INTO docs VALUES(?,?,?)", (b, pfad, json.dumps(neu, ensure_ascii=False, allow_nan=False)))


# Verschlüsselte Exporte. Die Seite kann das nicht selbst, weil Browser ihre Verschlüsselung ohne https sperren.
# Alle Parameter gehören fest zum Format, aus der Datei kommen nur Zufallswerte und Inhalt.
GEHEIM = "finanzen-2"
kdf_lock = threading.Lock()  # jede Ableitung braucht 64 MB, deshalb nacheinander


def schluessel(passwort, salz):
    with kdf_lock:
        return hashlib.scrypt(unicodedata.normalize("NFC", passwort).encode(), salt=salz, n=2**16, r=8, p=2, maxmem=2**27, dklen=32)


def verschluesseln(daten, passwort):
    salz, nonce = os.urandom(16), os.urandom(12)
    c = AESGCM(schluessel(passwort, salz)).encrypt(nonce, json.dumps(daten, ensure_ascii=False).encode(), GEHEIM.encode())
    b = lambda x: base64.b64encode(x).decode()
    return {"format": GEHEIM, "verfahren": "scrypt n=65536 r=8 p=2, AES-256-GCM", "salz": b(salz), "nonce": b(nonce), "daten": b(c)}


def entschluesseln(datei, passwort):
    try:
        salz, nonce, c = (base64.b64decode(datei[k], validate=True) for k in ("salz", "nonce", "daten"))
        if datei["format"] != GEHEIM or len(salz) != 16 or len(nonce) != 12:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        raise Fehler(400, "Das ist keine gültige Finanzen-Datei.")
    try:
        return json.loads(AESGCM(schluessel(passwort, salz)).decrypt(nonce, c, GEHEIM.encode()))
    except InvalidTag:
        raise Fehler(400, "Das Passwort ist falsch oder die Datei ist beschädigt.")


class transaktion:
    def __enter__(self):
        lock.acquire()
        try:
            db.execute("BEGIN IMMEDIATE")
        except BaseException:
            lock.release()
            raise

    def __exit__(self, typ, *_):
        try:
            if not typ:
                db.execute("UPDATE stand SET rev=rev+1")
                db.execute("COMMIT")
        finally:
            try:
                if db.in_transaction:
                    db.execute("ROLLBACK")
            finally:
                lock.release()


class Fehler(Exception):
    def __init__(self, code, text):
        self.code, self.text = code, text


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 60
    server_version, sys_version = "Finanzen", ""

    def log_message(self, *a):
        pass

    def antwort(self, code, body, typ="application/json; charset=utf-8", extra=()):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        for k, v in extra:
            self.send_header(k, v)
        if code >= 400:
            self.send_header("Connection", "close")
            self.close_connection = True
        self.end_headers()
        self.wfile.write(body)

    def person(self):
        uid, name = self.headers.get("X-Remote-User-Id"), self.headers.get("X-Remote-User-Name")
        with lock:
            if uid and name:
                if KONTEN.get(uid) != name:  # nur bei Änderung schreiben, sonst löst jeder Abruf einen Schreibvorgang aus
                    db.execute("INSERT OR REPLACE INTO konten VALUES(?,?)", (uid, name))
                    KONTEN[uid] = name
            elif uid:  # Home Assistant kann den Namen kurz nach einem Neustart weglassen
                name = KONTEN.get(uid)
        p = PERSONEN.get((name or "").strip().lower())
        if not p:
            raise Fehler(403, f"Der Benutzer „{name or 'unbekannt'}“ ist in der Konfiguration des Add-ons nicht freigeschaltet.")
        return p

    def koerper(self):
        if self.headers.get_content_type() != "application/json":
            raise Fehler(415, "JSON erwartet")
        try:
            n = int(self.headers.get("Content-Length", ""))
        except ValueError:
            raise Fehler(411, "Länge fehlt")
        if not 0 < n <= MAX:
            raise Fehler(413, "Datei ist zu groß oder leer")
        try:
            def nan(x):
                raise ValueError(x)
            d = json.loads(self.rfile.read(n), parse_constant=nan)
        except (ValueError, RecursionError):
            raise Fehler(400, "Kein gültiges JSON")
        if not isinstance(d, dict):
            raise Fehler(400, "Objekt erwartet")
        return d

    def bearbeite(self, fn):
        try:
            if self.client_address[0] not in ERLAUBT:
                raise Fehler(403, "Zugriff nur über Home Assistant")
            fn()
        except Fehler as e:
            self.antwort(e.code, {"fehler": e.text})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (ValueError, RecursionError):  # Werte, die sich nicht speichern lassen. Die Transaktion ist zurückgerollt
            self.antwort(400, {"fehler": "Ungültige Daten"})
        except Exception as e:
            print("Fehler:", type(e).__name__, e)
            self.antwort(500, {"fehler": "Interner Fehler, Details stehen im Protokoll des Add-ons."})

    def do_GET(self):
        self.bearbeite(self.get)

    def do_POST(self):
        self.bearbeite(self.post)

    def get(self):
        u = urlsplit(self.path)
        if u.path in ("/", "/index.html"):
            return self.antwort(200, SEITE, "text/html; charset=utf-8", [("Content-Security-Policy", REGELN)])
        p = self.person()
        if u.path == "/api/daten":
            q = parse_qs(u.query).get("rev", [""])[0]
            with lock:
                r = rev()
                return self.antwort(200, {"rev": r} if q == str(r) else {"rev": r, "person": p, "docs": alle(p)})
        if u.path == "/api/export":
            return self.antwort(200, self.export(p))
        raise Fehler(404, "Nicht gefunden")

    def export(self, p):
        with lock:
            return {"format": "finanzen-1", "person": p, "erstellt": time.strftime("%Y-%m-%d"), "docs": alle(p)}

    def post(self):
        u, p, d = urlsplit(self.path).path, self.person(), self.koerper()
        if u in ("/api/export", "/api/oeffnen"):
            pw = d.get("passwort")
            if not isinstance(pw, str) or not 0 < len(pw) <= 200 or u == "/api/export" and len(pw) < 10:
                raise Fehler(400, "Das Passwort braucht mindestens 10 Zeichen.")
            return self.antwort(200, verschluesseln(self.export(p), pw) if u == "/api/export" else entschluesseln(d.get("datei"), pw))
        if u == "/api/merge":
            liste = d.get("aenderungen") if "aenderungen" in d else [d]
            if not isinstance(liste, list) or not 0 < len(liste) <= 60 or not all(
                    isinstance(x, dict) and isinstance(x.get("pfad"), str) and PFAD.fullmatch(x["pfad"])
                    and isinstance(x.get("daten"), dict) for x in liste):
                raise Fehler(400, "Ungültige Daten")
            with transaktion():
                for x in liste:
                    pfad = x["pfad"]
                    r = db.execute("SELECT daten FROM docs WHERE besitzer=? AND pfad=?", (besitzer(p, pfad), pfad)).fetchone()
                    schreibe(p, pfad, merge(json.loads(r[0]) if r else {}, x["daten"]))
        elif u == "/api/import":
            docs = d.get("docs")
            if d.get("format") != "finanzen-1" or not isinstance(docs, dict) or not docs or not all(
                    PFAD.fullmatch(k) and isinstance(v, dict) for k, v in docs.items()):
                raise Fehler(400, "Das ist keine gültige Finanzen-Datei.")
            fremd = d.get("person") is not None and str(d["person"]).lower() != p.lower()
            if fremd:  # Export einer anderen Person: eigene Ausgaben nicht anfassen
                docs = {k: v for k, v in docs.items() if not k.startswith(EIGEN)}
                if not docs:
                    raise Fehler(400, "Die Datei stammt von einer anderen Person und enthält keine gemeinsamen Daten. Es wurde nichts geändert.")
            with transaktion():
                for k in set(alle(p)) - set(docs):
                    if not (fremd and k.startswith(EIGEN)):
                        schreibe(p, k, None)
                for k, v in docs.items():
                    schreibe(p, k, merge({}, v))
        else:
            raise Fehler(404, "Nicht gefunden")
        with lock:
            self.antwort(200, {"rev": rev(), "person": p, "docs": alle(p)})


if __name__ == "__main__":
    port = int(os.environ.get("FIN_PORT", "8099"))
    print(f"Finanzen läuft auf Port {port}. Freigeschaltet: {', '.join(sorted(PERSONEN)) or 'niemand, bitte konfigurieren'}")
    s = ThreadingHTTPServer(("", port), H)
    s.daemon_threads = True
    signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=s.shutdown).start())
    s.serve_forever()
    with lock:  # laufenden Schreibvorgang abwarten
        db.close()
