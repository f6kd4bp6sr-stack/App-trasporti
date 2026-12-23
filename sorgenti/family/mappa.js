/* Family · la mappa di Torino: tutte le vie con i nomi, fiumi, parchi e ferrovie, disegnata qui (nessun servizio di mappe esterno).
   I dati stanno sul nostro sito, in muoviti/mappa/ (li prepara sorgenti/mappa/costruisci.py da Overture/OpenStreetMap), a riquadri da 2 km:
   si scarica solo il pezzo che si guarda, quando ci si sposta arrivano i riquadri nuovi, e ogni riquadro scaricato resta sul telefono
   (memoria «fm-mappa»: non si riscarica più, nemmeno dopo un aggiornamento dell'app, finché non esce una versione nuova dei dati).
   Da lontano si usa un file solo (citta.json) con le strade principali. Nessuna posizione esce dal telefono: si chiedono solo i riquadri.
   Uso: const m = FM_MAPPA.crea({ base: "mappa/", tocco: id => …, ko: () => … }); contenitore.appendChild(m.el);
        m.vista(lat, lon, raggioInMetri); m.segni([{ id, lat, lon, testo, sel }], [lat, lon] dove sono io); m.stato() per le prove.
        m.mezzi([{ id, lat, lon, testo, dir, vivo }]): i mezzi in movimento (li manda mezzi.js), ridisegnati a ogni elenco nuovo. */
