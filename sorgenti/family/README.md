# 👪 Family — sorgenti

Web app per iPhone (GitHub Pages) che mette in comunicazione la famiglia. Una **Regia** per chi la sviluppa e cinque **ingressi** per i membri, tutti dallo stesso codice.

| App | Indirizzo | Note |
|---|---|---|
| 🧭 Regia | https://f6kd4bp6sr-stack.github.io/mie-app/family/ | bacheca, messaggi, profili, richieste, sezione personale con Muoviti e sviluppo, versioni |
| Ingresso A–E | https://f6kd4bp6sr-stack.github.io/mie-app/family/a/ … `/e/` | ogni ingresso ha icona e colore propri; `e` è in versione semplificata |

Installazione: Safari → Condividi → «Aggiungi alla schermata Home».

## Privacy
- Nel codice pubblico non ci sono nomi: gli ingressi hanno solo una lettera. L'abbinamento lettera ↔ persona esiste solo sul telefono di Regia.
- Messaggi, nomi, tratte e richieste viaggiano cifrati (AES-GCM 256 bit) in spazi GitHub privati di un **account dedicato a Family**, mai l'account di questa repository.
- La chiave di famiglia arriva su ogni telefono solo con il QR generato da Regia.
- Il benvenuto di ogni ingresso dice chiaramente cosa vede Regia.

## Struttura
- `app.html` — guscio comune: pagine di Regia e pagine dei membri, memoria sul telefono (chiavi `fm-<ingresso>-…`), aggiornamento automatico.
- `pubblica.py` — profili (colori, versione semplificata), icone, `sw.js`, `manifest`, `version.json` per ogni cartella; controlla la sintassi JS.
- Cartelle pubblicate: `family/` (Regia) e `family/a/` … `family/e/`. Cache `family-<ingresso>-<versione>`. Il service worker di Regia non tocca le sottocartelle.

## Aggiornare
1. Modificare `sorgenti/family/app.html` partendo sempre dall'ultima versione su `main`.
2. `python3 sorgenti/family/pubblica.py`
3. Commit e push su `main`. Ogni app ricarica la versione nuova all'apertura, una volta per sessione.

## Fasi
| Fase | Periodo | Contenuto | Stato |
|---|---|---|---|
| 0 — Fondamenta | 6–8 dic 2026 | cartelle, pubblicazione, guscio, icone, Regia con sezione personale | fatto |
| 1 — Motore e Regia | 9–14 dic | cifratura, spazi GitHub, QR, messaggi, Face ID, migrazione di Muoviti nella sezione personale | da fare |
| 2 — Le cinque app | 15–20 dic | primo avvio (benvenuto, interessi, tratte), check-in, trasporti, richieste | da fare |
| 3 — Collaudo | 21–24 dic | prove su ogni iPhone, revoca, biglietti con QR | da fare |
| 4 — Natale e oltre | dal 25 dic | installazione insieme, moduli scelti dalle richieste | da fare |

## Migrazione di Muoviti
Le app sulla schermata Home dell'iPhone hanno memorie separate: Regia non può leggere da sola le chiavi `mv-…` di Muoviti. Nella Fase 1 Muoviti riceve un pulsante «Esporta per Family» (codice o QR con casa, giorni, tratte, corse) e la sezione personale di Regia lo importa. Muoviti resta installata e funzionante finché la sezione nuova non è collaudata.

## Prima della Fase 1 (a cura di Marco)
- Creare un account GitHub dedicato a Family e una chiave (token) con il solo permesso **gist**. Non va mai scritta in questa repository: si inserisce in Regia e passa ai telefoni nel QR.
