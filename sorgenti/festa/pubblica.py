#!/usr/bin/env python3
"""La festa di Natale (la pagina del QR sul biglietto): una pagina sola, staccata da Family. Uso: python3 sorgenti/festa/pubblica.py
Copia sorgenti/festa/index.html in festa/index.html. Niente service worker, niente manifest, niente altro."""
import pathlib, shutil
R = pathlib.Path(__file__).resolve().parents[2]
(R / "festa").mkdir(exist_ok=True)
shutil.copyfile(R / "sorgenti/festa/index.html", R / "festa/index.html")
print("festa/index.html")
