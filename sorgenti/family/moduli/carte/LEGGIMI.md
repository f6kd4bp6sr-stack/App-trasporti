# 🃏 Carte

Sezione 🗓️ **Per me** dell'ingresso C (`"solo": ["c"]`), con il tasto nella barra in basso: il segnapunti per le partite a carte
collezionabili in casa, **da 2 a 4 giocatori**, con un solo telefono al centro del tavolo.

## Modi
- **Classica**: 20 punti vita. **Commander**: 40 punti vita, danno da ogni comandante avversario, sconfitta a 21 dallo stesso.
- **Di casa**: punti vita di partenza, limite del veleno e del danno da comandante scelti da chi gioca (0 = non si usa).

## Il tavolo (a tutto schermo)
Un riquadro per giocatore, quelli sopra girati di 180°: a due uno sopra e uno sotto; a tre due sopra e uno largo sotto; a quattro 2×2.
Tocco a destra +1, a sinistra −1; il tasto dei segnalini apre ±5, veleno e danno dai comandanti (che toglie anche vita).
Sconfitta automatica (vita a 0, veleno al limite, 21 da un comandante) con «Non era così»; quando resta un giocatore: «Vince…» e
«Segna nella serata». In mezzo: dadi (da venti, da sei, due dadi, moneta, chi comincia), annulla l'ultimo tocco, turno (salta gli sconfitti), menu.
Lo schermo resta acceso dove il telefono lo permette (Wake Lock).

## Pagina
In cima «Come l'ultima volta» (dal 29/12/2026): un tocco e riparte con lo stesso modo, gli stessi giocatori e i loro mazzi (`ultima()`); c'è
solo se si è già giocato e non c'è una partita in corso (lì c'è «Riprendi»). Anche il modulo si riapre com'era l'ultima partita **cominciata**:
prima ripartiva sempre da Classica, e da quattro giocatori anche dopo una partita in due.
Nuova partita (modo, quanti, nomi ed elemento di ognuno), serata (vittorie di oggi) e storico (ultime 40; la pagina elenca le ultime 12, serata
per serata, dalle 6 del mattino alle 6: `ultimeHtml()`), regole in breve (il turno, le parole chiave, i numeri da ricordare: testi scritti da noi) e **regole di casa** (elenco che si scrive, cambia e toglie).
In cima i quattro tasti animati: `tasti()` e `azione()` (gioca/riprendi, serata, regole, di casa).

## Grafica
Richiama il gioco senza copiarlo: cinque elementi nostri (sole, onda, ombra, fiamma, foglia) disegnati qui, cornici «da carta»,
numeri con le grazie. **Niente** logo, simboli di mana, immagini o testi ufficiali: sono di chi pubblica il gioco.

