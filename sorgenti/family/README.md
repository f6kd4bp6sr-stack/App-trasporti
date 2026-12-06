# 👪 Family — sorgenti

Web app per iPhone (GitHub Pages) che mette in comunicazione la famiglia. **Regia** vive dentro **Muoviti** (pulsante 👪 nell'intestazione, o `muoviti/#family`); cinque **ingressi** per i membri, tutti con lo stesso motore.

| App | Indirizzo | Note |
|---|---|---|
| 🧭 Regia (dentro Muoviti) | https://f6kd4bp6sr-stack.github.io/mie-app/muoviti/#family | Bacheca, Messaggi, Check-in, Richieste, Collegamenti, Versioni; Muoviti resta com'è |
| Ingressi A–E | https://f6kd4bp6sr-stack.github.io/mie-app/family/a/ … `/e/` | icona e colore propri; `e` in versione semplificata |
| `family/` | rimando a Regia | il service worker della Fase 0 si toglie da solo |

Installazione: Safari → Condividi → «Aggiungi alla schermata Home», poi si apre dall'icona (le app sulla Home hanno memoria separata da Safari).

## Come funziona
- **Spazio di famiglia**: un gist segreto dell'**account GitHub dedicato a Family** (mai l'account di questa repository). Regia lo crea in «Collegamenti» con una chiave che ha il solo permesso *gist*.
- **Un file per telefono**: ognuno scrive solo `<lettera>.fm` (Regia `r.fm`) e legge gli altri, quindi niente conflitti.
- **Cifratura**: AES-GCM 256 bit, dati compressi prima; la chiave di famiglia viaggia solo nel codice/QR di collegamento (`FM1:…`), letto dalla fotocamera dell'ingresso (jsQR) o incollato.
- **Sincronizzazione**: all'apertura, al ritorno in primo piano, ogni 60 s ad app aperta, subito dopo ogni invio. Niente notifiche ad app chiusa.
- **Nomi**: li scrive Regia in «Collegamenti» e viaggiano cifrati nel suo file; nel codice ci sono solo le lettere.
- **Regia vede tutto** (anche le conversazioni tra membri, in sola lettura) e il benvenuto di ogni ingresso lo dichiara; il primo avvio chiede il consenso.
- **Telefono nuovo**: dopo il collegamento l'ingresso riprende i propri dati dal suo file.

## Ingressi
Primo avvio: benvenuto e consenso → collegamento (QR o codice) → interessi → tratte → «Cosa vorresti?» (diventa una richiesta per Regia). Poi: Family (casa), Messaggi, Check-in (con posizione facoltativa), Trasporti (tempo reale GTT con lo stesso motore di Muoviti, ripiego GPA; indirizzi → Mappe), Idee. Impostazioni: Face ID (stesso schema di Muoviti), ricollegamento, rifare profilo.

## Regia
Richieste: stato (approvata, in costruzione, pubblicata, rifiutata) e risposta che il membro vede; «Copia per Claude» prepara il testo per una sessione di sviluppo. Collegamenti: nomi, codici/QR, «Rinnova lo spazio» (telefono perso: prima rigenerare la chiave su GitHub).

## File
- `motore.js` — motore comune (cifratura, gist, sincronizzazione, messaggi, check-in, richieste, collegamento, interfacce comuni). Pubblicato in ogni ingresso e in `muoviti/family-motore.js`.
- `app.html` — ingresso dei membri (primo avvio, trasporti, Face ID, pagine).
- `pubblica.py` — scrive `family/a/` … `family/e/` e il rimando `family/`.
- Memoria sul telefono: `fm-cfg` (anche in IndexedDB `family`), `fm-mio`, `fm-tutti`, `fm-letti`, `fm-hash`, `fm-<lettera>-…`, `fm-lock-<lettera>`, `fm-regia-pg`.

## Aggiornare
1. Modificare `sorgenti/family/` partendo sempre dall'ultima versione su `main`.
2. `python3 sorgenti/family/pubblica.py` e poi `python3 sorgenti/muoviti/pubblica.py` (Regia usa lo stesso motore).
3. Commit e push su `main`: ingressi e Muoviti ricaricano la versione nuova all'apertura, una volta per sessione, mai mentre si scrive.

## Fasi
| Fase | Periodo | Contenuto | Stato |
|---|---|---|---|
| 0 — Fondamenta | 6 dic 2026 | cartelle, pubblicazione, icone | fatto |
| 1 — Motore e Regia | 6 dic 2026 | motore cifrato, Regia in Muoviti, ingressi completi, Face ID, trasporti | fatto |
| 2 — Rifinitura | 15–20 dic | prove su iPhone reali, ritocchi dalle prove | da fare |
| 3 — Collaudo | 21–24 dic | prove su ogni iPhone, rinnovo spazio, biglietti con QR | da fare |
| 4 — Natale e oltre | dal 25 dic | installazione insieme, moduli scelti dalle richieste | da fare |
