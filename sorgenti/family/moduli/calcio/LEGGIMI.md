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
  Dal 23/12/2026 c'è in più `cur` (per ogni squadra, da quale curiosità ripartire la prossima volta): se manca si parte dalla prima,
  quindi le copie già salvate vanno bene così come sono.
- Nei dati propri (cifrati): solo `{ squadre, tifo, chiesto }`.

Prove: `sorgenti/prove/calcio_t.py` e, per le schede della squadra del cuore, `sorgenti/prove/calcio_schede_t.py` (servizio finto, dati inventati).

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

## Le schede della squadra del cuore (23/12/2026)

Sotto le informazioni sulla partita (in corso, o prossima e ultima: deciso da Marco il 23/12/2026 sera, prima stavano sopra), nella pagina della squadra del cuore (solo lei: le altre squadre seguite e la pagina Serie A restano com'erano) ci sono due file
di schede da scorrere col dito, una scheda alla volta: sopra le **Notizie**, sotto **«💡 Lo sapevi?»** (scelta di Marco tra due proposte,
23/12/2026: l'altra, una fila sola con notizie e curiosità alternate, è stata tolta). Ogni fila ha il suo titolo, un pallino per scheda,
«2 di 6», due frecce da 44 punti, e scorre per conto suo. Dentro una fila il dito non si porta dietro la pagina delle squadre
(`overscroll-behavior-x: contain`); con «Riduci movimento» le frecce cambiano scheda di colpo. Una fila senza schede non c'è. Le schede delle due file sono piene (`--fm-card`, chiare o scure col tema), non
semitrasparenti come le altre: sul telefono le righe del campo passavano sotto il testo; contrasto minimo 9 a 1 (`calcio_schede_t`).

- **Notizie utili** (`notizie(id)`): escono solo dai dati che il modulo ha già letto. Nell'ordine: classifica (posizione e punti, chi sta davanti e chi dietro con la distanza, la zona: stesse soglie dei colori della
  tabella), ultime partite (i cinque esiti, il conto, i gol; la serie solo se c'è davvero), chi segna (i primi tre), chi manca,
  i numeri della stagione. La partita in corso e la prossima non ci sono: le dice già la scheda grande subito sopra. **Se un dato manca la scheda non compare**: niente è inventato o riempito.
- **Curiosità** (la fila «💡 Lo sapevi?»: il titolo sta sopra, le schede non lo ripetono): stanno in `testi.json`, che `pubblica.py` mette accanto al modulo come `moduli/calcio-testi.json`
  (come i testi delle barzellette: nessun file comune toccato). Se ne mostrano tre per volta; una curiosità arrivata sotto gli occhi
  è letta, e la volta dopo si riparte da quella che viene dopo (`cur`, sul telefono): non si ripetono finché non sono finite.
- **Una visita**: finché dura, la striscia resta sulla scheda dov'era e le tre curiosità sono le stesse. Una visita nuova (prima
  scheda, curiosità successive) comincia quando la pagina è rimasta chiusa per più di un minuto (`STATO.vista`). Serve perché
  nell'app di Marco la pagina del modulo aperto viene ricreata a ogni sincronizzazione (per esempio tornando sull'app): senza, la
  striscia tornerebbe ogni volta alla prima scheda.
- **Si aggiornano scorrendo**: a ogni passaggio di scheda il contenuto cambia e si chiede il normale aggiornamento dei risultati
  (`aggiorna(false, false)`), con il limite di sempre: una volta ogni 5 minuti, ogni minuto se si gioca. Nessuna richiesta in più
  verso il servizio dei risultati. In più c'è una sola lettura di `calcio-testi.json` (16 kB, dallo stesso sito dell'app) la prima
  volta che la striscia viene disegnata; se non arriva, la striscia mostra solo le notizie e si riprova al massimo una volta al minuto.
- Mentre la striscia è occupata (un dito sopra, al più 4 secondi, o uno scorrimento ancora in corso) la pagina non si ridisegna
  sotto: un aggiornamento arrivato in quel momento aspetta che sia ferma (`occupata()`, `riprendi()`), così la scheda scelta non si perde.
