#!/usr/bin/env python3
"""Muoviti — pubblicazione (serve terser, come per Family: sorgenti/comprimi.py).
Uso: python3 sorgenti/muoviti/pubblica.py
Legge sorgenti/muoviti/index.html, calcola la versione dal contenuto e scrive
muoviti/index.html, muoviti/sw.js, muoviti/version.json, muoviti/manifest.webmanifest.
Dopo il push su main, GitHub Pages pubblica e l'app sull'iPhone si aggiorna da sola."""
import hashlib, json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
SRC, OUT = R/"sorgenti/muoviti", R/"muoviti"
html = (SRC/"index.html").read_text(encoding="utf-8")
icons = b"".join((OUT/f"icon-{n}.png").read_bytes() for n in (180, 192, 512))
# Family · Regia vive dentro Muoviti: il motore comune e il generatore di QR arrivano qui accanto a index.html
import shutil, sys
sys.path.insert(0, str(R/"sorgenti")); from comprimi import comprimi, LOCK
# (20/12/2026) gli stessi file compressi delle app di Family (sorgenti/comprimi.py): prima qui arrivavano interi
for da, a in (("sorgenti/family/motore.js", "family-motore.js"), ("licenze/qrcode.js", "family-qr.js"),
              ("sorgenti/family/vicino.js", "vicino.js"),      # «📍 Vicine» (lo stesso file delle app di Family)
              ("sorgenti/family/mappa.js", "mappa.js"),        # la mappa di Torino a riquadri (i dati stanno in muoviti/mappa/)
              ("sorgenti/family/percorso.js", "percorso.js"),  # «Percorso»: da dove a dove con i cambi
              ("sorgenti/family/mezzi.js", "mezzi.js"),        # prova delle posizioni dei mezzi (Regia → Collegamenti)
              ("sorgenti/family/disegni.js", "disegni.js"),    # disegni animati delle pagine
              ("sorgenti/family/festa.js", "festa.js"),        # la piccola festa: 24 dicembre e compleanni
              ("sorgenti/family/avvisi.js", "avvisi.js")):     # avvisi GTT (scioperi, interruzioni) letti solo quando servono
    (OUT/a).write_text(comprimi((R/da).read_text(encoding="utf-8"), a), encoding="utf-8")
