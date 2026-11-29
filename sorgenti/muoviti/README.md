# 🚋 Muoviti — sorgenti

Web app per iPhone: tram 10 GTT casa (Corso Umbria 14) → Statuto → Caserma Monte Grappa → ufficio (Corso IV Novembre 40) e ritorno, con bus 60 facoltativo sotto casa.

- **Indirizzo:** https://f6kd4bp6sr-stack.github.io/mie-app/muoviti/ — Safari → Condividi → «Aggiungi alla schermata Home».
- **Piattaforma leggera:** un solo `index.html` (HTML+CSS+JS), nessuna libreria, caratteri di sistema iOS, nessuna richiesta a terzi tranne il meteo Open-Meteo.

## Cosa mostra
- Piano del giorno (uscita 07:00 / 14:00, modificabili), prossimi passaggi, schema del percorso, «Esci adesso».
- Orari solo da passaggi reali GTT (palina 951 andata, 387 Caprera ritorno). Bus 60: passaggi reali se in Impostazioni ci sono le due paline del 60, altrimenti tempi stimati (`B60`).
- Il piano confronta l'arrivo con il primo calcolato per lo stesso viaggio («arrivo +5′»).
- Popup automatico: automazione di Comandi Rapidi che apre `…/muoviti/#andata` o `#ritorno` (istruzioni in Impostazioni).
- Festivi: domenica, feste nazionali, 24 giugno (San Giovanni), Pasquetta.
- Popup nei giorni scelti (default lun/mer/ven), da 15′ prima a 15′ dopo l'ora di uscita; niente popup nei festivi e in vacanza.
- Avvisi da `muoviti/avvisi.json`, scritto da un'attività programmata (lun-ven 06:31 e 13:31, dom-gio 20:31; senza commit se nulla è cambiato e il controllo ha meno di 8 ore). Campi: `agg` (GG/MM HH:MM), `iso` (data ISO), `linee` [{linee:[…], titolo, quando, url, da, a}] con `da`/`a` in ora di Roma `AAAA-MM-GGTHH:MM`. L'app nasconde gli avvisi scaduti, mette in arancio solo quelli che toccano i viaggi dei prossimi giorni di lavoro e apre il link dell'avviso. Linee seguite: 10 (e 60 se scelto il bus). Controllo «vecchio»: oltre 12 h nelle fasce di viaggio (da 90′ prima a 30′ dopo l'uscita), altrimenti oltre 72 h.

## Aggiornare
1. Modificare `sorgenti/muoviti/index.html`.
2. `python3 sorgenti/muoviti/pubblica.py` → scrive `muoviti/` (index, sw.js, version.json, manifest) e controlla la sintassi JS con node.
3. Commit e push su `main`. L'app ricarica la nuova versione una sola volta per sessione (niente ricariche a ripetizione) e mai con popup o conto alla rovescia aperti.

## Dati da verificare sulla palina
Tempi tra fermate del 10 (Transit), palina 385 e linee a Caserma Monte Grappa (Moovit/OSM), fermate del 60 (findit/OSM), durata delle corse del 60 (stime nel codice, `B60`); numeri di palina del 60 da leggere sulla fermata.

## Memoria sul telefono
Chiavi `mv-…` in localStorage (lette sempre con controllo dei dati): `casa`, `out3`, `walk`, `home2`, `stop`, `casaMode`, `giorni`, `vac`, `mine`, `avv`, `meteo`, `pop-A/R`, `p60a`, `p60r`, `arr-A/R`, `rt-…`.
