#!/usr/bin/env python3
"""Novità delle sezioni «Caluso», «Semestre filtro» e «Ingegneria PoliTo»: ogni notizia con data e indirizzo della fonte ufficiale.
Gira a ogni costruzione (.github/workflows/pubblica.yml) ma interroga le fonti al massimo ogni 5 ore, cioè più volte al giorno. Scrive muoviti/novita.json:
  { letto, fonti: {id: ultimo giorno riuscito}, voci: {sezione: [{d, t, x, u, f, s}]}, doc: {indirizzo: versione}, link: {pagina: [documenti già visti]},
    mute: {sezione: [{f, u, da}]} = fonti non lette oggi, con l'ultimo giorno riuscito: la scheda lo dice }
  d = data (AAAA-MM-GG) · t = titolo · x = spiegazione · u = indirizzo della fonte · f = nome della fonte · s = id della fonte
La memoria è il file già pubblicato: si riparte da lì, quindi niente va salvato nel repository. Una fonte che non risponde lascia le sue notizie di prima.
Tre modi di accorgersi di una novità: elenchi datati (Extra.To, Politecnico, CISIA, Ministero, avvisi UPO), documenti nuovi in una pagina, documenti usati dalle schede che cambiano.
I testi delle schede NON si riscrivono da soli: se cambia un documento la novità lo dice, e le schede si correggono a mano.
Uso: python3 sorgenti/novita/novita.py"""
import concurrent.futures, datetime, html, http.client, json, os, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request, zoneinfo
R = pathlib.Path(__file__).resolve().parents[2]
OUT, BASE = R / "muoviti" / "novita.json", pathlib.Path(__file__).with_name("base.json")
ROMA, ORE, GIORNI, QUANTE = zoneinfo.ZoneInfo("Europe/Rome"), 5, 180, 20
PROP, _, NOME = os.environ.get("GITHUB_REPOSITORY", "f6kd4bp6sr-stack/App-trasporti").partition("/")
SITO = f"https://{PROP}.github.io/"
UPO = "https://www.uniupo.it/it/infostudenti/modalit%C3%A0-di-accesso-medicina-e-chirurgia-aa-20262027"
P = "https://www.polito.it"
MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
AMMISSIONE = r"tolc|cent-s|test (di|d')|ammission|immatricol|iscrizion|\btasse\b|contribuzion|orientament|open day|nuov[io] cors|future matricole"

def chiedi(u, metodo="GET"):
    r = urllib.request.Request(u, method=metodo, headers={"User-Agent": "novita/1.0"})
    for n in range(3):  # alcuni siti ogni tanto chiudono la connessione: si riprova; un rifiuto vero (4xx) invece resta un rifiuto
        try:
            with urllib.request.urlopen(r, timeout=40) as x: return (x.read().decode("utf-8", "replace") if metodo == "GET" else ""), x.headers
        except urllib.error.HTTPError as e:
            if e.code < 500 or n == 2: raise
        except (OSError, http.client.HTTPException):
            if n == 2: raise
        time.sleep(3 * (n + 1))
def pulito(t, n=200):
    t = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(str(t)))).split())
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"
def data_it(t):
    m = re.search(r"(\d{1,2})\s+(" + "|".join(MESI) + r")\s+(20\d\d)", t, re.I)
    return f"{m[3]}-{MESI.index(m[2].lower()) + 1:02d}-{int(m[1]):02d}" if m else None
def voce(d, t, u, f, x=""):
    if not re.fullmatch(r"20\d\d-\d\d-\d\d", d or "") or not u.startswith("https://") or not pulito(t): return None
    return {"d": d, "t": pulito(t), "x": pulito(x, 500), "u": u, "f": f}

# ---- elenchi datati: ognuno torna una lista di voci; se la pagina ha cambiato forma solleva un errore, così non si scambia per «nessuna novità»
def extrato(g):
    L = json.loads(chiedi("https://www.extrato.it/wp-json/wp/v2/posts?per_page=50&_fields=date,title,link")[0])
    if not L: raise ValueError("elenco vuoto")
    return [voce(p["date"][:10], p["title"]["rendered"], p["link"], "Extra.To") for p in L if re.search(r"caluso|chivasso|scioper|provibus|torino\W.{0,20}ivrea", pulito(p["title"]["rendered"], 999), re.I)]
