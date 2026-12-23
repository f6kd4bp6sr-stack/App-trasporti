#!/usr/bin/env python3
"""La mappa di Torino per Family e Muoviti, al massimo dettaglio (23/12/2026), a strati separati perché l'app scarichi solo quello che serve.
Dati: la cartella scritta da sorgenti/mappa/scarica.py (Overture Maps: un .parquet per tema, colonne già «piatte»).
Uso:  python3 sorgenti/mappa/costruisci.py <cartella dei dati> [--solo i_j,i_j] [--uscita cartella]
      (tutta la zona: flock /tmp/prove.lock python3 sorgenti/mappa/costruisci.py /tmp/mappa/dati; --solo rifà pochi riquadri di base, per provare)
Servono: pip install pyarrow shapely numpy.

Scrive muoviti/mappa/ (coordinate in unità da «u» metri dall'origine «o», x verso est, y verso nord; primo punto intero, poi le differenze):
  indice.json   { v, o, u, km, celle, luoghi, zona, fonte, kd, strati: { d: [...], n: [...] }, scorta: [x0, y0, x1, y1] in metri: la parte che il telefono scarica da solo }
  citta.json    tutta l'area in un file solo (strade principali, fiumi, parchi e boschi grandi, comuni): la vista da lontano
  i_j.json      riquadro di base da 2 km: { c: [classi], n: [nomi], s: [[classe, nome, x0, y0, dx, dy, …]], e: [scritte], p: [luoghi] }
  d/I_J.json    riquadro di dettaglio da 1 km, u = 1 m: { u, ed: edifici uno per uno, ea: quelli alti (da 25 m), et: le torri (da 45 m),
                en: quelli di riferimento (hanno un nome e non sono case), bn: banchine di tram e treni, al: alberi, fi: filari, pt: { to, wc, sm, st, pn, bi, pb, fo, ba, ar statue e opere, bv belvedere } }
  n/I_J.json    numeri civici, 1 km, u = 1 m: { u, n: [[dx, dy, "12"], …] }
  pesi.json     quanto pesa ogni strato (grezzo e compresso), in tutto, per riquadro, in centro, e «una vista»

Classi di «s». Linee: le strade col loro tipo (motorway … residential, living_street, pedestrian), «serv» strade di servizio, «sent» vialetti e
sentieri, «cicl» ciclabili, «scale» scalinate, «f» ferrovia, «tram» binari del tram, «metro» il tracciato della metropolitana, «rio» fiumi, torrenti e canali, «fosso» fossi e scoli.
Aree (ogni anello è una voce; l'anello esterno gira in senso antiorario, i buchi in senso orario e seguono subito il loro esterno: si
riempiono con la regola «nonzero»; il primo punto non è ripetuto in fondo): «acqua», «parco», «bosco», «macchia», «prato», «campi», «sport»,
«cimitero», «scuola», «ospedale», «piazza», «industria», «commercio», «sosta», «cantiere», «isolato» (gli edifici fusi in blocchi), «noto» (gli
edifici di riferimento più grandi, uno per uno: stazioni, palazzi, chiese, ospedali, fabbriche).
Scritte «e»: [nome, x, y, angolo, lunghezza del tratto dritto (fino a 700 m), 1 se via principale].
Luoghi «p»: [tipo, nome, x, y, (peso)]. T stazione, M metro, A aeroporto, H ospedale, U università, S stadio, C comune (peso = abitanti),
Q quartiere (peso 2 grande, 1 medio; i piccoli senza peso), P parco (peso = superficie in m²); s scuola, i asilo, c chiesa o luogo di culto, m museo, t teatro, k cinema,
b biblioteca, g municipio o ufficio pubblico, o poste, f farmacia, x supermercato o alimentari, e mercato, n monumento o sito storico, z piazza,
w fiume o lago, d forze dell'ordine, v vigili del fuoco, j piscina o impianto sportivo, y centro commerciale, a statua o opera con un nome,
r edificio di riferimento senza un tipo suo (grattacieli, fabbriche, centri fiera: solo il nome).

Fonte: Overture Maps Foundation (overturemaps.org). Strade, acque, aree, alberi e gran parte degli edifici vengono da OpenStreetMap
(© OpenStreetMap contributors, ODbL); le altre raccolte e le loro licenze sono in FONTE, qui sotto, e nell'indice."""
import collections, datetime, gzip, json, math, pathlib, re, shutil, sys, time
import numpy as np

R = pathlib.Path(__file__).resolve().parents[2]
OUT = R / "muoviti" / "mappa"
O = (45.07, 7.68); U = 2; KM = 2; KD = 1; UD = 1
# le zone coperte: Torino con la prima cintura (da Rivoli a Settimo, da Caselle a Vinovo) e la fascia lungo la ferrovia fino a Caluso
ZONE = [(7.46, 44.90, 7.845, 45.20), (7.74, 45.12, 7.95, 45.33)]
KX = 111320 * math.cos(math.radians(O[0])); KY = 110540
ZM = [((z[0] - O[1]) * KX, (z[1] - O[0]) * KY, (z[2] - O[1]) * KX, (z[3] - O[0]) * KY) for z in ZONE]
PRINC = {"motorway", "trunk", "primary", "secondary", "tertiary"}
VIE = PRINC | {"residential", "unclassified", "living_street", "pedestrian"}
SENTIERI = {"footway", "path", "track"}
LINEE = ["motorway", "trunk", "primary", "secondary", "tertiary", "residential", "unclassified", "living_street", "pedestrian", "serv", "sent", "cicl", "scale", "f", "tram", "metro", "rio", "fosso"]
AREE = ["acqua", "parco", "bosco", "macchia", "prato", "campi", "sport", "cimitero", "scuola", "ospedale", "piazza", "industria", "commercio", "sosta", "cantiere", "isolato", "noto"]
# uso del suolo e terra → classe dell'area; superficie minima in m²
USO = {"park": "parco", "garden": "parco", "playground": "parco", "dog_park": "parco", "village_green": "parco",
       "cemetery": "cimitero", "grave_yard": "cimitero", "grass": "prato", "meadow": "prato", "flowerbed": "prato",
       "farmland": "campi", "orchard": "campi", "vineyard": "campi", "allotments": "campi", "greenhouse_horticulture": "campi", "farmyard": "campi", "plant_nursery": "campi", "animal_keeping": "campi",
       "pitch": "sport", "track": "sport", "recreation_ground": "sport", "stadium": "sport", "golf_course": "sport", "green": "sport", "tee": "sport", "bunker": "sport", "fairway": "sport", "driving_range": "sport",
       "school": "scuola", "kindergarten": "scuola", "university": "scuola", "college": "scuola", "education": "scuola", "schoolyard": "scuola",
       "hospital": "ospedale", "clinic": "ospedale", "pedestrian": "piazza", "plaza": "piazza", "industrial": "industria", "works": "industria",
       "retail": "commercio", "commercial": "commercio", "construction": "cantiere", "brownfield": "cantiere", "greenfield": "cantiere"}
TERRA = {"forest": "bosco", "wood": "bosco", "scrub": "macchia", "heath": "macchia", "shrub": "macchia", "shrubbery": "macchia", "grassland": "prato", "grass": "prato"}
MINIMA = {"parco": 300, "cimitero": 300, "prato": 200, "campi": 1000, "sport": 150, "scuola": 300, "ospedale": 300, "piazza": 100, "industria": 500, "commercio": 300, "cantiere": 500, "bosco": 500, "macchia": 500, "sosta": 300}
FINE = {"piazza", "sport", "scuola", "ospedale", "sosta", "commercio", "cimitero"}  # aree di città: semplificate a 3 m; le altre a 5
# i punti del riquadro di dettaglio: classe di «infra» → chiave
PUNTI = {"drinking_water": "to", "toilets": "wc", "traffic_signals": "sm", "crossing": "st", "bench": "pn", "bicycle_parking": "bi", "post_box": "pb", "fountain": "fo", "atm": "ba",
         "artwork": "ar", "viewpoint": "bv"}  # ar statue e opere d'arte, bv belvedere (23/12/2026, scelti da Marco)
# La scorta (23/12/2026, deciso da Marco): il centro e i quartieri attorno, che il telefono scarica da solo una volta, fino ai numeri civici; il resto della
# città e i comuni vicini si scaricano quando li si guarda. Un rettangolo in metri da O, sui bordi dei riquadri di base: 8 km di lato, 144 file, circa 1,4 MB.
SCORTA = (-4000, -4000, 4000, 4000)
# I riferimenti (23/12/2026, chiesto da Marco: «edifici grandi e statue devono fare da riferimento quando ci si orienta nella città»). Un edificio con
# un nome che non è una casa si disegna di un colore suo (dettaglio: «en»); da NOTO_BASE m² in su si vede già a media distanza (classe «noto» nei riquadri
# di base); da NOTO_NOME m² in su, o se è una torre, ha il nome sulla mappa anche se non ha un tipo suo (luogo «r»). Le statue e le opere con un nome
# sono luoghi «a» (quelle che si chiamano «Monumento a…» restano «n», visibili da più lontano); senza nome restano il punto «ar».
CASE = {"apartments", "residential", "house", "detached", "semidetached_house", "terrace", "garage", "garages", "roof", "dormitory", "farm", "warehouse", "service", "shed", "hut", "cabin",
        "bungalow", "static_caravan", "barn", "farm_auxiliary", "greenhouse", "stable", "sty", "cowshed", "carport", "allotment_house", "boathouse", "kiosk", "toilets", "transformer_tower", "parking"}
