/* Family · avvisi GTT: scioperi, deviazioni e fermate sospese.
   Solo quando servono: al tocco di «Aggiorna orario» (o trascinando in basso) e, se in giornata non è ancora stato fatto,
   una volta al giorno all'apertura dell'app. Niente attività programmate sul telefono.
   Prima il file del nostro sito (muoviti/avvisi-gtt.json): lo prepara ogni ora un'azione GitHub dal feed ufficiale degli avvisi GTT
   (sorgenti/avvisi/feed.py), con le linee e il periodo dichiarati da GTT. Se il file manca o è fermo da più di 12 ore si torna al metodo
   di prima: la pagina pubblica degli avvisi GTT («Torino e cintura»), letta direttamente o, se il sito non lo permette dal telefono,
   dal lettore pubblico r.jina.ai, che vede solo l'indirizzo della pagina GTT (nessun dato della famiglia). Il risultato resta su questo telefono.
   Formato (lo stesso del vecchio avvisi.json): { agg, iso, fonte, via, linee: [{ linee, titolo, quando, url, da, a }] }
   linee ["*"] = tutte (sciopero); da/a "AAAA-MM-GG" o "AAAA-MM-GGTHH:MM", ora di Roma.
   Uso: FM_AVVISI.aggiorna(forza) → Promise(dati); FM_AVVISI.dati(); FM_AVVISI.attivi() (con da/a in millisecondi, scaduti tolti). */
