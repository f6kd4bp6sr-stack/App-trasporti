/* Ampliamento «Libro delle barzellette» (sezione ⭐ angolo): una barzelletta al giorno e un libro da sfogliare,
   una barzelletta per pagina, scritta grande. La risposta resta coperta finché non si tocca il foglio.
   Il libro è diviso in capitoli (colmi, indovinelli, scioglilingua, tranelli…): si scelgono dall'«Indice».
   Dati propri (FM.datiModulo): solo le preferite (chiavi stabili dei testi). Il segnalibro (categoria e pagina) resta sul telefono:
   così sfogliare non fa partire una sincronizzazione a ogni pagina.
   I testi sono giochi di parole della tradizione orale italiana (colmi, indovinelli, freddure) e testi originali:
   nessun personaggio protetto, nessun nome di persona vera. Per aggiungerne: vedi LEGGIMI.md. */
(function () {
  const ID = "barzellette";

  /* ---------- i testi: per ogni capitolo un elenco di [domanda, risposta]; senza risposta separata basta [testo].
     Un capitolo nuovo va aggiunto qui e in CAPITOLI (più sotto), con almeno 15 testi ---------- */
  const toc = (chi, finale) => ["Toc toc!\n— Chi è?\n— " + chi + ".\n— " + chi + " chi?", "— " + finale];
  const TESTI = {
    colmi: [
      ["Qual è il colmo per un giardiniere?", "Piantare in asso gli amici."],
      ["Qual è il colmo per un idraulico?", "Non capire un tubo."],
      ["Qual è il colmo per un pizzaiolo?", "Avere una figlia che si chiama Margherita."],
      ["Qual è il colmo per un astronauta?", "Non avere spazio in casa."],
      ["Qual è il colmo per un matematico?", "Dare i numeri."],
      ["Qual è il colmo per un dentista?", "Restare a bocca aperta."],
      ["Qual è il colmo per un pescatore?", "Non sapere che pesci pigliare."],
      ["Qual è il colmo per una sarta?", "Perdere il filo del discorso."],
      ["Qual è il colmo per un fotografo?", "Non essere obiettivo."],
      ["Qual è il colmo per un batterista?", "Ritrovarsi con le batterie scariche."],
      ["Qual è il colmo per un ascensore?", "Avere una giornata piena di alti e bassi."],
      ["Qual è il colmo per una parrucchiera?", "Avere un diavolo per capello."],
      ["Qual è il colmo per un muratore?", "Parlare al muro."],
      ["Qual è il colmo per un cuoco?", "Combinarne di cotte e di crude."],
      ["Qual è il colmo per un meteorologo?", "Cadere dalle nuvole."],
      ["Qual è il colmo per un oculista?", "Non vedere l'ora di andare in vacanza."],
      ["Qual è il colmo per un nuotatore?", "Fare un buco nell'acqua."],
      ["Qual è il colmo per un palloncino?", "Darsi un sacco di arie."],
      ["Qual è il colmo per un orologiaio?", "Non avere mai un minuto libero."],
      ["Qual è il colmo per un falegname?", "Dormire come un ciocco."],
      ["Qual è il colmo per una pittrice?", "Passare la notte in bianco."],
      ["Qual è il colmo per una scala?", "Non essere all'altezza."],
      ["Qual è il colmo per uno specchio?", "Non riflettere prima di parlare."],
      ["Qual è il colmo per un bibliotecario?", "Voler voltare pagina."],
      ["Qual è il colmo per un macchinista?", "Perdere il treno."],
      ["Qual è il colmo per un chitarrista?", "Essere giù di corda."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Qual è il colmo per un elettricista?", "Non essere al corrente di niente."],
      ["Qual è il colmo per un pompiere?", "Fare fuoco e fiamme."],
      ["Qual è il colmo per un pasticciere?", "Combinare pasticci."],
      ["Qual è il colmo per un carpentiere?", "Avere un chiodo fisso."],
      ["Qual è il colmo per una panettiera?", "Avere sempre le mani in pasta."],
      ["Qual è il colmo per un pilota?", "Avere la testa fra le nuvole."],
      ["Qual è il colmo per un sub?", "Avere l'acqua alla gola."],
      ["Qual è il colmo per una sveglia?", "Addormentarsi sul più bello."],
      ["Qual è il colmo per un libro giallo?", "Diventare rosso di vergogna."],
      ["Qual è il colmo per un mago?", "Restare incantato."],
      ["Qual è il colmo per un fabbro?", "Battere la fiacca."],
      /* aggiunte del 9 dicembre (quarto giro: colmi, battute e freddure nuove, riscritte da noi): in pagina sono mescolate alle altre */
      ["Qual è il colmo per un calzolaio?", "Fare le scarpe a un amico."],
      ["Qual è il colmo per un barbiere?", "Cercare il pelo nell'uovo."],
      ["Qual è il colmo per un contadino?", "Restare al verde."],
      ["Qual è il colmo per un veterinario?", "Avere una fame da lupi e una febbre da cavallo."],
      ["Qual è il colmo per una maestra?", "Non avere voce in capitolo."],
      ["Qual è il colmo per un cantante?", "Prendere una stecca… al biliardo."],
      ["Qual è il colmo per un pianista?", "Perdere le chiavi. Anche quella di violino."],
      ["Qual è il colmo per una violinista?", "Essere tesa come una corda."],
      ["Qual è il colmo per un direttore d'orchestra?", "Non avere mai tempo."],
      ["Qual è il colmo per un pagliaccio?", "Avere il naso rosso… per il raffreddore."],
      ["Qual è il colmo per una ciclista?", "Parlare a ruota libera."],
      ["Qual è il colmo per un maratoneta?", "Arrivare in ritardo."],
      ["Qual è il colmo per un marinaio?", "Perdere la bussola in salotto."],
      ["Qual è il colmo per un sarto?", "Tagliare corto."],
      ["Qual è il colmo per una dottoressa?", "Avere tanti pazienti e poca pazienza."],
      ["Qual è il colmo per un farmacista?", "Avere la ricetta giusta… ma quella della torta."],
      ["Qual è il colmo per un gallo?", "Dormire fino a mezzogiorno."],
      ["Qual è il colmo per una lumaca?", "Prendere una multa per eccesso di velocità."],
      ["Qual è il colmo per una pecora?", "Contare le persone per addormentarsi."],
      ["Qual è il colmo per un orso?", "Soffrire d'insonnia in inverno."],
      ["Qual è il colmo per una zebra?", "Attraversare fuori dalle strisce."],
      ["Qual è il colmo per un orologio?", "Perdere tempo."],
      ["Qual è il colmo per un telefono?", "Sentirsi giù di carica."],
      ["Qual è il colmo per una lampadina?", "Non avere nemmeno un'idea."],
      ["Qual è il colmo per un frigorifero?", "Prendere il raffreddore."],
      ["Qual è il colmo per un ombrello?", "Avere paura dell'acqua."],
      ["Qual è il colmo per una scopa?", "Essere allergica alla polvere."],
      ["Qual è il colmo per un semaforo?", "Diventare rosso di vergogna, verde d'invidia e giallo di paura. Tutto in un minuto."],
      ["Qual è il colmo per un tappeto?", "Sentirsi a terra."],
      ["Qual è il colmo per un calendario?", "Avere i giorni contati."],
      ["Qual è il colmo per un fantasma?", "Avere paura del buio."],
      ["Qual è il colmo per un re?", "Perdere la corona… dal dentista."],
      ["Qual è il colmo per un gelataio?", "Restare di ghiaccio."],
      ["Qual è il colmo per un autista?", "Perdere la pazienza e non trovarla nemmeno nel bagagliaio."],
      ["Qual è il colmo per una poetessa?", "Andare a capo senza motivo."],
      ["Qual è il colmo per un giornalista?", "Non fare notizia."],
      ["Qual è il colmo per un investigatore?", "Non trovare gli occhiali che ha sul naso."],
      ["Qual è il colmo per una sciatrice?", "Vedere i suoi piani andare a valle."],
      ["Qual è il colmo per un tennista?", "Non prendere mai la palla al balzo."],
      ["Qual è il colmo per una tuffatrice?", "Tuffarsi nello studio."]
    ],
    indovinelli: [
      ["Ha i denti ma non morde. Che cos'è?", "Il pettine."],
      ["Più è nera, più è pulita. Che cos'è?", "La lavagna."],
      ["Ha due lancette e cammina sempre, ma non fa mai un passo. Che cos'è?", "L'orologio."],
      ["Ha il collo ma non ha la testa. Che cos'è?", "La bottiglia."],
      ["Più ne togli e più diventa grande. Che cos'è?", "La buca."],
      ["Parla senza bocca e racconta senza voce: lo apri e ti porta lontano. Che cos'è?", "Il libro."],
      ["Tutti lo sanno aprire, nessuno lo sa richiudere. Che cos'è?", "L'uovo."],
      ["Cade sempre ma non si fa mai male. Che cos'è?", "La pioggia."],
      ["Ha un occhio solo ma non vede. Che cos'è?", "L'ago."],
      ["Di giorno sono piene, di notte sono vuote. Che cosa sono?", "Le scarpe."],
      ["Quando è più caldo, è più fresco. Che cos'è?", "Il pane."],
      ["Più asciuga e più si bagna. Che cos'è?", "L'asciugamano."],
      ["Ha città senza case, fiumi senza acqua e boschi senza alberi. Che cos'è?", "La carta geografica."],
      ["È tuo, ma gli altri lo usano più di te. Che cos'è?", "Il tuo nome."],
      ["Ha un letto ma non dorme, corre sempre ma non ha gambe. Che cos'è?", "Il fiume."],
      ["Quale mese ha 28 giorni?", "Tutti!"],
      ["Gira tutto il mondo restando sempre nel suo angolo. Che cos'è?", "Il francobollo."],
      ["Quando c'è il sole ti segue dappertutto, ma non fa mai rumore. Che cos'è?", "La tua ombra."],
      ["Ha i tasti ma non è un computer, ha la coda ma non è un animale. Che cos'è?", "Il pianoforte a coda."],
      ["Ha il cappello ma non ha la testa, ha un piede solo ma non ha la scarpa. Che cos'è?", "Il fungo."],
      ["Ha quattro gambe ma non sa camminare. Che cos'è?", "Il tavolo."],
      ["Più ce n'è e meno ci vedi. Che cos'è?", "Il buio."],
      ["Se dici il mio nome, non ci sono più. Chi sono?", "Il silenzio."],
      ["Sale sempre e non scende mai. Che cos'è?", "L'età."],
      ["Vola senza ali e piange senza occhi. Che cos'è?", "La nuvola."],
      ["Ha la corona ma non è un re, ha le radici ma non è una pianta. Che cos'è?", "Il dente."],
      ["Ha il cuore ma non batte, ha le foglie ma non è un albero. Che cos'è?", "Il carciofo."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Ha il collo e le braccia, ma non ha né testa né mani. Che cos'è?", "La camicia."],
      ["Entra dalla finestra senza aprirla e attraversa il vetro senza romperlo. Che cos'è?", "La luce."],
      ["È piena di buchi, eppure trattiene l'acqua. Che cos'è?", "La spugna."],
      ["Si può rompere senza toccarla e senza farla cadere. Che cos'è?", "La promessa."],
      ["Sale e scende le scale tutto il giorno senza muoversi mai. Che cos'è?", "La ringhiera."],
      ["La butti quando ti serve e la tiri su quando non ti serve più. Che cos'è?", "L'ancora."],
      ["Va avanti e indietro tutto il giorno, ma non si sposta mai da lì. Che cos'è?", "La porta."],
      ["Ha dodici figli, e ogni figlio ha una trentina di nipotini. Chi è?", "L'anno, con i mesi e i giorni."],
      ["Attraversa il fiume ogni giorno e non si bagna mai. Che cos'è?", "Il ponte."]
    ],
    animali: [
      ["Che cosa fa un gallo in mezzo al mare?", "Galleggia!"],
      ["Qual è il colmo per un'ape?", "Andare in luna di miele."],
      ["Qual è il colmo per un pesce?", "Perdersi in un bicchier d'acqua."],
      ["Qual è il colmo per una giraffa?", "Essere nei guai fino al collo."],
      ["Qual è il colmo per un cane?", "Avere una fame da lupi."],
      ["Qual è il colmo per un gatto?", "Fare una vita da cani."],
      ["Qual è il colmo per una chiocciola?", "Sentirsi dire: «Esci un po' di casa!»"],
      ["Una chiocciola sale sul guscio di una tartaruga e grida:", "«Piano, piano! Così mi vola via il cappello!»"],
      ["Perché in autunno gli uccelli volano verso sud?", "Perché a piedi ci metterebbero troppo!"],
      ["Che cosa fa un gatto davanti al computer?", "Cerca il mouse!"],
      ["Qual è il pesce che fa le fusa?", "Il pesce gatto."],
      ["Qual è l'uccello che lavora nei cantieri?", "La gru."],
      ["Qual è il colmo per un pinguino?", "Non riuscire a rompere il ghiaccio con i nuovi amici."],
      ["Che cosa fa una pecora in piscina?", "Il beee-gno!"],
      ["Perché il millepiedi arriva sempre tardi a scuola?", "Perché deve allacciarsi mille scarpe."],
      ["Qual è il colmo per una tartaruga?", "Prendere la multa per eccesso di velocità."],
      ["Perché il ragno è un mago del computer?", "Perché passa le giornate sulla rete."],
      ["Qual è il colmo per un canguro?", "Restare con le tasche vuote."],
      ["Che film guardano le mucche al cinema?", "I muuu-sical!"],
      ["Qual è il cane che sa cantare?", "Il can-tante!"],
      ["Qual è il colmo per un cavallo?", "Avere una febbre da cavallo."],
      ["Qual è il colmo per un pollo?", "Avere la pelle d'oca."],
      ["Qual è il colmo per un elefante?", "Avere la memoria corta."],
      ["Qual è il colmo per un porcospino?", "Avere un problema spinoso."],
      ["Qual è il colmo per un'aquila?", "Soffrire di vertigini."],
      ["Qual è il colmo per un camaleonte?", "Combinarne di tutti i colori."],
      ["Dove vanno in vacanza i gatti?", "Alle Miao-ldive!"],
      ["Qual è il gioiello preferito dai conigli?", "L'anello a 24 carote."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Qual è il pesce più spiritoso?", "Il pesce pagliaccio."],
      ["Perché la giraffa ha il collo così lungo?", "Perché ha la testa lontanissima dal corpo!"],
      ["Che cosa fa una mucca sotto la pioggia?", "Latte annacquato!"],
      ["Due pulci escono dal cinema. Una chiede all'altra:", "«Andiamo a piedi o prendiamo un cane?»"],
      ["Qual è il colmo per un ghiro?", "Soffrire d'insonnia."],
      ["Qual è il colmo per un ragno?", "Restare con un pugno di mosche."],
      ["Qual è il colmo per un lombrico?", "Fare un discorso senza capo né coda."],
      ["Dove attraversa la strada una zebra?", "Sulle strisce, naturalmente: le porta sempre con sé!"],
      ["Qual è il colmo per un coccodrillo?", "Piangere lacrime vere."],
      ["Come si chiama un dinosauro che dorme sempre?", "Dino-ronfo!"],
      ["Perché gli elefanti non vanno in bicicletta?", "Perché non hanno il pollice per suonare il campanello!"],
      ["Come fai a capire se nel frigorifero c'è stato un elefante?", "Dalle impronte nel burro!"],
      /* aggiunte del 9 dicembre (quarto giro: colmi, battute e freddure nuove, riscritte da noi): in pagina sono mescolate alle altre */
      ["Qual è l'uccello più puntuale?", "Il cucù. Quello dell'orologio."],
      ["Qual è il pesce che non sa nuotare?", "Il pesce d'aprile."],
      ["Che cosa guarda una mucca al cinema?", "Un film muuuto."],
      ["Che cosa dice una lumaca in groppa a una tartaruga?", "«Tieniti forte, si vola!»"],
      ["Che cosa fa un'ape in palestra?", "Zzzumba."],
      ["Qual è il ballo preferito dai canguri?", "L'hip hop."],
      ["Che materia preferisce il gatto a scuola?", "Miagologia."],
      ["Qual è lo sport preferito dalle zanzare?", "Il pungilato."],
      ["Che cosa mangia un pinguino a merenda?", "Un ghiacciolo. Tutto l'anno."],
      ["Che cosa fa un gufo all'una di notte?", "Le ore piccole. Come sempre."],
      ["Come si riconosce una rana educata?", "Dice sempre «gra… zie»."],
      ["Che cosa fa un cane con il giornale?", "Legge le notizie… fresche di ciotola."],
      ["Qual è l'animale più forte a nascondino?", "Il camaleonte. Infatti stiamo ancora cercando l'ultimo."]
    ],
    scuola: [
      ["Che cosa dice lo zero all'otto?", "«Bella cintura!»"],
      ["Perché il libro di matematica è sempre triste?", "Perché è pieno di problemi."],
      ["La maestra chiede: «Dove fu firmata la pace tra i due re?»", "«In fondo alla pagina, maestra!»"],
      ["«Maestra, si può essere sgridati per una cosa che non si è fatta?»\n«Certo che no.»", "«Meno male: non ho fatto i compiti!»"],
      ["Qual è il colmo per una gomma?", "Cancellare un appuntamento."],
      ["Qual è il colmo per un righello?", "Non rigare dritto."],
      ["Qual è il colmo per un compasso?", "Non riuscire mai a far quadrare i conti."],
      ["«Perché sei arrivata tardi a scuola?»\n«Per colpa del cartello.»\n«Quale cartello?»", "«Quello con scritto: “Scuola: rallentare”.»"],
      ["La maestra: «Se ho 5 mele in una mano e 6 nell'altra, che cosa ho?»", "«Delle mani enormi, maestra!»"],
      ["La maestra: «Qual è il plurale di “bambino”?»", "«Gemelli!»"],
      ["«Perché hai portato una scala a scuola?»", "«Perché voglio andare alle superiori!»"],
      ["Che cosa dice la lavagna al gesso?", "«Smettila, mi fai il solletico!»"],
      ["Qual è il colmo per una maestra di musica?", "Dover mettere una nota sul registro."],
      ["Qual è il colmo per un maestro di geografia?", "Perdere la bussola."],
      ["Qual è il colmo per un vocabolario?", "Restare senza parole."],
      ["La maestra: «Dimmi due pronomi.»", "«Chi? Io?»\n«Bravissimo!»"],
      ["Quale lettera dell'alfabeto si può bere?", "La T: il tè!"],
      ["Che materia studiano i pulcini?", "La pio-logia!"],
      ["La maestra: «Qual è il futuro di “io sbadiglio”?»", "«Io dormo!»"],
      ["La maestra: «Dimmi un animale che comincia per G.»\n«Il gatto.»\n«Bene. Un altro?»", "«Un altro gatto!»"],
      ["Qual è il colmo per un quaderno a quadretti?", "Uscire dalle righe."],
      ["Qual è il colmo per un evidenziatore?", "Voler passare inosservato."],
      ["«Maestra, il cane mi ha mangiato il compito.»\n«E tu che cosa hai fatto?»", "«Gli ho dato anche il libro: aveva ancora fame!»"],
      ["Che cosa fa un punto esclamativo quando si arrabbia?", "Alza la voce!"],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Qual è il colmo per una matita?", "Avere poco temperamento."],
      ["Qual è il colmo per uno zaino?", "Avere sempre qualcuno alle spalle."],
      ["La maestra: «Chi sa dirmi chi ha scoperto l'America?»", "«Io no di sicuro, maestra: non mi sono mai mosso dal banco!»"],
      ["«Perché hai dato un morso al compito di matematica?»", "«La maestra ha detto che era pane per i miei denti!»"],
      ["Che cosa dice il quaderno alla penna?", "«Tu sì che lasci il segno!»"],
      ["«Quanto fa tre per tre?»\n«Nove.»\n«Brava! E nove per nove?»", "«Troppo, maestra!»"],
      ["La maestra: «Che cos'è una linea retta?»", "«Una linea che non ha ancora studiato le curve!»"],
      ["«Sai contare fino a dieci?»\n«Sì: uno, due, tre… otto, nove, dieci!»\n«Brava. E dopo il dieci?»", "«Il fante, la donna e il re!»"],
      /* aggiunte del 9 dicembre (quarto giro: colmi, battute e freddure nuove, riscritte da noi): in pagina sono mescolate alle altre */
      ["La maestra: «Ditemi una cosa che cento anni fa non esisteva.»", "«Io!»"],
      ["«Perché hai scritto il tema così piccolo?»", "«Così gli errori si vedono meno.»"],
      ["«Quanto fa otto diviso due?»", "«Dipende: tagliato di traverso fa due zeri, tagliato in piedi fa due tre.»"],
      ["Il maestro: «Dov'è il Monte Bianco?»", "«Non lo so. Io non l'ho toccato!»"],
      ["«Hai copiato dal tuo compagno?»", "«No, maestra: abbiamo avuto la stessa idea. Parola per parola.»"],
      ["«Qual è il tuo animale preferito?» «Il gatto.» «E perché hai scritto solo “gatto” nel tema?»", "«Perché a lui piace il silenzio.»"],
      ["«Chi mi sa dire quanti sono i punti cardinali?»", "«Dipende da quanto è lungo il cardinale.»"]
    ],
    freddure: [
      ["Qual è la città preferita dai ragni?", "Mosca."],
      ["Qual è l'ortaggio più puntuale?", "Il fagiolino: capita sempre a fagiolo."],
      ["Perché il pomodoro non riesce a dormire?", "Perché l'insalata… russa!"],
      ["Che cosa dice un muro a un altro muro?", "«Ci vediamo all'angolo!»"],
      ["Perché il biscotto è andato dal dottore?", "Perché si sentiva a pezzi."],
      ["Perché il chicco di mais non ascolta le barzellette?", "Perché ha paura di scoppiare dal ridere… e diventare un popcorn!"],
      ["Che cosa fa un libro quando ha freddo?", "Si mette la copertina."],
      ["Che cosa fa una nuvola quando ha prurito?", "Cerca un grattacielo."],
      ["Che cosa fa il calendario quando è stanco?", "Si prende qualche giorno di riposo."],
      ["Che cosa dice una scarpa all'altra?", "«Facciamo due passi?»"],
      ["Perché le stelle vanno a scuola?", "Per diventare più brillanti."],
      ["Che cosa fa una lampadina quando ha un'idea?", "Si accende!"],
      ["Che cosa mangia un pupazzo di neve a colazione?", "Latte e fiocchi… di neve!"],
      ["Perché il computer è andato dal dottore?", "Perché aveva preso un virus."],
      ["Perché i calzini vanno sempre in coppia?", "Perché da soli si sentono spaiati."],
      ["Che cosa fanno due orologi quando si incontrano?", "Passano un po' di tempo insieme."],
      ["Ho letto un libro sulla colla: non riuscivo più a staccarmene!"],
      ["Io e il mio letto andiamo d'accordissimo. È la sveglia che non ci capisce!"],
      ["Che cosa fa un semaforo timido?", "Diventa rosso."],
      ["Che cosa fa una foglia a fine giornata?", "Cade dal sonno."],
      ["Che cosa fa un tappeto dopo pranzo?", "Si stende un po'."],
      ["Che cosa fa un ombrello quando non piove?", "Si chiude in se stesso."],
      ["Che cosa fa una cerniera di buon umore?", "Sorride a trentadue denti."],
      ["Quali sono le due note musicali più ricche?", "Sol e Do: insieme fanno un soldo!"],
      ["Che cosa dice il punto alla virgola?", "«Tu fai solo una pausa: qui mi fermo io!»"],
      ["Che cosa dice la colla al foglio?", "«Io e te restiamo uniti!»"],
      ["Che cosa dice l'ago al filo?", "«Seguimi, conosco la strada!»"],
      ["Che cosa dice il tetto alla casa?", "«Tranquilla, ti copro io!»"],
      ["Che cosa dice la sveglia la domenica mattina?", "Niente: finalmente dorme anche lei!"],
      ["Qual è la pianta che non ha bisogno di acqua?", "La pianta del piede."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Perché il telefono è andato dall'oculista?", "Perché aveva perso i contatti."],
      ["Perché la scopa è arrivata in ritardo?", "Perché si era addormentata in un angolo."],
      ["Che cosa dice il francobollo alla busta?", "«Resta con me e ti porto lontano!»"],
      ["Che cosa fa una finestra quando è curiosa?", "Si affaccia."],
      ["Che cosa ordina un orologio al ristorante?", "Un secondo!"],
      ["Ho chiesto al mio cane quanto fa due meno due.", "Non ha detto niente. Bravissimo!"],
      ["Qual è il contrario di «melodia»?", "«Se-lo-tenga»!"],
      ["Che tempo fa dentro la lavatrice?", "Nuvoloso, con panni sparsi."],
      /* aggiunte del 9 dicembre (quarto giro: colmi, battute e freddure nuove, riscritte da noi): in pagina sono mescolate alle altre */
      ["Che cosa dice un semaforo a un'automobile?", "«Non guardarmi: mi sto cambiando.»"],
      ["Che cosa dice una matita a un'altra matita?", "«Ti trovo appuntita!»"],
      ["Che cosa dice la candela al fiammifero?", "«Tu sì che mi accendi la giornata.»"],
      ["Che cosa dice un calzino alla lavatrice?", "«Fammi pure girare, ma poi fammi ritrovare mio fratello.»"],
      ["Che cosa dice il cuscino alla sveglia?", "«Io l'ho fatto addormentare: non rovinare tutto.»"],
      ["Uno gnomo entra in una gelateria.", "Anzi, ci passa sotto."],
      ["Che cosa dice la luna al sole?", "«Io faccio il turno di notte: ci vediamo all'eclissi.»"],
      ["Che cosa dice un'onda a un'altra onda?", "«Ci vediamo in spiaggia!»"],
      ["Che cosa dice il righello alla squadra?", "«Tu sì che trovi sempre l'angolo giusto.»"],
      ["Che cosa dice la colla alle forbici?", "«Io unisco, tu dividi: non andremo mai d'accordo.»"],
      ["Che cosa dice il lampo al tuono?", "«Io arrivo sempre prima. Tu fai solo rumore.»"],
      ["Che cosa dice la porta alla finestra?", "«Tu guardi fuori, ma è da me che passano tutti.»"],
      ["Che cosa dice il tappo alla bottiglia?", "«Senza di me perderesti la testa.»"]
    ],
    toctoc: [
      toc("Sara", "Sarà meglio che tu apra: qui fuori piove!"),
      toc("Mela", "Me l'apri questa porta, sì o no?"),
      toc("Luna", "L'una e un quarto: è ora di pranzo, apri!"),
      toc("Par", "Parchi! Vieni fuori a giocare?"),
      toc("Rano", "Ranocchi! Cra cra: ci apri lo stagno?"),
      toc("Oc", "Occhi! Aprili bene e guarda chi c'è."),
      toc("Vera", "Veramente non mi riconosci?"),
      toc("Gino", "Ginocchi! Me li sono sbucciati: apri, che mi serve un cerotto."),
      toc("Et", "Salute! Che starnuto!"),
      toc("Gio", "Giochi? Che bella idea: a che cosa giochiamo?"),
      toc("Gno", "Gnocchi! Corri a tavola, che si freddano!"),
      toc("Bu", "Buchi! Ne ho due nei calzini."),
      toc("Pino", "Pinocchio! E giuro che non è una bugia."),
      toc("Bru", "Bruchi! Dacci tempo e diventiamo farfalle."),
      toc("Fuo", "Fuochi d'artificio! Bum! Pam! Oooh!"),
      toc("Nessuno", "… (Silenzio. Infatti non c'è nessuno!)"),
      ["Toc toc!\n— Chi è?\n— La mucca che interrompe.", "— La mucca che interr…\n— MUUU!"],
      toc("Apri", "Aprile, dolce dormire… ma tu svegliati e apri!"),
      toc("Dora", "D'ora in poi suono il campanello, promesso!"),
      toc("Rita", "Ritardo! Scusa, ho perso l'autobus."),
      toc("Mira", "Miracolo: finalmente qualcuno risponde!"),
      toc("Gelato", "Gelato dal freddo! Fammi entrare."),
      toc("Otto", "Ottobre! Ti ho portato le castagne."),
      toc("Leo", "Le ore passano e io sono ancora qui fuori!"),
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      toc("Sac", "Sacchi! Pieni di regali: sono Babbo Natale."),
      toc("Spec", "Specchi! Guardati: stai già ridendo."),
      toc("Ban", "Banchi! È ora di tornare a scuola."),
      toc("Mu", "Mucchi! Di neve: vieni a fare un pupazzo?"),
      toc("Orec", "Orecchi! Li hai? E allora perché non senti il campanello?"),
      toc("Tru", "Trucchi! Sono il mago: scegli una carta.")
    ],
    /* indovinelli in rima: testi originali */
    rime: [
      ["Suono al mattino senza strumento\ne ti tiro giù dal letto in un momento.\nChi sono?", "La sveglia."],
      ["Dopo la pioggia compaio lassù:\nun ponte a colori che poi non c'è più.\nChi sono?", "L'arcobaleno."],
      ["A volte sono intera, a volte solo metà;\ndi notte tengo accesa la luce alla città.\nChi sono?", "La luna."],
      ["Scendo leggera, non faccio rumore,\ne vesto di bianco i tetti in poche ore.\nChi sono?", "La neve."],
      ["Più faccio luce e più divento bassa;\nsulla torta ti aspetto: un soffio, e passa.\nChi sono?", "La candelina."],
      ["Porto la casa sempre con me\ne vado piano: indovina perché.\nChi sono?", "La chiocciola."],
      ["Non ho la bocca, eppure rispondo:\nripeto quel che dici, in fondo in fondo.\nChi sono?", "L'eco."],
      ["Ogni mattina vengo con te a scuola:\npieno di libri, non dico una parola.\nChi sono?", "Lo zaino."],
      ["Più lavoro e più divento corta;\nse sbaglio, la gomma mi fa da scorta.\nChi sono?", "La matita."],
      ["Non ho le ali, eppure so volare,\ne porto le nuvole dal monte al mare.\nChi sono?", "Il vento."],
      ["Ho tanti vagoni in fila indiana\ne fischio forte nella campagna lontana.\nChi sono?", "Il treno."],
      ["Giallo e nero è il mio vestito;\npreparo un dolce che lecchi dal dito.\nChi sono?", "L'ape."],
      ["Ti porto su, ti porto giù,\ne tu mi chiedi: «Ancora di più!»\nChi sono?", "L'altalena."],
      ["D'estate mi cerchi, sul cono sto bene;\nma fa' presto a mangiarmi, se no chi mi tiene?\nChi sono?", "Il gelato."],
      ["Nasco in un riccio tutto pungente\ne d'autunno scaldo le mani alla gente.\nChi sono?", "La castagna."],
      ["Ho due ruote e un campanello:\nse tu pedali, il giro è più bello.\nChi sono?", "La bicicletta."],
      ["Di giorno dormiamo, di notte siamo belle:\nguarda lassù, noi siamo le…", "Stelle!"],
      ["Tonda e calda, col pomodoro:\nnel forno divento un capolavoro.\nChi sono?", "La pizza."],
      ["Di giorno riposo, di notte lavoro:\ncustodisco i tuoi sogni come un tesoro.\nChi sono?", "Il cuscino."],
      ["Se mi sorridi, sorrido anch'io:\nma quel sorriso è tuo, non mio.\nChi sono?", "Lo specchio."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Mi apri se il cielo diventa nero,\ne sotto di me cammini leggero.", "L'ombrello."],
      ["Ero un bruco e mangiavo foglie;\nora ho le ali, e nessuno mi coglie.", "La farfalla."],
      ["Squillo, vibro e ti faccio parlare\ncon chi sta al di là del mare.", "Il telefono."],
      ["Vestito di luci in salotto sto:\nsotto i miei rami i regali avrò.", "L'albero di Natale."],
      ["Appeso a un filo salgo nel vento:\nse corri forte, io sono contento.", "L'aquilone."],
      ["Ho baffi lunghi e passo felpato;\nse mi accarezzi, ti ho già perdonato.", "Il gatto."],
      ["Mi alzo presto, senza rumore,\ne a tutta la terra regalo calore.", "Il sole."]
    ],
    /* domande a tranello: la risposta che viene in mente per prima è quella sbagliata */
    tranelli: [
      ["Pesa di più un chilo di ferro o un chilo di piume?", "Uguale: un chilo è sempre un chilo!"],
      ["Qual è il mese più corto dell'anno?", "Marzo: ha solo cinque lettere!"],
      ["Un gallo fa l'uovo in cima a un tetto a punta. Da che parte rotola l'uovo?", "Da nessuna: i galli non fanno le uova!"],
      ["Quante dita ci sono in due mani? Dieci. E in dieci mani?", "Cinquanta! (Non cento…)"],
      ["Quanti lati ha un cerchio?", "Due: quello di dentro e quello di fuori!"],
      ["Di che colore è il cavallo bianco del re?", "Bianco!"],
      ["Prima che scoprissero l'Everest, qual era la montagna più alta del mondo?", "Sempre l'Everest: c'era anche prima!"],
      ["Un treno elettrico corre verso nord. Da che parte va il fumo?", "Da nessuna: è elettrico, non fa fumo!"],
      ["La mamma di Lia ha tre figlie. La prima si chiama Aprile, la seconda Maggio. E la terza?", "Lia!"],
      ["Che cosa puoi tenere con la mano destra ma mai con la sinistra?", "Il tuo gomito sinistro."],
      ["Quante volte si può togliere 1 da 10?", "Una sola: poi non è più 10, è 9!"],
      ["Che cosa non si può mai mangiare a colazione?", "Il pranzo e la cena."],
      ["Come fai a far cadere un uovo su un pavimento di marmo senza romperlo?", "Facile: il pavimento di marmo non si rompe!"],
      ["Un contadino ha 3 mucchi di fieno in un campo e 2 in un altro. Se li mette tutti insieme, quanti mucchi ha?", "Uno solo, bello grosso!"],
      ["In una gara di corsa superi la seconda. In che posizione sei?", "Seconda: hai preso il suo posto, non quello della prima!"],
      ["A quale domanda non potrai mai rispondere «sì» dicendo la verità?", "«Stai dormendo?»"],
      ["Dov'è che giovedì viene prima di mercoledì?", "Nel vocabolario."],
      ["Lanci una palla più forte che puoi e lei torna da te, senza toccare niente. Come hai fatto?", "L'hai lanciata in alto!"],
      ["Due papà e due figli vanno a pesca. Ognuno prende un pesce, ma i pesci sono tre. Come mai?", "Sono il nonno, il papà e il figlio."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Quanti animali di ogni specie portò Mosè sull'arca?", "Nessuno: l'arca era di Noè!"],
      ["Entri in una stanza buia con un fiammifero solo. Ci sono una candela, una stufa e un camino. Che cosa accendi per primo?", "Il fiammifero!"],
      ["Sai scrivere «acqua dura» con otto lettere?", "G-H-I-A-C-C-I-O!"],
      ["Un'anatra davanti a due anatre, un'anatra dietro a due anatre, un'anatra in mezzo a due anatre. Quante anatre sono?", "Tre, in fila indiana."],
      ["Su un ramo ci sono cinque uccellini. Due decidono di volare via. Quanti ne restano?", "Cinque: hanno solo deciso, non sono ancora partiti!"],
      ["Di che colore sono le maniche del gilet bianco del nonno?", "Di nessun colore: il gilet non ha maniche!"],
      ["Lo sai che dal vocabolario hanno tolto la parola «credulona»?", "Se hai risposto «Davvero?»… ci sei cascata!"]
    ],
    /* botta e risposta in famiglia (mamma, papà, nonni: nessun nome) */
    famiglia: [
      ["«Papà, oggi a scuola ho preso 10!»\n«Bravissima! In che cosa?»", "«5 in italiano e 5 in matematica!»"],
      ["«Mamma, mamma, a scuola dicono che sono distratta!»", "«Bambina, guarda che tu abiti al piano di sopra.»"],
      ["«Nonno, perché dormi con gli occhiali?»", "«Per vedere meglio i sogni!»"],
      ["«Papà, mi compri un tamburo?»\n«No, fai troppo rumore.»", "«Tranquillo: lo suono solo quando dormi!»"],
      ["«Hai messo in ordine la tua camera?»", "«Certo, mamma! Ho ordinato tutto: una pizza e due gelati.»"],
      ["«Papà, sai firmare a occhi chiusi?»\n«Certo.»", "«Benissimo: allora firmami la pagella.»"],
      ["«Mamma, lo sai quanto dentifricio c'è in un tubetto?»\n«No.»", "«Io sì: dal bagno fino al divano.»"],
      ["«Papà, è vero che i pesci grandi mangiano le sardine?»\n«Sì.»", "«E come fanno ad aprire la scatoletta?»"],
      ["«Nonno, quanti anni hai?»\n«Eh, non me lo ricordo più.»", "«Guarda l'etichetta della maglietta: sulla mia c'è scritto “10 anni”!»"],
      ["«Papà, mi aiuti a trovare il minimo comune denominatore?»", "«Ancora?! Lo cercavano già quando andavo a scuola io!»"],
      ["«Nonna, puoi chiudere un occhio?»\n«Perché, tesoro?»", "«Perché ho finito tutta la marmellata.»"],
      ["«Mamma, la maestra dice che ho sempre la testa fra le nuvole.»\n«E tu che cosa le hai risposto?»", "«Non lo so: non stavo ascoltando.»"],
      ["«Mamma, mi dai due euro per un signore che grida in strada?»\n«Che brava! E che cosa grida?»", "«Gelatiii!»"],
      ["«Nonno, tu da piccolo avevi il tablet?»", "«No, ma avevo una tavoletta… di cioccolato!»"],
      ["«Mamma, alla gara sono arrivata seconda!»\n«Bravissima! In quante eravate?»", "«In due.»"],
      ["«Perché hai messo l'orsacchiotto nel freezer?»", "«Volevo un orso polare!»"],
      ["«Nonna, perché lavori a maglia così in fretta?»", "«Per finire il maglione prima che finisca la lana!»"],
      ["«Papà, perché il mare è salato?»", "«Perché ai pesci lo zucchero non piace.»"],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["«Mamma, quest'anno a Natale posso avere un cane?»", "«No, tesoro: mangiamo il panettone, come sempre.»"],
      ["«Nonna, è vero che i tuoi occhiali ingrandiscono tutto?»\n«Sì, tesoro.»", "«Allora toglili, quando mi tagli la fetta di torta!»"],
      ["«Mamma, in giardino c'è un gatto grande come un elefante!»", "«Te l'ho detto un milione di volte: non esagerare!»"],
      ["«Papà, alla porta c'è un signore che raccoglie offerte per la nuova piscina.»", "«Dagli un secchio d'acqua!»"],
      ["«Ti sei lavata le mani?»\n«Sì, mamma.»\n«E allora perché sono ancora sporche?»", "«Ho lavato quelle di ieri!»"],
      ["«Papà, tu al buio ci vedi?»\n«No. Perché?»", "«Allora te lo dico adesso: ho rotto la lampadina.»"]
    ],
    cibo: [
      ["Che cosa dice una patatina fritta a un'altra?", "«Qui dentro fa caldo: siamo fritte!»"],
      ["Che cosa dice il sale al pepe?", "«Sei proprio un tipo tutto pepe!»"],
      ["Qual è il colmo per un uovo?", "Sentirsi strapazzato."],
      ["Qual è il colmo per una pizza?", "Essere capricciosa."],
      ["Qual è il colmo per un gelato?", "Sciogliersi per un complimento."],
      ["Qual è il colmo per una banana?", "Scivolare su una buccia."],
      ["Chi è che in cucina si alza sempre senza sveglia?", "L'impasto del pane: lievita da solo!"],
      ["Qual è la frutta preferita dai marinai?", "La pesca."],
      ["Qual è la città più dolce d'Italia?", "Crema."],
      ["Qual è il riso che non si mangia?", "Il sorriso!"],
      ["Che cosa succede quando una pentola si arrabbia?", "Le salta il coperchio."],
      ["Qual è il colmo per una zucca?", "Non avere sale in zucca."],
      ["Perché le ciliegie non restano mai sole?", "Perché una tira l'altra."],
      ["«Cameriere, che cosa fa questa mosca nel mio piatto?»", "«Direi che nuota a rana, signora.»"],
      ["Qual è la pasta che sa scrivere?", "Le penne."],
      ["Qual è la pasta che ci sente meglio?", "Le orecchiette."],
      ["Qual è la pasta più elegante?", "Le farfalle: hanno sempre il papillon."],
      ["Che cosa fa un caffè quando ha fretta?", "Diventa un espresso."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Qual è il colmo per un'arancia?", "Sentirsi spremuta dopo una giornata di scuola."],
      ["Chi è che in cucina fa piangere tutti senza dire una parola?", "La cipolla."],
      ["Qual è il colmo per un cameriere?", "Sentirsi dire: «Si serva pure da solo!»"],
      ["«Cameriere, c'è un capello nella minestra!»", "«Un attimo, signore: le porto subito un pettine.»"],
      ["Qual è il dolce che ti rimette di buon umore?", "Il tiramisù: lo dice il nome!"],
      ["Qual è la minestra più sapiente?", "Il minestrone: sa di tutto!"],
      ["Che cosa dice la forchetta al coltello?", "«Oggi sei proprio tagliente!»"],
      /* aggiunte del 9 dicembre (quarto giro: colmi, battute e freddure nuove, riscritte da noi): in pagina sono mescolate alle altre */
      ["Che cosa dice lo zucchero al caffè?", "«Senza di me saresti amaro.»"],
      ["Qual è il frutto più preciso?", "La pera… fetta."],
      ["Perché il latte non va mai di fretta?", "Perché ha paura di versarsi."],
      ["Qual è il dolce che fa più paura?", "Il bu-dino."],
      ["Che cosa fa una carota in biblioteca?", "Cerca un libro… con le radici profonde."],
      ["Qual è il colmo per un cucchiaio?", "Restare a bocca asciutta."],
      ["Che cosa dice il formaggio allo specchio?", "«Come sono… grattugiato oggi!»"]
    ],
    sport: [
      ["Qual è il colmo per un portiere?", "Lasciare la porta di casa aperta."],
      ["Qual è il colmo per un arbitro?", "Farsi fischiare le orecchie."],
      ["Qual è il colmo per un ciclista?", "Restare a piedi."],
      ["Qual è il colmo per una tennista?", "Cadere nella rete."],
      ["Qual è il colmo per un tuffatore?", "Buttarsi giù."],
      ["Qual è il colmo per una ginnasta?", "Fare i salti mortali per arrivare puntuale."],
      ["Qual è il colmo per una pattinatrice?", "Non passarla liscia."],
      ["Qual è il colmo per un calciatore?", "Andare nel pallone."],
      ["Qual è il colmo per una pallavolista?", "Schiacciare un pisolino."],
      ["Qual è il colmo per una scacchista?", "Fare una mossa falsa."],
      ["«Com'è finita la verifica di matematica?»", "«Due a due, pareggio: due giuste e due sbagliate!»"],
      ["Che cosa fa un judoka quando torna a casa?", "Stende… il bucato!"],
      ["Qual è il colmo per un alpinista?", "Avere il morale a terra."],
      ["Qual è il colmo per un sollevatore di pesi?", "Prendere tutto alla leggera."],
      ["Qual è il colmo per un canottiere?", "Remare contro."],
      ["Qual è il colmo per un giocatore di bocce?", "Essere bocciato."],
      ["«Papà, oggi mi hanno messa in porta!»\n«Brava! E com'è andata?»", "«Benissimo: non è passato nessuno… erano tutti dall'altra parte del campo!»"],
      ["Perché la squadra di nuoto è arrivata in ritardo?", "Perché ha trovato traffico in corsia."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Che cosa fa un pallone quando è stanco?", "Si sgonfia."],
      ["Qual è il colmo per una giocatrice di basket?", "Sbagliare il cestino della carta."],
      ["Qual è il colmo per un allenatore?", "Non trovare una panchina libera al parco."],
      ["Che cosa dice il pallone al portiere?", "«Prendimi, se ci riesci!»"],
      ["Qual è il colmo per una surfista?", "Non essere mai sulla cresta dell'onda."]
    ],
    inverno: [
      ["Qual è il re che a Natale piace a tutti i bambini?", "Il re… galo!"],
      ["Che cosa dice un pupazzo di neve a un altro?", "«Senti anche tu profumo di carota?»"],
      ["Qual è il colmo per un pupazzo di neve?", "Ricevere un'accoglienza calorosa."],
      ["Perché l'albero di Natale sarebbe bravissimo a cucire?", "Perché ha tantissimi aghi."],
      ["Che cosa prende uno sciatore quando ha la tosse?", "Lo sci-roppo!"],
      ["Qual è il colmo per la Befana?", "Avere le calze bucate."],
      ["Qual è il colmo per un torrone duro?", "Avere il cuore tenero."],
      ["Che cosa fa la neve quando è stanca?", "Si posa sui tetti… e si ri-posa."],
      ["Che cosa dice un fiocco di neve a un altro?", "«Ci vediamo giù!»"],
      ["Perché i guanti sono ottimi amici?", "Perché ti tengono sempre per mano."],
      ["Che cosa dice il termosifone alla finestra aperta?", "«Chiuditi, che mi sto scaldando!»"],
      ["Perché la slitta è sempre di buon umore?", "Perché con lei fila tutto liscio."],
      ["Quanti regali può mettere Babbo Natale in un sacco vuoto?", "Uno solo: dopo, il sacco non è più vuoto!"],
      ["Qual è il colmo per un caminetto?", "Vedere i suoi progetti andare in fumo."],
      ["Che cosa dice il panettone al pandoro?", "«Tu sì che sei una stella!»"],
      ["Qual è il colmo per un paio di sci?", "Incrociarsi e non salutarsi."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Qual è il colmo per Babbo Natale?", "Restare incastrato nel camino dopo il pranzo di Natale."],
      ["Che cosa dice la stella in punta all'albero di Natale?", "«Da quassù si vede tutto il salotto!»"],
      ["Dove tengono i risparmi i pupazzi di neve?", "In un banco… di neve!"],
      ["Qual è la vacanza preferita di un pupazzo di neve?", "La settimana bianca."],
      ["Che cosa dice la sciarpa al cappello?", "«Tu sali in testa: io resto qui, appesa al collo.»"],
      /* aggiunte del 9 dicembre (quarto giro: colmi, battute e freddure nuove, riscritte da noi): in pagina sono mescolate alle altre */
      ["Qual è il colmo per una renna?", "Avere il naso chiuso proprio la notte di Natale."],
      ["Che cosa dice l'albero di Natale a dicembre?", "«Finalmente qualcuno mi riempie di attenzioni!»"],
      ["Perché Babbo Natale passa dal camino?", "Perché le chiavi di casa non gliele dà nessuno."],
      ["Qual è il colmo per un panettone?", "Sentirsi a pezzi dopo le feste."],
      ["Perché la slitta di Babbo Natale non prende mai la multa?", "Perché vola sopra i semafori."],
      ["Che cosa lascia Babbo Natale quando va di fretta?", "Un regalo lampo."],
      ["Perché le palline dell'albero non litigano mai?", "Perché hanno paura di rompere."],
      ["Qual è il colmo per una stella cometa?", "Perdere la strada."],
      ["Che cosa dice il camino a Babbo Natale?", "«Scendi pure, ma pulisciti gli stivali.»"],
      ["Perché il torrone va dal dentista?", "Per accompagnare chi l'ha mangiato."],
      ["Che cosa fa la Befana quando perde la scopa?", "Va a piedi. E arriva il 7."],
      ["Che cosa dice un regalo sotto l'albero?", "«Non vedo l'ora che mi scartino… ma con gentilezza.»"],
      ["Qual è il colmo per una calza della Befana?", "Avere un buco… nello stomaco."]
    ],
    spazio: [
      ["Perché la luna non va mai al ristorante?", "Perché è già piena."],
      ["Qual è il colmo per il sole?", "Alzarsi con la luna storta."],
      ["Qual è il pianeta più elegante?", "Saturno: non esce mai senza anelli."],
      ["Qual è il giorno preferito dal pianeta Venere?", "Il venerdì!"],
      ["Quante mucche ci sono nella Via Lattea?", "Nemmeno una: solo stelle!"],
      ["Qual è il colmo per una cometa?", "Dover fare la coda."],
      ["Qual è il colmo per un marziano?", "Avere i piedi per terra."],
      ["Perché la calamita ha tanti amici?", "Perché attira tutti."],
      ["Perché il termometro potrebbe fare il generale?", "Perché ha tanti gradi."],
      ["Qual è il colmo per un arcobaleno?", "Avere una giornata grigia."],
      ["Che cosa dice la Terra alla Luna?", "«Smettila di girarmi intorno!»"],
      ["Qual è la stella che non sta in cielo?", "La stella marina."],
      ["Qual è il colmo per un telescopio?", "Non vedere più in là del proprio naso."],
      ["Qual è il colmo per un geologo?", "Restare di sasso."],
      ["Qual è il colmo per un'astronoma?", "Vedere le stelle quando sbatte il mignolo."],
      ["Perché il microscopio piace tanto alle formiche?", "Perché le fa sentire grandi."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Che cosa fa un vulcano quando non ne può più?", "Sbotta!"],
      ["Qual è il colmo per un robot?", "Avere qualche rotella fuori posto."],
      ["Che cosa fa l'acqua quando prende uno spavento?", "Resta di ghiaccio."],
      ["Perché la Luna è così pallida?", "Perché sta alzata tutta la notte."]
    ],
    numeri: [
      ["Che cosa c'è sempre tra cielo e terra?", "La «e»."],
      ["Che cosa trovi una volta in un minuto, due volte in un momento e mai in un'ora?", "La lettera M."],
      ["Qual è il numero che ti fa sempre i complimenti?", "Il sei: «Sei bravissima!»"],
      ["Qual è il numero che ti spettina i capelli?", "Il venti."],
      ["Quali numeri non stanno mai zitti?", "Quelli da undici a sedici: finiscono tutti con «dici»!"],
      ["Sono un numero; se mi togli la lettera in mezzo divento una nota musicale. Chi sono?", "Il sei: senza la E resta Si."],
      ["Qual è il colmo per un cerchio?", "Sentirsi messo all'angolo."],
      ["Qual è il colmo per una linea retta?", "Fare un giro di parole."],
      ["Qual è il colmo per due rette parallele?", "Darsi appuntamento."],
      ["Qual è il colmo per lo zero?", "Sentirsi un numero uno."],
      ["Quali due lettere fanno il verso dell'asino?", "La I e la O: i-o, i-o!"],
      ["Qual è la parola più lunga del vocabolario?", "«Elastico»: la allunghi quanto vuoi!"],
      ["Quale parola si scrive sempre sbagliato?", "«Sbagliato»!"],
      ["Quanto fa la metà di otto?", "Dipende: tagliato in orizzontale fa zero, in verticale fa tre!"],
      ["Che cosa cerca un matematico in giardino?", "Le radici quadrate."],
      ["Come fa un nove a diventare un sei?", "Fa una capriola."],
      ["Che cosa dice il segno più al segno meno?", "«Su, cerca di essere positivo!»"],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Che cosa c'è alla fine dell'arcobaleno?", "La lettera O."],
      ["Qual è il numero preferito da chi ama parlare?", "Il quattro: quattro chiacchiere!"],
      ["Qual è il numero che va sulle montagne russe?", "L'otto volante!"],
      ["Quante lettere ha l'alfabeto?", "Otto: A-L-F-A-B-E-T-O."],
      ["Che cosa c'è in «lunedì» e in «martedì», ma non in «domenica»?", "L'accento!"]
    ],
    /* Pierino: il bambino furbo delle barzellette che si raccontano a scuola da generazioni (testi riscritti per questo libro) */
    pierino: [
      ["La maestra: «Pierino, dimmi una parola che comincia per D.»\n«Ieri.»\n«Ma “ieri” non comincia per D!»", "«Sì, maestra: ieri era domenica!»"],
      ["«Pierino, perché scrivi così piano?»", "«Perché scrivo alla nonna, e la nonna legge lentamente.»"],
      ["«Pierino, quanto fa due più due?»\n«Dipende, maestra.»\n«Da che cosa?»", "«Se sono caramelle, sempre troppo poche!»"],
      ["«Pierino, se ti do due conigli, poi altri due e poi altri due, quanti conigli hai?»\n«Sette!»\n«Come, sette?»", "«Uno ce l'ho già a casa!»"],
      ["La maestra: «Pierino, “ieri ho mangiato” che tempo è?»", "«Tempo di merenda, maestra!»"],
      ["«Pierino, hai un calzino rosso e uno blu!»", "«Lo so, mamma. E pensa che a casa ne ho un altro paio uguale!»"],
      ["«Pierino, dove sono i Pirenei?»", "«Non lo so, maestra: a casa mia è la mamma che mette via le cose.»"],
      ["«Pierino, dimmi cinque animali della savana.»", "«Un leone… e quattro giraffe!»"],
      ["«Mamma, oggi sono stato l'unico a rispondere a una domanda della maestra!»\n«Bravo, Pierino! E che domanda era?»", "«“Chi ha lanciato l'aeroplanino?”»"],
      ["«Pierino, il tuo tema sul gatto è identico a quello di tuo fratello!»", "«Per forza, maestra: abbiamo lo stesso gatto.»"],
      ["«Pierino, se hai cinque euro in una tasca e dieci nell'altra, che cos'hai?»", "«I pantaloni di qualcun altro, maestra!»"],
      ["«Pierino, che cosa mi sai dire dei grandi scienziati del Settecento?»", "«Che non ce n'è più in giro nemmeno uno, maestra.»"],
      ["«Pierino, hai studiato geografia?»\n«Certo!»\n«Allora dimmi: dov'è l'America?»", "«A pagina 42, maestra!»"],
      ["«Pierino, perché tieni l'ombrello aperto in classe?»", "«Perché ha detto lei che oggi piovono domande!»"],
      ["«Pierino, il tema era “Una partita di calcio”. Perché hai scritto una riga sola?»", "«C'è scritto, maestra: “Partita rinviata per pioggia”.»"],
      ["«Pierino, com'è andata la verifica?»\n«Come al Polo Nord, papà.»\n«Cioè?»", "«Sotto zero!»"],
      ["La maestra: «Chi mi dice una cosa importante che cent'anni fa non c'era?»", "Pierino alza la mano: «Io!»"],
      ["«Pierino, fammi una frase con la parola “zucchero”.»\n«Stamattina ho bevuto il latte.»\n«E lo zucchero?»", "«Era dentro il latte!»"],
      ["«Pronto, scuola? Oggi Pierino non viene: ha la febbre.»\n«Va bene. Ma chi parla?»", "«Il mio papà!»"],
      ["«Pierino, hai cambiato l'acqua ai pesci rossi?»", "«No, mamma: non hanno ancora finito quella di ieri!»"],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["«Pierino, perché sei in ritardo?»\n«Sognavo una partita di calcio, maestra.»\n«E allora?»", "«Sono andati ai supplementari!»"],
      ["«Pierino, perché hai lanciato la sveglia dalla finestra?»", "«Volevo vedere il tempo volare!»"],
      ["«Pierino, la tua scrittura è illeggibile!»", "«Meglio così, maestra: almeno non si vedono gli errori.»"],
      ["«Pierino, perché mangi la minestra con la forchetta?»", "«Così dura di più: dopo ci sono i compiti!»"],
      ["La maestra: «Ditemi qualcosa che ha dentro il latte.»\n«Il formaggio!» «Il gelato!»\nE Pierino:", "«La mucca!»"]
    ],
    /* «Dottore, dottore…»: botta e risposta dal dottore, dal dentista, dal veterinario */
    dottore: [
      ["«Dottore, dottore, mi sento un campanello!»", "«Prenda queste pastiglie. E se non passa… mi faccia uno squillo.»"],
      ["«Dottore, dimentico tutto!»\n«Da quando?»", "«Da quando… cosa?»"],
      ["«Dottore, mi sento invisibile.»", "«Chi ha parlato?»"],
      ["«Dottore, mi sento una tenda.»", "«Su, non si chiuda così… e provi a tirarsi un po' su!»"],
      ["«Dottore, vedo tutto doppio!»\n«Si sieda su quella sedia.»", "«Su quale delle due?»"],
      ["«Dottore, mi fa male dappertutto: se mi tocco la testa fa male, la pancia fa male, il ginocchio fa male…»", "«Signora, lei ha un dito rotto!»"],
      ["«Dottore, russo così forte che mi sveglio da solo!»", "«Semplice: dorma in un'altra stanza.»"],
      ["«Dottore, mio figlio ha ingoiato la penna! Che cosa faccio?»", "«Per adesso… usi una matita.»"],
      ["«Dottore, mi sento un mazzo di carte.»", "«Si accomodi in sala d'attesa: con lei faccio una partita dopo.»"],
      ["«Dottore, tutte le mattine alle sette in punto mi viene un sonno terribile.»", "«Per forza: è l'ora in cui le suona la sveglia!»"],
      ["Dal dentista: «Apri bene la bocca… ancora… ancora un po'…»", "«Ecco, basta così: io comunque resto fuori!»"],
      ["«Dottore, il mio cane rincorre tutti quelli che vanno in bicicletta. Che cosa posso fare?»", "«Gli tolga la bicicletta!»"],
      ["Dall'oculista: «Legga la prima riga.»\n«Quale riga?»\n«Quella sul cartellone.»", "«Quale cartellone?»"],
      ["«Dottore, quando mi toglierà il gesso potrò suonare il violino?»\n«Ma certo!»", "«Che bello! Prima non lo sapevo suonare.»"],
      ["«Dottore, mi sento una mela.»", "«Venga pure avanti: non la mordo mica!»"],
      ["«Dottore, prendo sempre il raffreddore!»", "«Provi a lasciarlo dov'è: magari lo prende qualcun altro.»"],
      ["La dottoressa: «Tira fuori la lingua e di' trentatré.»", "«Non ci riesco: con la lingua fuori viene “tlentatlé”!»"],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["«Dottore, mi sento un cane.»\n«Da quando?»", "«Da quando ero cucciolo!»"],
      ["«Dottore, mi sento un orologio.»", "«Stia tranquillo: è questione di un momento, poi passa.»"],
      ["«Dottore, ho ingoiato l'armonica a bocca!»", "«Poteva andarle peggio: pensi se suonava il pianoforte!»"],
      ["«Dottore, non riesco a dormire.»\n«Provi a contare fino a mille.»\n«Già fatto: a cinquecento mi veniva sonno…»", "«…allora ho bevuto un caffè, per arrivare fino in fondo!»"]
    ],
    /* scioglilingua: senza risposta, da dire tre volte di fila (tradizione orale, gli ultimi tre sono nuovi) */
    scioglilingua: [
      ["Trentatré trentini entrarono a Trento, tutti e trentatré trotterellando."],
      ["Apelle, figlio di Apollo, fece una palla di pelle di pollo; tutti i pesci vennero a galla per vedere la palla di pelle di pollo fatta da Apelle, figlio di Apollo."],
      ["Tre tigri contro tre tigri."],
      ["Sul tagliere l'aglio taglia: non tagliare la tovaglia! La tovaglia non è aglio: se la tagli fai uno sbaglio."],
      ["Li vuoi quei kiwi? E se non vuoi quei kiwi, che kiwi vuoi?"],
      ["Se oggi seren non è, doman seren sarà; se non sarà seren, si rasserenerà."],
      ["Porta aperta per chi porta; chi non porta parta pure, poco importa."],
      ["A quest'ora il questore in questura non c'è."],
      ["Tre stecchi secchi in tre strette tasche stanno."],
      ["Una rara rana nera sulla rena errò una sera."],
      ["Tito, tu m'hai ritinto il tetto, ma non t'intendi tanto di tetti ritinti."],
      ["Caro conte, chi ti canta tanto canta che t'incanta."],
      ["Sul mare ci sono nove navi nuove: una delle nove non vuole navigare."],
      ["Eva dava l'uva ad Ava, Ava dava le uova ad Eva; ora Eva è priva d'uva, mentre Ava è priva d'uova."],
      ["Guglielmo coglie ghiaia dagli scogli scagliandola oltre gli scogli tra mille gorgogli."],
      ["Quanti rami di rovere roderebbe un roditore, se un roditore potesse rodere rami di rovere?"],
      ["La gatta gratta la grata, la grata graffia la gatta."],
      ["Quattro quaderni a quadretti in quattro cassetti quadrati."],
      ["Chi scia sa sciare; chi non sa sciare, se scia scivola."],
      /* aggiunte dell'8 dicembre (terzo giro): in pagina sono mescolate alle altre */
      ["Paola pela pere e pesche per il pranzo di papà."],
      ["In un piatto poco cupo poco pepe pesto cape."],
      ["Il cuoco cuoce in cucina e dice che la cuoca giace e tace, perché sua cugina non dica che le piace cuocere in cucina col cuoco."],
      ["Stiamo bocconi cogliendo cotoni, stiamo sedendo cotoni cogliendo."],
      ["Sette slitte scivolano svelte sulla neve: sessantasette sciatori le seguono senza sosta."]
    ],
    battute: [
      ["— Mamma, mi compri un libro sulla pazienza?", "— Sì. Ma non subito: aspetta."],
      ["Ho messo la sveglia presto per avere più tempo…", "…di spegnerla."],
      ["— Ti piace la matematica?", "— Sì, ma siamo in pausa di riflessione: lei riflette, io mi riposo."],
      ["— Perché porti l'ombrello se c'è il sole?", "— Per tenerlo allenato."],
      ["Il mio letto e io ci vogliamo bene.", "È la sveglia che non accetta la nostra amicizia."],
      ["— Sai mantenere un segreto?", "— Certo! Sono quelli a cui lo racconto che non ci riescono."],
      ["Ho deciso di mettermi in forma.", "Ho scelto la forma: tonda."],
      ["— Che cosa fai?\n— Niente.\n— Ma l'hai fatto anche ieri!", "— Non avevo finito."],
      ["Oggi ho fatto una cosa incredibile: ho messo in ordine la mia stanza.", "Domani provo a ritrovarla."],
      ["Non sono in ritardo.", "Sono in anticipo per domani."],
      ["Il mio pesce rosso sa fare un solo trucco: fa finta di niente.", "È bravissimo."],
      ["Ho una memoria eccezionale:", "mi ricordo perfettamente di aver dimenticato qualcosa."],
      ["— Quanti anni hai?", "— Dipende: per il biglietto del treno o per andare a letto tardi?"],
      ["Chi dorme non piglia pesci.", "Ma chi piglia pesci, quando dorme?"],
      ["Ho provato a contare le pecore per addormentarmi.", "Alla terza mi hanno chiesto di fare meno rumore."],
      ["— Hai fatto i compiti?", "— Li ho guardati a lungo. Anche loro hanno guardato me. Nessuno dei due ha ceduto."],
      ["Il lunedì dovrebbe chiedere scusa a tutti.", "E il venerdì dovrebbe durare di più."],
      ["La mia bici ha due ruote e una sola idea:", "andare in discesa."],
      ["— Perché sorridi allo specchio?", "— Per vedere se ricambia."],
      ["Ho chiesto al gatto di aiutarmi a studiare.", "Si è seduto sul libro: secondo lui bastava."],
      ["Di caramelle ne mangio pochissime:", "una alla volta."],
      ["— Che ore sono?", "— L'ora di guardare l'orologio che hai al polso."],
      ["A nascondino sono imbattibile.", "L'ultima volta mi hanno trovato solo perché mi è venuta fame."],
      ["Il divano e io abbiamo fatto un patto:", "io non mi alzo e lui non si lamenta."],
      ["Se la pigrizia fosse uno sport arriverei quarto.", "Per non dover salire sul podio."],
      ["— Come va a scuola?", "— Benissimo: ci vado in monopattino."],
      ["Volevo raccontarti una barzelletta sul tempo…", "…ma adesso non ce l'ho."],
      ["— Sai nuotare?\n— Sì.\n— E dove hai imparato?", "— Nell'acqua."],
      ["Ho un piano perfetto per riordinare la camera:", "aspettare che il disordine torni di moda."],
      ["— Qual è il tuo piatto preferito?", "— Quello pieno."],
      ["Il mio cane capisce tutto quello che dico.", "Poi fa quello che vuole: è proprio uno di famiglia."],
      ["— Papà, tu lo sai scrivere al buio?\n— Credo di sì.", "— Allora spegni la luce e firmami questa verifica."],
      ["— Dottoressa, ogni mattina mi sveglio stanco.", "— Provi a svegliarsi il pomeriggio."],
      ["Mi hanno detto di seguire i miei sogni.", "Così sono tornato a letto."],
      ["— Che bel disegno! È un cavallo?", "— No, è la nonna. Ma grazie lo stesso."]
    ],
    domande: [
      ["Che differenza c'è tra un libro e un albero?", "Nessuna: tutti e due sono pieni di fogli… anzi, di foglie."],
      ["Che differenza c'è tra un semaforo e una ciliegia?", "Nessuna: quando sono rossi ti fermi davanti a tutti e due."],
      ["Che differenza c'è tra una sveglia e un gallo?", "La sveglia la puoi spegnere."],
      ["Che differenza c'è tra un orologio e una verifica?", "Nessuna: con tutti e due il tempo non basta mai."],
      ["Che differenza c'è tra il lunedì e la domenica?", "Sei giorni di buonumore."],
      ["Che differenza c'è tra un mago e un calzino?", "Tutti e due sanno sparire. Ma il calzino, in lavatrice, è più bravo."],
      ["Che differenza c'è tra un compito e un fantasma?", "Nessuna: compaiono tutti e due quando meno te lo aspetti."],
      ["Che differenza c'è tra un astronauta e un bambino che salta sul letto?", "L'astronauta ha il permesso."],
      ["Che differenza c'è tra una biblioteca e la cucina di notte?", "Nessuna: in tutte e due si entra in punta di piedi."],
      ["Che differenza c'è tra un termometro e una maestra?", "Nessuna: tutti e due danno i voti. Lui in gradi."],
      ["Che differenza c'è tra un ascensore e il mio umore di lunedì?", "L'ascensore, ogni tanto, sale."],
      ["Che differenza c'è tra un pinguino e un cameriere?", "Il cameriere, a fine serata, il frac se lo toglie."],
      ["Che differenza c'è tra una zanzara e un fratellino?", "La zanzara, prima o poi, va a dormire."],
      ["Che differenza c'è tra un telefono e un pappagallo?", "Il telefono ripete solo se c'è campo."],
      ["Che differenza c'è tra una scala e un righello?", "Sulla scala i centimetri li fai a piedi."],
      ["Che differenza c'è tra un ghiacciolo e le vacanze?", "Nessuna: finiscono tutti e due troppo presto."],
      ["Che differenza c'è tra un vulcano e il nonno che non trova il telecomando?", "Il vulcano, prima, avvisa."],
      ["Che differenza c'è tra una bugia e un boomerang?", "Nessuna: tornano indietro tutte e due."],
      ["Che differenza c'è tra un paracadute e un'idea?", "Nessuna: funzionano solo se si aprono."],
      ["Che differenza c'è tra la minestra e il gelato?", "La velocità del cucchiaio."],
      ["Che differenza c'è tra un compito facile e un unicorno?", "L'unicorno, qualcuno dice di averlo visto."],
      ["Che differenza c'è tra un cuscino e un amico?", "Nessuna: a tutti e due racconti com'è andata la giornata."],
      ["Che differenza c'è tra uno zaino e una lumaca?", "La lumaca, la casa, se la porta volentieri."],
      ["Che differenza c'è tra un riccio e una spazzola?", "La spazzola non si offende se la usi."],
      ["Perché i fantasmi non sanno dire le bugie?", "Perché gli si vede attraverso."],
      ["Perché le giraffe hanno il collo così lungo?", "Perché hanno la testa molto lontana dai piedi."],
      ["Perché il mare non si asciuga mai?", "Perché non trova un asciugamano abbastanza grande."],
      ["Perché lo scheletro non fa sport?", "Perché non ha il fisico."],
      ["Perché il sole va a scuola?", "Per diventare ancora più brillante."],
      ["Perché l'orologio è finito dalla preside?", "Perché in classe perdeva tempo."],
      ["Perché la bicicletta non sta in piedi da sola?", "Perché non ha i piedi."],
      ["Perché il cuscino ha vinto la gara?", "Perché era in piuma… forma."],
      ["Perché il pane non racconta barzellette?", "Perché poi si sbriciola dal ridere."],
      ["Perché i pesci non usano il computer?", "Perché hanno paura della rete."],
      ["Perché il gelato non litiga mai?", "Perché si scioglie subito."],
      ["Perché la neve è così educata?", "Perché arriva sempre in punta di fiocchi."],
      ["Perché il semaforo non gioca a nascondino?", "Perché cambia colore e si fa scoprire."],
      ["Perché il calzino va sempre in vacanza da solo?", "Perché l'altro si è perso in lavatrice."],
      ["Perché il leone mangia la carne cruda?", "Perché non sa cucinare."],
      ["Perché le galline non telefonano mai?", "Perché preferiscono i messaggi co-co-corti."],
      ["Perché la strega vola sulla scopa?", "Perché l'aspirapolvere ha il filo troppo corto."],
      ["Perché il libro è andato in palestra?", "Per farsi la copertina rigida."],
      ["Perché il coccodrillo non va in bicicletta?", "Perché non arriva a suonare il campanello."],
      ["Perché la lavagna è sempre di cattivo umore?", "Perché tutti le scrivono addosso e poi la cancellano."],
      ["Perché il temperino è il più simpatico dell'astuccio?", "Perché fa sempre la punta alle battute."],
      ["Perché la luna esce solo di notte?", "Perché di giorno il sole le ruba la scena."],
      ["Perché il pallone piange?", "Perché tutti lo prendono a calci."],
      ["Perché lo zaino è sempre stanco?", "Perché porta tutto lui."]
    ]
  };
  /* i capitoli del libro, nell'ordine dell'indice: id, nome, icona; «riga» è il nome per l'indice quando serve un punto dove andare a capo;
     «sfida» è la riga che compare sotto i testi senza risposta di quel capitolo */
  const CAPITOLI = [
    { id: "colmi", nome: "Colmi", icona: "🤭" },
    { id: "indovinelli", nome: "Indovinelli", icona: "🔍" },
    { id: "rime", nome: "In rima", icona: "🎵" },
    { id: "tranelli", nome: "Tranelli", icona: "🤔" },
    { id: "animali", nome: "Animali", icona: "🐾" },
    { id: "scuola", nome: "Scuola", icona: "🎒" },
    { id: "famiglia", nome: "In famiglia", icona: "🏠" },
    { id: "pierino", nome: "Pierino", icona: "😜" },
    { id: "dottore", nome: "Dal dottore", icona: "🩺" },
    { id: "cibo", nome: "A tavola", icona: "🍝" },
    { id: "sport", nome: "Sport", icona: "⚽" },
    { id: "inverno", nome: "Inverno e Natale", icona: "⛄" },
    { id: "spazio", nome: "Spazio e scienza", icona: "🚀" },
    { id: "numeri", nome: "Numeri e lettere", icona: "🔢" },
    { id: "freddure", nome: "Freddure", icona: "🧊" },
    { id: "battute", nome: "Battute spiritose", icona: "💬" },
    { id: "domande", nome: "Domande buffe", icona: "❓" },
    { id: "toctoc", nome: "Toc toc", icona: "🚪" },
    { id: "scioglilingua", nome: "Scioglilingua", riga: "Sciogli­lingua", icona: "🗣️", sfida: "🗣️ Prova a dirlo 3 volte di fila, veloce!" }
  ];
  const SCELTE = [{ id: "tutte", nome: "Tutte", icona: "📚" }, { id: "pref", nome: "Preferite", icona: "⭐" }].concat(CAPITOLI);
  const CAP = Object.create(null); SCELTE.forEach(c => { CAP[c.id] = c; });
  const titolo = c => CAP[c] ? CAP[c].icona + " " + CAP[c].nome : "";

  /* elenco unico { c, d, r } e chiave stabile di ogni testo (non cambia se si aggiungono o si spostano altre barzellette) */
  const B = [];
  CAPITOLI.forEach(({ id: c }) => (TESTI[c] || []).forEach(([d, r]) => B.push(r ? { c, d, r } : { c, d })));
  const chiave = b => { let h = 2166136261; const s = b.c + "|" + b.d; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); };
  const CHIAVI = B.map(chiave), INDICE = Object.create(null);
  CHIAVI.forEach((k, i) => { if (!(k in INDICE)) INDICE[k] = i; });
  const DEL_CAPITOLO = Object.create(null); CAPITOLI.forEach(c => { DEL_CAPITOLO[c.id] = []; }); B.forEach((b, i) => DEL_CAPITOLO[b.c].push(i));
  /* dentro ogni capitolo i testi sono mescolati: generi, vecchi e nuovi insieme. L'ordine è fisso e dipende solo dalla chiave di
     ogni testo, quindi aggiungerne altri non rimescola quelli che c'erano (i nuovi si infilano in mezzo) e il segnalibro resta giusto */
  const posto = k => { let h = 0x9e3779b9; const t = "posto|" + k; for (let i = 0; i < t.length; i++) { h ^= t.charCodeAt(i); h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; } return h >>> 0; };
  CAPITOLI.forEach(c => DEL_CAPITOLO[c.id].sort((x, y) => posto(CHIAVI[x]) - posto(CHIAVI[y]) || x - y));
  /* «Tutte»: una per capitolo a turno, così sfogliando cambiano genere a ogni pagina */
  const MISTE = (() => { const out = [];
    for (let r = 0; out.length < B.length; r++) CAPITOLI.forEach(c => { const l = DEL_CAPITOLO[c.id]; if (r < l.length) out.push(l[r]); });
    return out; })();

  const iso = FM.iso || (d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"));
  const mcd = (a, b) => b ? mcd(b, a % b) : a;
  /* la barzelletta del giorno: dipende solo dalla data (stesso giorno = stessa barzelletta), e in tanti giorni quante sono non si ripete */
  function delGiorno(data) {
    const [a, m, g] = iso(data || new Date()).split("-").map(Number), giorni = Math.round(Date.UTC(a, m - 1, g) / 864e5), n = B.length;
    let passo = 37; while (mcd(passo, n) !== 1) passo++;
    return (giorni * passo) % n;
  }
  const piano = t => String(t).replace(/\s+/g, " ").trim();
  const taglia = (t, n) => t.length > n ? t.slice(0, n - 1).trimEnd() + "…" : t;

  /* ---------- dati propri: solo le preferite; il segnalibro sta sul telefono ---------- */
  const SEG = "fm-barz-seg-" + (typeof FM.io === "function" ? FM.io() : "");
  const leggiSeg = () => { try { const v = JSON.parse(localStorage.getItem(SEG) || "null"); return v && typeof v === "object" ? v : null; } catch (e) { return null; } };
  function dati() {
    const d = FM.datiModulo(ID) || {};
    return { pref: Array.isArray(d.pref) ? [...new Set(d.pref.filter(k => typeof k === "string" && k in INDICE))] : [], seg: leggiSeg() };
  }
  const elencoDi = c => c === "tutte" ? MISTE.slice() : c === "pref" ? dati().pref.map(k => INDICE[k]) : (DEL_CAPITOLO[c] || []).slice();

  /* ---------- stato della pagina (nel modulo: il motore ridisegna la pagina dopo ogni salvataggio) ---------- */
  let radice = null, avviato = false, vista = "libro", cat = "tutte", lista = MISTE.slice(), pos = 0, scoperta = false, oggiScoperta = false, inviata = "", saltaTocco = 0;
  const attuale = () => lista.length ? lista[Math.min(pos, lista.length - 1)] : -1;
  const segnalibro = () => { const i = attuale(); return i < 0 ? { c: cat } : { c: cat, k: CHIAVI[i] }; };
  function salva(pref) { FM.salvaModulo(ID, { pref }); }
  /* il segnalibro si scrive a ogni pagina, ma solo sul telefono */
  const segnaTraPoco = () => { try { localStorage.setItem(SEG, JSON.stringify(segnalibro())); } catch (e) {} };
  function scegli(c, k) {
    cat = CAP[c] ? c : "tutte"; lista = elencoDi(cat);
    const p = k ? lista.indexOf(INDICE[k]) : -1; pos = p >= 0 ? p : 0; scoperta = false; inviata = "";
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
.fm .bz{--bz-carta:#fffaf0;--bz-ink:#2b2620;--bz-riga:#e9dec6;--bz-ombra:rgba(70,45,10,.2);--bz-acc:color-mix(in srgb,var(--a) 72%,var(--bz-ink));--bz-mut:color-mix(in srgb,var(--bz-ink) 62%,var(--bz-carta))}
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
.fm .bz-indice{margin:6px 0 16px;padding:8px 8px 12px 16px;${carta}}
.fm .bz-itesta{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 0 8px;padding-bottom:6px;border-bottom:1px solid var(--bz-riga)}
.fm .bz-itesta h3{margin:0;font-size:23px;font-family:inherit;color:var(--bz-ink)}
.fm .bz-indice button.bz-chiudi{flex:none;min-height:44px;padding:8px 12px;border:1px solid var(--bz-riga);border-radius:12px;background:none;color:var(--bz-ink);font:600 15px -apple-system,system-ui,sans-serif}
.fm .bz-griglia{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px}
.fm .bz-indice button.bz-cap{display:flex;align-items:center;gap:6px;min-width:0;min-height:46px;padding:4px 6px;border:1px solid var(--bz-riga);border-radius:12px;background:color-mix(in srgb,var(--a) 7%,var(--bz-carta));color:var(--bz-ink);text-align:left;font:600 14.5px/1.15 -apple-system,system-ui,sans-serif}
.fm .bz-cap i{flex:none;width:24px;text-align:center;font-style:normal;font-size:20px;line-height:1.1}
.fm .bz-cap span{min-width:0;max-width:100%}
.fm .bz-cap small{margin-left:2px;font-size:12px;font-weight:600;font-variant-numeric:tabular-nums;color:var(--bz-mut)}
.fm .bz-indice button.bz-cap[aria-pressed=true]{background:var(--a);border-color:var(--a);color:#fff}
.fm .bz-cap[aria-pressed=true] small{color:#fff}
@media (min-width:360px){.fm .bz-griglia{grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
  .fm .bz-indice button.bz-cap{position:relative;flex-direction:column;justify-content:center;gap:2px;min-height:48px;padding:3px 4px;text-align:center}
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
      <div class="bz-griglia" role="group" aria-label="Scegli il capitolo">${SCELTE.map(c => `<button type="button" class="bz-cap" data-cat="${c.id}" aria-pressed="${c.id === cat}" aria-label="${FM.esc(c.nome)}, ${quante(c.id)} barzellette"><i aria-hidden="true">${c.icona}</i><span>${FM.esc(c.riga || c.nome)} <small>${quante(c.id)}</small></span></button>`).join("")}</div></div>`;
  }
  /* come: "av" / "ind" = il foglio gira, "ecco" = compare la risposta, "" = fermo (ridisegno del motore) */
  function disegnaLibro(come) {
    const foglio = q(".bz-foglio"); if (!foglio) return;
    const i = attuale(), b = i >= 0 ? B[i] : null, ind = q('[data-bz="ind"]'), av = q('[data-bz="av"]'), caso = q('[data-bz="caso"]'), racc = q('[data-bz="racc"]');
    if (!b) {
      foglio.innerHTML = `<div class="bz-testa"><span>${FM.esc(titolo(cat))}</span><span style="min-height:44px"></span></div>
        <div class="bz-corpo"><p class="bz-vuoto">${cat === "pref" ? "Qui arrivano le tue preferite.<br>Tocca ☆ sulle barzellette che ti fanno ridere di più!" : "Nessuna barzelletta qui."}</p></div><div class="bz-num">—</div>`;
    } else {
      const pref = dati().pref.includes(CHIAVI[i]), coperta = !!b.r && !scoperta, sf = sfidaDi(b);
      foglio.innerHTML = `<div class="bz-testa"><span>${FM.esc(titolo(b.c))}</span><button type="button" class="bz-stella" data-bz="stella" aria-pressed="${pref}" aria-label="${pref ? "Togli dalle preferite" : "Metti tra le preferite"}">${pref ? "⭐" : "☆"}</button></div>
        <div class="bz-corpo${come === "av" ? " bz-av" : come === "ind" ? " bz-ind" : ""}" aria-live="polite"><p class="bz-d">${FM.esc(b.d)}</p>${b.r ? (coperta ? `<button type="button" class="bz-scopri" data-bz="scopri">👆 Tocca per la risposta</button>` : `<p class="bz-r${come === "ecco" ? " bz-ecco" : ""}">${FM.esc(b.r)}</p>`) : sf ? `<p class="bz-sfida">${FM.esc(sf)}</p>` : ""}</div>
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
      <div class="bz-az"><button type="button" class="alt" data-bz="caso">🎲 A caso</button><button type="button" class="alt" data-bz="racc">📣 Raccontala alla famiglia</button></div></div>`;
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
    pos = p; scoperta = false; inviata = ""; disegnaLibro(delta > 0 ? "av" : "ind"); segnaTraPoco();
  }
  function aCaso() {
    if (lista.length < 2) return; let p = pos; while (p === pos) p = Math.floor(Math.random() * lista.length);
    const verso = p > pos ? "av" : "ind"; pos = p; scoperta = false; inviata = ""; disegnaLibro(verso); segnaTraPoco();
  }
  function scopri() { const i = attuale(); if (i < 0 || !B[i].r || scoperta) return; scoperta = true; disegnaLibro("ecco"); }
  function stella() {
    const i = attuale(); if (i < 0) return; const k = CHIAVI[i], pref = dati().pref, c = pref.indexOf(k);
    if (c >= 0) pref.splice(c, 1); else pref.push(k);
    salva(pref); disegnaLibro(""); /* dopo il salvataggio il motore può aver ridisegnato la pagina: si aggiorna quella in vista */
  }
  function racconta() {
    const i = attuale(); if (i < 0 || inviata === CHIAVI[i] || typeof FM.invia !== "function") return; const b = B[i];
    if (!confirm("Mando questa barzelletta nella chat di famiglia?")) return;
    FM.invia("😂 " + b.d + (b.r ? "\n" + b.r : sfidaDi(b) ? "\n" + sfidaDi(b) : "")); inviata = CHIAVI[i]; scoperta = true; disegnaLibro("");
  }

  FM.registra({
    id: ID, nome: "Libro delle barzellette", icona: "😂",
    /* i tasti animati in cima alla pagina, con i numeri veri del libro */
    tasti() { const np = dati().pref.length; return { lab: "Libro delle barzellette: tasti per quella di oggi, l'indice, una a caso e le preferite", titolo: "da dove cominci a ridere?",
      tes: [["😂", "di oggi", "una al giorno", "oggi", "batte"], ["📖", "indice", CAPITOLI.length + " capitoli", "indice", "dondola"], ["🎲", "a caso", B.length + " in tutto", "caso", "gira"], ["⭐", "preferite", np ? np + (np === 1 ? " stella" : " stelle") : "ancora nessuna", "preferite", "salta", np || ""]] }; },
    /* i tasti del disegno in alto: quella di oggi, l'indice, una a caso, le preferite */
    azione(a) { if (!radice || !radice.isConnected) return; const tocca = sel => { const x = radice.querySelector(sel); if (x) x.click(); return !!x; };
      if (a === "oggi") { if (vista !== "libro") tocca('[data-bz="chiudi"]'); const o = radice.querySelector(".bz-oggi"); if (o) { o.scrollIntoView({ behavior: "smooth", block: "center" }); tocca('.bz-oggi [data-bz="oggi"]'); } return; }
      if (a === "indice") { if (vista !== "indice") tocca('[data-bz="indice"]'); return; }
      if (a === "caso") { if (vista !== "libro") tocca('[data-bz="chiudi"]'); tocca('[data-bz="caso"]'); const f = radice.querySelector(".bz-foglio"); if (f) f.scrollIntoView({ behavior: "smooth", block: "center" }); return; }
      if (a === "preferite") { if (vista !== "indice") tocca('[data-bz="indice"]'); tocca('[data-cat="pref"]'); } },
    elenco: B, chiave, delGiorno, ordine: c => (DEL_CAPITOLO[c] || []).slice(), capitoli: CAPITOLI.map(c => ({ id: c.id, nome: c.nome, icona: c.icona })), /* per le prove e per chi volesse riusare i testi */
    riassunto() { return "oggi: " + taglia(piano(B[delGiorno()].d), 34); },
    pagina(el) {
      stile(); radice = el;
      if (!avviato) { avviato = true; const s = dati().seg; if (s && typeof s.c === "string") scegli(s.c, typeof s.k === "string" ? s.k : ""); if (!lista.length) scegli("tutte"); }
      disegna();
      el.onclick = e => {
        const c = e.target.closest("[data-cat]"); if (c) { scegli(c.dataset.cat); vista = "libro"; disegna(); segnaTraPoco(); alFoglio(); return; }
        const t = e.target.closest("[data-bz]"); if (!t) return; const a = t.dataset.bz;
        if (a === "indice") { vista = "indice"; disegna(); inCima(); return; }
        if (a === "chiudi") { vista = "libro"; disegna(); alFoglio(); return; }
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
