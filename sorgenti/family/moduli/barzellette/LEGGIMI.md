# 😂 Libro delle barzellette

Ampliamento della sezione ⭐ angolo: barzellette per bambini, da leggere sul telefono.

## Che cosa fa
- **La barzelletta di oggi**: una al giorno, scelta dalla data (stesso giorno = stessa barzelletta; non si ripete finché non sono passate tutte).
- **Il libro**: una barzelletta per pagina, scritta grande. La risposta è coperta e compare con «Tocca per la risposta» (un tocco sul foglio o sul tasto). Si sfoglia con «‹ Indietro» / «Avanti ›» o scorrendo col dito; in basso il numero di pagina («12 di 320»).
- **L'indice**: il tasto «📖 Indice» sopra il foglio apre l'indice del libro, una griglia con tutti i capitoli (icona, nome, numero di barzellette) più «📚 Tutte» (una per capitolo a turno) e «⭐ Preferite». Tre colonne dai 360 punti di larghezza, due sui telefoni più stretti; scelto un capitolo si torna al foglio.
- **Capitoli** (471 testi, almeno 15 per capitolo; in più rispetto all'elenco: 😜 Pierino e 🩺 Dal dottore, i due generi più presenti nelle raccolte in rete per bambini, con testi riscritti per questo libro): 🤭 Colmi, 🔍 Indovinelli, 🎵 In rima (indovinelli in rima), 🤔 Tranelli (domande a tranello), 🐾 Animali, 🎒 Scuola, 🏠 In famiglia (botta e risposta con mamma, papà e nonni), 🍝 A tavola, ⚽ Sport, ⛄ Inverno e Natale, 🚀 Spazio e scienza, 🔢 Numeri e lettere, 🧊 Freddure, 🚪 Toc toc, 🗣️ Scioglilingua (senza risposta: sotto compare «Prova a dirlo 3 volte di fila, veloce!»).
- **☆ / ⭐** mette o toglie dalle preferite, **🎲 A caso** apre una pagina a sorte, **📣 Raccontala alla famiglia** (dopo una conferma) manda domanda e risposta nella chat di famiglia.
- Nei riquadri di «Oggi» compare l'inizio della barzelletta del giorno (`riassunto()`).

## Dati
I testi stanno nel codice. Con `FM.salvaModulo` si salva **solo** `pref`: l'elenco delle preferite (chiavi stabili ricavate dal
testo, non numeri di pagina). Il segnalibro (categoria e barzelletta a cui si era arrivati) resta sul telefono (`localStorage`,
chiave `fm-barz-seg-<lettera>`), così sfogliare non fa partire una sincronizzazione a ogni pagina. Nient'altro: nessun nome,
nessun dato personale.

## Aggiungere barzellette
In `modulo.js`, dentro `TESTI`, aggiungi una riga in fondo al capitolo giusto:

```js
["Domanda o prima parte", "Risposta o finale"],   // con la risposta coperta
["Battuta tutta intera, senza risposta separata"], // senza risposta
toc("Nome", "Finale del toc toc"),                 // solo in toctoc
```

Regole: adatte a una bambina di 10 anni (gentili, niente volgarità, paura, prese in giro o stereotipi), non più di 260 caratteri, nessun doppione e nessuna risposta già usata in un'altra barzelletta (la prova li cerca). Il gioco di parole deve funzionare in italiano: rileggilo ad alta voce. Per andare a capo dentro un testo si usa `\n`. Cambiare il testo di una barzelletta cambia la sua chiave: chi l'aveva tra le preferite la perde. Poi `python3 sorgenti/family/pubblica.py` e `python3 sorgenti/prove/barzellette_t.py`.

## Aggiungere un capitolo
1. In `TESTI` aggiungi una chiave nuova (lettere minuscole, es. `musica`) con almeno 15 testi.
2. In `CAPITOLI` aggiungi `{ id: "musica", nome: "Musica", icona: "🎶" }` nel punto dell'indice in cui deve comparire. Facoltativi: `riga` (il nome con `\u00AD` dove può andare a capo, per i nomi lunghi di una parola sola) e `sfida` (la riga che compare sotto i testi senza risposta, come negli scioglilingua).

