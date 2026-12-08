# 😂 Libro delle barzellette

Ampliamento della sezione ⭐ angolo: barzellette per bambini, da leggere sul telefono.

## Che cosa fa
- **La barzelletta di oggi**: una al giorno, scelta dalla data (stesso giorno = stessa barzelletta; non si ripete finché non sono passate tutte).
- **Il libro**: una barzelletta per pagina, scritta grande. La risposta è coperta e compare con «Tocca per la risposta» (un tocco sul foglio o sul tasto). Si sfoglia con «‹ Indietro» / «Avanti ›» o scorrendo col dito; in basso il numero di pagina («12 di 105»).
- **Categorie**: Tutte (una per genere a turno), Colmi, Indovinelli, Animali, Scuola, Freddure, Toc toc, ⭐ Preferite.
- **☆ / ⭐** mette o toglie dalle preferite, **🎲 A caso** apre una pagina a sorte, **📣 Raccontala alla famiglia** (dopo una conferma) manda domanda e risposta nella chat di famiglia.
- Nei riquadri di «Oggi» compare l'inizio della barzelletta del giorno (`riassunto()`).

## Dati
I testi stanno nel codice. Con `FM.salvaModulo` si salva **solo** `pref`: l'elenco delle preferite (chiavi stabili ricavate dal
testo, non numeri di pagina). Il segnalibro (categoria e barzelletta a cui si era arrivati) resta sul telefono (`localStorage`,
chiave `fm-barz-seg-<lettera>`), così sfogliare non fa partire una sincronizzazione a ogni pagina. Nient'altro: nessun nome,
nessun dato personale.

## Aggiungere barzellette
In `modulo.js`, dentro `TESTI`, aggiungi una riga nella categoria giusta:

```js
["Domanda o prima parte", "Risposta o finale"],   // con la risposta coperta
["Battuta tutta intera, senza risposta separata"], // senza risposta
toc("Nome", "Finale del toc toc"),                 // solo in toctoc
```

Regole: adatte a una bambina di 10 anni (gentili, niente volgarità, paura o stereotipi), non più di 260 caratteri, nessun doppione. Per andare a capo dentro un testo si usa `\n`. Cambiare il testo di una barzelletta cambia la sua chiave: chi l'aveva tra le preferite la perde. Poi `python3 sorgenti/family/pubblica.py` e `python3 sorgenti/prove/barzellette_t.py`.

## Da dove vengono i testi
Sono giochi di parole della tradizione orale italiana (colmi, indovinelli, freddure che si raccontano a scuola) e testi originali scritti per questo libro. Nessuna raccolta copiata, nessun personaggio protetto di cartoni, film o marchi.
