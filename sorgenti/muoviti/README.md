# 🚋 Muoviti — sorgenti

Web app per iPhone (GitHub Pages): https://f6kd4bp6sr-stack.github.io/App-trasporti/muoviti/ — Safari → Condividi → «Aggiungi alla schermata Home».

## Pagine (scorri o tocca le linguette)
Dal 27/12/2026 quattro pagine, con le linguette su una riga sola e nello stesso ordine nello scorrimento col dito. Nessuna fermata,
linea, orario o giorno è già scritto: vedi in fondo «Muoviti senza preimpostazioni», che supera quello che le sezioni più vecchie di
questo file dicono di altre pagine, di linguette in griglia e del popup di partenza.
1. **🔍 Cerca** — la mappa a tutta pagina con le fermate vicine e i mezzi in diretta; la casella per fermate, vie e linee è nella testata (`vicino.js`;
   `README.md` in cima, «La mappa riempie «Cerca»»).
2. **Percorso** — da dove a dove, con i cambi (`percorso.js`).
3. **Metro** — linea 1.
4. **⋯ Altro** — Gestione, le mie paline (quelle aggiunte a mano), tema e sfondo, Agenzie, fonti, versione e misure dello schermo.

## Orari
**Tempo reale GTT** per palina e linea (endpoint JSON del sito GTT; ripiego GPA di MadBob, stessi dati): se ne occupa `FM.orari` del motore,
uguale per tutte le app. ● = tempo reale, senza pallino = programmato. Si chiedono solo per quello che si sta guardando in Cerca, Percorso e Metro.

## Avvisi
Avvisi GTT (scioperi e interruzioni): niente attività programmate sul telefono. Li legge `avvisi.js` (in `sorgenti/family`, lo stesso per
tutte le app): una volta al giorno all'apertura (o al ritorno nell'app in un giorno nuovo) e insieme agli orari, al massimo una richiesta
ogni 10 minuti; se fallisce si riprova dopo 30 minuti (5 insieme agli orari). Prima il nostro file `avvisi-gtt.json`, poi la pagina pubblica «Avvisi · Torino e
cintura» di GTT; se il telefono non può, il lettore pubblico r.jina.ai (vede solo l'indirizzo della pagina GTT). Sciopero = tutte le linee.
Prova: `avvisi_gtt_t.py`.

## Apertura con Face ID
Impostazioni di Family (menu ☰ → Impostazioni) → «Apertura con Face ID», unico punto dal 13/12/2026 (il riquadro doppio in «⋯ Altro» è stato tolto): passkey del telefono (WebAuthn, nessun server) + codice di riserva 4–8 cifre. Si riblocca dopo 5 minuti fuori dall'app. Protegge l'apertura, non cifra i dati (la pagina resta pubblica su GitHub Pages).

## Oggi (Family di Regia): in alto le fermate vicine
In cima a Oggi c'è «📍 Fermate vicine» (`VICINO.pagina("oggi", …)`): le due fermate di bus e tram più vicine
e la stazione della metro più vicina (entro 2 km), con distanza e linee; «🔄 Aggiorna orario» chiede i prossimi passaggi (poi da solo
ogni minuto per 10 minuti). Se la posizione è già permessa si rileva da sola aprendo Oggi, altrimenti c'è il tasto.
Un tocco su una fermata apre Muoviti → Fermate vicine con quella fermata evidenziata; sulla metro apre Metro con quella stazione.

## Family dentro Muoviti
Una barra in basso unica per tutta l'app: 🏠 **Oggi** · 🚋 **Muoviti** · 💬 **Messaggi** · 🧭 **Regia**.

- **Oggi**: in alto le fermate vicine (sopra), sotto i riquadri toccabili: messaggi non letti, calendario e prossima cena con i presenti, lista della spesa, Noi due e l'angolo (riassunti dei moduli), foto, Regia (richieste nuove, attivi oggi). Le chip in alto portano a Calendario e alle sezioni. **Check-in** non c'è più nell'app di Marco (23/12/2026, chiesto da lui: menu, riquadro in Oggi, pagina, sezione in Bacheca); l'ultimo di ciascuno si legge ancora nella sua riga in Bacheca e «🆘 Chiamami» resta in cima a Oggi. Le app personali ce l'hanno come prima. Al primo avvio la Regia mette nel calendario la cena di Natale del 24 dicembre alle 19 (se non c'è già).
- **Muoviti**: le pagine di sempre, intatte.
- **Messaggi**: le chat di Marco (vista «solo ciò che lo riguarda»).
- **Regia**: vede tutto; pagine come chip in alto (Bacheca, Messaggi di tutti, Calendario di tutti, Richieste, Statistiche, Moduli, Collegamenti).

