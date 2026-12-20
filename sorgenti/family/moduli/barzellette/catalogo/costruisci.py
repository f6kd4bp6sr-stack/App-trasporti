"""Barzellette: dal grezzo delle raccolte (grezzo.json, fatto da estrai.py) al catalogo e ai testi del libro (17/12/2026).

    python3 sorgenti/family/moduli/barzellette/catalogo/costruisci.py

Scrive:
  catalogo.jsonl   una riga per ogni voce delle raccolte (11.490): da dove viene, testo, spiegazione, capitolo del libro,
                   età, e lo «stato»: «nel libro», «doppione» (con l'id di quella tenuta) o «escluso» (con il motivo).
  ../testi.json    le voci «nel libro», per capitolo: [domanda, risposta, spiegazione] (pubblicato come family/moduli/barzellette-testi.json).
  RIEPILOGO.md     i numeri: per raccolta, per capitolo, per motivo.
Le classiche già nel codice del libro (TESTI in modulo.js) vengono prima di tutto: una voce che le ripete è un doppione.
"""
import json, re, subprocess, unicodedata, collections, os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
LIBRO = os.path.dirname(QUI)

# ---------- le raccolte, nell'ordine di precedenza per i doppioni (vince la prima) ----------
RACCOLTE = [
    ("proietti", "200 battute nello stile di Gigi Proietti (200)"),  # 18/12/2026: chieste dalla famiglia, entrano tutte (tolti solo i doppioni)
    ("colmi1", "Barzellette, colmi e freddure (2028)"),
    ("colmi2", "Barzellette, colmi e freddure · volume 2 (918)"),
    ("b2000", "Barzellette con spiegazioni (2000)"),
    ("grande", "Grande antologia dell'umorismo italiano (155)"),
    ("anto", "Antologia di barzellette verificata (180)"),
    ("coll", "Collezione di barzellette italiane (1209)"),
    ("attori", "Alla maniera degli attori comici (2000)"),
    ("contB", "Alla maniera dei comici contemporanei · B (1000)"),
    ("contA", "Alla maniera dei comici contemporanei · A (2000)"),
]
LUNGA = 260  # come le classiche: domanda + risposta al massimo 260 caratteri
# ---------- la seconda selezione (17/12/2026, sera): un voto a ogni voce, nel libro solo da SOGLIA in su ----------
SOGLIA = 5   # 18/12/2026: libro alleggerito ancora, restano solo quelle col gioco di parole spiegato e la battuta breve (prima 3)
BASE = {"proietti": 9, "colmi1": 3, "colmi2": 3, "grande": 3, "anto": 3, "coll": 2, "b2000": 1, "attori": 2, "contB": -9, "contA": -9}  # i comici contemporanei: deboli, restano nel catalogo
GIOCO = re.compile(r"gioco|doppi[oa] sens|significa|vuol dire|modo di dire|espressione|assonanza|suona come|somiglia a|alla lettera|letteralmente|«", re.I)
STESSA_DOMANDA = 2   # lo stesso colmo con risposte diverse: al massimo due
MIN_CAP = 25         # ogni capitolo ha almeno 25 testi delle raccolte
COMICI = 150         # «Come i comici»: solo le più brevi tra quelle col voto buono
VOLUME = 250         # i testi si scaricano a volumi di 400, mentre si legge (il primo all'apertura)
def voto(v):
    """Più alto = più sicura: raccolta affidabile, gioco di parole spiegato, battuta finale breve da scoprire, testo corto."""
    s = BASE[v["raccolta"]]; t = len(v["d"]) + len(v.get("r", ""))
    if GIOCO.search(v.get("spiegazione", "")): s += 2
    if v.get("r") and len(v["r"]) <= 90: s += 1
    if not v.get("r") and v["capitolo"] != "battute": s -= 1
    if v.get("stile") and not v.get("r"): s -= 1
    if t > 180: s -= 1
    if t > 220: s -= 1
    return s

