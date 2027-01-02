# 👪 Family — sorgenti

Web app per iPhone (GitHub Pages) che mette in comunicazione la famiglia. **Regia** vive dentro **Muoviti** (pulsante 👪 nell'intestazione, o `muoviti/#family`); sei **ingressi** (a–f) per i membri, tutti con lo stesso motore.

| App | Indirizzo | Note |
|---|---|---|
| 🧭 Regia / 🙂 Marco (dentro Muoviti) | https://f6kd4bp6sr-stack.github.io/App-trasporti/muoviti/#family | tre pagine affiancate da scorrere da destra verso sinistra, **🚋 Muoviti | 🙂 Marco | 🧭 Regia** (da Muoviti si entra con 👪 o scorrendo oltre l'ultima pagina), ciascuna con il suo colore: **Regia** (oro) vede tutto (Bacheca, Messaggi di tutti, Richieste, Moduli, Collegamenti); **Marco** (azzurro) vede solo ciò che lo riguarda (Messaggi a tutti e a lui, Foto, Cena, 💞 Noi due, check-in). Muoviti resta com'è |
| Ingressi A–F | https://f6kd4bp6sr-stack.github.io/App-trasporti/family/a/ … `/f/` | icona e colore propri, tutti uguali |

Installazione: Safari → Condividi → «Aggiungi alla schermata Home», poi si apre dall'icona (le app sulla Home hanno memoria separata da Safari).

## Com'è oggi (27/12/2026)
Le sezioni con una data raccontano com'era quel giorno: se dicono altro, vale questa pagina, poi `REGOLE.md`, poi il codice.
- **Pagine**: Oggi, Muoviti, Calendario; Messaggi solo a chi Regia dà il modulo. Impostazioni, idee e guida nel menu ☰.
- **Moduli**: li assegna solo Regia; alla consegna sono tutti spenti. Gli esempi di «Zaino» e «La mia settimana» sono generici e senza giorni.
- **Inviti**: ognuno in un gist segreto suo, cancellato per intero appena usato, sostituito o scaduto (Regia controlla una volta al giorno).
- **Dati di fuori**: regola 9 di `REGOLE.md`. **Blocco con Face ID**: facoltativo, regola 7.
- **«Noi due»**: è riservato nell'app, non nella cifratura: tutti i telefoni hanno la stessa chiave di famiglia (vedi «Riservatezza tra i membri»).
- **Tolti**: check-in, biglietti e lettere di Natale, velo «Regalo di Natale», avvio di dicembre.
- **Pubblicazione**: a ogni modifica su `main`, dopo le prove. Il giro di ogni ora ricostruisce solo l'ultima versione che le ha passate.

## Come funziona
- **App indipendenti**: ogni app ha la sua memoria sul telefono (chiavi `fm-<lettera>-…`, IndexedDB `family-<lettera>`; Regia `fm-r-…`), così due app aperte nello stesso Safari non si toccano. Le versioni precedenti (memoria comune `fm-…`) vengono spostate da sole.
- **Firme**: ogni app firma il proprio file (ECDSA P-256, chiave che resta sul telefono; file `<lettera>.sig` e `<lettera>.pub`). Un file con firma sbagliata viene scartato e restano i dati precedenti. La chiave di Regia arriva col link di installazione (o alla prima lettura); quelle dei membri sono nell'elenco firmato di Regia, che le registra alla prima lettura e chiede conferma se una cambia (telefono nuovo). Il codice di riserva di Regia porta anche la sua chiave di firma (per l'iPad).
- **File vecchi e file spariti**: ogni app ricorda, per ogni lettera, l'ora dell'ultimo file buono (`fm-<ns>-visti`). Un file firmato ma più vecchio
  di oltre 10 minuti (rimesso al suo posto da chi ha la chiave GitHub) viene scartato e restano i dati recenti; il proprietario, se trova il suo file
  più vecchio di quello che ha scritto, lo riscrive subito. Se un file sparisce o non si legge, resta l'ultima copia buona (anche quello di Regia).
- **Spazio di famiglia**: un gist segreto dell'**account GitHub dedicato a Family** (mai l'account di questa repository). Regia lo crea in «Collegamenti» con una chiave che ha il solo permesso *gist*; il pulsante «Crea la chiave su GitHub» apre la pagina già impostata (`scopes=gist`).
- **Album**: un secondo gist segreto creato da Regia; una foto per file (`<lettera>-<id>.fmf`), ridotta a 1280 px e cifrata sul telefono; copia decifrata in IndexedDB (`family` → `foto`). Si scarica solo aprendo la pagina Foto.
- **Un file per telefono**: ognuno scrive solo `<lettera>.fm` (Regia `r.fm`) e legge gli altri, quindi niente conflitti.
- **Cifratura**: AES-GCM 256 bit, dati compressi prima; la chiave di famiglia viaggia solo nel codice di collegamento (`FM1:…`), che arriva all'ingresso attraverso un invito monouso (`FM2:…`, link o QR letto con jsQR, o incollato).
- **Sincronizzazione**: all'apertura, al ritorno in primo piano, ogni 60 s ad app aperta, subito dopo ogni invio. Ad app chiusa niente, tranne gli avvisi di messaggi, inviti e chiamate se Regia ha collegato 🔔 Campanello (vedi «Avvisi e numero sull'icona»).
- **Nomi e foto**: li assegna Regia in «Collegamenti» per ogni lettera (cifrati nel suo file); ciascuno può poi cambiarli (primo avvio o Impostazioni) e vale la sua scelta. Nel codice ci sono solo le lettere.
- **Regia vede tutto** (anche le conversazioni tra membri, in sola lettura) e il benvenuto di ogni ingresso lo dichiara; il primo avvio chiede il consenso.
- **Telefono nuovo**: dopo il collegamento l'ingresso riprende i propri dati dal suo file.

## Installazione con il link personale
In Regia → Collegamenti → «Mostra il link di installazione»: QR e link `…/family/<lettera>/#FM2:…`. Si inquadra con la Fotocamera (o si apre il link in Safari), poi Condividi → «Aggiungi alla schermata Home». Con l'invito nell'indirizzo la pagina toglie il manifest, così l'icona sulla Home conserva l'indirizzo completo e l'app si collega da sola alla prima apertura. Se l'invito non arrivasse, l'app chiede di inquadrare il QR o incollare il codice (o il link intero).

**Invito monouso (10/12/2026).** Il link non contiene più la chiave GitHub né la chiave di famiglia: porta solo l'indirizzo dello spazio, la lettera e una chiave usa e getta. Il codice di collegamento vero sta in un gist segreto tutto suo (dal 27/12/2026: prima era un file dello spazio, e la cronologia di GitHub lo conservava anche dopo la cancellazione), cifrato con quella chiave, nel file `inv-<lettera>.fmi` (scadenza in chiaro davanti: `FMI.<ms>.…`). L'app che si collega legge lo spazio senza chiave GitHub (gist segreto), decifra l'invito, si collega e lo cancella alla prima sincronizzazione riuscita: se la rete cade a metà, l'indirizzo dell'invito resta segnato sull'apparecchio (`invito`) e si cancella quando torna. Quindi il link rimasto nella cronologia di Safari (copiata da iCloud sugli altri dispositivi) o nell'indirizzo dell'icona sulla Home non apre più niente:
- usato una volta → «questo link è già stato usato…: chiedi a Marco un link nuovo»;
- un nuovo «Mostra il link» per la stessa lettera sostituisce il precedente (QR, «Copia il link», «Invia…» e codice a mano sono lo stesso invito);
- dopo 14 giorni scade e la prima app che si sincronizza lo toglie dallo spazio. La scadenza la controlla chi lo apre: uno scaduto e mai usato resta su GitHub, cifrato, finché Regia non si riapre.
Finché non viene usato, il link apre la famiglia: va dato solo alla persona. Il codice di riserva di Regia resta il codice completo `FM1:` (va tenuto nelle Note protette, non è un link da mandare). I codici `FM1:` delle versioni precedenti funzionano ancora. Prova: `sorgenti/prove/inviti_t.py`.
Letto l'invito l'app è già collegata: se la prima lettura dei dati non riesce la pagina lo dice e poi entra da sola (`preso`, `esito` e `collego` in `app.html`, frasi in `FM.esitoCollega`). Non si chiede un altro link. Il codice portato dall'icona (`codice`) si prova da solo ma non si scrive nella casella: vuota, il tasto (e la pagina quando si ridisegna) riprova l'ultimo codice che la rete non ha lasciato leggere (`ancora`: un QR non si può riscrivere), se no quello dell'icona, o rilegge i dati se l'app è già collegata. Prova: `primo_collegamento_t`.

**L'iPad di Marco (27/12/2026).** Regia → Collegamenti → «📱 iPad di Marco»: lo stesso invito monouso, ma della lettera `r`. Il link apre `…/muoviti/#FM2:…` e nell'invito c'è il codice di riserva di Regia, che apre e governa tutto. Per questo è più stretto degli altri: vale un'ora (`MINUTI_IPAD`), non ha il tasto «Invia…», lo apre solo l'app di Marco (le app di famiglia lo rifiutano senza consumarlo) e, passata l'ora, Regia lo cancella al primo controllo invece che al giro del giorno dopo.
- In Safari Muoviti toglie il manifest, mostra i passi per la schermata Home e non si collega. L'invito resta nell'indirizzo anche cambiando pagina, così l'icona lo conserva; aperta dall'icona l'app si collega da sola e pulisce l'indirizzo.
- «✅ Muoviti è collegata» si legge solo quando sono arrivati i dati della famiglia. Se si ferma prima lo dice («Manca la rete: appena torna mi collego da sola», le frasi sono di `FM.esitoCollega`), il collegamento resta buono e quando torna la rete finisce da sola.
- Chi ha già l'icona copia il collegamento da quella pagina e lo incolla nella casella del codice di riserva. Vale anche dopo «Rinnova lo spazio», nel riquadro «Lo spazio di famiglia non si trova più» (o «La chiave GitHub non vale più», se si è rigenerata anche quella), che ora compare da solo anche con Collegamenti già aperta.
- Uguali sui due apparecchi: nomi, foto, compleanni, moduli e quello che ci si scrive (turni, note…), messaggi, calendario. Come si uniscono: «Più dispositivi con la stessa lettera». Restano su ognuno: fermate preferite, «Le mie paline», tema e sfondi, Face ID. iPad perso: «Rinnova lo spazio», come per un telefono.
- Dati salvati. Sull'apparecchio: `fm-r-ipad`, la scadenza dell'ultimo collegamento fatto; `invito` (in ogni app), l'invito usato ancora da cancellare. Nel file cifrato di Regia: `modK`, l'ora dell'ultima modifica di ogni voce dei moduli. Quello che c'era già non cambia forma, e i file dei familiari restano com'erano. Prove: `ipad_marco_t`, `due_apparecchi_t`, `due_apparecchi_regia_t`.

## Statistiche (Regia → 📊)
Dal 25/12/2026. Ogni app registra nel proprio file (`uso`):
- `g`: le aperture per giorno, ultimi 90 giorni (`FM.uso()` senza argomenti, al massimo una al minuto);
- `sett`: quante volte si apre ogni pagina e ogni modulo, settimana per settimana (chiave: il lunedì, `AAAA-MM-GG`; dentro `{ voce: n }`). Restano le quattordici settimane più recenti, a numero e non a data: l'orologio del telefono può essere sbagliato e non deve cancellare settimane vere; la pagina di Regia guarda le ultime tredici, col suo orologio. Conta `FM.uso(voce)` quando si entra in una pagina o in un modulo: non «Oggi», non gli elenchi dei moduli, non il secondo tocco sulla pagina già aperta, non la pagina o il modulo che l'app apre da sola all'avvio. Mai l'ora, mai i contenuti. Regia e le app senza collegamento non contano niente;
- `s`: i vecchi totali «da sempre» per sezione, non più aggiornati né mostrati (restano nei file di chi li aveva).

Tra due telefoni della stessa lettera vale, per voce, il numero più alto. I numeri d'uso degli altri non restano sui telefoni di famiglia: li tiene solo Regia. Alla lettura passano solo settimane scritte come date e voci dal nome semplice, con numeri interi.

La pagina di Regia (`FM.ui.statistiche(el, { pubblicata, vai })`) mostra: quanti hanno aperto l'app oggi e le aperture della famiglia in 7 giorni; per ogni ingresso 14 quadretti col numero delle aperture (tre gradi dello stesso colore; tratteggio = dal telefono non è arrivato niente) e lo stato (collegato, app da aggiornare, nessun segnale da N giorni, dati scartati, non collegato); toccando la riga, i numeri della persona (7 giorni, i 7 prima, giorni su 30, cinque settimane, che cosa apre in 4 settimane, moduli accesi senza aperture contate nelle tredici settimane, idee ancora aperte, ultimo segnale col giorno); sotto, «Che cosa si usa» per settimana, 4 settimane o 3 mesi, con chi lo usa. «App da aggiornare» si dice solo dopo aver letto la versione pubblicata degli ingressi (`family/a/version.json`, uguale per tutte le lettere): la legge Muoviti quando disegna la pagina e la rilegge ogni cinque minuti, perché dopo una pubblicazione l'app di Regia può essere ancora quella aperta prima.

Il benvenuto e «Come funziona» lo dichiarano («Cosa vede Regia»). Prove: `sorgenti/prove/statistiche_conta_t.py` (i telefoni), `sorgenti/prove/statistiche_t.py` (la pagina).

## Sfondo
Pagina bianca e riquadri grigio chiarissimo. Dal 18/12/2026 il tema di base è «come l'iPhone» (chiaro di giorno, scuro se il telefono è scuro); chi aveva già scelto chiaro o scuro nel questionario lo tiene. Si cambia in Impostazioni → Aspetto.
Nel questionario e in Impostazioni → Aspetto si sceglie Bianco o un colore tenue (Sabbia, Pesca, Rosa, Lavanda, Cielo, Menta) oppure una foto
(ridotta e salvata solo sul telefono). Chiavi `fm-<lettera>-tinta` e `fm-<lettera>-sfondo`; col tema scuro i colori tenui non si usano.

## Meno contorni (7/12/2026)
Riquadri, riquadri di Oggi, appuntamenti, fermate vicine, agenzie, linguette e tasti grigi non hanno più il contorno: li distingue
già il grigio chiaro (in tema scuro il grigio scuro). Restano solo i bordi che dicono uno stato (linguetta scelta, riquadro nuovo,
passaggio in corso), i campi da scrivere e le linee di separazione nelle liste. Calendario: oggi in colore tenue invece del riquadro,
linguetta del giorno scelto corta («Domani · 8 dic») per non tagliarla; nei disegni niente contorni e testi piccoli un po' più grandi.

