#!/usr/bin/env python3
"""Muoviti — pubblicazione leggera (nessuna dipendenza).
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
import shutil
(OUT/"family-motore.js").write_text((R/"sorgenti/family/motore.js").read_text(encoding="utf-8"), encoding="utf-8")
shutil.copyfile(R/"licenze/qrcode.js", OUT/"family-qr.js"); shutil.copyfile(R/"licenze/LICENSE-qrcode.txt", OUT/"LICENSE-qrcode.txt")
shutil.copyfile(R/"sorgenti/family/vicino.js", OUT/"vicino.js")  # «📍 Vicine» (lo stesso file delle app di Family)
shutil.copyfile(R/"sorgenti/family/mappa.js", OUT/"mappa.js")  # la mappa di Torino a riquadri (i dati stanno in muoviti/mappa/)
shutil.copyfile(R/"sorgenti/family/percorso.js", OUT/"percorso.js")  # «Percorso»: da dove a dove con i cambi (lo stesso file delle app di Family)
shutil.copyfile(R/"sorgenti/family/disegni.js", OUT/"disegni.js")  # disegni animati delle pagine (gli stessi delle app di famiglia)
shutil.copyfile(R/"sorgenti/family/festa.js", OUT/"festa.js")  # la piccola festa: 24 dicembre e compleanni
shutil.copyfile(R/"sorgenti/family/avvisi.js", OUT/"avvisi.js")  # avvisi GTT (scioperi, interruzioni) letti solo quando servono
icons += (OUT/"family-motore.js").read_bytes() + (OUT/"family-qr.js").read_bytes() + (OUT/"vicino.js").read_bytes() + (OUT/"mappa.js").read_bytes() + (OUT/"percorso.js").read_bytes() + (OUT/"disegni.js").read_bytes() + (OUT/"festa.js").read_bytes() + (OUT/"avvisi.js").read_bytes()
cat = [x for x in json.loads((R/"sorgenti/family/moduli/catalogo.json").read_text(encoding="utf-8")) if not x["id"].startswith("_")]
icons += json.dumps(cat).encode()
icons += b"".join(f.read_bytes() for f in sorted((R/"sorgenti/family/moduli").rglob("*.js")) if f.is_file())  # i moduli (Turni…) sono caricati con ?v=versione
ver = hashlib.sha1(html.encode() + icons + pathlib.Path(__file__).read_bytes()).hexdigest()[:10]
(OUT/"index.html").write_text(html.replace("__VER__", ver).replace("__CATALOGO__", json.dumps(cat, ensure_ascii=False).replace("</", "<\\/")), encoding="utf-8")
(OUT/"version.json").write_text(json.dumps({"v": ver}), encoding="utf-8")
(OUT/"manifest.webmanifest").write_text(json.dumps({
  "name": "Muoviti", "short_name": "Muoviti",
  "description": "Tram 10, bus 60 + tram 10 e tram 3 GTT: passaggi in tempo reale, piano e avvisi",
  "start_url": "./", "scope": "./", "display": "standalone",
  "background_color": "#000000", "theme_color": "#000000", "lang": "it",
  "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]
}, ensure_ascii=False, indent=1), encoding="utf-8")
(OUT/"sw.js").write_text(f"""// Muoviti: funziona anche senza internet. Versione {ver}
const CACHE = 'muoviti-{ver}';
const FILES = ['./', './index.html', './family-motore.js', './family-qr.js', './vicino.js', './mappa.js', './percorso.js', './disegni.js', './festa.js', './avvisi.js', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png'];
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
  if (/(version|avvisi-gtt)\\.json$/.test(u.pathname) || u.pathname.includes('/muoviti/mappa/')) return; // dati che cambiano: sempre dalla rete, mai in cache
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
""", encoding="utf-8")
import re, shutil, subprocess, tempfile
js = re.search(r"<script>(\{.*\})</script></body>", (OUT/"index.html").read_text(encoding="utf-8"), re.S)
if js and shutil.which("node"):
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f: f.write(js.group(1))
    r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
    if r.returncode: raise SystemExit("ERRORE di sintassi JavaScript:\n" + r.stderr)
print("Muoviti pubblicata, versione", ver)
