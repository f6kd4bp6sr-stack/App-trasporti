# «Carte» da sola

Il segnapunti delle carte di Family, come app a sé: nessun collegamento alla famiglia, nessuna chiave, niente in rete.
Partite, regole di casa, nome e scelte restano sul telefono (memoria separata da quella di Family: chiavi `fm-s-…`, `fm-carte-partita-s`, `carte-app-nome`).

- La pagina del gioco è **la stessa di Family** (`sorgenti/family/moduli/carte/modulo.js`, copiata qui come `carte.js`), montata da sola;
  il motore di Family (`motore.js`) c'è solo per stile, suoni, sfondi e salvataggio: senza collegamento non parla con nessuno.
- `avvio.js` dà alla memoria un nome suo; `prima.js` dice chi gioca; `app.js` monta la pagina e le Impostazioni (nome, sfondo, suoni).
- Costruzione: `python3 sorgenti/carte-app/pubblica.py` → cartella `carte/` alla radice (pagina, script, regole, manifest, icone, lavoro senza rete).
- Per aggiornarla alle Carte di Family: rifare la costruzione dopo aver portato qui le modifiche di `main`.

Sta nel ramo `App-carte`. GitHub pubblica solo `main`: finché resta nel ramo l'app non ha un indirizzo e non si può installare.