## Dati
- Nei dati propri (cifrati, sincronizzati): `regole`, `pers` (numeri del modo di casa), `giocatori` (nomi, elementi e mazzi, sempre quattro), `storico`,
  `modo` e `n` (il modo e il numero dell'ultima partita cominciata, dal 29/12/2026: a chi ha giocato prima li dà la partita rimasta aperta o, se non c'è, l'ultima segnata).
- Sul telefono (`localStorage`, `fm-carte-partita-<lettera>`): la partita in corso, così un tocco non fa partire una sincronizzazione.

Prove: `sorgenti/prove/carte_t.py`, `sorgenti/prove/carte_ultima_t.py`.

## Verifica delle regole (9/12/2026)
I riassunti (`TURNO`, `PAROLE`, `FORMATI`, `CASI`) e i numeri del segnapunti sono stati riletti da un verificatore indipendente sulle
regole ufficiali in vigore (Comprehensive Rules del 6/11/2026, pagine italiane dei formati, glossario italiano delle parole chiave).
Corretti: mulligan (in tre o quattro il primo non conta), Commander (terre base ripetibili), tassa del comandante (cresce di 2 a ogni
rilancio); precisati: nomi stampati sulle carte (STAP, acquisizione, fase finale, TAPpare), debolezza da evocazione, egida, travolgere,
doppio attacco, indistruttibile; aggiunti: «Casi che capitano spesso» e la partita patta nel segnapunti.
Confermati: 20 e 40 punti vita, 21 danni dallo stesso comandante, 10 segnalini veleno, 60 carte e 4 copie, 100 carte in Commander.
Da ricontrollare se il gioco cambia le regole: i testi sono nostri, le fonti ufficiali restano quelle del gioco.

## Grafica delle schede
Cornice dorata, fondo dell'elemento con trama, effetti dell'elemento (braci, bolle, foglie, scintille, stelle: solo trasformazioni CSS,
fermi con «Riduci movimento»), anello della vita intorno al numero (rosso sotto un quarto), targhetta con il simbolo, timbro
«Sconfitto», trofeo con i raggi. Il tavolo si costruisce una volta: a ogni tocco si riscrive solo `.cg-in`, così gli effetti non ripartono.

Tavolo a tutto schermo: margini di 2–3 px e cornice sottile. Ogni scheda è un «contenitore» (`container-type:size`): medaglione
e numero si misurano sulla scheda (unità `cqw`/`cqh`), quindi riempiono lo spazio a 2, 3 e 4 giocatori; sotto i 260 px di
larghezza i segnalini si stringono (`@container`). Numeri con cifre allineate (`lining-nums`: su iPhone Georgia le dava «ballerine»),
tre cifre più piccole (classe `tre`), tacche nell'anello, lustro che passa (`.cg-lu`). Dove `cq` non c'è valgono le misure in `vmin`.

## I dadi di vetro
Il lancio copre tutto lo schermo (`.cg-dadi`, una tela `canvas` sopra il tavolo sfocato). I dadi sono solidi veri calcolati qui
(venti facce, cubo, moneta: `solido()`), girati con una matrice e ridisegnati a ogni fotogramma (`disCorpo()`): facce trasparenti
con la tinta dell'elemento di chi è di turno, numeri che si leggono anche da dietro, riflessi che scattano quando una faccia
guarda la luce, scia in volo, ombra e macchia di luce colorata sul tavolo. Partono piccoli (raggio 12,5% del lato corto), rimbalzano
per lo schermo e si fermano al centro grandi (31%), con la faccia del risultato accesa d'oro verso chi guarda; poi dondolano piano.
Il risultato si decide prima (`tira()`), il lancio lo fa solo vedere; sotto compare in grande, con «Rilancia», «Altro tiro», «Fatto».
Un tocco durante il volo porta subito al risultato. Il dado da sei ha i puntini (un 6 capovolto non sembra un 9); sul dado da venti
6 e 9 hanno il punto. Con «Riduci movimento» niente volo né dondolio. Nessuna immagine e nessuna libreria.

## La statistica di fine partita
Ogni tocco finisce in `P.ev` (`[millisecondi, turno, giocatore, tipo, quanto, da chi]`, al massimo 1500; «annulla» lo toglie).
`statistica()` rilegge i tocchi dall'inizio: danni e cure (i tocchi vicini — stesso giocatore, stesso turno, meno di tre secondi —
sono un colpo solo, così una correzione non conta), colpo più grosso, veleno, danni dai comandanti dati e presi, turno e motivo
della caduta, ordine di arrivo, premi. Sul foglio della vittoria: grafico dei punti vita (linea a gradini, una a testa) e due premi;
«Tutti i numeri» apre la tabella completa; dal menu «Statistica fin qui» durante la partita. Nello storico ogni partita tiene
`s` (per giocatore: vita finale, danni, cure, colpo, turno della caduta) e `tc` (tocchi); la pagina mostra «Statistiche»: giocate,
vinte e percentuale per nome, medie, partita più lunga, colpo più grosso.

## Seconda verifica delle regole (9/12/2026, pomeriggio)
Ricontrollato sulla pagina ufficiale del formato Commander e sulla pagina delle regole: Comprehensive Rules ancora del 6/11/2026;
confermati 40 punti vita, 100 carte in copia singola (terre base a parte), tassa di 2 per ogni lancio precedente dalla zona di
comando, 21 danni da combattimento dallo stesso comandante (contati anche se cambia zona o controllore), ritorno in zona di comando
da mano, mazzo, cimitero, esilio. Nessuna correzione ai testi. Un articolo che parla di tassa a 3 e 31,5 danni è satira dichiarata.
Il 14/12/2026 è annunciato un aggiornamento di Commander (carte bandite e fasce): da ricontrollare quel giorno.
Limite noto del segnapunti: un solo contatore di danno da comandante per avversario (chi gioca con due comandanti li somma a mano).

## I suoni (dal 9/12/2026, sera)
Creati da `FM.suoni` (in `motore.js`, Web Audio: nessun file). Aprendo la sezione: `carte` (carte mescolate e un accordo che sale,
motivo nostro: i suoni e le musiche ufficiali del gioco non si possono usare). Cominciando una partita: `mescola`.
Dadi: `dado-lancio` alla partenza; la caduta di ogni dado è decisa prima (`B.U`: quando tocca il tavolo, dove, con che forza —
salti sempre più bassi e più vicini, come una pallina) e a ogni tocco parte `dado-urto` con la forza (da quanto in alto cade) e la
posizione a sinistra o a destra, più un anello che si allarga sul tavolo; la moneta ha il suono metallico e alla fine gira su sé
stessa; `dado-fermo` quando si apre il risultato (con uno scintillio se esce 20). Si spengono da Impostazioni.

