# 🃏 Carte

Sezione 🗓️ **Per me** dell'ingresso C (`"solo": ["c"]`), con il tasto nella barra in basso: il segnapunti per le partite a carte
collezionabili in casa, **da 2 a 4 giocatori**, con un solo telefono al centro del tavolo.

## Modi
- **Classica**: 20 punti vita. **Commander**: 40 punti vita, danno da ogni comandante avversario, sconfitta a 21 dallo stesso.
- **Di casa**: punti vita di partenza, limite del veleno e del danno da comandante scelti da chi gioca (0 = non si usa).

## Il tavolo (a tutto schermo)
Un riquadro per giocatore, quelli sopra girati di 180°: a due uno sopra e uno sotto; a tre due sopra e uno largo sotto; a quattro 2×2.
Tocco a destra +1, a sinistra −1; il tasto dei segnalini apre ±5, veleno e danno dai comandanti (che toglie anche vita).
Sconfitta automatica (vita a 0, veleno al limite, 21 da un comandante) con «Non era così»; quando resta un giocatore: «Vince…» e
«Segna nella serata». In mezzo: dado (d20, d6, moneta, chi comincia), annulla l'ultimo tocco, turno (salta gli sconfitti), menu.
Lo schermo resta acceso dove il telefono lo permette (Wake Lock).

## Pagina
Nuova partita (modo, quanti, nomi ed elemento di ognuno), serata (vittorie di oggi) e storico (ultime 40), regole in breve (il turno,
le parole chiave, i numeri da ricordare: testi scritti da noi) e **regole di casa** (elenco che si scrive, cambia e toglie).
In cima i quattro tasti animati: `tasti()` e `azione()` (gioca/riprendi, serata, regole, di casa).

## Grafica
Richiama il gioco senza copiarlo: cinque elementi nostri (sole, onda, ombra, fiamma, foglia) disegnati qui, cornici «da carta»,
numeri con le grazie. **Niente** logo, simboli di mana, immagini o testi ufficiali: sono di chi pubblica il gioco.

## Dati
- Nei dati propri (cifrati, sincronizzati): `regole`, `pers` (numeri del modo di casa), `giocatori` (nomi ed elementi), `storico`.
- Sul telefono (`localStorage`, `fm-carte-partita-<lettera>`): la partita in corso, così un tocco non fa partire una sincronizzazione.

Prove: `sorgenti/prove/carte_t.py`.
