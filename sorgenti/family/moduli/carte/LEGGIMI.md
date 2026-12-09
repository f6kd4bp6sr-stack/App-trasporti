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
Nuova partita (modo, quanti, nomi ed elemento di ognuno), serata (vittorie di oggi) e storico (ultime 40), regole in breve (il turno,
le parole chiave, i numeri da ricordare: testi scritti da noi) e **regole di casa** (elenco che si scrive, cambia e toglie).
In cima i quattro tasti animati: `tasti()` e `azione()` (gioca/riprendi, serata, regole, di casa).

## Grafica
Richiama il gioco senza copiarlo: cinque elementi nostri (sole, onda, ombra, fiamma, foglia) disegnati qui, cornici «da carta»,
numeri con le grazie. **Niente** logo, simboli di mana, immagini o testi ufficiali: sono di chi pubblica il gioco.

## Dati
- Nei dati propri (cifrati, sincronizzati): `regole`, `pers` (numeri del modo di casa), `giocatori` (nomi ed elementi), `storico`.
- Sul telefono (`localStorage`, `fm-carte-partita-<lettera>`): la partita in corso, così un tocco non fa partire una sincronizzazione.

Prove: `sorgenti/prove/carte_t.py`.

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

