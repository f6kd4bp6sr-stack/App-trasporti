#!/usr/bin/env python3
"""Fermate GTT per «📍 Vicino a me» (Muoviti di Regia).
Scarica il GTFS ufficiale di GTT (www.gtt.to.it/open_data/gtt_gtfs.zip, licenza: citare «GTT S.p.A. – gtt.to.it», uso non commerciale)
e scrive muoviti/fermate.json, leggero: fermate urbane e metro con coordinate e linee, elenco delle linee,
e per ogni linea e direzione la sequenza delle fermate con i minuti dalla prima (dalla corsa più completa);
di ogni fermata anche la via e il numero civico (dalla descrizione di GTT, «C. POTENZA N.102» → corso Potenza 102), per cercare per vie e corsi;
poi muoviti/strade.json: dai tracciati (shapes.txt) di bus e tram, la rete delle strade dove passano, unita e semplificata.
Uso: python3 sorgenti/vicino/fermate.py [percorso/del/gtfs.zip]   (senza argomento lo scarica)
Gira ogni settimana con GitHub Actions (.github/workflows/fermate.yml)."""
import csv, io, json, math, pathlib, re, sys, time, urllib.request, zipfile, datetime
R = pathlib.Path(__file__).resolve().parents[2]
OUT = R / "muoviti" / "fermate.json"
OUT_CODICI = R / "muoviti" / "linee-gtt.json"
OUT_STRADE = R / "muoviti" / "strade.json"  # le strade dove passano bus e tram, per la mappa di «Fermate vicine»
URL = "https://www.gtt.to.it/open_data/gtt_gtfs.zip"

def apri():
    if len(sys.argv) > 1: return zipfile.ZipFile(sys.argv[1])
    for prova in range(4):
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (Muoviti; famiglia)"})
            with urllib.request.urlopen(req, timeout=120) as r: return zipfile.ZipFile(io.BytesIO(r.read()))
        except Exception as e:
            print("download non riuscito:", e, file=sys.stderr); time.sleep(20 * (prova + 1))
    sys.exit("GTFS GTT non raggiungibile: fermate.json resta quello di prima")

def righe(z, nome):
    with z.open(nome) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"))

def minuti(t):
    try: h, m, s = (int(x) for x in t.strip().split(":")); return h * 60 + m + s / 60
    except Exception: return None

