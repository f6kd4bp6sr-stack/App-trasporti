# Regole

## Regole fisse
1. **Stessa app per tutti.** Nessuna versione semplificata o personale. Le differenze tra persone passano solo dai
   moduli assegnati e da `configurazione/app.json` (colore, icona, sezioni).
2. **Spazio comune.** Una funzione nuova nasce come modulo comune in `sorgenti/family/moduli/<id>/`; Regia la dà a chi vuole.
   Nessuna cartella di codice per persona.
3. **I moduli li assegna solo Regia.** Niente si accende da solo; il catalogo può solo consigliare.
4. **Stessa grafica ovunque.** Colori e sfondi personali, struttura uguale.
5. **Una sola implementazione.** Carte da sola usa gli stessi file di Family; niente copie da allineare a mano.
6. **Installazione solo di persona**, da Regia → Collegamenti. Nessuna pagina pubblica deve rivelare dove girano le app.
7. **Niente PIN per entrare in Family.** Sicurezza da installazione controllata e copia di ripristino. Il blocco con Face ID è facoltativo:
   lo accende chi vuole, sul suo telefono, e solo per quello serve un codice di riserva. Protegge l'apertura, non cifra i dati. Se il codice
   si dimentica e Face ID non va: si toglie l'icona e ci si ricollega con un link nuovo di Regia (i dati tornano dallo spazio di famiglia).
8. **Una sola chat di famiglia.** Dal 23/12/2026 è un modulo («Messaggi»), spento per tutti: lo assegna Regia, se e quando Marco vuole.
9. **Dati esterni: solo quelli che servono alla pagina che si guarda**, e mai nomi, posizione o dati di famiglia. Da soli, ad app aperta:
   lo spazio di famiglia (GitHub), gli orari delle linee scelte, gli avvisi GTT; il Calcio solo a chi ha il modulo.
   Ad app chiusa niente. Riscritta il 27/12/2026: prima diceva «solo a richiesta», ma gli orari arrivano da soli dal 12/12/2026.
   Eccezione decisa da Marco il 23/12/2026: i mezzi in movimento sulla mappa di «Cerca» arrivano da soli (Muoversi a Torino), ma solo finché la
   mappa è sullo schermo: chiudendola, cambiando pagina o uscendo dall'app il collegamento si chiude. Si ascoltano tutte le linee insieme:
   al server non si dicono né la posizione né le linee che interessano. Il 27/12/2026 Marco ha chiesto più scambio di dati a mappa aperta: le
   posizioni passano alla mappa appena arrivano e gli orari delle fermate nel foglio aperto si richiedono ogni 30 secondi. Vale la stessa
   condizione, solo finché la mappa è sullo schermo; se il server rifiuta «tutte le linee» si chiede per nome l'elenco intero, uguale per tutti.
   Eccezione decisa da Marco l'1/1/2027 (cambia «nessun avviso» del 26/12/2026): con 🔔 Campanello collegato da Regia, ad app chiusa arriva un
   avviso, e con lui il numero sull'icona. Solo a chi ha i Messaggi e ha dato il permesso sul suo telefono. Lo stesso giorno Marco ha allargato la prima
   versione («solo per i Messaggi, mai nomi né testo»): l'avviso dice chi ha scritto, anche a telefono bloccato, ma mai il testo del messaggio;
   suona anche per una cena o una festa nuova o spostata nel calendario (dice chi invita e se è una cena o una festa: non il titolo, il luogo o
   la data) e per la «chiamata a tutti», con una frase scelta da un elenco fisso dell'app, mai scritta a mano. Passa dall'account Cloudflare di
   Marco e da Apple: vedono quando parte, da quale connessione e verso quale telefono, non che cosa c'è scritto (la busta la apre solo il
   telefono che la riceve). Sempre l'1/1/2027 Marco ha voluto che il campanello si proponga da sé: è l'unica domanda che l'app fa all'apertura.
   Una finestra con «Attiva» e «No, grazie», solo col campanello collegato e mai a metà di quello che si sta facendo: al più una volta al giorno
   finché non si risponde («Attiva», «No, grazie» o la ✕ nei Messaggi), e dopo un no non si chiede più. Chi aveva già il numero sull'icona, e non
   aveva detto di no, viene iscritto senza domande, e la finestra glielo dice con il tasto per spegnere. Ogni altra scelta resta nelle Impostazioni.
   Con l'app aperta una chiamata a tutti si vede anche in una fascia in alto, su ogni pagina (nei Messaggi solo se lì non è in vista), finché non è
   letta e al più per un quarto d'ora.
   E l'ha voluto prioritario: **niente, nell'app, deve farlo tardare**. Suona appena il messaggio è arrivato nello spazio di famiglia, prima di ogni
   altra richiesta, e se non riesce riprova subito. Chi aggiunge qualcosa a quel punto lo mette dopo.
10. **Contenuti veri.** Da fonte verificabile; se la fonte manca, lo si dice.
11. **Come viene chiamato.** Nei testi per i figli Marco è «papà»; per A ed E è «Marco»; per F chiedere.

## Dati delle persone
L'app riguarda familiari reali, tra cui una minore. Nel codice, nei commenti, nei nomi dei file, nei commit e nelle
configurazioni c'è **solo la lettera**: niente nomi, indirizzi, fermate di casa, percorsi, orari,
turni, foto. Vale anche per gli esempi: niente attività o giorni veri.
- **Le app partono vuote.** Nessuna linea, fermata, orario o preferenza già pronta: ognuno sceglie le sue sul telefono
  dopo la consegna. Dal 27/12/2026 vale anche per Muoviti, nell'app di Marco.
- **I nomi si assegnano alla consegna** e restano sul telefono (e nei dati cifrati di Regia): mai nel repository.
- Il controllo dei nomi, se serve, usa un elenco che non sta mai nel repository (`sorgenti/prove/.nomi-privati` sul
  computer, o la chiave segreta facoltativa `NOMI_PRIVATI` per le prove su GitHub); senza elenco il controllo si salta.

## Modo di lavorare
- Un ramo per ogni lavoro; su `main` entra solo ciò che passa le prove. Su `main` scrivono anche i lavori automatici dei dati.
- Si modificano solo i sorgenti: le cartelle pubblicate le costruisce GitHub.
- Un cambio al motore o alla struttura comune fa girare le prove di tutte le app.
- Ogni modifica dichiara: quali app tocca, se cambia i dati salvati, come provarla sul telefono.
- Pubblicazione solo quando Marco lo dice.
- Telefoni di riferimento: vedi `configurazione/app.json` (tutti con iOS 27 o seguenti); Regia anche su iPad.
