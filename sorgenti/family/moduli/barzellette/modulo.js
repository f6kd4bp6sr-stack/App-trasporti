/* Ampliamento «Libro delle barzellette» (sezione ⭐ angolo): una barzelletta al giorno e un libro da sfogliare,
   una barzelletta per pagina, scritta grande. La risposta resta coperta finché non si tocca il foglio.
   Il libro è diviso in sei capitoli (colmi, freddure, Pierino, storielle, indovinelli e tranelli, scioglilingua): si scelgono dall'«Indice».
   Dati propri (FM.datiModulo): solo le preferite (chiavi stabili dei testi). Il segnalibro (categoria e pagina) resta sul telefono:
   così sfogliare non fa partire una sincronizzazione a ogni pagina.
   I testi (rifatti il 10/12/2026) sono solo classiche della tradizione orale italiana, scritte come si raccontano a voce: niente testi
   inventati o riscritti, niente copiato da libri o siti (le raccolte sono protette anche citando la fonte), nessun personaggio protetto.
   In fondo all'indice ci sono i rimandi ai siti ufficiali per chi ne vuole altre. Per aggiungerne: vedi LEGGIMI.md.
   17/12/2026: in più le raccolte di casa (nove raccolte date dalla famiglia, 11.490 voci): un catalogo (catalogo/) le analizza, toglie i
   doppioni (anche con le classiche qui sotto) e quelle non adatte a un bambino; le altre stanno in «testi.json», pubblicato accanto al
   modulo come «barzellette-testi.json», che il libro legge all'apertura e aggiunge ai suoi capitoli (con la spiegazione, quando c'è). */
