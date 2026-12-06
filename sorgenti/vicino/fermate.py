#!/usr/bin/env python3
"""Fermate GTT per «📍 Vicino a me» (Muoviti di Regia).
Scarica il GTFS ufficiale di GTT (www.gtt.to.it/open_data/gtt_gtfs.zip, licenza: citare «GTT S.p.A. – gtt.to.it», uso non commerciale)
e scrive muoviti/fermate.json, leggero: fermate urbane e metro con coordinate e linee, elenco delle linee,
e per ogni linea e direzione la sequenza delle fermate con i minuti dalla prima (dalla corsa più completa);
poi muoviti/strade.json: dai tracciati (shapes.txt) di bus e tram, la rete delle strade dove passano, unita e semplificata.
Uso: python3 sorgenti/vicino/fermate.py [percorso/del/gtfs.zip]   (senza argomento lo scarica)
Gira ogni settimana con GitHub Actions (.github/workflows/fermate.yml)."""
import csv, io, json, math, pathlib, re, sys, time, urllib.request, zipfile, datetime
R = pathlib.Path(__file__).resolve().parents[2]
OUT = R / "muoviti" / "fermate.json"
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
    linee, idx = [], {}
    for r in righe(z, "routes.txt"):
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
    codice, fermate = {}, []
    for s in righe(z, "stops.txt"):
        if s["stop_id"] not in per_fermata: continue
        cod = (s.get("stop_code") or s["stop_id"]).strip()
        try: lat, lon = float(s["stop_lat"]), float(s["stop_lon"])
        except Exception: continue
        codice[s["stop_id"]] = cod
        nome = re.sub(r"^\s*fermata\s+\w+\s*-\s*", "", (s.get("stop_name") or "").strip(), flags=re.I) or cod  # «Fermata 2719 - DON BOSCO» → «DON BOSCO»
        fermate.append([cod, nome[:50], round(lat * 1e5), round(lon * 1e5), sorted(per_fermata[s["stop_id"]])])
    percorsi = {}
    for (li, d), tid in sorted(scelta.items()):
        seq = sorted(tratte[tid]); t0 = next((m for _, _, m in seq if m is not None), 0)
        percorsi.setdefault(str(li), []).append([corse[tid][2], [[codice.get(sid, sid), round((m - t0) if m is not None else 0, 1)] for _, sid, m in seq]])
    dati = {"v": datetime.date.today().isoformat(), "fonte": "GTT S.p.A. – Gruppo Torinese Trasporti, https://www.gtt.to.it (GTFS)",
            "linee": linee, "fermate": fermate, "percorsi": percorsi}
    if len(sys.argv) == 1 and (len(fermate) < 500 or not linee): sys.exit(f"GTFS strano ({len(fermate)} fermate, {len(linee)} linee): fermate.json resta quello di prima")
    OUT.write_text(json.dumps(dati, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(fermate)} fermate, {len(linee)} linee, {OUT.stat().st_size // 1024} KB")
    try: strade(z, forme)
    except Exception as e: print("strade non preparate:", e, file=sys.stderr)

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
