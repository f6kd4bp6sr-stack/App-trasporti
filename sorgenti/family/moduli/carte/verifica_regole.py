#!/usr/bin/env python3
"""Controlla «regole.json» delle Carte prima di pubblicarlo (lo usa il controllo periodico delle regole).
Uso: python3 sorgenti/family/moduli/carte/verifica_regole.py sorgenti/family/moduli/carte/regole.json family/moduli/carte-regole.json
Dice ✅ se i file sono uguali tra loro e scritti bene; altrimenti elenca gli errori ed esce con codice 1."""
import json, re, sys, datetime
def controlla(j):
    e = []; D = re.compile(r"^\d{4}-\d{2}-\d{2}$"); oggi = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    def data(x, dove, futura=False):
        if not isinstance(x, str) or not D.match(x): e.append(f"{dove}: data «{x}» non nel formato AAAA-MM-GG"); return
        try: datetime.date.fromisoformat(x)
        except ValueError: e.append(f"{dove}: data «{x}» inesistente"); return
        if not futura and x > oggi: e.append(f"{dove}: data «{x}» nel futuro")
    def testo(x, dove, minimo, massimo):
        if not isinstance(x, str) or not (minimo <= len(x) <= massimo): e.append(f"{dove}: testo di {len(x) if isinstance(x, str) else '?'} caratteri (da {minimo} a {massimo})")
        elif "<" in x or ">" in x or "http" in x: e.append(f"{dove}: niente simboli < > né indirizzi nel testo")
    if not isinstance(j, dict): return ["il file non è un oggetto"]
    data(j.get("testo"), "testo"); data(j.get("controllo"), "controllo")
    if isinstance(j.get("testo"), str) and isinstance(j.get("controllo"), str) and j["testo"] > j["controllo"]: e.append("il testo non può essere più recente del controllo")
    pr = j.get("prossime")
    if not isinstance(pr, list) or len(pr) > 6: e.append("prossime: serve un elenco (al massimo 6)")
    else:
        for k, p in enumerate(pr):
            if not isinstance(p, list) or len(p) != 2: e.append(f"prossime[{k}]: servono data e descrizione"); continue
            data(p[0], f"prossime[{k}]", True); testo(p[1], f"prossime[{k}]", 8, 140)
    nv = j.get("novita")
    if not isinstance(nv, list) or not (1 <= len(nv) <= 40): return e + ["novita: serve un elenco da 1 a 40 voci"]
    ids = set(); prima = "9999-99-99"
    for k, x in enumerate(nv):
        dove = f"novita[{k}]"
        if not isinstance(x, dict): e.append(dove + ": non è un oggetto"); continue
        if set(x) - {"id", "dal", "t", "s", "x", "n", "v"}: e.append(dove + ": campi in più: " + ", ".join(sorted(set(x) - {"id", "dal", "t", "s", "x", "n", "v"})))
        if not isinstance(x.get("id"), str) or not re.match(r"^[a-z0-9]{2,16}$", x["id"]): e.append(dove + ": id solo lettere minuscole e cifre (2-16)")
        elif x["id"] in ids: e.append(dove + f": id «{x['id']}» ripetuto")
        else: ids.add(x["id"])
        data(x.get("dal"), dove + ".dal", True)
        if isinstance(x.get("dal"), str):
            if x["dal"] > prima: e.append(dove + ": le novità vanno dalla più recente alla più vecchia")
            prima = x["dal"]
        testo(x.get("t"), dove + ".t", 8, 80); testo(x.get("s"), dove + ".s", 40, 420); testo(x.get("x"), dove + ".x", 40, 700)
        if ("n" in x) != ("v" in x): e.append(dove + ": «n» e «v» vanno insieme (o nessuno dei due)")
        if "n" in x: testo(x["n"], dove + ".n", 6, 60); testo(x.get("v"), dove + ".v", 6, 60)
    return e
def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    testi = []; male = 0
    for f in sys.argv[1:]:
        try: t = open(f, encoding="utf-8").read(); j = json.loads(t)
        except Exception as x: print(f"❌ {f}: {x}"); male = 1; continue
        testi.append(t); er = controlla(j)
        for x in er: print(f"❌ {f}: {x}")
        male = male or bool(er)
    if len(set(testi)) > 1: print("❌ i file non sono uguali tra loro"); male = 1
    print("❌ non pubblicare" if male else f"✅ regole a posto ({len(sys.argv) - 1} file)"); sys.exit(1 if male else 0)
main()