## Le regole che cambiano
`REG` tiene la data del testo ufficiale in vigore (`testo`), quella dell'ultimo controllo (`controllo`) e i prossimi aggiornamenti
attesi (`prossime`: data e che cosa). `NOVITA` è l'elenco delle novità, la più recente in cima: `id` (lettere minuscole e cifre),
`dal`, titolo `t`, sintesi `s`, spiegazione `x` e, se si può scegliere, le due maniere `n` (nuova o ufficiale) e `v` (vecchia o di
casa). Testi nostri, mai copiati. La pagina mostra: le date in testa alle regole (con un avviso se una data attesa è passata e qui
non si è ancora ricontrollato), la sezione apri e chiudi «Nuove regole dal …» con tutte le novità, e in cima — finché non si è
scelto — «Regole cambiate: scegliete come giocare». Le stesse novità compaiono sul tavolo quando comincia una partita («Decidiamo
dopo» fa giocare lo stesso). Le scelte stanno nei dati propri (`scelte`: `n` o `v` per id); quelle «alla vecchia» compaiono tra le
regole di casa e nel menu della partita.

**Dove stanno i dati.** In `regole.json` (qui accanto), pubblicato da `pubblica.py` come `family/moduli/carte-regole.json`: `testo`,
`controllo`, `prossime` e `novita`. Il modulo ne tiene una copia dentro (per quando non c'è rete), ma all'apertura legge il file
(al massimo ogni 6 ore) e lo usa se il suo `controllo` non è più vecchio; lo ricorda sul telefono (`fm-carte-regole`). Tutto viene
ripulito e mostrato come testo; una voce scritta male si scarta.

**Per aggiornare** (lo fa il controllo periodico, ogni settimana): guardare la data del testo sulla pagina ufficiale delle regole e
gli annunci del formato Commander. Sempre: mettere in `controllo` la data di oggi e togliere da `prossime` le date ormai controllate.
Se c'è una data nuova: leggere il bollettino, aggiungere in cima a `novita` solo i cambi che toccano il gioco in casa (per le sole
carte nuove basta una voce senza `n`/`v`), con parole nostre. Si cambiano **tutti e due** i file, uguali
(`sorgenti/family/moduli/carte/regole.json` e `family/moduli/carte-regole.json`), poi
`python3 sorgenti/family/moduli/carte/verifica_regole.py <i due file>` deve dire ✅. Non serve ricostruire l'app né rifare le prove:
il codice non cambia. Se invece cambia un numero o una regola di TURNO/PAROLE/FORMATI/CASI (dentro `modulo.js`), quello non si tocca
in automatico: lo si segnala e lo si fa a mano con `sh sorgenti/controlla.sh`.

## A che cosa serve, e le aggiunte del 9/12/2026 (notte)

Il modulo fa **tre cose sole**: tiene i punti, lancia i dadi, fa consultare il regolamento. Le carte e i mazzi sono quelli veri,
sul tavolo (lo dice la prima riga di «Nuova partita»).

- **Il caso dei dadi**: `caso(n)` usa il generatore del sistema (`crypto.getRandomValues`) e scarta i valori fuori misura, così
  ogni faccia ha esattamente la stessa probabilità (niente resto della divisione). Vale per d20, d6, due dadi, moneta, «chi
  comincia» e per il primo di mano. La prova tira 24.000 volte ogni tipo e controlla: chi-quadro sulle facce, indipendenza tra un
  tiro e il seguente, somme dei due dadi, e che la faccia mostrata sia il numero estratto. L'animazione non decide niente: il
  risultato è estratto prima.
- **Il nome del mazzo** (facoltativo, 18 lettere): campo `m` del giocatore; compare sulla scheda, nelle ultime partite e in una
  tabella «mazzi» della statistica.
- **La ricerca nel regolamento**: campo `[data-cerca]` nella pagina e nel foglio «📖 Regolamento» del menu del tavolo. Cerca in
  turno, parole chiave, numeri, casi frequenti, abitudini del tavolo, regole cambiate e regole di casa; senza accenti, tutte le
  parole scritte devono esserci; la parola trovata è in evidenza.
