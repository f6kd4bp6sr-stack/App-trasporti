# App trasporti

Casa nuova di **Family**, di **Muoviti** (con le pagine Marco e Regia) e delle app collegate (Festa, Carte).

> **Stato: pubblicato da qui dal 20/12/2026.** Le copie vecchie in `mie-app` sono state tolte il 23/12/2026 ([MIGRAZIONE.md](MIGRAZIONE.md)).

## Le app

| App | Indirizzo | Chi la usa |
|---|---|---|
| Muoviti, con Marco e Regia (tre pagine affiancate) | `…/App-trasporti/muoviti/` | Regia, su iPhone e iPad |
| Family, un ingresso per lettera | `…/App-trasporti/family/a/` … `/f/` | gli ingressi A–F |
| Festa | `…/App-trasporti/festa/` | aperta dai QR stampati sulle lettere di Natale |
| Carte | `…/App-trasporti/carte/` | segnapunti da solo, stesso codice di Family |

Indirizzo di base: `https://f6kd4bp6sr-stack.github.io/App-trasporti/`. Le cartelle restano quelle di oggi,
così i collegamenti tra le app non cambiano.

## Come è organizzato

```
sorgenti/            il codice: family, muoviti, festa, carte-app, mappa, vicino, avvisi, campanello, prove, controlla.sh,
                     comprimi.py (la compressione dei file pubblicati, la stessa per tutte le app)
licenze/             lettore e generatore di QR, con le loro licenze
configurazione/
  app.json           una voce per app: Regia, Marco, A–F (colore, voci del profilo, telefono e schermo). Solo lettere.
muoviti/             solo i dati GTT (fermate, vie, linee, mappa) e le icone disegnate di Muoviti; il resto lo costruisce GitHub
strumenti/           prove-veloci.txt, pagina vuota per l'indirizzo di base, robots.txt
.github/workflows/   costruisci-prova-pubblica (a ogni modifica su main; ogni ora per gli avvisi, sull'ultima versione che ha passato le prove), novità delle sezioni dentro la costruzione (più volte al giorno), fermate GTT (ogni giorno; se cambiano fa partire prove e pubblicazione)
REGOLE.md            regole fisse e modo di lavorare: da leggere prima di ogni modifica
```

Le cartelle pubblicate (`family/`, `muoviti/`, …) **non** stanno nel repository: le costruisce GitHub, dopo le prove.
Tutto è comune: un motore, una struttura, moduli che Regia assegna. Le differenze tra persone stanno solo in
`configurazione/app.json` e nei dati cifrati. Le app personali partono vuote: linee, fermate e preferenze le sceglie
ognuno sul telefono dopo la consegna; i nomi si assegnano alla consegna. Fermate già pronte solo nell'app di Marco.

## Costruire e provare
```
cd sorgenti && npm ci && cd ..                     # una volta: terser, alla versione fissata
python3 sorgenti/family/pubblica.py && python3 sorgenti/muoviti/pubblica.py && python3 sorgenti/festa/pubblica.py && python3 sorgenti/carte-app/pubblica.py
sh sorgenti/prove/tutte.sh [prove…]                # le prove (tutte, circa 40 minuti, o solo quelle nominate)
sh sorgenti/controlla.sh                           # controllo completo prima di unire in main
```
Servono python3, node, rsvg-convert (`librsvg2-bin`) e playwright con chromium.

## Mappa all'apertura e mezzi in tempo reale (22–23/12/2026)

- Toccando «Muoviti» nell'app di Marco (barra in basso o menu) si apre «Cerca» con la mappa, ripartendo dalle fermate vicine, e la posizione si
  chiede subito (`mappaPrima` in `vicino.js`); anche tornando nell'app dopo più di due minuti. La posizione esatta non si salva; sul telefono resta
  scritta solo la zona, arrotondata a circa 1 km («Dimentica la posizione» la toglie). Se è negata non si richiede più da sola, nemmeno riaprendo
  l'app: resta il tasto. Dal riquadro «Fermate vicine» di Oggi si apre ancora la fermata o la metro toccata.
- Nelle app personali lo stesso comportamento si accende e si spegne con `MAPPA_PRIMA` in `sorgenti/family/app.html` (un punto solo).
  Pubblicato prima solo nell'app di Marco, poi acceso nelle app personali (tutte e due le volte il 23/12/2026, dopo il controllo completo).
- `sorgenti/family/mezzi.js`, la prova in Regia → Collegamenti → «Prova posizioni mezzi»: ascolta 20 secondi il server pubblico di
  «Muoversi a Torino» (MQTT dentro un WebSocket; indirizzo e formato controllati sul codice dell'app libera BusTO; nessuna licenza dichiarata) e
  guarda se il feed ufficiale GTT (uso non commerciale, citando la fonte) è leggibile da una pagina. La prova parte solo col tasto.
  Provata sull'iPhone di Marco il 23/12/2026 alle 8:44: 390 mezzi di 79 linee in 20 secondi; il feed GTT risponde ma una pagina non lo può leggere.
- Prove: `mappa_prima_t` (un telefono finto che conta le richieste di posizione) e `passaggio_versione_t` (dalla versione pubblicata a quella
  nuova con i dati già sul telefono, poi senza rete, chiusa e riaperta).
- Dati salvati: nessuno cambia forma. Voci nuove, solo sul telefono: `vicino-zona`, `vicino-no`, `vicino-mappa`.
- Per tornare indietro: nelle sole app personali `MAPPA_PRIMA = false` e una pubblicazione; per tutto, `git revert` dei commit di questa modifica
  su main (la pubblicazione rimette la versione di prima; i telefoni si aggiornano da soli alla riapertura).

## La mappa riempie «Cerca» (27/12/2026)

Chiesto da Marco: la mappa il più grande possibile, la ricerca in alto, le fermate vicine sulla mappa, più dati in diretta, un motore che non si
ferma. Una sola implementazione (`vicino.js`, `mappa.js`, `mezzi.js`) per l'app di Marco e per quelle personali; le altre sezioni non cambiano.

- **La pagina** (`sezCerca`): la mappa va dalle linguette alla barra, da un bordo all'altro (misurata da `misuraCampo`, `--vc-h`): su iPhone 16 Pro
  dal 52% al 72% dello schermo. Sopra stanno i tasti (Vicine, Preferiti, 🕐, 🗺️), sotto il foglio delle fermate.
- **La casella** `#vcQ` sta nella testata al posto del titolo, che VoiceOver legge ancora (`testa()`; il posto lo danno le app: `opz.testa`, `#mvTesta`
  e `#vcTesta`). Nasce una volta sola e c'è solo quando «Cerca» è davanti. Scrivendo, i risultati riempiono la pagina; «cerca» sulla tastiera li porta
  sulla mappa (il primo e quelli entro 2,5 km), e così abbassare il foglio; ✕ torna alle fermate vicine. Toccando sulla mappa un'altra fermata la sua
  carta va in cima ai risultati.
- **Il foglio** (`.vc-foglio`) ha tre misure: una striscia da 48 punti, metà, intero. Si apre con un tocco, col dito o toccando una fermata, e segue il
  dito che ha cominciato (`gesti`; un secondo dito o il palmo non lo fermano); il puntino blu resta al centro della parte che si vede. Finché c'è un dito
  sul foglio l'elenco non si riscrive. Su iPad, e col telefono girato, è un riquadro di lato e la mappa accanto resta viva.
- **Fluida anche se grande** (`chiedi` in `mappa.js`): col dito giù, se ridisegnandola tutta si va sotto i 25 fotogrammi al secondo si sposta il
  disegno già fatto e lo si rifà ogni tanto e appena il dito si alza. Dove il telefono ce la fa si ridisegna sempre.
- **Trascinare in basso** sulla mappa la sposta; per aggiornare si parte dalla testata (anche dalla casella) o dalle linguette.
- **In diretta**: la striscia dice quanti mezzi arrivano, o che cosa non va («senza rete», «mi ricollego…», «nessun mezzo ora»); un tocco riprova subito.
  Le posizioni passano alla mappa entro un quarto di secondo (prima una volta al secondo), i mezzi scorrono da una posizione all'altra su una tela loro e
  gli orari delle fermate nel foglio si richiedono ogni 30 secondi (prima 60). Il consumo resta quello di prima, da 0,3 a 1 MB al minuto: il server
  manda già tutte le posizioni appena le ha, e una lettura degli orari pesa 1–2 KB.
- **Il motore** (`segui` in `mezzi.js`) si giudica contando i giri, uno al secondo, e non l'orologio del telefono: vedi il commento nel file.
- La mappa non si scarica più al primo avvio, ma quando si apre Muoviti.
- Prove: `mappa_grande_t` (la pagina, su tutti gli schermi di famiglia, e le dita), `mezzi_blindati_t` (i guasti, uno per uno e a caso), `mappa_viva_t`
  (la tela dei mezzi, i pezzi che mancano, il dito su una mappa lenta); `mezzi_finti.py` è il server finto comune.
- Dati salvati: nessuno cambia. Per tornare indietro: `git revert` dell'unione di questa modifica su main.

## Mezzi in movimento sulla mappa (23/12/2026)

- **Tutte le linee** (23/12/2026 sera, chiesto da Marco: guardando la mappa mancava il 10, che passava lì accanto ma non dalle fermate in
  elenco). Sulla mappa si vedono i mezzi di tutte le linee che l'app conosce e che stanno nella parte di mappa che si guarda, da 0,2 punti per
  metro in su (`S_MEZZI` in `mappa.js`); più da lontano sarebbero troppi: la targhetta resta a quelli delle linee delle fermate in elenco (`mia`),
  gli altri sono puntini (dal 27/12/2026; prima non si vedevano).
  Al server non cambia niente (si ascolta comunque tutta la città) e non c'è un byte in più. `stato().mezzi` sono quelli delle linee in
  elenco, `stato().altri` gli altri.
- **Linee senza posizione** (chiesto da Marco): scelta una fermata, se il collegamento dà posizioni ma per una sua linea non ne arriva nessuna,
  sulla mappa compare «Nessun dato di posizione ora per la linea …» (notturne, scolastiche e sostitutivi esclusi: quasi sempre non girano).
  La prova in Regia → Collegamenti dice linea per linea quante ne arrivano e quali no.
- Sulla mappa di «Cerca» compaiono da soli i mezzi delle linee che passano dalle fermate in elenco: una targhetta col numero della linea e una
  punta dalla parte verso cui vanno (`mezzi()` in `mappa.js`). Sbiaditi finché la posizione è solo l'ultima che il server ricorda (spariscono
  dopo 15 secondi se non si fanno sentire), pieni quando arriva una posizione nuova; via dopo 90 secondi di silenzio o quando il mezzo esce.
