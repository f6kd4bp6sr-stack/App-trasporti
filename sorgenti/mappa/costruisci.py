#!/usr/bin/env python3
"""La mappa di Torino per Family e Muoviti: tutte le vie con i nomi, fiumi, parchi e ferrovie, a riquadri da 2 km.
Dati: Overture Maps (strade, acque, uso del suolo), che derivano da OpenStreetMap: © OpenStreetMap contributors, licenza ODbL.
Scrive muoviti/mappa/:
  indice.json   { v, o: [lat, lon], u, km, celle: ["i_j", …], classi }   (v = versione dei dati: cambia e i telefoni riscaricano)
  citta.json    tutta l'area in un file solo, solo strade principali, fiumi e parchi grandi: per la vista da lontano
  i_j.json      un riquadro da 2 km: { c: [classi], n: [nomi], s: [[classe, nome, x0, y0, dx, dy, …]], e: [[nome, x, y, angolo, lunghezza]] }
Coordinate in unità da «u» metri dall'origine «o» (x verso est, y verso nord); il primo punto intero, poi le differenze.
«e» sono le scritte: dove mettere il nome di una via, con che inclinazione e quanta via c'è per farcelo stare (calcolato qui, sulla via
intera, perché nei dati le vie sono spezzate a ogni incrocio).
Classi: le strade col loro tipo (primary, residential, …), «f» ferrovia e tram, «acqua» e «parco» (aree), «rio» (corso d'acqua a linea).
«serv» strade di servizio, «sent» vialetti e passaggi a piedi. «p» nei riquadri sono i luoghi: [tipo, nome, x, y, (peso)] con tipo
T stazione, M metro, H ospedale, U università, S stadio, P parco, C comune (peso = abitanti), Q quartiere.
Uso: python3 sorgenti/mappa/costruisci.py [cartella con seg.parquet, acqua.parquet, uso.parquet]
  senza cartella scarica i dati da Overture (serve la rete verso overturemaps-us-west-2.s3.amazonaws.com) nella cartella temporanea.
Servono: pip install pyarrow shapely fsspec aiohttp. Si lancia a mano quando si vuole rinfrescare la mappa (le vie cambiano di rado)."""
import collections, datetime, json, math, pathlib, re, shutil, sys, tempfile, urllib.request
R = pathlib.Path(__file__).resolve().parents[2]
OUT = R / "muoviti" / "mappa"
O = (45.07, 7.68); U = 2; KM = 2
# le zone coperte: Torino con la prima cintura (da Rivoli a Settimo, da Caselle a Vinovo) e la fascia lungo la ferrovia fino a Caluso
ZONE = [(7.46, 44.90, 7.845, 45.20), (7.74, 45.12, 7.95, 45.33)]
ZONA = (min(z[0] for z in ZONE), min(z[1] for z in ZONE), max(z[2] for z in ZONE), max(z[3] for z in ZONE))
KX = 111320 * math.cos(math.radians(O[0])); KY = 110540
S3 = "https://overturemaps-us-west-2.s3.amazonaws.com/"
PRINC = {"motorway", "trunk", "primary", "secondary", "tertiary"}
VIE = PRINC | {"residential", "unclassified", "living_street", "pedestrian"}
SENTIERI = {"footway", "path", "steps", "cycleway", "track"}  # classe «sent» (vialetti e passaggi a piedi); «service» → «serv» (cortili, controviali, parcheggi)