(function () {
  const CACHE = "fm-mappa", LONTANO = 0.09, S_MIN = 0.007, S_MAX = 3, S_ALTRE = 0.3, MAX_RIQUADRI = 16;
  const TESS = {}; let IND = null, indIn = null, CITTA = null, cittaIn = null, BASE = "", scaricati = 0, daMemoria = 0;
  const conTempo = (p, ms) => Promise.race([p, new Promise((_, no) => setTimeout(() => no(new Error("tempo scaduto")), ms))]);
  /* un file della mappa: prima la copia sul telefono, poi la rete (e la copia si conserva) */
  async function file(url) {
    let c = null; try { c = await caches.open(CACHE); const h = await c.match(url); if (h) { daMemoria++; return await h.json(); } } catch (e) {}
    const r = await conTempo(fetch(url, { cache: "no-store" }), 15000); if (!r.ok) throw new Error("HTTP " + r.status);
    const copia = r.clone(), j = await r.json(); scaricati++; try { if (c) await c.put(url, copia); } catch (e) {} return j;
  }
  /* l'indice dice la versione dei dati: si chiede alla rete (è piccolo); senza rete vale l'ultimo visto. Versione nuova → la memoria si svuota */
  function indice(base) {
    if (IND && BASE === base) return Promise.resolve(IND); if (indIn) return indIn;
    indIn = (async () => {
      const url = base + "indice.json"; let c = null, vecchio = null, nuovo = null;
      try { c = await caches.open(CACHE); const h = await c.match(url); if (h) vecchio = await h.json(); } catch (e) {}
      try { const r = await conTempo(fetch(url, { cache: "no-store" }), vecchio ? 4000 : 12000); if (r.ok) { const copia = r.clone(); nuovo = await r.json();
        if (nuovo && Array.isArray(nuovo.celle) && Array.isArray(nuovo.o)) { if (vecchio && vecchio.v !== nuovo.v) { try { await caches.delete(CACHE); c = await caches.open(CACHE); } catch (e) {} } try { if (c) await c.put(url, copia); } catch (e) {} } else nuovo = null; } } catch (e) {}
      const d = nuovo || vecchio; if (!d || !Array.isArray(d.celle) || !Array.isArray(d.o)) throw new Error("mappa non disponibile");
      d.set = new Set(d.celle); d.kx = 111320 * Math.cos(d.o[0] * Math.PI / 180); d.ky = 110540; d.lato = (d.km || 2) * 1000; IND = d; BASE = base; return d;
    })().finally(() => { indIn = null; });
    return indIn;
  }
  /* un riquadro (o la città): i tratti raggruppati per tipo, pronti da disegnare, e le scritte */
  function apri(d, u) {
    const per = {}, E = [];
    (d.s || []).forEach(a => { const n = (a.length - 2) >> 1; if (n < 2) return; const P = new Float32Array(n * 2); let x = a[2], y = a[3]; P[0] = x * u; P[1] = y * u;
      for (let k = 1; k < n; k++) { x += a[2 + 2 * k]; y += a[3 + 2 * k]; P[2 * k] = x * u; P[2 * k + 1] = y * u; } const c = d.c[a[0]]; P.n = d.n[a[1]] || ""; P.g = GRANDI.indexOf(c) >= 0 || MEDIE.indexOf(c) >= 0; (per[c] || (per[c] = [])).push(P); });
    (d.e || []).forEach(e => { const n = d.n[e[0]]; if (n) E.push({ n, x: e[1] * u, y: e[2] * u, a: e[3], l: e[4], p: !!e[5] }); });
    const L = (d.p || []).map(q => ({ t: q[0], n: q[1], x: q[2] * u, y: q[3] * u, w: q[4] || 0 }));
    return { per, E, L };
  }
  const MINORI = ["residential", "unclassified", "living_street", "pedestrian"], MEDIE = ["tertiary", "tertiary_link"], GRANDI = ["secondary", "secondary_link", "primary", "primary_link", "trunk", "trunk_link", "motorway", "motorway_link"];
  const TINTE = { chiaro: { fondo: "#eeece6", parco: "#cfe8c4", acqua: "#a9d3f0", ferro: "#9a9a9a", sent: "#c9b99a", luogo: "#5b4a8a", via: "#ffffff", grande: "#f6d98a", testo: "#3a3a3c", alone: "rgba(255,255,255,.9)" },
    scuro: { fondo: "#1b1d20", parco: "#22352a", acqua: "#1d3b55", ferro: "#5c5c60", sent: "#6b6252", luogo: "#b9a8f0", via: "#3b3e44", grande: "#6e5d2c", testo: "#d6d6da", alone: "rgba(0,0,0,.75)" } };

  function crea(opz) {
    opz = opz || {};
    const el = document.createElement("div"); el.className = "fm-mappa";
    el.innerHTML = `<canvas role="img" aria-label="Mappa: le vie intorno, le fermate e la tua posizione. Si trascina e si ingrandisce con due dita."></canvas>
      <div class="fm-mappa-t"><button type="button" data-mz="+" aria-label="Avvicina">+</button><button type="button" data-mz="-" aria-label="Allontana">−</button><button type="button" data-mz="c" aria-label="Torna alla tua posizione">◎</button></div>
      <span class="fm-mappa-s" role="status"></span><span class="fm-mappa-f">© OpenStreetMap</span>`;
    const cv = el.querySelector("canvas"), ctx = cv.getContext("2d"), st = el.querySelector(".fm-mappa-s");
    const V = { x: 0, y: 0, s: 0.4, pronta: false }, casa = { ll: null, r: 400 }; let W = 0, H = 0, dpr = 1, segni = [], io = null, daFare = false, errore = "", vivo = true, disegni = 0;
    const X = x => W / 2 + (x - V.x) * V.s, Y = y => H / 2 - (y - V.y) * V.s;
    const metri = ll => [(ll[1] - IND.o[1]) * IND.kx, (ll[0] - IND.o[0]) * IND.ky];
    function misura() { const r = el.getBoundingClientRect(), w = Math.round(r.width), h = Math.round(r.height); if (!w || !h) return; dpr = Math.min(3, window.devicePixelRatio || 1);
      if (w !== W || h !== H || cv.width !== Math.round(w * dpr)) { W = w; H = h; cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); } }
    function stretta() { V.s = Math.max(S_MIN, Math.min(S_MAX, V.s)); if (IND && IND.zona) { V.x = Math.max(IND.zona[0], Math.min(IND.zona[2], V.x)); V.y = Math.max(IND.zona[1], Math.min(IND.zona[3], V.y)); } }
    function chiedi() { if (!daFare) { daFare = true; requestAnimationFrame(() => { daFare = false; if (vivo) disegna(); }); } }
    /* i riquadri che servono per quello che si vede adesso (da lontano: solo la città) */
    function servono() { if (!IND || V.s < LONTANO) return []; const L = IND.lato, out = [], a = Math.floor((V.x - W / 2 / V.s) / L), b = Math.floor((V.x + W / 2 / V.s) / L), c = Math.floor((V.y - H / 2 / V.s) / L), d = Math.floor((V.y + H / 2 / V.s) / L);
      for (let i = a; i <= b; i++) for (let j = c; j <= d; j++) { const k = i + "_" + j; if (IND.set.has(k)) out.push(k); } return out.length > MAX_RIQUADRI ? [] : out; }
    function carica() {
      if (!IND) return; const lontano = V.s < LONTANO, lista = servono();
      if ((lontano || !lista.length) && !CITTA && !cittaIn) cittaIn = file(BASE + "citta.json?v=" + IND.v).then(d => { CITTA = apri(d, IND.u); }).catch(() => {}).finally(() => { cittaIn = null; chiedi(); });
      lista.forEach(k => { if (TESS[k]) return; const t = TESS[k] = { stato: "in corso" };
        file(BASE + k + ".json?v=" + IND.v).then(d => { Object.assign(t, apri(d, IND.u), { stato: "ok" }); errore = ""; }).catch(() => { delete TESS[k]; errore = navigator.onLine === false ? "Manca la rete: si vede solo la parte già scaricata." : "Un pezzo di mappa non arriva: riprova tra poco."; }).finally(chiedi); });
    }
    function linee(pezzi, nomi, colore, largo, tratteggio) { ctx.beginPath(); let n = 0;
      pezzi.forEach(t => nomi.forEach(c => (t.per[c] || []).forEach(P => { n++; ctx.moveTo(X(P[0]), Y(P[1])); for (let i = 2; i < P.length; i += 2) ctx.lineTo(X(P[i]), Y(P[i + 1])); })));
      if (!n) return; ctx.strokeStyle = colore; ctx.lineWidth = largo; ctx.setLineDash(tratteggio || []); ctx.stroke(); ctx.setLineDash([]); }
    function aree(pezzi, nome, colore) { ctx.beginPath(); pezzi.forEach(t => (t.per[nome] || []).forEach(P => { ctx.moveTo(X(P[0]), Y(P[1])); for (let i = 2; i < P.length; i += 2) ctx.lineTo(X(P[i]), Y(P[i + 1])); ctx.closePath(); })); ctx.fillStyle = colore; ctx.fill("evenodd"); }
    function disegna() {
      misura(); if (!W || !H) return; carica(); disegni++;
      const cs = getComputedStyle(el), scuro = el.dataset.tema ? el.dataset.tema === "scuro" : (() => { const m = /(\d+)\D+(\d+)\D+(\d+)/.exec(cs.color || ""); return m ? (+m[1] + +m[2] + +m[3]) / 3 > 140 : false; })(), T = scuro ? TINTE.scuro : TINTE.chiaro, acc = (cs.getPropertyValue("--a") || cs.getPropertyValue("--fm-acc") || "").trim() || "#0a84ff";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.fillStyle = T.fondo; ctx.fillRect(0, 0, W, H); ctx.lineCap = "round"; ctx.lineJoin = "round";
      const vicini = servono().map(k => TESS[k]).filter(t => t && t.stato === "ok"), mancano = servono().length - vicini.length, lontano = V.s < LONTANO || !servono().length;
      const pezzi = lontano ? (CITTA ? [CITTA] : []) : vicini.length ? vicini : (CITTA ? [CITTA] : []), s = V.s;
      aree(pezzi, "parco", T.parco); aree(pezzi, "acqua", T.acqua); linee(pezzi, ["rio"], T.acqua, Math.max(1.5, 6 * s));
      linee(pezzi, ["f"], T.ferro, 1.2, [5, 3]);
      if (!lontano && s >= 0.45) linee(pezzi, ["sent"], T.sent, 1.1, [3, 3]);
      if (!lontano && s >= 0.22) linee(pezzi, ["serv"], T.via, Math.max(0.8, 3.5 * s));
      if (!lontano) { linee(pezzi, MINORI, T.via, Math.max(1, 7 * s)); linee(pezzi, MEDIE, T.via, Math.max(1.6, 10 * s)); }
      else linee(pezzi, MEDIE, T.via, 1);
      linee(pezzi, GRANDI, T.grande, lontano ? Math.max(1, Math.min(3, 40 * s)) : Math.max(2, 13 * s));
      /* i nomi delle vie: prima le principali; una scritta sta solo dove la via è abbastanza lunga e non ne copre un'altra */
      let scritte = 0, luoghi = 0; const messe = [];
      /* una scritta si mette solo se sta tutta dentro la mappa e non finisce sotto i tasti */
      const sta = (x, y, a, w) => [-1, 0, 1].every(k => { const px = x + Math.cos(a) * k * w / 2, py = y + Math.sin(a) * k * w / 2; return px > 5 && px < W - 5 && py > 7 && py < H - 7 && !(px > W - 58 && py < 152) && !(px < 130 && py > H - 24); });
      /* i luoghi: comuni (da lontano), quartieri (a metà), stazioni, metro, ospedali, università, stadi, parchi (da vicino); hanno la precedenza sui nomi delle vie */
      { const F = "-apple-system,system-ui,sans-serif", SEGNO = { T: "🚆", M: "Ⓜ️", A: "✈️", H: "🏥", U: "🎓", S: "🏟️", P: "🌳" }, DA = { T: 0.07, A: 0.07, H: 0.16, M: 0.22, U: 0.28, S: 0.28, P: 0.3 };
        ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.strokeStyle = T.alone;
        const metti = (testo, x, y, font, colore, segno) => { ctx.font = font; const w = ctx.measureText(testo).width, r = w / 2 + 4, yt = segno ? y + 13 : y;
          if (x - w / 2 < 4 || x + w / 2 > W - 4 || yt < 8 || yt > H - 8 || (x + w / 2 > W - 58 && y < 152) || (x - w / 2 < 130 && yt > H - 24)) return;
          for (let i = 0; i < messe.length; i++) { const m = messe[i]; if (Math.abs(m.x - x) < (m.r + r) * 0.9 && Math.abs(m.y - yt) < 15) return; }
          if (segno) { ctx.font = "13px " + F; ctx.fillText(segno, x, y); ctx.font = font; }
          ctx.lineWidth = 3; ctx.strokeText(testo, x, yt); ctx.fillStyle = colore; ctx.fillText(testo, x, yt); messe.push({ x, y: yt, r, n: testo }); luoghi++; };
        const tutti = []; pezzi.forEach(t => (t.L || []).forEach(l => tutti.push(l)));
        tutti.filter(l => l.t === "C").sort((a, b) => b.w - a.w).forEach(l => { if (s >= 0.5 || (s < 0.03 && l.w < 15000) || (s < 0.06 && l.w < 5000)) return; metti(l.n, X(l.x), Y(l.y), "700 " + (l.w > 100000 ? 14 : 12) + "px " + F, T.testo); });
        if (!lontano) { tutti.filter(l => DA[l.t] != null && s >= DA[l.t]).sort((a, b) => DA[a.t] - DA[b.t]).forEach(l => metti(l.n, X(l.x), Y(l.y), "600 10.5px " + F, T.luogo, SEGNO[l.t]));
          if (s >= 0.1 && s < 0.7) tutti.filter(l => l.t === "Q" && (l.w || s >= 0.2)).sort((a, b) => b.w - a.w).forEach(l => metti(l.n.toUpperCase(), X(l.x), Y(l.y), "600 10px " + F, scuro ? "#8e8e93" : "#8a8a8e")); } }
      if (!lontano && s >= 0.11) { ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineWidth = 3; ctx.strokeStyle = T.alone; ctx.fillStyle = T.testo;
        [true, false].forEach(princ => { if (!princ && s < 0.42) return; ctx.font = (princ ? "600 12px " : "11px ") + "-apple-system,system-ui,sans-serif";
          vicini.forEach(t => t.E.forEach(e => { if (e.p !== princ) return; const x = X(e.x), y = Y(e.y); if (x < -40 || x > W + 40 || y < -20 || y > H + 20) return;
            const w = ctx.measureText(e.n).width; if (e.l * s < w + 10) return; const r = w / 2 + 4;
            for (let i = 0; i < messe.length; i++) { const m = messe[i], d = Math.hypot(m.x - x, m.y - y); if (d < (m.r + r) * 0.72 || (m.n === e.n && d < 190)) return; }
            let a = -e.a; while (a > 90) a -= 180; while (a <= -90) a += 180; if (!sta(x, y, a * Math.PI / 180, w)) return;
            ctx.save(); ctx.translate(x, y); ctx.rotate(a * Math.PI / 180); ctx.strokeText(e.n, 0, 0); ctx.fillText(e.n, 0, 0); ctx.restore(); messe.push({ x, y, r, n: e.n }); scritte++; })); });
        /* da molto vicino il punto della scritta è spesso fuori dal riquadro: il nome si mette allora sul tratto più lungo che si vede */
        [true, false].forEach(princ => { if (!princ && s < 0.42) return; ctx.font = (princ ? "600 12px " : "11px ") + "-apple-system,system-ui,sans-serif"; const pezzi_ = {}, meglio = {};
          vicini.forEach(t => Object.keys(t.per).forEach(c => { if (c === "f" || c === "acqua" || c === "parco" || c === "rio") return; t.per[c].forEach(P => { if (!P.n || P.g !== princ) return;
            for (let i = 0; i + 3 < P.length; i += 2) { const x0 = X(P[i]), y0 = Y(P[i + 1]), dx = X(P[i + 2]) - x0, dy = Y(P[i + 3]) - y0; let a = 0, b = 1, ok = true;
              [[-dx, x0 - 14], [dx, W - 14 - x0], [-dy, y0 - 14], [dy, H - 14 - y0]].forEach(q => { if (!ok) return; if (q[0] === 0) { if (q[1] < 0) ok = false; } else { const r = q[1] / q[0]; if (q[0] < 0) { if (r > b) ok = false; else if (r > a) a = r; } else { if (r < a) ok = false; else if (r < b) b = r; } } });
              if (ok && b > a) (pezzi_[P.n] || (pezzi_[P.n] = [])).push([x0 + dx * a, y0 + dy * a, x0 + dx * b, y0 + dy * b, Math.hypot(dx, dy) * (b - a)]); } }); }));
          /* le vie nei dati sono spezzate a ogni incrocio: i pezzi con lo stesso nome che stanno in fila valgono come un tratto solo */
          Object.keys(pezzi_).forEach(n => { const L = pezzi_[n]; let g = L[0]; L.forEach(q => { if (q[4] > g[4]) g = q; }); if (g[4] < 2) return;
            const ux = (g[2] - g[0]) / g[4], uy = (g[3] - g[1]) / g[4]; let t0 = 0, t1 = g[4], cop = 0;
            L.forEach(q => { const ta = (q[0] - g[0]) * ux + (q[1] - g[1]) * uy, tb = (q[2] - g[0]) * ux + (q[3] - g[1]) * uy, da = Math.abs((q[0] - g[0]) * uy - (q[1] - g[1]) * ux), db = Math.abs((q[2] - g[0]) * uy - (q[3] - g[1]) * ux);
              if (da > 9 || db > 9) return; cop += q[4]; t0 = Math.min(t0, ta, tb); t1 = Math.max(t1, ta, tb); });
            if (cop < 0.55 * (t1 - t0)) { t0 = 0; t1 = g[4]; }
            meglio[n] = { l: t1 - t0, x: g[0] + ux * (t0 + t1) / 2, y: g[1] + uy * (t0 + t1) / 2, a: Math.atan2(uy, ux) }; });
          Object.keys(meglio).forEach(n => { const e = meglio[n], w = ctx.measureText(n).width; if (e.l < w + 10) return; const r = w / 2 + 4;
            for (let i = 0; i < messe.length; i++) { const m = messe[i], d = Math.hypot(m.x - e.x, m.y - e.y); if (d < (m.r + r) * 0.72 || m.n === n) return; }
            let a = e.a; while (a > Math.PI / 2) a -= Math.PI; while (a <= -Math.PI / 2) a += Math.PI; if (!sta(e.x, e.y, a, w)) return;
            ctx.save(); ctx.translate(e.x, e.y); ctx.rotate(a); ctx.strokeText(n, 0, 0); ctx.fillText(n, 0, 0); ctx.restore(); messe.push({ x: e.x, y: e.y, r, n }); scritte++; }); }); }
      /* le fermate (cerchio col numero) e io (punto blu); da vicino anche tutte le altre fermate, più piccole */
      ctx.textAlign = "center"; ctx.textBaseline = "middle"; let altre = 0;
      if (s >= S_ALTRE) { const gr = s >= 1.1; ctx.font = "700 8px -apple-system,system-ui,sans-serif"; tutte.forEach(g => { const x = X(g.x), y = Y(g.y); if (x < -12 || x > W + 12 || y < -12 || y > H + 12) return; altre++;
        ctx.beginPath(); ctx.arc(x, y, gr ? 10 : 4.5, 0, 7); ctx.fillStyle = T.fondo; ctx.fill(); ctx.lineWidth = gr ? 2 : 1.8; ctx.strokeStyle = acc; ctx.stroke(); if (gr) { ctx.fillStyle = T.testo; ctx.fillText(String(g.id).slice(0, 4), x, y + .5); } }); }
      segni.forEach(g => { const x = X(g.x), y = Y(g.y); if (x < -20 || x > W + 20 || y < -20 || y > H + 20) return; ctx.beginPath(); ctx.arc(x, y, g.sel ? 14 : 11, 0, 7); ctx.fillStyle = acc; ctx.fill(); ctx.lineWidth = g.sel ? 3 : 1.5; ctx.strokeStyle = "#fff"; ctx.stroke();
        ctx.fillStyle = "#fff"; ctx.font = "700 " + (g.sel ? 10 : 8.5) + "px -apple-system,system-ui,sans-serif"; ctx.fillText(String(g.testo || "").slice(0, 4), x, y + .5); });
      /* i mezzi in movimento: una targhetta col numero della linea e una punta dalla parte verso cui vanno (dir: gradi da nord, in senso orario);
         sbiadita finché la posizione è solo l'ultima che il server ricorda */
      if (mezzi.length) { ctx.font = "700 11px -apple-system,system-ui,sans-serif"; const cm = scuro ? "#f2f2f7" : "#1f2937", ct = scuro ? "#1c1c1e" : "#fff";
        mezzi.forEach(g => { const x = X(g.x), y = Y(g.y); if (x < -30 || x > W + 30 || y < -20 || y > H + 20) return;
          const t = String(g.testo || "").slice(0, 6), w = Math.max(22, ctx.measureText(t).width + 10), h = 18, q = 7; ctx.globalAlpha = g.vivo ? 1 : 0.45; ctx.fillStyle = cm;
          /* la punta parte dal bordo della targhetta, nel punto dove la direzione lo attraversa (così resta attaccata anche in diagonale) */
          if (typeof g.dir === "number" && isFinite(g.dir)) { const a = g.dir * Math.PI / 180, ux = Math.sin(a), uy = -Math.cos(a), d = Math.min(w / 2 / Math.max(1e-6, Math.abs(ux)), h / 2 / Math.max(1e-6, Math.abs(uy))) - 2;
            ctx.beginPath(); ctx.moveTo(x + ux * (d + 9), y + uy * (d + 9)); ctx.lineTo(x + ux * d - uy * 6, y + uy * d + ux * 6); ctx.lineTo(x + ux * d + uy * 6, y + uy * d - ux * 6); ctx.closePath(); ctx.fill(); }
          ctx.beginPath(); ctx.moveTo(x - w / 2 + q, y - h / 2); ctx.arcTo(x + w / 2, y - h / 2, x + w / 2, y + h / 2, q); ctx.arcTo(x + w / 2, y + h / 2, x - w / 2, y + h / 2, q); ctx.arcTo(x - w / 2, y + h / 2, x - w / 2, y - h / 2, q); ctx.arcTo(x - w / 2, y - h / 2, x + w / 2, y - h / 2, q); ctx.closePath();
          ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = scuro ? "#1c1c1e" : "#fff"; ctx.stroke(); ctx.fillStyle = ct; ctx.fillText(t, x, y + .5); ctx.globalAlpha = 1; }); }
      if (io) { const x = X(io[0]), y = Y(io[1]); ctx.beginPath(); ctx.arc(x, y, 7, 0, 7); ctx.fillStyle = "#0a84ff"; ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = "#fff"; ctx.stroke(); }
      const testo = errore || (mancano > 0 || (lontano && !CITTA) ? "Carico la mappa…" : ""); if (st.textContent !== testo) st.textContent = testo;
      el._ultimo = { scritte, luoghi, pezzi: pezzi.length, lontano, altre };
    }
    /* trascinare con un dito, ingrandire con due (o con la rotella); un tocco fermo su una fermata la sceglie */
    const dita = new Map(); let mossa = 0, prima = null, spostata = false; /* spostata: qualcuno ha trascinato o ingrandito la mappa dopo l'ultima volta che è stata centrata */
    const pt = e => { const r = cv.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
    function zoom(k, px, py) { spostata = true; const s0 = V.s, s1 = Math.max(S_MIN, Math.min(S_MAX, s0 * k)); if (s1 === s0) return; const mx = V.x + (px - W / 2) / s0, my = V.y - (py - H / 2) / s0; V.s = s1; V.x = mx - (px - W / 2) / s1; V.y = my + (py - H / 2) / s1; stretta(); chiedi(); }
    cv.addEventListener("pointerdown", e => { dita.set(e.pointerId, pt(e)); try { cv.setPointerCapture(e.pointerId); } catch (x) {} if (dita.size === 1) { mossa = 0; prima = pt(e); } });
    cv.addEventListener("pointermove", e => { const v = dita.get(e.pointerId); if (!v) return; const n = pt(e);
      if (dita.size === 1) { V.x -= (n.x - v.x) / V.s; V.y += (n.y - v.y) / V.s; mossa += Math.abs(n.x - v.x) + Math.abs(n.y - v.y); if (mossa >= 8) spostata = true; stretta(); chiedi(); }
      else if (dita.size === 2) { const altro = [...dita.entries()].find(x => x[0] !== e.pointerId)[1], d0 = Math.hypot(v.x - altro.x, v.y - altro.y), d1 = Math.hypot(n.x - altro.x, n.y - altro.y); mossa += 99; if (d0 > 8) zoom(d1 / d0, (n.x + altro.x) / 2, (n.y + altro.y) / 2); }
      dita.set(e.pointerId, n); });
    const su = e => { const c = dita.size === 1 && dita.has(e.pointerId); dita.delete(e.pointerId);
      if (c && e.type === "pointerup" && mossa < 8 && prima) { let meglio = null, dm = 24; segni.forEach(g => { const d = Math.hypot(X(g.x) - prima.x, Y(g.y) - prima.y); if (d < dm) { dm = d; meglio = g; } });
        if (!meglio && V.s >= S_ALTRE) { dm = 20; tutte.forEach(g => { const d = Math.hypot(X(g.x) - prima.x, Y(g.y) - prima.y); if (d < dm) { dm = d; meglio = g; } }); }
        if (meglio && typeof opz.tocco === "function") try { opz.tocco(meglio.id); } catch (x) {} } };
    cv.addEventListener("pointerup", su); cv.addEventListener("pointercancel", su);
    cv.addEventListener("wheel", e => { e.preventDefault(); const p = pt(e); zoom(e.deltaY < 0 ? 1.25 : 0.8, p.x, p.y); }, { passive: false });
    /* i gesti restano della mappa: le pagine intorno non devono scorrere di lato né ricaricarsi mentre la si trascina */
    ["touchstart", "touchmove", "touchend"].forEach(t => el.addEventListener(t, e => e.stopPropagation(), { passive: true }));
    el.querySelector(".fm-mappa-t").addEventListener("click", e => { const b = e.target.closest("[data-mz]"); if (!b) return; e.stopPropagation();
      if (b.dataset.mz === "c") { if (casa.ll) torna(); } else zoom(b.dataset.mz === "+" ? 1.6 : 0.625, W / 2, H / 2); });
    function torna() { if (!IND || !casa.ll) return; spostata = false; const m = metri(casa.ll); misura(); V.x = m[0]; V.y = m[1]; V.s = Math.min(W || 340, H || 340) / 2 / Math.max(80, casa.r); V.pronta = true; stretta(); chiedi(); }
    let oss = null; try { oss = new ResizeObserver(() => chiedi()); oss.observe(el); } catch (e) {}
    const pronto = indice(opz.base || "mappa/").then(() => { if (casa.ll && !V.pronta) torna(); aggSegni(); chiedi(); }).catch(() => { errore = "La mappa non è disponibile adesso."; st.textContent = errore; if (typeof opz.ko === "function") try { opz.ko(); } catch (e) {} });
    let grezzi = [], ioLL = null, tutteLL = [], tutte = [], mezziLL = [], mezzi = [];
    function aggMezzi() { if (!IND) return; mezzi = mezziLL.map(g => { const m = metri([g.lat, g.lon]); return { id: g.id, testo: g.testo, dir: g.dir, vivo: g.vivo !== false, x: m[0], y: m[1] }; }); }
    function aggSegni() { if (!IND) return; segni = grezzi.map(g => { const m = metri([g.lat, g.lon]); return { id: g.id, testo: g.testo, sel: !!g.sel, x: m[0], y: m[1] }; }); io = ioLL ? metri(ioLL) : null;
      const miei = new Set(segni.map(g => String(g.id))); tutte = tutteLL.filter(g => !miei.has(String(g.id))).map(g => { const m = metri([g.lat, g.lon]); return { id: g.id, x: m[0], y: m[1] }; }); aggMezzi(); }
    return el._mappa = { el, pronto,
      /* dove guardare: la prima volta ci si mette lì; dopo, la vista resta dove l'ha lasciata chi la usa (il tasto ◎ ci torna) */
      vista(lat, lon, raggio, forza) { casa.ll = [lat, lon]; casa.r = raggio || 400; if (IND && (forza || !V.pronta)) torna(); },
      segni(lista, me) { grezzi = lista || []; ioLL = me || null; aggSegni(); chiedi(); },
      /* tutte le fermate che l'app conosce: da vicino si vedono (pallini piccoli) anche quelle fuori dall'elenco, e si possono toccare */
      tutte(lista) { tutteLL = lista || []; aggSegni(); chiedi(); },
      mezzi(lista) { mezziLL = lista || []; aggMezzi(); chiedi(); },
      spostata: () => spostata,
      ridisegna: chiedi,
      stato: () => ({ pronta: !!IND && V.pronta, x: V.x, y: V.y, s: V.s, w: W, h: H, riquadri: Object.keys(TESS).filter(k => TESS[k].stato === "ok"), servono: servono(), citta: !!CITTA, scaricati, daMemoria, disegni, segni: segni.map(g => ({ id: g.id, x: X(g.x), y: Y(g.y) })), altre: tutte.map(g => ({ id: g.id, x: X(g.x), y: Y(g.y) })).filter(g => g.x > 8 && g.x < W - 60 && g.y > 8 && g.y < H - 8).slice(0, 40), errore, ultimo: el._ultimo || null, v: IND && IND.v, mezzi: mezzi.map(g => ({ id: g.id, testo: g.testo, vivo: g.vivo, x: X(g.x), y: Y(g.y) })) }),
      chiudi() { vivo = false; try { if (oss) oss.disconnect(); } catch (e) {} }
    };
  }
  /* lo stile, una volta sola. (23/12/2026, chiesto da Marco) la finestra della mappa usa lo spazio fino alla barra in basso: l'altezza è
     quella dello schermo meno quello che le sta sopra e sotto (testata, schede, casella, tasti, la riga di spiegazione ora più piccola, la
     barra: 322 punti più i bordi sicuri del telefono). Su un iPhone 16 Pro circa 460 punti invece di 360. Mai meno di prima (telefoni
     piccoli o di traverso restano com'erano), mai più di 560 (iPad) */
  function stile() { if (document.getElementById("fmMappaCss")) return; const s = document.createElement("style"); s.id = "fmMappaCss";
    s.textContent = `.fm-mappa{position:relative;width:100%;height:max(min(62vh,360px),min(560px,calc(100dvh - env(safe-area-inset-top,0px) - env(safe-area-inset-bottom,0px) - 322px)));border-radius:16px;overflow:hidden;background:var(--fm-card,#eee);margin:0 0 4px;touch-action:none;-webkit-user-select:none;user-select:none}
.fm-mappa canvas{display:block;width:100%;height:100%;touch-action:none}
.fm-mappa-t{position:absolute;right:8px;top:8px;display:flex;flex-direction:column;gap:6px}
.fm-mappa-t button{width:40px;height:40px;border-radius:12px;border:0;background:var(--fm-bg,#fff);color:var(--fm-ink,#111);font-size:20px;font-weight:600;line-height:1;box-shadow:0 1px 4px rgba(0,0,0,.25);padding:0;margin:0}
.fm-mappa-s{position:absolute;left:8px;top:8px;max-width:70%;font-size:12px;padding:3px 8px;border-radius:9px;background:var(--fm-bg,#fff);color:var(--fm-ink,#111);box-shadow:0 1px 3px rgba(0,0,0,.2)}.fm-mappa-s:empty{display:none}
.fm-mappa-f{position:absolute;left:6px;bottom:4px;font-size:10px;padding:1px 5px;border-radius:6px;background:rgba(255,255,255,.75);color:#333;pointer-events:none}`;
    document.head.appendChild(s); }
  window.FM_MAPPA = { crea: opz => { stile(); return crea(opz); }, svuota: () => { Object.keys(TESS).forEach(k => delete TESS[k]); IND = null; CITTA = null; return caches.delete(CACHE).catch(() => false); } };
})();
