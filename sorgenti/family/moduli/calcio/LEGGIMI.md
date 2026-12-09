# ⚽ Calcio

Sezione 🗓️ **Per me** degli ingressi D ed E (`"solo": ["d","e"]`): la Serie A di chi tifa.

- **D**: due squadre pronte (le due di Milano). La prima volta chiede «Per quale squadra tifi?»: quella scelta va per prima, l'altra
  è la pagina accanto (si scorre a destra e a sinistra, o si toccano le linguette). «cambia» in fondo rifà la domanda.
- **E**: una squadra sola (Juventus), nessuna domanda.
- Per tutti un'ultima pagina **🏆 Serie A**: classifica completa (le squadre seguite evidenziate) e le partite da 4 giorni fa a 8 avanti.

Pagina della squadra: posizione e punti, le ultime cinque (V N P), partita **in corso** (minuto, marcatori) o prossima, ultima partita,
ultime e prossime partite, classifica intorno alla squadra, giocatori (non disponibili: infortunati e squalificati; marcatori; tutta la
rosa per ruolo con presenze, gol, assist, cartellini). Toccando una partita: marcatori e formazioni (titolari, sostituzioni).

## Aggiornamento
Come gli orari dei mezzi, i dati si leggono dal telefono **a richiesta**:
- tasto «🔄 Aggiorna» e **trascinando la pagina verso il basso** (`aggiorna(true)`, usato da `app.html` per ogni ampliamento che lo espone);
- **da soli all'apertura dell'app** e quando ci si torna (`apertura()`, chiamata da `app.html` per gli ampliamenti accesi): non più di
  una volta ogni 5 minuti; **ogni minuto** se una partita di una squadra seguita è in corso (anche a pagina aperta);
- le rose (pesanti, ~250 KB a squadra) non più di una volta ogni 12 ore, o con «rileggi».

Se la rete o il servizio non rispondono resta l'ultima copia, con l'avviso «non riuscito». Le partite della pagina Serie A si
chiedono per un intervallo di giorni (`scoreboard?dates=AAAAMMGG-AAAAMMGG`); se il servizio lo rifiuta si ripiega sulle partite
del giorno (`scoreboard` senza date) e per un giorno non si riprova. Le partite delle squadre seguite arrivano comunque dai loro calendari.

## Dati
- Fonte: il servizio pubblico dei risultati di ESPN (`site.api.espn.com`, senza chiave e **non ufficiale**: può cambiare o smettere
  senza preavviso); gli stemmi da `a.espncdn.com`. I due indirizzi sono nella Content-Security-Policy di `app.html`.
  Squadre: Milan 103, Inter 110, Juventus 111. Non si invia nessun dato personale: solo la richiesta della pagina.
- Sul telefono (`localStorage`, chiave `fm-calcio-v1`): l'ultima copia dei dati pubblici. Non è cifrata né sincronizzata: non serve.
- Nei dati propri (cifrati): solo `{ squadre, tifo, chiesto }`.

Prove: `sorgenti/prove/calcio_t.py` (servizio finto, dati inventati).

## Tasti in cima alla pagina
`tasti()` dà i quattro tasti animati (partita in corso o prossima, posizione in classifica, giocatori non disponibili, ora
dell'ultimo aggiornamento) per la squadra della pagina aperta; `azione(nome)` fa la cosa: `partita`, `classifica`, `giocatori`, `aggiorna`.
