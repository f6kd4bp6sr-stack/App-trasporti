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
- `sorgenti/family/mezzi.js`: per ora solo la prova in Regia → Collegamenti → «Prova posizioni mezzi». Ascolta 20 secondi il server pubblico di
  «Muoversi a Torino» (MQTT dentro un WebSocket; indirizzo e formato controllati sul codice dell'app libera BusTO; nessuna licenza dichiarata) e
  guarda se il feed ufficiale GTT (uso non commerciale, citando la fonte) è leggibile da una pagina. Niente parte senza toccare il tasto.
  I due indirizzi sono permessi solo nella pagina dell'app di Marco; le app personali non ricevono `mezzi.js`.
- Prove: `mappa_prima_t` (un telefono finto che conta le richieste di posizione) e `passaggio_versione_t` (dalla versione pubblicata a quella
  nuova con i dati già sul telefono, poi senza rete, chiusa e riaperta).
- Dati salvati: nessuno cambia forma. Voci nuove, solo sul telefono: `vicino-zona`, `vicino-no`, `vicino-mappa`.
- Per tornare indietro: nelle sole app personali `MAPPA_PRIMA = false` e una pubblicazione; per tutto, `git revert` dei commit di questa modifica
  su main (la pubblicazione rimette la versione di prima; i telefoni si aggiornano da soli alla riapertura).
