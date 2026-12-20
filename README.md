# App trasporti

Casa nuova di **Family**, di **Muoviti** (con le pagine Marco e Regia) e delle app collegate (Festa, Stampa, Carte).

> **Stato: in preparazione.** Qui c'è solo l'organizzazione. Il codice è ancora nel repository `mie-app`, da dove
> le app vengono pubblicate. Il trasloco si fa in una volta sola seguendo [MIGRAZIONE.md](MIGRAZIONE.md).

## Che cosa ci sarà

| App | Indirizzo dopo il trasloco | Chi la usa |
|---|---|---|
| Muoviti, con Marco e Regia (tre pagine affiancate) | `…/App-trasporti/muoviti/` | Regia, su iPhone e iPad |
| Family, un ingresso per lettera | `…/App-trasporti/family/a/` … `/f/` | gli ingressi A–F |
| Festa e Stampa | `…/App-trasporti/festa/`, `…/stampa/` | aperte dai QR dei biglietti |
| Carte | `…/App-trasporti/carte/` | segnapunti da solo, stesso codice di Family |

Indirizzo di base: `https://f6kd4bp6sr-stack.github.io/App-trasporti/`. Le cartelle restano quelle di oggi,
così i collegamenti tra le app non cambiano.

## Come è organizzato

```
sorgenti/            il codice (uguale a oggi): family, muoviti, festa, stampa, carte-app, mappa, vicino, avvisi, prove
librerie/            lettore e generatore di QR, con le loro licenze (oggi in mie-app/licenze)
configurazione/
  app.json           una voce per app: Regia, Marco, A–F (colore, telefono, schermo, sezioni). Solo lettere.
dati/                fermate, vie, linee e mappa GTT, aggiornati dai lavori automatici
strumenti/           migra.sh (il trasloco) e, dopo, la costruzione
.github/workflows/   costruisci-prova-pubblica, avvisi GTT, fermate GTT
REGOLE.md            regole fisse e modo di lavorare: da leggere prima di ogni modifica
```

Le cartelle pubblicate (`family/`, `muoviti/`, …) **non** stanno nel repository: le costruisce GitHub, dopo le prove.
Tutto è comune: un motore, una struttura, moduli che Regia assegna. Le differenze tra persone stanno solo in
`configurazione/app.json` e nei dati cifrati.
