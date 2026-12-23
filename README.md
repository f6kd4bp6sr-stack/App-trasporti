# App trasporti

Casa nuova di **Family**, di **Muoviti** (con le pagine Marco e Regia) e delle app collegate (Festa, Stampa, Carte).

> **Stato: pubblicato da qui dal 20/12/2026.** Le copie vecchie in `mie-app` si spengono con il passo 8 di [MIGRAZIONE.md](MIGRAZIONE.md).

## Le app

| App | Indirizzo | Chi la usa |
|---|---|---|
| Muoviti, con Marco e Regia (tre pagine affiancate) | `…/App-trasporti/muoviti/` | Regia, su iPhone e iPad |
| Family, un ingresso per lettera | `…/App-trasporti/family/a/` … `/f/` | gli ingressi A–F |
| Festa e Stampa | `…/App-trasporti/festa/`, `…/stampa/` | aperte dai QR dei biglietti |
| Carte | `…/App-trasporti/carte/` | segnapunti da solo, stesso codice di Family |

Indirizzo di base: `https://f6kd4bp6sr-stack.github.io/App-trasporti/`. Le cartelle restano quelle di oggi,
così i collegamenti tra le app non cambiano.

## Come è organizzato

```
sorgenti/            il codice: family, muoviti, festa, stampa, carte-app, mappa, vicino, avvisi, prove, controlla.sh,
                     comprimi.py (la compressione dei file pubblicati, la stessa per tutte le app)
licenze/             lettore e generatore di QR, con le loro licenze
configurazione/
  app.json           una voce per app: Regia, Marco, A–F (colore, voci del profilo, telefono e schermo). Solo lettere.
muoviti/             solo i dati GTT (fermate, vie, linee, mappa) e le icone disegnate di Muoviti; il resto lo costruisce GitHub
strumenti/           prove-veloci.txt, pagina vuota per l'indirizzo di base, robots.txt
.github/workflows/   costruisci-prova-pubblica (a ogni modifica su main e ogni ora per gli avvisi), fermate GTT (ogni lunedì)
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

## Mezzi in movimento sulla mappa (23/12/2026)

- Sulla mappa di «Cerca» compaiono da soli i mezzi delle linee che passano dalle fermate in elenco: una targhetta col numero della linea e una
  punta dalla parte verso cui vanno (`mezzi()` in `mappa.js`). Sbiaditi finché la posizione è solo l'ultima che il server ricorda (spariscono
  dopo 15 secondi se non si fanno sentire), pieni quando arriva una posizione nuova; via dopo 90 secondi di silenzio o quando il mezzo esce.
- `segui()` in `mezzi.js` tiene un solo collegamento con «Muoversi a Torino» e solo finché la mappa è davvero in vista: pagina «Cerca» aperta,
  app in primo piano, niente schermata di sblocco, mappa non chiusa, rete presente (scorrendo la pagina sotto la mappa resta aperto). Fuori da lì
  il collegamento è chiuso. Al server si dicono le linee (al massimo 24, le più vicine, mandate in ordine alfabetico; col suo nome: `63/` →
  `63B`, `13+` → `13B`, `16 CD` → `16CD`, `STAR 2` → `ST2`), mai le coordinate. Dalle linee chieste chi gestisce il server può capire all'incirca
  la zona (qualche centinaio di metri, misurato sull'elenco GTT): in Gestione è scritto. L'alternativa che non lo dice è ascoltare tutte
  le linee (`#`): circa 17 MB l'ora con la mappa aperta.
  Cambiando zona ci si iscrive alle linee nuove e si lasciano le altre sullo stesso collegamento, al massimo una volta al secondo. Se il
  collegamento cade i mezzi sbiadiscono subito e si riprova dopo 3, 6, 12… secondi (al massimo 60; l'attesa riparte da capo quando il
  collegamento ha retto mezzo minuto); un silenzio di 75 secondi lo fa richiudere e riaprire.
- È un'eccezione, decisa da Marco, alla regola «dati esterni solo a richiesta» (regola 9 di `REGOLE.md`). Uso privato in famiglia, senza scopo
  di lucro; la fonte è scritta sotto la mappa e in Gestione. Il servizio non è documentato e può cambiare o chiudere senza avviso: in quel caso
  la mappa resta com'era, senza mezzi.
- Acceso nell'app di Marco con `mezzi:true` in `OPZ_VIC` (`sorgenti/muoviti/index.html`); nelle app personali con `MEZZI_VIVI` in
  `sorgenti/family/app.html` (un punto solo). Le app personali ricevono `mezzi.js` e il permesso di collegarsi (`wss://mapi.5t.torino.it`
  nella pagina) già a interruttore spento. Il diario di `segui()` (collegamenti riusciti, linee, mezzi, rifiuti) si legge nel risultato della
  prova in Regia.
- Prove: `mezzi_mappa_t` (un server finto fatto come quello vero). In tutte le prove ogni contesto nasce con un server dei mezzi finto e muto
  (`base.py`): nessuna prova si collega al server vero.
- Dati salvati: nessuno, né sul telefono né altrove.
- Per tornare indietro: `MEZZI_VIVI = false` (app personali) o togliere `mezzi:true` (app di Marco) e una pubblicazione; per tutto,
  `git revert` dei commit di questa modifica su main.
