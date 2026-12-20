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