# ---------- i capitoli: quelli che ci sono già (stessi id: le preferite restano valide) più i nuovi ----------
SEZIONI = {
    "colmi1": {"I colmi dei mestieri": "colmi", "I colmi degli animali": "colmi", "I colmi degli oggetti e dei personaggi": "colmi",
               "Cosa dice... (oggetti parlanti)": "freddure", "Freddure a tavola: frutta, verdura e cucina": "freddure",
               "Freddure geografiche": "freddure", "Freddure varie": "freddure", "Freddure sugli animali": "animali",
               "Al lavoro e in ufficio": "lavoro", "Al ristorante, al bar e nei negozi": "lavoro", "Giudici, avvocati, vigili e ladri": "lavoro",
               "Battute fulminanti e proverbi riveduti": "battute", "Computer, telefoni e tecnologia": "tecnologia", "Dal dottore": "dottore",
               "Fantasmi, fiabe e feste": "feste", "In famiglia e in coppia": "famiglia",
               "Indovinelli spiritosi e domande trabocchetto": "indovinelli", "Pierino e la scuola": "pierino",
               "Sport, viaggi e tempo libero": "sport"},
    "colmi2": {"Altri proverbi riveduti, leggi quotidiane e battute": "battute", "Amici, vicini, tirchi e smemorati": "storielle",
               "Cartelli, insegne e annunci improbabili": "battute", "Dizionario spiritoso": "battute", "Freddure nuove di zecca": "freddure",
               "Geni della lampada, naufraghi e scienziati al bar": "storielle", "In caserma e in divisa": "lavoro",
               "Nomi e cognomi che sono tutto un programma": "freddure", "Nonni, nipoti e domande impertinenti": "famiglia",
               "Nuovi colmi dei mestieri": "colmi", "Scuola, dottore, ristorante e ufficio: altre storielle": None, "Storielle di animali": "animali"},
    "b2000": {"Animali": "animali", "Cibo e cucina": "freddure", "Colmi": "colmi", "Famiglia": "famiglia",
              "Giochi di parole e battute brevi": "freddure", "Lavoro e professioni": "lavoro", "Scuola e Pierino": "pierino",
              "Sport": "sport", "Tecnologia": "tecnologia", "Viaggi e trasporti": "sport"},
    "grande": {"Animali Parlanti E Campagna": "animali", "Dottori, Pazienti E Farmacie": "dottore", "Famiglia, Coppia E Matrimonio": "famiglia",
               "Francesco Totti & Il Calcio": "ESCLUSO:una persona vera (Francesco Totti) presa in giro",
               "Freddure, Giochi Di Parole E Battute Lampo": "freddure", "I Grandi Classici Di Pierino": "pierino",
               "Le Barzellette Sui Carabinieri": "ESCLUSO:barzellette sui carabinieri (stereotipo su una categoria)",
               "Ufficio, Lavoro E Tecnologia": "lavoro"},
    "anto": {"Altre barzellette": "storielle", "Animali parlanti": "animali", "Bar e osteria": "storielle", "Burocrazia": "lavoro",
             "Colmi e mestieri": "colmi", "Enigmi e paradossi": "indovinelli", "Famiglia e matrimonio": "famiglia",
             "Freddure e giochi di parole": "freddure", "Medici e pazienti": "dottore", "Natale e feste": "feste",
             "Nonni e vita quotidiana": "famiglia", "Scuola e Pierino": "pierino", "Soldi e acquisti": "lavoro", "Sport e calcio": "sport",
             "Storie brevi e dialoghi": "storielle", "Tecnologia e ufficio": "tecnologia", "Viaggi e vacanze": "sport"},
}
# per le voci senza sezione (la Collezione) o con una sezione mista: dal contenuto, il primo che corrisponde
PAROLE = [
    ("pierino", r"\bpierino|maestr[ao]\b|\bprof(essor(e|essa))?\b|\binterrogazion|\bcompit[io]\b|\bpagell|\bin classe\b|\bscuola\b"),
    ("dottore", r"\bdottor|\bmedic[oa]\b|\bpaziente|\bdentista|\bfarmacist|\bospedal|\binfermier"),
    ("tecnologia", r"\bcomputer|\bsmartphone|\bcellulare|\btelefon|\bwi-?fi\b|\binternet|\bpassword|\bapp\b|\bemail|\be-mail|\bchat\b|\bsocial\b|\bstampante|\brobot"),
    ("sport", r"\bcalci|\bpallone|\ballenator|\barbitr|\bpartita|\bgol\b|\bcicli|\bpalestra|\bsciator|\btennis|\bviaggi|\baereo|\btreno|\bvacanz|\bspiaggia|\bhotel|\balbergo|\bturist"),
    ("feste", r"\bnatale|babbo natale|\bbefana|\bcarnevale|\bpasqua|\bcompleanno|\bfantasm|\bstreg|\bdrag(o|hi)\b|\bprincip(e|essa)|\bfat[ae]\b|\bcapodanno"),
    ("animali", r"\b(cane|cani|gatt[oi]|gatta|mucca|mucche|maial|pecor|caval|asin|galline?|gallo|pesc[ei]|uccell|leon[ie]|tigr|elefant|giraff|scimmi|serpent|rana|rane|lumac|formic|ape|api|zanzar|mosc[ah]|cammell|orso|orsi|lup[oi]|volp|coniglio|topo|topi|pappagall|pinguin|canguro|delfin|balen|tartarug|coccodrill|struzz|zebr|ippopotam|polp|squal|grill[oi]|ragno|farfall|criceto|anatr|oca|oche|ricci?o|gufo|aquil|piccion|criceti|mucca)\b"),
    ("famiglia", r"\bmamma|\bpapà|\bnonn[oai]|\bmoglie|\bmarito|\bfigli|\bfratell|\bsorell|\bzi[oa]\b|\bnipot|\bcugin"),
    ("lavoro", r"\bcapo\b|\bufficio|\bcolleg[ah]|\bimpiegat|\bcameriere|\bristorante|\bbarista|\bnegozi|\bcommess|\bcliente|\bavvocat|\bgiudic|\bvigile|\bladr[oi]|\bpostin|\bidraulic|\bmeccanic|\bdirettore|\bcolloquio|\bstipendio|\bbanc[ah]\b|\bbar\b"),
]
NUOVI = [  # i capitoli nuovi; nel libro vanno messi in questo ordine, tra quelli che ci sono già (vedi modulo.js, CAPITOLI)
    "battute", "famiglia", "animali", "dottore", "lavoro", "tecnologia", "sport", "feste", "comici"]

