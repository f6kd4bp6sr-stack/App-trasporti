"""Compressione dei file JavaScript pubblicati, la stessa per tutte le app (Family, Muoviti con Regia, Carte).
I file passano da terser: via commenti e spazi, nomi locali accorciati; i nomi globali (FM, apri, pagina…) restano uguali.
terser è fissato in sorgenti/package.json (package-lock.json): se manca si installa da solo con «npm ci»; se non si può, la
costruzione si ferma (niente file pubblicati diversi da una volta all'altra)."""
import pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[1]
LOCK = R / "sorgenti/package-lock.json"
TERSER = R / "sorgenti/node_modules/terser/bin/terser"
def terser():
    if not TERSER.exists():
        if subprocess.run(["npm", "ci", "--prefix", str(R / "sorgenti"), "--no-audit", "--no-fund", "--silent"]).returncode or not TERSER.exists():
            sys.exit("serve terser per comprimere i file: esegui «npm ci --prefix sorgenti»")
    return str(TERSER)
_compressi = {}
def comprimi(js, dove):
    if js in _compressi: return _compressi[js]
    r = subprocess.run(["node", terser(), "--compress", "passes=2", "--mangle", "--ecma", "2020", "--comments", "/^!|@license|@preserve/"],
                       input=js, capture_output=True, text=True, encoding="utf-8")
    if r.returncode or not r.stdout.strip(): sys.exit(f"compressione non riuscita: {dove}\n{r.stderr[:500]}")
    _compressi[js] = r.stdout
    return r.stdout
def comprimi_html(html, dove):
    """Gli script dentro la pagina (non quelli con src); i segnaposto (__VER__, __PROFILO__…) restano com'erano."""
    return re.sub(r"<script>(.*?)</script>", lambda m: "<script>" + comprimi(m.group(1), dove).replace("</", "<\\/") + "</script>", html, flags=re.S)
