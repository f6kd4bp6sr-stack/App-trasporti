#!/usr/bin/env python3
"""Family — pubblicazione degli ingressi (nessuna dipendenza; rsvg-convert facoltativo per rifare le icone).
Uso: python3 sorgenti/family/pubblica.py   (poi python3 sorgenti/muoviti/pubblica.py: Regia vive dentro Muoviti)
Scrive, con la stessa versione per tutti:
  family/a/ … family/f/   un ingresso per ogni membro: index.html, motore.js, jsqr.js, sw.js, version.json, manifest, icone
Nessun nome nel codice pubblico: l'abbinamento lettera ↔ persona esiste solo nel file cifrato di Regia."""
import hashlib, json, pathlib, re, shutil, subprocess, sys, tempfile

R = pathlib.Path(__file__).resolve().parents[2]
SRC, OUT = R / "sorgenti/family", R / "family"
JSQR = R / "licenze/jsqr.js"

# gli ingressi vengono da configurazione/app.json (solo lettere, colore e voci del profilo): nessuna linea o fermata già pronta,
# ognuno sceglie le sue sul telefono dopo la consegna (20/12/2026). L'abbinamento lettera ↔ persona è solo in Regia.
CONF = json.loads((R / "configurazione/app.json").read_text(encoding="utf-8"))
def controlla_conf(c):
    """La configurazione sbagliata ferma la costruzione con una frase chiara, invece di pubblicare un ingresso a metà."""
    ing = {k: v for k, v in c.get("app", {}).items() if v.get("tipo") == "ingresso"}
    if not ing: sys.exit("configurazione/app.json: nessun ingresso")
    for k, v in ing.items():
        if not re.fullmatch(r"[a-z]", k): sys.exit(f"configurazione/app.json: «{k}» non è una lettera sola (gli ingressi si chiamano solo con la lettera)")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(v.get("colore", ""))): sys.exit(f"configurazione/app.json: ingresso {k}, colore non valido")
        altro = set(v) - {"tipo", "colore", "percorso", "dispositivi"}
        if altro: sys.exit(f"configurazione/app.json: ingresso {k}, voci non previste: {sorted(altro)} (niente nomi, linee o fermate nella configurazione)")
        for d in v.get("dispositivi", []):
            if not (isinstance(d, list) and len(d) == 3 and isinstance(d[0], str) and all(isinstance(x, int) and 300 <= x <= 1400 for x in d[1:])): sys.exit(f"configurazione/app.json: ingresso {k}, telefono scritto male: {d}")
controlla_conf(CONF)
MEMBRI = [dict({"code": k, "colore": v["colore"]}, **{x: v[x] for x in ("percorso",) if x in v})
          for k, v in CONF["app"].items() if v.get("tipo") == "ingresso"]

def icona_svg(colore):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
<rect width="512" height="512" rx="112" fill="{colore}"/>
<g fill="#fff" fill-opacity=".85"><circle cx="166" cy="196" r="50"/><path d="M88 410v-60a78 78 0 0 1 156 0v60z"/>
<circle cx="346" cy="196" r="50"/><path d="M268 410v-60a78 78 0 0 1 156 0v60z"/></g>
<g fill="#fff" stroke="{colore}" stroke-width="14"><circle cx="256" cy="262" r="42"/><path d="M190 424v-46a66 66 0 0 1 132 0v46z"/></g>
</svg>"""

def icone(cartella, colore):
    svg = cartella / "icon.svg"
    svg.write_text(icona_svg(colore), encoding="utf-8")
    if shutil.which("rsvg-convert"):
        for n in (180, 192, 512):
            subprocess.run(["rsvg-convert", "-w", str(n), "-h", str(n), str(svg), "-o", str(cartella / f"icon-{n}.png")], check=True)
    elif not (cartella / "icon-512.png").exists():
        sys.exit("manca rsvg-convert e le icone PNG non esistono ancora")

def sw(cache):
    return f"""// Family: funziona anche senza internet. Cache {cache}