L'indirizzo `#family` apre Oggi; scorrendo oltre l'ultima pagina di Muoviti si arriva a Oggi. Su iPad la stessa app in versione larga (riquadri su più colonne). Memoria della Regia: spazio «r». Motore comune: `sorgenti/family/motore.js`, copiato qui come `family-motore.js`.

## iPad
Si installa allo stesso modo (Safari → Condividi → «Aggiungi alla schermata Home»). Su schermi larghi (iPad in orizzontale) Family resta aperta a destra accanto a Muoviti. Per averci gli stessi dati, Regia compresa: sull'iPhone Regia → Collegamenti → «📱 iPad di Marco», e l'iPad inquadra il QR (27/12/2026; come funziona: «L'iPad di Marco» in `sorgenti/family/README.md`). Vale ancora anche il codice di riserva, da incollare sull'iPad in Collegamenti → «Ripristina Regia». I due dispositivi uniscono i dati prima di ogni invio, voce per voce («Più dispositivi con la stessa lettera», lì).

## Aggiornare
1. Modificare `sorgenti/muoviti/index.html` (partendo sempre dall'ultima versione su `main`).
2. `python3 sorgenti/muoviti/pubblica.py` (se è cambiato il motore di Family, prima `python3 sorgenti/family/pubblica.py`) → scrive `muoviti/` (index, sw.js, version.json, manifest) e controlla la sintassi JS.
3. Commit e push su `main`. L'app ricarica la nuova versione una volta per sessione, mai mentre si scrive in un campo. `version.json` non va mai in cache.

## Memoria sul telefono (localStorage, chiavi `mv-…`)
`pagina`, `pagina-ordine`, `mine`, `tema`, `sfondo`, `sfondo-foto`, `pc-…` (Percorso), `lock`; in sessionStorage `mv-unlocked` e `mv-rl-<versione>`. Chiavi di versioni precedenti (`stop`, `p60a`, `p60b`, `casaMode`, `migrato`, `oss`) cancellate all'avvio. Quelle delle pagine tolte il 27/12/2026 restano dov'erano, non più lette (elenco in fondo).

## Metro 1
Terza pagina: stazione di salita e di discesa, passaggi GTT (programmati) chiesti da soli aprendo la pagina o cambiando stazione, e il percorso con gli orari indicativi. Usa il motore di Family (`FM.ui.metro`, memoria «r»).

## 📍 Fermate vicine, Linee, Agenzie, Gestione (uguali in tutte le app)
Fermate vicine e Linee stanno in «Cerca», Agenzie e Gestione in «⋯ Altro».
Il codice è `sorgenti/family/vicino.js`, lo stesso per tutte le app (`pubblica.py` lo copia in `muoviti/` e in `family/<lettera>/`);
ogni pagina si disegna con `VICINO.pagina(sezione, elemento, opzioni)`.
- **Fermate vicine**: Vicine / Preferiti, 🗺️ mappa (tu al centro, in grigio le vie dove passano bus e tram, da `strade.json`), 🔍 ricerca per numero o nome,
  🕐 «Adesso» o un orario, 📍 ora della posizione (tocca per rilevarla di nuovo).
  Ogni fermata: numero, nome, distanza, ☆ preferita, linee; con «🔄 Aggiorna orario» le prossime corse per linea e direzione
  (● = tempo reale), poi da sola ogni minuto per 10 minuti. La direzione viene dal percorso GTT (GPA non la dà):
  «verso …» e sotto la fermata successiva, oppure «scendi a … alle …» se in Linee hai scelto dove scendi da quella fermata.
  «⚠️ Avvisi sulle linee della fermata» da `avvisi.js`. Toccando una riga si passa a Linee con quella linea e quella fermata.
- **Linee**: elenco per metro, tram, bus; il percorso con salita, discesa, orari indicativi e il mezzo che si muove.
- **Agenzie**: Servizio Urbano ed Extraurbano di GTT con i loro link, avvisi, numero verde (Ferroviario e Turistici tolti l'8/12/2026). **Gestione**: raggio, quante fermate, preferiti, posizione, data dei dati.
- **Trascina in basso** dalla cima (gesto solo verticale; in «Cerca» dalla testata, sulla mappa si sposta la mappa) per aggiornare gli orari della pagina che stai guardando; nella parte Family
  controlla insieme versione, dati e ampliamento aperto (`FM.aggiornaOra`) e ridisegna la pagina: «Aggiornato ✓» o il motivo dell'errore.

Dati: `muoviti/fermate.json` e `muoviti/strade.json` (vie di bus e tram dai tracciati, unite e semplificate), preparati da `sorgenti/vicino/fermate.py` dal GTFS ufficiale GTT
(«GTT S.p.A. – Gruppo Torinese Trasporti», https://www.gtt.to.it, uso non commerciale), ogni lunedì con GitHub Actions
(`.github/workflows/fermate.yml`, anche a mano da «Actions → Fermate GTT → Run workflow»).
La posizione resta in memoria sul telefono: non va in `localStorage`, né nei file di Family.
Chiavi: `fm-<app>-preferite`, `fm-<app>-vicino-imp`, `fm-<app>-vicino-arrivi` (in Muoviti `<app>` = `r`).
Niente collegamenti a Mappe: tolti da Vicine, dalle destinazioni di Muoviti (resta «Aggiungi palina o linea») e dalle app di Family.

## Disegni animati e barra in basso (in Muoviti e, dal 7/12/2026, in tutte le app di famiglia)
`sorgenti/family/disegni.js` (copiato in `muoviti/disegni.js`): una striscia animata larga come il telefono (viewBox 360 × 130), sotto il titolo,
che spiega a che cosa serve la pagina; testi in currentColor, colore dell'app in `--a`; con «Riduci movimento» restano fermi.
- Family: Oggi, Noi due, Il mio angolo, Messaggi, Calendario; in Regia: Bacheca, Messaggi, Calendario, Turni.
  Si riscrive solo cambiando pagina, così l'animazione non riparte a ogni aggiornamento.
- Barra in basso: le stesse emoji, più grandi; la pagina aperta sta su una pastiglia nel suo colore e fa un piccolo salto, le altre sono più tenui.
Bozze approvate il 7/12/2026 (sole tolto da Oggi, niente disegno per il Check-in).
- 7/12/2026: in Oggi i quattro riquadri del disegno sono scorciatoie (Fermate vicine, Messaggi, Calendario, Lista della spesa);
  Messaggi più basso (84) con le persone in fila; Calendario sempre sulla settimana di oggi (oggi pieno, giorni con appuntamenti segnati,
  mese in piccolo) e sotto il prossimo appuntamento vero con i tasti per rispondere e i presenti.
- I dati del disegno del Calendario si calcolano in `FM_DISEGNI.datiCalendario(FM)`, uguale per tutte le app.

## 🎨 Sfondo di Muoviti
Muoviti è sempre chiara (`html.mv-chiaro`, messa già nel `<head>`): fondo bianco e riquadri grigio chiaro. In Gestione (ultima linguetta)
si sceglie Bianco o un colore tenue (Sabbia, Pesca, Rosa, Lavanda, Cielo, Menta) oppure una propria foto, ridotta a 1400 px e molto
schiarita; solo su questo telefono (`mv-sfondo`, `mv-sfondo-foto`). Gli sfondi scuri non ci sono più.
Linguette: niente pastiglia nera; la pagina aperta prende un colore tenue (Cerca verde, Percorso viola, Metro azzurro, Altro grigio).

## 7/12/2026 — messaggi compatti, turni di prova, barra più in basso
- Messaggi (Family): reazioni, risposta con citazione, 📌 fissato in alto, modifica entro 5 minuti, separatori per giorno, messaggi
  rapidi, bozza, ricerca, silenzia, archivia, controllo
  ogni 20 secondi con una conversazione aperta. Dettagli nel README di Family.
- Regia → 💼 Turni → «✏️ Prova tu»: calendario dei turni di prova per valutare il modulo (resta in Regia).
- Barra in basso più vicina al bordo; rimedio più forte al bug di iOS 26 che dopo la tastiera lascia la barra sollevata.
- Barra in basso: 🏠 Oggi · 🚋 Muoviti · 💬 Messaggi · 🗓️ Calendario · 💼 **Turni** (al posto di Regia). Turni apre la pagina dei turni
  (titolo «Turni», senza le linguette di Regia), con il calendario di prova «✏️ Prova tu»; il modulo si carica sempre, anche se nessuno
  lo ha acceso (prima compariva «Nessun ampliamento acceso per ora»). Regia resta nel menu ☰; il numero delle richieste da guardare
  è ora sul ☰.
- Striscia vuota in basso: era il bug di iOS 26 WebKit 301108 (app sulla schermata Home con barra di stato trasparente: la pagina parte
  più corta dello schermo di quanto è alta la barra dell'ora, 59 punti, e sotto iOS non disegna nulla, nemmeno il menu). Rimedio: nell'app
  installata `html` alto 100vh e `body` almeno 100vh (nelle schede di Safari non cambia nulla). In Impostazioni la riga «Misure» mostra
  schermo e pagina (✓ se coincidono).
- Calendario e Turni si parlano: i turni di «✏️ I miei turni» compaiono nel Calendario (griglia, settimana, elenco, ⚠️ se un
  appuntamento cade in un turno) e gli appuntamenti di famiglia nei Turni; il disegno dei Turni mostra la settimana vera.
- Turni: caselline con ore del mese, straordinario, giorni, paga del mese e del giorno; orario previsto (default dei nuovi turni) e paga oraria.
- Aggiornamento automatico (7/12/2026): aspetta solo se un campo è attivo (si sta scrivendo). Prima
  bastava un campo compilato (pausa, paga, ore previste dei Turni) per rimandarlo all'infinito. La versione ora cambia anche quando
  cambia solo un modulo di Family (i moduli si caricano con `?v=versione`).
- Turni più compatti, «⚙️ Orario previsto e paga» apri/chiudi, tastiera numerica con correttore al posto delle rotelle.
- Turni secondo il contratto (Commercio, Ristorazione, Personalizzato; part-time; cambio da una data), tre pagine da scorrere 🗓 Turni · 💶 Mese · 📋 Contratto con normativa in breve e legenda; turno spezzato, notte, festivi, avvisi.
- Regia → 🎄 Biglietti: lettere di Natale per ognuno (cifrate), biglietto A4 fronte/retro da piegare con il QR dell'app, busta che si apre al primo avvio dell'app. *(Tolta il 25/12/2026, a lettere consegnate: vedi il README di Family.)*
- 8/12/2026: Zaino pronto nascosto per tutti (catalogo `nascosto`), al suo posto 😂 Libro delle barzellette; ⚽ Calcio per due ingressi (Per me). Dettagli nel README di Family.
- 8/12/2026: 💬 Messaggi è una sola chat di famiglia (tolto «Messaggi di tutti» da Regia); Zaino pronto solo per Regia e due ingressi.
- 8/12/2026: menu ☰ anche nella pagina Muoviti (accanto all'orologio); Regia → Collegamenti → 🛟 Copia di ripristino; prove automatiche
  in `sorgenti/prove/` e `sorgenti/controlla.sh` (da lanciare prima di ogni pubblicazione). Dettagli nel README di Family.


## Menu laterale: «Da verificare» (9/12/2026, notte)

Il menu laterale è diviso in gruppi: le pagine, «Le sezioni», «🔎 Da verificare», «La mia app», «Regia». In «Da verificare»
stanno Barzellette e i moduli personali degli altri (Turni, Calcio, Carte: `daVerificare()`), aperti con `provaModulo(el, id)`
dentro una pagina di prova: servono solo a controllare l'impaginazione, i dati sono quelli di questo telefono. Per Calcio la
CSP ammette `site.api.espn.com` e `a.espncdn.com`.

## Cercare per vie e corsi (10/12/2026)

La lente di «Fermate vicine» accetta anche una via o un corso («corso Francia», «via Nizza 230») e ogni fermata mostra il suo
indirizzo. I dati vengono dalle descrizioni GTT (`fermate.json`: `vie` e i campi in coda a ogni fermata, preparati da
`sorgenti/vicino/fermate.py`); la ricerca è `FM.vie` del motore. Dettagli in `sorgenti/family/README.md`.

## «Percorso: da dove a dove» anche qui (10/12/2026)

Seconda pagina (`data-p="1"`, `#pgP`, `#pcBox`): lo stesso `percorso.js` di Family, copiato da `pubblica.py`. `percorsoMv(i)` la disegna quando
si apre; `orariPalina(pal)` chiede a GTT i passaggi di tutte le linee di una palina (solo con «Orari veri adesso»); gli avvisi sono
quelli di `avvisi.js`. Le scelte restano sul telefono (`mv-pc-…`).

## I suoni (10/12/2026)
Aprendo «Muoviti» suona il campanello dei trasporti, aprendo «Metro» la metro (`suonoMv`, `window.mvSuono`); nelle
Impostazioni c'è la scheda «🔊 Suoni» con «Prova» e «Anche col silenzioso». Prova: `suoni_t.py`.

## Muoviti più semplice (12/12/2026)
Lo stesso linguaggio delle app personali (`sorgenti/family/README.md`, «Trasporti e Oggi più semplici»). Supera le parti
di questo file sulle nove linguette in griglia, sui tasti «Aggiorna», sui disegni delle pagine dei mezzi e su «Percorso» in cima.
Prova: la parte finale di `semplice_t.py`.
- **Linguette su una riga** (`.pgt` flex), nello stesso ordine nello scorrimento col dito.
- **🔍 Cerca** riunisce Fermate vicine e Linee: `VICINO.pagina("cerca", …)` con le opzioni delle app personali (`OPZ_VIC`: `unica`,
  `daSoli`, `attiva`), quindi una sola casella `#vcQ`, gli orari chiesti da soli e la riga di stato per fermata. Le stesse opzioni
  valgono per «Fermate vicine» di Oggi (`window.mvOpzVic`). La metro usa `FM.ui.metro(el, { stato: true })` e all'apertura chiede
  gli orari da sola (`metroDaSola`).
- **⋯ Altro** riunisce Gestione, «🚏 Le mie paline», sfondo, Agenzie e fonti.
- **Via i disegni** in cima alle pagine di Muoviti (`#pager .dis`, `disegniPag`, `disAggiorna`): mostravano numeri finti e a 320×568
  spingevano gli orari sotto la piega. Restano i disegni della parte Family (`#fmDis`).
- Piccoli: «＋ Nuovo percorso» (non più l'icona dell'aggiornamento, `percorso.js`: vale anche per le app personali); «Le mie
  paline» non finisce più sopra il titolo e contro il bordo (le righe hanno una classe: prendevano la regola dei collegamenti «… ↗»
  nel testo); nel menu ☰ «💼 Turni» c'è una volta sola, dopo Calendario come nella barra in basso (non più in «Le mie app» e in
  Regia); il menu riaperto riparte dall'alto.

## Difetti aperti corretti (12/12/2026)
Rimasti dal beta test nell'app di Marco; tutto in `sorgenti/muoviti/index.html`, il motore comune non è stato toccato.
Prova: `sorgenti/prove/aperti_marco_t.py`.
- **Tema scuro** (Automatico / Chiaro / Scuro). Prima Muoviti era sempre chiara. Un piccolo script in testa alla pagina (`window.mvTema`:
  `scelta`, `scuro`, `applica`, `imposta`) mette sulla radice `data-tema="chiaro|scuro"` (lo stesso segnale delle app personali: lo
  leggono anche il motore e i moduli) e la classe `mv-chiaro` solo col tema chiaro; «Automatico» segue l'iPhone
  (`prefers-color-scheme`) e cambia da solo. La scelta resta su questo telefono (`mv-tema`; assente = Automatico) e si fa in
  «⋯ Altro» (riquadro «🌗 Tema», sopra lo sfondo) o nelle Impostazioni di Family («Aspetto»): gli stessi tasti `[data-mvtema]`.
  Col tema scuro le pagine dei mezzi usano i colori di base del foglio (nero); in fondo al foglio ci sono le regole
  `html[data-tema=scuro] …` per le parti nate solo in chiaro: `#fmRegia` (variabili `--fm-*`), testata, linguette, menu ☰, barra in
  basso. Lo sfondo di Muoviti diventa nero (i colori tenui valgono col tema chiaro; una foto resta, scurita), la foto di sfondo di
  Family si scurisce (`aspetto`). Al cambio di tema parte l'evento `mv-tema` (si rifanno gli sfondi; la pagina aperta non si ridisegna: sono solo colori). Il blocco con
  Face ID, sempre su fondo nero, ora ha scritte chiare anche col tema chiaro (erano scure su nero).
- **Regia › Collegamenti si aggiorna da sola.** Causa: i nomi scritti a mano nella pagina contavano come «Marco sta scrivendo»
  (`data-sp`) e fermavano il ridisegno a ogni `fm-sync`, finché non si usciva. Ora, con Collegamenti aperta, a ogni `fm-sync`
  `aggiornaColl` aggiorna sul posto lo stato di ogni ingresso, «Ha scelto il nome…», l'avviso della chiave nuova, la riga della
  sincronizzazione e le versioni, senza rifare la pagina: il nome che si sta scrivendo, il link/QR aperto, le tendine e lo
  scorrimento restano.
- **Dopo «Rinnova lo spazio»: «da ricollegare: manda il nuovo invito».** Il motore tiene l'ultima copia buona di ogni ingresso, quindi
  tutti restavano «collegato». Muoviti ricorda quando lo spazio è cambiato (`fm-r-spazio`: spazio, ora, rinnovo) e `daRicollegare(k)`
  dice chi da allora non ha ancora scritto nello spazio nuovo (ultimo invio più vecchio del cambio, e nessuna firma nuova registrata
  da Regia). Lo stato dell'ingresso lo dice in arancione e in cima c'è un avviso con i nomi (`#mvRicoll`); torna «collegato»
  da solo appena quel telefono apre il nuovo invito. Vale anche se lo spazio viene ricreato da una copia di ripristino.
  Non cambiati (sono del motore): la Bacheca e le Statistiche continuano a dire «visto alle…» / «ultimo invio…», che resta vero.
- **Linguette tutte in vista da 320 a 393 punti**, ognuna col suo nome e il suo `aria-label`, alta 50 e larga almeno 44.
- **Striscia in cima alle pagine di Family** (`#fmDis`, tabella `DIS`): tolta da Oggi (i quattro tasti ripetevano i riquadri subito
  sotto e la barra in basso), da Messaggi (ripeteva la riga «Tocca un messaggio…») e dalla Bacheca di Regia (tre etichette che
  sembravano tasti ma non si toccavano: le pagine sono nelle linguette e nel menu ☰). Nessuna funzione persa. Resta dove porta dati
  o funzioni: la settimana in Calendario e nei Turni, i tasti delle sezioni («Noi due», l'angolo) e degli ampliamenti con tasti
  propri (Calcio, Carte, Barzellette). Supera, più sopra, «in Oggi i quattro riquadri del disegno sono scorciatoie».

## Muoviti senza preimpostazioni (27/12/2026)
Chiesto da Marco: niente più linee, fermate, orari o abitudini già scritti; Muoviti parte pulita come le app di famiglia. Tocca solo
`sorgenti/muoviti/index.html` (l'app di Marco): i file comuni e le app personali sono identici, stessa versione di prima.
Prova: `muoviti_pulito_t.py`.
- **Tolte le tre pagine dei mezzi** (due tram e bus + tram) e quello che esisteva solo per loro: piano, schema, «Esci adesso», «Salgo sul tram»
  con la statistica, popup di partenza con il meteo (non si chiede più ad api.open-meteo.com, tolto anche dai permessi della pagina), Andata/Ritorno,
  comandi rapidi `#andata` e `#ritorno` (il link apre l'app e basta), frasi pronte del tram nella chat, avvisi «sui tuoi viaggi».
- **Tolti da «⋯ Altro»** «I miei orari», giorni di lavoro e vacanze, le cinque paline già scritte in «Le mie paline». Quelle aggiunte a mano
  restano; senza nessuna, una riga dice come si aggiungono.
- **Restano** Cerca con preferiti e mappa, Percorso, Metro e ⋯ Altro: `PG = { cerca: 0, percorso: 1, metro: 2, altro: 3 }`. La pagina ricordata con
  l'ordine di prima si traduce una volta (`mv-pagina-ordine` = 3); chi era su una delle tre pagine tolte riparte da Cerca.
- **Avvisi GTT**: la lettura del giorno la faceva il popup, ora la fa `avvisiDelGiorno()`; si vedono sulle fermate di Cerca e nel Percorso.
- **Dati sul telefono**: non si cancella niente. Restano dov'erano, non più letti: `casa`, `out3`, `walk`, `home2`, `giorni`, `vac`, `da3`, `a3`,
  `orariOk`, `corse`, `corsa`, `meteo`, `pop-A/R`, `arr-A/R`, `rt-<palina>|<linea>`.
