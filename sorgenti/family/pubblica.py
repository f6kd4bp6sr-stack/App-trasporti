#!/usr/bin/env python3
"""Family — pubblicazione (nessuna dipendenza; rsvg-convert facoltativo per rifare le icone).
Uso: python3 sorgenti/family/pubblica.py
Legge sorgenti/family/app.html e scrive, con la stessa versione per tutti:
  family/            Regia (app di Marco)
  family/a/ … e/     un ingresso per ogni membro della famiglia
Ogni cartella riceve index.html, sw.js, version.json, manifest.webmanifest e le icone.
Nessun nome nel codice pubblico: l'abbinamento ingresso ↔ persona esiste solo sul telefono di Regia.
Dopo il push su main, GitHub Pages pubblica e le app si aggiornano da sole."""
import hashlib, json, pathlib, re, shutil, subprocess, sys, tempfile

R = pathlib.Path(__file__).resolve().parents[2]
SRC, OUT = R / "sorgenti/family", R / "family"

MEMBRI = [  # codice cartella, colore, versione semplificata
    {"code": "a", "colore": "#d9534f"},
    {"code": "b", "colore": "#2e86de"},
    {"code": "c", "colore": "#1e9e5a"},
    {"code": "d", "colore": "#8e44ad"},
    {"code": "e", "colore": "#ff7a59", "semplice": True},
]
REGIA = {"code": "r", "colore": "#1f3a5f"}

def profili():
    yield "", dict(REGIA, ruolo="regia", titolo="Regia", membri=MEMBRI)
    for m in MEMBRI:
        yield m["code"], dict(m, ruolo="membro", titolo="Family")

def icona_svg(colore, lettera):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
<rect width="512" height="512" rx="112" fill="{colore}"/>
<g fill="#fff" fill-opacity=".85"><circle cx="166" cy="196" r="50"/><path d="M88 410v-60a78 78 0 0 1 156 0v60z"/>
<circle cx="346" cy="196" r="50"/><path d="M268 410v-60a78 78 0 0 1 156 0v60z"/></g>
<g fill="#fff" stroke="{colore}" stroke-width="14"><circle cx="256" cy="262" r="42"/><path d="M190 424v-46a66 66 0 0 1 132 0v46z"/></g>
{f'<text x="256" y="104" font-family="Helvetica,Arial,sans-serif" font-size="64" font-weight="700" fill="#fff" text-anchor="middle">{lettera}</text>' if lettera else ''}
</svg>"""

def icone(cartella, colore, lettera):
    svg = cartella / "icon.svg"
    svg.write_text(icona_svg(colore, lettera), encoding="utf-8")
    if shutil.which("rsvg-convert"):
        for n in (180, 192, 512):
            subprocess.run(["rsvg-convert", "-w", str(n), "-h", str(n), str(svg), "-o", str(cartella / f"icon-{n}.png")], check=True)
    elif not (cartella / "icon-512.png").exists():
        sys.exit("manca rsvg-convert e le icone PNG non esistono ancora")

def sw(cache, salta_sottocartelle):
    filtro = "if (rel.includes('/')) return; // ingressi dei membri nelle sottocartelle: non toccarli\n  " if salta_sottocartelle else ""
    return f"""// Family: funziona anche senza internet. Cache {cache}
const CACHE = '{cache}';
const PREF = CACHE.replace(/-[0-9a-f]+$/, '-');
const FILES = ['./', './index.html', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png'];
self.addEventListener('install', e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, {{ cache: 'reload' }})))).then(() => self.skipWaiting())); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith(PREF) && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
const SCOPE = new URL(self.registration.scope).pathname;
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  if (u.origin !== self.location.origin || !u.pathname.startsWith(SCOPE)) return; // altri siti e altre app: sempre dalla rete
  const rel = u.pathname.slice(SCOPE.length);
  {filtro}if (rel.endsWith('version.json')) return; // sempre dalla rete, mai in cache
  if (e.request.mode === 'navigate') {{ // rete con limite di 3 s, poi copia salvata
    const rete = fetch(e.request, {{ cache: 'no-store' }}).then(r => {{ if (r.ok) {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put('./index.html', cp)); }} return r; }});
    const limite = new Promise(ok => setTimeout(ok, 3000)).then(() => caches.open(CACHE).then(c => c.match('./index.html')));
    e.respondWith(Promise.race([rete.catch(() => caches.open(CACHE).then(c => c.match('./index.html'))), limite.then(h => h || rete)]).then(r => r || rete));
    return; }}
  e.respondWith(caches.open(CACHE).then(c => c.match(e.request)).then(hit => hit || fetch(e.request).then(r => {{ if (r.ok) {{ const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); }} return r; }})));
}});
"""

def main():
    html = (SRC / "app.html").read_text(encoding="utf-8")
    ver = hashlib.sha1(html.encode() + pathlib.Path(__file__).read_bytes()).hexdigest()[:10]
    for sub, p in profili():
        d = OUT / sub if sub else OUT
        d.mkdir(parents=True, exist_ok=True)
        pagina = (html.replace("__VER__", ver).replace("__TITOLO__", p["titolo"]).replace("__COLORE__", p["colore"])
                      .replace("__PROFILO__", json.dumps(p, ensure_ascii=False)))
        (d / "index.html").write_text(pagina, encoding="utf-8")
        (d / "version.json").write_text(json.dumps({"v": ver}), encoding="utf-8")
        (d / "manifest.webmanifest").write_text(json.dumps({
            "name": p["titolo"], "short_name": p["titolo"], "start_url": "./", "scope": "./", "display": "standalone",
            "background_color": "#f6f4f0", "theme_color": p["colore"], "lang": "it",
            "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                      {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        (d / "sw.js").write_text(sw(f"family-{p['code']}-{ver}", salta_sottocartelle=not sub), encoding="utf-8")
        icone(d, p["colore"], "R" if not sub else "")
        # controllo della sintassi JavaScript
        js = re.search(r"<script>(.*?)</script>", pagina, re.S).group(1)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as t:
            t.write(js)
        for f in (t.name, str(d / "sw.js")):
            if shutil.which("node") and subprocess.run(["node", "--check", f]).returncode:
                sys.exit(f"errore di sintassi in {d}")
        print(f"ok  family/{sub + '/' if sub else ''}  ({p['titolo']}, {p['colore']})")
    print("versione", ver)

if __name__ == "__main__":
    main()