- `segui()` in `mezzi.js` tiene un solo collegamento con «Muoversi a Torino» e solo finché la mappa è davvero davanti agli occhi: pagina
  «Cerca» aperta (dal 27/12/2026 anche senza fermate in elenco), app in primo piano, niente schermata di sblocco, mappa non chiusa e con un
  pezzo che si vede davvero (scorsa via, o coperta dalla testata, dal menu o dalla festa, non conta), rete presente. Fuori da lì il
  collegamento è chiuso.
- **Si ascoltano sempre tutte le linee della città** (`#`) e si sceglie sul telefono che cosa disegnare (scelta di Marco, 23/12/2026). Chiedere
  solo le linee delle fermate vicine era più leggero, ma da quelle chi gestisce il server può capire all'incirca la zona del telefono (qualche
  centinaio di metri, misurato sull'elenco GTT): così al server non arrivano né coordinate né linee (vede, come ogni sito, l'indirizzo
  internet del telefono e da quale sito arriva la richiesta). Costa 0,3 MB al minuto di soli messaggi, fino a 1 MB contando l'involucro di
  rete (in Gestione è scritto «da 0,3 a 1 MB circa»; il dato vero va misurato sul telefono, dal contatore dei dati cellulare). È anche la strada provata sul server vero dall'iPhone di Marco. Se il server
  rifiuta «tutte le linee», le accetta e non manda niente, o chiude a chi le chiede, dal 27/12/2026 si chiede per nome l'elenco INTERO delle linee che
  l'app conosce, uguale per chiunque e dovunque: mai solo quelle vicine, che direbbero la zona (`perNome` in `mezzi.js`).
- I nomi: il server chiama le linee a modo suo (`63/` → `63B`, `13+` → `13B`, `16 CD` → `16CD`, `STAR 2` → `ST2`: `temaDi`); sulla mappa si
  scrivono come nel resto dell'app.
- Se il collegamento cade i mezzi sbiadiscono subito e si riprova dopo 1, 2, 4… secondi (al massimo 30; dal 27/12/2026, prima 3, 6, 12… fino a 60);
  si riparte da capo quando il collegamento dà posizioni da 20 secondi, quando torna la rete, quando l'app torna davanti o toccando lo stato. Dopo 8
  secondi di silenzio si chiede al server «ci sei?», e senza risposta in altri 8 si riapre (prima 75). Un pacchetto più grande di 64 KB non è una
  posizione: si chiude e si riprova.
- È un'eccezione, decisa da Marco, alla regola «dati esterni solo a richiesta» (regola 9 di `REGOLE.md`). Uso privato in famiglia, senza scopo
  di lucro; la fonte è scritta nell'angolo della mappa, nel foglio e in Gestione. Il servizio non è documentato e può cambiare o chiudere senza avviso: in quel caso
  la mappa resta com'era, senza mezzi (restano gli arrivi GTT alle fermate; il diario in Regia dice che il collegamento non riesce).
- **La spia** (chiesta da Marco, 23/12/2026): giorno per giorno, le posizioni arrivano o no? Un pallino sulla mappa dell'app di Marco, in basso a destra
  (`spia:true` in `OPZ_VIC`; sta sulla mappa perché la riga sotto, sul telefono, finisce sotto la barra) e, in Regia → Collegamenti, gli ultimi sette giorni nella scheda «Prova posizioni mezzi»: 🟢 l'ultima volta di
  oggi le posizioni sono arrivate; 🔴 la mappa le ha chieste per mezzo minuto e non è arrivato niente; ⚪ quel giorno nessuno le ha chieste.
  Si ricava da quello che l'app vede a mappa aperta e dalla prova in Regia: nessun collegamento in più, niente esce dal telefono. Il diario
  (14 giorni, `fm-mezzi-giorni`) lo tiene `mezzi.js` su ogni telefono; lo mostra solo l'app di Marco. Limite: dice quello che ha visto quel
  telefono; un giorno in cui la mappa non è stata aperta resta grigio. Prova: `mezzi_mappa_t`.
- Fonte ufficiale, per un eventuale ripiego: il feed GTFS-Realtime delle posizioni di GTT
  (`https://percorsieorari.gtt.to.it/das_gtfsrt/vehicle_position.aspx`), sul portale open data del Comune («Feed GTFS Real-Time trasporti
  GTT», aperTO, dal gennaio 2020; licenza GTT: uso non commerciale con citazione). Una pagina web non lo può leggere da sola (il server non
  lo permette ai browser): servirebbe un ripetitore, cioè un piccolo programma fuori dal telefono che lo legge e lo ripassa. Una copia fatta
  da GitHub ogni tanti minuti non va bene: mostrerebbe i mezzi dove non sono più. Non costruito: Marco ha deciso (23/12/2026) di non farlo adesso; se quel canale si spegnesse, lo si costruisce allora.
- Acceso nell'app di Marco con `mezzi:true` in `OPZ_VIC` (`sorgenti/muoviti/index.html`); nelle app personali con `MEZZI_VIVI` in
  `sorgenti/family/app.html` (un punto solo). Pubblicato prima solo nell'app di Marco (23/12/2026); nelle app personali si accende con la
  pubblicazione successiva, dopo il controllo completo. Le app personali ricevono `mezzi.js` e il permesso di collegarsi (`wss://mapi.5t.torino.it`
  nella pagina) già a interruttore spento. Il diario di `segui()` (collegamenti riusciti, mezzi ascoltati e disegnati) si legge nel risultato
  della prova in Regia.
- Prove: `mezzi_mappa_t` (un server finto fatto come quello vero). In tutte le prove ogni contesto nasce con un server dei mezzi finto e muto
  e il nome del server vero non si risolve (`base.py`): nessuna prova si collega al server vero.
- Dati salvati: nessuno, né sul telefono né altrove.
- Per tornare indietro: `MEZZI_VIVI = false` (app personali) o togliere `mezzi:true` (app di Marco) e una pubblicazione; per tutto,
  `git revert` dei commit di questa modifica su main.

## Caluso: treni e bus, un modulo spento (25/12/2026)
Modulo «🚆 Caluso» (Per me): treni Trenitalia, bus GTT, Provibus. Lo accende Regia; vedi `sorgenti/family/moduli/caluso/LEGGIMI.md`. **I treni vanno riscritti a ogni cambio orario: il prossimo è il 13 giugno 2027.**
Il modulo «I miei viaggi» è stato tolto prima di essere usato (25/12/2026): se serve, è nella storia di git, commit 9f481c1 e ec0d635.

## Caluso e Muoviti collegati (29/12/2026, chiesto da Marco)