def ministero(g):
    L = re.findall(r'<a [^>]*href="(/it/news/[a-z]+-(\d\d)(\d\d)(\d{4})/[^"]+)"[^>]*>(.*?)</a>', chiedi("https://www.mur.gov.it/it")[0], re.S)
    if not L: raise ValueError("nessuna notizia nella pagina")
    return [voce(f"{a}-{m}-{d}", t, "https://www.mur.gov.it" + u, "Ministero dell'Università") for u, d, m, a, t in L if re.search(r"\bmedicina|semestre (filtro|aperto)|odontoiatria", pulito(t), re.I)]
def avvisi_upo(g):  # raccolti e controllati ogni mattina per l'app Semestre filtro; quelli prima del 18/12/2026 parlano dell'appello di dicembre
    L = json.loads(chiedi(SITO + "mie-app/semestre/ufficiale.json")[0])["voci"]
    return [voce(v["date"], v["titolo"], UPO if "uniupo.it/en/" in str(v.get("url")) else str(v.get("url") or UPO), v.get("fonte") or "UPO", v.get("dettaglio") or "")
            for v in L if v["date"] >= "2026-12-18" and not re.search("superat|scadut", str(v.get("stato")), re.I)]
def politecnico(g):
    t = chiedi(P + "/ateneo/comunicazione-e-ufficio-stampa/comunicati-stampa")[0]
    L = [(data_it(b), re.search(r'<a href="(/[^"]*comunicati-stampa/[^"]+)"[^>]*>(.*?)</a>', b, re.S)) for b in t.split("<article")[1:]]
    L = [(d, m[2], P + m[1]) for d, m in L if d and m]
    if not L: raise ValueError("nessun comunicato nella pagina")
    for b in chiedi(P + "/rss.xml")[0].split("<item>")[1:]:
        m, d = re.search(r"<title>(.*?)</title>\s*<link>(https://[^<]+)</link>", b, re.S), re.search(r'datetime="(20\d\d-\d\d-\d\d)', html.unescape(b))
        if m and d: L.append((d[1], m[1], m[2]))
    return [voce(d, x, u, "Politecnico di Torino") for d, x, u in L if re.search(AMMISSIONE, pulito(x), re.I)]
def cisia(g):
    L = [(data_it(b), re.search(r'<a href="(/news/[^"]+)" title="[^"]*">(.*?)</a>', b, re.S)) for b in chiedi("https://www.cisiaonline.it/news")[0].split('class="box-news')[1:]]
    L = [(d, m) for d, m in L if d and m]
    if not L: raise ValueError("nessuna notizia nella pagina")
    return [voce(d, m[2], "https://www.cisiaonline.it" + m[1], "CISIA") for d, m in L if re.search(r"tolc|cent-s|calendari|ammission|iscrizion|test di accesso", pulito(m[2]), re.I)]
FONTI = {"extrato": ("caluso", extrato), "ministero": ("semestre", ministero), "avvisi": ("semestre", avvisi_upo), "politecnico": ("ingegneria", politecnico), "cisia": ("ingegneria", cisia)}
SITI = {"extrato": ("Extra.To", "https://www.extrato.it/"), "ministero": ("Ministero dell'Università", "https://www.mur.gov.it/it"), "avvisi": ("UPO", UPO), "politecnico": ("Politecnico di Torino", P + "/"), "cisia": ("CISIA", "https://www.cisiaonline.it/news")}
INTERE = {"avvisi"}  # fonti che si rileggono per intero: quel che non c'è più sparisce
PAGINE = {UPO: ("semestre", "UPO"), P + "/didattica/iscriversi-studiare-laurearsi/bandi-e-regolamenti-27-28": ("ingegneria", "Politecnico di Torino"),
          P + "/didattica/iscriversi-studiare-laurearsi/iscrizione/corsi-di-laurea/test-di-ammissione": ("ingegneria", "Politecnico di Torino")}

def documenti(u):
    t = chiedi(u)[0]
    if len(t) < 5000: raise ValueError("pagina troppo corta")
    return {urllib.parse.urljoin(u, html.unescape(h)): pulito(x) for h, x in re.findall(r'<a [^>]*href="([^"]*/files/[^"]+\.pdf)"[^>]*>(.*?)</a>', t, re.S | re.I)}
def versione(u):
    h = chiedi(u, "HEAD")[1]; return h.get("Last-Modified") or h.get("Content-Length")
def prova(f, *a):
    try: return f(*a), None
    except Exception as e: return None, f"{type(e).__name__}: {e}"

