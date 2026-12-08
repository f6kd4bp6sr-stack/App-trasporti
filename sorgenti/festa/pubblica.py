#!/usr/bin/env python3
"""Le due pagine staccate da Family. Uso: python3 sorgenti/festa/pubblica.py
  festa/index.html    la festa di Natale (la pagina del QR sulla lettera): una pagina sola, niente service worker né manifest
  stampa/index.html   le lettere da stampare (mezzo A4 a colori): si apre da Regia, in Safari; con qr.js (libreria dei QR) e la sua licenza
Nessuna delle due carica qualcosa dell'app di famiglia."""
import pathlib, shutil
R = pathlib.Path(__file__).resolve().parents[2]
(R / "festa").mkdir(exist_ok=True); shutil.copyfile(R / "sorgenti/festa/index.html", R / "festa/index.html")
(R / "stampa").mkdir(exist_ok=True); shutil.copyfile(R / "sorgenti/stampa/index.html", R / "stampa/index.html")
shutil.copyfile(R / "licenze/qrcode.js", R / "stampa/qr.js"); shutil.copyfile(R / "licenze/LICENSE-qrcode.txt", R / "stampa/LICENSE-qrcode.txt")
print("festa/index.html stampa/index.html")
