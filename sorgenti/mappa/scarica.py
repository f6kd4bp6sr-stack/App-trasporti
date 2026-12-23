#!/usr/bin/env python3
"""I dati grezzi della mappa, al massimo dettaglio: tutto quello che Overture Maps ha dentro la zona (Torino, la prima cintura e la fascia
lungo la ferrovia fino a Caluso). Scrive una cartella con un file .parquet per tema (a pezzi piccoli, per stare in un ramo della repository)
e riassunto.json con i conti. Da quella cartella la mappa si costruisce con sorgenti/mappa/costruisci.py <cartella>.

Lo lancia GitHub (Actions → «Mappa: scarica i dati» → Run workflow): i dati finiscono nel ramo «mappa-grezzi». Si può lanciare anche a mano:
    python3 sorgenti/mappa/scarica.py <cartella> [tema ...]         (serve la rete verso overturemaps-us-west-2.s3.amazonaws.com)
Servono: pip install pyarrow fsspec aiohttp.

Temi: seg strade e ferrovie · acqua · uso (parchi, cimiteri, scuole, piazze…) · terra (boschi, prati) · infra (stazioni, ponti…) ·
div comuni e quartieri · confini (i loro contorni) · luoghi (negozi, scuole, chiese…) · edifici · civici (numeri civici).
Fonte: Overture Maps Foundation, overturemaps.org. Strade, acque, uso del suolo e gran parte degli edifici vengono da OpenStreetMap
(© OpenStreetMap contributors, licenza ODbL); in riassunto.json c'è, tema per tema, da quali raccolte arrivano le righe."""
import collections, datetime, json, os, pathlib, re, sys, time, urllib.request

S3 = "https://overturemaps-us-west-2.s3.amazonaws.com/"
# le stesse zone di costruisci.py
ZONE = [(7.46, 44.90, 7.845, 45.20), (7.74, 45.12, 7.95, 45.33)]
ZONA = (min(z[0] for z in ZONE), min(z[1] for z in ZONE), max(z[2] for z in ZONE), max(z[3] for z in ZONE))
TEMI = [("transportation", "segment", "seg"), ("base", "water", "acqua"), ("base", "land_use", "uso"), ("base", "land", "terra"),
        ("base", "infrastructure", "infra"), ("divisions", "division", "div"), ("divisions", "division_area", "confini"),
        ("places", "place", "luoghi"), ("buildings", "building", "edifici"), ("addresses", "address", "civici")]
# le colonne che servono (quelle che il tema non ha si saltano); «names» diventa «nome», «categories» diventa «cat» e «cat2»
COLONNE = ["id", "subtype", "class", "subclass", "names", "bbox", "geometry", "categories", "basic_category", "taxonomy", "confidence", "population",
           "height", "num_floors", "is_underground", "number", "street", "unit", "postcode", "road_flags", "rail_flags", "sources"]
PEZZO = 30 * 2 ** 20  # un file non supera i 30 MB circa: GitHub avvisa sopra i 50 e rifiuta sopra i 100


def leggi(url, tentativi=4):
    for k in range(tentativi):
        try: return urllib.request.urlopen(url, timeout=90).read().decode()
        except Exception as e:
            if k == tentativi - 1: raise
            print("  riprovo", url[-60:], type(e).__name__, flush=True); time.sleep(5 * (k + 1))


def elenco(pref):
    out, tok = [], ""
    while True:
        x = leggi(S3 + "?list-type=2&prefix=" + pref + ("&continuation-token=" + urllib.request.quote(tok, safe="") if tok else ""))
        out += re.findall(r"<Key>([^<]+)</Key>", x); m = re.search(r"<NextContinuationToken>([^<]+)<", x)
        if not m: return [k for k in out if k.endswith(".parquet")]
        tok = m.group(1)


def campo(col, nome):
    """un campo di una colonna a struttura (None se la colonna non è una struttura o non ha quel campo)"""
    import pyarrow as pa, pyarrow.compute as pc
    t = col.type
    if not pa.types.is_struct(t) or t.get_field_index(nome) < 0: return None
    return pc.struct_field(col, nome)


