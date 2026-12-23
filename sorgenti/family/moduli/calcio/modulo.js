/* Ampliamento «Calcio» (sezione 🗓️ Per me): la Serie A di chi tifa.
   Una pagina per ogni squadra seguita (si scorre a destra e a sinistra) e una per tutta la Serie A:
   partita in corso o prossima, ultime partite, prossime, classifica, giocatori (con infortunati e squalificati),
   formazioni e marcatori toccando una partita.
   I dati sono pubblici e si leggono dal telefono, a richiesta, come gli orari dei mezzi: tasto «Aggiorna», trascinando la pagina
   verso il basso, e da soli quando si apre l'app (non più di una volta ogni 5 minuti; ogni minuto se una partita seguita è in corso).
   Fonte: il servizio pubblico dei risultati di ESPN (nessuna chiave, nessun dato personale inviato). Sul telefono resta una copia
   dell'ultimo aggiornamento, così la pagina si apre subito e funziona anche senza rete.
   Nei dati propri (cifrati, sincronizzati) c'è solo la scelta: per quale squadra si tifa e quali squadre si seguono. */
(function () {
  const ID = "calcio", API = "https://site.api.espn.com/apis", LEGA = "soccer/ita.1", MEM = "fm-calcio-v1";
  /* niente squadre già pronte (10/12/2026): tutti cominciano scegliendo la squadra del cuore tra le venti della Serie A;
     poi se ne possono seguire altre (fino a quattro in tutto) e cambiare idea quando si vuole */
  const PRONTE = {}, MAXSQ = 4;
  /* da dove arriva questo file: accanto c'è «calcio-testi.json», con le curiosità sulle squadre (sorgenti: testi.json) */
  const QUI = (() => { try { return String(document.currentScript.src || "").replace(/[^/]*$/, ""); } catch (e) { return ""; } })();
  const NOME_IT = { "AC Milan": "Milan", "Internazionale": "Inter", "AS Roma": "Roma", "Hellas Verona": "Verona", "Inter Milan": "Inter" };
  const BASE = { "103": "Milan", "110": "Inter", "111": "Juventus" };
  const esc = t => FM.esc(t == null ? "" : String(t)), it = n => NOME_IT[n] || n || "";
  /* come il servizio descrive chi non gioca, in italiano */
  const FUORI = [[/suspen|ban/i, "squalificato"], [/doubt|question|day.to.day/i, "in dubbio"], [/out|injur/i, "infortunato"]];
  const fuoriIt = t => { const f = FUORI.find(x => x[0].test(t)); return f ? f[1] : String(t || "non disponibile").toLowerCase(); };
  const RUOLI = [["G", "Portieri"], ["D", "Difensori"], ["M", "Centrocampisti"], ["F", "Attaccanti"]];
  const GG = ["dom", "lun", "mar", "mer", "gio", "ven", "sab"], MM = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];
  const due = n => String(n).padStart(2, "0");
  const giorno = d => { const o = new Date(); o.setHours(0, 0, 0, 0); const g = new Date(d); g.setHours(0, 0, 0, 0); const n = Math.round((g - o) / 864e5); return n === 0 ? "oggi" : n === 1 ? "domani" : n === -1 ? "ieri" : GG[d.getDay()] + " " + d.getDate() + " " + MM[d.getMonth()]; };
  const quando = s => { const d = new Date(s); return isNaN(d) ? "" : giorno(d) + " " + due(d.getHours()) + ":" + due(d.getMinutes()); };
  const oraHM = t => { const d = new Date(t); return due(d.getHours()) + ":" + due(d.getMinutes()); };

  /* ---------- memoria sul telefono: l'ultima copia dei dati pubblici ---------- */
  let M = { t: {}, classifica: [], giornata: [], squadre: {}, rose: {}, formazioni: {}, stagione: "", cur: {} };
  try { const v = JSON.parse(localStorage.getItem(MEM) || "null"); if (v && typeof v === "object") M = Object.assign(M, v); } catch (e) {}
  if (!M.cur || typeof M.cur !== "object") M.cur = {};
  const salva = () => { try { localStorage.setItem(MEM, JSON.stringify(M)); } catch (e) {} };
  const STATO = { inCorso: false, err: "" };

  /* ---------- scelte di chi usa l'app (dati propri) ---------- */
  const scelte = () => { const d = FM.datiModulo(ID) || {}, pronte = PRONTE[FM.io()] || [];
    const sq = Array.isArray(d.squadre) && d.squadre.length ? d.squadre.filter(x => /^\d{1,7}$/.test(x)).slice(0, MAXSQ) : pronte.slice();
    const tifo = typeof d.tifo === "string" && sq.includes(d.tifo) ? d.tifo : (sq.length === 1 ? sq[0] : "");
    return { squadre: tifo ? [tifo].concat(sq.filter(x => x !== tifo)) : sq, tifo, chiesto: !!d.chiesto || sq.length === 1 }; };
  const scegli = o => FM.salvaModulo(ID, Object.assign({}, FM.datiModulo(ID) || {}, o, { chiesto: true }));
  const nomeSq = id => { const c = M.classifica.find(x => x.id === id); return c ? c.nome : BASE[id] || "Squadra"; };
  const logoSq = id => { const c = M.classifica.find(x => x.id === id); return c && c.logo ? c.logo : "https://a.espncdn.com/i/teamlogos/soccer/500/" + id + ".png"; };

  /* ---------- lettura dei dati ---------- */
  async function prendi(percorso) { const ctl = typeof AbortController !== "undefined" ? new AbortController() : null, t = setTimeout(() => ctl && ctl.abort(), 12000);
    try { const r = await fetch(API + percorso, { cache: "no-store", signal: ctl ? ctl.signal : undefined }); if (!r.ok) throw new Error("risposta " + r.status); return await r.json(); } finally { clearTimeout(t); } }
  const num = v => { const n = typeof v === "object" && v ? (v.value != null ? v.value : v.displayValue) : v; return n == null || n === "" || isNaN(+n) ? null : +n; };
  function leggiClassifica(j) { const E = (((j.children || [])[0] || {}).standings || {}).entries || []; if (!E.length) throw new Error("classifica vuota");
    M.stagione = String((((j.children || [])[0] || {}).abbreviation) || M.stagione || "").slice(0, 12);
    return E.map(e => { const s = {}; (e.stats || []).forEach(x => { s[x.name] = x.value; }); const T = e.team || {};
      return { id: String(T.id || ""), nome: it(T.displayName).slice(0, 30), sigla: String(T.abbreviation || "").slice(0, 4), logo: ((T.logos || [])[0] || {}).href || "", g: s.gamesPlayed | 0, v: s.wins | 0, n: s.ties | 0, p: s.losses | 0, gf: s.pointsFor | 0, gs: s.pointsAgainst | 0, pt: s.points | 0, pos: s.rank | 0 }; })
      .filter(x => x.id).sort((a, b) => (a.pos || 99) - (b.pos || 99) || b.pt - a.pt); }
  function leggiPartita(ev) { const c = (ev.competitions || [])[0] || {}, st = (c.status || ev.status || {}), ty = st.type || {}, lato = w => { const x = (c.competitors || []).find(k => k.homeAway === w) || {}, T = x.team || {};
      return { id: String(T.id || ""), nome: it(T.shortDisplayName === "Inter Milan" ? "Inter" : T.displayName || T.shortDisplayName).slice(0, 30), sigla: String(T.abbreviation || "").slice(0, 4), logo: T.logo || ((T.logos || [])[0] || {}).href || "", gol: num(x.score) }; };
    const casa = lato("home"), fuori = lato("away");
    const fatti = (c.details || []).filter(d => d && (d.scoringPlay || d.redCard)).map(d => ({ min: String((d.clock || {}).displayValue || "").slice(0, 8), chi: String(((d.athletesInvolved || [])[0] || {}).displayName || "").slice(0, 40), sq: String((d.team || {}).id || ""), gol: !!d.scoringPlay, rig: !!d.penaltyKick, aut: !!d.ownGoal, rosso: !!d.redCard })).slice(0, 30);
    return { id: String(ev.id || ""), q: ev.date || c.date || "", stato: ty.state === "in" ? "in" : ty.state === "post" || ty.completed ? "post" : "pre", nomeStato: String(ty.name || ""), min: String(st.displayClock || ty.shortDetail || "").slice(0, 10), casa, fuori, stadio: String((c.venue || {}).fullName || "").slice(0, 50), citta: cittaIt(((c.venue || {}).address || {}).city), fatti }; }
  const leggiPartite = j => (j.events || []).map(leggiPartita).filter(p => p.id && p.casa.id && p.fuori.id);
  function leggiRosa(j) { let A = j.athletes || []; if (A.length && A[0] && Array.isArray(A[0].items)) A = A.flatMap(x => x.items || []);
    return A.map(a => { const st = {}; ((((a.statistics || {}).splits || {}).categories) || []).forEach(c => (c.stats || []).forEach(x => { st[x.name] = x.value; }));
      const inf = (a.injuries || [])[0], stato = (a.status || {}).type || "active";
      return { id: String(a.id || ""), nome: String(a.displayName || a.fullName || "").slice(0, 40), n: String(a.jersey || "").slice(0, 3), r: String(((a.position || {}).abbreviation) || "").slice(0, 2).toUpperCase(), eta: a.age | 0, naz: String(a.citizenship || "").slice(0, 30),
        pres: st.appearances | 0, gol: st.totalGoals | 0, ass: st.goalAssists | 0, gia: st.yellowCards | 0, ros: st.redCards | 0, par: st.saves | 0,
        fuori: inf ? fuoriIt(String(inf.status || (inf.type || {}).description || "infortunato")).slice(0, 40) : stato !== "active" ? fuoriIt(String((a.status || {}).name || stato)).slice(0, 40) : "", rientro: inf && inf.date ? String(inf.date).slice(0, 10) : "" }; }).filter(x => x.nome); }
  function leggiFormazioni(j) { return (j.rosters || []).map(r => ({ sq: String((r.team || {}).id || ""), modulo: String(r.formation || "").slice(0, 12),
      gioc: (r.roster || []).map(p => ({ nome: String(((p.athlete || {}).displayName) || "").slice(0, 40), n: String(p.jersey || "").slice(0, 3), r: String(((p.position || {}).abbreviation) || "").slice(0, 4), tit: !!p.starter, entrato: !!p.subbedIn, uscito: !!p.subbedOut })).filter(p => p.nome) })).filter(r => r.sq && r.gioc.length); }

  const AAAAMMGG = d => d.getFullYear() + due(d.getMonth() + 1) + due(d.getDate());
  const inCorso = () => { const s = scelte().squadre, ora = Date.now(), vecchia = ora - ((M.t || {}).giornata || 0) > 30 * 60000; /* una copia di più di 30 minuti fa non dice più se si sta giocando */ return [].concat(M.giornata || [], ...s.map(id => ((M.squadre[id] || {}).prossime || []).slice(0, 1)))
    .some(p => (s.includes(p.casa.id) || s.includes(p.fuori.id)) && ((p.stato === "in" && !vecchia) || (p.stato === "pre" && Math.abs(new Date(p.q).getTime() - ora) < 3 * 3600000 && new Date(p.q).getTime() < ora + 5 * 60000))); };
  /* aggiornamento: classifica, giornata (da 4 giorni fa a 8 giorni avanti), e per ogni squadra seguita le partite fatte e le prossime.
     Le rose (pesanti) solo se hanno più di 12 ore, o se le si chiede. Niente richieste a raffica: una alla volta ogni 5 minuti, 1 se si gioca. */
  let giro = null, ancora = null; /* ancora: un aggiornamento chiesto mentre un altro era in corso (squadra appena scelta) */
  const PAUSE = [60000, 2 * 60000, 5 * 60000, 15 * 60000]; /* dopo un giro andato male si aspetta sempre di più */
  const capito = e => { const m = String(e && e.message || e); return /fetch|network|load failed|abort/i.test(m) ? "senza rete" : /risposta 429/.test(m) ? "troppe richieste, riprovo più tardi" : /risposta \d/.test(m) ? "il servizio dei risultati non risponde" : "dati non validi dal servizio dei risultati"; };
  /* il fischio: se la squadra del cuore segna mentre l'app è aperta (confronto con il risultato letto meno di 5 minuti prima), fischio e boato;
     fischio anche al calcio d'inizio e alla fine. A telefono spento o app chiusa non si può: l'app non riceve niente quando non è aperta. */
  const mieGol = (p, id) => p.casa.id === id ? p.casa.gol : p.fuori.gol;
  function fischi(prima, tPrima) { const s = scelte(), id = s.tifo || s.squadre[0]; if (!id || !tPrima || Date.now() - tPrima > 5 * 60000) return;
    (M.giornata || []).filter(p => p.casa.id === id || p.fuori.id === id).forEach(p => { const v = prima[p.id]; if (!v) return; const g0 = +mieGol(v, id) || 0, g1 = +mieGol(p, id) || 0, suoni = FM.suoni;
      if ((p.stato === "in" || p.stato === "post") && v.stato !== "post" && g1 > g0) { STATO.gol = { t: Date.now(), testo: "GOL " + nomeSq(id).toUpperCase() + "!  " + p.casa.sigla + " " + risultato(p) + " " + p.fuori.sigla }; if (suoni) suoni.suona("gol", { sempre: true }); }
      else if (v.stato === "pre" && p.stato === "in") { if (suoni) suoni.suona("calcio", { sempre: true }); }
      else if (v.stato === "in" && p.stato === "post") { if (suoni) suoni.suona("fine", { sempre: true }); } }); }
  function aggiorna(forza, conRose) { if (giro) { if (forza) ancora = { rose: !!conRose || !!(ancora && ancora.rose) }; return giro; } const ora = Date.now(), attesa = inCorso() ? 60000 : 5 * 60000;
    if (!forza && ora - (M.t.tutto || 0) < attesa) return Promise.resolve(false);
    if (!forza && M.t.falliti && ora - (M.t.fallito || 0) < PAUSE[Math.min(M.t.falliti, PAUSE.length) - 1]) return Promise.resolve(false);
    STATO.inCorso = true; STATO.err = ""; avvisa();
    giro = (async () => { const s = scelte().squadre, da = new Date(ora - 4 * 864e5), a = new Date(ora + 8 * 864e5); let riusciti = 0;
      const prima = {}, tPrima = M.t.giornata || 0; (M.giornata || []).forEach(p => { prima[p.id] = { stato: p.stato, casa: { id: p.casa.id, gol: p.casa.gol }, fuori: { id: p.fuori.id, gol: p.fuori.gol } }; });
      const prova = async f => { try { await f(); riusciti++; } catch (e) { STATO.err = capito(e); } };
      const partite = j => { if (!j || !Array.isArray(j.events)) throw new Error("dati non validi"); return leggiPartite(j); }; /* una risposta vuota o strana non cancella la copia buona */
      await Promise.all([
        prova(async () => { M.classifica = leggiClassifica(await prendi("/v2/sports/" + LEGA + "/standings")); M.t.classifica = Date.now(); }),
        prova(async () => { /* prima tutte le partite dei giorni intorno a oggi; se il servizio non accetta l'intervallo, quelle del giorno (e per un giorno non si riprova) */
          let j = null; if (Date.now() - (M.t.senzaIntervallo || 0) > 864e5) { try { j = await prendi("/site/v2/sports/" + LEGA + "/scoreboard?dates=" + AAAAMMGG(da) + "-" + AAAAMMGG(a)); M.t.senzaIntervallo = 0; } catch (e) { if (/risposta 4/.test(String(e && e.message))) M.t.senzaIntervallo = Date.now(); } } /* solo se il servizio rifiuta l'intervallo, non se manca la rete */
          if (!j) j = await prendi("/site/v2/sports/" + LEGA + "/scoreboard");
          M.giornata = partite(j).sort((x, y) => x.q < y.q ? -1 : 1); M.t.giornata = Date.now(); try { fischi(prima, tPrima); } catch (e) {} })
      ].concat(s.map(id => prova(async () => { const [f, p] = await Promise.all([prendi("/site/v2/sports/" + LEGA + "/teams/" + id + "/schedule"), prendi("/site/v2/sports/" + LEGA + "/teams/" + id + "/schedule?fixture=true").catch(() => ({ events: [] }))]);
        partite(f); partite(p); const fatte = leggiPartite(f).filter(x => x.stato === "post").sort((x, y) => x.q < y.q ? 1 : -1).slice(0, 8), viste = new Set(fatte.map(x => x.id));
        const prossime = leggiPartite(p).concat(leggiPartite(f)).filter(x => x.stato !== "post" && !viste.has(x.id) && (x.stato === "in" || new Date(x.q).getTime() > Date.now() - 4 * 3600000)).filter((x, i, v) => v.findIndex(y => y.id === x.id) === i).sort((x, y) => x.q < y.q ? -1 : 1).slice(0, 5);
        M.squadre[id] = { fatte, prossime, t: Date.now() }; }))));
      if (conRose || s.some(id => Date.now() - ((M.rose[id] || {}).t || 0) > 12 * 3600000)) await Promise.all(s.map(id => (conRose || Date.now() - ((M.rose[id] || {}).t || 0) > 12 * 3600000) ? prova(async () => { M.rose[id] = { v: leggiRosa(await prendi("/site/v2/sports/" + LEGA + "/teams/" + id + "/roster")), t: Date.now() }; }) : null));
      { const s2 = scelte().squadre; Object.keys(M.squadre).forEach(k => { if (!s2.includes(k)) delete M.squadre[k]; }); Object.keys(M.rose).forEach(k => { if (!s2.includes(k)) delete M.rose[k]; }); } /* le squadre scelte adesso, non quelle di inizio giro */
      const tieni = Object.entries(M.formazioni || {}).sort((x, y) => (y[1].t || 0) - (x[1].t || 0)).slice(0, 6); M.formazioni = Object.fromEntries(tieni);
      if (riusciti) { M.t.tutto = Date.now(); STATO.err = riusciti < 2 ? STATO.err : ""; } else if (!STATO.err) STATO.err = "il servizio dei risultati non risponde";
      if (riusciti >= 2 || !STATO.err) { M.t.falliti = 0; M.t.fallito = 0; } else if (!forza) { M.t.falliti = (M.t.falliti || 0) + 1; M.t.fallito = Date.now(); } salva(); /* la pausa vale per i tentativi automatici: «Aggiorna» toccato a mano non la allunga */
      return riusciti > 0; })().finally(() => { giro = null; STATO.inCorso = false; avvisa(); if (ancora) { const a = ancora; ancora = null; setTimeout(() => aggiorna(true, a.rose).catch(() => {}), 0); } });
    return giro; }
  async function formazioni(pid) { const c = (M.formazioni || {})[pid], viva = (M.giornata || []).some(p => p.id === pid && p.stato === "in"); if (c && Date.now() - c.t < (viva ? 4 * 60000 : 6 * 3600000)) return c.v;
    const v = leggiFormazioni(await prendi("/site/v2/sports/" + LEGA + "/summary?event=" + encodeURIComponent(pid))); M.formazioni = M.formazioni || {}; M.formazioni[pid] = { v, t: Date.now() }; salva(); return v; }

  /* ---------- la pagina ---------- */
  let elAperto = null, pag = 0, aperta = null, legenda = false, rosaTutta = {}, timer = 0, scelgo = ""; /* scelgo: "" | "cuore" (cambio la squadra del cuore) | "altra" (ne seguo un'altra) */
  const tastiSu = () => { try { if (typeof window.FM_DIS_RINFRESCA === "function") window.FM_DIS_RINFRESCA(); } catch (e) {} }; /* i tasti in cima portano i dati: si rifanno quando cambiano */
  const avvisa = () => { try { if (elAperto && elAperto.isConnected && elAperto._disegna) elAperto._disegna(); } catch (e) {} tastiSu(); };

  /* ---------- il campo visto dall'alto, dietro tutta la pagina (10/12/2026) ----------
     Un velo fisso a tutto schermo, sotto il contenuto (come lo sfondo scelto dalle Impostazioni): erba a fasce e righe bianche.
     Le aree e il cerchio sono disegni annidati che si adattano alla larghezza, così i cerchi restano cerchi su ogni telefono.
     C'è solo mentre la pagina del Calcio è aperta. Nell'app personale il velo sta sotto tutta la pagina (classe «ca-campo» sulla radice);
     nell'app di Marco, dove Family è un pannello che scorre, sta dentro il pannello e resta fermo in alto mentre il contenuto scorre. */
  const AREA = `<g fill="none" stroke="#fff" stroke-width="2" vector-effect="non-scaling-stroke"><rect x="13.84" y="0" width="40.32" height="16.5" vector-effect="non-scaling-stroke"/><rect x="24.84" y="0" width="18.32" height="5.5" vector-effect="non-scaling-stroke"/><path d="M26.69 16.5A9.15 9.15 0 0 0 41.31 16.5" vector-effect="non-scaling-stroke"/><path d="M0 1.6A1.6 1.6 0 0 0 1.6 0M66.4 0A1.6 1.6 0 0 0 68 1.6" vector-effect="non-scaling-stroke"/></g><circle cx="34" cy="11" r=".55" fill="#fff"/>`;
  const CAMPO = `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" aria-hidden="true"><rect x="3%" y="0" width="94%" height="100%" fill="none" stroke="#fff" stroke-width="2"/><line x1="3%" y1="50%" x2="97%" y2="50%" stroke="#fff" stroke-width="2"/>
    <svg x="3%" y="0" width="94%" height="100%" viewBox="0 0 68 24" preserveAspectRatio="xMidYMin meet" overflow="visible">${AREA}</svg>
    <svg x="3%" y="0" width="94%" height="100%" viewBox="0 0 68 24" preserveAspectRatio="xMidYMax meet" overflow="visible"><g transform="translate(0 24) scale(1 -1)">${AREA}</g></svg>
    <svg x="3%" y="0" width="94%" height="100%" viewBox="0 0 68 20" preserveAspectRatio="xMidYMid meet" overflow="visible"><circle cx="34" cy="10" r="9.15" fill="none" stroke="#fff" stroke-width="2" vector-effect="non-scaling-stroke"/><circle cx="34" cy="10" r=".7" fill="#fff"/></svg></svg>`;
  let ossCampo = null;
  const pannello = () => document.getElementById("sfondo") ? null : document.getElementById("fmRegia");
  function togliCampo() { try { if (ossCampo) ossCampo.disconnect(); } catch (e) {} ossCampo = null; document.documentElement.classList.remove("ca-campo"); const R = document.getElementById("fmRegia"); if (R) R.classList.remove("ca-campo"); const c = document.getElementById("caCampo"); if (c) c.remove(); }
  function campo(el) { const R = pannello(); if ((!document.getElementById("sfondo") && !R) || typeof MutationObserver === "undefined") return;
    if (!document.getElementById("caCampo")) { const c = document.createElement("div"); c.id = "caCampo"; c.setAttribute("aria-hidden", "true"); c.innerHTML = `<div class="erba"><div class="righe">${CAMPO}</div></div>`;
      if (R) { c.className = "dentro"; R.insertBefore(c, R.firstChild); } else document.body.appendChild(c); }
    (R || document.documentElement).classList.add("ca-campo");
    try { if (ossCampo) ossCampo.disconnect(); } catch (e) {}
    ossCampo = new MutationObserver(() => { if (!el.isConnected) togliCampo(); }); ossCampo.observe(document.body, { childList: true, subtree: true }); }
  function stile() { if (document.getElementById("caStile")) return; const st = document.createElement("style"); st.id = "caStile"; st.textContent = `
/* le schede della squadra del cuore: una striscia che si scorre di lato, senza tirarsi dietro la pagina delle squadre */
.fm .ca .ca-strt{margin:2px 2px 6px;font-size:12px;font-weight:800;letter-spacing:.5px;text-transform:uppercase;color:var(--fm-mut)}
.fm .ca .ca-str{position:relative;display:flex;gap:10px;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;overscroll-behavior-x:contain;scrollbar-width:none;padding:2px 1px 6px;border-radius:16px}.fm .ca .ca-str::-webkit-scrollbar{display:none}
.fm .ca .ca-str:focus-visible{outline:2px solid var(--a);outline-offset:2px}
.fm .ca .ca-str .ca-sk{flex:0 0 86%;box-sizing:border-box;margin:0;min-height:138px;scroll-snap-align:center;display:flex;flex-direction:column;gap:5px;padding:12px 14px;text-align:left}.fm .ca .ca-str .ca-sk:only-child{flex-basis:100%}
.fm .ca .ca-sk p{margin:0;font-size:14px;line-height:1.35;overflow-wrap:anywhere}.fm .ca .ca-sk .eti{font-size:12px;font-weight:800;letter-spacing:.5px;text-transform:uppercase;color:var(--fm-mut)}
.fm .ca .ca-sk .gr{font-size:18px;font-weight:800;line-height:1.2}.fm .ca .ca-sk .tx{font-size:15px;line-height:1.4}.fm .ca .ca-sk .mn{font-size:13px;color:var(--fm-mut)}
.fm .ca .ca-sk .fo{margin-top:auto;padding-top:2px;font-size:12px;color:var(--fm-mut)}.fm .ca .ca-sk .fo a{display:inline-flex;align-items:center;min-height:44px;margin:-13px 0;color:inherit;font-weight:700;text-decoration:underline}
.fm .ca .ca-skf{display:flex;gap:4px}.fm .ca .ca-skf i{width:22px;height:22px;border-radius:6px;font:800 12px/22px -apple-system,system-ui,sans-serif;font-style:normal;text-align:center;color:#fff}
.fm .ca .ca-strn{display:flex;align-items:center;justify-content:center;gap:8px;margin:0 0 10px}
.fm .ca .ca-fr{flex:none;width:44px;height:44px;padding:0;border-radius:50%;background:var(--fm-line);color:var(--fm-ink);font-size:24px;font-weight:700;line-height:1}.fm .ca .ca-fr[aria-disabled=true]{opacity:.35}
.fm .ca .ca-pal{display:flex;gap:4px;align-items:center}.fm .ca .ca-pal i{width:6px;height:6px;border-radius:50%;background:var(--fm-mut);opacity:.45;transition:transform .2s}.fm .ca .ca-pal i.on{opacity:1;background:var(--a);transform:scale(1.4)}
.fm .ca .ca-strq{min-width:46px;font-size:12px;text-align:center;color:var(--fm-mut);font-variant-numeric:tabular-nums}
@media (prefers-reduced-motion:reduce){.fm .ca .ca-pal i{transition:none}}
/* sul campo i titoli delle file e il «2 di 6» stanno su una pastiglia verde scuro, come la riga sotto il nome della squadra: le righe bianche del campo passano anche lì sotto, e la scritta deve leggersi lo stesso (sfondi_t) */
:is(html,#fmRegia).ca-campo .fm .ca .ca-strt,:is(html,#fmRegia).ca-campo .fm .ca .ca-strq{color:#fff;background:rgba(0,40,14,.7);border-radius:999px}
:is(html,#fmRegia).ca-campo .fm .ca .ca-strt{display:table;margin:2px 0 6px;padding:3px 10px}:is(html,#fmRegia).ca-campo .fm .ca .ca-strq{padding:3px 8px}
:is(html,#fmRegia).ca-campo .fm .ca .ca-fr{background:rgba(255,255,255,.93);color:#143d20;box-shadow:0 6px 10px -6px rgba(0,30,10,.7)}
:is(html,#fmRegia).ca-campo .fm .ca .ca-pal i{background:#fff;opacity:.55}:is(html,#fmRegia).ca-campo .fm .ca .ca-pal i.on{background:#fff;opacity:1;box-shadow:0 0 0 2px rgba(0,40,14,.5)}
.fm .ca .ca-su{display:flex;align-items:center;gap:8px;margin:0 0 8px}.fm .ca .ca-su .mut{flex:1;min-width:0;font-size:13px;line-height:1.25}.fm .ca .ca-su button{flex:none;padding:8px 12px;font-size:14px;border-radius:10px}
.fm .ca .ca-err,:is(html,#fmRegia).ca-campo .fm .ca .ca-su .ca-err{display:inline;background:#fff;color:#9f1d15;border-radius:6px;padding:0 5px;font-weight:700;text-shadow:none;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.fm .ca .ca-tabs{display:flex;gap:6px;margin:0 0 8px;overflow-x:auto;scrollbar-width:none}.fm .ca .ca-tabs::-webkit-scrollbar{display:none}
.fm .ca .ca-tabs button{flex:1 0 auto;display:flex;align-items:center;justify-content:center;gap:6px;padding:7px 12px;border-radius:12px;background:var(--fm-line);color:var(--fm-ink);font-size:14px;font-weight:700;white-space:nowrap}
.fm .ca .ca-tabs button.on{background:var(--a);color:#fff}.fm .ca .ca-tabs img{width:20px;height:20px;object-fit:contain}
.fm .ca .calpg{padding:0 1px}.fm .ca img.ca-l{width:26px;height:26px;object-fit:contain;flex:none}
.fm .ca .ca-testa{display:flex;align-items:center;gap:12px}.fm .ca .ca-testa img{width:54px;height:54px;object-fit:contain;flex:none}.fm .ca .ca-testa b{display:block;font-size:22px;line-height:1.1}.fm .ca .ca-testa small{display:block;margin-top:3px;color:var(--fm-mut);font-size:14px}
.fm .ca .ca-forma{display:inline-flex;gap:4px;margin-top:6px;padding:4px 0;align-items:center;cursor:pointer;-webkit-tap-highlight-color:transparent}.fm .ca .ca-forma em{width:20px;height:20px;margin-left:4px;border-radius:50%;border:1.5px solid currentColor;font:700 12px/17px -apple-system,system-ui,sans-serif;font-style:normal;text-align:center;opacity:.7;box-sizing:border-box}.fm .ca .ca-leg{display:flex;flex-wrap:wrap;gap:4px 12px;margin-top:4px;font-size:13px;line-height:20px}.fm .ca .ca-leg span{display:inline-flex;gap:5px;align-items:center}.fm .ca .ca-leg .ca-legn{flex:1 0 100%;opacity:.8;font-size:12px}.fm .ca .ca-leg i,.fm .ca .ca-forma i{width:20px;height:20px;border-radius:6px;font:800 11px/20px -apple-system,system-ui,sans-serif;font-style:normal;text-align:center;color:#fff}
.fm .ca .V{background:#2fa84f}.fm .ca .N{background:#8e8e93}.fm .ca .P{background:#d9453d}
.fm .ca .ca-gol{margin:0 0 10px;padding:12px 10px;border-radius:14px;text-align:center;font:800 17px/1.25 -apple-system,system-ui,sans-serif;color:#fff;background:linear-gradient(135deg,#1e9e58,#0f6b3a);animation:caGol 1s ease-in-out 4}@keyframes caGol{50%{transform:scale(1.03);filter:brightness(1.25)}}@media (prefers-reduced-motion:reduce){.fm .ca .ca-gol{animation:none}}
.fm .ca .ca-big{text-align:center}.fm .ca .ca-big .eti{margin:0 0 6px;font-size:12px;font-weight:800;letter-spacing:.5px;text-transform:uppercase;color:var(--fm-mut)}.fm .ca .ca-big .eti.viva{display:inline-block;background:#c62828;color:#fff;padding:2px 9px;border-radius:999px;letter-spacing:.04em}
.fm .ca .ca-vs{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:8px}.fm .ca .ca-vs .sq{display:flex;flex-direction:column;align-items:center;gap:4px;min-width:0;font-weight:700;font-size:15px;text-align:center;line-height:1.15}
.fm .ca .ca-vs .sq img{width:46px;height:46px;object-fit:contain}.fm .ca .ca-vs .ris{font:800 34px/1 "Avenir Next Condensed","Arial Narrow",system-ui,sans-serif;white-space:nowrap}.fm .ca .ca-vs .ris.ora{font-size:24px;color:var(--at,var(--a))}
.fm .ca .ca-big .sotto{margin:8px 0 0;font-size:13px;color:var(--fm-mut)}
.fm .ca .ca-tv{margin:6px 0 0;font-size:14px;color:var(--fm-ink)}.fm .ca .ca-dove{margin:4px 0 0;font-size:13px;color:var(--fm-mut)}.fm .ca .ca-det .ca-tv,.fm .ca .ca-det .ca-dove{text-align:left}
.fm .ca .ca-chiaro{margin:6px 0 0;font-size:13px;text-align:left}.fm .ca .ca-chiaro summary{display:inline-flex;align-items:center;min-height:32px;padding:0 12px;border-radius:999px;background:color-mix(in srgb,var(--fm-card) 90%,var(--fm-ink));color:var(--fm-ink);font-weight:700;cursor:pointer;list-style:none}.fm .ca .ca-chiaro summary::-webkit-details-marker{display:none}.fm .ca .ca-big .ca-chiaro{text-align:center}
.fm .ca .ca-chiaro p{margin:8px 0 0;text-align:left;font-size:13px;line-height:1.45;color:var(--fm-ink)}.fm .ca .ca-chiaro a{color:var(--fm-ink);font-weight:700;text-decoration:underline}.fm .ca .ca-gol{margin:8px 0 0;font-size:14px;line-height:1.5;text-align:left}
.fm .ca .ca-p{display:grid;grid-template-columns:auto 1fr auto 1fr auto;align-items:center;gap:6px;width:100%;padding:8px 2px;border-bottom:1px solid var(--fm-line);background:none;color:var(--fm-ink);border-radius:0;font-size:15px;font-weight:600;text-align:left}
.fm .ca .ca-p:last-child{border-bottom:0}.fm .ca .ca-p .q{grid-column:1/-1;font-size:12px;font-weight:600;color:var(--fm-mut);margin:0}.fm .ca .ca-p .a{text-align:right}.fm .ca .ca-p .r{min-width:44px;text-align:center;font-weight:800;font-variant-numeric:tabular-nums}
.fm .ca .ca-p .es{width:20px;height:20px;border-radius:6px;font:800 11px/20px -apple-system,system-ui,sans-serif;text-align:center;color:#fff}.fm .ca .ca-p .viva{color:#d9453d}
.fm .ca table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}.fm .ca th{font-size:11px;font-weight:700;color:var(--fm-mut);text-align:center;padding:3px 2px}
.fm .ca td{padding:6px 2px;text-align:center;border-top:1px solid var(--fm-line)}.fm .ca td.sq{text-align:left;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:0;width:46%}.fm .ca td.sq img{width:18px;height:18px;object-fit:contain;vertical-align:-4px;margin-right:6px}
.fm .ca td.pt{font-weight:800}.fm .ca tr.mia td{background:color-mix(in srgb,var(--a) 14%,transparent)}.fm .ca tr.mia td.sq{font-weight:800}
.fm .ca td.pos{width:22px;color:var(--fm-mut);font-weight:700}.fm .ca tr.z1 td.pos{color:#1f7ae0}.fm .ca tr.z2 td.pos{color:#e08a1f}.fm .ca tr.z3 td.pos{color:#d9453d}
.fm .ca .ca-g{display:grid;grid-template-columns:26px 1fr auto;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--fm-line);font-size:15px}.fm .ca .ca-g:first-of-type{border-top:0}
.fm .ca .ca-g .n{font-weight:800;color:var(--fm-mut);text-align:center}.fm .ca .ca-g .nm{min-width:0;font-weight:600}.fm .ca .ca-g .nm small{display:block;font-weight:400;font-size:12px;color:var(--fm-mut)}
.fm .ca .ca-g .st{font-size:13px;color:var(--fm-mut);white-space:nowrap}.fm .ca .ca-g.ko .nm{color:var(--fm-ink);text-decoration:underline wavy #e5484d;text-decoration-thickness:1.5px;text-underline-offset:3px}.fm .ca .ca-r{margin:12px 0 2px;font-size:12px;font-weight:800;letter-spacing:.4px;text-transform:uppercase;color:var(--fm-mut)}
.fm .ca .ca-form{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:8px;font-size:13px;text-align:left}.fm .ca .ca-form b{display:block;margin-bottom:3px}.fm .ca .ca-form span{display:block;line-height:1.45}.fm .ca .ca-form .pan{color:var(--fm-mut)}
.fm .ca .ca-scelta{display:grid;grid-template-columns:1fr 1fr;gap:10px}.fm .ca .ca-scelta button{display:flex;flex-direction:column;align-items:center;gap:8px;padding:16px 8px;background:var(--fm-line);color:var(--fm-ink);font-size:17px}.fm .ca .ca-scelta img{width:64px;height:64px;object-fit:contain}
/* il campo dietro la pagina */
#caCampo{position:fixed;inset:0;z-index:-1;pointer-events:none}#caCampo.dentro{position:sticky;inset:auto;top:0;height:0}
#caCampo .erba{position:absolute;inset:0;overflow:hidden;background:repeating-linear-gradient(180deg,#267c3f 0 8.3334%,#216f37 8.3334% 16.6667%)}#caCampo.dentro .erba{inset:0 0 auto;height:100vh}
#caCampo .righe{position:absolute;left:0;right:0;top:calc(env(safe-area-inset-top,0px) + 64px);bottom:calc(env(safe-area-inset-bottom,0px) + 72px);opacity:.7}#caCampo.dentro .righe{top:calc(env(safe-area-inset-top,0px) + 104px);bottom:calc(env(safe-area-inset-bottom,0px) + 86px)}#caCampo svg{display:block}
#caCampo .erba::after{content:"";position:absolute;inset:0;background:radial-gradient(90% 34% at 50% 0,rgba(255,255,215,.12),transparent 72%),radial-gradient(120% 78% at 50% 48%,transparent 48%,rgba(0,24,8,.5))}
html.ca-campo{background:#216f37!important}html.ca-campo body{background:transparent!important}
#fmRegia.ca-campo #fmCorpo>p.mut{color:#fff;text-shadow:0 1px 2px rgba(0,40,14,.7)}
html.ca-campo header{background:color-mix(in srgb,var(--fm-bg) 66%,transparent)}
/* le schede sono mezze trasparenti (10/12/2026): sotto si vede il campo; scritte grigie e righe un po' più scure, per leggersi sull'erba */
html.ca-campo,#fmRegia.ca-campo{--ca-v:40%}html[data-tema=scuro].ca-campo{--ca-v:60%}@media (prefers-color-scheme:dark){html:not([data-tema=chiaro]).ca-campo{--ca-v:60%}}
:is(html,#fmRegia).ca-campo .fm .ca .card{background:color-mix(in srgb,var(--fm-card) var(--ca-v),transparent);background-image:none;-webkit-backdrop-filter:blur(3px) saturate(1.2);backdrop-filter:blur(3px) saturate(1.2);border-color:color-mix(in srgb,#fff 30%,transparent);background-image:linear-gradient(122deg,rgba(255,255,255,.3) 0,rgba(255,255,255,.08) 26%,transparent 26.4%);box-shadow:inset 0 1.5px 0 color-mix(in srgb,#fff 60%,transparent),inset 0 -3px 8px rgba(0,30,10,.22),inset 0 0 0 1px rgba(255,255,255,.08),0 16px 28px -12px rgba(0,30,10,.75),0 3px 6px rgba(0,30,10,.3);--fm-mut:color-mix(in srgb,var(--fm-ink) 92%,transparent);--fm-line:color-mix(in srgb,var(--fm-ink) 15%,transparent)}
:is(html,#fmRegia).ca-campo .fm .back{background:color-mix(in srgb,var(--fm-card) 88%,transparent);padding:7px 14px 7px 11px;border-radius:999px;box-shadow:0 6px 14px -8px rgba(0,30,10,.6)}
/* i tasti disegnati in cima: su una lavagna chiara, così le scritte non si confondono con le righe del campo */
:is(html,#fmRegia).ca-campo #fmDis{background:color-mix(in srgb,var(--fm-bg) 60%,transparent);border-radius:18px;box-shadow:0 10px 24px -14px rgba(0,30,10,.55)}
/* quello che sta direttamente sull'erba: scritte bianche */
:is(html,#fmRegia).ca-campo .fm .ca .ca-su .mut,:is(html,#fmRegia).ca-campo .fm .ca .ca-nota,:is(html,#fmRegia).ca-campo .fm .ca .ca-nota .mut{color:#fff;text-shadow:0 1px 2px rgba(0,40,14,.6)}
:is(html,#fmRegia).ca-campo .fm .ca .ca-tabs button{background:rgba(255,255,255,.9);color:#143d20}:is(html,#fmRegia).ca-campo .fm .ca .ca-tabs button{box-shadow:inset 0 1px 0 #fff,inset 0 -2px 3px rgba(0,40,14,.2),0 6px 10px -6px rgba(0,30,10,.7)}.fm .ca .ca-tabs button.on{background:var(--a);background-image:linear-gradient(180deg,rgba(255,255,255,.28),transparent 50%,rgba(0,0,0,.14));color:#fff;box-shadow:0 0 0 2px #fff,inset 0 1px 0 rgba(255,255,255,.5),0 8px 12px -6px rgba(0,30,10,.8)}
:is(html,#fmRegia).ca-campo .fm .ca .card.ca-eroe{background:none;box-shadow:none;color:#fff;padding:14px 4px 16px;text-shadow:0 1px 3px rgba(0,40,14,.65)}:is(html,#fmRegia).ca-campo .fm .ca .ca-eroe small{display:inline-block;color:#fff;background:rgba(0,40,14,.62);border-radius:999px;padding:2px 10px;margin-left:-4px}
:is(html,#fmRegia).ca-campo .fm .ca .ca-eroe img{width:72px;height:72px;filter:drop-shadow(0 4px 8px rgba(0,30,10,.5))}:is(html,#fmRegia).ca-campo .fm .ca .ca-eroe b{font-size:26px}:is(html,#fmRegia).ca-campo .fm .ca .ca-eroe .ca-forma i{box-shadow:0 0 0 1.5px rgba(255,255,255,.85);text-shadow:none}
/* la scelta della squadra: venti maglie sull'erba */
.fm .ca .ca-venti{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px}.fm .ca .ca-venti button{display:flex;align-items:center;gap:9px;min-height:50px;padding:7px 10px;border-radius:14px;background:var(--fm-line);color:var(--fm-ink);font-size:16px;font-weight:700;text-align:left;line-height:1.15}
.fm .ca .ca-venti img{width:30px;height:30px;object-fit:contain;flex:none}.fm .ca .ca-venti span{min-width:0;overflow:hidden;text-overflow:ellipsis}
:is(html,#fmRegia).ca-campo .fm .ca .card.ca-sc{background:none;box-shadow:none;padding:8px 0 0;color:#fff;text-shadow:0 1px 3px rgba(0,40,14,.65)}:is(html,#fmRegia).ca-campo .fm .ca .ca-sc h3{font-size:23px;text-align:center}:is(html,#fmRegia).ca-campo .fm .ca .ca-sc>p{text-align:center;color:#fff}
:is(html,#fmRegia).ca-campo .fm .ca .ca-venti button{background:rgba(255,255,255,.93);color:#143d20;text-shadow:none;box-shadow:inset 0 1px 0 #fff,inset 0 -3px 4px rgba(0,40,14,.18),0 10px 16px -8px rgba(0,30,10,.8),0 2px 3px rgba(0,30,10,.3)}.fm .ca .ca-venti button:active{box-shadow:inset 0 2px 5px rgba(0,40,14,.35)}
.fm .ca .ca-nota{margin:12px 0 0;text-align:center;font-size:13px;line-height:1.5}:is(html,#fmRegia).ca-campo .fm .ca .ca-nota{padding:12px 10px;border-radius:16px;background:rgba(8,52,24,.62)}:is(html,#fmRegia).ca-campo .fm .ca .ca-sc .ca-nota{background:none;padding:0}.fm .ca .ca-nota .riga{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px;margin-top:6px}
.fm .ca .ca-nota button{min-height:36px;padding:6px 12px;border-radius:999px;font-size:14px;font-weight:700;background:var(--fm-line);color:var(--fm-ink)}:is(html,#fmRegia).ca-campo .fm .ca .ca-nota button{background:rgba(255,255,255,.93);color:#143d20;text-shadow:none}`; document.head.appendChild(st); }

  /* uno stemma che non si carica (senza rete, o il sito degli stemmi non risponde) sparisce, invece di lasciare il riquadro dell'immagine rotta */
  try { document.addEventListener("error", e => { const t = e.target; if (t && t.tagName === "IMG" && /espncdn\.com/.test(t.src || "")) t.style.visibility = "hidden"; }, true); } catch (e) {}
  const img = (u, cls) => u ? `<img${cls ? ` class="${cls}"` : ""} src="${esc(u)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : "";
  const esito = (p, id) => { if (p.stato !== "post" || p.casa.gol == null || p.fuori.gol == null) return ""; const io = p.casa.id === id ? p.casa.gol : p.fuori.gol, lui = p.casa.id === id ? p.fuori.gol : p.casa.gol; return io > lui ? "V" : io < lui ? "P" : "N"; };
  const risultato = p => p.stato === "pre" ? (/POSTPONED/.test(p.nomeStato) ? "rinv." : oraHM(p.q)) : (p.casa.gol == null ? "–" : p.casa.gol) + "–" + (p.fuori.gol == null ? "–" : p.fuori.gol);
  /* la città dello stadio: i dati la danno in inglese, a volte con la nazione («Turin, Italy») */
  const CITTA_IT = { Turin: "Torino", Milan: "Milano", Rome: "Roma", Naples: "Napoli", Florence: "Firenze", Genoa: "Genova", Venice: "Venezia", Padua: "Padova", Mantua: "Mantova" };
  const cittaIt = c => { const n = String(c || "").split(",")[0].trim().slice(0, 30); return CITTA_IT[n] || n; };
  /* dove si gioca: lo stadio e, se c'è, la città */
  const dove = p => p.stadio ? p.stadio + (p.citta && !p.stadio.toLowerCase().includes(p.citta.toLowerCase()) ? ", " + p.citta : "") : (p.citta || "");
  /* dove vederla (11/12/2026). I risultati non dicono chi la trasmette in Italia: si applica la regola dei diritti tv 2024–2029 della Lega Serie A.
     Tutte le partite sono su DAZN; tre a giornata anche su Sky e NOW, di norma nelle fasce di sabato 20:45, domenica 18:00 e lunedì 20:45 (ora italiana).
     In chiaro: DAZN può trasmetterne gratis fino a cinque a stagione e le annuncia di volta in volta, quindi dai dati non si può sapere: lo si dice e si rimanda ai siti ufficiali.
     Restituisce { sky } oppure niente (data non valida, o dopo giugno 2029, quando i diritti cambiano). */
  let ROMA = null;
  function tv(q) { const d = new Date(q); if (isNaN(d) || d > new Date("2029-07-01T00:00:00Z")) return null;
    try { ROMA = ROMA || new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Rome", weekday: "short", hour: "2-digit", minute: "2-digit", hour12: false }); const o = {}; ROMA.formatToParts(d).forEach(x => { o[x.type] = x.value; });
      const hm = (o.hour === "24" ? "00" : o.hour) + ":" + o.minute; return { sky: (o.weekday === "Sat" && hm === "20:45") || (o.weekday === "Sun" && hm === "18:00") || (o.weekday === "Mon" && hm === "20:45") }; } catch (e) { return { sky: false }; } }
  const tvBreve = p => { const t = p.stato === "post" ? null : tv(p.q); return t ? "📺 DAZN" + (t.sky ? ", Sky" : "") : ""; };
  const tvRiga = p => { const t = p.stato === "post" ? null : tv(p.q); if (!t) return "";
    return `<p class="ca-tv">📺 <b>DAZN</b>${t.sky ? ` · di norma anche <b>Sky</b> e <b>NOW</b>` : ""}</p><details class="ca-chiaro"><summary>In chiaro?</summary><p>Tutte le partite sono su <b>DAZN</b>. <b>Sky</b> e <b>NOW</b> ne trasmettono tre a giornata, di norma sabato alle 20:45, domenica alle 18 e lunedì alle 20:45: ${t.sky ? "questa è in una di quelle fasce" : "questa non è in quelle fasce"}.</p><p><b>In chiaro:</b> DAZN può trasmetterne gratis fino a cinque a stagione e le annuncia di volta in volta, quindi qui non si può sapere in anticipo. Gol e sintesi si vedono gratis su Rai e Mediaset.</p><p>Per essere sicuri: <a href="https://www.legaseriea.it" target="_blank" rel="noopener">Lega Serie A ↗</a> · <a href="https://www.dazn.com" target="_blank" rel="noopener">DAZN ↗</a></p></details>`; };
  const marcatori = p => { const g = p.fatti.filter(f => f.gol || f.rosso); if (!g.length) return ""; const riga = sq => g.filter(f => f.sq === sq).map(f => `${f.rosso ? "🟥" : "⚽"} ${esc(f.chi || "—")} ${esc(f.min)}${f.rig ? " (rig.)" : f.aut ? " (aut.)" : ""}`).join("<br>");
    return `<div class="ca-form"><span>${riga(p.casa.id)}</span><span>${riga(p.fuori.id)}</span></div>`; };
  const rigaPartita = (p, id) => { const e = id ? esito(p, id) : "", viva = p.stato === "in";
    return `<button type="button" class="ca-p" data-partita="${esc(p.id)}"><span class="q">${viva ? `<b class="viva">● in corso ${esc(p.min)}</b>` : esc(giorno(new Date(p.q)))}${p.stadio && p.stato === "pre" ? " · " + esc(p.stadio) : ""}${tvBreve(p) ? " · " + tvBreve(p) : ""}</span>${img(p.casa.logo, "ca-l")}<span>${esc(p.casa.nome)}</span><span class="r${viva ? " viva" : ""}">${esc(risultato(p))}</span><span class="a">${esc(p.fuori.nome)}</span>${e ? `<span class="es ${e}">${e}</span>` : img(p.fuori.logo, "ca-l")}</button>` +
      (aperta === p.id ? `<div class="ca-det" data-det="${esc(p.id)}">${dove(p) ? `<p class="ca-dove">🏟️ ${esc(dove(p))}</p>` : ""}${tvRiga(p)}${marcatori(p)}<div data-formaz="${esc(p.id)}"><p class="mut" style="font-size:13px;margin:6px 0">Carico le formazioni…</p></div></div>` : ""); };
  const grande = (p, id) => { const viva = p.stato === "in", fatta = p.stato === "post";
    return `<div class="card ca-big"><p class="eti${viva ? " viva" : ""}">${viva ? "● In corso · " + esc(p.min) : fatta ? "Ultima partita · " + esc(giorno(new Date(p.q))) : "Prossima partita · " + esc(giorno(new Date(p.q)))}</p>
      <div class="ca-vs"><span class="sq">${img(p.casa.logo)}${esc(p.casa.nome)}</span><span class="ris${p.stato === "pre" ? " ora" : ""}">${esc(risultato(p))}</span><span class="sq">${img(p.fuori.logo)}${esc(p.fuori.nome)}</span></div>
      ${p.stato === "pre" ? "" : marcatori(p)}${dove(p) ? `<p class="sotto">🏟️ ${esc(dove(p))}</p>` : ""}${tvRiga(p)}
      <button type="button" class="mini alt" data-partita="${esc(p.id)}" style="margin-top:10px">${aperta === p.id ? "Chiudi" : "Formazioni"}</button>${aperta === p.id ? `<div data-formaz="${esc(p.id)}" style="text-align:left"><p class="mut" style="font-size:13px;margin:6px 0">Carico le formazioni…</p></div>` : ""}</div>`; };
  const tabella = (righe, mie, breve) => `<table><thead><tr><th></th><th style="text-align:left">Squadra</th><th>G</th>${breve ? "" : "<th>V</th><th>N</th><th>P</th>"}<th>Gol</th><th>Pt</th></tr></thead><tbody>${righe.map(r => `<tr class="${mie.includes(r.id) ? "mia " : ""}${r.pos <= 4 ? "z1" : r.pos <= 6 ? "z2" : r.pos >= 18 ? "z3" : ""}"><td class="pos">${r.pos || ""}</td><td class="sq">${img(r.logo)}${esc(r.nome)}</td><td>${r.g}</td>${breve ? "" : `<td>${r.v}</td><td>${r.n}</td><td>${r.p}</td>`}<td>${r.gf}:${r.gs}</td><td class="pt">${r.pt}</td></tr>`).join("")}</tbody></table>`;
  /* ---------- le schede della squadra del cuore (23/12/2026): notizie utili e curiosità, da scorrere col dito ----------
     Sotto la testata della squadra del cuore ci sono due strisce di schede (una scheda alla volta, con i pallini e due frecce).
     - Le NOTIZIE escono solo dai dati che il modulo ha già letto: partita in corso o prossima, classifica con chi sta davanti e dietro,
       ultime partite, chi segna, chi manca, i numeri della stagione. Se un dato non c'è, la scheda non c'è: niente è inventato.
     - Le CURIOSITÀ stanno in «testi.json» (pubblicato accanto al modulo come calcio-testi.json): fatti storici con la fonte scritta sotto,
       una voce per squadra. Si leggono una volta, quando serve. Se ne mostrano tre per volta e girano: la volta dopo si riparte da quella
       che viene dopo l'ultima letta, così non si ripetono finché non sono finite (M.cur, sul telefono). «La volta dopo» è una visita nuova:
       la pagina è rimasta chiusa per più di un minuto (STATO.vista).
     - Passando da una scheda all'altra si chiede anche il normale aggiornamento dei risultati, con il limite di sempre (una volta ogni
       5 minuti, ogni minuto se si gioca): nessuna richiesta in più.
     Due file, una sopra l'altra (scelta di Marco, 23/12/2026): sopra le «Notizie», sotto «💡 Lo sapevi?». Ognuna si scorre per conto suo. */
  const PER_VOLTA = 3;
  let CUR = null, curIn = null, curT = 0, strPos = {}, curOrd = {};
  /* la striscia è occupata quando c'è un dito sopra (al più 4 secondi) o sta ancora scorrendo: in quel momento la pagina non si ridisegna
     sotto, perché uno scorrimento interrotto a metà finirebbe sulla scheda sbagliata. Appena è ferma, il ridisegno rimandato si fa. */
  let occFino = 0, rimandato = false, tRim = 0;
  const occupata = () => Date.now() < occFino;
  function riprendi() { clearTimeout(tRim); if (!rimandato) return; if (occupata()) { tRim = setTimeout(riprendi, Math.max(40, occFino - Date.now() + 10)); return; } rimandato = false; avvisa(); }
  function leggiCuriosita() { if (CUR || curIn || !QUI || typeof fetch !== "function" || Date.now() - curT < 60000) return; curT = Date.now(); /* se non arriva si riprova, ma non più di una volta al minuto */
    curIn = fetch(QUI + ID + "-testi.json").then(r => r.ok ? r.json() : null).then(j => { if (j && j.squadre && typeof j.squadre === "object") { CUR = j.squadre; avvisa(); } }).catch(() => {}).finally(() => { curIn = null; }); }
  const soloLettere = t => String(t || "").toLowerCase().replace(/[^a-z]/g, "");
  /* le curiosità di una squadra: solo se il nome scritto accanto al numero è ancora quello della classifica (meglio niente che la curiosità di un'altra) */
  function curiositaDi(id) { const s = CUR && CUR[id]; if (!s || !Array.isArray(s.c) || !s.c.length) return null;
    const c = M.classifica.find(x => x.id === id), a = soloLettere(c && c.nome), b = soloLettere(s.nome); if (c && (!b || !(a.includes(b) || b.includes(a)))) return null;
    return s; }
  const plur = (n, uno, tanti) => n + " " + (n === 1 ? uno : tanti);
  function notizie(id) { const C = M.classifica, i = C.findIndex(x => x.id === id), io = C[i], S = M.squadre[id] || {}, G = (M.giornata || []).filter(p => p.casa.id === id || p.fuori.id === id), out = [];
    const viva = G.find(p => p.stato === "in"), pr = (S.prossime || []).find(p => p.stato === "pre") || G.find(p => p.stato === "pre");
    if (viva) out.push({ k: "viva", eti: "● In corso · " + esc(viva.min), corpo: `<p class="gr">${esc(viva.casa.nome)} ${esc(risultato(viva))} ${esc(viva.fuori.nome)}</p>${dove(viva) ? `<p>🏟️ ${esc(dove(viva))}</p>` : ""}` });
    if (io && io.pos) { const sopra = C[i - 1], sotto = C[i + 1], q = k => C.length >= 18 ? C[k - 1] : null, a = n => n <= 0 ? "a pari punti" : "a " + plur(n, "punto", "punti");
      const dist = n => n === 0 ? "a pari punti" : plur(Math.abs(n), "punto", "punti") + (n > 0 ? " sopra" : " sotto");
      const zona = io.pos <= 4 ? "In zona Champions" : io.pos <= 6 ? "In zona Europa" + (q(4) ? ": la zona Champions è " + a(q(4).pt - io.pt) : "") : io.pos >= 18 ? "In zona retrocessione" + (q(17) ? ": la salvezza è " + a(q(17).pt - io.pt) : "") : [q(6) ? "La zona Europa è " + a(q(6).pt - io.pt) : "", q(18) ? "la zona retrocessione è " + (io.pt - q(18).pt <= 0 ? "a pari punti" : plur(io.pt - q(18).pt, "punto", "punti") + " sotto") : ""].filter(Boolean).join("; ");
      out.push({ k: "classifica", eti: "🏆 Classifica", corpo: `<p class="gr">${io.pos}ª con ${plur(io.pt, "punto", "punti")}</p>${sopra ? `<p>▲ Davanti: <b>${esc(sopra.nome)}</b>, ${dist(sopra.pt - io.pt)}</p>` : `<p>▲ In testa alla classifica</p>`}${sotto ? `<p>▼ Dietro: <b>${esc(sotto.nome)}</b>, ${dist(sotto.pt - io.pt)}</p>` : ""}${zona ? `<p class="mn">${zona.charAt(0).toUpperCase() + zona.slice(1)}</p>` : ""}` }); }
    /* la prossima partita viene dopo la classifica: subito sotto la striscia c'è già la sua scheda grande */
    if (!viva && pr && !/POSTPONED/.test(pr.nomeStato) && !isNaN(new Date(pr.q))) { const d = new Date(pr.q), o = new Date(); o.setHours(0, 0, 0, 0); const g = new Date(d); g.setHours(0, 0, 0, 0); const n = Math.round((g - o) / 864e5);
      out.push({ k: "prossima", eti: "📅 Prossima partita", corpo: `<p class="gr">${esc(pr.casa.nome)} – ${esc(pr.fuori.nome)}</p><p>${pr.casa.id === id ? "In casa" : "In trasferta"} · <b>${esc(giorno(d))}</b> alle <b>${oraHM(d)}</b>${n > 1 ? " · tra " + n + " giorni" : ""}</p>${dove(pr) ? `<p>🏟️ ${esc(dove(pr))}</p>` : ""}${tvBreve(pr) ? `<p>${esc(tvBreve(pr))}</p>` : ""}` }); }
    const fatte = (S.fatte || []).filter(p => esito(p, id));
    if (fatte.length >= 2) { const es = fatte.map(p => esito(p, id)), u = es.slice(0, 5), conta = x => u.filter(e => e === x).length, subiti = p => p.casa.id === id ? p.fuori.gol : p.casa.gol;
      let fila = 1; while (fila < es.length && es[fila] === es[0]) fila++; let imb = 0; while (imb < es.length && es[imb] !== "P") imb++;
      const gf = fatte.slice(0, 5).reduce((t, p) => t + (+mieGol(p, id) || 0), 0), gs = fatte.slice(0, 5).reduce((t, p) => t + (+subiti(p) || 0), 0), NOMI = { V: "vittorie", N: "pareggi", P: "sconfitte" };
      const serie = fila >= 2 ? (fila === es.length ? "Almeno " : "") + fila + " " + NOMI[es[0]] + " di fila" : imb >= 3 ? "Senza sconfitte da " + (imb === es.length ? "almeno " : "") + imb + " partite" : "";
      out.push({ k: "forma", eti: "📈 Ultime partite", corpo: `<div class="ca-skf" aria-label="Le ultime ${u.length}, a destra la più recente: ${u.slice().reverse().join(" ")}">${u.slice().reverse().map(f => `<i class="${f}">${f}</i>`).join("")}</div><p>Nelle ultime ${u.length}: <b>${conta("V")}</b> ${conta("V") === 1 ? "vinta" : "vinte"}, <b>${conta("N")}</b> ${conta("N") === 1 ? "pareggiata" : "pareggiate"}, <b>${conta("P")}</b> ${conta("P") === 1 ? "persa" : "perse"}</p><p>Gol: <b>${gf}</b> fatti, <b>${gs}</b> subiti</p>${serie ? `<p class="mn">${serie}</p>` : ""}` }); }
    const R = (M.rose[id] || {}).v || [], mig = R.filter(g => g.gol > 0).sort((x, y) => y.gol - x.gol || y.ass - x.ass).slice(0, 3), fuori = R.filter(g => g.fuori);
    if (mig.length) out.push({ k: "gol", eti: "⚽ Chi segna", corpo: mig.map((g, n) => `<p${n ? "" : ' class="gr"'}>${esc(g.nome)} · ${g.gol} gol${g.ass ? ` <span class="mn">· ${g.ass} assist</span>` : ""}</p>`).join("") });
    if (fuori.length) out.push({ k: "fuori", eti: "🩹 Chi manca", corpo: fuori.slice(0, 4).map(g => `<p><b>${esc(g.nome)}</b> · ${esc(g.fuori)}${g.rientro ? " · dal " + esc(g.rientro.split("-").reverse().join("/")) : ""}</p>`).join("") + (fuori.length > 4 ? `<p class="mn">e ${fuori.length - 4 === 1 ? "un altro" : "altri " + (fuori.length - 4)}</p>` : "") });
    if (io && io.g > 0) { const dr = io.gf - io.gs; out.push({ k: "numeri", eti: "🔢 I numeri", corpo: `<p class="gr">${plur(io.g, "partita", "partite")}: ${io.v} V · ${io.n} N · ${io.p} P</p><p>Gol: <b>${io.gf}</b> fatti, <b>${io.gs}</b> subiti (${dr > 0 ? "+" : ""}${dr})</p><p>Media: <b>${(io.pt / io.g).toFixed(2).replace(".", ",")}</b> punti a partita</p>` }); }
    return out; }
  /* le curiosità di questa visita: tre, a partire da quella dopo l'ultima letta; l'ordine resta fermo finché la pagina è aperta */
  function curiose(id) { const s = curiositaDi(id); if (!s) return []; const m = s.c.length;
    if (!curOrd[id] || curOrd[id].m !== m) { const da = ((M.cur[id] | 0) % m + m) % m; curOrd[id] = { m, max: -1, v: Array.from({ length: Math.min(PER_VOLTA, m) }, (_, k) => (da + k) % m) }; }
    return curOrd[id].v.map(n => { const x = typeof s.c[n] === "string" ? { t: s.c[n] } : s.c[n] || {}, fonte = x.fonte || s.fonte, u = x.u || s.u;
      return { k: "cur", n, corpo: `<p class="tx">${esc(x.t)}</p><p class="fo">Fonte: ${fonte ? (u && /^https:\/\//.test(u) ? `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(fonte)} ↗</a>` : esc(fonte)) : "non indicata"}</p>` }; }).filter(c => c.corpo.indexOf('<p class="tx"></p>') < 0); }
  function striscia(id, fila, carte, etichetta) { const key = id + ":" + fila, n = carte.length, at = Math.max(0, Math.min(strPos[key] | 0, n - 1));
    return `<div class="ca-strb"><div class="ca-str" data-str="${esc(key)}" tabindex="0" role="group" aria-roledescription="carosello" aria-label="${esc(etichetta)}: ${plur(n, "scheda", "schede")}${n > 1 ? ", si scorrono di lato" : ""}">${carte.map((c, i) => `<div class="card ca-sk" data-k="${c.k}"${c.n != null ? ` data-n="${c.n}"` : ""} role="group" aria-roledescription="scheda" aria-label="${i + 1} di ${n}">${fila === "c" ? "" : `<p class="eti">${c.eti}</p>`}${c.corpo}</div>`).join("")}</div>${n > 1 ? `
      <div class="ca-strn"><button type="button" class="ca-fr" data-strv="-1" aria-label="Scheda precedente" aria-disabled="${at <= 0}">‹</button><span class="ca-pal" aria-hidden="true">${carte.map((_, i) => `<i${i === at ? ' class="on"' : ""}></i>`).join("")}</span><span class="ca-strq" role="status">${at + 1} di ${n}</span><button type="button" class="ca-fr" data-strv="1" aria-label="Scheda successiva" aria-disabled="${at >= n - 1}">›</button></div>` : ""}</div>`; }
  /* due file: le notizie (fila «n») e, sotto, le curiosità (fila «c»: il titolo sta sopra la fila, le schede non lo ripetono). Una fila senza schede non c'è */
  function schedeHtml(id) { const N = notizie(id), K = curiose(id), nome = nomeSq(id);
    return (N.length ? `<p class="ca-strt">Notizie</p>` + striscia(id, "n", N, "Notizie: " + nome) : "") + (K.length ? `<p class="ca-strt">💡 Lo sapevi?</p>` + striscia(id, "c", K, "Curiosità: " + nome) : ""); }
  const pocoMovimento = () => { try { return matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) { return false; } };
  /* dopo ogni ridisegno: ogni striscia torna sulla scheda dov'era, i pallini e le frecce la seguono */
  function legaStrisce(el, fuoco) { el.querySelectorAll(".ca-str").forEach(st => { const key = st.dataset.str, id = key.split(":")[0], box = st.parentElement, carte = [...st.children], pal = [...box.querySelectorAll(".ca-pal i")], q = box.querySelector(".ca-strq"), fr = [...box.querySelectorAll("[data-strv]")];
      const centro = i => { const c = carte[i]; return c ? Math.max(0, Math.min(st.scrollWidth - st.clientWidth, c.offsetLeft - (st.clientWidth - c.offsetWidth) / 2)) : 0; };
      const mostra = i => { pal.forEach((p, k) => p.classList.toggle("on", k === i)); if (q) q.textContent = (i + 1) + " di " + carte.length; if (fr[0]) fr[0].setAttribute("aria-disabled", i <= 0); if (fr[1]) fr[1].setAttribute("aria-disabled", i >= carte.length - 1); }; /* ai bordi la freccia è «spenta» ma resta un tasto: chi usa la tastiera non perde il posto */
      /* una curiosità arrivata sotto gli occhi è letta: la prossima volta si riparte da quella dopo */
      const letta = c => { const o = curOrd[id], s = curiositaDi(id); if (!c || c.dataset.k !== "cur" || !o || !s) return; const pos = o.v.indexOf(+c.dataset.n); if (pos <= o.max) return; o.max = pos; M.cur[id] = (o.v[0] + pos + 1) % o.m; salva(); };
      let at = Math.max(0, Math.min(strPos[key] | 0, carte.length - 1)); st.scrollLeft = centro(at); mostra(at); letta(carte[at]);
      let ts = 0, meta = -1, tm = 0; st.addEventListener("scroll", () => { occFino = Math.max(occFino, Date.now() + 180); /* più dell'attesa qui sotto: quando torna libera, la scheda nuova è già segnata */ clearTimeout(ts); ts = setTimeout(() => { if (!st.isConnected) return; let i = 0, d = Infinity; carte.forEach((c, k) => { const x = Math.abs(centro(k) - st.scrollLeft); if (x < d) { d = x; i = k; } });
          if (i === meta) meta = -1; if (i === at) return; at = strPos[key] = i; mostra(i); letta(carte[i]); STATO.slide = (STATO.slide || 0) + 1; aggiorna(false, false).catch(() => {}); /* il normale aggiornamento, col suo limite */ }, 110); }, { passive: true });
      /* le frecce: due tocchi svelti fanno due schede (si parte da dove si sta andando, non da dove si è ancora) */
      fr.forEach(b => { b.onclick = () => { occFino = Math.max(occFino, Date.now() + 180); /* occupata da subito: il primo movimento arriva un attimo dopo il tocco */ meta = Math.max(0, Math.min(carte.length - 1, (meta >= 0 ? meta : at) + (+b.dataset.strv))); clearTimeout(tm); tm = setTimeout(() => { meta = -1; }, 1500); st.scrollTo({ left: centro(meta), behavior: pocoMovimento() ? "auto" : "smooth" }); }; });
      /* il dito sulla striscia la tiene occupata; alzato, resta occupata il tempo dello scatto sulla scheda (lo scorrimento poi la tiene da sé) */
      const giu = () => { occFino = Date.now() + 4000; }, su = () => { occFino = Date.now() + 450; riprendi(); };
      st.addEventListener("touchstart", giu, { passive: true }); st.addEventListener("touchend", su, { passive: true }); st.addEventListener("touchcancel", su, { passive: true });
      /* chi stava su una freccia o sulla striscia (tastiera, lettore di schermo) ci resta anche dopo il ridisegno */
      if (fuoco && fuoco[0] === key) { const b = fuoco[1] ? fr.find(x => x.dataset.strv === fuoco[1]) : st; if (b) b.focus({ preventScroll: true }); } }); }

  function paginaSquadra(id, mie, cuore) { const C = M.classifica, io = C.find(x => x.id === id), S = M.squadre[id] || { fatte: [], prossime: [] }, G = (M.giornata || []).filter(p => p.casa.id === id || p.fuori.id === id);
    const viva = G.find(p => p.stato === "in"), prossima = (S.prossime || [])[0] || G.find(p => p.stato === "pre"), ultima = (S.fatte || [])[0] || G.filter(p => p.stato === "post").slice(-1)[0];
    const arricchisci = p => p && (G.find(x => x.id === p.id) || p); /* la giornata porta anche i marcatori */
    const forma = (S.fatte || []).slice(0, 5).map(p => esito(p, id)).filter(Boolean).reverse();
    const i = C.findIndex(x => x.id === id), intorno = i < 0 ? [] : C.slice(Math.max(0, Math.min(i - 2, C.length - 5)), Math.max(5, Math.min(C.length, i + 3)));
    const R = (M.rose[id] || {}).v || [], fuori = R.filter(g => g.fuori), tutta = !!rosaTutta[id];
    const gioc = g => `<div class="ca-g${g.fuori ? " ko" : ""}"><span class="n">${esc(g.n || "–")}</span><span class="nm">${esc(g.nome)}${g.fuori ? `<small>${g.fuori === "squalificato" ? "🟥" : "🩹"} ${esc(g.fuori)}${g.rientro ? " · dal " + esc(g.rientro.split("-").reverse().join("/")) : ""}</small>` : ""}</span><span class="st">${g.pres ? g.pres + " pres." : ""}${g.gol ? " · ⚽ " + g.gol : ""}${g.ass ? " · " + g.ass + " assist" : ""}${g.r === "G" && g.par ? " · 🧤 " + g.par : ""}${g.gia ? " · 🟨 " + g.gia : ""}${g.ros ? " · 🟥 " + g.ros : ""}</span></div>`;
    const migliori = R.filter(g => g.gol).sort((a, b) => b.gol - a.gol || b.ass - a.ass).slice(0, 5);
    return `<div class="card ca-eroe"><div class="ca-testa">${img(logoSq(id))}<div><b>${esc(nomeSq(id))}</b><small>${io ? io.pos + "ª in classifica · " + io.pt + " punti · " + io.g + " partite" : "classifica non ancora letta"}</small>${forma.length ? `<div class="ca-forma" role="button" tabindex="0" data-a="legenda" aria-expanded="${legenda}" aria-label="Ultime partite: ${forma.join(" ")}. Tocca per ${legenda ? "chiudere" : "leggere"} la legenda">${forma.map(f => `<i class="${f}">${f}</i>`).join("")}<em>${legenda ? "×" : "?"}</em></div>${legenda ? `<div class="ca-leg"><span><i class="V">V</i> vinta</span><span><i class="N">N</i> pareggiata</span><span><i class="P">P</i> persa</span><span class="ca-legn">Le ultime ${forma.length} partite: a destra la più recente.</span></div>` : ""}` : ""}</div></div></div>` + (cuore ? schedeHtml(id) : "") +
      (viva ? grande(viva, id) : "") + (!viva && prossima ? grande(arricchisci(prossima), id) : "") + (!viva && ultima ? grande(arricchisci(ultima), id) : "") +
      ((S.fatte || []).length > 1 ? `<div class="card"><h3>Ultime partite</h3>${S.fatte.slice(viva ? 0 : 1, 6).map(p => rigaPartita(arricchisci(p), id)).join("")}</div>` : "") +
      ((S.prossime || []).length > 1 ? `<div class="card"><h3>Prossime partite</h3>${S.prossime.slice(viva ? 0 : 1, 5).map(p => rigaPartita(p, "")).join("")}</div>` : "") +
      (intorno.length ? `<div class="card"><h3>Classifica</h3>${tabella(intorno, mie, true)}<button type="button" class="w alt" data-vai="serie">Tutta la classifica ›</button></div>` : "") +
      `<div class="card"><h3>Giocatori</h3>${!R.length ? `<p class="mut">Non ancora letti.</p><button type="button" class="w" data-a="rose">Carica i giocatori</button>` :
        (fuori.length ? `<p class="ca-r" style="margin-top:2px">🩹 Non disponibili (${fuori.length})</p>${fuori.map(gioc).join("")}` : `<p class="mut" style="font-size:13px;margin:0 0 4px">Nessun infortunato o squalificato segnalato.</p>`) +
        (migliori.length ? `<p class="ca-r">⚽ Marcatori</p>${migliori.map(gioc).join("")}` : "") +
        (tutta ? RUOLI.concat([["", "Altri"]]).map(([r, t]) => { const v = R.filter(g => r ? g.r === r : !RUOLI.some(x => x[0] === g.r)).sort((a, b) => (+a.n || 99) - (+b.n || 99)); return v.length ? `<p class="ca-r">${t}</p>${v.map(gioc).join("")}` : ""; }).join("") : "") +
        `<button type="button" class="w alt" data-rosa="${esc(id)}">${tutta ? "Chiudi la rosa" : "Tutta la rosa (" + R.length + ") ›"}</button><p class="mut" style="font-size:12px;margin:6px 0 0">Giocatori letti ${esc(giorno(new Date((M.rose[id] || {}).t || 0)))} alle ${oraHM((M.rose[id] || {}).t || 0)} · <button type="button" class="mini alt" data-a="rose">rileggi</button></p>`}</div>`; }
  function paginaSerie(mie) { const G = M.giornata || [], perGiorno = {}; G.forEach(p => { const k = giorno(new Date(p.q)); (perGiorno[k] = perGiorno[k] || []).push(p); });
    return (M.classifica.length ? `<div class="card"><h3>🏆 Serie A ${esc(M.stagione)}</h3>${tabella(M.classifica, mie, false)}<p class="mut" style="font-size:12px;margin:8px 0 0"><span style="color:#1f7ae0">●</span> Champions · <span style="color:#e08a1f">●</span> Europa · <span style="color:#d9453d">●</span> retrocessione</p></div>` : `<div class="card"><p class="mut">Classifica non ancora letta: tocca «Aggiorna».</p></div>`) +
      (G.length ? `<div class="card"><h3>Partite</h3>${Object.entries(perGiorno).map(([k, v]) => `<p class="ca-r">${esc(k)}</p>${v.map(p => rigaPartita(p, "")).join("")}`).join("")}</div>` : ""); }

  FM.registra({
    id: ID, nome: "Calcio", icona: "⚽",
    /* una riga per i riquadri di Oggi: la partita in corso o la prossima della squadra del cuore */
    riassunto() { const s = scelte(), id = s.tifo || s.squadre[0]; if (!id || (!s.chiesto && s.squadre.length > 1)) return "scegli la tua squadra"; const G = (M.giornata || []).filter(p => p.casa.id === id || p.fuori.id === id), v = G.find(p => p.stato === "in");
      if (v) return "● " + v.casa.sigla + " " + risultato(v) + " " + v.fuori.sigla + " " + v.min; const p = ((M.squadre[id] || {}).prossime || [])[0] || G.find(x => x.stato === "pre"); if (p) return (p.casa.id === id ? "vs " + p.fuori.nome : "a " + p.casa.nome) + " · " + quando(p.q);
      const io = M.classifica.find(x => x.id === id); return io ? nomeSq(id) + " " + io.pos + "ª · " + io.pt + " pt" : nomeSq(id); },
    /* all'apertura dell'app (e quando ci si torna): aggiornamento da solo, senza toccare niente */
    apertura() { return aggiorna(false, false).catch(() => false); },
    /* per «trascina per aggiornare» */
    aggiorna(forza) { return aggiorna(forza !== false, false); },
    /* i tasti animati in cima alla pagina, con i dati veri: la partita (in corso o prossima), la posizione, chi manca, l'ora dell'ultimo aggiornamento */
    tasti() { const s = scelte(); if (!s.squadre.length || (!s.chiesto && s.squadre.length > 1)) return null; if (pag > s.squadre.length) pag = 0; const id = s.squadre[pag] || s.tifo || s.squadre[0], io = M.classifica.find(x => x.id === id);
      const G = (M.giornata || []).filter(p => p.casa.id === id || p.fuori.id === id), viva = G.find(p => p.stato === "in"), pr = ((M.squadre[id] || {}).prossime || [])[0] || G.find(p => p.stato === "pre"), R = (M.rose[id] || {}).v || [], fuori = R.filter(g => g.fuori).length;
      const contro = p => (p.casa.id === id ? "con " + p.fuori.nome : "a " + p.casa.nome.replace(/^(?:AC|AS|FC|US)\s+/, ""));
      return { lab: "Calcio: tasti per la partita, la classifica, i giocatori e per aggiornare", titolo: nomeSq(id) + (viva ? ": si gioca adesso" : ": la tua squadra in quattro tocchi"),
        tes: [["⚽", viva ? viva.casa.sigla + " " + risultato(viva) + " " + viva.fuori.sigla : "partita", viva ? "in corso · " + viva.min : pr ? contro(pr) + " · " + giorno(new Date(pr.q)) : "in corso o prossima", "partita", "salta", viva ? "●" : ""],
          ["🏆", "classifica", io ? io.pos + "ª · " + io.pt + " punti" : "tutta la Serie A", "classifica", "batte"], ["🧤", "giocatori", R.length ? (fuori ? fuori + (fuori === 1 ? " non disponibile" : " non disponibili") : "tutti disponibili") : "chi gioca, chi no", "giocatori", "dondola", fuori || ""],
          ["🔄", "aggiorna", STATO.inCorso ? "sto leggendo…" : M.t.tutto ? "alle " + oraHM(M.t.tutto) : "mai aggiornato", "aggiorna", "gira"]] }; },
    /* i tasti del disegno in alto: ognuno fa una cosa precisa della pagina */
    azione(a) { const el = elAperto; if (!el || !el.isConnected || !el.querySelector(".ca-pag")) return; const s = scelte(), mostra = sel => setTimeout(() => { const g = el.querySelectorAll(".ca-pag .calpg")[pag], x = g && g.querySelector(sel); if (x) x.scrollIntoView({ behavior: "smooth", block: "center" }); }, 350);
      if (a === "aggiorna") { aggiorna(true, false).catch(() => {}); return; }
      if (a === "classifica") { if (el._vai) el._vai(s.squadre.length, true); window.scrollTo({ top: 0, behavior: "smooth" }); return; }
      if (pag >= s.squadre.length && el._vai) el._vai(0, false);
      if (a === "partita") { mostra(".ca-big"); return; }
      if (a === "giocatori") { rosaTutta[s.squadre[pag] || s.squadre[0]] = true; if (el._disegna) el._disegna(); mostra("[data-rosa]"); } },
    pagina(el) {
      stile(); elAperto = el; clearInterval(timer); scelgo = ""; occFino = 0; rimandato = false; clearTimeout(tRim);
      /* una visita nuova comincia solo se la pagina è rimasta chiusa per più di un minuto: allora la striscia riparte dalla prima scheda con le
         curiosità che vengono dopo. Se invece la pagina viene solo ricreata (nell'app di Marco succede a ogni sincronizzazione) o si torna subito,
         la striscia resta sulla scheda dov'era, con le stesse curiosità. */
      if (Date.now() - (STATO.vista || 0) > 60000) { strPos = {}; curOrd = {}; }
      { const sf = FM.sfondi ? FM.sfondi.di("calcio") : "campo"; /* dalle Impostazioni: il campo, solo le righe, niente */ if (sf === "campo") campo(el); else { togliCampo(); if (FM.sfondi) FM.sfondi.perPagina(sf, el); } }
      const disegna = () => { const s = scelte(), mie = s.squadre; STATO.vista = Date.now(); /* la pagina è aperta adesso */
        if (occupata() && el.querySelector(".ca-str")) { rimandato = true; riprendi(); return; } /* la striscia delle schede è sotto il dito o sta scorrendo: si ridisegna appena è ferma */
        if (!s.chiesto && mie.length > 1) { /* la prima domanda: per quale squadra tifi? */
          el.innerHTML = `<div class="ca"><div class="card"><h3>⚽ Per quale squadra tifi?</h3><p>La tua va per prima; l'altra resta a un dito di distanza, scorrendo di lato.</p><div class="ca-scelta">${mie.map(id => `<button type="button" data-tifo="${esc(id)}">${img(logoSq(id))}${esc(nomeSq(id))}</button>`).join("")}</div></div></div>`; return; }
        if (!mie.length || scelgo) { const C = M.classifica, altra = scelgo === "altra" && mie.length, cambio = scelgo === "cuore" && mie.length, lista = C.slice().sort((a, b) => a.nome.localeCompare(b.nome)).filter(c => !(altra && mie.includes(c.id)));
          el.innerHTML = `<div class="ca"><div class="card ca-sc"><h3>${altra ? "➕ Segui un'altra squadra" : "⚽ La tua squadra del cuore"}</h3><p>${altra ? "La trovi accanto alla tua, scorrendo di lato." : cambio ? "Adesso tifi " + esc(nomeSq(s.tifo || mie[0])) + ": tocca la nuova." : "Tocca la tua: avrai partite, classifica e giocatori. Puoi cambiarla quando vuoi."}</p>${C.length ? `<div class="ca-venti">${lista.map(c => `<button type="button" data-tifo="${esc(c.id)}" data-nuova="1">${img(c.logo)}<span>${esc(c.nome)}</span></button>`).join("")}</div>` : `<p class="mut">${STATO.inCorso ? "Leggo le squadre…" : "Tocca «Aggiorna» per leggere le squadre."}</p><button type="button" class="w" data-a="aggiorna">🔄 Aggiorna</button>`}${mie.length ? `<div class="ca-nota"><div class="riga"><button type="button" data-a="annulla">‹ Lascia com'è</button></div></div>` : ""}</div></div>`;
          if (!C.length && !STATO.inCorso && !M.t.tutto) aggiorna(true).catch(() => {}); return; }
        const n = mie.length + 1; if (pag >= n) pag = 0;
        const quandoAgg = M.t.tutto ? "aggiornato " + giorno(new Date(M.t.tutto)) + " alle " + oraHM(M.t.tutto) : "mai aggiornato";
        const scroll = (el.querySelector(".ca-pag") || {}).scrollLeft; el.style.minHeight = el.offsetHeight + "px"; /* la pagina non «salta» mentre si ridisegna */
        const fu = document.activeElement, fuS = fu && el.contains(fu) && fu.closest(".ca-strb"), fuoco = fuS ? [fuS.querySelector(".ca-str").dataset.str, fu.dataset.strv || ""] : null; /* il fuoco sulla striscia delle schede: da rimettere dopo */
        el.innerHTML = `<div class="ca">${STATO.gol && Date.now() - STATO.gol.t < 150000 ? `<div class="ca-gol" role="status">⚽ ${esc(STATO.gol.testo)}</div>` : ""}<div class="ca-su"><p class="mut">${STATO.inCorso ? "Aggiorno…" : esc(quandoAgg)}${STATO.err && !STATO.inCorso ? ` · <span class="ca-err">non riuscito del tutto: ${esc(STATO.err)}</span>` : ""}${inCorso() ? " · si gioca: ogni minuto" : ""}</p><button type="button" data-a="aggiorna"${STATO.inCorso ? " disabled" : ""}>🔄 Aggiorna</button></div>
          <div class="ca-tabs" role="tablist">${mie.map((id, i) => `<button type="button" role="tab" data-pag="${i}" class="${pag === i ? "on" : ""}" aria-selected="${pag === i}">${img(logoSq(id))}${esc(nomeSq(id))}</button>`).join("")}<button type="button" role="tab" data-pag="${n - 1}" class="${pag === n - 1 ? "on" : ""}" aria-selected="${pag === n - 1}">🏆 Serie A</button></div>
          <div class="calp ca-pag">${mie.map(id => `<div class="calpg">${paginaSquadra(id, mie, id === (s.tifo || mie[0]))}</div>`).join("")}<div class="calpg">${paginaSerie(mie)}</div></div>
          <div class="ca-nota"><span>Tifi <b>${esc(nomeSq(s.tifo || mie[0]))}</b>${mie.length > 1 ? " · segui anche " + mie.slice(1).map(id => esc(nomeSq(id))).join(", ") : ""}</span><div class="riga"><button type="button" data-a="cuore">⚽ Cambia squadra</button>${mie.length < MAXSQ ? `<button type="button" data-a="altra">➕ Segui un'altra</button>` : ""}${mie.slice(1).map(id => `<button type="button" data-togli="${esc(id)}" aria-label="Non seguire più ${esc(nomeSq(id))}">✕ ${esc(nomeSq(id))}</button>`).join("")}</div>
          <p class="mut" style="font-size:12px;margin:8px 0 0">Risultati e classifiche: dati pubblici letti dal telefono quando aggiorni.</p></div></div>`;
        const P = el.querySelector(".ca-pag"), tabs = [...el.querySelectorAll("[data-pag]")], adatta = () => { const g = P.children[pag]; if (g) P.style.height = g.offsetHeight + "px"; if (P.scrollTop) P.scrollTop = 0; };
        let fermo = 0, tv; const vai = (i, liscio) => { if (pag !== i) setTimeout(tastiSu, 0); pag = i; tabs.forEach((b, k) => { b.classList.toggle("on", k === i); b.setAttribute("aria-selected", k === i); }); P.scrollTo({ left: i * P.clientWidth, behavior: liscio ? "smooth" : "auto" }); adatta(); clearTimeout(tv); if (liscio) fermo = Date.now() + 700; if (liscio) tv = setTimeout(() => { const x = pag * P.clientWidth; if (Math.abs(P.scrollLeft - x) > 4) P.scrollTo({ left: x, behavior: "auto" }); }, 500); };
        el._vai = vai; leggiCuriosita(); legaStrisce(el, fuoco); if (scroll != null && Math.abs(scroll - pag * P.clientWidth) < 4) P.scrollLeft = scroll; requestAnimationFrame(() => { vai(pag, false); el.style.minHeight = ""; });
        let ts = 0; P.onscroll = () => { clearTimeout(ts); ts = setTimeout(() => { if (Date.now() < fermo || !P.isConnected) return; /* una pagina già ridisegnata non decide più dove si è */ const i = Math.round(P.scrollLeft / Math.max(1, P.clientWidth)); if (i !== pag && i >= 0 && i < n) { pag = i; tastiSu(); tabs.forEach((b, k) => { b.classList.toggle("on", k === i); b.setAttribute("aria-selected", k === i); }); adatta(); const on = tabs[i]; if (on && on.scrollIntoView) on.scrollIntoView({ inline: "nearest", block: "nearest" }); } }, 90); };
        try { new ResizeObserver(adatta).observe(P.children[pag]); } catch (e) {} el.querySelectorAll("img").forEach(i => { const via = () => { if (i.classList.contains("ca-l")) i.style.visibility = "hidden"; else i.style.display = "none"; adatta(); }; if (i.complete) { if (!i.naturalWidth) via(); } else { i.addEventListener("load", adatta, { once: true }); i.addEventListener("error", via, { once: true }); } });
        if (aperta) formazioni(aperta).then(v => { el.querySelectorAll(`[data-formaz="${CSS.escape(aperta)}"]`).forEach(box => { box.innerHTML = v.length ? `<div class="ca-form">${v.map(r => `<span><b>${esc(nomeSq(r.sq))}${r.modulo ? " · " + esc(r.modulo) : ""}</b>${r.gioc.filter(g => g.tit).map(g => `<span>${esc(g.n)} ${esc(g.nome)}${g.uscito ? " ↓" : ""}</span>`).join("")}${r.gioc.some(g => !g.tit && g.entrato) ? `<span class="pan">Entrati: ${r.gioc.filter(g => !g.tit && g.entrato).map(g => esc(g.nome)).join(", ")}</span>` : ""}</span>`).join("")}</div>` : `<p class="mut" style="font-size:13px;margin:6px 0">Formazioni non ancora disponibili.</p>`; }); adatta(); })
          .catch(() => { el.querySelectorAll(`[data-formaz="${CSS.escape(aperta)}"]`).forEach(box => { box.innerHTML = `<p class="mut" style="font-size:13px;margin:6px 0">Formazioni non lette: riprova con «Aggiorna».</p>`; }); adatta(); });
      };
      el._disegna = disegna;
      el.onclick = e => { const b = e.target.closest("[data-a],[data-pag],[data-tifo],[data-partita],[data-rosa],[data-vai],[data-togli]"); if (!b) return;
        if (b.dataset.a === "legenda") { legenda = !legenda; disegna(); return; }
        if (b.dataset.tifo) { const s = scelte(), id = b.dataset.tifo; pag = 0;
          if (!b.dataset.nuova) scegli({ squadre: s.squadre, tifo: id });
          else if (scelgo === "altra" && s.squadre.length) { const sq = s.squadre.filter(x => x !== id).concat(id).slice(0, MAXSQ); scegli({ squadre: sq, tifo: s.tifo || sq[0] }); pag = sq.indexOf(id); } /* si apre sulla squadra appena aggiunta */
          else scegli({ squadre: [id].concat(s.squadre.filter(x => x !== id && x !== s.tifo)).slice(0, MAXSQ), tifo: id }); /* la nuova squadra del cuore prende il posto della vecchia; le altre seguite restano */
          scelgo = ""; disegna(); window.scrollTo(0, 0); tastiSu(); aggiorna(true).catch(() => {}); return; }
        if (b.dataset.togli) { const s = scelte(), sq = s.squadre.filter(x => x !== b.dataset.togli); if (sq.length) { scegli({ squadre: sq, tifo: sq.includes(s.tifo) ? s.tifo : sq[0] }); pag = 0; disegna(); tastiSu(); } return; }
        if (b.dataset.a === "cuore" || b.dataset.a === "altra") { scelgo = b.dataset.a; disegna(); window.scrollTo(0, 0); return; }
        if (b.dataset.a === "annulla") { scelgo = ""; disegna(); return; }
        if (b.dataset.pag != null) { if (el._vai) el._vai(+b.dataset.pag, true); return; }
        if (b.dataset.vai === "serie") { if (el._vai) el._vai(scelte().squadre.length, true); window.scrollTo(0, 0); return; }
        if (b.dataset.partita) { aperta = aperta === b.dataset.partita ? null : b.dataset.partita; disegna(); return; }
        if (b.dataset.rosa) { rosaTutta[b.dataset.rosa] = !rosaTutta[b.dataset.rosa]; disegna(); return; }
        if (b.dataset.a === "aggiorna") { aggiorna(true, false).catch(() => {}); return; }
        if (b.dataset.a === "rose") { aggiorna(true, true).catch(() => {}); return; }
        if (b.dataset.a === "cambia") { FM.salvaModulo(ID, Object.assign({}, FM.datiModulo(ID) || {}, { chiesto: false, tifo: "" })); disegna(); return; } };
      disegna(); aggiorna(false, false).catch(() => {});
      /* pagina aperta: se una partita seguita è in corso si aggiorna da sola ogni minuto, altrimenti ogni 5 */
      timer = setInterval(() => { if (!el.isConnected || elAperto !== el) { clearInterval(timer); return; } STATO.vista = Date.now(); if (!document.hidden) aggiorna(false, false).catch(() => {}); }, 30000);
    }
  });
  /* anche con un'altra pagina aperta: se una partita seguita è in corso (o sta per cominciare) si legge il risultato ogni minuto, così il fischio arriva */
  setInterval(() => { try { if (!document.hidden && (FM.moduliAttivi(FM.io()) || []).includes(ID) && inCorso()) aggiorna(false, false).catch(() => {}); } catch (e) {} }, 60000);
  FM.moduli[ID].prova = { leggiClassifica, leggiPartite, leggiRosa, leggiFormazioni, memoria: () => M, scelte, stato: () => STATO, tv, cittaIt,
    notizie: id => notizie(id).map(c => c.k), curiosita: () => CUR, ridisegna: avvisa };
})();
