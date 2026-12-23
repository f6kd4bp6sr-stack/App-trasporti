# Trasloco da mie-app

**Stato: trasloco concluso il 23/12/2026.** In mie-app Family, Muoviti, Carte, Festa e Stampa non ci sono più (ultima versione di là: commit `58d46ea` di mie-app).
Le app non sono ancora rilasciate, quindi il cambio di indirizzo non obbliga nessuno a reinstallare.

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
| 2 | `strumenti/migra.sh` (tolto dopo l'uso, resta nella storia): ramo «migrazione» con la storia delle sole parti spostate (217 modifiche); controllato che fermate e percorso non compaiano più nella storia | Claude | fatto il 20/12/2026 (restano solo gli elenchi pubblici GTT delle fermate di ogni linea) |
| 3 | Adeguamenti nel ramo «migrazione» (vedi sotto) | Claude | fatto il 20/12/2026 |
| 4 | Controllo completo in locale (`sh sorgenti/controlla.sh`) | Claude | fatto il 20/12/2026 |
| 5 | Ramo «migrazione» inviato e unito in `main` (nessuna pubblicazione: Pages spento, lavori solo a mano) | Claude | fatto il 20/12/2026 |
| 6 | GitHub → Settings → Pages → origine «GitHub Actions»; accendere gli orari nei due lavori automatici. Facoltativa la chiave segreta `NOMI_PRIVATI` per il controllo dei nomi (i nomi non stanno mai nel repository) | Marco (Pages), Claude (orari) | fatto il 20/12/2026 |
| 7 | Prima pubblicazione; prova su iPhone e iPad: Regia, un ingresso, Festa, Carte | Marco | chiuso da Marco il 23/12/2026 |
| 8 | In mie-app: spegnere «Avvisi GTT» e «Fermate GTT», togliere le cartelle spostate (sorgenti e pubblicate), lasciare un `LEGGIMI` che rimanda qui senza indirizzi (la riga è nel README) | Claude, con l'ok di Marco | fatto il 23/12/2026 |
| 9 | Aggiornare la skill app-family (dove sta il codice, indirizzi) e il documento di consegne | Marco (la skill è sua) | testo nuovo della skill consegnato a Marco il 23/12/2026, da caricare |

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

## Verifica dopo il trasloco (20/12/2026)
Ricontrollata tutta la procedura nel nuovo ambiente. Trovato e sistemato:
- **Avvisi GTT.** In mie-app il file degli avvisi stava nel repository, quindi se GTT non rispondeva restava la copia di prima. Qui il file
  si costruisce a ogni pubblicazione: se GTT non risponde ora si riprende la copia già pubblicata.
- **Motori di ricerca.** La pagina di Muoviti non aveva il divieto di indicizzazione (le altre sì): aggiunto, con un `robots.txt` e un controllo in `controlla.sh`.
- **Compressione.** Solo gli ingressi di Family erano compressi; Muoviti (con Regia) e Carte pubblicavano gli stessi file interi. Ora una sola
  compressione per tutti (`sorgenti/comprimi.py`): Muoviti da 699 a 516 KB (gli script scritti dentro la pagina di Muoviti restano interi: compressi facevano perdere contrasto alla pagina Carte in scuro), Carte da 436 a 322 KB.
- **Rami morti.** Tolti: lo script del trasloco e i suoi controlli nei lavori automatici; (i rami `migrazione` e `ripristino-regia`, già uniti in main, li cancella Marco da GitHub → Branches: da qui non si può);
  nel codice le linee già pronte della costruzione (`lineeDefault`, `lineeNuove`, segni `aggiunta-`/`linee-vuote`, `P.discese`, la voce «semplice»).
  L'elenco delle fermate di una linea (`percorsi.json`) ora vale per chiunque aggiunga quella linea, non più solo per chi l'aveva già pronta.
- **Configurazione.** `configurazione/app.json` viene controllata a ogni costruzione: lettere sole, colore valido, nessuna voce non prevista
  (quindi niente nomi, linee o fermate), telefoni scritti bene.
- **Collegamenti ad app che qui non ci sono.** Cercati in tutto il codice: nessuno. I soli collegamenti tra app sono Family ↔ Muoviti, Festa, Stampa, tutte qui.

Da sapere:
- Le prove veloci su GitHub non comprendono `aperti_marco_t`: misura al pixel le linguette di Muoviti e i caratteri del computer di GitHub
  sono più larghi di quelli dell'iPhone, quindi lì cade anche se l'app è a posto. Resta nel controllo completo (`sh sorgenti/controlla.sh`).
- GitHub spegne i lavori a orario di un repository pubblico dopo 60 giorni senza modifiche: basta una modifica o riaccenderli da Actions.
- Le due attività programmate vecchie «Muoviti: avvisi GTT» (scrivevano in mie-app) sono già spente da dicembre.
- Ogni app sulla schermata Home ha la sua memoria: la nuova installazione di Regia si ripristina con il codice di riserva (`FM1:`).