(function () {
  const ID = "barzellette";

  /* ---------- i testi: per ogni capitolo un elenco di [domanda, risposta]; senza risposta separata basta [testo].
     Un capitolo nuovo va aggiunto qui e in CAPITOLI (più sotto), con almeno 15 testi. Solo classiche, nella forma di sempre ---------- */
  const TESTI = {
    colmi: [
      ["Qual è il colmo per un idraulico?", "Non capire un tubo."],
      ["Qual è il colmo per un pizzaiolo?", "Avere una moglie che si chiama Margherita e fa la capricciosa ogni quattro stagioni."],
      ["Qual è il colmo per un giardiniere?", "Piantare la fidanzata."],
      ["Qual è il colmo per un elettricista?", "Non essere al corrente."],
      ["Qual è il colmo per un matematico?", "Abitare in una frazione, mangiare radici e soffrire di calcoli."],
      ["Qual è il colmo per un sarto?", "Perdere il filo."],
      ["Qual è il colmo per un pescatore?", "Non sapere che pesci pigliare."],
      ["Qual è il colmo per un fotografo?", "Non essere obiettivo."],
      ["Qual è il colmo per un astronauta?", "Essere lunatico."],
      ["Qual è il colmo per un pilota?", "Avere la testa fra le nuvole."],
      ["Qual è il colmo per un dentista?", "Restare a bocca aperta."],
      ["Qual è il colmo per un barbiere?", "Perdere il treno per un pelo."],
      ["Qual è il colmo per un calzolaio?", "Avere un figlio che gli fa le scarpe."],
      ["Qual è il colmo per un orologiaio?", "Avere i minuti contati."],
      ["Qual è il colmo per un pompiere?", "Sposare una vecchia fiamma."],
      ["Qual è il colmo per un cuoco?", "Combinarne di cotte e di crude."],
      ["Qual è il colmo per un muratore?", "Parlare al muro."],
      ["Qual è il colmo per un cantante?", "Non avere voce in capitolo."],
      ["Qual è il colmo per un chitarrista?", "Essere giù di corda."],
      ["Qual è il colmo per un meteorologo?", "Cadere dalle nuvole."],
      ["Qual è il colmo per un nuotatore?", "Fare un buco nell'acqua."],
      ["Qual è il colmo per un oculista?", "Non vedere l'ora di andare in vacanza."],
      ["Qual è il colmo per un palloncino?", "Darsi un sacco di arie."],
      ["Qual è il colmo per un calendario?", "Avere i giorni contati."],
      ["Qual è il colmo per un semaforo?", "Diventare rosso di vergogna."],
      ["Qual è il colmo per un gelataio?", "Restare di ghiaccio."],
      ["Qual è il colmo per un contadino?", "Darsi la zappa sui piedi."],
      ["Qual è il colmo per un macchinista?", "Perdere il treno."],
      ["Qual è il colmo per un ciclista?", "Restare a piedi."],
      ["Qual è il colmo per un arbitro?", "Farsi fischiare le orecchie."],
      ["Qual è il colmo per un calciatore?", "Andare nel pallone."],
      ["Qual è il colmo per un giocatore di bocce?", "Essere bocciato."],
      ["Qual è il colmo per un tuffatore?", "Buttarsi giù."],
      ["Qual è il colmo per una pallavolista?", "Schiacciare un pisolino."],
      ["Qual è il colmo per un canottiere?", "Remare contro."],
      ["Qual è il colmo per uno scacchista?", "Fare una mossa falsa."],
      ["Qual è il colmo per un medico?", "Perdere la pazienza."],
      ["Qual è il colmo per un panettiere?", "Avere sempre le mani in pasta."],
      ["Qual è il colmo per un pasticciere?", "Combinare pasticci."],
      ["Qual è il colmo per un fabbro?", "Battere la fiacca."],
      ["Qual è il colmo per una parrucchiera?", "Avere un diavolo per capello."],
      ["Qual è il colmo per un marinaio?", "Perdere la bussola."],
      ["Qual è il colmo per un mago?", "Restare incantato."],
      ["Qual è il colmo per un geologo?", "Restare di sasso."],
      ["Qual è il colmo per un pittore?", "Passare la notte in bianco."],
      ["Qual è il colmo per un carpentiere?", "Avere un chiodo fisso."],
      ["Qual è il colmo per un robot?", "Avere qualche rotella fuori posto."],
      ["Qual è il colmo per un'ape?", "Andare in luna di miele."],
      ["Qual è il colmo per un ragno?", "Restare con un pugno di mosche."],
      ["Qual è il colmo per un pollo?", "Avere la pelle d'oca."],
      ["Qual è il colmo per un cane?", "Avere una fame da lupi."],
      ["Qual è il colmo per un gatto?", "Fare una vita da cani."],
      ["Qual è il colmo per un cavallo?", "Avere una febbre da cavallo."],
      ["Qual è il colmo per una giraffa?", "Avere l'acqua alla gola."],
      ["Qual è il colmo per un pesce?", "Affogare in un bicchier d'acqua."],
      ["Qual è il colmo per un canguro?", "Avere le tasche vuote."],
      ["Qual è il colmo per una lumaca?", "Prendere una multa per eccesso di velocità."],
      ["Qual è il colmo per un ghiro?", "Soffrire d'insonnia."],
      ["Qual è il colmo per un'aquila?", "Soffrire di vertigini."],
      ["Qual è il colmo per un camaleonte?", "Combinarne di tutti i colori."],
      ["Qual è il colmo per un elefante?", "Avere la memoria corta."],
      ["Qual è il colmo per un vocabolario?", "Restare senza parole."],
      ["Qual è il colmo per un orologio?", "Perdere tempo."],
      ["Qual è il colmo per una pizza?", "Essere capricciosa."],
      ["Qual è il colmo per una zucca?", "Non avere sale in zucca."],
      ["Qual è il colmo per la Befana?", "Avere le calze bucate."],
      ["Qual è il colmo per il sole?", "Alzarsi con la luna storta."],
      ["Qual è il colmo per due rette parallele?", "Incontrarsi."]
    ],
    freddure: [
      ["Un signore entra in un caffè.", "Splash!"],
      ["Qual è la città preferita dai ragni?", "Mosca."],
      ["Che cosa dice un muro a un altro muro?", "«Ci vediamo all'angolo!»"],
      ["Che cosa fa un gallo in mezzo al mare?", "Galleggia!"],
      ["Che cosa fa un gallo in chiesa?", "Il chicchirichetto!"],
      ["Che cosa fa un caffè sul treno?", "L'espresso."],
      ["Qual è il pesce che fa le fusa?", "Il pesce gatto."],
      ["Qual è il pesce che non sa nuotare?", "Il pesce d'aprile."],
      ["Qual è l'uccello che lavora nei cantieri?", "La gru."],
      ["Qual è la pianta più puzzolente?", "La pianta dei piedi."],
      ["Qual è il riso che non si mangia?", "Il sorriso."],
      ["Qual è la città più dolce d'Italia?", "Crema."],
      ["Qual è la pasta che sa scrivere?", "Le penne."],
      ["Qual è la frutta preferita dai marinai?", "La pesca."],
      ["Qual è il numero che spettina?", "Il venti."],
      ["Perché il pomodoro non riesce a dormire?", "Perché l'insalata russa."],
      ["Perché il libro di matematica è sempre triste?", "Perché è pieno di problemi."],
      ["Perché il computer è andato dal dottore?", "Perché aveva preso un virus."],
      ["Perché le ciliegie non restano mai sole?", "Perché una tira l'altra."],
      ["Qual è il contrario di «melodia»?", "«Se-lo-tenga»!"],
      ["Che tempo fa dentro la lavatrice?", "Nuvoloso, con panni sparsi."],
      ["Come fanno quattro elefanti a entrare in una Cinquecento?", "Due davanti e due dietro."],
      ["Come fai a capire se nel frigorifero c'è stato un elefante?", "Dalle impronte nel burro."],
      ["Perché gli elefanti si dipingono le unghie di rosso?", "Per nascondersi nei campi di fragole. Ne hai mai visto uno? No? Vedi che funziona!"],
      ["Perché la giraffa ha il collo così lungo?", "Perché ha la testa lontana dal corpo."],
      ["Perché in autunno gli uccelli volano verso sud?", "Perché a piedi ci metterebbero troppo."],
      ["Che cos'è una zebra?", "Un cavallo scappato di prigione."],
      ["Qual è l'animale più veloce del mondo?", "Il pidocchio: è sempre in testa."],
      ["Qual è l'animale più antico?", "La zebra: è ancora in bianco e nero."],
      ["Perché i sub si tuffano all'indietro?", "Perché se si tuffassero in avanti cadrebbero nella barca."],
      ["Qual è la stella che non sta in cielo?", "La stella marina."],
      ["Perché la luna non va mai al ristorante?", "Perché è già piena."],
      ["Che cosa fa una pecora in piscina?", "Il beee-gno!"],
      ["Che cosa guarda una mucca al cinema?", "Un film muuuto."],
      ["Qual è il gioiello preferito dai conigli?", "L'anello a 24 carote."],
      ["Qual è il ballo preferito dai canguri?", "L'hip hop."],
      ["Che cosa fa un gatto davanti al computer?", "Cerca il mouse."],
      ["Perché il millepiedi arriva sempre tardi a scuola?", "Perché deve allacciarsi mille scarpe."],
      ["Ho letto un libro sulla colla: non riuscivo più a staccarmene!"]
    ],
    pierino: [
      ["La maestra: «Pierino, dimmi due pronomi.»", "«Chi? Io?»"],
      ["«Pierino, perché sei arrivato tardi a scuola?»\n«Per colpa del cartello.»\n«Quale cartello?»", "«Quello con scritto: “Scuola: rallentare”.»"],
      ["«Maestra, si può punire qualcuno per una cosa che non ha fatto?»\n«Certo che no, Pierino.»", "«Meno male: non ho fatto i compiti!»"],
      ["La maestra: «Pierino, se ho 5 mele in una mano e 6 nell'altra, che cosa ho?»", "«Delle mani enormi, maestra!»"],
      ["La maestra: «Qual è il plurale di “bambino”?»", "«Gemelli!»"],
      ["La maestra: «Pierino, dimmi un animale che comincia per E.»\n«Elefante.»\n«Bravo. Un altro?»", "«Un altro elefante!»"],
      ["La maestra: «Pierino, chi ha scoperto l'America?»", "«Non sono stato io, maestra!»"],
      ["«Pierino, sai contare fino a dieci?»\n«Sì: uno, due, tre… otto, nove, dieci!»\n«Bravo. E dopo il dieci?»", "«Il fante, il cavallo e il re!»"],
      ["La maestra: «Ditemi una cosa che cento anni fa non esisteva.»", "Pierino alza la mano: «Io!»"],
      ["«Papà, oggi a scuola ho preso 10!»\n«Bravo, Pierino! In che cosa?»", "«5 in italiano e 5 in matematica!»"],
      ["«Papà, sai firmare a occhi chiusi?»\n«Certo.»", "«Benissimo: allora firmami la pagella.»"],
      ["La maestra: «Pierino, dimmi una parola che comincia per D.»\n«Ieri.»\n«Ma “ieri” non comincia per D!»", "«Sì, maestra: ieri era domenica!»"],
      ["«Pierino, perché scrivi così piano?»", "«Perché scrivo alla nonna, e la nonna legge lentamente.»"],
      ["«Pierino, se ti do due conigli, poi altri due e poi altri due, quanti conigli hai?»\n«Sette!»\n«Come, sette?»", "«Uno ce l'ho già a casa!»"],
      ["«Pierino, hai un calzino rosso e uno blu!»", "«Lo so, mamma. E pensa che a casa ne ho un altro paio uguale!»"],
      ["«Pierino, dove sono i Pirenei?»", "«Non lo so, maestra: a casa mia è la mamma che mette via le cose.»"],
      ["«Pierino, dimmi cinque animali della savana.»", "«Due leoni… e tre elefanti!»"],
      ["«Mamma, oggi sono stato l'unico a rispondere a una domanda della maestra!»\n«Bravo, Pierino! E che domanda era?»", "«“Chi ha rotto il vetro della finestra?”»"],
      ["«Pierino, il tuo tema sul cane è identico a quello di tuo fratello!»", "«Per forza, maestra: abbiamo lo stesso cane.»"],
      ["«Pierino, se hai cinque euro in una tasca e dieci nell'altra, che cos'hai?»", "«I pantaloni di qualcun altro, maestra!»"],
      ["«Pierino, hai studiato geografia?»\n«Certo!»\n«Allora dimmi: dov'è l'America?»", "«A pagina 42, maestra!»"],
      ["«Pierino, il tema era “Una partita di calcio”. Perché hai scritto una riga sola?»", "«C'è scritto, maestra: “Partita rinviata per pioggia”.»"],
      ["«Pronto, scuola? Oggi Pierino non viene: ha la febbre.»\n«Va bene. Ma chi parla?»", "«Il mio papà!»"],
      ["«Pierino, hai cambiato l'acqua ai pesci rossi?»", "«No, mamma: non hanno ancora finito quella di ieri!»"],
      ["La maestra: «Pierino, qual è il futuro di “io sbadiglio”?»", "«Io dormo!»"],
      ["«Papà, papà…»\n«Pierino, a tavola non si parla!»\nFinito il pranzo: «Allora, che cosa volevi dirmi?»", "«Niente, papà: ormai il bruco che avevi nell'insalata l'hai mangiato.»"],
      ["«Mamma, oggi la maestra mi ha chiesto se ho dei fratellini. Le ho detto che sono figlio unico.»\n«E lei che cosa ha detto?»", "«Meno male!»"],
      ["«Pierino, perché non hai fatto i compiti a casa?»", "«Perché abito in un condominio, maestra!»"],
      ["«Papà, è vero che i pesci grandi mangiano le sardine?»\n«Sì, Pierino.»", "«E come fanno ad aprire la scatoletta?»"],
      ["«Mamma, mi dai due euro per un signore che grida in strada?»\n«Che bravo! E che cosa grida?»", "«Gelatiii!»"],
      ["«Mamma, in giardino c'è un gatto grande come un elefante!»", "«Pierino, te l'ho detto un milione di volte: non esagerare!»"],
      ["«Papà, alla porta c'è un signore che raccoglie offerte per la nuova piscina.»", "«Dagli un secchio d'acqua!»"],
      ["«Mamma, mamma, a scuola dicono che sono distratto!»", "«Bambino, guarda che tu abiti al piano di sopra.»"]
    ],
    storielle: [
      ["«Dottore, ho perso la memoria!»\n«Da quando?»", "«Da quando… cosa?»"],
      ["«Dottore, tutti mi ignorano!»", "«Avanti il prossimo!»"],
      ["«Dottore, vedo tutto doppio!»\n«Si sieda su quella sedia.»", "«Su quale delle due?»"],
      ["«Dottore, mi fa male dappertutto: se mi tocco la testa fa male, la pancia fa male, il ginocchio fa male…»", "«Signore, lei ha un dito rotto!»"],
      ["«Dottore, mio figlio ha ingoiato la penna! Che cosa faccio?»", "«Per adesso… usi una matita.»"],
      ["«Dottore, quando mi toglierà il gesso potrò suonare il pianoforte?»\n«Ma certo!»", "«Che bello! Prima non lo sapevo suonare.»"],
      ["«Dottore, mi sento un cane.»\n«Da quando?»", "«Da quando ero cucciolo!»"],
      ["«Dottore, quando bevo il caffè mi fa male un occhio.»", "«Provi a togliere il cucchiaino dalla tazzina.»"],
      ["Dal dentista: «Ma perché grida? Non l'ho ancora toccata!»", "«Lo so, dottore: ma mi sta pestando un piede!»"],
      ["«Cameriere, che cosa fa questa mosca nella mia minestra?»", "«Direi che nuota a rana, signore.»"],
      ["«Cameriere, c'è una mosca nella minestra!»", "«Parli piano, signore: altrimenti la vogliono tutti!»"],
      ["«Cameriere, avete le cosce di rana?»\n«Sì, signore.»", "«Allora faccia un salto in cucina e mi porti una bistecca.»"],
      ["«Cameriere, questo pollo è tutto pelle e ossa!»", "«Vuole che le porti anche le piume?»"],
      ["Un signore entra in biblioteca e dice ad alta voce: «Un panino al prosciutto, per favore!»\n«Guardi che questa è una biblioteca.»", "Il signore, sottovoce: «Mi scusi… un panino al prosciutto, per favore.»"],
      ["Una tartaruga viene derubata da due lumache. Al commissariato le chiedono: «Sa descriverle?»", "«No… è successo tutto così in fretta!»"],
      ["Un signore gira per la città con un pinguino. Un vigile: «Lo porti subito allo zoo!»\nIl giorno dopo lo rivede, ancora col pinguino: «Ma non le avevo detto di portarlo allo zoo?»", "«Fatto, ieri. Oggi lo porto al cinema!»"],
      ["«Il mio cane gioca a scacchi.»\n«Ma allora è intelligentissimo!»", "«Mica tanto: su cinque partite ne ho vinte tre io.»"],
      ["«Ieri sono caduto da una scala di dieci metri.»\n«E non ti sei fatto niente?»", "«No: ero sul primo gradino.»"],
      ["«Nonno, perché dormi con gli occhiali?»", "«Per vedere meglio i sogni!»"],
      ["«Perché hai messo l'orsacchiotto nel congelatore?»", "«Volevo un orso polare!»"]
    ],
    indovinelli: [
      ["Ha i denti ma non morde. Che cos'è?", "Il pettine."],
      ["Ha il collo ma non ha la testa. Che cos'è?", "La bottiglia."],
      ["Più ne togli e più diventa grande. Che cos'è?", "Il buco."],
      ["Tutti lo sanno aprire, nessuno lo sa richiudere. Che cos'è?", "L'uovo."],
      ["Cade sempre ma non si fa mai male. Che cos'è?", "La pioggia."],
      ["Ha un occhio solo ma non vede. Che cos'è?", "L'ago."],
      ["Di giorno sono piene, di notte sono vuote. Che cosa sono?", "Le scarpe."],
      ["Quando è più caldo, è più fresco. Che cos'è?", "Il pane."],
      ["Più asciuga e più si bagna. Che cos'è?", "L'asciugamano."],
      ["Ha città senza case, fiumi senza acqua e boschi senza alberi. Che cos'è?", "La carta geografica."],
      ["È tuo, ma gli altri lo usano più di te. Che cos'è?", "Il tuo nome."],
      ["Ha un letto ma non dorme, corre sempre ma non ha gambe. Che cos'è?", "Il fiume."],
      ["Gira tutto il mondo restando sempre nel suo angolo. Che cos'è?", "Il francobollo."],
      ["Ti segue dappertutto, ma non fa mai rumore. Che cos'è?", "La tua ombra."],
      ["Ha il cappello ma non ha la testa, ha un piede solo ma non ha la scarpa. Che cos'è?", "Il fungo."],
      ["Ha quattro gambe ma non sa camminare. Che cos'è?", "Il tavolo."],
      ["Più ce n'è e meno ci vedi. Che cos'è?", "Il buio."],
      ["Se dici il mio nome, non ci sono più. Chi sono?", "Il silenzio."],
      ["Sale sempre e non scende mai. Che cos'è?", "L'età."],
      ["Ha il cuore ma non batte, ha le foglie ma non è un albero. Che cos'è?", "Il carciofo."],
      ["È piena di buchi, eppure trattiene l'acqua. Che cos'è?", "La spugna."],
      ["Si può rompere senza toccarla. Che cos'è?", "La promessa."],
      ["La butti quando ti serve e la tiri su quando non ti serve più. Che cos'è?", "L'ancora."],
      ["Entra dalla finestra senza aprirla e attraversa il vetro senza romperlo. Che cos'è?", "La luce."],
      ["Ha dodici figli, e ogni figlio ha una trentina di nipotini. Chi è?", "L'anno, con i mesi e i giorni."],
      ["Qual è l'animale che al mattino cammina con quattro zampe, a mezzogiorno con due e alla sera con tre?", "L'uomo: da piccolo gattona, da grande cammina, da vecchio usa il bastone. È l'enigma della Sfinge."],
      ["Quale mese ha 28 giorni?", "Tutti!"],
      ["Pesa di più un chilo di paglia o un chilo di ferro?", "Pesano uguale: un chilo è sempre un chilo!"],
      ["Qual è il mese più corto dell'anno?", "Marzo: ha solo cinque lettere!"],
      ["Un gallo fa l'uovo in cima a un tetto. Da che parte cade l'uovo?", "Da nessuna: i galli non fanno le uova!"],
      ["Quante dita ci sono in due mani? Dieci. E in dieci mani?", "Cinquanta! (Non cento…)"],
      ["Di che colore era il cavallo bianco di Napoleone?", "Bianco!"],
      ["Prima che scoprissero l'Everest, qual era la montagna più alta del mondo?", "Sempre l'Everest: c'era anche prima!"],
      ["La mamma di Lia ha tre figlie. La prima si chiama Aprile, la seconda Maggio. E la terza?", "Lia!"],
      ["Che cosa puoi tenere con la mano destra ma mai con la sinistra?", "Il gomito sinistro."],
      ["Quante volte si può togliere 1 da 10?", "Una sola: poi non è più 10, è 9!"],
      ["Che cosa non si può mai mangiare a colazione?", "Il pranzo e la cena."],
      ["Come fai a far cadere un uovo su un pavimento di marmo senza romperlo?", "Facile: il pavimento di marmo non si rompe!"],
      ["Un contadino ha 3 mucchi di fieno in un campo e 2 in un altro. Se li mette tutti insieme, quanti mucchi ha?", "Uno solo, bello grosso!"],
      ["In una gara di corsa superi il secondo. In che posizione sei?", "Secondo: hai preso il suo posto, non quello del primo!"],
      ["A quale domanda non potrai mai rispondere «sì» dicendo la verità?", "«Stai dormendo?»"],
      ["Dov'è che giovedì viene prima di mercoledì?", "Nel vocabolario."],
      ["Due papà e due figli vanno a pesca. Ognuno prende un pesce, ma i pesci sono tre. Come mai?", "Sono il nonno, il papà e il figlio."],
      ["Quanti animali di ogni specie portò Mosè sull'arca?", "Nessuno: l'arca era di Noè!"],
      ["Entri in una stanza buia con un fiammifero solo. Ci sono una candela, una stufa e un camino. Che cosa accendi per primo?", "Il fiammifero!"],
      ["Un'anatra davanti a due anatre, un'anatra dietro a due anatre, un'anatra in mezzo a due anatre. Quante anatre sono?", "Tre, in fila indiana."],
      ["Su un ramo ci sono cinque uccellini. Due decidono di volare via. Quanti ne restano?", "Cinque: hanno solo deciso, non sono ancora partiti!"],
      ["Di che colore sono le maniche del gilet bianco del nonno?", "Di nessun colore: il gilet non ha maniche!"],
      ["Un mattone pesa un chilo più mezzo mattone. Quanto pesa il mattone?", "Due chili."],
      ["Che cosa c'è sempre tra cielo e terra?", "La «e»."],
      ["Che cosa c'è in mezzo al mare?", "La lettera A."],
      ["Che cosa c'è alla fine dell'arcobaleno?", "La lettera O."],
      ["Che cosa trovi una volta in un minuto, due volte in un momento e mai in un'ora?", "La lettera M."],
      ["Quante lettere ha l'alfabeto?", "Otto: A-L-F-A-B-E-T-O."],
      ["Quale parola si scrive sempre sbagliato?", "«Sbagliato»!"],
      ["Quale lettera dell'alfabeto si può bere?", "La T: il tè!"]
    ],
    /* classiche da palcoscenico e da bar (13/12/2026): tradizione orale, nella forma in cui si raccontano. Leonardo e Bertoldo sono in ARCHIVIO.md */
    palco: [
      ["Due pomodori attraversano la strada. Arriva una macchina e ne schiaccia uno.\nL'altro si volta e gli grida:", "«Dai, vieni… salsa!»"],
      ["Due mucche al pascolo. Una fa: «Muuu!»", "E l'altra: «Accidenti, mi hai tolto la parola di bocca!»"],
      ["Due uova friggono in padella. Uno dice: «Che caldo, qui dentro!»", "L'altro: «Aiuto! Un uovo che parla!»"],
      ["Due vecchietti al parco. Il primo: «Che vento, oggi!»\nIl secondo: «No, oggi è giovedì!»", "Il primo: «Anch'io! Andiamo a berci qualcosa?»"],
      ["Un signore entra in un negozio: «Vorrei un paio di scarpe di coccodrillo.»", "Il commesso: «Volentieri. Che numero porta il suo coccodrillo?»"],
      ["Un signore entra in un negozio di animali: «Vorrei un criceto per mio figlio.»", "«Mi dispiace, signore: non facciamo scambi.»"],
      ["Al bar: «Un caffè senza panna, per favore.»\nDopo un po' torna il cameriere:", "«Mi dispiace, la panna è finita: glielo posso portare senza latte?»"],
      ["Al ristorante, alla fine del pranzo. Il cameriere: «E la bistecca, signore, come l'ha trovata?»", "«Per caso: ho spostato una patatina e c'era sotto.»"],
      ["Il marito torna a casa: «Cara, cosa c'è per cena?»\n«Niente.»\n«Ancora? Come ieri?»", "«No: oggi ne ho fatto di più.»"],
      ["Un ladro entra di notte in una villa e sente una voce: «Ti vedo! Ti vedo!» È un pappagallo.\n«E tu come ti chiami?»\n«Pasquale.»\n«Che nome stupido per un pappagallo!»", "«Sarà… ma il dobermann l'hanno chiamato Fuffi.»"],
      ["Un automobilista sente alla radio: «Attenzione, in autostrada c'è un'auto che viaggia contromano!»", "«Una?! Ma qui ce ne sono centinaia!»"],
      ["Il vigile ferma un'auto: «Lei andava a centoventi all'ora!»", "«Impossibile, signor vigile: sono uscito di casa solo dieci minuti fa!»"],
      ["Un signore chiede a un vigile: «Scusi, qual è la strada più veloce per arrivare all'ospedale?»", "«Attraversi col rosso.»"],
      ["Dal dentista: «Quanto costa togliere un dente?»\n«Cento euro.»\n«Cento euro per due minuti di lavoro?»", "«Se preferisce, glielo tolgo piano piano.»"],
      ["Un signore entra in farmacia tossendo forte. Il farmacista gli dà una purga.\n«Ma io ho la tosse!»", "«Appunto: vedrà che adesso non oserà più tossire.»"],
      ["Il giudice all'imputato: «Perché ha rubato quell'automobile?»", "«Signor giudice, era parcheggiata davanti al cimitero: pensavo che il padrone non ne avesse più bisogno.»"],
      ["«Mamma, mamma! Oggi a scuola mi hanno chiamato bugiardo!»", "«Ma tu non vai a scuola!»"],
      ["Un signore ferma un passante: «Scusi, che ore sono?»\n«Le cinque.»", "«Mah! È tutto il giorno che lo chiedo, e ogni volta mi dicono un'ora diversa!»"]
    ],
    scioglilingua: [
      ["Trentatré trentini entrarono a Trento, tutti e trentatré trotterellando."],
      ["Apelle, figlio di Apollo, fece una palla di pelle di pollo; tutti i pesci vennero a galla per vedere la palla di pelle di pollo fatta da Apelle, figlio di Apollo."],
      ["Tre tigri contro tre tigri."],
      ["Pietro Paolo pittore finse e pitturò palle e pallini per poco prezzo."],
      ["Sopra la panca la capra campa, sotto la panca la capra crepa."],
      ["Sul tagliere l'aglio taglia: non tagliare la tovaglia! La tovaglia non è aglio: se la tagli fai uno sbaglio."],
      ["Li vuoi quei kiwi? E se non vuoi quei kiwi, che kiwi vuoi?"],
      ["Se oggi seren non è, doman seren sarà; se non sarà seren, si rasserenerà."],
      ["Porta aperta per chi porta; chi non porta parta pure, poco importa."],
      ["A quest'ora il questore in questura non c'è."],
      ["Tre stecchi secchi in tre strette tasche stanno."],
      ["Una rara rana nera sulla rena errò una sera."],
      ["Tito, tu m'hai ritinto il tetto, ma non t'intendi tanto di tetti ritinti."],
      ["Sul mare ci sono nove navi nuove: una delle nove non vuole navigare."],
      ["Eva dava l'uva ad Ava, Ava dava le uova ad Eva; ora Eva è priva d'uva, mentre Ava è priva d'uova."],
      ["Guglielmo coglie ghiaia dagli scogli scagliandola oltre gli scogli tra mille gorgogli."],
      ["Stiamo bocconi cogliendo cotoni, stiamo sedendo cotoni cogliendo."],
      ["Il cuoco cuoce in cucina e dice che la cuoca giace e tace, perché sua cugina non dica che le piace cuocere in cucina col cuoco."],
      ["Se l'arcivescovo di Costantinopoli si disarcivescoviscostantinopolizzasse, vi disarcivescoviscostantinopolizzereste voi come si è disarcivescoviscostantinopolizzato lui?"],
      ["Il Papa pesa e pesta il pepe a Pisa; Pisa pesa e pesta il pepe al Papa."],
      ["Figlia, sfoglia la foglia; sfoglia la foglia, figlia."],
      ["Sa chi sa se sa chi sa che se sa non sa se sa; sol chi sa che nulla sa ne sa più di chi ne sa."],
      ["Scopo la casa, la scopa si sciupa; ma se non scopo sciupando la scopa, la mia casetta con cosa la scopo?"],
      ["Un limone, mezzo limone; due limoni, mezzo limone; tre limoni, mezzo limone; quattro limoni, mezzo limone."],
      ["Dietro il palazzo c'è un povero cane pazzo: date un pezzo di pane al povero pazzo cane."],
      ["Al pozzo dei pazzi una pazza lavava le pezze. Andò un pazzo e buttò la pazza con tutte le pezze nel pozzo dei pazzi."]
    ]
  };
  /* i capitoli del libro, nell'ordine dell'indice: id, nome, icona; «riga» è il nome per l'indice quando serve un punto dove andare a capo;
     «sfida» è la riga che compare sotto i testi senza risposta di quel capitolo */
  const CAPITOLI = [
    { id: "colmi", nome: "Colmi", icona: "🤭" },
    { id: "freddure", nome: "Freddure", icona: "🧊" },
    /* 17/12/2026: i capitoli nuovi, per le raccolte di casa (i testi stanno in testi.json; qui ci sono solo nome e icona) */
    { id: "battute", nome: "Battute e cartelli", icona: "💬" },
    { id: "indovinelli", nome: "Indovinelli e tranelli", icona: "🔍" },
    { id: "pierino", nome: "Pierino e la scuola", icona: "😜" },
    { id: "famiglia", nome: "In famiglia", icona: "🏠" },
    { id: "animali", nome: "Animali", icona: "🐾" },
    { id: "dottore", nome: "Dal dottore", icona: "🩺" },
    { id: "lavoro", nome: "Al lavoro", icona: "💼" },
    { id: "tecnologia", nome: "Tecnologia", icona: "📱" },
    { id: "sport", nome: "Sport e viaggi", icona: "⚽" },
    { id: "feste", nome: "Fiabe e feste", icona: "🎄" },
    { id: "storielle", nome: "Storielle", icona: "😂" },
    { id: "comici", nome: "Come i comici", icona: "🎭", nota: "Battute scritte alla maniera dei grandi comici del cinema, del teatro e della tv (dalle raccolte di casa): non sono battute loro." },
    /* 13/12/2026: al posto di Leonardo e di Bertoldo (archiviati in ARCHIVIO.md) le classiche da palcoscenico e da bar */
    { id: "palco", nome: "Sul palco", icona: "🎤", nota: "Classiche della tradizione orale, del genere reso celebre dai grandi barzellettieri della tv, come Gino Bramieri e Walter Chiari: raccontate come si dicono a voce, non copiate dai loro libri." },
    { id: "scioglilingua", nome: "Scioglilingua", riga: "Sciogli­lingua", icona: "🗣️", sfida: "🗣️ Prova a dirlo 3 volte di fila, veloce!" }
  ];
  /* dove trovarne altre: solo rimandi (i testi restano sui siti dei loro editori) */
  const FONTI = [
    { g: "Colmi", n: "Focus Junior · Colmi", u: "https://www.focusjunior.it/tag/colmi/" },
    { g: "Colmi", n: "Nostrofiglio · I colmi più belli", u: "https://www.nostrofiglio.it/bambino/tempo-libero/colmi" },
    { g: "Freddure e battute", n: "Focus Junior · Barzellette corte", u: "https://www.focusjunior.it/category/barzellette/barzellette-corte/" },
    { g: "Freddure e battute", n: "Focus Junior · Freddure", u: "https://www.focusjunior.it/tag/freddure/" },
    { g: "Freddure e battute", n: "Nostrofiglio · Freddure per bambini", u: "https://www.nostrofiglio.it/bambino/tempo-libero/freddure-per-bambini" },
    { g: "Freddure e battute", n: "Nostrofiglio · Battute divertenti", u: "https://www.nostrofiglio.it/giochi/battute-divertenti" },
    { g: "Pierino", n: "Focus Junior · Barzellette di Pierino", u: "https://www.focusjunior.it/category/barzellette/barzellette-di-pierino/" },
    { g: "Indovinelli", n: "Focus Junior · Indovinelli nuovi e divertenti", u: "https://www.focusjunior.it/giochi/indovinelli/indovinelli-per-bambini-nuovi-e-divertenti-pronti-alla-sfida/" },
    { g: "Indovinelli", n: "Nostrofiglio · 100 indovinelli facili", u: "https://www.nostrofiglio.it/giochi/indovinelli-facili-per-bambini" },
    { g: "Scioglilingua", n: "Nostrofiglio · Scioglilingua per bambini", u: "https://www.nostrofiglio.it/giochi/scioglilingua-per-bambini" },
    { g: "Scioglilingua", n: "Wikiquote · Scioglilingua toscani", u: "https://it.wikiquote.org/wiki/Scioglilingua_toscani" },
    { g: "I grandi barzellettieri", n: "Wikipedia · Gino Bramieri", u: "https://it.wikipedia.org/wiki/Gino_Bramieri" },
    { g: "I grandi barzellettieri", n: "Wikipedia · Walter Chiari", u: "https://it.wikipedia.org/wiki/Walter_Chiari" }
  ];
  /* l'elenco dei siti, per genere: ogni voce è un collegamento diretto (si apre fuori dall'app) */
  const sitiHtml = () => [...new Set(FONTI.map(f => f.g))].map(g => `<p class="bz-sg">${FM.esc(g)}</p>` + FONTI.filter(f => f.g === g).map(f => `<a href="${f.u}" target="_blank" rel="noopener noreferrer">${FM.esc(f.n)}<small>${FM.esc(f.u.split("/")[2].replace(/^www\./, ""))} ↗</small></a>`).join("")).join("");
  const SCELTE = [{ id: "tutte", nome: "Tutte", icona: "📚" }, { id: "pref", nome: "Preferite", icona: "⭐" }].concat(CAPITOLI);
  const CAP = Object.create(null); SCELTE.forEach(c => { CAP[c.id] = c; });
  const titolo = c => CAP[c] ? CAP[c].icona + " " + CAP[c].nome : "";

  /* elenco unico { c, d, r } e chiave stabile di ogni testo (non cambia se si aggiungono o si spostano altre barzellette) */
  const B = [];
  CAPITOLI.forEach(({ id: c }) => (TESTI[c] || []).forEach(([d, r]) => B.push(r ? { c, d, r } : { c, d })));
  const CLASSICHE = B.length;
  /* le classiche: chiave da capitolo e testo; quelle delle raccolte (x) anche dalla risposta, perché lo stesso colmo può avere più risposte */
  const chiave = b => { let h = 2166136261; const s = b.c + "|" + b.d + (b.x ? "|" + (b.r || "") : ""); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); };
  let CHIAVI = [], INDICE = Object.create(null), GIORNO = [];
  const DEL_CAPITOLO = Object.create(null);
  /* da = 0: tutto da capo (le classiche, poi il primo volume); da > 0: solo i testi arrivati dopo (un volume letto durante la lettura),
     che i capitoli ricevono in coda con accoda(). Restituisce le posizioni nuove */
  function indicizza(da) {
    if (!da) { CHIAVI = []; INDICE = Object.create(null); CAPITOLI.forEach(c => { DEL_CAPITOLO[c.id] = []; }); }
    const nuovi = [];
    for (let i = da || 0; i < B.length; i++) { const k = chiave(B[i]); CHIAVI[i] = k; if (!(k in INDICE)) INDICE[k] = i; if (!da) DEL_CAPITOLO[B[i].c].push(i); nuovi.push(i); }
    /* la barzelletta del giorno: tra le classiche e il primo volume (sempre quelli, così non cambia mentre arrivano gli altri), non «come i comici» */
    if (!da) GIORNO = B.map((b, i) => i).filter(i => B[i].c !== "comici");
    return nuovi;
  }
  indicizza();
  /* ---------- l'ordine: a ogni apertura del libro si rimescola (13/12/2026) ----------
     Ogni capitolo è mescolato a caso e le barzellette lette di recente (su questo telefono) vanno in fondo, dalla più vecchia alla più
     nuova: così non si ripresentano nella stessa sequenza e si comincia sempre da quelle non lette. «Tutte»: una per capitolo a turno,
     con i capitoli in ordine sempre diverso, così sfogliando cambia genere a ogni pagina. */
  const VISTI = "fm-barz-visti-" + (typeof FM.io === "function" ? FM.io() : "");
  const leggiVisti = () => { try { const v = JSON.parse(localStorage.getItem(VISTI) || "{}"); return v && typeof v === "object" ? v : {}; } catch (e) { return {}; } };
  let visti = leggiVisti();
  let TOTALE = 0; /* i testi delle raccolte in tutti i volumi (dal file principale): i lette si contano sul libro intero, anche i volumi non ancora scaricati */
  const quanti = () => Math.max(B.length, CLASSICHE + TOTALE);
  function segnaVisto(i) { const k = CHIAVI[i]; if (!k) return; visti[k] = Date.now();
    const ks = Object.keys(visti), max = Math.floor(quanti() * .7); if (ks.length > max) { ks.sort((a, b) => visti[a] - visti[b]); ks.slice(0, ks.length - max).forEach(x => { delete visti[x]; }); }
    try { localStorage.setItem(VISTI, JSON.stringify(visti)); } catch (e) {} }
  const mescolati = l => { const a = l.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const quando = i => visti[CHIAVI[i]] || 0;
  let MISTE = [];
  function mescola() { visti = leggiVisti();
    CAPITOLI.forEach(c => { const m = mescolati(DEL_CAPITOLO[c.id]); DEL_CAPITOLO[c.id] = m.map((x, k) => [x, k]).sort((a, b) => quando(a[0]) - quando(b[0]) || a[1] - b[1]).map(a => a[0]); });
    const out = [];
    for (let r = 0; out.length < B.length; r++) mescolati(CAPITOLI).forEach(c => { const l = DEL_CAPITOLO[c.id]; if (r < l.length) out.push(l[r]); });
    MISTE = out; }
  mescola();

  const iso = FM.iso || (d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"));
  const mcd = (a, b) => b ? mcd(b, a % b) : a;
  /* la barzelletta del giorno: dipende solo dalla data (stesso giorno = stessa barzelletta), e in tanti giorni quante sono non si ripete */
  function delGiorno(data) {
    const [a, m, g] = iso(data || new Date()).split("-").map(Number), giorni = Math.round(Date.UTC(a, m - 1, g) / 864e5), n = GIORNO.length;
    let passo = 37; while (mcd(passo, n) !== 1) passo++;
    return GIORNO[(giorni * passo) % n];
  }
  const piano = t => String(t).replace(/\s+/g, " ").trim();
  const taglia = (t, n) => t.length > n ? t.slice(0, n - 1).trimEnd() + "…" : t;

  /* ---------- dati propri: solo le preferite; il segnalibro sta sul telefono ---------- */
  const SEG = "fm-barz-seg-" + (typeof FM.io === "function" ? FM.io() : "");
  const leggiSeg = () => { try { const v = JSON.parse(localStorage.getItem(SEG) || "null"); return v && typeof v === "object" ? v : null; } catch (e) { return null; } };
  /* le preferite salvate: anche quelle dei volumi non ancora scaricati (non si perdono); in pagina solo quelle che ci sono */
  const prefTutte = () => { const d = FM.datiModulo(ID) || {}; return Array.isArray(d.pref) ? [...new Set(d.pref.filter(k => typeof k === "string" && k.length < 16))] : []; };
  function dati() { return { pref: prefTutte().filter(k => k in INDICE), seg: leggiSeg() }; }
  const prefMancanti = () => prefTutte().some(k => !(k in INDICE));
  const elencoDi = c => c === "tutte" ? MISTE.slice() : c === "pref" ? dati().pref.map(k => INDICE[k]) : (DEL_CAPITOLO[c] || []).slice();

  /* ---------- stato della pagina (nel modulo: il motore ridisegna la pagina dopo ogni salvataggio) ---------- */
  let apertura = -1, radice = null, avviato = false, vista = "libro", cat = "tutte", lista = MISTE.slice(), pos = 0, scoperta = false, oggiScoperta = false, inviata = "", saltaTocco = 0;
  const attuale = () => lista.length ? lista[Math.min(pos, lista.length - 1)] : -1;
  const segnalibro = () => { const i = attuale(); return i < 0 ? { c: cat } : { c: cat, k: CHIAVI[i] }; };
  function salva(pref) { FM.salvaModulo(ID, { pref }); }
  /* il segnalibro si scrive a ogni pagina, ma solo sul telefono: tiene il capitolo (la pagina no: a ogni apertura il libro si rimescola) */
  const segnaTraPoco = () => { try { localStorage.setItem(SEG, JSON.stringify(segnalibro())); } catch (e) {} };
  function scegli(c, k) {
    cat = CAP[c] ? c : "tutte"; lista = elencoDi(cat);
    const p = k ? lista.indexOf(INDICE[k]) : -1; pos = p >= 0 ? p : 0; scoperta = false; inviata = "";
    serveAltro();
  }

  /* ---------- aspetto: un foglio di libro, testo grande; stile proprio con prefisso bz- ---------- */
  function stile() {
    if (document.getElementById("bzStile")) return;
    const s = document.createElement("style"); s.id = "bzStile";
    const scuro = "--bz-carta:#27231c;--bz-ink:#f4ecdc;--bz-riga:#3d362b;--bz-ombra:rgba(0,0,0,.55)";
    const carta = "border-radius:5px 14px 14px 5px;color:var(--bz-ink);background:linear-gradient(90deg,var(--bz-ombra),transparent 15px),var(--bz-carta);" +
      "box-shadow:0 1px 0 var(--bz-riga),0 4px 0 -1px var(--bz-carta),0 5px 0 -1px var(--bz-riga),0 8px 0 -2px var(--bz-carta),0 9px 0 -2px var(--bz-riga),0 14px 22px -10px var(--bz-ombra);" +
      "font-family:\"Iowan Old Style\",\"Palatino Linotype\",Palatino,Georgia,serif";
    s.textContent = `
.fm .bz{--bz-carta:#fffaf0;--bz-ink:#2b2620;--bz-riga:#e9dec6;--bz-ombra:rgba(70,45,10,.2);--bz-acc:color-mix(in srgb,var(--a) 72%,var(--bz-ink));--bz-mut:color-mix(in srgb,var(--bz-ink) 70%,var(--bz-carta))}
@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm .bz{${scuro}}}
:root[data-tema=scuro] .fm .bz{${scuro}}
.fm .bz-oggi{border-left:4px solid var(--a);cursor:pointer}
.fm .card.bz-oggi p.bz-ot{margin:6px 0 8px;font-size:18px;line-height:1.35;color:var(--fm-ink,#1c1c1e);white-space:pre-line;overflow-wrap:anywhere}
.fm .card.bz-oggi p.bz-or{margin:0;font-size:18px;font-weight:700;line-height:1.35;color:var(--fm-ink,#1c1c1e);white-space:pre-line;overflow-wrap:anywhere}
.fm .bz button.bz-capitolo{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;min-height:50px;margin:12px 0 4px;padding:8px 14px;text-align:left}
.fm .bz-capitolo .bz-qui{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600;color:var(--fm-mut,#6e6e73)}
.fm .bz-capitolo span:first-child{flex:none}
.fm .bz-foglio{position:relative;display:flex;flex-direction:column;min-height:270px;margin:6px 0 16px;padding:8px 10px 10px 26px;overflow:hidden;cursor:pointer;${carta};
  -webkit-user-select:none;user-select:none;touch-action:pan-y;-webkit-tap-highlight-color:transparent}
.fm .bz-testa{display:flex;align-items:center;justify-content:space-between;gap:8px;border-bottom:1px solid var(--bz-riga);font:700 12px -apple-system,system-ui,sans-serif;letter-spacing:.09em;text-transform:uppercase;color:var(--bz-mut)}
.fm .bz-foglio button.bz-stella{flex:none;min-width:44px;min-height:44px;padding:4px;background:none;color:var(--bz-ink);font-size:27px;line-height:1}
.fm .bz-corpo{flex:1;display:flex;flex-direction:column;justify-content:center;gap:18px;padding:16px 8px 12px 0}
.fm .bz-d,.fm .bz-r{margin:0;font-size:25px;line-height:1.3;white-space:pre-line;overflow-wrap:anywhere}
.fm .bz-r{font-weight:700;color:var(--bz-acc)}
.fm .bz-foglio button.bz-scopri{width:100%;min-height:56px;padding:10px 12px;border:2px dashed color-mix(in srgb,var(--a) 55%,var(--bz-carta));border-radius:14px;background:color-mix(in srgb,var(--a) 10%,var(--bz-carta));color:var(--bz-ink);font:600 18px -apple-system,system-ui,sans-serif}
.fm .bz-sfida{margin:0;padding:9px 12px;border-radius:12px;background:color-mix(in srgb,var(--a) 10%,var(--bz-carta));font:600 17px/1.3 -apple-system,system-ui,sans-serif;color:var(--bz-ink)}
.fm .card.bz-oggi p.bz-osfida{margin:0;font-size:14px;font-weight:600}
.fm .bz-vuoto{margin:0;font-size:22px;line-height:1.35;text-align:center}
.fm .bz-num{text-align:center;font-size:15px;font-style:italic;font-variant-numeric:tabular-nums;color:var(--bz-mut)}
.fm .bz-nav{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.fm .bz-nav button{min-height:58px;font-size:20px}
.fm .bz-nav button:disabled,.fm .bz-az button:disabled{opacity:.38;cursor:default}
.fm .bz-az{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}
.fm .bz-az button{flex:1 1 auto;min-height:50px}
.fm .bz-indice{margin:6px 0 16px;padding:8px 8px 10px 16px;${carta}}
.fm .bz-itesta{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 0 6px;padding-bottom:4px;border-bottom:1px solid var(--bz-riga)}
.fm .bz-itesta h3{margin:0;font-size:23px;font-family:inherit;color:var(--bz-ink)}
.fm .bz-indice button.bz-chiudi{flex:none;min-height:44px;padding:8px 12px;border:1px solid var(--bz-riga);border-radius:12px;background:none;color:var(--bz-ink);font:600 15px -apple-system,system-ui,sans-serif}
.fm .bz-griglia{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px}
.fm .bz-indice button.bz-cap{display:flex;align-items:center;gap:6px;min-width:0;min-height:46px;padding:4px 6px;border:1px solid var(--bz-riga);border-radius:12px;background:color-mix(in srgb,var(--a) 7%,var(--bz-carta));color:var(--bz-ink);text-align:left;font:600 14.5px/1.15 -apple-system,system-ui,sans-serif}
.fm .bz-cap i{flex:none;width:24px;text-align:center;font-style:normal;font-size:20px;line-height:1.1}
.fm .bz-cap span{min-width:0;max-width:100%}
.fm .bz-cap small{margin-left:2px;font-size:12px;font-weight:600;font-variant-numeric:tabular-nums;color:var(--bz-mut)}
.fm .bz-sp{margin:0;padding:8px 12px;border-left:3px solid color-mix(in srgb,var(--a) 55%,var(--bz-carta));font:500 15px/1.35 -apple-system,system-ui,sans-serif;color:var(--bz-ink);opacity:.8}
.fm .bz-fonte{margin:14px 0 0;font:500 12.5px/1.35 -apple-system,system-ui,sans-serif;color:var(--bz-ink);opacity:.65}
.fm .bz-da{margin:8px 8px 0 0;font:500 13px/1.4 -apple-system,system-ui,sans-serif;color:var(--bz-ink);opacity:.75}
.fm .bz-indice button.bz-vaisiti{min-height:36px;margin-left:4px;padding:4px 10px;border:1px solid var(--bz-riga);border-radius:10px;background:none;color:var(--bz-ink);font:700 13.5px -apple-system,system-ui,sans-serif}
.fm .bz-siti{margin-top:14px}.fm .bz-siti h3{margin:0 0 4px}.fm .bz-siti p.mut{margin:0 0 6px;font-size:13px}.fm .bz-siti .bz-sg{margin:12px 0 5px;font-size:13px;font-weight:800;letter-spacing:.4px;text-transform:uppercase;color:var(--fm-mut)}
.fm .bz-siti a{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:46px;margin:0 0 6px;padding:8px 12px;border-radius:12px;background:color-mix(in srgb,var(--a) 9%,transparent);color:var(--fm-ink);font-weight:700;font-size:15px;line-height:1.25;text-decoration:none}
.fm .bz-siti a small{flex:none;font-weight:600;font-size:12px;color:var(--fm-mut)}.fm .bz-siti a:active{filter:brightness(.95)}
.fm .bz-indice button.bz-cap[aria-pressed=true]{background:var(--a);border-color:var(--a);color:#fff}
.fm .bz-cap[aria-pressed=true] small{color:#fff}
@media (min-width:360px){.fm .bz-griglia{grid-template-columns:repeat(3,minmax(0,1fr));gap:4px}
  .fm .bz-indice button.bz-cap{position:relative;flex-direction:column;justify-content:center;gap:1px;min-height:44px;padding:2px 4px;text-align:center}
  .fm .bz-cap small{position:absolute;top:4px;right:7px;margin:0}}
@keyframes bzAvanti{from{opacity:0;transform:translateX(28px)}to{opacity:1;transform:none}}
@keyframes bzIndietro{from{opacity:0;transform:translateX(-28px)}to{opacity:1;transform:none}}
@keyframes bzEcco{from{opacity:0;transform:scale(.9)}to{opacity:1;transform:none}}
.fm .bz-corpo.bz-av{animation:bzAvanti .24s ease-out}.fm .bz-corpo.bz-ind{animation:bzIndietro .24s ease-out}.fm .bz-r.bz-ecco{animation:bzEcco .22s ease-out}
@media (prefers-reduced-motion:reduce){.fm .bz-corpo.bz-av,.fm .bz-corpo.bz-ind,.fm .bz-r.bz-ecco{animation:none}}`;
    document.head.appendChild(s);
  }

  /* ---------- disegno ---------- */
  const q = sel => radice ? radice.querySelector(sel) : null;
  const sfidaDi = b => !b.r && CAP[b.c] && CAP[b.c].sfida ? CAP[b.c].sfida : "";
  function disegnaOggi() {
    const el = q(".bz-oggi"); if (!el) return; const b = B[delGiorno()], sf = sfidaDi(b);
    el.innerHTML = `<h3>😂 La barzelletta di oggi</h3><p class="bz-ot">${FM.esc(b.d)}</p>` +
      (b.r ? (oggiScoperta ? `<p class="bz-or">${FM.esc(b.r)}</p>` : `<button type="button" class="mini alt" data-bz="oggi">Tocca per la risposta</button>`) : sf ? `<p class="bz-osfida">${FM.esc(sf)}</p>` : "");
  }
  /* la riga sopra il foglio: apre l'indice e dice in che capitolo si è */
  function disegnaCapitolo() {
    const el = q(".bz-capitolo"); if (!el) return;
    el.innerHTML = `<span>📖 Indice</span><span class="bz-qui">${FM.esc(titolo(cat))} ›</span>`;
  }
  /* l'indice del libro: tutti i capitoli in una griglia, con icona, nome e numero di pagine; in cima «Tutte» e «Preferite».
     Su tre colonne (icona sopra il nome) dai 360 punti di larghezza, su due (icona a fianco) sui telefoni più stretti */
  function htmlIndice() {
    const quante = c => c === "tutte" ? B.length : c === "pref" ? dati().pref.length : DEL_CAPITOLO[c].length;
    return `<div class="bz-indice"><div class="bz-itesta"><h3>📖 Indice</h3><button type="button" class="bz-chiudi" data-bz="chiudi">Torna alla pagina ›</button></div>
      <div class="bz-griglia" role="group" aria-label="Scegli il capitolo">${SCELTE.map(c => `<button type="button" class="bz-cap" data-cat="${c.id}" aria-pressed="${c.id === cat}" aria-label="${FM.esc(c.nome)}, ${quante(c.id)} barzellette"><i aria-hidden="true">${c.icona}</i><span>${FM.esc(c.riga || c.nome)} <small>${quante(c.id)}</small></span></button>`).join("")}</div>
      <p class="bz-da">Le classiche della tradizione popolare e le migliori delle raccolte di casa${caricate < 0 ? " (ora non si caricano: riprova più tardi)" : caricate === 0 ? " (in arrivo…)" : !tutto() ? `: altre ${quanti() - B.length} arrivano mentre leggi` : ""}. A ogni apertura si rimescola. <button type="button" class="bz-vaisiti" data-bz="siti">🔗 Altri siti</button></p></div>`;
  }
  /* come: "av" / "ind" = il foglio gira, "ecco" = compare la risposta, "" = fermo (ridisegno del motore) */
  function disegnaLibro(come) {
    const foglio = q(".bz-foglio"); if (!foglio) return;
    const i = attuale(), b = i >= 0 ? B[i] : null, ind = q('[data-bz="ind"]'), av = q('[data-bz="av"]'), caso = q('[data-bz="caso"]'), racc = q('[data-bz="racc"]');
    if (!b) {
      foglio.innerHTML = `<div class="bz-testa"><span>${FM.esc(titolo(cat))}</span><span style="min-height:44px"></span></div>
        <div class="bz-corpo"><p class="bz-vuoto">${cat === "pref" ? "Qui arrivano le tue preferite.<br>Tocca ☆ sulle barzellette che ti fanno ridere di più!" : "Nessuna barzelletta qui."}</p></div><div class="bz-num">—</div>`;
    } else {
      segnaVisto(i); const pref = dati().pref.includes(CHIAVI[i]), coperta = !!b.r && !scoperta, sf = sfidaDi(b);
      foglio.innerHTML = `<div class="bz-testa"><span>${FM.esc(titolo(b.c))}</span><button type="button" class="bz-stella" data-bz="stella" aria-pressed="${pref}" aria-label="${pref ? "Togli dalle preferite" : "Metti tra le preferite"}">${pref ? "⭐" : "☆"}</button></div>
        <div class="bz-corpo${come === "av" ? " bz-av" : come === "ind" ? " bz-ind" : ""}" aria-live="polite"><p class="bz-d">${FM.esc(b.d)}</p>${b.r ? (coperta ? `<button type="button" class="bz-scopri" data-bz="scopri">👆 Tocca per la risposta</button>` : `<p class="bz-r${come === "ecco" ? " bz-ecco" : ""}">${FM.esc(b.r)}</p>`) : sf ? `<p class="bz-sfida">${FM.esc(sf)}</p>` : ""}${b.s && !coperta ? `<p class="bz-sp">💡 ${FM.esc(b.s)}</p>` : ""}${CAP[b.c] && CAP[b.c].nota ? `<p class="bz-fonte">📜 ${FM.esc(CAP[b.c].nota)}</p>` : ""}</div>
        <div class="bz-num">${pos + 1} di ${lista.length}</div>`;
    }
    if (ind) ind.disabled = !b || pos <= 0;
    if (av) av.disabled = !b || pos >= lista.length - 1;
    if (caso) caso.disabled = lista.length < 2;
    if (racc) { const fatta = !!b && inviata === CHIAVI[i]; racc.disabled = !b || fatta; racc.textContent = fatta ? "Inviata ✓" : "📣 Raccontala alla famiglia"; }
  }
  function disegna() {
    if (!radice) return;
    if (vista === "indice") { radice.innerHTML = `<div class="bz">${htmlIndice()}</div>`; return; }
    radice.innerHTML = `<div class="bz"><div class="card bz-oggi" data-bz="oggi"></div>
      <button type="button" class="alt bz-capitolo" data-bz="indice"></button>
      <div class="bz-foglio" data-bz="foglio"></div>
      <div class="bz-nav"><button type="button" data-bz="ind">‹ Indietro</button><button type="button" data-bz="av">Avanti ›</button></div>
      <div class="bz-az"><button type="button" class="alt" data-bz="caso">🎲 A caso</button>${FM.chatAttiva && FM.chatAttiva() ? `<button type="button" class="alt" data-bz="racc">📣 Raccontala alla famiglia</button>` : ""}</div>
      <div class="card bz-siti" id="bzSiti"><h3>🔗 Altre barzellette: i siti</h3><p class="mut">Un tocco apre il sito, fuori dall'app. I testi sono dei loro editori: qui non li copiamo.</p>${sitiHtml()}</div></div>`;
    disegnaOggi(); disegnaCapitolo(); disegnaLibro("");
  }
  /* l'indice si porta subito sotto la testata dell'app (sopra ci sono i tasti animati e «‹ indietro»), così si vede tutto */
  const inCima = () => { try { const c = q(".bz-indice"), t = document.querySelector("header"), sotto = t && getComputedStyle(t).position === "sticky" ? t.getBoundingClientRect().bottom : 0; if (c) window.scrollBy(0, c.getBoundingClientRect().top - sotto - 8); else window.scrollTo(0, 0); } catch (e) {} };
  /* dopo la scelta di un capitolo il foglio arriva in vista (sotto la testata dell'app) */
  const alFoglio = () => { try { const c = q(".bz-capitolo"), t = document.querySelector("header"), sotto = t && getComputedStyle(t).position === "sticky" ? t.getBoundingClientRect().bottom : 0;
    if (c) window.scrollBy(0, c.getBoundingClientRect().top - sotto - 8); } catch (e) {} };

  /* ---------- azioni ---------- */
  function vai(delta) {
    const p = pos + delta; if (!lista.length || p < 0 || p >= lista.length) return;
    pos = p; scoperta = false; inviata = ""; disegnaLibro(delta > 0 ? "av" : "ind"); segnaTraPoco(); serveAltro();
  }
  function aCaso() {
    if (lista.length < 2) return; /* a caso, ma tra le meno lette di recente */
    const altre = lista.map((x, k) => k).filter(k => k !== pos), meno = Math.min(...altre.map(k => quando(lista[k]))), tra = altre.filter(k => quando(lista[k]) === meno);
    const p = tra[Math.floor(Math.random() * tra.length)];
    const verso = p > pos ? "av" : "ind"; pos = p; scoperta = false; inviata = ""; disegnaLibro(verso); segnaTraPoco();
  }
  function scopri() { const i = attuale(); if (i < 0 || !B[i].r || scoperta) return; scoperta = true; disegnaLibro("ecco"); }
  function stella() {
    /* finché ci sono volumi da scaricare si tengono anche le preferite che non si vedono; a libro completo si ripuliscono */
    const i = attuale(); if (i < 0) return; const k = CHIAVI[i], pref = tutto() ? dati().pref : prefTutte(), c = pref.indexOf(k);
    if (c >= 0) pref.splice(c, 1); else pref.push(k);
    salva(pref); disegnaLibro(""); /* dopo il salvataggio il motore può aver ridisegnato la pagina: si aggiorna quella in vista */
  }
  function racconta() {
    const i = attuale(); if (i < 0 || inviata === CHIAVI[i] || typeof FM.invia !== "function") return; const b = B[i];
    if (!confirm("Mando questa barzelletta nella chat di famiglia?")) return;
    FM.invia("😂 " + b.d + (b.r ? "\n" + b.r : sfidaDi(b) ? "\n" + sfidaDi(b) : "")); inviata = CHIAVI[i]; scoperta = true; disegnaLibro("");
  }

  /* ---------- le raccolte di casa (17/12/2026): a volumi, scaricati mentre si legge ----------
     barzellette-testi.json (accanto al modulo) ha il primo volume (400 testi, i migliori di ogni capitolo) e i numeri del libro intero;
     barzellette-testi-2.json, -3… gli altri. Il primo si legge all'arrivo del modulo (la pagina lo aspetta al massimo 4 secondi);
     gli altri uno alla volta, quando nel capitolo aperto restano meno di 15 pagine da leggere (o per le preferite che non ci sono ancora).
     I testi nuovi vanno in coda ai capitoli (mescolati), senza cambiare la pagina in vista. Senza rete: l'ultima copia del service worker.
     Ogni testo è ripulito prima dell'uso (solo capitoli noti, stringhe corte, niente doppioni di chiave). */
  const QUI = (() => { try { return String(document.currentScript.src || "").replace(/[^/]*$/, ""); } catch (e) { return ""; } })();
  let caricate = 0, inAttesa = 0, basta = false; /* caricate: 0 = in arrivo, 1 = arrivate, -1 = non arrivate (si resta con le classiche) */
  let VOLUMI = 1, prossimo = 2, inCorso = null, sbagliato = 0;
  const tutto = () => caricate === 1 && prossimo > VOLUMI;
  function leggi(j) {
    const caps = j && typeof j === "object" && j.capitoli && typeof j.capitoli === "object" ? j.capitoli : null; if (!caps) return 0;
    const ok = x => typeof x === "string" && x.trim() && x.length <= 300, tn = Object.create(null); let n = 0;
    CHIAVI.forEach(k => { tn[k] = 1; });
    CAPITOLI.forEach(({ id: c }) => { const l = caps[c]; if (!Array.isArray(l) || c === "scioglilingua") return;
      l.forEach(v => { if (!Array.isArray(v) || !ok(v[0]) || (v[1] && !ok(v[1])) || (v[2] && typeof v[2] !== "string")) return;
        const b = { c, d: v[0].trim(), x: 1 }; if (v[1]) b.r = v[1].trim(); if (v[2]) b.s = String(v[2]).trim().slice(0, 400);
        const k = chiave(b); if (tn[k]) return; tn[k] = 1; B.push(b); n++; }); });
    return n;
  }
  function primo(j) {
    if (!j || typeof j !== "object") return 0;
    VOLUMI = Math.max(1, Math.min(60, Math.floor(+j.volumi) || 1)); TOTALE = Math.max(0, Math.min(50000, Math.floor(+j.totale) || 0));
    const n = leggi(j); if (n) indicizza(); return n;
  }
  function arrivate(n) {
    caricate = n > 0 ? 1 : -1;
    /* la pagina aspettava il file (al massimo 4 secondi): ora si apre, già con il primo volume */
    if (inAttesa) { clearTimeout(inAttesa); inAttesa = 0; if (radice && radice.isConnected && FM.moduli && FM.moduli[ID]) FM.moduli[ID].pagina(radice); return; }
    if (n <= 0 || !avviato) return;
    /* arrivate dopo: il libro si rimescola, ma la pagina in vista resta quella (diventa la prima del capitolo rimescolato) */
    const i = attuale(), sc = scoperta; mescola(); scegli(cat); if (!lista.length) scegli("tutte");
    if (i >= 0 && lista.includes(i)) { lista = [i].concat(lista.filter(x => x !== i)); pos = 0; scoperta = sc; }
    if (radice && radice.isConnected) disegna();
  }
  const pronto = (QUI && typeof fetch === "function" ? fetch(QUI + ID + "-testi.json").then(r => r.ok ? r.json() : null).then(j => primo(j), () => 0) : Promise.resolve(0)).then(arrivate, () => arrivate(0));
  /* un volume arrivato durante la lettura: in coda a ogni capitolo (mescolato), a «Tutte» a turno tra i capitoli, e alla pagina aperta */
  function accoda(nuovi) {
    if (!nuovi.length) return;
    const per = Object.create(null); mescolati(nuovi).forEach(i => { (per[B[i].c] = per[B[i].c] || []).push(i); });
    const giro = []; for (let r = 0; giro.length < nuovi.length; r++) mescolati(Object.keys(per)).forEach(c => { if (r < per[c].length) giro.push(per[c][r]); });
    Object.keys(per).forEach(c => { DEL_CAPITOLO[c].push(...per[c]); }); MISTE.push(...giro);
    if (!avviato) return;
    const prima = lista.length;
    if (cat === "tutte") lista.push(...giro); else if (per[cat]) lista.push(...per[cat]);
    else if (cat === "pref") { const i = attuale(); lista = elencoDi("pref"); const p = lista.indexOf(i); pos = p >= 0 ? p : 0; }
    if (!radice || !radice.isConnected) return;
    if (vista === "indice") return disegna();
    if (!prima || cat === "pref") return disegnaLibro("");
    const nm = q(".bz-num"), av = q('[data-bz="av"]'); if (nm) nm.textContent = `${pos + 1} di ${lista.length}`; if (av) av.disabled = pos >= lista.length - 1;
  }
  function caricaAltro() {
    if (inCorso) return inCorso;
    if (caricate !== 1 || prossimo > VOLUMI || Date.now() - sbagliato < 30000 || typeof fetch !== "function") return Promise.resolve(false);
    const n = prossimo;
    return (inCorso = fetch(QUI + ID + "-testi-" + n + ".json").then(r => r.ok ? r.json() : Promise.reject(new Error("" + r.status))).then(j => {
      inCorso = null; prossimo = n + 1; const da = B.length; if (leggi(j)) accoda(indicizza(da)); return true;
    }, () => { inCorso = null; sbagliato = Date.now(); return false; }));
  }
  /* servono altri testi? Quando nel capitolo aperto ne restano pochi da leggere, o mancano delle preferite */
  function serveAltro() {
    if (!avviato || tutto()) return;
    if (lista.length - pos <= 15 || (cat === "pref" && prefMancanti())) caricaAltro().then(ok => { if (ok) serveAltro(); });
  }
  const caricaTutte = () => caricaAltro().then(ok => ok && !tutto() ? caricaTutte() : tutto());

  FM.registra({
    id: ID, nome: "Libro delle barzellette", icona: "😂",
    /* i tasti animati in cima alla pagina, con i numeri veri del libro */
    tasti() { const np = dati().pref.length; return { lab: "Libro delle barzellette: tasti per quella di oggi, l'indice, una a caso e le preferite", titolo: "da dove cominci a ridere?",
      tes: [["😂", "di oggi", "una al giorno", "oggi", "batte"], ["📖", "indice", CAPITOLI.length + " capitoli", "indice", "dondola"], ["🎲", "a caso", quanti() + " in tutto", "caso", "gira"], ["⭐", "preferite", np ? np + (np === 1 ? " stella" : " stelle") : "ancora nessuna", "preferite", "salta", np || ""]] }; },
    /* i tasti del disegno in alto: quella di oggi, l'indice, una a caso, le preferite */
    azione(a) { if (!radice || !radice.isConnected) return; const tocca = sel => { const x = radice.querySelector(sel); if (x) x.click(); return !!x; };
      if (a === "oggi") { if (vista !== "libro") tocca('[data-bz="chiudi"]'); const o = radice.querySelector(".bz-oggi"); if (o) { o.scrollIntoView({ behavior: "smooth", block: "center" }); tocca('.bz-oggi [data-bz="oggi"]'); } return; }
      if (a === "indice") { if (vista !== "indice") tocca('[data-bz="indice"]'); return; }
      if (a === "caso") { if (vista !== "libro") tocca('[data-bz="chiudi"]'); tocca('[data-bz="caso"]'); const f = radice.querySelector(".bz-foglio"); if (f) f.scrollIntoView({ behavior: "smooth", block: "center" }); return; }
      if (a === "preferite") { if (vista !== "indice") tocca('[data-bz="indice"]'); tocca('[data-cat="pref"]'); } },
    fonti: FONTI, elenco: B, classiche: CLASSICHE, pronto: () => pronto.then(() => caricate), caricaTutte, volumi: () => ({ volumi: VOLUMI, scaricati: prossimo - 1, totale: quanti() }), chiave, delGiorno, ordine: c => (c === "tutte" ? MISTE : DEL_CAPITOLO[c] || []).slice(), visti: () => Object.assign({}, visti), capitoli: CAPITOLI.map(c => ({ id: c.id, nome: c.nome, icona: c.icona })), /* per le prove e per chi volesse riusare i testi */
    riassunto() { return "oggi: " + taglia(piano(B[delGiorno()].d), 34); },
    pagina(el) {
      stile(); radice = el;
      if (caricate === 0 && !avviato && !basta) { /* le raccolte di casa stanno arrivando: si aspetta un poco, così la barzelletta di oggi non cambia sotto gli occhi */
        el.innerHTML = `<div class="bz"><p class="bz-vuoto" style="padding:40px 0">📖 Apro il libro…</p></div>`;
        if (!inAttesa) inAttesa = setTimeout(() => { inAttesa = 0; if (radice && radice.isConnected && FM.moduli && FM.moduli[ID]) { basta = true; FM.moduli[ID].pagina(radice); } }, 4000);
        return; }
      /* apertura vera (non un ridisegno del motore dopo un salvataggio): si rimescola e si riparte dalla prima pagina del capitolo */
      const ap = typeof FM.aperture === "function" ? FM.aperture() : 0; /* il motore conta le aperture: un ridisegno non le cambia */
      if (!avviato || ap !== apertura) { const c0 = avviato ? cat : ((dati().seg || {}).c || "tutte"); avviato = true; apertura = ap; mescola(); scegli(typeof c0 === "string" ? c0 : "tutte"); if (!lista.length) scegli("tutte"); vista = "libro"; }
      disegna();
      el.onclick = e => {
        const c = e.target.closest("[data-cat]"); if (c) { scegli(c.dataset.cat); vista = "libro"; disegna(); segnaTraPoco(); alFoglio(); return; }
        const t = e.target.closest("[data-bz]"); if (!t) return; const a = t.dataset.bz;
        if (a === "indice") { vista = "indice"; disegna(); inCima(); return; }
        if (a === "chiudi") { vista = "libro"; disegna(); alFoglio(); return; }
        if (a === "siti") { vista = "libro"; disegna(); const c = el.querySelector("#bzSiti"); if (c) { try { c.scrollIntoView({ block: "start", behavior: "smooth" }); } catch (e2) { c.scrollIntoView(); } } return; }
        if (a === "oggi") { if (!oggiScoperta) { oggiScoperta = true; disegnaOggi(); } return; }
        if (a === "ind") return vai(-1);
        if (a === "av") return vai(1);
        if (a === "caso") return aCaso();
        if (a === "racc") return racconta();
        if (a === "stella") return stella();
        if (a === "scopri") return scopri();
        if (a === "foglio") { if (Date.now() - saltaTocco < 450) return; scopri(); } /* un tocco sul foglio scopre la risposta (non subito dopo uno scorrimento) */
      };
      /* scorrimento col dito sul foglio: a sinistra avanti, a destra indietro. Il gesto resta del libro (non apre il menu dell'app) */
      let x0 = null, y0 = 0;
      el.ontouchstart = e => { if (!e.target.closest || !e.target.closest(".bz-foglio") || !e.touches || !e.touches[0]) { x0 = null; return; } e.stopPropagation(); x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; };
      el.ontouchend = e => { if (x0 == null) return; e.stopPropagation(); const p = e.changedTouches && e.changedTouches[0]; if (!p) { x0 = null; return; }
        const dx = p.clientX - x0, dy = p.clientY - y0; x0 = null; if (Math.abs(dx) < 50 || Math.abs(dy) > 60) return;
        saltaTocco = Date.now(); vai(dx < 0 ? 1 : -1); };
      el.ontouchcancel = () => { x0 = null; };
    }
  });
})();
