# ⚽ Calcio

Sezione 🗓️ **Per me** degli ingressi D, E ed F (`"solo": ["d","e","f"]`): la Serie A di chi tifa.

- **Si parte dalla scelta** (dal 10/12/2026, uguale per tutti; prima D ed E avevano squadre già pronte): «La tua squadra del cuore»,
  le venti della Serie A con lo stemma. Niente squadre pronte per lettera (`PRONTE = {}`).
- In fondo alla pagina: «⚽ Cambia squadra» (la nuova prende il posto della vecchia, le altre seguite restano), «➕ Segui un'altra»
  (fino a quattro in tutto: la pagina accanto, scorrendo di lato) e «✕ nome» per smettere di seguirne una. «Lascia com'è» annulla.
- **Il campo visto dall'alto** dietro tutta la pagina: un velo fisso (`#caCampo`, sotto il contenuto come lo sfondo delle
  Impostazioni) con erba a fasce e righe bianche; aree e cerchio sono disegni annidati che seguono la larghezza, così i cerchi
  restano cerchi. La classe `ca-campo` sulla radice rende trasparente il fondo della pagina; tutto sparisce uscendo dal Calcio
  (un osservatore si accorge che la pagina non c'è più). Testata della squadra, linguette e note stanno direttamente sull'erba.
  Nell'app di Marco («Da verificare») Family è un pannello che scorre: lì il velo sta dentro il pannello (`#caCampo.dentro`,
  `position:sticky`, alto zero con l'erba in assoluto) e la classe `ca-campo` va sul pannello, non sulla radice.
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

## I fischi (9/12/2026)
Aprendo la sezione suona il calcio d'inizio (`FM.suoni`, suono `calcio`). Mentre l'app è aperta (qualunque pagina) e una partita
seguita è in corso, il risultato si rilegge ogni minuto: se la squadra del cuore ha un gol in più rispetto alla lettura di meno di
5 minuti prima, fischio lungo e boato (`gol`) e striscia verde «GOL …» in cima alla pagina per due minuti e mezzo; `calcio` anche
quando la partita comincia, `fine` (tre fischi) quando finisce. Se segna l'altra squadra, o se un risultato viene corretto
all'indietro, niente. A telefono bloccato o app chiusa non si può: l'app non riceve niente quando non è aperta (servirebbe un
servizio che manda notifiche, che qui non c'è). Il ritardo dipende dalla fonte: di solito entro un minuto o due dal gol vero.

## Dove si gioca e dove vederla (11/12/2026)

- **Stadio.** Nella scheda della partita e nelle righe: `🏟️ stadio, città` (la città arriva in inglese dai dati: `cittaIt`).
- **Dove vederla.** I risultati non dicono chi trasmette in Italia, quindi `tv(data)` applica la regola dei diritti 2024–2029
  (verificata l'11/12/2026 per la stagione 2026/27): tutte le partite su DAZN; tre a giornata anche su Sky e NOW, di norma
  sabato 20:45, domenica 18:00 e lunedì 20:45 (ora italiana, calcolata con `Europe/Rome`). È una regola «di norma»: nelle
  giornate particolari le fasce di Sky possono cambiare, e l'app lo dice. Dopo giugno 2029 non mostra più niente.
- **In chiaro.** DAZN può trasmetterne gratis fino a cinque a stagione e le annuncia di volta in volta: dai dati non si può
  sapere, quindi «In chiaro?» lo spiega e rimanda ai siti ufficiali (Lega Serie A e DAZN). Per le partite già giocate
  resta solo lo stadio.