def scarica(dove):
    """Le righe di Overture dentro la zona, lette a pezzi (solo i gruppi di righe che la toccano)."""
    import fsspec, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
    x = urllib.request.urlopen(S3 + "?prefix=release/&delimiter=/", timeout=60).read().decode()
    rel = sorted(re.findall(r"<Prefix>(release/[^<]+/)</Prefix>", x))[-1]; print("Overture", rel)
    fs = fsspec.filesystem("https", client_kwargs={"trust_env": True}); B = ZONA
    def elenco(pref):
        out, tok = [], ""
        while True:
            x = urllib.request.urlopen(S3 + "?list-type=2&prefix=" + pref + ("&continuation-token=" + urllib.request.quote(tok, safe="") if tok else ""), timeout=60).read().decode()
            out += re.findall(r"<Key>([^<]+)</Key>", x); m = re.search(r"<NextContinuationToken>([^<]+)<", x)
            if not m: return out
            tok = m.group(1)
    for tema, tipo, nome in (("transportation", "segment", "seg"), ("base", "water", "acqua"), ("base", "land_use", "uso"), ("base", "infrastructure", "infra"), ("divisions", "division", "div"), ("places", "place", "luoghi")):
        if (dove / f"{nome}.parquet").exists(): continue
        tabs = []
        for k in elenco(f"{rel}theme={tema}/type={tipo}/"):
            f = fs.open(S3 + k, block_size=2 ** 20, cache_type="readahead"); pf = pq.ParquetFile(f); md = pf.metadata
            nomi = [md.schema.column(i).path for i in range(md.num_columns)]; ix = {n: nomi.index(n) for n in ("bbox.xmin", "bbox.xmax", "bbox.ymin", "bbox.ymax")}
            rg = []
            for g in range(md.num_row_groups):
                s = {n: md.row_group(g).column(i).statistics for n, i in ix.items()}
                if any(v is None or not v.has_min_max for v in s.values()) or (s["bbox.xmin"].min < B[2] and s["bbox.xmax"].max > B[0] and s["bbox.ymin"].min < B[3] and s["bbox.ymax"].max > B[1]): rg.append(g)
            if rg:
                tb = pf.read_row_groups(rg, columns=[c for c in ("id", "subtype", "class", "names", "bbox", "geometry", "categories", "confidence", "population") if c in pf.schema_arrow.names]); bb = tb["bbox"].combine_chunks()
                tb = tb.filter(pc.and_(pc.and_(pc.less(pc.struct_field(bb, "xmin"), B[2]), pc.greater(pc.struct_field(bb, "xmax"), B[0])), pc.and_(pc.less(pc.struct_field(bb, "ymin"), B[3]), pc.greater(pc.struct_field(bb, "ymax"), B[1]))))
                if tb.num_rows: tabs.append(tb)
            f.close()
        pq.write_table(pa.concat_tables(tabs, promote_options="default"), dove / f"{nome}.parquet"); print(nome, sum(t.num_rows for t in tabs))

