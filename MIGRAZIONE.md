# Trasloco da mie-app

**Stato: da fare.** Le app non sono ancora rilasciate, quindi il cambio di indirizzo non obbliga nessuno a reinstallare.
Fino al passo 7 le app restano pubblicate da mie-app come oggi.

Decisioni prese (20/12/2026):
- nome e indirizzo restano `App-trasporti` → `https://f6kd4bp6sr-stack.github.io/App-trasporti/`;
- spazio comune: niente cartelle per persona, le differenze solo in `configurazione/app.json` e nei moduli assegnati da Regia;
- Carte resta insieme a Family (stesso codice); se avrà un futuro suo, si ricostruisce da sola nel suo repository;
- dentro il sito le cartelle restano quelle di oggi (`muoviti/`, `family/`, `festa/`, `stampa/`, `carte/`).

| Passo | Che cosa | Chi | Stato |
|---|---|---|---|
| 1 | Sul computer di lavoro, `.migra-togli.txt` (mai nel repository) con i testi da togliere da tutta la storia: le fermate di casa di C ed E scritte oggi in `sorgenti/family/pubblica.py`, in ogni forma comparsa nella storia (il 20/12/2026: cinque forme, di tre ingressi) | Claude | da fare |
| 2 | `sh strumenti/migra.sh`: ramo locale «migrazione» con la storia delle sole parti spostate; controllare che le fermate non compaiano più (`git log -p -S`) | Claude | provato a vuoto il 20/12/2026: 217 modifiche portate, costruzione di tutte le app riuscita, prove `consegna_t` e `tutte_le_app_t` passate; unico file mancante gli avvisi GTT, che prepara il lavoro automatico |
| 3 | Adeguamenti nel ramo «migrazione» (vedi sotto) | Claude | da fare |
| 4 | Controllo completo in locale (`sh sorgenti/controlla.sh`) | Claude | da fare |
| 5 | `sh strumenti/migra.sh --invia` (solo il ramo), poi unione in `main` | Claude, con l'ok di Marco | da fare |
| 6 | GitHub → Settings → Pages → origine «GitHub Actions»; chiave segreta `NOMI_PRIVATI` (un nome per riga); accendere gli orari nei due lavori automatici | Marco (Pages e chiave), Claude (orari) | da fare |
| 7 | Prima pubblicazione; prova su iPhone e iPad: Regia, un ingresso, Festa, Carte | Marco | da fare |
| 8 | In mie-app: spegnere «Avvisi GTT» e «Fermate GTT», togliere le cartelle spostate (sorgenti e pubblicate), lasciare un `LEGGIMI` che rimanda qui senza indirizzi | Claude, con l'ok di Marco | da fare |
| 9 | Aggiornare la skill app-family (dove sta il codice, indirizzi) e il documento di consegne | Marco (la skill è sua) | da fare |

## Adeguamenti del passo 3
- `sorgenti/family/pubblica.py` legge colori, «percorso» e «senza» da `configurazione/app.json`; spariscono le linee e le fermate
  già pronte (C ed E le scelgono dall'app, o Regia le prepara nei dati cifrati).
- Le cartelle pubblicate non si salvano più: `.gitignore` le esclude, le costruisce il lavoro «Costruisci, prova e pubblica».
  In `muoviti/` restano solo i dati GTT (fermate, vie, linee, mappa).
- `sorgenti/controlla.sh`: via la parte «attendi» (pubblica GitHub) e i controlli sulle cartelle che non ci sono più nel repository.
- `sorgenti/prove/dispositivi_t.py` legge i telefoni da `configurazione/app.json`.
- README di Family e Muoviti: indirizzi nuovi.
- `strumenti/prove-veloci.txt`: le prove da fare a ogni pubblicazione (il controllo completo, circa 40 minuti, a mano o di notte).

## Che cosa serve per costruire
python3, node (terser fissato in `sorgenti/package-lock.json`: `cd sorgenti && npm ci`), rsvg-convert per le icone generate
(su Ubuntu `librsvg2-bin`), playwright con chromium per le prove. Le icone di Muoviti sono disegnate a mano e stanno in `muoviti/`.

## Rischi e come si evitano
- **Storia pubblica.** Le fermate di C ed E sono già nella storia pubblica di mie-app: il trasloco le toglie dalla storia nuova, non da quella vecchia.
  Per toglierle anche da mie-app servirebbe riscriverne la storia (lavoro a parte, da decidere).
- **Due siti per qualche giorno.** Tra i passi 7 e 8 le app esistono a due indirizzi: si installa solo dal nuovo.
- **Lavori automatici doppi.** Gli orari si accendono qui solo quando si spengono in mie-app (passi 6 e 8, lo stesso giorno).