## Barra in basso (7/12/2026)
Icone grandi (29–30 px); sotto le etichette la zona della linea Home meno 16 px (almeno 6 px): icone più in basso, vicine al bordo.
Colori vivi: icone a colori pieni anche quando non scelte; la pagina aperta ha la pastiglia piena (colore dell'app al 32%) con un
alone, icona più satura ed etichetta in grassetto. Tinte di linguette, calendario e disegni un po' più piene.
In alto il titolo sta subito sotto la fascia dell'ora e della batteria (margine = zona superiore, almeno 24 px), mai dentro:
lì iOS sfuma quello che c'è sotto perché l'ora resti leggibile, e il titolo veniva sfocato.
Striscia vuota in basso (iOS 26, WebKit 301108): con barra di stato trasparente e viewport-fit=cover l'app installata parte più corta
dello schermo di quanto è alta la barra dell'ora e sotto iOS non disegna nulla. Rimedio nel CSS di ogni app: nell'app installata
(`display-mode: standalone`) `html` alto 100vh e `body` almeno 100vh; iOS porta la pagina a piena altezza.
Bug di iOS nelle app installate: dopo la prima tastiera la pagina può restare più bassa di 50–60 punti fino alla chiusura dell'app
(barra sollevata, fascia vuota sotto). Rimedio in `motore.js` (vale per Muoviti e per le app di famiglia): a tastiera chiusa, se
l'altezza è sotto quella dello schermo, la pagina (e un elemento invisibile alto quanto lo schermo) si nasconde e si rimostra nello
stesso istante, si riassegna l'impostazione `viewport` e si riallinea lo scorrimento (iOS 26 lascia anche uno spostamento verticale
dopo la tastiera); gli scorrimenti restano dove erano. Si controlla agli eventi (tastiera chiusa, ritorno nell'app, cambio di misura) e
ogni 2 secondi; alla stessa altezza al massimo 3 tentativi, che ripartono tornando nell'app.

## 🎆 La piccola festa (24 dicembre e compleanni)
Conto alla rovescia in Oggi (tutte le app, `FM_FESTA.conto`): per Natale compare negli ultimi 10 giorni; per un compleanno da 30 giorni
prima. Da 30 a 11 giorni è una riga sottile, del colore dei riquadri («🎂 Compleanno di … · tra 24 giorni», senza gli anni); da 10 a 1
è il riquadrino blu notte, ad esempio «🎄 Natale · tra 7 giorni» oppure «🎂 Compleanno di … · compie 25 anni · domani» («Il tuo
compleanno · compirai …»). Se le feste vicine sono due vince la più vicina; lo stesso giorno, Natale.
`festa.js` (lo stesso in Muoviti) ha due scene su canvas, con un testo al centro:
- 24 dicembre: i fuochi d'artificio, «Buon Natale!», «Auguri da tutta la famiglia 🎄» (anche per chi compie gli anni quel giorno).
- Compleanni: la torta con le candeline (`Torta`, scena «torta» di `FM_FESTA.oggi`). I festoni si srotolano, la torta arriva sul
  tavolo scivolando da davanti, le candeline si accendono: sono le cifre degli anni (cinque candeline se l'anno non c'è) e la glassa ha il colore del tondino di chi
  festeggia (`FM.colore(lettera)`; rosa se i festeggiati sono due). Chi compie gli anni legge «Tanti auguri, nome!» e spegne le
  candeline con un tocco (fumo, poi coriandoli e palloncini), con un secondo tocco entra; gli altri leggono «Oggi è il compleanno di
  nome!» davanti alla torta accesa ed entrano con un tocco (la scritta compare dopo il titolo). Gli anni non sono più un numero
  grande: restano come riga nascosta per chi ascolta lo schermo.
  La scena è sempre uguale (numeri casuali con seme 7, movimento a passi fissi di 1/60 di secondo) e prende le misure dallo spazio
  che il testo lascia libero: sui telefoni dritti è quella approvata, su iPad torta e testo sono più grandi, a schermo di traverso o
  con un titolo lungo torta e festoni rimpiccioliscono invece di coprire il testo. Se lo schermo viene girato si rifà e riprende dal
  punto in cui era.
  La scena ha profondità: dietro la tela che si muove c'è un fondale fermo, dipinto una volta sola su una seconda tela (`fondale`): la
  parete in penombra, due mazzi di palloncini lontani e sfocati, il tavolo con la tovaglia a pallini in prospettiva (`Vista`). La
  torta si vede un po' dall'alto (`RHO`: ogni cerchio appoggiato è un ovale); la luce viene da sinistra, in alto, e le ombre cadono a
  destra (sul tavolo, sul piatto, tra i piani, sotto glassa e cifre, dei festoni sulla parete); le candeline accese rischiarano torta,
  parete e tovaglia. I coriandoli stanno su due piani (dietro e davanti alla torta), si posano sul tavolo e ci restano, mai sotto la
  scritta in basso né a ridosso. Se il disegno si rompe, anche a scena avviata, fondale e torta se ne vanno insieme: restano il testo
  e «Tocca per entrare». Al ritorno nell'app la scena si ridipinge da capo, fondale compreso.
  Con coriandoli e palloncini parte la canzoncina «Tanti auguri a te» (`FM.suoni`, ricetta `auguri`): per chi festeggia al tocco che
  spegne le candeline, per gli altri solo se l'audio è già sveglio; finché suona la festa resta aperta. Vedi «Canzoncina alla festa
  di compleanno» (26/12/2026).
- La data di nascita la scrive Regia in «🎂 Compleanni» (anche la propria), nel suo file cifrato (`comp`: "AAAA-MM-GG", accettato
  anche il vecchio "MM-GG"; `FM.nascite()`, `FM.compleanni()`). Niente di nuovo nei dati salvati.
- Regia → 🎂 Compleanni (solo nell'app di Marco): conto alla rovescia per Natale e per ogni compleanno (giorni e anni in grande),
  data di nascita per ognuno, e «Prova la festa»: simulazione accesa/spenta (accesa = la festa parte subito e a ogni apertura di
  Muoviti, con la scena e i testi veri), varianti Natale / il tuo compleanno / compleanno di un altro, «▶ Fai partire adesso».
  La prova resta su quel telefono (`fm-r-festa-prova`) e non tocca la festa vera.
- Compare alla prima apertura del giorno (dopo Face ID), al posto del banner; chiave `fm-<lettera>-festa`. Non blocca mai l'app: i
  fuochi si chiudono da soli dopo 11 secondi; la torta finisce da sola (11 secondi per gli altri, 15 per chi festeggia se non
  tocca) e ha comunque un limite di 20, contato solo con l'app davanti agli occhi: chi esce un momento la ritrova dov'era; se il
  disegno non parte restano il testo e «Tocca per entrare». Quel giorno in Oggi c'è
  «🎂 … Rivedi la festa» («🎆» a Natale). Con «Riduci movimento»: a Natale scintille ferme, ai compleanni la torta ferma con le
  candeline accese; un tocco chiude.

## Pulizia del 7/12/2026 (versione finale)
Tolti i rami non più usati: album di famiglia (gist delle foto, cache, griglia e vista a schermo intero: la sezione Foto non c'era più;
un album già creato si cancella con «Rinnova lo spazio»), versione semplificata (nessun ingresso la usava), `nuovaCena`, `caricaLive`,
l'alias `ui.cena`, esportazioni mai usate, CSS del vecchio selettore delle sotto-pagine di Vicine, del check-in in Oggi di Regia e degli
sfondi scuri di Muoviti, il vecchio passo di `pubblica.py` per la Regia della Fase 0. Restano apposta le migrazioni delle memorie
vecchie (`migra`, pagine `VECCHIE`) per i telefoni che avevano già una versione di prova. Nel repository ci sono solo i rami `main`
e `storie-raccontami` (da tenere).

## Disegni animati (dal 7/12/2026, come in Muoviti)
`disegni.js` (lo stesso di Muoviti, copiato da `pubblica.py` in ogni cartella) disegna una striscia animata sopra la pagina:
- Oggi: i quattro riquadri sono scorciatoie (Fermate vicine, Messaggi, Calendario e, come quarto, la lista della spesa se accesa, altrimenti
  lo zaino, i turni o la prima sezione accesa da Regia, oppure le idee). Messaggi; Calendario (settimana di oggi e prossimo appuntamento);
  sezioni: Noi due, Il mio angolo / zaino, Turni.
- Muoviti: in ogni linea «il tuo mezzo: quando passa» con il tasto «🔄 Aggiorna orario» che funziona davvero e la bolla con i minuti veri
  (🚌 per i bus, 🚋 per i tram); Metro; Fermate vicine; Linee. Il disegno c'è solo nella pagina aperta.
- Si riscrive solo se cambia qualcosa, così l'animazione non riparte a ogni sincronizzazione; con «Riduci movimento» resta fermo.
- Scritte più leggibili (7/12/2026): linguette 15 px con icone 22 px; titoli dei disegni 14, testi del disegno delle Linee 12,5.
- Linguette dei trasporti più basse e colorate: linee arancio, Metro azzurro, Fermate vicine e Linee verde, Agenzie e Gestione lavanda.
- Barra in basso: la pagina aperta sta su una pastiglia nel colore dell'app e fa un piccolo salto.

## Avvisi e numero sull'icona (prima «Pallino sull'icona»)
Senza campanello si attiva solo dalle Impostazioni (dal 20/12/2026 non viene più proposto all'apertura): su iPhone il numero sull'icona richiede il permesso notifiche, che iOS non permette di saltare. Finché Regia non collega 🔔 Campanello l'app non manda notifiche: il permesso serve solo al numero, e la scheda lo dice (26/12/2026).
Impostazioni (ingressi) e home di Marco (Muoviti) → «Attiva il pallino»: con il permesso notifiche l'icona mostra il numero delle novità (messaggi da leggere; per la famiglia anche inviti da rispondere o cambiati e risposte alle idee, per Marco le richieste nuove). Si aggiorna quando l'app viene aperta o chiusa: senza un servizio di notifiche push non cambia ad app chiusa.
Col campanello (1/1/2027) il numero cambia anche ad app chiusa quando arriva un messaggio, un invito o una chiamata a tutti, insieme a un avviso: come funziona sta nel `README.md` principale, «Campanello». La scheda è una sola per le due app (`FM.schedaPallino` e `FM.tastoPallino` in `motore.js`): col campanello si chiama «🔔 Avvisi e numero sull'icona» e il tasto «Attiva gli avvisi», senza resta «🔴 Pallino sull'icona».
Sempre dall'1/1/2027, per scelta di Marco, col campanello collegato l'app lo propone da sé all'apertura, al più una volta al giorno finché non si risponde («Attiva», «No, grazie» o la ✕ nei Messaggi; è l'unica eccezione a «non viene più proposto all'apertura» qui sopra): la finestra è del motore (`finestraCampana`), uguale nelle due app; ogni app dice quando non va interrotta con `window.FM_OCCUPATA`.

## Più dispositivi con la stessa lettera
Ogni scrittura porta l'identificativo del dispositivo; se il file su GitHub è stato scritto da un altro dispositivo (es. Regia su iPhone e iPad) i dati si uniscono prima dell'invio (liste per id, cancellazioni ricordate in «via»).

**Dati dei moduli (27/12/2026).** Fino a quel giorno di ogni modulo valeva l'ultimo salvataggio per intero: i turni segnati su iPhone e iPad tra un allineamento e l'altro si cancellavano a vicenda. Adesso Regia tiene l'ora dell'ultima modifica di ogni voce (un giorno dei turni, un impegno, una nota), anche di quelle tolte, e i due apparecchi si uniscono voce per voce: di ognuna vale la modifica più recente (`segnaVoci` e `fondi`, in `motore.js`).
- Le ore stanno nel file cifrato di Regia: `modK[modulo]["sezione/voce"]`, in millisecondi, per un anno. I telefoni di famiglia non le ricevono (le toglie `pulisci`) e non ne hanno: lì il telefono è uno solo, e di un modulo vale l'ultimo salvataggio per intero, come prima.
- Non serve sapere che cosa l'altro aveva già letto. Un invio che non parte, uno arrivato senza risposta, due salvataggi nello stesso momento, uno spazio rinnovato: non si perde niente, e quello che si è tolto non torna.
- Una voce di un elenco si riconosce dall'`id`, dal giorno di partenza (contratti dei turni), dall'ora (partite di Carte) o, se è un testo, dal testo (regole di casa, barzellette preferite). Valgono per intero, con una sola ora: un valore semplice, un elenco dove una voce non si riconosce (i modelli dei turni) e le schede elencate in `SCHEDE` (l'orario previsto, le regole di una partita), perché l'inizio di un orario con la fine dell'altro sarebbe un orario inventato. In un modulo nuovo: un `id` per ogni voce, e una sezione che è una scheda va aggiunta a `SCHEDE`.
- I valori di partenza che una pagina scrive da sola al primo uso (una sezione intera che nasce) non hanno un'ora, e non coprono quelli cambiati poi sull'altro. Una scelta fatta proprio in quel primo salvataggio (le regole di Carte alla prima partita) non si distingue da un valore di partenza: resta senza ora finché non la si cambia.
- Dati scritti prima, senza ore: una voce che c'è da una parte sola resta; di una che c'è da tutte e due vale l'ultimo salvataggio. Quindi una voce tolta con la versione di prima, se sull'altro c'è ancora, torna: meglio così che perderne una segnata.
- Un apparecchio che non ha ancora mai sincronizzato (`at: 0`) può solo aggiungere: una pagina aperta prima che arrivassero i dati è vuota, e non deve cancellare quelli veri; un turno provato e tolto lì non toglie quello vero. Vale per tutte le lettere. Su Regia si aggiungono anche i turni e gli appuntamenti scritti prima di collegarla.
- In Regia l'ora di una modifica viene sempre dopo quella della modifica di Regia che sostituisce (`oraDopo`), anche con un orologio avanti o indietro (tra Regia e un familiare contano invece i due orologi, come sempre). Vale per i moduli e per nomi, foto, profilo, risposte, appuntamenti, moduli accesi, chiavi, messaggi corretti, reazioni, voti e messaggio in alto. L'aggiunta è di un millisecondo e una frazione a caso: due ore uguali per due modifiche diverse terrebbero i due apparecchi in disaccordo per sempre.
- Un appuntamento spostato (`m`) vale come un messaggio modificato (`ed`): vince la modifica più recente. A parità (lo stesso appuntamento nato su tutti e due, come la cena di Natale che l'app metteva da sola fino al 2/1/2027) vale quello già nello spazio: se ognuno tenesse il suo, i due se lo rimanderebbero per sempre.
- Chiavi dei familiari: vale l'ultima decisione, presa su uno qualunque dei due. Un apparecchio appena collegato non accetta da sé un telefono nuovo; accettato su uno, sull'altro l'avviso se ne va e il telefono di prima non si ripropone. Lo stesso per «Riparti da zero». Le chiavi note valgono per uno spazio solo: dopo «Rinnova lo spazio» si riparte senza, anche sull'altro apparecchio quando si ricollega.
- Le cancellazioni di messaggi e appuntamenti (`via`) si tengono tutte: tenendone solo le ultime 500, ognuno ne terrebbe di diverse e i due se le riscriverebbero per sempre.
- Limiti. La protezione c'è quando tutti e due hanno questa versione: finché uno ha quella di prima, una voce tolta lì torna, di quello che si cambia insieme può restare una parte sola, e un appuntamento spostato su quello nuovo non arriva all'altro. Per questo dopo un aggiornamento si apre l'app su tutti e due. La stessa voce cambiata su tutti e due: resta l'ultima, per intero. Un'app sospesa da iOS a metà di un invio può rimettere nello spazio la sua versione di qualche minuto prima: non si perde niente, ma quello che l'altro aveva aggiunto intanto torna alla sua prossima apertura.

Prove: `due_apparecchi_t` (alla fine partite a caso con tre apparecchi e orologi sfasati: `due_apparecchi_t.py a_caso <quante> <dal seme> <mosse>`) e `due_apparecchi_regia_t`.

## Ampliamenti
Cartelle in [`moduli/`](moduli/README.md): ogni ampliamento ha `modulo.js` e `LEGGIMI.md`, il catalogo è `moduli/catalogo.json`, il modello `_modello/`. Pubblicati in `family/moduli/`. Regia → Ampliamenti li accende per ciascuno; sul telefono compaiono nella sezione 🧩 Altro. Primo ampliamento: 🛒 Lista condivisa.

## Ingressi
A ogni apertura (avvio o ritorno dopo almeno 5 minuti) compare per 4 secondi il benvenuto «Benvenuto in Family 🎁» con il testo del regalo (tocco per entrare subito).

Fase iniziale: per 30 giorni dal primo avvio, una volta al giorno all'apertura compare «Cosa ti piacerebbe avere su questa app?» (Invia / Non ora / Non chiedermelo più); le idee arrivano in Regia → Richieste.

Primo avvio: benvenuto e consenso → collegamento (QR o codice) → foto profilo → questionario su aspetto e uso (colore, sfondo, testo, pagina iniziale, cosa in primo piano, frequenza d'uso, stile, avvisi: si applica subito e arriva a Regia) → interessi → linee GTT (già pronte per ingresso, si aggiungono le paline) → «Cosa vorresti?» (diventa una richiesta).

Sezioni (si passa dall'una all'altra anche scorrendo di lato): Family (home con le card scelte nel questionario), Messaggi, Trasporti (una pagina per linea da scorrere come in Muoviti, andata e ritorno, tasto «Chiedi a GTT» per riallineare gli orari, pagina «Posti» per indirizzi → Mappe), Foto (foto profilo e album di famiglia), Cena (proposta, risposte Ci sono/Forse/Non posso, chi porta cosa). Dalla home: Check-in e Idee. Impostazioni: questionario, Face ID, ricollegamento.

Linee e fermate già pronte: nessuna (20/12/2026). Ogni app personale parte vuota: linee, fermate e preferenze si scelgono sul telefono
dopo la consegna e restano lì (nel profilo cifrato). Le uniche fermate già pronte sono quelle dell'app di Marco (Muoviti).
Gli ingressi, i colori e le voci del profilo (`percorso`, `senza`) si leggono da `configurazione/app.json`.

## Regia
Richieste: stato (approvata, in costruzione, pubblicata, rifiutata) e risposta che il membro vede; «Copia per Claude» prepara il testo per una sessione di sviluppo. Collegamenti: nomi, codici/QR, «Rinnova lo spazio» (telefono perso: prima rigenerare la chiave su GitHub).

## File
- `motore.js` — motore comune (cifratura, gist, sincronizzazione, messaggi, check-in, richieste, collegamento, interfacce comuni). Pubblicato in ogni ingresso e in `muoviti/family-motore.js`.
- `app.html` — ingresso dei membri (primo avvio, trasporti, Face ID, pagine).
- `pubblica.py` — scrive `family/a/` … `family/f/` e `family/moduli/`.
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
| 2 — Su misura | 6 dic 2026 | questionario aspetto, foto profilo e album, cena di famiglia, trasporti a pagine con linee pronte e «Chiedi a GTT», scorrimento laterale | fatto |
| 2b — Rifinitura | 7–11 dic | prove su iPhone reali, ritocchi dalle prove | fatto |
| 3 — Collaudo (beta test finale) | dal 12 dic | prove su ogni iPhone, rinnovo spazio, biglietti con QR | in corso |
| 4 — Natale e oltre | dal 25 dic | installazione insieme, moduli scelti dalle richieste | da fare |


## Variante B per tutti (dicembre)
- Barra in basso: 🏠 Oggi · 🚋 Muoviti · 💬 Messaggi · 🗓️ Calendario; ☰ (o scorrendo verso sinistra) apre il menu da destra con tutte le sezioni, il check-in, le idee e le impostazioni. Colori e sfondo restano personali.
- **Oggi**: prossimo mezzo con i minuti, riquadri per messaggi, calendario, cena, check-in, lista della spesa (se accesa), sezioni e idee; sotto, Parto / Arrivato.
- **Muoviti** (trasporti): anello dei minuti al prossimo passaggio, come in Muoviti.
- **Calendario di famiglia** (`FM.ui.calendario`): appuntamenti con tipo (cena, festa, impegno, visita, sport, viaggio), condivisi con tutti o solo con alcuni; cena e festa hanno «ci sono / forse / non posso». Gli appuntamenti stanno in `cene` (stesso formato di prima, più `k`, `n`, `per`). Chi crea vede sempre, Regia vede tutto.
- **Messaggi a tutti o solo ad alcuni**: chat di gruppo con chiave `g:` + lettere dei partecipanti; Regia legge tutto.
- La sezione Foto (album) non è più nelle app; restano foto profilo e sfondo.

- **Muoviti nelle app di famiglia**: gli orari si chiedono a GTT solo con «🔄 Aggiorna orario» (per linea) o quando si inserisce una fermata; nessuna richiesta automatica all'apertura né a intervalli. Il riquadro di Oggi mostra l'ultimo orario chiesto (entro 2 ore).
- **Metro 1** (`FM.ui.metro`): pagina «Ⓜ️ Metro» per tutti (anche in Muoviti di Marco). Stazione di salita e di discesa (codici GTT 8210–8233), direzione automatica, passaggi programmati GTT a richiesta, percorso con orari indicativi (circa 1,2 minuti tra le stazioni).
- **Aggiorna orario**: dopo il tocco (o una fermata nuova) l'orario si richiede da solo ogni minuto per 10 minuti, poi si ferma fino al tocco successivo. Vale per le linee e per la metro.
- **Simulazione del viaggio** (`FM.viaggioHtml`, animata da `FM.animaViaggi`): partenza e arrivo indicativi, fermate e mezzo (🚇/🚋/🚌) che scorre lungo il percorso. Metro: tutte le stazioni tra salita e discesa. Tram e bus: per ogni direzione si scrive dove si scende e i minuti di viaggio (solo sul telefono); toccando un passaggio si simula quello.

## 📍 Fermate vicine, Linee, Agenzie, Gestione (in Muoviti di ogni app)
Pagine dopo Metro, uguali a quelle di Muoviti di Regia, da `vicino.js` (copiato in ogni `family/<lettera>/`): fermate vicine e preferite,
mappa con le vie di bus e tram, ricerca, orari a richiesta, avvisi GTT, linee con il percorso, agenzie, gestione. Dati da
`../../muoviti/fermate.json` e `../../muoviti/strade.json` (GTFS GTT, aggiornati ogni lunedì); avvisi GTT da `avvisi.js` (una volta al giorno e trascinando in basso).
La posizione resta in memoria sul telefono. Trascina in basso dalla cima per aggiornare la pagina dei Trasporti che stai guardando.
**«Cerca» dal 27/12/2026:** la mappa riempie la pagina, la casella sta nella testata, le fermate in un foglio che sale da sotto (`README.md` in cima, «La mappa riempie «Cerca»»).
Preferiti in `fm-<lettera>-preferite`. **Com'è oggi (12/12/2026):** le schede stanno su una riga — le proprie linee, 🔍 Cerca (fermate vicine,
vie e linee in un'unica casella), 🧭 Percorso (chi ce l'ha), Ⓜ️ Metro, ⋯ Altro (aggiungi una linea, gestione, agenzie). I tasti
«Aggiorna orario» e 🔄 non ci sono più nelle app personali: gli orari arrivano e si aggiornano da soli (riga di stato in cima; un tocco
riprova) e trascinando in basso. In Oggi c'è «🚋 I miei mezzi». La striscia dei quattro tasti resta solo negli ampliamenti con `tasti()` propri.
La pagina «＋ Posti» è diventata «＋ Linea» (solo «Aggiungi una linea»): «I miei posti» con i percorsi in Mappe è stato tolto.

## Riservatezza tra i membri (scelta di progetto)
Tutti i file usano la stessa chiave di famiglia: chi è fuori dalla famiglia non legge niente, ma ogni telefono di famiglia scarica e potrebbe
decifrare i file di tutti; chi vede cosa lo decide l'interfaccia. Le frasi dell'app lo dicono così («In Family lo vede solo…»,
«è una regola di famiglia, non un lucchetto»), senza promettere di più.

## Oggi: in alto le fermate vicine
Come in Oggi di Regia: al posto del riquadro della linea c'è «📍 Fermate vicine» (`VICINO.pagina("oggi", …)`), con le due fermate
di bus e tram più vicine e la metro più vicina (entro 2 km); gli orari si chiedono da soli, il tasto in testa («● 09:05 ↻») rifà posizione
e orari. Se la posizione è già permessa si rileva da sola aprendo Oggi. Un tocco apre Muoviti su Fermate vicine (fermata evidenziata) o su Metro (con quella stazione).
Compare se tra le cose in evidenza c'è «mezzi» o se non ne è scelta nessuna.
Agenzie (in tutte le app): per ogni collegamento «Serve» (a che cosa) e «Trovi» (che cosa c'è sulla pagina GTT), più il collegamento
a biglietti e tariffe preso da agency.txt del GTFS; Servizio Ferroviario spiegato con il tratto Germagnano–Ceres di GTT e i treni Trenitalia (SFMA).

## 🛒 Liste (modulo «lista», 7/12/2026)
Più liste, ognuna con nome ed emoji (proposta dal nome, es. «Natale» → 🎄, o scelta fra 20). Quando una lista è tutta spuntata:
«📦 Tienila per la prossima spesa» (messa da parte), «🧹 Svuotala e ricomincia» o «🗑️ Non serve più». Le messe da parte si riprendono
con «↺ Riprendi»: tornano fra le liste con tutte le voci da prendere. Dati per persona: `voci` (con `l` = lista; senza, è «🛒 Spesa»),
`spunte`, `liste` {id: {n, e, nata, vuota, arch, via, t}}; per ogni lista vale la modifica più recente di chiunque.
La sezione «noi» si chiama con i due nomi veri presi da Regia (es. «A e R» → i nomi), altrimenti «Noi due».


## Avvisi GTT nelle linee (7/12/2026)
Sotto «🔄 Aggiorna orario» di ogni linea: gli avvisi GTT di quella linea e gli scioperi (tutte le linee), oppure «✓ Nessun avviso GTT
sulla linea … · controllato …». Il tasto chiede insieme orari e avvisi; gli avvisi si controllano comunque una volta al giorno
all'apertura. Corretto anche un errore di avvio: `festaDiOggi` era una costante usata da Oggi prima di essere definita, e l'app
aperta su Oggi si fermava al primo disegno (ora è una funzione).

## Messaggi: eliminare e doppia spunta (7/12/2026)
- Toccando un proprio messaggio compare «🗑 Elimina per tutti»: il messaggio sparisce dal proprio file (e quindi dai telefoni degli
  altri alla sincronizzazione); il suo id va in `via`, così un altro telefono della stessa persona non lo fa ricomparire.
  Solo i propri messaggi; Regia non può eliminare quelli degli altri.
- Spunte sui propri messaggi: 🕓 in attesa (non ancora scritto nello spazio: manca la rete o l'invio è in corso; dal 12/12/2026),
  ✓ inviato, ✓✓ letto (in «Famiglia» «✓✓ 2/4» finché non l'hanno letto tutti).
  Ognuno scrive nel proprio file cifrato `lett` = { conversazione: fin dove ha letto }, solo quando apre una conversazione con
  messaggi nuovi di altri; tra due telefoni della stessa persona vince il più avanti. Regia che guarda le conversazioni degli altri
  non le segna come lette per loro.

## Messaggi compatti (7/12/2026)
Toccando un messaggio compare una barretta: reazioni (❤️ 👍 😂 😮 🙏 ✅, ritoccare toglie), ↩︎ rispondi (il messaggio citato sta in
piccolo sopra la risposta; toccarlo porta all'originale), 📌 fissa in alto (una riga in cima alla conversazione, ✕ la toglie),
✏️ modifica (solo i propri, nei primi 5 minuti: compare «modificato») e 🗑 elimina per tutti (solo i propri).
- Separatori «Oggi», «Ieri», «martedì 1 dicembre»; ora e spunte accanto al testo; bolle e spazi più stretti.
- Messaggi rapidi sopra la casella (👍 Ok, 📍 Sono arrivato, 🏠 Sono a casa, ⏰ Faccio tardi, 📞 Chiamami): toccarli aggiunge il testo,
  poi si invia. Davanti, se ci sono, quelli dei mezzi (`window.FM_RAPIDI`, solo nelle app di famiglia): «Prendo il 4 delle 18:12, arrivo verso le
  18:30» dagli orari chiesti con «Aggiorna orario» negli ultimi 15 minuti.
- Bozza: quello che si scrive resta (su questo telefono) anche uscendo; nella lista «✏️ Bozza: …».
- Lista: 🔍 cerca in tutti i messaggi (parola evidenziata; toccando si apre la conversazione sul messaggio), «✏️ Nuovo» apre la
  scelta delle persone, ⋯ su ogni conversazione: 🔕 Silenzia (non conta nel pallino, numero grigio) e 📦 Archivia (va in
  «Archiviate», torna su da sola con un messaggio nuovo). Silenziate, archiviate e bozze restano su questo telefono.
- Con una conversazione aperta i messaggi nuovi si controllano ogni 20 secondi (solo con l'app in primo piano); se non è cambiato
  nulla la pagina non si ridisegna (lo scorrimento resta).
- Dati comuni (file cifrato di ciascuno): `reaz` = { id messaggio: { e, t } }, `fiss` = { conversazione: { id, t } } (vince il più
  recente), il messaggio modificato porta `ed` (vince la versione più recente), la risposta porta `r` = id del citato.
- Disegno della pagina: mini conversazione (reazione, risposta citata, 📌, ✓✓ che diventano letti) e la barretta delle azioni che si
  accendono una alla volta con il nome.

## Turni: «✏️ Prova tu» in Regia (7/12/2026)
In Regia → 💼 Turni, oltre alle persone che usano «Calendario e turni» (sola lettura) c'è «✏️ Prova tu»: un calendario di prova in cui
Regia inserisce turni, riposi, ferie e impegni come farebbe chi ha il modulo. Resta nel file di Regia (nessuno lo vede); serve per
provare il modulo e decidere che cosa cambiare. Se nessuno usa ancora il modulo, Regia parte direttamente dalla prova.
Mese e giorno scelti restano anche quando la pagina si ridisegna dopo un salvataggio.

## Calendario e turni si parlano (7/12/2026)
I turni del modulo «Calendario e turni» (dal proprio file; per Regia/Marco «✏️ I miei turni») entrano nel Calendario di famiglia:
- griglia del mese: sotto il numero l'ora d'inizio del turno (08:00) o 😴 riposo, 🏖️ ferie, 📝 permesso, 🤒 malattia, con una tinta leggera;
- settimana nel disegno in alto: stesso segno sotto ogni giorno, accanto all'emoji dell'appuntamento;
- elenco: l'intestazione del giorno dice il turno («Domani, martedì 8 dic · 😴 riposo»); un appuntamento che cade durante un turno
  di lavoro (anche una notte cominciata il giorno prima) ha «⚠️ A quell'ora sei di turno (14:00–22:00)»; lo stesso avviso compare
  mentre si sceglie l'ora di un appuntamento nuovo.
Nel modulo dei turni, al contrario, compaiono gli appuntamenti di famiglia: emoji nelle celle del mese e, nel giorno scelto,
«In famiglia» con ora e titolo e «⚠️ sei di turno» se si sovrappongono. Il disegno in cima ai Turni mostra la settimana vera
(M/P/N con l'ora, riposo, ferie, emoji degli appuntamenti, oggi cerchiato); senza turni resta l'esempio animato.
Funzioni in `motore.js`: `turnoDel(giorno)`, `turnoTesto`, `turnoCorto`, `inTurno("AAAA-MM-GGTHH:MM")`; in `disegni.js`: `datiTurni(FM)`.
Solo i propri turni: nessuno vede quelli degli altri nel proprio calendario.

## Turni: ore del mese, straordinario e paga (7/12/2026)
In cima al calendario dei turni sei caselline: ⏱ ore del mese (fatte fino a oggi), ➕ straordinario, 📅 giorni di lavoro (riposi,
ferie), 💶 paga del mese, 💶 paga del giorno scelto (le due di paga evidenziate), 🗓 ore della settimana.
- «Orario previsto al giorno» (inizio, fine, pausa): diventa l'orario di ogni nuovo turno di lavoro. Le ore oltre il previsto sono
  straordinario. Nel giorno scelto «Ore previste» si può cambiare per quel giorno solo (vuoto = quello generale).
- «Paga oraria €»: paga del giorno = ore lavorate × paga; paga del mese = ore del mese × paga (straordinario alla stessa tariffa,
  indicato a parte). Contano solo i giorni di lavoro.
- Finché mancano orario previsto o paga il riquadro per inserirli resta aperto; poi una riga «Previsto 08:00–14:00 (6 h) · 12,50 €/ora»
  con «✏️ Cambia». Nelle celle del mese «+2h» in arancione nei giorni con straordinario.
- Dati nel file del modulo: `imp` = { da, a, p, paga }, per giorno `pr` = minuti previsti (se cambiati). Regia che guarda il calendario
  di un altro vede le ore ma non la paga.

Aggiornamento automatico (7/12/2026): rimandato solo da un campo attivo, non più dai campi già compilati (che lo bloccavano sempre nelle pagine con moduli come i Turni).

## Turni compatti, tastiera e correttore (7/12/2026)
- Impaginazione più piccola: caselline 3×2 strette, calendario con celle più basse, giorno scelto con orario, pausa e ore previste
  su una riga, «📌 Impegni del giorno» che si apre e chiude.
- «⚙️ Orario previsto e paga» si apre e chiude: aperto finché manca qualcosa, poi chiuso con il riepilogo
  («Previsto 08:00–14:00 (5 h 45) · 15,00 €/ora»).
- Niente rotelle: ore, pausa, paga e ore previste si scrivono con la tastiera numerica. Correttore per campo:
  ore «8» → 08:00, «830» → 08:30, «8,30» → 08:30, «1415» → 14:15 (con 4 cifre passa da solo al campo dopo); pausa 0–600 minuti;
  paga «12,5» → 12,50; ore previste «6», «6,5», «6:30». Un valore sbagliato diventa rosso con l'esempio giusto e non si salva.
- Si salva subito ma la pagina si ridisegna quando non si sta più scrivendo, così passando da un campo all'altro la tastiera resta
  aperta. Il disegno in cima si aggiorna dopo ogni salvataggio (`window.FM_DIS_RINFRESCA`, in Muoviti e nelle app di famiglia).

## Turni secondo il contratto, tre pagine da scorrere (7/12/2026)
La pagina dei turni ha tre pagine da scorrere di lato (o con le linguette): 🗓 Turni · 💶 Mese · 📋 Contratto.
- 📋 Contratto: Commercio/supermercati, Ristorazione/bar o Personalizzato; tempo pieno o part-time (ore a settimana); paga oraria;
  straordinario oltre le ore della settimana o oltre il previsto del giorno; orario previsto; «％ Percentuali e notte» (straordinario e
  soglia della 48ª ora, straordinario di notte e festivo, notte, festivo, domenica, supplementari, fascia di notte, patrono) con
  «↺ Valori del contratto»; «🔁 Cambia contratto da una data» (i mesi prima restano con il contratto di allora) e storico.
  «Normativa in breve» con i valori in uso e la legenda.
- Valori di partenza (modificabili, da controllare sulla busta paga): Commercio 40 h, straordinario +15% fino alla 48ª ora e +20% oltre,
  domenica/festivo +30%, notte (22–6) +50%; notte normale +15%, festivo +30%, domenica +30%; supplementari part-time +35%.
  Ristorazione 40 h, straordinario +30%, di notte (24–6) +60%; notte normale +25%, festività +20%; supplementari +30% (da verificare).
  Personalizzato: straordinario oltre il previsto del giorno, maggiorazioni a scelta (0 = nessuna). Senza contratto scelto si conta
  come prima.
- Conti minuto per minuto, settimana per settimana (lunedì–domenica): ore normali fino alle ore del contratto, poi supplementari
  (part-time, fino a 40), poi straordinario (prima e seconda fascia); notte secondo la fascia; domeniche; festivi (nazionali, Pasqua,
  Pasquetta, patrono). Le maggiorazioni non si sommano: per ogni minuto vale la più alta. Paga lorda = ore × paga + maggiorazioni.
- 💶 Mese: caselline (ore, normali, straordinario, supplementari, notte, festivi, giorni, paga del mese, media al giorno), paga lorda
  voce per voce, mance e buoni pasto, settimane con le ore, avvisi del mese.
- Avvisi (solo segnalazioni): meno di 11 ore di riposo tra due turni, 7° giorno di fila, settimana oltre 48 ore, più di 6 ore
  senza pausa. ⚠️ nelle celle; festivi con il numero in rosso.
- 🗓 Turni: turno spezzato («＋ fascia», modello «Spezzato» 11–15 e 18:30–23), nel giorno ore, notte, festivo, straordinario, paga
  del giorno, avvisi, mance e 🍽 buono pasto.
- Dati del modulo: `contratti` = [{ dal, tipo, pt, ore, base, str1, soglia, str2, strNotte, strFest, notte, notteDa, notteA, fest, dom,
  supp, patrono, paga }], per giorno anche `da2`, `a2`, `mance`, `bp`. `inTurno` del motore guarda anche la seconda fascia.

## 🎄 Biglietti e lettere di Natale (8/12/2026)
> **Tolto il 25/12/2026** (lettere consegnate su carta): la pagina di Regia, la busta nelle app e la stampa non ci sono più. Resta solo la pagina della festa, per i QR già stampati. Vedi «Lettere di Natale tolte (25/12/2026)», in fondo. Quello che segue racconta com'era.
Regia → 🎄 Biglietti (dal menu ☰ di Muoviti): per ogni ingresso una lettera, cifrata nel file di Regia (`lettere` = { lettera: { x, t } },
unita come gli altri dati: vince la più recente). Nel codice nessun testo personale: le bozze si incollano in «📋 Incolla le bozze di Claude»
con [A] … [E] su righe da sole.
- 🖨 Biglietto: due pagine A4 verticali per persona, da stampare fronte e retro (lato lungo) e piegare a metà. Fuori: retro («Family ·
  Natale 2026 · con affetto, …») e copertina (albero di palline, «Buon Natale 2026», «per …»); dentro: la lettera (scritta a mano,
  carattere che si adatta allo spazio) e il riquadro «🎆 La festa di Natale» (QR della festa, in preparazione). Dall'8/12 sul
  biglietto non c'è più il QR di installazione: chi legge il biglietto potrebbe inquadrarlo. Family si installa solo da 🔗 Collegamenti, di persona. Le metà sono ruotate (fuori di 90°
  in un senso, dentro nell'altro) così il biglietto viene giusto senza scegliere l'orientamento orizzontale. Anteprima a schermo, poi
  «Stampa» (AirPrint o PDF). La festa sarà una pagina staccata da Family, senza chiave né dati.
- ✉️ La busta: nell'app di ognuno, la prima volta che la lettera c'è (anche se arriva con la sincronizzazione dopo l'apertura), una busta
  con il sigillo 🎄 che si apre toccandola; il foglio esce e diventa la lettera, poi «Entra nella tua app». Fino al 6 gennaio in Oggi
  «📩 La lettera di Natale · Rileggila». In Regia «Prova la busta».

## Verifica dell'8/12/2026: correzioni
- Lettere di Natale: nell'app di ognuno compaiono solo dopo «📭 Consegna nell'app» in Regia → 🎄 Biglietti (campo `ok` della lettera);
  prima bastava scriverle perché chi aveva già l'app vedesse subito la busta. «📬 Consegnata · ritira» la toglie.
  Limite noto: le lettere stanno nel file di Regia, cifrato con la chiave di famiglia come tutto il resto; l'app mostra a ognuno solo
  la sua, ma non c'è una cifratura per singola persona.
- Dati ricevuti dagli altri: `reaz`, `fiss`, `lett`, `comp`, `lettere` portati alla forma giusta in `pulisci`; le reazioni valgono solo
  se sono tra quelle previste (il valore finisce nella pagina). Nei Turni i valori del contratto mostrati a Regia sono resi innocui.
- Turni → Contratto: la legenda non esce più di lato sugli schermi da 320 punti.

## 🛟 Copia di ripristino, prove automatiche e altre correzioni (8/12/2026)
- **Copia di ripristino** (Regia → 🔗 Collegamenti → Sicurezza). Una copia è lo spazio di famiglia com'è su GitHub: i file
  `<lettera>.fm` (cifrati), `.sig`, `.pub`. Non contiene né la chiave di famiglia né la chiave GitHub: senza la chiave è illeggibile.
  Regia ne salva una al giorno su questo telefono (IndexedDB `…-copie`, le ultime 10) alla prima sincronizzazione riuscita;
  «Salva una copia adesso» ne fa una a mano; «⬆︎ Esporta» la manda in File/iCloud (condivisione di iOS, altrimenti scaricamento);
  «↩︎ Ripristina» (da una copia del telefono o da un file esportato) rimette quei file nello spazio. Prima salva una copia di com'è
  adesso («prima di un ripristino»). Se lo spazio non esiste più ne crea uno nuovo con quei file: i membri si ricollegano con i nuovi
  link e riuniscono i loro dati. Una copia fatta con un'altra chiave di famiglia viene rifiutata.
  Limite: dopo «Rinnova lo spazio» (chiave nuova) le copie vecchie non servono più; i dati tornano dai telefoni di ognuno.
- **Avvisi GTT**: se oggi il controllo non è riuscito (né GTT né il lettore di riserva hanno risposto) le app personali non scrivono più
  «✓ Nessun avviso» con dati vecchi ma «⚠️ Avvisi GTT non verificati oggi · ultimo controllo …» con il collegamento al sito GTT.
  `FM_AVVISI.stato()` = { oggi, fallito, agg, via }.
- **Turni**: la pausa non segnata (turno di più di 6 ore) non mette più ⚠️ sul calendario: è un promemoria nel giorno e una riga nel
  mese. I modelli senza pausa propria prendono quella dell'«Orario previsto». Ristorazione: nota sulla domenica (non maggiorata nei
  valori di partenza) e limite di 260 ore di straordinario l'anno.
- **Prove automatiche** in `sorgenti/prove/` (Playwright; GitHub, GTT e meteo finti, nomi e lettere inventati): `sh sorgenti/prove/tutte.sh`.
  `sh sorgenti/controlla.sh` fa sintassi, costruzione, ricerca di chiavi e nomi nel codice, e tutte le prove: se qualcosa non va si
  ferma. Dopo il push, `sh sorgenti/controlla.sh attendi` aspetta GitHub Pages e, se resta in coda più di 5 minuti, rimanda la
  pubblicazione. I nomi veri per il controllo stanno solo in `sorgenti/prove/.nomi-privati`, ignorato da git.


## Revisione indipendente dell'8/12/2026: correzioni prima di pubblicare
Una seconda analisi, fatta da un revisore separato sul codice così com'era, ha trovato i punti qui sotto. Nessuno critico; tutti
corretti e coperti dalla prova `blindatura_t` (più righe nuove in `turni_tastiera_t` e `turni_contratto_t`).
- **Due dispositivi della stessa persona** (Regia su iPhone e iPad): nomi, compleanni, foto delle iniziali e chiavi fissate portano
  l'ora della modifica (`tk`), i moduli accesi quella di `moduliT`; unendo vince il più recente campo per campo, l'uso prende il
  massimo. Se il file su GitHub è stato scritto dall'altro dispositivo si unisce sempre prima di inviare. Ricollegare lo stesso
  ingresso allo stesso spazio non cambia più la chiave di firma.
- **Messaggi letti**: non si usa più l'orologio del telefono (un orologio sbagliato faceva sparire o tornare i «da leggere»). Si
  ricorda l'ultimo messaggio mostrato (`lett` sincronizzato + gli id visti su questo telefono); niente «letto» con l'app nascosta o bloccata; appena sbloccata la pagina si rifà, e quello che si ha davanti è letto.
- **Conversazione aperta**: mentre si scrive nella casella arrivano lo stesso i messaggi nuovi (si ridisegna solo l'elenco: tastiera
  e cursore restano). Una bozza lasciata nella casella, la ricerca o «Porto io…» non fermano più gli aggiornamenti della pagina.
- **Calendario → ＋ Nuovo**: il modulo non si azzera più quando arriva una sincronizzazione (`FM.occupato()`), né (dal 2/1/2027) cambiando pagina o chiudendo l'app; lo stesso per le bozze
  incollate in 🎄 Biglietti. Con un modulo aperto, la busta, la festa o un'anteprima di stampa l'app non si ricarica per aggiornarsi.
- **Ampliamento aperto** (es. Lista condivisa): si ridisegna dopo una sincronizzazione solo se sono cambiati i dati degli altri
  (`FM.moduloDaRidisegnare()`); prima restava fermo finché non si usciva e rientrava.
- **Lettere di Natale**: le bozze restano solo sul telefono di Regia (`lettB`); nel file condiviso entra la lettera solo con
  «📭 Consegna nell'app» e, ritirandola, il testo viene tolto. Una lettera consegnata non si modifica (prima si ritira). La busta e la
  festa risultano «viste» quando si chiudono, non quando compaiono: se l'app si ricarica prima, tornano. Con la busta aperta non
  compare altro sopra.
- **Dati in arrivo dagli altri**: date delle cene nella forma giusta, orari futuri dei messaggi riportati a adesso, versione come
  testo, uso solo numerico, interessi come elenco. Il proprio file riletto da GitHub vale solo se la firma è la propria (o quella
  fissata da Regia).
- **Turni**: il valore si salva anche se Safari non manda «change» dopo una correzione automatica (salvataggio all'uscita dal campo);
  fasce che si sovrappongono unite; 4 ottobre festivo dal 2026; conti in centesimi interi; «N° giorno di fila» dal settimo; il turno
  di notte del giorno prima conta per «sei di turno»; data senza anno = la prossima; dallo «Storico» si sceglie quale contratto
  sistemare; «Copia questa settimana» copia solo gli orari e chiede prima di sovrascrivere.
- **Altro**: Regia → Moduli scarica il catalogo una volta sola; Compleanni non richiude la rotella della data; chi è nato il 29
  febbraio festeggia il 1° marzo negli anni normali; «Dimentica la posizione» ferma anche l'aggiornamento automatico delle fermate
  vicine; l'animazione dei viaggi non riscrive la pagina 60 volte al secondo; avviso in alto se l'iPhone è più vecchio di iOS 16.4.

Restano da decidere (non sono errori del codice): il nome di Regia e le etichette «Casa»/«Ufficio» scritti nel codice pubblico; le
attività di esempio nei moduli Zaino e Settimana; la prova di stampa del biglietto dall'app sulla schermata Home; i limiti d'uso di
GitHub con una sola chiave per tutti; al massimo 300 messaggi propri conservati; il codice di collegamento resta nella memoria di
Safari dopo l'installazione; il PIN di blocco non ha un numero massimo di tentativi.

## Messaggi: una sola chat di famiglia (8/12/2026)
> Dal 23/12/2026 è un modulo spento per tutti, che assegna Regia: vedi il README in cima al repository.
Sostituisce «Messaggi compatti» e tutto quello che riguardava più conversazioni (a due, di gruppo, elenco, ricerca, ✏️ Nuovo,
silenzia, archivia, «Messaggi di tutti» in Regia): il codice è stato tolto, non nascosto.
- **Una chat, tutti dentro.** 💬 Messaggi apre subito «👪 Famiglia» con la casella per scrivere. Serve a mettersi d'accordo (la cena,
  una festa). Ogni messaggio sta nel file di chi lo scrive con `a: "tutti"` (`CHAT`); `FM.invia(testo, risposta)`.
- **Tutti scrivono; ognuno modifica (✏️) ed elimina (🗑) i propri messaggi quando vuole**: il limite dei 5 minuti non c'è più.
  Modifica ed eliminazione valgono per tutti (il messaggio cambia o sparisce anche dagli altri telefoni). Sui messaggi degli altri:
  reazione, ↩︎ rispondi, 📌 fissa in alto (uno solo, vale l'ultima scelta: è il posto della decisione presa).
- Restano: separatori dei giorni, ✓ inviato / ✓✓ letto da tutti (✓✓ 2/4 finché manca qualcuno), bozza sul telefono, messaggi rapidi
  (ora con «✅ Ci sono» e «❌ Non riesco»), controllo ogni 20 secondi a chat aperta, aggiornamento mentre si scrive.
- **I messaggi di prima a una sola persona o ad alcuni non si mostrano più a nessuno**, nemmeno a Regia: restano, cifrati, nel file
  di chi li aveva scritti (escono via via che se ne scrivono di nuovi, oltre i 300).
- Lo stato della sincronizzazione compare nella chat solo se qualcosa non va (non collegato, errore, iPhone da aggiornare).
- Ampliamenti: «Zaino pronto» ha `"solo": ["a","b"]` nel catalogo: lo vedono Regia e quei due ingressi, agli altri non si può accendere.

## Zaino nascosto, Libro delle barzellette, Calcio (8/12/2026)
- **Zaino pronto** per ora non si usa: nel catalogo ha `"nascosto": true` e `setCatalogo` lo toglie a tutti (anche a Regia). I dati
  già scritti restano dove sono. Il disegno in alto delle sezioni si mostra solo se l'ampliamento di cui parla c'è ed è quello aperto.
- **😂 Libro delle barzellette** (angolo di B, visto da A e da Regia) al suo posto: vedi `moduli/barzellette/LEGGIMI.md`.
- **⚽ Calcio** (Per me, D, E ed F): Serie A letta dal telefono a richiesta, vedi `moduli/calcio/LEGGIMI.md`. `app.html`:
  «trascina verso il basso» ora vale anche per l'ampliamento aperto che espone `aggiorna()`; `aperturaModuli()` chiama `apertura()`
  degli ampliamenti accesi all'avvio e al ritorno nell'app; la Content-Security-Policy ammette `site.api.espn.com` (dati) e
  `a.espncdn.com` (stemmi). Il servizio non è ufficiale: se smette, la pagina mostra l'ultima copia e «non riuscito».

- **In evidenza** (`"evidenza": true` nel catalogo: Calcio, Libro delle barzellette): il primo ampliamento in evidenza di chi apre
  l'app ha un **tasto nella barra in basso** (quinto tasto, nome da `breve` o `nome`), una voce nel menu ☰ e un riquadro in Oggi;
  un tocco e si apre (`apriAmpliamento(sezione, id)`).
  Solo chi ha anche `"barra": true` (Calcio, Barzellette) va nella barra in basso; «Calendario e turni» è in evidenza senza barra:
  voce «Turni» nel menu e riquadro in Oggi. Una sezione i cui ampliamenti sono tutti in evidenza («Per me») non ha più la sua
  voce nel menu né il suo riquadro: resta raggiungibile dal tasto «‹ Per me» dentro l'ampliamento.
- Libro delle barzellette, terzo giro: 471 testi; dentro ogni capitolo sono mescolati con un ordine fisso (vedi il LEGGIMI del modulo).
- Libro delle barzellette: 357 testi in 17 capitoli (aggiunti 😜 Pierino e 🩺 Dal dottore dopo aver guardato le raccolte in rete
  per bambini: i generi sono quelli, i testi sono riscritti, nessuno copiato).
- **App più semplici, per ora**: tolta dalle app personali la pagina 🧩 «Moduli» (gli ampliamenti li assegna solo Regia) e non si
  mostra la sezione «Condivisi» (gli ampliamenti di «Noi due» accesi da altri ingressi): `CONDIVISI = false` in `app.html`.
  Le scelte già fatte restano nei dati; `FM.ui.mieiModuli` resta nel motore per quando servirà.
- In Regia → Moduli gli ampliamenti personali (sezione «Per me») dicono «Personale…» invece di «Condiviso tra…».

## Carte: il segnapunti per le partite in casa (9/12/2026, bozza)
Nuovo ampliamento `carte` (Per me, solo C, in evidenza e nella barra in basso): vedi `moduli/carte/LEGGIMI.md`. Il tavolo è un
riquadro a tutto schermo aggiunto a `document.body` (`.cg`), fuori dalla pagina dell'ampliamento. Nessun servizio esterno.

Aggiunte del pomeriggio del 9/12/2026: dadi di vetro a tutto schermo (solidi disegnati su `canvas`, niente immagini), statistica di fine partita (grafico, tabella, premi; numeri salvati nello storico) e seconda verifica delle regole. Dettagli in `moduli/carte/LEGGIMI.md`.


## Tasti funzione animati in cima a ogni pagina (9/12/2026)
> **Com'è oggi (12/12/2026):** nelle app personali la striscia c'è solo negli ampliamenti con tasti propri (Calcio, Carte, Barzellette);
> Oggi, Messaggi, Calendario, Turni, La mia settimana, le pagine dei mezzi e l'elenco di una sezione non ce l'hanno più (`tastiTr()` e
> `TASTI_MOD` non esistono più). Il resto di questa sezione descrive com'era.

Nelle app personali la striscia sotto il titolo non è più un disegno che spiega, ma **fino a quattro tasti animati** che fanno
una cosa precisa della pagina e portano un **dato vero** (`FM_DISEGNI.tasti(etichetta, titolo, tasti)` in `disegni.js`; ogni tasto è
`[emoji, nome, dato, che cosa fa, gesto, segno]`; gesti: salta, gira, batte, dondola; segno: `●` = sta succedendo adesso, o un numero).
- `app.html`: `tastiPagina()` decide i tasti di Oggi, Messaggi, Calendario e delle sezioni; `tastiTr()` quelli delle pagine dei mezzi
  (linea, metro, fermate vicine, linee). «Che cosa fa»: una pagina, `mod:sezione:ampliamento`, `az:ampliamento:azione`
  (la `azione()` dell'ampliamento), `fx:click|focus|vedi:selettore` (usa un comando che la pagina ha già), `pg:n` (pagina dei mezzi).
- Un ampliamento può dare i suoi tasti con `tasti()` + `azione(nome)` (Calcio: partita in corso o prossima, posizione, indisponibili,
  ora dell'aggiornamento; Barzellette: di oggi, capitoli, quante, preferite). Chi non li ha usa `TASTI_MOD` (Turni, La mia settimana)
  o, in mancanza, i tasti della sezione: uno per ampliamento, con il suo `riassunto()`.
- I testi dei dati passano sempre da `X()` (restano testo) e vengono accorciati per stare nel riquadro. Con «Riduci movimento» i
  tasti restano, fermi. In Messaggi la striscia è in cima alla conversazione (si vede scorrendo in su: la chat parte dal fondo).
- Regia (Muoviti) usa ancora i disegni di prima (`FM_DISEGNI.svg`), tranne nelle sezioni con gli ampliamenti (Noi due, l'angolo):
  lì ci sono i tasti (`tastiFam`), perché il vecchio disegno dell'angolo parlava dello zaino, che è nascosto. Prove: `tasti_t.py`, più i tasti in `calcio_t.py` e `barzellette_t.py`.

## Pagina della festa: più Natale, meno Capodanno (8/12/2026)
`sorgenti/festa/index.html`: al tocco il regalo si apre in poche scintille d'oro; poi **l'albero di Natale si costruisce** (base,
quattro palchi di rami con una nota di carillon ciascuno, fili di luci che si accendono una a una con una spirale di polvere d'oro,
palline) e finisce con **la stella che scende dal cielo e si posa in punta** (`alberoSvg`, `alberoCostruisci`, classi
`s0…s4 luci palle punta accesa` su `#albero`; a 10,9 s). Seguono solo sei fuochi nei colori del Natale, la scritta di scintille
«Buon Natale <nome>» e Babbo Natale (a 19,2 s), che lascia il dono **sotto l'albero**; dal dono la busta, poi la lettera e la canzone.
L'albero sta a sinistra della Mole (nel paesaggio non c'è più l'alberello); con «Salta» compare già addobbato dietro la lettera.
`__festa.stato()` dice anche `albero` (le classi) e `tempi`.

## Chat di famiglia: proporre, votare, decidere (8/12/2026)
La chat serve a decidere una cena o una festa. Nella riga dei messaggi rapidi ci sono due tasti; al posto della casella si apre un modulo.
- **🍝 Proponi** (cena o festa, giorno e ora — parte da sabato alle 20 — e dove): `FM.proponi({k,q,d})` crea l'appuntamento nel
  calendario (per tutti, chi propone risulta presente) e un messaggio con `ev: <id appuntamento>`. Nella chat è un riquadro con
  «✓ Ci sono / ? Forse / ✗ No» (le stesse risposte del calendario, `rsvp`), i nomi per risposta e **⏳ Mancano: …** (solo chi è
  collegato). «📌 Deciso: metti in alto» lo fissa: in alto compare «Deciso: 🍝 Cena · quando · dove».
- **📊 Sondaggio** (una domanda, 2–4 risposte): messaggio con `sd: { q, o: [...] }`; il voto di ognuno sta nel suo file
  (`voti` = { idMessaggio: { i, t } }), uno per persona, si può cambiare o togliere. «📌 Deciso…» fa scegliere la risposta che vale:
  `decisi` = { idMessaggio: { i, t } } (vale l'ultima scelta di chiunque; i = −1 riapre), il sondaggio si chiude e va in alto.
- **Promemoria in Oggi** (`FM.daRispondere()`): cene e feste a cui non si è ancora risposto, con i tre tasti; dal 29/12/2026 sono righe
  di «📌 In arrivo» (vedi in fondo) e arrivano a 14 giorni. `FM.promemoriaHtml()` dà solo gli avvisi sul telefono (chiave, memoria piena).
- **La chat resta corta**: passata la cena (3 ore dopo l'inizio) la proposta diventa una riga («🍝 Cena di sabato 12 dic · c'erano in 4»);
  un sondaggio deciso da più di un giorno diventa «📊 domanda → ✓ risposta»; uno mai deciso si chiude dopo 7 giorni.
- Proposte e sondaggi non si modificano: si eliminano (🗑, solo i propri) e si rifanno. Eliminare una proposta toglie anche
  l'appuntamento dal calendario. Se l'appuntamento viene tolto dal calendario, nella chat resta «🗓️ Proposta ritirata».
- Chi ha ancora la versione di prima vede proposta e sondaggio come messaggi normali, con il testo che dice la stessa cosa.
- In arrivo dagli altri: `ev`, `sd`, `voti`, `decisi` passano da `pulisci` (forme e lunghezze attese). Prova: `proposte_t`.

## 🎆 La festa di Natale del biglietto (8/12/2026)
> **Dal 25/12/2026** la pagina resta pubblicata, identica, solo per i QR già stampati: in Regia non c'è più niente che ne scriva di nuovi (`FM.linkFesta` e «🎄 Biglietti» tolti).
Il QR stampato sul biglietto porta a `festa/` (sorgente `sorgenti/festa/index.html`, pubblicata da `sorgenti/festa/pubblica.py`):
**una pagina a sé, staccata da Family**. Non carica il motore, non ha chiavi, non usa la memoria del telefono, non fa richieste in
rete, non ha service worker né manifest; `controlla.sh` si ferma se nella pagina compare una di queste cose.
- **Che cosa c'è nel QR**: l'indirizzo della pagina e, dopo `#`, nome, firma e lettera (`#N1.` + base64url di deflate del JSON
  `{n, f, x}`; `#N0.` se non compresso). La parte dopo `#` non arriva a nessun server. È lo stesso testo già stampato sul biglietto:
  niente che riguardi Family. `FM.linkFesta(lettera)` lo costruisce in Regia; se la lettera cambia, il biglietto va ristampato.
- **Firma**: «papà» oppure il nome di Regia, scelta per ognuno in Regia → 🎄 Biglietti (resta su quel telefono, `lettF`);
  di partenza il nome per due ingressi, «papà» per gli altri.
- **Che cosa vede chi inquadra** (iPhone, Safari): cielo di notte con neve, un regalo da toccare (il tocco serve a iOS per far
  partire i suoni); poi getti di colore da terra, circa 20 secondi di fuochi (peonie, crisantemi, anelli, un cuore, salici, lampi,
  gran finale: razzi che salgono, bombe a sfera, scie, attrito dell'aria e gravità, bagliore sul cielo, botto in ritardo come dal
  vero), «Buon Natale» e il nome scritti con le scintille, e alla fine la lettera su un foglio con «Buon Natale da papà/nome».
  «Salta ›», «🎆 Rivedi i fuochi», 🔊/🔇. Con l'interruttore del silenzioso l'iPhone non fa sentire i suoni (il biglietto dice
  «alza il volume»). Se il telefono fatica (o è in risparmio energetico) le scintille diminuiscono da sole; con «riduci movimento»
  lo spettacolo è più quieto. Serve iOS 16.4 o più recente per leggere la lettera compressa (lo stesso che serve a Family);
  su un iPhone più vecchio restano i fuochi e un augurio generico.
- In Regia → 🎄 Biglietti: «🎆 Prova la festa» per ognuno e una riga che dice quanto è fitto il QR (avvisa se la lettera è troppo lunga).
- Prova: `festa_natale_t` (il QR stampato viene letto e confrontato, la pagina non chiede niente in rete, il testo resta testo).

### Aggiunte alla festa (8/12/2026, pomeriggio)
- **Babbo Natale sul finale**: dopo la scritta di scintille entra la slitta con due renne (disegno fatto qui, in SVG), si ferma
  a salutare («Oh oh oh! Buon Natale!»), lascia cadere un dono che atterra tra le scintille; dal dono esce una busta «per …»,
  la busta si apre e compare la lettera. Sonagli creati sul momento.
- **Con la lettera i fuochi smettono e parte una canzone di Natale**, suonata dalla pagina nota per nota (nessun file audio):
  «Tu scendi dalle stelle», «Astro del ciel», «Jingle Bells» — melodie tradizionali di pubblico dominio; 🎵 passa alla successiva.
  Per non avere distorsione: onde pure a volume basso (picco misurato intorno a metà del massimo), attacchi e rilasci morbidi,
  nessun compressore sulla musica, un'eco leggera. La melodia di «Tu scendi dalle stelle» è stata controllata su una trascrizione
  pubblica (26 battute in 6/8).
- `__festa.avanti(secondi)` manda avanti lo spettacolo (serve alla prova `festa_natale_t`).
- **Grafica rifatta** (8/12/2026): luna con alone, nuvole leggere, stelle colorate con luccichio, neve su due piani; paesaggio
  innevato a strati (montagne, colle con paese e chiesa dalle finestre accese, pini con la neve, albero di Natale con le luci che
  si accendono, pupazzo di neve) che prende il colore dei fuochi; alone morbido attorno alle scie; regalo, slitta, Babbo Natale e
  renne ridisegnati con sfumature e dettagli (barba, guance, cappello, sacco con i doni, zampe che galoppano, braccio che saluta);
  busta con interno rosso da cui esce il foglio; lettera con bordo dorato e agrifoglio. Tutti disegni SVG fatti nella pagina.
- **Torino al posto del paesaggio alpino** (8/12/2026): le Alpi con il Monviso sullo sfondo, la collina con Superga, i tetti con
  le finestre accese, la Mole illuminata con la stella, il tram che passa sul lungo Po, il fiume con i riflessi; davanti, sulla
  neve, l'albero addobbato con i regali e il pupazzo di neve. Il dono di Babbo Natale atterra sulla riva.
- Tolto «Rivedi» (su iPhone dopo il secondo giro l'audio non ripartiva); la canzone di partenza è «Jingle Bells», 🎵 passa alle
  altre. Ogni canzone ha la sua uscita audio (si spegne quella, non il canale) e il contesto audio viene risvegliato a ogni tocco.

## Console delle lettere, lettere stampate, prima apertura e dimostrazione (8/12/2026)
> **Tolto il 25/12/2026** (lettere consegnate su carta): la pagina di Regia, la busta nelle app e la stampa non ci sono più. Resta solo la pagina della festa, per i QR già stampati. Vedi «Lettere di Natale tolte (25/12/2026)», in fondo. Quello che segue racconta com'era.
- **Regia → 🎄 Biglietti è la console delle lettere.** Una riga per persona con lo stato (caratteri, firma, canzone, se è nell'app);
  toccandola si apre il suo pannello: la lettera da correggere, le varianti (firma «papà»/nome, canzone della festa), **il suo QR a
  schermo** (tocca per ingrandirlo e inquadrarlo da un altro telefono), «🎆 Prova la festa», «🖨 Stampa la lettera», «✉️ Prova la
  busta», «📭 Consegna nell'app». «📋 Incolla dagli appunti» mette le cinque bozze al loro posto in un tocco (testo con [A] … [E] su
  righe da sole). Nel codice non c'è nessun testo personale: le bozze stanno solo sul telefono di Regia (`lettB`, `lettF`, `lettM`).
- **La canzone è per persona**: nel QR c'è anche `m` (0 Tu scendi dalle stelle, 1 Astro del ciel, 2 Jingle Bells; di partenza 2).
- **🖨 Lettere vere: mezzo foglio A4 a colori** (`stampaLettere`): due per foglio A4 verticale, da tagliare lungo il tratteggio. A
  sinistra la lettera su carta avorio con l'agrifoglio e «Buon Natale da …»; a destra la notte di Torino (Alpi, tetti, Mole) con il
  QR della festa di quella persona. Il carattere si adatta perché la lettera stia tutta. Il vecchio biglietto A4 piegato è stato tolto.
- **Prima apertura dell'app di ognuno**: dopo la preparazione (e la busta, se la lettera è stata consegnata) la prima pagina è
  **📖 Come funziona**: in alto la lettera personale, poi una voce per ogni parte dell'app (Oggi, Muoviti, Messaggi, Calendario,
  Check-in, le sezioni accese per quella persona con i loro ampliamenti, Le mie idee, Impostazioni), ognuna si apre con un tocco.
  Compare una volta (`guida`), poi resta nel menu ☰.
- **Dimostrazione delle app personali**: `…/family/<lettera>/#demo` apre l'app di quell'ingresso con una famiglia finta (nomi
  inventati, qualche messaggio, una cena proposta, un sondaggio, una lettera di prova), **senza collegamento e senza GitHub**.
  Serve a vedere il percorso completo (benvenuto, domande, busta, «Come funziona», le pagine) e a decidere le varianti. Usa una
  memoria a parte (`fmd-…`), toglie `#demo` dall'indirizzo, mostra «🧪 Demo ↻» per ricominciare, e non parte se in quel browser
  l'app vera è già collegata. Regia non ha dimostrazione. Linee e colori sono quelli veri dell'ingresso (stanno già nel codice).
- Pulizia: tolti il biglietto piegato con il suo stile, l'albero di palline, le funzioni e le regole non più usate nella festa.
- Prove: `dimostrazione_t` (le cinque dimostrazioni, la prima apertura dell'app vera), `biglietti_t` e `festa_natale_t` aggiornate.
- **La stampa è una pagina a sé** (`stampa/`, sorgente `sorgenti/stampa/index.html`, pubblicata da `sorgenti/festa/pubblica.py`
  insieme a `qr.js`): dalle app messe sulla schermata Home l'iPhone non stampa (`window.print()` non fa niente), quindi «🖨 Stampa»
  nella console è un collegamento che si apre in Safari. La pagina riceve dopo `#` i dati dei QR della festa delle persone scelte
  (separati da `~`), disegna le lettere da 16,6 × 11,45 cm (dal 21/12/2026: 3 cm meno larghe e 2 cm meno alte di mezzo A4, per la busta; due per foglio, da ritagliare lungo il tratteggio). Dal 21/12/2026 sei grafiche diverse (A–F), una per persona, scelte da Regia (`GRAFICA_LETT` in `motore.js`, «!» e la lettera in coda a ogni dato nell'indirizzo, fuori dal QR): carta chiara per tutti, niente «Per …», Babbo Natale con renne e alberi, QR da 5,6 cm uguale per tutti, segni natalizi leggeri dietro il testo; niente ombre né sfumature trasparenti (nella stampa dell'iPhone diventavano fondi pieni) e ha il tasto «Stampa» (o Condividi → Stampa). Come la festa, non carica niente
  di Family, non salva e non invia niente; `controlla.sh` lo verifica. La stampa interna di prima (`#fmStampa`) è stata tolta.

## Suoni (9/12/2026)
`FM.suoni` in `motore.js` crea tutti i suoni con Web Audio (oscillatori e rumore filtrato): nessun file audio, niente di copiato.
`FM.suoni.suona(nome, {…})`; i nomi: `trasporti` (campanella del tram, aprendo Muoviti), `barzellette` («ba-dum-tss»), `calcio`
(fischio e pallone), `gol`, `fine`, `carte`, `mescola`, `dado-lancio`, `dado-urto`, `dado-fermo`, `prova`. Un ampliamento ha il suono
di apertura se esiste una ricetta con il suo stesso id (parte da `apriAmpliamento` in `app.html` e dall'elenco della sezione).
L'iPhone lascia suonare solo dopo un tocco: l'audio si sveglia al primo tocco; se non è sveglio il suono si salta. All'avvio non
suona niente. Si spengono da Impostazioni → Suoni (chiave `fm-suoni` sul telefono); il tasto laterale del silenzioso li tace comunque.
Prova: `sorgenti/prove/suoni_t.py`.

## Percorso: da dove a dove, con i cambi (9/12/2026)
Per gli ingressi con `"percorso": true` in `configurazione/app.json` (oggi a, d, f) non c'è una linea fissa:
la pagina dei mezzi si apre su «🧭 Percorso» (`percorso.js`, copiato in ogni cartella come `vicino.js`). Chi ha anche delle linee la trova
dopo le linee e prima della metro (`NP` in `app.html` sposta di uno gli indici delle pagine). (Le «linee tolte» della costruzione non
ci sono più dal 20/12/2026: le app partono vuote, quindi non c'è niente da togliere.)

- **Scelta**: «Partenza» e «Arrivo» si cercano per nome della fermata (i *luoghi* sono le fermate con lo stesso nome a meno di 450 m, con
  le linee che ci passano); per la partenza c'è anche «📍 Dove sono adesso» (fermate entro 600 m; la posizione non esce dal telefono).
  Le ultime scelte restano in elenco. Partenza e arrivo si ricordano solo sul telefono (`pc-da`, `pc-a`, `pc-recenti`): non si sincronizzano.
- **Calcolo** (sul telefono, nessun servizio esterno): da `muoviti/fermate.json` (GTFS GTT: per ogni linea e verso i minuti tra le fermate).
  A giri, un mezzo per giro, fino a tre mezzi; tra un mezzo e l'altro si può camminare fino a 260 m. Le attese nel calcolo sono stime
  (metro 3, tram 5, bus 6 minuti). Fino a quattro proposte: la più veloce, quelle con meno cambi, e le alternative senza la prima linea.
- **Quali linee**: dalla descrizione GTT — le «notturne» solo tra le 0:45 e le 4:45 (e allora solo quelle), mai «scolastico», «speciale»
  e il bus sostitutivo della metro, le «feriali» non la domenica, «lunedì-venerdì» nemmeno il sabato. Le feste infrasettimanali e gli
  orari di inizio e fine servizio di ogni linea non si conoscono: lo dice la nota, e «Orari veri» avvisa se GTT non dà passaggi.
- **Dettagli**: per ogni mezzo dove si sale (con la palina) e a che ora, dove si scende, quante fermate; «Tutte le fermate» apre l'elenco
  con gli orari (lo stesso disegno del viaggio delle linee); tra un mezzo e l'altro il cambio (stessa fermata, o a piedi con i minuti).
- **Orari veri**: solo con «🔄 Orari veri adesso» (o trascinando in basso): una richiesta a GTT per ogni fermata dove si sale (`loadRT`,
  lo stesso delle linee); il primo passaggio utile dopo l'arrivo del mezzo precedente, con l'attesa e i passaggi successivi. Senza
  risposta restano le stime («circa»). Con un'ora di partenza lontana gli orari veri non ci sono ancora.
- Prova: `sorgenti/prove/percorso_t.py`.

### Percorso: controllo delle criticità (9/12/2026, sera)
Provati 1.500 percorsi a caso tra fermate di tutta la rete: nessun errore di calcolo (ogni salita è dove si è arrivati, i minuti tornano,
nessuna linea non ammessa), 4 millesimi di secondo in media. Sistemato:
- **Tastiera su iPhone**: mentre si scrive si rifà solo l'elenco dei risultati; prima il campo veniva ricreato a ogni lettera (su iPhone chiude la tastiera).
- **Metro**: la stazione ha una palina sola per i due sensi, quindi gli orari veri si chiedono per direzione (`FM.metroPassaggi`); la metro
  si propone solo quando è aperta (`FM.orarioMetro`: lunedì sera chiude prima, nei festivi apre alle 7) e quando è chiusa si usa il bus M1S.
- **Feste**: nei giorni di festa (`FM.festivo`) valgono le linee della domenica (niente «feriali»), con l'avviso.
- **Scioperi e deviazioni**: gli avvisi GTT (`avvPercorso`): lo sciopero in cima a ogni percorso, l'avviso di una linea nel percorso che la usa;
  con «Orari veri» si rileggono anche gli avvisi.
- **A piedi**: se partenza e arrivo sono vicini (fino a 2 km) c'è anche la proposta «a piedi», con minuti e distanza.
- **Quattro mezzi** solo se con tre non si arriva (i percorsi senza soluzione passano dal 10% al 2,5%, tutti tra frazioni lontane).
- **Parti dopo**: i passaggi successivi del primo mezzo si toccano, e il percorso riparte da lì con gli orari veri.
- Sotto ogni mezzo l'avviso se GTT non dà passaggi di quella linea; la sera tardi e la mattina presto un richiamo a chiedere gli orari veri;
  l'ora in cui gli orari sono stati letti; stessa linea ripresa su un'altra corsa detta chiaramente; Invio sceglie il primo risultato.

Restano (non si possono risolvere con i dati che ci sono): si cerca per fermata e non per indirizzo; non si conoscono gli orari di inizio e
fine servizio delle singole linee né le frequenze (le attese sono stime finché non si chiedono gli orari veri); GTT dà solo i prossimi
passaggi, quindi per un cambio lontano nel tempo l'orario del secondo mezzo può restare «circa»; a piedi è una stima in linea d'aria.


## Grafica e movimento, suoni dei mezzi (9/12/2026, notte)

- **Movimento** (`app.html`, in fondo allo stile): cambiando pagina le prime parti visibili (al massimo nove) entrano una dopo
  l'altra (`entrata()`, classe `fm-entra`, tolta dopo 0,9 s); i tasti rispondono al tocco rimpicciolendosi appena; le voci del
  menu laterale arrivano una per volta; i riquadri «apri e chiudi» si aprono con una breve salita; la testata prende un filo
  d'ombra quando si scorre. Niente di tutto questo con «Riduci movimento» e durante le prove automatiche (`navigator.webdriver`),
  salvo `window.FM_MUOVI = true` che serve alla prova in `suoni_t.py`.
- **Grafica**: un velo del colore personale in cima alla pagina e schede con un filo di rilievo (solo senza sfondo scelto).
- **Suoni dei mezzi**: `tram`, `bus`, `metro` in `FM.suoni`. Aprendo i mezzi e cambiando scheda suona il mezzo di quella linea
  (`mezzoPagina(i)`); in «Percorso» suona il primo mezzo del percorso scelto (`suonoDi`). Il vecchio `trasporti` resta per le
  pagine senza un mezzo preciso.

## Cercare per vie e corsi (10/12/2026)

In «Percorso» e in «Fermate vicine» si può scrivere una via o un corso, anche con il numero: «corso Francia», «via Nizza 230».

- **Da dove vengono le vie**: dalle descrizioni delle fermate nel GTFS di GTT («C. POTENZA N.102 / A», «V. NAPOLI PRIMA DI V. MILANO
  GRUGLIASCO»). `sorgenti/vicino/fermate.py` (`leggi_via`, `vie`) ne ricava la via, il numero civico, la via che incrocia e il comune,
  e li scrive in `muoviti/fermate.json`: `vie` è l'elenco `[nome, comune]` ("" = Torino) e ogni fermata ha in coda
  `[via, numero, incrocio]` (solo i campi che servono; chi legge i primi cinque campi non si accorge di niente). Chi non ha la via
  nella descrizione la prende dalla fermata gemella di fronte o, lungo una linea, dalle due accanto. Le scritture abbreviate della
  stessa via («VITTORIO E.», «VITTORIO EMAN. II») diventano una voce sola. Si aggiorna ogni lunedì con le fermate.
- **Quanto copre**: circa l'86% delle fermate ha la via, un terzo anche il numero. Alcune vie del centro (via Po, piazza Castello)
  GTT non le scrive: lì si trova la fermata che porta quel nome («via po» → fermata Po).
- **La ricerca** (`FM.vie` in `motore.js`, la stessa per Family e Muoviti): `leggi(q)` separa tipo, parole e numero («c.so», «p.za»,
  «20 settembre» = «XX Settembre»); `cerca(d, q)` dà le vie (tutte le parole devono esserci; se GTT scrive il nome più corto, come
  «corso d'Azeglio», basta la parola in fondo); `lungo(d, via)` le fermate in ordine lungo la via; `versoIlCivico` le due fermate col
  numero noto tra cui sta quello chiesto; `indirizzo(d, f)` l'indirizzo in parole.
- **In «Percorso»**: più vie con lo stesso nome (Torino, Collegno, Rivoli) si scelgono; una sola si apre subito. Di una via si vedono
  le fermate in ordine, ognuna con il numero o l'incrocio; con il numero, in cima e con ⭐ quelle tra cui sta. Se dei numeri non si
  sa abbastanza lo dice, senza segnare fermate a caso. La posizione del numero è una stima: i numeri sono quelli scritti da GTT.
- **In «Fermate vicine»**: la lente accetta numero, nome, via o corso; ogni fermata mostra il suo indirizzo sotto il nome.
- **Prova**: `vie_t.py` (lettura delle descrizioni, dati, ricerca nelle due pagine, schermo stretto).

## Analisi delle app personali e scheda «Suoni» (10/12/2026)

- **`sorgenti/prove/analisi.py`**: uno strumento (non una prova) che entra nelle cinque app, apre ogni pagina, ogni scheda dei mezzi e
  ogni ampliamento a 320, 375, 393 e 430 punti, con il tema scuro, e raccoglie: errori in pagina e in console, richieste fallite,
  violazioni della CSP, problemi di impaginazione, tasti sotto i 30 punti, immagini rotte, id doppi, file che mancano nella cache.
  Esito del 10/12/2026: nessun errore di codice, di impaginazione o di file. Trovati e sistemati i tasti piccoli (☰ del menu,
  risposte rapide dei messaggi, ‹ › del calendario, schede dei Turni, «Verifica su GTT») e gli stemmi del Calcio, che senza rete
  lasciavano il riquadro dell'immagine rotta. Un controllo statico (ESLint, `no-undef` e simili, su tutto il codice di una pagina
  messo in fila) non ha trovato nomi non definiti; ha trovato una chiave scritta due volte nel motore, tolta.
- **Scheda «🔊 Suoni»** (`FM.suoni.scheda()` e `FM.suoni.azione()`, la stessa in Family e in Muoviti): acceso/spento, «Prova» con
  l'esito scritto sotto, e, dove l'iPhone lo permette (`navigator.audioSession`, iOS 16.4 e seguenti), «Anche col silenzioso»:
  di solito il tasto laterale del silenzioso fa tacere questi suoni; accendendolo la sessione audio diventa «playback» e si
  sentono lo stesso. Spento di partenza (`fm-suoni-forte`).

## Percorso: «Nuovo percorso» (10/12/2026)

Partenza e arrivo restano in memoria sul telefono anche chiudendo l'app (`pc-da`, `pc-a`). Per cambiarli: un tocco su uno dei due
campi (ora c'è scritto «cambia») ne cambia uno solo; il tasto «🔄 Nuovo percorso» (`data-pc="nuovo"`) li svuota tutti e due, anche in
memoria, e apre subito la ricerca della partenza. L'ora di partenza, quando non è scelta, mostra l'ora di adesso (vuota, su iPhone
restava un riquadro bianco).

## Sfondi di pagina (11/12/2026)

Due sfondi poco invadenti, come il campo del Calcio: **la città vista dall'alto** sotto i trasporti (isolati a scacchiera, corsi,
fiume, giardini, una linea di tram con le fermate) e **la carta da lettere** sotto i messaggi (righe e margine rosso). Li disegna
`FM.sfondi` nel motore, con i colori della pagina (valgono anche al buio).

- App personale: `render()` chiama `FM.sfondi.metti("citta" | "carta" | null)`. Il velo (`#fmSf`) è fermo sotto tutta la pagina,
  le classi `sf-su`, `sf-citta`, `sf-carta` stanno sulla radice; nei trasporti le schede diventano un po' trasparenti.
  Chi ha scelto una sua foto come sfondo (Impostazioni) tiene la foto; il colore tenue scelto resta visibile nelle strade.
- App di Marco: la carta sta dentro il pannello di Family (`metti("carta", pannello)`, `#fmSf.dentro`, ferma in alto mentre si
  scorre); la città sta dentro lo sfondo di Muoviti (`FM.sfondi.citta(#mvSf, sì/no)`, classe `mv-citta`), sopra il colore scelto;
  con una foto sua resta la foto.
- **La pergamena** sotto la sezione Carte: color crema con un grande cerchio a tacche (come il medaglione del tavolo), stelline
  e due carte coperte negli angoli; disegno nostro, nessun simbolo ufficiale. La chiede l'ampliamento con
  `FM.sfondi.perPagina("pergamena", el)`: resta finché la sua pagina è sullo schermo, poi va via da sola (anche nell'app di Marco).
- Prove: `sorgenti/prove/sfondi_t.py` e, per la pergamena nell'app personale, `carte_t.py`.

### Scelta dalle Impostazioni, schede a vetro e verifica della lettura (11/12/2026, pomeriggio)

- **Scelta.** In Impostazioni la scheda «Sfondi delle pagine» (`FM.sfondi.scheda()`, la stessa in Family e nell'app di Marco, dove
  mostra tutte e quattro le pagine): per ogni pagina due disegni oppure «Nessuno». Muoviti: città / binari; Messaggi: carta da
  lettere / fumetti; Carte: pergamena / tappeto verde; Calcio: campo / solo le righe. La scelta resta sul telefono
  (`localStorage`, chiave `fm-sfondi`); `FM.sfondi.di(pagina)` dice quale vale (il primo, se non si è toccato niente).
- **Schede a vetro.** Sopra uno sfondo le schede sono un po' trasparenti con lo sfondo sfocato sotto (`backdrop-filter`), un filo
  di bordo e un'ombra morbida: si vede il colore dello sfondo, le scritte restano nitide. Vale anche per i tasti disegnati in
  cima, per la riga di scrittura dei messaggi e per il tasto «‹ indietro» (una pastiglia). Senza sfondo le schede hanno comunque
  il filo di bordo.
- **Colori leggibili.** Dal colore di ogni persona `FM.leggibili()` ricava tre colori col contrasto misurato: il pieno dei tasti
  con la scritta bianca (`--fm-acc-p`, almeno 4,5), le scritte colorate al chiaro (`--fm-acc-t`) e al buio (`--fm-acc-ts`). Nel
  motore `--a` è il pieno e `--at` la scritta. Testata e barra in basso tengono il colore scelto. Il grigio delle scritte
  secondarie è un po' più scuro (`--fm-mut:#5a5a60`).
- **Verifica.** `sorgenti/prove/leggibile.py` misura il contrasto di ogni scritta visibile col fondo che ha davvero sotto (lo
  sfondo fotografato da solo, più i fondi dei contenitori; la sfocatura non è contata: è il caso peggiore). Soglie WCAG: 4,5 per
  le scritte normali, 3 per le grandi. `sfondi_t.py` la fa girare su tutte le pagine dell'ingresso F con i primi sfondi, i
  secondi e nessuno, al chiaro e al buio: non deve restare nessuna scritta sotto la soglia.

## Trascina per aggiornare, tendine e tasti più comodi (11/12/2026)
- **«Prima di cominciare» delle Carte a volte restava chiusa.** Causa: la chat scriveva il suo contatore (`data-n`) sul contenitore
  della pagina; aperte poi le Carte, ogni tocco su una tendina risaliva fino a quel contenitore e veniva letto come «numero di
  giocatori = 0»: la pagina si ridisegnava e la tendina si richiudeva (e «Inizia» rompeva il tavolo). Ora la chat usa nomi suoi
  (`data-n-msg`, `data-firma-msg`), le Carte leggono solo i propri tasti, e lo stesso riparo vale per i Biglietti e il Percorso.
- **Tendine ricordate.** Le tendine con `data-k` di un ampliamento restano aperte (o chiuse) quando la pagina si ridisegna
  (sincronizzazione, nuovo catalogo, trascina in basso): `FM.riapriTendine`.
- **Trascina in basso, ovunque.** In ogni pagina degli ingressi e nella parte Family della Regia (non solo nei Trasporti):
  `FM.aggiornaOra()` fa **insieme** tre controlli — versione pubblicata (`version.json`), dati dello spazio (`sync`) e
  l'ampliamento aperto (`aggiorna`) — ognuno con 10 s di tempo massimo. Versione nuova → la pagina si ricarica da sola;
  altrimenti si ridisegna con i dati freschi e compare «Aggiornato ✓», oppure «Non aggiornato: …» con il motivo (senza rete, ecc.).
  Non si ridisegna mentre stai scrivendo.
- **Tocchi.** Tasti e tendine almeno 40–44 px (☰, «‹ indietro», tasti piccoli, «Spiegami», numero giocatori, elementi,
  «Aggiorna», «📍 qui»); niente doppio tocco per ingrandire sui tasti (`touch-action: manipulation`).
- Prova: `sorgenti/prove/aggiorna_t.py`.

## Controllo approfondito dell'11/12/2026: correzioni
Revisione del motore, delle app personali e dei moduli, più un giro che tocca ogni tasto di ogni pagina (a 393 e 320 px).
- **Firma del proprio file.** Se Regia conosce già la chiave di una lettera, il file di quella lettera trovato **senza** firma
  si tratta come uno con la firma sbagliata: non si unisce e si riscrive firmato (prima, togliendo la firma, lo si faceva unire).
- **Sincronizzazione.** Una richiesta arrivata mentre un'altra è in corso (es. un messaggio appena inviato) si rifà subito dopo,
  invece di aspettare il giro successivo. Collegandosi a un altro ingresso si aspetta che finisca quella partita col collegamento
  di prima, e un giro iniziato con lo spazio o la lettera di prima non si unisce. Un file grande scaricato a parte con una risposta
  d'errore di GitHub non viene preso per il file. Linee e tratte del profilo malformate vengono ripulite (non bloccano Richieste).
- **Nomi in Regia → Collegamenti** passano da `impostaNome` (segnati col tempo): con due dispositivi di Regia non si rimbalzano.
- **Moduli.** Un salvataggio proprio non fa più ridisegnare da capo il modulo aperto (Lista restava sulla prima lista, Regali sul
  primo filtro). Agenda: un impegno settimanale compare solo dalla sua data d'inizio. Carte: dopo «Non è finita: continua» il
  vincitore si dichiara ancora; «annulla» al limite dei punti torna esattamente dov'era; la serata finisce alle 6, non a
  mezzanotte. Turni: svuotare la paga di un contratto vecchio non toglie la paga di riserva. Lista: «Spesa» non si può eliminare.
  Un elemento `null` nei dati non blocca più Agenda, Note, Regali, Zaino.
- **App personali.** La fotocamera del QR si spegne quando si cambia pagina o se ne apre un'altra. Una linea già pronta tolta a
  mano non torna da sola (anche se era l'unica). Dopo mezzanotte gli orari chiesti prima restano giusti; un orario GPA illeggibile
  non diventa «00:00». La ricerca di Fermate vicine e Linee non ricrea la casella a ogni lettera (la tastiera resta aperta).
  Trascina-per-aggiornare non parte sotto il blocco Face ID o con un foglio aperto. `jsqr.js` entra nella copia senza internet e
  nella versione. Tasti più grandi: ✕ degli appuntamenti, «Ci sono / Forse / No», «Verifica su GTT ↗».
- Prove: `revisione_t.py` (linee, firma, Carte) e un controllo in `vie_t.py` (la casella della ricerca resta la stessa).

## Turni: le ferie hanno il loro colore (12/12/2026)
Le ferie erano arancioni come la mattina (nella striscia «la tua settimana» e nel calendario del mese) e mancavano nella
legenda: una settimana di ferie sembrava di turni di mattina. Ora sono **azzurro mare** (`#0891b2`), la malattia è rossa,
il permesso grigio; la legenda sotto la striscia mostra solo i tipi di giorno che ci sono in quella settimana, al centro.
Tolti anche il titolo «A carte in casa» nel riquadro nero delle Carte (restano i cinque emblemi e «Da 2 a 4 giocatori…») e,
in Regia, il tasto «✏️ I miei turni» quando è l'unica scelta (compare solo se qualcuno ha il calendario dei turni, per passare
dal suo al tuo).

## Beta test finale: le app personali anche per Marco (12/12/2026)
Nel menu ☰ di Regia (Muoviti → Family) il gruppo «🔎 Da verificare» diventa **«🧩 Le mie app»**: Barzellette, Calcio, Carte e Turni
si aprono e si usano davvero con i dati di Marco, senza più la scritta «Prova di impaginazione». Restano nel menu laterale
(e tra le pagine di Oggi); in Regia resta solo la gestione (💼 Turni di tutti, ampliamenti, collegamenti…).

## Calcio: il campo si vede attraverso le schede (12/12/2026)
Le schede sul campo erano quasi opache (60% di colore, sfocatura 9 px): l'erba e le righe si perdevano. Ora 40% (60% al
buio) con sfocatura 3 px; le scritte grigie un po' più scure (92% dell'inchiostro) per restare sopra la soglia di lettura
(`sfondi_t.py`).

## Beta test «come una persona» del 12/12/2026: correzioni
Sei collaudatori (Anna, Bice, Carlo, Dario ed Elena, Franco, Marco) hanno usato le app da telefono nuovo, a 393 e 320 px,
chiaro e scuro. Nessun errore di programma; corretti i difetti confermati (`beta_t.py`):
- **Messaggi**: la casella si svuota all'invio anche se il cursore resta dentro (su iPhone restava il testo e un secondo
  tocco lo mandava doppio); la barra delle azioni va su due righe invece di uscire dallo schermo; «da rispondere» conta
  anche proposte e sondaggi (`FM.inSospeso`); «Proponi» con la data svuotata dice «Manca il giorno».
- **Pagine affiancate** (Calendario, Turni, Calcio): `.calp` non scorre più in verticale, il contenuto non sparisce.
- **Calendario**: senza titolo e con invitati si chiede conferma; chi risponde «No» non porta niente.
- **Check-in tolto per intero** (23/12/2026, deciso da Marco: nessuno ha ancora l'app): codice, avviso «🆘 Chiamami» e dati; i vecchi dati (`ck`) si
  cancellano da soli all'apertura e alla prima sincronizzazione. In chat resta «📞 Chiamami». Com'era prima, fino a quel giorno: «🆘 Chiamami» delle ultime 3 ore sta in cima a Oggi degli altri (Regia compresa) finché chi l'ha mandato
  non ne fa un altro; dopo il tocco compare «Inviato ✓»; il doppio tocco non ne manda due; il riquadro dice che cosa.
- **Muoviti**: «Cambia» tiene la palina finché non se ne salva un'altra (con «Annulla»); palina vuota: avviso; niente
  linee doppie o senza numero; ricerca fermate ordinata (esatta, poi inizio nome, poi distanza); le ricerche di fermate
  e linee non si mescolano (`VIC.cercaL`).
- **Turni**: mentre si scrive in un campo si aggiornano i conti (`data-vivo`) senza rifare la pagina; il riquadro Notte
  usa il contratto del mese guardato.
- **Agenda di coppia**: il giro di «chi se ne occupa» passa da tutte le scelte; sezione «Più avanti» oltre i 30 giorni;
  data passata rifiutata con avviso; righe non più tagliate; data e ora non allargano la pagina a 320.
- **Carte**: i contatori stanno nel riquadro anche a 320 («Fatto» sempre in vista); «Ricomincia» e «Chiudi senza
  salvarla» chiedono conferma; ricominciando restano i nomi dei mazzi; «1 turno»; il vincitore non è tra i battuti;
  nome e mazzo affiancati; nell'app di Regia le regole generali di Muoviti (`.pr`, `details`) non rovinano le finestre.
- **Altro**: tinta di sfondo di nuovo visibile; niente pallino colore doppio nel questionario; «manca la rete» al posto
  di «Failed to fetch»; codice di collegamento rovinato: messaggio in italiano; Compleanni: passando da una data
  all'altra non se ne perde una; Moduli: per i Turni dice che Regia li vede in sola lettura.

Restano aperti (scelte da fare, non errori di programma): «Lo vedono» con tutti già accesi, patta non registrata nello storico delle Carte, tema scuro in Muoviti.

## Due telefoni sulla stessa lettera (12/12/2026)
Regia riconosce per ogni lettera la chiave di un solo telefono; un secondo telefono scriveva a vuoto vedendo ✓✓.
- Il telefono non riconosciuto lo sa (`STATO.altroTelefono`: la chiave nota a Regia non è la sua): riquadro arancione in
  Oggi e in Messaggi, e al posto delle spunte «⚠️ non arrivato».
- Regia vede in Oggi «telefono nuovo da accettare» (prima solo in Collegamenti e Statistiche).
- Accettata la chiave nuova, il telefono di prima risulta **sostituito** (`STATO.sostituito`, sa di essere stato
  riconosciuto: `cfg.ricon`): legge ma non scrive più nello spazio, così i due non si sovrascrivono; la sua chiave non
  viene riproposta a Regia (`fm-vecchie`). Un link nuovo da Regia lo rimette in gioco (`beta_t.py`).

## Un solo lettore degli orari e un solo orologio (12/12/2026)
Passo «motore»: l'aspetto delle app non cambia. Prima gli orari GTT erano letti in tre posti (pagine delle linee, Fermate
vicine, Muoviti: due letture) con memorie separate, e ogni file aveva il suo `setInterval`.
- **`FM.orari(palina, { forza })`** (`motore.js`) → Promise di `{ t: [{ m, rt, l, d }], ts, src, err }`: `m` minuti «in
  giornata» (oltre 1440 dopo la mezzanotte), `rt` tempo reale, `l` linea, `d` direzione (solo GTT); `ts` ora dell'ultimo
  dato buono (resta anche dopo un errore), `src` GTT o GPA, `err` «GTT non risponde» / «manca la rete». Prima GTT poi GPA
  (se GTT risponde senza passaggi si sente anche GPA), limite di 6 s, **una memoria per palina**: due richieste insieme ne
  fanno una sola in rete, dopo un successo si riusa per 25 s, dopo un errore si aspetta 45 s (prima 120 s nelle pagine delle
  linee); con `forza` si richiede subito. `FM.orari.nota(palina)` legge la memoria senza chiedere, `FM.orari.dimentica()` la vuota.
- La usano: `loadRT`/`RTS["palina|linea"]` di `app.html` (involucro: filtra la linea), `arriviDi`/`VIC.arr` di `vicino.js`
  (raggruppa per linea e direzione), `loadRT` e `orariPalina` di Muoviti (restano la copia `rt-…` e la pausa 2–5).
  In Fermate vicine il tasto riusa la lettura appena fatta da un'altra pagina; se quella mostrata è già l'ultima, o dopo un
  errore, chiede davvero. La metro (`chiediMetro`) resta a parte: il suo ripiego GPA legge tre stazioni.
- **`FM.orologio(nome, ogniMs, fn, { alRitorno })`**: un solo `setInterval` (10 s) chiama i lavori registrati quando è
  passato il loro periodo; ad app nascosta niente; al ritorno in primo piano parte subito chi è scaduto (`alRitorno`:
  sempre). `FM.orologio(nome)` toglie. Registrati: `sync` (60 s, e a ogni ritorno come prima), `metro` (60 s), `orari`
  (60 s) e `minuti` (30 s) di `app.html`, `vicine` (60 s). Non toccati: chat (20 s, vive solo a chat aperta), animazioni,
  i timer di Muoviti. Prova: `orari_t.py`.

## Trasporti e Oggi più semplici (12/12/2026)
Dopo il beta test (troppi comandi che aggiornano, 8–10 linguette, cinque caselle di ricerca, «tra quanto passa» sotto la
piega, in Oggi mancava il proprio mezzo e la stessa cosa compariva tre volte). Vale per le **app personali**; in Muoviti
di Marco `vicino.js` e la metro restano com'erano (quattro pagine, tasti «Aggiorna orario»). Prova: `semplice_t.py`.
- **Oggi · «I miei mezzi»** (`mezziHtml`, `#fmMezzi`): dopo il saluto e gli avvisi, una riga per ogni linea con una palina
  salvata: «10 · andata ●4′ · 12′ · ritorno 7′» (● = tempo reale, oltre 90′ l'ora). Si legge da sola all'apertura
  (`mezziDaSoli`: `loadRT`/`FM.orari`, solo se la lettura ha più di un minuto), l'orologio `orari` la rinfresca ogni minuto
  finché Oggi è aperta e `minuti` rifà il conto; in testa l'ora dell'ultima lettura (rossa se GTT non risponde). Un tocco
  apre quella linea in Muoviti. Senza linee o paline il riquadro non c'è.
- **Oggi · ogni cosa una volta**: niente striscia di tasti; un solo riquadro «🗓️ Calendario» con l'appuntamento più vicino
  (il riquadro «🍝 Cena» non c'è più). Se è un invito senza risposta i tasti «Ci sono / Forse / No» stanno nel riquadro
  (`.tilew`), a meno che in cima, in «📌 In arrivo», ci siano già gli stessi tasti; un altro invito più avanti
  è una riga («📩 Da rispondere: …»). «Fermate vicine» compare una volta (`.vc-oggi`), con gli orari chiesti da soli.
- **Un solo aggiornamento**: aprendo la pagina di una linea gli orari (e gli avvisi GTT) si chiedono da soli e restano vivi.
  Al posto di «🔄 Aggiorna orario» c'è una **riga di stato** (`button.stato[data-gtt]`, `statoLinea`/`aggiornaStato`, stile
  in `motore.js`): «● aggiornato alle 13:07» (verde), «aggiorno…», rossa «GTT non risponde / Manca la rete · tocca per
  riprovare». Lo stesso per ogni fermata di Cerca (`rigaStato`, `[data-agg]`), per il percorso di una linea, per le fermate
  vicine di Oggi (`tastoOggi`, `[data-aggtutte]`: corto, in testa al riquadro) e per la metro (`FM.ui.metro(el, { stato: true })`, `[data-a="aggiorna"]`, con
  `data-auto` quando la pagina deve chiederli da sola: linea aperta e lettura più vecchia di un minuto). L'unico gesto
  manuale è trascinare in basso. Regola di `vicino.js` (`orariDaSoli`, solo con `opz.daSoli`): si chiede se la lettura
  mostrata ha più di 90 s, per le prime 6 fermate dell'elenco (le prime 3 mentre si cerca, a scrittura ferma da 0,7 s),
  solo quando la pagina è quella aperta (`opz.attiva`); poi l'orologio `vicine` le tiene vive 10 minuti.
- **Linguette su una riga** (`.pgt` flex, scorre di lato se non basta): le mie linee come gettoni col solo numero (voce
  «Linea N» per VoiceOver), «🔍 Cerca», «Percorso» (chi ce l'ha), «Metro», «⋯ Altro» (una pagina: «＋ Aggiungi una linea»,
  Gestione, Agenzie). Ordine delle pagine: linee, Cerca, (Percorso), Metro, ⋯; `pgT` ricordato con l'ordine di prima si
  traduce una volta (`pgT-ordine`); chi non ha linee e ha «Percorso» apre i mezzi lì.
- **Una sola casella** (`sezCerca`, sezione `"cerca"` di `VICINO.pagina`, con `opz.unica`; il riquadro resta
  `data-vic="fermate"`): `#vcQ` sempre in vista (dal 27/12/2026 nella testata), per palina, nome di fermata, via o corso con civico, numero/tipo/capolinea
  di linea. Con del testo: prima i gettoni delle linee trovate (`lineeTrovate`, un tocco apre il percorso; «‹ Cerca» torna
  ai risultati), poi le fermate; senza testo le vicine o le preferite. Con una fermata dal nome esatto (o un numero) niente
  riquadro delle vie; un refuso leggero trova lo stesso (senza doppie, o una lettera di differenza: `unaLettera`), in coda
  ai risultati giusti. `#vcLq` esiste solo in Muoviti. Se la pagina si rifà mentre si scrive, la casella resta la stessa.
- **Fermata scelta per nome**: nella pagina di una linea, senza palina (o con «Cambia»), l'elenco «Scegli la fermata»
  (`[data-palsel]`, da `VICINO.fermateDi(linea)`: fermate per direzione da `fermate.json`; `VICINO.carica(opz)` scarica
  l'elenco) salva subito la palina; sotto, «Oppure scrivi il numero della palina» (`[data-pal]`, `[data-salva]`). La palina
  salvata mostra il nome: «palina 951 · STATUTO CAP» (`nomePalina`, `VICINO.nomeFermata`).
- **Via la striscia di tasti disegnati** (`tastiPagina`) da Oggi, Calendario, Messaggi, Turni, La mia settimana, dall'elenco
  di una sezione e dalle pagine dei mezzi (`tastiTr`/`disTr` tolti): ripeteva linguette e comandi già nella pagina. Resta
  negli ampliamenti con tasti propri (`tasti()` del modulo: Calcio, Carte, Barzellette) e in Regia.
- Lasciati com'erano: «Orari veri adesso» di Percorso (è una scelta, non un aggiornamento), i disegni di `disegni.js` (li
  usa ancora Muoviti), le quattro pagine di Muoviti. Superano le parti di questo file su «Aggiorna orario», sulle linguette
  in griglia da 4 e sui tasti in cima a Oggi/Messaggi/Calendario/mezzi.

## Muoviti di Marco più semplice (12/12/2026)
Lo stesso linguaggio delle app personali («Trasporti e Oggi più semplici») portato in `sorgenti/muoviti/index.html`. Dal 27/12/2026 Muoviti non ha più
pagine già pronte: com'è adesso è scritto in `sorgenti/muoviti/README.md`.

## Difetti aperti corretti (12/12/2026)
Rimasti dal beta test; prova: `sorgenti/prove/aperti_t.py`.
- **Calendario, «Lo vedono»**: in partenza è acceso solo «👪 Tutti» e i nomi sono spenti. Toccare un nome spegne «Tutti» e accende quel
  nome (toccare «Anna» vuol dire invitare Anna); scelti tutti a uno a uno torna «Tutti»; nessuno scelto = lo vedi solo tu. Una riga
  sotto lo dice a parole («Lo vedete tu, Bice e Carlo.»). La scelta resta se la pagina si ridisegna (`calChi`). Chi non tocca niente
  salva `per: "tutti"`, come prima.
- **Messaggi senza rete**: un messaggio non ancora scritto nello spazio (`m.t` oltre l'ultimo invio riuscito, `fm-<ns>-visto`) mostra
  «🕓 in attesa della rete» (o «🕓 invio…») al posto di ✓. Resta nel file sul telefono e parte da solo: all'evento `online`, con un
  nuovo tentativo ogni 20 s finché l'errore è «manca la rete» (`orologio "riprova"`), al ritorno nell'app e al giro del minuto.
- **Indirizzi nei messaggi**: `conLink()` rende toccabili solo `http://` e `https://` (`target=_blank rel="noopener noreferrer"`);
  ogni pezzo passa per `esc()`, nient'altro diventa HTML. Il tocco sull'indirizzo non apre le azioni del messaggio.
- **Carte**: la patta si segna («Segna la patta nella serata») e resta nello storico (`v: ""`, `pt: 1`): si vede nelle ultime partite
  e sotto la serata, conta come giocata e non come vinta. «Annulla» rimette la vita esatta di prima (nel registro dei tocchi c'è la
  vita precedente): prima, dopo un danno da comandante fermato al limite −99, tornava un valore più alto.
- **Turni**: inizio e fine uguali (07:00–07:00) non valgono più 24 ore: il turno conta 0 ore e ha l'avviso «✏️ inizio e fine uguali»
  nel giorno, sul calendario (⚠️) e tra gli avvisi del mese. Permesso e malattia: giorni (e ore, se c'è l'orario previsto) sotto le
  caselle del riepilogo, mai sommati alle ore lavorate. Cambio dell'ora (regola italiana, calcolata dal calendario: ultima domenica
  di marzo e di ottobre): la notte dura 7 o 9 ore vere (`legale()`, `durataVera()`, e nei conti minuto per minuto), con una riga che lo spiega.
- **Velo di benvenuto**: una volta al giorno (vedi «Banner all'apertura»). Le feste di `festa.js` erano già una volta per festa.
- **Ricarica**: l'ultima pagina e l'ampliamento aperto si ricordano per 30 minuti (`fm-<lettera>-ultima`: `{ p, m, t }`, aggiornato a ogni
  tocco e quando l'app va in secondo piano). Entro quel tempo ricaricando si torna lì; dopo, l'avvio è «a freddo» e vale la scelta
  «Quando apro Family voglio vedere» (prima vinceva sempre l'ultima pagina, senza l'ampliamento).
- **Nomi doppi**: una lista con un nome già usato diventa «Spesa 2» (e lo dice); una voce già presente non si ripete (se era spuntata
  torna da prendere); nei Turni lo stesso impegno, nello stesso giorno e alla stessa ora, non si aggiunge due volte. I contratti
  erano già distinti dalla data.
- **Guida «Come funziona»**: testi riallineati (schede di Muoviti, «I miei mezzi», trascinare per aggiornare, check-in veri, 🕓 e
  indirizzi nei messaggi, «Lo vedono»).
- **Metro**: `chiediMetro` (FM.metroPassaggi) legge da `FM.orari`: stessa memoria per palina, una sola richiesta se la stazione è già
  stata chiesta da un'altra pagina, stesso ripiego GTT → GPA (con GPA resta la stima dalle stazioni vicine). Terzo parametro `forza`.
- **Lasciato com'è**: la striscia dei tasti in Calcio, Carte e Barzellette. Porta dati vivi (risultato, posizione, punti vita), in
  Carte fa da indice di una pagina lunga, la usa anche la Regia in Muoviti e la controllano quattro prove: toglierla non era pulito.
  Nel motore restano i testi «Aggiorna orario» del ramo senza `opz.stato` di `uiMetro` e di `vicino.js` senza `daSoli`: le app
  personali e Muoviti non li usano più, ma le firme non sono state toccate.

## Stress test (16/12/2026)
Quattro filoni (volume di dati, sette telefoni insieme, tocchi rapidi e sessioni di 12 ore, trasporti con GTT lento o guasto). Corretto:
- **Memoria del telefono piena**: prima i messaggi si perdevano in silenzio (anche per gli altri). Ora si liberano le copie ricostruibili e si
  riprova; se non basta, avviso rosso in Oggi. Alla riapertura il proprio file su GitHub, se più nuovo, si unisce invece di essere sovrascritto.
  L'impronta dell'ultimo invio è un hash corto, non più una seconda copia intera dei dati.
- **File di un altro oltre 1 MB non scaricato**: resta la sua ultima copia buona, la sincronizzazione va avanti.
- **GitHub**: «troppe richieste» (403/429 con `x-ratelimit-*`, `retry-after` o il messaggio «rate limit») fa una pausa fino all'ora indicata;
  una pagina HTML al posto dei dati dà «GitHub non risponde bene: riprovo»; una copia vecchia dello stesso telefono non fa «risorgere»
  messaggi cancellati; ordine dei messaggi uguale su tutti i telefoni anche a parità di millisecondo.
- **Scritture**: le sincronizzazioni del minuto non contano più aperture (ogni telefono fermo riscriveva il file ogni minuto); la conferma
  di lettura parte col giro della chat, non con una scrittura in più.
- **Chat**: mostra gli ultimi 150 messaggi («Mostra i precedenti»); l'ultimo non resta sotto la casella; chi legge messaggi vecchi resta
  dov'è quando ne arriva uno nuovo; il secondo tocco di un doppio tocco su Invia non scrive una risposta rapida.
- **Check-in**: lo stesso tocco ripetuto entro 5 s parte una volta sola, anche dal riquadro di Oggi.
- **Turni**: dopo la mezzanotte con l'app aperta il giorno scelto passa al nuovo oggi (prima il turno finiva sul giorno prima).
- **Orari GTT**: al massimo 4 richieste insieme, tempo limite che chiude davvero la richiesta; «I miei mezzi» rispetta la memoria di 25 s e
  l'attesa dopo un errore; Fermate vicine rinfresca solo le paline in vista; una richiesta di posizione alla volta; un passaggio di qualche
  ora fa non diventa «domani». Avvisi GTT falliti: si riprova dopo 5 minuti, non a ogni minuto.
- **Percorso**: con GTT lento gli orari arrivati tardi valgono solo per il percorso per cui erano chiesti (prima i passi di un tragitto
  finivano sotto un altro).
- **Ultimi tre aperti**: in Lista «latte» e «Latte» scritti da due telefoni diventano una riga sola (spunta e cancella valgono per entrambi);
  il menu ☰ di Family e di Muoviti ha un ✕ per chiuderlo; in Percorso la riga «Adesso» va a capo invece di tagliarsi, e a 320 punti con
  testo grande le etichette della barra in basso non si toccano.
Prova: `sorgenti/prove/stress_t.py`.

## Analisi della Regia (16/12/2026)
`sorgenti/prove/analisi_regia.py`: come `analisi.py`, ma per la Regia dentro Muoviti. Crea una famiglia finta con messaggi, check-in e idee,
apre ogni voce del menu ☰ e ogni linguetta a 320, 375, 393 e 430 punti, in chiaro e in scuro, prima e dopo aver creato lo spazio.
Esito: nessun errore in pagina, nessuna violazione CSP, nessun tasto sotto i 30 punti, nessuna immagine rotta né id doppio.
Corretti il 17/12: «1 idee» (e «1 presente», «Mostra il messaggio precedente», «1 fermata»); tasti e scritte colorate della Regia
nella versione che si legge (`FM.accento` anche per i tasti: arancio #ba5925, oro #986c00 con la scritta bianca).

## Uso reale della Regia (17/12/2026)
Tre collaudatori hanno usato la Regia come Marco (collegare e gestire, ascoltare e rispondere, organizzare), con i telefoni dei
familiari collegati. Corretto:
- **Idee**: la risposta di Marco si legge intera (prima tagliata su una riga); il membro vede «Marco ti ha risposto» in Oggi e nel
  pallino finché non apre «Le mie idee»; il numero sulla linguetta «Richieste» si spegne subito; la risposta scritta si salva uscendo
  dal campo; il numero c'è anche nel menu ☰.
- **🆘 Chiamami**: in cima alla Bacheca (con la nota) e prima del conto di Natale in Oggi di Regia; conta nel pallino dell'icona.
- **Bacheca**: la prossima cena con titolo, luogo e chi c'è; «attivo» solo per chi si è visto negli ultimi 2 giorni, altrimenti «fermo».
- **Calendario**: Marco non è più aggiunto da solo agli invitati di un appuntamento che non lo riguarda; da Regia c'è scritto «Lo vedi
  da Regia: non sei tra gli invitati»; niente doppio simbolo («🍝 🎄 Cena di Natale»); il disegno mostra «ci sono / no / porto io»
  solo per cene e feste.
- **Turni in Regia**: il disegno in alto è la settimana della persona scelta («la settimana di Dario»), non quella di Marco.
- **Compleanni**: il giorno della festa Oggi di Regia ha «Rivedi la festa». **Biglietti**: la firma scelta compare anche nella
  lettera dentro l'app; «[A] … [F]».
- **Collegamenti**: un nome già usato da un altro non si salva (prima il membro perdeva il suo); l'iPad di Regia rimasto sullo spazio
  vecchio può incollare il nuovo codice di riserva; dopo il rinnovo il membro rimasto fuori ha un avviso in Oggi e l'avviso di Regia
  dice di ricollegarsi dall'app esistente (un'icona nuova riparte vuota); «Account .» vuoto tolto; «1 ingresso».
- **Moduli**: i moduli nascosti (Zaino) non compaiono; un modulo dell'angolo acceso a chi non lo condivide con la proprietaria è
  «Il mio angolo»; «Interessi e tratte» in parole («si apre su», un quadratino per il colore).
- Liste e regali vuoti: «lista vuota», «nessun regalo segnato» (prima «tutto preso», «tutto comprato»).
- Muoviti al buio: la riga dei link GTT ha un fondo, la città disegnata non passa più dietro le scritte.
Prova: `sorgenti/prove/regia_uso_t.py`. Non fatto: modificare un appuntamento già creato (oggi si annulla e si rifà) e cancellare
il vecchio spazio solo quando tutti si sono ricollegati.

## Stress dei moduli (17/12/2026)

Quattro collaudatori hanno messo sotto sforzo i moduli (caricamento, Lista e Regali, Turni, moduli personali).
- **Caricamento**: un modulo che non arriva non blocca più la sezione: compare subito «Carico…», dopo 8 secondi la scheda
  «Non riesco a caricarlo» con «Riprova»; gli altri moduli restano usabili e quello mancante si riprova da solo dopo un minuto.
  Il service worker, se il sito risponde con un errore (404, 500), usa l'ultima copia buona del modulo. Un catalogo vuoto
  o rotto non cancella più la copia buona; senza rete si riprova quando torna. Prova: `moduli_carico_t`.
- **Regia spegne un modulo aperto**: alla sincronizzazione il modulo si chiude (non mentre si scrive).
- **Lista e Regali**: la lista scelta e l'occasione scelta restano dopo una sincronizzazione; un'occasione non di testo non
  mostra più «[object Object]».
- **Doppio tocco** (Lista, Note, Regali, Agenda): il secondo colpo nello stesso punto entro 400 ms, quando il primo ha già
  ridisegnato la pagina, si ignora: niente più due voci cancellate o spuntate, stato del regalo avanti di due passi.
- **Testo che si sta scrivendo**: un ridisegno del modulo (una spunta, un tocco su «chi») non svuota più i campi; si svuotano
  solo dopo «Aggiungi».
- **Lista, tetti**: non si tagliano più le voci delle liste vive o messe da parte (prima 300 voci, 40 liste, 500 spunte per
  persona, e le voci vecchie sparivano in silenzio); si puliscono solo voci di liste tolte o svuotate e spunte di voci che
  non ci sono più. Una voce tolta con ✕ resta tolta anche se un altro aveva scritto lo stesso doppione.
- **Riservatezza**: i dati dei moduli «Noi due» di cui un telefono non fa parte non restano né in memoria né salvati.
- **Agenda**: con molti impegni il disegno non rilegge più tutti i dati per ogni riga.
- **Calcio**: la squadra appena scelta si aggiorna subito anche se un altro aggiornamento era in corso; una risposta vuota
  o strana non cancella la copia buona; dopo un errore si aspetta di più (1, 2, 5, 15 minuti) invece di riprovare ogni
  30 secondi; una partita «in corso» in una copia di più di 30 minuti fa non fa più richieste ogni minuto; l'errore è
  scritto in italiano («il servizio dei risultati non risponde»), leggibile sul campo verde.
- **Carte**: la statistica resta giusta fino a 20000 tocchi (prima diventava falsa oltre 1500).
- **Turni**: gli impegni oltre il tetto (ora 2000) si tolgono dai più vecchi già passati, mai quelli futuri; tocchi rapidi
  su ‹ › nel Mese non riportano più a «Turni»; con il contratto cambiato a metà mese la riga dice «paga da … a …»;
  un turno spezzato 18–23 e 00:30–03 conta la seconda fascia dopo mezzanotte (anche per «sei di turno»); «24:00» vale
  come fine; avviso per i turni oltre le 13 ore; «29/02» senza anno va al prossimo bisestile; in Regia, settimana vuota
  senza il disegno d'esempio.
- **Due telefoni con la stessa lettera**: l'avviso «Questo telefono non è riconosciuto» compare anche dentro i moduli.

## Rilascio finale (17/12/2026): codice morto, compressione, rete di sicurezza

- **Codice morto**: controllato con eslint (variabili e funzioni mai usate) e con una ricerca dei nomi e delle classi di stile in tutti i
  file di Family, Regia e moduli. Tolti: `moduloChe` e tre variabili inutili in `app.html`, `npres` e `S` in `motore.js`, `lq` in
  `vicino.js`, `num` nei Regali, `ora` nelle Note, `GG` nell'Agenda, e gli stili mai usati `.bdg`, `.ferm`, `.oggi-tram` (in `app.html`;
  in Regia resta) e `.tu-ok`. Il resto del codice è tutto usato.
- **Rami di git**: `claude/relaxed-euler-pefdk4` è già tutto in main: si può cancellare (da GitHub, «Branches»; da qui non è permesso). `storie-raccontami` resta: ha una storia
  separata e lavoro non pubblicato («Raccontami una storia», da rivedere).
- **Compressione**: `pubblica.py` passa i file JavaScript pubblicati (motore, vicino, percorso, disegni, festa, avvisi, jsqr, i moduli)
  e gli script dentro `index.html` da **terser** (commenti e spazi via, nomi locali accorciati; i nomi globali restano). Il motore passa
  da 280 a 189 kB (gzip da 90 a 65 kB), jsQR da 257 a 130 kB. terser è fissato in `sorgenti/package.json` e `package-lock.json`;
  `node_modules` non sta nella repository: se manca, `pubblica.py` lancia da solo `npm ci --prefix sorgenti`, e se non riesce si ferma.
  Le sorgenti restano leggibili, con i commenti. Regia (`muoviti/family-motore.js`) non è compressa.
- **Rete di sicurezza** (primo script di `app.html`, prima di tutto il resto): ogni errore non previsto va nel registro del telefono
  (`localStorage` «fm-errori», gli ultimi 20; in console `FM_ERRORI()`) e fa comparire per 7 secondi un avviso discreto con «Ricarica»
  (al massimo uno ogni due minuti). Una pagina che si rompe non lascia lo schermo vuoto: al suo posto «Questa pagina ha avuto un
  problema» con «Riprova» e «Torna a Oggi» (la barra in basso resta). Se il motore non arriva, o il primo disegno non riesce, o dopo 8
  secondi la pagina è ancora vuota: la schermata di soccorso «Family non è partita» con «Riprova» e «Riparti pulita» (toglie solo il
  service worker e le copie dell'app salvate, mai i dati). I moduli avevano già il loro riquadro di errore.
- Prova: `sorgenti/prove/sicurezza_t.py`.

## Avvisi GTT dal feed ufficiale (18/12/2026)

Gli avvisi (scioperi, deviazioni, fermate sospese) arrivano dal feed ufficiale GTT `alerts.aspx` (GTFS-realtime), non più solo dalla pagina web.
- **Perché un passaggio in mezzo:** il feed è binario e GTT non lo lascia leggere alle pagine web (nessuna intestazione CORS). Lo legge ogni ora
  l'azione GitHub `.github/workflows/avvisi.yml` con `sorgenti/avvisi/feed.py` (decodifica protobuf scritta lì, nessuna libreria) e scrive
  `muoviti/avvisi-gtt.json`, nello stesso formato di prima. Il file si riscrive solo se gli avvisi cambiano o dopo 6 ore.
- **Codici:** il feed chiama le linee «79BU», l'app «79/»: la tabella è `muoviti/linee-gtt.json`, scritta ogni settimana da `sorgenti/vicino/fermate.py`.
  Restano solo gli avvisi delle linee che l'app conosce (urbane e metro); lo sciopero vale per tutte.
- **Nell'app** (`avvisi.js`): prima il file del sito; se manca, è rotto o è fermo da più di 12 ore, il metodo di prima (pagina GTT, poi r.jina.ai).
  Stesse regole di sempre: una volta al giorno all'apertura e al tocco di «Aggiorna orario». Il service worker non lo tiene in memoria.
- **Prova:** `avvisi_feed_t.py`. Nelle altre prove il file «non c'è» (base.py risponde 404), così non dipendono dall'età del file vero.
- **Non verificabile da qui:** che i computer di GitHub raggiungano il feed GTT. Si vede alla prima esecuzione dell'azione dopo la pubblicazione.

## La mappa di «📍 Vicine»: tutte le vie con i nomi (18/12/2026)

Al posto della mappa tonda (solo strade principali) c'è una mappa vera, disegnata dall'app: tutte le vie con i nomi, fiumi, parchi, ferrovie.
- **Dati:** `muoviti/mappa/` — `indice.json`, `citta.json` (vista da lontano, strade principali) e 238 riquadri di 2 km (`i_j.json`).
  Li prepara `sorgenti/mappa/costruisci.py` da Overture Maps (dati OpenStreetMap, licenza ODbL: la scritta «© OpenStreetMap» resta sulla mappa).
  Tutta l'area (27×30 km) pesa circa 1 MB compressa; un riquadro in media 2 kB, il più grande 18 kB. Si rifà a mano, quando serve.
- **Si scarica solo il pezzo che si guarda** (da 1 a 4 riquadri); spostandosi arrivano i riquadri nuovi. Ogni riquadro scaricato resta sul
  telefono (memoria «fm-mappa», separata da quella dell'app: sopravvive agli aggiornamenti) e non si richiede più; senza rete si vede la parte
  già scaricata. Cambiando `v` nell'indice la memoria si svuota. Alla rete si chiedono solo i riquadri: nessuna posizione viene inviata o salvata.
- **Codice:** `mappa.js` (`FM_MAPPA.crea`), usato da `vicino.js` (`montaMappa`): la mappa è sempre la stessa anche quando la pagina si ridisegna,
  così resta dove l'hai trascinata. Un dito trascina, due dita (o + e −) ingrandiscono, ◎ riporta su di te, un tocco su una fermata la sceglie.
  I nomi: le vie nei dati sono spezzate a ogni incrocio, quindi i pezzi con lo stesso nome in fila si uniscono prima di scrivere.
- **Riserva:** se i dati della mappa non arrivano (telefono nuovo senza rete) resta la mappa tonda di prima (`strade.json`).
- **Prova:** `mappa_t.py`.

### Più dettaglio e area più larga (18/12/2026, sera)

- **Area:** Torino con la prima cintura (da Rivoli a Settimo, da Caselle a Vinovo e Chieri) più la fascia lungo la ferrovia
  Settimo–Chivasso–Montanaro–Caluso (`ZONE` in `costruisci.py`): 375 riquadri, circa 1,6 MB compressi in tutto, il più grande 25 kB.
- **Vialetti e strade di servizio:** classi «sent» (tratteggio, da vicino) e «serv» (bianco sottile). Niente edifici né numeri civici.
- **Luoghi** (`p` nei riquadri): comuni (anche nella vista da lontano), quartieri, stazioni dei treni 🚆, metro Ⓜ️, ospedali 🏥, università 🎓,
  stadi 🏟️, parchi 🌳. Hanno la precedenza sui nomi delle vie. Vengono da Overture (infrastructure, divisions, land_use).
- **Tutte le fermate GTT sulla mappa:** oltre a quelle dell'elenco (cerchio pieno col numero) si vedono, da vicino, tutte le altre (pallino
  vuoto, col numero quando si ingrandisce). Toccandone una, la sua carta con gli orari compare in cima all'elenco. Nessun dato in più: è `fermate.json`.
- **Nomi:** una scritta si mette solo se sta tutta dentro la mappa e non finisce sotto i tasti.

### Massimo dettaglio (23/12/2026)

Chiesto da Marco: più nomi, luoghi utili, aree, isolati, edifici, «pesando i dettagli con la leggibilità» e valutando insieme i dati.
- **Dati.** Li scarica GitHub (Actions → «Mappa: scarica i dati», a mano: `sorgenti/mappa/scarica.py`, tutto quello che Overture Maps ha nella
  zona) nel ramo `mappa-grezzi`; da lì `python3 sorgenti/mappa/costruisci.py <cartella>` scrive `muoviti/mappa/` (un minuto e mezzo). Da questa
  sessione Overture non è raggiungibile: per questo il lavoro a parte. Scelte e soglie in `sorgenti/mappa/LEGGIMI.md`, pesi in `pesi.json`.
- **A strati, per scaricare solo quello che serve.** Riquadri di base da 2 km come prima (`i_j.json`), ora con le aree (bosco, prato, campi,
  sport, cimitero, scuola, ospedale, piazza, industria, commercio, sosta, cantiere), gli **isolati** (gli edifici fusi in blocchi), binari del
  tram, ciclabili, scalinate, fossi e i **luoghi** nuovi (musei, monumenti, teatri, cinema, biblioteche, chiese, scuole, farmacie, supermercati,
  poste, piazze e acqua col nome). A parte, in riquadri da **1 km**, il dettaglio che si chiede solo da vicino: `d/I_J.json` (edifici uno per
  uno, alberi, filari, fontanelle, bagni, attraversamenti, semafori, buche delle lettere) da 0,55 punti per metro in su, e `n/I_J.json` (i
  numeri civici) da 1,5. L'indice dice quali esistono (`strati.d`, `strati.n`).
- **Aggiunte scelte da Marco** dall'elenco di quello che c'è ancora nei dati (le voci 1, 5, 7 e 8): il **tracciato della metro** (classe
  `metro` nei riquadri di base: tratteggiato, da 0,1 punti per metro), **statue, opere e belvedere** (punti `ar` 🗿 e `bv` 🔭 del dettaglio, da
  0,9; i monumenti col nome c'erano già), le **banchine** di tram e treni (`bn` nel dettaglio, disegnate sopra le strade) e gli **edifici alti**
  più scuri (`ea` da 25 m, `et` le torri da 45 m; tetti e tettoie no). Cancellate da Marco: le cime della collina (6) e bar, ristoranti, hotel,
  banche e distributori (9): non sono mai entrati nei riquadri. Non scelte: ponti e gallerie, parcheggi e colonnine, giochi e aree cani.
- **I riferimenti** (chiesto da Marco: «edifici grandi e statue devono fare da riferimento quando ci si orienta nella città»; alla verifica
  non lo facevano: stesso colore delle case, la Mole nei dati è alta 15 metri, le statue erano un simbolo senza nome). Ora un edificio con un
  nome che non è una casa (3130: stazioni, palazzi, chiese, scuole, ospedali, teatri, fabbriche) ha un colore suo (`en` nel dettaglio, tinta
  `noto`); i 1308 da 1000 m² in su si vedono già a media distanza, da 0,2 punti per metro (classe `noto` nei riquadri di base, sopra gli isolati:
  46 kB in tutto); quelli da 2500 m² in su, e le torri, se non hanno un tipo loro e lì non c'è già un altro luogo, hanno almeno il nome (luogo `r`, 297: i grattacieli,
  le OGR, il Lingotto; non «Padiglione 16» o «Campanile», che da soli non dicono niente). Le statue e le opere con un nome sono luoghi `a` (119: simbolo 🗿 da 0,6, nome da 0,9); i «Monumento a…» restano `n` (da 0,3)
  col simbolo della statua; quelle senza nome, o che non sono statue (targhe, murales), restano il punto `ar`. La metro è un tracciato solo:
  dove le due gallerie corrono affiancate se ne tiene una, e il tratteggio ha le punte dritte (con quelle tonde i vuoti si chiudevano).
- **La scorta** (deciso da Marco: «di default la zona centro e le zone limitrofe, all'occorrenza le altre»). Il quadrato di 8 km intorno a
  piazza Castello (`indice.scorta`: da Madonna di Campagna e Barriera di Milano alle Molinette, da Parella alla collina) il telefono lo scarica
  da solo, una volta per ogni versione dei dati, fino ai numeri civici: 144 file, 1,4 MB compressi. Il resto della città e i comuni vicini si
  scaricano quando li si guarda, anche loro fino ai civici. Parte due secondi e mezzo dopo che la mappa è pronta, un file alla volta (prima la
  base, poi gli edifici, poi i civici, dal centro verso fuori) senza aprirli; se la rete manca o un file non arriva si ferma, e riprende da lì
  alla prossima apertura della mappa o al ritorno sull'app. Il segno che è fatta è `fm-mappa-scorta` (la versione dei dati) nella memoria del
  telefono. È uguale per tutti: non dice dove si trova il telefono. Sono file nostri, sul nostro sito: nessun dato esterno.
- **Versione dei dati**: giorno e ora (`2026-12-23.1517`), così due ricostruzioni nello stesso giorno non si confondono sui telefoni.
- **Pesi** (compressi): base 4,1 MB in tutto (prima 1,6), un riquadro 7,6 kB di mediana e 48,3 al massimo; dettaglio 3,1 MB, al massimo 20 kB a
  riquadro; civici 1,3 MB, al massimo 11 kB. Una vista in piazza Castello a media distanza: 177 kB la prima volta (prima 88); avvicinandosi
  fino a 61 kB in più, e 10 per i civici. Tutto resta sul telefono (memoria «fm-mappa»).
- **Leggibilità** (`mappa.js`). Ogni cosa entra alla distanza a cui si legge: isolati da 0,14; nomi delle vie minori da 0,2, piccoli e chiari;
  edifici da 0,55; alberi da 0,8; civici da 1,5. Le scritte si mettono a giri (comuni e stazioni, nomi dei corsi, musei e piazze, vie minori,
  il resto) e ognuna occupa una fila di cerchi lungo il testo: chi arriva dopo e trova il posto preso non si scrive. I luoghi piccoli (farmacie,
  supermercati, poste) da media distanza hanno solo il simbolo; il nome da vicino. Semafori e panchine solo da vicinissimo.
- **Disegno.** Le superfici sono forme pronte (una per classe e per riquadro) riempite spostando il foglio: 1700 edifici si disegnano in 2 ms
  sul computer delle prove. In memoria restano al massimo 24 riquadri di dettaglio; uno che non arriva si riprova dopo mezzo minuto.
- **Nessun interruttore** (deciso da Marco): edifici e numeri civici ovunque, comuni vicini compresi. `DETTAGLIO` e `CIVICI` sono stati tolti.
- **Fonti.** Nell'angolo «© OpenStreetMap · Overture Maps» (dall'indice, `credito`); il testo intero (`fonte`: OpenStreetMap, Overture, Microsoft
  per gli edifici, ANNCSU per i civici, Overture Places per alcuni luoghi) in Gestione → Dati. Farmacie, forze dell'ordine, mercati e quasi tutti
  i supermercati vengono solo da Overture Places (meno sicuri di OpenStreetMap): entrano solo con fiducia alta e nome che dice che cosa sono.
- **Prove:** `mappa_dettaglio_t` (mappa finta: che cosa si chiede a ogni distanza, colori ai posti giusti, metro, edifici alti, banchine, il
  dettaglio anche lontano dal centro), `mappa_scorta_t` (mappa finta: la scorta parte da sola, in ordine, una volta; dopo un intoppo riprende;
  senza rete c'è), `mappa_t` (i tetti dei pesi, le fonti, e la scorta coi dati veri: 144 file sotto 1,6 MB, poi senza rete fino ai civici),
  `sorgenti/mappa/costruisci.py --controlla` (anelli, riquadri, nomi: nessuna via persa rispetto a prima). Nelle altre prove la scorta risulta
  già fatta (`base.py`), così chi conta le richieste della mappa misura solo quello che si guarda.
- **Per tornare indietro:** un indice senza `scorta` toglie la scorta, uno senza `strati` toglie edifici e civici; per tutto, `git revert` (i
  riquadri di prima tornano con la versione dei dati di prima).

## Rifinitura grafica e di programmazione (18/12/2026)
- **Script fuori dalla pagina.** `pubblica.py` toglie i tre script dalla pagina e li scrive come `avvio.js`, `profilo.js`, `app.js` accanto a
  `index.html` (con `?v=` della versione). Così la regola di sicurezza della pagina non permette più script scritti dentro la pagina
  (`script-src 'self'`): un testo cattivo arrivato da fuori non può farsi eseguire. Prova `sicurezza_t` e `testi_sicuri_t` (un messaggio,
  un evento, un'idea e un profilo con `<img onerror>` restano testo in tutte le pagine, anche in Regia).
- **Registro degli errori.** Gli errori che l'app supera da sola (inviti scaduti, copia del giorno) finiscono nel registro del telefono:
  Impostazioni → in fondo «Registro degli errori (n)», con «Svuota il registro». Se è vuoto non compare.
- **Lettore di QR** (`jsqr.js`) non più scaricato all'installazione: arriva la prima volta che si apre la fotocamera.
- **Movimento.** Con «Riduci movimento» dell'iPhone si fermano tutte le animazioni dell'app, anche quelle dei moduli. I tasti non
  rimbalzano più oltre la misura quando si toccano (curva morbida senza rimbalzo); restano i rimbalzi della festa e dei giochi.
- **Fuoco visibile** con tastiera o lettore vocale (contorno del colore della persona). Il menu e le pagine che scorrono di lato non
  trascinano più la pagina sotto quando arrivano in fondo.
- **Testo più leggibile.** Niente più mezze misure (12,5 → 13 ecc.); le note piccole da 12 a 13, le piccolissime da 11 a 12 (restano 10
  solo i numerini del calendario).
- **Oggi.** Se l'ultimo riquadro resta da solo nella riga, prende tutta la riga.
- **Cifre allineate** (stessa larghezza) nei minuti e negli orari.
- **Tasti secondari** (`button.alt`: Annulla, Più tardi…) chiari con la scritta del colore della persona; il colore pieno resta al tasto
  principale.
- **Misure comuni.** Angoli: `--r-s` 10, `--r-m` 14, `--r-l` 20 (prima 17 misure diverse); ombre: `--om-1` leggera, `--om-2` per ciò che
  galleggia. Chi aggiunge stile usa questi nomi.
- **Tema di base** «come l'iPhone» (vedi Sfondo).
- **Regola per il codice nuovo:** una funzione nuova va in un file suo (come `vicino.js`, `mappa.js`, i moduli), non dentro `motore.js`,
  che è già grande.

## Carte: le schede «sotto il vetro» (19/12/2026)
Sul tavolo ogni scheda è una vetrina: sopra tutto una lastra (`.cg-ve`) con il riflesso della luce in alto, il bordo che prende luce sopra
e fa ombra sotto, e un riflesso morbido che vaga piano (11 s). Il medaglione, i tasti + e − e le targhette hanno rilievo e ombra propria;
la scheda fa ombra sul tavolo. Toccando, il contenuto si inclina verso il dito (al massimo 4°) e il disegno di fondo scivola dall'altra
parte, il riflesso va dove si tocca. Il segnale «tocca a te» è ora un bagliore sul vetro (si anima solo l'opacità, non più l'ombra).
Si muovono solo `transform` e `opacity`; con «Riduci movimento» resta il vetro fermo, senza inclinazione.

## Tutta l'app «sotto il vetro» (19/12/2026)
- **Schede** (`.card`, `.tile`, i riquadri dei mezzi): filo di luce sul bordo alto, ombra sul bordo basso, riflesso che scende dall'alto,
  ombra portata sotto. Misure in `motore.js` (`--v-l` luce, `--v-o` ombra, `--v-g` riflesso, `--v-d` ombra portata), diverse al chiaro e
  al buio; valgono anche in Regia. I tasti principali (`button.w`, Parto/Arrivato) sono in rilievo e premuti scendono.
- **Movimento:** cambiando pagina le schede «si appoggiano» (arrivano leggermente inclinate in prospettiva). La barra in basso ha il suo
  filo di luce.
- **Carte:** più rilievo (numero con spessore dorato, medaglione incavato, anello e creatura in rilievo, cornice incisa, tasti della
  barra in rilievo); inclinazione al tocco fino a 6°.
- **Calcio:** stesse regole: schede come lastre di vetro sul prato, linguette e tasti in rilievo, luce dall'alto sul campo.

## Vetro «da orologio» (19/12/2026)
Dal modello mandato da Marco (quadrante sotto vetro): su ogni scheda un riflesso **netto in diagonale** in alto a sinistra (`--v-r`,
`--v-r2`) invece della sola sfumatura, una ghiera sottile attorno (`--v-b`), le cifre grandi staccate dal fondo con la loro ombra.
Nelle Carte il medaglione ha la ghiera di metallo e il vetro passa sopra il numero; nel Calcio lo stesso riflesso sulle schede.

## Versione scura più curata (19/12/2026)
Al buio il vetro si vedeva poco. Ora: filo di luce, riflesso e ghiera più decisi e un alone tenue del colore della persona sotto le
schede; le schede sopra uno sfondo (pergamena, città, prato) tengono riflesso e ghiera invece di restare piatte; le caselle da scrivere
sono incavate (`--v-in`, `--v-ib`) e non più buchi neri; la pergamena al buio è un cuoio scuro e caldo; nelle Carte i tasti di modo e
numero giocatori sono in rilievo e quello scelto ha vetro e alone dorato.
- **In generale, in tutta l'app al buio:** la pagina non è più un nero piatto (una luce del colore della persona scende dall'alto);
  nei Turni le caselle delle ore sono incavate come le caselle da scrivere. Controllati al buio tutti i moduli (foto).

## Correzione del contrasto dopo il vetro (19/12/2026)
La lucentezza dei tasti principali era un fondo sfumato che copriva il fondo proprio di alcuni tasti (l'oro di «Inizia» e «Riprendi la
partita» nelle Carte): scritta scura su fondo scuro. Ora la lucentezza è fatta solo di ombre interne e non tocca il fondo.
Misurate tutte le pagine e tutti i moduli, al chiaro e al buio, con ogni riquadro aperto: corrette anche le scritte piccole sotto soglia
(titoletti del regolamento e avviso nelle Carte, giocatore non disponibile e collegamenti «In chiaro?» nel Calcio, «sincronizzato» al buio).

## Consegna diretta, moduli solo da Regia, caratteri in rilievo (20/12/2026)
- **Primo avvio**: benvenuto (con «Cosa vede Regia» e il consenso) → collegamento → subito nell'app. Tolti dal primo avvio nome e foto,
  aspetto, interessi, linee e «cosa vorresti»; tolte anche la domanda quotidiana sulle idee e le proposte all'apertura (pallino, foto di
  sfondo). Nome, foto, aspetto e pallino restano nelle Impostazioni; le richieste passano da «Le mie idee». `PASSI` ha quattro voci:
  chi aveva già finito (valore salvato 7) resta dentro.
- **Moduli**: niente si accende da solo. `baseAttivo()` non guarda più «per» del catalogo (solo nella dimostrazione, dove Regia non
  c'è): vale soltanto la scelta di Regia. Nella pagina «Moduli» di Regia ogni modulo dice per chi è pensato finché non è assegnato.
  `FM.assegnaModuli(k, ids)` (solo Regia) serve alle prove: `entra()` assegna a chi entra i moduli consigliati dal catalogo.
- **Caratteri**: titoli, numeri grandi e scritte dei tasti pieni hanno luce e ombra (`--v-t`, `--v-tn`), in chiaro e in scuro. Solo
  ombre: colori e contrasto non cambiano.
- Prova: `consegna_t`.

## I telefoni di ogni ingresso (20/12/2026)
Tutti con iOS 27 o seguenti. L'app sulla schermata Home usa lo schermo intero; misure in punti, dalle pagine ufficiali Apple.

| Ingresso | Telefono | Schermo |
|---|---|---|
| A | iPhone 18 Pro | 402×874 |
| B | iPhone 14 | 390×844 |
| C | iPhone 17 Pro | 402×874 |
| D | iPhone 17 Pro | 402×874 |
| E | iPhone 15 | 393×852 |
| F | iPhone 16 | 393×852 |
| Regia | iPhone 16 Pro, e iPad Pro | 402×874; iPad Pro provato nelle due misure, 11 pollici (834×1210) e 13 pollici (1032×1376), nei due versi |

I telefoni stanno in `configurazione/app.json` (la prova li legge da lì). Tutti hanno la Dynamic Island tranne l'iPhone 14 di B, che ha
la tacca: lo spazio in alto lo dà comunque iPhone (`env(safe-area-inset-top)`), quindi non serve una variante. Tutti hanno le stesse
funzioni web usate dall'app (pallino sull'icona, Wake Lock, suoni): con iOS 27 non serve nessuna variante per telefono. I controlli per gli iOS più vecchi di 16.4 restano, ma con questi telefoni non scattano mai.
Prova: `dispositivi_t` (ogni ingresso sul suo schermo, tutte le pagine e i moduli consigliati, in chiaro e in scuro; Regia su telefono e iPad).

## Festa in tre dimensioni e prova della consegna (22/12/2026)
- **Festa** (`sorgenti/festa/index.html`): il pacco è un solido vero (CSS `preserve-3d`, facce, coperchio, fiocco su due piani); il paesaggio è su
  tre piani (`#monti`, `#suolo`, `#riva`) che oscillano attorno all'albero; i palchi dell'albero hanno l'orlo a ellisse, ombre tra un palco e
  l'altro e un nastro di luci che gira davanti (`#davanti`); busta e lettera si muovono in prospettiva; la slitta arriva da lontano.
  Il formato dei dati nel QR non cambia: i biglietti già stampati valgono.
- **Paesaggio della festa**: due catene di monti (`monte`: versante destro in luce, sinistro in ombra, neve), case su due file con fianco, tetti
  innevati e portici accesi (`palazzo`), città riflessa nel Po (`#cittaG` specchiato), Murazzi, foschia (`#nebbia`), steccato, lampione
  (`#lamp`, si sposta col pupazzo), impronte e brillii. Tutto disegnato dal codice, con numeri a caso sempre uguali.
- **Scritta per il QR**: dal dono alla lettera, in basso, «🎁 Per il QR del tuo regalo rivolgiti a …» col nome con cui è firmata la lettera
  (`#avviso`); resta anche sotto la lettera (`#lAvviso`), per chi tocca «Salta». La busta resta chiusa 2,6 secondi in più per farla leggere.
- **Installazione con iOS 27**: Condividi in Safari può essere nascosto; la pagina di installazione e Regia dicono dove cercarlo.
- Prova `consegna_sei_t`: tutta la consegna per i sei ingressi (QR di Regia → Safari → icona → collegata, con nome e modulo → riapertura).
- `barzellette_t`: un tocco che cade a cavallo di un ridisegno va perso (raro: basta ritoccare); la prova ora ritocca, come farebbe una persona.

## Link di prova della consegna (22/12/2026)
Regia → 🔗 Collegamenti → «🧪 Prova la consegna»: si sceglie l'app (A–F) e si ha un QR `…/family/<lettera>/#PROVA.<spazio e chiave usa e getta>`.
Ripete la consegna vera (pagina «Installa» in Safari, icona, benvenuto, invito letto e aperto dallo spazio), poi entra nella dimostrazione
(`DEMO`, memoria `fmd-…`). L'invito `inv-p.fmi` contiene solo `{prova:1}`: niente chiavi, nessun ingresso occupato, nessuna chiave nuova da
accettare. Vale 3 giorni e più volte; rifarlo sostituisce quello di prima. Per provare non si usano i link veri: il telefono di prova
prenderebbe il posto di quello della persona. Funzioni `linkProva`, `verificaProva`, `leggiInvito` in `motore.js`; prova `prova_consegna_t`.

## Lettere di Natale tolte (25/12/2026)
Le lettere sono state consegnate su carta: la funzione è stata tolta per intero, dati compresi (deciso da Marco).
- **Tolto**: Regia → 🎄 Biglietti (console, «Incolla le bozze», firme, canzoni, QR di prova, consegna nell'app); nelle app personali la
  busta «Una lettera per te», «📩 La tua lettera» in «Come funziona» e «La lettera di Natale · Rileggila» in Oggi; la lettera di prova
  della dimostrazione; la pagina di stampa (`sorgenti/stampa/`, cartella `stampa/` del sito: non si costruisce e non si pubblica più);
  nel motore `FM.ui.biglietti`, `FM.lettera`, `FM.salvaLettera`, `FM.consegnaLettera`, `FM.mostraLettera`, `FM.linkFesta`,
  `FM.linkStampa`, `FM.firmaFesta`, `FM.canzoneFesta`, `FM.impostaCanzoneFesta` e la voce `lettere` dei file.
- **Resta**: la pagina della festa (`festa/`, sorgente `sorgenti/festa/index.html`), identica, perché i QR già stampati continuino ad
  aprirsi; la piccola festa dentro l'app (24 dicembre e compleanni, `festa.js`) e «🎂 Compleanni» in Regia non c'entrano e non cambiano.
- **Dati che si cancellano da soli**: all'avvio ogni telefono toglie `lettere` dal proprio file (e l'impronta dell'ultimo invio, così al
  primo collegamento il file nello spazio di famiglia si riscrive senza); leggendo i file degli altri la voce si scarta (`pulisci`,
  `unisci`), anche se la manda un telefono non ancora aggiornato. Sui dispositivi di Regia spariscono le bozze, le firme e le canzoni
  scelte (`lettB`, `lettF`, `lettM`): non si recuperano. Sui telefoni di famiglia resta, inutile, il segno «busta già vista»
  (`lettera`): una busta rifatta un altro anno con la stessa chiave non si aprirebbe da sola a chi l'aveva già vista.
- **Dove può restare ancora per un po'** (provato con la versione di prima e quella nuova fianco a fianco): se Regia ha un secondo
  dispositivo non ancora aggiornato e l'ultimo a scrivere è stato lui, il file di Regia nello spazio tiene la voce finché dal
  dispositivo aggiornato non cambia davvero qualcosa o finché l'altro non si aggiorna (per l'impronta i dati sono «uguali», quindi
  niente rinvio: è anche ciò che evita il botta e risposta tra i due). Le app aggiornate non la mostrano mai; un telefono di famiglia
  aggiornato la tiene nella copia letta dagli altri (`tutti`) solo fino al primo collegamento riuscito. Le copie di ripristino di
  Regia (le ultime 10 su quel telefono, e i file esportati) sono fotografie dello spazio: una lettera consegnata nell'app ci resta
  finché dieci copie più nuove non le sostituiscono; le bozze non ci sono mai entrate, e ripristinare una copia non riporta le
  lettere.
- **Prove**: `biglietti_t` controlla che sia tutto tolto (pagina, chiavi sul telefono di Regia, voce nel file, busta, stampa);
  `festa_natale_t` apre un indirizzo scritto dalla versione che stampava i QR; `dimostrazione_t`, `blindatura_t`,
  `sincronizzazione_t` e `riparti_t` non usano più le lettere.
- Per riaverle un altro anno il codice si riprende dalla storia della repository: l'ultima versione che le aveva è il commit
  `45bb12b` (pubblicato il 25/12/2026).

## Compleanni: torta con le candeline e conto alla rovescia da 30 giorni (25/12/2026)
Scelta di Marco tra le bozze: scena A (torta e candeline) e conto alla rovescia 2 (riga sottile da 30 a 11 giorni, riquadro blu da 10
a 1); Natale resta com'era (fuochi, conto negli ultimi 10 giorni). Vale per tutte le app, perché `festa.js` è uno solo.
- **Cambia**: `festa.js` (regole del conto, riga sottile, scena con la torta), `motore.js` (`FM.colore`), il tasto «Rivedi la festa»
  in Oggi (🎂 ai compleanni) in `app.html` e in Muoviti, i testi di Regia → 🎂 Compleanni e la prova della festa.
- **Non cambia**: i dati salvati, la festa di Natale, la pagina `festa/` dei QR stampati.
- **Prove**: `conto_rovescia_t` (regole e aspetto del conto, chiaro e scuro, contrasto), `festa_t` (torta per chi festeggia, per gli
  altri e per Marco; chiusura da sola; «Riduci movimento»; disegno rotto; schermo girato; Natale com'era), `festa_schermi_t` (testo mai
  coperto a otto misure: telefoni e iPad, dritti e di traverso, coi bordi di sicurezza veri e con «testo molto grande»), `festa_prova_t`
  (Regia → Prova la festa), `festa_scena_t` (la scena un fotogramma alla volta, col tempo in mano alla prova: colore della glassa, cifre,
  fiamme che si spengono, fumo, coriandoli, palloncini; fine da sola, disegno rotto, uscita dall'app, niente che resti acceso dopo).
- Lasciato com'era: il titolo dei fuochi di Natale nell'app di Marco prende il colore arancione dei titoli di Muoviti (nelle altre
  app è bianco); la velocità dei fuochi dipende dallo schermo.

## Festa di compleanno con ombre, prospettiva e fondale (26/12/2026)
Chiesto da Marco su una schermata della festa: grafica più ricca, ombre e prospettive, uno sfondo in tre dimensioni. Vale per tutte le
app (`festa.js` è uno solo). Testi, tempi, tocchi e dati salvati non cambiano; Natale e la pagina `festa/` dei QR restano com'erano.
- **Fondale fermo su una seconda tela** (`<canvas class="fondale">`, dietro quella che si muove, che resta la prima): parete in penombra
  rischiarata da sinistra, due mazzi di palloncini lontani e sfocati, tavolo con la tovaglia a pallini in prospettiva (verso il fondo
  più piccoli, schiacciati e fitti), buio verso chi guarda, dove sta la scritta in basso. Si dipinge una volta per misura dello schermo.
- **Torta vista un po' dall'alto**: piatto con lo spessore, due piani a cilindro, glassa che cola (del colore pieno della persona),
  perle e zuccherini con la loro ombra, cifre d'oro in rilievo oppure cinque candeline su un arco. Arriva da davanti scivolando sul
  tavolo, e rimpicciolisce mentre si allontana.
- **Una luce sola**, da sinistra in alto: riflessi a sinistra, ombre a destra (la torta sul tavolo, il piano di sopra su quello di
  sotto, la glassa sul fianco, le cifre sulla glassa, i festoni sulla parete). In più la luce calda delle candeline su torta, parete e,
  dove c'è spazio ai lati della torta (iPad da 13 pollici, schermi di traverso), tovaglia, finché sono accese.
- **Coriandoli su due piani** (quelli lontani, più piccoli e lenti, passano dietro la torta): si posano sul tavolo e restano dipinti
  sul fondale, stesi e con la loro ombra; mai sotto la scritta in basso né a ridosso (5 punti liberi oltre il pezzo steso, misurati sul
  pezzo: su iPad sono più grandi). Chi ci finirebbe sopra prosegue e si posa più avanti, dove capita, non in fila subito sotto.
- **Palloncini del finale**: i quattro vicini salgono da sotto lo schermo, i quattro lontani da dietro il tavolo (spuntano dall'orlo
  entro due o tre secondi: partendo anche loro da sotto lo schermo, su iPad due non facevano in tempo a vedersi).
- **Non blocca mai l'app**: se il disegno o i conti del movimento si rompono, anche a scena avviata, il fondale se ne va e la tela che
  si muove si svuota (niente torta ferma a metà senza tavolo): restano testo e «Tocca per entrare». Chi esce dall'app e torna trova la
  scena ridipinta da capo (iOS può svuotare le tele di un'app in secondo piano, e il fondale si dipinge una volta sola).
- **Telefono di traverso**: la torta è circa un decimo più piccola di prima, perché sotto la base ci sta il piatto visto dall'alto.
- **Costo**: niente ombre sfocate (`shadowBlur`) e niente tele create mentre la scena gira; torta, chiarore e candeline sono disegnati
  una volta e poi copiati. Misurato in Chromium senza scheda grafica, col processore rallentato di quattro volte: un fotogramma costa
  come prima sul telefono (402×874) e circa un quinto in più sull'iPad da 13 pollici nel momento più pesante (candeline accese).
- **Prova nuova** `festa_profondita_t`: due tele col fondale dietro, orlo del tavolo sotto il testo, tovaglia che si infittisce verso
  il fondo, fondale disegnato una volta sola, piatto ovale, ombra morbida a destra (e nessuna ombra prima che la torta arrivi),
  coriandoli posati solo sul tavolo e mai sotto la scritta; disegno rotto dall'inizio o a scena avviata (nel disegno o nei conti):
  niente fondale né torta a metà. Poi la festa intera di chi festeggia coi bordi veri, su telefono e iPad: un palloncino sopra il
  tavolo un secondo e mezzo dopo il finale, nessun coriandolo posato a meno di 4 punti dalla scritta, niente mucchio subito sotto
  (contato su quattro feste), fondale ridipinto al ritorno nell'app e rifatto alla misura nuova se lo schermo gira. Infine il
  contrasto delle scritte, almeno 4,5, sui sette schermi di riferimento coi bordi veri.
- **Revisione indipendente** prima di pubblicare: nessun difetto grave; corretti palloncini lontani, margine e mucchio dei coriandoli
  attorno alla scritta, scena rotta a metà, ritorno nell'app, e tre controlli della prova che non potevano fallire o mancavano.
  Lasciati, perché c'erano già e riguardano casi rari: una raffica di cambi di misura su iPad (finestre affiancate) rifà la scena a
  ogni evento; telefono di traverso con testo molto grande e titolo su tre righe: le candeline entrano nel testo (6 punti più di prima).
- **Come provarla sul telefono**: Regia → Compleanni → «Prova la festa» (sull'app di Marco), oppure «Rivedi la festa» in Oggi nel
  giorno di un compleanno. Guardare: la torta che arriva da davanti, l'ombra a destra, i palloncini che spuntano da dietro il tavolo
  al finale, i coriandoli che restano sul tavolo senza coprire «Tocca per entrare»; girare lo schermo a festa aperta; uscire dall'app
  e rientrare; su iPad anche di traverso. Con «Riduci movimento» la scena è ferma, con le candeline accese.
- Tovaglia: a pallini. Provate anche a quadretti e a righe: cambia solo il disegno della tovaglia dentro `fondale`.

## Canzoncina alla festa di compleanno (26/12/2026)
Chiesto da Marco: nella festa di compleanno una canzoncina adatta, come nella festa di Natale. Vale per tutte le app (`festa.js` e
`motore.js` sono gli stessi nelle app personali e in quella di Marco). I dati salvati non cambiano. I fuochi del 24 dicembre e la
pagina `festa/` dei QR restano com'erano.
- **Che cosa suona**: «Tanti auguri a te», melodia tradizionale di pubblico dominio, tutta, una volta (circa 11 secondi). È suonata
  nota per nota dal motore dei suoni dell'app (ricetta `auguri` di `FM.suoni`): nessun file audio. Il timbro è quello da carillon
  della canzone della pagina di Natale: campanelle di onde pure a volume basso, un'eco leggera, niente compressore (la canzoncina ha
  un canale suo); sotto, un valzer leggero. Una nota ribattuta smorza quella di prima alla stessa altezza: due onde uguali, sfasate,
  si indebolivano a vicenda (il secondo «tan-ti» usciva a un terzo del volume).
- **Quando parte**: con la festa vera e propria, cioè coriandoli e palloncini. L'iPhone lascia suonare solo dopo un tocco, quindi:
  chi festeggia la sente al tocco che spegne le candeline (attacca mezzo secondo dopo, coi coriandoli); quando la festa comincia da
  sola (gli altri, o chi non tocca) suona solo se l'audio è già sveglio, cioè se la festa è stata aperta con un tocco («Rivedi la
  festa» in Oggi, «Prova la festa» in Regia) o se si è toccato lo schermo prima. Alla festa che si apre da sola, senza tocchi, resta
  il silenzio di prima. La canzoncina si chiede solo ad audio sveglio: se il tocco sulle candeline è il primo in assoluto e il
  telefono ci mette un attimo a svegliare l'audio, parte appena è sveglio (dal finale in poi) invece di andare persa; a festa chiusa
  non parte più (chi chiude con un tocco un attimo prima dei coriandoli non se la ritrova sopra l'app).
- **Quanto dura la festa**: finché la canzoncina suona resta aperta (prima si chiudeva sei secondi e mezzo dopo l'inizio dei
  coriandoli); finita la musica si chiude da sola. Un tocco («Tocca per entrare») chiude subito, come prima, e la musica sfuma.
  Il limite di sicurezza passa da 20 a 32 secondi, contati da quando la canzoncina parte, e solo se parte. Senza canzoncina i tempi
  sono quelli di prima; con la canzoncina la festa dura al più 19 secondi (15 negli altri telefoni).
- **Che cosa la ferma**: Impostazioni → Suoni spenti (la scheda ora la nomina) e il tasto laterale del silenzioso, come ogni suono
  dell'app; uscire dall'app (l'audio si chiude: al ritorno la festa c'è ancora, la musica no); «Riduci movimento» (scena ferma, niente
  musica). Girando lo schermo la scena si rifà ma la canzoncina non riparte: parte una volta sola per festa.
- **Nel codice**: `FM.suoni.resta()` dice quanti millesimi mancano alla fine di un suono lungo (0 se non sta suonando) e
  `FM.suoni.zitto()` lo fa tacere sfumando; `Torta.stato().festa` dice che il finale è cominciato; in `mostra`, `canta` chiede la
  canzoncina una volta sola e `chiudi` la fa tacere.
- **Prova** `festa_canzone_t.py` (il tempo della scena lo muove la prova, quello della musica è quello vero): niente suono senza un
  tocco; parte al tocco sulle candeline, una volta; la festa resta aperta finché suona, oltre i sei secondi e mezzo e oltre il limite
  di sicurezza, e poi si chiude da sola; non riparte girando lo schermo; un tocco chiude e la musica tace; per gli altri parte al
  finale se l'audio è sveglio, ma non a festa già chiusa da un tocco; tace uscendo dall'app e al ritorno non riparte nemmeno con
  l'audio di nuovo sveglio; niente con i suoni spenti, con «Riduci movimento» e nei fuochi di Natale; con un audio lento a svegliarsi
  (finto: 0,7 secondi) parte appena può. Il silenzio è ascoltato davvero: chiesto a metà canzoncina, 0,7 secondi dopo non si sente niente.
  Infine l'ascolto «coi numeri»: la ricetta resa su un audio fuori linea, con le note riconosciute una per una (sono quelle di
  «Tanti auguri a te»), il volume (non gracchia) e la durata. `festa_scena_t` ora gira coi suoni spenti: nel browser di prova anche un
  tocco finto sveglia l'audio, e con la musica la festa dura di più.
- **Noto e lasciato**: col tasto del silenzioso la musica non si sente ma per l'app sta suonando (da una pagina web non si può
  sapere): la festa resta aperta gli stessi undici secondi, e un tocco la chiude. Le note dell'accompagnamento ribattute sul
  secondo e terzo tempo si indeboliscono un poco a vicenda (come nella canzone della pagina di Natale, da cui viene il timbro).
  Quanto ci mette un iPhone vero a svegliare l'audio al primo tocco (anche con le cuffie senza fili) si vede solo sul telefono.
- **Come provarla sul telefono** (silenzioso tolto, volume su): la prova più vera è la prima: accendere la simulazione in
  Regia → Compleanni → «Prova la festa» (variante «il tuo compleanno»), poi chiudere del tutto l'app di Marco e riaprirla: la festa
  parte da sola e il primo tocco è quello sulle candeline; la canzoncina deve attaccare coi coriandoli. Poi, con la simulazione accesa:
  toccare per spegnere le candeline e ascoltare fino in fondo (la festa si chiude da sola a fine canzone); rifarla e toccare a metà
  canzone (si chiude, la musica sfuma); variante «compleanno di un altro»: la canzoncina parte da sola coi coriandoli. Poi: uscire
  dall'app a metà canzone e rientrare; Impostazioni → Suoni spenti; tasto del silenzioso; «Riduci movimento».

## «📌 In arrivo» e Novità in cima a Oggi (29/12/2026)
Prima il riquadro dei turni diceva solo «apri», i sondaggi da votare non si vedevano e nell'app di Marco mancavano turni e scadenze.
Ora in cima a Oggi, **nelle app di tutti e in quella di Marco**, c'è un riquadro solo, disegnato dal motore (`FM.ui.arrivo(el, vai)`, dove
`vai(dove)` apre una pagina dell'app o un modulo). Se non c'è niente di vicino, il riquadro non c'è.
- **Che cosa mostra** (`righeArrivo`), dalla più vicina, al massimo tre righe; il resto dietro «Altre N cose ▾», che tornando in Oggi
  si richiude. Conta l'ora: il turno delle 8 sta sopra la cena delle 20. Una scadenza senza un'ora sta in testa al suo giorno:
  1. la prossima **data** dei moduli che ne hanno, entro 14 giorni, e tutte quelle di oggi e di domani (`date()` del modulo). Un periodo lungo
     si vede prima che cominci e per tutto il primo giorno («da oggi, fino a …»), poi quando sta per finire;
  2. gli **inviti** senza risposta entro 14 giorni, con «✓ Ci sono / ? Forse / ✗ No»: quei tasti stanno qui e in nessun altro posto della
     pagina. I propri solo oggi e domani: a chi ha appena proposto non si chiede subito;
  3. i **sondaggi** aperti senza il proprio voto (più d'uno: una riga sola). Dopo 7 giorni si chiudono da soli, come in chat. Il tocco apre
     la chat su quel sondaggio;
  4. il **turno** di oggi, finché non è finito, o quello di domani. Il riposo non è una cosa in arrivo: si legge solo accanto al turno di oggi.
     Nell'app di Marco il tocco apre i suoi turni, anche se l'ultima volta guardava quelli di un altro.
- **Doppio tocco**: dopo una risposta le righe salgono e sotto il dito c'è già un altro invito; il secondo colpo dello stesso tocco si ignora
  (`guardiaTocchi`, la stessa dei moduli). Vale anche per i tasti che aprono un'altra pagina o il tavolo di Carte: basta scriverci `data-apre`.
- Un modulo che si rompe non porta via le righe degli altri.
- **Le novità**: sotto, una riga «🔔 Semestre: 1 novità ›» per ogni sezione che ha la scheda Novità (`"novita": true` nel catalogo) e notizie
  degli ultimi 7 giorni non ancora guardate. Il tocco apre la sezione su quella scheda, che le tiene tutte aperte. La riga sparisce quando
  la prima «Nuova» è stata sullo schermo, arrivandoci dal tocco o scorrendo.
- **Per chi**: ognuno vede solo quello dei suoi moduli; Marco quello dei moduli dati ad almeno una persona. I moduli stanno in
  `catalogo.json` con `"date": true` e `"novita": true`.
- **Rete**: niente di nuovo ad app chiusa. Con Oggi aperta, al più una volta al minuto si guarda se manca un modulo con le date o quello
  delle novità (dal nostro sito); il file delle novità si legge ogni 3 ore, e se manca si riprova dopo 10 minuti.
- **Dati salvati**: niente nello spazio di famiglia. Sul telefono una voce in più, `fm-novita-viste` (quali novità sono già state guardate):
  chi ha due apparecchi le vede su tutti e due.
- **Prove**: `in_arrivo_t` (turni, inviti, sondaggi), `in_arrivo_date_t` (le date, giorno per giorno), `in_arrivo_novita_t`,
  `in_arrivo_schermi_t` (tre righe, tutti gli schermi, chiaro e scuro); i pezzi comuni sono in `arrivo.py`.
- **Come provarla sul telefono**: segnare un turno per domani e tornare in Oggi; proporre una cena da un altro telefono e rispondere da
  Oggi (la riga sparisce); fare un sondaggio e toccarne la riga; con Semestre o Ingegneria accesi, toccare «1 novità» e tornare in Oggi.
