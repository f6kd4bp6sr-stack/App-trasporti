# La mappa: dai dati ai riquadri

La mappa di «Cerca» è fatta di file nostri (`muoviti/mappa/`), disegnati dall'app: nessun servizio di mappe esterno.

## Rifarla
1. **I dati grezzi** li scarica GitHub, perché da qui Overture Maps non si raggiunge: Actions → «Mappa: scarica i dati» → Run workflow
   (`sorgenti/mappa/scarica.py`). Finiscono nel ramo `mappa-grezzi`: un `.parquet` per tema e `riassunto.json`.
2. **Qui:** `git fetch origin mappa-grezzi && mkdir -p /tmp/mappa/dati && git archive FETCH_HEAD | tar -x -C /tmp/mappa/dati`
3. **I riquadri:** `python3 sorgenti/mappa/costruisci.py /tmp/mappa/dati` (un minuto e mezzo; `--solo 0_0,0_-1` rifà solo quei riquadri di base,
   in pochi secondi, per provare). La zona intera si scrive in una cartella accanto e si scambia alla fine.
4. **I controlli:** `python3 sorgenti/mappa/costruisci.py --controlla [--vecchia cartella dei riquadri di prima]`: ogni file è JSON, l'indice
   dice i file che ci sono, ogni tratto sta nel suo riquadro, gli anelli sono chiusi e girano nel verso giusto, e (con `--vecchia`) nessun nome
   di via si è perso.

## Che cosa c'è (il formato è scritto in testa a `costruisci.py`)
- `i_j.json`, riquadri **di base** da 2 km: strade, ferrovia e tram, acqua, aree (parchi, boschi, prati, campi, sport, scuole, ospedali,
  piazze, industria, commercio, parcheggi, cantieri), **isolati** (gli edifici fusi in blocchi), nomi delle vie, luoghi.
- `d/I_J.json`, riquadri **di dettaglio** da 1 km: gli edifici uno per uno, alberi e filari, fontanelle, bagni, semafori, strisce, panchine,
  rastrelliere, buche delle lettere, fontane, bancomat.
- `n/I_J.json`: i **numeri civici**, 1 km.
- `citta.json` la vista da lontano; `indice.json` dice che cosa esiste (`strati.d`, `strati.n`) e qual è la scorta (`scorta`: il rettangolo, centro e quartieri attorno, che il telefono scarica da solo); `pesi.json` quanto pesa ogni strato.

## Scelte (23/12/2026)
- **Leggibilità prima di tutto.** Nei luoghi meglio pochi e sicuri: prima OpenStreetMap (edifici e aree con un nome), poi Overture Places solo
  con fiducia alta (0,9; 0,95 per musei, alimentari e monumenti; 0,97 per i centri commerciali) e solo se anche il nome dice che cos'è
  (una «farmacia» deve chiamarsi farmacia). Niente doppioni: non due dello stesso tipo entro 80 m, non lo stesso nome lì vicino.
- I nomi restano quelli della fonte; solo un nome scritto tutto in maiuscolo torna a iniziali maiuscole, quando è chiaramente un nome a parole.
- **Aggiunte scelte da Marco** (23/12, dall'elenco di quello che i dati hanno ancora): il tracciato della **metro** (classe `metro`; dove le due
  gallerie corrono affiancate se ne tiene una), **statue, opere e belvedere**, le **banchine** (`bn`), gli **edifici alti** (`ea` da 25 m, `et` da
  45). Cancellate da Marco: le cime della collina, e bar, ristoranti, hotel, banche, distributori. Non scelte: ponti e gallerie, parcheggi e
  colonnine, giochi e aree cani.
- **I riferimenti** (chiesto da Marco: edifici grandi e statue devono aiutare a orientarsi). Un edificio con un nome che non è una casa (`CASE`)
  va in `en` e ha un colore suo; da `NOTO_BASE` (1000 m²) entra anche nei riquadri di base (classe `noto`); da `NOTO_NOME` (2500 m²), o se è una
  torre, e non ha un tipo suo, è un luogo `r` (solo il nome). Le opere con un nome sono luoghi `a`; i «Monumento a…» restano `n`; le opere che
  non sono statue (`NON_STATUE`: targhe, murales, affreschi) e quelle senza nome restano il punto `ar`. Attenzione: le altezze non sono sempre
  giuste (la Mole risulta 15 m): per questo il colore di riferimento dipende dal nome, non dall'altezza.
- **La scorta** (`SCORTA`, deciso da Marco): il rettangolo che il telefono scarica da solo; il suo peso è in `pesi.json` (`scorta`) e ha un tetto
  in `mappa_t`.
- **Lasciati fuori:** le strade senza classe («unknown», 440 km di tratti quasi tutti senza nome: non c'erano neanche prima), la metro
  sotterranea, le aree «residenziali», militari e religiose, cave, sorgenti.
- **Fonti da citare** (docs.overturemaps.org/attribution): © OpenStreetMap contributors (ODbL), Overture Maps Foundation; edifici anche da
  Microsoft Global ML Building Footprints (ODbL); numeri civici ANNCSU (CC BY 4.0), distribuiti da OpenAddresses; alcuni luoghi da Overture
  Places (Meta, Microsoft e altri: CDLA Permissive 2.0; Foursquare: Apache 2.0). Il testo intero è in `indice.json` («fonte»).