L'id del capitolo fa parte della chiave delle preferite: non rinominare un capitolo e non spostare un testo da un capitolo all'altro, altrimenti chi l'aveva tra le preferite lo perde.

## Da dove vengono i testi
Sono giochi di parole della tradizione orale italiana (colmi, indovinelli, freddure, domande a tranello e scioglilingua che si raccontano a scuola) e testi originali scritti per questo libro (tutti gli indovinelli in rima e gli ultimi tre scioglilingua, fra gli altri). Nessuna raccolta copiata, nessun personaggio protetto di cartoni, film o marchi.

## Ordine nei capitoli
Dentro ogni capitolo i testi sono **mescolati** (generi, vecchi e nuovi insieme) con un ordine fisso che dipende solo dalla chiave
di ogni testo (`posto(chiave)`): aggiungerne altri in fondo all'elenco non rimescola quelli che c'erano, i nuovi si infilano in
mezzo. `FM.moduli.barzellette.ordine(capitolo)` dà l'ordine in pagina. «Tutte» pesca a turno da ogni capitolo, già mescolato.
I testi aggiunti dopo aver guardato le raccolte in rete (generi e battute della tradizione) sono riscritti: nessuno è copiato.

## Tasti in cima alla pagina
`tasti()` dà i quattro tasti animati (di oggi, indice con il numero dei capitoli, a caso con il totale, preferite con il numero
delle stelle); `azione(nome)` fa la cosa: `oggi`, `indice`, `caso`, `preferite`.