def piatta(tb):
    """toglie quello che non serve a disegnare: di «names» resta il nome principale, di «categories» la categoria e le alternative,
    di «sources» solo il conto per raccolta (finisce nel riassunto), «bbox» serve solo a scegliere le righe"""
    import pyarrow as pa
    fonti = collections.Counter()
    if "sources" in tb.column_names:
        try:
            for s in tb["sources"].to_pylist():
                for d in sorted({(x or {}).get("dataset") or "?" for x in (s or [])}) or ["?"]: fonti[d] += 1
        except Exception as e: fonti["(non letto: %s)" % type(e).__name__] += tb.num_rows
        tb = tb.drop_columns(["sources"])
    if "names" in tb.column_names:
        n = campo(tb["names"].combine_chunks(), "primary")
        tb = tb.drop_columns(["names"])
        if n is not None: tb = tb.append_column("nome", n)
    if "categories" in tb.column_names:
        c = tb["categories"].combine_chunks(); a, b = campo(c, "primary"), campo(c, "alternate")
        tb = tb.drop_columns(["categories"])
        if a is not None: tb = tb.append_column("cat", a)
        if b is not None: tb = tb.append_column("cat2", b)
    for k in ("road_flags", "rail_flags"):  # elenchi di strutture: restano solo i nomi dei segni (galleria, ponte…), in una scritta
        if k in tb.column_names:
            try: v = [",".join(sorted({f for x in (r or []) for f in ((x or {}).get("values") or [])})) or None for r in tb[k].to_pylist()]
            except Exception: v = [None] * tb.num_rows
            tb = tb.drop_columns([k]).append_column(k, pa.array(v, pa.string()))
    if "bbox" in tb.column_names: tb = tb.drop_columns(["bbox"])
    return tb, fonti


