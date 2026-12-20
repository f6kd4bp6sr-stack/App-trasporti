#!/usr/bin/env python3
"""Avvisi GTT dal feed ufficiale (GTFS-realtime «alerts»): scioperi, deviazioni, fermate sospese.
Legge https://percorsieorari.gtt.to.it/das_gtfsrt/alerts.aspx (binario protobuf, decodificato qui senza librerie) e scrive
muoviti/avvisi-gtt.json nello stesso formato che l'app usa già per gli avvisi:
  { agg, iso, ts, fonte, via: "feed", linee: [{ linee, titolo, quando, url, da, a }] }
  linee = nomi delle linee come in fermate.json («4», «79/», «M1»); ["*"] = tutte (sciopero); da/a «AAAA-MM-GGTHH:MM», ora di Roma.
I codici di linea del feed («79BU») diventano nomi («79/») con muoviti/linee-gtt.json, scritto ogni settimana da sorgenti/vicino/fermate.py.
Il telefono non può leggere il feed da solo (GTT non lo permette alle pagine web): lo fa questa azione, e l'app legge il file dal proprio sito.
Il file si riscrive solo se gli avvisi sono cambiati, o se ha più di 6 ore (così l'app sa che il controllo è vivo).
Uso: python3 sorgenti/avvisi/feed.py [alerts.pb]   (senza argomento lo scarica)
Gira ogni ora con GitHub Actions (.github/workflows/avvisi.yml)."""
import datetime, json, pathlib, re, sys, time, urllib.request, zoneinfo
R = pathlib.Path(__file__).resolve().parents[2]
OUT = R / "muoviti" / "avvisi-gtt.json"
CODICI = R / "muoviti" / "linee-gtt.json"
FERMATE = R / "muoviti" / "fermate.json"  # le linee che l'app conosce (urbane e metro)
URL = "https://percorsieorari.gtt.to.it/das_gtfsrt/alerts.aspx"
PAGINA = "https://www.gtt.to.it/cms/avvisi-e-informazioni-di-servizio/torino-e-cintura"
ROMA = zoneinfo.ZoneInfo("Europe/Rome")
RINFRESCO = 6 * 3600
SCIOPERO = 3  # Alert.Cause.STRIKE

def campi(b):
    """I campi di un messaggio protobuf: (numero, valore); valore intero (varint) o bytes (testi e messaggi annidati)."""
    i, n = 0, len(b)
    while i < n:
        chiave, s = 0, 0
        while True:
            x = b[i]; i += 1; chiave |= (x & 127) << s; s += 7
            if x < 128: break
        num, tipo = chiave >> 3, chiave & 7
        if tipo == 0:
            v, s = 0, 0
            while True:
                x = b[i]; i += 1; v |= (x & 127) << s; s += 7
                if x < 128: break
            yield num, v
        elif tipo == 2:
            l, s = 0, 0
            while True:
                x = b[i]; i += 1; l |= (x & 127) << s; s += 7
                if x < 128: break
            if i + l > n: raise ValueError("feed troncato")
            yield num, b[i:i + l]; i += l
        elif tipo == 1: i += 8
        elif tipo == 5: i += 4
        else: raise ValueError("feed non valido")

def testo(b):
    """TranslatedString → il testo in italiano (o il primo che c'è)."""
    primo = ""
    for n, v in campi(b):
        if n != 1: continue
        t, lingua = "", ""
        for k, w in campi(v):
            if k == 1: t = w.decode("utf-8", "replace")
            elif k == 2: lingua = w.decode("utf-8", "replace")
        if lingua.lower().startswith("it") and t: return t
        primo = primo or t
    return primo

def leggi(b):
    """Il feed → (ora del feed, elenco degli avvisi grezzi)."""
    ts, out = 0, []
    for n, v in campi(b):
        if n == 1:
            for k, w in campi(v):
                if k == 3: ts = w
        elif n == 2:
            for k, w in campi(v):
                if k != 5: continue
                a = {"periodi": [], "linee": [], "agenzie": [], "fermate": 0, "causa": 0, "effetto": 0, "url": "", "titolo": "", "testo": ""}
                for q, x in campi(w):
                    if q == 1:
                        p = dict(campi(x)); a["periodi"].append((p.get(1, 0), p.get(2, 0)))
                    elif q == 5:
                        for z, y in campi(x):
                            if z == 2: a["linee"].append(y.decode("utf-8", "replace"))
                            elif z == 1: a["agenzie"].append(y.decode("utf-8", "replace"))
                            elif z == 5: a["fermate"] += 1
                    elif q == 6: a["causa"] = x
                    elif q == 7: a["effetto"] = x
                    elif q == 8: a["url"] = testo(x)
                    elif q == 10: a["titolo"] = testo(x)
                    elif q == 11: a["testo"] = testo(x)
                out.append(a)
    return ts, out

def quando(t):
    return datetime.datetime.fromtimestamp(t, ROMA).strftime("%Y-%m-%dT%H:%M") if t else None