shutil.copyfile(R/"licenze/LICENSE-qrcode.txt", OUT/"LICENSE-qrcode.txt")
icons += (OUT/"family-motore.js").read_bytes() + (OUT/"family-qr.js").read_bytes() + (OUT/"vicino.js").read_bytes() + (OUT/"mappa.js").read_bytes() + (OUT/"percorso.js").read_bytes() + (OUT/"mezzi.js").read_bytes() + (OUT/"disegni.js").read_bytes() + (OUT/"festa.js").read_bytes() + (OUT/"avvisi.js").read_bytes()
campana = (R/"sorgenti/campanello/avviso.js").read_text(encoding="utf-8")  # 🔔 il campanello: l'avviso e il numero ad app chiusa, in fondo al service worker (lo stesso delle app di Family)
cat = [x for x in json.loads((R/"sorgenti/family/moduli/catalogo.json").read_text(encoding="utf-8")) if not x["id"].startswith("_")]
servizio = (R/"sorgenti/campanello/servizio.js").read_text(encoding="utf-8")  # il codice da incollare su Cloudflare: si copia da Regia → Campanello
icons += json.dumps(cat).encode() + campana.encode() + servizio.encode()
icons += b"".join(f.read_bytes() for f in sorted((R/"sorgenti/family/moduli").rglob("*.js")) if f.is_file())  # i moduli (Turni…) sono caricati con ?v=versione
ver = hashlib.sha1(html.encode() + icons + pathlib.Path(__file__).read_bytes() + LOCK.read_bytes() + (R/"sorgenti/comprimi.py").read_bytes()).hexdigest()[:10]
# gli script scritti dentro index.html restano interi: compressi, la pagina Carte in scuro perdeva contrasto (contrasto_t); valgono 26 KB
(OUT/"index.html").write_text(html.replace("__VER__", ver).replace("__CATALOGO__", json.dumps(cat, ensure_ascii=False).replace("</", "<\\/")).replace("__SERVIZIO__", json.dumps(servizio, ensure_ascii=False).replace("</", "<\\/")), encoding="utf-8")
(OUT/"version.json").write_text(json.dumps({"v": ver}), encoding="utf-8")
(OUT/"manifest.webmanifest").write_text(json.dumps({
  "name": "Muoviti", "short_name": "Muoviti",
  "description": "Trasporti GTT: passaggi in tempo reale, piano e avvisi",
  "start_url": "./", "scope": "./", "display": "standalone",
  "background_color": "#000000", "theme_color": "#000000", "lang": "it",
  "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]
}, ensure_ascii=False, indent=1), encoding="utf-8")
(OUT/"sw.js").write_text(f"""// Muoviti: funziona anche senza internet. Versione {ver}
const CACHE = 'muoviti-{ver}';
const FILES = ['./', './index.html', './family-motore.js', './family-qr.js', './vicino.js', './mappa.js', './percorso.js', './mezzi.js', './disegni.js', './festa.js', './avvisi.js', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png'];
self.addEventListener('install', e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, {{ cache: 'reload' }})))).then(() => self.skipWaiting())); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('muoviti-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  if (u.origin === self.location.origin && u.pathname.includes('/family/moduli/')) {{ // moduli di Family e catalogo: dalla rete, senza rete l'ultima copia
    const chiave = u.pathname.endsWith('.json') ? u.origin + u.pathname : e.request; // il catalogo una copia sola
    e.respondWith(fetch(e.request).then(r => {{ if (r.ok) {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put(chiave, cp)); return r; }} return caches.open(CACHE).then(c => c.match(chiave, {{ ignoreSearch: true }})).then(h => h || r); }}).catch(() => caches.open(CACHE).then(c => c.match(chiave, {{ ignoreSearch: true }})).then(h => h || Response.error())));  // anche con un errore del sito (404, 500) vale l'ultima copia buona
    return; }}
  if (u.origin !== self.location.origin || !u.pathname.includes('/muoviti/')) return; // altri siti e altre app: sempre dalla rete
  if (/(version|avvisi-gtt|novita)\\.json$/.test(u.pathname) || u.pathname.includes('/muoviti/mappa/')) return; // dati che cambiano: sempre dalla rete, mai in cache
  if (/\\/(fermate|strade)\\.json$/.test(u.pathname)) {{ // fermate e vie GTT (cambiano ogni settimana): dalla rete, senza rete l'ultima copia
    e.respondWith(fetch(e.request).then(r => {{ if (r.ok) {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put(u.origin + u.pathname, cp)); }} return r; }}).catch(() => caches.open(CACHE).then(c => c.match(u.origin + u.pathname)).then(h => h || Response.error())));
    return; }}
  if (e.request.mode === 'navigate') {{ // rete con limite di 3 s, poi copia salvata
    const rete = fetch(e.request, {{ cache: 'no-store' }}).then(r => {{ if (r.ok) {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put('./index.html', cp)); }} return r; }});
    const limite = new Promise(ok => setTimeout(ok, 3000)).then(() => caches.match('./index.html'));
    e.respondWith(Promise.race([rete.catch(() => caches.match('./index.html')), limite.then(h => h || rete)]).then(r => r || rete));
    return; }}
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {{ if (r.ok) {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); }} return r; }}).catch(() => caches.open(CACHE).then(c => c.match(e.request, {{ ignoreSearch: true }})).then(h => h || Response.error()))));  // senza rete: la copia installata (es. family-motore.js senza ?v=)
}});
""" + comprimi(campana, "avviso.js"), encoding="utf-8")
import re, shutil, subprocess, tempfile
js = re.search(r"<script>(\{.*\})</script></body>", (OUT/"index.html").read_text(encoding="utf-8"), re.S)
if js and shutil.which("node"):
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f: f.write(js.group(1))
    r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
    if r.returncode: raise SystemExit("ERRORE di sintassi JavaScript:\n" + r.stderr)
print("Muoviti pubblicata, versione", ver)