def scarica_tema(rel, tema, tipo, nome, dove):
    import fsspec, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
    fs = fsspec.filesystem("https", client_kwargs={"trust_env": True}); B = ZONA; t0 = time.time()
    chiavi = elenco(f"{rel}theme={tema}/type={tipo}/"); tabs, fonti, letti, ciechi = [], collections.Counter(), 0, 0
    if not chiavi: print(f"{nome}: in {rel} non c'è theme={tema}/type={tipo}", flush=True); return {"righe": 0, "file": [], "manca": True}
    for n, k in enumerate(chiavi):
        for giro in range(4):
            try:
                with fs.open(S3 + k, block_size=2 ** 20, cache_type="readahead") as f:
                    pf = pq.ParquetFile(f); md = pf.metadata
                    nomi = [md.schema.column(i).path for i in range(md.num_columns)]
                    if not all(c in nomi for c in ("bbox.xmin", "bbox.xmax", "bbox.ymin", "bbox.ymax")): raise SystemExit(f"{k}: senza le colonne bbox")
                    ix = {c: nomi.index(c) for c in ("bbox.xmin", "bbox.xmax", "bbox.ymin", "bbox.ymax")}; rg = []
                    for g in range(md.num_row_groups):
                        s = {c: md.row_group(g).column(i).statistics for c, i in ix.items()}
                        if any(v is None or not v.has_min_max for v in s.values()):
                            # senza i limiti scritti non si sa se il gruppo tocca la zona: lo si legge solo nei temi piccoli (in quelli grandi vorrebbe dire scaricare il mondo)
                            if len(chiavi) <= 20: rg.append(g)
                            else: ciechi += 1
                        elif s["bbox.xmin"].min < B[2] and s["bbox.xmax"].max > B[0] and s["bbox.ymin"].min < B[3] and s["bbox.ymax"].max > B[1]: rg.append(g)
                    if rg:
                        tb = pf.read_row_groups(rg, columns=[c for c in COLONNE if c in pf.schema_arrow.names]); bb = tb["bbox"].combine_chunks()
                        x0, x1, y0, y1 = (pc.struct_field(bb, c) for c in ("xmin", "xmax", "ymin", "ymax")); dentro = None
                        for z in ZONE:  # dentro almeno una delle due zone
                            m = pc.and_(pc.and_(pc.less(x0, z[2]), pc.greater(x1, z[0])), pc.and_(pc.less(y0, z[3]), pc.greater(y1, z[1])))
                            dentro = m if dentro is None else pc.or_(dentro, m)
                        tb = tb.filter(dentro); letti += 1
                        if tb.num_rows:
                            tb, fo = piatta(tb); fonti.update(fo); tabs.append(tb)
                break
            except SystemExit: raise
            except Exception as e:
                if giro == 3: raise
                print(f"  {nome}: riprovo il file {n + 1} ({type(e).__name__}: {str(e)[:80]})", flush=True); time.sleep(8 * (giro + 1))
        if (n + 1) % 25 == 0: print(f"  {nome}: guardati {n + 1} file su {len(chiavi)}, righe finora {sum(t.num_rows for t in tabs)}", flush=True)
    if not tabs: print(f"{nome}: nessuna riga nella zona ({len(chiavi)} file guardati)", flush=True); return {"righe": 0, "file": [], "guardati": len(chiavi)}
    tutto = pa.concat_tables(tabs, promote_options="default"); righe = tutto.num_rows
    # a pezzi: prima si prova intero, poi lo si divide finché ogni pezzo sta nel limite
    parti, scritti = 1, []
    while True:
        for p in dove.glob(f"{nome}*.parquet"): p.unlink()
        scritti = []; passo = -(-righe // parti)
        for i in range(parti):
            p = dove / (f"{nome}.parquet" if parti == 1 else f"{nome}-{i + 1:02d}.parquet")
            pq.write_table(tutto.slice(i * passo, passo), p, compression="zstd", compression_level=15); scritti.append(p)
        if max(p.stat().st_size for p in scritti) <= PEZZO or parti >= 64: break
        parti = max(parti + 1, -(-sum(p.stat().st_size for p in scritti) // int(PEZZO * 0.85)))
    r = {"righe": righe, "file": {p.name: p.stat().st_size for p in scritti}, "colonne": tutto.column_names, "guardati": len(chiavi), "aperti": letti,
         "fonti": dict(fonti.most_common()), "secondi": round(time.time() - t0)}
    if ciechi: r["gruppi_saltati_senza_limiti"] = ciechi; print(f"  {nome}: ATTENZIONE, {ciechi} gruppi di righe senza limiti scritti non sono stati letti", flush=True)
    print(f"{nome}: {righe} righe in {len(scritti)} file, {sum(r['file'].values()) / 2 ** 20:.1f} MB ({len(chiavi)} file guardati, {letti} aperti, {r['secondi']} s); fonti {r['fonti']}", flush=True)
    return r


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args: raise SystemExit(__doc__)
    dove = pathlib.Path(args[0]); dove.mkdir(parents=True, exist_ok=True); voluti = set(args[1:])
    x = leggi(S3 + "?prefix=release/&delimiter=/"); rel = sorted(re.findall(r"<Prefix>(release/[^<]+/)</Prefix>", x))[-1]; print("Overture", rel, "zona", ZONA, flush=True)
    ris = {"overture": rel.strip("/").split("/")[-1], "quando": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "zone": ZONE, "temi": {}}
    if voluti and (dove / "riassunto.json").exists():  # solo qualche tema: degli altri resta scritto quello che c'era
        try: ris["temi"] = json.loads((dove / "riassunto.json").read_text(encoding="utf-8")).get("temi", {})
        except Exception: pass
    sconosciuti = voluti - {n for _, _, n in TEMI}
    if sconosciuti: raise SystemExit("temi che non conosco: " + ", ".join(sorted(sconosciuti)))
    rotti = []
    for tema, tipo, nome in TEMI:
        if voluti and nome not in voluti: continue
        try: ris["temi"][nome] = scarica_tema(rel, tema, tipo, nome, dove)
        except Exception as e:  # un tema che non si riesce a leggere non ferma gli altri: lo si vede nel riassunto e il lavoro finisce in errore
            print(f"{nome}: NON RIUSCITO ({type(e).__name__}: {str(e)[:300]})", flush=True); ris["temi"][nome] = {"righe": 0, "file": [], "errore": f"{type(e).__name__}: {str(e)[:300]}"}; rotti.append(nome)
    (dove / "riassunto.json").write_text(json.dumps(ris, ensure_ascii=False, indent=1), encoding="utf-8")
    (dove / "LEGGIMI.md").write_text(
        "# Dati grezzi della mappa di Family e Muoviti\n\n"
        f"Estratto di Overture Maps ({ris['overture']}) per Torino, la prima cintura e la fascia fino a Caluso, scaricato il {ris['quando'][:10]} da\n"
        "`sorgenti/mappa/scarica.py` (lavoro «Mappa: scarica i dati»). Serve solo a costruire la mappa: le app non leggono questo ramo.\n\n"
        "Fonte: Overture Maps Foundation, overturemaps.org. Strade, acque, uso del suolo e gran parte degli edifici vengono da OpenStreetMap:\n"
        "© OpenStreetMap contributors, licenza ODbL (opendatacommons.org/licenses/odbl). Le altre raccolte usate, tema per tema, sono in\n"
        "`riassunto.json` (voce «fonti»); le loro licenze sono elencate su docs.overturemaps.org/attribution.\n", encoding="utf-8")
    tot = sum(sum(t["file"].values()) for t in ris["temi"].values() if t.get("file"))
    righe = ["| tema | righe | MB | file |", "|---|---:|---:|---:|"] + [f"| {n} | {t['righe']} | {sum(t['file'].values()) / 2 ** 20:.1f} | {len(t['file'])} |" if t.get("file") else f"| {n} | {t.get('errore') or 'niente'} | | |" for n, t in ris["temi"].items()]
    testo = f"## Dati della mappa: Overture {ris['overture']}\n\n" + "\n".join(righe) + f"\n\nIn tutto {tot / 2 ** 20:.1f} MB.\n"
    print(testo, flush=True)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f: f.write(testo)
    if rotti: raise SystemExit("temi non riusciti: " + ", ".join(rotti))


if __name__ == "__main__": main()