def main():
    z = apri()
    agenzie = {a.get("agency_id", ""): a.get("agency_name", "") for a in righe(z, "agency.txt")}
    urbane = {k for k, v in agenzie.items() if "urban" in v.lower() and "extra" not in v.lower()}
    linee, idx, codici = [], {}, {}
    for r in righe(z, "routes.txt"):
        if (r.get("route_short_name") or r.get("route_long_name") or "").strip(): codici[r["route_id"]] = (r.get("route_short_name") or r.get("route_long_name")).strip()
        try: tipo = int(r.get("route_type") or 3)
        except ValueError: tipo = 3
        tipo = "metro" if tipo in (1, 400, 401, 402) else "tram" if tipo == 0 or 900 <= tipo < 1000 else "bus"
        if urbane and r.get("agency_id", "") not in urbane and tipo != "metro": continue
        nome = (r.get("route_short_name") or r.get("route_long_name") or "").strip()
        if not nome: continue
        idx[r["route_id"]] = len(linee); linee.append([nome, tipo, (r.get("route_long_name") or "").strip()[:60]])
    corse, forme = {}, set()
    for t in righe(z, "trips.txt"):
        if t["route_id"] in idx:
            corse[t["trip_id"]] = (idx[t["route_id"]], t.get("direction_id") or "0", (t.get("trip_headsign") or "").strip()[:40])
            if t.get("shape_id") and linee[idx[t["route_id"]]][1] != "metro": forme.add(t["shape_id"])  # la metro è sotto terra: niente strade
    conta, per_fermata = {}, {}
    for st in righe(z, "stop_times.txt"):
        c = corse.get(st["trip_id"])
        if not c: continue
        conta[st["trip_id"]] = conta.get(st["trip_id"], 0) + 1
        per_fermata.setdefault(st["stop_id"], set()).add(c[0])
    scelta = {}  # per linea e direzione, la corsa con più fermate
    for tid, n in conta.items():
        k = corse[tid][:2]
        if k not in scelta or n > conta[scelta[k]]: scelta[k] = tid
    tratte = {tid: [] for tid in scelta.values()}
    for st in righe(z, "stop_times.txt"):
        if st["trip_id"] in tratte: tratte[st["trip_id"]].append((int(st["stop_sequence"]), st["stop_id"], minuti(st.get("departure_time") or st.get("arrival_time") or "")))
    codice, fermate, descr = {}, [], {}
    for s in righe(z, "stops.txt"):
        if s["stop_id"] not in per_fermata: continue
        cod = (s.get("stop_code") or s["stop_id"]).strip()
        try: lat, lon = float(s["stop_lat"]), float(s["stop_lon"])
        except Exception: continue
        codice[s["stop_id"]] = cod; descr[cod] = ((s.get("stop_desc") or "").strip(), (s.get("zone_id") or "").strip())
        nome = re.sub(r"^\s*fermata\s+\w+\s*-\s*", "", (s.get("stop_name") or "").strip(), flags=re.I) or cod  # «Fermata 2719 - DON BOSCO» → «DON BOSCO»
        fermate.append([cod, nome[:50], round(lat * 1e5), round(lon * 1e5), sorted(per_fermata[s["stop_id"]])])
    percorsi = {}
    for (li, d), tid in sorted(scelta.items()):
        seq = sorted(tratte[tid]); t0 = next((m for _, _, m in seq if m is not None), 0)
        percorsi.setdefault(str(li), []).append([corse[tid][2], [[codice.get(sid, sid), round((m - t0) if m is not None else 0, 1)] for _, sid, m in seq]])
    dati = {"v": datetime.date.today().isoformat(), "fonte": "GTT S.p.A. – Gruppo Torinese Trasporti, https://www.gtt.to.it (GTFS)",
            "linee": linee, "fermate": fermate, "percorsi": percorsi}
    try: dati["vie"] = vie(fermate, descr, percorsi)
    except Exception as e: print("vie non preparate:", e, file=sys.stderr)
    if len(sys.argv) == 1 and (len(fermate) < 500 or not linee): sys.exit(f"GTFS strano ({len(fermate)} fermate, {len(linee)} linee): fermate.json resta quello di prima")
    OUT.write_text(json.dumps(dati, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(fermate)} fermate, {len(linee)} linee, {OUT.stat().st_size // 1024} KB")
    # i codici di linea di GTT («79BU») e il nome che si legge sul mezzo («79/»): servono a sorgenti/avvisi/feed.py per gli avvisi del feed
    OUT_CODICI.write_text(json.dumps(codici, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf-8")
    try: strade(z, forme)
    except Exception as e: print("strade non preparate:", e, file=sys.stderr)

# ---------- le vie: dalla descrizione di GTT («C. POTENZA N.102 / A», «V. NAPOLI PRIMA DI V. MILANO GRUGLIASCO») alla via, al numero e al comune ----------
TIPI = [("viale", r"V\.LE(?=\s)|VIALE(?=\s)"), ("via", r"V\.|VIA(?=\s)"), ("strada statale", r"S\.S\.|SS(?=\s?\d)"), ("strada provinciale", r"S\.P\.|SP\.?(?=\s?\d)"),
        ("strada", r"STR[.,]|STRADA(?=\s)"), ("corso", r"C\.SO(?=\s)|CORSO(?=\s)|C\.|C(?=\s)"), ("piazzale", r"P\.LE(?=\s)|PIAZZALE(?=\s)"), ("piazzetta", r"P\.TTA(?=\s)|PIAZZETTA(?=\s)"),
        ("piazza", r"P\.ZA(?=\s)|PIAZZA(?=\s)|P\."), ("lungo Dora", r"(?:LUNGO|L\.GO)\s?DORA(?=\s)"), ("lungo Stura", r"(?:LUNGO|L\.GO)\s?STURA(?=\s)"), ("lungo Po", r"(?:LUNGO|L\.GO)\s?PO(?=\s)"),
        ("largo", r"L\.GO(?=\s)|LARGO(?=\s)"), ("rondò", r"RONDO'"), ("galleria", r"GALLERIA(?=\s)"), ("ponte", r"PONTE(?=\s)"), ("vicolo", r"VICOLO(?=\s)")]
TIPO_RE = "|".join(f"(?P<t{i}>{r})" for i, (_, r) in enumerate(TIPI))
TIPO_NUDO = "|".join(r for _, r in TIPI)
INIZIO = re.compile(r"^\s*(?:" + TIPO_RE + r")\s*(?P<resto>\S.*)$")
NUMERO = re.compile(r"(?:\s*,\s*|\s+(?:FRONTE\s+|FR\.\s*|DOPO\s+|PRIMA\s+DI\s+)?(?:N\.\s?C\.|N\.|CIVICO)\s*)(\d{1,4})")
TAGLIO = re.compile(r"\s*/\s*|\s+(?:INT\.|C\.)\s?(?=\d)|[\s.]+(?:DOPO|PRIMA DI|PRIMA|FRONTE|FR\.|OLTRE|ANG\.|ANGOLO|PER|INT\.|ALTEZZA|ALT\.|CIVICO|STABILIM\.?|CASERMA|INGRESSO)(?:\s+|$)|\s+-\s*|\s*,\s*|\s*\(|\.-")
INCROCIO = re.compile(r"(?:/|\b(?:DOPO|PRIMA DI|PRIMA|FRONTE|ANG\.|ANGOLO))\s*(?:" + TIPO_RE + r")\s*(?P<resto>\S.*)$")
COMUNI = {"MONCALIERI": "Moncalieri", "COLLEGNO": "Collegno", "GRUGLIASCO": "Grugliasco", "CHIERI": "Chieri", "RIVOLI": "Rivoli", "NICHELINO": "Nichelino", "ORBASSANO": "Orbassano",
          "RIVALTA": "Rivalta", "SAN MAURO T.SE": "San Mauro", "SAN MAURO": "San Mauro", "BALDISSERO": "Baldissero", "PINO T.SESE": "Pino Torinese", "PINO T.SE": "Pino Torinese",
          "SANTENA": "Santena", "BEINASCO": "Beinasco", "VENARIA": "Venaria", "ALPIGNANO": "Alpignano", "CAMBIANO": "Cambiano", "TROFARELLO": "Trofarello", "BORGARO T.SE": "Borgaro",
          "BORGARO": "Borgaro", "LEINI": "Leinì", "CANDIOLO": "Candiolo", "DRUENTO": "Druento", "VINOVO": "Vinovo", "CASELLE T.SE": "Caselle", "CASELLE": "Caselle", "PIANEZZA": "Pianezza",
          "BORGARETTO": "Borgaretto", "MAPPANO": "Mappano", "VILLASTELLONE": "Villastellone", "SETTIMO T.SE": "Settimo", "SETTIMO": "Settimo", "PECETTO": "Pecetto", "LA LOGGIA": "La Loggia", "TORINO": ""}
IN_COMUNE = re.compile(r"[\s\-]+(" + "|".join(re.escape(c) for c in sorted(COMUNI, key=len, reverse=True)) + r")\s*$")
PRIMA_NO = re.compile(r"(?:^|[\s/])(?:" + TIPO_NUDO + r"|DI|DEL|DELLA|DELLE|DEI|DA|A\.|ANTICA|PER|PROV\.|COM\.LE)\s*$")  # «V. PIANEZZA», «STR. DI PECETTO»: lì il comune è il nome della via
PICCOLE = {"di", "del", "della", "delle", "dei", "degli", "da", "e", "in", "al", "alla", "alle", "ai", "a", "la", "il", "le", "lo", "per"}
ESPANDI = [(r"\bEMAN\.\s*", "EMANUELE "), (r"\bGIOV\.\s*(?=XXIII)", "GIOVANNI "), (r"\bV\.TO\b", "VENETO"), (r"\bF\.LLI\s*", "FRATELLI "), (r"\bS\.TA\s+", "SANTA "), (r"\bUNIONE SOV\.", "UNIONE SOVIETICA")]
ABBREV = {"F.LLI": "F.lli", "V.TO": "Veneto", "S.TA": "Santa", "S.TO": "Santo", "T.SE": "Torinese", "T.SESE": "Torinese", "COM.LE": "comunale", "PROV.": "provinciale", "MONT.CHIERI": "Montaldo-Chieri"}

def bel_nome(n):
    """«D'AZEGLIO» → «d'Azeglio», «G.LANZA» → «G. Lanza», «CUORGNE'» → «Cuorgnè», «XX SETTEMBRE» → «XX Settembre»."""
    def parola(w, primo):
        if w in ABBREV: return ABBREV[w]
        if re.fullmatch(r"[IVXL]{1,6}\.?", w) and w.rstrip(".") not in ("LI", "IL", "L", "LL") and (len(w.rstrip(".")) > 1 or w.rstrip(".") in ("I", "V", "X")): return w.rstrip(".")
        m = re.fullmatch(r"([A-Z]+)\.(.{2,})", w)
        if m: return parola(m.group(1), primo).rstrip(".") + ". " + parola(m.group(2), False)
        if re.fullmatch(r"\d+.*", w): return w.lower()
        m = re.fullmatch(r"(.+[^AEIOU'])([AEIOU])'", w)
        if m: w = m.group(1) + {"A": "à", "E": "è", "I": "ì", "O": "ò", "U": "ù"}[m.group(2)]
        if "'" in w.strip("'"):
            a, b = w.split("'", 1); return (a.lower() if a in ("D", "DELL", "ALL", "DALL", "NELL", "SULL", "L") else a.capitalize()) + "'" + parola(b, False)
        if "-" in w.strip("-"): return "-".join(parola(x, False) for x in w.split("-"))
        return w.lower() if (w.lower() in PICCOLE and not primo) else w[:1] + w[1:].lower()
    ws = [w for w in re.split(r"\s+", n.strip(" .,-/")) if w]
    return " ".join(parola(w, False) for w in ws).replace("  ", " ")  # dopo «via», «corso»… anche la prima parola piccola resta minuscola («strada del Drosso»)

def chiave_via(n):
    """La chiave per riconoscere la stessa via scritta in due modi («DELLE PRIMULE» e «PRIMULE», «IV. NOVEMBRE» e «IV NOVEMBRE»)."""
    k = re.sub(r"[^A-Z0-9 ]", " ", n.upper().replace("'", " "))
    return " ".join(w for w in k.split() if w.lower() not in PICCOLE and w not in ("D", "DELL")) or k.strip()

def leggi_via(d):
    """Da una descrizione: [(tipo, nome)] della via (e, se c'è, di quella che incrocia), il numero civico, il comune scritto in fondo."""
    d = re.sub(r"'(?=(?:FRONTE|DOPO|PRIMA)\b)", "' ", d.upper().strip())
    for a, b in ESPANDI: d = re.sub(a, b, d)
    d = re.sub(r"\s+", " ", d).strip(); com = None
    m = IN_COMUNE.search(d)
    if m and not PRIMA_NO.search(d[:m.start()]) and INIZIO.match(d[:m.start()]): com = COMUNI[m.group(1)]; d = d[:m.start()].rstrip(" -")
    m = INIZIO.match(d)
    if not m: return [], 0, com
    tipo = next(TIPI[i][0] for i in range(len(TIPI)) if m.group(f"t{i}")); resto = m.group("resto"); civ = 0
    n = NUMERO.search(" " + resto)
    if n: civ = int(n.group(1)); nome, coda = (" " + resto)[:n.start()].strip(), (" " + resto)[n.end():]
    else: nome, coda = resto, ""
    t = TAGLIO.search(nome)
    if t: nome, coda = nome[:t.start()], nome[t.start():] + " " + coda
    n2 = re.fullmatch(r"(.*[A-Z'])\s+(\d{1,4})\s?[A-Z]?", nome)  # «V. BOGINO 14A»: il numero senza «N.» (non per le statali e le provinciali, che hanno il numero nel nome)
    if n2 and not civ and not tipo.startswith("strada "): nome, civ = n2.group(1), int(n2.group(2))
    nome = nome.strip(" .,-/")
    if len(re.sub(r"[^A-Z]", "", nome)) < 3 and not tipo.startswith("strada ") or len(nome) > 44: return [], 0, com  # «C. 20» è un cancello, non un corso
    out = [(tipo, nome)]
    x = INCROCIO.search(coda)
    if x:
        t2 = next(TIPI[i][0] for i in range(len(TIPI)) if x.group(f"t{i}")); r2 = x.group("resto"); c2 = NUMERO.search(" " + r2); r2 = (" " + r2)[:c2.start()] if c2 else r2
        t = TAGLIO.search(r2); r2 = (r2[:t.start()] if t else r2).strip(" .,-/")
        if len(re.sub(r"[^A-Z]", "", r2)) >= 3 and len(r2) <= 44 and (t2, chiave_via(r2)) != (tipo, chiave_via(nome)): out.append((t2, r2))
    return out, civ, com

def vie(fermate, descr, percorsi):
    """Aggiunge a ogni fermata [via, numero civico, via che incrocia] (indici dell'elenco restituito; -1 e 0 se non si sa) e restituisce l'elenco
    delle vie: [nome, comune] («corso Potenza», "" = Torino). Chi non ha la via nella descrizione la prende dalla fermata gemella di fronte
    (stesso nome, a meno di 200 m) o, lungo una linea, dalle due fermate accanto quando stanno sulla stessa via."""
    kx, ky = 111320 * math.cos(math.radians(45.07)) / 1e5, 110540 / 1e5
    dist = lambda a, b: math.hypot((a[3] - b[3]) * kx, (a[2] - b[2]) * ky)
    letto = {f[0]: leggi_via(descr.get(f[0], ("", ""))[0]) for f in fermate}
    # il comune: quello scritto in fondo; se manca, Torino per la zona urbana (0), altrimenti quello della fermata sicura più vicina (entro 1 km)
    comune, sicure = {}, []
    for f in fermate:
        c = letto[f[0]][2]
        if c is None and descr.get(f[0], ("", ""))[1] == "0": c = ""
        if c is not None: comune[f[0]] = c; sicure.append(f)
    for f in fermate:
        if f[0] in comune: continue
        v = min(sicure, key=lambda g: dist(f, g), default=None)
        comune[f[0]] = comune[v[0]] if v and dist(f, v) <= 1000 else ""
    elenco, indice, varianti = [], {}, {}
    def via(tipo, nome, com):
        k = (tipo, chiave_via(nome), com)
        if k not in indice: indice[k] = len(elenco); elenco.append(None); varianti[k] = {}
        varianti[k][nome] = varianti[k].get(nome, 0) + 1; return indice[k]
    dati = {}
    for f in fermate:
        vv, civ, _ = letto[f[0]]
        if vv: dati[f[0]] = [via(*vv[0], comune[f[0]]), civ, via(*vv[1], comune[f[0]]) if len(vv) > 1 else -1]
    # chi non ha la via: dalla gemella di fronte, poi dalle due vicine lungo la linea, poi ancora dalla gemella
    per_nome = {}
    for f in fermate: per_nome.setdefault(f[1], []).append(f)
    def gemelle():
        n = 0
        for f in fermate:
            if f[0] in dati: continue
            g = min((x for x in per_nome[f[1]] if x[0] in dati and dist(f, x) <= 200), key=lambda x: dist(f, x), default=None)
            if g: dati[f[0]] = [dati[g[0]][0], 0, dati[g[0]][2]]; n += 1
        return n
    def lungo_linea():
        n = 0
        for dirs in percorsi.values():
            for _, seq in dirs:
                cc = [c for c, _ in seq]
                for a, b, c in zip(cc, cc[1:], cc[2:]):
                    if b not in dati and a in dati and c in dati and dati[a][0] == dati[c][0]: dati[b] = [dati[a][0], 0, -1]; n += 1
        return n
    dedotte = gemelle() + lungo_linea() + gemelle()
    # la stessa via scritta abbreviata («VITTORIO E.» e «VITTORIO EMANUELE II», «G. FERRARIS» e «GALILEO FERRARIS», «LANZA» e «G. LANZA»): una voce sola
    def pezzi(nome):
        tt = re.findall(r"([A-Z0-9']+)(\.?)", nome.upper())  # una parola piccola in fondo («VITTORIO E») è un'abbreviazione, non una congiunzione
        return [(w, bool(p) or len(w) == 1) for i, (w, p) in enumerate(tt) if (p or i == len(tt) - 1 or w.lower() not in PICCOLE) and w not in ("D", "DELL", "'")]
    romano = lambda w: re.fullmatch(r"[IVXL]+", w) is not None
    def abbreviata(A, B):
        if A == B or not A or len(A) > len(B): return False
        if all(a[0] == b[0] or (a[1] and not b[1] and b[0].startswith(a[0])) for a, b in zip(A, B)) and all(romano(b[0]) for b in B[len(A):]) and any(a != b for a, b in zip(A, B + [None])): return True
        return len(B) > len(A) and [b for b in B if not (b[1] and len(b[0]) == 1)] == A and any(not a[1] for a in A)
    gruppi = {}
    for k in indice: gruppi.setdefault((k[0], k[2]), []).append(k)
    verso = {}
    for kk in gruppi.values():
        P = {k: pezzi(max(varianti[k].items(), key=lambda x: x[1])[0]) for k in kk}
        for a in kk:
            meglio = [b for b in kk if b != a and abbreviata(P[a], P[b])]
            if meglio: verso[a] = max(meglio, key=lambda b: (sum(varianti[b].values()), len(b[1])))
    def capo(k):
        visti = set()
        while k in verso and k not in visti: visti.add(k); k = verso[k]
        return k
    unite = 0
    for k in list(indice):
        c = capo(k)
        if c != k:
            unite += 1; a, b = indice[k], indice[c]
            for x in dati.values():
                if x[0] == a: x[0] = b
                if x[2] == a: x[2] = b
            for n, q in varianti[k].items(): varianti[c][n] = varianti[c].get(n, 0)  # il nome resta quello della voce completa
            del indice[k]
    for x in dati.values():
        if x[2] == x[0]: x[2] = -1
    vecchi = sorted(indice.values()); nuovo = {v: i for i, v in enumerate(vecchi)}
    for k in indice: indice[k] = nuovo[indice[k]]
    for x in dati.values(): x[0] = nuovo[x[0]]; x[2] = nuovo.get(x[2], -1)
    elenco = [None] * len(indice)
    for k, i in indice.items():
        nome = max(varianti[k].items(), key=lambda x: (x[1], len(x[0])))[0]
        elenco[i] = [k[0] + " " + bel_nome(nome), k[2]]
    for f in fermate:
        del f[5:]
        if f[0] in dati: f.extend(dati[f[0]] if dati[f[0]][2] >= 0 else dati[f[0]][:2] if dati[f[0]][1] else dati[f[0]][:1])
    print(f"vie: {len(elenco)} (unite {unite} scritte abbreviate), fermate con la via {len(dati)} su {len(fermate)} (dedotte {dedotte}), con il numero {sum(1 for x in dati.values() if x[1])}")
    return elenco

def strade(z, forme):
    """Rete delle strade di bus e tram, dai tracciati (shapes.txt): dal più lungo al più corto, di ogni tracciato si tiene solo
    la parte che passa dove non è già passato un altro (celle da 12 m), così ogni via si disegna una volta sola.
    Linee semplificate (Douglas-Peucker, 4 m). Coordinate in passi da 2 m da un'origine (o): x verso est, y verso nord."""
    LAT0, LON0, CELLA, PASSO, TOLL, U = 45.07, 7.68, 12.0, 6.0, 4.0, 2.0
    kx, ky = 111320 * math.cos(math.radians(LAT0)), 110540
    tracce = {}
    for r in righe(z, "shapes.txt"):
        if r["shape_id"] in forme:
            try: tracce.setdefault(r["shape_id"], []).append((int(r["shape_pt_sequence"]), float(r["shape_pt_lat"]), float(r["shape_pt_lon"])))
            except ValueError: pass
    def semplifica(P):
        if len(P) < 3: return P
        (x1, y1), (x2, y2) = P[0], P[-1]; L = math.hypot(x2 - x1, y2 - y1) or 1e-9
        d = [abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / L for x, y in P[1:-1]]; k = max(range(len(d)), key=d.__getitem__)
        return semplifica(P[:k + 2])[:-1] + semplifica(P[k + 1:]) if d[k] > TOLL else [P[0], P[-1]]
    def campioni(P):
        out = [P[0]]
        for (x1, y1), (x2, y2) in zip(P, P[1:]):
            n = max(1, math.ceil(math.hypot(x2 - x1, y2 - y1) / PASSO)); out += [(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n) for i in range(1, n + 1)]
        return out
    cel = lambda x, y: (math.floor(x / CELLA), math.floor(y / CELLA))
    occupate, uscita = set(), []
    lung = lambda P: sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:]))
    piste = []
    for pts in tracce.values():
        pts.sort(); piste.append(semplifica([((lo - LON0) * kx, (la - LAT0) * ky) for _, la, lo in pts]))
    piste.sort(key=lung, reverse=True)
    for P in piste:
        C = campioni(P); nuovo = [not any((c[0] + i, c[1] + j) in occupate for i in (-1, 0, 1) for j in (-1, 0, 1)) for c in (cel(x, y) for x, y in C)]
        k = 0
        while k < len(C):
            if not nuovo[k]: k += 1; continue
            h = k
            while h < len(C) and nuovo[h]: h += 1
            tratto = C[max(0, k - 1):min(len(C), h + 1)]  # un campione in più ai due capi: si attacca alla via già disegnata
            if len(tratto) >= 2 and lung(tratto) >= 20:
                Q = [(round(x / U), round(y / U)) for x, y in semplifica(tratto)]; flat = [Q[0][0], Q[0][1]]
                for (a, b), (c2, d2) in zip(Q, Q[1:]):
                    if (c2, d2) != (a, b): flat += [c2 - a, d2 - b]
                if len(flat) >= 4: uscita.append(flat)
            k = h
        for x, y in C: occupate.add(cel(x, y))
    dati = {"v": datetime.date.today().isoformat(), "o": [LAT0, LON0], "u": U, "s": uscita}
    OUT_STRADE.write_text(json.dumps(dati, separators=(",", ":")), encoding="utf-8")
    print(f"strade: {len(uscita)} tratti, {sum(len(x) // 2 for x in uscita)} punti, {OUT_STRADE.stat().st_size // 1024} KB")

if __name__ == "__main__": main()