- **Le abitudini del tavolo** (`USI`, 16 voci in quattro momenti: prima, durante, sempre, in tre o quattro): ricerca fatta il
  9/12/2026 sul regolamento ufficiale del 6/11/2026, sulle norme di torneo del 27/2/2026 e su guide dei giocatori; testi nostri.
  `tipo: "regola"` (3 voci) vuol dire che è scritto nel regolamento; le altre sono usi, e in casa decide il tavolo. Le cinque di
  «prima» stanno anche in cima a «Nuova partita». La stessa verifica ha confermato tutti i numeri dell'app e ha portato due
  precisazioni: travolgere vale anche attaccando una battaglia; a coppie (Gigante a Due Teste) la squadra che comincia non pesca.
- **Le creature** (`CREA`, tra i segni `/*CREATURE*/`): grifone (Sole), serpente marino (Onda), pipistrello (Ombra), drago
  (Fiamma), cervo (Foglia). Disegni nostri, solo tracciati in `currentColor`, per `viewBox 0 0 200 200`. Stanno nel medaglione
  dietro al numero (`.cg-cr`), in filigrana sulla scheda (`.cg-em`) e nella fascia in cima alla pagina. I simboli piccoli
  (sole, onda…) restano accanto al nome e nella scelta dell'elemento.
- **Gli sfondi delle schede**: uno per elemento (`.cg-p[data-el=…]`): raggi, onde, cielo stellato, brace, luce tra i rami. Solo
  sfumature CSS, nessuna immagine.
- **Dadi di vetro**: prima di aprirsi il dado dondola tre volte; a ogni urto riceve una spinta di rotazione su un asse a caso e
  fa una scintilla; i suoni `dado-lancio`, `dado-urto`, `dado-fermo` sono vetro su legno (un ticchettio acuto, parziali alte, un
  colpo sordo sotto), più forti e doppi negli urti forti.

## Le creature si muovono (10/12/2026)

In sottofondo ogni creatura ha il suo passo (`--mv`, `--mt` per elemento): il grifone resta in volo (`cgVolo`), il serpente ondeggia
(`cgOnda`), il pipistrello batte le ali (`cgBatte`), il drago respira (`cgFiato`), il cervo si piega al vento (`cgVento`). Si muovono
sia la filigrana (`.cg-em`) sia la creatura nel medaglione (`.cg-cr`), sfasate tra una scheda e l'altra (`--k`). A un colpo la
creatura sussulta (`cr-meno`, `cgSussulto`), a una cura si gonfia (`cr-piu`, `cgGonfia`), poi torna al suo passo; chi è fuori gioco
si accascia. Solo `translate`, `rotate`, `scale` (niente ridisegni); ferme con «Riduci movimento».

**Tavolo a tutto schermo (10/12/2026).** Le schede arrivano ai bordi del telefono, anche sotto l'ora e la barretta di iPhone: è il
contenuto (nome, medaglione, segnalini) a tenersi nella parte libera, con lo stesso margine sopra e sotto (`--so`, dal più grande tra
`--st` e `--sb`: gli spazi sicuri, che nelle prove si forzano sul `.cg`), così chi gioca di fronte vede la stessa scheda. Gli angoli
verso il bordo seguono la curva dello schermo (`ang-s`, `ang-d`, `--rg`). La misura del medaglione è una sola (`--md`): nelle schede
strette (tre e quattro giocatori) prende quasi tutta la larghezza e − e + scendono ai suoi piedi (`.cg-pm`; le due metà della scheda
restano i tasti veri); il numero è una frazione di `--md`, quindi ci sta sempre, anche a tre cifre. Telefono in orizzontale: il
medaglione prende l'altezza, nome e segnalini vanno negli angoli. Finché il tavolo è aperto la pagina sotto è scura (`html.cg-su`
e `theme-color`), perché iPhone colora la fascia dell'ora col colore della pagina; alla chiusura torna com'era.

## Terza verifica delle regole (19/12/2026)
Letti sul sito ufficiale del gioco i due annunci del 14/12/2026 su Commander: due carte non più bandite (nessuna bandita), fasce con
nomi e limiti nuovi (3: niente combinazioni di due carte né mana rapido dell'elenco delle Carte Decisive; 4: fino a sei, tre di mana
rapido; 5: senza limiti), elenco delle Carte Decisive in cinque gruppi (dieci entrate, quattro uscite), domanda nuova sui turni extra.
Aggiunte due novità (`fasce26`, `sbandite26`) e aggiornato il testo di «regola zero». I nomi delle fasce sono in inglese: la pagina
italiana dell'annuncio è ancora in inglese. Comprehensive Rules sempre del 6/11/2026. Prossimi appuntamenti di Commander annunciati:
8/3, 21/6, 4/10 e 13/12/2027.