# ---------- adatte a un bambino di 10 anni? Le altre restano nel catalogo con «età: grandi» ----------
GRANDI = [
    (r"\b(vin[oi]|birr[ae]|grappa|whisky|vodka|ubriac|sbronz|alcol|brindis|osteria|aperitiv|spritz|cocktail|ciucc)", "alcol"),
    (r"\b(mort[oaie]|morire|muor[ei]|muoion|funeral|cimiter|bara\b|uccid|ammazz|pistol|fucil|spar[ao]|sangue|assassin|omicid|suicid|guerra|bomba|tumor|cancro|infarto|testament|eredit|vedov|aldilà|lutto)", "morte o violenza"),
    (r"\b(sess[oiu]|sexy|nud[oaie]\b|amant[ei]|tradi[mrst]|corna|cornut|divorz|bacio|baci\b|bacia|letto con|flirt|seno|reggiseno|fidanzat[ao] dell|scappatell|single|appuntamento galante|innamor)", "coppia e amore"),
    (r"\b(suocer|cognat[ao] |zitell)", "suocera e simili"),
    (r"\b(cretin|stupid|idiot|scem[oaie]|deficient|imbecill|cazz|merd|culo|stronz|puttan|bastard|fottut|coglion|fesso|tont[oa]\b|ciccion|grass[oa]\b|brutt[oa]\b|bruttissim|nan[oa]\b|cieco|sord[oa]\b|manicomio|pazz[oi]\b|pazza\b|matt[oa] da legare)", "parole o prese in giro da evitare"),
    (r"\b(dio|madonna|gesù|cristo|santo cielo|prete|preti|parroco|suor[ae]|frate\b|frati\b|papa\b|vescov|chiesa|messa\b|confession|paradiso|inferno|diavol|san pietro|angel[oi]\b|peccat|preghier|pregare|prega\b|miracol|bibbia|rabbin|mullah|imam)", "religione"),
    (r"\b(drog|spinell|fuma\b|fumare|sigarett|carcer|prigion|galera|mafi|tangent|corrott|politic|deputat|senator|ministr|elezion|sindaco)", "temi da grandi"),
    (r"\b(negr|zingar|terron|polentone|cines[ie]|marocchin|ebre[oi]|stranier|immigrat|meridional|napoletan[oi] |siciliano |genoves[ei] |scozzes|tirch)", "stereotipi"),
    (r"\b(carabinier)", "barzellette sui carabinieri (stereotipo su una categoria)"),
    (r"\b(mutuo|debit[oi]|creditor|usur|pignor|fallit|disoccupat|licenzia)", "soldi e debiti"),
    (r"\b(ingrass|dimagr|chili di troppo|grassott)", "peso e diete"),
]
# persone vere: lo «stile» dice a chi si ispira la battuta (resta nel catalogo, nel libro non compare);
# il nome dentro il testo invece la toglie dal libro
PERSONE = r"\b(totti|zalone|littizzetto|fiorello|crozza|bisio|benigni|verdone|sordi|totò|troisi|panariello|pieraccioni|brignano|siani|pintus|cucciari|mannino|follesa|capatonda|ficarra|picone|aldo|giovanni|giacomo|vianello|chaplin|groucho|gassman|tognazzi|manfredi|bramieri|walter chiari|vitti|valeri|albanese|fabrizi|de filippo|eduardo|peppino|laurel|hardy|stanlio|ollio|virginia raffaele|de luigi|ale e franz|ale|franz|salvo|valentino|pio e amedeo|amedeo|berlusconi|mussolini|meloni|renzi|salvini)\b"

