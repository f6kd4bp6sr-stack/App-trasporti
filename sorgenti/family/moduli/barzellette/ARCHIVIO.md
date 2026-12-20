# Barzellette: capitoli archiviati

Tolti dal libro il 13/12/2026 (su richiesta di Marco): gli indovinelli di Leonardo da Vinci («Profezie», intorno al 1500) e le
risposte di Bertoldo (Giulio Cesare Croce, «Le sottilissime astuzie di Bertoldo», 1606). Testi di pubblico dominio, trascritti
dalle edizioni di Liber Liber. Restano qui, fuori dall'app, se un giorno si volessero rimettere: basta riportare questi due
elenchi in `TESTI` e le due righe in `CAPITOLI` (con la loro nota) di `modulo.js`.

Le due righe di CAPITOLI:

```js
    { id: "leonardo", nome: "Leonardo", icona: "🖌️", nota: "Leonardo da Vinci, «Profezie» (intorno al 1500): parole sue, di pubblico dominio." },
    { id: "bertoldo", nome: "Bertoldo e il Re", icona: "👑", nota: "Giulio Cesare Croce, «Le sottilissime astuzie di Bertoldo» (1606): pubblico dominio." },
```

I testi:

```js
    leonardo: [
      ["Leonardo da Vinci scrive:\n«E si vedrà in gran parte del paese camminare sopra le pelli delli grand'animali.»\nDi che cosa parla?", "Delle scarpe: la suola era di cuoio di bue."],
      ["Leonardo da Vinci scrive:\n«Andranno li omini e non si moveranno, parleranno con chi non si trova, sentiranno chi non parla.»\nDi che cosa parla?", "Del sognare."],
      ["Leonardo da Vinci scrive:\n«Vedrassi molte volte l'uno omo diventare tre, e tutti lo seguano; e spesso l'uno, più certo, l'abbandona.»\nDi che cosa parla?", "Dell'ombra al sole e del riflesso nell'acqua: insieme a te fanno tre. E l'ombra, ogni tanto, se ne va."],
      ["Leonardo da Vinci scrive:\n«Vederassi l'alte mura delle gran città sottosopra ne' loro fossi.»\nDi che cosa parla?", "Delle mura che si specchiano nell'acqua del fossato."],
      ["Leonardo da Vinci scrive:\n«Molti popoli fien quelli che nasconderan sé e sua figlioli e vettovaglie dentro alle oscure caverne.»\nDi che cosa parla?", "Delle formiche."],
      ["Leonardo da Vinci scrive:\n«Molti, per mandare fori il fiato con troppa prestezza, perderanno il vedere e in brieve tutti e sentimenti.»\nDi che cosa parla?", "Di chi soffia sulla candela prima di dormire: resta al buio, e poi si addormenta."],
      ["Leonardo da Vinci scrive:\n«Tutte le cose, che nel verno fien nascoste e sotto la neve, rimarranno scoperte e palese nella state.»\nDi che cosa parla?", "Della bugia, dice Leonardo: non può restare nascosta."],
      ["Leonardo da Vinci scrive:\n«Le penne leveranno li omini, siccome li uccelli, inverso il cielo.»\nDi che cosa parla?", "Delle penne per scrivere: con quello che scrivono portano in alto le persone."],
      ["Leonardo da Vinci scrive:\n«Li animali volatili sosterran l'omini colle loro propie penne.»\nDi che cosa parla?", "Delle piume dei letti."],
      ["Leonardo da Vinci scrive:\n«Con pietra e con ferro si renderà visibile le cose che prima non si vedeano.»\nDi che cosa parla?", "Dell'acciarino: pietra e ferro fanno la scintilla che accende il lume."],
      ["Leonardo da Vinci scrive:\n«I boi colle lor corna difenderanno il foco della sua morte.»\nDi che cosa parla?", "Della lanterna: una volta aveva le pareti di corno di bue, che riparavano la fiamma dal vento."],
      ["Leonardo da Vinci scrive:\n«Discenderà con furia di verso il cielo chi ci darà notrimento e luce.»\nDi che cosa parla?", "Delle olive che cadono dagli ulivi: danno l'olio, per mangiare e per le lampade."],
      ["Leonardo da Vinci scrive:\n«Troverassi dentro a de' noci e de li alberi e altre piante tesori grandissimi, i quali lì stanno occulti.»\nDi che cosa parla?", "Delle casse di legno (di noce, per esempio) in cui si chiudevano i tesori."],
      ["Leonardo da Vinci scrive:\n«L'acqua del mare si leverà sopra l'alte cime de' monti verso il cielo e ricaderà sopra alle abitazione delli omini.»\nDi che cosa parla?", "Delle nuvole e della pioggia."],
      ["Leonardo da Vinci scrive:\n«Il vento passato per le pelli delli animali farà saltare li omini.»\nDi che cosa parla?", "Della piva, la zampogna: l'aria passa nella sacca di pelle e la musica fa ballare."],
      ["Leonardo da Vinci scrive:\n«Per causa delle stelle si vedrà li omini esser velocissimi al pari di qualunche animal veloce.»\nDi che cosa parla?", "Degli sproni: la rotella a forma di stella fa correre il cavallo."],
      ["Leonardo da Vinci scrive:\n«Li omini dormiranno e mangeranno e abiteranno infra li alberi, nati nelle selve e campagne.»\nDi che cosa parla?", "Dei letti, delle tavole e delle case fatti di legno."],
      ["Leonardo da Vinci scrive:\n«Li omini batteranno aspramente chi fia causa della lor vita.»\nDi che cosa parla?", "Del grano, che si batte per fare il pane."]
    ],
    bertoldo: [
      ["Il Re: «Qual è la più veloce cosa che sia?»", "Bertoldo: «Il pensiero.»"],
      ["Il Re: «Qual è il miglior vino che sia?»", "Bertoldo: «Quello che si beve a casa d'altri.»"],
      ["Il Re: «Qual è quel mare che non s'empie mai?»", "Bertoldo: «L'ingordigia dell'uomo avaro.»"],
      ["Il Re: «Qual è la più brutta cosa che sia in un giovane?»", "Bertoldo: «La disubbidienza.»"],
      ["Il Re: «Qual è la più brutta cosa che sia in un mercante?»", "Bertoldo: «La bugia.»"],
      ["Il Re: «Qual è il più gran pazzo che sia?»", "Bertoldo: «Colui che si tiene il più savio.»"],
      ["Il Re: «Qual è quel figlio ch'abbrugia la lingua a sua madre?»", "Bertoldo: «Lo stuppino della lucerna.»"],
      ["Il Re: «Come faresti a pigliar un lepre senza cane?»", "Bertoldo: «Aspettarei che fosse cotto e poi lo pigliarei.»"],
      ["Il Re: «Qual è il più lungo giorno che sia?»", "Bertoldo: «Quello che si sta senza mangiare.»"],
      ["Il Re: «Per che causa vien più presto canuta la testa che la barba?»", "Bertoldo: «Perché i capelli son nati prima della barba.»"],
      ["Il Re: «Qual è quel figlio che pela la barba a sua madre?»", "Bertoldo: «Il fuso.»"],
      ["Il Re: «Qual è quell'erba che fin i ciechi la conoscono?»", "Bertoldo: «L'ortica.»"],
      ["Il Re: «Qual è quella femina che balla sempre nell'acqua e mai non si lava i piedi?»", "Bertoldo: «La barca.»"],
      ["Il Re: «Qual è colei che nessun non la vuole in casa?»", "Bertoldo: «La colpa.»"],
      ["Il Re: «Qual è quel storto che taglia le gambe a tutti i dritti?»", "Bertoldo: «Il ferro, overo falce da mietere il grano.»"],
      ["Il Re: «Qual è la più bianca cosa che sia?»", "Bertoldo: «Il giorno.»"]
    ],
```

Le fonti che erano nell'elenco dei siti:

- Wikisource · Leonardo da Vinci, le opere — https://it.wikisource.org/wiki/Autore:Leonardo_da_Vinci
- Liber Liber · Leonardo, Aforismi, novelle e profezie (PDF) — https://linux.studenti.polito.it/static_resources/liberliber/biblioteca/l/leonardo/aforismi_novelle_e_profezie/pdf/aforis_p.pdf
- Liber Liber · Croce, Bertoldo e Bertoldino (PDF) — https://linux.studenti.polito.it/static_resources/liberliber/biblioteca/c/croce/bertoldo_e_bertoldino_etc/pdf/bertol_p.pdf
