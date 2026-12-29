/* Family · la mappa di Torino: tutte le vie con i nomi, fiumi, parchi e ferrovie, disegnata qui (nessun servizio di mappe esterno).
   I dati stanno sul nostro sito, in muoviti/mappa/ (li prepara sorgenti/mappa/costruisci.py da Overture/OpenStreetMap), a riquadri da 2 km:
   il centro e i quartieri attorno si scaricano da soli una volta (la «scorta», più sotto); del resto si scarica solo il pezzo che si guarda,
   quando ci si sposta arrivano i riquadri nuovi, e ogni riquadro scaricato resta sul telefono
   (memoria «fm-mappa»: non si riscarica più, nemmeno dopo un aggiornamento dell'app, finché non esce una versione nuova dei dati).
   Da lontano si usa un file solo (citta.json) con le strade principali. Nessuna posizione esce dal telefono: si chiedono solo i riquadri.
   Uso: const m = FM_MAPPA.crea({ base: "mappa/", tocco: id => …, ko: () => … }); contenitore.appendChild(m.el);
        m.vista(lat, lon, raggioInMetri); m.segni([{ id, lat, lon, testo, sel }], [lat, lon] dove sono io); m.stato() per le prove.
        m.mezzi([{ id, lat, lon, testo, dir, vivo, mia }]): i mezzi in movimento (li manda mezzi.js), ridisegnati a ogni elenco nuovo;
        mia = la linea passa dalle fermate in elenco (gli altri si disegnano solo se la mappa non è troppo lontana). */
