#!/usr/bin/env python3
"""La pagina staccata da Family. Uso: python3 sorgenti/festa/pubblica.py
  festa/index.html    la festa di Natale (la pagina dei QR stampati sulle lettere): una pagina sola, niente service worker né manifest
Non carica niente dell'app di famiglia."""
import pathlib, shutil
R = pathlib.Path(__file__).resolve().parents[2]
(R / "festa").mkdir(exist_ok=True); shutil.copyfile(R / "sorgenti/festa/index.html", R / "festa/index.html")
print("festa/index.html")
