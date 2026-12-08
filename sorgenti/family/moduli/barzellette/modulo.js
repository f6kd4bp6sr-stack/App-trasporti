/* Ampliamento «Libro delle barzellette» (sezione ⭐ angolo): una barzelletta al giorno e un libro da sfogliare,
   una barzelletta per pagina, scritta grande. La risposta resta coperta finché non si tocca il foglio.
   Dati propri (FM.datiModulo): solo le preferite (chiavi stabili dei testi). Il segnalibro (categoria e pagina) resta sul telefono:
   così sfogliare non fa partire una sincronizzazione a ogni pagina.
   I testi sono giochi di parole della tradizione orale italiana (colmi, indovinelli, freddure) e testi originali:
   nessun personaggio protetto, nessun nome di persona vera. Per aggiungerne: vedi LEGGIMI.md. */
(function () {
  const ID = "barzellette";

  /* ---------- i testi: per ogni categoria un elenco di [domanda, risposta]; senza risposta separata basta [testo] ---------- */
  const toc = (chi, finale) => ["Toc toc!\n— Chi è?\n— " + chi + ".\n— " + chi + " chi?", "— " + finale];
  const TESTI = {
    colmi: [
      ["Qual è il colmo per un giardiniere?", "Piantare in asso gli amici."],
      ["Qual è il colmo per un idraulico?", "Non capire un tubo."],
      ["Qual è il colmo per un pizzaiolo?", "Avere una figlia che si chiama Margherita."],
      ["Qual è il colmo per un astronauta?", "Non avere spazio in casa."],
      ["Qual è il colmo per un matematico?", "Dare i numeri."],
      ["Qual è il colmo per un dentista?", "Restare a bocca aperta."],
      ["Qual è il colmo per un pescatore?", "Non sapere che pesci pigliare."],
      ["Qual è il colmo per una sarta?", "Perdere il filo del discorso."],
      ["Qual è il colmo per un fotografo?", "Non essere obiettivo."],
      ["Qual è il colmo per un batterista?", "Ritrovarsi con le batterie scariche."],
      ["Qual è il colmo per un ascensore?", "Avere una giornata piena di alti e bassi."],
      ["Qual è il colmo per una parrucchiera?", "Avere un diavolo per capello."],
      ["Qual è il colmo per un muratore?", "Parlare al muro."],
      ["Qual è il colmo per un cuoco?", "Combinarne di cotte e di crude."],
      ["Qual è il colmo per un meteorologo?", "Cadere dalle nuvole."],
      ["Qual è il colmo per un oculista?", "Non vedere l'ora di andare in vacanza."],
      ["Qual è il colmo per un nuotatore?", "Fare un buco nell'acqua."],
      ["Qual è il colmo per un palloncino?", "Darsi un sacco di arie."]
    ],
    indovinelli: [
      ["Ha i denti ma non morde. Che cos'è?", "Il pettine."],
      ["Più è nera, più è pulita. Che cos'è?", "La lavagna."],
      ["Ha due lancette e cammina sempre, ma non fa mai un passo. Che cos'è?", "L'orologio."],
      ["Ha il collo ma non ha la testa. Che cos'è?", "La bottiglia."],
      ["Più ne togli e più diventa grande. Che cos'è?", "La buca."],
      ["Parla senza bocca e racconta senza voce: lo apri e ti porta lontano. Che cos'è?", "Il libro."],
      ["Tutti lo sanno aprire, nessuno lo sa richiudere. Che cos'è?", "L'uovo."],
      ["Cade sempre ma non si fa mai male. Che cos'è?", "La pioggia."],
      ["Ha un occhio solo ma non vede. Che cos'è?", "L'ago."],
      ["Di giorno sono piene, di notte sono vuote. Che cosa sono?", "Le scarpe."],
      ["Quando è più caldo, è più fresco. Che cos'è?", "Il pane."],
      ["Più asciuga e più si bagna. Che cos'è?", "L'asciugamano."],
      ["Ha città senza case, fiumi senza acqua e boschi senza alberi. Che cos'è?", "La carta geografica."],
      ["È tuo, ma gli altri lo usano più di te. Che cos'è?", "Il tuo nome."],
      ["Ha un letto ma non dorme, corre sempre ma non ha gambe. Che cos'è?", "Il fiume."],
      ["Quale mese ha 28 giorni?", "Tutti!"],
      ["Gira tutto il mondo restando sempre nel suo angolo. Che cos'è?", "Il francobollo."],
      ["Quando c'è il sole ti segue dappertutto, ma non fa mai rumore. Che cos'è?", "La tua ombra."]
    ],
    animali: [
      ["Che cosa fa un gallo in mezzo al mare?", "Galleggia!"],
      ["Qual è il colmo per un'ape?", "Andare in luna di miele."],
      ["Qual è il colmo per un pesce?", "Perdersi in un bicchier d'acqua."],
      ["Qual è il colmo per una giraffa?", "Essere nei guai fino al collo."],
      ["Qual è il colmo per un cane?", "Avere una fame da lupi."],
      ["Qual è il colmo per un gatto?", "Fare una vita da cani."],
      ["Qual è il colmo per una chiocciola?", "Sentirsi dire: «Esci un po' di casa!»"],
      ["Una chiocciola sale sul guscio di una tartaruga e grida:", "«Piano, piano! Così mi vola via il cappello!»"],
      ["Perché in autunno gli uccelli volano verso sud?", "Perché a piedi ci metterebbero troppo!"],
      ["Che cosa fa un gatto davanti al computer?", "Cerca il mouse!"],
      ["Qual è il pesce che fa le fusa?", "Il pesce gatto."],
      ["Qual è l'uccello che lavora nei cantieri?", "La gru."],
      ["Qual è il colmo per un pinguino?", "Non riuscire a rompere il ghiaccio con i nuovi amici."],
      ["Che cosa fa una pecora in piscina?", "Il beee-gno!"],
      ["Perché il millepiedi arriva sempre tardi a scuola?", "Perché deve allacciarsi mille scarpe."],
      ["Qual è il colmo per una tartaruga?", "Prendere la multa per eccesso di velocità."],
      ["Perché il ragno è un mago del computer?", "Perché passa le giornate sulla rete."]
    ],
    scuola: [
      ["Che cosa dice lo zero all'otto?", "«Bella cintura!»"],
      ["Perché il libro di matematica è sempre triste?", "Perché è pieno di problemi."],
      ["La maestra chiede: «Dove fu firmata la pace tra i due re?»", "«In fondo alla pagina, maestra!»"],
      ["«Maestra, si può essere sgridati per una cosa che non si è fatta?»\n«Certo che no.»", "«Meno male: non ho fatto i compiti!»"],
      ["Qual è il colmo per una gomma?", "Cancellare un appuntamento."],
      ["Qual è il colmo per un righello?", "Non rigare dritto."],
      ["Qual è il colmo per un compasso?", "Non riuscire mai a far quadrare i conti."],
      ["«Perché sei arrivata tardi a scuola?»\n«Per colpa del cartello.»\n«Quale cartello?»", "«Quello con scritto: “Scuola: rallentare”.»"],
      ["La maestra: «Se ho 5 mele in una mano e 6 nell'altra, che cosa ho?»", "«Delle mani enormi, maestra!»"],
      ["La maestra: «Qual è il plurale di “bambino”?»", "«Gemelli!»"],
      ["«Perché hai portato una scala a scuola?»", "«Perché voglio andare alle superiori!»"],
      ["Che cosa dice la lavagna al gesso?", "«Smettila, mi fai il solletico!»"],
      ["Qual è il colmo per una maestra di musica?", "Dover mettere una nota sul registro."],
      ["Qual è il colmo per un maestro di geografia?", "Perdere la bussola."],
      ["Qual è il colmo per un vocabolario?", "Restare senza parole."],
      ["La maestra: «Dimmi due pronomi.»", "«Chi? Io?»\n«Bravissimo!»"],
      ["Quale lettera dell'alfabeto si può bere?", "La T: il tè!"]
    ],
    freddure: [
      ["Qual è la città preferita dai ragni?", "Mosca."],
      ["Qual è l'ortaggio più puntuale?", "Il fagiolino: capita sempre a fagiolo."],
      ["Perché il pomodoro non riesce a dormire?", "Perché l'insalata… russa!"],
      ["Che cosa dice un muro a un altro muro?", "«Ci vediamo all'angolo!»"],
      ["Perché il biscotto è andato dal dottore?", "Perché si sentiva a pezzi."],
      ["Perché il chicco di mais non ascolta le barzellette?", "Perché ha paura di scoppiare dal ridere… e diventare un popcorn!"],
      ["Che cosa fa un libro quando ha freddo?", "Si mette la copertina."],
      ["Che cosa fa una nuvola quando ha prurito?", "Cerca un grattacielo."],
      ["Che cosa fa il calendario quando è stanco?", "Si prende qualche giorno di riposo."],
      ["Che cosa dice una scarpa all'altra?", "«Facciamo due passi?»"],
      ["Perché le stelle vanno a scuola?", "Per diventare più brillanti."],
      ["Che cosa fa una lampadina quando ha un'idea?", "Si accende!"],
      ["Che cosa mangia un pupazzo di neve a colazione?", "Latte e fiocchi… di neve!"],
      ["Perché il computer è andato dal dottore?", "Perché aveva preso un virus."],
      ["Perché i calzini vanno sempre in coppia?", "Perché da soli si sentono spaiati."],
      ["Che cosa fanno due orologi quando si incontrano?", "Passano un po' di tempo insieme."],
      ["Ho letto un libro sulla colla: non riuscivo più a staccarmene!"],
      ["Io e il mio letto andiamo d'accordissimo. È la sveglia che non ci capisce!"]
    ],
    toctoc: [
      toc("Sara", "Sarà meglio che tu apra: qui fuori piove!"),
      toc("Mela", "Me l'apri questa porta, sì o no?"),
      toc("Luna", "L'una e un quarto: è ora di pranzo, apri!"),
      toc("Par", "Parchi! Vieni fuori a giocare?"),
      toc("Rano", "Ranocchi! Cra cra: ci apri lo stagno?"),
      toc("Oc", "Occhi! Aprili bene e guarda chi c'è."),
      toc("Vera", "Veramente non mi riconosci?"),
      toc("Fino", "Finocchi! Freschi freschi dell'orto."),
      toc("Et", "Salute! Che starnuto!"),
      toc("Gio", "Giochi? Che bella idea: a che cosa giochiamo?"),
      toc("Gno", "Gnocchi! Corri a tavola, che si freddano!"),
      toc("Bu", "Buchi! Ne ho due nei calzini."),
      toc("Pino", "Pinocchio! E giuro che non è una bugia."),
      toc("Bru", "Bruchi! Dacci tempo e diventiamo farfalle."),
      toc("Fuo", "Fuochi d'artificio! Bum! Pam! Oooh!"),
      toc("Nessuno", "… (Silenzio. Infatti non c'è nessuno!)"),
      ["Toc toc!\n— Chi è?\n— La mucca che interrompe.", "— La mucca che interr…\n— MUUU!"]
    ]
  };
  const CATEGORIE = [["tutte", "Tutte"], ["colmi", "Colmi"], ["indovinelli", "Indovinelli"], ["animali", "Animali"], ["scuola", "Scuola"], ["freddure", "Freddure"], ["toctoc", "Toc toc"], ["pref", "⭐ Preferite"]];
  const NOME_CAT = Object.fromEntries(CATEGORIE);

  /* elenco unico { c, d, r } e chiave stabile di ogni testo (non cambia se si aggiungono o si spostano altre barzellette) */
  const B = [];
  Object.keys(TESTI).forEach(c => TESTI[c].forEach(([d, r]) => B.push(r ? { c, d, r } : { c, d })));
  const chiave = b => { let h = 2166136261; const s = b.c + "|" + b.d; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); };
  const CHIAVI = B.map(chiave), INDICE = Object.create(null);
  CHIAVI.forEach((k, i) => { if (!(k in INDICE)) INDICE[k] = i; });
  /* «Tutte»: una per categoria a turno, così sfogliando cambiano genere a ogni pagina */
  const MISTE = (() => { const perCat = Object.keys(TESTI).map(c => B.map((b, i) => b.c === c ? i : -1).filter(i => i >= 0)), out = [];
    for (let r = 0; out.length < B.length; r++) perCat.forEach(l => { if (r < l.length) out.push(l[r]); });
    return out; })();

  const iso = FM.iso || (d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"));
  const mcd = (a, b) => b ? mcd(b, a % b) : a;
  /* la barzelletta del giorno: dipende solo dalla data (stesso giorno = stessa barzelletta), e in tanti giorni quante sono non si ripete */
  function delGiorno(data) {
    const [a, m, g] = iso(data || new Date()).split("-").map(Number), giorni = Math.round(Date.UTC(a, m - 1, g) / 864e5), n = B.length;
    let passo = 37; while (mcd(passo, n) !== 1) passo++;
    return (giorni * passo) % n;
  }
  const piano = t => String(t).replace(/\s+/g, " ").trim();
  const taglia = (t, n) => t.length > n ? t.slice(0, n - 1).trimEnd() + "…" : t;

  /* ---------- dati propri: solo le preferite; il segnalibro sta sul telefono ---------- */
  const SEG = "fm-barz-seg-" + (typeof FM.io === "function" ? FM.io() : "");
  const leggiSeg = () => { try { const v = JSON.parse(localStorage.getItem(SEG) || "null"); return v && typeof v === "object" ? v : null; } catch (e) { return null; } };
  function dati() {
    const d = FM.datiModulo(ID) || {};
    return { pref: Array.isArray(d.pref) ? [...new Set(d.pref.filter(k => typeof k === "string" && k in INDICE))] : [], seg: leggiSeg() };
  }
  const elencoDi = c => c === "tutte" ? MISTE.slice() : c === "pref" ? dati().pref.map(k => INDICE[k]) : B.map((b, i) => b.c === c ? i : -1).filter(i => i >= 0);

  /* ---------- stato della pagina (nel modulo: il motore ridisegna la pagina dopo ogni salvataggio) ---------- */
  let radice = null, avviato = false, cat = "tutte", lista = MISTE.slice(), pos = 0, scoperta = false, oggiScoperta = false, inviata = "", saltaTocco = 0;
  const attuale = () => lista.length ? lista[Math.min(pos, lista.length - 1)] : -1;
  const segnalibro = () => { const i = attuale(); return i < 0 ? { c: cat } : { c: cat, k: CHIAVI[i] }; };
  function salva(pref) { FM.salvaModulo(ID, { pref }); }
  /* il segnalibro si scrive a ogni pagina, ma solo sul telefono */
  const segnaTraPoco = () => { try { localStorage.setItem(SEG, JSON.stringify(segnalibro())); } catch (e) {} };
  function scegli(c, k) {
    cat = NOME_CAT[c] ? c : "tutte"; lista = elencoDi(cat);
    const p = k ? lista.indexOf(INDICE[k]) : -1; pos = p >= 0 ? p : 0; scoperta = false; inviata = "";
  }

  /* ---------- aspetto: un foglio di libro, testo grande; stile proprio con prefisso bz- ---------- */
  function stile() {
    if (document.getElementById("bzStile")) return;
    const s = document.createElement("style"); s.id = "bzStile";
    const scuro = "--bz-carta:#27231c;--bz-ink:#f4ecdc;--bz-riga:#3d362b;--bz-ombra:rgba(0,0,0,.55)";
    s.textContent = `
.fm .bz{--bz-carta:#fffaf0;--bz-ink:#2b2620;--bz-riga:#e9dec6;--bz-ombra:rgba(70,45,10,.2);--bz-acc:color-mix(in srgb,var(--a) 72%,var(--bz-ink))}
@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm .bz{${scuro}}}
:root[data-tema=scuro] .fm .bz{${scuro}}
.fm .bz-oggi{border-left:4px solid var(--a);cursor:pointer}
.fm .card.bz-oggi p.bz-ot{margin:6px 0 8px;font-size:18px;line-height:1.35;color:var(--fm-ink,#1c1c1e);white-space:pre-line;overflow-wrap:anywhere}
.fm .card.bz-oggi p.bz-or{margin:0;font-size:18px;font-weight:700;line-height:1.35;color:var(--fm-ink,#1c1c1e);white-space:pre-line;overflow-wrap:anywhere}
.fm .opz.bz-cat{flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none;margin:12px 0 4px;padding:2px 0 6px}
.fm .opz.bz-cat::-webkit-scrollbar{display:none}
.fm .opz.bz-cat button{flex:none;white-space:nowrap;min-height:44px}
.fm .bz-foglio{position:relative;display:flex;flex-direction:column;min-height:270px;margin:6px 0 16px;padding:8px 10px 10px 26px;overflow:hidden;cursor:pointer;
  border-radius:5px 14px 14px 5px;color:var(--bz-ink);background:linear-gradient(90deg,var(--bz-ombra),transparent 15px),var(--bz-carta);
  box-shadow:0 1px 0 var(--bz-riga),0 4px 0 -1px var(--bz-carta),0 5px 0 -1px var(--bz-riga),0 8px 0 -2px var(--bz-carta),0 9px 0 -2px var(--bz-riga),0 14px 22px -10px var(--bz-ombra);
  font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;-webkit-user-select:none;user-select:none;touch-action:pan-y;-webkit-tap-highlight-color:transparent}
.fm .bz-testa{display:flex;align-items:center;justify-content:space-between;gap:8px;border-bottom:1px solid var(--bz-riga);font:700 12px -apple-system,system-ui,sans-serif;letter-spacing:.09em;text-transform:uppercase;color:color-mix(in srgb,var(--bz-ink) 62%,var(--bz-carta))}
.fm .bz-foglio button.bz-stella{flex:none;min-width:44px;min-height:44px;padding:4px;background:none;color:var(--bz-ink);font-size:27px;line-height:1}
.fm .bz-corpo{flex:1;display:flex;flex-direction:column;justify-content:center;gap:18px;padding:16px 8px 12px 0}
.fm .bz-d,.fm .bz-r{margin:0;font-size:25px;line-height:1.3;white-space:pre-line;overflow-wrap:anywhere}
.fm .bz-r{font-weight:700;color:var(--bz-acc)}
.fm .bz-foglio button.bz-scopri{width:100%;min-height:56px;padding:10px 12px;border:2px dashed color-mix(in srgb,var(--a) 55%,var(--bz-carta));border-radius:14px;background:color-mix(in srgb,var(--a) 10%,var(--bz-carta));color:var(--bz-ink);font:600 18px -apple-system,system-ui,sans-serif}
.fm .bz-vuoto{margin:0;font-size:22px;line-height:1.35;text-align:center}
.fm .bz-num{text-align:center;font-size:15px;font-style:italic;font-variant-numeric:tabular-nums;color:color-mix(in srgb,var(--bz-ink) 62%,var(--bz-carta))}
.fm .bz-nav{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.fm .bz-nav button{min-height:58px;font-size:20px}
.fm .bz-nav button:disabled,.fm .bz-az button:disabled{opacity:.38;cursor:default}
.fm .bz-az{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}
.fm .bz-az button{flex:1 1 auto;min-height:50px}
@keyframes bzAvanti{from{opacity:0;transform:translateX(28px)}to{opacity:1;transform:none}}
@keyframes bzIndietro{from{opacity:0;transform:translateX(-28px)}to{opacity:1;transform:none}}
@keyframes bzEcco{from{opacity:0;transform:scale(.9)}to{opacity:1;transform:none}}
.fm .bz-corpo.bz-av{animation:bzAvanti .24s ease-out}.fm .bz-corpo.bz-ind{animation:bzIndietro .24s ease-out}.fm .bz-r.bz-ecco{animation:bzEcco .22s ease-out}
@media (prefers-reduced-motion:reduce){.fm .bz-corpo.bz-av,.fm .bz-corpo.bz-ind,.fm .bz-r.bz-ecco{animation:none}}`;
    document.head.appendChild(s);
  }

  /* ---------- disegno ---------- */
  const q = sel => radice ? radice.querySelector(sel) : null;
  function disegnaOggi() {
    const el = q(".bz-oggi"); if (!el) return; const b = B[delGiorno()];
    el.innerHTML = `<h3>😂 La barzelletta di oggi</h3><p class="bz-ot">${FM.esc(b.d)}</p>` +
      (b.r ? (oggiScoperta ? `<p class="bz-or">${FM.esc(b.r)}</p>` : `<button type="button" class="mini alt" data-bz="oggi">Tocca per la risposta</button>`) : "");
  }
  function disegnaCategorie() {
    const riga = q(".bz-cat"); if (!riga) return;
    riga.querySelectorAll("[data-cat]").forEach(b => b.setAttribute("aria-pressed", b.dataset.cat === cat ? "true" : "false"));
    const on = riga.querySelector('[aria-pressed="true"]'); /* la scelta accesa resta in vista anche quando la riga scorre */
    if (on && (on.offsetLeft < riga.scrollLeft || on.offsetLeft + on.offsetWidth > riga.scrollLeft + riga.clientWidth)) riga.scrollLeft = Math.max(0, on.offsetLeft - 24);
  }
  /* come: "av" / "ind" = il foglio gira, "ecco" = compare la risposta, "" = fermo (ridisegno del motore) */
  function disegnaLibro(come) {
    const foglio = q(".bz-foglio"); if (!foglio) return;
    const i = attuale(), b = i >= 0 ? B[i] : null, ind = q('[data-bz="ind"]'), av = q('[data-bz="av"]'), caso = q('[data-bz="caso"]'), racc = q('[data-bz="racc"]');
    if (!b) {
      foglio.innerHTML = `<div class="bz-testa"><span>${FM.esc(NOME_CAT[cat])}</span><span style="min-height:44px"></span></div>
        <div class="bz-corpo"><p class="bz-vuoto">${cat === "pref" ? "Qui arrivano le tue preferite.<br>Tocca ☆ sulle barzellette che ti fanno ridere di più!" : "Nessuna barzelletta qui."}</p></div><div class="bz-num">—</div>`;
    } else {
      const pref = dati().pref.includes(CHIAVI[i]), coperta = !!b.r && !scoperta;
      foglio.innerHTML = `<div class="bz-testa"><span>${FM.esc(NOME_CAT[b.c])}</span><button type="button" class="bz-stella" data-bz="stella" aria-pressed="${pref}" aria-label="${pref ? "Togli dalle preferite" : "Metti tra le preferite"}">${pref ? "⭐" : "☆"}</button></div>
        <div class="bz-corpo${come === "av" ? " bz-av" : come === "ind" ? " bz-ind" : ""}" aria-live="polite"><p class="bz-d">${FM.esc(b.d)}</p>${b.r ? (coperta ? `<button type="button" class="bz-scopri" data-bz="scopri">👆 Tocca per la risposta</button>` : `<p class="bz-r${come === "ecco" ? " bz-ecco" : ""}">${FM.esc(b.r)}</p>`) : ""}</div>
        <div class="bz-num">${pos + 1} di ${lista.length}</div>`;
    }
    if (ind) ind.disabled = !b || pos <= 0;
    if (av) av.disabled = !b || pos >= lista.length - 1;
    if (caso) caso.disabled = lista.length < 2;
    if (racc) { const fatta = !!b && inviata === CHIAVI[i]; racc.disabled = !b || fatta; racc.textContent = fatta ? "Inviata ✓" : "📣 Raccontala alla famiglia"; }
  }
  function disegna() {
    if (!radice) return;
    radice.innerHTML = `<div class="bz"><div class="card bz-oggi" data-bz="oggi"></div>
      <div class="opz bz-cat" role="group" aria-label="Scegli la categoria">${CATEGORIE.map(([c, n]) => `<button type="button" data-cat="${c}" aria-pressed="false">${FM.esc(n)}</button>`).join("")}</div>
      <div class="bz-foglio" data-bz="foglio"></div>
      <div class="bz-nav"><button type="button" data-bz="ind">‹ Indietro</button><button type="button" data-bz="av">Avanti ›</button></div>
      <div class="bz-az"><button type="button" class="alt" data-bz="caso">🎲 A caso</button><button type="button" class="alt" data-bz="racc">📣 Raccontala alla famiglia</button></div></div>`;
    disegnaOggi(); disegnaCategorie(); disegnaLibro("");
  }

  /* ---------- azioni ---------- */
  function vai(delta) {
    const p = pos + delta; if (!lista.length || p < 0 || p >= lista.length) return;
    pos = p; scoperta = false; inviata = ""; disegnaLibro(delta > 0 ? "av" : "ind"); segnaTraPoco();
  }
  function aCaso() {
    if (lista.length < 2) return; let p = pos; while (p === pos) p = Math.floor(Math.random() * lista.length);
    const verso = p > pos ? "av" : "ind"; pos = p; scoperta = false; inviata = ""; disegnaLibro(verso); segnaTraPoco();
  }
  function scopri() { const i = attuale(); if (i < 0 || !B[i].r || scoperta) return; scoperta = true; disegnaLibro("ecco"); }
  function stella() {
    const i = attuale(); if (i < 0) return; const k = CHIAVI[i], pref = dati().pref, c = pref.indexOf(k);
    if (c >= 0) pref.splice(c, 1); else pref.push(k);
    salva(pref); disegnaLibro(""); /* dopo il salvataggio il motore può aver ridisegnato la pagina: si aggiorna quella in vista */
  }
  function racconta() {
    const i = attuale(); if (i < 0 || inviata === CHIAVI[i] || typeof FM.invia !== "function") return; const b = B[i];
    if (!confirm("Mando questa barzelletta nella chat di famiglia?")) return;
    FM.invia("😂 " + b.d + (b.r ? "\n" + b.r : "")); inviata = CHIAVI[i]; scoperta = true; disegnaLibro("");
  }

  FM.registra({
    id: ID, nome: "Libro delle barzellette", icona: "😂",
    elenco: B, chiave, delGiorno, /* per le prove e per chi volesse riusare i testi */
    riassunto() { return "oggi: " + taglia(piano(B[delGiorno()].d), 34); },
    pagina(el) {
      stile(); radice = el;
      if (!avviato) { avviato = true; const s = dati().seg; if (s && typeof s.c === "string") scegli(s.c, typeof s.k === "string" ? s.k : ""); if (!lista.length) scegli("tutte"); }
      disegna();
      el.onclick = e => {
        const c = e.target.closest("[data-cat]"); if (c) { scegli(c.dataset.cat); disegnaCategorie(); disegnaLibro(""); segnaTraPoco(); return; }
        const t = e.target.closest("[data-bz]"); if (!t) return; const a = t.dataset.bz;
        if (a === "oggi") { if (!oggiScoperta) { oggiScoperta = true; disegnaOggi(); } return; }
        if (a === "ind") return vai(-1);
        if (a === "av") return vai(1);
        if (a === "caso") return aCaso();
        if (a === "racc") return racconta();
        if (a === "stella") return stella();
        if (a === "scopri") return scopri();
        if (a === "foglio") { if (Date.now() - saltaTocco < 450) return; scopri(); } /* un tocco sul foglio scopre la risposta (non subito dopo uno scorrimento) */
      };
      /* scorrimento col dito sul foglio: a sinistra avanti, a destra indietro. Il gesto resta del libro (non apre il menu dell'app) */
      let x0 = null, y0 = 0;
      el.ontouchstart = e => { if (!e.target.closest || !e.target.closest(".bz-foglio") || !e.touches || !e.touches[0]) { x0 = null; return; } e.stopPropagation(); x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; };
      el.ontouchend = e => { if (x0 == null) return; e.stopPropagation(); const p = e.changedTouches && e.changedTouches[0]; if (!p) { x0 = null; return; }
        const dx = p.clientX - x0, dy = p.clientY - y0; x0 = null; if (Math.abs(dx) < 50 || Math.abs(dy) > 60) return;
        saltaTocco = Date.now(); vai(dx < 0 ? 1 : -1); };
      el.ontouchcancel = () => { x0 = null; };
    }
  });
})();
