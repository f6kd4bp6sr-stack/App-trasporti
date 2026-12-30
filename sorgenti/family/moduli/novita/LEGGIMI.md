# 🔔 Novità

Scheda comune alle sezioni Caluso, Semestre filtro e Ingegneria PoliTo: data, titolo, spiegazione e link alla fonte. Nel catalogo è `nascosto`: non si accende, la caricano gli altri moduli.

- **Raccolta**: `sorgenti/novita/novita.py`, dentro `pubblica.yml`, più volte al giorno (al massimo ogni 5 ore). Scrive `muoviti/novita.json`, che non sta nel repository: la memoria è la copia pubblicata.
- **Fonti**: Extra.To, Ministero dell'Università, avvisi UPO (dal file dell'app Semestre filtro), Politecnico di Torino, CISIA; documenti nuovi nelle pagine UPO e Politecnico; cambiamenti dei documenti usati dalle schede (`base.json`).
- **Fonte non letta oggi**: la scheda lo dice, con l'ultimo giorno riuscito e il link al sito (`mute`).
- **Che cosa non fa**: non riscrive le schede. Se cambia un documento esce la novità «Documento aggiornato»; poi le schede si rileggono e si correggono a mano, e in `base.json` si mette la nuova data del documento.
- **Voci scritte a mano**: `sorgenti/novita/base.json`, `voci` = [data, titolo, indirizzo, fonte, spiegazione].
- **In Oggi** (dal 29/12/2026): «📌 In arrivo» conta le novità degli ultimi 7 giorni non ancora guardate (`usa.nuove("<sezione>")`). Sono guardate quando la prima «Nuova» della scheda è stata sullo schermo; la scheda le tiene tutte aperte (almeno tre voci), le più vecchie sono dietro «Altre novità».
- **Nuova sezione**: una chiave in `voci`, una fonte in `FONTI`, `"novita": true` nella voce del catalogo, e nel modulo `FM.caricaModuli(["novita"])` con `usa.carta("<sezione>")` (la sezione si chiama come il modulo).
- Dati salvati: nessuno nello spazio di famiglia; sul telefono `fm-novita-v1` (ultima copia) e `fm-novita-viste` (data e titolo delle novità già guardate, solo quelle recenti).
- Prove: `sorgenti/prove/novita_t.py` (la raccolta) e `in_arrivo_novita_t.py` (la riga in Oggi).