- **Tastiera e lettori di schermo**: ogni fila ha un nome («Notizie: squadra: 6 schede», «Curiosità: squadra: 3 schede») e si può mettere
  a fuoco; le frecce sono tasti con la loro etichetta e la posizione («2 di 6») viene detta. Ai bordi la freccia è «spenta» con `aria-disabled`
  (non con `disabled`): resta un tasto, così chi usa la tastiera non perde il posto. Dopo un ridisegno il fuoco torna dov'era.

### Il file delle curiosità
`testi.json`: `{ v, verificato, copia_letta, nota, squadre: { "<numero ESPN>": { nome, fonte, u, c: ["frase", …] } } }`. Una voce per ognuna
delle venti squadre della Serie A della stagione in corso (2026-27), da 4 a 6 frasi a testa.

- **Solo fatti veri, con la fonte** (regola 10): ogni frase è stata letta nella voce di Wikipedia in italiano della squadra
  (`fonte` e `u`, scritti sotto ogni scheda) e riscritta con parole nostre, breve (al più 220 caratteri). Una frase può avere una
  fonte sua: al posto della stringa, `{ "t": "frase", "fonte": "…", "u": "https://…" }`. Senza fonte la scheda dice «Fonte: non indicata».
- **Solo fatti che non scadono**: fondazione, origine di nome, colori e soprannomi, primati storici. Niente numeri che cambiano
  (trofei di chi può vincerne altri, capienze, primati di chi gioca ancora, proprietà e allenatori di oggi) e niente «oggi è così»
  per cose che possono cambiare (una mascotte, uno sponsor): meglio il fatto con la sua data («nel 2010…»). Un primato o un conteggio
  si scrive in modo che resti vero anche se un giorno viene superato: «fu la prima squadra italiana a riuscirci», «il settimo scudetto»,
  «nove scudetti tra il 1898 e il 1924», «nel 2025 era il primato della società».
- **Rilette tutte il 23/12/2026**, frase per frase, sulla voce indicata come fonte: 73 confermate com'erano, 27 corrette o riscritte,
  nessuna tolta (per esempio: il primo capitano del Milan non fu Kilpin; il 15-0 della Juventus al Cento è il primato di scarto della
  Coppa Italia, non «della storia della Juventus»; il grifone del Genoa nello stemma della città regge lo scudo). **Limite**: da dove
  si sviluppa, la voce si legge solo nella copia conservata dallo strumento di lettura, datata 8-9 aprile 2025 (`copia_letta`): la
  pagina di oggi non si riesce ad aprire. Per questo i primati sono datati «nel 2025». Alla prossima revisione, se la pagina di oggi
  si potrà leggere, vanno riguardate per prime le frasi con «nel 2025».
- **Se due fonti non concordano** su un dettaglio (un giorno, un anno), la frase si scrive senza quel dettaglio. È successo il
  23/12/2026 rileggendo: il giorno di Lazio-Foggia del 1993, l'anno in cui lo stadio di Firenze prese il nome di Franchi, l'anno
  dei colori del Lecce (la voce della squadra diceva una cosa; la voce dello stadio, un'altra pagina o un altro punto della stessa
  voce, un'altra).
- `nome` deve corrispondere al nome della squadra in classifica: se il numero non corrisponde più al nome, quelle curiosità non si
  mostrano (meglio niente che la curiosità di un'altra squadra).
- **A ogni stagione** (promosse e retrocesse): aggiungere le voci delle squadre nuove e togliere quelle delle retrocesse (la prova
  vuole esattamente le venti della stagione), aggiornare `VERE` nella prova e la data in `verificato`.
- La prova controlla: venti squadre con numero e nome giusti, almeno tre frasi a testa senza doppioni, lunghezza, fonte e indirizzo.

### Cosa non si può provare da qui
Il servizio dei risultati e il sito degli stemmi non sono raggiungibili da dove si sviluppa: le prove usano dati inventati con la
stessa forma. Sul telefono vero restano da guardare: lo scorrimento col dito (scatto da una scheda all'altra, la pagina delle
squadre che resta ferma), le schede con i dati veri (nomi lunghi, rose, indisponibili) e il collegamento della fonte, che dall'app
installata si apre fuori dall'app.