def main():
    import pyarrow.parquet as pq, shapely
    from shapely import wkb, box
    from shapely.ops import linemerge, unary_union
    if len(sys.argv) > 1: dati = pathlib.Path(sys.argv[1]); dati.mkdir(parents=True, exist_ok=True)
    else: dati = pathlib.Path(tempfile.mkdtemp(prefix="mappa-"))
    scarica(dati)
    if "--solo-dati" in sys.argv: return
    metri = lambda g: shapely.transform(g, lambda c: (c - [O[1], O[0]]) * [KX, KY])
    AREA = unary_union([box((z[0] - O[1]) * KX, (z[1] - O[0]) * KY, (z[2] - O[1]) * KX, (z[3] - O[0]) * KY) for z in ZONE])
    nome = lambda r: ((r["names"] or {}).get("primary") or "").strip()
    def parti(g):
        if g.is_empty: return []
        t = g.geom_type
        if t == "LineString": return [list(g.coords)]
        if t == "Polygon": return [list(g.exterior.coords)]
        if t in ("MultiLineString", "MultiPolygon", "GeometryCollection"): return [p for x in g.geoms for p in parti(x)]
        return []
    def cod(pts):
        out, p = [], None
        for x, y in pts:
            q = (round(x / U), round(y / U))
            if p is None: out += [q[0], q[1]]
            elif q != p: out += [q[0] - p[0], q[1] - p[1]]
            p = q
        return out if len(out) >= 4 else None
    vie, aree = [], []  # (classe, nome, geometria in metri)
    for r in pq.read_table(dati / "seg.parquet").to_pylist():
        strada = r["subtype"] == "road" and r["class"] in VIE; minore = r["subtype"] == "road" and (r["class"] == "service" or r["class"] in SENTIERI)
        if not (strada or minore or (r["subtype"] == "rail" and r["class"] in ("standard_gauge", "tram"))): continue
        g = metri(wkb.loads(r["geometry"]))
        if minore and g.length < 12: continue
        g = g.simplify(4 if minore else 3).intersection(AREA)
        if not g.is_empty: vie.append((r["class"] if strada else ("serv" if r["class"] == "service" else "sent") if minore else "f", nome(r) if strada else "", g))
    for r in pq.read_table(dati / "acqua.parquet").to_pylist():
        if not (r["subtype"] in ("river", "lake", "water", "reservoir") or (r["subtype"] == "canal" and r["class"] == "canal")): continue
        g = metri(wkb.loads(r["geometry"])); area = g.geom_type in ("Polygon", "MultiPolygon")
        if area and g.area < 2000: continue
        g = (g.simplify(5).buffer(0) if area else g.simplify(5)).intersection(AREA)
        if not g.is_empty: aree.append(("acqua" if area else "rio", "", g))
    # i luoghi di riferimento: (tipo, nome, x, y, peso). T stazione, M metro, A aeroporto, H ospedale, U università, S stadio, P parco, C comune, Q quartiere
    luoghi = []
    def luogo(t, n, g, peso=0):
        n = (n or "").strip()
        if not n or n == "None" or len(n) > 42: return
        q = g if g.geom_type == "Point" else g.representative_point()
        if not AREA.contains(q): return
        if any(a[0] == t and (a[1] == n or t in "HU") and math.hypot(a[2] - q.x, a[3] - q.y) < (250 if t in "HU" else 400) for a in luoghi): return
        luoghi.append((t, n, q.x, q.y, peso))
    for r in pq.read_table(dati / "infra.parquet", columns=["subtype", "class", "names", "geometry"]).to_pylist():
        t = {"railway_station": "T", "railway_halt": "T", "subway_station": "M", "airport": "A"}.get(r["class"])
        if t == "A" and "eroporto" not in nome(r): continue
        if t: luogo(t, re.sub(r"^Torino (?=Porta|Lingotto|Stura|Dora|Grosseto|Rebaudengo)", "", nome(r)), metri(wkb.loads(r["geometry"])))
    for r in sorted(pq.read_table(dati / "div.parquet", columns=["subtype", "names", "population", "geometry"]).to_pylist(), key=lambda r: -(r.get("population") or 0)):
        if r["subtype"] == "locality" and (r.get("population") or 0) >= 1000: luogo("C", nome(r), metri(wkb.loads(r["geometry"])), r["population"])
        elif r["subtype"] in ("macrohood", "neighborhood") and not nome(r).startswith("Circoscrizione"): luogo("Q", nome(r), metri(wkb.loads(r["geometry"])), 1 if r["subtype"] == "macrohood" else 0)
    for r in pq.read_table(dati / "uso.parquet").to_pylist():
        t = {"hospital": "H", "university": "U", "stadium": "S", "park": "P"}.get(r["class"])
        if t and nome(r):
            g = metri(wkb.loads(r["geometry"]))
            if g.geom_type in ("Polygon", "MultiPolygon") and g.area >= {"H": 4000, "U": 6000, "S": 8000, "P": 25000}[t]: luogo(t, nome(r), g, round(g.area))
        if r["class"] not in ("park", "cemetery"): continue
        g = metri(wkb.loads(r["geometry"]))
        if g.area < 3000: continue
        g = g.simplify(5).buffer(0).intersection(AREA)
        if not g.is_empty: aree.append(("parco", "", g))
    # le scritte: ogni via intera (i suoi pezzi riuniti), un punto ogni 350 m circa, con l'inclinazione lì e la lunghezza del tratto
    per_nome = collections.defaultdict(list)
    for c, n, g in vie:
        if n: per_nome[n].append((c, g))
    scritte = []  # (nome, x, y, angolo, lunghezza, principale)
    for n, pezzi in per_nome.items():
        u = unary_union([g for _, g in pezzi]); u = linemerge(u) if u.geom_type == "MultiLineString" else u
        princ = any(c in PRINC for c, _ in pezzi)
        for l in ([u] if u.geom_type == "LineString" else list(getattr(u, "geoms", []))):
            if l.geom_type != "LineString" or l.length < 60: continue
            k = max(1, round(l.length / 350)); passo = l.length / k
            for i in range(k):
                d = (i + .5) * passo; a, b = l.interpolate(max(0, d - 25)), l.interpolate(min(l.length, d + 25)); p = l.interpolate(d)
                # quanta via quasi dritta c'è intorno al punto: finché resta entro 12 m dalla retta
                ang = math.atan2(b.y - a.y, b.x - a.x); lun = 50
                for mezzo in (40, 60, 90, 130, 180):
                    if d - mezzo < 0 or d + mezzo > l.length: break
                    q1, q2 = l.interpolate(d - mezzo), l.interpolate(d + mezzo)
                    scarto = max(abs((q.x - p.x) * math.sin(ang) - (q.y - p.y) * math.cos(ang)) for q in (q1, q2))
                    if scarto > 12: break
                    lun = 2 * mezzo
                scritte.append((n, p.x, p.y, round(math.degrees(ang)), min(lun, round(l.length)), princ))
    def pacco(lista, etichette=(), posti=()):
        nomi, ni, cl, ci, out = [], {}, [], {}, []
        def idx(tab, lista_, v):
            if v not in tab: tab[v] = len(lista_); lista_.append(v)
            return tab[v]
        for c, n, g in lista:
            for p in parti(g):
                k = cod(p)
                if k: out.append([idx(ci, cl, c), idx(ni, nomi, n)] + k)
        e = [[idx(ni, nomi, n), round(x / U), round(y / U), a, l] + ([1] if pr else []) for n, x, y, a, l, pr in etichette]
        d = {"c": cl, "n": nomi, "s": out, "e": e}
        if posti: d["p"] = [[t, n, round(x / U), round(y / U)] + ([w] if t in "CQ" and w else []) for t, n, x, y, w in posti]
        return d
    lato = KM * 1000; celle = collections.defaultdict(list)
    for c, n, g in aree + vie:
        a, b, cc, d = g.bounds
        for i in range(int(a // lato), int(cc // lato) + 1):
            for j in range(int(b // lato), int(d // lato) + 1):
                x = g if (int(a // lato) == int(cc // lato) and int(b // lato) == int(d // lato)) else g.intersection(box(i * lato, j * lato, (i + 1) * lato, (j + 1) * lato))
                if not x.is_empty: celle[(i, j)].append((c, n, x))
    etic = collections.defaultdict(list)
    for s in scritte: etic[(int(s[1] // lato), int(s[2] // lato))].append(s)
    posti = collections.defaultdict(list)
    for l in luoghi:
        k = (int(l[2] // lato), int(l[3] // lato)); posti[k].append(l)
        if k not in celle: celle[k] = []
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir(parents=True); scrivi = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    tot = 0
    for (i, j), lista in sorted(celle.items()):
        scrivi(OUT / f"{i}_{j}.json", pacco(lista, etic.get((i, j), ()), posti.get((i, j), ()))); tot += (OUT / f"{i}_{j}.json").stat().st_size
    # la città da lontano: strade principali più semplici, acque e parchi grandi
    grandi = {}
    for c, n, g in vie:
        if c in PRINC: grandi.setdefault("primary" if c in ("motorway", "trunk", "primary") else "secondary", []).append(g)
    lontano = [(c, "", (linemerge(u) if (u := unary_union(gg)).geom_type == "MultiLineString" else u).simplify(20)) for c, gg in grandi.items()] + [(c, "", g.simplify(20)) for c, n, g in aree if c != "rio" and g.area > (15000 if c == "acqua" else 40000)]
    scrivi(OUT / "citta.json", pacco([x for x in lontano if not x[2].is_empty], (), [l for l in luoghi if l[0] == "C" and l[4] >= 2500]))
    scrivi(OUT / "indice.json", {"v": datetime.date.today().isoformat(), "o": list(O), "u": U, "km": KM, "celle": [f"{i}_{j}" for i, j in sorted(celle)],
        "luoghi": collections.Counter(l[0] for l in luoghi), "zona": [round((ZONA[0] - O[1]) * KX), round((ZONA[1] - O[0]) * KY), round((ZONA[2] - O[1]) * KX), round((ZONA[3] - O[0]) * KY)],
        "fonte": "© OpenStreetMap contributors (ODbL), via Overture Maps"})
    print("luoghi", dict(collections.Counter(l[0] for l in luoghi)))
    print(f"{len(celle)} riquadri, {tot // 1024} KB; città {(OUT / 'citta.json').stat().st_size // 1024} KB; {len(scritte)} scritte, {len(per_nome)} vie con nome")

if __name__ == "__main__": main()
