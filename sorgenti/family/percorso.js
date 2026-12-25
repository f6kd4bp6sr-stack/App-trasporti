/* percorso.js — «Da dove a dove»: il percorso con i mezzi GTT, con i cambi di linea e gli orari.
   - Dati: fermate.json (lo stesso di «Fermate vicine»: fermate, linee e, per ogni linea e verso, i minuti tra una fermata e l'altra; dati aperti GTFS di GTT).
   - Il percorso si calcola sul telefono (nessun servizio esterno): fino a tre mezzi, con i tratti a piedi tra fermate vicine. I minuti di attesa
     nel calcolo sono stime; gli orari veri si chiedono a GTT solo con «Orari veri adesso» (opz.orari), come nel resto dell'app.
   - Partenza e arrivo scelti restano su questo telefono (non si sincronizzano). La posizione, se la si usa, non esce dal telefono.
   Uso: PERCORSO.pagina(el, { dati: "…/fermate.json", orari: palina => Promise<[{ m, rt, l }]>, viaggio: FM.viaggioHtml, chiave: "prefisso-", adesso: () => minuti }) */
(function () {
  "use strict";
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const S = { opz: {}, G: null, err: "", da: null, a: null, cerca: "", campo: "", ris: null, scelto: 0, calcolo: false, orari: null, chiedo: false, quando: "", pos: null, posErr: "" };
  const jget = (k, d) => { try { const v = localStorage.getItem((S.opz.chiave || "") + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  const jset = (k, v) => { try { localStorage.setItem((S.opz.chiave || "") + k, JSON.stringify(v)); } catch (e) {} };
  const ICO = { tram: "🚋", bus: "🚌", metro: "🚇" };
  const norm = x => String(x || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toUpperCase().replace(/[^A-Z0-9]+/g, " ").trim();
  const ROMANO = /^(?=[IVXL]{2,})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$/, NON_ROMANO = { LI: 1, VI: 1, LV: 1 };
  /* i nomi GTT sono tutti maiuscoli: «XVIII DICEMBRE» → «XVIII Dicembre» (i numeri romani restano maiuscoli) */
  const bello = x => String(x || "").split(" ").map(p => ROMANO.test(p) && !NON_ROMANO[p] ? p : p.toLowerCase().replace(/(^|[.'’\-(/])([a-zà-ÿ])/g, (m, a, b) => a + b.toUpperCase())).join(" ");
  const nl = x => { x = String(x == null ? "" : x).trim().toUpperCase(); return x === "METRO" ? "M1" : x; }; /* GTT in tempo reale chiama «METRO» la linea M1 */
  const metri = (a, b) => { const R = 6371000, r = x => x * Math.PI / 180, dLa = r(b[0] - a[0]), dLo = r(b[1] - a[1]), h = Math.sin(dLa / 2) ** 2 + Math.cos(r(a[0])) * Math.cos(r(b[0])) * Math.sin(dLo / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(h)); };
  const piedi = m => Math.max(1, Math.round(m * 1.25 / 75)); /* minuti a piedi: 75 metri al minuto, le strade non sono in linea d'aria (+25%) */
  const hhmm = m => { m = ((Math.round(m) % 1440) + 1440) % 1440; return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); };
  const adesso = () => typeof S.opz.adesso === "function" ? S.opz.adesso() : (() => { const n = new Date(); return n.getHours() * 60 + n.getMinutes(); })();
  const ATTESA = { metro: 3, tram: 5, bus: 6 }, A_PIEDI_MAX = 260, VICINO_MAX = 600;

  /* ---------- i dati: fermate, varianti (linea + verso), luoghi (fermate con lo stesso nome vicine tra loro) ---------- */
  async function carica() { if (S.G) return S.G; if (S.inCarico) return S.inCarico;
    S.inCarico = (async () => { const r = await Promise.race([fetch(S.opz.dati, { cache: "no-cache" }), new Promise((_, no) => setTimeout(() => no(new Error("tempo scaduto")), 15000))]); if (!r.ok) throw new Error("elenco delle fermate non disponibile");
      const d = await r.json(); if (!d || !Array.isArray(d.fermate) || !Array.isArray(d.linee) || !d.percorsi) throw new Error("elenco delle fermate non valido");
      const F = {}, perF = {}, V = [], griglia = {}, cella = (la, lo) => Math.floor(la / .003) + ":" + Math.floor(lo / .004);
      d.fermate.forEach(f => { const la = f[2] / 1e5, lo = f[3] / 1e5; F[f[0]] = { c: String(f[0]), n: String(f[1] || ""), la, lo, li: f[4] || [] }; (griglia[cella(la, lo)] = griglia[cella(la, lo)] || []).push(String(f[0])); });
      d.linee.forEach((l, i) => (d.percorsi[String(i)] || []).forEach(p => { const st = [], off = []; (p[1] || []).forEach(x => { if (F[x[0]]) { st.push(String(x[0])); off.push(+x[1] || 0); } }); if (st.length < 2) return;
        const de = String(l[2] || "").toLowerCase(), quando = /notturna/.test(de) ? "notte" : /sostitutivo metro/.test(de) ? "sostm" : /scolastico|speciale|sostitutivo/.test(de) ? "speciale" : /luned.-venerd./.test(de) ? "lunven" : /^feriale\b/.test(de) ? "feriale" : ""; /* «feriale, …» in testa: solo nei giorni feriali. «corso Settembrini (feriale)/piazzale Caio Mario (festivo)» invece passa sempre, cambia solo il capolinea (10, 20, 38, 45, 50, 54, 67) */
        const vi = V.length; V.push({ lin: String(l[0]), tipo: l[1] || "bus", verso: String(p[0] || ""), st, off, quando }); st.forEach((c, q) => (perF[c] = perF[c] || []).push([vi, q])); }));
      /* i luoghi: stesso nome e a meno di 450 metri; di ognuno le linee che ci passano */
      const perNome = {}, L = []; Object.values(F).forEach(f => { if (perF[f.c]) (perNome[norm(f.n)] = perNome[norm(f.n)] || []).push(f); });
      Object.entries(perNome).forEach(([k, lista]) => { const gruppi = []; lista.forEach(f => { const g = gruppi.find(g => g.some(x => metri([x.la, x.lo], [f.la, f.lo]) < 450)); if (g) g.push(f); else gruppi.push([f]); });
        gruppi.forEach(g => { const linee = [...new Set(g.flatMap(f => (perF[f.c] || []).filter(x => !["notte", "speciale", "sostm"].includes(V[x[0]].quando)).map(x => V[x[0]].lin)))].sort((a, b) => (parseInt(a, 10) || 999) - (parseInt(b, 10) || 999) || a.localeCompare(b));
          L.push({ id: g.map(f => f.c).sort()[0], k, n: bello(g[0].n), cod: g.map(f => f.c), la: g.reduce((s, f) => s + f.la, 0) / g.length, lo: g.reduce((s, f) => s + f.lo, 0) / g.length, linee, tipi: [...new Set(g.flatMap(f => (perF[f.c] || []).map(x => V[x[0]].tipo)))] }); }); });
      const vicCache = {}, intorno = (la, lo, raggio) => { const o = [], a = Math.floor(la / .003), b = Math.floor(lo / .004), n = Math.ceil(raggio / 300);
        for (let i = a - n; i <= a + n; i++) for (let j = b - n; j <= b + n; j++) (griglia[i + ":" + j] || []).forEach(c => { const m = metri([la, lo], [F[c].la, F[c].lo]); if (m <= raggio && perF[c]) o.push([c, m]); }); return o; };
      const vicini = c => vicCache[c] || (vicCache[c] = intorno(F[c].la, F[c].lo, A_PIEDI_MAX).filter(x => x[0] !== c).map(x => [x[0], piedi(x[1]) + 1]));
      const luogoDi = {}; L.forEach(l => l.cod.forEach(c => { luogoDi[c] = l; }));
      S.G = { F, perF, V, L, vicini, intorno, v: d.v, fonte: d.fonte, d, luogoDi }; return S.G; })();
    try { return await S.inCarico; } finally { S.inCarico = null; } }

  /* ---------- cerca un luogo per nome ---------- */
  function trova(q) { const G = S.G, k = norm(q); if (!G || k.length < 2) return [];
    return G.L.map(l => ({ l, p: l.k === k ? 0 : l.k.startsWith(k) ? 1 : (" " + l.k).includes(" " + k) ? 2 : l.k.includes(k) ? 3 : 9 })).filter(x => x.p < 9)
      .sort((a, b) => a.p - b.p || b.l.linee.length - a.l.linee.length || a.l.n.localeCompare(b.l.n)).slice(0, 12).map(x => x.l); }
  const luogo = id => S.G && S.G.L.find(l => l.id === id) || null;
  /* da un luogo (o dalla posizione) alle fermate da cui si può partire o arrivare, con i minuti a piedi */
  function fermateDi(x) { const G = S.G, m = new Map(); if (!x) return m;
    if (x.qui) { G.intorno(x.la, x.lo, VICINO_MAX).forEach(([c, d]) => m.set(c, piedi(d))); return m; }
    x.cod.forEach(c => m.set(c, 0)); x.cod.forEach(c => G.vicini(c).forEach(([c2, w]) => { if (!m.has(c2) || m.get(c2) > w) m.set(c2, w); })); return m; }

  /* ---------- il calcolo: a giri, un mezzo per giro (fino a tre); in ogni giro si percorrono le linee che passano dalle fermate appena raggiunte ---------- */
  /* quali linee passano: di notte (0:45–4:45) solo le notturne, che di giorno non ci sono; mai le scolastiche e le speciali; le «feriali» non la domenica
     e nei giorni di festa, quelle «lunedì-venerdì» nemmeno il sabato; la metro solo quando è aperta (opz.orarioMetro), e quando è chiusa il suo bus sostitutivo M1S. */
  const passa = (v, g) => v.tipo === "metro" ? g.metro : v.quando === "sostm" ? g.m1s : v.quando === "notte" ? g.notte : g.notte ? false : v.quando === "speciale" ? false : v.quando === "feriale" ? g.gs !== 0 : v.quando === "lunven" ? g.gs !== 0 && g.gs !== 6 : true;
  function giornoDi(parto) { const d = new Date(), m = ((Math.round(parto) % 1440) + 1440) % 1440; d.setHours(12, 0, 0, 0); if (parto >= 1440) d.setDate(d.getDate() + 1);
    const ieri = new Date(d); ieri.setDate(d.getDate() - 1); let festa = false; try { festa = typeof S.opz.festivo === "function" && !!S.opz.festivo(d) && d.getDay() !== 0; } catch (e) {}
    const g = { gs: festa ? 0 : d.getDay(), festa, notte: m >= 45 && m < 285, metro: true, m1s: false, sera: m >= 1260 || m < 45, presto: m >= 285 && m < 360 };
    try { if (typeof S.opz.orarioMetro === "function") { const oO = S.opz.orarioMetro(d), oI = S.opz.orarioMetro(ieri), C = 25; /* l'ultimo treno ci mette fino a 25 minuti dal capolinea a metà linea */
        g.metro = m + 1440 <= oI.ultima + C || (m >= oO.apre && m <= oO.ultima + C);
        g.m1s = !g.metro && ((oO.ultima < 1440 && m > oO.ultima && m <= 1440) || (oI.ultima < 1440 && m <= 30) || (oO.apre > 330 && m >= 330 && m < oO.apre)); } } catch (e) {}
    return g; }
  function instrada(O, D, vietate, giorno, quanti) { const G = S.G, INF = 1e9, meglio = new Map(), giri = [new Map()]; let marcate = new Set();
    O.forEach((w, c) => { giri[0].set(c, { t: w }); meglio.set(c, w); marcate.add(c); });
    for (let k = 1; k <= (quanti || 3) && marcate.size; k++) { const cur = new Map(), prima = giri[k - 1], daFare = new Map();
      marcate.forEach(c => (G.perF[c] || []).forEach(([vi, q]) => { if ((vietate && vietate.has(G.V[vi].lin)) || !passa(G.V[vi], giorno)) return; if (!daFare.has(vi) || q < daFare.get(vi)) daFare.set(vi, q); }));
      const nuove = new Set();
      daFare.forEach((q0, vi) => { const v = G.V[vi], att = ATTESA[v.tipo] || 6; let tb = INF, sal = -1;
        for (let q = q0; q < v.st.length; q++) { const c = v.st[q];
          if (sal >= 0) { const t = tb + v.off[q]; if (t < (meglio.has(c) ? meglio.get(c) : INF) - .01) { meglio.set(c, t); cur.set(c, { t, vi, sal, sc: q }); nuove.add(c); } }
          const p = prima.get(c); if (p) { const x = p.t + (k === 1 ? Math.min(att, 4) : att) - v.off[q]; if (x < tb - .01) { tb = x; sal = q; } } } });
      /* a piedi fino alle fermate vicine (una volta sola, partendo da dove si è scesi) */
      [...nuove].map(c => [c, cur.get(c)]).forEach(([c, lab]) => G.vicini(c).forEach(([c2, w]) => { const t = lab.t + w; if (t < (meglio.has(c2) ? meglio.get(c2) : INF) - .01) { meglio.set(c2, t); cur.set(c2, { t, apiedi: c, w, da: lab }); nuove.add(c2); } }));
      giri.push(cur); marcate = nuove; }
    /* per ogni numero di mezzi, l'arrivo migliore; poi si ricostruisce il cammino all'indietro */
    const fuori = []; for (let k = 1; k < giri.length; k++) { let top = null; D.forEach((w, c) => { const l = giri[k].get(c), costo = l ? l.t + w + (w ? 1.5 : 0) : 0; if (l && (!top || costo < top.costo)) top = { t: l.t + w, c, w, costo }; }); if (top) fuori.push(Object.assign(top, { k })); } /* a parità, meglio scendere proprio alla fermata scelta che a quella prima e fare due passi */
    return fuori.map(x => { const passi = []; let k = x.k, c = x.c, lab = giri[k].get(c); if (x.w) passi.unshift({ piedi: x.w, fine: true });
      while (k > 0 && lab) { if (lab.apiedi != null) { passi.unshift({ piedi: lab.w, a: c }); c = lab.apiedi; lab = lab.da; continue; }
        passi.unshift({ vi: lab.vi, sal: lab.sal, sc: lab.sc }); c = G.V[lab.vi].st[lab.sal]; k--; lab = giri[k].get(c); }
      if (!lab) return null; if (lab.t > 0) passi.unshift({ piedi: lab.t, a: c, inizio: true });
      return { min: x.t, mezzi: x.k, passi, linee: passi.filter(p => p.vi != null).map(p => G.V[p.vi].lin) }; }).filter(Boolean); }
  /* le proposte: la più veloce, quella con meno cambi, le alternative che non usano la prima linea delle altre; a piedi se è vicino (fino a 2 km in linea d'aria);
     con quattro mezzi solo se con tre non si arriva */
  function proposte(da, a, parto) { const O = fermateDi(da), D = fermateDi(a), g = giornoDi(parto == null ? adesso() : parto); if (!O.size || !D.size) return [];
    let tutte = instrada(O, D, null, g); if (!tutte.length) tutte = instrada(O, D, null, g, 4);
    const prime = new Set(); for (let giro = 0; giro < 2 && tutte.length; giro++) { const top = tutte.slice().sort((x, y) => x.min - y.min)[0]; if (!top.linee[0] || prime.has(top.linee[0])) break; prime.add(top.linee[0]); tutte = tutte.concat(instrada(O, D, prime, g)); }
    const viste = new Set(), buone = []; tutte.sort((x, y) => x.min - y.min).forEach(p => { const k = p.linee.join(">"); if (viste.has(k)) return; viste.add(k); buone.push(p); });
    const top = buone[0], out = top ? buone.filter(p => p.min <= top.min * 1.6 + 12 && !buone.some(q => q !== p && q.min <= p.min && q.mezzi < p.mezzi && q.linee.every(l => p.linee.includes(l)))).slice(0, 4) : [];
    const m = metri([da.la, da.lo], [a.la, a.lo]); if (m <= 2000 || (top && piedi(m) <= top.min)) { const w = piedi(m); out.push({ min: w, mezzi: 0, passi: [{ piedi: w, fine: true, solo: true, metri: Math.round(m * 1.25 / 50) * 50 }], linee: [] }); out.sort((x, y) => x.min - y.min); }
    return out; }

  /* ---------- gli orari: stimati (attese medie) oppure veri, chiesti a GTT fermata per fermata ---------- */
  async function conOrari(p, parto, veri) { const G = S.G, righe = []; let t = parto, primo = true;
    for (const x of p.passi) { if (x.piedi != null) { righe.push({ piedi: x.piedi, da: t, a: t + x.piedi, verso: x.a ? G.F[x.a] : null, fine: !!x.fine, inizio: !!x.inizio, solo: !!x.solo, metri: x.metri }); t += x.piedi; continue; }
      const v = G.V[x.vi], sal = v.st[x.sal], dur = v.off[x.sc] - v.off[x.sal]; let dep = null, rt = false, altri = [], letto = false, zitta = false;
      if (veri) { try { let lista = null;
          /* la stazione della metro ha una palina sola per i due sensi: si chiedono i treni del senso giusto */
          if (v.tipo === "metro" && typeof S.opz.orariMetro === "function") lista = ((await S.opz.orariMetro(sal, /BENGASI/i.test(v.verso) ? "BENGASI" : "FERMI")) || []).map(m => ({ m, rt: false }));
          else if (typeof S.opz.orari === "function") lista = ((await S.opz.orari(sal)) || []).filter(e => e && nl(e.l) === nl(v.lin));
          if (lista) { zitta = !lista.length; lista = lista.filter(e => e.m >= t - .5).sort((a, b) => a.m - b.m); if (lista.length) { dep = lista[0].m; rt = !!lista[0].rt; altri = lista.slice(1, 4).map(e => e.m); letto = true; } } } catch (e) {} }
      if (!letto) dep = t + (primo ? Math.min(ATTESA[v.tipo] || 6, 4) : ATTESA[v.tipo] || 6);
      righe.push({ v, vi: x.vi, sal: x.sal, sc: x.sc, attesa: dep - t, dep, arr: dep + dur, rt, altri, stimato: !letto, zitta, primo }); t = dep + dur; primo = false; }
    const mezzi = righe.filter(r => r.v); return { righe, parto, arrivo: t, veri: mezzi.length > 0 && mezzi.every(r => !r.stimato), qualche: mezzi.some(r => !r.stimato), chiesti: !!veri, letti: veri ? hhmm(adesso()) : "" }; }

  /* ---------- la pagina ---------- */
  const CSS = `.pc .pc-campo{display:flex;align-items:center;gap:10px;width:100%;min-height:52px;padding:8px 12px;border-radius:12px;background:transparent;box-shadow:inset 0 0 0 1.5px var(--fm-line);color:var(--fm-ink);text-align:left;font-size:16px;font-weight:600}
.pc .pc-campo small{display:block;font-size:12px;font-weight:500;color:var(--fm-mut)}.pc .pc-campo .e{font-size:22px;flex:none}.pc .pc-campo.vuoto{color:var(--fm-mut);font-weight:500}.pc .pc-campo[aria-expanded=true]{box-shadow:inset 0 0 0 2px var(--c)}
.pc .pc-due{display:grid;grid-template-columns:1fr 48px;gap:8px;align-items:center}.pc .pc-due .campi{display:grid;gap:8px}.pc .pc-gira{width:48px;height:48px;border-radius:50%;padding:0;font-size:20px;background:transparent;box-shadow:inset 0 0 0 1.5px var(--fm-line);color:var(--fm-ink)}
.pc .pc-ris{display:grid;gap:6px;margin-top:8px}.pc .pc-ris button{display:block;width:100%;min-height:48px;padding:8px 12px;border-radius:11px;background:transparent;box-shadow:inset 0 0 0 1px var(--fm-line);color:var(--fm-ink);text-align:left;font-size:15px;font-weight:600}.pc .pc-ris small{display:block;font-size:12.5px;font-weight:500;color:var(--fm-mut)}
.pc .pc-ris button.vicino{box-shadow:inset 0 0 0 2px var(--a,#0a84ff);background:color-mix(in srgb,var(--a,#0a84ff) 9%,transparent)}.pc .pc-ris button.pc-alt{min-height:40px;font-size:14px;font-weight:600;color:var(--fm-mut);box-shadow:none;text-align:center}
.pc .pc-via{padding:8px 10px;border-radius:11px;background:color-mix(in srgb,var(--a,#0a84ff) 10%,transparent)}.pc .pc-vt{margin:0;font-size:15px;line-height:1.3}.pc .pc-vt span{display:block;font-size:12.5px;color:var(--fm-mut)}.pc .pc-vn{margin:5px 0 0;font-size:13px;line-height:1.35}
.pc .pc-vt2{margin:6px 2px 0;font-size:12.5px;font-weight:700;color:var(--fm-mut);text-transform:uppercase;letter-spacing:.4px}
.pc .pc-campo .tx{flex:1;min-width:0}.pc .pc-campo .cb{flex:none;font:600 12.5px -apple-system,system-ui,sans-serif;font-style:normal;color:var(--a,#0a84ff)}
.pc .pc-nuovo{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;min-height:46px;margin-top:10px;font-weight:700}.pc .pc-nuovo small{font-weight:500;font-size:12.5px;opacity:.75}
.pc .pc-quando{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0 0}.pc .pc-quando input{flex:1 1 110px;width:auto;min-width:0}.pc .pc-quando .mini{flex:none}
.pc .pc-opz{display:block;width:100%;padding:11px 12px;margin:0 0 8px;border-radius:14px;background:var(--fm-card,#fff);box-shadow:inset 0 0 0 1.5px var(--fm-line);color:var(--fm-ink);text-align:left}.pc .pc-opz[aria-pressed=true]{box-shadow:inset 0 0 0 2.5px var(--c)}
.pc .pc-opz .su{display:flex;justify-content:space-between;align-items:baseline;gap:8px}.pc .pc-opz .su b{font:800 22px/1.1 -apple-system,system-ui,sans-serif}.pc .pc-opz .su span{font-size:13px;color:var(--fm-mut);font-weight:600;text-align:right}
.pc .pc-fila{display:flex;flex-wrap:wrap;align-items:center;gap:5px;margin-top:7px;font-size:13px;color:var(--fm-mut)}.pc .pc-l{display:inline-flex;align-items:center;gap:4px;min-width:38px;height:28px;padding:0 8px;border-radius:8px;background:var(--c);color:#fff;font:800 15px/1 -apple-system,system-ui,sans-serif}.pc .pc-l.metro{background:#c0392b}.pc .pc-l.tram{background:#2e7d32}.pc .pc-l.bus{background:#1565c0}
.pc .pc-tratto{padding:12px 0;border-top:1px solid var(--fm-line)}.pc .pc-tratto:first-of-type{border-top:0}.pc .pc-tratto h4{display:flex;align-items:center;gap:8px;margin:0 0 4px;font-size:16px}.pc .pc-tratto p{margin:0 0 4px;font-size:14px;line-height:1.4}
.pc .pc-cambio{display:flex;gap:10px;align-items:center;padding:10px 12px;margin:2px 0;border-radius:12px;background:rgba(127,127,127,.12);font-size:14px;line-height:1.35}.pc .pc-cambio .e{font-size:22px;flex:none}
.pc .pc-tot{display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin:0 0 8px}.pc .pc-tot b{font:800 24px/1.1 -apple-system,system-ui,sans-serif}.pc .pc-tot span{font-size:13.5px;color:var(--fm-mut);font-weight:600;text-align:right}
.pc .pc-avv{color:#9a4b00;font-weight:600;font-size:13.5px}:root[data-tema=scuro] .pc .pc-avv{color:#ffb86b}.pc .pc-dopo{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:4px 0;font-size:13px}.pc .pc-dopo button{min-height:44px;min-width:64px}.pc .pc-quando .mini{min-height:44px}
.pc .pc-nota{font-size:12.5px;color:var(--fm-mut);line-height:1.4;margin:8px 0 0}.pc details summary{font-size:14px;font-weight:700;min-height:36px;display:flex;align-items:center;cursor:pointer}`;
  function stile() { if (document.getElementById("pc-css")) return; const s = document.createElement("style"); s.id = "pc-css"; s.textContent = CSS; document.head.appendChild(s); }
  const etiLuogo = x => !x ? "" : x.qui ? "Dove sono adesso" : x.n;
  const sottoLuogo = x => !x ? "" : x.qui ? "le fermate entro " + VICINO_MAX + " metri" : (x.tipi.map(t => ICO[t] || "🚌").join("") + " " + x.linee.slice(0, 9).join(" · ") + (x.linee.length > 9 ? " …" : ""));
  const salva = () => { jset("pc-da", S.da && !S.da.qui ? S.da.id : S.da ? "qui" : ""); jset("pc-a", S.a ? S.a.id : ""); };
  function ricorda(x) { if (!x || x.qui) return; const r = jget("pc-recenti", []).filter(id => id !== x.id); r.unshift(x.id); jset("pc-recenti", r.slice(0, 6)); }
  const recenti = () => (Array.isArray(jget("pc-recenti", [])) ? jget("pc-recenti", []) : []).map(luogo).filter(Boolean);
  const partoMin = () => { if (!S.quando) return adesso(); const p = S.quando.split(":").map(Number), v = p[0] * 60 + p[1]; return v < adesso() - 5 ? v + 1440 : v; };
  const pillola = v => `<span class="pc-l ${esc(v.tipo)}">${ICO[v.tipo] || "🚌"} ${esc(v.lin === "M1" ? "M" : v.lin)}</span>`;
  const filaHtml = p => p.passi.map(x => x.piedi != null ? (x.piedi >= 2 ? `<span>🚶 ${Math.round(x.piedi)}′</span>` : "") : pillola(S.G.V[x.vi])).filter(Boolean).join("<span>›</span>");
  function dettagli(p, o) { const G = S.G, viaggio = S.opz.viaggio, mezzi = o.righe.filter(r => r.v), g = giornoDi(o.parto);
    if (!mezzi.length) { const r = o.righe[0]; return `<div class="pc-tot"><b>${hhmm(o.parto)} → ${hhmm(o.arrivo)}</b><span>${Math.round(r.piedi)} min a piedi</span></div><div class="pc-cambio"><span class="e" aria-hidden="true">🚶</span><span><b>A piedi</b> da ${esc(etiLuogo(S.da))} a ${esc(etiLuogo(S.a))}: circa ${Math.round(r.piedi)} minuti${r.metri ? ", più o meno " + (r.metri >= 1000 ? (r.metri / 1000).toFixed(1).replace(".", ",") + " km" : r.metri + " metri") : ""}.</span></div><p class="pc-nota">Stima dalla distanza tra le fermate: la strada vera può essere un po' più lunga.</p>`; }
    let avv = ""; try { if (typeof S.opz.avvisi === "function") avv = S.opz.avvisi([...new Set(mezzi.map(r => r.v.lin))]) || ""; } catch (e) {}
    let h = avv + `<div class="pc-tot"><b>${hhmm(o.parto)} → ${hhmm(o.arrivo)}</b><span>${Math.round(o.arrivo - o.parto)} min · ${mezzi.length === 1 ? "diretto" : (mezzi.length - 1) + (mezzi.length === 2 ? " cambio" : " cambi")}</span></div>`;
    o.righe.forEach((r, i) => {
      if (r.piedi != null) { if (r.piedi < 1.5 && !r.fine && !r.inizio) return; h += `<div class="pc-cambio"><span class="e" aria-hidden="true">🚶</span><span>${r.inizio ? `A piedi fino alla fermata <b>${esc(bello(r.verso.n))}</b>` : r.fine ? "A piedi fino all'arrivo" : `<b>Cambio</b>: a piedi fino alla fermata <b>${esc(bello(r.verso.n))}</b> (palina ${esc(r.verso.c)})`} · circa ${Math.round(r.piedi)} min</span></div>`; return; }
      const v = r.v, st = v.st.slice(r.sal, r.sc + 1), off = st.map((c, k) => v.off[r.sal + k] - v.off[r.sal]), prec = o.righe.slice(0, i).filter(x => x.v).pop(), stessaFermata = prec && !(o.righe[i - 1] && o.righe[i - 1].piedi >= 1.5);
      if (stessaFermata) h += `<div class="pc-cambio"><span class="e" aria-hidden="true">🔁</span><span><b>Cambio</b> alla stessa fermata${prec.v.lin === v.lin ? ": si riprende la stessa linea, su un'altra corsa" : ""}</span></div>`;
      h += `<div class="pc-tratto"><h4>${pillola(v)} verso ${esc(bello(v.verso))}</h4><p>Sali a <b>${esc(bello(G.F[st[0]].n))}</b> (palina ${esc(st[0])}) alle <b>${hhmm(r.dep)}</b>${r.stimato ? " circa" : r.rt ? ' <i class="rt">● reale</i>' : " (orario GTT)"}${r.attesa >= 1 ? ` · ${prec ? "attesa" : "tra"} ${Math.round(r.attesa)} min` : ""}</p><p>Scendi a <b>${esc(bello(G.F[st[st.length - 1]].n))}</b> alle <b>${hhmm(r.arr)}</b> · ${st.length - 1} ${st.length === 2 ? "fermata" : "fermate"}, ${Math.round(r.arr - r.dep)} min</p>
        ${r.zitta ? `<p class="pc-avv">⚠️ GTT adesso non dà passaggi della linea ${esc(v.lin)} a questa fermata: forse a quest'ora non passa. Guarda un altro percorso.</p>` : ""}${r.altri.length ? (r.primo ? `<div class="pc-dopo"><span class="mut">Parti dopo:</span>${r.altri.map(m => `<button type="button" class="mini alt" data-pc="dopo" data-m="${Math.round(m)}">${hhmm(m)}</button>`).join("")}</div>` : `<p class="mut" style="font-size:13px">Passaggi dopo: ${r.altri.map(hhmm).join(" · ")}</p>`) : ""}
        <details><summary>Tutte le fermate</summary>${typeof viaggio === "function" ? viaggio({ ico: ICO[v.tipo] || "🚌", nomi: st.map(c => bello(G.F[c].n)), off, dep: r.dep, verso: "linea " + v.lin }) : st.map((c, k) => `<p>${hhmm(r.dep + off[k])} ${esc(bello(G.F[c].n))}</p>`).join("")}</details></div>`; });
    return h + (g.notte ? `<p class="pc-nota" style="font-weight:600">🌙 Linee notturne: passano solo nelle notti di venerdì, sabato e prefestivi.</p>` : g.sera || g.presto ? `<p class="pc-nota" style="font-weight:600">🌙 ${g.sera ? "La sera tardi" : "La mattina presto"} molte linee passano di rado o non ci sono: chiedi gli orari veri prima di muoverti.</p>` : "") +
      `<p class="pc-nota">${o.veri ? `Partenze lette da GTT alle ${o.letti}; i tempi tra le fermate sono quelli dell'orario.` : o.qualche ? `Dove c'è scritto «circa» GTT non ha dato l'orario (lettura delle ${o.letti}): è una stima.` : o.chiesti ? "GTT non ha dato orari: restano le stime. Riprova tra poco." : "Orari stimati (attese medie): per quelli veri tocca «Orari veri adesso» quando stai per partire."} Con gli scioperi le linee possono cambiare: controlla sempre la palina.</p>`; }

  /* ---------- per vie e corsi (FM.vie, nel motore): «corso Francia», «via Nizza 230». Di una via le fermate in ordine, ognuna col numero o l'incrocio ---------- */
  const vieApi = () => window.FM && FM.vie && S.G && S.G.d && Array.isArray(S.G.d.vie) ? FM.vie : null;
  function luoghiLungo(via, civ) { const A = vieApi(), G = S.G, out = [], per = new Map(); if (!A) return out;
    const vc = A.versoIlCivico(G.d, via, civ), vicine = new Set((vc.length === 1 && Math.abs(vc[0].civ - civ) > 60 ? [] : vc).map(x => x.f[0])); /* un solo numero noto e lontano: niente stella */
    A.lungo(G.d, via).forEach(x => { const l = G.luogoDi[x.f[0]]; if (!l) return; let r = per.get(l.id); if (!r) { r = { l, eti: [], vicino: false }; per.set(l.id, r); out.push(r); }
      const e = x.civ ? "n. " + x.civ : x.inc ? (x.su ? "su " + x.inc : "incrocio " + x.inc) : ""; if (e && !r.eti.includes(e) && r.eti.length < 2) r.eti.push(e); if (vicine.has(x.f[0])) r.vicino = true; });
    return out; }
  const tipoVia = v => /^(corso|viale|largo|lungo|piazzale|ponte|vicolo|rondo)/.test(v.tipo) ? "il " + v.n.split(" ")[0] : /^(piazz|galleria)/.test(v.tipo) ? "la " + v.n.split(" ")[0] : /^strada/.test(v.tipo) ? "la strada" : "la via";
  const rigaLuogo = (l, sopra, stella) => `<button type="button" data-pc="luogo" data-id="${esc(l.id)}"${stella ? ' class="vicino"' : ""}>${stella ? "⭐ " : ""}${esc(l.n)}<small>${sopra ? "📍 " + esc(sopra) + " · " : ""}${esc(sottoLuogo(l))}</small></button>`;
  function viaHtml(x, altre) { const A = vieApi(), v = x.via, L = luoghiLungo(v, x.civ), vic = x.civ ? A.versoIlCivico(S.G.d, v, x.civ) : [];
    const nota = !x.civ ? "" : vic.length === 2 ? `Il n. ${x.civ} è tra <b>${esc(bello(vic[0].f[1]))}</b> (n. ${vic[0].civ}) e <b>${esc(bello(vic[1].f[1]))}</b> (n. ${vic[1].civ}): sono in cima, con ⭐.`
      : vic.length === 1 && Math.abs(vic[0].civ - x.civ) <= 60 ? `Il numero più vicino al ${x.civ} che conosco è il <b>${vic[0].civ}</b> (${esc(bello(vic[0].f[1]))}, in cima con ⭐).`
      : vic.length === 1 ? `Di ${esc(tipoVia(v))} conosco solo il n. ${vic[0].civ} (${esc(bello(vic[0].f[1]))}), lontano dal ${x.civ}: scegli la fermata dall'elenco, è in ordine.` : `Di ${esc(tipoVia(v))} non conosco i numeri civici: scegli la fermata dall'elenco, è in ordine.`;
    return `<div class="pc-via" data-via="${v.i}"><p class="pc-vt">🛣️ <b>${esc(v.n)}</b>${v.com ? " · " + esc(v.com) : ""}<span>${L.length} ${L.length === 1 ? "fermata" : "fermate, in ordine lungo " + esc(tipoVia(v))}</span></p>${nota ? `<p class="pc-vn">${nota}</p>` : ""}</div>`
      + L.filter(r => r.vicino).concat(L.filter(r => !r.vicino)).map(r => rigaLuogo(r.l, r.eti.join(" · "), r.vicino)).join("") + (altre ? `<button type="button" class="pc-alt" data-pc="vie">‹ Le altre vie con questo nome</button>` : ""); }
  const risHtml = () => { const q = S.cerca.trim(), A = q.length >= 2 ? vieApi() : null, Q = A ? A.leggi(q) : null, vv = A ? A.cerca(S.G.d, q, 5) : [];
    const perVia = !!(Q && (Q.tipo || Q.civ)), senza = perVia ? Q.par.join(" ") : q; let ris = q.length >= 2 ? trova(senza) : recenti(); if (perVia && !ris.length && !vv.length) ris = trova(q);
    const aperta = vv.find(x => x.via.i === S.viaI) || (vv.length === 1 ? vv[0] : null);
    const vie = aperta ? viaHtml(aperta, vv.length > 1) : vv.map(x => `<button type="button" data-pc="via" data-i="${x.via.i}">🛣️ ${esc(x.via.n)}<small>${esc(x.via.com || "Torino")} · ${luoghiLungo(x.via, 0).length} fermate lungo ${esc(tipoVia(x.via))}${x.civ ? " · cerco il n. " + x.civ : ""}</small></button>`).join("");
    const nomi = ris.length ? (vie ? `<p class="pc-vt2">Fermate che si chiamano così</p>` : "") + ris.map(l => rigaLuogo(l, "", false)).join("") : "";
    return `${S.campo === "da" ? `<button type="button" data-pc="qui">📍 Dove sono adesso<small>${S.posErr ? esc(S.posErr) : "usa la posizione: resta su questo telefono"}</small></button>` : ""}${perVia || aperta ? vie + nomi : nomi + vie}${q.length >= 2 && !ris.length && !vie ? `<p class="mut" style="margin:4px 0">Nessuna fermata e nessuna via con questo nome. Prova con il nome scritto sulla palina, oppure con la via accanto.</p>` : !q && ris.length ? `<p class="mut" style="margin:2px 0;font-size:12.5px">Le ultime scelte. Scrivi una fermata, una via o un corso per cercarne altre.</p>` : !q ? `<p class="mut" style="margin:2px 0;font-size:12.5px">Scrivi il nome della fermata (è quello sulla palina) oppure una via o un corso, anche con il numero: «corso Francia», «via Nizza 230».</p>` : ""}`; };
  function disegna() { const el = S.el; if (!el || !el.isConnected) return; const G = S.G;
    if (!G) { el.innerHTML = `<div class="pc"><div class="card"><h3>🧭 Da dove a dove</h3><p class="mut">${S.err ? esc(S.err) + `</p><button type="button" class="w" data-pc="riprova">Riprova` : "Preparo le fermate…"}</p></div></div>`; return; }
    const campo = (k, x, e, vuoto) => `<button type="button" class="pc-campo${x ? "" : " vuoto"}" data-pc="campo" data-k="${k}" aria-expanded="${S.campo === k}"><span class="e" aria-hidden="true">${e}</span><span class="tx">${x ? esc(etiLuogo(x)) + `<small>${esc(sottoLuogo(x))}</small>` : vuoto}</span>${x && S.campo !== k ? `<em class="cb" aria-hidden="true">cambia</em>` : ""}</button>`;
    const g = giornoDi(partoMin());
    let h = `<div class="pc"><div class="card" id="pcScelta"><h3>🧭 Da dove a dove</h3><div class="pc-due"><div class="campi">${campo("da", S.da, "🟢", "Partenza: scegli la fermata")}${campo("a", S.a, "🏁", "Arrivo: scegli la fermata")}</div><button type="button" class="pc-gira" data-pc="gira" aria-label="Scambia partenza e arrivo">⇅</button></div>`;
    if (S.campo) h += `<div style="margin-top:10px"><input id="pcCerca" maxlength="40" autocomplete="off" autocorrect="off" spellcheck="false" autocapitalize="characters" enterkeyhint="search" placeholder="${S.campo === "da" ? "Da dove parti? Fermata, via o corso" : "Dove vai? Fermata, via o corso"}" value="${esc(S.cerca)}" aria-label="${S.campo === "da" ? "Cerca la fermata o la via di partenza" : "Cerca la fermata o la via di arrivo"}"><div class="pc-ris" id="pcRis" aria-live="polite">${risHtml()}</div></div>`;
    /* senza un'ora scelta il campo mostra l'ora di adesso (vuoto, su iPhone resta un riquadro bianco); «Nuovo percorso» svuota partenza e arrivo, che altrimenti restano in memoria anche chiudendo l'app */
    else h += `<div class="pc-quando"><span class="mut">Parto</span><input type="time" id="pcQuando" value="${esc(S.quando || hhmm(partoMin()))}" aria-label="Ora di partenza"><button type="button" class="mini ${S.quando ? "alt" : ""}" data-pc="ora" aria-pressed="${!S.quando}">Adesso</button></div>` +
      (S.da || S.a ? `<button type="button" class="pc-nuovo alt" data-pc="nuovo">＋ Nuovo percorso<small>cambia partenza e arrivo</small></button>` : "");
    h += `</div>`;
    if (!S.campo && S.da && S.a) { let sopra = ""; try { if (typeof S.opz.avvisi === "function") sopra = S.opz.avvisi([]) || ""; } catch (e) {} /* gli scioperi valgono per tutti i percorsi */
      const note = (g.festa ? `<p class="pc-nota" style="margin:0 2px 8px;font-weight:600">🎉 Giorno di festa: valgono gli orari festivi (le linee «feriali» non passano).</p>` : "") + (!g.metro && !g.notte ? `<p class="pc-nota" style="margin:0 2px 8px;font-weight:600">🚇 A quest'ora la metro è chiusa${g.m1s ? ": al suo posto c'è il bus M1S" : ""}.</p>` : "");
      if (S.calcolo) h += `<div class="card"><p class="mut">Cerco il percorso…</p></div>`;
      else if (S.ris && !S.ris.length) h += sopra + note + `<div class="card"><p>${g.notte ? "A quest'ora passano solo le linee notturne (venerdì, sabato e prefestivi) e tra queste due fermate non trovo un percorso." : "Non trovo un percorso tra queste due fermate, nemmeno con quattro mezzi. Prova con una fermata vicina."}</p></div>`;
      else if (S.ris) { const p = S.ris[S.scelto] || S.ris[0], soloPiedi = !p.mezzi;
        h += sopra + note + `<div id="pcOpz"><p class="q" style="margin:4px 2px 8px">${S.ris.length === 1 ? "Il percorso" : "Scegli il percorso"}</p>${S.ris.map((x, i) => { const primoMezzo = S.ris.findIndex(y => y.mezzi) === i && S.ris.filter(y => y.mezzi).length > 1; return `<button type="button" class="pc-opz" data-pc="opz" data-i="${i}" aria-pressed="${i === S.scelto}"><span class="su"><b>${Math.round(x.min)} min</b><span>${!x.mezzi ? "a piedi" : (x.mezzi === 1 ? "diretto" : (x.mezzi - 1) + (x.mezzi === 2 ? " cambio" : " cambi")) + (primoMezzo ? " · il più veloce" : "")}</span></span><span class="pc-fila">${!x.mezzi ? `<span>🚶 senza mezzi${x.passi[0].metri ? " · circa " + (x.passi[0].metri >= 1000 ? (x.passi[0].metri / 1000).toFixed(1).replace(".", ",") + " km" : x.passi[0].metri + " m") : ""}</span>` : filaHtml(x)}</span></button>`; }).join("")}</div>
          <div class="card" id="pcDett"><h3>Il percorso, passo per passo</h3>${soloPiedi ? "" : `<button type="button" class="w" data-pc="orari"${S.chiedo ? " disabled" : ""}>${S.chiedo ? "Chiedo gli orari a GTT…" : S.quando && Math.abs(partoMin() - adesso()) > 50 ? "🔄 Orari veri (solo a ridosso della partenza)" : "🔄 Orari veri adesso"}</button>`}<div style="margin-top:12px">${S.orari ? dettagli(p, S.orari) : ""}</div></div>`; } }
    h += `<p class="mut" style="font-size:12px">Percorsi calcolati su questo telefono dai dati aperti GTFS di GTT S.p.A. – Gruppo Torinese Trasporti (<a href="https://www.gtt.to.it" style="color:inherit">gtt.to.it</a>)${G.v ? ", aggiornati al " + esc(String(G.v).split("-").reverse().join("/")) : ""}. Partenza e arrivo restano su questo telefono.</p></div>`;
    el.innerHTML = h; try { if (typeof S.opz.cambiato === "function") S.opz.cambiato(); } catch (e) {} }
  const fuoco = () => { const x = S.el && S.el.querySelector("#pcCerca"); if (x) { try { x.focus({ preventScroll: true }); } catch (e) {} } };
  const mostra = sel => { const x = S.el && S.el.querySelector(sel); if (x && x.scrollIntoView) { try { x.scrollIntoView({ block: "start", behavior: "smooth" }); } catch (e) {} } };

  /* ogni cambio (nuovo calcolo, altra proposta) apre un «giro»: gli orari che arrivano dopo valgono solo per il loro giro.
     Prima, con GTT lento, i passi di un percorso finivano sotto un altro (arrivo cambiato o altra proposta toccata nell'attesa) */
  let giro = 0;
  async function calcola(porta) { const g = ++giro; S.ris = null; S.orari = null; S.scelto = 0; if (!S.G || !S.da || !S.a) { disegna(); return; } S.calcolo = true; disegna();
    await new Promise(r => setTimeout(r, 20)); try { S.ris = proposte(S.da, S.a, partoMin()); } catch (e) { S.ris = []; } S.calcolo = false;
    if (S.ris.length) { S.scelto = Math.max(0, S.ris.findIndex(p => p.mezzi)); /* si apre sul primo percorso con i mezzi; «a piedi» resta tra le proposte */ const o = await conOrari(S.ris[S.scelto], partoMin(), false); if (g !== giro) return; S.orari = o; } if (g !== giro) return; disegna(); if (porta) { mostra("#pcOpz"); suonoDi(S.ris[S.scelto]); } }
  /* il suono del primo mezzo del percorso scelto: tram, bus o metro */
  const suonoDi = p => { try { const x = p && p.passi.find(y => y.vi != null); if (x && typeof S.opz.suono === "function") S.opz.suono(S.G.V[x.vi].tipo); } catch (e) {} };
  async function scegli(i) { const g = ++giro; S.scelto = i; S.orari = null; const o = await conOrari(S.ris[i], partoMin(), false); if (g !== giro) return; S.orari = o; disegna(); suonoDi(S.ris[i]); }
  async function orariVeri() { if (S.chiedo || !S.ris || !S.ris[S.scelto] || !S.ris[S.scelto].mezzi) return; const g = giro; S.chiedo = true; disegna();
    try { const rin = typeof S.opz.rinfresca === "function" ? Promise.resolve().then(() => S.opz.rinfresca()).catch(() => {}) : null; /* insieme agli orari si rileggono gli avvisi GTT (scioperi, deviazioni) */
      const o = await conOrari(S.ris[S.scelto], partoMin(), true); if (g === giro) S.orari = o; if (rin) await Promise.race([rin, new Promise(r => setTimeout(r, 4000))]); } finally { S.chiedo = false; disegna(); } }
  function posizione() { return new Promise((ok, no) => { if (!navigator.geolocation) return no(new Error("questo telefono non dà la posizione")); navigator.geolocation.getCurrentPosition(p => ok([p.coords.latitude, p.coords.longitude]), e => no(new Error(e && e.code === 1 ? "posizione non permessa: scegli una fermata" : "posizione non trovata: scegli una fermata")), { enableHighAccuracy: true, timeout: 12000, maximumAge: 60000 }); }); }

  function pagina(el, opz) { stile(); S.el = el; S.opz = opz || {};
    if (!el.dataset.pc) { el.dataset.pc = "1";
      el.addEventListener("click", async e => { const b = e.target.closest("[data-pc]"); if (!b || b === el) return; const a = b.dataset.pc;
        if (a === "riprova") { S.err = ""; disegna(); avvia(); return; }
        if (a === "campo") { S.campo = S.campo === b.dataset.k ? "" : b.dataset.k; S.cerca = ""; S.posErr = ""; S.viaI = null; disegna(); if (S.campo) fuoco(); return; }
        if (a === "via" || a === "vie") { S.viaI = a === "via" ? +b.dataset.i : null; const r = el.querySelector("#pcRis"); if (r) r.innerHTML = risHtml(); fuoco(); return; }
        if (a === "luogo") { const l = luogo(b.dataset.id); if (!l) return; S[S.campo === "a" ? "a" : "da"] = l; ricorda(l); const era = S.campo; S.campo = era === "da" && !S.a ? "a" : ""; S.cerca = ""; S.viaI = null; salva(); if (S.campo) { disegna(); fuoco(); } else calcola(true); return; }
        if (a === "qui") { const sm = b.querySelector("small"); if (sm) sm.textContent = "cerco dove sei…"; try { const p = await posizione(); if (!S.G.intorno(p[0], p[1], VICINO_MAX).length) throw new Error("nessuna fermata GTT entro " + VICINO_MAX + " metri"); S.da = { qui: true, la: p[0], lo: p[1] }; S.campo = S.a ? "" : "a"; S.posErr = ""; S.cerca = ""; salva(); if (S.campo) { disegna(); fuoco(); } else calcola(true); } catch (err) { S.posErr = err.message; const r = el.querySelector("#pcRis"); if (r) r.innerHTML = risHtml(); else disegna(); } return; }
        if (a === "gira") { if (!S.da && !S.a) return; if (S.da && S.da.qui) { S.posErr = ""; return; } const t = S.da; S.da = S.a; S.a = t; S.campo = ""; salva(); calcola(); return; }
        if (a === "nuovo") { giro++; S.da = null; S.a = null; S.ris = null; S.orari = null; S.scelto = 0; S.quando = ""; S.cerca = ""; S.viaI = null; S.posErr = ""; S.campo = "da"; salva(); disegna(); fuoco(); return; }
        if (a === "ora") { S.quando = ""; if (S.da && S.a) calcola(); else disegna(); return; }
        if (a === "opz") { scegli(+b.dataset.i); return; }
        if (a === "dopo") { /* un passaggio più tardi del primo mezzo: si riparte da lì, con gli orari veri */ const p = S.ris && S.ris[S.scelto], w = p && p.passi[0] && p.passi[0].inizio ? p.passi[0].piedi : 0; S.quando = hhmm(+b.dataset.m - w); orariVeri(); return; }
        if (a === "orari") { orariVeri(); return; } });
      /* mentre si scrive si rifà solo l'elenco: il campo resta quello (su iPhone ricrearlo a ogni lettera chiude la tastiera) */
      el.addEventListener("input", e => { if (e.target.id === "pcCerca") { S.cerca = e.target.value; const r = el.querySelector("#pcRis"); if (r) r.innerHTML = risHtml(); } });
      el.addEventListener("keydown", e => { if (e.target.id === "pcCerca" && e.key === "Enter") { const b = el.querySelector('#pcRis [data-pc="luogo"]'); if (b) { e.preventDefault(); b.click(); } } });
      el.addEventListener("change", e => { if (e.target.id === "pcQuando") { S.quando = e.target.value || ""; if (S.da && S.a) calcola(); else disegna(); } }); }
    disegna(); avvia(); }
  function avvia() { carica().then(() => { if (!S.da && !S.a) { const d = jget("pc-da", ""), a = jget("pc-a", ""); S.da = d && d !== "qui" ? luogo(d) : null; S.a = a ? luogo(a) : null; }
    if (S.da && S.a && !S.ris) calcola(); else disegna(); }).catch(e => { S.err = (e && e.message) || "elenco delle fermate non disponibile"; disegna(); }); }

  /* da fuori («I miei viaggi»): una stazione come partenza o come arrivo; l'altro capo, se è già stato scelto, resta (e passa dall'altra parte al ritorno) */
  async function imposta(campo, nome, quando) { await carica(); const st = l => l && /^PORTA (SUSA|NUOVA)$/.test(l.k), altro = [S.da, S.a].find(l => l && !l.qui && !st(l)) || null, l = trova(nome)[0]; if (!l) return;
    S.da = campo === "da" ? l : altro; S.a = campo === "da" ? altro : l; S.quando = quando || ""; S.cerca = ""; S.viaI = null; S.posErr = ""; S.campo = altro ? "" : campo === "da" ? "a" : "da"; salva(); calcola(); }

  window.PERCORSO = { pagina, orariVeri, imposta, stato: () => { const p = S.ris && S.ris[S.scelto]; return { da: S.da ? etiLuogo(S.da) : "", a: S.a ? etiLuogo(S.a) : "", min: p ? Math.round(p.min) : null, cambi: p ? Math.max(0, p.mezzi - 1) : null, piedi: !!(p && !p.mezzi), n: S.ris ? S.ris.length : 0, orari: S.orari ? { parto: hhmm(S.orari.parto), arrivo: hhmm(S.orari.arrivo), veri: S.orari.veri } : null, chiedo: S.chiedo }; },
    /* per le prove */ prova: { carica, trova, proposte, fermateDi, luogo, conOrari, giornoDi, S } };
})();
