# 🚆 Caluso

Sezione 🗓️ **Per me**. Come si parte da Caluso e come ci si torna: prossime corse in treno e in bus, coincidenze per Torino, Provibus a chiamata, link ufficiali.
**Spento per tutti** (`"per": []`): lo accende Regia → Moduli. A chi serve non si scrive qui né nel catalogo: è un dato della persona e sta solo nei dati cifrati di Regia.

- **Treni**: scritti in `modulo.js` dall'orario ufficiale Trenitalia «Regionale digitale Piemonte - Valle d'Aosta», quadro 113, valido **dal 13/12/2026 al 12/6/2027**
  (https://www.trenitalia.com/content/dam/trenitalia/allegati/info/orario-digitale/orari-regionali/Regionale_Piemonte_Valle_D_Aosta.pdf). A Caluso fermano 35 treni regionali; i Regionali Veloci no,
  quindi per Torino si cambia a Chivasso (la coincidenza è quella del quadro; tre vengono dal quadro 11: 11314 tutti i suoi giorni, 11373 e 11380 nei festivi). Tutti gli orari sono stati riconfrontati con il PDF il 25/12/2026.
- **Da rifare a ogni cambio orario** (il prossimo il 13/6/2027): scaricare il PDF nuovo, riscrivere `VERSO_CHIVASSO`, `VERSO_IVREA` e `VALE`. Fuori da `VALE` il modulo non mostra treni e lo dice.
- **Bus GTT** (3310, 3321, 3445, 4108): `muoviti/caluso.json`, dal GTFS ufficiale con `sorgenti/vicino/caluso.py`, ogni giorno con le fermate (`fermate.yml`): 120 giorni, con i giorni veri di ogni corsa.
  Senza rete resta l'ultima copia sul telefono.
- **Provibus**: numeri dalla locandina Extra.To del 1° aprile 2026. Orari e tariffe 2026 non trovati da fonte certa: la pagina dice di chiederli al telefono. **Linea 265**: non risulta da fonte certa che fermi a Caluso, quindi non c'è.
- **Novità**: scheda comune `novita`.
- **Prezzi e regole** (`COSTI`): tariffa Trenitalia 39/13 e Formula 41/13 (dal 15/9/2026), prontuario GTT (dal 1/7/2026), condizioni sui biglietti (dal 4/12/2026). I prezzi del treno sono calcolati dai chilometri dei quadri. Da rileggere a ogni cambio di tariffe.
- **Fino a quando valgono**: la pagina conta i giorni di treni e bus e avvisa negli ultimi 30.
- **Disegni** (`FIG`, 25/12/2026): la prossima corsa come percorso con il cambio, i prezzi sulla linea delle stazioni, i passi del Provibus e del biglietto, le barre di validità. Orari e prezzi restano testo vero.
- **Collegata a Muoviti** (29/12/2026): con Torino scelta, all'andata e al ritorno, il tasto «🚌 Mezzi a Porta Susa» apre la ricerca di Muoviti su «Porta Susa», con la mappa lì e gli arrivi.
  E in Muoviti, scrivendo «cal…», il primo risultato apre questa pagina, solo per chi ha il modulo (`"cerca": true` nel catalogo). Le due strade sono in `window.FM_VAI`, che ogni app definisce per sé.
- Sono orari programmati: niente ritardi in tempo reale. Dal telefono non parte nessuna informazione personale.
- Dati salvati: nessuno nello spazio di famiglia; sul telefono `fm-caluso-v1` (verso, dove, copia dei bus).
- Prove: `sorgenti/prove/caluso_t.py`; il collegamento con Muoviti: `caluso_mezzi_t.py`, `caluso_casi_t.py`, `caluso_schermi_t.py`.
