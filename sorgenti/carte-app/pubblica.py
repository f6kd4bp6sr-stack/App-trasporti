#!/usr/bin/env python3
"""«Carte» da sola — pubblicazione (nessuna dipendenza; rsvg-convert facoltativo per rifare le icone).

Scrive la cartella  carte/  alla radice: index.html, avvio.js, prima.js, app.js, motore.js e carte.js (le STESSE copie di Family: una sola
implementazione, qui solo montata da sola), carte-regole.json, sw.js, version.json, manifest e icone.
Uso:  python3 sorgenti/carte-app/pubblica.py
"""
import hashlib, json, pathlib, shutil, subprocess, sys
QUI = pathlib.Path(__file__).resolve().parent; RADICE = QUI.parent.parent; FAM = RADICE / "sorgenti" / "family"; OUT = RADICE / "carte"
ICONA = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2f58"/><stop offset="1" stop-color="#12142a"/></linearGradient>
<radialGradient id="m" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#fff3b0"/><stop offset=".55" stop-color="#e0b040"/><stop offset="1" stop-color="#8a6412"/></radialGradient></defs>
<rect width="512" height="512" fill="url(#f)"/>
<g transform="rotate(-14 256 256)"><rect x="118" y="96" width="200" height="290" rx="22" fill="#f6f1e2" stroke="#b8923a" stroke-width="8"/></g>
<g transform="rotate(10 256 256)"><rect x="196" y="110" width="200" height="290" rx="22" fill="#fbf7ea" stroke="#b8923a" stroke-width="8"/><rect x="216" y="130" width="160" height="250" rx="12" fill="none" stroke="#b8923a" stroke-width="3" opacity=".6"/></g>
<circle cx="256" cy="286" r="112" fill="#12142a"/><circle cx="256" cy="286" r="104" fill="none" stroke="url(#m)" stroke-width="14"/>
<text x="256" y="328" text-anchor="middle" font-family="Georgia,'Times New Roman',serif" font-weight="700" font-size="124" fill="#fff8dc">20</text></svg>'''
def main():
    OUT.mkdir(exist_ok=True)
    motore = (FAM / "motore.js").read_text(encoding="utf-8"); carte = (FAM / "moduli" / "carte" / "modulo.js").read_text(encoding="utf-8")
    regole = (FAM / "moduli" / "carte" / "regole.json").read_text(encoding="utf-8")
    fonti = {n: (QUI / n).read_text(encoding="utf-8") for n in ("index.html", "avvio.js", "prima.js", "app.js")}
    ver = hashlib.sha256("".join([motore, carte, regole] + list(fonti.values())).encode()).hexdigest()[:12]
    fonti["avvio.js"] = fonti["avvio.js"].replace("__VER__", ver)
    sys.path.insert(0, str(RADICE / "sorgenti")); from comprimi import comprimi  # (20/12/2026) compressi come in Family
    for n, t in fonti.items(): (OUT / n).write_text(comprimi(t, n) if n.endswith(".js") else t, encoding="utf-8")
    (OUT / "motore.js").write_text(comprimi(motore, "motore.js"), encoding="utf-8"); (OUT / "carte.js").write_text(comprimi(carte, "carte.js"), encoding="utf-8"); (OUT / "carte-regole.json").write_text(regole, encoding="utf-8")
    (OUT / "version.json").write_text(json.dumps({"v": ver}) + "\n", encoding="utf-8")
    (OUT / "manifest.webmanifest").write_text(json.dumps({"name": "Carte", "short_name": "Carte", "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait",
        "background_color": "#12142a", "theme_color": "#1b1f3a", "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (OUT / "sw.js").write_text("""/* «Carte» da sola: funziona anche senza rete. Prima la rete (così gli aggiornamenti arrivano), poi la copia sul telefono. */
const V = 'carte-%s', FILES = ['./', './index.html', './avvio.js', './prima.js', './app.js', './motore.js', './carte.js', './carte-regole.json', './manifest.webmanifest', './icon-180.png', './icon-192.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(V).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('carte-') && k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => { const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok) { const c = r.clone(); caches.open(V).then(k => k.put(e.request, c)); } return r; }).catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match('./index.html')))); });
""" % ver, encoding="utf-8")
    svg = OUT / "icon.svg"; svg.write_text(ICONA, encoding="utf-8")
    if shutil.which("rsvg-convert"):
        for n in (180, 192, 512): subprocess.run(["rsvg-convert", "-w", str(n), "-h", str(n), str(svg), "-o", str(OUT / f"icon-{n}.png")], check=True)
    elif not (OUT / "icon-512.png").exists(): sys.exit("manca rsvg-convert e le icone PNG non esistono ancora")
    print(f"carte/ pronta, versione {ver}")
if __name__ == "__main__": main()