NOTO_BASE, NOTO_NOME = 1000, 2500
OPERA_GRANDE = re.compile(r"(Monumento|Statua|Obelisco|Fontana|Arco|Porta|Colonna)\b")
GENERICO = re.compile(r"(Campanile|Torre|Padiglione|Laboratori?|Edificio|Capannone|Palazzina|Blocco|Corpo|Fabbricato|Magazzino|Deposito|Scala|Lotto|Aule)(\s+\w{1,3})?$")  # «Padiglione 16», «Laboratori B1», «Campanile»: da soli non dicono niente
NON_STATUE = re.compile(r"(targa|finestra|meridiana|portone|resti|billboard|facciata|murales?|affresco|capitello|lavatoio|antico|aiuola|giardino|laboratorio|negozi|\d+ mosaici|ponte)\b", re.I)  # opere che non sono statue: restano un punto senza nome
ALTO, TORRE = 25, 45  # metri: da qui un edificio è «alto» (più scuro) e «torre» (ancora più scuro); i tetti e le tettoie (class roof) no
VECCHI = "TMAHUSPCQ"
# luoghi di Overture Places (solo con fiducia alta, e solo dove OpenStreetMap non dice niente): categoria → tipo
DA_PLACES = {"elementary_school": "s", "middle_school": "s", "high_school": "s", "preschool": "i", "day_care_preschool": "i",
             "museum": "m", "art_museum": "m", "history_museum": "m", "science_museum": "m", "modern_art_museum": "m", "contemporary_art_museum": "m", "photography_museum": "m", "decorative_arts_museum": "m", "computer_museum": "m", "community_museum": "m",
             "theatre_venue": "t", "movie_theater": "k", "library": "b", "town_hall": "g", "government_office": "g", "courthouse": "g", "post_office": "o", "pharmacy": "f",
             "grocery_store": "x", "organic_grocery_store": "x", "farmers_market": "e", "historic_site": "n", "monument": "n", "castle": "n", "police_station": "d", "fire_station": "v",
             "swimming_pool": "j", "stadium_arena": "j", "shopping_mall": "y"}
DA_PLACES.pop("historic_site"); DA_PLACES.pop("government_office")  # troppo rumore: palazzine, studi, uffici qualunque
FIDUCIA = {"x": 0.95, "m": 0.95, "y": 0.97, "n": 0.95}
# leggibilità prima di tutto («meglio pochi e sicuri»): un luogo di Overture Places entra solo se anche il nome dice che cos'è
FILTRO = {"s": r"\b(scuola|liceo|istituto|i\.?i\.?s\.?|i\.?t\.?[ceis]\.?|convitto|collegio)\b", "i": r"(asilo|nido|infanzia|materna)", "t": r"teatro", "k": r"\b(cinema|cinemas|multisala|cine teatro)\b", "b": r"bibliot",
          "o": r"post", "f": r"farmacia", "e": r"mercato", "d": r"\b(polizia|carabinieri|questura|commissariato|guardia di finanza|caserma)\b", "m": r"\b(museo|museum|pinacoteca|galleria|palazzo|fondazione|armeria|mole)\b",
          "c": r"\b(chiesa|parrocchia|basilica|santuario|duomo|cappella|cattedrale|tempio|sinagoga|moschea|abbazia)\b", "v": r"(vigili|fuoco)", "j": r"(piscin|pala|stadio|sport)", "n": r"\b(monumento|castello|statua)\b",
          "g": r"\b(municipio|comune|citt[àa] metropolitana|regione|tribunale|palazzo di giustizia|anagrafe|circoscrizione)\b", "y": r"\b(centro commerciale|shopping|galleria|parco commerciale|città commerciale|outlet|retail park|shopville|mondojuve)\b",
          # alimentari: solo supermercati (la parola, o il nome di una catena)
          "x": r"\b(supermercat\w*|ipermercat\w*|carrefour|conad|coop|ipercoop|crai|lidl|esselunga|pam|penny|eurospin|md|aldi|in's|borello|bennet|iper|unes|sigma|despar|eurospar|interspar|mercat[òo]|presto ?fresco|prestofresco|ekom|dpi[ùu]|todis|famila|basko|gigante|naturas[ìi]|simply)\b"}
FILTRO = {k: re.compile(v, re.I) for k, v in FILTRO.items()}
# gli edifici con un nome ma senza una classe utile (OpenStreetMap): il tipo si legge dall'inizio del nome
DA_NOME = [("t", r"Teatro\b"), ("m", r"(Museo|Pinacoteca)\b"), ("k", r"(Cinema|Multisala)\b"), ("b", r"Biblioteca\b"), ("g", r"(Municipio|Palazzo Civico|Palazzo Comunale|Palazzo di Città)\b"),
           ("c", r"(Chiesa|Basilica|Duomo|Santuario|Cappella|Parrocchia|Tempio|Sinagoga|Moschea|Abbazia)\b"), ("s", r"(Scuola|Liceo|Istituto)\b"), ("e", r"Mercato\b"), ("j", r"(Piscina|Palazzetto|Palasport|Stadio)\b"),
           ("n", r"(Palazzo|Palazzina|Villa|Castello|Torre|Mole|Reggia|Porta|Arco|Borgo Medievale|Monumento)\b")]
DA_NOME = [(t, re.compile(v)) for t, v in DA_NOME]
SENZA_TIPO = {"apartments", "residential", "house", "detached", "semidetached_house", "terrace", "industrial", "retail", "commercial", "office", "hotel", "warehouse", "garage", "garages", "roof", "kiosk", "dormitory", "farm", "greenhouse", "parking", "hut", "shed", "service"}
PIAZZA = re.compile(r"(Piazza|Piazzale|Piazzetta|Largo)\b")
RAGGIO_TIPO = {"m": 250, "n": 150, "t": 120, "y": 400, "a": 25}; RAGGIO_NOME = {"z": 400, "w": 900, "n": 600, "y": 500, "m": 300}
# le attribuzioni dovute (docs.overturemaps.org/attribution, letto il 23/12/2026): OpenStreetMap ODbL; Global ML Building Footprints di Microsoft ODbL;
# numeri civici ANNCSU, CC BY 4.0, distribuiti da OpenAddresses; Overture Places: Meta, Microsoft e altri CDLA Permissive 2.0, Foursquare Apache 2.0
CREDITO = "© OpenStreetMap · Overture Maps"  # la scritta corta nell'angolo della mappa; quella intera (FONTE) sta in Gestione → Dati
FONTE = ("© OpenStreetMap contributors (ODbL) · Overture Maps Foundation, overturemaps.org · edifici: anche Microsoft Global ML Building Footprints (ODbL) · "
         "numeri civici: ANNCSU (CC BY 4.0), distribuiti da OpenAddresses · alcuni luoghi: Overture Places (Meta, Microsoft e altri: CDLA Permissive 2.0; "
         "Foursquare: Apache 2.0, Copyright 2024 Foursquare Labs, Inc. All rights reserved.)")
PICCOLE = {"di", "del", "della", "dello", "dei", "degli", "delle", "da", "dal", "dalla", "e", "ed", "a", "al", "alla", "alle", "ai", "in", "per", "con", "su", "sul", "sulla", "la", "il", "lo", "le", "i", "gli", "un", "una"}


def bello(n):
    """un nome scritto tutto in maiuscolo nella fonte (succede nei luoghi di Overture) torna a iniziali maiuscole, ma solo se è chiaramente un
    nome a parole: almeno due parole fatte di lettere, almeno una di cinque lettere; le sigle corte (ASL, ITC) restano maiuscole. Altrimenti resta com'è."""
    if n != n.upper() or n == n.lower(): return n
    parole = n.split(" ")
    if len(parole) < 2 or not any(len(p) >= 5 for p in parole) or sum(1 for p in parole if re.fullmatch(r"[^\W\d_]+(['’.\-][^\W\d_]*)*", p)) < len(parole) - 1: return n
    def maiuscola(p): return p[:1].upper() + p[1:]
    out = []
    for k, p in enumerate(parole):
        q = p.lower()
        if any(ch.isdigit() for ch in p): out.append(p)
        elif k and q in PICCOLE: out.append(q)
        elif k and len(p) <= 3 and p.isalpha(): out.append(p)  # una sigla
        elif "'" in q or "’" in q:
            a, s, b = re.split(r"(['’])", q, maxsplit=1); out.append((a if k and a in ("d", "dell", "all", "sull", "nell", "l") else maiuscola(a)) + s + maiuscola(b))
        else: out.append("-".join(maiuscola(x) for x in q.split("-")))
    return " ".join(out)


def tabella(dati, tema, colonne):
    """un tema, anche a pezzi (tema.parquet oppure tema-01.parquet, tema-02.parquet …), con le sole colonne che servono"""
    import pyarrow as pa, pyarrow.parquet as pq
    ff = sorted(dati.glob(f"{tema}.parquet")) + sorted(dati.glob(f"{tema}-[0-9]*.parquet"))
    if not ff: raise SystemExit(f"nella cartella {dati} manca il tema «{tema}» (lo scrive sorgenti/mappa/scarica.py)")
    tabs = []
    for f in ff:
        ci = pq.read_schema(f).names; tabs.append(pq.read_table(f, columns=[c for c in colonne if c in ci]))
    return pa.concat_tables(tabs, promote_options="default")


def colonna(t, nome): return t[nome].to_pylist() if nome in t.column_names else [None] * t.num_rows


