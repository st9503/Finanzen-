"""Erzeugt die Bilder der Startseite aus rein erfundenen Daten: python3 tests/bilder.py"""
import math
from pathlib import Path
from hilfe import Server, importiere
from playwright.sync_api import sync_playwright

ZIEL = Path(__file__).resolve().parent.parent / "bilder"
JAHR = 2030


def welle(m, mitte, hub, versatz=0):
    return round(mitte + hub * math.sin((m + versatz) * 1.7), 2)


def eigene(y, bis):
    f = 1 + (y - 2028) * 0.03
    return {"jahr": y, "m": {f"{m:02}": {"ein": round(2500 * f), "aus": round(welle(m, 1750, 220, y) * f), "inv": 400 + (m % 3) * 50} for m in range(1, bis + 1)}}


def gemeinsam(y, bis):
    f = 1 + (y - 2028) * 0.05
    werte = {"supermarkt": (420, 60), "dm": (60, 20), "amazon": (90, 40), "restaurant": (110, 45), "sonstige": (75, 30), "katze": (40, 10)}
    return {"jahr": y, "m": {f"{m:02}": {k: round(welle(m, a, b, i + y) * f, 2) for i, (k, (a, b)) in enumerate(werte.items())} for m in range(1, bis + 1)}}


def posten(name, betrag, pos, **mehr):
    return {"name": name, "betrag": betrag, "turnus": "monat", "gemeinsam": True, "konto": True, "pos": pos, **mehr}


DATEN = [("eigene/%d" % y, eigene(y, 9 if y == JAHR else 12)) for y in (JAHR - 2, JAHR - 1, JAHR)]
DATEN += [("gemeinsam/%d" % y, gemeinsam(y, 9 if y == JAHR else 12)) for y in (JAHR - 2, JAHR - 1, JAHR)]
DATEN += [
    ("fix/posten", {"p": {"a": posten("Miete", 900, 1), "b": posten("Strom", 80, 2, v={"2000-01-01": {"b": 70}, f"{JAHR}-04-15": {"b": 80}}),
                          "c": posten("Internet", 40, 3), "d": posten("Versicherung", 240, 4, turnus="jahr", konto=False)}}),
    ("fix/urlaub", {"u": {"u1": {"name": "Städtereise", "jahr": JAHR, "kosten": 600, "pos": 1}, "u2": {"name": "Wandern", "jahr": JAHR - 1, "kosten": 900, "pos": 1}}}),
    ("fix/einmalig", {"e": {"x1": {"name": "Neue Küche", "pos": 1, "p": [{"n": "Schränke", "b": 4000, "j": JAHR}, {"n": "Geräte", "b": 1500, "j": JAHR}, {"n": "Alte Küche verkauft", "b": -500, "j": JAHR}]},
                            "x2": {"name": "Fahrrad", "pos": 2, "jahr": JAHR, "kosten": 800}}})]
DATEN += [("anlage/liste", {"a": {"awohnung": {"name": "Musterwohnung", "art": "immo", "pos": 1}}})]
for jahr, bis in ((JAHR - 1, 12), (JAHR, 9)):
    b = []
    for m in range(1, bis + 1):
        tag = f"{jahr}-{m:02}-0"
        b += [{"id": f"m{m}", "d": tag + "1", "h": "Mieter Beispiel", "a": 700 if jahr < JAHR else 720, "c": "miete"}, {"id": f"w{m}", "d": tag + "2", "h": "Verwaltung Beispiel", "a": -230, "c": "hausgeld"},
              {"id": f"r{m}", "d": tag + "5", "h": "Rücklage Beispiel", "a": -200, "c": "rueck"}]
        if m % 3 == 2:
            b.append({"id": f"g{m}", "d": tag + "8", "h": "Stadt Beispiel", "a": -55, "c": "steuer"})
        if m == 6:
            b.append({"id": "rep", "d": tag + "9", "h": "Handwerker Beispiel", "a": -180, "c": "rep"})
    DATEN.append((f"anlage/awohnung-{jahr}", {"b": b}))
KOPF = '"Buchungsdatum";"Wertstellung";"Status";"Zahlungspflichtige*r";"Zahlungsempfänger*in";"Verwendungszweck";"Umsatztyp";"IBAN";"Betrag (€)";"Kundenreferenz"\n'
KONTO = KOPF + "\n".join(f'"{t}.10.30";"{t}.10.30";"Gebucht";"Beispiel";"{h}";"{z}";"Ausgang";"";"{b}";"{i}"' for i, (t, h, z, b) in enumerate([
    ("02", "Edeka", "VISA Debitkartenumsatz", "-54,20"), ("03", "Stromwerk Beispiel", "Strom", "-80,00"), ("04", "dm-drogerie markt", "VISA Debitkartenumsatz", "-18,75"),
    ("07", "Pizzeria Beispiel", "VISA Debitkartenumsatz", "-36,00"), ("09", "Buchladen Beispiel", "VISA Debitkartenumsatz", "-22,90"), ("11", "Fressnapf", "VISA Debitkartenumsatz", "-31,40")]))


def main():
    ZIEL.mkdir(exist_ok=True)
    s = Server(18206)
    try:
        for pfad, daten in DATEN:
            s.ruf("api/merge", "anna", {"pfad": pfad, "daten": daten})
        with sync_playwright() as p:
            b = p.chromium.launch()
            t = b.new_page(viewport={"width": 390, "height": 780}, device_scale_factor=2, extra_http_headers={"X-Remote-User-Id": "anna", "X-Remote-User-Name": "anna"})
            t.clock.set_fixed_time(f"{JAHR}-10-15T12:00:00")

            def bild(name, oben=None):
                t.evaluate("o=>scrollTo(0,o?document.querySelector(o).getBoundingClientRect().top+scrollY-70:0)", oben)
                t.mouse.move(0, 0)
                t.wait_for_timeout(700)
                t.screenshot(path=str(ZIEL / f"{name}.png"))
            t.goto(s.url)
            t.wait_for_selector("#add[aria-haspopup]")
            bild("eigene")
            t.click("[data-es=a]")
            bild("anlagen")
            t.click("[data-es=m]")
            t.click("#tg")
            bild("gemeinsame")
            t.click("[data-cha=j]")
            bild("jahresverlauf", "#yrow")
            t.click("[data-sub=f]")
            bild("fixkosten", "#sub")
            t.click("[data-sub=u]")
            bild("einmalig", "#sub")
            t.click("[data-sub=v]")
            importiere(t, "g", [{"name": "konto.csv", "mimeType": "text/csv", "buffer": KONTO.encode()}])
            t.wait_for_selector("h2:has-text('Bitte prüfen')")
            t.evaluate("document.querySelectorAll('#out h2').forEach(h=>{if(h.textContent.startsWith('Bitte'))h.id='pruefen'})")
            bild("import", "#pruefen")
            b.close()
    finally:
        s.stopp()


if __name__ == "__main__":
    main()