const CACHE = '{cache}';
const PREF = CACHE.replace(/-[0-9a-f]+$/, '-');
const FILES = ['./', './index.html', './avvio.js', './profilo.js', './app.js', './motore.js', './vicino.js', './mappa.js', './mezzi.js', './percorso.js', './disegni.js', './festa.js', './avvisi.js', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png'];
self.addEventListener('install', e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, {{ cache: 'reload' }})))).then(() => self.skipWaiting())); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith(PREF) && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
const SCOPE = new URL(self.registration.scope).pathname;
const MODULI = new URL('../moduli/', self.registration.scope).pathname;
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  if (u.origin === self.location.origin && u.pathname.startsWith(MODULI)) {{ // moduli e catalogo: dalla rete, senza rete l'ultima copia
    const chiave = u.pathname.endsWith('.json') ? u.origin + u.pathname : e.request; // il catalogo una copia sola
    e.respondWith(fetch(e.request).then(r => {{ if (r.ok) {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put(chiave, cp)); return r; }} return caches.open(CACHE).then(c => c.match(chiave, {{ ignoreSearch: true }})).then(h => h || r); }}).catch(() => caches.open(CACHE).then(c => c.match(chiave, {{ ignoreSearch: true }})).then(h => h || Response.error())));  // anche con un errore del sito (404, 500) vale l'ultima copia buona
    return; }}
  if (u.origin === self.location.origin && /\\/muoviti\\/(fermate|strade)\\.json$/.test(u.pathname)) {{ // fermate e vie GTT di «Fermate vicine» (cambiano ogni settimana): dalla rete, senza rete l'ultima copia
    const chiave = u.origin + u.pathname;
    e.respondWith(fetch(e.request).then(r => {{ if (r.ok) {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put(chiave, cp)); }} return r; }}).catch(() => caches.open(CACHE).then(c => c.match(chiave)).then(h => h || Response.error())));
    return; }}
  if (u.origin !== self.location.origin || !u.pathname.startsWith(SCOPE)) return; // GitHub, GTT e altre app: sempre dalla rete
  if (u.pathname.endsWith('version.json') || u.pathname.endsWith('/muoviti/avvisi-gtt.json') || u.pathname.endsWith('/muoviti/novita.json') || u.pathname.includes('/muoviti/mappa/')) return; // la mappa ha la sua memoria (fm-mappa), tenuta da mappa.js // sempre dalla rete, mai in cache
  if (e.request.mode === 'navigate') {{ // rete con limite di 3 s, poi copia salvata
    const rete = fetch(e.request, {{ cache: 'no-store' }}).then(r => {{ if (r.ok) {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put('./index.html', cp)); }} return r; }});
    const limite = new Promise(ok => setTimeout(ok, 3000)).then(() => caches.open(CACHE).then(c => c.match('./index.html')));
    e.respondWith(Promise.race([rete.catch(() => caches.open(CACHE).then(c => c.match('./index.html'))), limite.then(h => h || rete)]).then(r => r || rete));
    return; }}
  e.respondWith(caches.open(CACHE).then(c => c.match(e.request)).then(hit => hit || fetch(e.request).then(r => {{ if (r.ok) {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); }} return r; }}).catch(() => caches.open(CACHE).then(c => c.match(e.request, {{ ignoreSearch: true }})).then(h => h || Response.error()))));  // senza rete: la copia installata (es. motore.js senza ?v=)
}});
"""

def controlla_js(testo, dove):
    if not shutil.which("node"): return
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as t:
        t.write(testo)
    if subprocess.run(["node", "--check", t.name]).returncode:
        sys.exit(f"errore di sintassi in {dove}")

# ---------- compressione: sorgenti/comprimi.py, la stessa per tutte le app ----------
sys.path.insert(0, str(R / "sorgenti"))
from comprimi import comprimi, comprimi_html, LOCK
COMPRIMI = R / "sorgenti/comprimi.py"
INTERNI = ["avvio.js", "profilo.js", "app.js"]  # i tre <script> di app.html, in ordine
def main():
    html = (SRC / "app.html").read_text(encoding="utf-8")
    motore = (SRC / "motore.js").read_text(encoding="utf-8")
    controlla_js(motore, "motore.js")
    vicino = (SRC / "vicino.js").read_text(encoding="utf-8")  # «📍 Vicine», lo stesso file anche in Muoviti
    controlla_js(vicino, "vicino.js")
    mappa = (SRC / "mappa.js").read_text(encoding="utf-8")  # la mappa di Torino a riquadri (i dati stanno in muoviti/mappa/), la stessa in Muoviti
    controlla_js(mappa, "mappa.js")
    mezzi = (SRC / "mezzi.js").read_text(encoding="utf-8")  # i mezzi in movimento sulla mappa (23/12/2026), lo stesso file di Muoviti
    controlla_js(mezzi, "mezzi.js")
    percorso = (SRC / "percorso.js").read_text(encoding="utf-8")  # «Da dove a dove»: il percorso con i cambi (per chi ha "percorso" nel profilo)
    controlla_js(percorso, "percorso.js")
    disegni = (SRC / "disegni.js").read_text(encoding="utf-8")  # disegni animati delle pagine, gli stessi di Muoviti
    controlla_js(disegni, "disegni.js")
    avvisi = (SRC / "avvisi.js").read_text(encoding="utf-8")  # avvisi GTT letti solo quando servono
    controlla_js(avvisi, "avvisi.js")
    festa = (SRC / "festa.js").read_text(encoding="utf-8")  # la piccola festa: 24 dicembre e compleanni, la stessa in Muoviti
    controlla_js(festa, "festa.js")
    campana = (SRC.parent / "campanello/avviso.js").read_text(encoding="utf-8")  # 🔔 il campanello: l'avviso e il numero ad app chiusa, in fondo al service worker (lo stesso di Muoviti)
    mods = b"".join(f.read_bytes() for f in sorted((SRC / "moduli").rglob("*")) if f.is_file())
    perc = json.loads((SRC / "percorsi.json").read_text(encoding="utf-8"))  # elenchi delle fermate GTT per la simulazione del viaggio
    ver = hashlib.sha1(html.encode() + motore.encode() + vicino.encode() + mappa.encode() + mezzi.encode() + percorso.encode() + disegni.encode() + festa.encode() + avvisi.encode() + campana.encode() + mods + JSQR.read_bytes() + json.dumps(perc).encode() + pathlib.Path(__file__).read_bytes() + LOCK.read_bytes() + COMPRIMI.read_bytes()).hexdigest()[:10]
    html_c = comprimi_html(html, "app.html")
    motore_c, vicino_c, mappa_c, mezzi_c, percorso_c, disegni_c, festa_c, avvisi_c, jsqr_c = (comprimi(x, n) for x, n in ((motore, "motore.js"), (vicino, "vicino.js"), (mappa, "mappa.js"), (mezzi, "mezzi.js"),
        (percorso, "percorso.js"), (disegni, "disegni.js"), (festa, "festa.js"), (avvisi, "avvisi.js"), (JSQR.read_text(encoding="utf-8"), "jsqr.js")))
    for m in MEMBRI:
        p = dict(m, ruolo="membro", titolo="Family")
        p["percorsi"] = {l: v for l, v in perc.items() if not l.startswith("_")}  # elenchi delle fermate, per chi aggiunge quella linea
        d = OUT / m["code"]; d.mkdir(parents=True, exist_ok=True)
        pagina = html_c.replace("__VER__", ver).replace("__COLORE__", p["colore"]).replace("__PROFILO__", json.dumps(p, ensure_ascii=False).replace("</", "<\\/"))
        # (19/12/2026) i tre script della pagina vanno in file a parte (avvio.js, profilo.js, app.js), nello stesso ordine: così la pagina può
        # vietare ogni script scritto dentro l'HTML (niente 'unsafe-inline' in script-src) e un testo che arrivasse come codice non partirebbe
        interni = re.findall(r"<script>(.*?)</script>", pagina, re.S)
        assert len(interni) == len(INTERNI), f"script dentro app.html: {len(interni)}, attesi {len(INTERNI)}"
        for nome, js in zip(INTERNI, interni):
            (d / nome).write_text(js, encoding="utf-8"); controlla_js(js, f"family/{m['code']}/{nome}")
            pagina = pagina.replace("<script>" + js + "</script>", f'<script src="{nome}?v={ver}"></script>', 1)
        assert "<script>" not in pagina and "'unsafe-inline'; style-src" not in pagina
        (d / "index.html").write_text(pagina, encoding="utf-8")
        (d / "motore.js").write_text(motore_c, encoding="utf-8")
        (d / "vicino.js").write_text(vicino_c, encoding="utf-8")
        (d / "mappa.js").write_text(mappa_c, encoding="utf-8")
        (d / "mezzi.js").write_text(mezzi_c, encoding="utf-8")
        (d / "percorso.js").write_text(percorso_c, encoding="utf-8")
        (d / "disegni.js").write_text(disegni_c, encoding="utf-8")
        (d / "festa.js").write_text(festa_c, encoding="utf-8")
        (d / "avvisi.js").write_text(avvisi_c, encoding="utf-8")
        (d / "jsqr.js").write_text(jsqr_c, encoding="utf-8"); shutil.copyfile(R / "licenze/LICENSE-jsQR.txt", d / "LICENSE-jsQR.txt")
        (d / "version.json").write_text(json.dumps({"v": ver}), encoding="utf-8")
        (d / "manifest.webmanifest").write_text(json.dumps({
            "name": "Family", "short_name": "Family", "start_url": "./", "scope": "./", "display": "standalone",
            "background_color": "#ffffff", "theme_color": p["colore"], "lang": "it",
            "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                      {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        (d / "sw.js").write_text(sw(f"family-{m['code']}-{ver}") + comprimi(campana, "avviso.js"), encoding="utf-8")
        icone(d, p["colore"])
        controlla_js((d / "sw.js").read_text(), f"family/{m['code']}/sw.js")
        print(f"ok  family/{m['code']}/  ({p['colore']})")
    # ampliamenti: sorgenti/family/moduli/<id>/modulo.js → family/moduli/<id>.js (le cartelle «_…» sono modelli)
    MOD = OUT / "moduli"; shutil.rmtree(MOD, ignore_errors=True); MOD.mkdir()
    cat = json.loads((SRC / "moduli/catalogo.json").read_text(encoding="utf-8"))
    for voce in cat:
        if voce.get("pagina"): continue  # una pagina del motore che si accende come un modulo (Messaggi): nessun file da pubblicare
        f = SRC / "moduli" / voce["id"] / "modulo.js"
        if voce["id"].startswith("_") or not f.exists(): sys.exit(f"ampliamento «{voce['id']}» nel catalogo senza cartella")
        js = f.read_text(encoding="utf-8"); controlla_js(js, str(f)); (MOD / (voce["id"] + ".js")).write_text(comprimi(js, str(f)), encoding="utf-8")
    (MOD / "catalogo.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
    # dati che un controllo periodico aggiorna senza toccare il codice: sorgenti/family/moduli/<id>/regole.json → family/moduli/<id>-regole.json
    # e i testi che un modulo legge da solo (17/12/2026, il libro delle barzellette, a volumi): <id>/testi.json, testi-2.json… → family/moduli/<id>-testi….json
    for voce in cat:
        for r in sorted((SRC / "moduli" / voce["id"]).glob("*.json")):
            if re.fullmatch(r"regole|testi(-\d+)?", r.stem): json.loads(r.read_text(encoding="utf-8")); shutil.copyfile(r, MOD / (voce["id"] + "-" + r.name))
    print("ampliamenti:", ", ".join(v["id"] for v in cat) or "nessuno")
    print("versione ingressi", ver, "— ora esegui python3 sorgenti/muoviti/pubblica.py per aggiornare Regia")

if __name__ == "__main__":
    main()