def main():
    import shapely
    from shapely import box
    from shapely.ops import linemerge
    t00 = time.time()
    args = sys.argv[1:]; solo = None; uscita = OUT
    if "--solo" in args: i = args.index("--solo"); solo = [tuple(int(v) for v in k.split("_")) for k in args[i + 1].split(",")]; del args[i:i + 2]
    if "--uscita" in args: i = args.index("--uscita"); uscita = pathlib.Path(args[i + 1]); del args[i:i + 2]
    if not args: raise SystemExit(__doc__)
    dati = pathlib.Path(args[0]); lato = KM * 1000; latod = KD * 1000; rap = lato // latod
    AREA = shapely.union_all([box(*z) for z in ZM])
    # con --solo si lavora solo sulla parte che serve (i riquadri chiesti più un margine, perché le scritte guardano la via intera)
    LIM = None
    if solo: LIM = (min(i for i, j in solo) * lato - 900, min(j for i, j in solo) * lato - 900, (max(i for i, j in solo) + 1) * lato + 900, (max(j for i, j in solo) + 1) * lato + 900)
    tempo = lambda cosa: print(f"  [{time.time() - t00:5.1f} s] {cosa}", flush=True)

    def geometrie(t):
        """le geometrie di una tabella in metri dall'origine, tagliate sulla zona (None quelle fuori)"""
        g = shapely.from_wkb(t["geometry"].combine_chunks().to_numpy(zero_copy_only=False))
        g = shapely.transform(g, lambda c: (c - [O[1], O[0]]) * [KX, KY])
        b = shapely.bounds(g); dentro = np.zeros(len(g), bool); tocca = np.zeros(len(g), bool)
        for x0, y0, x1, y1 in ZM:
            dentro |= (b[:, 0] >= x0) & (b[:, 2] <= x1) & (b[:, 1] >= y0) & (b[:, 3] <= y1)
            tocca |= (b[:, 0] < x1) & (b[:, 2] > x0) & (b[:, 1] < y1) & (b[:, 3] > y0)
        if LIM: tocca &= (b[:, 0] < LIM[2]) & (b[:, 2] > LIM[0]) & (b[:, 1] < LIM[3]) & (b[:, 3] > LIM[1])
        g[~tocca] = None; fuori = tocca & ~dentro
        if fuori.any(): g[fuori] = shapely.intersection(shapely.make_valid(g[fuori]), AREA)
        g[shapely.is_empty(g)] = None
        return g

    def parti(g, tipo):
        """i pezzi semplici di una geometria: linee («L») o poligoni («P»)"""
        if g is None or g.is_empty: return []
        t = g.geom_type
        if t == "LineString": return [g] if tipo == "L" else []
        if t == "Polygon": return [g] if tipo == "P" else []
        if t in ("MultiLineString", "MultiPolygon", "GeometryCollection"): return [p for x in g.geoms for p in parti(x, tipo)]
        return []

    def linea(pts, u):
        out, p = [], None
        for x, y in pts:
            q = (round(x / u), round(y / u))
            if p is None: out += [q[0], q[1]]
            elif q != p: out += [q[0] - p[0], q[1] - p[1]]
            p = q
        return out if len(out) >= 4 else None

    def anello(pts, u, senso):
        """un anello chiuso (senza ripetere il primo punto in fondo), girato nel senso voluto: +1 antiorario (esterno), −1 orario (buco)"""
        q, p = [], None
        for x, y in pts:
            v = (round(x / u), round(y / u))
            if v != p: q.append(v); p = v
        if len(q) > 1 and q[0] == q[-1]: q.pop()
        if len(q) < 3: return None
        a2 = 0
        for k in range(len(q)): a2 += q[k][0] * q[(k + 1) % len(q)][1] - q[(k + 1) % len(q)][0] * q[k][1]
        if a2 == 0: return None
        if (a2 > 0) != (senso > 0): q.reverse()
        out = [q[0][0], q[0][1]]
        for k in range(1, len(q)): out += [q[k][0] - q[k - 1][0], q[k][1] - q[k - 1][1]]
        return out

    def anelli(g, u):
        """gli anelli di un poligono (o di più poligoni): per ognuno l'esterno e subito dopo i suoi buchi"""
        out = []
        for p in parti(g, "P"):
            e = anello(p.exterior.coords, u, 1)
            if not e: continue
            out.append(e)
            for h in p.interiors:
                b = anello(h.coords, u, -1)
                if b: out.append(b)
        return out

    def valida(g):
        if g is not None and not g.is_valid: g = g.buffer(0)
        return g

    linee, aree = [], []  # (classe, nome, geometria in metri)
    conta = collections.Counter(); aparte = collections.defaultdict(list)  # strati che si vogliono pesare da soli (stanno dentro altri)

    # ---------- strade, ferrovie, tram ----------
    t = tabella(dati, "seg", ["subtype", "class", "subclass", "nome", "geometry"]); G = geometrie(t)
    st, cl, nm = colonna(t, "subtype"), colonna(t, "class"), colonna(t, "nome")
    scelte = []
    for k in range(len(G)):
        if G[k] is None: continue
        c = cl[k]
        if st[k] == "road":
            if c in VIE: scelte.append((k, c, (nm[k] or "").strip(), 3))
            elif c == "service": scelte.append((k, "serv", "", 4))
            elif c in SENTIERI: scelte.append((k, "sent", "", 4))
            elif c == "cycleway": scelte.append((k, "cicl", "", 4))
            elif c == "steps": scelte.append((k, "scale", "", 2))
            else: conta["strade lasciate fuori: " + str(c)] += 1
        elif st[k] == "rail":
            if c == "standard_gauge": scelte.append((k, "f", "", 3))
            elif c == "tram": scelte.append((k, "tram", "", 3))
            elif c == "subway": scelte.append((k, "metro", "", 3))  # il tracciato della metropolitana (23/12/2026, scelto da Marco): sotto terra, il disegno lo tratteggia
            else: conta["rotaie lasciate fuori: " + str(c)] += 1
    for tol in (2, 3, 4):
        ii = [k for k, c, n, tl in scelte if tl == tol]
        if ii: G[ii] = shapely.simplify(G[ii], tol)
    tenuta = None  # la metro: dove le due gallerie corrono affiancate se ne tiene una sola (due tratteggi vicini si riempiono a vicenda e sembrano una riga piena)
    for k in sorted((k for k, c, n, tol in scelte if c == "metro" and G[k] is not None and not G[k].is_empty), key=lambda k: -G[k].length):
        if tenuta is not None:
            G[k] = G[k].difference(tenuta.buffer(25))
            if G[k].is_empty or G[k].length < 30: conta["metro: tratti affiancati a un altro (tolti)"] += 1; G[k] = None; continue
        tenuta = G[k] if tenuta is None else tenuta.union(G[k])
    for k, c, n, tol in scelte:
        g = G[k]
        if g is None or g.is_empty: continue
        if c in ("serv", "sent", "cicl") and g.length < 12: continue
        if c == "scale" and g.length < 4: continue
        linee.append((c, n, g))
    del G; tempo(f"strade e rotaie: {len(linee)}")

    # ---------- acque ----------
    t = tabella(dati, "acqua", ["subtype", "class", "nome", "geometry"]); G = geometrie(t)
    st, cl, nm = colonna(t, "subtype"), colonna(t, "class"), colonna(t, "nome"); fiumi = []  # (nome, geometria) per i luoghi «w»
    for k in range(len(G)):
        g = G[k]
        if g is None: continue
        if g.geom_type in ("Polygon", "MultiPolygon"):
            if cl[k] == "swimming_pool": minima = 60
            elif st[k] == "pond": minima = 150
            elif st[k] in ("river", "lake", "water", "reservoir") or (st[k] == "canal" and cl[k] == "canal"): minima = 300
            else: conta["acque lasciate fuori: " + str(cl[k])] += 1; continue
            if g.area < minima: continue
            g = valida(g.simplify(2 if g.area < 2000 else 5))
            if not g.is_empty:
                aree.append(("acqua", "", g))
                if g.area < 2000: aparte["di cui: piscine, stagni e specchi d'acqua sotto i 2000 m² (prima non c'erano)"].append(g)
                if nm[k] and st[k] in ("lake", "water", "reservoir", "pond") and g.area >= 3000: fiumi.append((nm[k], g))
        elif st[k] in ("river", "stream") or (st[k] == "canal" and cl[k] == "canal"):
            g = g.simplify(5)
            if not g.is_empty:
                linee.append(("rio", "", g))
                if st[k] == "stream": aparte["di cui: torrenti e rii (prima non c'erano)"].append(g)
                if nm[k] and st[k] == "river": fiumi.append((nm[k], g))
        elif cl[k] in ("ditch", "drain"):
            g = g.simplify(5)
            if not g.is_empty and g.length >= 30: linee.append(("fosso", "", g))
        else: conta["acque lasciate fuori: " + str(cl[k])] += 1
    del G; tempo("acque")

    # ---------- i luoghi di riferimento ----------
    luoghi = []  # (tipo, nome, x, y, peso, fonte)
    griglia = collections.defaultdict(list)  # per non ripetere: cella da 200 m → luoghi lì
    def vicini(x, y, r):
        k = int(r // 200) + 1; cx, cy = int(x // 200), int(y // 200)
        for a in range(cx - k, cx + k + 1):
            for b in range(cy - k, cy + k + 1):
                for l in griglia.get((a, b), ()):
                    if math.hypot(l[2] - x, l[3] - y) < r: yield l
    def luogo(t, n, g, peso=0, fonte="osm"):
        n = bello(re.sub(r"\s+", " ", (n or "")).strip())
        if not n or n == "None" or len(n) > 40: return False
        q = g if g.geom_type == "Point" else g.representative_point()
        if not AREA.contains(q): return False
        if LIM and not (LIM[0] <= q.x < LIM[2] and LIM[1] <= q.y < LIM[3]): return False
        if t in VECCHI:  # le regole di prima
            if any(a[0] == t and (a[1] == n or t in "HU") for a in vicini(q.x, q.y, 250 if t in "HU" else 400)): return False
        else:  # tipi nuovi: non due dello stesso tipo entro 80 m, non lo stesso nome lì vicino (anche di tipo diverso: lo stesso posto visto da due fonti)
            if any(a[0] == t for a in vicini(q.x, q.y, RAGGIO_TIPO.get(t, 80))) or any(a[1].lower() == n.lower() for a in vicini(q.x, q.y, RAGGIO_NOME.get(t, 150))): return False
        l = (t, n, q.x, q.y, peso, fonte); luoghi.append(l); griglia[(int(q.x // 200), int(q.y // 200))].append(l); return True

    t = tabella(dati, "infra", ["subtype", "class", "nome", "geometry"]); GI = geometrie(t)
    icl, inm = colonna(t, "class"), colonna(t, "nome")
    for k in range(len(GI)):
        if GI[k] is None or not inm[k]: continue
        tp = {"railway_station": "T", "railway_halt": "T", "subway_station": "M", "airport": "A"}.get(icl[k])
        if tp == "A" and "eroporto" not in inm[k]: continue
        if tp: luogo(tp, re.sub(r"^Torino (?=Porta|Lingotto|Stura|Dora|Grosseto|Rebaudengo)", "", inm[k]), GI[k])
    t = tabella(dati, "div", ["subtype", "class", "nome", "population", "geometry"]); G = geometrie(t)
    dpop, dsub, dnm = colonna(t, "population"), colonna(t, "subtype"), colonna(t, "nome")
    righe = sorted(((dpop[k] or 0, dsub[k], dnm[k], G[k]) for k in range(len(G)) if G[k] is not None), key=lambda r: -r[0])
    for pop, sub, n, g in righe:
        if sub == "locality" and pop >= 1000: luogo("C", n, g, pop)
    for pop, sub, n, g in sorted(righe, key=lambda r: {"macrohood": 0, "neighborhood": 1, "microhood": 2}.get(r[1], 9)):
        if sub in ("macrohood", "neighborhood", "microhood") and n and not n.startswith("Circoscrizione"):
            if sub != "macrohood" and PIAZZA.match(n): luogo("z", n, g)  # nei dati certe piazze sono segnate come piccoli quartieri: sono piazze
            elif sub != "macrohood" and re.match(r"(Corso|Via|Viale|Vicolo|Strada|Lungo ?[Pp]o|Lungodora|Galleria)\b", n): conta["quartieri piccoli col nome di una via (tolti: il nome lo scrive già la via)"] += 1
            else: luogo("Q", n, g, {"macrohood": 2, "neighborhood": 1, "microhood": 0}[sub])
    del G; tempo("stazioni, comuni, quartieri")

    # ---------- uso del suolo, terra, parcheggi ----------
    t = tabella(dati, "uso", ["subtype", "class", "nome", "geometry"]); G = geometrie(t)
    cl, nm = colonna(t, "class"), colonna(t, "nome"); poi = []  # i luoghi nuovi dalle aree con nome: dopo gli edifici, che hanno la precedenza
    for k in range(len(G)):
        g = G[k]
        if g is None or g.geom_type not in ("Polygon", "MultiPolygon"): continue
        c = USO.get(cl[k]); n = (nm[k] or "").strip(); a = g.area
        if n:
            tp = {"hospital": "H", "clinic": "H", "university": "U", "stadium": "S"}.get(cl[k])
            if tp and a >= {"H": 4000, "U": 6000, "S": 8000}[tp]: luogo(tp, n, g, round(a))
            elif cl[k] in ("park", "garden") and a >= 4000: luogo("P", n, g, round(a))
            elif cl[k] in ("school", "education", "college", "schoolyard"): poi.append(("s", n, g))
            elif cl[k] == "kindergarten": poi.append(("i", n, g))
            elif cl[k] in ("plaza", "pedestrian") and PIAZZA.match(n): poi.append(("z", n, g))  # le aree pedonali col nome di una via le scrive già la via
            elif cl[k] == "religious": poi.append(("c", n, g))
            elif cl[k] in ("pitch", "recreation_ground", "track", "golf_course") and a >= 3000: poi.append(("j", n, g))
            elif cl[k] == "retail" and a >= 8000 and FILTRO["y"].search(n): poi.append(("y", n, g))  # solo se il nome dice che è un centro commerciale (le aree «retail» con un nome sono anche vivai, concessionarie…)
        if not c: conta["uso del suolo lasciato fuori: " + str(cl[k])] += 1; continue
        if a < MINIMA[c]: continue
        g = valida(g.simplify(3 if c in FINE else 5))
        if not g.is_empty:
            aree.append((c, "", g))
            if c == "parco" and a < 3000: aparte["di cui: parchi e giardini sotto i 3000 m² (prima non c'erano)"].append(g)
            if c == "campi" and cl[k] == "farmland": aparte["di cui: campi coltivati (farmland)"].append(g)
    del G
    t = tabella(dati, "terra", ["subtype", "class", "nome", "geometry"]); G = geometrie(t); cl = colonna(t, "class")
    alberi, filari = [], []
    for k in range(len(G)):
        g = G[k]
        if g is None: continue
        if cl[k] == "tree":
            if g.geom_type == "Point": alberi.append((g.x, g.y))
            continue
        if cl[k] == "tree_row": filari += [p for p in parti(g.simplify(1.5), "L") if p.length >= 8]; continue
        c = TERRA.get(cl[k])
        if not c or g.geom_type not in ("Polygon", "MultiPolygon"): conta["terra lasciata fuori: " + str(cl[k])] += 1; continue
        if g.area < MINIMA[c]: continue
        g = valida(g.simplify(5))
        if not g.is_empty: aree.append((c, "", g))
    del G
    punti = collections.defaultdict(list); banchine = []  # chiave → [(x, y)]
    for k in range(len(GI)):
        g = GI[k]
        if g is None: continue
        if icl[k] == "parking":
            if g.geom_type in ("Polygon", "MultiPolygon") and g.area >= MINIMA["sosta"]:
                g = valida(g.simplify(3))
                if not g.is_empty: aree.append(("sosta", "", g))
        elif icl[k] == "platform":  # le banchine di tram e treni: un'area; se nei dati è una linea, una striscia larga due metri e mezzo
            b = g if g.geom_type in ("Polygon", "MultiPolygon") else g.buffer(1.25, cap_style="flat") if g.geom_type in ("LineString", "MultiLineString") and g.length >= 6 else None
            if b is not None and 8 <= b.area <= 6000: banchine.append(valida(b.simplify(0.5)))
        elif icl[k] in PUNTI:
            if icl[k] == "artwork" and (inm[k] or "").strip(): continue  # un'opera con un nome diventa un luogo (più sotto, coi monumenti); se lì non trova posto torna qui
            q = g if g.geom_type == "Point" else g.representative_point(); punti[PUNTI[icl[k]]].append((q.x, q.y))
    tempo(f"aree: {len(aree)}; alberi {len(alberi)}, filari {len(filari)}, punti {sum(len(v) for v in punti.values())}, banchine {len(banchine)}")

    # ---------- edifici: uno per uno (dettaglio), fusi in isolati (base), e i luoghi con nome ----------
    t = tabella(dati, "edifici", ["subtype", "class", "nome", "is_underground", "height", "geometry"]); G = geometrie(t)
    est, ecl, enm, sotto, ealt = colonna(t, "subtype"), colonna(t, "class"), colonna(t, "nome"), colonna(t, "is_underground"), colonna(t, "height")
    buoni = np.array([g is not None and g.geom_type in ("Polygon", "MultiPolygon") and not sotto[k] for k, g in enumerate(G)], bool)
    conta["edifici nei dati (nella parte lavorata)"] = int(sum(g is not None for g in G)); conta["edifici sotterranei (tolti)"] = int(sum(1 for k, g in enumerate(G) if g is not None and sotto[k]))
    E = shapely.make_valid(G[buoni]); ei = np.nonzero(buoni)[0]; del G
    tieni = shapely.area(E) >= 12; conta["edifici sotto i 12 m² (tolti)"] = int((~tieni).sum())
    E = E[tieni]; ei = ei[tieni]; conta["edifici tenuti"] = len(E)
    noti = np.array([bool((enm[k] or "").strip()) and ecl[k] not in CASE for k in ei], bool)  # gli edifici di riferimento: hanno un nome e non sono case
    rif = []  # quelli grandi senza un tipo loro: il nome si mette per ultimo (più sotto), solo se su quell'edificio non c'è già un altro luogo
    conta["edifici di riferimento (con un nome, non case)"] = int(noti.sum())
    for g in E[noti]:  # i più grandi anche nei riquadri di base: si vedono già a media distanza, sopra gli isolati
        if g.area < NOTO_BASE: continue
        g = valida(g.simplify(1.5))
        if not g.is_empty: aree.append(("noto", "", g)); conta["edifici di riferimento anche a media distanza (da %d m²)" % NOTO_BASE] += 1
    for p_, (k, g) in enumerate(zip(ei, E)):  # i luoghi dagli edifici con nome (OpenStreetMap): hanno la precedenza sulle altre fonti
        n = (enm[k] or "").strip()
        if not n: continue
        c, s = ecl[k], est[k]
        tp = ("c" if c in ("church", "chapel", "cathedral", "monastery", "synagogue", "mosque", "religious") or s == "religious" else
              "s" if c in ("school", "college") or (s == "education" and c is None) else "i" if c == "kindergarten" else "b" if c == "library" else
              "o" if c == "post_office" else "x" if c == "supermarket" else "g" if c == "government" else "j" if c in ("sports_centre", "sports_hall") else None)
        if not tp and c not in SENZA_TIPO:
            tp = next((tt for tt, rx in DA_NOME if rx.match(n)), None); parole = n.split()
            if tp == "n" and (len(parole) < 2 or parole[1].isdigit() or (parole[0] == "Palazzina" and len(parole) < 3)): tp = None  # «Palazzina», «Palazzina 1» non sono monumenti
        if tp: luogo(tp, n, g)
        elif noti[p_] and (g.area >= NOTO_NOME or ((ealt[k] or 0) >= TORRE and c != "roof")): rif.append((n, g))  # grande, o una torre, e senza un tipo suo: almeno il nome (i grattacieli, le fabbriche, i centri fiera)
    for tp, n, g in poi: luogo(tp, n, g)
    for k in range(len(GI)):  # monumenti, fontane e mura con nome (OpenStreetMap)
        if GI[k] is None or not inm[k]: continue
        if icl[k] == "artwork":  # statue e opere con un nome: «Monumento a…» resta tra i monumenti (da più lontano), le altre sono luoghi «a» (da vicino); se non trova posto, il punto senza nome
            n = inm[k].strip(); n = re.sub(r'\s*["“«(].*$', "", n) if len(n) > 40 else n  # «Monumento a Vittorio Emanuele II "Cuore di re"» perde il soprannome, sennò è troppo lungo per la mappa
            if not ((" " in n and OPERA_GRANDE.match(n) and luogo("n", n, GI[k])) or (not NON_STATUE.match(n) and luogo("a", n, GI[k]))):
                q = GI[k] if GI[k].geom_type == "Point" else GI[k].representative_point(); punti["ar"].append((q.x, q.y))
            continue
        if " " not in inm[k].strip(): continue  # un nome di una parola sola («Campanile», «Bastioni») non dice niente
        if icl[k] in ("defensive", "city_wall", "bell_tower", "fountain"): luogo("n", inm[k], GI[k])
    del GI
    # le piazze dalle strade: i pezzi di una «Piazza …» le stanno intorno, il centro del loro riquadro è in mezzo
    perpiazza = collections.defaultdict(list)
    for c, n, g in linee:
        if n and PIAZZA.match(n): perpiazza[n].append(g)
    for n, gg in perpiazza.items():
        gruppi = []
        for g in gg:
            for gr in gruppi:
                if any(g.distance(h) < 300 for h in gr): gr.append(g); break
            else: gruppi.append([g])
        for gr in gruppi:
            a, b, c, d = shapely.union_all(gr).bounds; luogo("z", n, shapely.Point((a + c) / 2, (b + d) / 2))
    # fiumi e laghi con nome: un punto ogni chilometro e mezzo circa lungo il fiume
    perfiume = collections.defaultdict(list)
    for n, g in fiumi:
        if g.geom_type in ("Polygon", "MultiPolygon"): luogo("w", n, g)
        else: perfiume[n.strip()].append(g)
    for n, gg in perfiume.items():
        u = shapely.union_all(gg); u = linemerge(u) if u.geom_type == "MultiLineString" else u
        for l in parti(u, "L"):
            if l.length < 400: continue
            k = max(1, round(l.length / 1500))
            for i in range(k): luogo("w", n, l.interpolate((i + .5) * l.length / k))
    # solo dove OpenStreetMap non dice niente: i luoghi di Overture Places con fiducia alta (prima i più sicuri)
    t = tabella(dati, "luoghi", ["basic_category", "taxonomy", "confidence", "nome", "geometry"]); G = geometrie(t)
    tax = [(x or {}).get("primary") for x in colonna(t, "taxonomy")]; cf, nm = colonna(t, "confidence"), colonna(t, "nome")
    cand = []
    for k in range(len(G)):
        if G[k] is None or not nm[k]: continue
        tp = DA_PLACES.get(tax[k]) or ("c" if (tax[k] or "").endswith("place_of_worship") else None)
        if not tp or (cf[k] or 0) < FIDUCIA.get(tp, 0.9): continue
        n = bello(re.sub(r"\s+", " ", nm[k]).strip())
        if (tp in FILTRO and not FILTRO[tp].search(n)) or (len(n) > 12 and n == n.upper()) or re.search(r"[|@]|https?:", n): conta["luoghi di Overture Places scartati perché il nome non convince"] += 1; continue
        cand.append((-(cf[k] or 0), tp, n, G[k]))
    for _, tp, n, g in sorted(cand, key=lambda r: r[0]): luogo(tp, n, g, 0, "places")
    for n, g in rif:  # per ultimi gli edifici di riferimento senza un tipo loro: il nome solo se lì non c'è già un altro luogo (la stazione, l'ospedale, il museo che ospitano)
        if GENERICO.match(n): continue
        a, b, c, d = g.bounds; intorno = g.buffer(15)
        if any(intorno.contains(shapely.Point(l[2], l[3])) for l in vicini((a + c) / 2, (b + d) / 2, math.hypot(c - a, d - b) / 2 + 15)): conta["edifici di riferimento che hanno già un luogo (niente nome in più)"] += 1; continue
        if luogo("r", n, g): conta["edifici di riferimento col solo nome (luogo «r»)"] += 1
    del G; tempo(f"luoghi: {len(luoghi)}")

    # ---------- le scritte: ogni via intera (i suoi pezzi riuniti), un punto ogni 350 m circa, con l'inclinazione lì e la lunghezza del tratto dritto ----------
    per_nome = collections.defaultdict(list)
    for c, n, g in linee:
        if n: per_nome[n].append((c, g))
    scritte = []  # (nome, x, y, angolo, lunghezza, principale)
    for n, pezzi in per_nome.items():
        u = shapely.union_all([g for _, g in pezzi]); u = linemerge(u) if u.geom_type == "MultiLineString" else u
        princ = any(c in PRINC for c, _ in pezzi)
        for l in parti(u, "L"):
            if l.length < 60: continue
            k = max(1, round(l.length / 350)); passo = l.length / k
            for i in range(k):
                d = (i + .5) * passo; a, b = l.interpolate(max(0, d - 25)), l.interpolate(min(l.length, d + 25)); p = l.interpolate(d)
                # quanta via quasi dritta c'è intorno al punto: finché resta entro 12 m dalla retta (fino a 700 m: i corsi con i nomi lunghi)
                ang = math.atan2(b.y - a.y, b.x - a.x); lun = 50
                for mezzo in (40, 60, 90, 130, 180, 250, 350):
                    if d - mezzo < 0 or d + mezzo > l.length: break
                    q1, q2 = l.interpolate(d - mezzo), l.interpolate(d + mezzo)
                    if max(abs((q.x - p.x) * math.sin(ang) - (q.y - p.y) * math.cos(ang)) for q in (q1, q2)) > 12: break
                    lun = 2 * mezzo
                if LIM and not (LIM[0] <= p.x < LIM[2] and LIM[1] <= p.y < LIM[3]): continue
                scritte.append((n, p.x, p.y, round(math.degrees(ang)), min(lun, round(l.length)), princ))
    tempo(f"scritte: {len(scritte)} per {len(per_nome)} vie con nome")

    # ---------- nei riquadri di base ----------
    celle = collections.defaultdict(list)
    def nelle_celle(c, n, g):
        a, b, cc, d = g.bounds; i0, i1, j0, j1 = int(a // lato), int(cc // lato), int(b // lato), int(d // lato)
        if i0 == i1 and j0 == j1: celle[(i0, j0)].append((c, n, g)); return
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                if solo and (i, j) not in solo: continue
                x = g.intersection(box(i * lato, j * lato, (i + 1) * lato, (j + 1) * lato))
                if not x.is_empty: celle[(i, j)].append((c, n, x))
    for c, n, g in aree + linee: nelle_celle(c, n, g)
    tempo(f"aree e linee nei riquadri: {len(celle)}")
    # gli isolati: gli edifici di ogni riquadro (e di un margine intorno) allargati di 2,5 m, fusi e ristretti di nuovo; poi tagliati sul riquadro
    Eb = shapely.buffer(E, 2.5, join_style="mitre", mitre_limit=2.0); bb = shapely.bounds(Eb); per_cella = collections.defaultdict(list)
    for k in range(len(Eb)):
        for i in range(int((bb[k, 0] - 6) // lato), int((bb[k, 2] + 6) // lato) + 1):
            for j in range(int((bb[k, 1] - 6) // lato), int((bb[k, 3] + 6) // lato) + 1): per_cella[(i, j)].append(k)
    n_isolati = 0
    for (i, j), kk in per_cella.items():
        if solo and (i, j) not in solo: continue
        u = shapely.buffer(shapely.union_all(Eb[kk]), -2.5, join_style="mitre", mitre_limit=2.0)
        pezzi = []
        for p in parti(u, "P"):
            if p.area < 60: continue  # niente schegge
            p = valida(shapely.Polygon(p.exterior, [h for h in p.interiors if shapely.Polygon(h).area >= 250]).simplify(2))
            pezzi += [q for q in parti(p, "P") if q.area >= 60]
        if not pezzi: continue
        riq = box(i * lato, j * lato, (i + 1) * lato, (j + 1) * lato); qq = []
        for p in pezzi:  # uno alla volta: dopo la semplificazione due blocchi vicini possono sfiorarsi, e tutti insieme non sarebbero una geometria valida
            a, b, c, d = p.bounds
            if a >= i * lato and c <= (i + 1) * lato and b >= j * lato and d <= (j + 1) * lato: qq.append(p); continue
            qq += [q for q in parti(p.intersection(riq), "P") if q.area >= 10]  # sul bordo del riquadro un blocco può lasciare un pezzo piccolo: è la metà di un blocco che continua di là
        n_isolati += len(qq)
        for q in qq: celle[(i, j)].append(("isolato", "", q))
    del Eb; conta["isolati"] = n_isolati; tempo(f"isolati: {n_isolati}")
    etic = collections.defaultdict(list)
    for s in scritte: etic[(int(s[1] // lato), int(s[2] // lato))].append(s)
    posti = collections.defaultdict(list)
    for l in luoghi:
        k = (int(l[2] // lato), int(l[3] // lato)); posti[k].append(l)
        if k not in celle: celle[k] = []
    if solo: celle = {k: v for k, v in celle.items() if k in solo}

    ordine = {c: k for k, c in enumerate(AREE + LINEE)}
    def pacco(lista, etichette=(), posti_=(), u=U):
        """un riquadro: le aree prima delle linee, in ordine fisso; i nomi e le classi una volta sola"""
        nomi, ni, cl, ci, out = [], {}, [], {}, []
        def idx(tab, lista_, v):
            if v not in tab: tab[v] = len(lista_); lista_.append(v)
            return tab[v]
        for c, n, g in sorted(lista, key=lambda r: ordine.get(r[0], 99)):
            if c in AREE:
                for a in anelli(g, u): out.append([idx(ci, cl, c), idx(ni, nomi, n)] + a)
            else:
                for p in parti(g, "L"):
                    k = linea(p.coords, u)
                    if k: out.append([idx(ci, cl, c), idx(ni, nomi, n)] + k)
        e = [[idx(ni, nomi, n), round(x / u), round(y / u), a, l] + ([1] if pr else []) for n, x, y, a, l, pr in etichette]
        d = {"c": cl, "n": nomi, "s": out, "e": e}
        if posti_: d["p"] = [[t, n, round(x / u), round(y / u)] + ([w] if t in "CQP" and w else []) for t, n, x, y, w, _ in posti_]
        return d

    sep = (",", ":"); testo = lambda d: json.dumps(d, ensure_ascii=False, separators=sep)
    finale = uscita
    if not solo:  # la zona intera si scrive in una cartella accanto e si scambia alla fine: chi sta leggendo la mappa non la trova mai a metà
        uscita = finale.with_name(finale.name + ".nuova")
        if uscita.exists(): shutil.rmtree(uscita)
    uscita.mkdir(parents=True, exist_ok=True); (uscita / "d").mkdir(exist_ok=True); (uscita / "n").mkdir(exist_ok=True)
    scrivi = lambda p, d: p.write_text(testo(d), encoding="utf-8")
    gz = lambda b: len(gzip.compress(b, 9))
    pesi = {"strati_base": collections.defaultdict(lambda: [0, 0]), "per_file": {}, "strati_dettaglio": collections.defaultdict(lambda: [0, 0]), "per_file_d": {}, "per_file_n": {}}
    GRUPPI = {"strade (con vialetti, ciclabili, scale)": set(VIE) | {"serv", "sent", "cicl", "scale"}, "ferrovia, tram e metro": {"f", "tram", "metro"}, "acqua e fiumi": {"acqua", "rio"}}
    for (i, j), lista in sorted(celle.items()):
        d = pacco(lista, etic.get((i, j), ()), posti.get((i, j), ())); b = testo(d).encode(); (uscita / f"{i}_{j}.json").write_bytes(b)
        pesi["per_file"][f"{i}_{j}"] = [len(b), gz(b)]
        per = collections.defaultdict(list)  # il peso di ogni strato, serializzato da solo
        for v in d["s"]:
            c = d["c"][v[0]]; per[next((gn for gn, cc in GRUPPI.items() if c in cc), c)].append(v[2:])
        per["nomi e scritte"] = [d["n"], d["e"]]
        vecchi = [p for p in d.get("p", []) if p[0] in VECCHI]; nuovi = [p for p in d.get("p", []) if p[0] not in VECCHI]
        if vecchi: per["luoghi di prima"] = vecchi
        if nuovi: per["luoghi nuovi"] = nuovi
        for g, v in per.items():
            bb_ = testo(v).encode(); pesi["strati_base"][g][0] += len(bb_); pesi["strati_base"][g][1] += gz(bb_)
    tempo(f"riquadri di base scritti: {len(celle)}")

    # ---------- i riquadri di dettaglio (1 km, unità 1 m) ----------
    def fila(pts, u=UD):
        """punti in fila, ordinati per stare vicini (a strisce da 60 m, avanti e indietro), a differenze"""
        if not pts: return None
        q = sorted({(round(x / u), round(y / u)) for x, y in pts}, key=lambda p: (p[1] // 60, p[0] if (p[1] // 60) % 2 == 0 else -p[0]))
        out = [q[0][0], q[0][1]]
        for k in range(1, len(q)): out += [q[k][0] - q[k - 1][0], q[k][1] - q[k - 1][1]]
        return out
    det = collections.defaultdict(lambda: {"ed": [], "ea": [], "et": [], "en": [], "bn": [], "al": [], "fi": [], "pt": collections.defaultdict(list)})
    cd = lambda x, y: (int(x // latod), int(y // latod))
    Es = shapely.simplify(E, 0.6); rp = shapely.point_on_surface(E); rx, ry = shapely.get_x(rp), shapely.get_y(rp); n_ed = 0
    for k in range(len(Es)):
        g = Es[k]
        if g is None or g.is_empty: continue
        a = anelli(valida(g), UD)
        if not a: continue
        h = ealt[ei[k]] if ecl[ei[k]] != "roof" else None; quale = "et" if h and h >= TORRE else "en" if noti[k] else "ea" if h and h >= ALTO else "ed"  # ed normali, ea alti, et torri, en di riferimento
        det[cd(rx[k], ry[k])][quale] += a; n_ed += 1; conta["edifici " + {"ed": "normali", "ea": "alti (da %d m)" % ALTO, "et": "torri (da %d m)" % TORRE, "en": "di riferimento"}[quale]] += 1
    conta["edifici scritti nel dettaglio"] = n_ed
    for b in banchine:
        if b is None or b.is_empty: continue
        a = anelli(b, UD)
        if a: q = b.representative_point(); det[cd(q.x, q.y)]["bn"] += a; conta["banchine scritte nel dettaglio"] += 1
    for x, y in alberi: det[cd(x, y)]["al"].append((x, y))
    for l in filari:
        k = linea(l.coords, UD)
        if k: q = l.interpolate(0.5, normalized=True); det[cd(q.x, q.y)]["fi"].append(k)
    for ch, pp in punti.items():
        for x, y in pp: det[cd(x, y)]["pt"][ch].append((x, y))
    strati_d = []
    for (i, j), v in sorted(det.items()):
        if solo and (i // rap, j // rap) not in solo: continue
        if not AREA.intersects(box(i * latod, j * latod, (i + 1) * latod, (j + 1) * latod)): continue
        d = {"u": UD}
        for ch in ("ed", "ea", "et", "en", "bn"):
            if v[ch]: d[ch] = v[ch]
        if v["al"]: d["al"] = fila(v["al"])
        if v["fi"]: d["fi"] = v["fi"]
        pt = {ch: fila(pp) for ch, pp in sorted(v["pt"].items()) if pp}
        if pt: d["pt"] = pt
        if len(d) == 1: continue
        b = testo(d).encode(); (uscita / "d" / f"{i}_{j}.json").write_bytes(b); strati_d.append(f"{i}_{j}"); pesi["per_file_d"][f"{i}_{j}"] = [len(b), gz(b)]
        for g, vv in (("edifici", [d.get(ch) for ch in ("ed", "ea", "et", "en") if d.get(ch)] or None), ("banchine", d.get("bn")), ("alberi e filari", [d.get("al"), d.get("fi")] if d.get("al") or d.get("fi") else None), ("punti (fontanelle, semafori, strisce…)", d.get("pt"))):
            if vv: bb_ = testo(vv).encode(); pesi["strati_dettaglio"][g][0] += len(bb_); pesi["strati_dettaglio"][g][1] += gz(bb_)
    del E, Es; tempo(f"riquadri di dettaglio scritti: {len(strati_d)} ({n_ed} edifici)")

    # ---------- i numeri civici (1 km, unità 1 m) ----------
    t = tabella(dati, "civici", ["number", "unit", "geometry"]); G = geometrie(t); num, unit = colonna(t, "number"), colonna(t, "unit")
    ok = np.array([g is not None and g.geom_type == "Point" for g in G], bool); cx = np.full(len(G), np.nan); cy = np.full(len(G), np.nan); cx[ok] = shapely.get_x(G[ok]); cy[ok] = shapely.get_y(G[ok])
    visti = set(); civ = collections.defaultdict(list); n_civ = n_dop = 0
    for k in np.nonzero(ok)[0]:
        e = re.sub(r"\s+", "", str(num[k] or "")) + re.sub(r"\s+", "", str(unit[k] or ""))
        if re.fullmatch(r"(?i)(snc|sn|s\.n\.c\.?)", e): e = ""
        if not e or len(e) > 8: conta["numeri civici senza numero o troppo lunghi (tolti)"] += 1; continue
        x, y = cx[k], cy[k]; a, b = int(x // 3), int(y // 3)
        if any((e, a + da, b + db) in visti for da in (-1, 0, 1) for db in (-1, 0, 1)): n_dop += 1; continue
        visti.add((e, a, b)); civ[cd(x, y)].append((round(x / UD), round(y / UD), e)); n_civ += 1
    strati_n = []; conta["numeri civici scritti"] = n_civ; conta["numeri civici doppi (tolti)"] = n_dop
    for (i, j), v in sorted(civ.items()):
        if solo and (i // rap, j // rap) not in solo: continue
        v.sort(key=lambda p: (p[1] // 40, p[0] if (p[1] // 40) % 2 == 0 else -p[0])); out = []; px = py = 0
        for x, y, e in v: out.append([x - px, y - py, e]); px, py = x, y
        b = testo({"u": UD, "n": out}).encode(); (uscita / "n" / f"{i}_{j}.json").write_bytes(b); strati_n.append(f"{i}_{j}"); pesi["per_file_n"][f"{i}_{j}"] = [len(b), gz(b)]
    del G; tempo(f"numeri civici scritti: {n_civ} in {len(strati_n)} riquadri")

    # ---------- la città da lontano ----------
    grandi = {}
    for c, n, g in linee:
        if c in PRINC: grandi.setdefault("primary" if c in ("motorway", "trunk", "primary") else "secondary", []).append(g)
    lontano = [(c, "", (linemerge(u) if (u := shapely.union_all(gg)).geom_type == "MultiLineString" else u).simplify(20)) for c, gg in grandi.items()]
    lontano += [(c, "", g.simplify(20)) for c, n, g in aree if (c == "acqua" and g.area > 15000) or (c == "parco" and g.area > 40000)]
    boschi = [g for c, n, g in aree if c == "bosco" and g.area > 100000]  # da lontano il bosco solo a grandi macchie (la collina, la Mandria, Stupinigi), molto semplificato
    if boschi:
        u = valida(shapely.buffer(shapely.buffer(shapely.union_all(boschi), 40), -40).simplify(60))
        lontano += [("bosco", "", shapely.Polygon(p.exterior, [h for h in p.interiors if shapely.Polygon(h).area > 150000])) for p in parti(u, "P") if p.area > 200000]
    citta = pacco([x for x in lontano if not x[2].is_empty], (), [l for l in luoghi if l[0] == "C" and l[4] >= 2500])
    centro = sorted(k for k in strati_d if all(-2 <= int(v) <= 1 for v in k.split("_")))
    indice = {"v": datetime.datetime.now().strftime("%Y-%m-%d.%H%M"), "o": list(O), "u": U, "km": KM, "celle": [f"{i}_{j}" for i, j in sorted(celle)],
              "luoghi": dict(collections.Counter(l[0] for l in luoghi)), "zona": [round(min(z[0] for z in ZM)), round(min(z[1] for z in ZM)), round(max(z[2] for z in ZM)), round(max(z[3] for z in ZM))],
              "fonte": FONTE, "credito": CREDITO, "kd": KD, "strati": {"d": strati_d, "n": strati_n}, "scorta": list(SCORTA)}
    if solo:  # per provare il disegno: l'indice di prima con la versione nuova e gli strati dei soli riquadri rifatti (gli altri riquadri restano quelli vecchi)
        try: vecchio = json.loads((uscita / "indice.json").read_text(encoding="utf-8"))
        except Exception: vecchio = {}
        chiave = lambda k: tuple(int(v) for v in k.split("_"))
        indice["celle"] = sorted(set(vecchio.get("celle", [])) | set(indice["celle"]), key=chiave); indice["luoghi"] = vecchio.get("luoghi", indice["luoghi"])
        for ch in ("d", "n"): indice["strati"][ch] = sorted(set((vecchio.get("strati") or {}).get(ch, [])) | set(indice["strati"][ch]), key=chiave)
        indice["v"] = datetime.date.today().isoformat() + "-prova-" + datetime.datetime.now().strftime("%H%M%S"); scrivi(uscita / "indice.json", indice)
    else: scrivi(uscita / "citta.json", citta); scrivi(uscita / "indice.json", indice)

    # ---------- i pesi ----------
    def riassunto(tab):
        v = sorted(tab.values(), key=lambda p: p[1])
        return {"file": len(v), "grezzo": sum(p[0] for p in v), "compresso": sum(p[1] for p in v), "massimo": v[-1][1] if v else 0, "mediana": v[len(v) // 2][1] if v else 0}
    cb = ["-1_-1", "-1_0", "0_-1", "0_0"]; cittab = testo(citta).encode()
    for nome_, gg in aparte.items():  # stima: lo strato serializzato tutto insieme (nei riquadri pesa un po' di più)
        v = []
        for g in gg:
            if g.geom_type in ("Polygon", "MultiPolygon"): v += anelli(g, U)
            else: v += [k for k in (linea(p.coords, U) for p in parti(g, "L")) if k]
        bb_ = testo(v).encode(); pesi["strati_base"]["  " + nome_] = [len(bb_), gz(bb_)]
    P = {"quando": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "solo": [f"{i}_{j}" for i, j in solo] if solo else None,
         "base": riassunto(pesi["per_file"]), "dettaglio": riassunto(pesi["per_file_d"]), "civici": riassunto(pesi["per_file_n"]), "citta": [len(cittab), gz(cittab)],
         "strati_base": {k: {"grezzo": v[0], "compresso": v[1]} for k, v in sorted(pesi["strati_base"].items(), key=lambda r: -r[1][1])},
         "strati_dettaglio": {k: {"grezzo": v[0], "compresso": v[1]} for k, v in sorted(pesi["strati_dettaglio"].items(), key=lambda r: -r[1][1])},
         "centro_base": {k: pesi["per_file"].get(k) for k in cb}, "centro_dettaglio": {k: pesi["per_file_d"].get(k) for k in centro}, "centro_civici": {k: pesi["per_file_n"][k] for k in centro if k in pesi["per_file_n"]},
         "conti": dict(conta), "luoghi_per_tipo": dict(collections.Counter(l[0] for l in luoghi)), "luoghi_per_tipo_e_fonte": {f"{a} {b}": n for (a, b), n in sorted(collections.Counter((l[0], l[5]) for l in luoghi).items())}}
    nella = lambda k, lato: SCORTA[0] <= int(k.split("_")[0]) * lato < SCORTA[2] and SCORTA[1] <= int(k.split("_")[1]) * lato < SCORTA[3]
    sc = [v for tab, lato in ((pesi["per_file"], KM * 1000), (pesi["per_file_d"], KD * 1000), (pesi["per_file_n"], KD * 1000)) for k, v in tab.items() if nella(k, lato)]
    P["scorta"] = {"file": len(sc), "grezzo": sum(v[0] for v in sc), "compresso": sum(v[1] for v in sc)}
    vd = [pesi["per_file_d"][k][1] for k in centro if k in pesi["per_file_d"]]; vn = [pesi["per_file_n"][k][1] for k in centro if k in pesi["per_file_n"]]
    P["una_vista"] = {"media distanza in piazza Castello (i 4 riquadri di base del centro)": sum((pesi["per_file"].get(k) or [0, 0])[1] for k in cb),
                      "da vicino, 1 riquadro di dettaglio (il più pesante del centro)": max(vd) if vd else 0, "da vicino, 4 riquadri di dettaglio (i più pesanti del centro)": sum(sorted(vd)[-4:]) if vd else 0,
                      "civici, 1 riquadro (il più pesante del centro)": max(vn) if vn else 0, "oggi, la stessa vista a media distanza": 90000}
    scrivi(uscita / ("pesi-solo.json" if solo else "pesi.json"), P)
    if not solo:
        vecchia = finale.with_name(finale.name + ".vecchia")
        if vecchia.exists(): shutil.rmtree(vecchia)
        if finale.exists(): finale.rename(vecchia)
        uscita.rename(finale); shutil.rmtree(vecchia, ignore_errors=True); uscita = finale
    kb = lambda n: f"{n / 1024:8.1f} KB"
    print("\nPESI (compressi con gzip −9; tra parentesi il grezzo)")
    for nome, r in (("riquadri di base", P["base"]), ("riquadri di dettaglio", P["dettaglio"]), ("riquadri dei civici", P["civici"])):
        print(f"  {nome:24s} {r['file']:4d} file · in tutto {kb(r['compresso'])} ({kb(r['grezzo'])}) · il più pesante {kb(r['massimo'])} · mediana {kb(r['mediana'])}")
    print(f"  {'città da lontano':24s}    1 file · {kb(P['citta'][1])} ({kb(P['citta'][0])})")
    print("  strati dei riquadri di base (ognuno serializzato da solo):")
    for k, v in P["strati_base"].items(): print(f"    {k:40s} {kb(v['compresso'])} ({kb(v['grezzo'])})")
    print("  strati dei riquadri di dettaglio:")
    for k, v in P["strati_dettaglio"].items(): print(f"    {k:40s} {kb(v['compresso'])} ({kb(v['grezzo'])})")
    print(f"  la scorta (centro e quartieri attorno, quello che il telefono scarica da solo): {P['scorta']['file']} file · {kb(P['scorta']['compresso']).strip()} ({kb(P['scorta']['grezzo']).strip()})")
    print("  centro, base:", {k: (v and kb(v[1]).strip()) for k, v in P["centro_base"].items()})
    print("  una vista:", {k: kb(v).strip() for k, v in P["una_vista"].items()})
    print("  luoghi per tipo e fonte:", P["luoghi_per_tipo_e_fonte"])
    print("  conti:", {k: v for k, v in conta.items() if "lasciat" not in k})
    print("  lasciati fuori:", {k: v for k, v in conta.items() if "lasciat" in k})
    print(f"finito in {time.time() - t00:.0f} s: {len(celle)} riquadri di base, {len(strati_d)} di dettaglio, {len(strati_n)} di civici in {uscita}")


def controlla(cartella, vecchia=None):
    """I controlli sulla mappa costruita: python3 sorgenti/mappa/costruisci.py --controlla [cartella] [--vecchia cartella di prima]
    Ogni file è JSON; l'indice dice i file che ci sono; ogni tratto sta nel suo riquadro; ogni anello ha almeno tre punti, un'area, il primo
    punto non ripetuto in fondo, e i buchi (orari) seguono un esterno (antiorario) che li contiene; scritte e luoghi sono a posto; nei riquadri
    di dettaglio e dei civici i punti cadono nel riquadro. Con --vecchia: i nomi delle vie di prima ci sono ancora, riquadro per riquadro."""
    guai = collections.Counter(); esempi = collections.defaultdict(list)
    def male(cosa, dove):
        guai[cosa] += 1
        if len(esempi[cosa]) < 4: esempi[cosa].append(dove)
    def leggi(f):
        try: return json.loads(f.read_text(encoding="utf-8"))
        except Exception: male("file che non è JSON", f.name); return None
    ind = leggi(cartella / "indice.json"); lato = ind["km"] * 1000 // ind["u"]; TIPI = set("TMAHUSPCQsicmtkbgofxenzwdvjyar"); nomi_nuovi = {}; pesi = {}
    for nome in ("indice.json", "citta.json", "pesi.json"):
        if not (cartella / nome).exists(): male("file che manca", nome)
    base = sorted(f.stem for f in cartella.glob("*_*.json"))
    if sorted(ind["celle"]) != base: male("l'indice e i riquadri di base non coincidono", f"{len(ind['celle'])} nell'indice, {len(base)} file")
    for ch in ("d", "n"):
        ff = sorted(f.stem for f in (cartella / ch).glob("*.json"))
        if sorted(ind["strati"][ch]) != ff: male(f"l'indice e i riquadri «{ch}» non coincidono", f"{len(ind['strati'][ch])} nell'indice, {len(ff)} file")
    sc = ind.get("scorta")
    if not (isinstance(sc, list) and len(sc) == 4 and sc[0] < sc[2] and sc[1] < sc[3] and all(v % (ind["km"] * 1000) == 0 for v in sc)): male("la scorta non è un rettangolo sui bordi dei riquadri di base", str(sc))
    def punti(v, k0=0):
        x, y = v[k0], v[k0 + 1]; out = [(x, y)]
        for q in range(k0 + 2, len(v) - 1, 2): x += v[q]; y += v[q + 1]; out.append((x, y))
        return out
    def area2(pts): return sum(pts[q][0] * pts[(q + 1) % len(pts)][1] - pts[(q + 1) % len(pts)][0] * pts[q][1] for q in range(len(pts)))
    def anelli_ok(lista, dove):
        """anelli nell'ordine del file: un orario (buco) deve stare nel riquadro dell'ultimo antiorario (esterno)"""
        est = None
        for pts in lista:
            if len(pts) < 3 or pts[0] == pts[-1]: male("anello con meno di tre punti o col primo punto ripetuto", dove); continue
            a = area2(pts)
            if a == 0: male("anello senza area", dove); continue
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; b = (min(xs), min(ys), max(xs), max(ys))
            if a > 0: est = b
            elif est is None or not (b[0] >= est[0] and b[1] >= est[1] and b[2] <= est[2] and b[3] <= est[3]): male("buco (anello orario) che non segue un esterno che lo contiene", dove)
    for k in base:
        f = cartella / f"{k}.json"; d = leggi(f)
        if d is None: continue
        pesi[k] = len(gzip.compress(f.read_bytes(), 9)); i, j = (int(v) for v in k.split("_")); usati = set(); per_classe = collections.defaultdict(list)
        for v in d["s"]:
            if not (0 <= v[0] < len(d["c"]) and 0 <= v[1] < len(d["n"])) or len(v) % 2: male("tratto con indici o lunghezza sbagliati", k); continue
            c = d["c"][v[0]]; pts = punti(v, 2); usati.add(d["n"][v[1]])
            if c not in AREE and c not in LINEE: male("classe sconosciuta: " + c, k)
            if any(not (i * lato - 1 <= x <= (i + 1) * lato + 1 and j * lato - 1 <= y <= (j + 1) * lato + 1) for x, y in pts): male("tratto fuori dal suo riquadro", k)
            if c in AREE: per_classe[c].append(pts)
            elif len(pts) < 2: male("linea con un punto solo", k)
        for c, lista in per_classe.items(): anelli_ok(lista, f"{k} {c}")
        cl = [d["c"][v[0]] for v in d["s"]]
        if any(a in LINEE and b in AREE for a, b in zip(cl, cl[1:])): male("un'area dopo una linea (le aree vanno prima)", k)
        for e in d["e"]:
            if not (0 <= e[0] < len(d["n"])) or not d["n"][e[0]] or not (i * lato <= e[1] <= (i + 1) * lato and j * lato <= e[2] <= (j + 1) * lato) or not -180 <= e[3] <= 180 or not 0 < e[4] <= 700: male("scritta sbagliata", k)
            else: usati.add(d["n"][e[0]])
        for q in d.get("p", []):
            if q[0] not in TIPI or not q[1] or len(q[1]) > 40 or not (i * lato <= q[2] <= (i + 1) * lato and j * lato <= q[3] <= (j + 1) * lato): male("luogo sbagliato", f"{k} {q[:2]}")
        nomi_nuovi[k] = usati - {""}
    ld = ind["kd"] * 1000
    for k in ind["strati"]["d"]:
        d = leggi(cartella / "d" / f"{k}.json")
        if d is None: continue
        i, j = (int(v) for v in k.split("_")); u = d["u"]; dentro = lambda x, y, m=1: i * ld - m <= x * u <= (i + 1) * ld + m and j * ld - m <= y * u <= (j + 1) * ld + m
        for ch in ("ed", "ea", "et", "en", "bn"):  # edifici normali, alti, torri, di riferimento, banchine: stesse regole
            anelli_ok([punti(v) for v in d.get(ch, [])], f"d/{k} {ch}")
            if any(not dentro(*punti(v)[0], 600) for v in d.get(ch, [])): male("forma lontana dal suo riquadro (" + ch + ")", k)
        for nome, v in [("al", d.get("al"))] + [("pt." + a, b) for a, b in d.get("pt", {}).items()]:
            if v and (len(v) % 2 or any(not dentro(x, y) for x, y in punti(v))): male(f"punti «{nome}» fuori dal riquadro o a metà", k)
        if any(len(v) < 4 or len(v) % 2 for v in d.get("fi", [])): male("filare sbagliato", k)
    n_civ = 0
    for k in ind["strati"]["n"]:
        d = leggi(cartella / "n" / f"{k}.json")
        if d is None: continue
        i, j = (int(v) for v in k.split("_")); x = y = 0
        for v in d["n"]:
            x += v[0]; y += v[1]; n_civ += 1
            if not v[2] or len(v[2]) > 8 or " " in v[2] or not (i * ld - 1 <= x * d["u"] <= (i + 1) * ld + 1 and j * ld - 1 <= y * d["u"] <= (j + 1) * ld + 1): male("numero civico sbagliato o fuori dal riquadro", f"{k} {v}")
    print(f"controllati {len(base)} riquadri di base, {len(ind['strati']['d'])} di dettaglio, {len(ind['strati']['n'])} di civici ({n_civ} numeri)")
    if pesi: v = sorted(pesi.items(), key=lambda r: -r[1]); print(f"riquadro di base più pesante: {v[0][0]} {v[0][1] / 1024:.1f} KB compressi; i primi cinque {[(a, round(b / 1024, 1)) for a, b in v[:5]]}")
    if vecchia:
        tutti_nuovi = set().union(*nomi_nuovi.values()) if nomi_nuovi else set(); persi_riq = collections.Counter(); spariti = collections.Counter(); tutti_vecchi = set(); n_riq = 0
        for f in sorted(vecchia.glob("*_*.json")):
            d = json.loads(f.read_text(encoding="utf-8")); usati = {d["n"][v[1]] for v in d["s"]} | {d["n"][e[0]] for e in d["e"]}; usati.discard(""); tutti_vecchi |= usati; n_riq += 1
            if f.stem not in nomi_nuovi: male("riquadro di prima che non c'è più", f.stem); continue
            for n in usati - nomi_nuovi[f.stem]:
                persi_riq[f.stem] += 1
                if n not in tutti_nuovi: spariti[n] += 1
        print(f"nomi di vie: prima {len(tutti_vecchi)}, ora {len(tutti_nuovi)}; spariti del tutto {len(spariti)}; nuovi {len(tutti_nuovi - tutti_vecchi)}; riquadri di prima {n_riq}, di cui con almeno un nome in meno {len(persi_riq)} ({sum(persi_riq.values())} nomi in tutto)")
        print("  spariti del tutto (i primi 40):", sorted(spariti)[:40])
        print("  riquadri con più nomi in meno:", persi_riq.most_common(8))
    print("PROBLEMI:", {k: (v, esempi[k]) for k, v in guai.items()} or "nessuno")
    return not guai


if __name__ == "__main__":
    if "--controlla" in sys.argv:
        a = [x for x in sys.argv[1:] if x != "--controlla"]; v = None
        if "--vecchia" in a: i = a.index("--vecchia"); v = pathlib.Path(a[i + 1]); del a[i:i + 2]
        sys.exit(0 if controlla(pathlib.Path(a[0]) if a else OUT, v) else 1)
    main()
