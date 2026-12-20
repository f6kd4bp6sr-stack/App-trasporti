# Trasloco da mie-app

**Stato: passi 1–6 fatti il 20/12/2026**: codice e storia qui, prove passate, pubblicazione accesa. Restano la prova sui telefoni (7) e lo spegnimento in mie-app (8).
Le app non sono ancora rilasciate, quindi il cambio di indirizzo non obbliga nessuno a reinstallare.
Fino al passo 7 le app restano pubblicate da mie-app come oggi.

Decisioni prese (20/12/2026):
- nome e indirizzo restano `App-trasporti` → `https://f6kd4bp6sr-stack.github.io/App-trasporti/`;
- spazio comune: niente cartelle per persona, le differenze solo in `configurazione/app.json` e nei moduli assegnati da Regia;
- Carte resta insieme a Family (stesso codice); se avrà un futuro suo, si ricostruisce da sola nel suo repository;
- dentro il sito le cartelle restano quelle di oggi (`muoviti/`, `family/`, `festa/`, `stampa/`, `carte/`);
- le app personali partono vuote: nessuna linea o fermata già pronta, solo l'app di Marco ha le sue; i nomi si assegnano alla consegna e
  restano sul telefono; B ha un iPhone 14 (390×844, con la tacca).

| Passo | Che cosa | Chi | Stato |
|---|---|---|---|
| 1 | Sul computer di lavoro, `.migra-togli.txt` (mai nel repository) con i testi da togliere da tutta la storia: le linee e fermate già pronte degli ingressi e il percorso di un ingresso, in ogni forma comparsa nella storia | Claude | fatto il 20/12/2026 |
| 2 | `sh strumenti/migra.sh`: ramo «migrazione» con la storia delle sole parti spostate (217 modifiche); controllato che fermate e percorso non compaiano più nella storia | Claude | fatto il 20/12/2026 (restano solo gli elenchi pubblici GTT delle fermate di ogni linea) |
| 3 | Adeguamenti nel ramo «migrazione» (vedi sotto) | Claude | fatto il 20/12/2026 |
| 4 | Controllo completo in locale (`sh sorgenti/controlla.sh`) | Claude | fatto il 20/12/2026 |
| 5 | Ramo «migrazione» inviato e unito in `main` (nessuna pubblicazione: Pages spento, lavori solo a mano) | Claude | fatto il 20/12/2026 |
| 6 | GitHub → Settings → Pages → origine «GitHub Actions»; accendere gli orari nei due lavori automatici. Facoltativa la chiave segreta `NOMI_PRIVATI` per il controllo dei nomi (i nomi non stanno mai nel repository) | Marco (Pages), Claude (orari) | fatto il 20/12/2026 |
| 7 | Prima pubblicazione; prova su iPhone e iPad: Regia, un ingresso, Festa, Carte | Marco | da fare |
| 8 | In mie-app: spegnere «Avvisi GTT» e «Fermate GTT», togliere le cartelle spostate (sorgenti e pubblicate), lasciare un `LEGGIMI` che rimanda qui senza indirizzi | Claude, con l'ok di Marco | da fare |
| 9 | Aggiornare la skill app-family (dove sta il codice, indirizzi) e il documento di consegne | Marco (la skill è sua) | da fare |

## Adeguamenti del passo 3 (fatti)
- `sorgenti/family/pubblica.py` legge gli ingressi da `configurazione/app.json` (colore, «percorso», «senza»); nessuna linea o fermata
  già pronta; via anche le «linee tolte», che non servono più.
- Le cartelle pubblicate non si salvano: `.gitignore` le esclude, le costruisce il lavoro «Costruisci, prova e pubblica».
  In `muoviti/` restano solo i dati GTT (fermate, vie, linee, mappa) e le icone disegnate.
- `sorgenti/controlla.sh`: via la parte «attendi»; il controllo delle chiavi guarda le cartelle costruite anche se non sono nel repository; costruisce anche Carte.
- `sorgenti/prove/dispositivi_t.py` legge i telefoni da `configurazione/app.json` (B: iPhone 14).
- Prove: le app partono vuote, quindi le prove che usano delle linee le aggiungono dopo l'ingresso (`entra(..., linee=[...])` in `base.py`),
  come farà ognuno dopo la consegna; le fermate di prova sono fermate qualsiasi delle linee, prese dai dati pubblici GTT.
- Indirizzi e riferimenti a `App-trasporti` nei README, nel testo per le richieste di modifica (`motore.js`) e in `package.json`.

## Che cosa serve per costruire
python3, node (terser fissato in `sorgenti/package-lock.json`: `cd sorgenti && npm ci`), rsvg-convert per le icone generate
(su Ubuntu `librsvg2-bin`), playwright con chromium per le prove. Le icone di Muoviti sono disegnate a mano e stanno in `muoviti/`.

## Rischi e come si evitano
- **Storia pubblica.** Le fermate già pronte di alcuni ingressi sono nella storia pubblica di mie-app: il trasloco le toglie dalla storia nuova, non da quella vecchia.
  Per toglierle anche da mie-app servirebbe riscriverne la storia (lavoro a parte, da decidere).
- **Due siti per qualche giorno.** Tra i passi 7 e 8 le app esistono a due indirizzi: si installa solo dal nuovo.
- **Lavori automatici doppi.** Gli orari si accendono qui solo quando si spengono in mie-app (passi 6 e 8, lo stesso giorno).
