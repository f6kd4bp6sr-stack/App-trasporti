#!/usr/bin/env python3
"""Bus GTT che passano da Caluso, per il modulo «Caluso» (sorgenti/family/moduli/caluso).
Legge il GTFS ufficiale di GTT (come fermate.py; licenza: citare la fonte, uso non commerciale) e scrive muoviti/caluso.json:
  da      primo giorno coperto (AAAA-MM-GG)
  giorni  quanti giorni sono coperti da quel giorno
  corse   [linea, percorso, [[fermata, minuti dalla mezzanotte, 1 se è a Caluso], …], "1010…" (un segno per giorno: 1 = la corsa c'è)]
Uso: python3 sorgenti/vicino/caluso.py [percorso/del/gtfs.zip]   (senza argomento lo scarica)
Gira ogni settimana con .github/workflows/fermate.yml."""
import collections, datetime, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fermate import apri, righe, minuti
OUT = pathlib.Path(__file__).resolve().parents[2] / "muoviti" / "caluso.json"
GIORNI, SETT = 120, ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")

def nome(s): return " ".join(s["stop_name"].split(" - ", 1)[-1].split())
SIGLE = [(r"\bP\.\s?Z+A\b\s*", "PIAZZA "), (r"\bPIZZA\b", "PIAZZA"), (r"\bV\.LE\b\s*", "VIALE "), (r"\bC\.SO\b\s*", "CORSO "), (r"\bC\.SE\b", "CANAVESE"), (r"\bSTR\.\s*", "STRADA "), (r"\bCIRC\.\s*", "CIRCONVALLAZIONE "),
         (r"\bBV\.\s*", "BIVIO "), (r"\bDISTR\.\s*", "DISTRIBUTORE "), (r"\bFRAZ\.\s*", "FRAZIONE "), (r"\bIST\.\s*", "ISTITUTO "), (r"\bV\.\s*", "VIA "), (r"\bS\.\s*(?=[A-Z])", "SAN "), (r"\bN\.\s*(?=\d)", ""), (r"ABBRUZZI", "ABRUZZI")]
def bello(n):
    """«CALUSO (P.ZA MAZZINI)» → «Caluso, piazza Mazzini»: prima il paese, poi la fermata."""
    paese, _, posto = n.partition(" ("); posto = posto.replace(")", " ").strip(" -")
    def f(t, primo):
        for a, b in SIGLE: t = re.sub(a, b, t)
        t = re.sub(r"([AEIOU])'(?=\s|$|/)", lambda m: {"A": "À", "E": "È", "I": "Ì", "O": "Ò", "U": "Ù"}[m.group(1)], t)
        out = []
        for i, w in enumerate(re.split(r"([\s/\-]+)", t)):
            if re.fullmatch(r"[IVX]{2,}|I|SP|AGIP", w): out.append(w)
            elif w.lower() in ("di", "del", "della", "degli", "e") or (not primo and w.lower() in ("via", "viale", "corso", "piazza", "strada", "bivio", "frazione", "istituto", "distributore", "circonvallazione")): out.append(w.lower())
            elif "'" in w: a, b = w.split("'", 1); out.append((a.lower() if i or not primo else a.capitalize()) + "'" + b.capitalize())
            else: out.append(w.capitalize())
        return re.sub(r"\s+", " ", "".join(out)).strip()
    return f(paese, True) + (", " + f(posto, False) if posto else "")

def a_caluso(s):
    """Il comune di Caluso con le frazioni: il nome della fermata, dentro il riquadro della zona."""
    try: la, lo = float(s["stop_lat"]), float(s["stop_lon"])
    except ValueError: return False
    return 45.24 <= la <= 45.35 and 7.83 <= lo <= 7.96 and nome(s).upper().startswith(("CALUSO", "ARÈ", "ARE'", "RODALLO"))

def main():
    z = apri(); oggi = datetime.date.today(); giorni = [oggi + datetime.timedelta(n) for n in range(GIORNI)]
    linee = {r["route_id"]: r for r in righe(z, "routes.txt")}; corse = {t["trip_id"]: t for t in righe(z, "trips.txt")}
    ferm = {s["stop_id"]: s for s in righe(z, "stops.txt")}; qui = {i for i, s in ferm.items() if a_caluso(s)}
    mie = {x["trip_id"] for x in righe(z, "stop_times.txt") if x["stop_id"] in qui}; passaggi = collections.defaultdict(list)
    for x in righe(z, "stop_times.txt"):
        if x["trip_id"] in mie: passaggi[x["trip_id"]].append((int(x["stop_sequence"]), x["stop_id"], minuti(x.get("departure_time") or x.get("arrival_time") or "")))
    cal = {c["service_id"]: c for c in righe(z, "calendar.txt")}; ecc = collections.defaultdict(dict)
    for d in righe(z, "calendar_dates.txt"): ecc[d["service_id"]][d["date"]] = d["exception_type"] == "1"
    def attiva(s, g):
        k = g.strftime("%Y%m%d")
        if k in ecc[s]: return ecc[s][k]
        c = cal.get(s); return bool(c) and c["start_date"] <= k <= c["end_date"] and c[SETT[g.weekday()]] == "1"
    uguali = {}  # la stessa corsa scritta più volte con calendari diversi diventa una sola
    for t in mie:
        r = linee[corse[t]["route_id"]]; seq = [(bello(nome(ferm[i])), round(m), int(i in qui)) for _, i, m in sorted(passaggi[t]) if m is not None and nome(ferm[i]).strip('_ ')]
        k = (r["route_short_name"].strip(), r["route_long_name"].strip(), tuple(seq)); s = corse[t]["service_id"]
        uguali[k] = [a or attiva(s, g) for a, g in zip(uguali.get(k, [False] * GIORNI), giorni)]
    out = [[l, p, [list(x) for x in seq], "".join("1" if b else "0" for b in bit)] for (l, p, seq), bit in uguali.items() if any(bit)]
    out.sort(key=lambda c: (next(m for _, m, q in c[2] if q), c[0], c[2][0][0]))
    if not out: sys.exit("nessuna corsa a Caluso nel GTFS: caluso.json resta quello di prima")
    OUT.write_text(json.dumps({"da": oggi.isoformat(), "giorni": GIORNI, "fonte": "GTT S.p.A. – gtt.to.it (GTFS)", "corse": out}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Caluso: {len(out)} corse, {len(qui)} fermate, {OUT.stat().st_size // 1024} KB")

if __name__ == "__main__": main()