RE_LINEE = re.compile(r"\blinee?\s+((?:STAR\s?\d|\d{1,3}[A-Z]{0,2}[/+]?)(?:\s*(?:,|/|\be\b|\bed\b)\s*(?:STAR\s?\d|\d{1,3}[A-Z]{0,2}[/+]?))*)", re.I)
def dal_titolo(t, nomi, codici):
    """«Intensificazione linee 4,10 e 17B» → ["4", "10", "17/"]: solo linee che esistono davvero."""
    out = []
    for m in RE_LINEE.finditer(t):
        for x in re.split(r"\s*(?:,|/(?=\s*\d)|\be\b|\bed\b)\s*", m.group(1), flags=re.I):
            x = re.sub(r"\s+", "", x).upper()
            n = codici.get(x + "U") or (x if x in nomi else re.sub(r"^STAR", "STAR ", x) if re.sub(r"^STAR", "STAR ", x) in nomi else "")
            if n and n not in out: out.append(n)
    return out

def converti(grezzi, codici, adesso, urbane=None):
    nomi, out, visti = set(codici.values()), [], set()
    for a in grezzi:
        titolo = re.sub(r"\s+", " ", a["titolo"]).strip()
        if not titolo: continue
        inizi = [p[0] for p in a["periodi"] if p[0]]; fini = [p[1] for p in a["periodi"]]
        fine = 0 if (not fini or 0 in fini) else max(fini)
        if fine and fine < adesso: continue
        sciopero = a["causa"] == SCIOPERO or bool(re.search(r"scioper", titolo, re.I))
        linee = []
        for c in a["linee"]:
            n = codici.get(c)
            if n and n not in linee: linee.append(n)
        if sciopero and not linee: linee = ["*"]
        if not linee: linee = dal_titolo(titolo, nomi, codici)
        if urbane: linee = [x for x in linee if x == "*" or x in urbane]  # le linee extraurbane non sono nell'app
        if not linee: continue  # una fermata sola, una linea extraurbana, o un avviso generico senza linee
        url = re.sub(r"^http://www\.gtt\.to\.it/", "https://www.gtt.to.it/", a["url"].strip())
        if not url.startswith("https://www.gtt.to.it/"): url = PAGINA
        # per l'app un avviso con l'inizio ma senza fine vale solo quel giorno: se GTT non dichiara la fine, un avviso già cominciato
        # resta aperto (senza date) e uno futuro vale 30 giorni dall'inizio
        da = quando(min(inizi)) if inizi else None
        if not fine and inizi:
            if min(inizi) <= adesso: da = None
            else: fine = min(inizi) + 30 * 86400
        v = {"linee": linee, "titolo": titolo[:200], "quando": "sciopero" if sciopero else "", "url": url, "da": da, "a": quando(fine)}
        k = json.dumps(v, sort_keys=True)
        if k not in visti: visti.add(k); out.append(v)
    out.sort(key=lambda v: (v["quando"] != "sciopero", v["da"] or "", v["titolo"]))
    return out

def scarica():
    for prova in range(3):
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (Muoviti; famiglia)"})
            with urllib.request.urlopen(req, timeout=60) as r: return r.read()
        except Exception as e:
            print("download non riuscito:", e, file=sys.stderr); time.sleep(15 * (prova + 1))
    sys.exit("feed degli avvisi GTT non raggiungibile: avvisi-gtt.json resta quello di prima")

def main():
    b = pathlib.Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else scarica()
    codici = json.loads(CODICI.read_text(encoding="utf-8"))
    ts_feed, grezzi = leggi(b)
    adesso = int(time.time())
    if not grezzi and not ts_feed: sys.exit("il feed non contiene niente di leggibile: avvisi-gtt.json resta quello di prima")
    if ts_feed and adesso - ts_feed > 6 * 3600: sys.exit("il feed di GTT è fermo da più di 6 ore: avvisi-gtt.json resta quello di prima")
    try: urbane = {l[0] for l in json.loads(FERMATE.read_text(encoding="utf-8"))["linee"]}
    except Exception: urbane = None
    linee = converti(grezzi, codici, adesso, urbane)
    try: prima = json.loads(OUT.read_text(encoding="utf-8"))
    except Exception: prima = {}
    if prima.get("linee") == linee and adesso * 1000 - int(prima.get("ts") or 0) < RINFRESCO * 1000:
        print(f"{len(linee)} avvisi, nessun cambiamento"); return
    d = datetime.datetime.fromtimestamp(adesso, ROMA)
    dati = {"agg": d.strftime("%d/%m %H:%M"), "iso": d.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "ts": adesso * 1000,
            "fonte": PAGINA, "via": "feed", "linee": linee}
    OUT.write_text(json.dumps(dati, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(linee)} avvisi su {len(grezzi)} del feed, {OUT.stat().st_size // 1024} KB")

if __name__ == "__main__": main()