(function () {
  const CACHE = "fm-mappa", LONTANO = 0.09, S_MIN = 0.007, S_MAX = 3, S_ALTRE = 0.3, MAX_RIQUADRI = 40, ASPETTA = 30000, S_NOMI = 0.2; /* S_NOMI: da quanti punti per metro si scrivono anche i nomi delle vie minori */
  /* il dettaglio (23/12/2026). Regola di Marco: ogni cosa entra solo alla distanza a cui la mappa resta leggibile. S_ISOLATI: i blocchi di case;
     S_DETT: gli edifici uno per uno, gli alberi e i punti (riquadri a parte, da 1 km, scaricati solo da vicino); S_CIVICI: i numeri civici.
     Il dettaglio c'è ovunque, anche nei comuni vicini, fino ai numeri civici, senza interruttori (deciso da Marco). */
  /* ASPETTA (27/12/2026): un pezzo di mappa che non arriva si richiede dopo mezzo minuto, o appena torna la rete (prima lo si richiedeva a ogni
     disegno, cioè di continuo). MAX_RIQUADRI era 16: con la mappa a tutto schermo, e su iPad, non bastavano e si vedeva solo la città da lontano */
  /* S_MEZZI (23/12/2026, chiesto da Marco: «che ci siano tutte le linee»): da qui in su si vedono i mezzi di tutte le linee che stanno nella parte
     di mappa che si guarda; più da lontano le targhette sarebbero troppe: restano quelle delle linee delle fermate in elenco, e gli altri mezzi
     diventano puntini (27/12/2026) */
  const S_MEZZI = 0.2;
  const S_ISOLATI = 0.14, S_NOTI = 0.2, S_DETT = 0.55, S_ALBERI = 0.8, S_CIVICI = 1.5, MAX_DETT = 24; /* S_NOTI: gli edifici di riferimento più grandi, col loro colore, già a media distanza */
  const TESS = {}, DETT = {}, CIV = {}; let IND = null, indIn = null, CITTA = null, cittaIn = null, cittaPoi = 0, BASE = "", scaricati = 0, daMemoria = 0;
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
      d.set = new Set(d.celle); d.kx = 111320 * Math.cos(d.o[0] * Math.PI / 180); d.ky = 110540; d.lato = (d.km || 2) * 1000;
      const st = d.strati || {}; d.setD = new Set(st.d || []); d.setN = new Set(st.n || []); d.latoD = (d.kd || 1) * 1000; IND = d; BASE = base; return d;
    })().finally(() => { indIn = null; });
    return indIn;
  }
  /* la scorta (23/12/2026, deciso da Marco): il centro e i quartieri attorno (indice.scorta: un rettangolo in metri) il telefono li scarica da solo,
     una volta per ogni versione dei dati, fino ai numeri civici: quella parte c'è subito e anche senza rete. Il resto della città e i comuni vicini
     arrivano quando li si guarda. Un file alla volta, senza aprirlo (va solo messo da parte): prima la base di tutta la zona, poi gli edifici, poi
     i civici, ogni volta dal centro verso fuori. Se la rete manca o un file non arriva ci si ferma, e si riprende da lì alla prossima apertura
     della mappa o al ritorno sull'app. È uguale per tutti: non dice dove si è. */
  const FATTA = "fm-mappa-scorta"; let scortaIn = null;
  function scorta() {
    const z = IND && IND.scorta; if (scortaIn) return scortaIn; if (!Array.isArray(z) || navigator.onLine === false) return Promise.resolve(false);
    try { if (localStorage.getItem(FATTA) === IND.v) return Promise.resolve(true); } catch (e) {}
    const v = IND.v, base = BASE, mx = (z[0] + z[2]) / 2, my = (z[1] + z[3]) / 2;
    const pezzi = (chiavi, lato, dove) => chiavi.map(k => { const ij = k.split("_"), x = +ij[0] * lato, y = +ij[1] * lato; return x >= z[0] && x < z[2] && y >= z[1] && y < z[3] ? [(x + lato / 2 - mx) ** 2 + (y + lato / 2 - my) ** 2, dove + k + ".json?v=" + v] : null; }).filter(Boolean).sort((a, b) => a[0] - b[0]);
    const lista = pezzi(IND.celle, IND.lato, "").concat(pezzi([...IND.setD], IND.latoD, "d/"), pezzi([...IND.setN], IND.latoD, "n/"));
    return scortaIn = (async () => {
      const c = await caches.open(CACHE);
      for (const p of lista) { const url = base + p[1]; if (await c.match(url)) continue;
        const r = await conTempo(fetch(url, { cache: "no-store" }), 15000); if (!r.ok) throw new Error("HTTP " + r.status); await conTempo(c.put(url, r), 20000); }
      localStorage.setItem(FATTA, v); return true;
    })().catch(() => false).finally(() => { scortaIn = null; });
  }
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && IND) scorta(); });
  /* un riquadro (o la città): i tratti raggruppati per tipo, pronti da disegnare, e le scritte */
  function apri(d, u, ox, oy) {
    const per = {}, forme = {}, E = []; ox = ox || 0; oy = oy || 0;
    (d.s || []).forEach(a => { const n = (a.length - 2) >> 1; if (n < 2) return;
      /* le superfici (parchi, acqua, isolati…): una forma sola per classe, in metri dal bordo del riquadro; si riempie spostando il foglio, senza
         ricalcolare ogni punto a ogni disegno. Anello esterno in un verso e buchi nell'altro: regola «nonzero» */
      if (AREA[d.c[a[0]]]) { if (n < 3) return; const c = d.c[a[0]], f = forme[c] || (forme[c] = new Path2D()); let x = a[2], y = a[3]; f.moveTo(x * u - ox, y * u - oy);
        for (let k = 1; k < n; k++) { x += a[2 + 2 * k]; y += a[3 + 2 * k]; f.lineTo(x * u - ox, y * u - oy); } f.closePath(); return; }
      const P = new Float32Array(n * 2); let x = a[2], y = a[3]; P[0] = x * u; P[1] = y * u;
      for (let k = 1; k < n; k++) { x += a[2 + 2 * k]; y += a[3 + 2 * k]; P[2 * k] = x * u; P[2 * k + 1] = y * u; } const c = d.c[a[0]]; P.n = d.n[a[1]] || ""; P.g = GRANDI.indexOf(c) >= 0 || MEDIE.indexOf(c) >= 0; (per[c] || (per[c] = [])).push(P); });
    (d.e || []).forEach(e => { const n = d.n[e[0]]; if (n) E.push({ n, x: e[1] * u, y: e[2] * u, a: e[3], l: e[4], p: !!e[5] }); });
    E.sort((a, b) => b.l - a.l); /* prima le vie più lunghe: se due nomi si contendono un posto resta quello della via più importante */
    const L = (d.p || []).map(q => ({ t: q[0], n: q[1], x: q[2] * u, y: q[3] * u, w: q[4] || 0 }));
    return { per, forme, E, L, ox, oy };
  }
  /* un riquadro di dettaglio (1 km): gli edifici uno per uno (una forma sola), gli alberi, i filari e i punti (fontanelle, bagni, semafori…) */
  function apriDett(d, ox, oy) {
    const u = d.u || 1, t = { ox, oy, nEd: 0, pt: {} };
    const fila = a => { if (!a || a.length < 2) return null; const P = new Float32Array(a.length); let x = 0, y = 0; for (let i = 0; i + 1 < a.length; i += 2) { x += a[i]; y += a[i + 1]; P[i] = x * u; P[i + 1] = y * u; } return P; };
    /* ed gli edifici, ea quelli alti (più scuri), et le torri (ancora più scuri: i grattacieli si riconoscono), en quelli di riferimento (hanno un nome
       e non sono case: un colore loro), bn le banchine di tram e treni */
    ["ed", "ea", "et", "en", "bn"].forEach(ch => { if (!d[ch] || !d[ch].length) return; const f = new Path2D(); d[ch].forEach(a => { const n = a.length >> 1; if (n < 3) return; let x = a[0], y = a[1]; f.moveTo(x * u - ox, y * u - oy); for (let k = 1; k < n; k++) { x += a[2 * k]; y += a[2 * k + 1]; f.lineTo(x * u - ox, y * u - oy); } f.closePath(); if (ch !== "bn") t.nEd++; }); t[ch] = f; });
    t.al = fila(d.al); t.fi = (d.fi || []).map(fila).filter(Boolean); Object.keys(d.pt || {}).forEach(k => { const P = fila(d.pt[k]); if (P) t.pt[k] = P; });
    return t;
  }
  const apriCiv = d => { const u = d.u || 1, out = []; let x = 0, y = 0; (d.n || []).forEach(q => { x += q[0]; y += q[1]; out.push([x * u, y * u, String(q[2])]); }); return { n: out }; };
  /* i luoghi: il simbolo, da quanti punti per metro compaiono (da) e da quanti hanno anche il nome (nome: prima solo il simbolo).
     T stazione, M metro, A aeroporto, H ospedale, U università, S stadio, P parco, m museo, n monumento o castello, t teatro, y centro commerciale,
     g municipio e uffici pubblici, b biblioteca, k cinema, c chiesa, s scuola, e mercato, j piscina e palazzetto, d forze dell'ordine, v vigili del fuoco,
     f farmacia, x supermercato, o poste, i asilo. (C comune, Q quartiere, z piazza, w acqua: solo il nome, più sotto) */
  const LUOGHI = { segno: { T: "🚆", M: "Ⓜ️", A: "✈️", H: "🏥", U: "🎓", S: "🏟️", P: "🌳", m: "🏛️", n: "🏰", t: "🎭", y: "🛍️", g: "🏢", b: "📚", k: "🎬", c: "⛪", s: "🏫", e: "🧺", j: "🏊", d: "🚓", v: "🚒", f: "💊", x: "🛒", o: "✉️", i: "🧸", a: "🗿" },
    da: { T: 0.07, A: 0.07, H: 0.16, M: 0.2, U: 0.2, S: 0.2, P: 0.2, m: 0.3, n: 0.3, r: 0.3, t: 0.35, y: 0.35, g: 0.45, b: 0.45, k: 0.45, c: 0.5, s: 0.5, e: 0.5, j: 0.5, d: 0.55, v: 0.55, f: 0.6, x: 0.6, o: 0.6, a: 0.6, i: 0.7 },
    nome: { a: 0.9, c: 0.75, s: 0.75, e: 0.75, j: 0.75, d: 0.9, v: 0.9, f: 0.9, x: 0.9, o: 0.9, i: 1 } };
  /* i riferimenti (23/12/2026, chiesto da Marco: edifici grandi e statue devono aiutare a orientarsi): «a» è una statua o un'opera con un nome; «r» un
     edificio di riferimento senza un tipo suo (un grattacielo, una fabbrica: solo il nome, senza simbolo); un monumento («n») che è una statua ha il simbolo della statua */
  const STATUA = /^(Monumento|Statua|Obelisco|Colonna)(?![\wÀ-ÿ])/;
  /* i punti dei riquadri di dettaglio: simbolo e distanza (solo da molto vicino: sono tanti) */
  const PUNTI = [["to", "🚰", 0.9], ["wc", "🚻", 0.9], ["fo", "⛲", 0.9], ["ar", "🗿", 0.9], ["bv", "🔭", 0.9], ["pb", "📮", 1.3], ["ba", "🏧", 1.3], ["bi", "🚲", 1.5], ["sm", "🚦", 2.4], ["pn", "🪑", 2.4]]; /* semafori e panchine solo da vicinissimo: sono tanti e servono poco */
  /* le classi a superficie, nell'ordine in cui si disegnano (da sotto a sopra) */
  const AREE = ["campi", "prato", "macchia", "bosco", "parco", "cimitero", "sport", "acqua", "piazza", "scuola", "ospedale", "industria", "commercio", "sosta", "cantiere", "isolato", "noto"], AREA = {}; AREE.forEach(c => { AREA[c] = 1; });
  const MINORI = ["residential", "unclassified", "living_street", "pedestrian"], MEDIE = ["tertiary", "tertiary_link"], GRANDI = ["secondary", "secondary_link", "primary", "primary_link", "trunk", "trunk_link", "motorway", "motorway_link"];
  const STRADE = {}; MINORI.concat(MEDIE, GRANDI, ["serv"]).forEach(c => { STRADE[c] = 1; }); /* le classi che hanno un nome da scrivere lungo la linea */
  const TINTE = { chiaro: { fondo: "#eeece6", parco: "#cfe8c4", acqua: "#a9d3f0", ferro: "#9a9a9a", sent: "#c9b99a", luogo: "#5b4a8a", via: "#ffffff", grande: "#f6d98a", testo: "#3a3a3c", alone: "rgba(255,255,255,.9)",
      campi: "#f0eedd", prato: "#deeccf", macchia: "#d3e4c2", bosco: "#bfdcae", cimitero: "#d6dfc9", sport: "#c3e4cf", piazza: "#f7f5ee", scuola: "#f3ebd3", ospedale: "#f6e1e1", industria: "#e6e3ea", commercio: "#f2e6de", sosta: "#e7e7ea", cantiere: "#e9e3d3",
      isolato: "#e3ded4", noto: "#d6b3a3", notoBordo: "#b8907f", edificio: "#d8d1c3", edAlto: "#c3b7a2", edTorre: "#a6967b", edBordo: "#c6bdac", banchina: "#d2d2d8", banBordo: "#b3b3bb", metro: "#c8553d", tram: "#a9a49b", cicl: "#5aa7a0", albero: "#9cc98a", civico: "#8d8a82", acquaTesto: "#3f78ad" },
    scuro: { fondo: "#1b1d20", parco: "#22352a", acqua: "#1d3b55", ferro: "#5c5c60", sent: "#6b6252", luogo: "#b9a8f0", via: "#3b3e44", grande: "#6e5d2c", testo: "#d6d6da", alone: "rgba(0,0,0,.75)",
      campi: "#1f211d", prato: "#1f2d24", macchia: "#1e2f23", bosco: "#1c3324", cimitero: "#252e28", sport: "#1e3a32", piazza: "#26282c", scuola: "#302c21", ospedale: "#35262a", industria: "#25242c", commercio: "#2f2729", sosta: "#24262a", cantiere: "#2b2922",
      isolato: "#22252a", noto: "#5c463f", notoBordo: "#7b6058", edificio: "#2c3036", edAlto: "#3b4149", edTorre: "#4d5560", edBordo: "#3a3f47", banchina: "#3b3e45", banBordo: "#50545c", metro: "#e07a5f", tram: "#6a6d73", cicl: "#3f7d78", albero: "#2f5a37", civico: "#8a8d93", acquaTesto: "#7fb2e0" } };

  function crea(opz) {
    opz = opz || {};
    const el = document.createElement("div"); el.className = "fm-mappa";
    el.innerHTML = `<canvas role="img" aria-label="Mappa: le vie intorno, le fermate e la tua posizione. Si trascina e si ingrandisce con due dita."></canvas><canvas class="fm-mappa-m" aria-hidden="true"></canvas>
      <div class="fm-mappa-t"><button type="button" data-mz="+" aria-label="Avvicina">+</button><button type="button" data-mz="-" aria-label="Allontana">−</button><button type="button" data-mz="c" aria-label="Torna alla tua posizione">◎</button></div>
      <span class="fm-mappa-s" role="status"></span><span class="fm-mappa-f">© OpenStreetMap</span>`;
    const cv = el.querySelector("canvas"), ctx = cv.getContext("2d"), cm = el.querySelector(".fm-mappa-m"), cx = cm.getContext("2d"), st = el.querySelector(".fm-mappa-s"), cred = el.querySelector(".fm-mappa-f");
    const V = { x: 0, y: 0, s: 0.4, pronta: false }, casa = { ll: null, r: 400 }; let W = 0, H = 0, dpr = 1, segni = [], io = null, daFare = false, errore = "", vivo = true, disegni = 0, disegniM = 0, tinta = { scuro: false };
    /* quanta mappa è coperta dalla pagina (tasti in alto, foglio in basso o di lato): il «centro» è quello della parte che si vede */
    let bordi = { su: 0, giu: 0, sx: 0 }; const mezzoX = () => (W + bordi.sx) / 2, mezzoY = () => (H + bordi.su - bordi.giu) / 2, centra = m => { V.x = m[0] - (mezzoX() - W / 2) / V.s; V.y = m[1] + (mezzoY() - H / 2) / V.s; };
    const X = x => W / 2 + (x - V.x) * V.s, Y = y => H / 2 - (y - V.y) * V.s;
    const metri = ll => [(ll[1] - IND.o[1]) * IND.kx, (ll[0] - IND.o[0]) * IND.ky];
    function misura() { const r = el.getBoundingClientRect(), w = Math.round(r.width), h = Math.round(r.height); if (!w || !h) return; dpr = Math.min(3, window.devicePixelRatio || 1);
      if (w !== W || h !== H || cv.width !== Math.round(w * dpr)) { W = w; H = h; cv.width = cm.width = Math.round(w * dpr); cv.height = cm.height = Math.round(h * dpr); } }
    function stretta() { V.s = Math.max(S_MIN, Math.min(S_MAX, V.s)); if (IND && IND.zona) { V.x = Math.max(IND.zona[0], Math.min(IND.zona[2], V.x)); V.y = Math.max(IND.zona[1], Math.min(IND.zona[3], V.y)); } }
    /* col dito giù, se ridisegnando si va sotto i 25 fotogrammi al secondo (schermi grandi, telefoni lenti) si sposta il disegno già fatto, che non costa
       niente, e lo si rifà ogni tanto (al più ogni quattro decimi di secondo) e appena il dito si alza. Dove il telefono ce la fa si ridisegna sempre: anche
       col risparmio energetico, che di fotogrammi ne fa trenta comunque */
    let fatto = null, sposta = 0; /* fatto: con quale vista è stato fatto il disegno; sposta: fino a quando si sposta e basta */
    function chiedi() { if (daFare) return; daFare = true; requestAnimationFrame(ora => { daFare = false; if (!vivo) return;
      if (dita.size && fatto && ora < sposta) { const k = V.s / fatto.s; cv.style.transform = `translate(${W / 2 * (1 - k) + (fatto.x - V.x) * V.s}px,${H / 2 * (1 - k) - (fatto.y - V.y) * V.s}px) scale(${k})`; disegnaM(performance.now()); chiedi(); return; }
      disegna(); if (dita.size) requestAnimationFrame(poi => { sposta = poi - ora > 40 ? poi + Math.min(400, 3 * (poi - ora)) : 0; }); }); }
    /* i riquadri che servono per quello che si vede adesso (da lontano: solo la città) */
    function servono() { if (!IND || V.s < LONTANO) return []; const L = IND.lato, out = [], a = Math.floor((V.x - W / 2 / V.s) / L), b = Math.floor((V.x + W / 2 / V.s) / L), c = Math.floor((V.y - H / 2 / V.s) / L), d = Math.floor((V.y + H / 2 / V.s) / L);
      for (let i = a; i <= b; i++) for (let j = c; j <= d; j++) { const k = i + "_" + j; if (IND.set.has(k)) out.push(k); } return out.length > MAX_RIQUADRI ? [] : out; }
    /* i riquadri di dettaglio (edifici, alberi, punti) e dei civici che servono adesso: solo da vicino, solo dove esistono */
    function servonoD(civici) { if (!IND || V.s < (civici ? S_CIVICI : S_DETT)) return []; const set = civici ? IND.setN : IND.setD; if (!set.size) return [];
      const L = IND.latoD, out = [], a = Math.floor((V.x - W / 2 / V.s) / L), b = Math.floor((V.x + W / 2 / V.s) / L), c = Math.floor((V.y - H / 2 / V.s) / L), d = Math.floor((V.y + H / 2 / V.s) / L);
      for (let i = a; i <= b; i++) for (let j = c; j <= d; j++) { const k = i + "_" + j; if (set.has(k)) out.push(k); } return out.length > MAX_RIQUADRI ? [] : out; }
    function caricaD(civici) { const M = civici ? CIV : DETT, lista = servonoD(civici);
      lista.forEach(k => { if (M[k]) { M[k].usato = disegni; if (M[k].stato !== "ko" || Date.now() < M[k].poi) return; } const t = M[k] = { stato: "in corso", usato: disegni }, ij = k.split("_");
        /* un riquadro di dettaglio che non arriva non si richiede a ogni disegno: si riprova dopo mezzo minuto (la mappa di base c'è comunque) */
        file(BASE + (civici ? "n/" : "d/") + k + ".json?v=" + IND.v).then(d => { Object.assign(t, civici ? apriCiv(d) : apriDett(d, +ij[0] * IND.latoD, +ij[1] * IND.latoD), { stato: "ok" }); }).catch(() => { t.stato = "ko"; t.poi = Date.now() + ASPETTA; }).finally(chiedi); });
      /* i riquadri di dettaglio pesano in memoria: se ne tengono pochi, via quelli guardati da più tempo */
      const tutti = Object.keys(M); if (tutti.length > MAX_DETT) tutti.filter(k => lista.indexOf(k) < 0 && M[k].stato === "ok").sort((a, b) => M[a].usato - M[b].usato).slice(0, tutti.length - MAX_DETT).forEach(k => { delete M[k]; }); return lista; }
    function carica() {
      if (!IND) return; const lontano = V.s < LONTANO, lista = servono();
      if ((lontano || !lista.length) && !CITTA && !cittaIn && Date.now() >= cittaPoi) cittaIn = file(BASE + "citta.json?v=" + IND.v).then(d => { CITTA = apri(d, IND.u, 0, 0); errore = ""; }).catch(() => { cittaPoi = Date.now() + ASPETTA; nonArriva(); }).finally(() => { cittaIn = null; chiedi(); });
      lista.forEach(k => { if (TESS[k] && (TESS[k].stato !== "ko" || Date.now() < TESS[k].poi)) return; const t = TESS[k] = { stato: "in corso" }, ij = k.split("_");
        file(BASE + k + ".json?v=" + IND.v).then(d => { Object.assign(t, apri(d, IND.u, +ij[0] * IND.lato, +ij[1] * IND.lato), { stato: "ok" }); errore = ""; }).catch(() => { t.stato = "ko"; t.poi = Date.now() + ASPETTA; nonArriva(); }).finally(chiedi); });
    }
    /* un pezzo non arriva: si dice, e si ridisegna (quindi si richiede) dopo mezzo minuto; se torna la rete subito */
    let riprovaIn = 0; function nonArriva() { errore = navigator.onLine === false ? "Manca la rete: si vede solo la parte già scaricata." : "Un pezzo di mappa non arriva: riprovo tra poco."; if (!riprovaIn) riprovaIn = setTimeout(() => { riprovaIn = 0; chiedi(); }, ASPETTA + 500); }
    const reteTorna = () => { if (!vivo) return; [TESS, DETT, CIV].forEach(M => Object.keys(M).forEach(k => { if (M[k].stato === "ko") delete M[k]; })); cittaPoi = 0; errore = ""; chiedi(); }; addEventListener("online", reteTorna);
    function linee(pezzi, nomi, colore, largo, tratteggio) { ctx.beginPath(); let n = 0;
      pezzi.forEach(t => nomi.forEach(c => (t.per[c] || []).forEach(P => { n++; ctx.moveTo(X(P[0]), Y(P[1])); for (let i = 2; i < P.length; i += 2) ctx.lineTo(X(P[i]), Y(P[i + 1])); })));
      if (!n) return; ctx.strokeStyle = colore; ctx.lineWidth = largo; ctx.setLineDash(tratteggio || []); ctx.stroke(); ctx.setLineDash([]); }
    /* il foglio spostato sul bordo di un riquadro: le forme sono in metri da lì (x verso est, y verso nord) */
    const foglio = t => ctx.setTransform(dpr * V.s, 0, 0, -dpr * V.s, dpr * (W / 2 + (t.ox - V.x) * V.s), dpr * (H / 2 - (t.oy - V.y) * V.s)), dritto = () => ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    function superfici(pezzi, classe, colore) { let n = 0; ctx.fillStyle = colore; pezzi.forEach(t => { const f = t.forme && t.forme[classe]; if (!f) return; n++; foglio(t); ctx.fill(f, "nonzero"); }); if (n) dritto(); }
    function disegna() {
      misura(); if (!W || !H) return; carica(); disegni++; const t0 = performance.now(); fatto = { x: V.x, y: V.y, s: V.s }; cv.style.transform = "";
      const cs = getComputedStyle(el), scuro = el.dataset.tema ? el.dataset.tema === "scuro" : (() => { const m = /(\d+)\D+(\d+)\D+(\d+)/.exec(cs.color || ""); return m ? (+m[1] + +m[2] + +m[3]) / 3 > 140 : false; })(), T = scuro ? TINTE.scuro : TINTE.chiaro, acc = (cs.getPropertyValue("--a") || cs.getPropertyValue("--fm-acc") || "").trim() || "#0a84ff";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.fillStyle = T.fondo; ctx.fillRect(0, 0, W, H); ctx.lineCap = "round"; ctx.lineJoin = "round";
      const vicini = servono().map(k => TESS[k]).filter(t => t && t.stato === "ok"), mancano = servono().length - vicini.length, lontano = V.s < LONTANO || !servono().length;
      const pezzi = lontano ? (CITTA ? [CITTA] : []) : vicini.length ? vicini : (CITTA ? [CITTA] : []), s = V.s;
      /* le superfici, da sotto a sopra; gli isolati (i blocchi di case) solo quando sono abbastanza grandi da leggersi */
      AREE.forEach(c => { if ((c === "isolato" && (lontano || s < S_ISOLATI)) || (c === "noto" && (lontano || s < S_NOTI))) return; superfici(pezzi, c, T[c]); if (c === "acqua") { linee(pezzi, ["rio"], T.acqua, Math.max(1.5, 6 * s)); if (!lontano && s >= 0.3) linee(pezzi, ["fosso"], T.acqua, 1); } });
      /* da vicino, dove ci sono: gli edifici uno per uno (col bordo quando si è abbastanza vicini da distinguerlo) */
      const dett = lontano ? [] : caricaD(false).map(k => DETT[k]).filter(t => t && t.stato === "ok"), civ = lontano ? [] : caricaD(true).map(k => CIV[k]).filter(t => t && t.stato === "ok"); let edifici = 0, alberi = 0, punti = 0, civici = 0;
      if (dett.length) { dett.forEach(t => { edifici += t.nEd; [["ed", T.edificio, T.edBordo], ["ea", T.edAlto, T.edBordo], ["en", T.noto, T.notoBordo], ["et", T.edTorre, T.edBordo]].forEach(([ch, tinta, bordo]) => { if (!t[ch]) return; foglio(t); ctx.fillStyle = tinta; ctx.fill(t[ch], "nonzero"); if (s >= 0.9) { ctx.strokeStyle = bordo; ctx.lineWidth = 0.7 / s; ctx.stroke(t[ch]); } }); }); dritto(); }
      linee(pezzi, ["f"], T.ferro, 1.2, [5, 3]);
      if (!lontano && s >= 0.6) { linee(pezzi, ["sent"], T.sent, 1.1, [3, 3]); linee(pezzi, ["scale"], T.sent, 2.4, [1.5, 1.5]); } /* i vialetti da 0,6: nelle piazze, ora disegnate, a media distanza erano solo rumore */
      if (!lontano && s >= 0.3) linee(pezzi, ["cicl"], T.cicl, 1.2, [4, 2.5]);
      if (!lontano && s >= 0.22) linee(pezzi, ["serv"], T.via, Math.max(0.8, 3.5 * s));
      if (!lontano) { linee(pezzi, MINORI, T.via, Math.max(1, 7 * s)); linee(pezzi, MEDIE, T.via, Math.max(1.6, 10 * s)); }
      else linee(pezzi, MEDIE, T.via, 1);
      linee(pezzi, GRANDI, T.grande, lontano ? Math.max(1, Math.min(3, 40 * s)) : Math.max(2, 13 * s));
      /* i binari del tram sopra le strade (corrono in mezzo ai corsi: sotto non si vedrebbero); il tracciato della metro, che è sotto terra, tratteggiato */
      if (!lontano && s >= 0.2) linee(pezzi, ["tram"], T.tram, 1);
      if (!lontano && s >= 0.1) { ctx.globalAlpha = 0.8; ctx.lineCap = "butt"; linee(pezzi, ["metro"], T.metro, s >= 0.3 ? 2.2 : 1.6, [7, 5]); ctx.lineCap = "round"; ctx.globalAlpha = 1; } /* punte dritte: con quelle tonde i vuoti del tratteggio si chiudono */
      /* le banchine di tram e treni, da vicino: stanno in mezzo ai corsi, quindi sopra le strade */
      if (dett.length) { let n = 0; ctx.fillStyle = T.banchina; ctx.strokeStyle = T.banBordo; dett.forEach(t => { if (!t.bn) return; n++; foglio(t); ctx.fill(t.bn, "nonzero"); ctx.lineWidth = 0.6 / s; ctx.stroke(t.bn); }); if (n) dritto(); }
      /* gli alberi (un puntino verde) e i filari, da vicino */
      if (dett.length && s >= S_ALBERI) { const rr = Math.max(1.3, Math.min(3.4, 2.2 * s)); ctx.beginPath();
        dett.forEach(t => { const A = t.al; if (A) for (let i = 0; i < A.length; i += 2) { const x = X(A[i]), y = Y(A[i + 1]); if (x < -4 || x > W + 4 || y < -4 || y > H + 4) continue; alberi++; ctx.moveTo(x + rr, y); ctx.arc(x, y, rr, 0, 7); } }); ctx.fillStyle = T.albero; ctx.fill();
        ctx.beginPath(); dett.forEach(t => (t.fi || []).forEach(P => { ctx.moveTo(X(P[0]), Y(P[1])); for (let i = 2; i < P.length; i += 2) ctx.lineTo(X(P[i]), Y(P[i + 1])); })); ctx.strokeStyle = T.albero; ctx.lineWidth = rr * 1.7; ctx.setLineDash([0.1, rr * 3.2]); ctx.stroke(); ctx.setLineDash([]); }
      /* da molto vicino gli attraversamenti pedonali: tre righine sulla strada (sotto le scritte) */
      if (dett.length && s >= 1.1) { ctx.beginPath(); dett.forEach(t => { const A = t.pt.st; if (A) for (let i = 0; i < A.length; i += 2) { const x = X(A[i]), y = Y(A[i + 1]); if (x < 0 || x > W || y < 0 || y > H) continue; punti++; for (let k = -1; k <= 1; k++) { ctx.moveTo(x - 3.5, y + k * 2.6); ctx.lineTo(x + 3.5, y + k * 2.6); } } });
        ctx.strokeStyle = scuro ? "#77777c" : "#a3a09a"; ctx.lineWidth = 1.2; ctx.stroke(); }
      /* le scritte. Ognuna occupa una fila di cerchi lungo il testo (non un cerchio solo largo quanto la scritta): due nomi inclinati, vicini
         ma non sovrapposti, ci stanno tutti e due. Prima i luoghi, poi i nomi delle vie principali, poi quelli delle altre (dal 23/12/2026
         già a media distanza, più piccoli); una scritta sta solo dove la via è abbastanza lunga, tutta dentro la mappa e non sotto i tasti */
      let scritte = 0, luoghi = 0; const messe = [], F = "-apple-system,system-ui,sans-serif";
      /* dove non si scrive: sotto i tasti, sotto la riga delle fonti e sotto quello che la pagina tiene sopra la mappa (opz.copre) */
      const R0 = el.getBoundingClientRect(), buchi = [...el.children].filter(c => c.tagName !== "CANVAS").concat(typeof opz.copre === "function" ? opz.copre() : []).map(c => c.getBoundingClientRect()).filter(r => r.width && r.height).map(r => [r.left - R0.left - 3, r.top - R0.top - 3, r.right - R0.left + 3, r.bottom - R0.top + 3]);
      const coperto = (x, y, mx, my) => buchi.some(b => x + mx > b[0] && x - mx < b[2] && y + my > b[1] && y - my < b[3]);
      const fila = (x, y, a, w, rr) => { const n = Math.max(1, Math.ceil(w / (rr * 1.5))), P = new Float32Array(n * 2), c = Math.cos(a), q = Math.sin(a); for (let i = 0; i < n; i++) { const d = n === 1 ? 0 : (i / (n - 1) - 0.5) * Math.max(0, w - rr); P[2 * i] = x + c * d; P[2 * i + 1] = y + q * d; } return P; };
      const libera = (P, rr, x, y, r) => { for (let k = 0; k < messe.length; k++) { const m = messe[k], lim = m.rr + rr + 2; if (Math.abs(m.x - x) > m.r + r + lim || Math.abs(m.y - y) > m.r + r + lim) continue;
          for (let i = 0; i < P.length; i += 2) for (let j = 0; j < m.P.length; j += 2) { const dx = P[i] - m.P[j], dy = P[i + 1] - m.P[j + 1]; if (dx * dx + dy * dy < lim * lim) return false; } } return true; };
      const occupa = (P, rr, x, y, r, n) => messe.push({ P, rr, x, y, r, n });
      const sta = (x, y, a, w) => [-1, 0, 1].every(k => { const px = x + Math.cos(a) * k * w / 2, py = y + Math.sin(a) * k * w / 2; return px > 5 && px < W - 5 && py > 7 && py < H - 7 && !coperto(px, py, 5, 6); });
      /* i luoghi e i nomi, a giri: prima quello che orienta (comuni, stazioni, ospedali, i nomi dei corsi), poi il resto, i più importanti per primi.
         Così un cinema non toglie il posto al nome di un corso, e una via piccola non lo toglie a un museo (regola di Marco: i dettagli si pesano
         con la leggibilità). Chi arriva dopo e trova il posto occupato semplicemente non si scrive */
      const SEGNO = LUOGHI.segno, DA = LUOGHI.da, NOME = LUOGHI.nome, tutti = []; pezzi.forEach(t => (t.L || []).forEach(l => { const x = X(l.x), y = Y(l.y); if (x > -60 && x < W + 60 && y > -20 && y < H + 20) tutti.push(l); }));
      ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.strokeStyle = T.alone;
      const metti = (testo, x, y, font, colore, segno) => { ctx.font = font; const w = testo ? ctx.measureText(testo).width : 0, yt = segno ? y + 13 : y;
        if (x - w / 2 < 4 || x + w / 2 > W - 4 || yt < 8 || yt > H - 8 || coperto(x, segno ? y + 5 : y, w / 2, segno ? 14 : 7)) return;
        if (!testo) { /* solo il simbolo (i luoghi piccoli finché non si è vicini): un cerchio solo */
          if (x < 10 || x > W - 10 || y < 10 || y > H - 10 || coperto(x, y, 8, 8)) return; const Q = new Float32Array([x, y]); if (!libera(Q, 8, x, y, 8)) return;
          ctx.font = "12px " + F; ctx.fillStyle = T.testo; ctx.fillText(segno, x, y); occupa(Q, 8, x, y, 8, ""); luoghi++; return; }
        let P = fila(x, yt, 0, w, 7); if (segno) { const Q = new Float32Array(P.length + 2); Q.set(P); Q[P.length] = x; Q[P.length + 1] = y - 2; P = Q; }
        if (!libera(P, 7, x, yt, w / 2 + 9)) return;
        if (segno) { ctx.font = "13px " + F; ctx.fillStyle = T.testo; ctx.fillText(segno, x, y); ctx.font = font; }
        ctx.lineWidth = 3; ctx.strokeText(testo, x, yt); ctx.fillStyle = colore; ctx.fillText(testo, x, yt); occupa(P, 7, x, yt, w / 2 + 9, testo); luoghi++; };
      /* i luoghi col simbolo di certi tipi, nell'ordine dato: da lontano solo il simbolo, il nome da NOME in su */
      const posti = (tipi, filtro) => { if (lontano) return; tipi.split("").forEach(k => { if (DA[k] == null || s < DA[k]) return; tutti.forEach(l => { if (l.t !== k || (filtro && !filtro(l))) return; const n = luoghi, x = X(l.x), y = Y(l.y), testo = NOME[k] && s < NOME[k] ? "" : l.n;
        metti(testo, x, y, "600 10.5px " + F, T.luogo, k === "n" && STATUA.test(l.n) ? SEGNO.a : SEGNO[k]);
        /* un parco è un'area: se il suo punto è occupato (di solito dal nome di un corso) il nome si sposta poco più in là, restando dentro i parchi grandi */
        if (k === "P" && luoghi === n && l.w >= GRANDE) { const g = Math.min(46, Math.sqrt(l.w) * s * 0.3); [[0, -g], [0, g], [g, 0], [-g, 0]].some(d => { metti(testo, x + d[0], y + d[1], "600 10.5px " + F, T.luogo, SEGNO[k]); return luoghi !== n; }); } }); }); };
      const quartieri = da => { if (lontano) return; tutti.filter(l => l.t === "Q" && (da(l.w || 0))).sort((a, b) => b.w - a.w).forEach(l => metti(l.n.toUpperCase(), X(l.x), Y(l.y), "600 10px " + F, scuro ? "#8e8e93" : "#8a8a8e")); };
      const GRANDE = 25000; /* un parco grande (in metri quadrati) si nomina già a media distanza; i giardini piccoli solo da vicino */
      let giri = [], primo = () => {}, secondo = () => {};
      if (!lontano && s >= 0.11) { ctx.lineWidth = 3; ctx.fillStyle = T.testo;
        /* le vie principali sempre; le altre da S_NOMI in su: piccole e più chiare finché si è a media distanza, piene da vicino */
        giri = [[true, "600 12px ", 6.5, 1]]; if (s >= S_NOMI) giri.push([false, s < 0.42 ? "10px " : "11px ", s < 0.42 ? 5.5 : 6, s < 0.42 ? 0.78 : 1]);
        const scrivi = (n, x, y, a, w, rr, velo) => { const P = fila(x, y, a, w, rr); occupa(P, rr, x, y, w / 2 + rr, n);
          ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.strokeText(n, 0, 0); ctx.globalAlpha = velo; ctx.fillText(n, 0, 0); ctx.restore(); scritte++; };
        const stesso = (n, x, y, d2) => messe.some(m => m.n === n && (m.x - x) * (m.x - x) + (m.y - y) * (m.y - y) < d2);
        /* per ogni giro: prima i punti già pronti nei dati, poi (sotto) il tratto più lungo che si vede; le vie principali finiscono
           tutti e due i passaggi prima che comincino le altre, così un nome piccolo non toglie il posto a un corso */
        primo = ([princ, font, rr, velo]) => { ctx.font = font + F;
          vicini.forEach(t => t.E.forEach(e => { if (e.p !== princ) return; const x = X(e.x), y = Y(e.y); if (x < -40 || x > W + 40 || y < -20 || y > H + 20) return;
            const w = ctx.measureText(e.n).width; if (e.l * s < w + 10) return;
            let a = -e.a; while (a > 90) a -= 180; while (a <= -90) a += 180; a = a * Math.PI / 180;
            if (stesso(e.n, x, y, 190 * 190) || !sta(x, y, a, w) || !libera(fila(x, y, a, w, rr), rr, x, y, w / 2 + rr)) return;
            scrivi(e.n, x, y, a, w, rr, velo); })); };
        /* da molto vicino il punto della scritta è spesso fuori dal riquadro: il nome si mette allora sul tratto più lungo che si vede */
        secondo = ([princ, font, rr, velo]) => { ctx.font = font + F; const pezzi_ = {}, meglio = {};
          vicini.forEach(t => Object.keys(t.per).forEach(c => { if (!STRADE[c]) return; t.per[c].forEach(P => { if (!P.n || P.g !== princ) return;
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
          Object.keys(meglio).sort((p, q) => meglio[q].l - meglio[p].l).forEach(n => { const e = meglio[n], w = ctx.measureText(n).width; if (e.l < w + 10) return;
            let a = e.a; while (a > Math.PI / 2) a -= Math.PI; while (a <= -Math.PI / 2) a += Math.PI;
            if (messe.some(m => m.n === n)) return;
            /* se in mezzo al tratto il posto è preso, la scritta scivola lungo la via (restando sul tratto) fino al primo posto libero */
            const gioco = e.l - w - 10, ux = Math.cos(e.a), uy = Math.sin(e.a);
            for (const f of [0, -0.3, 0.3, -0.46, 0.46]) { const x = e.x + ux * f * gioco, y = e.y + uy * f * gioco;
              if (sta(x, y, a, w) && libera(fila(x, y, a, w, rr), rr, x, y, w / 2 + rr)) { scrivi(n, x, y, a, w, rr, velo); return; } } }); };
      }
      const vie = g => { if (!g) return; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineWidth = 3; ctx.strokeStyle = T.alone; ctx.fillStyle = T.testo; primo(g); secondo(g); };
      /* 1. i comuni, poi stazioni, aeroporto, ospedali, metro, università, stadi, e l'acqua col suo nome (corsivo azzurro) */
      tutti.filter(l => l.t === "C").sort((a, b) => b.w - a.w).forEach(l => { if (s >= 0.5 || (s < 0.03 && l.w < 15000) || (s < 0.06 && l.w < 5000)) return; metti(l.n, X(l.x), Y(l.y), "700 " + (l.w > 100000 ? 14 : 12) + "px " + F, T.testo); });
      posti("TAHMUS"); if (!lontano && s >= 0.12) tutti.forEach(l => { if (l.t === "w") metti(l.n, X(l.x), Y(l.y), "italic 11px " + F, T.acquaTesto); });
      /* 2. i nomi delle vie principali */
      vie(giri[0]);
      /* 3. i quartieri grandi, i parchi grandi, musei, monumenti, teatri, e le piazze col loro nome */
      quartieri(w => w >= 2 ? s >= 0.1 && s < 0.5 : w === 1 && s >= 0.1 && s < 0.7); posti("P", l => !l.w || l.w >= GRANDE); posti("mnrty");
      if (!lontano && s >= 0.25) tutti.forEach(l => { if (l.t === "z") metti(l.n, X(l.x), Y(l.y), "600 11px " + F, T.testo); });
      /* 4. i nomi delle altre vie */
      vie(giri[1]);
      /* 5. il resto: i giardini piccoli, uffici, biblioteche, cinema, chiese, scuole, mercati… e i quartieri piccoli */
      if (s >= 0.45) posti("P", l => l.w && l.w < GRANDE); posti("agbkcsejdvfxoi"); quartieri(w => w === 0 && s >= 0.32 && s < 0.9);
      /* da molto vicino: fontanelle, bagni, fontane… col loro simbolo, se c'è posto */
      if (dett.length && s >= 0.9) { ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.font = "11px " + F; ctx.fillStyle = T.testo;
        PUNTI.forEach(([k, segno, da]) => { if (s < da) return; dett.forEach(t => { const A = t.pt[k]; if (A) for (let i = 0; i < A.length; i += 2) { const x = X(A[i]), y = Y(A[i + 1]); if (x < 10 || x > W - 10 || y < 10 || y > H - 10 || coperto(x, y, 7, 7)) continue;
          const Q = new Float32Array([x, y]); if (!libera(Q, 7, x, y, 7)) continue; ctx.fillText(segno, x, y); occupa(Q, 7, x, y, 7, ""); punti++; } }); }); }
      /* i numeri civici, da vicinissimo: piccoli e grigi, solo dove non coprono altro */
      if (civ.length) { ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.font = "9.5px " + F; ctx.fillStyle = T.civico; ctx.strokeStyle = T.alone; ctx.lineWidth = 2;
        civ.forEach(t => { for (let i = 0; i < t.n.length && civici < 260; i++) { const q = t.n[i], x = X(q[0]), y = Y(q[1]); if (x < 8 || x > W - 8 || y < 8 || y > H - 8 || coperto(x, y, 8, 6)) continue;
          const w = q[2].length * 5.2 + 2, P = fila(x, y, 0, w, 5); if (!libera(P, 5, x, y, w / 2 + 5)) continue; ctx.strokeText(q[2], x, y); ctx.fillText(q[2], x, y); occupa(P, 5, x, y, w / 2 + 5, ""); civici++; } }); }
      /* le fermate (cerchio col numero) e io (punto blu); da vicino anche tutte le altre fermate, più piccole */
      ctx.textAlign = "center"; ctx.textBaseline = "middle"; let altre = 0;
      if (s >= S_ALTRE) { const gr = s >= 1.1; ctx.font = "700 8px -apple-system,system-ui,sans-serif"; tutte.forEach(g => { const x = X(g.x), y = Y(g.y); if (x < -12 || x > W + 12 || y < -12 || y > H + 12) return; altre++;
        ctx.beginPath(); ctx.arc(x, y, gr ? 10 : 4.5, 0, 7); ctx.fillStyle = T.fondo; ctx.fill(); ctx.lineWidth = gr ? 2 : 1.8; ctx.strokeStyle = acc; ctx.stroke(); if (gr) { ctx.fillStyle = T.testo; ctx.fillText(String(g.id).slice(0, 4), x, y + .5); } }); }
      segni.forEach(g => { const x = X(g.x), y = Y(g.y); if (x < -20 || x > W + 20 || y < -20 || y > H + 20) return; ctx.beginPath(); ctx.arc(x, y, g.sel ? 14 : 11, 0, 7); ctx.fillStyle = acc; ctx.fill(); ctx.lineWidth = g.sel ? 3 : 1.5; ctx.strokeStyle = "#fff"; ctx.stroke();
        ctx.fillStyle = "#fff"; ctx.font = "700 " + (g.sel ? 10 : 8.5) + "px -apple-system,system-ui,sans-serif"; ctx.fillText(String(g.testo || "").slice(0, 4), x, y + .5); });
      tinta = { scuro };
      const testo = errore || (mancano > 0 || (lontano && !CITTA) ? "Carico la mappa…" : ""); if (st.textContent !== testo) st.textContent = testo;
      const fonti = [IND && IND.credito, opz.fonti].filter(Boolean).join(" · "); if (fonti && cred.textContent !== fonti) cred.textContent = fonti; /* da dove vengono i dati: lo dicono l'indice e la pagina */
      el._ultimo = { scritte, luoghi, pezzi: pezzi.length, lontano, altre, edifici, alberi, punti, civici, scuro, ms: performance.now() - t0 }; /* ms: quanto è durato il disegno (per le prove e per accorgersi di una mappa pesante) */
      disegnaM(performance.now());
    }
    /* i mezzi in movimento e il punto blu stanno su una tela loro, sopra la mappa (27/12/2026): a ogni posizione nuova si ridisegna solo quella, la
       città sotto resta com'è. Un mezzo che si sposta scivola in un secondo dalla posizione di prima a quella nuova: tutte e due vere, non si
       indovina dove andrà. Niente scivolate per chi ha «Riduci movimento», per i salti di più di 600 metri e per le posizioni solo ricordate.
       Quando nessuno si muove non si disegna niente */
    const SCIVOLA = 1000, calmo = (() => { try { return matchMedia("(prefers-reduced-motion:reduce)"); } catch (e) { return null; } })();
    const dove = (g, ora) => { const k = g.t ? 1 - Math.min(1, (ora - g.t) / SCIVOLA) : 0, e = k * k * (3 - 2 * k); return [X(g.x + g.dx * e), Y(g.y + g.dy * e)]; };
    let daFareM = false, dipinta = 0;
    function chiediM() { if (daFareM) return; daFareM = true; requestAnimationFrame(function giro() { if (!vivo) return; const ora = performance.now(); if (ora - dipinta < 30) { requestAnimationFrame(giro); return; } daFareM = false; disegnaM(ora); }); } /* trenta volte al secondo bastano, e la batteria ringrazia */
    /* una targhetta col numero della linea e una punta dalla parte verso cui va (dir: gradi da nord, in senso orario); sbiadita finché la posizione
       è solo l'ultima che il server ricorda */
    function disegnaM(ora) { if (!W || !H) return; dipinta = ora; disegniM++; let nMezzi = 0, puntini = 0, muove = false; const scuro = tinta.scuro;
      cx.setTransform(dpr, 0, 0, dpr, 0, 0); cx.clearRect(0, 0, W, H); cx.textAlign = "center"; cx.textBaseline = "middle"; cx.lineJoin = "round"; cx.font = "700 11px -apple-system,system-ui,sans-serif"; const fondo = scuro ? "#f2f2f7" : "#1f2937", ct = scuro ? "#1c1c1e" : "#fff";
      /* prima quelli delle altre linee (da lontano solo un puntino), sopra quelli delle linee delle fermate in elenco */
      [false, true].forEach(mia => mezzi.forEach(g => { if (g.mia !== mia) return; const q = dove(g, ora), x = q[0], y = q[1]; if (x < -30 || x > W + 30 || y < -20 || y > H + 20) return; if (ora - g.t < SCIVOLA && g.t) muove = true;
        cx.globalAlpha = g.vivo ? 1 : 0.45; cx.fillStyle = fondo; cx.lineWidth = 1.5; cx.strokeStyle = scuro ? "#1c1c1e" : "#fff";
        if (!mia && V.s < S_MEZZI) { puntini++; cx.beginPath(); cx.arc(x, y, 3, 0, 7); cx.fill(); cx.lineWidth = 1; cx.stroke(); cx.globalAlpha = 1; return; }
        nMezzi++; const t = String(g.testo || "").slice(0, 6), w = Math.max(22, cx.measureText(t).width + 10), h = 18, r = 7;
        /* la punta parte dal bordo della targhetta, nel punto dove la direzione lo attraversa (così resta attaccata anche in diagonale) */
        if (typeof g.dir === "number" && isFinite(g.dir)) { const a = g.dir * Math.PI / 180, ux = Math.sin(a), uy = -Math.cos(a), d = Math.min(w / 2 / Math.max(1e-6, Math.abs(ux)), h / 2 / Math.max(1e-6, Math.abs(uy))) - 2;
          cx.beginPath(); cx.moveTo(x + ux * (d + 9), y + uy * (d + 9)); cx.lineTo(x + ux * d - uy * 6, y + uy * d + ux * 6); cx.lineTo(x + ux * d + uy * 6, y + uy * d - ux * 6); cx.closePath(); cx.fill(); }
        cx.beginPath(); cx.moveTo(x - w / 2 + r, y - h / 2); cx.arcTo(x + w / 2, y - h / 2, x + w / 2, y + h / 2, r); cx.arcTo(x + w / 2, y + h / 2, x - w / 2, y + h / 2, r); cx.arcTo(x - w / 2, y + h / 2, x - w / 2, y - h / 2, r); cx.arcTo(x - w / 2, y - h / 2, x + w / 2, y - h / 2, r); cx.closePath();
        cx.fill(); cx.stroke(); cx.fillStyle = ct; cx.fillText(t, x, y + .5); cx.globalAlpha = 1; }));
      if (io) { const x = X(io[0]), y = Y(io[1]); cx.beginPath(); cx.arc(x, y, 7, 0, 7); cx.fillStyle = "#0a84ff"; cx.fill(); cx.lineWidth = 2.5; cx.strokeStyle = "#fff"; cx.stroke(); }
      if (el._ultimo) Object.assign(el._ultimo, { mezzi: nMezzi, puntini }); if (muove) chiediM(); }
    /* trascinare con un dito, ingrandire con due (o con la rotella); un tocco fermo su una fermata la sceglie */
    const dita = new Map(); let mossa = 0, prima = null, spostata = false; /* spostata: qualcuno ha trascinato o ingrandito la mappa dopo l'ultima volta che è stata centrata */
    const pt = e => { const r = el.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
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
      if (b.dataset.mz === "c") { if (typeof opz.qui === "function") try { opz.qui(); } catch (x) {} if (casa.ll) torna(); } else zoom(b.dataset.mz === "+" ? 1.6 : 0.625, mezzoX(), mezzoY()); });
    function torna() { if (!IND || !casa.ll) return; spostata = false; misura(); V.s = Math.min((W || 340) - bordi.sx, (H || 340) - bordi.su - bordi.giu) / 2 / Math.max(80, casa.r); V.pronta = true; stretta(); centra(metri(casa.ll)); stretta(); chiedi(); }
    let oss = null; try { oss = new ResizeObserver(() => chiedi()); oss.observe(el); } catch (e) {}
    const pronto = indice(opz.base || "mappa/").then(() => { if (casa.ll && !V.pronta) torna(); aggSegni(); chiedi(); if (typeof opz.pronta === "function") try { opz.pronta(); } catch (e) {} setTimeout(scorta, 2500); /* la scorta parte poco dopo: prima quello che si sta guardando */ }).catch(() => { errore = "La mappa non è disponibile adesso."; st.textContent = errore; if (typeof opz.ko === "function") try { opz.ko(); } catch (e) {} });
    let grezzi = [], ioLL = null, tutteLL = [], tutte = [], mezziLL = [], mezzi = [];
    function aggMezzi() { if (!IND) return; const ora = performance.now(), prima = new Map(mezzi.map(g => [g.id, g]));
      mezzi = mezziLL.map(g => { const m = metri([g.lat, g.lon]), v = prima.get(g.id), n = { id: g.id, testo: g.testo, dir: g.dir, vivo: g.vivo !== false, mia: g.mia !== false, x: m[0], y: m[1], dx: 0, dy: 0, t: 0 };
        if (v && v.x === n.x && v.y === n.y) { n.dx = v.dx; n.dy = v.dy; n.t = v.t; } /* sta ancora arrivando */
        else if (v && n.vivo && !(calmo && calmo.matches)) { const q = dove(v, ora), dx = V.x + (q[0] - W / 2) / V.s - n.x, dy = V.y - (q[1] - H / 2) / V.s - n.y; if (Math.hypot(dx, dy) < 600) { n.dx = dx; n.dy = dy; n.t = ora; } }
        return n; }); }
    function aggSegni() { if (!IND) return; segni = grezzi.map(g => { const m = metri([g.lat, g.lon]); return { id: g.id, testo: g.testo, sel: !!g.sel, x: m[0], y: m[1] }; }); io = ioLL ? metri(ioLL) : null;
      const miei = new Set(segni.map(g => String(g.id))); tutte = tutteLL.filter(g => !miei.has(String(g.id))).map(g => { const m = metri([g.lat, g.lon]); return { id: g.id, x: m[0], y: m[1] }; }); aggMezzi(); }
    return el._mappa = { el, pronto,
      /* dove guardare: la prima volta ci si mette lì; dopo, la vista resta dove l'ha lasciata chi la usa (il tasto ◎ ci torna) */
      vista(lat, lon, raggio, forza) { casa.ll = [lat, lon]; casa.r = raggio || 400; if (IND && (forza || !V.pronta)) torna(); },
      segni(lista, me) { grezzi = lista || []; ioLL = me || null; aggSegni(); chiedi(); },
      /* tutte le fermate che l'app conosce: da vicino si vedono (pallini piccoli) anche quelle fuori dall'elenco, e si possono toccare */
      tutte(lista) { tutteLL = lista || []; aggSegni(); chiedi(); },
      mezzi(lista) { mezziLL = lista || []; aggMezzi(); chiediM(); },
      /* quanto copre la pagina: su, giu, sx (a sinistra). Vale da qui in poi: la mappa non si muove da sola */
      margini(b) { bordi = Object.assign({ su: 0, giu: 0, sx: 0 }, b); },
      /* porta un punto nella parte che si vede, alla stessa distanza; se si vede già non si muove niente */
      mostra(lat, lon) { if (!IND || !V.pronta) return; misura(); const m = metri([lat, lon]), x = X(m[0]), y = Y(m[1]); if (x > bordi.sx + 24 && x < W - 60 && y > bordi.su + 24 && y < H - bordi.giu - 24) return; spostata = true; centra(m); stretta(); chiedi(); },
      /* tutti questi punti insieme nella parte che si vede (i risultati di una ricerca), mai più vicino di così */
      inquadra(lista) { if (!IND || !lista || !lista.length) return; misura(); const P = lista.map(metri), x = P.map(m => m[0]), y = P.map(m => m[1]), a = Math.min(...x), b = Math.max(...x), c = Math.min(...y), d = Math.max(...y);
        spostata = V.pronta = true; V.s = Math.min((W - bordi.sx - 110) / Math.max(1, b - a), (H - bordi.su - bordi.giu - 70) / Math.max(1, d - c), 1); stretta(); centra([(a + b) / 2, (c + d) / 2]); stretta(); chiedi(); },
      metri: ll => IND ? metri(ll) : null,
      spostata: () => spostata,
      ridisegna: chiedi,
      stato: () => ({ pronta: !!IND && V.pronta, x: V.x, y: V.y, s: V.s, w: W, h: H, riquadri: Object.keys(TESS).filter(k => TESS[k].stato === "ok"), servono: servono(), citta: !!CITTA, scaricati, daMemoria, disegni, disegniMezzi: disegniM, dettaglio: Object.keys(DETT).filter(k => DETT[k].stato === "ok"), numeri: Object.keys(CIV).filter(k => CIV[k].stato === "ok"), segni: segni.map(g => ({ id: g.id, x: X(g.x), y: Y(g.y) })), io: io && { x: X(io[0]), y: Y(io[1]) }, altre: tutte.map(g => ({ id: g.id, x: X(g.x), y: Y(g.y) })).filter(g => g.x > 8 && g.x < W - 60 && g.y > 8 && g.y < H - 8).slice(0, 40), errore, ultimo: el._ultimo || null, v: IND && IND.v, mezzi: mezzi.filter(g => g.mia).map(g => ({ id: g.id, testo: g.testo, vivo: g.vivo, x: X(g.x), y: Y(g.y) })), /* quelli delle linee delle fermate in elenco… */
        altri: mezzi.filter(g => !g.mia).map(g => ({ id: g.id, testo: g.testo, vivo: g.vivo, x: X(g.x), y: Y(g.y) })) }) /* …e quelli delle altre linee: sotto S_MEZZI sono puntini */,
      chiudi() { vivo = false; clearTimeout(riprovaIn); removeEventListener("online", reteTorna); try { if (oss) oss.disconnect(); } catch (e) {} }
    };
  }
  /* lo stile, una volta sola. (23/12/2026, chiesto da Marco) la finestra della mappa usa lo spazio fino alla barra in basso: l'altezza è
     quella dello schermo meno quello che le sta sopra e sotto (testata, schede, casella, tasti, la riga di spiegazione ora più piccola, la
     barra: 322 punti più i bordi sicuri del telefono). Su un iPhone 16 Pro circa 460 punti invece di 360. Mai meno di prima (telefoni
     piccoli o di traverso restano com'erano), mai più di 560 (iPad) */
  function stile() { if (document.getElementById("fmMappaCss")) return; const s = document.createElement("style"); s.id = "fmMappaCss";
    s.textContent = `.fm-mappa{position:relative;width:100%;height:max(min(62vh,360px),min(560px,calc(100dvh - env(safe-area-inset-top,0px) - env(safe-area-inset-bottom,0px) - 322px)));border-radius:16px;overflow:hidden;background:var(--fm-card,#eee);margin:0 0 4px;touch-action:none;-webkit-user-select:none;user-select:none}
.fm-mappa canvas{display:block;width:100%;height:100%;touch-action:none;transform-origin:0 0}.fm-mappa .fm-mappa-m{position:absolute;left:0;top:0;pointer-events:none}
.fm-mappa-t{position:absolute;right:8px;top:8px;display:flex;flex-direction:column;gap:6px}
.fm-mappa-t button{width:44px;height:44px;border-radius:12px;border:0;background:var(--bg,var(--fm-bg,#fff));color:var(--fm-ink,#111);font-size:20px;font-weight:600;line-height:1;box-shadow:0 1px 4px rgba(0,0,0,.25);padding:0;margin:0}
.fm-mappa-s{position:absolute;left:8px;top:8px;max-width:70%;font-size:12px;padding:3px 8px;border-radius:9px;background:var(--bg,var(--fm-bg,#fff));color:var(--fm-ink,#111);box-shadow:0 1px 3px rgba(0,0,0,.2)}.fm-mappa-s:empty{display:none}
.fm-mappa-f{position:absolute;left:6px;bottom:4px;font-size:10px;padding:1px 5px;border-radius:6px;background:rgba(255,255,255,.75);color:#333;pointer-events:none}`;
    document.head.appendChild(s); }
  window.FM_MAPPA = { fonte: () => (IND && IND.fonte) || "", tinte: TINTE, soglie: { mezzi: S_MEZZI, isolati: S_ISOLATI, noti: S_NOTI, dettaglio: S_DETT, alberi: S_ALBERI, civici: S_CIVICI, nomi: S_NOMI }, crea: opz => { stile(); return crea(opz); }, scorta, svuota: () => { [TESS, DETT, CIV].forEach(M => Object.keys(M).forEach(k => delete M[k])); IND = null; CITTA = null; cittaPoi = 0; try { localStorage.removeItem(FATTA); } catch (e) {} return caches.delete(CACHE).catch(() => false); } };
})();
