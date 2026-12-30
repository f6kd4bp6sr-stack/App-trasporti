# 🧩 Ampliamenti di Family

Ogni ampliamento è **una cartella** qui dentro, con un file `modulo.js` e un `LEGGIMI.md`. Regia decide per chi è acceso (Muoviti → 👪 → Ampliamenti); sul telefono compare nella sezione 🧩 «Altro».

```
sorgenti/family/moduli/
  catalogo.json        elenco degli ampliamenti (id, nome, icona, descrizione, stato, per = lettere accese di partenza)
  _modello/            punto di partenza da copiare (non pubblicato)
  lista/               Lista condivisa (spesa, regali, cose da fare)
  regali/              Regali per i ragazzi (Noi due)
  agenda/              Agenda di coppia (Noi due)
  note/                Note e promemoria (Noi due)
  zaino/               Zaino pronto (angolo di B) — per ora nascosto ("nascosto": true nel catalogo)
  barzellette/         Libro delle barzellette (angolo di B, al posto dello zaino)
  settimana/           La mia settimana (angolo di B)
  turni/               Calendario e turni (Per me, D ed E)
  calcio/              Calcio: Serie A, squadre, classifica, giocatori (Per me, D, E ed F)
  carte/               Carte: segnapunti da 2 a 4 giocatori, serata, regole e regole di casa (Per me, C ed F)
  caluso/              Caluso: treni e bus, spento per tutti finché Regia non lo accende (Per me)
  semestre/            Semestre filtro: solo informazioni e avvisi, spento per tutti (Per me)
  ingegneria/          Ingegneria al Politecnico di Torino: solo informazioni, spento per tutti (Per me)
  <nuovo>/modulo.js    un ampliamento nuovo
```

`pubblica.py` copia ogni `<id>/modulo.js` in `family/moduli/<id>.js` e il catalogo in `family/moduli/catalogo.json`, controlla la sintassi e che ogni voce del catalogo abbia la sua cartella.

## Sezioni
`"sezione": "noi"` mette l'ampliamento nella sezione 💞 **Noi due**: la vedono solo Marco (in Regia) e i membri che ce l'hanno accesa; i dati si leggono solo tra loro (`FM.partecipanti(id)`). Senza sezione va in 🧩 **Altro**.

`"sezione": "angolo"` con `"proprietario": "b"` è la sezione ⭐ di un membro: per lui «Il mio angolo», per Marco e per chi ce l'ha accesa il suo nome.

`"sezione": "mio"` è la sezione 🗓️ **Per me**: compare solo nell'app di chi ce l'ha accesa, non in Regia; i dati restano nel proprio file.

`"nascosto": true` toglie l'ampliamento a tutti, Regia compresa, senza cancellarne i dati: per rimetterlo basta togliere il campo.

Un ampliamento può esporre, oltre a `riassunto()` e `pagina(el)`: `tasti()` e `azione(nome)` (i tasti animati in cima alla pagina, vedi il README di Family), `aggiorna(forza)` (usata da «trascina verso il basso») e `apertura()` (chiamata all'apertura dell'app e quando ci si torna: per chi legge dati da fuori, come Calcio); `date()`, con `"date": true` nel catalogo: le scadenze per «📌 In arrivo» in Oggi, elenco di `{ da, a, t }` (due `Date` e il titolo; `a` alle 23:59 se vale tutto il giorno).

`"novita": true` nel catalogo: la sezione ha la scheda Novità, e Oggi dice quante ce ne sono da guardare (vedi `novita/LEGGIMI.md`).

`"cerca": true` nel catalogo: chi ha il modulo lo trova per nome anche nella ricerca di Muoviti, da tre lettere in su, prima delle fermate (oggi solo `caluso`).

Per passare da una pagina all'altra ogni app definisce `window.FM_VAI`: `modulo(id)` apre la pagina di un modulo, `cerca(testo)` apre la ricerca di Muoviti già fatta. Se manca (un'app rimasta alla versione di prima), il modulo non mostra il tasto.

`"pagina": true` (con `"sezione": "pagina"`) è una pagina del motore che si accende come un modulo: oggi solo `messaggi`. Non ha cartella né `modulo.js`.

## Accensione
Il campo `per` del catalogo accende l'ampliamento di partenza per quelle lettere (es. `"per": ["a"]`). Quando Regia accende o spegne un ampliamento per un membro in «Moduli», vale la sua scelta per quell'ampliamento; gli altri continuano a seguire il catalogo.

## Regole
- Nessun nome o dato personale nel codice: i dati stanno in `FM.datiModulo(id)` (il proprio file cifrato) e si leggono di tutti con `FM.datiModuloTutti(id)`.
- Ogni telefono scrive solo i propri dati: per le cose condivise si uniscono i dati di tutti (vince il più recente).
- Testo breve e in italiano; per l'ingresso semplificato (`P.semplice`) pulsanti grandi e poche parole.

## Aiuti comuni del motore
`FM.id()` (identificativo casuale), `FM.iso(d)` (data locale `AAAA-MM-GG`), `FM.giornoLabel("AAAA-MM-GG")` («Oggi, lunedì 6 dic»), `FM.GIORNI_DOM` (settimana da domenica), `FM.MESI`, `FM.MESI3`.
Ogni modulo tiene una riserva propria (`const iso = FM.iso || (…)`), perché un telefono può avere ancora un motore vecchio in cache. Gli elenchi dei giorni restano nel modulo quando partono dal lunedì o hanno abbreviazioni diverse.
Facoltativo: `riassunto()` nella definizione del modulo restituisce una riga per i riquadri di «Oggi» nella Regia.

## Un ampliamento nuovo
1. Copia `_modello/` in una cartella con l'id nuovo (lettere minuscole, es. `compleanni/`).
2. Scrivi `modulo.js` (vedi il modello) e `LEGGIMI.md`.
3. Aggiungi la voce in `catalogo.json`.
4. `python3 sorgenti/family/pubblica.py`, poi `python3 sorgenti/muoviti/pubblica.py`, commit e push.
5. In Regia → Ampliamenti accendilo per chi lo deve vedere.