(function () {
  const FONTE = "https://www.gtt.to.it/cms/avvisi-e-informazioni-di-servizio/torino-e-cintura";
  const LETTORE = "https://r.jina.ai/" + FONTE;
  /* il file preparato dal feed sta accanto a Muoviti: dalle app di Family (family/a/) è due cartelle più su */
  const FEED = (/\/family\/[^/]+\/(?:[^/]*)$/.test(location.pathname) ? "../../muoviti/" : "") + "avvisi-gtt.json", FEED_VECCHIO = 12 * 3600000;
  const CHIAVE = "fm-avvisi-gtt";
  const MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  const RE_M = MESI.join("|");
  const due = n => String(n).padStart(2, "0");
  const giorno = d => d.getFullYear() + "-" + due(d.getMonth() + 1) + "-" + due(d.getDate());

  const leggi = () => { try { const v = JSON.parse(localStorage.getItem(CHIAVE) || "null"); return v && typeof v === "object" ? v : null; } catch (e) { return null; } };
  const scrivi = v => { try { localStorage.setItem(CHIAVE, JSON.stringify(v)); } catch (e) {} };

  async function testo(url, ms) {
    const ac = typeof AbortController === "function" ? new AbortController() : null, t = setTimeout(() => ac && ac.abort(), ms);
    try { const r = await fetch(url, { cache: "no-store", signal: ac ? ac.signal : undefined }); if (!r.ok) throw new Error("HTTP " + r.status); return await r.text(); }
    finally { clearTimeout(t); }
  }

  /* l'HTML di GTT diventa testo con i collegamenti nella forma [titolo](indirizzo), come lo restituisce il lettore */
  function daHtml(html) {
    const d = new DOMParser().parseFromString(html, "text/html"), out = [];
    const giro = n => {
      if (n.nodeType === 3) { out.push(n.nodeValue); return; }
      if (n.nodeType !== 1 || /^(SCRIPT|STYLE|NOSCRIPT|SVG|IMG|NAV|FOOTER)$/.test(n.tagName)) return;
      if (n.tagName === "A" && n.getAttribute("href")) { let h = ""; try { h = new URL(n.getAttribute("href"), FONTE).href; } catch (e) {}
        out.push(" [" + n.textContent.replace(/\s+/g, " ").trim() + "](" + h + ") "); return; }
      const b = /^(P|DIV|LI|UL|H\d|BR|ARTICLE|SECTION|DD|DT|DL|TR|TD|SPAN)$/.test(n.tagName) && n.tagName !== "SPAN";
      if (b) out.push("\n"); n.childNodes.forEach(giro); if (b) out.push("\n");
    };
    giro(d.body || d.documentElement); return out.join("");
  }

  /* «12 dicembre 2026», «venerdì 12 dicembre» → Date (senza anno: la prossima volta da «rif» in poi) */
  function date(s, rif) {
    const re = new RegExp("(\\d{1,2})(?:°|º)?\\s+(" + RE_M + ")(?:\\s+(20\\d\\d))?", "gi"), v = []; let m;
    while ((m = re.exec(s))) { const g = +m[1], me = MESI.indexOf(m[2].toLowerCase()); if (g < 1 || g > 31) continue;
      let a = m[3] ? +m[3] : rif.getFullYear(), d = new Date(a, me, g); if (!m[3] && d < new Date(rif.getFullYear(), rif.getMonth(), rif.getDate()) - 200 * 864e5) d = new Date(a + 1, me, g);
      v.push({ d, conAnno: !!m[3], i: m.index }); }
    return v;
  }
  /* linee citate: «linea 4», «linee 4, 4N, 14 e 63», «tram 3», «bus 60», «Metro» */
  const LIN = "(?:M1|STAR\\s?\\d|SE\\d|\\d{1,3}(?:[A-Z]{1,2}|\\s?(?:barrato|\\/))?)";
  function linee(s) {
    s = s.replace(/\bmetro(?:politana)?\s+(?:linea\s+)?1\b/gi, "metro M1");
    const set = new Set(), re = new RegExp("\\b(?:linee?|tram|bus|navett[ae])\\s*(?:n\\.\\s*)?(" + LIN + "(?:\\s*(?:,|\\be\\b|\\bed\\b|\\/|-)\\s*" + LIN + ")*)", "gi"); let m;
    while ((m = re.exec(s))) m[1].split(/\s*(?:,|\be\b|\bed\b|\/|-)\s*/i).forEach(x => { x = x.replace(/\s+/g, "").toUpperCase(); if (x && x.length <= 6 && /\d/.test(x)) set.add(x.replace(/BARRATO$/, "/")); });
    if (/\bmetro(?:politana)?\b/i.test(s)) set.add("M1");
    return [...set].slice(0, 12);
  }

  function analizza(txt, adesso) {
    const re = /\[([^\]]{0,400})\]\(\s*(https:\/\/www\.gtt\.to\.it\/cms\/avvisi-e-informazioni-di-servizio\/torino-e-cintura\/(\d+)-[^)\s]*)\)/g, link = []; let m;
    while ((m = re.exec(txt))) link.push({ t: m[1].replace(/!\[[^\]]*\]\([^)]*\)/g, "").replace(/[#*_]/g, "").trim(), url: m[2], id: m[3], i: m.index, f: re.lastIndex });
    const ids = []; link.forEach(x => { if (!ids.includes(x.id)) ids.push(x.id); });
    const oggi = new Date(adesso.getFullYear(), adesso.getMonth(), adesso.getDate()), out = [];
    ids.forEach((id, k) => {
      const miei = link.filter(x => x.id === id), da = miei[0].f, fino = k + 1 < ids.length ? link.find(x => x.id === ids[k + 1]).i : Math.min(txt.length, da + 3000);
      const tit = miei.map(x => x.t).filter(t => t && !/^(leggi|dettagli|continua|scopri)/i.test(t)).sort((a, b) => b.length - a.length)[0] || "";
      if (!tit) return;
      const corpo = txt.slice(da, Math.max(da, fino)).replace(/\[([^\]]*)\]\([^)]*\)/g, "$1").replace(/\s+/g, " ").trim(), tutto = tit + " " + corpo;
      const conAnno = date(corpo, adesso).filter(x => x.conAnno), pubbl = conAnno.length ? conAnno[conAnno.length - 1].d : null;
      const sciopero = /scioper/i.test(tutto);
      if (sciopero) { /* il giorno dello sciopero: la prima data nel titolo, altrimenti nel testo */
        const g = (date(tit, pubbl || adesso)[0] || date(corpo.replace(/dettagli.*$/i, ""), pubbl || adesso)[0] || {}).d;
        if (g && g < oggi) return; /* già passato */
        if (!g && pubbl && adesso - pubbl > 10 * 864e5) return;
        out.push({ linee: ["*"], titolo: tit.slice(0, 200), quando: "sciopero", url: miei[0].url, da: g ? giorno(g) : null, a: null }); return;
      }
      const L = linee(tutto); if (!L.length) return;
      /* periodo «dal 5 dicembre al 6 gennaio»; senza periodo, l'avviso vale 45 giorni dalla pubblicazione */
      const p = new RegExp("dal\\s+(?:\\w+\\s+)?(\\d{1,2}\\s+(?:" + RE_M + ")(?:\\s+20\\d\\d)?)\\s+(?:al|fino al)\\s+(?:\\w+\\s+)?(\\d{1,2}\\s+(?:" + RE_M + ")(?:\\s+20\\d\\d)?)", "i").exec(tutto);
      let inizio = null, fine = null;
      if (p) { inizio = (date(p[1], pubbl || adesso)[0] || {}).d || null; fine = (date(p[2], inizio || pubbl || adesso)[0] || {}).d || null; if (inizio && fine && fine < inizio) fine = new Date(fine.getFullYear() + 1, fine.getMonth(), fine.getDate()); }
      if (!p) { /* un giorno solo («domenica 14 dicembre»): vale quel giorno; la data con l'anno in fondo è la pubblicazione */
        const senzaPubbl = conAnno.length ? corpo.slice(0, conAnno[conAnno.length - 1].i) : corpo, gg = date(tit + " " + senzaPubbl, pubbl || adesso).map(x => x.d).filter(x => x >= oggi);
        const diversi = [...new Set(gg.map(x => x.getTime()))]; if (diversi.length === 1) { inizio = new Date(diversi[0]); fine = inizio; } }
      if (fine && fine < oggi) return;
      if (!fine && pubbl && adesso - pubbl > 45 * 864e5) return;
      out.push({ linee: L, titolo: tit.slice(0, 200), quando: "", url: miei[0].url, da: inizio ? giorno(inizio) : null, a: fine && fine !== inizio ? giorno(fine) + "T23:59" : null });
    });
    return out;
  }

  let corsa = null;
  /* forza: tocco di «Aggiorna orario» (al massimo una richiesta ogni 10 minuti); senza forza: solo se oggi non è ancora stato fatto */
  function aggiorna(forza) {
    const c = leggi(), ora = Date.now();
    if (corsa) return corsa;
    if (c && c.ts && (forza ? ora - c.ts < 10 * 60000 : new Date(c.ts).toDateString() === new Date().toDateString())) return Promise.resolve(c);
    if (c && c.prova && c.prova > (c.ts || 0) && ora - c.prova < (forza ? 5 : 30) * 60000) return Promise.resolve(c); /* l'ultimo tentativo è fallito da poco: anche con «forza» si aspettano 5 minuti (prima si riprovava a ogni rinfresco degli orari, una volta al minuto) */
    corsa = (async () => {
      /* prima il file dal feed ufficiale; valido solo se ben fatto e recente */
      try { const j = JSON.parse(await testo(FEED, 7000));
        if (j && Array.isArray(j.linee) && +j.ts > 0 && Date.now() - j.ts < FEED_VECCHIO && j.ts - Date.now() < 3600000) {
          const d = new Date(), v = { agg: due(d.getDate()) + "/" + due(d.getMonth() + 1) + " " + due(d.getHours()) + ":" + due(d.getMinutes()), iso: d.toISOString(), ts: d.getTime(), fonte: FONTE, via: "feed", feed: j.ts,
            linee: j.linee.filter(a => a && Array.isArray(a.linee) && a.titolo).slice(0, 400).map(a => ({ linee: a.linee.map(String).slice(0, 20), titolo: String(a.titolo).slice(0, 200), quando: a.quando === "sciopero" ? "sciopero" : "", url: String(a.url || ""), da: a.da || null, a: a.a || null })) };
          scrivi(v); return v; } } catch (e) {}
      let txt = "", via = "";
      try { txt = daHtml(await testo(FONTE, 7000)); via = "GTT"; } catch (e) {}
      if (!/torino-e-cintura\/\d+-/.test(txt)) { try { txt = await testo(LETTORE, 12000); via = "lettore"; } catch (e) { txt = ""; } }
      if (!/torino-e-cintura\/\d+-/.test(txt)) { const v = Object.assign({}, c || { linee: [] }, { prova: Date.now() }); scrivi(v); return v; }
      const d = new Date(), v = { agg: due(d.getDate()) + "/" + due(d.getMonth() + 1) + " " + due(d.getHours()) + ":" + due(d.getMinutes()), iso: d.toISOString(), ts: d.getTime(), fonte: FONTE, via, linee: analizza(txt, d) };
      scrivi(v); return v;
    })().finally(() => { corsa = null; });
    return corsa;
  }
  const tIso = v => { const m = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?$/.exec(String(v || "")); return m ? new Date(+m[1], +m[2] - 1, +m[3], m[4] ? +m[4] : 0, m[5] ? +m[5] : 0).getTime() : null; };
  const dati = () => leggi() || { agg: "", iso: "", linee: [] };
  const attivi = () => (dati().linee || []).map(a => ({ linee: Array.isArray(a.linee) ? a.linee.map(String) : [], titolo: String(a.titolo || ""), quando: String(a.quando || ""), url: /^https:\/\/www\.gtt\.to\.it\//.test(String(a.url || "")) ? a.url : "", da: tIso(a.da), a: tIso(a.a) }))
    .filter(a => { const f = a.a != null ? a.a : a.da != null ? new Date(a.da).setHours(23, 59, 59, 999) : null; return a.titolo && a.linee.length && (f == null || f >= Date.now()); });
  const oggiFatto = () => { const c = leggi(); return !!(c && c.ts && new Date(c.ts).toDateString() === new Date().toDateString()); };
  /* com'è messo il controllo: fatto oggi? l'ultimo tentativo è fallito (né GTT né il lettore di riserva hanno risposto)? */
  const stato = () => { const c = leggi() || {}; return { oggi: oggiFatto(), fallito: !!(c.prova && c.prova > (c.ts || 0)), agg: c.agg || "", via: c.via || "" }; };
  window.FM_AVVISI = { aggiorna, dati, attivi, oggiFatto, stato, analizza, daHtml, FONTE };
})();