# ---------- utilità ----------
def norma(t):
    t = unicodedata.normalize("NFKD", t.lower()); t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()
VUOTE = set("dottore pierino maestra chiama sai il lo la i gli le un uno una di a da in con su per tra fra e o ma che non si mi ti ci vi ne del della dei delle degli dello al alla ai alle allo agli dal dalla dai nel nella nei nelle sul sulla sui è era sono ha hanno ho sei io tu lui lei noi voi loro mio mia tuo tua suo sua cosa come perché perche quando dove chi qual quale colmo dice fa piu più molto anche se poi cosi così già gia sempre mai tutto tutti ecco solo".split())
def parole(t): return {w for w in norma(t).split() if len(w) > 2 and w not in VUOTE}
def pulisci(t):
    t = re.sub(r"\s+", " ", t or "").strip()
    t = t.replace("’", "'").replace(" ,", ",").replace(" .", ".").replace("« ", "«").replace(" »", "»")
    return t

DOMANDA = re.compile(r"^(qual è|qual e|quale|cosa|che cosa|cos'è|cos’è|che|perché|perche|come|chi|dove|quando|quanti|quante|quanto|sai|lo sai|in che|cosa fa|cosa dice|che differenza|qual'è)\b", re.I)
def dividi(t, raccolta, sezione):
    """Domanda e risposta: la risposta resta coperta finché non si tocca il foglio. Senza un punto giusto dove dividere: tutta intera."""
    if raccolta == "colmi2" and sezione == "Dizionario spiritoso" and ":" in t[:40]:
        a, b = t.split(":", 1); return a.strip() + ":", b.strip()[:1].upper() + b.strip()[1:]
    m = t.find("?")
    if DOMANDA.match(t) and 0 < m < 200 and "«" not in t[:m]:
        d, r = t[:m + 1].strip(), t[m + 1:].strip()
        if r and len(r) >= 2: return d, r
    # dialoghi e storielle: la battuta finale (l'ultima frase fuori dalle virgolette, con chi la dice) è la risposta
    tagli, prof = [], 0
    for i, c in enumerate(t):
        if c == "«": prof += 1
        elif c == "»": prof = max(0, prof - 1)
        if prof == 0 and c in ".!?…»" and i + 2 < len(t) and t[i + 1] == " " and (t[i + 2].isupper() or t[i + 2] == "«"):
            tagli.append(i + 1)
    if tagli:
        k = tagli[-1]; d, r = t[:k].strip(), t[k:].strip()
        if len(d) >= 15 and len(r) >= 2 and len(r) <= 0.75 * len(t): return d, r
    # battute di una frase sola (17/12/2026, sera): si scopre quello che viene dopo i due punti, o dopo «perché»
    u = t
    if u.startswith("«") and u.count("«") == 1 and re.search(r"»[.!]?$", u): u = u[1:].rstrip(".!").rstrip("»").strip()  # tutta tra virgolette
    if "«" not in u:
        m = re.search(r": ", u)
        if m and m.start() >= 15 and 8 <= len(u) - m.end() <= 100: return u[:m.start() + 1], u[m.end()].upper() + u[m.end() + 1:]
        m = re.search(r",? perché ", u)
        if m and m.start() >= 15 and 8 <= len(u) - m.end() <= 80: return u[:m.start()] + "…", "…perché " + u[m.end():]
    return t, ""