- **Da Caluso a Muoviti**: nella pagina Caluso, con Torino scelta (all'andata e al ritorno), accanto a «Tutta la giornata» c'è «🚌 Mezzi a
  Porta Susa». Apre «Cerca» come se si fosse scritto «Porta Susa» e toccato «cerca» sulla tastiera: foglio a metà, mappa sulle fermate della
  stazione, arrivi delle prime tre chiesti da soli. ✕ o la barra in basso riportano alle fermate vicine; se la posizione non è ancora stata
  chiesta, la chiede ✕. L'elenco riparte sempre dall'alto, anche se prima era stato fatto scorrere.
- **Da Muoviti a Caluso**: scrivendo «cal…» (da tre lettere) il primo risultato è «🚆 Caluso», che apre la pagina con treni e bus. Le fermate
  di Torino con quel nome restano sotto.
- **Per chi**: solo chi ha il modulo Caluso; Marco quando l'ha dato ad almeno una persona. Chi non ce l'ha non vede differenze.
- **Dove**: `VICINO.cerca(testo)` in `vicino.js`, `window.FM_VAI` nelle due app (`family/app.html`, `muoviti/index.html`), `"cerca": true` nel
  catalogo dei moduli.
- **Mappa**: aperta con una ricerca già fatta ci va appena è pronta, senza aspettare gli orari. Corretto anche un difetto di prima: se la
  posizione arrivava a ricerca già fatta, la mappa lasciava i risultati e tornava su di sé. ◎ continua a riportare su di sé.
- **Rete**: a GTT si chiedono le stesse fermate che si chiederebbero scrivendo «Porta Susa». Niente ad app chiusa.
  Se l'elenco delle fermate non è mai arrivato e manca la rete, la pagina lo dice in italiano e offre «Riprova» (prima: «Failed to fetch»).
- **Leggibilità**: il numero della linea negli arrivi usa la versione che si legge del colore dell'app (con un colore scuro, al buio, non si vedeva bene).
- **Dati salvati**: nessuno in più.
- **Prove**: `caluso_mezzi_t` (le due strade), `caluso_casi_t` (elenco a metà, linea aperta, doppio tocco, mappa lenta, posizione mai chiesta, rete che manca),
  `caluso_schermi_t` (chiaro e scuro, dal telefono stretto all'iPad); i pezzi comuni sono in `caluso.py`.
- **Come provarla sul telefono**: aprire Caluso, toccare «Mezzi a Porta Susa»; poi in Muoviti scrivere «caluso» e toccare il primo risultato.

## Semestre filtro: solo informazioni, un modulo spento (25/12/2026)
Modulo «🩺 Semestre filtro» (Per me): prossimo appello, regole nazionali, UPO di Novara, date e avvisi. Fonti e differenze in `sorgenti/family/moduli/semestre/LEGGIMI.md`.

## Ingegneria al Politecnico: solo informazioni, un modulo spento (25/12/2026)
Modulo «📐 Ingegneria PoliTo» (Per me): dal bando 2027/28, che passa dal TIL al TOLC-I. Usa le schede del modulo `semestre`. Fonti in `sorgenti/family/moduli/ingegneria/LEGGIMI.md`.

## Riparti da zero: una lettera alla volta (23/12/2026)
Regia → Collegamenti → «🧹 Riparti da zero», sotto ogni lettera già collegata (`FM.azzeraIngresso(k)`): per rifare una consegna pulita senza rinnovare lo spazio di tutti.
- Dallo spazio spariscono i file di quella lettera (`k.fm`, `.sig`, `.pub`) e l'invito in sospeso. Restano nome, foto, moduli e lettera impostati da Regia. Non si annulla, nemmeno con la copia di ripristino.
- Nel file di Regia `azzera[k]` tiene un numero che cresce; i link fatti da allora lo portano (`z`) e l'app lo scrive nel suo file. Un file con un numero più
  vecchio non vale per nessuno; il telefono che lo ha ancora si svuota da solo e torna al benvenuto. Le lettere mai azzerate non hanno il numero e non cambiano.
- Dati salvati: due campi nuovi (`azzera` nel file di Regia, `z` negli altri), solo dopo il primo azzeramento.
- Prova: `riparti_t`.

## iPad di Marco: un collegamento suo (27/12/2026)
Regia → Collegamenti → «📱 iPad di Marco»: QR e link che mettono Muoviti sull'iPad già collegata, con gli stessi dati dell'iPhone. Vale una volta sola e per un'ora.
Con due apparecchi che scrivono, i dati dei moduli di Marco (turni, note, impegni…) si uniscono voce per voce invece di valere l'ultimo salvataggio intero: di ogni voce
vale la modifica più recente. Un apparecchio appena collegato può solo aggiungere. Un campo nuovo nel file cifrato di Regia, `modK`, con l'ora di ogni voce; i dati che c'erano non cambiano forma.
Dettagli in `sorgenti/family/README.md` («L'iPad di Marco» e «Più dispositivi con la stessa lettera»). Prove: `ipad_marco_t`, `due_apparecchi_t`, `due_apparecchi_regia_t`.

## Messaggi: un modulo, spento per tutti (23/12/2026)
Deciso da Marco: per ora niente Messaggi in nessuna app, con la possibilità di darli in futuro da Regia → 🧩 Moduli → «Messaggi».
- La chat è rimasta nel motore; nel catalogo ha la voce `messaggi` con `"pagina": true` (una pagina del motore: nessun `modulo.js`).
  `FM.chatAttiva()` dice se chi usa l'app ce l'ha; Marco la vede quando l'ha almeno una persona. Partecipa alla chat solo chi ha il modulo.
- Da spenta non compare da nessuna parte: barra, menu, Oggi, guida, benvenuto, scelte dell'aspetto, sfondi, statistiche, «Raccontala alla
  famiglia» nelle Barzellette. Cene e feste si propongono e si rispondono dal Calendario, come prima.
- Dati salvati: nessuno cambia forma e niente si cancella; i messaggi già scritti tornano se il modulo si riaccende.
- Prova: `messaggi_modulo_t`; le prove della chat mettono `CON_MESSAGGI = True` (`base.py`).

## Messaggi: errori corretti, più leggibili, «Come si usa» da provare (26/12/2026)
Il modulo resta spento per tutti: cambia che cosa trova chi lo riceverà da Regia → 🧩 Moduli.
- **Letto vuol dire visto.** Prima bastava aprire la chat e risultava letto tutto. Ora si apre dal primo messaggio nuovo (riga «Nuovi messaggi»), anche se sono
  più di 150, ed è letto quello che è passato sullo schermo, uno per uno, con l'app davanti agli occhi: chi risponde subito o salta più avanti (dal messaggio
  fissato, da una citazione) non segna letti quelli in mezzo. Il tasto «↑ 3 nuovi» (in alto) o «↓ 3 nuovi» (in basso) porta al primo che manca. Chi legge in alto resta dov'è,
  chi è appena saltato al messaggio fissato ci resta e chi scrive un messaggio lungo resta in fondo, anche se in quel momento finisce una sincronizzazione (prima si poteva
  tornare da soli al primo mai letto).
  Agli altri si dice fin dove non ne manca nessuno (`lett`, da lì le ✓✓); quelli visti più avanti restano su questo telefono (`vistiM`). Leggendo si scrive nello
  spazio di famiglia al massimo ogni 8 secondi, e subito mettendo via l'app.
- **Con la rete che va e viene si vede il vero.** 🕓 finché il messaggio (o la sua correzione) non è arrivato, poi ✓. L'ora è quella della partenza: un messaggio
  scritto senza rete arriva come nuovo anche a chi aveva già letto il resto. Chi legge e chiude subito l'app lo fa sapere comunque a chi ha scritto. Quello che
  aspetta parte con l'app aperta, non da chiusa: lo dicono la chat e il disegno. Se il collegamento non vale più, la chat dice di chiedere a Marco un link nuovo.
  Limite noto: se due persone scrivono negli stessi secondi, uno dei due messaggi può risultare già letto a chi aveva appena letto l'altro (si vede comunque).
- **La casella non perde mai il testo**: resta scritto cambiando pagina, chiudendo l'app, aprendo «Proponi», rispondendo o correggendo un altro messaggio; così anche
  una risposta a metà (con la sua citazione) e una correzione a metà (si vede quale messaggio si corregge; prima di abbandonarla per un altro lo chiede). Fino a
  2000 caratteri: oltre lo dice e non taglia. Le risposte pronte («👍 Ok») si aggiungono a quello che si sta scrivendo. Scrivendo la pagina sta ferma, e scorre
  solo quando la casella cambia altezza.
- **Si legge meglio**: nome una volta per gruppo col colore e il tondo di chi scrive, testo da 17 a 18, proposte e sondaggi larghi, casella sempre in fondo (anche
  su iPad e di traverso), una riga sola in alto: i tondi di chi legge la chat (al loro posto, se c'è, il messaggio fissato) e il tasto «?».
- **La spiegazione sta dietro «?»** (`guidaChat` in `disegni.js`): un telefono disegnato che risponde ai tocchi, cinque argomenti (Scrivi, Spunte, Tocca, Decidi,
  Nuovi). Non manda e non salva niente. Nella chat non si apre mai da sola (con la chat vuota c'è solo «Ancora nessun messaggio») e sta tutta in una schermata, sopra
  la barra; si prova anche in Regia → 🧩 Moduli, col modulo spento.
- Dati salvati: niente si cancella. Un campo nuovo e facoltativo nei messaggi partiti più di due minuti dopo: `s`, quando erano stati scritti («scritto alle …»);
  le versioni di prima lo ignorano. Sul telefono, due appunti nuovi: `attesa` (che cosa non è ancora partito) e `msgToccato`; in `bozze`, accanto alla bozza, `ris`
  (a quale messaggio si risponde) e `mod` (la correzione a metà). Regia: «tutti» non cambia più la data di chi aveva già il modulo (da lì contano i messaggi nuovi).
- Prove: `messaggi_rete_t`, `messaggi_lettura_t`, `messaggi_nonletti_t`, `messaggi_scrittura_t`, `messaggi_correzione_t`, `messaggi_aspetto_t`, `messaggi_guida_t`,
  `messaggi_guida_aspetto_t`, `messaggi_pagina_t` (pezzi comuni in `chat.py`). Le misure contano i bordi veri degli iPhone (l'orologio in alto, la barretta in basso:
  `schermo` e `TELEFONI`): senza, una pagina che nella prova stava in una schermata sul telefono finiva sotto la barra.

## Messaggi verso il rilascio: più svelti, limiti detti chiari, pagina rifinita (26/12/2026)
Chiesto da Marco in vista del rilascio a tutti: aggiornamento all'apertura e controlli leggeri, limite a 300, nessun avviso ma il pallino sull'icona, solo
testo, grafica migliore. Il modulo resta spento finché Regia non lo assegna. Tocca tutte le app Family e l'app di Marco (`motore.js` e `disegni.js` sono
comuni). I dati salvati non cambiano forma e niente si cancella.
- **Aggiornata appena si apre.** Aprendo i Messaggi parte subito un controllo (nelle app personali l'ultimo messaggio compariva al controllo a tempo, anche
  venti secondi dopo). A chat aperta il controllo resta ogni 20 secondi.
- **Controlli leggeri.** La lettura dello spazio di famiglia chiede a GitHub «è cambiato qualcosa?» (`If-None-Match` con l'impronta `ETag` dell'ultima
  risposta): se niente è cambiato torna un 304 senza contenuto e vale la copia in memoria (`copiaDi`). Ogni trenta «niente di nuovo» di fila si rilegge tutto
  comunque (`FILA_304`); se la domanda non passa si scarica tutto, come prima. Verificato sull'API vera di GitHub: con un browser vero il 200 porta un `ETag`
  leggibile e la domanda riceve un 304 vuoto; dalla riga di comando, con la chiave, il 304 non consuma il tetto delle richieste. Non verificato:
  l'indirizzo dei gist e Safari su un iPhone vero (lo dice la prova con due telefoni). Se lì la domanda non passasse, i dati arriverebbero come prima ma
  ogni controllo costerebbe due richieste invece di una, senza che si veda. La lettura leggera vale per tutti i dati comuni, non solo per i messaggi:
  arriva a ogni app anche col modulo spento.
- **Meno scritture del «letto».** Il segno viaggia col controllo dell'apertura; a chat aperta il primo parte subito, poi, quando cambia solo lui, al più
  uno ogni 30 secondi (`OGNI_LETTI`). Prima il limite era 8 secondi e in più il primo controllo a tempo che passava se lo portava via: con la chat aperta
  erano fino a tre scritture al minuto a testa. Ora, mentre aspetta il suo turno, i controlli a tempo non lo mandano (`aspetta` in `sync`); viaggia con
  qualunque altra cosa parta (un messaggio proprio), e quello che manca parte uscendo dalla chat o mettendo via l'app. Ogni scrittura cambia lo spazio
  per tutti e pesa sul tetto di scritture dell'unico account di famiglia: a chat aperta, coi messaggi che arrivano di continuo, sono al più due al minuto
  a testa, oltre ai messaggi scritti. Costo: chi ha scritto vede le ✓✓ quando il segno è partito dal telefono di chi legge (al più 30 secondi) e il
  proprio telefono ha fatto il suo controllo (a chat aperta al più altri 20).
- **Limiti detti chiari**: «? Come si usa» ha un sesto argomento, «Limiti» (`guidaChat` in `disegni.js`): solo testo (niente foto, video o vocali); di ognuno
  restano gli ultimi 300 messaggi e i più vecchi spariscono per tutti (`MAXMSG`, com'era già); con l'app chiusa non arriva niente; il pallino sull'icona si
  attiva dalle Impostazioni e ad app chiusa non cambia da solo.
- **Nessun avviso, pallino sull'icona.** Non c'è nessun servizio di notifiche. Il pallino c'era già e non cambia (vedi «Avvisi e numero sull'icona» in
  `sorgenti/family/README.md`): cambiano i testi della scheda nelle Impostazioni, che ora dicono che il permesso per le notifiche serve solo al numero, che
  notifiche non ne arrivano e che ad app chiusa il numero non cambia da solo (per quello servirebbe un servizio di notifiche push, che non c'è).
- **Pagina rifinita.** In alto «A tutti» accanto ai volti (sparisce sotto i 360 punti e con la guida aperta; per VoiceOver la riga si legge «Scrivi a
  tutti: …» coi nomi). Fumetti con un'ombra leggera e l'angolo stretto verso chi scrive sul primo di ogni gruppo; nel tema scuro un filo chiaro attorno a
  quelli degli altri. La riga dei tasti rapidi sfuma a destra. Il tasto «↓» è colorato solo quando sotto ci sono messaggi nuovi («↓ 3 nuovi»), altrimenti
  è chiaro (scuro al buio). La fascia della casella scende 20 punti dietro la barra in basso: coi bordi veri dell'iPhone restava una striscia da cui
  spuntavano i messaggi; casella e tasti non si spostano e i messaggi si fermano dove prima (`misureChat` somma altezza e distanza dal fondo).
- Prove: `messaggi_veloce_t` (controllo all'apertura, domande «è cambiato?» e ritorno alla lettura piena, scritture del «letto» coi controlli a tempo
  in mezzo), il finto GitHub comune a tutte le prove (`base.py`) che ora risponde con l'impronta e il 304 come quello vero, `messaggi_pallino_t` (il
  numero sull'icona su un telefono finto, i testi della scheda), `messaggi_grafica_t` (testata, fumetti, sfumatura, tasto «↓», striscia sotto la casella: su
  tutti gli schermi, chiaro e scuro); aggiornate `messaggi_guida_t`, `messaggi_guida_aspetto_t`, `messaggi_pagina_t` e `messaggi_aspetto_t`.
- Come provarla sul telefono (due telefoni col modulo dato da Regia → 🧩 Moduli): scrivere da uno con la chat aperta sull'altro (arriva entro 20 secondi) e
  con la chat chiusa (aprendola c'è subito); leggere e guardare le ✓✓ sul primo (entro un minuto scarso; entro 20 secondi se chi legge esce dalla chat); lasciare la chat
  aperta dieci minuti senza scrivere e poi mandare un messaggio (deve arrivare lo stesso); «?» → «Limiti»; Impostazioni → «🔴 Pallino sull'icona», attivarlo e
  mettere via l'app con un messaggio non letto; guardare la pagina in chiaro e in scuro, scorrere in alto una chat lunga (tasto «↓», niente sotto la casella).

## Campanello: avviso e numero ad app chiusa (1/1/2027)
Chiesto da Marco («Implementa P2»): cambia «Nessun avviso» del 26/12/2026 qui sopra. Ad app chiusa l'iPhone cambia il numero sull'icona solo se gli arriva una
notifica, la notifica si deve vedere, e a mandarla dev'essere un servizio in rete: una pagina web non può parlare da sola con Apple. Il servizio sta
nell'account Cloudflare di Marco. Tocca le sei app Family e l'app di Marco. **Finché Regia non lo collega è tutto come prima**: nessuna iscrizione, nessuna
richiesta, gli stessi testi.
- **Il servizio** (`sorgenti/campanello/servizio.js`) è uguale per chiunque: dentro non c'è niente della famiglia, e si può mettere in rete prima dell'app. In
  rete l'ha messo il programma ufficiale di Cloudflare (`wrangler deploy`, senza indirizzi di anteprima e senza registro), oppure lo si incolla a mano. Chi
  manda gli dà insieme le buste e la chiave pubblica; Apple consegna solo quelle firmate con la chiave a cui il telefono si è iscritto. **Il suo indirizzo non
  si scrive mai qui**: la repository è pubblica, e chi lo conoscesse potrebbe usare le chiamate gratuite della giornata (non leggere, né suonare i telefoni
  della famiglia).
- **Collegarlo**: Regia → 🔔 Campanello chiede l'indirizzo `workers.dev` e prima di salvarlo controlla che risponda quel codice. Se il servizio non c'è ancora,
  la tendina lì sotto spiega come crearlo e dà il codice da copiare. Poi si prova, si vede chi l'ha attivato e si scollega. Aprire la pagina non cambia
  niente.
- **Attivarlo**: ognuno sul suo telefono, con un tocco: Impostazioni → «🔔 Avvisi e numero sull'icona» (prima, e finché Regia non collega il campanello,
  «🔴 Pallino sull'icona»), o la riga sopra la casella dei Messaggi (✕ e non torna). Vale
  anche per chi aveva già il numero: prima dell'1/1/2027 aveva detto sì al solo numero. «Spegni gli avvisi» lascia il numero, che torna a cambiare ad app
  aperta. *(Cambiato lo stesso giorno, vedi la sezione sotto: l'app lo propone da sé all'apertura, e chi aveva già il numero viene iscritto da solo.)*
- **Che cosa succede** (`motore.js`, «il campanello»): arrivato il messaggio nello spazio di famiglia, il telefono di chi scrive chiude una busta per ogni
  telefono di chi ha qualcosa da leggere (RFC 8291) e la firma (RFC 8292); il servizio la passa ad Apple; sul telefono il service worker
  (`sorgenti/campanello/avviso.js`) mostra l'avviso *(«Nuovo messaggio in famiglia»; dalla sezione sotto dice chi scrive)* e mette il numero: messaggi da
  leggere, più inviti e richieste come ad app aperta.
  Suonano messaggi, proposte e sondaggi nuovi *(dalla sezione sotto anche gli inviti e la chiamata a tutti)*; non le correzioni, le reazioni, i voti e le
  cancellazioni. Toccando l'avviso si aprono i Messaggi *(ora la pagina dove quella cosa si legge)*.
- **Che cosa si vede da fuori**: dentro la busta ci sono solo ore (fin dove si è letto, quelle dei messaggi da leggere) e quanti sono *(dalla sezione sotto
  anche il nome di chi scrive, mai il testo)*; la apre solo quel telefono, e sono tutte lunghe uguali. Cloudflare vede quando parte un avviso, da quale connessione, da quale sito (il browser lo dice sempre) e verso quali
  iscrizioni; Apple quando arriva, a quale telefono e l'indirizzo del servizio (sta nella firma: Apple vuole sapere a chi rivolgersi). Nessuno dei due vede
  nomi o testi. Il servizio non salva e non annota niente, e scrive solo ad Apple. Cloudflare può tenere per conto suo un registro delle chiamate (ora ed
  esito): si spegne nelle impostazioni del servizio, alla voce «Observability».
- **Dati salvati** (solo aggiunte, niente si cancella): nel file di Regia `campanello` = `{ u: indirizzo, k: chiave pubblica, d: chiave segreta, t }`, nel
  file di ognuno `push` = `{ <dispositivo>: { e, p, a, t } }` (l'iscrizione presso Apple; spenta resta `{ t }`). Solo sul telefono: `fm-…-campana`, `-suona`,
  `-noCampana` e la memoria `fm-campana` del service worker (ore e, dalla sezione sotto, i nomi che l'avviso deve mostrare: mai i testi scritti a mano). La chiave nasce quando Regia collega il servizio, e resta la stessa
  scollegandolo. Rinnovando lo spazio di famiglia l'indirizzo resta e la chiave cambia da sola: un telefono perso non può far suonare chi si è già
  ricollegato, e chi si ricollega si iscrive da solo.
- **Più apparecchi con la stessa lettera** (iPhone e iPad di Marco): suonano tutti, fino a dieci, i più recenti. Togliendo e rimettendo l'icona l'iscrizione
  di prima resta scritta: nelle app di famiglia la spegne l'icona nuova, in quella di Marco dopo il rifiuto di Apple (404 o 410) nessuno la usa più, e non toglie
  il posto a un apparecchio buono; uno rimasto fuori si rimette da solo la prima volta che si riapre l'app lì.
- **Il numero non torna indietro**: aprendo l'app, numero e avviso restano quelli messi dalla notifica finché non si è riletto lo spazio di famiglia. Con la
  rete lenta non si azzerano per poi risalire; i messaggi letti intanto, anche senza rete, si tolgono subito dal numero.
- **Limiti**: l'avviso si vede anche con l'app aperta (l'iPhone lo pretende per ogni notifica, e dopo qualcuna non mostrata toglie il permesso); un
  messaggio eliminato corregge il numero solo aprendo l'app, uno letto su un altro dispositivo anche alla notifica dopo; se il servizio o Apple non rispondono
  i messaggi arrivano lo stesso, e per un giorno si riprova con i soli telefoni rimasti indietro. Chi scrive ed esce subito fa suonare gli altri lo stesso: di
  solito bastano i pochi secondi che l'iPhone lascia all'app. Se invece la chiude del tutto prima che GitHub abbia risposto, gli altri suonano quando la riapre,
  anche se il messaggio è già arrivato.
- **Anche senza campanello**: il numero dei Messaggi nel menu ☰ delle due app, e il rosso dei numeri un po' più scuro perché la cifra bianca si legga (4,9:1,
  prima 3,6:1).
- Prove: `campanello_servizio_t`, `campanello_motore_t`, `campanello_avviso_t`, `campanello_regia_t`, `campanello_app_t`, `campanello_casi_t` (pezzi comuni in
  `campana.py`, con un telefono e una Apple finti). Le buste e le firme sono state aperte anche con due programmi fatti da altri, e il servizio provato nel
  programma vero di Cloudflare (`workerd`, in locale e senza rete). **Da provare su due iPhone veri**: l'arrivo ad app chiusa, il tocco sull'avviso, l'avviso
  di prima che sparisce quando ne arriva un altro o si legge tutto, il solo numero senza striscia (Impostazioni dell'iPhone → Notifiche), l'iscrizione che si
  rifà da sola dopo aver rinnovato lo spazio di famiglia.
- Tornare indietro: Regia → 🔔 Campanello → «Scollega» ferma subito gli avvisi nuovi per tutti (le iscrizioni restano sui telefoni: ricollegando si riparte da
  soli); su Cloudflare si può cancellare il servizio.

## Campanello: chi scrive, inviti, chiamata a tutti, controllo da Regia, richiesta all'apertura (1/1/2027)
Chiesto da Marco lo stesso giorno («Implementa campanella 1 e 2, estendi 5 e 6a anche a telefono bloccato, 7 con scelta di messaggio»): allarga la prima
versione qui sopra, che diceva «solo per i Messaggi, mai nomi né testo». Tocca le sei app Family e l'app di Marco; **il servizio su Cloudflare non cambia**
(passa buste chiuse: non sa che cosa c'è dentro). Finché Regia non collega il campanello resta tutto come prima, tranne due cose che valgono comunque: la chiamata a tutti
(si vede aprendo l'app) e gli inviti cambiati dopo la risposta, che si dicono in Oggi, nei Messaggi e nel Calendario.
- **Chi scrive (6a)**: nella busta, con le ore, viaggia il nome di chi ha scritto, quello che si vede in chat (`da`, al più 30 lettere): l'avviso diventa «…
  ha scritto» / «n messaggi da leggere», anche a telefono bloccato. Il testo del messaggio non c'è mai. Quello che c'è dentro occupa sempre 2048 byte (2150 con
  quello che serve ad aprirla): da fuori le buste sono tutte uguali.
- **Ogni avviso dice tutto quello che aspetta**: ad un telefono spento o senza rete Apple consegna solo l'ultima busta, e gli avvisi si sostituiscono l'uno con
  l'altro. Perciò ogni busta porta messaggi da leggere, l'ultima chiamata non letta (il telefono la dice per quindici minuti) e inviti senza risposta, e l'avviso li dice
  insieme («3 messaggi da leggere · 1 invito»): una chiamata non sparisce se arriva un messaggio, né un invito se arriva una prova. Se con una chiamata in vista arriva
  un invito, il titolo resta la chiamata e dopo la frase si dice quello («Venite un momento · una cena spostata»). Degli inviti nomina quelli che lì non si sono
  ancora visti con l'app davanti agli occhi, o non ancora così come sono adesso; gli altri, già visti e senza risposta, restano nel numero. Un invito che nello spazio di famiglia non è ancora
  arrivato non si annuncia.
- **Chiamata a tutti (7)**: nei Messaggi, «🔔 Chiama tutti» fa scegliere una di sei frasi pronte (`CHIAMATE` in `motore.js`) e la manda a tutti: è un
  messaggio della chat con il campo `ch`. L'avviso dice «🔔 … chiama tutti» e la frase, e resta in vista un quarto d'ora anche se intanto qualcuno risponde.
  Sull'avviso finisce solo una frase dell'elenco, mai un testo scritto a mano. Nella riga dei tasti rapidi viene prima delle risposte pronte: sul telefono «👍 Ok» si
  raggiunge scorrendola.
- **Inviti del calendario (5)**: una cena o una festa nuova, o che cambia giorno od ora, suona agli invitati con i Messaggi che devono ancora rispondere (chi
  aveva già risposto lo sente solo se cambia giorno od ora). L'avviso dice chi invita e se è una cena o una festa («Apri per rispondere» / «Apri per vedere
  quando»): titolo, luogo e data restano nell'app. Non suona per gli altri appuntamenti, per un cambio di solo luogo, titolo o invitati, per una risposta, per
  un invito tolto o passato, né a chi viene aggiunto dopo a un invito che c'era già. In Oggi un invito cambiato dopo la risposta (anche solo nel luogo o nella
  nota) si vede in «In arrivo» con la risposta che si era data, se è entro due settimane (più lontano lo dice il riquadro «Calendario», uno alla volta): il tocco porta
  al suo giorno nel Calendario. Lì e nei Messaggi la risposta di prima non è più accesa, e una riga ricorda qual era, finché non si risponde di nuovo; chi sta cambiando
  una cena o una festa lo legge prima di salvare. Una risposta vale per com'era l'invito quando si è risposto: data senza rete
  sotto il giorno di prima, saputo del cambio si chiede di nuovo.
- **Controllo da Regia (2)**: in «Chi lo riceve» ogni persona con gli avvisi attivi ha «Prova», che manda un avviso di prova solo ai suoi telefoni («È solo
  una prova di …»). Se Apple risponde che un telefono non è più iscritto (404 o 410) la riga dice «non riceve più»: lo segna chiunque provi a mandargli un
  avviso, e finché non si è iscritto da capo non gli si manda altro, tranne «Prova». Si iscrive da solo la prossima volta che lì si apre l'app (un tentativo ogni
  volta che l'app torna davanti); se per farlo l'iPhone vuole un tocco, il telefono risulta «da attivare» e quel tocco lo chiede la finestra. Con più apparecchi
  la riga dice «non riceve più» solo se non ne resta nessuno attivo. Un telefono mai aperto, o con le notifiche spente nelle Impostazioni dell'iPhone, da qui non
  si può distinguere finché lì non si apre l'app: poi risulta «da attivare».
- **Richiesta all'apertura (1)**: l'iPhone dà il permesso solo dopo un tocco, quindi «da sé» vuol dire che l'app lo chiede: al primo controllo riuscito di una
  visita una finestra dice che cosa arriva, con «Attiva» e «No, grazie». «No, grazie» non lo fa chiedere più, e così la ✕ della riga nei Messaggi, anche se
  toccata con la versione di prima (resta in Impostazioni, e attivandolo da lì quel no non vale più; nell'app di Marco anche il riquadro di Oggi porta a quella scheda); chiusa senza rispondere, con un tocco fuori o uscendo
  dall'app, torna il giorno dopo. Chi aveva già dato il permesso per il numero semplice, e non aveva detto di no, viene iscritto senza toccare niente e la finestra
  glielo dice, con «Spegni»; se l'iPhone vuole comunque un tocco lo si chiede, se Apple non risponde si riprova alla visita dopo. A chi risponde «Non consentire»
  all'iPhone la finestra spiega dove si cambia idea (l'iPhone non lo chiede una seconda volta). È l'unica domanda che l'app fa all'apertura (`REGOLE.md`, regola 9).
- **La finestra non interrompe**: compare solo nei primi quindici secondi di una visita (che comincia aprendo l'app, o tornandoci dopo più di cinque minuti),
  quando la pagina è pronta, non si sta scrivendo e non ci sono menu, fogli, feste o blocchi aperti (`window.FM_OCCUPATA` di ogni app dice il resto: prima
  configurazione, festa del giorno ancora da vedere); dopo una festa aspetta che finisca. Passati quelli, se ne riparla alla visita dopo. Per quattro decimi da
  quando si vede davvero non ascolta i tocchi, e il secondo tocco di un doppio tocco non passa alla pagina sotto. Finché è aperta l'app non si aggiorna da sola.
  Mentre si aspetta l'iPhone o Apple si può chiudere. I suoi tasti restano sempre in vista, anche con le scritte ingrandite o il telefono di lato. Con la tastiera:
  Tab tra i suoi tasti, Esc la chiude.
- **Precedenza**: il campanello suona appena il messaggio è arrivato nello spazio di famiglia, prima di ogni altra richiesta dell'app, con la priorità alta della
  rete e anche se chi scrive esce subito dall'app. **Ogni telefono ha la sua richiesta**: uno che non risponde non fa aspettare gli altri. Se il servizio o
  Apple non rispondono riprova dopo tre secondi, poi ai controlli dopo, sempre più di rado (fino a un'ora), e subito quando torna la rete o si mette via
  l'app; con i soli telefoni rimasti indietro, per un giorno (un invito finché è nel futuro). Un rifiuto di Apple si riprova qualunque numero abbia (404 e 410
  no: quel telefono non è più iscritto). Se si perde solo la risposta, prima di rimandare chiede al servizio se c'è, e dopo sei partenze senza notizie smette; la
  busta si prepara dopo quella domanda, così quello che intanto è stato letto, tolto o ha avuto risposta non suona.
  Le attese hanno un limite: dodici secondi per leggere da GitHub, ventiquattro per scriverci (di più se il file è grande), venti per Apple. Alla seconda volta è il
  quadruplo, e resta così finché una richiesta dello stesso tipo non torna svelta: una rete lenta prima o poi passa. Otto per il service worker e per togliere
  un'iscrizione, sessanta per il permesso dell'iPhone; una risposta arrivata dopo non conta più. Un inciampo di GitHub che passa da solo (occupato, guasto, un attimo
  senza rete) si riprova dopo due, quattro e otto secondi se c'è qualcosa da mandare, o se col campanello attivo lo spazio non si è ancora riletto. Sull'iPhone di chi
  riceve la precedenza la danno le sue impostazioni, che l'app non può cambiare: col «Riepilogo programmato» l'avviso aspetta l'ora del riepilogo, con una Full
  immersion resta muto se l'app non è tra quelle consentite. Regia lo ricorda in «Chi lo riceve».
- **Lo stesso avviso non suona due volte**: se arriva di nuovo (la risposta del servizio si era persa), o quando lì è già stato letto tutto o si è già risposto, si
  mostra ma è muto: l'iPhone pretende che ogni notifica si veda. Suona se porta almeno un messaggio o un invito di cui quel telefono non ha ancora dato l'avviso.
- **Il tocco porta dove quella cosa si legge**: un messaggio o una chiamata nei Messaggi, un invito nuovo in Oggi, dove si risponde (con «In arrivo» tutto aperto),
  uno spostato o più lontano di due settimane nel Calendario. Chi intanto ha già toccato altro nell'app non viene spostato; se era aperto il tavolo delle Carte si
  chiude, e la partita resta salvata.
- **Una chiamata si vede anche con l'app aperta**: una fascia in alto su ogni pagina, con chi chiama e la frase; nei Messaggi solo se lì la chiamata non è in vista. Un
  tocco porta proprio a quel messaggio; se ne va quando è letta, con la ✕ o dopo un quarto d'ora. Appena comparsa lascia passare i tocchi: chi stava per toccare ☰
  tocca ☰. La vede anche chi non ha attivato gli avvisi. Scritta senza rete e partita dopo più di un quarto d'ora non chiama più nessuno: è un messaggio come gli altri. Chiusa con la ✕ non torna nemmeno riaprendo l'app.
- **Il numero resiste alle copie vecchie**: GitHub per qualche secondo può dare lo spazio com'era un attimo prima. Ogni busta dice a che punto era il file di
  chi l'ha mandata: se l'app ne trova uno più vecchio tiene numero e avviso com'erano e rilegge da sola dopo 3, 6, 12 e 24 secondi. Se a tornare indietro è il proprio file (una
  scrittura data per persa che arriva dopo quella rifatta), passato un minuto il telefono lo riscrive. Sull'iPhone il service
  worker può non trovare l'app anche se è aperta: perciò l'app guarda da sé, ogni dieci secondi e solo sul telefono, se è arrivata una busta. Finché non ha riletto lo
  spazio, toccare qualcosa o uscire non azzera niente: si tolgono solo le cose lette.
- **Con l'app bloccata** (Face ID o codice) niente conta come letto; appena sbloccata la pagina si rifà, e quello che si ha davanti è letto subito, senza dover scorrere.
- **Che cosa si vede da fuori**: come prima. Cloudflare e Apple vedono quando parte un avviso e verso quali telefoni; il nome, la frase della chiamata e il
  tipo di invito stanno dentro la busta, che apre solo il telefono che la riceve. Se a schermo bloccato il testo dell'avviso si legge lo decide ognuno sul
  suo iPhone: Impostazioni → Notifiche → «Mostra anteprime» (Sempre, Quando sbloccato, Mai), anche per la sola app.
- **Dati salvati** (solo aggiunte, niente si cancella). Nello spazio di famiglia, e le versioni di prima le ignorano: nei messaggi il campo `ch` (chiamata); nelle
  risposte agli inviti `v` (com'era l'invito quando si è risposto); nel file di ognuno `muti` = `{ "<lettera>.<dispositivo>": impronta dell'indirizzo che Apple ha
  rifiutato }`, che vale finché quel telefono ha ancora quell'iscrizione. Solo sul telefono: `fm-…-campanaVista` (il giorno dell'ultima richiesta) e
  `fm-…-campanaDaDire` (iscritto da solo, ancora da dire), `fm-…-fasciaVia` (le chiamate chiuse con la ✕), oltre a `-noCampana` che c'era; `fm-…-suona` cambia forma (per ogni telefono quante volte si è provato;
  quella di prima si legge ancora); in `fm-…-attesa`, con i messaggi non ancora arrivati, anche gli inviti (`e:` nuovo, `s:` spostato) e, col meno davanti all'ora, i
  messaggi già arrivati e solo corretti; nella memoria `fm-campana` del service worker `campana-stato` (che cosa l'app ha già letto e quali inviti conosce, quando è
  arrivata l'ultima busta, la chiamata ancora in vista), `campana-tocco` (quando si è toccato un avviso e dove porta) e `campana-detti` (i messaggi e gli inviti di
  cui si è già dato l'avviso, gli ultimi trecento). Spegnendo gli avvisi quella memoria si svuota.
- **Limiti**: suono e vibrazione li sceglie l'iPhone, non l'app (uno solo per tutti gli avvisi «di default»: Impostazioni → Suoni e feedback aptico);
  quanto testo si legge e dove compare l'avviso dipendono dall'iPhone e dalle sue impostazioni. Nell'app di Marco il numero sull'icona conta messaggi e
  richieste, non gli inviti, come prima. Un invito tolto da chi l'aveva messo resta contato finché non si riapre l'app; uno spostato, se poi arriva un messaggio, resta
  nell'avviso come invito senza dire che è cambiato. Una chiamata eliminata sparisce dagli avvisi appena chi l'aveva fatta scrive altro: se non scrive, sui telefoni che
  l'avevano già ricevuta può ripetersi finché non la si legge o passa il quarto d'ora.
  Un avviso comparso da meno di trenta secondi l'iPhone non lo lascia togliere: con più messaggi di fila se ne vede uno per messaggio, finché non si legge tutto
  nell'app o non ne arriva un altro dopo mezzo minuto; chi legge ed esce prima di mezzo minuto li ritrova lì, già letti, finché non riapre l'app o non arriva un altro avviso. Toccando un avviso con l'app già aperta l'iPhone a volte la porta solo davanti: per questo una chiamata ha anche
  la fascia. Un messaggio che ci mette secondi a partire, mentre qualcuno legge quello di un altro scritto un attimo dopo, a lui risulta già letto e non suona (è il
  limite della chat di due messaggi negli stessi secondi). Con la rete molto lenta una busta può arrivare dopo una partita più tardi: il numero si corregge all'avviso
  dopo, o aprendo l'app. Se la risposta del servizio si perde e intanto di un invito si cambia il luogo, quell'invito può suonare due volte. Un messaggio scritto con l'orologio del telefono avanti di più di cinque minuti (messo a mano) torna «da
  leggere» finché quell'ora non è passata; con l'orologio indietro ci si regola sull'ora dell'ultima scrittura nello spazio, che GitHub dice con ogni lettura. Sui telefoni che non hanno
  ancora la versione nuova (basta aprire l'app una volta) una chiamata o un invito si vedono come «Nuovo messaggio in famiglia» senza altro, e per un invito il numero
  non cambia.
- Prove: `campanello_chi_t`, `campanello_chiamata_t`, `campanello_inviti_t`, `campanello_controllo_t`, `campanello_da_se_t`, `campanello_da_se_gia_t`,
  `campanello_finestra_t`, `campanello_blindato_t`; chi manda: `campanello_strada_t`, `campanello_github_t` (GitHub che inciampa), `campanello_lenta_t` (rete lenta,
  memoria piena); chi riceve, con gli avvisi veri del browser: `campanello_telefono_t`, `campanello_visti_t` (quello che il telefono sa già), `campanello_caso_t` (i
  difetti trovati da una famiglia simulata a caso), `campanello_dove_t` (dove si legge un invito cambiato o lontano), `campanello_fascia_t`; i tocchi e la finestra:
  `campanello_tocchi_t`, `campanello_attese_t`, `campanello_tasti_t`, `campanello_chiusa_t` (la fascia e la ✕), `campanello_traverso_t` (telefono di lato); gli inviti cambiati:
  `campanello_rispondi_t`; i casi rari: `campanello_sblocco_t` (app bloccata), `campanello_viva_t` (app messa via ma ancora viva), `campanello_insieme_t` (chiamata e invito),
  `campanello_piena_t` (memoria piena nell'app di Marco), `campanello_orologi_t` e `campanello_indietro_t` (orologi sbagliati), `campanello_tardi_t` (scritture in ritardo). Più quelle della sezione sopra, adattate. **Da provare su iPhone veri**: la finestra alla prima apertura
  dopo l'aggiornamento e il permesso chiesto da «Attiva»; chi aveva già il numero sull'icona (deve trovarsi iscritto senza domande dell'iPhone: se invece
  serve un tocco, compare la richiesta); il nome nell'avviso a telefono bloccato; una chiamata a tutti, anche con
  l'app aperta; un invito nuovo e il tocco che apre Oggi; un invito spostato; «Prova» da Regia su un altro telefono; un avviso che arriva due volte (il secondo muto);
  tre messaggi di fila in meno di mezzo minuto; con il blocco dell'app acceso, un messaggio letto appena sbloccata.
- Tornare indietro: «Scollega» in Regia ferma subito gli avvisi nuovi e la richiesta all'apertura; iscrizioni e avvisi già arrivati restano sui telefoni, e ricollegando
  si riparte da soli. Rimettendo in rete la versione di prima, gli avvisi ancora da rimandare si perdono; messaggi, inviti e risposte no.

## Calendario, primo collegamento e cena di Natale: tre difetti corretti (2/1/2027)
Visti durante il lavoro sul campanello e corretti insieme su richiesta di Marco. Nello spazio di famiglia non cambia la forma di nessun dato.
- **Calendario, tutte le app**: quello che si scrive in «＋ Nuovo» o «✏️ Modifica» non si perde più cambiando pagina o giorno, aprendo un avviso o chiudendo l'app. Resta
  su quel telefono (`bozze`, voce `cal`) finché si salva, si toglie l'appuntamento o si butta via col tasto della riga in cima al modulo: «L'avevi iniziato e non salvato» con
  «Ricomincia da capo», che chiede conferma; «Ci sono modifiche non salvate» con «Lascia com'era». La riga dice anche giorno, ora e persone, che se no si salverebbero senza
  averli riguardati, e segue quello che si corregge (il giorno per nome, mai «domani»: col modulo lasciato davanti la notte sarebbe sbagliato). Si ricordano solo i campi toccati a mano: gli altri seguono l'appuntamento com'è adesso, anche salvando, così non si disfa
  quello che intanto ha cambiato un altro dispositivo. Il giorno per cui si sta scrivendo (anche uno già passato, per segnare una visita di ieri) lo cambia solo un altro giorno
  toccato nel mese, non uno passato, che si tocca per guardare; una data messa a mano, se c'è un testo, nemmeno quello. Se la data scritta è passata da allora, la bozza si butta
  via da sé; se è passato solo il giorno proposto dal modulo il testo resta, e il modulo ripropone domani (lo stesso se
  passa il giorno scelto nel mese mentre l'app è aperta). Con un testo lasciato a metà l'elenco degli appuntamenti continua ad aggiornarsi (non mentre il dito scorre verso il modulo: il gesto tornava indietro), e di un
  doppio tocco su «Aggiungi al calendario» vale solo il primo: il secondo rispondeva all'appuntamento appena nato. Prova: `calendario_bozza_t`.
- **Primo collegamento, le sei app e l'iPad di Marco**: letto l'invito il telefono è già collegato. Se la prima lettura dei dati non riesce, la pagina non dice più «Non
  riuscito»: dice che cosa manca («Manca la rete: appena torna mi collego da sola», `FM.esitoCollega`) ed entra da sé quando i dati arrivano, anche riaprendo l'app (l'invito
  risulta usato solo allora). «Non riuscito» resta per quello che da solo non passa: un codice sbagliato o già usato, la chiave non valida, lo spazio che non c'è, il proprio
  file che non si legge, il telefono che non riesce a salvare; e se la rete manca prima ancora di leggere l'invito, dove basta riprovare (un invito che non risponde si lascia
  dopo dodici secondi, dal secondo tentativo dopo quarantotto, perché una linea lenta deve farcela; passando a un'altra app e tornando si rilegge da solo, ogni volta). Vale
  l'ultimo codice dato, anche mentre se ne prova un altro. La casella vuota vuol dire «riprova»: l'ultimo codice che la rete non ha lasciato leggere (per esempio un QR
  inquadrato), se no quello dell'icona; se l'app è già collegata si rileggono solo i dati, e lo stesso fa «Riprova» sull'iPad. Un link già usato nella casella non ci resta, così
  quello nuovo si incolla in un colpo. «Ricollega con un nuovo codice» segna sul telefono quale collegamento c'era (`rilego`), così la pagina non si chiude per quello vecchio.
  Chi si ritrova la memoria dell'app svuotata dal sistema, dopo il benvenuto rientra da solo. Prova: `primo_collegamento_t`.
- **Cena di Natale, app di Marco**: non mette più da sola in calendario la cena del 24 dicembre (la data è passata). Su un suo dispositivo nuovo, se quella cena era stata spostata,
  ne aggiungeva decine di copie nei dati; il Calendario ne mostrava una sola. La cena che c'è resta com'è; le copie con lo stesso numero spariscono da sole aprendo l'app. Prova:
  `cena_natale_t`.
- Tornare indietro: rimettendo in rete la versione di prima le bozze degli appuntamenti lasciati a metà non si vedono finché c'è quella; e su un dispositivo di Marco collegato nel
  frattempo la cena di Natale può ricomparire, con le copie che non si vedono. Nient'altro si perde.

## Oggi più compatta (26/12/2026)
Vale per l'app di Marco e per le sei di famiglia; nessun dato salvato cambia. Prova: `oggi_compatta_t`.
- **«Fermate vicine» su due righe per fermata** (`sezOggi` in `vicino.js`): nome e distanza; sotto i minuti dei prossimi passaggi e, in grigio, le altre linee
  («anche 52»). I numeri sono larghi uguali e i nomi in colonna. Mentre gli orari arrivano al loro posto ci sono le linee, così il riquadro non salta. I passaggi si vedono
  sempre tutti: con le scritte ingrandite o un capolinea dal nome lungo vanno a capo; se manca il posto resta fuori solo «anche…» (toccando la fermata c'è tutto).
- **Un tasto solo, in testa** («● 09:05 ↻»): dice di quando sono gli orari e con un tocco rifà posizione e orari insieme. Se la posizione non arriva restano le fermate di
  prima con gli orari nuovi; se è di più di dieci minuti fa il riquadro lo dice. «aggiorno…» mentre chiede, rosso se GTT non risponde.
- **Riquadri alti quanto quello che dicono**: date corte («sab 9 gen, 18:30», `FM.quandoBreve`), «lista vuota» senza ripetere «Spesa» (il nome si dice se la lista è
  un'altra), il numero grande solo quando c'è qualcosa di nuovo, l'ultimo riquadro da solo prende tutta la riga. Sull'iPhone di Marco Oggi sta in una schermata.

## Tutte le sezioni più fitte (26/12/2026)
Vale per l'app di Marco (Muoviti, Marco, Regia), per le sei di famiglia e per Carte, che usa lo stesso motore; nessun dato salvato cambia. Prova: `spazi_t`.
- **Una misura sola**, da usare anche per le pagine nuove: testo su più righe con interlinea al massimo 1,34 volte il corpo (quella delle app dell'iPhone, 17 punti su 22);
  dentro ai riquadri 9 punti sopra e sotto e 12 ai lati; 8 punti tra un riquadro e l'altro; 10 sopra i titoli di sezione; 12 ai lati della pagina.
- **Le scritte restano grandi uguali**: cambia solo il numero grande dei riquadri di Oggi (da 38–40 a 30). Righe e tasti molto alti si abbassano, mai sotto i 44 punti;
  collegamenti da soli, righe da spuntare, avvisi GTT e titoli di sezione hanno anzi una zona da toccare più alta di prima.
- **Disegni animati in cima** (`disegni.js`): Calendario e Turni finiscono dove finisce il disegno, senza la fascia vuota sotto.
- `spazi_t` apre tutte le pagine delle due app con dati inventati (anche gli argomenti di Semestre e Ingegneria, e le sezioni tutte chiuse e tutte aperte) e controlla
  interlinea, bordi interni, vuoti oltre 34 punti, scritte a meno di 8 punti dal bordo della loro scheda. Le eccezioni, con il perché, stanno in `SALVO`.
- **Stringendo non si perde un tocco**: la stessa prova controlla, anche col testo «molto grande», che nessun tasto finisca sotto un altro o a ridosso del bordo, che due tasti
  larghi non si tocchino e che collegamenti e righe rispondano davvero dove li si tocca.

## Stress test finale (23/12/2026)
`sh sorgenti/prove/tutte.sh stress_finale` (circa 5 minuti; non fa parte delle prove di ogni pubblicazione). Sette telefoni insieme, Regia e i
sei ingressi, su un GitHub finto che fa come quello vero nei giorni peggiori: lento, in errore una volta su quattro, una pausa imposta a un
telefono («troppe richieste»). Risultato del 23/12/2026, sulla versione con la mappa più alta e i mezzi accesi ovunque: nessun problema.
- Nessun messaggio perso, doppio o tornato dopo la cancellazione: circa 150 messaggi scritti, corretti e cancellati a raffica, telefoni senza
  rete, uno richiuso subito dopo aver scritto, uno con la memoria piena, uno con la memoria svuotata dal sistema, tutti e sette riaperti
  insieme. Riallineati in 2-3 secondi.
- Carico: 500 messaggi in chat, aperta in 0,1 s. Caso peggiore, 300 messaggi da 2000 caratteri di lettere a caso: il file pesa 637 KB, sotto
  il megabyte oltre il quale GitHub taglia (e oltre il quale l'app lo riprende intero dall'altro indirizzo).
- 25 giri di tutte le pagine e di tutte le schede: nessun errore, niente esce di lato, memoria misurata dopo la pulizia da 10,9 a 11,3 MB.
- Consegna con la rete a singhiozzo: due tentativi falliti («Non riuscito: errore 502»), al terzo si entra con lo stesso link; il link usato
  non apre più niente su un altro telefono.
- Mezzi sulla mappa: circa 100 posizioni al secondo per 30 secondi (come il server vero), 400 mezzi ricordati e 60 disegnati, 60 ridisegni
  al secondo, nessun blocco, memoria ferma.
- Se il sistema svuota la memoria dell'app, questa resta collegata grazie alla seconda copia del collegamento e ritrova tutto: ripropone il benvenuto
  e poi si rientra (dal 2/1/2027 da soli; prima si doveva toccare «Annulla, resto collegato»).

## Novità: data e fonte, controllate ogni giorno (25/12/2026)
Scheda «🔔 Novità» comune a Caluso, Semestre filtro e Ingegneria PoliTo. La prepara `sorgenti/novita/novita.py` durante la pubblicazione, al massimo ogni 5 ore. Segnala anche i documenti ufficiali che cambiano; **le schede poi si correggono a mano**. Vedi `sorgenti/family/moduli/novita/LEGGIMI.md`.