def aggiorna(vecchio, base, adesso):
    """Il file nuovo a partire da quello pubblicato (o {}), dalla base scritta a mano e dalle fonti."""
    g = adesso.date().isoformat(); S = {k: {(v["u"], v["t"]): v for v in vecchio.get("voci", {}).get(k, [])} for k in base["voci"]}
    fatte, doc, link = dict(vecchio.get("fonti", {})), dict(vecchio.get("doc", {})), dict(vecchio.get("link", {}))
    metti = lambda k, v, s: v and S[k].setdefault((v["u"], v["t"]), {**v, "s": s})
    for k, L in base["voci"].items():
        S[k] = {q: v for q, v in S[k].items() if v.get("s") != "base"}
        for v in L: metti(k, voce(*v), "base")
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        F = {s: ex.submit(prova, f, g) for s, (_, f) in FONTI.items()}; G = {u: ex.submit(prova, documenti, u) for u in PAGINE}; D = {u: ex.submit(prova, versione, u) for u in base["documenti"]}
    for s, x in F.items():
        k = FONTI[s][0]; L, e = x.result()
        if e: print(f"::warning::novità, {s} non letta: {e}"); continue
        if s in INTERE: S[k] = {q: v for q, v in S[k].items() if v.get("s") != s}
        for v in L: metti(k, v, s)
        fatte[s] = g
    for u, x in G.items():
        (k, f), (L, e) = PAGINE[u], x.result()
        if e: print(f"::warning::novità, pagina non letta {u}: {e}"); continue
        if u in link:
            for h, t in L.items():
                if h not in link[u]: metti(k, voce(g, "Nuovo documento: " + (t or "senza titolo"), h, f, "È comparso nella pagina ufficiale. La data è quella in cui l'abbiamo visto."), "pagina")
        link[u] = sorted(set(link.get(u, [])) | set(L)); fatte[u] = g
    for u, x in D.items():
        (k, nome, f, noto), (v, e) = base["documenti"][u], x.result()
        if e or not v: print(f"::warning::novità, documento non controllato {u}: {e}"); continue
        prima = doc.get(u) or noto
        if prima and prima != v:
            try: d = datetime.datetime.strptime(v, "%a, %d %b %Y %H:%M:%S GMT").date().isoformat()
            except ValueError: d = g
            metti(k, voce(d, "Documento aggiornato: " + nome, u, f, "Le schede di questa sezione sono scritte sulla versione di prima: se qualcosa non torna, vale il documento."), "doc")
        doc[u] = v; fatte[u] = g
    mute = {k: {} for k in S}  # una voce per ente: se mancano più pagine dello stesso ente vale la meno recente
    for s, k, f, u in [(s, FONTI[s][0], *SITI[s]) for s in FONTI] + [(u, k, f, u) for u, (k, f) in PAGINE.items()] + [(u, x[0], x[2], u) for u, x in base["documenti"].items()]:
        da = fatte.get(s, "")
        if da != g and (f not in mute[k] or da < mute[k][f]["da"]): mute[k][f] = {"f": f, "u": u, "da": da}
    limite = (adesso.date() - datetime.timedelta(days=GIORNI)).isoformat()
    voci = {k: sorted((v for v in x.values() if v["s"] == "base" or v["d"] >= limite), key=lambda v: (v["d"], v["t"]), reverse=True)[:QUANTE] for k, x in S.items()}
    return {"letto": adesso.isoformat(timespec="minutes"), "fonti": fatte, "voci": voci, "doc": doc, "link": link, "mute": {k: list(x.values()) for k, x in mute.items()}}

def main():
    base, adesso, vecchio = json.loads(BASE.read_text(encoding="utf-8")), datetime.datetime.now(ROMA), {}
    try: vecchio = json.loads(chiedi(f"{SITO}{NOME}/muoviti/novita.json")[0])
    except urllib.error.HTTPError as e:
        if e.code != 404: sys.exit(f"copia pubblicata non letta: {e}")  # senza memoria si perderebbero le novità già raccolte
    if "mute" in vecchio and adesso - datetime.datetime.fromisoformat(vecchio["letto"]) < datetime.timedelta(hours=ORE): nuovo = vecchio; print("novità: lette da poco, resta la copia pubblicata")
    else: nuovo = aggiorna(vecchio, base, adesso); print("novità:", {k: len(v) for k, v in nuovo["voci"].items()}, "· fonti lette oggi:", sum(x == adesso.date().isoformat() for x in nuovo["fonti"].values()), "su", len(FONTI) + len(PAGINE) + len(base["documenti"]))
    if set(nuovo["fonti"]) and max(nuovo["fonti"].values()) < (adesso.date() - datetime.timedelta(days=2)).isoformat(): print("::warning::novità: nessuna fonte letta da più di due giorni")
    OUT.write_text(json.dumps(nuovo, ensure_ascii=False, indent=1), encoding="utf-8")
if __name__ == "__main__": main()