## Quarto giro (9/12/2026, sera): 647 testi in 19 capitoli
Dopo una ricerca in rete su colmi, freddure e battute per bambini (per vedere i generi e i meccanismi: modi di dire presi alla lettera,
«che differenza c'è», «sai perché») sono stati aggiunti 176 testi, tutti scritti o riscritti da noi (nessuna raccolta copiata, nessun
personaggio protetto): 40 colmi, 35 «Battute spiritose» (capitolo nuovo, 💬), 48 «Domande buffe» (capitolo nuovo, ❓: «che differenza
c'è tra…» e «perché…»), e altri per Animali, Scuola, A tavola, Freddure, Inverno e Natale. Prima di inserirli si scartano quelli già
presenti (stessa domanda o stessa risposta): 27 scartati. I capitoli nuovi sono due e non tre perché l'indice, con Tutte e Preferite,
deve restare di 21 voci (sette righe): a 375×667 si vede tutto senza scorrere.
Nell'app di Marco la voce «😂 Barzellette» sta anche nel menu laterale (gli ampliamenti «in evidenza» delle sezioni che vede) e apre
direttamente il libro.


## Il libro rifatto (10/12/2026): solo classiche, sei capitoli

Dopo la lettura delle prime 50 pagine (ne erano valide una decina) il libro è stato rifatto. **Vale questo paragrafo, non quelli sopra
dove dicono altro** (numeri, capitoli, testi riscritti).

- **Che cosa c'è**: 241 testi in sei capitoli: 🤭 Colmi, 🧊 Freddure, 😜 Pierino e la scuola, 😂 Storielle (dottore, cameriere e simili),
  🔍 Indovinelli e tranelli, 🗣️ Scioglilingua.
- **Che cosa è stato tolto**: tutte le prime 50 pagine di «Tutte»; i testi inventati o riscritti (i capitoli In rima, Toc toc,
  Battute spiritose, Domande buffe per intero; quasi tutto di Inverno, Spazio, A tavola, Sport, Numeri); i capitoli per argomento,
  i cui testi buoni sono passati nei sei capitoli per genere.
- **La regola dei testi**: solo classiche della tradizione orale italiana, **scritte come si raccontano** («Non capire un tubo»,
  «Perdere il treno per un pelo», «Un signore entra in un caffè. Splash!»). Niente riscritture: se si cambiano le parole la battuta
  non viene. Niente testi inventati per fare numero. Niente copiato da libri o siti: le raccolte sono protette anche citando la fonte
  (alcune lo scrivono espressamente). Niente filastrocche o scioglilingua d'autore (per esempio quelli di poeti del Novecento).
- **I rimandi** (`FONTI`, in fondo all'indice, chiusi): Focus Junior (barzellette corte, freddure) e Wikiquote (scioglilingua toscani).
  Sono solo collegamenti: si aprono fuori dall'app e i testi restano dei loro editori.
- **Preferite e segnalibro**: le chiavi dei testi tolti o spostati non valgono più (le preferite vecchie spariscono da sole, il
  segnalibro riparte da «Tutte»). L'app non era ancora stata consegnata.
- **Per aggiungerne**: una riga in `TESTI`, nel capitolo giusto, solo se è una classica che si conosce a memoria nella sua forma.

## L'elenco dei siti, con i collegamenti diretti (10/12/2026)

Sotto il libro c'è sempre in vista la scheda «🔗 Altre barzellette: i siti» (`#bzSiti`, `sitiHtml()`): undici collegamenti diretti,
divisi per genere (Colmi, Freddure e battute, Pierino, Indovinelli, Scioglilingua), a Focus Junior, Nostrofiglio e Wikiquote. Un
tocco apre il sito fuori dall'app. Dall'indice ci si arriva con «Vai ai siti». Gli indirizzi stanno in `FONTI` (`g` genere, `n` nome,
`u` indirizzo): sono pagine trovate e controllate il 10/12/2026; per aggiungerne basta una riga. Restano solo collegamenti: nessun
testo copiato. Questo sostituisce i tre rimandi «chiusi» in fondo all'indice descritti sopra.

## Due capitoli dai libri antichi, di pubblico dominio (10/12/2026)

- **🖌️ Leonardo** (18, gli enigmi): le «Profezie» di Leonardo da Vinci, indovinelli scritti come profezie. Il testo tra virgolette è
  il suo, con la grafia di allora; la risposta (la soluzione, spiegata) è nostra.
- **👑 Bertoldo e il Re** (16): domande del Re e risposte di Bertoldo, da Giulio Cesare Croce, «Le sottilissime astuzie di Bertoldo»
  (1606), «Ragionamento fra il Re e Bertoldo».
- **Uno scioglilingua toscano** («Pietro Paolo pittore…») raccolto da Idelfonso Nieri, «Vita infantile e puerile lucchese» (1900), letto su
  Wikiquote.
- Sono testi di autori morti da più di settant'anni: pubblico dominio. Trascritti il 10/12/2026 dalle edizioni Liber Liber («diritti d'autore:
  no»), scegliendo solo quelli adatti a una bambina (lasciati fuori quelli che parlano di morte, debiti, vino finito, bestemmie).
  Da ricontrollare sull'originale se una parola sembra strana: la trascrizione è passata da uno strumento di lettura automatica.
- Il capitolo può avere una `nota` (in `CAPITOLI`): compare sotto ogni testo (`.bz-fonte`). Nell'elenco dei siti c'è il gruppo «Dai libri
  antichi (pubblico dominio)» con Wikisource e i due libri.
- In tutto: 276 testi in otto capitoli.

## 13/12/2026: via Leonardo e Bertoldo, arriva «Sul palco»; il libro si rimescola a ogni apertura

- I capitoli di Leonardo da Vinci e di Bertoldo sono **archiviati** in `ARCHIVIO.md` (testi, righe di `CAPITOLI` e fonti), fuori
  dall'app. Al loro posto **🎤 Sul palco**: 18 classiche della tradizione orale (al bar, dal dottore, dal vigile, in famiglia),
  del genere reso celebre dai grandi barzellettieri della tv; raccontate come si dicono a voce, non copiate dai loro libri.
  Nell'elenco dei siti, al posto dei libri antichi, «I grandi barzellettieri» (Gino Bramieri e Walter Chiari su Wikipedia).
- **A ogni apertura** del libro (`FM.aperture()`, il contatore del motore: un ridisegno dopo un salvataggio non conta) ogni capitolo
  è mescolato a caso e le barzellette lette di recente su questo telefono (`fm-barz-visti-<lettera>`, fino al 70% del libro) vanno
  in fondo, dalla più vecchia: si comincia sempre da quelle non lette e la sequenza non si ripete. «Tutte» alterna i capitoli in
  ordine sempre diverso; «🎲 A caso» pesca tra le meno lette. Il segnalibro tiene il capitolo, non più la pagina.

## 17/12/2026: le raccolte di casa, con un catalogo e senza doppioni

Nove raccolte in PDF date dalla famiglia (11.490 voci: colmi e freddure, barzellette con spiegazione, antologie, battute «alla
maniera» di attori e comici) sono entrate nel libro, attraverso un **catalogo** in `catalogo/`:

- `estrai.py` legge i PDF (che non stanno nella repository) e scrive `grezzo.json`: per ogni raccolta le voci con numero, testo,
  spiegazione e sezione. Si rifà solo se arrivano raccolte nuove: `python3 estrai.py <cartella dei PDF> [chiavi…]`.
- `costruisci.py` (si rilancia quando si vuole, due secondi) scrive `catalogo.jsonl` (una riga per voce: raccolta, numero, testo,
  sezione, capitolo del libro, «stile» per quelle alla maniera di un comico, età, domanda e risposta, e lo **stato**: «nel libro»,
  «doppione» con l'id di quella tenuta, «escluso» con il motivo), `RIEPILOGO.md` (i numeri) e `../testi.json` (i testi del libro).
- **Doppioni**: prima vincono le classiche già scritte in `modulo.js`, poi le raccolte nell'ordine di `RACCOLTE`. È doppione lo stesso
  testo, la stessa battuta finale con un'altra domanda, o un testo quasi uguale (stesse parole piene per almeno il 60%; il 40% tra le
  battute «alla maniera di», rifatte tante volte sulla stessa traccia). Lo stesso colmo con un'altra risposta invece resta: è un'altra
  barzelletta (per questo la chiave delle preferite di questi testi comprende anche la risposta).
- **Escluse dal libro** (restano nel catalogo): le barzellette sui carabinieri e quelle su Francesco Totti (due sezioni della «Grande
  antologia»), quelle non adatte a un bambino di 10 anni (alcol, morte e violenza, coppia, religione, prese in giro, stereotipi, debiti,
  diete: `GRANDI`), quelle che nominano una persona vera, quelle fatte con lo stampino (lo stesso pezzo di frase in 6 o più voci della
  stessa raccolta) e quelle oltre i 260 caratteri.
- **Capitoli**: dalla sezione della raccolta (`SEZIONI`) o, per la Collezione che non ne ha, dalle parole del testo (`PAROLE`). Ai sette
  di prima se ne aggiungono nove: 💬 Battute e cartelli, 🏠 In famiglia, 🐾 Animali, 🩺 Dal dottore, 💼 Al lavoro, 📱 Tecnologia,
  ⚽ Sport e viaggi, 🎄 Fiabe e feste, 🎭 Come i comici (con una nota: sono battute scritte alla maniera dei comici, non loro; il nome
  del comico resta solo nel catalogo). Sedici capitoli, più Tutte e Preferite.
- **Domanda e risposta**: le domande («Qual è il colmo…?», «Cosa dice…?», «Perché…?») si dividono al primo punto interrogativo; dialoghi
  e storielle all'ultima battuta, così anche lì la conclusione resta coperta. Le voci del «Dizionario spiritoso» alla parola.
- **Spiegazione**: quando la raccolta la dà, compare sotto la risposta scoperta («💡 …», `.bz-sp`). Non per le battute «alla maniera
  di» (parlano del comico) né quando è scritta male (fatta con lo stampino).
- **La seconda selezione** (17/12/2026, sera): a ogni voce rimasta un **voto** (`voto()`): la raccolta (le più curate 3, la Collezione
  2, le «Barzellette con spiegazioni» e gli attori 1-2, i comici contemporanei esclusi del tutto), +2 se la spiegazione dice che c'è un
  gioco di parole o un modo di dire, +1 se c'è una battuta finale breve da scoprire, −1 se non c'è, −1/−2 se il testo è lungo. Nel libro
  solo da 3 in su (`SOGLIA`); lo stesso colmo al massimo con due risposte; «🎭 Come i comici» solo le 150 più brevi tra le buone. Le
  altre restano nel catalogo con stato «scartata» e il motivo. Restano 3.263 testi delle raccolte, più le 260 classiche, in 9 volumi.
- Le battute di una frase sola si dividono ai due punti («Sono a un bivio: | Divano o poltrona.») o prima di «perché»
  («Il pomodoro non dorme… | …perché l'insalata russa»): anche lì c'è qualcosa da scoprire.
- **A volumi, scaricati mentre si legge**: i testi scelti sono divisi in volumi da 400 (`VOLUME`). In ogni capitolo prima quelli col
  voto più alto, e i capitoli intrecciati in proporzione: ogni volume ha un po' di tutto e il primo ha i migliori. `testi.json` (il
  primo volume, con i numeri del libro intero: `volumi`, `totale`, `per_capitolo`) e `testi-2.json`… sono pubblicati come
  `family/moduli/barzellette-testi.json`, `-testi-2.json`… (da `pubblica.py`). Circa 50 kB l'uno.
- **Nel libro**: il primo volume si chiede appena arriva il modulo e la pagina lo aspetta al massimo 4 secondi («📖 Apro il libro…»).
  Gli altri, uno alla volta, quando nel capitolo aperto restano meno di 15 pagine da leggere (`serveAltro()`), o quando nelle
  Preferite c'è una barzelletta di un volume non ancora scaricato: arrivano in coda ai capitoli, mescolati, senza cambiare la pagina
  in vista (cresce solo «12 di 140»). L'indice dice quante ne arriveranno ancora. Le preferite dei volumi non scaricati non si perdono
  (si ripuliscono solo a libro completo); le «lette di recente» si contano sul libro intero. Se un volume non arriva si riprova dopo
  30 secondi. Senza rete vale l'ultima copia salvata dal service worker.
- **La barzelletta del giorno** si sceglie tra le classiche e il primo volume (così non cambia mentre arrivano gli altri), mai tra
  quelle «come i comici».
- Per correggerne una: si cambia la regola o la voce in `grezzo.json` e si rilancia `costruisci.py`; poi `pubblica.py`.

## 18/12/2026: libro alleggerito ancora, e le 200 «nello stile di Gigi Proietti»

**Vale questo paragrafo dove quelli sopra dicono altri numeri.**
- **Nuova raccolta** (`proietti` in `estrai.py` e in `RACCOLTE`, la prima): 200 battute originali «nello stile di» Gigi Proietti (non sono
  sue citazioni), chieste dalla famiglia. Entrano tutte nel capitolo 🎭 Come i comici: niente filtri d'età né limite delle 150, tolti solo
  gli eventuali doppioni (nessuno). Come per le altre «alla maniera di», la spiegazione resta nel catalogo e non compare nel libro.
- **Selezione più stretta**: `SOGLIA` da 3 a 5. Restano le voci col gioco di parole spiegato e la battuta finale breve. Perché nessun
  capitolo resti vuoto, sotto i 25 testi (`MIN_CAP`) si ripescano le migliori tra le scartate (voto da 3, raccolte più curate).
- **Numeri**: 1.215 testi delle raccolte (erano 3.263) più le 260 classiche: 1.475 in tutto. Volumi da 250 (`VOLUME`, erano 400): cinque
  file da 25–35 kB l'uno (prima nove da circa 50 kB); all'apertura se ne scarica uno solo.
- Chi aveva tra le preferite una barzelletta tolta dal libro la perde dalle preferite (succede solo a libro scaricato per intero).