def esistenti():
    """Le classiche già nel libro (TESTI in modulo.js), lette eseguendo il modulo con un motore finto."""
    js = r"""
const fs=require('fs');let mod=null;
global.localStorage={getItem:()=>null,setItem:()=>{}};global.document={currentScript:null,getElementById:()=>null};
global.FM={registra:m=>{mod=m},io:()=>'x',datiModulo:()=>({}),esc:s=>s,aperture:()=>0,salvaModulo:()=>{}};
global.fetch=undefined;
eval(fs.readFileSync(process.argv[1],'utf8'));
process.stdout.write(JSON.stringify({el:mod.elenco.slice(0,mod.classiche||mod.elenco.length),capitoli:mod.capitoli}));"""
    out = subprocess.run(["node", "-e", js, os.path.join(LIBRO, "modulo.js")], capture_output=True, text=True, check=True).stdout
    return json.loads(out)

def main():
    g = json.load(open(os.path.join(QUI, "grezzo.json"), encoding="utf-8"))
    es = esistenti()
    voci = []
    # 1) dal grezzo alle voci: testo pulito, sezione, capitolo, età, divisione in domanda e risposta
    for rac, _ in RACCOLTE:
        for e in g[rac]:
            t = pulisci(e["t"]); s = pulisci(e.get("s", "")); sez = e.get("sez") or ""
            if rac == "grande": t = re.sub(r"^[A-ZÀ-Ü][^:«?!.]{1,45}:\s+", "", t)  # «Titolo: testo»
            v = {"id": f"{rac}-{e['n']}", "raccolta": rac, "n": e["n"], "sezione": sez, "testo": t}
            if s: v["spiegazione"] = s
            stile = re.match(r"Nello stile di (.+)", sez)
            if stile: v["stile"] = stile.group(1); v["sezione"] = ""
            if rac == "proietti": stile = True; v["stile"] = "Gigi Proietti"
            # il capitolo
            cap = "comici" if stile else SEZIONI.get(rac, {}).get(sez)
            if cap is None:
                n = norma(t); cap = next((c for c, rx in PAROLE if re.search(rx, n)), None)
                if not cap: cap = "freddure" if DOMANDA.match(t) and len(t) < 140 else "storielle"
            motivi = []
            if cap.startswith("ESCLUSO:"): motivi.append(cap[8:]); cap = None
            v["capitolo"] = cap
            # l'età
            n = " " + re.sub(r"[^\w]+", " ", t.lower()) + " "  # con gli accenti: «papà» non è «papa»
            per = [m for rx, m in GRANDI if re.search(rx, n)]
            if re.search(PERSONE, n): per.append("nomina una persona vera")
            if rac == "proietti": per = []  # raccolta «da leggere in famiglia», scelta dalla famiglia: non si filtra
            v["eta"] = "grandi" if per else "tutti"
            if per: motivi.append("per grandi: " + ", ".join(dict.fromkeys(per)))
            d, r = dividi(t, rac, sez); v["d"] = d
            if r: v["r"] = r
            v["_motivi"] = motivi
            voci.append(v)
    # 2) voci fatte con lo stampino: lo stesso pezzo di frase (4 parole di fila, non in apertura) in 6 o più voci della stessa raccolta
    for rac, _ in RACCOLTE:
        conta = collections.Counter(); grammi = {}
        for v in voci:
            if v["raccolta"] != rac: continue
            w = norma(v["testo"]).split()  # contano solo i pezzi con almeno 3 parole piene: «qual è il colmo per» e simili no
            gs = {x for x in (tuple(w[i:i + 4]) for i in range(len(w) - 3)) if sum(1 for p in x if p not in VUOTE and len(p) > 2) >= 3}
            grammi[v["id"]] = gs; conta.update(gs)
        for v in voci:
            if rac != "proietti" and v["raccolta"] == rac and any(conta[x] >= 6 for x in grammi[v["id"]]):
                v["_motivi"].append("fatta con lo stampino (frasi ripetute uguali in molte voci della raccolta)")
    # spiegazioni con la grammatica rotta (stampino): non si mostrano
    for v in voci:
        if "spiegazione" in v and re.search(r"\b(da|su|di|a|in) (il|la|lo|i|gli|le|l')\b", v["spiegazione"]): v["spiegazione_rotta"] = True
    # 3) doppioni: prima le classiche già nel libro, poi le raccolte in ordine
    visto_t, visto_d, visto_r = {}, {}, {}
    indice = collections.defaultdict(list); insiemi = {}
    def registra(id_, testo, d, r):
        visto_t[norma(testo)] = id_; visto_d[norma(d)] = id_
        if r: visto_r[norma(r)] = id_
        p = parole(testo); insiemi[id_] = p
        for w in p: indice[w].append(id_)
    STAMPO = ("attori", "contA", "contB")  # raccolte «alla maniera di»: tante voci rifatte sulla stessa traccia, basta meno somiglianza
    def simile(testo, rac):
        p = parole(testo)
        if len(p) < 3: return None
        conti = collections.Counter()
        for w in p:
            l = indice.get(w, ())
            if len(l) < 400: conti.update(l)
        for id_, c in conti.most_common(5):
            q = insiemi[id_]; j = c / len(p | q)
            soglia = 0.4 if rac in STAMPO or id_.split("-")[0] in STAMPO else 0.6
            if j >= soglia or (c >= 4 and c / min(len(p), len(q)) >= 0.85): return id_
        return None
    for i, x in enumerate(es["el"]):
        registra("libro-" + str(i), x["d"] + " " + x.get("r", ""), x["d"], x.get("r", ""))
    for v in voci:
        if v["_motivi"]: continue
        if len(v["d"]) + len(v.get("r", "")) > LUNGA: v["_motivi"].append("troppo lunga per una pagina del libro"); continue
        k = norma(v["testo"])
        dop = visto_t.get(k) or (visto_d.get(norma(v["d"])) if v["d"] == v["testo"] else None)  # stessa domanda con un'altra risposta: è un'altra barzelletta
        if not dop and v.get("r") and norma(v["r"]) in visto_r:
            if DOMANDA.match(v["d"]) or v["raccolta"] == "colmi2" or len(parole(v["r"])) >= 2: dop = visto_r[norma(v["r"])]  # stessa battuta con un'altra domanda
            else: v["d"], _ = v["testo"], v.pop("r")  # una risposta corta comune («Sì.»): resta intera
        if not dop: dop = simile(v["testo"], v["raccolta"])
        if dop: v["doppione_di"] = dop; continue
        registra(v["id"], v["testo"], v["d"], v.get("r", ""))
    # 3b) la seconda selezione: voto, stessa domanda al massimo due volte, «Come i comici» solo le più brevi
    buone = [v for v in voci if not v["_motivi"] and "doppione_di" not in v]
    for v in buone:
        v["voto"] = voto(v)
        if v["voto"] < SOGLIA: v["_scarto"] = f"voto {v['voto']} sotto la soglia {SOGLIA}"
    # nessun capitolo resta troppo corto: sotto MIN_CAP si ripescano le migliori tra le scartate per il voto (da 3 in su), le più brevi prima
    for c in set(v["capitolo"] for v in buone):
        dentro = sum(1 for v in buone if v["capitolo"] == c and "_scarto" not in v)
        for v in sorted((v for v in buone if v["capitolo"] == c and "_scarto" in v and v["voto"] >= 3 and BASE[v["raccolta"]] >= 3), key=lambda v: (-v["voto"], len(v["testo"]), v["id"]))[:max(0, MIN_CAP - dentro)]: del v["_scarto"]
    quante = collections.Counter()
    for v in sorted((v for v in buone if "_scarto" not in v and v.get("r")), key=lambda v: -v["voto"]):
        quante[norma(v["d"])] += 1
        if quante[norma(v["d"])] > STESSA_DOMANDA: v["_scarto"] = f"la stessa domanda c'è già {STESSA_DOMANDA} volte"
    com = sorted((v for v in buone if "_scarto" not in v and v["capitolo"] == "comici"), key=lambda v: (-v["voto"], len(v["testo"]), v["id"]))
    com = [v for v in com if v["raccolta"] != "proietti"]  # le 200 «nello stile di Proietti» restano tutte, fuori dal conto
    for v in com[COMICI:]: v["_scarto"] = f"«Come i comici»: oltre le {COMICI} migliori"
    # 4) lo stato e i file
    libro = collections.OrderedDict()
    for v in voci:
        m = v.pop("_motivi")
        if m: v["stato"] = "escluso"; v["motivo"] = "; ".join(m)
        elif "doppione_di" in v: v["stato"] = "doppione"
        elif "_scarto" in v: v["stato"] = "scartata"; v["motivo"] = v.pop("_scarto")
        else:
            v["stato"] = "nel libro"
            s = "" if v.get("spiegazione_rotta") or v.get("stile") else v.get("spiegazione", "")  # quelle «alla maniera di» parlano del comico: nel libro no
            v["_riga"] = [v["d"], v.get("r", "")] + ([s] if s else [])
            libro.setdefault(v["capitolo"], []).append(v)
        v.pop("spiegazione_rotta", None)
    # i volumi: in ogni capitolo prima le voci col voto più alto; i capitoli intrecciati in proporzione, così ogni volume
    # (400 testi) ha un po' di tutti i capitoli e il primo, scaricato all'apertura, ha le migliori
    ordine = list(dict.fromkeys([c["id"] for c in es["capitoli"]] + NUOVI))  # i capitoli del libro (quelli nuovi ci sono già: una volta sola)
    fila = []
    for c in ordine:
        l = sorted(libro.get(c, []), key=lambda v: (-v["voto"], v["id"]))
        fila += [((k + 0.5) / len(l), ordine.index(c), v) for k, v in enumerate(l)]
    fila = [v for _, _, v in sorted(fila, key=lambda x: (x[0], x[1]))]
    volumi = [fila[i:i + VOLUME] for i in range(0, len(fila), VOLUME)]
    for n, vol in enumerate(volumi, 1):
        for v in vol: v["volume"] = n
    with open(os.path.join(QUI, "catalogo.jsonl"), "w", encoding="utf-8") as f:
        for v in voci: f.write(json.dumps({k: x for k, x in v.items() if k != "_riga"}, ensure_ascii=False) + "\n")
    for f in os.listdir(LIBRO):
        if re.fullmatch(r"testi(-\d+)?\.json", f): os.remove(os.path.join(LIBRO, f))
    def capitoli(vol):
        out = {}
        for v in vol: out.setdefault(v["capitolo"], []).append(v["_riga"])
        return {c: out[c] for c in ordine if c in out}
    for n, vol in enumerate(volumi, 1):
        testi = {"volume": n, "capitoli": capitoli(vol)}
        if n == 1:  # il primo volume sta nel file principale, con i numeri di tutto il libro
            testi = {"fatto": "2026-12-17", "nota": "Generato da catalogo/costruisci.py: non modificare a mano.", "volumi": len(volumi),
                     "totale": len(fila), "per_capitolo": {c: len(libro[c]) for c in ordine if c in libro}, **testi}
        with open(os.path.join(LIBRO, "testi.json" if n == 1 else f"testi-{n}.json"), "w", encoding="utf-8") as f:
            json.dump(testi, f, ensure_ascii=False, separators=(",", ":"))
    # riepilogo
    righe = ["# Catalogo delle barzellette: riepilogo", "", "Generato da `costruisci.py` (non modificare a mano). Le voci: `catalogo.jsonl`.", "",
             "| Raccolta | Voci | Nel libro | Doppioni | Escluse | Scartate (selezione) |", "|---|---:|---:|---:|---:|---:|"]
    tot = collections.Counter()
    for rac, nome in RACCOLTE:
        c = collections.Counter(v["stato"] for v in voci if v["raccolta"] == rac); n = sum(c.values())
        tot.update(c); tot["voci"] += n
        righe.append(f"| {nome} | {n} | {c['nel libro']} | {c['doppione']} | {c['escluso']} | {c['scartata']} |")
    righe.append(f"| **Totale** | **{tot['voci']}** | **{tot['nel libro']}** | **{tot['doppione']}** | **{tot['escluso']}** | **{tot['scartata']}** |")
    righe += ["", f"Nel libro in {len(volumi)} volumi da {VOLUME} (l'ultimo più corto): il primo si scarica all'apertura, gli altri mentre si legge."]
    righe += ["", f"Più le {len(es['el'])} classiche già scritte nel libro (in `modulo.js`).", "", "## Nel libro, per capitolo", "", "| Capitolo | Nuove |", "|---|---:|"]
    for c in ordine:
        if c in libro: righe.append(f"| {c} | {len(libro[c])} |")
    righe += ["", "## La seconda selezione: perché sono scartate", "", "| Motivo | Voci |", "|---|---:|"]
    for m, n in collections.Counter(re.sub(r"voto -?\d+", "voto basso", v["motivo"]) for v in voci if v["stato"] == "scartata").most_common(): righe.append(f"| {m} | {n} |")
    righe += ["", "## Perché sono escluse (una voce può averne più d'uno)", "", "| Motivo | Voci |", "|---|---:|"]
    mot = collections.Counter()
    for v in voci:
        if v["stato"] == "escluso":
            for m in re.split(r"; |, |: ", v["motivo"]):
                if m != "per grandi": mot[m] += 1
    for m, n in mot.most_common(): righe.append(f"| {m} | {n} |")
    open(os.path.join(QUI, "RIEPILOGO.md"), "w", encoding="utf-8").write("\n".join(righe) + "\n")
    print("\n".join(righe))
    for f in sorted(os.listdir(LIBRO)):
        if re.fullmatch(r"testi(-\d+)?\.json", f): print(f, os.path.getsize(os.path.join(LIBRO, f)), "byte")

if __name__ == "__main__":
    main()
