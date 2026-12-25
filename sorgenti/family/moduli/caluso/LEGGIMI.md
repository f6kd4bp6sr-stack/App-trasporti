# 🚆 Caluso

Sezione 🗓️ **Per me**. Come si parte da Caluso e come ci si torna: prossime corse in treno e in bus, coincidenze per Torino, Provibus a chiamata, link ufficiali.
**Spento per tutti** (`"per": []`): lo accende Regia → Moduli. A chi serve non si scrive qui né nel catalogo: è un dato della persona e sta solo nei dati cifrati di Regia.

- **Treni**: scritti in `modulo.js` dall'orario ufficiale Trenitalia «Regionale digitale Piemonte - Valle d'Aosta», quadro 113, valido **dal 13/12/2026 al 12/6/2027**
  (https://www.trenitalia.com/content/dam/trenitalia/allegati/info/orario-digitale/orari-regionali/Regionale_Piemonte_Valle_D_Aosta.pdf). A Caluso fermano 35 treni regionali; i Regionali Veloci no,
  quindi per Torino si cambia a Chivasso (la coincidenza è quella del quadro). Tutti gli orari sono stati riconfrontati con il PDF il 25/12/2026.
- **Da rifare a ogni cambio orario** (il prossimo il 13/6/2027): scaricare il PDF nuovo, riscrivere `VERSO_CHIVASSO`, `VERSO_IVREA` e `VALE`. Fuori da `VALE` il modulo non mostra treni e lo dice.
- **Bus GTT** (3310, 3321, 3445, 4108): `muoviti/caluso.json`, dal GTFS ufficiale con `sorgenti/vicino/caluso.py`, ogni lunedì con le fermate (`fermate.yml`): 120 giorni, con i giorni veri di ogni corsa.
  Senza rete resta l'ultima copia sul telefono.
- **Provibus**: numeri dalla locandina Extra.To del 1° aprile 2026. Orari e tariffe 2026 non trovati da fonte certa: la pagina dice di chiederli al telefono. **Linea 265**: orario non trovato, solo il link.
- Sono orari programmati: niente ritardi in tempo reale. Dal telefono non parte nessuna informazione personale.
- Dati salvati: nessuno nello spazio di famiglia; sul telefono `fm-caluso-v1` (verso, dove, copia dei bus).
- Prova: `sorgenti/prove/caluso_t.py`.
