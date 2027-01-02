/* Family — motore comune. Usato da Regia (dentro Muoviti) e dagli ingressi family/a … family/e.
   - Ogni telefono scrive solo il proprio file «<lettera>.fm» in un gist segreto dell'account GitHub dedicato a Family
     e legge quelli degli altri: nessun conflitto tra telefoni, nessun server.
   - Tutto è cifrato sul telefono (AES-GCM 256 bit, dati compressi prima della cifratura) con la chiave di famiglia,
     che arriva solo con il codice/QR di collegamento creato da Regia. Su GitHub restano solo dati illeggibili.
   - Nel codice non ci sono nomi: i nomi li scrive Regia nel suo file cifrato.
   - Sincronizzazione: all'apertura, al ritorno in primo piano, ogni 60 s ad app aperta e subito dopo ogni invio. */
(function () {
  "use strict";
  if (window.FM) return;
  /* ogni app ha la sua memoria sul telefono: Regia (Muoviti) «r», gli ingressi la propria lettera.
     Così un'app aperta nello stesso Safari non può toccare collegamento e dati di un'altra. */
  const NS = String(window.FM_NS || "").replace(/[^a-z]/g, "").slice(0, 1);
  /* dimostrazione (la accende l'app dell'ingresso con #demo): famiglia finta, niente rete, memoria a parte («fmd-»). Mai per Regia. */
  const DEMO = window.FM_DEMO === true && !!NS && NS !== "r";
  const K = k => (DEMO ? "fmd-" : "fm-") + (NS ? NS + "-" : "") + k, DB = DEMO ? "family-demo-" + NS : NS ? "family-" + NS : "family";
  const API = "https://api.github.com", CFG = K("cfg"), MIO = K("mio"), TUTTI = K("tutti"), LETTI = K("letti");
  const CODICI = ["r", "a", "b", "c", "d", "e", "f"];
  const COLORI = { r: "#ff7a33", a: "#d9534f", b: "#2e86de", c: "#1e9e5a", d: "#8e44ad", e: "#ff5fa2", f: "#0e9aa7" };
  const LUNGO = 2000, MAXMSG = 300, MAXRQ = 100;
  /* 🔔 la chiamata a tutti (1/1/2027, decisa da Marco): un messaggio della chat con una di queste frasi (ch = quale, da 1). Sull'avviso finisce sempre la frase di qui, mai un testo scritto a mano */
  const CHIAMATE = ["È pronto in tavola!", "Si parte: tutti pronti!", "Sono qui sotto, scendete", "Venite un momento", "Mi serve una mano", "Richiamatemi appena potete"];
  const chiamataDi = m => m && Number.isInteger(m.ch) && CHIAMATE[m.ch - 1] || "";

  /* ---------- memoria ---------- */
  const jget = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  /* memoria del telefono piena (Safari: circa 5 MB per sito): prima si liberano le copie che si possono ricostruire dallo spazio di
     famiglia (i file degli altri, l'impronta dell'ultimo invio) e si riprova; se non basta, avviso in Oggi invece di perdere dati in silenzio */
  var MEMPIENA = 0;
  const jset = (k, v) => { let s; try { s = JSON.stringify(v); localStorage.setItem(k, s); if (k === MIO) MEMPIENA = 0; return true; } catch (e) {
    if (s == null) return false; const libero = [TUTTI, K("hash")].filter(x => x !== k);
    try { libero.forEach(x => localStorage.removeItem(x)); localStorage.setItem(k, s); if (k === MIO) MEMPIENA = 0; return true; } catch (e2) { if (k !== TUTTI && k !== K("hash")) MEMPIENA = Date.now(); return false; } } };
  (function migra() { // dalla memoria comune delle versioni precedenti a quella di questa app
    if (!NS) return; try { if (localStorage.getItem(CFG)) return; const v = JSON.parse(localStorage.getItem("fm-cfg") || "null"); if (!v || v.me !== NS) return;
      ["cfg", "mio", "tutti", "letti", "hash", "visto", "dev"].forEach(k => { const x = localStorage.getItem("fm-" + k); if (x != null) { localStorage.setItem(K(k), x); localStorage.removeItem("fm-" + k); } }); } catch (e) {}
  })();
  function idb(val, nomeDb) { // seconda copia del collegamento, se localStorage si svuota
    return new Promise(res => {
      try {
        const q = indexedDB.open(nomeDb || DB, 2);
        q.onupgradeneeded = () => { ["kv", "foto"].forEach(n => { if (!q.result.objectStoreNames.contains(n)) q.result.createObjectStore(n); }); };
        q.onsuccess = () => { try {
          const t = q.result.transaction("kv", val === undefined ? "readonly" : "readwrite"), st = t.objectStore("kv");
          const r = val === undefined ? st.get("cfg") : val === null ? st.delete("cfg") : st.put(val, "cfg");
          r.onsuccess = () => res(val === undefined ? r.result : true); r.onerror = () => res(null);
        } catch (e) { res(null); } };
        q.onerror = () => res(null);
      } catch (e) { res(null); }
    });
  }
  const CFG_DEMO = { token: "demo", gist: "demo", key: "demo", me: NS, demo: true };
  const cfg = () => DEMO ? CFG_DEMO : jget(CFG, null);
  function setCfg(c) { if (DEMO) return; if (c) jset(CFG, c); else { try { localStorage.removeItem(CFG); } catch (e) {} } idb(c ? JSON.stringify(c) : null); }
  async function ripristina() { if (DEMO) return; try { if (!localStorage.getItem(CFG)) { let v = await idb(); if (!v && NS) { const w = await idb(undefined, "family"); try { if (w && JSON.parse(w).me === NS) v = w; } catch (e) {} } if (v) localStorage.setItem(CFG, v); } } catch (e) {} }

  const vuoto = c => ({ c, at: 0, ver: "", msgs: [], rq: [], prof: {}, ris: {}, nomi: {}, cene: [], rsvp: {}, comp: {}, lett: {}, reaz: {}, fiss: {}, mod: {}, moduli: {}, moduliT: {}, scelte: {}, modT: {}, fotoIniz: {}, via: [], chiavi: {}, voti: {}, decisi: {}, tk: {}, push: {}, muti: {}, uso: { g: {}, s: {} } });
  let mio = Object.assign(vuoto(""), jget(MIO, {})); if (mio.ck) { delete mio.ck; jset(MIO, mio); } /* i vecchi check-in (funzione tolta il 23/12/2026, dati compresi) si cancellano da soli, qui e nello spazio di famiglia */
  /* anche le lettere di Natale (funzione tolta il 25/12/2026: consegnate su carta) si cancellano da sole: la voce nel file di questo
     telefono (tolta l'impronta dell'ultimo invio, al primo collegamento il file nello spazio di famiglia si riscrive senza) e, sul
     telefono di Regia, le bozze con le firme e le canzoni scelte */
  if (mio.lettere) { delete mio.lettere; jset(MIO, mio); try { localStorage.removeItem(K("hash")); } catch (e) {} }
  try { ["lettB", "lettF", "lettM"].forEach(k => localStorage.removeItem(K(k))); } catch (e) {}
  ["cene"].forEach(k => { if (!Array.isArray(mio[k])) mio[k] = []; }); if (!mio.rsvp) mio.rsvp = {}; if (!mio.mod) mio.mod = {}; if (!mio.moduli) mio.moduli = {}; if (!mio.moduliT || typeof mio.moduliT !== "object") mio.moduliT = {}; if (!mio.scelte || typeof mio.scelte !== "object") mio.scelte = {}; if (!mio.modT || typeof mio.modT !== "object") mio.modT = {}; if (!mio.fotoIniz) mio.fotoIniz = {}; if (!mio.chiavi || typeof mio.chiavi !== "object") mio.chiavi = {}; if (!mio.uso || typeof mio.uso !== "object") mio.uso = { g: {}, s: {} };
  /* le copie della cena di Natale (fino al 2/1/2027 l'app di Regia, su un dispositivo nuovo, ne aggiungeva decine con lo stesso id): di ogni appuntamento resta quella cambiata per ultima, come
     in unisci. Il file nello spazio di famiglia si riscrive da solo, perché è cambiato */
  { const una = new Map(); mio.cene.forEach(x => { const c = x && una.get(x.id); if (x && (!c || (x.m || 0) > (c.m || 0))) una.set(x.id, x); }); if (una.size < mio.cene.length) mio.cene = [...una.values()]; }
  if (!mio.tk || typeof mio.tk !== "object") mio.tk = {};
  /* nomi, compleanni, foto iniziali e chiavi sono valori semplici: l'ora dell'ultima modifica (o cancellazione) sta in tk, così due
     dispositivi della stessa persona (iPhone e iPad di Regia) arrivano allo stesso risultato invece di sovrascriversi a turno */
  const tocca = (campo, chiave) => { mio.tk = mio.tk || {}; const m = mio.tk[campo] = mio.tk[campo] || {}; m[chiave] = oraDopo(m[chiave]); };
  /* l'ora di una modifica. In Regia viene sempre dopo quella di prima, che può averla scritta l'altro suo dispositivo con l'orologio un po' avanti: vale quello che si fa per ultimo.
     La frazione a caso: se la stessa cosa si cambia su tutti e due partendo dalla stessa ora, le due ore non devono risultare uguali, o ognuno terrebbe la sua per sempre */
  const oraDopo = t => Math.max(Date.now(), NS === "r" ? (+t || 0) + 1 + Math.random() : 0);
  /* la famiglia finta della dimostrazione: nomi inventati, qualche messaggio, una cena proposta, un sondaggio */
  function famigliaDemo() { const ora = Date.now(), g = n => { const d = new Date(); d.setDate(d.getDate() + n); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); };
    const nomi = { a: "Anna", b: "Bice", c: "Carlo", d: "Dario", e: "Elena", f: "Franco" }, T = {}; CODICI.forEach(c => { if (c !== NS) T[c] = Object.assign(vuoto(c), { at: ora }); });
    const altri = CODICI.filter(c => c !== "r" && c !== NS), u = T[altri[0]], v = T[altri[1]], si = { s: "si", p: "", t: ora }, natale = new Date().getFullYear() + "-12-24T19:00";
    T.r.nomi = nomi; T.r.cene = [{ id: "demonatale", t: ora - 9e8, q: natale, k: "cena", n: "Cena di Natale", d: "a casa", x: "", per: "tutti" }]; T.r.rsvp = { demosab: si };
    T.r.msgs = [{ id: "dm2", t: ora - 69e5, a: "tutti", x: "Buongiorno a tutti! Chi c'è stasera?" }, { id: "dm4", t: ora - 18e5, a: "tutti", x: "📊 Cosa mangiamo? (Pizza / Sushi / Grigliata)", sd: { q: "Cosa mangiamo?", o: ["Pizza", "Sushi", "Grigliata"] } }];
    u.msgs = [{ id: "dm1", t: ora - 72e5, a: "tutti", x: "Buongiorno famiglia! ☀️" }, { id: "dm3", t: ora - 36e5, a: "tutti", x: "🍝 Cena: domani alle 20:00 · da noi. Ci siete?", ev: "demosab" }];
    u.cene = [{ id: "demosab", t: ora - 36e5, q: g(1) + "T20:00", k: "cena", n: "", d: "da noi", x: "", per: "tutti" }]; u.rsvp = { demosab: si, demonatale: si }; u.voti = { dm4: { i: 1, t: ora } };
    v.msgs = [{ id: "dm5", t: ora - 9e5, a: "tutti", x: "Io ci sono, porto il dolce 🍰" }]; v.rsvp = { demosab: si }; v.voti = { dm4: { i: 0, t: ora } };
    return T; }
  let tutti = DEMO ? famigliaDemo() : jget(TUTTI, {});
  const salvaMio = () => jset(MIO, mio);

  /* ---------- utilità ---------- */
  const b64u = buf => { let s = ""; const a = new Uint8Array(buf); for (let i = 0; i < a.length; i++) s += String.fromCharCode(a[i]); return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); };
  const unb64u = s => { s = String(s).replace(/-/g, "+").replace(/_/g, "/"); while (s.length % 4) s += "="; const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; };
  const rnd = n => { const a = new Uint8Array(n); crypto.getRandomValues(a); return a; };
  const id = () => b64u(rnd(9));
  /* un errore che l'app supera da sola ma che conviene sapere: va nel registro del telefono (Impostazioni → Versione) */
  const nota = (e, dove) => { try { if (window.FM_NOTA) window.FM_NOTA(e && e.message || e, dove); } catch (x) {} };
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  const ora = t => { const d = new Date(t), oggi = new Date(); const hh = String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
    if (d.toDateString() === oggi.toDateString()) return hh; const ieri = new Date(); ieri.setDate(ieri.getDate() - 1);
    if (d.toDateString() === ieri.toDateString()) return "ieri " + hh; return d.getDate() + "/" + (d.getMonth() + 1) + " " + hh; };
  const io = () => (cfg() || {}).me || "";
  const nomi = () => { const o = Object.assign({ r: "Marco" }, (tutti.r && tutti.r.nomi) || {}, io() === "r" ? mio.nomi : {});
    for (const [k, d] of Object.entries(Object.assign({}, tutti, io() ? { [io()]: mio } : {}))) { const n = d && d.prof && typeof d.prof.nome === "string" ? d.prof.nome.trim().slice(0, 30) : "";
      if (n && k !== "r" && !Object.entries(o).some(([j, v]) => j !== k && String(v).toLowerCase() === n.toLowerCase())) o[k] = n; } // nessuno può prendere il nome di un altro
    return o; };
  const impostaNome = (k, n) => { if (io() !== "r" || !CODICI.includes(k)) return; n = String(n || "").trim().slice(0, 30); if (n) mio.nomi[k] = n; else delete mio.nomi[k]; tocca("nomi", k); salvaMio(); avvisa(); presto(); };
  /* compleanni: { lettera: "AAAA-MM-GG" (o solo "MM-GG") }, li scrive Regia (Compleanni e festa); tutte le app li leggono dal file di Regia */
  const RE_COMP = /^(?:(19\d\d|20\d\d)-)?(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$/;
  const nascite = () => { const o = (io() === "r" ? mio.comp : (tutti.r || {}).comp) || {}, out = {};
    Object.keys(o).forEach(k => { const m = CODICI.includes(k) && RE_COMP.exec(String(o[k])); if (m) out[k] = { md: m[2] + "-" + m[3], anno: m[1] ? +m[1] : null }; }); return out; };
  const compleanni = () => { const n = nascite(), out = {}; Object.keys(n).forEach(k => { out[k] = n[k].md; }); return out; };
  const impostaCompleanno = (k, v) => { if (io() !== "r" || !CODICI.includes(k)) return; v = String(v || ""); mio.comp = mio.comp || {}; if (v && RE_COMP.test(v)) mio.comp[k] = v; else if (!v) delete mio.comp[k]; else return; tocca("comp", k); salvaMio(); avvisa(); presto(); };
  const nomeRegia = c => (io() === "r" ? mio.nomi : ((tutti.r && tutti.r.nomi) || {}))[c] || "";
  const nome = c => c === "tutti" ? "Famiglia" : (nomi()[c] || "Ingresso " + String(c).toUpperCase());

  /* ---------- cifratura ---------- */
  async function chiave(k) { return crypto.subtle.importKey("raw", unb64u(k), "AES-GCM", false, ["encrypt", "decrypt"]); }
  async function comprimi(bytes, giu) {
    if (typeof CompressionStream === "undefined") return null;
    const s = new Blob([bytes]).stream().pipeThrough(giu ? new DecompressionStream("deflate-raw") : new CompressionStream("deflate-raw"));
    return new Uint8Array(await new Response(s).arrayBuffer());
  }
  async function cifra(obj, k) {
    const raw = new TextEncoder().encode(JSON.stringify(obj)); let z = null; try { z = await comprimi(raw); } catch (e) {}
    const iv = rnd(12), ct = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, await chiave(k), z || raw);
    return "FM1." + (z ? "z" : "n") + "." + b64u(iv) + "." + b64u(ct);
  }
  async function decifra(s, k) {
    const p = String(s).split("."); if (p[0] !== "FM1" || p.length !== 4) throw new Error("formato");
    let b = new Uint8Array(await crypto.subtle.decrypt({ name: "AES-GCM", iv: unb64u(p[2]) }, await chiave(k), unb64u(p[3])));
    if (p[1] === "z") b = await comprimi(b, true);
    return JSON.parse(new TextDecoder().decode(b));
  }

  /* ---------- firma (ECDSA P-256): ogni app firma il proprio file con una chiave che resta sul telefono.
     Chi legge accetta un file solo se la firma corrisponde alla chiave nota per quella lettera:
     la chiave di Regia arriva col collegamento (o alla prima lettura), quelle dei membri dall'elenco firmato di Regia. */
  const EC = { name: "ECDSA", namedCurve: "P-256" }, FIR = { name: "ECDSA", hash: "SHA-256" };
  async function chiaviFirma() {
    let c = cfg(); if (c && c.firma && c.firma.priv && c.firma.pub) return c.firma;
    const kp = await crypto.subtle.generateKey(EC, true, ["sign", "verify"]);
    const f = { priv: await crypto.subtle.exportKey("jwk", kp.privateKey), pub: b64u(await crypto.subtle.exportKey("raw", kp.publicKey)) };
    c = cfg(); if (c) { c.firma = f; setCfg(c); } return f;
  }
  async function firma(txt) { const f = await chiaviFirma(), k = await crypto.subtle.importKey("jwk", f.priv, EC, false, ["sign"]); return { sig: b64u(await crypto.subtle.sign(FIR, k, new TextEncoder().encode(txt))), pub: f.pub }; }
  async function verifica(txt, sig, pub) { try { const k = await crypto.subtle.importKey("raw", unb64u(pub), EC, false, ["verify"]); return await crypto.subtle.verify(FIR, k, unb64u(sig), new TextEncoder().encode(txt)); } catch (e) { return false; } }

  /* ---------- GitHub ---------- */
  /* GitHub dice «troppe richieste» (403/429 con x-ratelimit-remaining 0 o retry-after): niente richieste fino all'ora indicata */
  let ghPausa = 0;
  /* «È cambiato qualcosa?» (26/12/2026). GitHub dà a ogni risposta un'impronta (ETag): chi la rimanda (If-None-Match) e non è cambiato niente riceve un 304
     senza contenuto, e vale l'ultima lettura. copia = { etag, dati, n } di chi chiama: la riempie la lettura piena e resta solo in memoria (riaperta l'app, la
     prima lettura è piena). Dopo trenta «niente di nuovo» di fila si rilegge tutto comunque; se la domanda non passa (rete, o una risposta che il browser
     non lascia leggere) si richiede subito senza: al peggio si scarica tutto, come prima */
  const FILA_304 = 30;
  /* Una richiesta può restare appesa senza mai finire (la rete che cambia, l'app sospesa e ripresa), e con lei si fermerebbero il controllo, i messaggi e il campanello (2/1/2027). Ognuna ha un
     tempo: per GitHub dodici secondi fino alla prima risposta, ventiquattro se scrive (più quelli per spedire un file grande), un minuto per scaricare il resto; poi si lascia perdere e si rifà. Da
     lì in poi i tempi sono quattro volte tanto: una linea lenta deve farcela, e una linea «morta» su iPhone può metterci più di mezzo minuto a riprendersi. Si torna a quelli di prima quando una
     richiesta dello stesso tipo (leggere, scrivere, mandare una busta) arriva svelta: dove si legge in un attimo spedire può essere lento, e una lettura riuscita non deve farlo dimenticare.
     Creare uno spazio (POST) non ha tempo: rifarlo ne farebbe due.
     Con l'app messa via i timer dell'iPhone si fermano: ogni dieci secondi si guarda anche l'orologio. E dopo più di cinque secondi di assenza quello che era in corso può non finire mai: si chiude e
     si riparte subito (resto: quanto aspettare ancora una risposta che forse è già lì, per il campanello).
     e.passa: un errore che passa da solo (vedi inciampo); e.subito: non è ancora un errore, si rifà e basta */
  const lenti = new Set(), aperte = new Set(); let viaDa = 0;
  async function conTempo(u, primo, chiedi, leggi, tipo, resto) { const sito = new URL(u).host + " " + tipo, volte = lenti.has(sito) ? 4 : 1, da = Date.now(), x = { ab: new AbortController(), resto };
    x.entro = ms => { clearTimeout(x.tm); x.fine = Date.now() + ms; x.tm = setTimeout(() => x.basta(), ms); };
    x.basta = tornata => { const lenta = !tornata && Date.now() - x.fine < 12000; x.scaduta = true; x.subito = !lenta || volte === 1; if (lenta) lenti.add(sito); x.ab.abort(); }; if (primo) { aperte.add(x); x.entro(primo * volte); }
    try { const r = await chiedi(x.ab.signal); if (primo) x.entro((resto ? primo : 60000) * volte); const v = await leggi(r); if (Date.now() - da < primo) lenti.delete(sito); return v; }
    catch (e) { if (x.scaduta) { e = new Error("GitHub non risponde: controlla la rete e riprova"); e.scaduta = true; e.subito = x.subito; } if (x.scaduta || e.status === undefined) e.passa = true; throw e; }
    finally { clearTimeout(x.tm); aperte.delete(x); } }
  setInterval(() => aperte.forEach(x => { if (Date.now() >= x.fine) x.basta(); }), 10000);
  document.addEventListener("visibilitychange", () => { if (document.hidden) { viaDa = Date.now(); return; } const tornata = Date.now() - viaDa > 5000; aperte.forEach(x => { if (tornata && x.resto) x.entro(x.resto); else if (tornata || Date.now() >= x.fine) x.basta(tornata); }); });
  async function gh(path, opt, token, copia) {
    if (Date.now() < ghPausa) { const e = new Error("GitHub chiede una pausa: riprovo alle " + new Date(ghPausa).toTimeString().slice(0, 5)); e.status = 429; throw e; }
    const hd = { Authorization: "Bearer " + token, Accept: "application/vnd.github+json", "Content-Type": "application/json" }, come = (opt || {}).method || "GET";
    const chiedi = () => conTempo(API, come === "POST" ? 0 : come === "GET" ? 12000 : 24000 + String((opt || {}).body || "").length / 20, signal => fetch(API + path, Object.assign({ cache: "no-store" }, opt || {}, { headers: hd, signal })), r => leggi(r, copia), come);
    if (copia && copia.etag && copia.n < FILA_304) { hd["If-None-Match"] = copia.etag;
      try { return await chiedi(); } catch (e) { if (e.scaduta || e.status) throw e; delete hd["If-None-Match"]; copia.etag = ""; } }
    return chiedi(); }
  async function leggi(r, copia) {
    if (r.status === 304 && copia) { copia.n++; return copia.dati; }
    if (!r.ok && (r.status === 403 || r.status === 429)) { const h = n => { try { return r.headers.get(n); } catch (x) { return null; } }, ra = +h("retry-after"), rs = +h("x-ratelimit-reset");
      let limite = ra > 0 || h("x-ratelimit-remaining") === "0"; if (!limite) { try { limite = /rate limit/i.test(await r.clone().text()); } catch (x) {} } /* intestazioni non leggibili: vale il messaggio di GitHub */
      if (limite) { ghPausa = Math.min(Date.now() + 3600e3, Math.max(Date.now() + 60e3, ra > 0 ? Date.now() + ra * 1000 : rs > 0 ? rs * 1000 : 0));
        const e = new Error("GitHub chiede una pausa: riprovo alle " + new Date(ghPausa).toTimeString().slice(0, 5)); e.status = r.status; throw e; } }
    if (!r.ok) { const e = new Error(r.status === 401 ? "chiave GitHub non valida" : r.status === 404 ? "spazio di famiglia non trovato" : r.status === 403 ? "permesso negato o troppe richieste" : "errore " + r.status); e.status = r.status; e.passa = r.status === 409 || r.status >= 500; throw e; } /* 409: qualcun altro sta scrivendo nello stesso momento */
    if (r.status === 204) return null;
    const testo = await r.text(); let j; try { j = JSON.parse(testo); } catch (x) { const e = new Error("GitHub non risponde bene: riprovo"); e.status = r.status; e.passa = true; throw e; } /* pagina HTML al posto dei dati */
    if (copia) { let et = ""; try { et = r.headers.get("etag") || ""; } catch (x) {} copia.etag = et; copia.dati = j; copia.n = 0; } return j;
  }

  /* ---------- sincronizzazione ---------- */
  const STATO = { fase: "", ts: 0, err: "", nuoveChiavi: {}, scartati: {}, altroTelefono: false };
  /* impronta dei dati inviati l'ultima volta (due hash da 32 bit e la lunghezza): prima qui stava una seconda copia intera dei dati */
  const impr = x => { let a = 5381, b = 2166136261; for (let i = 0; i < x.length; i++) { const c = x.charCodeAt(i); a = (a * 33 ^ c) >>> 0; b = Math.imul(b ^ c, 16777619) >>> 0; } return a.toString(36) + "." + b.toString(36) + "." + x.length; };
  let inCorso = null, ultimoPush = jget(K("hash"), ""), timer = null;
  /* il segno «letto» della chat (vedi mandaLetti): il conto alla rovescia del suo turno, il via a partire con la prossima sincronizzazione, e com'era nell'ultima scrittura */
  let lettiT = 0, lettiVia = false, lettPush = "";
  const DEV = jget(K("dev"), "") || (() => { const d = b64u(rnd(6)); jset(K("dev"), d); return d; })();
  let inAvviso = false; /* vero mentre le pagine si ridisegnano perché una sincronizzazione è finita */
  const avvisa = () => { inAvviso = true; try { window.dispatchEvent(new CustomEvent("fm-sync")); } catch (e) {} inAvviso = false; };
  /* l'ultima lettura dello spazio di famiglia, per chiedere solo «è cambiato?» (vedi gh): vale per quello spazio e quella chiave */
  let copiaSpazio = null; const copiaDi = c => { const di = c.gist + " " + c.token; if (!copiaSpazio || copiaSpazio.di !== di) copiaSpazio = { di, etag: "", dati: null, n: 0 }; return copiaSpazio; };
  let ancora = false, urgente = false; /* urgente: c'è qualcosa che deve far suonare gli altri (vedi presto) */
  /* messaggi scritti o corretti su questo telefono e non ancora arrivati nello spazio di famiglia: { id: ora del tocco }, con il meno davanti se il messaggio era già arrivato e se ne è
     solo corretto il testo. Sta nella memoria del telefono: chi chiude l'app senza rete li ritrova in attesa */
  const inAttesa = () => OGG(jget(K("attesa"), {}));
  const segnaAttesa = (mid, corretto) => { if (DEMO) return; const a = inAttesa(); a[mid] = corretto && !(a[mid] > 0) ? -Date.now() : Date.now(); jset(K("attesa"), a); };
  /* arrivati: si tolgono dalla lista, tranne quelli toccati di nuovo mentre l'invio era in corso */
  const arrivati = a => { const k = Object.keys(a); if (!k.length) return; const b = inAttesa(); k.forEach(j => { if (b[j] === a[j]) delete b[j]; }); jset(K("attesa"), b); };
  /* l'ora di un messaggio è quella in cui parte (25/12/2026). Prima era quella in cui era stato scritto: senza rete arrivava «nel passato», chi aveva
     già letto qualcosa di più recente non lo trovava come nuovo e chi l'aveva scritto vedeva ✓✓. Quando è stato scritto, se ha aspettato
     più di due minuti, resta in s («scritto alle …»). rem = il mio file com'è nello spazio: chi c'è già non cambia più ora, e nemmeno uno
     solo corretto (GitHub può dare ancora la copia di prima, dove non c'è) */
  const RITARDO = 2 * 60000;
  function inPartenza(rem, vera) { const a = inAttesa(), gia = new Set(((rem || {}).msgs || []).map(m => m.id)), via = mio.msgs.filter(m => a[m.id] > 0 && !gia.has(m.id)), ora = Date.now(), ultimo = via.length ? messaggi().reduce((t, m) => a[m.id] > 0 || m.t > vera + 5 * 60000 ? t : Math.max(t, m.t), vera > ora ? vera : 0) : 0;
    via.forEach((m, i) => { const t = Math.max(ora - (via.length - 1 - i), ultimo + 1 + i * 10 + CODICI.indexOf(io())), nato = Math.min(m.t, a[m.id]); if (t <= m.t) return; if (!m.s && ora - nato > RITARDO) m.s = nato; m.t = t; }); return a; } /* nato: a ogni invio fallito m.t si sposta, l'ora del tocco no.
      Mai prima dell'ultimo messaggio arrivato (2/1/2027): con l'orologio di questo telefono indietro, per chi ha già letto quello il mio sarebbe nato già letto, e non suonerebbe. Lo stesso
      con l'ultima scrittura nello spazio (vera, vedi sync). Non conta un messaggio nato nel futuro (l'orologio era avanti, poi è stato corretto): quelli dopo nascerebbero tutti là. Se rispondono in
      due insieme ognuno ha la sua ora: i messaggi il campanello li riconosce da quella */
  /* «Riparti da zero» (23/12/2026): Regia fa ripartire una lettera. Nel suo file scrive un numero nuovo per quella lettera (azzera), che passa nei
     link fatti da allora (z). I file con un numero più vecchio non valgono per nessuno, e il telefono che lo ha ancora si svuota e torna al benvenuto.
     È un numero e non un'ora da confrontare: gli orologi dei telefoni non c'entrano. */
  const giroDi = (d, L) => +OGG((d || {}).azzera)[L] || 0;
  /* Regia: la chiave accettata per la lettera L. Vale l'ultima decisione, anche quando è stata presa sull'altro suo dispositivo (d = il file di Regia appena
     letto): un iPad appena collegato non accetta da sé il telefono nuovo che Marco non ha ancora accettato */
  const chiaveNota = (d, L) => { const di = x => [OGG((x || {}).chiavi)[L], +OGG(OGG((x || {}).tk).chiavi)[L] || 0], [r, a] = di(d), [l, b] = di(mio); return a > b || (!l && !b) ? r : l; };
  /* le chiavi accettate valgono per uno spazio solo: in quello rinnovato si riparte senza, su tutti e due i dispositivi di Regia */
  const senzaChiavi = x => Object.assign({}, x, { w: DEV, chiavi: {}, campanello: undefined, tk: Object.assign({}, x.tk, { chiavi: {} }) }); /* anche la chiave del campanello: quella nuova la fa creaSpazio */
  function svuotaTelefono() { const cn = jget(K("codiceNuovo"), "");
    mio = vuoto(""); tutti = {}; setCfg(null); disiscrivi(); pallino(0);
    try { Object.keys(localStorage).filter(k => k.startsWith(K(""))).forEach(k => localStorage.removeItem(k)); } catch (e) {}
    try { const q = indexedDB.open(DB, 2); q.onsuccess = () => { try { q.result.transaction("foto", "readwrite").objectStore("foto").clear(); } catch (e) {} }; } catch (e) {}
    if (cn) jset(K("codice"), cn); /* aveva già aperto il link nuovo: si ricollega con quello */
    document.body.inert = true; /* fino alla ricarica non si scrive più: quello che si stava scrivendo tornerebbe in memoria */
    setTimeout(() => location.reload(), 400); }
  async function azzeraIngresso(k) { const c = cfg(); if (!c || c.me !== "r" || !c.gist) throw new Error("solo Regia"); if (!CODICI.includes(k) || k === "r") throw new Error("ingresso non riconosciuto");
    if (inCorso) { try { await inCorso; } catch (e) {} }
    const F = (await gh("/gists/" + c.gist, null, c.token)).files || {}, via = [k + ".fm", k + ".sig", k + ".pub", invitoFile(k)].filter(fn => F[fn]);
    mio.azzera = Object.assign({}, mio.azzera, { [k]: Math.max(Date.now(), giroDi(mio, k) + 1) }); /* prima il numero: se la cancellazione non riesce, i file vecchi non valgono lo stesso */
    delete mio.chiavi[k]; tocca("chiavi", k); delete tutti[k]; delete STATO.nuoveChiavi[k]; delete LINK_FATTI[k];
    ["visti", "vistiW", "vecchie"].forEach(n => { const o = OGG(jget(K(n), {})); delete o[k]; jset(K(n), o); }); jset(TUTTI, tutti); salvaMio();
    if (via.length) await gh("/gists/" + c.gist, { method: "PATCH", body: JSON.stringify({ files: Object.fromEntries(via.map(fn => [fn, null])) }) }, c.token);
    await togliInviti(c, k);
    await sync(); if (STATO.fase !== "ok") throw new Error(STATO.err || "non sincronizzato"); }
  /* un file grande si scarica a parte: una risposta d'errore di GitHub non va presa per il file */
  const grezzo = u => conTempo(u, 12000, signal => fetch(u, { cache: "no-store", signal }), r => { if (!r.ok) throw new Error("GitHub non risponde (" + r.status + ")"); return r.text(); }, "file");
  function sync() {
    if (DEMO) { if (!mio.c) mio.c = NS; STATO.fase = "ok"; STATO.ts = Date.now(); avvisa(); return Promise.resolve(); }
    if (inCorso) { ancora = true; return inCorso; } /* chiesta mentre un'altra è in corso (es. un invio): si rifà subito dopo */
    ancora = urgente = false;
    inCorso = (async () => {
      const questa = volta, partito = Date.now(), c = cfg(); if (!c || !c.token || !c.gist || !c.key) { STATO.fase = "scollegato"; avvisa(); return; }
      if (!mio.c) mio.c = c.me;
      try {
        const g = await gh("/gists/" + c.gist, null, c.token, copiaDi(c)), F = g.files || {}, nuovi = {}, testi = {}; let proprioIllegibile = false;
        /* l'ora, se l'orologio di questo telefono è indietro: almeno quella dell'ultima scrittura nello spazio, che GitHub dice con ogni lettura (al secondo). Senza, quello che si scrive nascerebbe già letto
           per gli altri, e quello che arriva per chi è qui (2/1/2027) */
        const vera = Math.max(Date.now(), Date.parse(g.updated_at) || 0);
        for (const [fn, f] of Object.entries(F)) {
          const m = /^([a-z])\.fm$/.exec(fn); if (!m || !CODICI.includes(m[1])) continue;
          let txt = f.content;
          if (f.truncated && f.raw_url) { try { txt = await grezzo(f.raw_url); }
            catch (e) { if (m[1] === c.me) throw e; continue; } } /* il file di un altro troppo grande e non scaricato: resta la sua ultima copia buona */
          testi[m[1]] = txt;
        }
        { const ora = cfg(); if (!ora || ora.gist !== c.gist || ora.me !== c.me) return; } /* nel frattempo il telefono si è collegato a un altro ingresso: questo giro non vale */
        const giroNoto = L => c.me === "r" ? Math.max(giroDi(mio, L), giroDi(nuovi.r, L)) : giroDi(nuovi.r || tutti.r, L); /* Regia: anche quando a farla ripartire è stato l'altro suo dispositivo */
        const pin = L => c.me === "r" ? chiaveNota(nuovi.r, L) : L === "r" ? c.rpub : (((nuovi.r || tutti.r || {}).chiavi || {})[L] || (c.pins || {})[L]);
        const fidato = async L => { // accetta il file di L solo se firmato dalla chiave nota (o, la prima volta, la registra)
          const txt = testi[L], sig = (F[L + ".sig"] || {}).content, pub = (F[L + ".pub"] || {}).content, nota = pin(L);
          if (c.me === "r" && nota && mio.chiavi[L] && nota !== mio.chiavi[L]) { const ve = OGG(jget(K("vecchie"), {})); ve[L] = mio.chiavi[L]; jset(K("vecchie"), ve); delete STATO.nuoveChiavi[L]; } /* l'altro dispositivo di Regia ha accettato un telefono nuovo: neanche qui è da accettare, né si ripropone quello di prima */
          if (!sig || !pub) return !nota; // versioni precedenti senza firma: accettate finché non c'è una chiave nota
          if (!nota) { if (!(await verifica(txt, sig, pub))) return false;
            const cc = cfg(); if (c.me === "r") { mio.chiavi[L] = pub; tocca("chiavi", L); salvaMio(); } else if (L === "r") { cc.rpub = pub; setCfg(cc); c.rpub = pub; } else { cc.pins = Object.assign({}, cc.pins, { [L]: pub }); setCfg(cc); c.pins = cc.pins; } return true; }
          if (nota !== pub) { if (c.me === "r" && OGG(jget(K("vecchie"), {}))[L] !== pub) STATO.nuoveChiavi[L] = pub; return false; } /* la chiave del telefono appena sostituito non si ripropone */
          return verifica(txt, sig, nota);
        };
        const ordine = [c.me].concat(c.me === "r" ? [] : ["r"]).concat(Object.keys(testi).filter(L => L !== c.me && L !== "r"));
        /* per ogni lettera l'ora dell'ultimo file buono: un file firmato ma più vecchio (rimesso al suo posto da chi ha la chiave GitHub)
           non cancella i dati più recenti; 10 minuti di margine per gli orologi un po' indietro */
        const visti = OGG(jget(K("visti"), {})), vistiW = OGG(jget(K("vistiW"), {})), MARGINE = 10 * 60000; let proprioScartato = false;
        for (const L of ordine) { if (!testi[L]) continue;
          if (L === c.me && c.me === "r" && c.firma && c.firma.pub) { const sig = (F["r.sig"] || {}).content; if (!sig || !(await verifica(testi[L], sig, c.firma.pub))) { STATO.scartati[L] = Date.now(); proprioScartato = true; continue; } }
          /* il mio file riscritto da qualcun altro (chi ha la chiave di famiglia ma non la mia firma) non si unisce: lo rimetto io.
             Vale la mia firma di adesso oppure quella che Regia conosce per me (telefono di prima); al primo collegamento, senza
             chiavi note, si accetta */
          if (L === c.me && c.me !== "r") { const sig = (F[L + ".sig"] || {}).content, nota = (((tutti.r || {}).chiavi) || {})[L];
            if (nota && !sig) { STATO.scartati[L] = Date.now(); proprioScartato = true; continue; } /* firma tolta: come una firma sbagliata */
            if (sig && nota) { let buono = await verifica(testi[L], sig, nota); if (!buono) { try { buono = await verifica(testi[L], sig, (await chiaviFirma()).pub); } catch (e) {} }
              if (!buono) { STATO.scartati[L] = Date.now(); proprioScartato = true; continue; } } }
          if (L !== "r") { const giro = L === c.me ? +c.z || 0 : giroNoto(L); /* file di prima di «Riparti da zero»: come se non ci fosse */
            if (giro) { let d = null; try { d = await decifra(testi[L], c.key); } catch (e) {}
              if (d && (+d.z || 0) < giro) { if (L === c.me) proprioScartato = true; continue; } } }
          if (L !== c.me && !(await fidato(L))) { if (tutti[L]) nuovi[L] = tutti[L]; STATO.scartati[L] = Date.now(); continue; }
          try { const d = pulisci(await decifra(testi[L], c.key), L === c.me, vera); if (!d) continue;
            if (L !== c.me) { const at = typeof d.at === "number" ? d.at : 0, prima = typeof visti[L] === "number" ? visti[L] : 0;
              if (at && prima && (at < prima - MARGINE || (at < prima && d.w && vistiW[L] === d.w))) { if (tutti[L]) nuovi[L] = tutti[L]; if (at < prima - MARGINE) STATO.scartati[L] = Date.now(); continue; } /* stesso telefono, versione più vecchia: copia vecchia servita da GitHub */
              if (at > prima) { visti[L] = Math.min(at, Date.now() + 5 * 60000); if (d.w) vistiW[L] = d.w; } }
            nuovi[L] = d; delete STATO.scartati[L]; } catch (e) { if (L === c.me) proprioIllegibile = true; }
        }
        for (const L of Object.keys(tutti)) if (L !== c.me && !nuovi[L] && CODICI.includes(L)) { if ((+tutti[L].z || 0) < giroNoto(L)) { delete visti[L]; delete vistiW[L]; continue; } nuovi[L] = tutti[L]; } // file sparito o illeggibile: resta l'ultima copia buona
        jset(K("visti"), visti); jset(K("vistiW"), vistiW);
        if (c.me !== "r" && nuovi.r && giroDi(nuovi.r, c.me) > (+c.z || 0)) { svuotaTelefono(); STATO.fase = "scollegato"; return; } /* Regia ha fatto ripartire questa lettera */
        /* Regia riconosce per questa lettera la chiave di un altro telefono: quello che si scrive qui non viene accettato dagli altri */
        if (c.me !== "r") { const notaMia = (((nuovi.r || tutti.r || {}).chiavi) || {})[c.me]; let miaPub = ""; try { miaPub = (await chiaviFirma()).pub; } catch (e) {} STATO.altroTelefono = !!(notaMia && miaPub && notaMia !== miaPub);
          /* era il telefono riconosciuto e non lo è più: Regia ne ha accettato un altro. Da qui non si scrive più nello spazio (altrimenti i due
             telefoni si sovrascrivono a vicenda); un link nuovo da Regia lo rimette in gioco */
          if (notaMia && miaPub && notaMia === miaPub && !c.ricon) { const cc = cfg(); if (cc && cc.me === c.me && cc.gist === c.gist) { cc.ricon = 1; setCfg(cc); c.ricon = 1; } }
          STATO.sostituito = STATO.altroTelefono && !!c.ricon;
          /* da quando: i messaggi di prima erano arrivati (dal telefono riconosciuto) e tengono le loro spunte */
          if (STATO.altroTelefono) { let da = jget(K("nonDa"), 0); if (!da) { da = STATO.sostituito ? Date.now() : (c.dal || Date.now()); jset(K("nonDa"), da); } STATO.nonDa = da; } else if (jget(K("nonDa"), 0)) { jset(K("nonDa"), 0); STATO.nonDa = 0; } }
        if (proprioIllegibile) throw new Error("il tuo file di famiglia non si legge su questo telefono (serve iOS 16.4 o più recente): nulla è stato sovrascritto");
        const rem = nuovi[c.me]; let unito = false, uguale = false;
        const scritto_ = jget(K("visto"), 0), indietro = proprioScartato || !!(rem && ((rem.at || 0) < scritto_ - MARGINE || rem.w === DEV && (rem.at || 0) < scritto_ && Date.now() - scritto_ > 60000)); /* il mio file su GitHub è più vecchio di quello che ho scritto: lo riscrivo.
           Se è di questo telefono basta un minuto (prima può essere una copia vecchia, che GitHub dà per qualche secondo): è una scrittura data per persa, arrivata dopo quella rifatta */
        const impronta = x => JSON.stringify([x.msgs, x.rq, x.prof, x.ris, x.nomi, x.comp, x.lett, x.reaz, x.fiss, x.cene, x.rsvp, x.mod, x.moduli, x.fotoIniz, x.via, x.chiavi, x.moduliT, x.scelte, x.modT, x.modK, x.voti, x.decisi, x.azzera, x.push, x.campanello, x.muti]);
        /* il file l'ha scritto un altro dispositivo con la stessa lettera e questa versione non è ancora stata unita: si unisce sempre
           (non solo se «più nuova»: due salvataggi quasi insieme, o un orologio un po' indietro, non devono far perdere niente) */
        if (rem && (!mio.at || (rem.w && rem.w !== DEV && (rem.at || 0) !== jget(K("vistoR"), 0)) || (rem.w === DEV && (rem.at || 0) > (mio.at || 0)))) { mio = unisci(rem, mio); salvaMio(); unito = impronta(mio) !== impronta(unisci(rem, rem)); jset(K("vistoR"), rem.at || 0); if (!unito) { jset(K("visto"), rem.at || 0); uguale = true; } } // telefono nuovo o altro dispositivo con la stessa lettera (es. iPad): si uniscono i dati
        delete nuovi[c.me]; tutti = nuovi;
        /* riservatezza: i dati degli ampliamenti «Noi due» (regali, lista…) di cui questo telefono non fa parte non si tengono, né in memoria né salvati */
        if (c.me !== "r") try { for (const [L, d] of Object.entries(tutti)) if (d && d.mod && typeof d.mod === "object") { const tolti = Object.keys(d.mod).filter(mid => sezioneDi(mid) === "noi" && !partecipanti(mid).includes(L));
          if (tolti.length) { const mod = Object.assign({}, d.mod); tolti.forEach(mid => delete mod[mid]); tutti[L] = Object.assign({}, d, { mod }); } } } catch (e) {}
        /* i numeri d'uso degli altri servono solo a Regia, per le statistiche: sui telefoni di famiglia non si tengono (25/12/2026) */
        if (c.me !== "r") for (const L of Object.keys(tutti)) if (tutti[L] && tutti[L].uso !== undefined) { tutti[L] = Object.assign({}, tutti[L]); delete tutti[L].uso; }
        jset(TUTTI, tutti);
        mio.ver = window.FM_VER || "";
        if (c.me !== "r" && !STATO.altroTelefono) soloQuesto(); /* le app di famiglia hanno un telefono solo: quello di prima non riceve più avvisi */
        potaMuti();
        const partono = STATO.sostituito ? {} : inPartenza(rem, vera);
        const corpo = lett => JSON.stringify([mio.msgs, mio.rq, mio.prof, mio.ris, mio.nomi, mio.comp, lett, mio.reaz, mio.fiss, mio.ver, mio.cene, mio.rsvp, mio.mod, mio.moduli, mio.fotoIniz, mio.via, mio.chiavi, mio.uso, mio.moduliT, mio.scelte, mio.modT, mio.modK, mio.voti, mio.decisi, mio.azzera, mio.push, mio.campanello, mio.muti]), h = corpo(mio.lett), lettOra = JSON.stringify(mio.lett) || "null";
        if (uguale) { ultimoPush = impr(h); jset(K("hash"), ultimoPush); lettPush = lettOra; } // stessi dati dell'altro dispositivo: niente da rimandare
        /* è cambiato solo il segno «letto» della chat e il suo turno non è arrivato: aspetta, questo controllo non scrive (fino al 26/12/2026 il primo controllo a
           tempo se lo portava via). Qualunque altra cosa da mandare parte come sempre e lo porta con sé; senza un conto alla rovescia acceso non aspetta niente */
        const via = lettiVia; lettiVia = false;
        const aspetta = lettiT && !via && lettPush && impr(h) !== ultimoPush && impr(corpo(JSON.parse(lettPush))) === ultimoPush;
        const scrive = !STATO.sostituito && (unito || indietro || (impr(h) !== ultimoPush && !aspetta) || !(g.files || {})[c.me + ".fm"]);
        if (scrive) {
          mio.at = Math.max(Date.now(), (mio.at || 0) + 1); mio.w = DEV; if (c.z) mio.z = c.z; salvaMio(); /* mai prima di quella di prima: con l'orologio corretto all'indietro gli altri prenderebbero questo file per una copia vecchia */
          const testo = await cifra(mio, c.key), fz = await firma(testo);
          await gh("/gists/" + c.gist, { method: "PATCH", body: JSON.stringify({ files: { [c.me + ".fm"]: { content: testo }, [c.me + ".sig"]: { content: fz.sig }, [c.me + ".pub"]: { content: fz.pub } } }) }, c.token);
          ultimoPush = impr(h); jset(K("hash"), ultimoPush); jset(K("visto"), mio.at); lettPush = lettOra;
        }
        arrivati(partono); suona(); /* prima di ogni altra richiesta: niente deve far tardare il campanello */
        const scaduti = Object.keys(F).filter(fn => INVITO_FILE.test(fn) && scadenzaInvito((F[fn] || {}).content) < Date.now());
        if (scaduti.length) { try { await gh("/gists/" + c.gist, { method: "PATCH", body: JSON.stringify({ files: Object.fromEntries(scaduti.map(fn => [fn, null])) }) }, c.token); } catch (e) { nota(e, "inviti scaduti"); } } // inviti scaduti o rovinati: via
        { const inv = jget(K("invito"), ""); if (inv) try { await (inv !== c.gist ? gh("/gists/" + inv, { method: "DELETE" }, c.token) : gh("/gists/" + inv, { method: "PATCH", body: JSON.stringify({ files: { [invitoFile(c.me)]: null } }) }, c.token)); jset(K("invito"), ""); }
          catch (e) { if (e.status === 404) jset(K("invito"), ""); else nota(e, "invito usato"); } } // l'invito con cui ci si è collegati non vale più, anche se la prima sincronizzazione non era riuscita
        STATO.fase = "ok"; STATO.ts = Date.now(); STATO.err = ""; inciampi = 0;
        chiesto = partito; if (await copiaVecchia()) { STATO.volta = -1; rileggi(); } else { STATO.volta = questa; riletture = 0; }
        if (c.me === "r" && !proprioScartato) copiaDelGiorno(F, testi, c.gist);
        const ipad = +jget(K("ipad"), 0) || 0, ipadVia = ipad && ipad < Date.now();
        if (c.me === "r" && (ipadVia || jget(K("invitiG"), "") !== iso(new Date()))) togliInviti(c, "").then(() => { jset(K("invitiG"), iso(new Date())); if (ipadVia && jget(K("ipad"), 0) === ipad) jset(K("ipad"), 0); }).catch(e => nota(e, "inviti scaduti")); /* una volta al giorno: via gli inviti scaduti; quello dell'iPad appena è passata la sua ora */
      } catch (e) { if (e.subito) ancora = urgente = true;
        else { STATO.fase = "errore"; STATO.err = e.scaduta || e.passa && e instanceof TypeError ? "manca la rete" /* il testo di quell'errore cambia da un iPhone all'altro */ : e.message || String(e); if (e.passa) inciampo(); }
        suona(); /* quello che è già arrivato suona lo stesso */ }
      avvisa();
    })().finally(() => { inCorso = null; if (ancora) { ancora = false; presto(); } });
    return inCorso;
  }
  /* file degli altri: solo i tipi attesi, voci senza id scartate, tempi nel futuro azzerati (non possono «vincere» per sempre) */
  const OGG = v => v && typeof v === "object" && !Array.isArray(v) ? v : {};
  const VOCE_USO = /^[a-z0-9][a-z0-9-]{0,29}$/i; /* nome di una pagina o di un modulo nei numeri d'uso */
  function frena(v, lim, prof) { if (prof > 6 || !v || typeof v !== "object") return v;
    if (Array.isArray(v)) return v.map(x => frena(x, lim, prof + 1));
    const o = {}; for (const [k, x] of Object.entries(v)) { if (k === "__proto__") continue; o[k] = k === "t" && typeof x === "number" && x > lim ? 0 : frena(x, lim, prof + 1); } return o; }
  function pulisci(d, proprio, vera) { /* proprio: l'ha scritto un dispositivo di questa stessa lettera, e le ore restano come sono anche se il suo orologio è avanti: azzerandole i due continuerebbero a correggersi a vicenda */
    if (!d || typeof d !== "object" || Array.isArray(d)) return null; const o = Object.assign({}, d), lim = proprio ? Infinity : (vera || Date.now()) + 5 * 60000;
    const ok = x => x && typeof x === "object" && !Array.isArray(x) && typeof x.id === "string" && x.id.length <= 60;
    o.msgs = Array.isArray(d.msgs) ? d.msgs.filter(x => ok(x) && typeof x.x === "string" && typeof x.a === "string") : [];
    delete o.ck; delete o.lettere; /* i check-in e le lettere di Natale non ci sono più */
    o.rq = Array.isArray(d.rq) ? d.rq.filter(x => ok(x) && typeof x.x === "string") : [];
    o.cene = Array.isArray(d.cene) ? d.cene.filter(x => ok(x) && typeof x.q === "string" && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/.test(x.q)) : [];
    o.msgs = o.msgs.filter(x => typeof x.t === "number").map(x => x.t > lim ? Object.assign({}, x, { t: Date.now() }) : x); /* orologio avanti: l'ora non può stare nel futuro */
    /* proposta (ev = id dell'appuntamento) e sondaggio (sd = { q: domanda, o: 2–4 scelte }) dentro un messaggio: solo nella forma attesa */
    o.msgs = o.msgs.map(x => { if (x.ev === undefined && x.sd === undefined && x.ch === undefined) return x; const y = Object.assign({}, x);
      const fr = chiamataDi(y); if (fr) y.x = fr; else delete y.ch; /* anche nella chat la frase è quella dell'elenco, la stessa dell'avviso e della fascia */
      if (typeof y.ev !== "string" || y.ev.length > 40) delete y.ev;
      const sd = y.sd, opz = sd && typeof sd === "object" && Array.isArray(sd.o) ? sd.o.filter(v => typeof v === "string" && v.trim()).map(v => v.trim().slice(0, 40)).slice(0, 4) : [];
      if (sd && typeof sd === "object" && typeof sd.q === "string" && opz.length >= 2) y.sd = { q: sd.q.slice(0, 120), o: opz }; else delete y.sd; return y; });
    { const numeri = v => { const m = frena(OGG(v), lim, 0), u = {}; Object.keys(m).slice(-300).forEach(j => { const e = m[j]; if (j !== "__proto__" && e && typeof e === "object" && Number.isInteger(e.i) && e.i >= -1 && e.i < 4) u[j] = { i: e.i, t: +e.t || 0 }; }); return u; };
      o.voti = numeri(d.voti); o.decisi = numeri(d.decisi); }
    o.ver = typeof d.ver === "string" ? d.ver.slice(0, 40) : "";
    o.push = telefoni(frena(OGG(d.push), lim, 0));
    { const m = OGG(d.muti); o.muti = {}; Object.keys(m).filter(k => /^[a-fr]\.[\w-]{1,40}$/.test(k) && typeof m[k] === "string" && m[k].length <= 40).slice(0, 40).forEach(k => { o.muti[k] = m[k]; }); } /* telefoni che non ricevono più (vedi muto) */
    { const x = OGG(d.campanello); if (/^[\w-]{87}$/.test(x.k) && /^[\w-]{43}$/.test(x.d)) o.campanello = { u: indirizzoCampana(x.u), k: x.k, d: x.d, t: +x.t > lim ? 0 : +x.t || 0 }; else delete o.campanello; }
    o.via = Array.isArray(d.via) ? d.via.filter(x => typeof x === "string") : [];
    ["prof", "ris", "nomi", "rsvp", "moduli", "moduliT", "fotoIniz", "chiavi", "uso", "reaz", "fiss", "lett", "comp", "tk"].forEach(k => { o[k] = OGG(d[k]); });
    o.reaz = frena(o.reaz, lim, 0); o.fiss = frena(o.fiss, lim, 0);
    { const tk = o.tk; o.tk = {}; Object.keys(tk).forEach(f => { if (f === "__proto__") return; const m = OGG(tk[f]); o.tk[f] = {}; Object.keys(m).forEach(j => { if (j === "__proto__") return; const t = +m[j] || 0; o.tk[f][j] = t > lim ? 0 : t; }); }); }
    const conti = v => { const m = OGG(v), u = {}; Object.keys(m).slice(0, 400).forEach(j => { if (j !== "__proto__") u[j] = Math.max(0, Math.round(+m[j] || 0)); }); return u; };
    if (d.azzera !== undefined) o.azzera = conti(d.azzera);
    /* pagine e moduli aperti, settimana per settimana: solo lunedì scritti come data, voci semplici, numeri interi (al più 14 settimane) */
    const settimane = v => { const m = OGG(v), u = {}; Object.keys(m).filter(j => /^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$/.test(j)).sort().slice(-14).forEach(j => { const w = OGG(m[j]); u[j] = {};
      Object.keys(w).filter(k => VOCE_USO.test(k)).slice(0, 60).forEach(k => { u[j][k] = Math.min(99999, Math.max(0, Math.round(+w[k] || 0))); }); }); return u; };
    o.uso = { g: conti(o.uso.g), s: conti(o.uso.s), sett: settimane(o.uso.sett) }; /* solo numeri: finiscono nella pagina delle statistiche */
    if (o.prof.interessi !== undefined) o.prof = Object.assign({}, o.prof, { interessi: Array.isArray(o.prof.interessi) ? o.prof.interessi.filter(x => typeof x === "string").slice(0, 40) : [] });
    /* linee e tratte del profilo: solo nella forma attesa (un elenco rovinato non deve bloccare le pagine che le mostrano) */
    if (o.prof.linee !== undefined) o.prof = Object.assign({}, o.prof, { linee: Array.isArray(o.prof.linee) ? o.prof.linee.filter(l => typeof l === "string" || (l && typeof l === "object" && typeof l.lin === "string")).map(l => typeof l === "string" ? l : Object.assign({}, l, { pal: Array.isArray(l.pal) ? l.pal.map(x => typeof x === "string" ? x : "").slice(0, 4) : ["", ""] })).slice(0, 20) : [] });
    if (o.prof.tratte !== undefined) o.prof = Object.assign({}, o.prof, { tratte: Array.isArray(o.prof.tratte) ? o.prof.tratte.filter(t => t && typeof t === "object" && !Array.isArray(t)).slice(0, 40) : [] });
    o.mod = frena(OGG(d.mod), lim, 0); Object.keys(o.mod).forEach(k => { o.mod[k] = OGG(o.mod[k]); });
    if (proprio && d.modK) o.modK = frena(OGG(d.modK), lim, 0); else delete o.modK;
    o.scelte = frena(OGG(d.scelte), lim, 0); o.modT = frena(OGG(d.modT), lim, 0); o.rsvp = frena(o.rsvp, lim, 0); o.ris = frena(o.ris, lim, 0);
    return o;
  }
  /* Dati dei moduli su due dispositivi di Regia (iPhone e iPad, 27/12/2026). Un modulo è fatto di sezioni e una sezione di voci: un giorno dei turni, un impegno, una nota.
     modK[modulo]["sezione/voce"] è l'ora dell'ultima modifica, anche di una voce tolta; si ricorda per un anno. Unendo, per ogni voce vale la modifica più recente: non serve
     sapere che cosa l'altro aveva già letto, quindi un invio non riuscito, una risposta persa o due salvataggi insieme non fanno perdere niente né tornare quello che si è tolto.
     Le voci di un elenco si riconoscono dal loro id, dal giorno di partenza (contratti), dall'ora (partite) o, se sono testi, dal testo. Hanno invece una sola ora, e valgono per
     intero, un valore semplice, un elenco dove una voce non si riconosce e le schede: l'inizio di un orario con la fine dell'altro sarebbe un orario inventato */
  const ANNO = 365 * 864e5, SCHEDE = ["imp", "pers"], chiaveVoce = x => typeof x === "string" ? x : String(OGG(x).id || OGG(x).dal || OGG(x).t || "");
  const tipoSez = (s, v) => !v || typeof v !== "object" || SCHEDE.includes(s) ? "" : !Array.isArray(v) ? "mappa" : v.every(x => chiaveVoce(x)) ? "elenco" : "";
  /* le voci di un modulo, nel loro ordine: "sezione/voce", oppure "sezione" se vale per intero (qui o nell'altra versione). La stessa voce scritta due volte: la seconda ha un nome suo */
  function voci(d, altro) { const m = new Map(); Object.keys(d).forEach(s => { const v = d[s], tipo = tipoSez(s, v); if (v === undefined) return;
    if (!tipo || (altro[s] !== undefined && tipoSez(s, altro[s]) !== tipo)) m.set(s, v); else (tipo === "elenco" ? v.map(x => [chiaveVoce(x), x]) : Object.entries(v)).forEach(([j, x]) => { while (m.has(s + "/" + j)) j += "\n"; m.set(s + "/" + j, x); }); }); return m; }
  /* le ore dopo un salvataggio: cambiano solo quelle delle voci cambiate, aggiunte o tolte. Una sezione intera che nasce adesso non ne ha ancora una: di solito è un valore di
     partenza che la pagina scrive da sola al primo uso (i modelli dei turni), e non deve coprire quello scelto sull'altro dispositivo. Finché non ci si è mai collegati (at 0)
     una voce tolta non si ricorda: era solo una prova fatta qui, e non deve togliere quella vera */
  function segnaVoci(k, prima, dopo) { const P = voci(prima, dopo), D = voci(dopo, prima), o = {}; new Set([...Object.keys(k), ...P.keys(), ...D.keys()]).forEach(p => { const a = P.get(p),
    nata = a === undefined && !p.includes("/"), t = nata || JSON.stringify(a) === JSON.stringify(D.get(p)) ? +k[p] || 0 : oraDopo(k[p]); if (t > Date.now() - ANNO && (mio.at || D.has(p))) o[p] = t; }); return o; }
  /* due versioni dello stesso modulo (r = nello spazio, l = qui) con le ore delle loro voci. Alla pari, o senza ore (dati di prima), una voce che c'è da una parte sola resta, e di una
     che c'è da tutte e due vale quella dell'ultimo salvataggio (usaR). Nelle app di famiglia, che hanno un telefono solo, vale tutto l'ultimo salvataggio.
     nuovo: questo dispositivo non ha ancora mai letto lo spazio. Può solo aggiungere: una pagina aperta prima che arrivassero i dati ha i valori di partenza, non quelli veri */
  function fondi(r, l, kr, kl, usaR, nuovo) { if (NS !== "r" && !nuovo) return { m: usaR ? r : l, k: {} };
    const R = voci(r, l), L = voci(l, r), m = {}, k = {}; Object.keys(Object.assign({}, usaR ? r : l, r, l)).forEach(s => { m[s] = R.has(s) || L.has(s) ? undefined : Array.isArray(r[s] || l[s]) ? [] : {}; });
    new Set([...(usaR ? R : L).keys(), ...R.keys(), ...L.keys(), ...Object.keys(kr), ...Object.keys(kl)]).forEach(p => { const a = +kr[p] || 0, b = +kl[p] || 0, inR = R.has(p), inL = L.has(p),
      daR = inR && inL ? nuovo || (a === b ? usaR : a > b) : a === b ? inR : a > b, V = daR ? R : L, t = daR ? a : b, i = p.indexOf("/"), s = p.slice(0, i); if (t > Date.now() - ANNO) k[p] = t;
      if (i < 0) { if (inR || inL) m[p] = V.get(p); } else if (V.has(p)) { if (Array.isArray(m[s])) m[s].push(V.get(p)); else m[s][p.slice(i + 1)] = V.get(p); } });
    Object.values(m).forEach(v => { if (Array.isArray(v) && v.every(x => OGG(x).t && !x.id && !x.dal)) v.sort((x, y) => y.t - x.t); }); /* le partite di Carte: dalla più recente, come le tiene il modulo */
    return { m, k }; }
  function unisci(remoto, locale) { // unione per id (liste) e per chiave (oggetti); a parità vince il locale, ma per le liste quello già nello spazio: un appuntamento nato uguale su tutti e due (la cena di Natale) si rimbalzerebbe per sempre
    const out = Object.assign(vuoto(locale.c || remoto.c), remoto), via = new Set([].concat(Array.isArray(remoto.via) ? remoto.via : [], Array.isArray(locale.via) ? locale.via : []));
    out.via = [...via]; /* tutte: tenendone solo un numero fisso due dispositivi ne terrebbero di diverse, e se le riscriverebbero per sempre */
    delete out.ck; delete out.lettere; ["msgs", "rq", "cene"].forEach(k => { const v = new Map(); (Array.isArray(remoto[k]) ? remoto[k] : []).concat(Array.isArray(locale[k]) ? locale[k] : []).forEach(x => { if (x && x.id && !via.has(x.id) && (!v.has(x.id) || (x.ed || x.m || 0) > (v.get(x.id).ed || v.get(x.id).m || 0))) v.set(x.id, x); }); out[k] = [...v.values()].sort((a, b) => a.t - b.t); });
    /* a parità di chiave vince il dato più recente (campo t), così due dispositivi arrivano allo stesso risultato */
    const piuNuovo = (r, l) => (r && l && typeof r === "object" && typeof l === "object" && (r.t || 0) > (l.t || 0)) ? r : l;
    ["ris", "reaz", "fiss", "rsvp", "scelte", "voti", "decisi", "push", "muti"].forEach(k => { const R0 = remoto[k] || {}, L0 = locale[k] || {}; out[k] = Object.assign({}, R0, L0);
      Object.keys(L0).forEach(j => { if (j in R0) out[k][j] = piuNuovo(R0[j], L0[j]); }); }); out.push = telefoni(out.push);
    /* valori semplici (nomi, compleanni, foto iniziali, chiavi): per ogni voce vince l'ultima modifica segnata in tk, anche quando è una
       cancellazione; senza ore (dati di prima) resta quello di questo dispositivo */
    const rK = OGG(remoto.tk), lK = OGG(locale.tk); out.tk = {};
    ["nomi", "comp", "fotoIniz", "chiavi"].forEach(k => { const R0 = OGG(remoto[k]), L0 = OGG(locale[k]), rt = OGG(rK[k]), lt = OGG(lK[k]); out[k] = {}; out.tk[k] = {};
      new Set([].concat(Object.keys(R0), Object.keys(L0), Object.keys(rt), Object.keys(lt))).forEach(j => { if (j === "__proto__") return; const a = +rt[j] || 0, b = +lt[j] || 0, usaR = a > b || (!(j in L0) && !b);
        const da = usaR ? R0 : L0; if (j in da) out[k][j] = da[j]; if (a || b) out.tk[k][j] = Math.max(a, b); }); });
    /* moduli accesi da Regia: per persona e per modulo vince l'ultima scelta (ora in moduliT) */
    { const RM = OGG(remoto.moduli), LM = OGG(locale.moduli), RT = OGG(remoto.moduliT), LT = OGG(locale.moduliT); out.moduli = {}; out.moduliT = {};
      new Set(Object.keys(RM).concat(Object.keys(LM))).forEach(c => { if (c === "__proto__") return; const r = OGG(RM[c]), l = OGG(LM[c]), rt = OGG(RT[c]), lt = OGG(LT[c]); out.moduli[c] = {}; out.moduliT[c] = {};
        new Set(Object.keys(r).concat(Object.keys(l))).forEach(m => { if (m === "__proto__") return; const a = +rt[m] || 0, b = +lt[m] || 0, usaR = a > b || !(m in l); out.moduli[c][m] = usaR ? r[m] : l[m]; if (a || b) out.moduliT[c][m] = Math.max(a, b); }); }); }
    { const r = remoto.campanello, l = locale.campanello; if (l && !(r && (r.t || 0) >= (l.t || 0))) out.campanello = l; } /* il campanello: vale tutta l'ultima modifica; alla pari quello già nello spazio (gli stessi campi in un altro ordine, e i due apparecchi di Marco se lo riscriverebbero per sempre) */
    /* ripartenze: per lettera vale il numero più alto */
    if (remoto.azzera || locale.azzera) { out.azzera = Object.assign({}, OGG(remoto.azzera)); Object.entries(OGG(locale.azzera)).forEach(([j, v]) => { out.azzera[j] = Math.max(+out.azzera[j] || 0, +v || 0); }); }
    /* contatori d'uso: per giorno e per sezione il numero più alto (non si perdono a ogni unione) */
    { const ru = OGG(remoto.uso), lu = OGG(locale.uso), piu = (x, y) => { const o = {}; [OGG(x), OGG(y)].forEach(v => Object.keys(v).forEach(j => { if (j !== "__proto__") o[j] = Math.max(o[j] || 0, +v[j] || 0); })); return o; };
      const rs = OGG(ru.sett), ls = OGG(lu.sett), sett = {}; new Set(Object.keys(rs).concat(Object.keys(ls))).forEach(j => { if (j !== "__proto__") sett[j] = piu(rs[j], ls[j]); }); /* lo stesso per settimana e per voce */
      out.uso = { g: piu(ru.g, lu.g), s: piu(ru.s, lu.s), sett }; }
    out.lett = {}; [remoto.lett || {}, locale.lett || {}].forEach(o => Object.keys(o).forEach(k => { const v = +o[k] || 0; if (v > (out.lett[k] || 0)) out.lett[k] = v; })); // letto fino a: vince il più avanti
    out.prof = ((remoto.prof || {}).t || 0) > ((locale.prof || {}).t || 0) ? Object.assign({}, locale.prof || {}, remoto.prof) : Object.assign({}, remoto.prof || {}, locale.prof || {});
    /* dati dei moduli: voce per voce (vedi fondi). Uguali a quelli dello spazio: niente da rimandare. Se no il risultato conta come più recente dei due, così lo prende anche un dispositivo che ha ancora la versione di prima */
    const rT = OGG(remoto.modT), lT = OGG(locale.modT), rM = OGG(remoto.mod), lM = OGG(locale.mod), nuovo = !locale.at; out.mod = {}; out.modT = Object.assign({}, rT, lT); delete out.modK;
    new Set(Object.keys(rM).concat(Object.keys(lM))).forEach(k => { const a = rT[k] || 0, b = lT[k] || 0, f = fondi(OGG(rM[k]), OGG(lM[k]), OGG(OGG(remoto.modK)[k]), OGG(OGG(locale.modK)[k]), !(k in lM) || (k in rM && (nuovo || a >= b)), nuovo);
      out.mod[k] = f.m; out.modT[k] = JSON.stringify(f.m) === JSON.stringify(rM[k]) ? a : Math.max(a, b) + 1; if (Object.keys(f.k).length) (out.modK = out.modK || {})[k] = f.k; });
    return out;
  }
  /* ---------- un solo orologio: un unico setInterval (10 s) per tutti i lavori ricorrenti (sincronizzazione, orari, conto dei minuti, metro) ----------
     FM.orologio(nome, ogniMs, fn, { alRitorno }) registra (o sostituisce) un lavoro; FM.orologio(nome) lo toglie. Ad app nascosta non gira niente;
     al ritorno in primo piano parte subito chi ha il periodo scaduto (con alRitorno: sempre, come la sincronizzazione). */
  const OROLOGI = {}, PASSO_OROLOGIO = 10000;
  function orologio(nome, ogniMs, fn, opz) { if (typeof fn !== "function") { delete OROLOGI[nome]; return; } OROLOGI[nome] = { ogni: Math.max(PASSO_OROLOGIO, +ogniMs || 0), fn, ultimo: Date.now(), alRitorno: !!(opz && opz.alRitorno) }; }
  function battito(ritorno) { if (document.hidden) return; const ora = Date.now();
    Object.keys(OROLOGI).forEach(k => { const o = OROLOGI[k]; if (!o || (!(ritorno && o.alRitorno) && ora - o.ultimo < o.ogni - 500)) return; o.ultimo = ora;
      try { const p = o.fn(); if (p && typeof p.catch === "function") p.catch(() => {}); } catch (e) {} }); }
  let volta = 0, chiesto = 0; /* chiesto: quando è partito l'ultimo controllo riuscito */ document.addEventListener("visibilitychange", () => { volta++; }); /* quante volte l'app è tornata davanti o è stata messa via: da lì in poi, finché non si rilegge lo spazio di famiglia, può essere arrivata una busta che qui non si sa (vedi pallino). Prima di battito, che al ritorno fa partire la sincronizzazione */
  setInterval(() => battito(false), PASSO_OROLOGIO);
  document.addEventListener("visibilitychange", () => battito(true));
  /* ---------- un solo lettore degli orari GTT: FM.orari(palina, { forza }) → Promise di { t: [{ m, rt, l, d }], ts, src, err } ----------
     m = minuti dalla mezzanotte «in giornata» (dopo la mezzanotte i passaggi vanno oltre 1440), rt = tempo reale, l = linea, d = direzione (solo GTT).
     Prima il sito GTT, poi GPA (madbob, stessi dati). Una memoria per palina, comune a tutte le pagine (linee, Percorso, Fermate vicine, Muoviti):
     due richieste insieme per la stessa palina ne fanno una sola in rete; dopo un successo si riusa per 25 s, dopo un errore si aspetta 45 s
     (con forza si richiede subito). ts = ora dell'ultimo dato buono (resta, con i suoi passaggi, anche se poi GTT non risponde); g = giorno della lettura. */
  const hm = x => { const m = /^(\d{1,2}):(\d{2})/.exec(String(x || "")); return m && +m[1] < 30 && +m[2] < 60 ? (+m[1]) * 60 + (+m[2]) : null; };
  const nowF = () => { const n = new Date(); return n.getHours() * 60 + n.getMinutes(); };
  /* un orario molto prima di adesso è di domani solo a cavallo della notte (più di 12 ore prima: alle 23:40 le 00:15); un orario di
     qualche ora fa resta di oggi e quindi passato (prima, alle 12:21, le 05:41 di stamattina comparivano come prossime) */
  const inGiornata = m => { const n = nowF(); return m < n - 180 && n - m > 720 ? m + 1440 : m; };
  const ORARI = {}, ORARI_LIMITE = 6000, ORARI_FRESCHI = 25000, ORARI_DOPO_ERRORE = 45000;
  /* al massimo 4 richieste agli orari insieme (con 20 linee in Oggi partivano 40–80 richieste nello stesso istante); il tempo limite
     parte quando tocca alla richiesta, e allo scadere la richiesta si chiude davvero (prima restava aperta) */
  let orariVolo = 0; const orariCoda = [];
  const turno = () => new Promise(ok => { if (orariVolo < 4) { orariVolo++; ok(); } else orariCoda.push(ok); });
  const libera = () => { const n = orariCoda.shift(); if (n) n(); else orariVolo--; };
  const orariJson = async url => { await turno(); let ab = null, tm = 0; try { ab = typeof AbortController === "function" ? new AbortController() : null; } catch (e) {}
    try { return await Promise.race([fetch(url, ab ? { cache: "no-store", signal: ab.signal } : { cache: "no-store" }).then(x => { if (!x.ok) throw new Error("HTTP " + x.status); return x.json(); }),
      new Promise((_, no) => { tm = setTimeout(() => { try { if (ab) ab.abort(); } catch (e) {} no(new Error("timeout")); }, ORARI_LIMITE); })]); }
    finally { clearTimeout(tm); libera(); } };
  function orariDaGTT(j) { if (!Array.isArray(j)) throw new Error("formato"); const o = [], c = {};
    const metti = (l, d, t, rt) => { let m = hm(t); if (m == null) return; m = inGiornata(m); const k = l + "|" + d + "|" + m; if (c[k]) return; c[k] = 1; o.push({ m, rt, l, d }); };
    j.forEach(x => { if (!x || x.Linea == null || x.Linea === "") return; const l = String(x.Linea), d = String(x.Direzione || ""), rt = new Set((Array.isArray(x.PassaggiRT) ? x.PassaggiRT : []).map(String));
      String(x.Passaggi || "").split(";").map(t => t.trim()).filter(Boolean).forEach(t => metti(l, d, t, rt.has(t))); rt.forEach(t => metti(l, d, t, true)); }); return o; }
  function orariDaGPA(j) { if (!Array.isArray(j)) throw new Error("formato"); const o = [], c = {};
    j.forEach(x => { if (!x || x.line == null || x.line === "") return; let m = hm(x.hour); if (m == null) return; m = inGiornata(m); const l = String(x.line), k = l + "|" + m; if (c[k]) return; c[k] = 1; o.push({ m, rt: x.realtime === true || x.realtime === "true" || x.realtime === 1, l, d: "" }); }); return o; }
  function orari(pal, opz) {
    pal = String(pal == null ? "" : pal).trim(); const r = ORARI[pal] || (ORARI[pal] = { t: [], ts: 0, src: "", err: "", next: 0, g: "" });
    if (r.inCorso) return r.inCorso; // richiesta già partita: la stessa per tutti
    if (!(opz && opz.forza) && r.next && Date.now() < r.next) return Promise.resolve(r);
    const p = (async () => {
      try { const buono = (t, src) => { r.t = t.filter(e => e.m >= nowF() - 1).sort((a, b) => a.m - b.m).slice(0, 240); r.ts = Date.now(); r.g = new Date().toDateString(); r.src = src; r.err = ""; r.next = Date.now() + ORARI_FRESCHI; return r; };
        let gtt = null; try { gtt = orariDaGTT(await orariJson(`https://www.gtt.to.it/cms/index.php?option=com_gtt&task=palina.getTransitiOld&palina=${encodeURIComponent(pal)}&bacino=U&realtime=true&get_param=value`)); } catch (e) {}
        if (gtt && gtt.length) return buono(gtt, "GTT");
        try { return buono(orariDaGPA(await orariJson(`https://gpa.madbob.org/query.php?stop=${encodeURIComponent(pal)}`)), "GPA"); } catch (e) {}
        if (gtt) return buono(gtt, "GTT"); // GTT ha risposto, ma senza passaggi (e GPA tace): è una risposta, non un errore
        r.err = navigator.onLine === false ? "manca la rete" : "GTT non risponde"; r.next = Date.now() + ORARI_DOPO_ERRORE; return r;
      } finally { r.inCorso = null; } })();
    r.inCorso = p; return p;
  }
  orari.nota = pal => ORARI[String(pal == null ? "" : pal).trim()] || null; // quello che c'è in memoria per una palina, senza chiedere niente
  orari.dimentica = pal => { (pal == null ? Object.keys(ORARI) : [String(pal).trim()]).forEach(k => { if (ORARI[k] && !ORARI[k].inCorso) delete ORARI[k]; }); };
  /* i tocchi vicini partono insieme, dopo sei decimi. Quello che fa suonare il campanello (un messaggio, una chiamata, un invito) non aspetta: parte subito, o appena finisce il controllo in corso */
  const presto = () => { clearTimeout(timer); timer = setTimeout(sync, urgente ? 0 : 600); };
  /* un inciampo che passa da solo (GitHub occupato o in errore, un attimo senza rete), con qualcosa che aspetta di partire o un avviso di cui qui non si sa ancora: si riprova dopo due, quattro e
     otto secondi circa, poi ai controlli di sempre. «Circa»: telefoni che hanno inciampato insieme non devono riprovare insieme. Non di più: GitHub conta gli scritti di tutta la famiglia */
  let inciampi = 0; const inciampo = () => { if (inciampi >= 3 || navigator.onLine === false || !(Object.keys(inAttesa()).length || campanaAccesa() && STATO.volta !== volta)) return;
    clearTimeout(timer); timer = setTimeout(sync, 2000 * 2 ** inciampi++ * (.7 + Math.random() * .6)); };
  addEventListener("online", () => presto()); /* torna la rete: quello che era in attesa (messaggi, risposte) parte subito */
  orologio("riprova", 20000, () => { if (STATO.fase === "errore" && STATO.err === "manca la rete" && navigator.onLine !== false) return sync(); }); /* rete caduta a metà: si riprova presto, senza aspettare il minuto (gli altri errori no: non passano da soli) */
  orologio("sync", 60000, sync, { alRitorno: true }); // ogni 60 s ad app aperta e a ogni ritorno in primo piano (come prima, ma sull'orologio comune)
  ripristina().then(sync);

  /* ---------- azioni ---------- */
  /* un messaggio nella chat di famiglia (l'unica): risp = id del messaggio a cui si risponde */
  function invia(testo, risp) {
    testo = String(testo || "").trim().slice(0, LUNGO); if (!testo || !chatAttiva()) return;
    const m = { id: id(), t: Date.now(), a: CHAT, x: testo }; if (risp && typeof risp === "string") m.r = risp.slice(0, 40);
    mio.msgs.push(m); mio.msgs = mio.msgs.slice(-MAXMSG); segnaNuovo(m.id); salvaMio(); avvisa(); presto();
  }
  function chiamaTutti(i) { const x = CHIAMATE[i]; if (!x || !chatAttiva()) return null;
    const m = { id: id(), t: Date.now(), a: CHAT, x, ch: i + 1 }; mio.msgs.push(m); mio.msgs = mio.msgs.slice(-MAXMSG); segnaNuovo(m.id); salvaMio(); avvisa(); presto(); return m; }
  /* modifica ed eliminazione: ognuno i propri messaggi, quando vuole (ogni telefono scrive solo il proprio file) */
  const modificabile = m => !!m && m.da === io();
  function modificaMsg(mid, testo) { testo = String(testo || "").trim().slice(0, LUNGO); const m = mio.msgs.find(x => x.id === mid && x.a === CHAT);
    if (!testo || !m || m.ch) return false; /* una chiamata non si riscrive: la sua frase è quella dell'avviso */ if (m.x !== testo) { m.x = testo; m.ed = oraDopo(m.ed); segnaAttesa(mid, true); salvaMio(); avvisa(); presto(); } return true; }
  /* reazione (una per persona e messaggio; la stessa di nuovo la toglie) */
  function reagisci(mid, e) { mio.reaz = mio.reaz || {}; const ora = (mio.reaz[mid] || {}).e; mio.reaz[mid] = { e: ora === e ? "" : String(e).slice(0, 8), t: oraDopo((mio.reaz[mid] || {}).t) };
    const ids = new Set(messaggi().map(m => m.id)); Object.keys(mio.reaz).forEach(k => { if (!ids.has(k)) delete mio.reaz[k]; });
    const tieni = Object.entries(mio.reaz).sort((a, b) => b[1].t - a[1].t).slice(0, 300); mio.reaz = Object.fromEntries(tieni); salvaMio(); avvisa(); presto(); }
  const reazioniDi = mid => { const out = []; for (const [da, d] of Object.entries(tutto())) { const r = (d.reaz || {})[mid]; if (r && REAZ.includes(r.e)) out.push({ da, e: r.e }); } return out; }; // solo le reazioni previste: il valore finisce nella pagina
  /* messaggio fissato in alto (es. la decisione presa): vale l'ultima scelta di chiunque (id vuoto = tolto) */
  const inAlto = mid => { mio.fiss = Object.assign(OGG(mio.fiss), { [CHAT]: { id: mid || "", t: oraDopo(OGG(OGG(mio.fiss)[CHAT]).t) } }); };
  function fissa(mid) { inAlto(mid); salvaMio(); avvisa(); presto(); }
  const fissatoDi = () => { let best = null; for (const [, d] of Object.entries(tutto())) { const f = (d.fiss || {})[CHAT]; if (f && (!best || f.t > best.t)) best = f; }
    return best && best.id ? messaggi().find(m => m.id === best.id) || null : null; };
  /* 🍝 Proponi una cena o una festa: nasce l'appuntamento nel calendario (per tutti) e nella chat un riquadro con «Ci sono / Forse / Non riesco».
     Il testo del messaggio dice la stessa cosa a parole (per chi ha ancora la versione di prima). Chi propone risulta presente. */
  function proponi(o) { o = o || {}; const k = o.k === "festa" ? "festa" : "cena", ev = nuovoEvento({ k, q: o.q, d: o.d, n: o.n, per: "tutti" }); if (!ev) return null;
    mio.rsvp[ev.id] = { s: "si", p: "", t: Date.now() };
    const mid = id(); mio.msgs.push({ id: mid, t: Date.now(), a: CHAT, x: `${TIPI_CAL[k]}: ${quandoTxt(ev.q)}${ev.d ? " · " + ev.d : ""}. Ci siete?`, ev: ev.id }); mio.msgs = mio.msgs.slice(-MAXMSG); segnaNuovo(mid); salvaMio(); avvisa(); presto(); return ev; }
  /* 📊 sondaggio veloce: una domanda, da 2 a 4 scelte; il voto di ognuno sta nel suo file (voti), uno per persona, si può cambiare */
  function sondaggio(q, opz) { q = String(q || "").trim().slice(0, 120); opz = (Array.isArray(opz) ? opz : []).map(v => String(v || "").trim().slice(0, 40)).filter(Boolean).filter((v, i, a) => a.indexOf(v) === i).slice(0, 4);
    if (!q || opz.length < 2) return false; const mid = id(); mio.msgs.push({ id: mid, t: Date.now(), a: CHAT, x: "📊 " + q + " (" + opz.join(" / ") + ")", sd: { q, o: opz } }); mio.msgs = mio.msgs.slice(-MAXMSG); segnaNuovo(mid); salvaMio(); avvisa(); presto(); return true; }
  const potaMappa = k => { const ids = new Set(messaggi().map(m => m.id)), v = mio[k] = OGG(mio[k]); Object.keys(v).forEach(j => { if (!ids.has(j)) delete v[j]; }); };
  const votiDi = mid => { const o = {}; for (const [da, d] of Object.entries(tutto())) { const v = (d.voti || {})[mid]; if (v && Number.isInteger(v.i) && v.i >= 0) o[da] = v.i; } return o; };
  /* deciso: l'ultima scelta di chiunque (i = scelta vincente; -1 = riaperto) */
  const decisoDi = mid => { let best = null; for (const [, d] of Object.entries(tutto())) { const f = (d.decisi || {})[mid]; if (f && (!best || (f.t || 0) > (best.t || 0))) best = f; } return best && Number.isInteger(best.i) && best.i >= 0 ? best : null; };
  const scaduto = m => Date.now() - m.t > 7 * 864e5; /* un sondaggio senza decisione si chiude da solo dopo 7 giorni */
  function vota(mid, i) { if (decisoDi(mid)) return; potaMappa("voti"); const ora = (mio.voti[mid] || {}).i; mio.voti[mid] = { i: ora === i ? -1 : i, t: oraDopo((mio.voti[mid] || {}).t) }; salvaMio(); avvisa(); presto(); }
  /* «Deciso»: chiude il sondaggio sulla scelta i e lo mette in alto; con -1 si riapre (e si toglie dall'alto se era lui) */
  function decidi(mid, i) { potaMappa("decisi"); mio.decisi[mid] = { i, t: oraDopo(OGG(mio.decisi[mid]).t) }; const f = fissatoDi();
    if (i >= 0) inAlto(mid); else if (f && f.id === mid) inAlto("");
    salvaMio(); avvisa(); presto(); }
  /* promemoria: cene e feste dei prossimi 14 giorni a cui non ho ancora risposto (le mie solo oggi e domani: a chi propone non si chiede subito) */
  const ARRIVO = 14, entro = g => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + g); return d.getTime(); };
  const daRispondere = () => { const ora = Date.now(), me = io();
    return me ? cene().filter(x => { const t = new Date(x.q).getTime(); return t > ora && t < entro(x.da === me ? 2 : ARRIVO + 1) && invitati(x).includes(me) && !(OGG(mio.rsvp)[x.id] || {}).s; }) : []; };
  /* tutto quello che aspetta una mia risposta in chat: proposte future senza il mio sì/no e sondaggi aperti senza il mio voto */
  const inSospeso = () => { const me = io(); if (!me) return 0; const ora = Date.now(); let n = cene().filter(x => new Date(x.q).getTime() > ora && invitati(x).includes(me) && !(OGG(mio.rsvp)[x.id] || {}).s).length;
    try { n += messaggi().filter(m => m.sd && !decisoDi(m.id) && votiDi(m.id)[me] == null).length; } catch (e) {} return n; };
  /* il riquadro del promemoria per la pagina Oggi (vuoto se non c'è niente a cui rispondere); i tre tasti rispondono subito, da qualunque pagina */
  /* due telefoni sulla stessa lettera: chi non è riconosciuto lo legge chiaro, e Regia sa che deve decidere */
  const telefonoHtml = () => { try { const riq = t => `<div class="card" role="alert" style="border:2px solid #ff9f0a;background:color-mix(in srgb,#ff9f0a 12%,var(--fm-bg,#fff))">${t}</div>`;
    if (io() === "r") { const L = Object.keys(STATO.nuoveChiavi || {}); return L.length ? riq(`<b style="color:inherit">⚠️ ${esc(L.map(nome).join(", "))}: telefono nuovo da accettare</b><p style="margin:4px 0 0;color:inherit">Si è collegato da un telefono diverso da quello che conosci. Finché non tocchi «Accetta la chiave nuova» in <b>Collegamenti</b>, quello che scrive da lì non arriva a nessuno. Se accetti, vale il telefono nuovo e quello di prima smette di funzionare.</p>`) : ""; }
    if (STATO.sostituito) return riq(`<b style="color:inherit">⚠️ Questo telefono è stato sostituito</b><p style="margin:4px 0 0;color:inherit">Per ${esc(nome(io()))} adesso vale un altro telefono: da qui puoi leggere, ma quello che scrivi <b>non arriva agli altri</b>. Per usare di nuovo questo, chiedi a ${esc(nome("r"))} un link nuovo.</p>`);
    if (STATO.err === "spazio di famiglia non trovato") return riq(`<b style="color:inherit">⚠️ Family non è più collegata</b><p style="margin:4px 0 0;color:inherit">Lo spazio di famiglia è stato rinnovato: quello che scrivi <b>non arriva agli altri</b>. Chiedi a ${esc(nome("r"))} il nuovo link, poi qui in ☰ → Impostazioni tocca «Ricollega con un nuovo codice» e incollalo. Usa questa app, non un'icona nuova: così i tuoi dati restano.</p>`); /* dopo «Rinnova lo spazio» */
    return STATO.altroTelefono ? riq(`<b style="color:inherit">⚠️ Questo telefono non è riconosciuto</b><p style="margin:4px 0 0;color:inherit">Per ${esc(nome(io()))} la famiglia riconosce un altro telefono: quello che scrivi da qui <b>non arriva agli altri</b>. Se questo è il telefono giusto, chiedi a ${esc(nome("r"))} di aprire Collegamenti e toccare «Accetta la chiave nuova».</p>`) : ""; } catch (e) { return ""; } };
  /* memoria del telefono piena: quello che scrivi resta solo finché l'app è aperta */
  const memoriaHtml = () => MEMPIENA ? `<div class="card" role="alert" style="border:2px solid #dc2626;background:color-mix(in srgb,#dc2626 12%,var(--fm-bg,#fff))"><b style="color:inherit">⚠️ La memoria di Safari per Family è piena</b><p style="margin:4px 0 0;color:inherit">Quello che scrivi arriva agli altri, ma su questo telefono non si salva. Togli qualche nota o voce vecchia che non serve più: l'avviso sparisce appena c'è di nuovo posto.</p></div>` : "";
  const promemoriaHtml = () => memoriaHtml() + telefonoHtml();
  /* ---------- «📌 In arrivo» in cima a Oggi (29/12/2026): lo stesso riquadro nelle app di tutti e in quella di Marco ----------
     Al massimo tre righe, dalla più vicina (il resto è dietro «Altre»): gli inviti a cui non ho risposto (i tre tasti stanno qui e in nessun altro posto), i sondaggi
     aperti senza il mio voto, il turno di oggi o di domani, la prossima data dei moduli che ne hanno («date» nel catalogo). Sotto, le novità non ancora guardate
     («novita» nel catalogo). Se non c'è niente il riquadro non c'è. Usa quello che il telefono ha già: in rete chiede solo i moduli e il file delle novità, dal nostro
     sito. Per Marco valgono i moduli dati ad almeno una persona. */
  let arr = null, arrTutte = false, arrModT = 0, arrNovT = 0, chatMira = ""; /* arr = il riquadro a schermo; chatMira = il sondaggio su cui aprire la chat */
  const attivo = mid => idsSezione(sezioneDi(mid)).includes(mid);
  /* una data di un modulo: da = inizio, a = fine, t = titolo; conta il momento più vicino: l'inizio finché deve cominciare e per tutto il primo giorno, poi la fine */
  const dateDi = mid => { const m = MODULI[mid], ora = Date.now(); if (!m || typeof m.date !== "function") return [];
    return m.date().filter(x => x.a > ora).map(x => Object.assign({}, x, { quando: x.da >= entro(0) ? x.da : x.a })).filter(x => x.quando < entro(ARRIVO + 1)).sort((p, q) => p.quando - q.quando).filter((x, i) => !i || x.quando < entro(2)); }; /* la prima, e tutte quelle di oggi e di domani */
  const dataTxt = x => { const h = d => oraTxt(d).replace(/^0/, ""), n = giorniA(x.quando), un = iso(x.da) === iso(x.a), fine = oraTxt(x.a) === "23:59" ? "" : h(x.a), g = n === 0 ? "oggi" : n === 1 ? "domani" : "", al = "fino a " + (giorniA(x.a) === 1 ? "domani" : dataBreve(x.a)) + (fine ? " alle " + fine : "");
    if (x.da > Date.now()) return (g || "tra " + n + " giorni, " + dataBreve(x.da)) + (oraTxt(x.da) !== "00:00" ? " alle " + h(x.da) : un && fine ? " entro le " + fine : "");
    return un ? "oggi" + (fine ? " entro le " + fine : "") : x.quando === x.da ? "da oggi, " + al : n === 0 ? "oggi è l'ultimo giorno" + (fine ? ", entro le " + fine : "") : al; };
  /* il posto nella lista: l'ora vera; una data senza un'ora sta in testa al suo giorno, come nei calendari */
  const postoDi = d => /^(00:00|23:59)$/.test(oraTxt(d)) ? new Date(d).setHours(0, 0, 0, 0) : +d;
  /* finito: tutte le sue ore sono passate (non una notte, che finisce domani) */
  const turnoFinito = t => { const o = new Date(), ora = o.getHours() * 60 + o.getMinutes(), F = [[t.da, t.a], [t.da2, t.a2]].filter(f => f[0]).map(f => f.map(minDi)); return !!F.length && F.every(([da, a]) => a != null && a > da && ora >= a && da >= F[0][0]); };
  function righeArrivo() { const me = io(), R = []; if (!me) return R;
    const riga = (q, k, dove, icona, titolo, sotto, tasti) => R.push({ q, k, h: `<div class="arr-r${tasti ? " fm-prom" : ""}"><button type="button" class="arr-b" data-arr="${esc(dove)}"><span aria-hidden="true">${icona}</span><span class="arr-t"><b>${titolo}</b>${sotto ? `<small>${sotto}</small>` : ""}</span><i aria-hidden="true">›</i></button>${tasti || ""}</div>` });
    CATALOGO.filter(x => x.date && attivo(x.id)).forEach(x => { try { dateDi(x.id).forEach(d => riga(postoDi(d.quando), 0, x.id, esc(x.icona), esc(d.t), esc(x.breve || x.nome) + " · " + dataTxt(d))); } catch (e) {} }); /* un modulo che si rompe non porta via le altre righe */
    daRispondere().forEach(x => riga(+new Date(x.q), 1, "calendario", TIPI_CAL[tipoDi(x)].split(" ")[0], esc(titoloEv(x)), quandoBreve(x.q) + (x.d ? " · " + esc(x.d) : ""),
      `<span class="ev-s" role="group" aria-label="${esc(titoloEv(x))}">${["si", "forse", "no"].map(st => `<button type="button" data-prs="${st}" data-c="${esc(x.id)}">${{ si: "✓ Ci sono", forse: "? Forse", no: "✗ No" }[st]}</button>`).join("")}</span>`));
    /* un invito cambiato dopo che si è risposto: si dice, con la risposta che si era data (il luogo, che può essere lungo, dopo); il tocco porta al suo giorno nel Calendario, dove si risponde di nuovo */
    daRidire().forEach(([x, detto]) => { if (new Date(x.q).getTime() < entro(ARRIVO + 1)) riga(+new Date(x.q), 1, "g:" + x.q.slice(0, 10), TIPI_CAL[tipoDi(x)].split(" ")[0], esc(titoloEv(x)), "✏️ invito cambiato · " + quandoBreve(x.q) + " · " + detto + (x.d ? " · " + esc(x.d) : "")); });
    const S = messaggi().filter(m => m.sd && !scaduto(m) && !decisoDi(m.id) && votiDi(m.id)[me] == null);
    if (S.length) riga(entro(1), 2, "sd:" + S[0].id, "📊", S.length > 1 ? S.length + " sondaggi da votare" : esc(S[0].sd.q), S.length > 1 ? S.map(m => esc(m.sd.q)).join(" · ") : S[0].da === me ? "il tuo sondaggio: non hai ancora votato" : "sondaggio di " + esc(nome(S[0].da)) + ": tocca per votare");
    const [t0, t1] = [0, 1].map(n => turnoDel(iso(new Date(entro(n))))), lav = t => !!t && t.tipo === "lavoro", oggi = lav(t0) && !turnoFinito(t0), txt = t => esc(turnoTesto(t).replace(/^\S+ /, ""));
    if (oggi || lav(t1)) riga(entro(oggi ? 0 : 1) + (minDi((oggi ? t0 : t1).da) || 0) * 6e4, 3, "turni", "💼", oggi ? "Oggi: " + txt(t0) : "Domani: " + txt(t1), oggi && t1 ? "domani: " + txt(t1) : "");
    return R.sort((a, b) => a.q - b.q || a.k - b.k); }
  const arrivoHtml = () => { try { const R = righeArrivo(), q = arrTutte ? 0 : R.length - 3, N = MODULI.novita && MODULI.novita.usa, nov = N ? CATALOGO.filter(x => x.novita && attivo(x.id)).map(x => [x, N.nuove(x.id)]).filter(x => x[1]) : []; if (!R.length && !nov.length) return "";
    return `<section class="card arr" aria-label="${R.length ? "In arrivo" : "Novità"}">${R.length ? "<h3>📌 In arrivo</h3>" : ""}${(q > 0 ? R.slice(0, 3) : R).map(x => x.h).join("")}${q > 0 ? `<button type="button" class="arr-a" data-arr="altre">${q === 1 ? "Un'altra cosa" : "Altre " + q + " cose"} ▾</button>` : ""}` +
      (nov.length ? `<div class="arr-n"><span aria-hidden="true">🔔</span><div>${nov.map(([x, n]) => `<button type="button" data-nv="${esc(x.id)}">${esc(x.breve || x.nome)}: ${n} novità ›</button>`).join("")}</div></div>` : "") + "</section>"; } catch (e) { return ""; } };
  function disegnaArrivo() { if (!arr || !arr.el.isConnected) { arr = null; orologio("arrivo"); return false; } const h = arrivoHtml(); if (h !== arr.h) { arr.h = h; arr.el.innerHTML = h; } return true; }
  /* i moduli con le date e quello delle novità si caricano da qui se la pagina non li ha già: al più una volta al minuto, e il file delle novità ogni 10 minuti finché non arriva (poi ci pensa il suo modulo, ogni 3 ore) */
  function aggiornaArrivo() { if (!disegnaArrivo()) return; const M = CATALOGO.filter(x => (x.date || x.novita) && attivo(x.id)), nov = M.some(x => x.novita); if (!M.length || Date.now() - arrModT < 55000) return; arrModT = Date.now();
    return Promise.all(M.filter(x => x.date).map(x => x.id).concat(nov ? "novita" : []).map(caricaModulo)).then(() => { disegnaArrivo(); if (!nov || !MODULI.novita || Date.now() - arrNovT < 6e5) return; arrNovT = Date.now(); return MODULI.novita.usa.aggiorna(false).then(disegnaArrivo); }); }
  /* la scheda «Novità» del modulo appena aperto, sotto la testata (il modulo può arrivare dalla rete: si aspetta che ci sia); se in cima ha degli avvisi, più giù quanto basta per vedere la prima novità intera */
  function versoNovita(mid) { let n = 0; const t = setInterval(() => { const c = document.getElementById("nv-" + mid);
    if (c) { const su = testaDi(c).getBoundingClientRect().bottom + 8, r = (c.querySelector("[data-nuova]") || c).getBoundingClientRect(); scorre(c).scrollTop += Math.max(c.getBoundingClientRect().top - su, Math.min(r.top - su, r.bottom - innerHeight + 90)); }
    if (c || ++n > 60) clearInterval(t); }, 100); }
  /* gli inviti che aspettano qualcosa da me, per il riquadro «Calendario» di Oggi (ev: l'appuntamento che mostra). da: gli manca la prima risposta; mio: che cosa dire accanto a lui; altro: il primo
     di quelli più lontani di due settimane, che «In arrivo» non mostra (uno alla volta: risposto a quello, compare il prossimo) */
  const notaInviti = ev => { const A = invitiPer(io()), detto = x => (OGG(mio.rsvp)[x.id] || {}).s, q = ev && A.find(x => x.id === ev.id), z = A.find(x => (!ev || x.id !== ev.id) && new Date(x.q).getTime() >= entro(ARRIVO + 1));
    return { da: !!q && !detto(q), mio: !q ? "" : detto(q) ? " · cambiato" : " · non hai ancora risposto", altro: z ? `<br>${detto(z) ? "✏️ Cambiato" : "📩 Da rispondere"}: ${esc(titoloEv(z))}, ${quandoBreve(z.q)}` : "" }; };
  function uiArrivo(el, vai) { arr = { el, h: "" };
    el.onclick = e => { const b = e.target.closest("[data-arr],[data-nv]"); if (!b) return; const k = b.dataset.arr, nv = b.dataset.nv;
      if (nv) { vai(nv); versoNovita(nv); } else if (k === "altre") { arrTutte = true; disegnaArrivo(); } else if (k.startsWith("sd:")) { chatMira = k.slice(3); vai("messaggi"); chatMira = ""; } else if (k.startsWith("g:")) { const d = new Date(k.slice(2) + "T12:00"); calGiorno = k.slice(2); calMese = new Date(d.getFullYear(), d.getMonth(), 1); calPag = 0; vai("calendario"); } /* un invito cambiato: il suo giorno */
      else { if (k === "calendario") { calGiorno = null; calPag = 0; } vai(k); } }; /* il Calendario sull'elenco, non sul giorno che si era scelto */
    aggiornaArrivo(); orologio("arrivo", 60000, aggiornaArrivo, { alRitorno: true }); }
  guardiaTocchi(window, "[data-prs],#fmArr button,[data-apre],[data-modev],[data-a=nomod],[data-a=nuovo]"); /* prima di chi risponde: dopo un tocco le righe salgono, e sotto il dito c'è già un altro invito; data-apre: i tasti che aprono un'altra pagina o il tavolo; gli ultimi tre entrano ed escono dal modulo di un appuntamento */
  document.addEventListener("click", e => { const b = e.target && e.target.closest && e.target.closest("[data-prs]"); if (b && io()) { e.stopPropagation(); rispondiCena(b.dataset.c, b.dataset.prs, ""); } }, true);
  function eliminaMsg(mid) { if (!mio.msgs.some(m => m.id === mid)) return; mio.msgs = mio.msgs.filter(m => m.id !== mid); mio.via = (Array.isArray(mio.via) ? mio.via : []).concat([mid]); salvaMio(); avvisa(); presto(); }
  function richiesta(x) { x = String(x || "").trim().slice(0, 1500); if (!x) return; mio.rq.push({ id: id(), t: Date.now(), x }); mio.rq = mio.rq.slice(-MAXRQ); salvaMio(); avvisa(); presto(); }
  function profilo(p) { mio.prof = Object.assign({}, mio.prof, p, { t: oraDopo(OGG(mio.prof).t) }); salvaMio(); avvisa(); presto(); }
  function rispondi(rid, stato, testo) { mio.ris[rid] = { s: stato, r: String(testo || "").slice(0, 1000), t: oraDopo(OGG(mio.ris[rid]).t) }; salvaMio(); avvisa(); presto(); }

  /* calendario di famiglia (cene comprese): l'appuntamento sta nel file di chi lo crea, le risposte nel file di ciascuno.
     k = tipo, n = titolo, per = "tutti" oppure le lettere di chi lo vede (chi lo crea lo vede sempre, Regia vede tutto) */
  const TIPI_CAL = { cena: "🍝 Cena", festa: "🎉 Festa", impegno: "📌 Impegno", visita: "🩺 Visita", sport: "⚽ Sport", viaggio: "🧳 Viaggio" };
  const CON_RISPOSTA = ["cena", "festa"];
  const tipoDi = x => TIPI_CAL[x.k] ? x.k : "cena";
  const perDi = x => Array.isArray(x.per) ? x.per.filter(c => CODICI.includes(c)) : "tutti";
  const titoloEv = x => x.n || (tipoDi(x) === "cena" ? "Cena di famiglia" : TIPI_CAL[tipoDi(x)].slice(3));
  /* 🔔 un invito (cena o festa) ancora da venire fa suonare il campanello agli invitati quando nasce ("e:") e quando cambia giorno o ora ("s:"): 1/1/2027, deciso da Marco.
     Non per un cambio di solo luogo o titolo, non per gli altri appuntamenti, non per una risposta */
  const invitoFuturo = x => CON_RISPOSTA.includes(tipoDi(x)) && new Date(x.q).getTime() > Date.now(), versioneDi = x => Math.floor(x.m || x.t) || 0; /* versioneDi: quando è stato messo, o cambiato l'ultima volta */
  function nuovoEvento(o) { o = o || {}; if (!o.q || isNaN(new Date(o.q))) return null; const per = Array.isArray(o.per) ? o.per.filter(c => CODICI.includes(c) && c !== io()) : "tutti";
    const ev = { id: typeof o.id === "string" && /^[a-z0-9]{3,20}$/.test(o.id) ? o.id : id(), t: Date.now(), q: String(o.q).slice(0, 16), k: TIPI_CAL[o.k] ? o.k : "cena", n: String(o.n || "").trim().slice(0, 80), d: String(o.d || "").slice(0, 80), x: String(o.x || "").slice(0, 300), per };
    mio.cene.push(ev); if (mio.cene.length > 200) { const ora = new Date(Date.now() - 864e5).toISOString().slice(0, 16), vecchi = mio.cene.filter(x => x.q < ora).sort((a, b) => a.q < b.q ? -1 : 1).slice(0, mio.cene.length - 200).map(x => x.id); mio.cene = mio.cene.filter(x => !vecchi.includes(x.id)).slice(-200); } /* si tolgono prima i passati più vecchi */ if (invitoFuturo(ev)) segnaNuovo("e:" + ev.id); salvaMio(); avvisa(); presto(); return ev; }
  /* cambia un appuntamento proprio tenendo lo stesso id: le risposte («ci sono», «porto io») restano; «m» dice agli altri quando è cambiato */
  function modificaEvento(cid, o) { const i = mio.cene.findIndex(x => x.id === cid); if (i < 0 || !o || !o.q || isNaN(new Date(o.q))) return null; const v = mio.cene[i];
    const per = Array.isArray(o.per) ? o.per.filter(c => CODICI.includes(c) && c !== io()) : "tutti";
    const ev = Object.assign({}, v, { q: String(o.q).slice(0, 16), k: TIPI_CAL[o.k] ? o.k : v.k, n: String(o.n || "").trim().slice(0, 80), d: String(o.d || "").slice(0, 80), x: String(o.x || "").slice(0, 300), per, m: Math.max(oraDopo(v.m), versioneDi(v) + 1) }); /* sempre dopo com'era prima, anche se è nato con l'orologio avanti: se no nessuno saprebbe del cambio */
    mio.cene = mio.cene.slice(); mio.cene[i] = ev; if (invitoFuturo(ev)) { if (!CON_RISPOSTA.includes(tipoDi(v))) segnaNuovo("e:" + ev.id); else if (ev.q !== v.q) segnaNuovo("s:" + ev.id); } salvaMio(); avvisa(); presto(); return ev; }
  function annullaCena(cid) { mio.cene = mio.cene.filter(x => x.id !== cid); mio.via = (Array.isArray(mio.via) ? mio.via : []).concat([cid]); salvaMio(); avvisa(); presto(); }
  /* v: com'era l'invito quando si è risposto. Senza rete si può rispondere sotto il giorno di prima: saputo del cambio, si chiede di nuovo. Non conta di chi è l'orologio avanti */
  function rispondiCena(cid, stato, porto) { const x = eventiDi(() => true).find(x => x.id === cid); mio.rsvp[cid] = Object.assign({ s: stato, p: stato === "no" ? "" : String(porto || "").slice(0, 80), t: oraDopo(OGG(mio.rsvp[cid]).t) }, x && { v: versioneDi(x) }); /* chi non viene non porta niente */ salvaMio(); avvisa(); presto(); }
  const vedeEvento = x => { if (tuttoVisibile() || x.da === io()) return true; const p = perDi(x); return p === "tutti" || p.includes(io()); };
  const eventi = () => eventiDi(vedeEvento);
  function eventiDi(vede) { const per = new Map(); for (const [da, d] of Object.entries(tutto())) (Array.isArray(d.cene) ? d.cene : []).forEach(x => { if (x && typeof x.id === "string" && typeof x.q === "string") { const e = Object.assign({}, x, { da }); if (!vede(e)) return;
      const c = per.get(x.id); if (!c || (da === "r" && c.da !== "r") || (c.da !== "r" && (x.t || 0) < (c.t || 0))) per.set(x.id, e); } }); // stesso id da due persone: vale quello di Regia o il primo creato
    return [...per.values()].sort((a, b) => a.q < b.q ? -1 : 1); }
  /* presenti: solo chi è invitato all'appuntamento */
  const invitati = x => (perDi(x) === "tutti" ? CODICI : [x.da].concat(perDi(x))).filter((c, i, a) => a.indexOf(c) === i);
  const presenti = x => { const r = risposteCena(x.id); return invitati(x).filter(k => r[k] && r[k].s === "si").length; };
  const cene = () => eventi().filter(x => CON_RISPOSTA.includes(tipoDi(x)));
  /* gli inviti che aspettano una risposta da c: cene e feste ancora da venire a cui è invitato e non ha mai risposto, o cambiate dopo la sua risposta (v; con la versione di prima si sapeva solo l'ora, t).
     È il conto che entra nel numero sull'icona delle app personali, ed è a chi suona il campanello. Anche quelli che chi usa questo telefono non vede: nella busta ne finisce solo l'id */
  const invitiPer = c => { const r = OGG(OGG(tutto()[c]).rsvp); return eventiDi(x => invitati(x).includes(c)).filter(x => { const v = r[x.id]; return invitoFuturo(x) && x.da !== c && (!v || !!x.m && (+v.v || Math.floor(v.t) || 0) < versioneDi(x)); }); };
  /* di quelli aspettano di nuovo una risposta perché sono cambiati: quale, e che cosa si era detto. Finché non si risponde di nuovo la risposta di prima non si vede accesa */
  const daRidire = () => new Map(invitiPer(io()).filter(x => OGG(OGG(mio.rsvp)[x.id]).s).map(x => [x.id, [x, "avevi detto «" + ({ si: "Ci sono", forse: "Forse" }[mio.rsvp[x.id].s] || "No") + "»"]]));
  const risposteCena = cid => { const o = {}; for (const [k, d] of Object.entries(tutto())) if (d.rsvp && d.rsvp[cid]) o[k] = d.rsvp[cid]; return o; };

  function quadrata(file) { // ritaglio centrale per la foto profilo
    return new Promise((ok, no) => { const u = URL.createObjectURL(file), img = new Image();
      img.onload = () => { const l = Math.min(img.naturalWidth, img.naturalHeight), cv = document.createElement("canvas"); cv.width = cv.height = 200;
        cv.getContext("2d").drawImage(img, (img.naturalWidth - l) / 2, (img.naturalHeight - l) / 2, l, l, 0, 0, 200, 200); URL.revokeObjectURL(u); ok(cv.toDataURL("image/jpeg", 0.8)); };
      img.onerror = () => { URL.revokeObjectURL(u); no(new Error("immagine non leggibile")); }; img.src = u; });
  }
  async function impostaFotoProfilo(file) { profilo({ foto: await quadrata(file) }); }

  /* tutti i dati, propri compresi */
  const tutto = () => Object.assign({}, tutti, io() ? { [io()]: mio } : {});
  /* una sola chat, quella di famiglia: ogni messaggio sta nel file di chi lo scrive con a: "tutti". I messaggi a una o ad alcune persone
     della versione precedente (dicembre 2026) non si mostrano più a nessuno, nemmeno a Regia: restano, cifrati, nel file di chi li aveva scritti */
  const CHAT = "tutti";
  /* vista di Marco dentro Muoviti: «regia» vede tutto il calendario, «marco» solo ciò che riguarda Marco */
  let VISTA = "regia";
  const tuttoVisibile = () => io() === "r" && VISTA === "regia";
  /* 💬 i Messaggi sono un modulo (23/12/2026, deciso da Marco): spenti per tutti finché Regia non li dà a qualcuno in «Moduli». Li vede chi li ha;
     Regia li vede quando li ha almeno una persona. Da spenti la chat è vuota ovunque (niente numeri né avvisi); i dati già scritti restano dove sono */
  const haMessaggi = c => c === "r" ? CODICI.some(k => k !== "r" && haMessaggi(k)) : moduliAttivi(c).includes("messaggi");
  const chatAttiva = () => { const me = io(); return !!me && haMessaggi(me); };
  function messaggi() {
    if (!chatAttiva()) return [];
    const out = [];
    for (const [da, d] of Object.entries(tutto())) (d.msgs || []).forEach(m => { if (m.a === CHAT) out.push(Object.assign({}, m, { da, chat: CHAT })); });
    return out.sort((x, y) => x.t - y.t || (x.id < y.id ? -1 : x.id > y.id ? 1 : 0));
  }
  const BOZZE = K("bozze");
  /* chi riceve i Messaggi oggi trova la conversazione di prima, ma non come «da leggere»: si conta da quando Regia glieli ha dati */
  const chatDal = c => c === "r" ? 0 : Math.max(+OGG(OGG(OGG(tutto().r).moduliT)[c]).messaggi || 0, giroDi(tutto().r, c)); /* o da quando Regia l'ha fatto ripartire da zero */
  /* non letto = arrivato da un altro e mai mostrato con la chat aperta (l'elenco degli id visti sta su questo telefono);
     la data di prima (e quella sincronizzata, per un telefono nuovo) vale come «già letto fin qui» */
  const vistiQui = () => { const v = jget(K("vistiM"), {})[CHAT]; return Array.isArray(v) ? v : []; };
  const lettoFin = c => Math.max(c === io() ? +(jget(LETTI, {})[CHAT]) || 0 : 0, +OGG(OGG(tutto()[c]).lett)[CHAT] || 0, chatDal(c));
  const daLeggere = (l = messaggi(), c = io()) => { const fin = lettoFin(c), visti = new Set(c === io() ? vistiQui() : []); return l.filter(m => m.da !== c && m.t > fin && !visti.has(m.id)); }; /* c: un altro, per quello che si sa da qui */
  const nonLetti = () => daLeggere().length;
  const membriChat = () => CODICI.filter(c => haMessaggi(c) && (c === io() || c === "r" || tutti[c]));
  /* si segnano letti i messaggi degli altri passati sullo schermo (25/12/2026: prima bastava aprire la chat, e chi leggeva in alto non sapeva di averne di nuovi),
     uno per uno (26/12/2026: chi salta più avanti non ha letto quelli in mezzo), e solo con l'app davanti agli occhi: non in secondo piano né bloccata. Agli altri si dice
     fin dove non ne manca nessuno (lett: da lì le ✓✓); quelli visti più avanti restano su questo telefono (vistiM). Risponde con quelli ancora da leggere */
  const segnaLetti = passati => { const l = messaggi(), nl = daLeggere(l); if (document.hidden || document.documentElement.classList.contains("locked")) return nl;
    const me = io(), ci = new Set(passati), restano = nl.filter(m => !ci.has(m.id)), altri = l.filter(m => m.da !== me), prima = +OGG(mio.lett)[CHAT] || 0;
    const fin = Math.max(prima, altri.reduce((t, m) => restano.length && m.t >= restano[0].t ? t : Math.max(t, m.t), 0)); if (restano.length === nl.length && fin === prima) return nl;
    const visti = new Set(vistiQui().concat(passati)), v = jget(K("vistiM"), {}); v[CHAT] = altri.filter(m => m.t > fin && visti.has(m.id)).map(m => m.id); jset(K("vistiM"), v);
    if (fin > prima) { mio.lett = Object.assign({}, OGG(mio.lett), { [CHAT]: fin }); salvaMio(); mandaLetti(); }
    setTimeout(avvisa, 0); return restano; }; /* anche il numero nella barra segue */
  /* il segno parte subito, così chi legge e chiude lo lascia a chi ha scritto; poi, da solo, al massimo ogni 30 secondi (cento messaggi letti di fila non sono
     cento scritture; fino al 26/12/2026 ogni 8: ma ogni scrittura cambia lo spazio per tutti, a ognuno il controllo dopo torna pieno, e pesa sul tetto di scritture
     dell'unico account di famiglia). Mentre aspetta il suo turno i controlli a tempo non lo mandano (lo decide sync); viaggia con qualunque altra cosa parta, per
     esempio un messaggio mio. Quello che manca parte uscendo dalla chat (chiudiChat) o mettendo via l'app; aprendo la chat viaggia col controllo dell'apertura */
  const OGNI_LETTI = 30000; let lettiA = 0; const partonoLetti = () => { clearTimeout(lettiT); lettiT = 0; lettiA = Date.now(); lettiVia = true; sync(); };
  const mandaLetti = () => { if (!lettiT) lettiT = setTimeout(partonoLetti, Math.min(OGNI_LETTI, Math.max(600, lettiA + OGNI_LETTI - Date.now()))); };
  document.addEventListener("visibilitychange", () => { if (document.hidden && lettiT) partonoLetti(); });
  /* testo di un messaggio con gli indirizzi toccabili: solo http e https, ogni pezzo (anche l'indirizzo) passa per esc(), nient'altro diventa HTML */
  const conLink = t => { let out = "", da = 0; const re = /https?:\/\/[^\s<>"'`]+/gi; let m; t = String(t == null ? "" : t);
    while ((m = re.exec(t))) { let u = m[0].replace(/[.,;:!?)\]»]+$/, ""); if (u.length < 10 || !/^https?:\/\/[^\/]/i.test(u)) continue;
      out += esc(t.slice(da, m.index)) + `<a class="lnk" href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(u)}</a>`; da = m.index + u.length; re.lastIndex = da; }
    return out + esc(t.slice(da)); };
  /* spunte dei miei messaggi: ✓ inviato, ✓✓ letto da tutti («✓✓ 2/4» finché non l'hanno letto tutti) */
  const spunte = m => { if (STATO.altroTelefono && m.t >= (STATO.nonDa || 0)) return `<span class="sp" title="Non arrivato: questo telefono non è riconosciuto">⚠️ non arrivato</span>`; const dest = membriChat().filter(c => c !== io());
    /* non ancora arrivato nello spazio di famiglia, lui o la sua correzione (manca la rete, o l'invio è in corso): resta in attesa e parte da solo appena si può */
    if (!DEMO && cfg() && inAttesa()[m.id]) return `<span class="sp att" title="Non ancora partito: parte da solo quando torna la rete, con l'app aperta">🕓 ${STATO.fase === "errore" ? (STATO.err === "manca la rete" ? "in attesa della rete" : "in attesa: non è ancora partito") : "invio…"}</span>`;
    const letto = dest.filter(c => (((tutti[c] || {}).lett || {})[CHAT] || 0) >= m.t).length;
    return !dest.length || !letto ? `<span class="sp" title="Inviato">✓</span>` : letto === dest.length ? `<span class="sp letto" title="Letto da tutti">✓✓</span>` : `<span class="sp" title="Letto da ${letto} su ${dest.length}">✓✓ ${letto}/${dest.length}</span>`; };

  /* ---------- collegamento ---------- */
  function codiceCollegamento(c) {
    const k = cfg(); if (!k || !k.gist) throw new Error("prima crea lo spazio di famiglia");
    const o = { t: k.token, g: k.gist, k: k.key, c };
    if (c !== "r" && giroDi(mio, c)) o.z = giroDi(mio, c); /* il numero di ripartenza della lettera */
    if (k.firma && k.firma.pub) { o.p = k.firma.pub; if (c === "r") o.s = k.firma; } // il codice di riserva di Regia porta anche la sua chiave di firma
    return "FM1:" + b64u(new TextEncoder().encode(JSON.stringify(o)));
  }
  /* inviti: il link di installazione di un membro non porta la chiave GitHub né la chiave di famiglia, ma solo un invito «FM2:»
     (indirizzo dell'invito, lettera e una chiave usa e getta). Il codice vero sta in un gist segreto tutto suo, cifrato con quella chiave, nel file inv-<lettera>.fmi
     con la scadenza in chiaro davanti. L'app che si collega cancella il gist per intero, cronologia compresa (fino al 27/12/2026 l'invito stava nello spazio di famiglia, dove
     la cronologia di GitHub lo conservava anche dopo la cancellazione); un link nuovo per la stessa lettera sostituisce il vecchio;
     dopo GIORNI_INVITO giorni qualunque app lo toglie. Così il link rimasto nella cronologia di Safari o nell'icona sulla Home non apre più niente.
     Anche l'iPad di Marco si collega così (27/12/2026), ma il suo invito porta il codice di riserva di Regia, che apre e governa tutto: vale MINUTI_IPAD minuti,
     lo apre solo l'app di Marco e, passata l'ora, Regia lo cancella al primo controllo (fm-r-ipad: la scadenza dell'ultimo fatto da qui). */
  const GIORNI_INVITO = 14, MINUTI_IPAD = 60, invitoFile = c => "inv-" + c + ".fmi", INVITO_FILE = /^inv-[a-z]\.fmi$/;
  const USATO = "questo link è già stato usato, è stato sostituito da uno nuovo o è scaduto: chiedi a Marco un link nuovo";
  const USATO_IPAD = "questo collegamento è già stato usato, è stato sostituito da uno nuovo o è scaduto: sull'iPhone fanne un altro da Regia → Collegamenti → «iPad di Marco»";
  const scadenzaInvito = s => { const m = /^FMI\.(\d{10,16})\./.exec(String(s || "")); return m ? +m[1] : 0; };
  async function creaInvito(c) { try { const ve = OGG(jget(K("vecchie"), {})); if (ve[c]) { delete ve[c]; jset(K("vecchie"), ve); } } catch (e) {} /* link nuovo: anche il telefono sostituito può ripresentarsi */
    const k = cfg(); if (!k || !k.gist) throw new Error("prima crea lo spazio di famiglia"); if (k.me !== "r") throw new Error("solo Regia crea i link");
    const ik = b64u(rnd(32)), scade = Date.now() + (c === "r" ? MINUTI_IPAD * 6e4 : GIORNI_INVITO * 864e5);
    const testo = "FMI." + scade + "." + await cifra({ codice: codiceCollegamento(c), scade }, ik);
    const g = await nuovoInvito(k, c, scade, testo); if (c === "r") jset(K("ipad"), scade);
    return "FM2:" + b64u(new TextEncoder().encode(JSON.stringify({ g, i: ik, c })));
  }
  /* il gist di un invito. Prima via il vecchio: se non riesce non si fa il nuovo, così ne vale sempre uno solo */
  async function nuovoInvito(k, c, scade, testo) { await togliInviti(k, c);
    const g = await gh("/gists", { method: "POST", body: JSON.stringify({ description: NOTA_INVITO + c + " " + scade, public: false, files: { [invitoFile(c)]: { content: testo } } }) }, k.token);
    jset(K("inviti"), Object.assign({}, OGG(jget(K("inviti"), {})), { [c]: g.id })); return g.id; }
  /* via i gist degli inviti: quelli della lettera «c» («*» = di tutte) e quelli scaduti. Si riconoscono dalla descrizione: «fm inv <lettera> <scadenza>» */
  const NOTA_INVITO = "fm inv ";
  async function togliInviti(k, c) {
    const via = async id => { try { await gh("/gists/" + id, { method: "DELETE" }, k.token); } catch (e) { if (e.status !== 404) throw e; } };
    const noti = OGG(jget(K("inviti"), {})); if (noti[c]) { await via(noti[c]); delete noti[c]; jset(K("inviti"), noti); } /* l'ultimo fatto da qui: l'elenco di GitHub può arrivare in ritardo */
    const l = await gh("/gists?per_page=100", null, k.token), ora = Date.now();
    for (const x of Array.isArray(l) ? l : []) { const m = /^fm inv ([a-z]) (\d{10,16})$/.exec(String((x && x.description) || "")); if (!m || !(c === "*" || m[1] === c || +m[2] < ora)) continue; await via(x.id); }
    if (!c || c === "*") return; const F = (await gh("/gists/" + k.gist, null, k.token)).files || {}, f = invitoFile(c); /* un invito fatto con la versione di prima */
    if (F[f]) await gh("/gists/" + k.gist, { method: "PATCH", body: JSON.stringify({ files: { [f]: null } }) }, k.token);
  }
  /* legge e apre un file di invito dal suo gist (senza chiave GitHub): lo usano la consegna vera e quella di prova */
  async function leggiInvito(g, file, ik) {
    const chiedi = () => conTempo(API, 12000, signal => fetch(API + "/gists/" + g, { cache: "no-store", headers: { Accept: "application/vnd.github+json" }, signal }), async r => [r, r.ok ? await r.json() : {}], "invito");
    let r, j; for (let n = 1; !r; n++) { const da = document.hidden ? -1 : Date.now(); /* già nascosta: lasciata prima che il motore ci fosse, non l'ha vista andar via */
      try { [r, j] = await chiedi(); } catch (e) { if (viaDa <= da || n > 5) throw new Error("serve internet per collegarsi: riprova tra poco"); /* passando a un'altra app la richiesta resta a metà o si tronca: tornando si rifà */
        if (document.hidden) await new Promise(ok => document.addEventListener("visibilitychange", ok, { once: true })); } }
    if (r.status === 404) throw new Error(USATO);
    if (!r.ok) throw new Error(r.status === 403 || r.status === 429 ? "GitHub chiede di aspettare un po': riprova tra qualche minuto" : "errore " + r.status);
    const f = (j.files || {})[file]; if (!f) throw new Error(USATO);
    let txt = f.content; if (f.truncated && f.raw_url) txt = await grezzo(f.raw_url);
    const scade = scadenzaInvito(txt); if (!scade || scade < Date.now()) throw new Error(USATO);
    if (/^FMI\.\d+\.FM1\.z\./.test(txt) && typeof DecompressionStream === "undefined") throw new Error("Family serve iOS 16.4 o più recente: aggiorna l'iPhone e riapri il link");
    let d = null; try { d = await decifra(txt.slice(txt.indexOf(".", 4) + 1), ik); } catch (e) {} // chiave diversa: l'invito è stato sostituito
    if (!d || typeof d !== "object") throw new Error(USATO);
    return d;
  }
  /* 🧪 prova di consegna (22/12/2026): stessa strada della consegna vera (link, Safari, icona, invito letto e aperto da GitHub), ma l'invito
     «inv-p.fmi» contiene solo «prova»: nessuna chiave, nessun ingresso occupato. L'app si apre poi sulla famiglia finta della dimostrazione. */
  const GIORNI_PROVA = 3;
  async function linkProva(c) { const k = cfg(); if (!k || !k.gist) throw new Error("prima crea lo spazio di famiglia"); if (k.me !== "r") throw new Error("solo Regia crea i link"); if (!CODICI.includes(c) || c === "r") throw new Error("ingresso non riconosciuto");
    const ik = b64u(rnd(32)), scade = Date.now() + GIORNI_PROVA * 864e5;
    const g = await nuovoInvito(k, "p", scade, "FMI." + scade + "." + await cifra({ prova: 1, scade }, ik));
    return new URL("../family/" + c + "/#PROVA." + b64u(new TextEncoder().encode(JSON.stringify({ g, i: ik }))), location.href).href; }
  async function verificaProva(s) { let o = null; try { o = JSON.parse(new TextDecoder().decode(unb64u(String(s || "").replace(/^#?PROVA\./, "")))); } catch (e) {}
    if (!o || typeof o.g !== "string" || !/^[A-Za-z0-9]{1,64}$/.test(o.g) || typeof o.i !== "string") throw new Error("link di prova incompleto: rifallo da Regia");
    let d; try { d = await leggiInvito(o.g, invitoFile("p"), o.i); } catch (e) { throw new Error(e.message === USATO ? "questo link di prova è scaduto o è stato sostituito: rifallo da Regia" : e.message); }
    if (d.prova !== 1) throw new Error("link di prova incompleto: rifallo da Regia"); return true; }
  /* dall'invito al codice di collegamento: il gist dell'invito si legge senza chiave GitHub (segreto, si trova solo conoscendone l'indirizzo) */
  const dentroInvito = s => { const m = /FM2:([A-Za-z0-9_-]+)/.exec(String(s || "")); let o = null; try { o = m && JSON.parse(new TextDecoder().decode(unb64u(m[1]))); } catch (e) {} return o && typeof o === "object" ? o : null; };
  const invitoRegia = s => (dentroInvito(s) || {}).c === "r"; /* è il collegamento per l'iPad? */
  async function apriInvito(s, atteso) {
    const o = dentroInvito(s);
    if (!o || typeof o.g !== "string" || !/^[A-Za-z0-9]{1,64}$/.test(o.g) || typeof o.i !== "string" || !CODICI.includes(o.c)) throw new Error("codice incompleto");
    if (o.c === "r" && atteso !== "r") throw new Error(ALTRO_INGRESSO); /* solo l'app di Marco, che lo dichiara */
    let d; try { d = await leggiInvito(o.g, invitoFile(o.c), o.i); if (typeof d.codice !== "string") throw new Error(USATO); } catch (e) { throw new Error(e.message === USATO && o.c === "r" ? USATO_IPAD : e.message); }
    const v = leggiCodice(d.codice); if (v.c !== o.c) throw new Error("codice incompleto");
    return { codice: d.codice, g: o.g };
  }
  /* Regia: un invito nuovo (async). Per un membro apre la sua app; per Regia stessa («r», l'iPad di Marco) apre Muoviti */
  const linkInstallazione = async c => new URL("../" + (c === "r" ? "muoviti" : "family/" + c) + "/#" + await creaInvito(c), location.href).href;
  function leggiCodice(s) {
    /* (20/12/2026) su iPhone il doppio tocco seleziona il codice senza «FM1:», che poi si riscrive anche in minuscolo, (si ferma ai due punti) e a volte con spazi o a capo:
       si accetta anche senza il prefisso, purché sia un codice di Family intero */
    const t = String(s || "").replace(/\s+/g, "");
    const m = /FM1:([A-Za-z0-9_-]+)/i.exec(t) || (/^[A-Za-z0-9_-]{40,}$/.test(t) ? [t, t] : null); if (!m) throw new Error("codice non riconosciuto: deve cominciare con FM1:");
    let o; try { o = JSON.parse(new TextDecoder().decode(unb64u(m[1]))); } catch (e) { throw new Error("codice non riconosciuto: controlla di averlo copiato tutto"); }
    if (!o || !o.t || !o.g || !o.k || !CODICI.includes(o.c)) throw new Error("codice incompleto");
    return o;
  }
  const ALTRO_INGRESSO = "questo codice è per un altro ingresso di Family";
  async function collega(s, atteso) {
    if (DEMO) throw new Error("nella dimostrazione non ci si collega");
    const inv = /FM2:/.test(String(s || "")) && !/FM1:/.test(String(s || "")) ? await apriInvito(s, atteso) : null;
    const o = leggiCodice(inv ? inv.codice : s);
    if (atteso && o.c !== atteso) throw new Error(ALTRO_INGRESSO);
    if (inCorso) { try { await inCorso; } catch (e) {} } /* una sincronizzazione partita col collegamento di prima finisce prima di cambiare */
    const prima = cfg();
    if (prima && prima.me && prima.me !== o.c && !confirm("Su questo telefono Family è già collegata come «" + nome(prima.me) + "». Sostituire il collegamento con «" + nome(o.c) + "»?")) throw new Error("collegamento lasciato com'era");
    const daZero = prima && prima.me === o.c && (+o.z || 0) > (+prima.z || 0); /* link di dopo «Riparti da zero»: questo telefono riparte vuoto */
    const stesso = prima && prima.me === o.c && prima.gist === o.g && !daZero; /* stesso ingresso nello stesso spazio: la firma e le chiavi note restano */
    setCfg(Object.assign({ me: o.c, token: o.t, gist: o.g, key: o.k, dal: Date.now() }, +o.z ? { z: +o.z } : {}, stesso && prima.firma ? { firma: prima.firma } : {}, stesso && prima.pins ? { pins: prima.pins } : {}, o.c !== "r" && o.p ? { rpub: o.p } : {}, o.c === "r" && o.s && o.s.priv ? { firma: o.s } : {}));
    if (daZero) { mio = vuoto(o.c); tutti = {}; jset(TUTTI, tutti); jset(BOZZE, {}); salvaMio(); }
    if (!prima || prima.me !== o.c) { mio = Object.assign(vuoto(o.c), { prof: mio.prof || {} }, !prima && o.c === "r" ? { mod: mio.mod, modT: mio.modT, modK: mio.modK, cene: mio.cene } : {}); salvaMio(); } /* Regia mai collegata (l'iPad con l'icona già messa): turni e appuntamenti già scritti lì si aggiungono agli altri */
    if (prima && prima.me === "r" && o.c === "r" && prima.gist !== o.g) { mio = senzaChiavi(mio); STATO.nuoveChiavi = {}; salvaMio(); avvisa(); }
    if (inv) jset(K("invito"), inv.g); /* da cancellare appena una sincronizzazione riesce */
    STATO.fase = STATO.err = ""; for (let i = 0; i < 4 && !STATO.fase; i++) await sync(); /* una risposta troppo lenta si lascia perdere e si richiede subito, con più tempo (vedi conTempo), e così una interrotta uscendo dall'app: chi aspetta guarda com'è andata l'ultima */
  }
  /* che cosa dire a chi si sta collegando (2/1/2027). Letto l'invito il telefono è già collegato: se la prima lettura dei dati non riesce si riprova da soli, e «Non riuscito», che restava scritto anche quando poi
     riusciva, è solo per quello che da solo non passa. no = perché non è andato l'ultimo codice provato */
  const esitoCollega = no => STATO.fase !== "errore" ? "Mi collego…" : /^(chiave GitHub non valida$|spazio di famiglia non trovato$|il tuo file di famiglia non si legge)/.test(STATO.err) ? "Non riuscito: " + (no || STATO.err) :
    STATO.err === "manca la rete" ? "Manca la rete: appena torna mi collego da sola." : /^GitHub/.test(STATO.err) ? STATO.err /* dice già che riprova, e quando */ : "GitHub non risponde (" + STATO.err + "): tra poco riprovo da sola.";
  async function creaSpazio(token) { // solo Regia
    token = String(token || "").trim(); if (!token) throw new Error("inserisci la chiave GitHub");
    const u = await gh("/user", null, token);
    const key = b64u(rnd(32)), at = Date.now(); mio.c = "r";
    const g = await gh("/gists", { method: "POST", body: JSON.stringify({ description: "fm " + b64u(rnd(6)), public: false, files: { "r.fm": { content: await cifra(Object.assign({}, mio, { at }), key) } } }) }, token);
    mio.at = at; salvaMio(); /* solo adesso: at a 0 vuol dire «mai collegato» (segnaVoci, unisci), e se lo spazio non nasce resta così */
    if (inCorso) { try { await inCorso; } catch (e) {} } /* un controllo già partito finisce nello spazio di prima: le chiavi che valevano lì non entrano in quello nuovo */
    const vecchio = cfg();
    const campana = OGG(mio.campanello); setCfg({ me: "r", token, gist: g.id, key, account: u.login, dal: Date.now() }); mio = senzaChiavi(mio); STATO.nuoveChiavi = {};
    soloQuesto(); Object.values(tutti).forEach(d => { OGG(d).push = {}; }); jset(TUTTI, tutti); /* le iscrizioni di prima non valgono più: ognuno si iscrive da solo quando si ricollega */
    if (campana.u) mio.campanello = Object.assign({ u: campana.u, t: oraDopo(campana.t) }, await chiaveCampana()); /* il servizio resta, la chiave cambia: un telefono perso non può far suonare chi si è ricollegato, e Marco non deve rifare niente */
    await chiaviFirma(); /* la firma di Regia nasce con lo spazio: il collegamento dell'iPad e il codice di riserva la portano con sé anche se il primo controllo non riesce */
    const via = async id => { for (const t of [token, vecchio && vecchio.token]) { if (!t) continue; try { await gh("/gists/" + id, { method: "DELETE" }, t); return; } catch (e) { if (e.status === 404) return; } } };
    if (vecchio && vecchio.gist && vecchio.gist !== g.id) { try { await togliInviti({ token, gist: g.id }, "*"); } catch (e) { nota(e, "inviti vecchi"); } await via(vecchio.gist); if (mio.album) await via(mio.album); }
    delete mio.album; salvaMio();
    ultimoPush = ""; return sync();
  }

  /* ---------- stile comune ---------- */
  const css = `
.fm{--a:var(--fm-acc-p,var(--fm-acc,#ff7a33));--at:var(--fm-acc-t,var(--a));color:var(--fm-ink,#1c1c1e);line-height:1.3}
:root[data-tema=scuro] .fm{--at:var(--fm-acc-ts,var(--a))}@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm{--at:var(--fm-acc-ts,var(--a))}}
.fm h2{font:600 13px -apple-system,system-ui,sans-serif;text-transform:uppercase;letter-spacing:.05em;color:var(--fm-mut,#6e6e73);margin:10px 4px 4px}
.fm .card{background:var(--fm-card,#fff);border:1px solid transparent;border-radius:var(--r-m,14px);padding:9px 12px;margin:0 0 8px}
.fm .card h3{margin:0 0 2px;font-size:17px}.fm .card p,.fm .mut{margin:3px 0;color:var(--fm-mut,#6e6e73);font-size:14px}
.fm .row{display:flex;align-items:center;gap:10px;padding:7px 0;border-top:1px solid var(--fm-line,#e3e0da)}.fm .row:first-child{border-top:0}.fm .row>label:not(.btn){padding:7px 0;margin:-7px 0}.fm .card>.row:first-child{margin-top:-7px}.fm .card>.row:last-child{margin-bottom:-7px}.fm .card>:last-child{margin-bottom:0}
.fm .dot{width:12px;height:12px;border-radius:50%;flex:none}.fm .fm-av{width:34px;height:34px;border-radius:50%;flex:none;display:grid;place-items:center;color:#fff;font:700 15px -apple-system,system-ui,sans-serif}
.fm .t{flex:1;min-width:0}.fm .t small{display:block;color:var(--fm-mut,#6e6e73);font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.fm 
.fm .tag{font:600 12px -apple-system,system-ui,sans-serif;padding:3px 8px;border-radius:99px;background:var(--fm-line,#e3e0da);color:var(--fm-mut,#6e6e73);white-space:nowrap}
.fm .tag.ok{background:rgba(52,199,89,.2);color:color-mix(in srgb,#1b7f37 55%,var(--fm-ink))}.fm .tag.ko{background:rgba(255,59,48,.18);color:color-mix(in srgb,#c4221a 55%,var(--fm-ink))}.fm .tag.acc{background:color-mix(in srgb,var(--a) 22%,transparent);color:var(--at,var(--a))}.fm a.tag{display:inline-flex;align-items:center;min-height:32px;padding:6px 12px;text-decoration:none}
.fm button,.fm .btn{font:600 16px -apple-system,system-ui,sans-serif;border:0;border-radius:var(--r-m,14px);padding:12px 14px;cursor:pointer;background:var(--a);color:#fff;text-decoration:none;display:inline-block;text-align:center}
.fm button.alt{background:color-mix(in srgb,var(--a) 10%,var(--fm-card,#fff));color:var(--at,var(--a))}.fm button.w{width:100%;margin-top:6px}.fm .btn.w{margin-top:6px}.fm button.mini{min-width:36px;min-height:36px;padding:7px 10px;font-size:14px;border-radius:var(--r-s,10px)}
/* ---- sotto il vetro (19/12/2026): ogni scheda è una lastra. Filo di luce sul bordo alto, ombra sul bordo basso, riflesso che scende dall'alto
   e ombra portata sotto: la luce viene sempre da sopra. I tasti principali sono in rilievo e, premuti, scendono. Colori neutri: vale con ogni tema. ---- */
.fm{--v-t:0 1px 0 rgba(255,255,255,.9),0 2px 3px rgba(0,0,0,.2);--v-tn:0 1px 0 rgba(255,255,255,.8),0 2px 0 rgba(0,0,0,.1),0 5px 8px rgba(0,0,0,.26);--v-in:var(--fm-bg,#f6f4f0);--v-ib:rgba(255,255,255,.9);--v-r:rgba(255,255,255,.75);--v-r2:rgba(255,255,255,.3);--v-b:rgba(60,60,67,.16);--v-l:rgba(255,255,255,.9);--v-o:rgba(0,0,0,.08);--v-g:rgba(255,255,255,.55);--v-sp:rgba(0,0,0,.14);--v-d:0 2px 3px rgba(0,0,0,.1),0 10px 14px -8px rgba(0,0,0,.3),0 28px 38px -18px rgba(0,0,0,.55)}
:root[data-tema=scuro] .fm{--v-t:0 -1px 0 rgba(0,0,0,.75),0 1px 0 rgba(255,255,255,.16),0 3px 6px rgba(0,0,0,.7);--v-tn:0 -1px 0 rgba(0,0,0,.8),0 1px 0 rgba(255,255,255,.2),0 4px 10px #000,0 0 16px color-mix(in srgb,var(--a) 35%,transparent);--v-r:rgba(255,255,255,.15);--v-r2:rgba(255,255,255,.05);--v-b:rgba(255,255,255,.2);--v-l:rgba(255,255,255,.34);--v-o:rgba(0,0,0,.6);--v-g:rgba(255,255,255,.1);--v-sp:rgba(255,255,255,.09);--v-d:0 2px 3px rgba(0,0,0,.8),0 14px 22px -8px #000,0 32px 46px -14px #000,0 0 30px -8px color-mix(in srgb,var(--a) 55%,transparent);--v-in:color-mix(in srgb,var(--fm-card,#1c1c1e) 55%,#000);--v-ib:rgba(255,255,255,.12)}
@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm{--v-t:0 -1px 0 rgba(0,0,0,.75),0 1px 0 rgba(255,255,255,.16),0 3px 6px rgba(0,0,0,.7);--v-tn:0 -1px 0 rgba(0,0,0,.8),0 1px 0 rgba(255,255,255,.2),0 4px 10px #000,0 0 16px color-mix(in srgb,var(--a) 35%,transparent);--v-r:rgba(255,255,255,.15);--v-r2:rgba(255,255,255,.05);--v-b:rgba(255,255,255,.2);--v-l:rgba(255,255,255,.34);--v-o:rgba(0,0,0,.6);--v-g:rgba(255,255,255,.1);--v-sp:rgba(255,255,255,.09);--v-d:0 2px 3px rgba(0,0,0,.8),0 14px 22px -8px #000,0 32px 46px -14px #000,0 0 30px -8px color-mix(in srgb,var(--a) 55%,transparent);--v-in:color-mix(in srgb,var(--fm-card,#1c1c1e) 55%,#000);--v-ib:rgba(255,255,255,.12)}}
.fm :is(.card,.tile,.oggi-tram,.vc-oggi,.mezzi){box-shadow:inset 0 1px 0 var(--v-l),inset 0 -1px 0 var(--v-o),inset 0 -10px 14px -12px var(--v-o),0 0 0 1px var(--v-b),0 3px 0 0 var(--v-sp),var(--v-d);background-image:linear-gradient(122deg,var(--v-r) 0,var(--v-r2) 26%,transparent 26.4%),linear-gradient(180deg,var(--v-g),transparent 36%)}
/* i caratteri sotto il vetro: titoli in rilievo (una luce sopra o sotto, un'ombra che li stacca dal fondo), numeri grandi più sporgenti,
   scritte dei tasti pieni incise. Solo ombre: colore e contrasto del testo non cambiano. */
.fm :is(h2,h3,.big,.q,.tile b,.row .t>b,summary){text-shadow:var(--v-t)}
.fm :is(.tile .gr,.prossimo,.mz-t b){text-shadow:var(--v-tn)}
.fm .linea{text-shadow:0 1px 0 rgba(255,255,255,.25),0 -1px 1px rgba(0,0,0,.3)}
.fm button.w:not(.alt),.fm button.mini:not(.alt){text-shadow:0 1px 0 rgba(255,255,255,.22),0 -1px 1px rgba(0,0,0,.25)}
.fm .tilew .tile{box-shadow:none;background-image:none}
/* la lucentezza dei tasti è fatta solo di ombre interne: così non copre il fondo proprio di un tasto (l'oro delle Carte, il verde del gol…) */
.fm button.w:not(.alt){box-shadow:inset 0 1px 0 rgba(255,255,255,.45),inset 0 16px 14px -12px rgba(255,255,255,.3),inset 0 -2px 0 rgba(0,0,0,.16),inset 0 -12px 12px -12px rgba(0,0,0,.2),0 8px 14px -8px rgba(0,0,0,.55)}
.fm button.w:not(.alt):active{box-shadow:inset 0 2px 5px rgba(0,0,0,.3),0 1px 2px rgba(0,0,0,.2)}
.fm button.alt{box-shadow:inset 0 1px 0 var(--v-l),inset 0 -1px 0 var(--v-o),0 4px 8px -6px rgba(0,0,0,.35)}
.fm input,.fm textarea,.fm select{width:100%;font:16px -apple-system,system-ui,sans-serif;padding:11px 12px;border-radius:var(--r-m,14px);border:1px solid var(--fm-line,#e3e0da);background:var(--v-in);box-shadow:inset 0 2px 4px var(--v-o),0 1px 0 var(--v-ib);color:var(--fm-ink,#1c1c1e);box-sizing:border-box}
.fm textarea{min-height:84px;resize:vertical}
/* messaggi: ossatura (25/12/2026). In alto resta una riga sola: il messaggio fissato, oppure i tondi di chi legge la chat, col tasto «?»; la casella sta in fondo anche con
   pochi messaggi; le misure --ch-* le scrive misureChat() */
.fm .chat{display:flex;flex-direction:column;width:100%;max-width:760px;min-height:var(--ch-alta,0);margin:0 auto var(--ch-fine,0)}.fm :is(.chat,.chat-t,.compose2)>:empty{display:none}
.fm .chat-t{position:sticky;top:calc(var(--ch-testa,0px) - 1px);z-index:1;display:flex;align-items:center;gap:6px;min-height:44px;padding:2px 0 4px;background:var(--fm-bg,#fff)}.fm .chat-t>div{flex:1;min-width:0}
.fm .chat-h{display:flex;align-items:center;gap:8px;font-size:15px;color:var(--fm-mut)}.fm .ch-a{flex:none;color:var(--fm-ink);font-weight:700;white-space:nowrap}.fm .conguida .ch-a{display:none}@media (max-width:359px){.fm .ch-a{display:none}}
.fm .ch-chi{flex:1;min-width:0;display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,38px)}.fm .ch-chi .fm-av{width:32px;height:32px;background:var(--pp,#666) center/cover;box-shadow:0 0 0 2px var(--fm-bg,#fff)}
.fm .ch-usa{flex:none;display:flex;align-items:center;justify-content:center;gap:6px;min-width:44px;min-height:44px;padding:4px 10px;border-radius:var(--r-m,14px);background:none;box-shadow:none;color:var(--at,var(--a));font-size:15px;font-weight:700}.fm .ch-usa b{display:grid;place-items:center;width:26px;height:26px;border-radius:50%;box-shadow:inset 0 0 0 2px currentColor;font-size:16px;line-height:1}.fm .chat:not(.conguida) .ch-usa span{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.fm .fisso{display:flex;align-items:center;gap:6px;min-height:40px;padding:0 10px;border-radius:var(--r-m,14px);background:color-mix(in srgb,var(--a) 13%,transparent);font-size:15px;cursor:pointer}
.fm .fisso span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.fm :is(.fisso,.cbar) button{border:0;background:none;font-size:16px;padding:0;color:inherit;min-width:44px;min-height:44px;margin:-4px -10px -4px 0}
.fm .thread>.pr-d{align-self:center;min-height:44px;margin:4px 0 8px;background:none;color:var(--at,var(--a));font-size:15px}
.fm .thread{flex:1 0 auto;display:flex;flex-direction:column;justify-content:flex-end;gap:3px;padding:2px 0 8px}
.fm .ch-vuota{margin:auto;padding:10px 22px;text-align:center;font-size:16px;color:var(--fm-mut)}.fm .ch-vuota i{display:block;font-size:34px;line-height:1.2;font-style:normal}.fm .ch-vuota b{display:block;font-size:18px;color:var(--fm-ink)}@media (max-height:600px){.fm .ch-vuota i{display:none}}
.fm :is(.msg,.azz,.nuovi){scroll-margin:var(--ch-su,0) 0 var(--ch-sotto,0)}
/* un messaggio: chi scrive si riconosce dal tondo (iniziale o foto), dal nome nel suo colore e da una tinta leggera; i miei a destra, nel colore dell'app */
.fm .msg{position:relative;max-width:min(calc(100% - 40px),560px);margin-left:40px;padding:6px 10px;border-radius:var(--r-m,14px);font-size:17px;background:color-mix(in srgb,var(--pc,transparent) 9%,var(--fm-card,#fff));border:1px solid transparent;box-shadow:0 1px 2px rgba(0,0,0,.12);align-self:flex-start;white-space:pre-wrap;word-wrap:break-word;cursor:pointer}
.fm .msg:is(.me,.carta,.riga){margin-left:0}.fm .msg.me{align-self:flex-end;max-width:min(84%,560px);background:var(--a);color:#fff}.fm .msg.capo{margin-top:7px;border-top-left-radius:5px}.fm .msg.capo.me{border-radius:var(--r-m,14px) 5px var(--r-m,14px) var(--r-m,14px)}
:root[data-tema=scuro] .fm .msg:not(.me,.carta,.riga){border-color:rgba(255,255,255,.1)}@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm .msg:not(.me,.carta,.riga){border-color:rgba(255,255,255,.1)}}
.fm .msg.capo:not(.me)::before{content:attr(data-i);position:absolute;left:-41px;top:-1px;width:32px;height:32px;border-radius:50%;display:grid;place-items:center;background:var(--pp,#666) center/cover;color:#fff;font:700 15px/1 -apple-system,system-ui,sans-serif}
.fm .msg b{display:block;font-size:14px;color:var(--pt,inherit)}:root[data-tema=scuro] .fm .msg b{color:var(--ps,inherit)}@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm .msg b{color:var(--ps,inherit)}}
.fm .msg i{float:right;margin:6px 0 0 10px;font-size:13px;line-height:1.2;color:var(--fm-mut);font-style:normal;white-space:nowrap}.fm .msg.me i{color:#fff}
.fm .msg .sp{margin-left:3px;font-size:14px;font-weight:700}.fm .msg .sp.letto{font-weight:900;letter-spacing:-2px;margin-right:2px}.fm .msg .sp.att{font-size:13px;font-weight:600;white-space:nowrap}.fm .msg a.lnk{color:inherit;text-decoration:underline;overflow-wrap:anywhere;word-break:break-word}
.fm .msg .cit{display:block;margin:2px 0 4px;padding:4px 8px;border-left:3px solid currentColor;border-radius:6px;background:rgba(0,0,0,.06);font-size:14px;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.fm .msg.me .cit{background:rgba(0,0,0,.18)}
.fm .msg.conrz{margin-bottom:14px}.fm .msg .rz{position:absolute;bottom:-14px;right:8px;padding:1px 7px;border-radius:var(--r-s,10px);background:var(--fm-bg,#fff);color:var(--fm-ink);box-shadow:var(--om-1,0 1px 4px rgba(0,0,0,.15));font-size:14px;line-height:1.4}.fm .msg:not(.me) .rz{right:auto;left:8px}
.fm .msg.sel{box-shadow:0 0 0 2px var(--a)}.fm .msg.me.sel{box-shadow:0 0 0 2px var(--fm-bg,#fff),0 0 0 4px var(--a)}
.fm .giorno{text-align:center;margin:8px 0 2px}.fm .giorno span{display:inline-block;padding:3px 12px;border-radius:var(--r-s,10px);background:var(--fm-line);color:var(--fm-ink);font:600 13px -apple-system,system-ui,sans-serif}
.fm .nuovi{display:flex;align-items:center;margin:8px 0 2px;color:var(--at,var(--a));font:700 14px -apple-system,system-ui,sans-serif}.fm .nuovi span{padding:2px 10px;border-radius:999px;background:var(--fm-bg,#fff)}.fm .nuovi::before,.fm .nuovi::after{content:"";flex:1;height:2px;border-radius:1px;background:currentColor;opacity:.5}
/* toccato un messaggio: reazioni in riga, poi i tasti col loro nome, poi chi ha reagito e chi ha letto */
.fm .azz{align-self:flex-start;box-sizing:border-box;width:100%;max-width:420px;margin:5px 0 8px;padding:8px 5px;border-radius:var(--r-m,14px);background:var(--fm-bg,#fff);box-shadow:0 0 0 1px var(--fm-line),var(--om-2,0 4px 16px rgba(0,0,0,.28))}.fm .azz.me{align-self:flex-end}
.fm .az-r{display:flex;justify-content:space-between}.fm .az-r button{flex:1 1 44px;min-width:0;max-width:62px;height:44px;padding:0;border-radius:var(--r-s,10px);background:none;font-size:24px;line-height:1}.fm .az-r button[aria-pressed=true]{background:color-mix(in srgb,var(--a) 18%,transparent);box-shadow:inset 0 0 0 2px var(--a)}
.fm .az-b{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:6px 3px 0}.fm .az-b button{min-width:0;min-height:44px;padding:6px 8px;border-radius:var(--r-s,10px);background:var(--fm-line);color:var(--fm-ink);font-size:16px}.fm .azz button:active{opacity:.6}
.fm .azz p{margin:6px 7px 0;font-size:14px;color:var(--fm-ink)}
/* la casella: cresce col testo; sopra, solo se serve, la rete che manca, la risposta o la correzione in corso. La sua fascia scende 20 punti sotto il bordo della
   barra in basso (--fm-sotto ne stima l'altezza): coi bordi veri dell'iPhone restava in mezzo una striscia da cui spuntavano i messaggi. I comandi non si spostano */
.fm .compose2{position:sticky;bottom:calc(var(--fm-sotto,0px) - 20px);z-index:1;margin:auto 0 0;padding:2px 0 20px;background:var(--fm-bg,#fff)}
.fm .compose{display:flex;gap:6px;align-items:flex-end;padding:4px 0 6px}.fm .compose textarea{min-height:44px;height:44px;max-height:140px;margin:0;padding:10px 14px;border-radius:var(--r-l,20px);font-size:17px;line-height:1.3;resize:none}.fm .compose button{width:48px;min-width:48px;height:44px;padding:0;border-radius:var(--r-l,20px);font-size:18px}.fm .compose button:disabled{background:var(--fm-line);color:var(--fm-mut);cursor:default}
.fm .ch-giu{position:absolute;right:0;bottom:calc(100% + 8px)}.fm .ch-su{position:sticky;top:var(--ch-su,0);z-index:1;display:flex;justify-content:flex-end;align-items:flex-start;height:0}.fm :is(.ch-giu,.ch-su) button{min-width:44px;min-height:44px;padding:8px 14px;border-radius:var(--r-l,20px);font-size:15px;box-shadow:var(--om-2,0 4px 16px rgba(0,0,0,.28))}
.fm .ch-giu button[aria-label]{background:var(--fm-bg,#fff);color:var(--at,var(--a));box-shadow:0 0 0 1px var(--fm-line),var(--om-1,0 1px 4px rgba(0,0,0,.15))} /* senza messaggi nuovi sotto: chiaro, non ruba l'occhio ai fumetti */
.fm .ch-rete p{margin:4px 0 0;padding:7px 10px;border-radius:var(--r-s,10px);background:color-mix(in srgb,#b45309 14%,var(--fm-bg,#fff));color:#7c3a06;font-size:14px}:root[data-tema=scuro] .fm .ch-rete p{color:#fdba74}@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm .ch-rete p{color:#fdba74}}
.fm .mhint{margin:5px 0 0;font-size:14px;color:var(--fm-mut);text-align:center}.fm .conta{margin:0 4px 6px;font-size:14px;color:var(--fm-mut)}.fm .conta b{color:#b3261e}:root[data-tema=scuro] .fm .conta b{color:#ff9d94}@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm .conta b{color:#ff9d94}}
.fm .cbar{display:flex;align-items:center;gap:8px;min-height:40px;margin-top:4px;padding:0 10px;border-radius:var(--r-m,14px);background:color-mix(in srgb,var(--a) 13%,transparent);font-size:15px}.fm .cbar span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.fm .ch-inv{padding:2px 10px}.fm .ch-inv span{white-space:normal;line-height:1.25}.fm .ch-inv [data-a=pallino]{margin:0;padding:0 14px;min-height:40px;border-radius:var(--r-s,10px);background:var(--a);color:#fff;font-weight:600;font-size:15px}
/* la finestra con cui il campanello si propone da sé (più sotto: finestraCampana). Sta sopra tutto tranne la festa e il blocco; i suoi colori non dipendono dalla pagina che ha sotto, perché nell'app di Marco quelli di Family valgono solo dentro il suo pannello */
.fm-camp{position:fixed;inset:0;z-index:2147482000;display:grid;place-items:center;padding:calc(env(safe-area-inset-top) + 16px) 16px calc(env(safe-area-inset-bottom) + 16px);background:rgba(0,0,0,.5);opacity:0;transition:opacity .2s ease-out;touch-action:none;-webkit-tap-highlight-color:transparent;--fm-bg:#fff;--fm-card:#f5f5f7;--fm-ink:#1c1c1e;--fm-mut:#5a5a60;--fm-line:#e3e3e8}
.fm-camp.su{opacity:1}
.fm-camp>.fm{box-sizing:border-box;width:100%;max-width:400px;max-height:100%;overflow:auto;overscroll-behavior:contain;touch-action:pan-y;background:var(--fm-bg);border-radius:var(--r-l,20px);padding:18px 16px 0;box-shadow:0 18px 50px rgba(0,0,0,.4);transform:scale(.96);transition:transform .2s ease-out;font:400 16px/1.4 -apple-system,system-ui,sans-serif;outline:0}
.fm-camp.su>.fm{transform:none}.fm-camp h2{margin:0 0 8px;font:700 20px/1.2 -apple-system,system-ui,sans-serif;text-transform:none;letter-spacing:0;color:var(--fm-ink);text-wrap:balance}.fm-camp p{margin:0 0 10px}.fm-camp p.mut{font-size:14px;color:var(--fm-mut)}.fm-camp button.w{min-height:48px;font-size:17px}
/* i suoi tasti restano in vista anche col testo grande o col telefono di lato: scorre solo il testo */
.fm-camp .cb{position:sticky;bottom:0;margin:0 -16px;padding:0 16px 14px;background:var(--fm-bg);box-shadow:0 -5px 6px var(--fm-bg)}@media (max-height:480px){.fm-camp>.fm{max-width:640px}.fm-camp .cb{display:flex;gap:10px}.fm-camp .cb button.w{flex:1}}
:root[data-tema=scuro] .fm-camp{--fm-bg:#1c1c1e;--fm-card:#2c2c2e;--fm-ink:#f2f2f7;--fm-mut:#aeaeb2;--fm-line:#3a3a3c}@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm-camp{--fm-bg:#1c1c1e;--fm-card:#2c2c2e;--fm-ink:#f2f2f7;--fm-mut:#aeaeb2;--fm-line:#3a3a3c}}
@media (prefers-reduced-motion:reduce){.fm-camp,.fm-camp>.fm{transition:none}.fm-camp>.fm{transform:none}}
[class^=fm-fascia]{position:fixed;z-index:2147481500;top:calc(env(safe-area-inset-top) + 8px);left:12px;right:12px;max-width:480px;margin:0 auto;display:flex;box-sizing:border-box;border:2px solid #ff9f0a;border-radius:16px;background:#fff;color:#1c1c1e;box-shadow:0 8px 28px rgba(0,0,0,.35);opacity:0;transform:translateY(-12px);transition:opacity .2s ease-out,transform .25s ease-out;font:400 16px/1.3 -apple-system,system-ui,sans-serif;-webkit-tap-highlight-color:transparent}
.fm-fascia.su{opacity:1;transform:none}.fm-fascia-via{transform:none;transition:none}.fm-fascia-via *{pointer-events:none}[class^=fm-fascia] button{appearance:none;-webkit-appearance:none;box-sizing:border-box;margin:0;border:0;border-radius:14px;background:none;box-shadow:none;color:inherit;font:inherit;text-align:left;min-height:56px;cursor:pointer}
[class^=fm-fascia] [data-f=apri]{flex:1;min-width:0;padding:8px 4px 8px 14px;overflow-wrap:anywhere}[class^=fm-fascia] [data-f=via]{flex:none;width:52px;padding:0;text-align:center;font-size:18px}[class^=fm-fascia] :is(b,span){display:block}[class^=fm-fascia] b{font-weight:700}
:root[data-tema=scuro] .fm-fascia{background:#2c2c2e;color:#f2f2f7}@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm-fascia{background:#2c2c2e;color:#f2f2f7}}@media (prefers-reduced-motion:reduce){.fm-fascia{transition:none;transform:none}}
.fm .rapidi{display:flex;gap:6px;overflow-x:auto;padding:6px 0 2px;scrollbar-width:none;-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 22px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 22px),transparent)}.fm .rapidi::after{content:"";flex:0 0 18px}.fm .rapidi::-webkit-scrollbar{display:none}
.fm :is(.conform :is(.rapidi,.compose,.conta),.corregge .rapidi,.conguida>:not(.chat-t,.ch-guida)){display:none}
/* telefono piccolo: in alto resta solo il messaggio fissato. Di traverso: niente resta in alto e i tasti rapidi stanno accanto alla casella */
@media (max-height:700px){.fm .chat:not(.fissa) .chat-t{position:static}}
@media (orientation:landscape) and (max-height:500px){.fm .chat .chat-t{position:static}.fm .compose2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);column-gap:10px;align-items:end}.fm .compose2>:not(.rapidi,.compose){grid-column:1/-1}.fm .corregge .compose{grid-column:1/-1}.fm .rapidi{padding:4px 0 6px}.fm .compose textarea{max-height:84px}}
@media (min-width:744px) and (min-height:744px){.fm .msg{font-size:18px}.fm .msg.capo:not(.me)::before{font-size:16px}.fm .msg b{font-size:15px}.fm .msg i{font-size:14px}}
.fm .msg.carta{align-self:center;width:100%;max-width:560px;margin:4px 0;white-space:normal;padding:9px 11px;border-left:4px solid var(--a);border-radius:var(--r-m,14px);background:var(--fm-card,#fff);color:var(--fm-ink)}
.fm .msg.carta>b{color:var(--fm-mut)}.fm .msg.carta>i{margin:0 0 0 8px}.fm .msg.carta .ev-s{display:grid}.fm .msg.carta .ev-s button{min-height:44px;padding:9px 2px}
.fm .pr-t{display:block;margin-top:2px;font-weight:800;font-size:17px;line-height:1.25}.fm .pr-t em{font-style:normal;font-size:13px;font-weight:800;color:var(--at,var(--a));white-space:nowrap}
.fm .pr-q{display:block;font-size:15px;margin-top:1px}.fm .pr-r{display:block;margin-top:4px;font-size:13px;line-height:1.3;color:var(--fm-mut)}.fm .pr-r.manca{color:#b45309;font-weight:600}:root[data-tema=scuro] .fm :is(.pr-r.manca,.ev-tu){color:#fdba74}@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm :is(.pr-r.manca,.ev-tu){color:#fdba74}} /* al buio l'arancio scuro non si leggeva (23/12/2026; nel Calendario 2/1/2027) */
.fm .msg .pr-d{display:block;width:100%;min-height:44px;margin-top:8px;padding:8px;border-radius:var(--r-s,10px);background:none;color:var(--at,var(--a));font-size:14px;font-weight:700}
.fm .msg .sd-o{display:flex;justify-content:space-between;align-items:center;gap:8px;width:100%;margin-top:6px;padding:10px 11px;border-radius:var(--r-s,10px);background:linear-gradient(90deg,color-mix(in srgb,var(--a) 24%,var(--fm-line)) var(--p,0%),var(--fm-line) var(--p,0%));color:var(--fm-ink);font-size:15px;text-align:left}
.fm .msg .sd-o span{flex:1;min-width:0;overflow-wrap:anywhere}.fm .msg .sd-o em{flex:none;font-style:normal;font-weight:800}.fm .msg .sd-o.on{box-shadow:inset 0 0 0 2px var(--a)}.fm .msg .sd-o.vince{background:var(--a);color:#fff}.fm .msg .sd-o:disabled{opacity:1;cursor:default}
.fm .msg.riga{align-self:center;max-width:94%;margin:2px 0;padding:3px 10px;border-radius:var(--r-s,10px);box-shadow:none;background:var(--fm-line);color:var(--fm-mut);font-size:13px;white-space:normal;text-align:center}
/* «In arrivo» in cima a Oggi: righe piatte come quelle di «I miei mezzi» */
.fm .arr{padding:8px 12px 2px}.fm .arr h3{margin:0 0 5px}.fm .arr-r{border-top:1px solid var(--fm-line)}
.fm .arr-b{display:flex;align-items:center;gap:10px;width:100%;min-height:46px;padding:5px 0;border-radius:0;background:none;color:var(--fm-ink);font:inherit;font-weight:400;text-align:left}.fm .arr-b>span:first-child{flex:none;width:24px;font-size:20px;line-height:1;text-align:center}.fm .arr-b>i{flex:none;font-style:normal;font-size:20px;color:var(--fm-mut)}
.fm .arr-t{flex:1;min-width:0;overflow-wrap:anywhere}.fm .arr-t b,.fm .arr-t small{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}.fm .arr-t b{font-size:16px;line-height:1.25}.fm .arr-t small{margin-top:1px;font-size:13px;line-height:1.3;color:var(--fm-mut)}
.fm .arr .ev-s{margin:0 0 8px}.fm .arr .ev-s button{min-height:44px}.fm .arr .arr-a,.fm .arr-n button{min-height:44px;padding:4px 0;border-radius:0;background:none;color:var(--at,var(--a));font-size:14px;font-weight:700;text-align:left}.fm .arr .arr-a{display:block;width:100%;border-top:1px solid var(--fm-line)}
.fm .arr-n{display:flex;gap:10px}.fm .arr>*+.arr-n{border-top:1px solid var(--fm-line)}.fm .arr-n>span{flex:none;width:24px;font-size:18px;line-height:44px;text-align:center}.fm .arr-n>div{display:flex;flex-wrap:wrap;gap:0 16px}
.fm .rapidi button.pr{background:color-mix(in srgb,var(--a) 16%,transparent);color:var(--at,var(--a));font-weight:800}
.fm .prform .ch-fr{grid-template-columns:1fr 1fr}.fm .prform .ch-fr button{min-height:44px;line-height:1.2}.fm .prform .mut{margin:8px 0 0}@media (orientation:landscape) and (max-height:500px){.fm .prform .ch-fr{grid-template-columns:repeat(3,1fr)}} /* di traverso, con le scritte grandi, su due colonne le prime frasi finivano sotto la testata */
.fm .prform{margin:6px 0 0}.fm .prform input{margin-top:6px}.fm .pr-b{display:grid;grid-template-columns:2fr 1fr;gap:6px;margin-top:8px}
.fm .rapidi button{flex:none;min-height:44px;border:0;border-radius:var(--r-m,14px);padding:8px 12px;background:var(--fm-line);color:var(--fm-ink);font:600 14px -apple-system,system-ui,sans-serif;white-space:nowrap}
.fm .trova{animation:fmTrova 1.8s}@keyframes fmTrova{0%,60%{box-shadow:0 0 0 3px #ffd166}100%{box-shadow:0 0 0 0 transparent}}
.fm .qr{background:#fff;padding:10px;border-radius:var(--r-m,14px);display:inline-block}.fm .qr svg{display:block;width:220px;height:220px}
.fm .code{font:12px ui-monospace,Menlo,monospace;word-break:break-all;background:var(--fm-bg,#f6f4f0);padding:8px;border-radius:var(--r-s,10px);user-select:all;-webkit-user-select:all}
.fm .back{background:none;color:var(--at,var(--a));padding:6px 0;font-size:16px}
.fm video{width:100%;border-radius:var(--r-m,14px);background:#000}
.fm .chips{display:flex;flex-wrap:wrap;justify-content:flex-start;gap:8px;margin:0}.fm .chips label{display:flex;align-items:center;gap:6px;padding:8px 12px;border-radius:99px;border:1px solid var(--fm-line,#e3e0da);font-size:15px}
.fm .chips input{width:auto;margin:0}
.fm img.fm-av{object-fit:cover;padding:0}
.fm .cena{border-left:4px solid var(--a)}.fm .ev-impegno,.fm .ev-visita,.fm .ev-sport,.fm .ev-viaggio{border-left-color:var(--fm-mut,#888)}
.fm .cal-g{display:grid;grid-template-columns:repeat(7,1fr);gap:3px;text-align:center}.fm .cal-g b{font-size:13px;color:var(--fm-mut,#888);padding:2px 0}
.fm .cal-g button{background:none;color:var(--fm-ink,#1c1c1e);border-radius:var(--r-s,10px);padding:3px 0 2px;min-height:38px;font-size:15px;display:flex;flex-direction:column;align-items:center;gap:1px}
.fm .cal-g button i{font-style:normal;font-size:10px;line-height:1}.fm .card.cal{padding:8px 8px 6px}.fm .cal-g button.oggi{background:color-mix(in srgb,var(--a) 22%,transparent);color:var(--at,var(--a));font-weight:800}.fm .cal-g button.sel{background:var(--a);color:#fff}
.fm .cal-g button i.tu{font-size:10px;font-weight:700;opacity:.8}.fm .cal-g button.tu-lavoro:not(.sel):not(.oggi){background:color-mix(in srgb,var(--a) 9%,transparent)}
.fm .cal-g button.tu-riposo:not(.sel):not(.oggi){background:color-mix(in srgb,#34c759 15%,transparent)}.fm .cal-g button.tu-ferie:not(.sel):not(.oggi){background:color-mix(in srgb,#ff9f0a 16%,transparent)}
.fm .tu-riga{margin:0 4px 5px;font-weight:700}.fm .tu-gi{font-weight:600;text-transform:none;letter-spacing:0}.fm .ev-tu{margin:4px 0 0;color:#9a3412;font-weight:700;font-size:14px}
.fm .cal-tab{display:grid;grid-template-columns:1fr 1fr;gap:4px;background:var(--fm-line,#e3e0da);border-radius:var(--r-m,14px);padding:3px;margin:2px 0 8px}
.fm .cal-tab button{background:none;color:var(--fm-mut,#6e6e73);min-height:40px;padding:8px 6px;border-radius:var(--r-s,10px);font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.fm .cal-tab button.on{background:var(--fm-card,#fff);color:var(--fm-ink,#1c1c1e);box-shadow:var(--om-1,0 1px 4px rgba(0,0,0,.15))}
.fm .calp{display:flex;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none;align-items:flex-start;transition:height .2s}.fm .calp::-webkit-scrollbar{display:none}.fm .calpg{flex:0 0 100%;scroll-snap-align:start;min-width:0}
.fm .ev{background:var(--fm-card,#fff);border:0;border-left:4px solid var(--a);border-radius:var(--r-m,14px);padding:8px 10px;margin:0 0 6px}.fm .ev-impegno,.fm .ev-visita,.fm .ev-sport,.fm .ev-viaggio{border-left-color:var(--fm-mut,#888)}
.fm .ev-t{display:flex;align-items:center;gap:8px}.fm .ev-t b{flex:1;font-size:16px}.fm .ev-x{background:none;color:var(--fm-mut,#888);padding:2px 6px;font-size:14px;min-width:40px;min-height:40px;margin:-8px -6px -8px 0}
.fm .ev-m{margin:2px 0 0;font-size:13px;color:var(--fm-mut,#6e6e73)}.fm .ev-n{margin:3px 0 0;font-size:14px}
.fm .ev-r{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0 0}.fm .ev-p{font-size:13px;padding:2px 8px;border-radius:var(--r-s,10px);background:var(--fm-line,#e3e0da);color:var(--fm-mut,#6e6e73)}.fm .ev-p.ok{background:#d9f5df;color:#1e7d34}.fm .ev-p.ko{background:#fde2e0;color:#c0392b}.fm .ev-p.fs{background:#fff2cc;color:#9a6b00}
.fm .ev-s{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:6px}.fm .ev-s button{background:var(--fm-line,#e3e0da);color:var(--fm-ink,#1c1c1e);padding:7px 4px;font-size:14px;border-radius:var(--r-s,10px)}.fm .ev-s button.on{background:var(--a);color:#fff}
.fm .ev-porto{margin-top:6px;padding:8px 10px;font-size:16px}
.fm .giorno-ev{margin:10px 4px 4px;font-weight:700;color:var(--fm-mut,#888);font-size:13px;text-transform:uppercase;letter-spacing:.3px}
.fm button.stato{display:flex;align-items:center;gap:6px;width:100%;min-height:40px;margin:0;padding:4px 2px;border:0;border-radius:var(--r-s,10px);background:none;color:var(--fm-mut,#6e6e73);font:600 13px/1.25 -apple-system,system-ui,sans-serif;text-align:left}
.fm button.stato.ok{color:#146c2e}.fm button.stato.ko{background:#fde8e6;color:#b3261e;padding:4px 10px}.fm button.stato:disabled{opacity:1}
:root[data-tema=scuro] .fm button.stato.ok{color:#4ade80}:root[data-tema=scuro] .fm button.stato.ko{background:#4a1512;color:#ffb4ab}
@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .fm button.stato.ok{color:#4ade80}:root:not([data-tema=chiaro]) .fm button.stato.ko{background:#4a1512;color:#ffb4ab}}
.fm .metro-avviso{border-radius:var(--r-m,14px);padding:8px 12px;margin:0 0 8px;display:flex;flex-direction:column;gap:3px;font-size:15px;background:#e7f7ec;color:#14532d;border:1px solid transparent}
.fm .metro-avviso.presto{background:#fff4d6;color:#7a5200;border-color:transparent}.fm .metro-avviso.chiusa{background:#fde8e6;color:#8a1f12;border-color:transparent}.fm .metro-avviso span{font-size:13px}.fm .metro-avviso .mut{color:inherit;opacity:.75;font-size:13px}
.fm .viaggio{margin-top:6px}.fm .vg-testa{margin:0 0 2px;color:inherit}.fm .vg-stato{margin:0 0 6px;font-weight:600}
.fm .vg-linea{position:relative;margin:14px 0}.fm .vg-binario,.fm .vg-fatto{position:absolute;left:62px;top:0;width:4px;border-radius:2px;background:var(--fm-line,#e3e0da)}.fm .vg-binario{bottom:0}.fm .vg-fatto{height:0;background:var(--a)}
.fm .vg-f{position:absolute;left:0;right:0;transform:translateY(-50%);display:flex;align-items:center;gap:8px;font-size:14px}.fm .vg-f .vg-o{width:46px;text-align:right;font-variant-numeric:tabular-nums;color:var(--fm-mut,#6e6e73)}
.fm .vg-f i{flex:none;width:12px;height:12px;border-radius:50%;border:3px solid var(--a);background:var(--fm-card,#fff);margin-left:2px;z-index:1}.fm .vg-f.capo i{background:var(--a)}.fm .vg-f.capo{font-weight:700}.fm .vg-f.capo .vg-o{color:inherit}
.fm .vg-n{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-left:14px}.fm .vg-mezzo{position:absolute;left:52px;top:0;transform:translate(0,-50%);font-size:22px;line-height:1;transition:top 1s linear;z-index:2;filter:drop-shadow(0 1px 2px rgba(0,0,0,.3))}
.fm .persone{display:flex;flex-wrap:wrap;gap:6px}.fm .persone button{background:var(--fm-line,#e3e0da);color:var(--fm-ink,#1c1c1e);padding:8px 12px;font-size:15px;border-radius:var(--r-l,20px)}.fm .persone button[aria-pressed=true]{background:var(--a);color:#fff}
.fm .opz{display:flex;flex-wrap:wrap;gap:6px}.fm .opz button{border:0;border-radius:var(--r-m,14px);min-height:40px;padding:8px 12px;background:var(--fm-line,#e3e0da);color:var(--fm-ink,#1c1c1e);font:600 15px -apple-system,system-ui,sans-serif}.fm .opz button[aria-pressed=true]{background:var(--a,var(--c));color:#fff}.fm .opz.tipi{display:flex;flex-wrap:wrap;gap:6px}.fm .opz.tipi button{background:var(--fm-line,#e3e0da);color:var(--fm-ink,#1c1c1e);padding:8px 12px;font-size:15px}.fm .opz.tipi button[aria-pressed=true]{background:var(--a);color:#fff}.fm .rsvp{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}.fm .rsvp button{min-height:40px}
.fm .scelte{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.fm .scelte button{padding:10px 4px;font-size:15px}
/* il titolo di una sezione si tocca (apre e chiude): la zona di tocco prende anche lo stacco dal riquadro sopra */
.fm h2[data-pieg]{margin:0 4px;padding:10px 0 4px}.fm :is(.card:not([hidden]),div:not([hidden]):has(>.card:last-child:not([hidden])))+h2[data-pieg]{margin-top:-8px}.fm h2[data-pieg]{cursor:pointer;display:flex;align-items:center;gap:6px;-webkit-user-select:none;user-select:none}.fm h2[data-pieg]::after{content:"▾";font-size:14px;transition:transform .2s}.fm h2[data-pieg].chiuso::after{transform:rotate(-90deg)}
.fm label{margin:0}.fm .file{position:relative;overflow:hidden}.fm .file input{position:absolute;inset:0;opacity:0;font-size:0}
/* tocco comodo (11/12/2026): niente ritardo del doppio tocco; tasti e tendine alti almeno 40-44 punti (Apple consiglia 44) */
.fm button,.fm .btn,.fm summary,.fm a,.fm label,.fm [data-vai],.fm [data-k].row{touch-action:manipulation;-webkit-tap-highlight-color:transparent}
.fm .back{min-height:44px;margin:-2px 0 -6px}.fm button.mini{min-width:40px;min-height:40px}.fm .persone button{min-height:40px}
.fm details[data-k]>summary{min-height:44px;box-sizing:border-box;padding-top:11px;padding-bottom:11px;cursor:pointer}
/* ---- statistiche di Regia (25/12/2026): quadretti col numero dentro, tre gradi dello stesso colore (controllati col contrasto: scritta scura
   o chiara secondo il grado); il tratteggio vuol dire «il telefono tace», il puntino «nessuna apertura» ---- */
.fm .st{--st-c:var(--fm-acc-t,var(--at));--st-p1:48%;--st-p2:74%;--st-t1:#1c1c1e;--st-t2:#1c1c1e;--st-t3:#fff;--st-v:color-mix(in srgb,var(--fm-ink,#1c1c1e) 7%,transparent);--st-no:repeating-linear-gradient(135deg,color-mix(in srgb,var(--fm-ink,#1c1c1e) 17%,transparent) 0 1.5px,transparent 1.5px 5px)}
:root[data-tema=scuro] .fm .st{--st-p1:29%;--st-p2:65%;--st-t1:#fff;--st-t2:#1c1c1e;--st-t3:#1c1c1e;--st-v:color-mix(in srgb,var(--fm-ink,#f2f2f7) 11%,transparent)}
.fm .st-n{display:flex;align-items:center;gap:12px;margin:2px 0 0;color:var(--fm-ink,#1c1c1e)}.fm .st-n b.g{flex:none;font-size:52px;line-height:1;font-weight:800;font-variant-numeric:tabular-nums}.fm .st-n span{font-size:15px}
.fm .st p.st-x{margin:7px 0 0;font-size:15px;color:var(--fm-ink,#1c1c1e)}.fm .st p.st-da{margin:5px 0 1px;font-size:14px;color:var(--fm-mut,#6e6e73)}
.fm .st-g{margin:7px 0 0}.fm .st-c{display:grid;grid-template-columns:repeat(7,1fr) 6px repeat(7,1fr);gap:2px}.fm .st-gg{margin-bottom:5px}
.fm .st-c em{font-size:13px;font-weight:600;font-style:normal;line-height:1.3;text-align:center;color:var(--fm-mut,#6e6e73)}.fm .st-c em.og{color:var(--fm-ink,#1c1c1e);font-weight:800}
.fm .st button.st-r{display:block;width:100%;margin:0;padding:6px 0 7px;border:0;border-top:1px solid var(--fm-line,#e3e0da);border-radius:0;background:none;box-shadow:none;color:var(--fm-ink,#1c1c1e);font:inherit;text-align:left;text-shadow:none}
.fm .st button.st-r:active{background:color-mix(in srgb,var(--fm-ink,#1c1c1e) 6%,transparent)}
.fm .st-r .nm{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 5px;font-size:16px;font-weight:700;line-height:1.2}.fm .st-r .nm .fm-av{width:26px;height:26px;font-size:13px}
.fm .st-r .st-nome{min-width:0;overflow-wrap:anywhere}.fm .st-r .nm small{flex:1 1 auto;text-align:right;font-size:14px;font-weight:500;color:var(--fm-mut,#6e6e73)}.fm .st-r .nm small b{color:var(--fm-ink,#1c1c1e);font-weight:700}.fm .st-r .nm u{text-decoration:none;font-weight:700;color:var(--fm-mut,#6e6e73)}
.fm .st-c i,.fm .st-k i{display:grid;place-items:center;border-radius:5px;background:var(--st-v);font-style:normal;font-weight:600;line-height:1;font-variant-numeric:tabular-nums;color:var(--fm-ink,#1c1c1e)}.fm .st-c i{height:23px;font-size:13px;letter-spacing:-.3px}
.fm .st i.q1{background:color-mix(in srgb,var(--st-c) var(--st-p1),var(--fm-card,#fff));color:var(--st-t1)}.fm .st i.q2{background:color-mix(in srgb,var(--st-c) var(--st-p2),var(--fm-card,#fff));color:var(--st-t2)}.fm .st i.q3{background:var(--st-c);color:var(--st-t3)}.fm .st i.nn{background:var(--st-no)}
.fm .st-lg{display:flex;align-items:center;gap:6px;margin:7px 0 0;font-size:14px;color:var(--fm-mut,#6e6e73)}.fm .st-lg i{flex:none;width:20px;height:16px;border-radius:4px;background:var(--st-no)}
.fm .st-p.st-w{margin:0 -8px;padding:0 8px 10px;border-radius:12px;background:color-mix(in srgb,var(--fm-ink,#1c1c1e) 4%,transparent);box-shadow:inset 0 0 0 1px var(--fm-line,#e3e0da)}.fm .st .st-w button.st-r{border-top-color:transparent}
.fm .st-d.ent{animation:stEntra .18s ease-out}@keyframes stEntra{from{opacity:0;transform:translateY(-4px)}}@media (prefers-reduced-motion:reduce){.fm .st-d.ent{animation:none}}
.fm .st-3{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:4px 0 0}.fm .st-3 div{padding:8px 6px;border-radius:12px;background:var(--st-v);text-align:center;font-size:13.5px;line-height:1.25;color:var(--fm-ink,#1c1c1e)}.fm .st-3 b{display:block;font-size:22px;line-height:1.2;font-weight:800;font-variant-numeric:tabular-nums}
.fm .st h5{margin:9px 0 1px;font-size:16px;color:var(--fm-ink,#1c1c1e)}
.fm .st-k{display:grid;grid-template-columns:52px repeat(7,1fr);align-items:center;gap:3px;margin:6px 0 0}.fm .st-k em{font-size:13.5px;font-weight:600;font-style:normal;text-align:center;color:var(--fm-mut,#6e6e73)}.fm .st-k em.d{text-align:left}
.fm .st-k i{height:29px;border-radius:7px;font-size:14.5px}.fm .st-k i.og{box-shadow:0 0 0 2px var(--fm-card,#fff),0 0 0 4px var(--fm-ink,#1c1c1e)}.fm .st-k i.fu{background:none}
.fm .st-sc{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:8px 0 4px}.fm .st-sc button{min-width:0;min-height:44px;margin:0;padding:6px 3px;border-radius:12px;background:var(--st-v);box-shadow:none;text-shadow:none;color:var(--fm-ink,#1c1c1e);font-size:14.5px;font-weight:600;line-height:1.2}
.fm .st-sc button[aria-pressed=true]{background:color-mix(in srgb,var(--st-c) 22%,transparent);box-shadow:inset 0 0 0 2px var(--st-c);font-weight:700}.fm .st-sc button:active,.fm .st-az button:active{opacity:.7}
.fm .st-b{display:grid;grid-template-columns:1fr auto;gap:4px 10px;align-items:center;padding:6px 0;border-top:1px solid var(--fm-line,#e3e0da);font-size:16px;color:var(--fm-ink,#1c1c1e)}.fm .st-b .st-v{min-width:0;overflow-wrap:anywhere}
.fm .st-b .ch{display:flex;gap:3px;align-items:center;justify-content:flex-end}.fm .st-b .ch b{min-width:34px;text-align:right;font-variant-numeric:tabular-nums}
.fm .st-b .chi{display:grid;place-items:center;width:22px;height:22px;border-radius:50%;font-size:13px;font-weight:700;color:var(--fm-ink,#1c1c1e);background:color-mix(in srgb,var(--k) 24%,var(--fm-card,#fff));box-shadow:inset 0 0 0 1.5px var(--k)}
.fm .st-b .tr{grid-column:1/-1;height:8px;border-radius:4px;background:var(--st-v);overflow:hidden}.fm .st-b .tr u{display:block;height:100%;border-radius:0 4px 4px 0;background:var(--st-c)}
.fm .st-az{display:grid;grid-template-columns:repeat(auto-fit,minmax(0,1fr));gap:6px;margin:8px 0 0}.fm .st-az button{min-width:0;min-height:44px;padding:6px;border-radius:12px;background:color-mix(in srgb,var(--fm-ink,#1c1c1e) 12%,transparent);box-shadow:none;text-shadow:none;color:var(--fm-ink,#1c1c1e);font-size:15px;font-weight:700}`;
  /* sezioni che si aprono e si chiudono toccando il titolo (h2); lo stato resta ricordato su questo telefono.
     I moduli per inserire (proponi, aggiungi, nuovo) e le parti di archivio partono chiusi. */
  const CHIUSE_DI_PARTENZA = /^(proponi|aggiungi|nuov|cene passate|passati|fatte di recente|le attività|tutte le liste|interessi e tratte|sicurezza|versioni)/i;
  function pieghe(root) {
    const stato = jget(K("pieghe"), {});
    root.querySelectorAll("h2").forEach(h => {
      if (h.dataset.pieg) return; h.dataset.pieg = "1"; h.setAttribute("role", "button"); h.tabIndex = 0;
      const chiave = h.textContent.trim().replace(/\s+\d.*$/, "").toLowerCase(), parte = [];
      for (let n = h.nextElementSibling; n && n.tagName !== "H2"; n = n.nextElementSibling) parte.push(n);
      if (!parte.length) return;
      const imposta = chiuso => { h.classList.toggle("chiuso", chiuso); h.setAttribute("aria-expanded", String(!chiuso)); parte.forEach(n => { n.hidden = chiuso; }); };
      imposta(chiave in stato ? !!stato[chiave] : CHIUSE_DI_PARTENZA.test(chiave));
      const cambia = () => { const c = !h.classList.contains("chiuso"); imposta(c); const st = jget(K("pieghe"), {}); st[chiave] = c; jset(K("pieghe"), st); };
      h.addEventListener("click", cambia); h.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); cambia(); } });
    });
  }
  function osservaPieghe(root) { pieghe(root); let t = null; new MutationObserver(() => { clearTimeout(t); t = setTimeout(() => pieghe(root), 30); }).observe(root, { childList: true, subtree: true }); }
  function stile() { if (document.getElementById("fm-css")) return; const s = document.createElement("style"); s.id = "fm-css"; s.textContent = css; document.head.appendChild(s); }

  /* ---------- interfaccia comune ---------- */
  const okFoto = f => typeof f === "string" && f.length < 3e6 && /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+\/=]+$/.test(f) ? f : "";
  const fotoRegia = c => okFoto(((io() === "r" ? mio : tutti.r) || {}).fotoIniz ? ((io() === "r" ? mio : tutti.r).fotoIniz || {})[c] : "");
  const fotoDi = c => { const d = tutto()[c]; return okFoto(d && d.prof && d.prof.foto) || fotoRegia(c); };
  const iniziale = k => (nome(k).startsWith("Ingresso ") ? k : Array.from(nome(k))[0] || "?").toUpperCase();
  const av = c => fotoDi(c) ? `<img class="fm-av" alt="" src="${esc(fotoDi(c))}">` : `<div class="fm-av" style="background:${COLORI[c] || "#888"}">${esc(c === "tutti" ? "F" : iniziale(c))}</div>`;
  function statoHtml() {
    const s = STATO.fase === "ok" ? `<span class="tag ok">sincronizzato ${ora(STATO.ts)}</span>` : STATO.fase === "errore" ? `<span class="tag ko">${esc(STATO.err)}</span>` : STATO.fase === "scollegato" ? `<span class="tag">non collegato</span>` : `<span class="tag">…</span>`;
    const vecchio = typeof DecompressionStream === "undefined" ? ` <span class="tag ko">questo iPhone va aggiornato (iOS 16.4 o più recente): i dati degli altri non si leggono</span>` : "";
    return `<div style="margin:2px 4px 6px">${s}${vecchio}</div>`;
  }

  /* ---------- messaggi: la chat di famiglia ----------
     Una sola conversazione, tutti dentro: serve a mettersi d'accordo (la cena, una festa). Tocca un messaggio: reazioni, «Rispondi», «In alto» (la decisione
     presa), «Modifica» ed «Elimina» (i propri, quando si vuole; spariscono o cambiano per tutti), chi l'ha letto e chi ha reagito. 🕓 non ancora partito,
     ✓ arrivato, ✓✓ letto da tutti. La bozza resta su questo telefono. I messaggi nuovi si controllano aprendo la chat e poi ogni 20 secondi.
     L'ossatura (.chat) si scrive una volta sola e ogni parte si riscrive solo se cambia (25/12/2026): la casella è sempre la stessa, con testo, cursore e
     tastiera, anche quando arriva un messaggio o la rete va e viene. */
  let chatAperta = false, rispostaA = null, inModifica = null, azioniDi = null, pollChat = 0, chatEl = null, msgTutti = false, chatGiu = false, inviatoA = 0, apertoA = [0, 0, 0], chatGuida = false; /* apertoA: quando e dove si è toccato aprendo o chiudendo un modulo */
  let daMid = "", nuoviDa = ""; /* il primo messaggio mostrato e il primo messaggio nuovo: restano quelli finché la chat è aperta, così l'elenco non scivola */
  const MOSTRA_MSG = 150; /* la chat mostra gli ultimi 150: con migliaia di messaggi aprirla restava lenta; i precedenti con un tocco */
  /* «🍝 Proponi» e «📊 Sondaggio»: quale modulo è aperto e che cosa c'è scritto (resta se la pagina si ridisegna); decidiDi = sondaggio di cui si sta scegliendo la risposta che vale */
  let formApri = null, decidiDi = null; const formV = { k: "cena", q: "", d: "", dom: "", o: ["", "", "", ""], ch: 0 };
  const sabato20 = () => { const d = new Date(); d.setDate(d.getDate() + ((6 - d.getDay() + 7) % 7 || 7)); return iso(d) + "T20:00"; };
  const h32 = x => { let h = 5381; for (let i = 0; i < x.length; i++) h = (h * 33 ^ x.charCodeAt(i)) >>> 0; return h + ":" + x.length; };
  const REAZ = ["❤️", "👍", "😂", "😮", "🙏", "✅"];
  const RAPIDI = ["👍 Ok", "✅ Ci sono", "❌ Non riesco", "⏰ Faccio tardi", "🏠 Sono a casa", "📞 Chiamami"];
  const rapidi = () => { let x = []; try { x = typeof window.FM_RAPIDI === "function" ? (window.FM_RAPIDI() || []).map(String).filter(Boolean) : []; } catch (e) {} return x.slice(0, 3).concat(RAPIDI); };
  const corto = (x, n) => { x = String(x || "").replace(/\s+/g, " ").trim(); return x.length > n ? x.slice(0, n - 1) + "…" : x; };
  const oraMsg = t => { const d = new Date(t); return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"); };
  const giornoSep = t => { const d = new Date(t), o = new Date(), g = new Date(t); o.setHours(0, 0, 0, 0); g.setHours(0, 0, 0, 0); const n = Math.round((o - g) / 864e5);
    return n === 0 ? "Oggi" : n === 1 ? "Ieri" : GIORNI[d.getDay()] + " " + d.getDate() + " " + MESI[d.getMonth()] + (d.getFullYear() !== o.getFullYear() ? " " + d.getFullYear() : ""); };
  /* partito in ritardo: quando era stato scritto davvero (con il giorno, se è un altro) */
  const scrittoAlle = m => typeof m.s === "number" && m.t - m.s > RITARDO ? "scritto " + (giornoSep(m.s) === giornoSep(m.t) ? "" : giornoSep(m.s).toLowerCase() + " ") + "alle " + oraMsg(m.s) + " · " : "";
  /* quello che si stava scrivendo, su questo telefono: il messaggio (con ris, quello a cui si risponde) e, a parte, una correzione a metà (mod: quale messaggio e il testo) */
  const bozze = f => { const b = OGG(jget(BOZZE, {})); if (f) { f(b); jset(BOZZE, b); } return b; };
  const bozza = v => v === undefined ? bozze()[CHAT] || "" : bozze(b => { delete b[CHAT]; delete b.ris; if (v) { b[CHAT] = String(v).slice(0, 10000); if (rispostaA) b.ris = rispostaA; } });
  const correzione = x => bozze(b => { if (inModifica && x) b.mod = { id: inModifica, x }; else delete b.mod; });
  const OSSATURA = `<div class="chat"><style class="ch-col"></style><div class="ch-tel"></div><div class="chat-t"><div class="chat-h"></div><div class="ch-fis"></div><button type="button" class="ch-usa" data-a="usa"></button></div><div class="ch-su"></div><div class="ch-guida"></div><div class="thread"></div>` +
    `<div class="compose2"><div class="ch-giu"></div><div class="ch-rete" role="status"></div><div class="ch-bar"></div><div class="ch-form"></div><div class="rapidi" aria-label="Proposte e messaggi rapidi"></div>` +
    `<div class="compose"><textarea id="fmTxt" placeholder="Scrivi a tutti…" rows="1" aria-label="Messaggio"></textarea><button type="button" data-a="invia"></button></div><p class="conta" role="status"></p></div></div>`;
  const chatBox = () => chatAperta && chatEl && chatEl.isConnected ? chatEl.querySelector(":scope>.chat") : null;
  const scorre = box => box.closest("#fmRegia") || document.scrollingElement; /* chi scorre: la pagina, o il pannello nell'app di Marco */
  const inFondo = box => { const S = scorre(box); return S.scrollHeight - S.scrollTop - S.clientHeight < 80; };
  const msgEl = (box, mid) => box.querySelector("#m-" + (CSS.escape ? CSS.escape(mid) : mid));
  const testaDi = box => { const S = box.closest("#fmRegia"); return S ? S.querySelector(".fh") : document.querySelector("header"); };
  const haGuida = () => !!(window.FM_DISEGNI && FM_DISEGNI.guidaChat); /* con un disegni.js di prima la chat funziona lo stesso, senza «Come si usa» */
  /* una parte della pagina si riscrive solo se è cambiata; firma = che cosa la distingue (se manca, il suo HTML) */
  function parteChat(box, sel, html, firma) { const p = box.querySelector(sel), f = h32(firma === undefined ? html : firma); if (p.dataset.f === f) return false; p.dataset.f = f; p.innerHTML = html; return true; }
  /* quanto coprono testata e casella: serve per portare un messaggio in vista e per tenere la casella in fondo anche con pochi messaggi. Tutto in punti della
     pagina (offset…), che non cambiano da un browser all'altro quando il testo dell'app è ingrandito */
  function misureChat(box) { const S = box.closest("#fmRegia"), testa = testaDi(box), c = box.querySelector(".compose2"), z = parseFloat(document.body.style.zoom) || 1;
    const px = (e, k) => parseFloat(getComputedStyle(e)[k]) || 0, t = box.querySelector(".chat-t"), sopra = testa ? testa.offsetHeight : 0, sotto = px(c, "bottom");
    let y = 0, coda = 0; for (let e = box; e && e !== S; e = e.offsetParent) y += e.offsetTop; for (let e = box.parentElement; e && e !== S; e = e.parentElement) coda += px(e, "paddingBottom");
    const schermo = S ? S.clientHeight : document.documentElement.clientHeight / z, su = sopra + (getComputedStyle(t).position === "sticky" ? t.offsetHeight : 0) + 8, giu = c.offsetHeight + sotto + 8;
    Object.entries({ testa: sopra, su, sotto: giu, alta: schermo - y - sotto, fine: sotto - coda }).forEach(([k, v]) => box.style.setProperty("--ch-" + k, v + "px")); return schermo - su - giu; }
  /* il primo e l'ultimo messaggio sullo schermo all'ultimo controllo: così contano come letti anche quelli che scivolano via col dito tra un controllo e l'altro. Chi fa
     saltare la pagina lo azzera, perché quelli saltati non li ha visti nessuno; e se ce ne sono di nuovi salta di colpo: un passaggio animato li farebbe sembrare letti.
     saltoA = quando si è saltati a un messaggio: per tre secondi (il tempo che finisca una sincronizzazione) la pagina non si muove da sola */
  let inVista = null, saltoA = -1e4; const passo = () => nonLetti() || matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
  /* in fondo; ma se da «primo» (il primo messaggio nuovo) in poi non ci sta tutto, si parte da lui */
  function vaiGiu(box, primo, dolce) { const q = box.querySelectorAll(".thread>.msg"), ult = q[q.length - 1]; if (!ult) return; inVista = null;
    const come = dolce ? passo() : "auto", libero = misureChat(box), e = primo ? msgEl(box, primo.id) || q[0] : null;
    if (e && ult.offsetTop + ult.offsetHeight - e.offsetTop > libero) { const r = e.previousElementSibling; (r && r.classList.contains("nuovi") ? r : e).scrollIntoView({ block: "start", behavior: come }); }
    else { const S = scorre(box); S.scrollTo({ top: S.scrollHeight, behavior: come }); } }
  function vaiAlMsg(box, mid, subito) { let m = msgEl(box, mid); inVista = null; if (!m && !msgTutti) { msgTutti = true; uiMessaggi(chatEl); m = msgEl(box, mid); } if (!m) return;
    m.scrollIntoView({ block: "center", behavior: subito ? "auto" : passo() }); inVista = null; saltoA = performance.now(); m.classList.remove("trova"); void m.offsetWidth; m.classList.add("trova"); }
  /* che cosa si è letto: i messaggi tra la testata e la casella. Da qui anche il tasto coi nuovi che mancano (in basso «↓»; se sono più su, perché saltati, in alto «↑»:
     in fondo coprirebbe l'ultimo messaggio) e, senza nuovi, quello per tornare in fondo */
  function guardaLetti() { const box = chatBox(); if (!box || chatGuida) return;
    const q = box.querySelectorAll(".thread>.msg"), quanti = f => { let i = 0, n = q.length; while (i < n) { const m = (i + n) >> 1; if (f(q[m].getBoundingClientRect())) i = m + 1; else n = m; } return i; }; /* cercati a metà per volta: con migliaia di messaggi lo scorrimento resta leggero */
    const testa = Math.max(testaDi(box).getBoundingClientRect().bottom, box.querySelector(".chat-t").getBoundingClientRect().bottom) + 12, casella = box.querySelector(".compose2").getBoundingClientRect().top - 12;
    const su = quanti(r => r.bottom < testa), giu = quanti(r => r.top <= casella) - 1; let da = su, a = giu;
    if (giu >= su) { if (inVista) { const v = inVista.map(k => [].findIndex.call(q, e => e.dataset.mid === k)); if (v[0] >= 0) da = Math.min(da, v[0]); a = Math.max(a, v[1]); } if (!document.hidden) inVista = [q[su].dataset.mid, q[giu].dataset.mid]; }
    const nl = segnaLetti([].slice.call(q, da, a + 1).map(e => e.dataset.mid)), n = nl.length, primo = n ? msgEl(box, nl[0].id) : null, sopra = n && !(primo && primo.getBoundingClientRect().bottom >= testa), S = scorre(box), tasto = f => `<button type="button" data-a="giu">${f} ${n} ${n === 1 ? "nuovo" : "nuovi"}</button>`; box.dataset.fondo = inFondo(box) ? "1" : "";
    parteChat(box, ".ch-su", sopra ? tasto("↑") : ""); parteChat(box, ".ch-giu", sopra ? "" : n ? tasto("↓") : S.scrollHeight - S.scrollTop > 2 * S.clientHeight ? `<button type="button" data-a="giu" aria-label="Vai in fondo">↓</button>` : ""); }
  let guardaT = 0; document.addEventListener("scroll", () => { if (chatAperta && !guardaT) guardaT = setTimeout(() => { guardaT = 0; guardaLetti(); }, 120); }, { capture: true, passive: true });
  addEventListener("resize", () => { const box = chatBox(); if (!box) return; const giu = box.dataset.fondo === "1"; crescoCasella(box); misureChat(box); if (giu) vaiGiu(box); });
  /* la casella cresce col testo (il massimo sta nello stile); troppo lungo: lo dice e non invia, senza tagliare niente */
  function crescoCasella(box) { const ta = box.querySelector("#fmTxt"), manca = LUNGO - ta.value.trim().length; if (ta.offsetParent) { const c = ta.parentElement.style; c.minHeight = ta.parentElement.offsetHeight + "px"; ta.style.height = ""; if (ta.value) ta.style.height = ta.scrollHeight + 2 + "px"; c.minHeight = ""; } /* la riga resta alta uguale mentre si misura: la pagina non si accorcia e non scorre */
    parteChat(box, ".conta", manca < 0 ? `<b>${-manca} ${manca === -1 ? "carattere" : "caratteri"} di troppo:</b> accorcia, o dividi in due messaggi` : manca <= 200 ? `${manca === 1 ? "Resta 1 carattere" : "Restano " + manca + " caratteri"}` : ""); box.querySelector('[data-a="invia"]').disabled = manca < 0; }
  const leggiForm = box => { const q = box.querySelector("#fmPq"), d = box.querySelector("#fmPd"), dom = box.querySelector("#fmSq"); if (q) formV.q = q.value; if (d) formV.d = d.value; if (dom) formV.dom = dom.value; box.querySelectorAll("[data-so]").forEach(x => { formV.o[+x.dataset.so] = x.value; }); };

  function uiMessaggi(el) {
    stile(); el.classList.add("fm"); el.oninput = null;
    let box = el.querySelector(":scope>.chat"); const apre = !box || !chatAperta || chatEl !== el; chatAperta = true; chatEl = el;
    if (!box) { el.innerHTML = OSSATURA; box = el.firstElementChild; box.onclick = toccoChat; box.oninput = box.onchange = scrivoChat;
      box.querySelector("#fmTxt").onkeydown = e => { if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) box.querySelector('[data-a="invia"]').click(); }; }
    const me = io(), lista = messaggi(), fis = fissatoDi(), chi = membriChat(), ta = box.querySelector("#fmTxt"), nl = daLeggere(lista);
    /* chi sta leggendo messaggi vecchi resta dov'è quando ne arriva uno nuovo; si scende se si era già in fondo o dopo un proprio invio */
    const mioInvio = chatGiu, giu = mioInvio || (!apre && performance.now() - saltoA > 3000 && inFondo(box)); chatGiu = false;
    /* arrivati adesso: dopo l'ultimo che si vede, o l'ultimo prima di lui se è stato eliminato (quelli saltati, più su, restano dove sono); se la pagina si è appena mossa e non è stata
       ancora guardata, dopo l'ultimo della pagina */
    const inPagina = [].map.call(box.querySelectorAll(".thread>.msg"), e => e.dataset.mid), fin = inVista ? inPagina.indexOf(inVista[1]) : -1, gia = fin < 0 ? inPagina : inPagina.slice(0, fin + 1);
    const appena = apre || mioInvio ? [] : daLeggere(lista.slice(1 + lista.findLastIndex(m => gia.includes(m.id))));
    if (apre) { const c = OGG(bozze().mod); inVista = null; inModifica = typeof c.id === "string" && typeof c.x === "string" ? c.id : null; ta.value = inModifica ? c.x : bozza(); rispostaA = !inModifica && bozze().ris || null; daMid = ""; }
    if (apre || mioInvio || (giu && appena.length > 3)) nuoviDa = nl.length ? nl[0].id : ""; /* più di tre insieme: l'app era in secondo piano, o senza rete */
    if (azioniDi && !lista.some(m => m.id === azioniDi)) azioniDi = null;
    if (inModifica && !modificabile(lista.find(m => m.id === inModifica))) { const x = [bozza(), ta.value].filter(Boolean).join("\n"); inModifica = null; correzione(); rispostaA = bozze().ris || null; ta.value = x; bozza(x); } /* eliminato da un altro mio dispositivo: il testo resta come messaggio nuovo, dopo la bozza che c'era già */
    if (rispostaA && !lista.some(m => m.id === rispostaA)) rispostaA = null;
    const rm = rispostaA && lista.find(m => m.id === rispostaA), cm = inModifica && lista.find(m => m.id === inModifica);
    const evs = eventi(), ridire = daRidire(), nomi = ks => ks.map(c => c === me ? "tu" : nome(c)).join(", "), emo = x => TIPI_CAL[tipoDi(x)].split(" ")[0];
    if (decidiDi && !lista.some(m => m.id === decidiDi && m.sd && !decisoDi(m.id))) decidiDi = null;
    /* riquadro di una proposta o di un sondaggio; riga = una riga sola (cena passata, sondaggio chiuso da un giorno o scaduto: la chat resta corta) */
    const interno = m => {
      if (m.ev) { const x = evs.find(e => e.id === m.ev); if (!x) return { riga: "🗓️ Proposta ritirata" };
        const r = risposteCena(x.id), con = st => chi.filter(c => r[c] && r[c].s === st), d = new Date(x.q);
        if (d.getTime() + 3 * 3600000 < Date.now()) return { riga: `${emo(x)} ${esc(titoloEv(x))} di ${GIORNI[d.getDay()]} ${d.getDate()} ${MESI3[d.getMonth()]} · ${con("si").length === 1 ? "c'era 1 persona" : "c'erano in " + con("si").length}` };
        const mia = r[me] || {}, ri = ridire.get(x.id), manca = chi.filter(c => !(r[c] && r[c].s)), dec = !!fis && fis.id === m.id;
        return { html: `<span class="pr-t">${emo(x)} ${esc(titoloEv(x))}${dec ? ` <em>📌 deciso</em>` : ""}</span><span class="pr-q">${quandoTxt(x.q)}${x.d ? " · " + esc(x.d) : ""}</span>` +
          (ri ? `<span class="pr-r manca">✏️ L'invito è cambiato: ${ri[1]}. Tocca di nuovo la tua risposta.</span>` : "") +
          `<span class="ev-s">${["si", "forse", "no"].map(st => `<button type="button" class="${mia.s === st && !ri ? "on" : ""}" data-rs="${st}" data-c="${esc(x.id)}">${{ si: "✓ Ci sono", forse: "? Forse", no: "✗ No" }[st]}</button>`).join("")}</span>` +
          ["si", "forse", "no"].map(st => { const q = con(st); return q.length ? `<span class="pr-r">${{ si: "✓ Ci sono", forse: "? Forse", no: "✗ Non riesce" }[st]}: ${esc(nomi(q))}</span>` : ""; }).join("") +
          (manca.length ? `<span class="pr-r manca">⏳ ${manca.length === 1 ? "Manca" : "Mancano"}: ${esc(nomi(manca))}</span>` : `<span class="pr-r">Hanno risposto tutti</span>`) +
          (dec ? "" : `<button type="button" class="pr-d" data-deciso="${esc(m.id)}">📌 Deciso: metti in alto</button>`) }; }
      if (m.sd) { const v = votiDi(m.id), dec = decisoDi(m.id), con = i => chi.filter(c => v[c] === i), tot = chi.filter(c => v[c] !== undefined).length;
        if (dec && Date.now() - dec.t > 864e5) return { riga: `📊 ${esc(m.sd.q)} → ✓ ${esc(m.sd.o[dec.i] || "")}` };
        if (!dec && scaduto(m)) return { riga: `📊 ${esc(m.sd.q)} · chiuso senza decisione` };
        const scegli = decidiDi === m.id, manca = chi.filter(c => v[c] === undefined);
        return { html: `<span class="pr-t">📊 ${esc(m.sd.q)}${dec ? ` <em>✓ deciso</em>` : ""}</span>` + (scegli ? `<span class="pr-q">Tocca la risposta che vale per tutti:</span>` : "") +
          m.sd.o.map((o, i) => { const q = con(i), vince = !!dec && dec.i === i;
            return `<button type="button" class="sd-o${v[me] === i ? " on" : ""}${vince ? " vince" : ""}" ${dec ? "disabled" : scegli ? `data-decopz="${i}"` : `data-voto="${i}"`} data-m="${esc(m.id)}" style="--p:${tot ? Math.round(q.length / tot * 100) : 0}%"><span>${vince ? "✓ " : ""}${esc(o)}</span><em>${q.length || ""}</em></button>` + (q.length ? `<span class="pr-r">${esc(nomi(q))}</span>` : ""); }).join("") +
          (dec ? `<button type="button" class="pr-d" data-riapri="${esc(m.id)}">Riapri il sondaggio</button>`
            : (manca.length ? `<span class="pr-r manca">⏳ ${manca.length === 1 ? "Manca" : "Mancano"}: ${esc(nomi(manca))}</span>` : `<span class="pr-r">Hanno votato tutti</span>`) + `<button type="button" class="pr-d" data-deciso="${esc(m.id)}">${scegli ? "Annulla" : "📌 Deciso…"}</button>`) }; }
      return null; };
    const bolla = (m, c, capo) => { const mio_ = m.da === me, rz = reazioniDi(m.id), cit = m.r ? lista.find(x => x.id === m.r) : null, tipi = [...new Set(rz.map(x => x.e))], sel = azioniDi === m.id ? " sel" : "";
      const rzH = rz.length ? `<span class="rz" title="${esc(rz.map(x => nome(x.da) + " " + x.e).join(", "))}">${tipi.map(e => e + (rz.filter(x => x.e === e).length > 1 ? rz.filter(x => x.e === e).length : "")).join(" ")}</span>` : "", con = rz.length ? " conrz" : "";
      const ora_ = (m.ed ? "modificato " : "") + scrittoAlle(m) + oraMsg(m.t) + (mio_ ? " " + spunte(m) : "");
      if (c && c.riga) return `<div class="msg riga${sel}" data-mid="${esc(m.id)}" id="m-${esc(m.id)}">${c.riga}</div>`;
      if (c) return `<div class="msg carta${sel}${con}" data-mid="${esc(m.id)}" id="m-${esc(m.id)}"><i>${ora_}</i><b>${mio_ ? (m.ev ? "Proponi tu" : "Chiedi tu") : esc(nome(m.da)) + (m.ev ? " propone" : " chiede")}</b>${c.html}${rzH}</div>`;
      return `<div class="msg${mio_ ? " me" : " p-" + m.da}${capo ? " capo" : ""}${sel}${con}" data-mid="${esc(m.id)}" id="m-${esc(m.id)}"${capo && !mio_ ? ` data-i="${esc(iniziale(m.da))}"` : ""}>` +
        (capo && !mio_ ? `<b>${esc(nome(m.da))}</b>` : "") +
        (m.r ? `<span class="cit" data-vai="${esc(m.r)}">↩ ${cit ? esc(nome(cit.da)) + ": " + esc(corto(cit.x, 70)) : "messaggio eliminato"}</span>` : "") +
        (chiamataDi(m) ? `<span class="ch-ca" aria-label="Chiamata a tutti">🔔 </span>` : "") + conLink(m.x) + `<i>${ora_}</i>` + rzH + `</div>`; };
    const azioni = m => { const mio_ = m.da === me, rz = reazioniDi(m.id), mia = (rz.find(x => x.da === me) || {}).e, altri = chi.filter(c => c !== me), letto = altri.filter(c => (((tutti[c] || {}).lett || {})[CHAT] || 0) >= m.t), non = altri.filter(c => !letto.includes(c));
      const chiRz = REAZ.map(e => { const q = rz.filter(x => x.e === e).map(x => x.da); return q.length ? e + " " + esc(nomi(q)) : ""; }).filter(Boolean).join(" · ");
      const chiL = !mio_ || !altri.length ? "" : inAttesa()[m.id] ? "🕓 Non è ancora partito" : (letto.length ? "✓✓ Letto da " + esc(nomi(letto)) : "") + (letto.length && non.length ? "<br>" : "") + (non.length ? "Non ancora: " + esc(nomi(non)) : "");
      return `<div class="azz${mio_ ? " me" : ""}" role="toolbar" aria-label="Azioni sul messaggio"><div class="az-r">${REAZ.map(e => `<button type="button" data-rz="${e}" aria-label="Reazione ${e}" aria-pressed="${mia === e}">${e}</button>`).join("")}</div>` +
        `<div class="az-b"><button type="button" data-a="rispondi">↩︎ Rispondi</button><button type="button" data-a="fissa">${fis && fis.id === m.id ? "📍 Togli dall'alto" : "📌 In alto"}</button>` +
        (mio_ ? (m.ev || m.sd || m.ch ? "" : `<button type="button" data-a="modifica">✏️ Modifica</button>`) + `<button type="button" data-a="elimina">🗑 Elimina</button>` : "") + `</div>${chiRz ? `<p>${chiRz}</p>` : ""}${chiL ? `<p>${chiL}</p>` : ""}</div>`; };
    /* l'elenco: gli ultimi 150, o di più se i nuovi sono di più, e il punto di partenza resta fermo finché la chat è aperta (uno più vecchio arrivato in ritardo sotto i 150 si vede) */
    const iNuovi = nuoviDa ? lista.findIndex(m => m.id === nuoviDa) : -1, da = msgTutti ? 0 : Math.min(...[Math.max(0, lista.length - MOSTRA_MSG), daMid ? lista.findIndex(m => m.id === daMid) : -1, iNuovi].filter(i => i >= 0)); daMid = lista.length ? lista[da].id : "";
    let corpo = da ? `<button type="button" class="pr-d" data-a="precedenti">${da === 1 ? "Mostra il messaggio precedente" : "Mostra i " + da + " messaggi precedenti"}</button>` : "", gg = "", chiPrima = "";
    lista.slice(da).forEach((m, i) => { const g = giornoSep(m.t), c = interno(m); if (g !== gg) { gg = g; chiPrima = ""; corpo += `<div class="giorno"><span>${esc(g)}</span></div>`; }
      if (i + da === iNuovi) { chiPrima = ""; corpo += `<div class="nuovi"><span>Nuovi messaggi</span></div>`; }
      corpo += bolla(m, c, !c && chiPrima !== m.da); chiPrima = c ? "" : m.da; if (azioniDi === m.id) corpo += azioni(m); });
    const fisTesto = f => { const d = f.sd && decisoDi(f.id), x = f.ev && evs.find(e => e.id === f.ev);
      return d ? `<b>Deciso:</b> ${esc(f.sd.o[d.i] || "")} · ${esc(corto(f.sd.q, 50))}` : x ? `<b>Deciso:</b> ${emo(x)} ${esc(titoloEv(x))} · ${quandoTxt(x.q)}${x.d ? " · " + esc(x.d) : ""}` : `<b>${esc(nome(f.da))}:</b> ${esc(corto(f.sd ? "📊 " + f.sd.q : f.x, 90))}`; };
    /* al posto della casella, il modulo per proporre una cena o una festa, o per fare una domanda con le risposte già pronte */
    const formHtml = formApri === "prop" ? `<div class="card prform"><p class="q" style="margin:0">Proponi a tutta la famiglia</p><div class="ev-s" style="grid-template-columns:1fr 1fr">${["cena", "festa"].map(k => `<button type="button" class="${formV.k === k ? "on" : ""}" data-fk="${k}">${TIPI_CAL[k]}</button>`).join("")}</div>` +
        `<input type="datetime-local" id="fmPq" value="${esc(formV.q || sabato20())}" aria-label="Giorno e ora"><input id="fmPd" placeholder="Dove (facoltativo)" maxlength="80" value="${esc(formV.d)}"><div class="pr-b"><button type="button" data-a="proponi">Proponi</button><button type="button" class="alt" data-a="formChiudi">Annulla</button></div></div>`
      : formApri === "sond" ? `<div class="card prform"><p class="q" style="margin:0">Una domanda per tutti</p><input id="fmSq" placeholder="Es. Sabato o domenica?" maxlength="120" value="${esc(formV.dom)}">` +
        formV.o.map((o, i) => `<input data-so="${i}" placeholder="${["Prima risposta", "Seconda risposta", "Terza (facoltativa)", "Quarta (facoltativa)"][i]}" maxlength="40" value="${esc(o)}">`).join("") + `<div class="pr-b"><button type="button" data-a="chiedi">Chiedi</button><button type="button" class="alt" data-a="formChiudi">Annulla</button></div></div>`
      : formApri === "chiama" ? (() => { const sente = chiSuona().filter(([c, n]) => c !== me && n).map(([c]) => c), altri = chi.filter(c => c !== me && !sente.includes(c)); /* 🔔 una frase pronta per tutti: chi ha gli avvisi attivi la sente subito */
        return `<div class="card prform"><p class="q" style="margin:0">Chiama tutti</p><div class="ev-s ch-fr">${CHIAMATE.map((t, i) => `<button type="button" class="${formV.ch === i ? "on" : ""}" data-fch="${i}" aria-pressed="${formV.ch === i}">${esc(t)}</button>`).join("")}</div>` +
          `<p class="mut" role="status">${STATO.fase === "errore" ? (STATO.err === "manca la rete" ? "Parte quando torna la rete, con l'app aperta" : "Adesso non può partire") + ": per ora non la sente nessuno." : sente.length ? "La sent" + (sente.length > 1 ? "ono" : "e") + " subito: " + esc(nomi(sente)) + "." + (altri.length ? " Gli altri la trovano aprendo l'app." : "") : "Nessun altro ha ancora gli avvisi attivi: chi apre l'app la trova."}</p>` +
          `<div class="pr-b"><button type="button" data-a="chiama">🔔 Chiama</button><button type="button" class="alt" data-a="formChiudi">Annulla</button></div></div>`; })() : "";
    const rete = STATO.fase === "errore" ? (STATO.err === "manca la rete" ? "🕓 Manca la rete: quando torna, apri l'app e parte" : "⚠️ " + esc(STATO.err) + ": quello che scrivi resta qui" + (!/^(chiave GitHub non valida|spazio di famiglia non trovato)$/.test(STATO.err) ? " e riparte da solo" : me === "r" ? ". Si sistema in ☰ → Collegamenti" : ". Chiedi a " + esc(nome("r")) + " un link nuovo")) : STATO.fase === "scollegato" ? "Questo telefono non è collegato alla famiglia" : "";
    const barra = rm ? `<div class="cbar"><span>↩ <b>${esc(nome(rm.da))}:</b> ${esc(corto(rm.x, 60))}</span><button type="button" data-a="annulla" aria-label="Annulla la risposta">✕</button></div>` : inModifica ? `<div class="cbar"><span>✏️ <b>Modifica:</b> ${esc(corto(cm.x, 60))}</span><button type="button" data-a="annulla" aria-label="Annulla la modifica">✕</button></div>`
      : formApri ? "" : campanaPossibile() && !campanaAccesa() && !jget(K("noCampana"), 0) ? `<div class="cbar ch-inv"><span role="status">${esitoPallino ? "⚠️ " + esc(esitoPallino) : "🔔 Avvisi e numero sull'icona"}</span><button type="button" data-a="pallino">Attiva</button><button type="button" data-a="noCampana" aria-label="Non proporlo più">✕</button></div>` /* 🔔 il campanello c'è, ma questo telefono non lo riceve */
      : lista.length && !jget(K("msgToccato"), 0) ? `<p class="mhint">👆 Tocca un messaggio per rispondere o mettere ❤️</p>` : "";
    /* i colori e le foto di chi scrive, una volta sola per tutta la pagina */
    const foto = CODICI.map(c => [c, fotoDi(c)]), colori = foto.map(([c, f]) => { const L = leggibili(COLORI[c]); return `.fm .p-${c}{--pc:${COLORI[c]};--pp:${L.p};--pt:${L.t};--ps:${L.ts}}` + (f ? `.fm .msg.p-${c}.capo:not(.me)::before,.fm .ch-chi .p-${c}{content:"";background-image:url("${f}")}` : ""); }).join(""), altri = chi.filter(c => c !== me);
    const alto = chatGuida ? null : fis; ["conform", "corregge", "conguida", "fissa"].forEach((k, i) => box.classList.toggle(k, [!!formApri, !!inModifica, chatGuida, !!alto][i]));
    const cambiato = [parteChat(box, ".ch-col", colori, foto.map(([c, f]) => c + f.length + f.slice(-32)).join()),
      parteChat(box, ".ch-tel", (typeof DecompressionStream === "undefined" ? statoHtml() : "") + telefonoHtml()),
      parteChat(box, ".chat-h", alto ? "" : altri.length ? `<b class="ch-a" aria-hidden="true">A tutti</b><div class="ch-chi" role="img" aria-label="Scrivi a tutti: ${esc(altri.map(nome).join(", "))}">${altri.map(c => `<span class="fm-av p-${c}">${fotoDi(c) ? "" : esc(iniziale(c))}</span>`).join("")}</div>` : "Per ora ci sei solo tu"), parteChat(box, ".ch-usa", !haGuida() ? "" : chatGuida ? `<b aria-hidden="true">‹</b><span>Torna ai messaggi</span>` : `<b aria-hidden="true">?</b><span>Come si usa</span>`),
      parteChat(box, ".ch-fis", alto ? `<div class="fisso" data-vai="${esc(alto.id)}">📌<span>${fisTesto(alto)}</span><button type="button" data-a="sfissa" aria-label="Togli dall'alto">✕</button></div>` : ""),
      parteChat(box, ".thread", corpo || `<div class="card ch-vuota"><i aria-hidden="true">💬</i><b>Ancora nessun messaggio</b>Scrivi tu il primo: lo leggono tutti.</div>`),
      parteChat(box, ".ch-rete", rete && `<p>${rete}</p>`), parteChat(box, ".ch-bar", barra), parteChat(box, ".ch-form", formHtml, formApri === "chiama" ? formHtml : formApri ? formApri + formV.k : ""),
      parteChat(box, ".rapidi", `<button type="button" class="pr" data-a="formProp">🍝 Proponi</button><button type="button" class="pr" data-a="formSond">📊 Sondaggio</button>${campanello() ? `<button type="button" class="pr" data-a="formChiama">🔔 Chiama tutti</button>` : ""}${rapidi().map(t => `<button type="button" data-rapido="${esc(t)}">${esc(t)}</button>`).join("")}`)].some(Boolean);
    const gd = box.querySelector(".ch-guida"); /* si apre solo dal «?»; resta com'è finché si vede: ha i suoi passi */
    if (chatGuida && !gd.firstChild) FM_DISEGNI.guidaChat(gd, true); else if (!chatGuida && gd.firstChild) gd.innerHTML = ""; gd.classList.toggle("card", chatGuida);
    const bt = box.querySelector('[data-a="invia"]'), sg = inModifica ? "✓" : "➤"; if (bt.textContent !== sg) { bt.textContent = sg; bt.setAttribute("aria-label", inModifica ? "Salva la modifica" : "Invia"); }
    crescoCasella(box); misureChat(box);
    /* chat appena aperta: si guarda subito se è arrivato qualcosa (26/12/2026: nelle app personali l'ultimo messaggio compariva al controllo a tempo, anche
       venti secondi dopo). Con lo stesso controllo parte il segno di quello che si è appena letto: una scrittura sola. Non quando la pagina si rifà
       perché una sincronizzazione è appena finita (sarebbe un controllo dietro l'altro) */
    const guarda = apre && !inAvviso, mira = lista.some(m => m.id === chatMira) ? chatMira : "";
    if (apre) requestAnimationFrame(() => { if (chatBox() !== box) return; if (mira) vaiAlMsg(box, mira, true); else vaiGiu(box, nl[0]); guardaLetti(); if (guarda) { clearTimeout(lettiT); lettiT = 0; lettiVia = true; sync(); } }); /* dopo che l'app ha riportato la pagina in cima */
    else { if (giu && cambiato && !azioniDi && !chatGuida) vaiGiu(box, appena[0]); guardaLetti(); }
    /* poi ogni 20 secondi, finché la pagina la mostra */
    if (!pollChat) pollChat = setInterval(() => { if (!chatBox()) { clearInterval(pollChat); pollChat = 0; return; } if (!document.hidden) sync(); }, 20000);
  }
  function scrivoChat(e) { if (!chatAperta) return; /* cambiando pagina la casella che sparisce manda ancora un «change»: la bozza è già a posto */ const box = e.currentTarget; if (e.target.id === "fmTxt") { const c = box.querySelector(".compose2"), alta = c.offsetHeight, giu = inFondo(box); if (inModifica) correzione(e.target.value); else bozza(e.target.value);
    crescoCasella(box); if (c.offsetHeight !== alta) { misureChat(box); if (giu) vaiGiu(box); } } else if (e.target.closest(".prform")) leggiForm(box); }
  function toccoChat(e) {
    const box = e.currentTarget, el = chatEl, ta = box.querySelector("#fmTxt"), me = io(), lista = messaggi(), a = e.target.closest("[data-a]"), ridisegna = () => uiMessaggi(el);
    if (e.target.closest(".ch-guida")) return; /* il disegno ha i suoi tocchi */
    const v = !a && e.target.closest("[data-vai]"); if (v) { vaiAlMsg(box, v.dataset.vai); return; }
    if (a && a.dataset.a === "precedenti") { const S = scorre(box), y = S.scrollHeight - S.scrollTop; msgTutti = true; inVista = null; ridisegna(); S.scrollTop = S.scrollHeight - y; inVista = null; return; } /* quello che si stava leggendo resta fermo */
    const rz = e.target.closest("[data-rz]"); if (rz && azioniDi) { reagisci(azioniDi, rz.dataset.rz); azioniDi = null; ridisegna(); return; }
    const rs = e.target.closest("[data-rs]"); if (rs) { rispondiCena(rs.dataset.c, rs.dataset.rs, (OGG(mio.rsvp)[rs.dataset.c] || {}).p || ""); ridisegna(); return; }
    const vo = e.target.closest("[data-voto]"); if (vo) { vota(vo.dataset.m, +vo.dataset.voto); ridisegna(); return; }
    const dz = e.target.closest("[data-decopz]"); if (dz) { decidi(dz.dataset.m, +dz.dataset.decopz); decidiDi = null; ridisegna(); return; }
    const ri = e.target.closest("[data-riapri]"); if (ri) { decidi(ri.dataset.riapri, -1); ridisegna(); return; }
    const de = e.target.closest("[data-deciso]"); if (de) { const m = lista.find(x => x.id === de.dataset.deciso); if (m && m.sd) decidiDi = decidiDi === m.id ? null : m.id; else if (m) fissa(m.id); ridisegna(); return; }
    /* il secondo tocco di un doppio tocco quando la parte bassa è appena cambiata: sotto il dito (detail: un dito, non la tastiera), nello stesso punto, adesso c'è un altro tasto, e potrebbe chiamare tutti */
    const cambia = () => { apertoA = [Date.now(), e.clientX, e.clientY]; }, frase = () => { const b = box.querySelector(`[data-fch="${formV.ch}"]`); if (b) b.focus({ preventScroll: true }); };
    if (e.detail && Date.now() - apertoA[0] < 700 && Math.hypot(e.clientX - apertoA[1], e.clientY - apertoA[2]) < 40 && e.target.closest(".compose2")) return;
    const fk = e.target.closest("[data-fk]"); if (fk) { leggiForm(box); formV.k = fk.dataset.fk; ridisegna(); return; }
    const fch = e.target.closest("[data-fch]"); if (fch) { formV.ch = +fch.dataset.fch; ridisegna(); frase(); return; }
    if (Date.now() - inviatoA < 700 && e.target.closest(".rapidi")) return; /* il secondo tocco di un doppio tocco su «Invia» (la casella si è spostata) */
    const rp = e.target.closest("[data-rapido]"); if (rp) { ta.value = (ta.value.trim() ? ta.value.trim() + " " : "") + rp.dataset.rapido; bozza(ta.value); ridisegna(); return; }
    if (!a && e.target.closest("a.lnk")) return; /* un indirizzo nel messaggio: si apre, senza far comparire le azioni */
    if (!a) { const b = e.target.closest(".msg[data-mid]"); if (!b) return; azioniDi = azioniDi === b.dataset.mid ? null : b.dataset.mid; if (azioniDi) jset(K("msgToccato"), 1); ridisegna(); const z = box.querySelector(".azz"); if (z) z.scrollIntoView({ block: "nearest" }); return; }
    /* finita la correzione torna la bozza di prima, con la sua citazione; lascia: prima di abbandonarne una a metà lo chiede */
    const fine = () => { if (!inModifica) return; inModifica = null; correzione(); ta.value = bozza(); rispostaA = bozze().ris || null; };
    const lascia = () => { const m = inModifica && lista.find(y => y.id === inModifica), t = ta.value.trim(); return !m || !t || t === m.x || confirm("Stai correggendo un altro messaggio: vuoi lasciar perdere quella correzione?"); };
    const x = a.dataset.a, scrivi = () => { ridisegna(); ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length); };
    if (x === "usa") { chatGuida = !chatGuida; azioniDi = null; ridisegna(); if (chatGuida) scorre(box).scrollTop = 0; else { vaiGiu(box, daLeggere()[0]); guardaLetti(); } return; }
    if (x === "giu") { const nl = daLeggere(); if (nl.length) { nuoviDa = nl[0].id; ridisegna(); } vaiGiu(box, nl[0], true); return; }
    if (x === "formProp" || x === "formSond" || x === "formChiama") { formApri = { formProp: "prop", formSond: "sond", formChiama: "chiama" }[x]; azioniDi = null; cambia(); ridisegna(); if (x === "formChiama") frase(); return; }
    if (x === "chiama") { chatGiu = true; inviatoA = Date.now(); /* il secondo tocco di un doppio tocco non manda altro */ chiamaTutti(formV.ch); formApri = null; formV.ch = 0; chatGiu = true; cambia(); ridisegna(); return; }
    if (x === "formChiudi") { formApri = null; cambia(); ridisegna(); return; }
    if (x === "proponi") { leggiForm(box); const q = box.querySelector("#fmPq").value; if (!q || isNaN(new Date(q))) return alert("Manca il giorno"); if (new Date(q).getTime() < Date.now() && !confirm("Il giorno scelto è già passato. Proporlo lo stesso?")) return;
      chatGiu = true; proponi({ k: formV.k, q, d: formV.d }); formApri = null; formV.q = formV.d = ""; chatGiu = true; cambia(); ridisegna(); return; }
    if (x === "chiedi") { leggiForm(box); chatGiu = true; if (!sondaggio(formV.dom, formV.o)) { chatGiu = false; return alert("Servono la domanda e almeno due risposte diverse"); } formApri = null; formV.dom = ""; formV.o = ["", "", "", ""]; chatGiu = true; cambia(); ridisegna(); return; }
    if (x === "rispondi") { if (!lascia()) return; fine(); rispostaA = azioniDi; bozza(ta.value); azioniDi = null; scrivi(); return; }
    if (x === "fissa") { const f = fissatoDi(); fissa(f && f.id === azioniDi ? "" : azioniDi); azioniDi = null; ridisegna(); return; }
    if (x === "sfissa") { fissa(""); ridisegna(); return; }
    if (x === "pallino") { tastoPallino(a).then(() => { if (chatBox() === box) ridisegna(); }); return; }
    if (x === "noCampana") { jset(K("noCampana"), 1); ridisegna(); return; }
    if (x === "modifica") { const m = lista.find(y => y.id === azioniDi); if (!m) return; if (m.id !== inModifica) { if (!lascia()) return; fine(); rispostaA = null; inModifica = m.id; ta.value = m.x; } azioniDi = null; scrivi(); return; }
    if (x === "elimina") { const id_ = azioniDi, m = lista.find(y => y.id === id_), ev = m && m.ev && eventi().find(y => y.id === m.ev && y.da === me);
      if (id_ && confirm(ev ? "Eliminare la proposta? Si toglie anche dal calendario, per tutti." : m && m.sd ? "Eliminare il sondaggio? Sparisce anche dai telefoni degli altri." : "Eliminare questo messaggio? Sparisce anche dai telefoni degli altri.")) { if (ev) annullaCena(ev.id); eliminaMsg(id_); azioniDi = null; ridisegna(); } return; }
    if (x === "annulla") { if (inModifica) fine(); else { rispostaA = null; bozza(ta.value); } ridisegna(); return; }
    if (x === "invia") { const t = ta.value, n = t.trim().length; if (!n || n > LUNGO) return;
      if (inModifica) { modificaMsg(inModifica, t); fine(); }
      else { const ra = rispostaA; rispostaA = null; bozza(""); ta.value = ""; chatGiu = true; inviatoA = Date.now(); invia(t, ra); chatGiu = true; } /* la casella si svuota prima: invia() ridisegna già la chat */
      ridisegna(); }
  }
  /* le app non ridisegnano la pagina mentre si scrive o con un modulo aperto: la chat aperta si aggiorna da qui. Anche con «Chiama tutti», dove non c'è niente di scritto da perdere e chi la sente cambia, se va o torna la rete */
  window.addEventListener("fm-sync", () => { try { const box = chatBox(), a = document.activeElement; if (box && (formApri === "chiama" || a && a.id === "fmTxt" && box.contains(a))) uiMessaggi(chatEl); } catch (e) {} });
  /* scelta delle persone (calendario): «👪 Tutti» è acceso in partenza e i nomi sono spenti. Toccare un nome spegne «Tutti» e accende
     quel nome (così «tocco Anna» vuol dire sempre «invito Anna»); una riga sotto dice a parole chi lo vedrà */
  const frasePersone = ns => ns.length ? "Lo vedete tu" + (ns.length > 1 ? ", " + ns.slice(0, -1).join(", ") : "") + " e " + ns[ns.length - 1] + "." : "Lo vedi solo tu.";
  function diceChi(box) { const p = box.parentNode && box.parentNode.querySelector(`.pers-dice[data-di="${box.dataset.gruppo}"]`); if (!p) return;
    const scelti = [...box.querySelectorAll('[data-pers][aria-pressed="true"]')].map(x => x.textContent);
    p.textContent = box.querySelector("[data-tutti]").getAttribute("aria-pressed") === "true" ? "Lo vede tutta la famiglia." : frasePersone(scelti); }
  function scegliPersone(g, sel, conTutti) {
    const altri = CODICI.filter(c => c !== io()), tuttiSel = sel === "tutti", scelti = Array.isArray(sel) ? sel.filter(c => altri.includes(c)) : [];
    return `<div class="persone" data-gruppo="${g}"><button type="button" class="pers" data-tutti="1" aria-pressed="${tuttiSel}">👪 Tutti</button>` +
      altri.map(c => `<button type="button" class="pers" data-pers="${c}" aria-pressed="${!tuttiSel && scelti.includes(c)}">${esc(nome(c))}</button>`).join("") + `</div>` +
      `<p class="mut pers-dice" data-di="${g}" role="status" style="font-size:13px;margin:5px 2px 0">${tuttiSel ? "Lo vede tutta la famiglia." : esc(frasePersone(scelti.map(nome)))}</p>`;
  }
  function premiPersona(e) {
    const b = e.target.closest(".persone button"); if (!b) return false; const box = b.closest(".persone"), on = b.getAttribute("aria-pressed") !== "true", T = box.querySelector("[data-tutti]"), ps = [...box.querySelectorAll("[data-pers]")];
    if (b.dataset.tutti) { T.setAttribute("aria-pressed", on); ps.forEach(x => x.setAttribute("aria-pressed", "false")); }
    else { T.setAttribute("aria-pressed", "false"); b.setAttribute("aria-pressed", on);
      if (ps.length > 1 && ps.every(x => x.getAttribute("aria-pressed") === "true")) { T.setAttribute("aria-pressed", "true"); ps.forEach(x => x.setAttribute("aria-pressed", "false")); } } /* scelti tutti a uno a uno: è «Tutti» */
    diceChi(box); return true;
  }
  const personeScelte = (el, g) => [...el.querySelectorAll(`.persone[data-gruppo="${g}"] [data-pers][aria-pressed="true"]`)].map(x => x.dataset.pers);


  const STATI = { nuova: "nuova", approvata: "approvata", costruzione: "in costruzione", pubblicata: "pubblicata", rifiutata: "rifiutata" };
  const risDi = rid => { const src = io() === "r" ? mio : tutti.r; return (src && src.ris && src.ris[rid]) || null; };
  function richieste() {
    const out = []; for (const [da, d] of Object.entries(tutto())) if (da !== "r") (d.rq || []).forEach(x => out.push(Object.assign({}, x, { da, ris: risDi(x.id) })));
    return out.sort((x, y) => y.t - x.t);
  }
  /* risposte (o cambi di stato) di Marco alle mie idee arrivate dopo l'ultima volta che ho aperto «Le mie idee» */
  function risposteNuove() { let v = 0; try { v = +localStorage.getItem(K("idee-viste")) || 0; } catch (e) {} return richieste().filter(r => r.da === io() && r.ris && (r.ris.t || 0) > v).length; }
  const tagStato = r => { const s = r ? r.s : "nuova"; return `<span class="tag ${s === "pubblicata" ? "ok" : s === "rifiutata" ? "ko" : s === "nuova" ? "" : "acc"}">${esc(STATI[s] || s)}</span>`; };
  function uiRichieste(el) { // ingresso: le proprie idee
    stile(); el.classList.add("fm");
    const mie = richieste().filter(r => r.da === io());
    try { localStorage.setItem(K("idee-viste"), String(Date.now())); } catch (e) {} /* aperte «Le mie idee»: le risposte di Marco sono lette */
    el.innerHTML = `<div class="card"><h3>Cosa vorresti in Family?</h3><p>Un'idea, una funzione, un problema da risolvere: arriva a Marco, che risponde e la costruisce.</p><textarea id="fmRq" maxlength="1500" placeholder="Vorrei che Family…"></textarea><button class="w" data-a="rq">Invia l'idea</button></div>` +
      `<h2>Le mie idee</h2><div class="card">${mie.length ? mie.map(r => `<div class="row"><div class="t">${esc(r.x)}<small>${ora(r.t)}</small>${r.ris && r.ris.r ? `<p style="margin:6px 0 0;white-space:pre-wrap;color:inherit;font-size:15px">💬 Marco: ${esc(r.ris.r)}</p>` : ""}</div>${tagStato(r.ris)}</div>`).join("") : `<p class="mut">Ancora nessuna idea inviata.</p>`}</div>`;
    el.onclick = e => { if (e.target.closest('[data-a="rq"]')) { richiesta(el.querySelector("#fmRq").value); uiRichieste(el); } };
  }

  /* ---------- cena di famiglia ---------- */
  const GIORNI = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"], MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  /* aiuti comuni per gli ampliamenti (i moduli tengono comunque una riserva propria, per i motori non ancora aggiornati) */
  const MESI3 = MESI.map(x => x.slice(0, 3));
  const iso = d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  const giornoLabel = s => { const d = new Date(s + "T00:00"), o = new Date(); o.setHours(0, 0, 0, 0); const n = Math.round((d - o) / 864e5); return (n === 0 ? "Oggi, " : n === 1 ? "Domani, " : "") + GIORNI[d.getDay()] + " " + d.getDate() + " " + MESI3[d.getMonth()]; };
  const quandoTxt = q => { const d = new Date(q); return isNaN(d) ? esc(q) : `${GIORNI[d.getDay()]} ${d.getDate()} ${MESI[d.getMonth()]}, ${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`; };
  const RS = { si: "✅ Ci sono", forse: "❔ Forse", no: "❌ Non posso" };
  const oraTxt = q => { const d = new Date(q); return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"); };
  /* per i riquadri di Oggi, larghi mezzo schermo: «oggi, 18:30», «domani, 18:30», «sab 9 gen, 18:30» */
  const giorniA = q => Math.round((new Date(q).setHours(0, 0, 0, 0) - new Date().setHours(0, 0, 0, 0)) / 864e5), dataBreve = d => GIORNI[d.getDay()].slice(0, 3) + " " + d.getDate() + " " + MESI3[d.getMonth()];
  const quandoBreve = q => { const d = new Date(q); if (isNaN(d)) return esc(q); const n = giorniA(d);
    return (n === 0 ? "oggi" : n === 1 ? "domani" : dataBreve(d)) + ", " + oraTxt(q); };
  const perTxt = x => { const p = perDi(x); return p === "tutti" ? "👪 tutti" : "👥 " + [x.da].concat(p).filter((c, i, a) => a.indexOf(c) === i).map(nome).join(", "); };
  let calMod = null; /* id dell'appuntamento che si sta modificando (17/12/2026): prima si poteva solo annullare e rifare, perdendo le risposte */
  let calMese = null, calGiorno = null, calPag = 0, calOk = ""; /* calOk: che giorno era quando il Calendario si è disegnato l'ultima volta */
  /* quello che si sta scrivendo in un appuntamento, su questo telefono (fino al 2/1/2027 bastava cambiare pagina, o toccare un giorno, e si perdeva): solo i campi toccati a mano, per quello nuovo e per
     ognuno di quelli che si stanno cambiando. Senza niente lo legge, con dei campi li aggiunge, con null lo butta via. g è il giorno in cui si è scritto: se da allora la data messa a mano è
     passata non serve più a niente e se ne va. Se era già passata mentre la si scriveva no: può essere uno sbaglio da correggere. da è la data che il modulo proponeva (il giorno toccato), e passa allo stesso modo (p: era già passata quando il modulo si è aperto, cioè scelta apposta): è di quello che si sta scrivendo, e resta anche riaprendo l'app, salvando un altro appuntamento o arrivando da una riga di Oggi. La cambia solo un giorno toccato nel mese */
  const bozzaCal = (o, k = calMod || "nuovo") => { const g = iso(new Date()), b = o === undefined ? bozze() : bozze(b => { const c = b.cal = OGG(b.cal); if (o) c[k] = Object.assign(OGG(c[k]), o, { g }); else delete c[k];
    Object.keys(c).forEach(j => { if (j !== "nuovo" && !mio.cene.some(x => x.id === j)) delete c[j]; }); }), c = OGG(OGG(b.cal)[k]), q = String(c.q || "").slice(0, 10);
    return q && c.g <= q && q < g ? bozzaCal(null, k) : c; };
  function schedaEvento(x, vecchio, ri) { /* ri: è cambiato dopo la mia risposta (daRidire) */
    const t = tipoDi(x), r = risposteCena(x.id), mia = r[io()] || {}, risp = CON_RISPOSTA.includes(t);
    const chi = invitati(x).filter(c => c === "r" || tutto()[c]);
    const puoRisp = risp && !vecchio && !(io() === "r" && VISTA === "regia" && !(perDi(x) === "tutti" || x.da === "r" || perDi(x).includes("r")));
    return `<div class="ev ev-${t}"><div class="ev-t"><b>${/^\p{Extended_Pictographic}/u.test(titoloEv(x)) ? "" : esc(TIPI_CAL[t].slice(0, 2)) + " "}${esc(titoloEv(x))}</b>${x.da === io() && !vecchio ? `<span style="display:flex;gap:4px;flex:none"><button class="ev-x" data-modev="${esc(x.id)}" aria-label="Modifica">✏️</button><button class="ev-x" data-ann="${esc(x.id)}" aria-label="Annulla">✕</button></span>` : ""}</div>
      ${x.m && !vecchio ? `<p class="ev-n" style="font-weight:700">✏️ Cambiato ${esc(ora(x.m))}</p>` : ""}<p class="ev-m">ore ${esc(oraTxt(x.q))}${x.d ? " · 📍 " + esc(x.d) : ""} · ${esc(perTxt(x))}${x.da === io() ? "" : " · da " + esc(nome(x.da))}</p>${x.x ? `<p class="ev-n">${esc(x.x)}</p>` : ""}${!vecchio && inTurno(x.q) ? `<p class="ev-tu">⚠️ A quell'ora sei di turno (${esc(inTurno(x.q).da)}–${esc(inTurno(x.q).a)})</p>` : ""}
      ${risp ? `<div class="ev-r">${chi.map(k => `<span class="ev-p ${r[k] ? (r[k].s === "si" ? "ok" : r[k].s === "no" ? "ko" : "fs") : ""}" title="${r[k] && r[k].p ? "porta " + esc(r[k].p) : ""}">${esc(nome(k))}${r[k] ? (r[k].s === "si" ? " ✓" : r[k].s === "no" ? " ✗" : " ?") : ""}${r[k] && r[k].p ? " · " + esc(r[k].p) : ""}</span>`).join("")}</div>
        ${puoRisp ? `${ri ? `<p class="ev-tu">✏️ L'invito è cambiato: ${ri[1]}. Tocca di nuovo la tua risposta.</p>` : ""}<div class="ev-s">${Object.keys(RS).map(st => `<button class="${mia.s === st && !ri ? "on" : ""}" data-rs="${st}" data-c="${esc(x.id)}">${{ si: "✓ Ci sono", forse: "? Forse", no: "✗ No" }[st]}</button>`).join("")}</div>${t === "cena" && mia.s === "si" ? `<input class="ev-porto" data-porto="${esc(x.id)}" placeholder="Porto io… (dolce, vino, pane)" value="${esc(mia.p || "")}" maxlength="80">` : ""}` : !vecchio && io() === "r" && VISTA === "regia" ? `<p class="ev-n mut">👀 Lo vedi da Regia: non sei tra gli invitati</p>` : ""}` : ""}</div>`;
  }
  /* etichetta corta per la linguetta del giorno scelto (quella lunga veniva tagliata) */
  const giornoCorto = g => { const d = new Date(g + "T12:00"), n = d.getDate() + " " + MESI3[d.getMonth()];
    return g === iso(new Date()) ? "Oggi · " + n : g === iso(new Date(Date.now() + 864e5)) ? "Domani · " + n : GIORNI[d.getDay()].slice(0, 3) + " " + n; };
  function uiCalendario(el, tocco) { /* tocco: il giorno appena scelto nel mese (uno passato no: si tocca per guardare) */
    stile(); el.classList.add("fm");
    const tutte = eventi(), ridire = daRidire(), oggi = new Date(), ok = iso(oggi), limite = Date.now() - 6 * 3600000;
    if (!calMese) calMese = new Date(oggi.getFullYear(), oggi.getMonth(), 1);
    if (!tocco && calGiorno >= calOk && calGiorno < ok) calGiorno = null; calOk = ok; /* il giorno scelto è passato con l'app aperta: non si scrive più per quello. Uno già passato quando lo si tocca resta scelto */
    const m0 = calMese, primo = (m0.getDay() + 6) % 7, nGiorni = new Date(m0.getFullYear(), m0.getMonth() + 1, 0).getDate();
    const perGiorno = {}; tutte.forEach(x => { const g = x.q.slice(0, 10); (perGiorno[g] = perGiorno[g] || []).push(x); });
    let celle = ""; for (let i = 0; i < primo; i++) celle += `<span></span>`;
    for (let g = 1; g <= nGiorni; g++) { const k = iso(new Date(m0.getFullYear(), m0.getMonth(), g)), ev = perGiorno[k] || [];
      const tu = turnoDel(k);
      celle += `<button type="button" data-g="${k}" class="${k === ok ? "oggi " : ""}${k === calGiorno ? "sel " : ""}${tu ? "tu-" + tu.tipo : ""}">${g}${ev.length ? `<i>${ev.slice(0, 3).map(x => esc(TIPI_CAL[tipoDi(x)].slice(0, 2))).join("")}</i>` : ""}${tu ? `<i class="tu">${esc(turnoCorto(tu))}</i>` : ""}</button>`; }
    const lista = calGiorno ? (perGiorno[calGiorno] || []) : tutte.filter(x => new Date(x.q).getTime() >= limite).slice(0, 30);
    const passati = calGiorno ? [] : tutte.filter(x => new Date(x.q).getTime() < limite).slice(-3).reverse();
    const giorniLista = {}; lista.forEach(x => { const g = x.q.slice(0, 10); (giorniLista[g] = giorniLista[g] || []).push(x); });
    const evMod = calMod ? (mio.cene || []).find(x => x.id === calMod) : null; if (calMod && !evMod) calMod = null;
    /* i campi del modulo: com'è l'appuntamento adesso (o uno nuovo, nel giorno scelto), con sopra quello che si è già scritto */
    let scritto = bozzaCal(); const campi = x => ({ k: tipoDi(x), n: x.n || "", q: x.q, d: x.d || "", x: x.x || "", per: perDi(x) });
    const com = evMod ? campi(evMod) : { k: "cena", n: "", q: !tocco && (scritto.da >= ok || scritto.p) ? scritto.da : calGiorno && (tocco || !scritto.da) ? calGiorno + "T19:00" : iso(new Date(Date.now() + 864e5)) + "T20:00", d: "", x: "", per: "tutti" };
    const diverso = o => Object.keys(com).some(j => o[j] !== undefined && String(o[j]) !== String(com[j]));
    const perChiQuando = f => { const d = new Date(f.q); return `${isNaN(d) ? "manca la data" : dataBreve(d) + ", " + oraTxt(f.q)} · ${esc(perTxt({ da: io(), per: f.per }))}`; }; /* mai «domani»: col modulo davanti la pagina non si ridisegna, e il giorno dopo sarebbe sbagliato */
    const scrivi = o => { if (!diverso(bozzaCal(Object.assign({ da: com.q, p: com.q < ok }, o)))) bozzaCal(null); /* scritto e cancellato: non resta niente */
      const r = ("q" in o || "per" in o) && el.querySelector("#fmBoz"); if (r) { r.style.minHeight = r.offsetHeight + "px"; r.innerHTML = perChiQuando(Object.assign({}, com, bozzaCal(), { q: el.querySelector("#fmCq").value })); } }; /* la riga in cima segue quello che si corregge; accorciandosi non fa salire i tasti sotto il dito */
    if (tocco && !evMod && scritto.da) { scrivi({ q: scritto.n || scritto.d || scritto.x || String(scritto.q).startsWith(tocco) ? scritto.q : undefined }); scritto = bozzaCal(); } /* la data messa a mano resta se c'è un testo; se no vale il giorno toccato adesso */
    const f = Object.assign({}, com, scritto), ripreso = diverso(scritto);
    el.innerHTML = statoHtml() + `<div class="card cal"><div class="row" style="border:0;padding-bottom:6px"><button class="mini alt" data-mese="-1" aria-label="Mese prima">‹</button><div class="t" style="text-align:center;font-weight:700">${MESI[m0.getMonth()]} ${m0.getFullYear()}</div><button class="mini alt" data-mese="1" aria-label="Mese dopo">›</button></div>
      <div class="cal-g">${["L", "M", "M", "G", "V", "S", "D"].map(d => `<b>${d}</b>`).join("")}${celle}</div></div>` +
      `<div class="cal-tab" role="tablist"><button type="button" data-pag="0" class="${calPag ? "" : "on"}">📅 ${calGiorno ? esc(giornoCorto(calGiorno)) : "Appuntamenti"}</button><button type="button" data-pag="1" class="${calPag ? "on" : ""}">${evMod ? "✏️ Modifica" : "＋ Nuovo"}</button></div>
      <div class="calp" id="fmCalp"><div class="calpg">` +
      (calGiorno ? `<button class="mini alt" data-a="tutti-ev" style="margin:0 0 5px">Tutti i prossimi</button>` : "") +
      (calGiorno && turnoDel(calGiorno) ? `<p class="tu-riga">${esc(turnoTesto(turnoDel(calGiorno)))}${turnoDel(calGiorno).n ? " · " + esc(turnoDel(calGiorno).n) : ""}</p>` : "") +
      (Object.keys(giorniLista).length ? Object.keys(giorniLista).map(g => (calGiorno ? "" : `<p class="giorno-ev">${esc(giornoLabel(g))}${turnoDel(g) ? ` <span class="tu-gi">· ${esc(turnoTesto(turnoDel(g)))}</span>` : ""}</p>`) + giorniLista[g].map(x => schedaEvento(x, new Date(x.q).getTime() < limite, ridire.get(x.id))).join("")).join("") : `<p class="mut" style="margin:6px 4px">${calGiorno ? "Niente in questo giorno." : "Nessun appuntamento in programma."}</p>`) +
      (passati.length ? `<p class="giorno-ev">Passati</p>` + passati.map(x => schedaEvento(x, true)).join("") : "") +
      `</div><div class="calpg"><div class="card">${ripreso ? `<div class="row" style="flex-wrap:wrap;gap:3px 10px"><div class="t">✍️ ${evMod ? "Ci sono modifiche non salvate" : "L'avevi iniziato e non salvato"}</div><button class="mini alt" data-a="nomod">${evMod ? "Lascia com'era" : "Ricomincia da capo"}</button><p id="fmBoz" style="flex:0 0 100%;margin:0;font-size:13px">${perChiQuando(f)}</p></div>` : ""}<div class="opz tipi">${Object.keys(TIPI_CAL).map(k => `<button type="button" data-tipo="${k}" aria-pressed="${k === f.k}">${esc(TIPI_CAL[k])}</button>`).join("")}</div>
        ${evMod ? `<p class="q" style="margin:0 0 5px">✏️ Stai cambiando «${esc(titoloEv(evMod))}»${CON_RISPOSTA.includes(tipoDi(evMod)) ? ": le risposte già date restano, ma a chi ha già risposto si chiede di nuovo" : ""}.</p>` : ""}<input id="fmEn" placeholder="Titolo (es. Cena di Natale)" maxlength="80" style="margin-top:6px" value="${esc(f.n)}"><input type="datetime-local" id="fmCq" value="${esc(f.q)}" style="margin-top:6px"><p class="ev-tu" id="fmCqTu" ${inTurno(f.q) ? "" : "hidden"}>⚠️ A quell'ora sei di turno</p>
        <input id="fmCd" placeholder="Dove (facoltativo)" maxlength="80" style="margin-top:6px" value="${esc(f.d)}"><p class="q" style="margin:6px 0 3px">Lo vedono</p>${scegliPersone("cal", f.per)}
        <input id="fmCx" placeholder="Nota (facoltativa)" maxlength="300" style="margin-top:6px" value="${esc(f.x)}"><button class="w" data-a="nuovo">${evMod ? "Salva le modifiche" : "Aggiungi al calendario"}</button>${evMod ? `<button class="w alt" data-a="nomod" style="margin-top:6px">Lascia com'era</button>` : ""}</div></div></div>`;
    const cp = el.querySelector("#fmCalp"), pagine = [...cp.children], tabs = [...el.querySelectorAll("[data-pag]")];
    const adatta = () => { cp.style.height = pagine[calPag].offsetHeight + "px"; if (cp.scrollTop) cp.scrollTop = 0; };
    let fermo = 0, tv; const vai = (i, liscio) => { calPag = i; tabs.forEach((b, k) => b.classList.toggle("on", k === i)); cp.scrollTo({ left: i * cp.clientWidth, behavior: liscio ? "smooth" : "auto" }); adatta(); clearTimeout(tv); if (liscio) fermo = Date.now() + 700; if (liscio) tv = setTimeout(() => { const x = calPag * cp.clientWidth; if (Math.abs(cp.scrollLeft - x) > 4) cp.scrollTo({ left: x, behavior: "auto" }); }, 500); };
    requestAnimationFrame(() => vai(calPag, false)); try { new ResizeObserver(adatta).observe(pagine[0]); new ResizeObserver(adatta).observe(pagine[1]); } catch (e) {}
    let tm; cp.addEventListener("scroll", () => { clearTimeout(tm); tm = setTimeout(() => { if (Date.now() < fermo) return; const i = Math.round(cp.scrollLeft / Math.max(1, cp.clientWidth)); if (i !== calPag) vai(i, false); }, 90); }, { passive: true });
    el.onclick = e => {
      if (premiPersona(e)) { const bx = el.querySelector('.persone[data-gruppo="cal"]'); scrivi({ per: bx.querySelector("[data-tutti]").getAttribute("aria-pressed") === "true" ? "tutti" : personeScelte(el, "cal") }); return; }
      const pg = e.target.closest("[data-pag]"); if (pg) { vai(+pg.dataset.pag, true); return; }
      const tp = e.target.closest("[data-tipo]"); if (tp) { el.querySelectorAll("[data-tipo]").forEach(b => b.setAttribute("aria-pressed", b === tp)); scrivi({ k: tp.dataset.tipo }); return; }
      const mm = e.target.closest("[data-mese]"); if (mm) { calMese = new Date(calMese.getFullYear(), calMese.getMonth() + +mm.dataset.mese, 1); calGiorno = null; uiCalendario(el); return; }
      const g = e.target.closest("[data-g]"); if (g) { calGiorno = calGiorno === g.dataset.g ? null : g.dataset.g; calPag = 0; uiCalendario(el, calGiorno >= ok ? calGiorno : null); return; }
      if (e.target.closest('[data-a="tutti-ev"]')) { calGiorno = null; uiCalendario(el); return; }
      const b = e.target.closest("[data-rs]"); if (b) { const inp = el.querySelector(`[data-porto="${CSS.escape(b.dataset.c)}"]`); rispondiCena(b.dataset.c, b.dataset.rs, inp ? inp.value : ""); uiCalendario(el); return; }
      const a = e.target.closest("[data-ann]"); if (a) { if (confirm("Annullare questo appuntamento per tutti?")) { if (calMod === a.dataset.ann) calMod = null; annullaCena(a.dataset.ann); bozzaCal(null, a.dataset.ann); uiCalendario(el); } return; }
      const me = e.target.closest("[data-modev]"); if (me) { const v = (mio.cene || []).find(x => x.id === me.dataset.modev); if (!v) return; calMod = v.id; calPag = 1; uiCalendario(el); return; }
      if (e.target.closest('[data-a="nomod"]')) { if (calMod) calPag = 0; else if (!confirm("Cancello quello che hai scritto?")) return; bozzaCal(null); calMod = null; uiCalendario(el); return; } /* quello nuovo si ricomincia restando nel modulo */
      if (e.target.closest('[data-a="nuovo"]')) { const tipo = (el.querySelector("[data-tipo][aria-pressed=true]") || {}).dataset, box = el.querySelector('.persone[data-gruppo="cal"]'), tuttiSel = box.querySelector("[data-tutti]").getAttribute("aria-pressed") === "true";
        const perChi = tuttiSel ? "tutti" : personeScelte(el, "cal"), senzaTitolo = !el.querySelector("#fmEn").value.trim();
        /* senza titolo e con altri invitati: si chiede prima, perché agli altri arriva subito un invito */
        if (senzaTitolo && (perChi === "tutti" || (perChi && perChi.length)) && !confirm("Non hai scritto un titolo.\nLo aggiungo lo stesso come «" + (tipo && tipo.tipo !== "cena" ? TIPI_CAL[tipo.tipo].slice(3) : "Cena di famiglia") + "» e avviso gli invitati?")) { el.querySelector("#fmEn").focus(); return; }
        const dati = { k: tipo ? tipo.tipo : "cena", n: el.querySelector("#fmEn").value, q: el.querySelector("#fmCq").value, d: el.querySelector("#fmCd").value, x: el.querySelector("#fmCx").value, per: tuttiSel ? "tutti" : personeScelte(el, "cal") };
        const v = evMod && mio.cene.find(x => x.id === calMod); if (v) Object.entries(campi(v)).forEach(([j, y]) => { if (String(dati[j]) === String(com[j])) dati[j] = y; }); /* i campi non toccati: com'è adesso, se intanto l'ha cambiato l'altro dispositivo */
        const ev = calMod ? modificaEvento(calMod, dati) : nuovoEvento(dati);
        if (!ev) return alert("Manca la data"); bozzaCal(null); calMod = null; calGiorno = ev.q.slice(0, 10); calPag = 0; const d = new Date(ev.q); calMese = new Date(d.getFullYear(), d.getMonth(), 1); uiCalendario(el); window.scrollTo(0, 0); }
    };
    el.oninput = e => { const j = { fmEn: "n", fmCq: "q", fmCd: "d", fmCx: "x" }[e.target.id]; if (j) scrivi({ [j]: j === "q" ? e.target.value || undefined : e.target.value }); /* svuotata, la data torna quella di partenza */
      if (e.target.id === "fmCq") { const w = el.querySelector("#fmCqTu"), t = inTurno(e.target.value); if (w) { w.hidden = !t; if (t) w.textContent = `⚠️ A quell'ora sei di turno (${t.da}–${t.a})`; } } };
    el.onchange = e => { const i = e.target.closest("[data-porto]"); if (i) { const v = (mio.rsvp[i.dataset.porto] || {}).s; if (v) rispondiCena(i.dataset.porto, v, i.value); } };
  }
  /* turni («Calendario e turni», dal proprio file; per Regia il calendario di prova): il calendario di famiglia li mostra
     e avvisa se un appuntamento cade durante un turno; il modulo dei turni mostra gli appuntamenti di famiglia */
  const TURNO = { lavoro: ["💼", "turno"], riposo: ["😴", "riposo"], ferie: ["🏖️", "ferie"], permesso: ["📝", "permesso"], malattia: ["🤒", "malattia"] };
  const minDi = h => { const m = /^(\d{1,2}):(\d{2})$/.exec(String(h || "")); return m ? +m[1] * 60 + +m[2] : null; };
  function turnoDel(g) { if (io() !== "r" && !moduliAttivi(io()).includes("turni")) return null; const d = datiModulo("turni"), t = d && d.turni && d.turni[g];
    return t && typeof t === "object" && TURNO[t.tipo] ? t : null; }
  const turnoCorto = t => t.tipo === "lavoro" && t.da ? t.da : TURNO[t.tipo][0];
  const turnoTesto = t => t.tipo === "lavoro" ? "💼 turno" + (t.da ? " " + t.da + (t.a ? "–" + t.a : "") : "") + (t.da2 ? " e " + t.da2 + (t.a2 ? "–" + t.a2 : "") : "") : TURNO[t.tipo].join(" ");
  function inTurno(q) { // q = "AAAA-MM-GGTHH:MM" → il turno di lavoro che copre quell'ora (anche una notte cominciata il giorno prima)
    const g = String(q || "").slice(0, 10), x = minDi(String(q || "").slice(11, 16)); if (x == null) return null;
    const dopoMezzanotte = t => { const s1 = minDi(t.da), e1 = minDi(t.a), s2 = minDi(t.da2); return s1 != null && e1 != null && s2 != null && s1 >= 720 && s2 < 720 && s2 + 1440 - (e1 < s1 ? e1 + 1440 : e1) < 480; }; /* 18–23 e 00:30–03: la seconda fascia è la notte dopo */
    const t = turnoDel(g); if (t && t.tipo === "lavoro") for (const [da, aa] of dopoMezzanotte(t) ? [[t.da, t.a]] : [[t.da, t.a], [t.da2, t.a2]]) { const a = minDi(da), b = minDi(aa); if (a != null && b != null && a !== b && (b > a ? x >= a && x < b : x >= a)) return t; } // anche la seconda fascia (turno spezzato)
    const p = turnoDel(iso(new Date(new Date(g + "T12:00").getTime() - 864e5))); if (p && p.tipo === "lavoro") { for (const [da, aa] of [[p.da, p.a], [p.da2, p.a2]]) { const a = minDi(da), b = minDi(aa); if (a != null && b != null && b < a && x < b) return p; }
      if (dopoMezzanotte(p)) { const a = minDi(p.da2), b = minDi(p.a2); if (b != null && x >= a && (b > a ? x < b : true)) return p; } }
    return null; }
  const prossimoEvento = () => eventi().find(x => new Date(x.q).getTime() >= Date.now() - 3 * 3600000) || null;
  const eventiDelGiorno = g => eventi().filter(x => x.q.slice(0, 10) === g);
  const prossimaCena = () => cene().find(x => new Date(x.q).getTime() >= Date.now() - 6 * 3600000) || null;





  /* ---------- simulazione del viaggio: salita → discesa, orari indicativi e mezzo che si muove di lato ---------- */
  const oraFine = () => { const n = new Date(); return n.getHours() * 60 + n.getMinutes() + n.getSeconds() / 60; };
  function viaggioHtml(o) { // o: { ico, nomi: [...], off: [minuti cumulativi], dep: minuti del giorno, verso }
    const n = o.nomi.length, tot = Math.max(1, o.off[n - 1] || 1), alto = Math.max(140, Math.min(n, 14) * 36 + (n > 14 ? (n - 14) * 18 : 0));
    const fermate = o.nomi.map((x, k) => { const top = (o.off[k] / tot) * 100, capo = k === 0 || k === n - 1;
      return `<div class="vg-f${capo ? " capo" : ""}" style="top:${top.toFixed(2)}%"><span class="vg-o">${o.dep == null ? (k ? "+" + Math.round(o.off[k]) + "′" : "") : hhmm(o.dep + o.off[k])}</span><i></i><span class="vg-n">${esc(x)}${k === 0 ? " · salita" : k === n - 1 ? " · discesa" : ""}</span></div>`; }).join("");
    if (o.dep == null) return `<div class="viaggio-fermo"><p class="vg-testa mut">${n - 1} ${n - 1 === 1 ? "fermata" : "fermate"} · circa ${Math.round(tot)} ${Math.round(tot) === 1 ? "minuto" : "minuti"}${o.verso ? " · " + esc(o.verso) : ""}</p><div class="vg-linea" style="height:${alto}px"><div class="vg-binario"></div>${fermate}</div></div>`;
    return `<div class="viaggio" data-dep="${o.dep}" data-tot="${tot}"><p class="vg-testa">Partenza <b>${hhmm(o.dep)}</b> → arrivo <b>${hhmm(o.dep + tot)}</b> <span class="mut">· indicativi${o.verso ? " · " + esc(o.verso) : ""}</span></p><p class="vg-stato mut"></p>
      <div class="vg-linea" style="height:${alto}px"><div class="vg-binario"></div><div class="vg-fatto"></div>${fermate}<div class="vg-mezzo" aria-hidden="true">${esc(o.ico || "🚋")}</div></div></div>`;
  }
  function animaViaggi() {
    document.querySelectorAll(".viaggio").forEach(v => { const dep = +v.dataset.dep, tot = +v.dataset.tot; let ora = oraFine(); if (dep >= 1440 && ora < 300) ora += 1440;
      const p = Math.max(0, Math.min(1, (ora - dep) / tot)), m = v.querySelector(".vg-mezzo"), f = v.querySelector(".vg-fatto"), st = v.querySelector(".vg-stato");
      if (m) m.style.top = (p * 100).toFixed(2) + "%"; if (f) f.style.height = (p * 100).toFixed(2) + "%";
      const tx = ora < dep ? `parte tra ${Math.max(1, Math.round(dep - ora))}′` : ora < dep + tot ? `in viaggio · arrivo tra ${Math.max(1, Math.round(dep + tot - ora))}′` : "arrivato";
      if (st && st.textContent !== tx) st.textContent = tx; }); /* si scrive solo se cambia: scrivere sempre faceva ripartire l'osservatore a ogni fotogramma */
  }
  let animaInCoda = false;
  setInterval(animaViaggi, 5000); new MutationObserver(muts => { if (animaInCoda || !document.querySelector(".viaggio")) return; if (!muts.some(mu => [...mu.addedNodes].some(n => n.nodeType === 1))) return;
    animaInCoda = true; requestAnimationFrame(() => { animaInCoda = false; animaViaggi(); }); }).observe(document.documentElement, { childList: true, subtree: true });
  /* ---------- Metro 1 (Fermi ↔ Bengasi): orari GTT solo a richiesta, con il percorso ---------- */
  const STAZ = [["8210", "Fermi"], ["8211", "Paradiso"], ["8212", "Marche"], ["8213", "Massaua"], ["8214", "Pozzo Strada"], ["8215", "Monte Grappa"], ["8216", "Rivoli"], ["8217", "Racconigi"], ["8218", "Bernini"], ["8219", "Principi d'Acaja"], ["8220", "XVIII Dicembre"], ["8221", "Porta Susa"], ["8222", "Vinzaglio"], ["8223", "Re Umberto"], ["8224", "Porta Nuova"], ["8225", "Marconi"], ["8226", "Nizza"], ["8227", "Dante"], ["8228", "Carducci-Molinette"], ["8229", "Spezia"], ["8230", "Lingotto"], ["8232", "Italia '61"], ["8233", "Bengasi"]];
  const TRA_STAZ = 1.2; // minuti circa tra una stazione e l'altra (sosta compresa)
  const adessoM = () => { const n = new Date(); return n.getHours() * 60 + n.getMinutes(); };
  const hhmm = m => { m = ((Math.round(m) % 1440) + 1440) % 1440; return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); };
  /* passaggi della metro: prima GTT (divisi per direzione); se GTT non risponde al telefono, GPA (madbob), che non separa le direzioni:
     allora si parte dagli orari del capolinea di partenza e si aggiungono i minuti fino alla stazione, agganciandoli ai passaggi della stazione */
  const inAvanti = (lista, ora) => { const out = []; lista.forEach(m => { if (m == null) return; if (m < ora - 180) m += 1440; if (m >= ora - 1 && !out.includes(m)) out.push(m); }); return out.sort((a, b) => a - b); };
  /* (12/12/2026) la metro legge dal lettore unico FM.orari: stessa memoria per palina delle altre pagine (una richiesta sola in rete se la
     stazione è già stata chiesta da Fermate vicine o dal Percorso), stesso ripiego GTT → GPA. forza: richiesta subito, anche dopo un errore */
  async function chiediMetro(pal, verso, forza) {
    const ora = adessoM(), LINEA = /^(M1|METRO)$/i;
    const leggi = async p => { const o = await orari(p, forza ? { forza: true } : null); if (o.err) throw new Error(o.err); return o; };
    const treni = o => o.t.filter(e => LINEA.test(e.l) && (o.src !== "GTT" || e.d.toUpperCase().includes(verso))).map(e => e.m); /* GTT separa le direzioni, GPA no */
    let qui; try { qui = await leggi(pal); } catch (e) { throw new Error(/rete/.test(e.message) ? "manca la rete" : "GTT non risponde: riprova tra poco"); }
    if (qui.src === "GTT") return inAvanti(treni(qui), ora).slice(0, 12);
    const gpa = async p => p === pal ? treni(qui) : treni(await leggi(p));
    const iSt = STAZ.findIndex(x => x[0] === pal), capo = verso === "BENGASI" ? 0 : STAZ.length - 1, passi = Math.abs(iSt - capo);
    try {
      if (!passi) return inAvanti(await gpa(pal), ora).slice(0, 12); // al capolinea c'è una sola direzione
      const iSu = verso === "BENGASI" ? iSt - 1 : iSt + 1; // la stazione prima, da dove arriva il treno
      const [inStaz, prima, alCapo] = await Promise.all([gpa(pal), gpa(STAZ[iSu][0]), gpa(STAZ[capo][0])]);
      const S = inAvanti(inStaz, ora), U = inAvanti(prima, ora - 5);
      const lim = ora + Math.round(passi * TRA_STAZ) + 2, vicini = S.filter(m => m <= lim && U.some(u => m - u >= 0 && m - u <= 2)); // nei prossimi minuti: i treni passati poco prima dalla stazione precedente vanno nella nostra direzione
      const stime = inAvanti(alCapo.map(m => m == null ? null : m + Math.round(passi * TRA_STAZ)), ora).map(m => { const v = S.find(z => Math.abs(z - m) <= 2); return v != null ? v : m; });
      const tutti = [...new Set(vicini.concat(stime))].sort((x, y) => x - y).filter((m, k, a) => !k || m - a[k - 1] >= 1);
      return tutti.filter(m => m >= ora - 1).slice(0, 12);
    } catch (e) { throw new Error("GTT non risponde: riprova tra poco"); }
  }
  /* apertura e chiusura della metro (sito GTT, orari in vigore dal 23 novembre 2026): ultime partenze dai capolinea Fermi e Bengasi */
  function pasquetta(y) { const a = y % 19, b = Math.floor(y / 100), c = y % 100, d = Math.floor(b / 4), e = b % 4, f = Math.floor((b + 8) / 25), g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30, i = Math.floor(c / 4), k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451), mese = Math.floor((h + l - 7 * m + 114) / 31), giorno = ((h + l - 7 * m + 114) % 31) + 1; return new Date(y, mese - 1, giorno + 1); }
  const festivoIT = d => { if (d.getDay() === 0) return true; const md = String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
    return ["01-01", "01-06", "04-25", "05-01", "06-02", "06-24", "08-15", "11-01", "12-08", "12-25", "12-26"].includes(md) || pasquetta(d.getFullYear()).toDateString() === d.toDateString(); };
  const orarioMetro = d => festivoIT(d) ? { apre: 420, ultima: 1440, bus: "dalle 5:30 alle 7:00 c'è il bus sostitutivo M1S" } : d.getDay() === 1 ? { apre: 330, ultima: 1290, bus: "dalle 22:00 alle 00:30 c'è il bus sostitutivo M1S (ultime partenze ai capolinea alle 00:00)" } : d.getDay() >= 5 ? { apre: 330, ultima: 1500 } : { apre: 330, ultima: 1440 };
  /* stato della linea alla stazione scelta: l'ultimo treno passa dopo l'ultima partenza dal capolinea, di tanti minuti quante sono le fermate */
  function statoMetro(passi) {
    const ora = new Date(), m = ora.getHours() * 60 + ora.getMinutes(), rit = Math.round((passi || 0) * TRA_STAZ), giorno = k => { const d = new Date(ora); d.setDate(ora.getDate() + k); return orarioMetro(d); };
    const oI = giorno(-1), oO = giorno(0), oD = giorno(1), apre = o => o.apre + rit;
    if (m + 1440 <= oI.ultima + rit) return { aperta: true, ultimo: oI.ultima + rit - 1440, resta: oI.ultima + rit - 1440 - m };
    if (m >= apre(oO) && m <= oO.ultima + rit) return { aperta: true, ultimo: oO.ultima + rit, resta: oO.ultima + rit - m, bus: oO.apre === 330 ? oO.bus : "" };
    if (m < apre(oO)) return { aperta: false, riapre: apre(oO), quando: "oggi", bus: oO.apre === 420 ? oO.bus : "" };
    return { aperta: false, riapre: apre(oD), quando: "domani", bus: oO.bus && oO.apre === 330 ? oO.bus : "" };
  }
  function avvisoMetro(st, staz, dir, dati, ts, primo) {
    const alle = ts ? hhmm(new Date(ts).getHours() * 60 + new Date(ts).getMinutes()) : "";
    if (dati === "vuoto" && st.aperta) return `<div class="metro-avviso chiusa"><b>⚠️ Nessun treno in partenza da ${esc(staz)} verso ${esc(dir)} secondo GTT (controllo delle ${alle})</b><span>L'orario ufficiale darebbe la linea aperta fino alle ${hhmm(st.ultimo)} circa: servizio finito prima o interrotto. Considerala chiusa e verifica su GTT.</span>${st.bus ? `<span>${esc(st.bus.charAt(0).toUpperCase() + st.bus.slice(1))}</span>` : ""}</div>`;
    if (dati === "treni" && !st.aperta) return `<div class="metro-avviso presto"><b>🟠 Treni in arrivo secondo GTT (controllo delle ${alle}) · prossimo alle ${hhmm(primo)}</b><span>Fuori dall'orario ufficiale: probabile servizio prolungato. Verifica su GTT.</span></div>`;
    const conf = dati === "treni" ? ` · confermato da GTT alle ${alle}` : dati === "vuoto" ? ` · GTT non ha treni (controllo delle ${alle})` : "";
    const cls = !st.aperta ? "chiusa" : st.resta <= 45 ? "presto" : "ok";
    const testo = (!st.aperta ? `🔴 Linea chiusa · riapre ${st.quando} alle ${hhmm(st.riapre)}${staz ? " (primo treno da " + staz + ")" : ""}` : `${st.resta <= 45 ? "🟠 Ultime corse" : "🟢 Linea aperta"} · ultimo treno${staz ? " da " + staz : ""}${dir ? " verso " + dir : ""} alle ${hhmm(st.ultimo)} circa`) + conf;
    const extra = st.bus ? (st.aperta ? (st.resta <= 45 ? "Dopo la chiusura " + st.bus : "") : st.bus.charAt(0).toUpperCase() + st.bus.slice(1)) : "";
    return `<div class="metro-avviso ${cls}"><b>${esc(testo)}</b>${extra ? `<span>${esc(extra)}</span>` : ""}<span class="mut">Orari GTT (dal 23 novembre 2026): lun 5:30–21:30 · mar–gio 5:30–24:00 · ven e sab 5:30–1:00 · dom e festivi 7:00–24:00, ultime partenze dai capolinea. Variazioni temporanee sul sito GTT e in stazione.</span></div>`;
  }
  let metroEl = null;
  orologio("metro", 60000, async () => { // dopo «Aggiorna orario»: una richiesta al minuto per 10 minuti, poi basta fino alla prossima
    const fino = jget(K("metroAuto"), 0), el = metroEl; if (!el || !el.isConnected || document.hidden) return;
    const a = document.activeElement; if (a && el.contains(a) && a.tagName === "SELECT") return;
    if (Date.now() > fino) { uiMetro(el); return; } // solo l'avviso di apertura e chiusura, nessuna richiesta
    const st = Object.assign({ da: "8224", a: "8221" }, jget(K("metro"), {})), i0 = Math.max(0, STAZ.findIndex(x => x[0] === st.da)), i1 = STAZ.findIndex(x => x[0] === st.a), verso = i1 > i0 ? "BENGASI" : "FERMI";
    if (!statoMetro(verso === "BENGASI" ? i0 : STAZ.length - 1 - i0).aperta && !((jget(K("metroRT"), {}).t || []).length)) { uiMetro(el); return; }
    try { const t = await chiediMetro(STAZ[i0][0], verso); jset(K("metroRT"), { da: STAZ[i0][0], v: verso, t, ts: Date.now() }); uiMetro(el); } catch (e) {}
  });
  /* opz.stato (app personali): al posto del tasto «Aggiorna orario» / «Controlla con GTT» una riga di stato sola (verde con l'ora, «aggiorno…», rossa se
     GTT non risponde; un tocco riprova). Con data-auto la pagina che la ospita la tocca da sola all'apertura: linea aperta e orari più vecchi di un minuto */
  function uiMetro(el, come) {
    if (come) el._mOpz = come; const riga = !!(el._mOpz && el._mOpz.stato);
    stile(); el.classList.add("fm"); metroEl = el; const fino = jget(K("metroAuto"), 0);
    const st = Object.assign({ da: "8224", a: "8221" }, jget(K("metro"), {})), iDa = STAZ.findIndex(x => x[0] === st.da), iA = STAZ.findIndex(x => x[0] === st.a);
    const i0 = iDa < 0 ? 14 : iDa, i1 = iA < 0 || iA === i0 ? (i0 === 0 ? 1 : 0) : iA, verso = i1 > i0 ? "BENGASI" : "FERMI";
    const rt = jget(K("metroRT"), null), ok = rt && rt.da === STAZ[i0][0] && rt.v === verso && Date.now() - rt.ts < 3 * 3600000 ? rt : null;
    const ora0 = adessoM(), ora = ok && ok.t.some(m => m >= 1440) && ora0 < 180 ? ora0 + 1440 : ora0, pass = ok ? ok.t.filter(m => m >= ora - 1) : [];
    const scelta0 = ok && pass.includes(st.sel) ? st.sel : pass[0];
    const tratta = (i1 > i0 ? STAZ.slice(i0, i1 + 1) : STAZ.slice(i1, i0 + 1).reverse());
    const stM = statoMetro(verso === "BENGASI" ? i0 : STAZ.length - 1 - i0), fresco = ok && Date.now() - ok.ts < 15 * 60000;
    const dati = fresco ? (pass.length ? "treni" : "vuoto") : ""; // verifica con GTT: i passaggi appena chiesti contano più dell'orario sulla carta
    const aperta = dati === "treni" || (stM.aperta && dati !== "vuoto"), scelta = aperta ? scelta0 : undefined;
    const opz = sel => STAZ.map(x => `<option value="${x[0]}" ${x[0] === sel ? "selected" : ""}>${esc(x[1])}</option>`).join("");
    el.innerHTML = avvisoMetro(stM, STAZ[i0][1], verso === "BENGASI" ? "Bengasi" : "Fermi", dati, fresco ? ok.ts : 0, pass[0]) + `<div class="card"><h3>Ⓜ️ Metro 1 · Fermi ↔ Bengasi</h3>
      <div style="display:grid;grid-template-columns:1fr auto 1fr;gap:6px;align-items:end;margin-top:6px"><label class="mut" style="font-size:13px">Salgo a<select id="mDa">${opz(STAZ[i0][0])}</select></label><button type="button" class="mini alt" data-a="scambia" aria-label="Inverti">⇄</button><label class="mut" style="font-size:13px">Scendo a<select id="mA">${opz(STAZ[i1][0])}</select></label></div>
      <p class="mut" style="margin-top:6px">Direzione <b>${verso === "BENGASI" ? "Bengasi" : "Fermi"}</b> · ${tratta.length - 1} fermate, circa ${Math.round((tratta.length - 1) * TRA_STAZ)} minuti</p>
      ${riga ? `<button type="button" class="stato ${el._mErr ? "ko" : fresco ? "ok" : ""}" data-a="aggiorna"${stM.aperta && !el._mErr && !(ok && Date.now() - ok.ts < 60000) ? ' data-auto="1"' : ""}>${el._mErr ? esc(el._mErr) + " · tocca per riprovare" : fresco ? "● aggiornato alle " + hhmm(new Date(ok.ts).getHours() * 60 + new Date(ok.ts).getMinutes()) : stM.aperta ? "○ tocca per vedere gli orari" : "○ linea chiusa · tocca per sentire GTT"}</button>`
        : aperta ? `<button class="w" data-a="aggiorna">🔄 Aggiorna orario</button>` : `<button class="w alt" data-a="aggiorna">🔄 Controlla con GTT${stM.aperta ? "" : ` · riapre ${stM.quando} alle ${hhmm(stM.riapre)}`}</button>`}${aperta && !riga && Date.now() < fino ? `<p class="mut" style="font-size:13px;margin-top:4px">Si aggiorna da solo ogni minuto fino alle ${hhmm(new Date(fino).getHours() * 60 + new Date(fino).getMinutes())}</p>` : ""}
      <div id="mOut">${!aperta ? (dati === "vuoto" ? `<p class="mut" style="margin-top:6px">GTT non ha passaggi da ${esc(STAZ[i0][1])} in questa direzione.</p>` : "") : !ok ? `<p class="mut" style="margin-top:6px">${riga ? (el._mErr ? "Senza GTT restano le fermate e i minuti del percorso qui sotto." : "Chiedo i passaggi a GTT…") : "Tocca «Aggiorna orario» quando ti serve: i passaggi si chiedono a GTT solo allora."}</p>` : pass.length ? `<div class="rsvp" style="margin-top:7px">${pass.slice(0, 6).map(m => `<button class="mini ${m === scelta ? "" : "alt"}" data-m="${m}">${hhmm(m)}${m - ora <= 30 ? ` · ${m - ora <= 0 ? "ora" : m - ora + "′"}` : ""}</button>`).join("")}</div><p class="mut" style="font-size:13px;margin-top:6px">orario programmato GTT${riga ? "" : " · aggiornato alle " + hhmm(new Date(ok.ts).getHours() * 60 + new Date(ok.ts).getMinutes())}</p>` : `<p class="mut" style="margin-top:6px">Nessun passaggio nelle prossime ore: riprova più tardi.</p>`}</div>
      <p class="mut" id="mErr"></p></div>
      <h2>Percorso</h2><div class="card">${viaggioHtml({ ico: "🚇", nomi: tratta.map(x => x[1]), off: tratta.map((_, k) => k * TRA_STAZ), dep: scelta != null ? scelta : null, verso: "verso " + (verso === "BENGASI" ? "Bengasi" : "Fermi") })}${scelta == null ? `<p class="mut" style="font-size:13px;margin:0">${riga ? "Con gli orari di GTT compare il treno che si muove." : "Con «Aggiorna orario» compaiono gli orari e il treno che si muove."}</p>` : ""}
        <p class="mut" style="font-size:13px;margin-top:6px">Circa un minuto tra le stazioni. <a href="https://www.gtt.to.it/cms/percorari/arrivi?palina=${STAZ[i0][0]}" style="color:var(--at,var(--a));display:inline-block;padding:14px 0;margin:-14px 0">Verifica su GTT ↗</a></p></div>`;
    const salva = o => jset(K("metro"), Object.assign({}, st, o));
    const aggiorna = async () => { const b = el.querySelector('[data-a="aggiorna"]'), er = el.querySelector("#mErr"); if (b) { b.disabled = true; b.textContent = riga ? "aggiorno…" : "Chiedo a GTT…"; if (riga) b.className = "stato att"; }
      try { const t = await chiediMetro(STAZ[i0][0], verso, !!el._mErr); jset(K("metroRT"), { da: STAZ[i0][0], v: verso, t, ts: Date.now() });
        jset(K("metroAuto"), t.length ? Date.now() + 10 * 60000 : 0); el._mErr = ""; salva({ sel: null }); uiMetro(el); } // senza treni non si ripete
      catch (x) { const perche = navigator.onLine === false ? "manca la rete" : (x && x.message) || "GTT non risponde"; if (riga) { el._mErr = /rete/.test(perche) ? "manca la rete" : "GTT non risponde"; uiMetro(el); return; }
        if (b) { b.disabled = false; b.textContent = "🔄 Aggiorna orario"; } if (er) er.textContent = perche; } };
    el.onchange = e => { if (e.target.id === "mDa") { salva({ da: e.target.value, sel: null }); uiMetro(el); aggiornaDopo(); } if (e.target.id === "mA") { salva({ a: e.target.value, sel: null }); uiMetro(el); if (!el.querySelector("[data-m]")) aggiornaDopo(); } }; // cambia la direzione: una richiesta sola
    const aggiornaDopo = () => { const b = el.querySelector('[data-a="aggiorna"]'); if (b) b.click(); }; // a linea chiusa il tasto non c'è: nessuna richiesta // stazione nuova: si chiede subito una volta
    el.onclick = e => { const a = e.target.closest("[data-a]"), m = e.target.closest("[data-m]");
      if (m) { salva({ sel: +m.dataset.m }); uiMetro(el); return; }
      if (!a) return; if (a.dataset.a === "aggiorna") aggiorna(); if (a.dataset.a === "scambia") { salva({ da: STAZ[i1][0], a: STAZ[i0][0], sel: null }); uiMetro(el); aggiornaDopo(); } };
  }
  /* ---------- ampliamenti: moduli in sorgenti/family/moduli, attivati da Regia per ciascuno ---------- */
  const MODULI = {};
  function registra(def) { if (def && def.id && typeof def.pagina === "function") { MODULI[def.id] = def; avvisa(); } }
  let CATALOGO = [];
  const setCatalogo = c => { if (Array.isArray(c)) CATALOGO = c.filter(m => m && !m.nascosto); }; /* «nascosto» nel catalogo: l'ampliamento resta nel codice (e i suoi dati al loro posto) ma non compare a nessuno, nemmeno in Regia */
  /* scelte di Regia per singolo ampliamento ({id: true/false}). Dal 20/12/2026 niente si accende da solo: quello che Regia non ha
     assegnato resta spento. «per» nel catalogo è solo un consiglio, mostrato a Regia nella pagina «Moduli». */
  const scelteRegia = c => { const m = ((io() === "r" ? mio.moduli : (tutti.r || {}).moduli) || {})[c];
    if (Array.isArray(m)) return Object.fromEntries(m.map(id => [id, true])); return m && typeof m === "object" ? m : {}; };
  /* ognuno può accendere gli ampliamenti e scegliere con chi condividerli (scelte nel proprio file).
     Vince la scelta più recente tra quella della persona e quella di Regia; chi viene scelto da qualcuno se lo trova acceso.
     Due persone condividono un ampliamento quando l'hanno acceso tutti e due e si sono scelte a vicenda; Regia c'è sempre. */
  const regiaT = (c, mid) => ((((io() === "r" ? mio.moduliT : (tutti.r || {}).moduliT) || {})[c] || {})[mid]) || 0;
  const sceltaDi = (c, mid) => { const d = c === io() ? mio : tutti[c]; const v = d && d.scelte && d.scelte[mid]; return v && typeof v === "object" ? v : null; };
  /* senza una scelta: i moduli «noi» restano solo con Marco (regali, agenda… non si vedono tra fratelli), gli altri con chi li ha accesi */
  const conDi = (c, mid) => { if (c === "r") return null; const s = sceltaDi(c, mid); if (s && Array.isArray(s.con)) return s.con.filter(x => CODICI.includes(x) && x !== "r"); if (sezioneDi(mid) !== "noi") return null; return baseAttivo(c, mid, CATALOGO.find(x => x.id === mid)).v ? [] : chiMiSceglie(c, mid); }; // chi è stato invitato condivide con chi l'ha invitato
  /* chi mi ha scelto esplicitamente per questo modulo (vale come risposta finché non scelgo io) */
  const chiMiSceglie = (c, mid) => CODICI.filter(o => { if (o === c || o === "r") return false; const s = sceltaDi(o, mid); return s && s.on !== false && Array.isArray(s.con) && s.con.includes(c); });
  /* dal 16/12/2026 decide solo Regia: le scelte fatte da sé quando nelle app c'era la pagina «Moduli» restano nei dati ma non contano più */
  function baseAttivo(c, mid, x) { const sc = scelteRegia(c);
    const haR = Object.prototype.hasOwnProperty.call(sc, mid); /* dal 16/12/2026 Regia può dare ogni modulo a chiunque, anche quelli di «Noi due» */
    if (haR && !sc[mid]) return { v: false, def: true }; // spento da Regia: resta spento
    if (haR) return { v: !!sc[mid], def: true };
    return { v: DEMO && !!(x && Array.isArray(x.per) && x.per.includes(c)), def: false }; } /* nella dimostrazione non c'è Regia: vale il consiglio del catalogo */
  const moduliAttivi = c => { const sc = scelteRegia(c);
    if (!CATALOGO.length) return Object.keys(sc).filter(id => sc[id]);
    return CATALOGO.filter(x => { if (Array.isArray(x.solo) && c !== "r" && !x.solo.includes(c)) return false; return baseAttivo(c, x.id, x).v; }).map(x => x.id); };
  const insieme = (x, y, mid) => { const cx = conDi(x, mid), cy = conDi(y, mid); return (!cx || cx.includes(y)) && (!cy || cy.includes(x)); };
  function datiModulo(mid) { return (mio.mod && mio.mod[mid]) || {}; }
  function salvaModulo(mid, v) {
    if (NS === "r") { mio.modK = OGG(mio.modK); mio.modK[mid] = segnaVoci(OGG(mio.modK[mid]), OGG(OGG(OGG(jget(MIO, {})).mod)[mid]), OGG(v)); } /* si confronta con la copia salvata: diversi moduli cambiano mio.mod sul posto, prima di arrivare qui */
    mio.mod[mid] = v; mio.modT[mid] = Math.max(Date.now(), (mio.modT[mid] || 0) + 1); /* sempre dopo il salvataggio di prima, anche se l'aveva fatto l'altro dispositivo e questo orologio è indietro */ salvaMio();
    if (mid === sezAperta && firmaModulo) firmaModulo = firmaDelModulo(mid); /* il modulo si è già ridisegnato da sé: rifarlo da capo gli farebbe perdere la lista o il filtro scelti */
    avvisa(); presto(); }
  function datiModuloTutti(mid) { const o = {}; for (const [k, d] of Object.entries(tutto())) if (d.mod && d.mod[mid]) o[k] = d.mod[mid]; return o; }
  /* sezioni degli ampliamenti: «noi» (💞 Noi due, solo tra Marco e chi ha il modulo acceso) e «altro» */
  const SEZIONI = { mio: { i: "🗓️", n: "Per me" }, angolo: { i: "⭐", n: "Il mio angolo" }, noi: { i: "💞", n: "Noi due" }, altro: { i: "🧩", n: "Altro" } };
  /* «angolo»: la sezione di un membro (proprietario nel catalogo), vista anche da Marco e da chi ce l'ha accesa */
  const proprietario = sez => (CATALOGO.find(x => x.sezione === sez && x.proprietario) || {}).proprietario || "";
  const nomeSezione = sez => { if (sez === "angolo") { const p = proprietario(sez); return io() === p ? "Il mio angolo" : !p ? "Angolo" : io() === "r" || condivisoCon(p) ? nome(p) : "Il mio angolo"; } /* un modulo dell'angolo acceso a un altro, senza la proprietaria, è il suo angolo */ if (sez === "noi") { if (!["r", "a"].includes(io())) return "Condivisi"; const na = nomi().a, nr = nomi().r; return na && nr ? na + " e " + nr : "Noi due"; } /* i nomi veri, da Regia */ if (sez === "mio" && io() === "r") return "Turni"; return (SEZIONI[sez] || SEZIONI.altro).n; };
  const condivisoCon = p => { try { return idsSezione("angolo").some(mid => moduliAttivi(p).includes(mid)); } catch (e) { return true; } }; /* la proprietaria ha anche lei uno dei miei moduli dell'angolo */
  const sezioneDi = mid => ((CATALOGO.find(x => x.id === mid) || {}).sezione) || "altro";
  const compagni = mid => CODICI.filter(c => c !== "r" && moduliAttivi(c).includes(mid));
  const conRegia = (c, mid) => { if (sezioneDi(mid) !== "noi") return true; const sc = scelteRegia(c), x = CATALOGO.find(y => y.id === mid);
    return !!sc[mid]; };
  /* angolo: ci sono il proprietario, chi Regia ci ha messo (o il catalogo) e chi il proprietario ha scelto */
  const nellAngolo = (c, mid) => { const x = CATALOGO.find(y => y.id === mid) || {}, own = x.proprietario; if (x.sezione !== "angolo" || !own || c === own || c === "r") return true;
    const sc = scelteRegia(c); if (Object.prototype.hasOwnProperty.call(sc, mid)) return !!sc[mid];
    const so = sceltaDi(own, mid); return !!(so && Array.isArray(so.con) && so.con.includes(c)); };
  const partecipanti = mid => { const me = io(); if (!me || me === "r") return ["r"].concat(compagni(mid).filter(c => conRegia(c, mid) && nellAngolo(c, mid)));
    if (!nellAngolo(me, mid)) return [me];
    return (conRegia(me, mid) ? ["r"] : []).concat(compagni(mid).filter(c => c === me || (insieme(me, c, mid) && nellAngolo(c, mid)))); };
  function idsSezione(sez) {
    if (io() === "r") return CATALOGO.filter(x => sezioneDi(x.id) === sez && compagni(x.id).length).map(x => x.id);
    return moduliAttivi(io()).filter(mid => sezioneDi(mid) === sez);
  }
  let BASE_MODULI = "../moduli/"; const caricati = {}; let sezAperta = null; let aperture = 0;
  function caricaModulo(mid) {
    if (MODULI[mid]) return Promise.resolve(); if (caricati[mid]) return caricati[mid];
    /* un modulo che non arriva (rete lenta, file mancante) non blocca la pagina: dopo 8 secondi si va avanti senza, e la volta dopo si riprova */
    return caricati[mid] = new Promise(ok => { const sc = document.createElement("script"); let fatto = false, tm = 0;
      const fine = () => { if (fatto) return; fatto = true; clearTimeout(tm); if (!MODULI[mid]) { delete caricati[mid]; sc.remove(); } ok(); };
      tm = setTimeout(fine, 8000); sc.src = BASE_MODULI + encodeURIComponent(mid) + ".js?v=" + encodeURIComponent(window.FM_VER || ""); sc.onload = fine; sc.onerror = fine; document.head.appendChild(sc); });
  }
  /* un modulo aperto si ridisegna dopo una sincronizzazione solo se sono cambiati i dati degli altri (es. la lista condivisa) */
  let firmaModulo = "";
  const firmaDelModulo = id => { try { return id + "|" + JSON.stringify(datiModuloTutti(id)); } catch (e) { return id; } };
  const rinfrescaDisegno = () => { try { if (typeof window.FM_DIS_RINFRESCA === "function") window.FM_DIS_RINFRESCA(); } catch (e) {} }; /* il disegno in alto dipende dall'ampliamento aperto */
  const moduloDaRidisegnare = () => !!(sezAperta && MODULI[sezAperta] && (!idsSezione(sezioneDi(sezAperta)).includes(sezAperta) /* Regia l'ha spento mentre era aperto */ || (firmaModulo && firmaModulo !== firmaDelModulo(sezAperta))));
  /* pagine con cose scritte e non ancora salvate che un ridisegno farebbe perdere: il modulo «＋ Nuovo» del calendario */
  const occupato = () => { try { const c = document.getElementById("fmCalp"); return (!!c && (calPag === 1 || c.scrollLeft > 4)) /* il modulo davanti, o il dito che ci sta arrivando */ || (!!formApri && !!document.querySelector(".prform")); } catch (e) { return false; } };
  /* tendine (details con data-k) dei moduli: restano aperte anche quando l'app ridisegna la pagina (catalogo arrivato, dati nuovi
     da un altro telefono, «trascina per aggiornare»). Prima un ridisegno le richiudeva: «Prima di cominciare» delle Carte sembrava
     a volte non aprirsi. Si ricordano per modulo, solo finché l'app resta aperta. */
  const TENDINE = {};
  document.addEventListener("toggle", e => { const d = e.target; if (!d || d.tagName !== "DETAILS" || !d.dataset || !d.dataset.k || !sezAperta || !d.closest("#fmMod")) return;
    const s = TENDINE[sezAperta] || (TENDINE[sezAperta] = new Set()); if (d.open) s.add(d.dataset.k); else s.delete(d.dataset.k); }, true);
  function riapriTendine(box, mid) { const s = TENDINE[mid]; if (!box || !s || !s.size) return; box.querySelectorAll("details[data-k]").forEach(d => { if (s.has(d.dataset.k) && !d.open) d.open = true; }); }
  /* «trascina per aggiornare» in qualunque pagina: controllo e aggiornamento insieme, in parallelo (al massimo 10 s ciascuno):
     - la versione dell'app (version.json): se ce n'è una nuova la si dice a chi chiama, che ricarica la pagina;
     - i dati di famiglia (sincronizzazione con lo spazio);
     - l'ampliamento aperto, se sa aggiornarsi da solo (aggiorna(): Calcio).
     Torna { nuova, err, ok }: err è il primo problema trovato, in italiano; ok vuol dire tutto riuscito. */
  async function aggiornaOra(o) { o = o || {}; const entro = (p, ms) => Promise.race([p, new Promise((_, no) => setTimeout(() => no(new Error("tempo scaduto: la rete è lenta")), ms || 10000))]);
    const id = sezAperta, m = id && MODULI[id];
    const [v, s, a] = await Promise.allSettled([
      o.url ? entro(fetch(o.url + (o.url.includes("?") ? "&" : "?") + "t=" + Date.now(), { cache: "no-store" }).then(r => r.ok ? r.json() : null)) : Promise.resolve(null),
      DEMO || !cfg() ? Promise.resolve() : entro(sync()),
      m && typeof m.aggiorna === "function" ? entro(Promise.resolve(m.aggiorna(true))) : Promise.resolve()]);
    const nv = v.status === "fulfilled" && v.value && typeof v.value.v === "string" && o.ver && v.value.v !== o.ver ? v.value.v : null;
    let err = ""; if (s.status === "rejected") err = s.reason && s.reason.message || "sincronizzazione non riuscita"; else if (!DEMO && cfg() && STATO.fase === "errore") err = STATO.err;
    if (!err && a.status === "rejected") err = (a.reason && a.reason.message) || "ampliamento non aggiornato";
    if (!err && v.status === "rejected" && o.url) err = "non riesco a controllare la versione: " + ((v.reason && v.reason.message) || "senza rete");
    return { nuova: nv, err, ok: !err }; }
  /* un ridisegno del modulo non fa perdere quello che si sta scrivendo (i campi di testo tornano com'erano); dopo «Aggiungi» si svuotano apposta */
  function tieniCampi(el, fn) { const v = {}; el.querySelectorAll("input[id],textarea[id]").forEach(i => { if (i.type !== "checkbox" && i.type !== "radio") v[i.id] = i.value; });
    const f = document.activeElement && el.contains(document.activeElement) ? document.activeElement.id : ""; fn();
    Object.entries(v).forEach(([id, x]) => { const i = el.querySelector("#" + CSS.escape(id)); if (i && x && i.value !== x) i.value = x; });
    if (f) { const i = el.querySelector("#" + CSS.escape(f)); if (i && document.activeElement !== i) try { i.focus({ preventScroll: true }); } catch (e) {} } }
  const svuotaCampi = el => el.querySelectorAll("input,textarea").forEach(i => { if (i.type !== "checkbox" && i.type !== "radio") i.value = ""; });
  /* doppio tocco: il primo tocco ridisegna (o cambia pagina) e sotto il dito arriva un'altra cosa: il secondo tocco entro 400 ms si ignora. quali = i tasti da guardare:
     per loro basta che il dito trovi altro (il tasto può restare lì sotto, coperto). Il telefono occupato ad aprire la pagina consegna il secondo tocco in ritardo: si guarda anche l'ora in cui è
     stato fatto (e.timeStamp) e, per i tasti che aprono, si conta da quando la pagina nuova è disegnata (due fotogrammi dopo) */
  function guardiaTocchi(mod, quali) { let u = 0, s = 0, n = null, x0 = 0, y0 = 0; mod.addEventListener("click", e => { if (!e.isTrusted || !e.detail) return; /* solo i tocchi veri (non i click da tastiera o dal codice) */ const t = Date.now();
    if ((t - u < 400 || Math.abs(e.timeStamp - s) < 400) && n && (quali ? !n.contains(e.target) : !n.isConnected) && Math.abs(e.clientX - x0) < 24 && Math.abs(e.clientY - y0) < 24) { e.preventDefault(); e.stopPropagation(); return; } /* stesso punto, subito dopo: è il secondo colpo del doppio tocco */
    const b = e.target.closest(quali || "button,input,label,[data-chi],[data-s],[role=button]"); if (b) { u = quali ? Infinity : t; s = e.timeStamp; n = b; x0 = e.clientX; y0 = e.clientY; if (quali) requestAnimationFrame(() => requestAnimationFrame(() => { u = Date.now(); })); } }, true); }
  function uiSezione(el, sez, titolo) {
    stile(); el.classList.add("fm"); const ids = idsSezione(sez), tit = t => { if (typeof titolo === "function") titolo(t); };
    const giro = el.dataset.giro;
    /* moduli ancora in arrivo: subito l'elenco con quelli che ci sono (e «Carico…» per gli altri), mai una pagina vecchia «morta» */
    const serve = sezAperta && ids.includes(sezAperta) ? [sezAperta] : ids; /* un modulo aperto aspetta solo sé stesso */
    if (serve.some(mid => !MODULI[mid])) { if (serve.length === 1 && serve[0] === sezAperta) { el.onclick = null; el.onchange = null; el.innerHTML = `<div class="card"><p class="mut">Carico…</p></div>`; } else elenco(true); }
    Promise.all(serve.map(caricaModulo)).then(() => { if (el.dataset.giro !== giro) return;
      if (sezAperta && MODULI[sezAperta] && ids.includes(sezAperta)) {
        el.onclick = null; el.onchange = null; // i click dentro l'ampliamento sono suoi
        el.innerHTML = `<button class="back" data-a="indietro">‹ ${esc(nomeSezione(sez))}</button>${STATO.altroTelefono && io() !== "r" ? `<div class="card" role="alert"><p style="margin:0;color:inherit">⚠️ <b>Questo telefono non è riconosciuto</b>: quello che scrivi qui resta solo qui e gli altri non lo vedono. In Oggi trovi come sistemare.</p></div>` : ""}<div id="fmMod"></div>`; /* due telefoni con la stessa lettera: l'avviso anche dentro i moduli, dove si scrive */
        el.querySelector('[data-a="indietro"]').onclick = () => { sezAperta = null; uiSezione(el, sez, titolo); rinfrescaDisegno(); };
        firmaModulo = firmaDelModulo(sezAperta);
        tit(MODULI[sezAperta].nome); guardiaTocchi(el.querySelector("#fmMod")); try { MODULI[sezAperta].pagina(el.querySelector("#fmMod")); riapriTendine(el.querySelector("#fmMod"), sezAperta); } catch (e) { el.querySelector("#fmMod").innerHTML = `<div class="card"><p class="mut">Questo modulo ha dati che non riesce a leggere.</p></div>`; } return;
      }
      elenco(false); });
    function elenco(caricando) {
      sezAperta = null; tit(nomeSezione(sez));
      const prop = proprietario(sez), chiVede = sez === "angolo" ? [...new Set(ids.flatMap(partecipanti))].filter(c => c !== "r") : [];
      const altri = sez === "noi" ? [...new Set(ids.flatMap(partecipanti))].filter(c => c !== io() && c !== "r") : [];
      el.innerHTML = (sez === "angolo" ? `<div class="card"><h3>⭐ ${io() === prop || (io() !== "r" && !condivisoCon(prop)) ? "Il tuo angolo" : "L'angolo di " + esc(nome(prop))}</h3><p>${io() === prop || (io() !== "r" && !condivisoCon(prop)) ? (chiVede.filter(c => c !== io()).length ? "Qui ci sono le tue cose: le condividi con " + chiVede.filter(c => c !== io()).map(c => esc(nome(c))).join(" e ") + "." : "Qui ci sono le tue cose.") : io() === "r" ? (chiVede.filter(c => c !== "r").length ? "Lo vedono " + chiVede.filter(c => c !== "r").map(c => esc(nome(c))).join(" e ") + " (e tu, da Regia)." : "") : (chiVede.filter(c => c !== io()).length ? "Lo condividi con " + chiVede.filter(c => c !== io()).map(c => esc(nome(c))).join(", ") + "." : "")}</p></div>` : "") + (sez === "noi" && altri.length ? `<div class="card"><div class="row" style="border:0">${altri.map(av).join("")}<div class="t"><b>Tu e ${esc(altri.map(nome).join(", "))}</b><small>in Family lo vedete solo voi</small></div></div></div>` : "") +
        (ids.length ? ids.map(mid => { const m = MODULI[mid]; if (!m) { const c = CATALOGO.find(x => x.id === mid) || {}; return `<div class="card"><h3>${esc(c.icona || "🧩")} ${esc(c.nome || mid)}</h3>${caricando ? `<p class="mut">Carico…</p>` : `<p class="mut">Non riesco a caricarlo adesso: forse manca la rete.</p><button class="w" data-riprova>Riprova</button>`}</div>`; }
          return `<div class="card" data-sezmod="${esc(mid)}" style="cursor:pointer"><h3>${esc(m.icona || "🧩")} ${esc(m.nome)}</h3><p>Tocca per aprire</p></div>`; }).join("") : `<div class="card"><p>Nessun ampliamento acceso per ora.</p></div>`);
      el.onclick = e => { if (e.target.closest("[data-riprova]")) { uiSezione(el, sez, titolo); return; } const c = e.target.closest("[data-sezmod]"); if (c) { sezAperta = c.dataset.sezmod; uso(sezAperta); uiSezione(el, sez, titolo); rinfrescaDisegno(); SUONI.suona(sezAperta); } };
    }
  }

  /* Regia → Moduli (16/12/2026): ogni modulo si può dare a chiunque. In cima chi ha cosa, poi un modulo per scheda con tutti i nomi */
  let guidaMod = false; /* nella scheda «Messaggi» è aperto il disegno «Come si usa» */
  function uiAmpliamenti(el, catalogo, daCapo) {
    stile(); el.classList.add("fm");
    const tuttoCat = Array.isArray(catalogo) ? catalogo : [], membri = CODICI.filter(k => k !== "r"); setCatalogo(tuttoCat);
    const cat = tuttoCat.filter(m => m && !m.nascosto && !String(m.id).startsWith("_")); /* i moduli tolti dalle app non compaiono */
    const nomeMod = id => { const m = cat.find(x => x.id === id); return m ? (m.icona || "🧩") + " " + m.nome : id; };
    el.innerHTML = `<div class="card"><h3>Moduli</h3><p>Decidi tu chi ha cosa: <b>niente si accende da solo</b>. Tocca un nome per dare o togliere il modulo a quella persona, oppure «tutti». Il tasto pieno vuol dire «ce l'ha». La sua app si aggiorna alla prossima sincronizzazione.</p></div>` +
      (cat.length ? `<div class="card"><h3>Chi ha cosa</h3>${membri.map(k => { const ids = moduliAttivi(k).filter(id => cat.some(m => m.id === id));
        return `<div class="row">${av(k)}<div class="t">${esc(nome(k))}<small>${ids.length ? esc(ids.map(nomeMod).join(" · ")) : "nessun modulo"}</small></div></div>`; }).join("")}</div>` : "") +
      (cat.length ? cat.map(m => `<div class="card"><div class="row"><div class="fm-av" style="background:var(--a)">${esc(m.icona || "🧩")}</div><div class="t"><b>${esc(m.nome)}</b><small>${esc(m.descrizione || "")}</small></div></div>
        <div class="rsvp">${membri.map(k => `<button class="mini ${moduliAttivi(k).includes(m.id) ? "" : "alt"}" data-mod="${esc(m.id)}" data-per="${k}" aria-pressed="${moduliAttivi(k).includes(m.id)}">${esc(nome(k))}</button>`).join("")}<button class="mini alt" data-mod="${esc(m.id)}" data-per="*">${membri.every(k => moduliAttivi(k).includes(m.id)) ? "nessuno" : "tutti"}</button></div>
        ${(() => { const cs = (Array.isArray(m.per) ? m.per : []).filter(k => membri.includes(k) && !moduliAttivi(k).includes(m.id) && (!Array.isArray(m.solo) || m.solo.includes(k))); return cs.length ? `<p class="mut" style="font-size:13px;margin-top:6px">💡 Pensato per ${esc(cs.map(nome).join(", "))}: non ancora assegnato.</p>` : ""; })()}${condivisioni(m.id)}${m.sezione === "noi" && membri.some(k => k !== "a" && moduliAttivi(k).includes(m.id)) ? `<p class="mut" style="font-size:13px;margin-top:6px">⚠️ È un modulo di «Noi due»: chi lo riceve oltre a ${esc(nome("a"))} vede anche quello che ci scrivi tu (non quello di ${esc(nome("a"))}).</p>` : ""}${m.id === "messaggi" && haGuida() ? `<button type="button" class="alt w" data-usa aria-expanded="${guidaMod}">${guidaMod ? "Chiudi" : "? Come si usa"}</button><div class="gd-qua"></div>` : ""}</div>`).join("")
        : `<div class="card"><p>Nessun modulo per ora.</p></div>`);
    const qua = el.querySelector(".gd-qua"); if (guidaMod && qua) FM_DISEGNI.guidaChat(qua, daCapo);
    el.onclick = e => { if (e.target.closest("[data-usa]")) { guidaMod = !guidaMod; uiAmpliamenti(el, catalogo, true); return; }
      const b = e.target.closest("[data-mod]"); if (!b) return; const mid = b.dataset.mod, per = b.dataset.per;
      const chi = per === "*" ? membri : [per], acceso = per === "*" ? !membri.every(k => moduliAttivi(k).includes(mid)) : !moduliAttivi(per).includes(mid);
      chi.forEach(k => { if (scelteRegia(k)[mid] === acceso) return; /* con «tutti»: chi l'ha già tiene la sua data (da lì contano i messaggi nuovi) */ mio.moduli[k] = Object.assign({}, scelteRegia(k), { [mid]: acceso }); mio.moduliT[k] = Object.assign({}, mio.moduliT[k] || {}, { [mid]: oraDopo(OGG(mio.moduliT[k])[mid]) }); });
      salvaMio(); presto(); uiAmpliamenti(el, catalogo); };
  }
  /* chi condivide con chi, per un modulo (riga sotto ai nomi) */
  function condivisioni(mid) {
    if (sezioneDi(mid) === "mio") return `<p class="mut" style="font-size:13px;margin-top:6px">Personale: ognuno vede solo il suo, nella propria app${mid === "turni" ? " (tu vedi i turni degli altri in sola lettura)" : " (in Regia non compare)"}</p>`;
    const on = CODICI.filter(c => c !== "r" && moduliAttivi(c).includes(mid)); if (on.length < 2) return "";
    const coppie = []; on.forEach((x, i) => on.slice(i + 1).forEach(y => { if (insieme(x, y, mid)) coppie.push(nome(x) + " e " + nome(y)); }));
    return `<p class="mut" style="font-size:13px;margin-top:6px">${coppie.length ? "Condiviso tra " + esc(coppie.join(" · ")) : "Ognuno per conto suo (con te)"}</p>`;
  }
  /* ---------- i miei moduli: ciascuno accende e abbina in autonomia ---------- */
  function uiMieiModuli(el) {
    stile(); el.classList.add("fm"); const me = io(), altri = CODICI.filter(c => c !== "r" && c !== me);
    const cat = CATALOGO.filter(m => !String(m.id).startsWith("_") && (!Array.isArray(m.solo) || m.solo.includes(me)));
    el.innerHTML = `<div class="card"><h3>🧩 I miei moduli</h3><p>Accendi quelli che ti servono e scegli con chi condividerli: con una persona li condividi quando l'avete acceso tutti e due e vi siete scelti. Se scegli qualcuno, a lui si accende da solo.</p></div>` +
      (cat.length ? cat.map(m => { const on = moduliAttivi(me).includes(m.id), con = conDi(me, m.id), personale = m.sezione === "mio", ora = partecipanti(m.id).filter(c => c !== me && c !== "r");
        return `<div class="card"><div class="row"><div class="fm-av" style="background:var(--a)">${esc(m.icona || "🧩")}</div><div class="t"><b>${esc(m.nome)}</b><small>${esc(m.descrizione || "")}</small></div><button class="mini ${on ? "" : "alt"}" data-on="${esc(m.id)}">${on ? "Acceso" : "Accendi"}</button></div>
          ${on && !personale && altri.length ? `<p class="q" style="margin:7px 0 4px">Lo condivido con</p><div class="rsvp">${altri.map(c => `<button class="mini ${!con || con.includes(c) ? "" : "alt"}" data-con="${esc(m.id)}" data-per="${c}">${esc(nome(c))}</button>`).join("")}</div>
          <p class="mut" style="font-size:13px;margin-top:6px">${ora.length ? "Ora lo condividi con " + esc(ora.map(nome).join(", ")) : "Per ora solo tu"}</p>` : ""}</div>`; }).join("")
        : `<div class="card"><p class="mut">Carico i moduli…</p></div>`);
    el.onclick = e => {
      const b = e.target.closest("[data-on]"); if (b) { const mid = b.dataset.on, on = !moduliAttivi(me).includes(mid), s = sceltaDi(me, mid);
        mio.scelte[mid] = { on, con: s && Array.isArray(s.con) ? s.con : (on && !moduliAttivi(me).includes(mid) ? [] : null), t: Date.now() };
        salvaMio(); avvisa(); presto(); uiMieiModuli(el); return; }
      const c = e.target.closest("[data-con]"); if (c) { const mid = c.dataset.con, chi = c.dataset.per, prima = conDi(me, mid) || altri.slice(), s = sceltaDi(me, mid) || {};
        const con = prima.includes(chi) ? prima.filter(x => x !== chi) : prima.concat([chi]);
        mio.scelte[mid] = { on: typeof s.on === "boolean" ? s.on : true, con, t: Math.max(Date.now(), (s.t || 0) + 1) };
        salvaMio(); avvisa(); presto(); uiMieiModuli(el); } };
  }

  /* ---------- solo Regia ---------- */
  function uiBacheca(el) {
    stile(); el.classList.add("fm");
    const c = cfg(), dati = tutti;
    if (!c || !c.gist) { el.innerHTML = `<div class="card"><h3>Family non è ancora attiva</h3><p>Vai in «Collegamenti» per creare lo spazio di famiglia con la chiave dell'account GitHub dedicato.</p></div>`; return; }
    el.innerHTML = telefonoHtml() + statoHtml() + `<div class="card">` + CODICI.filter(k => k !== "r").map(k => { const d = dati[k], rqN = d ? (d.rq || []).filter(r => !risDi(r.id)).length : 0;
      return `<div class="row">${av(k)}<div class="t">${esc(nome(k))}<small>${d ? "visto " + ora(d.at) : "non collegato"}</small></div>${rqN ? `<span class="tag acc">${rqN} ${rqN === 1 ? "idea" : "idee"}</span>` : d ? `${Date.now() - (d.at || 0) < 2 * 864e5 ? `<span class="tag ok">attivo</span>` : `<span class="tag">fermo</span>`}` : `<span class="tag">—</span>`}</div>`; }).join("") + `</div>` +
      (prossimaCena() ? `<h2>Prossima cena</h2><div class="card cena"><h3>${/^\p{Extended_Pictographic}/u.test(titoloEv(prossimaCena())) ? "" : "🍝 "}${esc(titoloEv(prossimaCena()))}</h3><p>${quandoTxt(prossimaCena().q)}${prossimaCena().d ? " · 📍 " + esc(prossimaCena().d) : ""}</p><p>${(() => { const c = prossimaCena(), si = Object.entries(risposteCena(c.id)).filter(([, v]) => v && v.s === "si").map(([k]) => nome(k)), n = presenti(c); return n ? n + " " + (n === 1 ? "presente" : "presenti") + (si.length ? ": " + esc(si.join(", ")) : "") : "Nessuno ha ancora risposto «Ci sono»"; })()}</p></div>` : "") +
      "";
  }
  function uiRichiesteRegia(el) {
    stile(); el.classList.add("fm");
    const tutte = richieste();
    const prof = CODICI.filter(k => k !== "r" && tutti[k] && tutti[k].prof && tutti[k].prof.t);
    el.innerHTML = `<h2>Idee e richieste</h2>` + (tutte.length ? tutte.map(r => `<div class="card"><div class="row">${av(r.da)}<div class="t">${esc(nome(r.da))}<small>${ora(r.t)}</small></div>${tagStato(r.ris)}</div><p style="color:inherit;font-size:16px;white-space:pre-wrap">${esc(r.x)}</p>${r.ris && r.ris.r ? `<p>Risposta: ${esc(r.ris.r)}</p>` : ""}
      <input data-rr="${esc(r.id)}" placeholder="Risposta (facoltativa): si salva da sola" value="${esc(r.ris ? r.ris.r : "")}">
      <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px">${["approvata", "costruzione", "pubblicata", "rifiutata"].map(s => `<button class="mini ${r.ris && r.ris.s === s ? "" : "alt"}" data-s="${s}" data-id="${esc(r.id)}">${STATI[s]}</button>`).join("")}<button class="mini alt" data-claude="${esc(r.id)}">Copia per Claude</button></div></div>`).join("") : `<div class="card"><p>Nessuna richiesta.</p></div>`) +
      `<h2>Interessi e tratte</h2>` + (prof.length ? prof.map(k => { const p = tutti[k].prof; return `<div class="card"><div class="row">${av(k)}<div class="t">${esc(nome(k))}<small>aggiornato ${ora(p.t)}</small></div></div>
        ${p.interessi && p.interessi.length ? `<p><b>Interessi:</b> ${p.interessi.map(esc).join(", ")}</p>` : ""}
        ${p.tratte && p.tratte.length ? `<p><b>Tratte:</b> ${p.tratte.map(t => esc(t.n || "") + " (" + (t.pal ? "palina " + esc(t.pal) + (t.lin ? " linea " + esc(t.lin) : "") : esc(t.ind || "")) + ")").join("; ")}</p>` : ""}
        ${p.idea ? `<p><b>Cosa vorrebbe:</b> ${esc(p.idea)}</p>` : ""}
        ${p.linee && p.linee.length ? `<p><b>Linee:</b> ${p.linee.map(l => esc(l.lin) + (l.pal && l.pal.filter(Boolean).length ? " (paline " + l.pal.filter(Boolean).map(esc).join(", ") + ")" : "")).join("; ")}</p>` : ""}
        ${p.pref ? `<p><b>Aspetto e uso:</b> ${Object.entries(p.pref).map(([k, v]) => { const L = { colore: "colore", inizio: "si apre su", evidenza: "in evidenza", testo: "testo", tema: "tema", suoni: "suoni", sfondo: "sfondo" }; const val = Array.isArray(v) ? v.join(", ") : String(v); return esc(L[k] || k) + ": " + (k === "colore" && /^#[0-9a-f]{3,6}$/i.test(val) ? `<span aria-label="${esc(val)}" style="display:inline-block;width:14px;height:14px;border-radius:4px;vertical-align:-2px;background:${esc(val)}"></span>` : esc(val === "true" ? "sì" : val === "false" ? "no" : val)); }).join(" · ")}</p>` : ""}</div>`; }).join("") : `<div class="card"><p>Nessun profilo ancora: arrivano con il primo avvio di ciascuno.</p></div>`);
    /* la risposta scritta si salva uscendo dal campo (prima serviva ritoccare lo stato, e chi non lo sapeva la perdeva) */
    el.onchange = e => { const i = e.target.closest("[data-rr]"); if (!i) return; const r = tutte.find(x => x.id === i.dataset.rr); if (!r || String(i.value).trim() === ((r.ris && r.ris.r) || "")) return;
      rispondi(r.id, (r.ris && r.ris.s) || "nuova", String(i.value).trim()); delete i.dataset.sp; r.ris = { s: (r.ris && r.ris.s) || "nuova", r: String(i.value).trim() };
      let ok = i.nextElementSibling; if (!ok || !ok.classList.contains("fm-ok")) { ok = document.createElement("small"); ok.className = "fm-ok"; ok.setAttribute("role", "status"); ok.style.cssText = "display:block;margin-top:4px;font-weight:700;color:#1e8e3e"; i.after(ok); } ok.textContent = "Risposta salvata ✓"; };
    el.onclick = async e => {
      const b = e.target.closest("[data-s]"); if (b) { const inp = el.querySelector(`[data-rr="${CSS.escape(b.dataset.id)}"]`); rispondi(b.dataset.id, b.dataset.s, inp ? inp.value : ""); uiRichiesteRegia(el); return; }
      const c = e.target.closest("[data-claude]"); if (!c) return;
      const r = tutte.find(x => x.id === c.dataset.claude); if (!r) return;
      const p = (tutti[r.da] || {}).prof || {};
      const testo = `Family — richiesta dall'ingresso ${r.da.toUpperCase()} (${nome(r.da)}), ${new Date(r.t).toLocaleDateString("it-IT")}:\n«${r.x}»\n` +
        (p.interessi && p.interessi.length ? `Interessi dichiarati: ${p.interessi.join(", ")}.\n` : "") +
        `Stato: ${r.ris ? STATI[r.ris.s] : "nuova"}${r.ris && r.ris.r ? " — risposta di Marco: " + r.ris.r : ""}.\n\n` +
        `Repository f6kd4bp6sr-stack/App-trasporti, sorgenti in sorgenti/family/ (leggi README.md). Regole: nessun nome o dato personale nel codice pubblico, gli ingressi si chiamano solo con la lettera; pubblica con python3 sorgenti/family/pubblica.py e poi python3 sorgenti/muoviti/pubblica.py, poi push su main.`;
      try { await navigator.clipboard.writeText(testo); c.textContent = "Copiato ✓"; } catch (er) { c.textContent = "Copia non riuscita"; }
    };
  }
  /* ---------- 🛟 copie di ripristino (solo Regia) ----------
     Una copia è lo spazio di famiglia così com'è su GitHub: i file <lettera>.fm (cifrati), .sig e .pub. Senza la chiave di famiglia è
     illeggibile, quindi il file esportato si può tenere in iCloud o in File. Regia ne salva una al giorno su questo telefono (le
     ultime 10, in IndexedDB) e, a richiesta, la esporta. Ripristinare rimette quei file nello spazio (o in uno spazio nuovo, se quello
     di prima non c'è più): ogni telefono poi riunisce i propri dati più recenti con quelli ripristinati. */
  const DBC = DB + "-copie", FILE_COPIA = /^[a-z]\.(fm|sig|pub)$/, MAX_COPIE = 10;
  const dbCopie = (modo, f) => new Promise(res => { try { const q = indexedDB.open(DBC, 1);
    q.onupgradeneeded = () => { if (!q.result.objectStoreNames.contains("c")) q.result.createObjectStore("c"); };
    q.onsuccess = () => { try { const db = q.result, t = db.transaction("c", modo), r = f(t.objectStore("c")); t.oncomplete = () => { db.close(); res(r ? r.result : true); }; t.onerror = t.onabort = () => { db.close(); res(null); }; } catch (e) { res(null); } };
    q.onerror = () => res(null); } catch (e) { res(null); } });
  const copieElenco = async () => ((await dbCopie("readonly", st => st.getAll())) || []).filter(x => x && x.k && x.files).sort((a, b) => b.t - a.t);
  async function copiaSalva(c) { if (!(await dbCopie("readwrite", st => st.put(c, c.k)))) return false;
    const tutte = await copieElenco(); for (const x of tutte.slice(MAX_COPIE)) await dbCopie("readwrite", st => st.delete(x.k)); return true; }
  const copiaDa = (files, gist, k) => ({ v: 1, k: k || iso(new Date()), t: Date.now(), gist, n: Object.keys(files).filter(f => f.endsWith(".fm")).length, files });
  async function faiCopia(k) { const c = cfg(); if (!c || c.me !== "r") throw new Error("solo Regia"); const g = await gh("/gists/" + c.gist, null, c.token), files = {};
    for (const [fn, f] of Object.entries(g.files || {})) { if (!FILE_COPIA.test(fn)) continue; files[fn] = f.truncated && f.raw_url ? await grezzo(f.raw_url) : f.content; }
    if (!files["r.fm"]) throw new Error("nello spazio manca il file di Regia"); return copiaDa(files, c.gist, k); }
  /* dalla sincronizzazione di Regia, una volta al giorno: i file sono già stati scaricati */
  function copiaDelGiorno(F, testi, gist) { try { const oggi = iso(new Date()); if (jget(K("copiaG"), "") === oggi) return; const files = {};
    for (const [fn, f] of Object.entries(F)) { if (!FILE_COPIA.test(fn)) continue; const x = fn.endsWith(".fm") ? testi[fn[0]] : f.content; if (typeof x === "string" && x) files[fn] = x; }
    if (!files["r.fm"]) return; copiaSalva(copiaDa(files, gist)).then(ok => { if (ok) jset(K("copiaG"), oggi); }).catch(e => nota(e, "copia del giorno")); } catch (e) { nota(e, "copia del giorno"); } }
  function copiaValida(x) { if (!x || typeof x !== "object" || x.v !== 1 || !x.files || typeof x.files !== "object") return null; const files = {};
    for (const [fn, v] of Object.entries(x.files)) { if (!FILE_COPIA.test(fn) || typeof v !== "string" || !v || v.length > 8e6) return null; files[fn] = v; }
    return files["r.fm"] ? { v: 1, k: String(x.k || "").slice(0, 40), t: +x.t || 0, gist: String(x.gist || ""), n: Object.keys(files).filter(f => f.endsWith(".fm")).length, files } : null; }
  async function esportaCopia(x) { const nomeF = "family-copia-" + iso(new Date(x.t || Date.now())) + ".json", txt = JSON.stringify(x);
    try { const f = new File([txt], nomeF, { type: "application/json" }); if (navigator.canShare && navigator.canShare({ files: [f] })) { await navigator.share({ files: [f], title: "Copia di ripristino di Family" }); return; } } catch (e) { if (e && e.name === "AbortError") return; }
    const a = document.createElement("a"), u = URL.createObjectURL(new Blob([txt], { type: "application/json" })); a.href = u; a.download = nomeF; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000); }
  async function ripristinaCopia(x) { const c = cfg(); if (!c || c.me !== "r") throw new Error("solo Regia"); const v = copiaValida(x); if (!v) throw new Error("questo file non è una copia di Family");
    try { if (!pulisci(await decifra(v.files["r.fm"], c.key))) throw 0; } catch (e) { throw new Error("questa copia è di uno spazio con un'altra chiave di famiglia"); }
    /* prima di toccare lo spazio, una copia di com'è adesso (se si riesce a leggerlo) */
    let esiste = true; try { await copiaSalva(await faiCopia("prima-del-ripristino-" + Date.now())); } catch (e) { if (e.status === 404) esiste = false; else if (e.status) throw e; }
    const files = {}; Object.keys(v.files).forEach(fn => { files[fn] = { content: v.files[fn] }; });
    if (esiste) await gh("/gists/" + c.gist, { method: "PATCH", body: JSON.stringify({ files }) }, c.token);
    else { const g = await gh("/gists", { method: "POST", body: JSON.stringify({ description: "fm " + b64u(rnd(6)), public: false, files }) }, c.token); setCfg(Object.assign({}, c, { gist: g.id })); }
    ultimoPush = ""; jset(K("hash"), ""); await sync(); return { nuovo: !esiste, n: v.n }; }
  async function uiCopie(box) { const tutte = await copieElenco(), quando = t => { const d = new Date(t); return giornoLabel(iso(d)) + ", " + String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"); };
    box.innerHTML = tutte.length ? tutte.map(x => `<div class="row"><div class="t">${esc(quando(x.t))}<small>${x.n} ${x.n === 1 ? "ingresso" : "ingressi"} · ${Math.max(1, Math.round(JSON.stringify(x.files).length / 1024))} kB${String(x.k).startsWith("prima-") ? " · prima di un ripristino" : ""}</small></div><button class="mini alt" data-cexp="${esc(x.k)}">⬆︎ Esporta</button><button class="mini alt" data-crip="${esc(x.k)}">↩︎ Ripristina</button></div>`).join("")
      : `<p class="mut">Ancora nessuna copia su questo telefono: la prima si salva alla prossima sincronizzazione.</p>`; }
  const LINK_FATTI = {}; // l'ultimo link creato per ogni lettera: «Copia» e «Invia…» danno lo stesso invito mostrato nel QR
  function uiCollegamenti(el, qrcode) {
    stile(); el.classList.add("fm");
    const c = cfg();
    if (!c || !c.gist) {
      el.innerHTML = `<div class="card"><h3>Crea lo spazio di famiglia</h3><p>1. Su GitHub entra con l'account <b>dedicato a Family</b> (non quello delle tue app).</p><p>2. Tocca qui: la chiave è già impostata con il solo permesso «gist» e senza scadenza da scegliere tu.</p><a class="btn" style="display:block;margin:5px 0" href="https://github.com/settings/tokens/new?scopes=gist&description=Family" target="_blank" rel="noopener">Crea la chiave su GitHub ↗</a><p>3. Copia la chiave (inizia con ghp_) e incollala qui. Al resto pensa Regia: spazio cifrato e codici per tutti.</p><input id="fmTok" type="password" autocomplete="off" placeholder="ghp_… oppure github_pat_…"><button class="w" data-a="crea">Crea lo spazio cifrato</button><p id="fmErr" class="mut"></p></div>
        <div class="card"><h3>Hai già uno spazio di famiglia?</h3><p>Incolla il codice di riserva di Regia, oppure il collegamento per l'iPad: tutto torna com'era.</p><textarea id="fmRip" placeholder="FM1:…" style="min-height:60px"></textarea><button class="w alt" data-a="ripristina">Ripristina Regia</button><p id="fmRipEr" class="mut" role="status" aria-live="polite"></p></div>`;
      el.onclick = async e => { const er = el.querySelector("#fmErr");
        if (e.target.closest('[data-a="ripristina"]')) { const re = el.querySelector("#fmRipEr"); re.textContent = "Ripristino…"; try { await collega(el.querySelector("#fmRip").value, "r"); uiCollegamenti(el, qrcode); } catch (x) { re.textContent = "Non riuscito: " + x.message; } return; } /* il messaggio sotto il suo tasto, non nella scheda di sopra */
        if (!e.target.closest('[data-a="crea"]')) return; er.textContent = "Creo lo spazio…";
        try { await creaSpazio(el.querySelector("#fmTok").value); uiCollegamenti(el, qrcode); } catch (x) { er.textContent = "Non riuscito: " + x.message; } };
      return;
    }
    /* rinnovato da un altro telefono di Regia (iPad), con la chiave GitHub di prima o con una nuova, oppure cancellato: qui si incolla il codice nuovo */
    const chiaveVecchia = STATO.err === "chiave GitHub non valida", perso = chiaveVecchia || STATO.err === "spazio di famiglia non trovato";
    el.innerHTML = statoHtml() + (perso ? `<div class="card" role="alert" style="border:2px solid #dc2626"><h3>${chiaveVecchia ? "La chiave GitHub non vale più" : "Lo spazio di famiglia non si trova più"}</h3><p>Se hai rinnovato lo spazio da un altro tuo telefono, incolla qui il suo <b>nuovo codice di riserva</b> (Collegamenti → Sicurezza su quel telefono) o un collegamento nuovo di «iPad di Marco». <b>Non</b> toccare «Rinnova lo spazio» qui: la famiglia si dividerebbe in due. ${chiaveVecchia ? "Se invece hai solo rigenerato la chiave, mettila da «Rinnova lo spazio», in Sicurezza." : "Se invece lo spazio è stato cancellato, usa la «🛟 Copia di ripristino» qui sotto."}</p><textarea id="fmRip2" placeholder="FM1:…" style="min-height:60px"></textarea><button class="w" data-a="ripristina2">Usa il nuovo codice</button><p id="fmRip2E" class="mut" role="status"></p></div>` : "") + `<div class="card"><h3>Spazio di famiglia attivo</h3><p>${c.account ? "Account " + esc(c.account) + ". " : ""}I dati su GitHub sono cifrati: senza codice di collegamento sono illeggibili.</p></div>
      <div class="card"><div class="row">${av("r")}<div class="t">La mia foto<small>accanto al nome di Marco</small></div><label class="btn mini file">Cambia<input type="file" accept="image/*" id="fmPf"></label></div></div>
      <div class="card"><h3>📱 iPad di Marco</h3><p>Muoviti, le tue pagine e Regia anche sull'iPad, con gli stessi dati di qui.</p><button class="w alt" data-qr="r">Mostra il collegamento per l'iPad</button><div data-out="r"></div></div><h2>Membri</h2>` +
      CODICI.filter(k => k !== "r").map(k => `<div class="card"><div class="row">${av(k)}<div class="t">Ingresso ${k.toUpperCase()}<small>${tutti[k] ? "collegato · versione " + esc((tutti[k].ver || "").slice(0, 6)) : "non collegato"}</small></div></div>
        <div class="row" style="border:0;padding-top:0"><input data-nome="${k}" placeholder="Nome" value="${esc(mio.nomi[k] || "")}" maxlength="30"><label class="btn mini file">Foto<input type="file" accept="image/*" data-foto="${k}"></label></div>
        ${tutti[k] && tutti[k].prof && (tutti[k].prof.nome || tutti[k].prof.foto) ? `<p class="mut">Ha scelto ${[tutti[k].prof.nome ? "il nome «" + esc(tutti[k].prof.nome) + "»" : "", tutti[k].prof.foto ? "la sua foto" : ""].filter(Boolean).join(" e ")}: vale la sua scelta.</p>` : ""}
        ${STATO.nuoveChiavi[k] ? `<div class="card" style="border-color:#ff9f0a"><p style="color:inherit">⚠️ Il file di questo ingresso è firmato con una chiave nuova (telefono nuovo o ricollegato?). Finché non la accetti i suoi dati restano quelli di prima.</p><button class="mini" data-accchiave="${k}">Accetta la chiave nuova</button></div>` : ""}
        <button class="w alt" data-qr="${k}">Mostra il link di installazione</button><div data-out="${k}"></div><div data-azbox>${tutti[k] || mio.chiavi[k] ? `<button class="w alt" data-azzera="${k}">🧹 Riparti da zero</button>` : ""}</div><div class="mut" data-azz="${k}" role="status"></div></div>`).join("") +
      `<h2>Prova la consegna</h2><div class="card" id="fmProva"><h3>🧪 Link di prova</h3><p>Ripete la consegna com'è davvero: QR, Safari, icona sulla schermata Home, benvenuto e collegamento. Usa una famiglia finta: non occupa l'ingresso di nessuno e non tocca i dati veri. Per provare usa questo, non i link qui sopra.</p>
        <label class="mut" for="fmPrK" style="display:block;margin:6px 0 3px">Quale app vuoi provare</label><select id="fmPrK" style="width:100%;min-height:44px;font-size:16px">${CODICI.filter(k => k !== "r").map(k => `<option value="${k}">${k.toUpperCase()} · ${esc(nome(k))}</option>`).join("")}</select>
        <button class="w alt" data-a="provaLink">Mostra il link di prova</button><div id="fmPrOut"></div></div>${window.FM_MEZZI ? `<h2>Mezzi in tempo reale</h2><div id="fmMzProva"></div>` : ""}
      <h2>Sicurezza</h2><div class="card"><p>Telefono perso: rigenera la chiave su GitHub (account dedicato), poi «Rinnova lo spazio» e ricollega tutti con i nuovi codici. Il vecchio spazio viene cancellato.</p><button class="w alt" data-a="rinnova">Rinnova lo spazio</button><p id="fmErr" class="mut"></p></div>
      <div class="card"><h3>🛟 Copia di ripristino</h3><p>Una volta al giorno Regia salva su questo telefono una copia dello spazio di famiglia (le ultime ${MAX_COPIE}). Se lo spazio viene cancellato o rovinato, da qui lo rimetti com'era. Le copie sono cifrate: senza la chiave di famiglia sono illeggibili, quindi il file esportato si può tenere in File o in iCloud.</p>
        <div id="fmCopie"><p class="mut">…</p></div><button class="w alt" data-a="copiaOra">Salva una copia adesso</button><label class="btn w alt file" style="display:block;text-align:center">Ripristina da un file esportato<input type="file" accept="application/json,.json" id="fmCopiaFile"></label><p id="fmCopieErr" class="mut"></p></div>
      <div class="card"><h3>Codice di riserva di Regia</h3><p>Serve a ripristinare Regia su questo o su un altro iPhone.</p><button class="w alt" data-a="riserva">Mostra il codice di riserva</button><div id="fmRis"></div></div><h2>Versioni</h2><div id="fmVer"></div>`;
    if (window.FM_MEZZI) FM_MEZZI.scheda(el.querySelector("#fmMzProva")); /* 🚍 prova delle posizioni dei mezzi (mezzi.js, solo in Regia) */
    uiVersioni(el.querySelector("#fmVer"), "Regia " + String(window.FM_VER || "").slice(0, 6)); el.querySelector("#fmVer").classList.remove("fm");
    uiCopie(el.querySelector("#fmCopie")).catch(() => {});
    const esitoCopie = t => { const p = el.querySelector("#fmCopieErr"); if (p) p.textContent = t; };
    const ripristina = async x => { if (!confirm("Ripristinare questa copia? I file dello spazio tornano com'erano in quel momento; ogni telefono poi vi riunisce i propri dati più recenti.")) return; esitoCopie("Ripristino…");
      try { const r = await ripristinaCopia(x); uiCollegamenti(el, qrcode); alert(r.nuovo ? "Fatto. Lo spazio di prima non c'era più: ne è stato creato uno nuovo. Ricollega tutti con i nuovi link di installazione (i loro dati restano)." : "Fatto: spazio ripristinato (" + r.n + " " + (r.n === 1 ? "ingresso" : "ingressi") + "). Gli altri telefoni si riallineano alla prossima apertura."); } catch (e) { esitoCopie("Non riuscito: " + (e.message || e)); } };
    el.onchange = async e => {
      if (e.target.id === "fmCopiaFile" && e.target.files[0]) { const f = e.target.files[0]; e.target.value = ""; let x = null; try { if (f.size > 3e7) throw 0; x = JSON.parse(await f.text()); } catch (q) {} if (!copiaValida(x)) { esitoCopie("Questo file non è una copia di Family."); return; } await ripristina(x); return; }
      if (e.target.id === "fmPf" && e.target.files[0]) { await impostaFotoProfilo(e.target.files[0]); uiCollegamenti(el, qrcode); }
      const f = e.target.closest("[data-foto]"); if (f && f.files[0]) { mio.fotoIniz[f.dataset.foto] = await quadrata(f.files[0]); tocca("fotoIniz", f.dataset.foto); salvaMio(); avvisa(); presto(); uiCollegamenti(el, qrcode); } };
    el.oninput = e => { const n = e.target.closest("[data-nome]"); if (!n) return; const v = String(n.value).trim(), altro = v && CODICI.find(j => j !== n.dataset.nome && String(nome(j)).toLowerCase() === v.toLowerCase());
      let av = n.parentNode.querySelector(".fm-doppio"); if (altro) { if (!av) { av = document.createElement("small"); av.className = "fm-doppio"; av.setAttribute("role", "alert"); av.style.cssText = "flex:1 0 100%;color:#c0392b;font-weight:700"; n.parentNode.appendChild(av); } av.textContent = "«" + v + "» è già il nome di " + (altro === "r" ? "Regia" : "un altro ingresso (" + altro.toUpperCase() + ")") + ": scegline un altro, questo non lo salvo."; return; } /* due persone con lo stesso nome: chi l'aveva scelto lo perdeva */
      if (av) av.remove(); impostaNome(n.dataset.nome, n.value); }; /* segna anche quando è cambiato: con due dispositivi di Regia vince l'ultimo, non si rimbalzano */
    el.onclick = async e => {
      if (e.target.closest('[data-a="ripristina2"]')) { const er = el.querySelector("#fmRip2E"); er.textContent = "Mi ricollego…"; try { await collega(el.querySelector("#fmRip2").value, "r"); await sync(); uiCollegamenti(el, qrcode); } catch (x) { er.textContent = "Non riuscito: " + x.message; } return; }
      const q = e.target.closest("[data-qr]");
      if (q) { const k = q.dataset.qr, out = el.querySelector(`[data-out="${k}"]`); out.innerHTML = `<p class="mut">Preparo il link…</p>`;
        let link = ""; try { link = await linkInstallazione(k); } catch (x) { out.innerHTML = `<p class="mut">Non riuscito: ${esc(x.message || x)}. Serve internet: riprova.</p>`; return; }
        LINK_FATTI[k] = link; const cod = link.slice(link.indexOf("#") + 1);
        let svg = ""; try { const g = qrcode(0, "L"); g.addData(link); g.make(); svg = g.createSvgTag(3, 2); } catch (x) {}
        const ipad = k === "r";
        out.innerHTML = `<p class="mut">${ipad ? `<b>Collegamento per il tuo iPad</b>: inquadralo con la Fotocamera dell'iPad (oppure copia il link e aprilo in Safari sull'iPad), poi segui i passi della pagina. Aperta dall'icona, l'app si collega da sola.` : `<b>Link personale di ${esc(nome(k))}</b>: inquadralo con la Fotocamera dell'iPhone (oppure apri il link in Safari), poi Condividi → «Aggiungi alla schermata Home». Con iOS 27 Condividi può essere nascosto: si tiene premuto sull'indirizzo, o si tocca il tasto alla sua sinistra. Aperta dall'icona, l'app si collega da sola.`}</p><div class="qr">${svg}</div>
          <div style="display:flex;gap:6px;margin-top:6px"><button class="mini" data-copia="${k}">Copia il link</button>${navigator.share && !ipad ? `<button class="mini alt" data-invia="${k}">Invia…</button>` : ""}</div>
          <p class="mut">${ipad ? `Vale una volta sola e fino alle ${ora(+jget(K("ipad"), 0)).slice(-5)}. Apre tutta la famiglia, Regia compresa: usalo solo tu, non mandarlo a nessuno. Se tocchi di nuovo il tasto, quello di prima smette di funzionare.` : `Vale una volta sola e per ${GIORNI_INVITO} giorni: appena l'app si collega non apre più niente, e se tocchi di nuovo «Mostra il link» quello di prima smette di funzionare. Finché non viene usato apre la famiglia: mostralo di persona o mandalo solo a lui o lei.`}</p>
          <details><summary class="mut">Codice da incollare a mano</summary><p class="code">${esc(cod)}</p></details>`; return; }
      if (e.target.closest('[data-a="provaLink"]')) { const k = el.querySelector("#fmPrK").value, out = el.querySelector("#fmPrOut"); out.innerHTML = `<p class="mut">Preparo il link…</p>`;
        let link = ""; try { link = await linkProva(k); } catch (x) { out.innerHTML = `<p class="mut">Non riuscito: ${esc(x.message || x)}. Serve internet: riprova.</p>`; return; }
        LINK_FATTI.prova = link; let svg = ""; try { const g = qrcode(0, "L"); g.addData(link); g.make(); svg = g.createSvgTag(3, 2); } catch (x) {}
        out.innerHTML = `<p class="mut"><b>Prova con l'app ${k.toUpperCase()}</b>: inquadra il QR con la Fotocamera di un iPhone (anche il tuo, col QR aperto su un altro schermo), poi segui le istruzioni della pagina.</p><div class="qr">${svg}</div>
          <div style="display:flex;gap:6px;margin-top:6px"><button class="mini" data-a="provaCopia">Copia il link</button>${navigator.share ? `<button class="mini alt" data-a="provaInvia">Invia…</button>` : ""}</div>
          <p class="mut">Sull'iPhone che stai usando: «Copia il link», poi incollalo in Safari. Vale ${GIORNI_PROVA} giorni, anche più volte. A prova finita tieni premuta l'icona sulla Home e toglila.</p>`; return; }
      const pcp = e.target.closest('[data-a="provaCopia"]'); if (pcp) { try { await navigator.clipboard.writeText(LINK_FATTI.prova); pcp.textContent = "Copiato ✓"; } catch (x) { pcp.textContent = "Copia non riuscita"; } return; }
      if (e.target.closest('[data-a="provaInvia"]')) { try { await navigator.share({ title: "Family · prova", text: "Prova di consegna di Family: apri in Safari", url: LINK_FATTI.prova }); } catch (x) {} return; }
      const ac = e.target.closest("[data-accchiave]"); if (ac) { const k = ac.dataset.accchiave; if (mio.chiavi[k]) { const ve = OGG(jget(K("vecchie"), {})); ve[k] = mio.chiavi[k]; jset(K("vecchie"), ve); } mio.chiavi[k] = STATO.nuoveChiavi[k]; tocca("chiavi", k); delete STATO.nuoveChiavi[k]; salvaMio(); await sync(); uiCollegamenti(el, qrcode); return; }
      const az = e.target.closest("[data-azzera]"); if (az) { const k = az.dataset.azzera, esito = t => { const p = el.querySelector(`[data-azz="${k}"]`); if (p) p.textContent = t; };
        if (!confirm(`Far ripartire da zero l'app ${k.toUpperCase()} (${nome(k)})?\n\nSi cancella quello che ha scritto: profilo, foto, linee, appuntamenti, risposte, dati dei suoi moduli. Il telefono collegato adesso si svuota alla prossima apertura.\n\nRestano il nome, i moduli e la lettera che hai scelto tu. Non si può annullare.`)) return;
        az.disabled = true; esito("Azzero…"); try { await azzeraIngresso(k); uiCollegamenti(el, qrcode); esito("Fatto: adesso è «non collegato». Tocca «Mostra il link di installazione» per la consegna."); } catch (x) { az.disabled = false; esito("Non riuscito: " + (x.message || x) + ". Riprova."); } return; }
      const cp = e.target.closest("[data-copia]"); if (cp) { try { await navigator.clipboard.writeText(LINK_FATTI[cp.dataset.copia] || await linkInstallazione(cp.dataset.copia)); cp.textContent = "Copiato ✓"; } catch (x) { cp.textContent = "Copia non riuscita"; } return; }
      const iv = e.target.closest("[data-invia]"); if (iv) { try { await navigator.share({ title: "Family", text: "La tua Family: apri in Safari e aggiungi alla schermata Home 🎁", url: LINK_FATTI[iv.dataset.invia] || await linkInstallazione(iv.dataset.invia) }); } catch (x) {} return; }
      if (e.target.closest('[data-a="copiaOra"]')) { esitoCopie("Salvo…"); try { const x = await faiCopia("a-mano-" + Date.now()); if (!(await copiaSalva(x))) throw new Error("questo telefono non riesce a conservarla"); await uiCopie(el.querySelector("#fmCopie")); esitoCopie("Copia salvata. Con «⬆︎ Esporta» la metti anche in File o in iCloud."); } catch (q) { esitoCopie("Non riuscito: " + (q.message || q)); } return; }
      const cx = e.target.closest("[data-cexp],[data-crip]"); if (cx) { const k = cx.dataset.cexp || cx.dataset.crip, x = (await copieElenco()).find(y => y.k === k); if (!x) return; if (cx.dataset.cexp) { try { await esportaCopia(x); } catch (q) { esitoCopie("Esportazione non riuscita."); } } else await ripristina(x); return; }
      const ris = e.target.closest('[data-a="riserva"]'); if (ris) { const o = el.querySelector("#fmRis"); o.innerHTML = `<p class="mut">Conservalo nelle Note protette o nel Portachiavi: se l'iPhone perde i dati di Muoviti, lo incolli in Collegamenti e Regia torna com'era, senza ricollegare nessuno. Non mandarlo a nessuno.</p><p class="code">${esc(codiceCollegamento("r"))}</p><button class="w alt" data-a="copiaris">Copia il codice intero</button>`; return; }
      if (e.target.closest('[data-a="copiaris"]')) { const b = e.target.closest('[data-a="copiaris"]'); try { await navigator.clipboard.writeText(codiceCollegamento("r")); b.textContent = "Copiato ✓ (FM1: compreso)"; } catch (x) { b.textContent = "Non copiato: tieni premuto sul codice e scegli «Seleziona tutto»"; } return; }
      if (e.target.closest('[data-a="rinnova"]')) { if (!confirm("Rinnovare lo spazio? Tutti dovranno ricollegarsi.")) return; const tok = prompt("Chiave GitHub (anche nuova) dell'account dedicato a Family:"); if (!tok) return;
        const er = el.querySelector("#fmErr"); er.textContent = "Rinnovo…"; try { await creaSpazio(tok); uiCollegamenti(el, qrcode); } catch (x) { er.textContent = "Non riuscito: " + x.message; } }
    };
  }
  const giornoIso = d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  /* Numeri d'uso, per le statistiche di Regia. Senza argomento: un'apertura dell'app, per giorno (90 giorni). Con una voce (dal 25/12/2026):
     una pagina o un modulo aperto, contato nella settimana in corso (sett: { lunedì: { voce: n } }). Restano le quattordici settimane più
     recenti, a numero e non a data: l'orologio del telefono può essere sbagliato (una data cambiata per un gioco) e non deve cancellare
     settimane vere; quali guardare lo decide la pagina di Regia, col suo orologio. Non si contano
     Oggi né gli elenchi dei moduli; Regia e un'app senza collegamento non contano niente. Mai l'ora, mai quello che si legge o si scrive. */
  const lunedi = (d, prima) => { const x = new Date(d); x.setHours(12, 0, 0, 0); x.setDate(x.getDate() - (x.getDay() + 6) % 7 - 7 * (prima || 0)); return giornoIso(x); };
  function uso(voce) {
    if (!io() || io() === "r") return;
    const u = mio.uso && typeof mio.uso === "object" ? mio.uso : (mio.uso = { g: {}, s: {} }); u.g = u.g || {};
    if (voce === undefined) { const k = giornoIso(new Date()); u.g[k] = (u.g[k] || 0) + 1; const giorni = Object.keys(u.g).sort(); giorni.slice(0, Math.max(0, giorni.length - 90)).forEach(x => delete u.g[x]); salvaMio(); return; }
    if (voce === "casa" || Object.keys(SEZIONI).includes(voce) || !VOCE_USO.test(voce)) return;
    const w = lunedi(new Date()); u.sett = OGG(u.sett); const s = u.sett[w] = OGG(u.sett[w]); s[voce] = (+s[voce] || 0) + 1;
    Object.keys(u.sett).sort().slice(0, -14).forEach(x => delete u.sett[x]); salvaMio();
  }
  /* ---------- statistiche (solo Regia) ----------
     Pagina a quadretti (25/12/2026): la famiglia a colpo d'occhio (14 giorni, il numero delle aperture dentro ogni quadretto) e che cosa
     si usa, settimana per settimana. Chi è aperto e il periodo scelto stanno qui, perché la pagina si ridisegna a ogni sincronizzazione.
     o.pubblicata: la versione pubblicata degli ingressi, se si è riusciti a leggerla; o.vai(pagina): porta a un'altra pagina di Regia. */
  const statAperti = new Set(); let statPeriodo = 1;
  const PAGINE_USO = new Map([["trasporti", "🚋 Muoviti"], ["calendario", "🗓️ Calendario"], ["messaggi", "💬 Messaggi"], ["guida", "📖 Come funziona"], ["idee", "💡 Le mie idee"], ["imp", "⚙️ Impostazioni"]]);
  function uiStatistiche(el, o) {
    stile(); el.classList.add("fm"); o = o || {};
    const membri = CODICI.filter(k => k !== "r"), oggi = new Date(), isoOggi = giornoIso(oggi), lun = (oggi.getDay() + 6) % 7, vai = typeof o.vai === "function";
    const fa = n => { const d = new Date(oggi); d.setHours(12, 0, 0, 0); d.setDate(d.getDate() - n); return d; }, giorni = [...Array(14)].map((_, i) => fa(13 - i));
    const mezza = t => { const d = new Date(t); d.setHours(0, 0, 0, 0); return d.getTime(); }, num = v => Math.max(0, Math.round(+v || 0));
    const msgIn7 = d => (Array.isArray(d.msgs) ? d.msgs : []).filter(m => m && m.a === CHAT && m.t > Date.now() - 7 * 864e5).length;
    const nomeVoce = v => PAGINE_USO.get(v) || (c => c ? (c.icona || "🧩") + " " + c.nome : "")(CATALOGO.find(x => x.id === v)); /* una voce senza nome (modulo tolto, dato rovinato) non si mostra */
    const ANCORA = "Ancora nessuna apertura contata: pagine e moduli si contano dal 25/12/2026, sui telefoni aggiornati."; /* non dice che il telefono non è aggiornato: può esserlo, e nessuno ha ancora aperto niente */
    const plur = (n, uno, tanti) => n + " " + (n === 1 ? uno : tanti);
    const P = membri.map(k => { const d = tutti[k] || null, u = OGG(d && d.uso), g = OGG(u.g), sett = OGG(u.sett), at = +(d && d.at) || 0, conta = Object.keys(sett).length > 0;
      const val = x => num(g[giornoIso(x)]), somma = (da, n) => [...Array(n)].reduce((s, _, i) => s + val(fa(da + i)), 0), ult = at > 0 ? giornoIso(new Date(at)) : "";
      const voci = n => { const tot = {}; [...Array(n)].forEach((_, i) => { const m = OGG(sett[lunedi(oggi, i)]); Object.keys(m).forEach(v => { const q = num(m[v]); if (q && nomeVoce(v)) tot[v] = (tot[v] || 0) + q; }); }); return tot; };
      const aperti = voci(13); /* le tredici settimane che la pagina guarda: un'apertura più vecchia non conta */
      return { k, d, at, val, conta, voci, muto: x => !ult || giornoIso(x) > ult, fermo: ult ? Math.max(0, Math.round((mezza(oggi) - mezza(at)) / 864e5)) : null,
        a7: somma(0, 7), p7: somma(7, 7), in30: [...Array(30)].filter((_, i) => val(fa(i))).length, vecchia: !!(d && o.pubblicata && d.ver && d.ver !== o.pubblicata),
        mai: d && conta ? moduliAttivi(k).filter(id => CATALOGO.some(c => c.id === id) && !aperti[id]) : [], /* accesi e senza aperture contate: solo per chi ha già cominciato a contare */
        idee: d ? (Array.isArray(d.rq) ? d.rq : []).filter(r => r && !risDi(r.id)).length : 0,
        msg7: d && haMessaggi(k) ? msgIn7(d) : -1 }; }); /* -1: non ha la chat, dei suoi messaggi non si dice niente */
    const cella = (x, v, og) => x.muto(v) ? `<i class="nn${og ? " og" : ""}"></i>` : (n => `<i class="${[n >= 6 ? "q3" : n >= 3 ? "q2" : n ? "q1" : "", og ? "og" : ""].filter(Boolean).join(" ")}">${n ? Math.min(99, n) : "·"}</i>`)(x.val(v));
    const colonne = f => giorni.map((v, i) => (i === 7 ? "<span></span>" : "") + f(v)).join("");
    const ordina = tot => Object.values(tot).sort((a, b) => b.n - a.n || (a.v < b.v ? -1 : 1));
    const righe = (L, conChi) => { const m = Math.max(1, ...L.map(x => x.n));
      return L.map(x => `<div class="st-b" data-voce="${esc(x.v)}"><span class="st-v">${esc(nomeVoce(x.v))}</span><span class="ch">${conChi ? x.chi.map(k => `<span class="chi" style="--k:${COLORI[k]}" title="${esc(nome(k))}">${esc(iniziale(k))}</span>`).join("") : ""}<b>${x.n}</b></span><span class="tr"><u style="width:${Math.max(2, Math.round(x.n / m * 100))}%"></u></span></div>`).join(""); };
    const stato = x => !x.d ? "non collegato" : STATO.scartati[x.k] ? "⚠️ dati scartati" : x.fermo === null ? "nessun segnale" : x.fermo >= 2 ? (x.fermo >= 7 ? "⚠️ " : "") + "nessun segnale da " + x.fermo + " giorni" : `<b>${x.a7}</b> in 7 giorni` + (x.vecchia ? " · app da aggiornare" : "");
    const dettaglio = x => { if (!x.d) return `<div class="st-d"><p class="st-x">Non è ancora collegato: il collegamento si fa di persona, da Regia.</p>${vai ? `<div class="st-az"><button type="button" data-st-vai="collega">🔗 Il collegamento</button></div>` : ""}</div>`;
      const L = ordina(Object.entries(x.voci(4)).map(([v, n]) => ({ v, n, chi: [] }))), quando = new Date(x.at), tel = [];
      if (o.pubblicata && x.d.ver) tel.push(x.vecchia ? "App da aggiornare: si aggiorna da sola alle prossime aperture" : "App aggiornata");
      tel.push((tel.length ? "u" : "U") + "ltimo segnale " + (x.fermo === null ? "mai arrivato" : x.fermo === 0 ? "oggi" : x.fermo === 1 ? "ieri" : x.fermo + " giorni fa (" + quando.getDate() + "/" + (quando.getMonth() + 1) + ")"));
      return `<div class="st-d"><div class="st-3"><div><b>${x.a7}</b>${x.a7 === 1 ? "apertura" : "aperture"} in 7 giorni</div><div><b>${x.p7}</b>nei 7 giorni prima</div><div><b>${x.in30} su 30</b>giorni in cui l'ha aperta</div></div>
        <h5>Le ultime cinque settimane</h5><div class="st-k"><em></em>${["L", "M", "M", "G", "V", "S", "D"].map(g => `<em>${g}</em>`).join("")}${[...Array(35)].map((_, i) => { const n = lun + 28 - i; return (i % 7 ? "" : `<em class="d">${fa(n).getDate()} ${MESI3[fa(n).getMonth()]}</em>`) + (n < 0 ? `<i class="fu"></i>` : cella(x, fa(n), n === 0)); }).join("")}</div>
        <h5>Che cosa apre, in 4 settimane</h5>${L.length ? righe(L, false) : `<p class="st-x">${x.conta ? "Niente nelle ultime 4 settimane." : ANCORA}</p>`}
        ${x.mai.length ? `<p class="st-x st-mai">${x.mai.length === 1 ? "Acceso" : "Accesi"}, nessuna apertura contata: ${x.mai.map(id => `<b>${esc(nomeVoce(id))}</b>`).join(", ")}</p>` : ""}
        <p class="st-x st-tel">📱 ${tel.join(" · ")}${x.idee ? `<br>💡 ${plur(x.idee, "idea ancora aperta", "idee ancora aperte")}` : ""}${x.msg7 >= 0 ? `<br>💬 ${plur(x.msg7, "messaggio", "messaggi")} in 7 giorni` : ""}</p>
        ${STATO.scartati[x.k] ? `<p class="st-x">⚠️ Ultimi dati scartati: firma non valida o chiave nuova (vedi Collegamenti).</p>` : ""}
        ${vai ? `<div class="st-az"><button type="button" data-st-vai="ampliamenti">🧩 I suoi moduli</button><button type="button" data-st-vai="collega">🔗 Il collegamento</button></div>` : ""}</div>`; };
    const riga = x => { const ap = statAperti.has(x.k), st = stato(x);
      return `<div class="st-p${ap ? " st-w" : ""}" data-st="${x.k}"><button type="button" class="st-r" data-st-apri="${x.k}" aria-expanded="${ap}" aria-label="${esc(nome(x.k) + ": " + st.replace(/<[^>]+>/g, ""))}"><span class="nm">${av(x.k)}<span class="st-nome">${esc(nome(x.k))}</span><small class="st-stato">${st}</small><u aria-hidden="true">${ap ? "⌃" : "›"}</u></span><span class="st-c" aria-hidden="true">${colonne(v => cella(x, v))}</span></button>${ap ? dettaglio(x) : ""}</div>`; };
    const oggiN = P.filter(x => x.val(oggi) > 0).length, s7 = P.reduce((s, x) => s + x.a7, 0), q7 = P.reduce((s, x) => s + x.p7, 0), msg7 = P.reduce((s, x) => s + Math.max(0, x.msg7), msgIn7(mio)); /* nel totale anche quelli scritti da Regia */
    const periodi = [["Settimana", 1], ["4 settimane", 4], ["3 mesi", 13]], nS = periodi[statPeriodo][1], da = fa(lun + 7 * (nS - 1)), tot = {};
    P.forEach(x => { const t = x.voci(nS); Object.keys(t).forEach(v => { (tot[v] = tot[v] || { v, n: 0, chi: [] }).n += t[v]; tot[v].chi.push(x.k); }); });
    const L = ordina(tot), maiDi = CATALOGO.map(c => ({ id: c.id, chi: P.filter(x => x.mai.includes(c.id)).map(x => x.k) })).filter(y => y.chi.length), nMai = maiDi.reduce((s, y) => s + y.chi.length, 0);
    el.innerHTML = `<div class="st"><div class="card st-fam"><h3>📊 La famiglia</h3><div class="st-n"><b class="g">${oggiN}</b><span>su ${membri.length} ${oggiN === 1 ? "ha" : "hanno"} aperto l'app <b>oggi</b><br><b>${s7}</b> ${s7 === 1 ? "apertura" : "aperture"} in 7 giorni, <b>${q7}</b> nei 7 prima${chatAttiva() ? `<br><b>${msg7}</b> ${msg7 === 1 ? "messaggio" : "messaggi"} in 7 giorni` : ""}</span></div>
      <div class="st-g"><span class="st-c st-gg" aria-hidden="true">${colonne(v => `<em${giornoIso(v) === isoOggi ? ` class="og"` : ""}>${"DLMMGVS"[v.getDay()]}</em>`)}</span>${P.map(riga).join("")}</div>
      <div class="st-lg"><i></i>nessun segnale dal telefono</div></div>
      <div class="card st-uso"><h3>🧩 Che cosa si usa</h3><div class="st-sc" role="group" aria-label="Periodo">${periodi.map((p, i) => `<button type="button" data-st-per="${i}" aria-pressed="${i === statPeriodo}">${p[0]}</button>`).join("")}</div>
      <p class="st-x st-da">Da lunedì ${da.getDate()} ${MESI[da.getMonth()]}</p>
      ${L.length ? righe(L, true) : `<p class="st-x">${P.some(x => x.conta) ? "Niente in questo periodo." : ANCORA}</p>`}
      ${maiDi.length ? `<p class="st-x st-mai">${nMai === 1 ? "Acceso" : "Accesi"}, nessuna apertura contata: ${maiDi.map(y => `<b>${esc(nomeVoce(y.id))}</b> (${esc(y.chi.map(nome).join(", "))})`).join(", ")}</p>` : ""}</div>
      <p class="mut st-nota">Ogni telefono conta le proprie aperture e le manda quando si sincronizza: i numeri non dicono a che ora, né che cosa si legge o si scrive. Pagine e moduli si contano dal 25/12/2026, quando si aprono con un tocco (la pagina che compare all'avvio non conta); qui si vedono le ultime tredici settimane.</p></div>`;
    el.onclick = e => { const b = e.target.closest("[data-st-apri],[data-st-per],[data-st-vai]"); if (!b || !el.contains(b)) return;
      if (b.dataset.stVai) { if (vai) o.vai(b.dataset.stVai); return; }
      const k = b.dataset.stApri, apre = !!k && !statAperti.has(k);
      if (k) { if (apre) statAperti.add(k); else statAperti.delete(k); } else statPeriodo = Math.max(0, Math.min(2, +b.dataset.stPer || 0));
      uiStatistiche(el, o);
      const stesso = el.querySelector(k ? `[data-st-apri="${k}"]` : `[data-st-per="${statPeriodo}"]`); if (stesso) try { stesso.focus({ preventScroll: true }); } catch (x) {} /* il tasto toccato resta quello attivo anche dopo il ridisegno */
      if (apre) { const d = el.querySelector(`.st-p[data-st="${k}"] .st-d`); if (d) d.classList.add("ent"); } };
  }
  function uiVersioni(el, verRegia) {
    stile(); el.classList.add("fm");
    el.innerHTML = `<div class="card"><h3>Versione pubblicata</h3><p>${esc(verRegia || "")}</p></div><h2>Telefoni</h2><div class="card">` +
      CODICI.filter(k => k !== "r").map(k => { const d = tutti[k]; const v = d ? d.ver || "" : "";
        return `<div class="row">${av(k)}<div class="t">${esc(nome(k))}<small>${d ? "ultimo invio " + ora(d.at) : "non collegato"}</small></div>${d ? `<span class="tag ${v ? "acc" : ""}">${esc(v.slice(0, 6) || "?")}</span>` : ""}</div>`; }).join("") + `</div><p class="mut">Gli ingressi hanno tutti la stessa versione: chi è indietro si aggiorna alla prossima apertura.</p>`;
  }

  const badgeOk = () => "setAppBadge" in navigator && typeof Notification !== "undefined" && Notification.permission === "granted";
  const badge = n => { try { if (n > 0) navigator.setAppBadge(n).catch(() => {}); else navigator.clearAppBadge().catch(() => {}); } catch (e) {} };
  /* inv: nel numero n di quest'app ci sono anche gli inviti da vedere (le app personali sì, quella di Marco no) */
  let conti = 0; const ignara = b => b > chiesto && b <= Date.now(); /* l'ultima busta (b) è arrivata dopo l'ultima domanda a GitHub: quello che ha annunciato qui può non esserci ancora */
  async function pallino(n, inv) { if (!("setAppBadge" in navigator) || senzaRegia() && jget(K("campana"), "")) return; const suona = campanaAccesa(), giro = ++conti, dubbio = suona && (STATO.volta !== volta || ignara((await statoSuo()).b));
    if (giro !== conti) return; if (dubbio) { nelDubbio(n, inv); return; } badge(n); if (suona) tieniStato(statoQui(n, inv)); }
  /* un'attesa non dura per sempre: passati ms si va avanti, con l'errore «perche» */
  const alMassimo = (ms, p, perche) => Promise.race([p, new Promise((_, no) => setTimeout(no, ms, new Error(perche)))]);
  const quale = () => "dell'iPhone" + (io() === "r" ? " o dell'iPad" : ""); /* l'iPad ce l'ha solo Marco */
  /* una volta per telefono, con un tocco: il permesso e, se Marco ha collegato il campanello, l'iscrizione agli avvisi */
  async function attivaPallino() { if (!("setAppBadge" in navigator) || typeof Notification === "undefined") throw new Error("su questo telefono serve iOS 16.4 o più recente e l'app aperta dall'icona sulla Home"); const r = await alMassimo(60000, Notification.requestPermission(), "l'iPhone aspetta ancora una risposta sul permesso: chiudi l'app, riaprila e riprova"); if (r !== "granted") throw new Error("permesso non concesso" + (r === "denied" ? ", e l'iPhone non lo chiede più. Se cambi idea: Impostazioni " + quale() + " → Notifiche → il nome dell'app → «Consenti notifiche»" : ": riprova"));
    if (campanaPossibile()) try { if (jget(K("noCampana"), 0)) jset(K("noCampana"), 0); /* un «No, grazie» di prima non vale più, anche se Apple adesso non risponde: alla visita dopo ci si iscrive da soli */ await iscrivi(); } catch (e) { nota(e, "campanello"); throw new Error(e instanceof DOMException ? "il permesso c'è, ma Apple non risponde: controlla la rete e riprova" : e.message); } return true; }
  /* ---------- 🔔 il campanello (1/1/2027, scelto da Marco) ----------
     Ad app chiusa il numero sull'icona cambia solo se al telefono arriva una notifica di Apple, e a mandarla dev'essere un servizio in rete: una pagina web con Apple
     non può parlare. Il servizio (sorgenti/campanello/servizio.js) sta nell'account Cloudflare di Marco e passa soltanto buste chiuse; il resto si fa qui.
     - Regia tiene l'indirizzo del servizio e la chiave della famiglia: campanello = { u: indirizzo ("" = scollegato), k: chiave pubblica, d: chiave segreta, t }.
     - Chi attiva il pallino iscrive il suo telefono presso Apple; l'iscrizione sta nel suo file: push = { dispositivo: { e: dove, p e a: per chiudere la busta, t } }, spenta { t }.
     - Chi scrive un messaggio, quando è arrivato nello spazio di famiglia, prepara una busta per ogni telefono di chi ha qualcosa da leggere. Dentro ci sono ore: fin dove ha
       letto (f), quelle dei messaggi da leggere (m, le ultime 60) e quanti sono (n). Il testo dei messaggi non esce dallo spazio di famiglia.
     - Il telefono che la riceve mostra l'avviso e il numero (sorgenti/campanello/avviso.js, dentro il service worker).
     Aggiunte dello stesso giorno, scelte da Marco: nella busta, che apre solo quel telefono, c'è anche il nome di chi scrive (da); suona anche la chiamata a tutti (c: ora, nome,
     una frase dell'elenco) e l'invito del calendario nuovo o spostato (e, i); Regia prova ogni telefono e vede chi non riceve più (muti); l'app lo propone da sé all'apertura.
     Ogni busta dice tutto quello che là aspetta (perBusta), e il campanello viene prima del resto (urgente, riprovaPresto).
     Finché Regia non lo collega è tutto come prima: nessuna iscrizione, nessuna richiesta. */
  const datiRegia = () => OGG(io() === "r" ? mio : tutti.r), campanello = () => { const c = DEMO ? null : datiRegia().campanello; return c && c.u ? c : null; };
  /* con la memoria del telefono piena la copia dei dati degli altri non ci sta (vedi jset): riaperta senza rete, l'app non sa se il campanello è collegato né che cosa c'è da leggere. Finché non lo
     rilegge, quello che aspetta di suonare resta, si aggiunge quello che si scrive, e numero e avviso non si toccano */
  const senzaRegia = () => !!io() && (io() === "r" ? !chiesto && !Object.keys(tutti).length : !tutti.r); /* Marco: che il campanello è collegato lo sa, ma non chi ha un telefono da far suonare */
  const indirizzoCampana = x => { const m = /([a-z0-9-]+\.[a-z0-9-]+\.workers\.dev)(?![\w-]|\.\w)/i.exec(String(x || "")); return m ? "https://" + m[1].toLowerCase() : ""; };
  const telefonoBuono = x => typeof x.e === "string" && x.e.length < 600 && /^https:\/\/([a-z0-9-]+\.)+push\.apple\.com\/[!-~]+$/.test(x.e) && /^[\w-]{87}$/.test(x.p) && /^[\w-]{22}$/.test(x.a);
  /* le iscrizioni di una persona: i dieci dispositivi più recenti, sempre in quest'ordine (due apparecchi con la stessa lettera devono arrivare allo stesso file). Chi resta fuori torna aprendo l'app lì */
  const telefoni = v => Object.fromEntries(Object.entries(OGG(v)).map(([j, x]) => { x = OGG(x); const t = +x.t || 0; return [j, telefonoBuono(x) ? { e: x.e, p: x.p, a: x.a, t } : { t }]; }).sort((x, y) => y[1].t - x[1].t || (x[0] < y[0] ? -1 : 1)).slice(0, 10));
  const puoAvvisi = () => "setAppBadge" in navigator && typeof Notification !== "undefined" && "PushManager" in window && "serviceWorker" in navigator;
  const campanaPossibile = () => !!campanello() && chatAttiva() && puoAvvisi();
  const campanaAccesa = () => { const c = campanello(); return !!c && badgeOk() && jget(K("campana"), "") === c.k && !!OGG(OGG(mio.push)[DEV]).e; }; /* fm-…-campana: la chiave per cui questo telefono è iscritto */
  /* «non riceve più»: che un telefono non è più iscritto lo dice Apple (404 o 410) a chi gli manda qualcosa. Chi lo viene a sapere lo scrive nel suo file: muti = { "lettera.apparecchio":
     impronta dell'indirizzo che Apple ha rifiutato }. Vale finché quel telefono ha ancora quell'indirizzo: gli altri smettono di provarci, Regia lo mostra, e il telefono, la prossima
     volta che lì si apre l'app, si iscrive da capo da solo (più sotto). A ogni controllo le segnalazioni che non corrispondono più a un'iscrizione di adesso si buttano (potaMuti) */
  const iscritti = c => Object.entries(OGG(OGG(tutto()[c]).push)).filter(([, x]) => x.e), muto = (c, j, x) => { const k = c + "." + j, v = impr(x.e); return Object.values(tutto()).some(f => OGG(OGG(f).muti)[k] === v); };
  const chiSuona = () => membriChat().map(c => [c, iscritti(c).filter(([j, x]) => !muto(c, j, x)).length]), campanaMuti = () => Object.fromEntries(membriChat().map(c => [c, iscritti(c).filter(([j, x]) => muto(c, j, x)).length]).filter(([, n]) => n));
  const segnaMuti = l => { const m = mio.muti = OGG(mio.muti), nuove = l.filter(([k, e]) => m[k] !== impr(e)); nuove.forEach(([k, e]) => { m[k] = impr(e); }); if (nuove.length) { salvaMio(); avvisa(); presto(); } };
  const potaMuti = () => { const m = mio.muti = OGG(mio.muti); Object.keys(m).forEach(k => { const [c, j] = k.split("."), x = OGG(OGG(OGG(tutto()[c]).push)[j]); if (!x.e || impr(x.e) !== m[k]) delete m[k]; }); };
  /* l'iscrizione vale per una chiave sola: se quella della famiglia è cambiata (spazio rinnovato) si rifà. Apple può anche non rispondere: dopo venti secondi si smette di aspettare, e da lì
     (o se intanto si è spento) una risposta arrivata in ritardo non conta più: giroIscr */
  let iscrivo = null, giroIscr = 0; const iscrivi = () => { if (iscrivo) return iscrivo; const giro = ++giroIscr, vale = () => { if (giro !== giroIscr) throw new Error("iscrizione lasciata a metà"); };
    return iscrivo = alMassimo(20000, (async () => { const c = campanello(), m = (await alMassimo(8000, navigator.serviceWorker.ready, "l'app non è ancora pronta: chiudila, riaprila e riprova")).pushManager;
    let s = await m.getSubscription(); if (s && jget(K("campana"), "") !== c.k) { await s.unsubscribe(); s = null; } vale();
    if (!s) s = await m.subscribe({ userVisibleOnly: true, applicationServerKey: unb64u(c.k) }); vale();
    const x = { e: s.endpoint, p: b64u(s.getKey("p256dh")), a: b64u(s.getKey("auth")) }, mia = OGG(mio.push[DEV]);
    if (!telefonoBuono(x)) { await s.unsubscribe(); throw new Error("gli avvisi ad app chiusa funzionano solo su iPhone e iPad"); }
    jset(K("campana"), c.k); esitoPallino = ""; /* l'errore di una volta prima non vale più */ if (mia.e !== x.e || mia.p !== x.p || mia.a !== x.a) { soloQuesto(x.e); mio.push[DEV] = Object.assign(x, { t: oraDopo(mia.t) }); salvaMio(); presto(); } avvisa(); })(),
    "Apple non risponde: controlla la rete e riprova").finally(() => { if (giro === giroIscr) { giroIscr++; iscrivo = null; } }); };
  const spegniMio = k => { mio.push[k] = { t: oraDopo(OGG(mio.push[k]).t) }; }, soloQuesto = e => Object.keys(mio.push).forEach(k => { const x = mio.push[k]; if (k !== DEV && x.e && (!e || x.e === e)) spegniMio(k); });
  const memoriaCampana = () => caches.open("fm-campana"); let scritto = "", arrivata = true; /* scritto: quello che il service worker legge ad app chiusa (vedi tieniStato); arrivata: l'app è appena tornata davanti agli occhi */
  const disiscrivi = async () => { scritto = ""; try { await alMassimo(3000, (async () => { const c = await memoriaCampana(); await Promise.all(["campana-stato", "campana-tocco", "campana-detti"].map(k => c.delete(k))); })(), ""); } catch (e) {}
    try { await alMassimo(8000, (async () => { const g = navigator.serviceWorker && await navigator.serviceWorker.getRegistration(), s = g && g.pushManager && await g.pushManager.getSubscription(); if (s) await s.unsubscribe(); })(), "togliendo l'iscrizione Apple non risponde"); } catch (e) { nota(e, "campanello"); } };
  async function spegniCampana() { giroIscr++; iscrivo = null; jset(K("campana"), ""); jset(K("noCampana"), 1); jset(K("campanaDaDire"), 0); if (OGG(mio.push[DEV]).e) { spegniMio(DEV); salvaMio(); presto(); } await disiscrivi(); avvisa(); }
  /* la scheda «Avvisi e numero sull'icona» delle Impostazioni, una sola per le due app (app: il nome sotto l'icona; altro: che cosa conta il numero oltre ai messaggi). Finché Marco non
     collega il campanello si chiama «Pallino sull'icona» e dice come stanno le cose senza: nessuna notifica, e ad app chiusa il numero non cambia */
  let esitoPallino = "";
  function schedaPallino(app, altro) { if (!("setAppBadge" in navigator)) return ""; const puo = campanaPossibile(), suona = puo && campanaAccesa(), ok = badgeOk();
    const num = "il numero delle novità (" + (chatAttiva() ? "messaggi da leggere e " : "") + altro + ")", quando = "quando in famiglia qualcuno scrive, ti invita o chiama tutti", solo = io() === "r" ? " (per un invito arriva solo l'avviso)" : "", dice = "dice chi scrive, non il messaggio (di una chiamata a tutti, la frase scelta)"; /* nell'app di Marco il numero non conta gli inviti */
    return `<div class="card"><h3>${puo ? "🔔 Avvisi e numero sull'icona" : "🔴 Pallino sull'icona"}</h3><p>${suona ? `Attivi anche ad app chiusa: ${quando}, arriva un avviso e il numero cambia${solo}. L'avviso ${dice}. Suono e striscia si scelgono nelle Impostazioni ${quale()} → Notifiche → ${app}.`
      : puo && ok ? `Ora c'è solo il numero, e cambia quando apri l'app. Può cambiare anche ad app chiusa, ${quando}${solo}: insieme arriva un avviso, che ${dice}.`
      : puo ? `Mostra sull'icona di ${app} ${num}. Cambia anche ad app chiusa, ${quando}${solo}: insieme arriva un avviso, che ${dice}.`
      : ok ? `Attivo: sull'icona di ${app} compare ${num}. Si aggiorna quando apri o metti via ${app}: ad app chiusa non cambia da solo, e non arrivano notifiche.`
      : `Mostra sull'icona di ${app} il numero delle novità. L'iPhone chiede il permesso per le notifiche: serve solo al numero, Family non manda notifiche. Ad app chiusa il numero non cambia da solo: si aggiorna quando apri ${app}.`}</p>` +
      (suona ? `<button type="button" class="w alt" data-a="campanavia">Spegni gli avvisi</button>` : ok && !puo ? "" : `<button type="button" class="w" data-a="pallino">${puo ? "Attiva gli avvisi" : "Attiva il pallino"}</button>`) + (esitoPallino ? `<p class="mut" role="status">⚠️ ${esc(esitoPallino)}</p>` : "") + `</div>`; }
  /* i suoi due tasti, nelle Impostazioni e nella chat. Il permesso si chiede subito, dentro il tocco: dopo un'attesa l'iPhone non lo chiederebbe.
     Due tocchi di fila valgono uno: il secondo troverebbe il tasto che ha già cambiato faccia, e farebbe il contrario */
  let tastoGiro = null, tastoDa = -1000;
  const tastoPallino = b => { if (performance.now() - tastoDa < 450) return tastoGiro; tastoDa = performance.now(); return tastoGiro = premuto(b); };
  async function premuto(b) { const t = b.textContent; b.disabled = true; try { const p = b.dataset.a === "campanavia" ? spegniCampana() : attivaPallino(); b.textContent = "Attendo…"; await p; esitoPallino = ""; } catch (e) { esitoPallino = e.message; } b.disabled = false; b.textContent = t; tastoDa = performance.now(); }
  /* una volta ogni volta che l'app torna davanti si controlla che l'iscrizione ci sia ancora: l'iPhone può buttarla, e Regia può cambiare chiave. Permesso tolto nelle Impostazioni
     dell'iPhone: gli altri smettono di suonare questo telefono, e se torna ci si iscrive da soli */
  let curata = "", rifatta = false; document.addEventListener("visibilitychange", () => { if (!document.hidden) { curata = ""; rifatta = false; } });
  addEventListener("fm-sync", () => { const c = campanello(); if (!c || !jget(K("campana"), "") || STATO.fase !== "ok" || STATO.altroTelefono || !puoAvvisi()) return;
    if (!badgeOk()) { if (OGG(mio.push[DEV]).e) { spegniMio(DEV); salvaMio(); presto(); } return; }
    /* qualcuno ha saputo da Apple che questo telefono non è più iscritto: l'iscrizione si butta e si rifà, con un indirizzo nuovo. Una volta per visita: se Apple dice di no anche a quella non si insiste */
    const mia = OGG(mio.push[DEV]); if (mia.e && !rifatta && muto(io(), DEV, mia)) { rifatta = true; curata = c.k; disiscrivi().then(riiscrivi); return; }
    if (curata !== c.k || !mia.e) { if (curata === c.k) return; curata = c.k; riiscrivi(); } });
  /* l'iPhone può volere un tocco anche per iscriversi di nuovo: allora il telefono risulta spento, anche in Regia, e quel tocco lo chiede la finestra. Se è Apple che non risponde si riprova alla visita dopo */
  const riiscrivi = () => iscrivi().catch(e => { nota(e, "campanello"); if (!e || e.name !== "NotAllowedError") return; jset(K("campana"), ""); if (OGG(mio.push[DEV]).e) { spegniMio(DEV); salvaMio(); presto(); } avvisa(); chiediCampanello(); });
  /* ---------- il campanello si propone da sé (1/1/2027, scelto da Marco) ----------
     Il permesso per gli avvisi l'iPhone lo dà solo dopo un tocco: perciò all'apertura l'app lo chiede, con una finestra che dice che cosa arriva. Chi il permesso l'ha già dato
     (il numero semplice) viene iscritto senza toccare niente, e la finestra glielo dice, con il tasto per spegnere. Si decide una volta per visita, al primo controllo riuscito:
     una visita comincia aprendo l'app, o tornandoci dopo più di cinque minuti. La finestra compare solo nei primi quindici secondi, quando non si sta scrivendo e non ci sono menu,
     fogli, feste o blocchi aperti (ogni app dice il resto con FM_OCCUPATA; prima la festa, poi lei): passati quelli se ne riparla alla visita dopo, mai a metà di quello che si
     sta facendo. Chi esce dall'app con la finestra aperta non la ritrova.
     Sul telefono: fm-…-noCampana = ha detto di no, non si chiede più; fm-…-campanaVista = il giorno dell'ultima richiesta (senza risposta, torna il giorno dopo);
     fm-…-campanaDaDire = iscritto da solo, ancora da dire */
  const appLibera = () => { try { const d = document, a = d.activeElement, f = d.querySelector(".vc-campo:not(.largo):not([data-foglio=chiuso]) .vc-foglio"), q = f && f.getBoundingClientRect(), su = q && q.height && d.elementFromPoint(q.left + q.width / 2, Math.min(q.top + 10, innerHeight - 1)); /* il foglio delle fermate di «Cerca», se si vede davvero */
    return !d.hidden && !d.documentElement.classList.contains("locked") && !d.querySelector(".fm-camp,.fm-fascia,.fm-festa,.cg,#menu.aperto,#fmMenu.aperto") && !(su && f.contains(su)) && !(a && /^(TEXTAREA|INPUT|SELECT)$/.test(a.tagName)) && !occupato() && typeof window.FM_OCCUPATA === "function" && !window.FM_OCCUPATA(); /* finché la pagina non è tutta pronta (o non ha detto niente, come l'app Carte) non è libera */ } catch (e) { return false; } };
  let visita = { da: Date.now(), decisa: false }, uscita = 0, attesa = 0, finestra = null;
  const quandoLibera = f => { const v = visita; let fine = v.da + 15000; clearTimeout(attesa); const t = () => { if (v !== visita || document.hidden) return; if (document.querySelector(".fm-festa")) fine = Math.max(fine, Date.now() + 5000); /* prima la festa, poi lei */
    if (Date.now() > fine) return; if (appLibera()) f(); else attesa = setTimeout(t, 500); }; t(); };
  /* le due ragioni si riguardano qui: aspettando che l'app si liberasse si può aver già deciso dalle Impostazioni */
  function finestraCampana(tipo, spegni) { if (finestra || !campanaPossibile() || (tipo === "chiedi" ? campanaAccesa() || jget(K("noCampana"), 0) || jget(K("campanaVista"), "") === iso(new Date()) : !campanaAccesa() || !jget(K("campanaDaDire"), 0))) return; stile();
    let giro = 0; const o = document.createElement("div"), prima = document.activeElement, cosa = "in famiglia qualcuno scrive, ti invita o chiama tutti, ti arriva un avviso anche ad app chiusa, e sull'icona compare il numero rosso" + (io() === "r" ? " dei messaggi e delle richieste." : "."), legge = "Nell'avviso si legge chi scrive, non il messaggio; di una chiamata a tutti, la frase scelta.";
    const disegna = (t, err) => { o.dataset.t = t; delete o.dataset.da; o.innerHTML = `<div class="fm" role="dialog" aria-modal="true" aria-labelledby="fmCampT" tabindex="-1">` + (
      t === "chiedi" ? `<h2 id="fmCampT">🔔 Vuoi un avviso quando ti scrivono?</h2><p>Quando ${cosa}</p><p class="mut">${legge} Se dici di no, puoi attivarlo quando vuoi da ☰ → Impostazioni.</p><div class="cb"><button type="button" class="w" data-camp="si">Attiva</button><button type="button" class="w alt" data-camp="no">No, grazie</button></div>`
      : t === "attivo" ? `<h2 id="fmCampT">🔔 Avvisi attivi</h2><p>${spegni ? "Il permesso l'avevi già dato: da" : "Da"} adesso, quando ${cosa}</p><p class="mut">${legge} Suono e striscia si scelgono nelle Impostazioni ${quale()} → Notifiche. Per spegnere gli avvisi: ☰ → Impostazioni → «🔔 Avvisi e numero sull'icona».</p><div class="cb"><button type="button" class="w" data-camp="ok">Va bene</button>${spegni ? `<button type="button" class="w alt" data-camp="spegni">Spegni</button>` : ""}</div>`
      : `<h2 id="fmCampT">🔔 Avvisi non attivati</h2><p role="alert">${esc(err[0].toUpperCase() + err.slice(1))}.</p>${Notification.permission === "denied" ? "" : `<p class="mut">Puoi riprovare quando vuoi da ☰ → Impostazioni.</p>`}<div class="cb"><button type="button" class="w" data-camp="chiudi">Chiudi</button></div>`) + `</div>`;
      try { o.firstChild.focus({ preventScroll: true }); } catch (e) {}
      /* data-da: da quando si vede davvero (il secondo fotogramma): un telefono lento può metterci più di quello che sembra */
      const g = ++giro, v = () => { if (g === giro && !o.dataset.da) o.dataset.da = performance.now(); }; requestAnimationFrame(() => requestAnimationFrame(v)); setTimeout(v, 1000); };
    /* la tastiera (iPad): Esc la chiude, il Tab resta tra i suoi tasti */
    const tasti = e => { if (e.key === "Escape") { e.stopPropagation(); chiudi(); } else if (e.key === "Tab") { e.preventDefault(); const l = [...o.querySelectorAll("button:not([disabled])")], i = l.indexOf(document.activeElement); if (l.length) l[e.shiftKey ? (i > 0 ? i : l.length) - 1 : (i + 1) % l.length].focus(); } };
    /* togli = via dallo schermo e basta (chi esce dall'app); chiudi = l'ha vista e chiusa. fermo = sta aspettando la risposta dell'iPhone o di Apple: uscendo
       dall'app resta, ma chi non vuole aspettare la chiude (aspetta: l'altro tasto diventa «Chiudi»), e com'è andata lo trova nelle Impostazioni. Già invisibile, resta lì ancora
       un attimo: il secondo tocco di un doppio tocco non deve arrivare alla pagina sotto */
    const togli = () => { if (finestra !== qui) return; finestra = null; o.classList.remove("su"); document.removeEventListener("keydown", tasti, true); const a = document.activeElement; if (prima && prima !== document.body && prima.isConnected && (!a || a === document.body || o.contains(a))) try { prima.focus({ preventScroll: true }); } catch (e) {} setTimeout(() => o.remove(), 450); }, chiudi = () => { if (finestra !== qui) return; if (o.dataset.t === "attivo") jset(K("campanaDaDire"), 0); togli(); }, qui = { o, chiudi, togli, fermo: false };
    /* appena comparsa, e a ogni cambio, per quattro decimi non ascolta i tocchi (conta quando il dito ha toccato, non quando il tocco arriva): chi stava per toccare altro, o tocca due volte,
       non risponde per sbaglio. Il permesso si chiede subito, dentro il tocco: dopo un'attesa l'iPhone non lo chiederebbe */
    const vale = e => { const ora = performance.now(), da = +o.dataset.da; return Math.min(e.timeStamp, ora) >= da + 400 || ora >= da + 2500; }; /* dopo due secondi e mezzo ogni tocco vale, anche su un telefono che ne segnasse male l'ora */
    const aspetta = b => { qui.fermo = b.disabled = true; b.textContent = "Attendo…"; const x = [...o.querySelectorAll("button[data-camp]")].find(y => y !== b); if (x) { x.dataset.camp = "chiudi"; x.textContent = "Chiudi"; } o.dataset.da = performance.now(); };
    o.addEventListener("click", async e => { e.stopPropagation(); if (finestra !== qui || !vale(e)) return; const b = e.target.closest("button[data-camp]"), a = b && b.dataset.camp; if (!b) { if (e.target === o) chiudi(); return; }
      if (a === "si") { const p = attivaPallino(); aspetta(b); try { await p; qui.fermo = false; esitoPallino = ""; if (finestra !== qui) return; if (campanaAccesa()) { spegni = false; disegna("attivo"); } else chiudi(); }
        catch (x) { qui.fermo = false; if (finestra === qui) disegna("errore", x.message); else { esitoPallino = x.message; avvisa(); } } return; }
      if (a === "no") { jset(K("noCampana"), 1); avvisa(); } if (a === "spegni") { aspetta(b); try { await spegniCampana(); } catch (x) { nota(x, "campanello"); } qui.fermo = false; }
      chiudi(); });
    /* la pagina sotto non si accorge del dito (tirare giù per aggiornare, scorrere di lato) e non scorre; scorre la finestra, se è più alta dello schermo */
    o.addEventListener("touchstart", e => e.stopPropagation(), { passive: true }); o.addEventListener("touchmove", e => { const d = o.firstChild; e.stopPropagation(); if (e.cancelable && !(d.contains(e.target) && d.scrollHeight > d.clientHeight)) e.preventDefault(); }, { passive: false });
    o.className = "fm-camp"; finestra = qui; document.body.appendChild(o); disegna(tipo); void o.offsetWidth; o.classList.add("su"); document.addEventListener("keydown", tasti, true); if (tipo === "chiedi") jset(K("campanaVista"), iso(new Date())); }
  document.addEventListener("visibilitychange", () => { if (document.hidden) { uscita = Date.now(); if (finestra && !finestra.fermo) finestra.togli(); } else if (Date.now() - uscita >= 5 * 60000) visita = { da: Date.now(), decisa: false }; });
  const chiediCampanello = () => { if (jget(K("campanaVista"), "") !== iso(new Date())) quandoLibera(() => finestraCampana("chiedi")); };
  addEventListener("fm-sync", () => { if (finestra && finestra.o.dataset.t === "chiedi" && !campanaPossibile()) finestra.chiudi(); /* Marco l'ha scollegato intanto */
    if (visita.decisa || finestra || STATO.fase !== "ok" || STATO.volta !== volta || STATO.altroTelefono) return; visita.decisa = true; if (!campanaPossibile() || jget(K("noCampana"), 0)) return;
    if (campanaAccesa()) { if (jget(K("campanaDaDire"), 0)) quandoLibera(() => finestraCampana("attivo", true)); return; }
    const p = Notification.permission; /* mai iscritto, ma il permesso c'è: ci si iscrive da soli. Se l'iPhone vuole comunque un tocco lo si chiede; se Apple non risponde si riprova alla visita dopo */
    if (p === "granted" && !jget(K("campana"), "")) iscrivi().then(() => { if (!campanaAccesa()) return; jset(K("campanaDaDire"), 1); quandoLibera(() => finestraCampana("attivo", true)); }, e => { nota(e, "campanello"); if (e && e.name === "NotAllowedError") chiediCampanello(); });
    else if (p === "default") chiediCampanello(); });
  /* quello che questo telefono ha già letto, per il conto che il service worker fa ad app chiusa (n: il numero sull'icona, che conta anche inviti e richieste). Letto tutto, via anche l'avviso */
  let gVisti = null;
  function statoQui(n, inv) { if (!document.hidden || !gVisti) gVisti = eventiDi(x => x.da !== io() && invitati(x).includes(io())).filter(invitoFuturo).map(x => [x.id, versioneDi(x)]).slice(0, 60); const l = messaggi(), non = daLeggere(l), visti = new Set(vistiQui()), ore = v => v.map(m => Math.floor(m.t)); const ch = non.filter(chiamaDavvero).pop();
    return Object.assign({ f: Math.floor(lettoFin(io())), v: ore(l.filter(m => visti.has(m.id))), m: ore(non), x: Math.max(0, n - non.length) }, ch && { c: [Math.floor(ch.t), nomeCorto(ch.da), chiamataDi(ch)] },
      { i: invitiPer(io()).map(x => x.id).slice(0, 60), k: inv ? 1 : 0, g: gVisti }); }
  /* i: gli inviti che aspettano una risposta (k: 1 = già contati in x). g: tutti quelli che l'app conosce, [quale, fin dove]: com'era l'ultima volta che l'ha letto con l'app
     davanti agli occhi (messa via, ma ancora viva, può rileggere lo spazio da sola: quello che trova non l'ha ancora visto nessuno).
     Di uno arrivato con una busta e più nuovo di così dice il service worker; di uno già noto così com'è no */
  /* l'avviso si toglie con l'app davanti agli occhi, quando non c'è più niente da leggere: appena ci torna, o quando il conto cambia. Messa via (ma ancora viva) l'app può aggiornarsi
     senza che nessuno abbia visto niente, e un invito appena annunciato non è tra i messaggi da leggere: lì l'avviso resta. Se ne ha annunciato uno che qui non è ancora arrivato (j), pure.
     Uno comparso da meno di trenta secondi l'iPhone non lo lascia togliere: ci si riprova una volta, dopo */
  let togliT = 0, lettoTutto = false; const viaAvvisi = dopo => navigator.serviceWorker.getRegistration().then(g => g.getNotifications()).then(a => { a.forEach(x => x.close()); clearTimeout(togliT);
    if (a.length && dopo) togliT = setTimeout(() => { if (lettoTutto && !document.hidden) viaAvvisi(); }, 31000); }).catch(() => {});
  const VOCI_STATO = ["f", "v", "m", "x", "c", "i", "k", "g", "j", "b", "w"]; /* sempre in quest'ordine: così due conti uguali sono uguali anche se uno l'ha scritto il service worker */
  function tieniStato(s) { const t = JSON.stringify(s, VOCI_STATO), cambia = t !== scritto; if (cambia) { scritto = t; memoriaCampana().then(c => c.put("campana-stato", new Response(t))).catch(() => { scritto = ""; }); }
    lettoTutto = !s.m.length && !s.j; if (!document.hidden) { if (lettoTutto && (cambia || arrivata)) viaAvvisi(true); arrivata = false; } return cambia; }
  /* l'app è appena tornata davanti, o è stata messa via, o è arrivata una busta, e lo spazio di famiglia non si è ancora riletto (GitHub lento, niente rete): numero e avviso li ha messi il service worker, che può sapere di messaggi non ancora
     arrivati qui. Si parte dal suo conto e si toglie quello che intanto si è letto; se non si è letto niente resta tutto com'è */
  async function nelDubbio(n, inv) { const { x } = statoQui(n); try { const r = await (await memoriaCampana()).match("campana-stato"), suo = r ? OGG(await r.json()) : {}; if (STATO.volta === volta && !ignara(+suo.b)) return; const s = Object.assign(statoQui(0, inv), { x });
      s.f = Math.max(s.f, +suo.f || 0); s.m = [...new Set((suo.m || []).concat(s.m))].filter(o => o > s.f && !s.v.includes(o));
      const noti = new Map(s.g), j = (Array.isArray(suo.j) ? suo.j : []).filter(v => Array.isArray(v) && typeof v[0] === "string" && !(noti.get(v[0]) >= v[1])).slice(0, 60); if (j.length) s.j = j; /* inviti nuovi o cambiati, annunciati ad app chiusa e non ancora arrivati qui */
      if (suo.b) s.b = suo.b; if (suo.w) s.w = suo.w;
      if (Array.isArray(suo.c) && !(s.c && s.c[0] >= suo.c[0])) s.c = suo.c; scritto = JSON.stringify(suo, VOCI_STATO); if (tieniStato(s)) badge(s.m.length + x + (inv ? j.filter(v => !s.i.includes(v[0])).length : 0)); } catch (e) { nota(e, "campanello"); } }
  /* GitHub può rispondere ancora per qualche secondo con la copia di un attimo prima. Ogni busta dice a che punto era il file di chi l'ha mandata (w): se qui quel file è più vecchio, questo controllo
     non fa testo. Numero e avviso restano com'erano (nelDubbio) e si rilegge dopo 3, 6, 12 e 24 secondi. Passati tre minuti dall'ultima busta vale comunque quello che c'è nello spazio */
  const statoSuo = async () => { let s = {}; try { s = OGG(await alMassimo(1000, (async () => { const r = await (await memoriaCampana()).match("campana-stato"); return r && r.json(); })(), "")); } catch (e) {} return { b: +s.b || 0, w: Array.isArray(s.w) ? s.w : [] }; };
  let riletture = 0, rileggiT = 0; const rileggi = () => { clearTimeout(rileggiT); if (riletture < 4) rileggiT = setTimeout(sync, 3000 * 2 ** riletture++); };
  const copiaVecchia = async () => { if (!campanaAccesa()) return false; const { b, w } = await statoSuo(), da = Date.now() - b, d = tutto(); return da >= 0 && da < 180000 && w.some(v => Array.isArray(v) && (+OGG(d[v[0]]).at || 0) < v[1]); };
  /* si è toccato un avviso da meno di un minuto: chi ha le pagine va dove quella cosa si legge (evento «fm-campana», con dove: "messaggi"; per un invito "oggi", dove si risponde, o "calendario"
     se è spostato o più lontano di quello che Oggi mostra). Non se intanto qui si è già toccato o scritto altro: chi ha preso un'altra strada non va spostato */
  let toccoQui = 0; ["pointerdown", "keydown", "input"].forEach(x => addEventListener(x, e => { if (e.isTrusted && !document.documentElement.classList.contains("locked")) toccoQui = Date.now(); }, { capture: true, passive: true })); /* quelli per sbloccare l'app no */
  const toccato = async () => { if (!jget(K("campana"), "")) return; try { const c = await memoriaCampana(), r = await c.match("campana-tocco"); if (!r) return; const [t, x] = (await r.text()).split(" ");
    if (!await c.delete("campana-tocco") || !(Date.now() - t < 60000) || toccoQui > t) return;
    const dove = x || "messaggi"; if (dove === "calendario") { calGiorno = null; calPag = 0; } dispatchEvent(new CustomEvent("fm-campana", { detail: dove })); if (dove === "oggi") { arrTutte = true; disegnaArrivo(); } /* quello dell'avviso può non essere tra i primi tre */ } catch (e) {} };
  /* più volte: l'iPhone può riportare davanti l'app prima che il service worker abbia scritto il tocco (poi ci pensa il giro dei dieci secondi) */
  const guardaTocco = () => [0, 1000, 2500, 5000].forEach(ms => setTimeout(toccato, ms));
  addEventListener("load", guardaTocco); document.addEventListener("visibilitychange", () => { if (!document.hidden) { scritto = ""; arrivata = true; riletture = 0; guardaTocco(); } });
  /* è appena arrivata una busta: si controlla subito, senza aspettare il minuto (o i 20 secondi della chat). Lo dice il service worker; sull'iPhone però può non trovare l'app anche se è aperta:
     perciò ogni dieci secondi l'app guarda da sé, sul telefono, se ne è arrivata una (b) dopo che ha chiesto a GitHub l'ultima volta (chiesto) */
  let bustaVista = 0; const arrivataBusta = () => { volta++; scritto = ""; riletture = 0; toccato(); return sync(); };
  if (navigator.serviceWorker && !DEMO) { navigator.serviceWorker.addEventListener("message", e => { if (e.data === "campana") arrivataBusta(); });
    orologio("campana", 10000, async () => { if (!campanaAccesa()) return; toccato(); const { b } = await statoSuo(); if (b <= bustaVista) return; bustaVista = b; if (STATO.volta !== volta) return; if (ignara(b)) return arrivataBusta();
      scritto = ""; avvisa(); /* quello che annunciava l'app lo sa già (o sa che non c'è più): conto e avviso li rimette a posto lei */ }); }
  /* 🔔 una chiamata a tutti ancora da leggere si vede anche con l'app aperta, su ogni pagina: una fascia in alto con chi chiama e la frase. L'avviso da solo non basta: con l'app davanti passa in
     fretta, e toccandolo l'iPhone può solo lasciare l'app dov'è. Un tocco apre i Messaggi proprio lì; se ne va quando è letta, con la ✕ o dopo un quarto d'ora. Nei Messaggi c'è solo se lì la
     chiamata non si vede (si guardano quelli di prima, o «Come si usa»): per questo con la chat aperta si aspetta un attimo, che quello che si vede risulti letto. Solo quando l'app ha le sue pagine
     (la barra in basso c'è). Appena nata lascia passare i tocchi: chi stava per toccare ☰ tocca ☰. fresca: partita entro un quarto d'ora da quando è stata scritta; una rimasta ore senza rete è un messaggio come gli altri.
     Chiusa con la ✕ resta chiusa, anche riaprendo l'app (fm-…-fasciaVia: quali), con quelle che c'erano sotto. Se ne va subito, ma per quasi mezzo secondo al suo posto resta qualcosa che non si vede: il
     secondo tocco di un doppio tocco non deve arrivare alla pagina (sotto la ✕ c'è ☰) */
  const QUARTO = 15 * 60000, fresca = m => !m.s || m.t - m.s < QUARTO, chiamaDavvero = m => !!chiamataDi(m) && fresca(m), chiamateOra = () => daLeggere().filter(x => chiamaDavvero(x) && Date.now() - x.t < QUARTO); let chiuse = [].concat(jget(K("fasciaVia"), [])), fasciaT = 0;
  const viaFascia = f => { f.classList.remove("su"); f.classList.replace("fm-fascia", "fm-fascia-via"); setTimeout(() => f.remove(), 450); };
  function fascia() { const barra = document.querySelector("#nav,#fmTab"), o = document.querySelector(".fm-fascia"), c = io() && chatAttiva() && barra && !barra.hidden ? chiamateOra().filter(x => !chiuse.includes(x.id)).pop() : null;
    clearTimeout(fasciaT); if (c) fasciaT = setTimeout(fascia, Math.min(c.t - Date.now(), 0) + QUARTO + 100); if ((c ? c.id : "") === (o ? o.dataset.m : "")) return; if (o) { if (c) o.remove(); else viaFascia(o); } if (!c) return; stile();
    const f = document.createElement("div"); f.className = "fm-fascia"; f.dataset.m = c.id; f.setAttribute("role", "alert"); f.innerHTML = `<button type="button" data-f="apri"><b>🔔 ${esc(nomeCorto(c.da))} chiama tutti</b><span>${esc(chiamataDi(c))}</span></button><button type="button" data-f="via" aria-label="Chiudi">✕</button>`;
    f.addEventListener("click", e => { const b = e.target.closest("[data-f]"); if (!b) return; if (b.dataset.f === "via") { jset(K("fasciaVia"), chiuse = chiamateOra().map(x => x.id)); fascia(); return; } chatMira = c.id; dispatchEvent(new CustomEvent("fm-campana", { detail: "messaggi" })); chatMira = ""; viaFascia(f); });
    f.style.pointerEvents = "none"; setTimeout(() => { f.style.pointerEvents = ""; }, 400); document.body.appendChild(f); void f.offsetWidth; f.classList.add("su"); }
  addEventListener("fm-sync", () => { if (chatAperta) setTimeout(fascia, 300); else fascia(); });
  /* la busta (RFC 8291 e 8188, «aes128gcm») la può aprire solo quel telefono; sono tutte lunghe uguali. La firma (RFC 8292) dice ad Apple che viene dalla famiglia a cui il telefono si è iscritto */
  const ECDH = { name: "ECDH", namedCurve: "P-256" }, byte = x => new TextEncoder().encode(x), attacca = (...p) => { const o = new Uint8Array(p.reduce((n, x) => n + x.length, 0)); let i = 0; p.forEach(x => { o.set(x, i); i += x.length; }); return o; };
  const ricava = async (da, sale, info, n) => new Uint8Array(await crypto.subtle.deriveBits({ name: "HKDF", hash: "SHA-256", salt: sale, info }, await crypto.subtle.importKey("raw", da, "HKDF", false, ["deriveBits"]), n * 8));
  const LUNGA = 2048; /* dall'1/1/2027 (prima 1024): con le ore viaggiano il nome di chi scrive, la chiamata e gli inviti. Con la sua intestazione resta sotto i 4096 byte che Apple accetta */
  async function imbusta(tel, dati) { const loro = unb64u(tel.p), una = await crypto.subtle.generateKey(ECDH, true, ["deriveBits"]), mia = new Uint8Array(await crypto.subtle.exportKey("raw", una.publicKey)), sale = rnd(16);
    const comune = new Uint8Array(await crypto.subtle.deriveBits({ name: "ECDH", public: await crypto.subtle.importKey("raw", loro, ECDH, false, []) }, una.privateKey, 256)), base = await ricava(comune, unb64u(tel.a), attacca(byte("WebPush: info\0"), loro, mia), 32);
    const k = await crypto.subtle.importKey("raw", await ricava(base, sale, byte("Content-Encoding: aes128gcm\0"), 16), "AES-GCM", false, ["encrypt"]), testo = attacca(byte(JSON.stringify(dati)), [2]), pieno = new Uint8Array(LUNGA); pieno.set(testo);
    return attacca(sale, [0, 0, 16, 0, 65], mia, new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv: await ricava(base, sale, byte("Content-Encoding: nonce\0"), 12) }, k, pieno))); }
  async function gettone(c, dove) { const P = unb64u(c.k), j = x => b64u(byte(JSON.stringify(x))), t = j({ typ: "JWT", alg: "ES256" }) + "." + j({ aud: new URL(dove).origin, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: c.u });
    return t + "." + b64u(await crypto.subtle.sign(FIR, await crypto.subtle.importKey("jwk", { kty: "EC", crv: "P-256", x: b64u(P.slice(1, 33)), y: b64u(P.slice(33)), d: c.d }, EC, false, ["sign"]), byte(t))); }
  const busta = async (c, tel, dati) => [tel.e, await gettone(c, tel.e), btoa(String.fromCharCode(...await imbusta(tel, dati)))];
  /* al servizio si parla con una richiesta semplice: del mittente vede solo l'indirizzo del sito, che il browser mette sempre, non la pagina. Parte anche se intanto l'app si chiude (keepalive:
     di queste il browser ne tiene in volo 64 KB in tutto, e una di troppo la rifiuterebbe) */
  let peso = 0; const chiama = async (u, k, b) => { const body = JSON.stringify({ k, b }), n = peso + body.length < 60000 ? body.length : 0; peso += n;
    try { return await conTempo(u, 20000, signal => fetch(u, { method: "POST", body, priority: "high", keepalive: !!n, cache: "no-store", credentials: "omit", referrerPolicy: "no-referrer", signal }), r => r.ok ? r.json() : null, b.length ? "busta" : "c'è", 3000); } finally { peso -= n; } }; /* le risposte di Apple, una per busta; null: il servizio ha detto di no */
  /* quello che deve ancora far suonare gli altri, salvato sul telefono: { chiave: 1 } = tutti, non è ancora partito; { chiave: { dispositivo: n } } = i telefoni che mancano, e quante volte per
     ognuno la busta è partita senza che si sia saputo com'è andata (la versione di prima: { chiave: [dispositivi] }). La chiave è l'id di un messaggio nuovo, oppure "e:" / "s:" + l'id di un invito
     messo o spostato; non le correzioni, le reazioni o i voti. Nella busta contano solo i messaggi già arrivati nello spazio di famiglia: gli altri, partendo, cambiano ora.
     Ogni telefono ha la sua richiesta: il servizio risponde quando Apple ha risposto per tutte le buste che ha ricevuto insieme, e uno che tarda terrebbe fermi gli altri. Consegnata: tolto.
     Rifiutata: si riprova. Nessuna risposta: può essere arrivata o no; prima di rimandarla si chiede al servizio se c'è (una lista vuota), così lo stesso avviso non si ripete ogni volta che la rete
     perde la risposta, e dopo sei partenze senza notizie si smette. La partenza si segna prima di chiamare: chiudere l'app in quel momento non perde l'avviso.
     Si riprova dopo tre secondi, poi ai controlli dopo, per ogni telefono sempre più di rado (fino a un'ora); subito quando torna la rete o si mette via l'app, che magari non si riapre fino a
     domani. Finché ha senso: un messaggio per un giorno, un invito finché è nel futuro, e solo a chi deve ancora leggere o rispondere */
  const PARTENZE = 6, inVolo = new Set(); let freni = {};
  const daSuonare = () => OGG(jget(K("suona"), {})), manca = (v, j) => v === 1 || (Array.isArray(v) ? v.includes(j) : OGG(v)[j] !== undefined);
  const segnaNuovo = mid => { segnaAttesa(mid); if (DEMO || !campanello() && !senzaRegia()) return; inVolo.forEach(v => v.chiavi.delete(mid)); jset(K("suona"), Object.assign(daSuonare(), { [mid]: 1 })); freni = {}; inciampi = 0; urgente = true; };
  /* il conto di un telefono: una partenza in più (1) o una da non contare (-1); senza numero, con quel telefono si è finito */
  const conta = (j, chiavi, di) => { const q = daSuonare(); chiavi.forEach(i => { const v = OGG(q[i]); if (v[j] === undefined) return; if (di) v[j] += di; else delete v[j]; if (!Object.keys(v).length) delete q[i]; }); jset(K("suona"), q); };
  const riprovaPresto = () => { freni = {}; suona(); const a = inAttesa(); if (document.hidden && Object.keys(daSuonare()).some(i => a[i])) sync(); };
  addEventListener("online", riprovaPresto); document.addEventListener("visibilitychange", () => { if (document.hidden) riprovaPresto(); });
  const invitoDi = i => /^[es]:/.test(i) ? mio.cene.find(x => x.id === i.slice(2)) : null, nomeCorto = c => nome(c).slice(0, 30).replace(/\p{Cs}/gu, ""); /* senza mezze faccine in fondo */
  /* che cosa c'è nella busta per d: tutto quello che là aspetta, non solo la cosa che la fa partire (suoi: gli inviti appena messi o spostati, se ce ne sono). Di quelle che un telefono spento
     o senza rete non ha ancora ricevuto Apple tiene solo l'ultima. In LUNGA stanno sessanta ore, una chiamata e dieci inviti: prima quelli appena messi o spostati, poi i più vicini. Non uno che nello spazio di
     famiglia non è ancora arrivato: là non lo si troverebbe, e quando arriva davvero non suonerebbe più */
  const perBusta = (l, d, suoi) => { const att = inAttesa(), daL = daLeggere(l, d), ch = daL.filter(chiamaDavvero).pop(), primo = suoi.find(i => i[0] === "e") || suoi[0], quando = new Map(invitiPer(d).filter(x => !att["e:" + x.id] && !att["s:" + x.id]).map(x => [x.id, versioneDi(x)])), suo = primo && invitoDi(primo);
    const i = [...new Set((primo ? [primo] : []).concat(suoi).map(x => x.slice(2)).concat([...quando.keys()]))].filter(k => k.length <= 40).slice(0, 10);
    return Object.assign({ f: Math.floor(lettoFin(d)), m: daL.slice(-60).map(m => Math.floor(m.t)), n: daL.length, da: nomeCorto(io()), w: [io(), +jget(K("visto"), 0) || 0] }, ch && { c: [Math.floor(ch.t), nomeCorto(ch.da), chiamataDi(ch)] },
      i.length && { i, o: i.map(k => quando.get(k) || 0) }, primo && { e: (primo[0] === "e" ? "n" : "s") + (tipoDi(suo) === "festa" ? "f" : "c") + (new Date(suo.q).getTime() >= entro(ARRIVO + 1) ? "l" : "") }); }; /* l: è più lontano di quello che là «In arrivo» mostra */
  /* di queste cose (chiavi), quelle che per d contano ancora: un messaggio, tra quelli già arrivati (l), che non ha letto; un invito a cui deve rispondere */
  const contano = (l, d, chiavi) => { const nuovi = new Set(daLeggere(l, d).map(m => m.id)), aperti = new Set(invitiPer(d).map(x => x.id)); return chiavi.filter(i => invitoDi(i) ? aperti.has(i.slice(2)) : nuovi.has(i)); };
  async function suona() { const q = daSuonare(), lista = Object.keys(q); if (!lista.length || STATO.altroTelefono && !STATO.sostituito) return; /* telefono non ancora accettato: quello che scrive non è arrivato a nessuno, e se viene accettato suonerà allora */
    if (senzaRegia()) return; const c = campanello(), att = inAttesa(), ore = new Map(mio.msgs.map(m => [m.id, m.t])), adesso = Date.now();
    /* un messaggio suona per un giorno; un invito finché è nel futuro, anche se era un altro appuntamento messo da tempo o è rimasto giorni senza rete. Quello che non c'è più non suona */
    const vivo = i => { const x = invitoDi(i); return x ? invitoFuturo(x) : ore.has(i) && (!!att[i] || adesso - ore.get(i) < 864e5); };
    const vivi = c && !STATO.altroTelefono ? lista.filter(vivo) : [], ora = vivi.filter(i => !att[i]), resta = Object.fromEntries(vivi.map(i => [i, att[i] ? q[i] : {}])), partono = [], l = ora.length ? messaggi().filter(m => !(att[m.id] > 0)) : []; /* uno solo corretto c'è già: conta */
    if (ora.length) for (const d of membriChat()) { if (d === io()) continue;
      const suoi = contano(l, d, ora);
      /* più di un apparecchio ce l'ha solo Marco, e di un'icona tolta e rimessa resta qui anche l'iscrizione di prima: suonano tutti. Gli altri hanno un telefono solo */
      for (const [dev, tel] of iscritti(d).filter(([j, x]) => !muto(d, j, x) && suoi.some(i => manca(q[i], j))).slice(0, d === "r" ? 10 : 2)) {
        const n = i => +OGG(q[i])[dev] || 0, vola = i => [...inVolo].some(v => v.dev === dev && v.chiavi.has(i)), sue = suoi.filter(i => manca(q[i], dev) && (n(i) < PARTENZE || vola(i))), chiavi = sue.filter(i => !vola(i));
        sue.forEach(i => { resta[i][dev] = n(i); }); if (!chiavi.length || adesso < OGG(freni[dev]).da) continue;
        partono.push({ d, dev, tel, chi: d + "." + dev, chiavi: new Set(chiavi), dubbia: chiavi.every(n) }); } }
    ora.forEach(i => { if (!Object.keys(resta[i]).length) delete resta[i]; }); jset(K("suona"), resta);
    let eco; const cè = () => eco = eco || chiama(c.u, c.k, []).then(Array.isArray, () => false);
    partono.forEach(v => { inVolo.add(v); consegna(c, v, cè); }); }
  /* una busta per un telefono. Si prepara dopo aver saputo se il servizio c'è, non prima: intanto può esserne partita una più nuova, e questa, arrivando dopo, prenderebbe il suo posto sapendone di meno.
     Quello che intanto è stato tolto, letto o ha avuto risposta non suona più. n è la risposta di Apple: 0 o un rifiuto = di certo non è arrivata, NaN = non si sa */
  async function consegna(c, v, cè) { const può = !v.dubbia || await cè(), a = inAttesa(), l = messaggi().filter(m => !(a[m.id] > 0)), valgono = contano(l, v.d, [...v.chiavi]), dette = contano(l, v.d, Object.keys(daSuonare()).filter(i => !invitoDi(i))); let b = null, n = 0;
    v.chiavi.forEach(i => { if (!valgono.includes(i)) v.chiavi.delete(i); });
    if (v.chiavi.size) try { b = await busta(c, v.tel, perBusta(l, v.d, valgono.filter(invitoDi))); } catch (e) { nota(e, "campanello"); } /* un'iscrizione rovinata non suonerà mai */
    if (b && v.chiavi.size && può) { conta(v.dev, v.chiavi, 1); n = NaN; try { const l = await chiama(c.u, c.k, [b]); if (Array.isArray(l)) n = +l[0]; } catch (e) { nota(e, "campanello"); } if (n >= 0) conta(v.dev, v.chiavi, -1); }
    inVolo.delete(v); if (!v.chiavi.size) return; /* intanto sono state segnate di nuovo (l'invito spostato ancora): suoneranno quando sono arrivate */
    const via = n === 404 || n === 410, sì = n >= 200 && n < 300; /* 404 o 410: per Apple non è più iscritto, non si riprova e lo si fa sapere. Consegnata: diceva anche dei messaggi partiti con un'altra busta, che non serve più rimandare */
    if (!b || via || sì) { conta(v.dev, sì ? [...v.chiavi, ...dette] : v.chiavi); delete freni[v.dev]; if (via) segnaMuti([[v.chi, v.tel.e]]); return; }
    const f = +OGG(freni[v.dev]).n || 0; freni[v.dev] = { da: Date.now() + (f ? Math.min(60, 2 ** f - 1) * 60000 : 2900), n: f + 1 }; if (!f) setTimeout(suona, 3000); }
  /* Regia: si collega con l'indirizzo del servizio. La chiave della famiglia nasce qui la prima volta, e resta la stessa anche scollegando */
  const soloRegia = () => { if (io() !== "r") throw new Error("solo Regia"); }, segnaCampana = x => { mio.campanello = Object.assign({}, mio.campanello, x, { t: oraDopo(OGG(mio.campanello).t) }); salvaMio(); avvisa(); presto(); };
  const chiaveCampana = async () => { const k = await crypto.subtle.generateKey(EC, true, ["sign", "verify"]); return { k: b64u(await crypto.subtle.exportKey("raw", k.publicKey)), d: (await crypto.subtle.exportKey("jwk", k.privateKey)).d }; };
  const ALTRO_CODICE = "a quell'indirizzo Cloudflare risponde, ma non con il codice di Family: incollalo al posto di quello che c'è e tocca «Deploy» (o per oggi sono finite le chiamate gratuite: in quel caso riprova domani)";
  async function chiediCampana(u, k, b) { let l; try { l = await chiama(u, k, b); } catch (e) { if (e.scaduta) throw new Error("il servizio non ha risposto in tempo: riprova tra poco"); /* un servizio senza il nostro codice non lascia leggere la risposta, ma c'è */
      try { await conTempo(u, 20000, signal => fetch(u, { mode: "no-cors", cache: "no-store", credentials: "omit", referrerPolicy: "no-referrer", signal }), () => 0, "c'è"); } catch (x) { throw new Error("il servizio non risponde: controlla la rete e l'indirizzo"); } throw new Error(ALTRO_CODICE); }
    if (!Array.isArray(l)) throw new Error(ALTRO_CODICE); return l; }
  async function collegaCampana(x) { soloRegia(); const u = indirizzoCampana(x); if (!u) throw new Error("l'indirizzo giusto è quello di Cloudflare che finisce con workers.dev");
    await sync(); if (STATO.fase !== "ok") throw new Error(STATO.err || "lo spazio di famiglia non risponde: riprova tra poco"); /* può averlo già collegato l'altro dispositivo di Regia: con un'altra chiave dovrebbero iscriversi di nuovo tutti */
    const nuova = OGG(mio.campanello).d ? {} : await chiaveCampana(); await chiediCampana(u, nuova.k || mio.campanello.k, []); segnaCampana(Object.assign(nuova, { u })); }
  const scollegaCampana = () => { soloRegia(); if (mio.campanello) segnaCampana({ u: "" }); };
  /* «Prova»: suona solo questo telefono, e se qualcosa non va dice che cosa. Regia può provare anche i telefoni di un altro (chi): l'avviso dice di chi è la prova e, come ogni busta, quello
     che là aspetta (potrebbe prendere il posto di una non ancora arrivata); se per Apple uno non è più iscritto lo si segna (vedi muto) */
  async function provaCampana(chi) { const c = campanello(), altro = !!chi && chi !== io(), via = n => n === 404 || n === 410; if (altro) soloRegia(); else if (!campanaAccesa()) throw new Error("prima attiva gli avvisi su questo telefono");
    const tel = altro ? iscritti(chi).slice(0, 10) : [[DEV, mio.push[DEV]]]; if (!c || !tel.length) throw new Error(nome(chi) + " non ha ancora attivato gli avvisi");
    const att = inAttesa(), dati = altro ? Object.assign(perBusta(messaggi().filter(m => !(att[m.id] > 0)), chi, []), { p: 1 }) : { p: 1 }, b = (await Promise.all(tel.map(async x => { try { return [x, await busta(c, x[1], dati)]; } catch (e) { nota(e, "campanello"); return null; } }))).filter(Boolean);
    if (!b.length) throw new Error("l'iscrizione di " + nome(chi || io()) + " è rovinata: su quel telefono spegni e riattiva gli avvisi, da ☰ → Impostazioni");
    const l = await chiediCampana(c.u, c.k, b.map(x => x[1])); if (altro) segnaMuti(b.filter((_, i) => via(l[i])).map(([[j, x]]) => [chi + "." + j, x.e])); if (l.some(n => n >= 200 && n < 300)) return; const n = l.find(via) || l[0];
    throw new Error(n === 403 ? "Apple non accetta la firma: controlla che data e ora del telefono siano giuste e riprova" : via(n) ? (altro ? "per Apple il telefono di " + nome(chi) + " non è più iscritto: si iscrive di nuovo da solo la prossima volta che lì si apre l'app" : "per Apple questo telefono non è più iscritto: spegni gli avvisi qui e riattivali") : "Apple non risponde" + (n ? " (" + n + ")" : "") + ": riprova tra poco"); }
  /* ---------- i suoni: tutti creati qui con Web Audio (oscillatori e rumore filtrato). Nessun file audio, niente di copiato.
     L'iPhone lascia suonare solo dopo un tocco: al primo tocco l'audio si sveglia. Se non è sveglio il suono si salta (non parte in ritardo).
     Si spengono da Impostazioni (chiave «fm-suoni» sul telefono). Con il tasto laterale del silenzioso l'iPhone li tace comunque. ---------- */
  const SUONI = (() => { let ac = null, usc = null, bianco = null, lungo = null; const reg = [], ultimo = {};
    const acceso = () => { try { return localStorage.getItem("fm-suoni") !== "0"; } catch (e) { return true; } };
    const ctx = () => { if (ac) return ac; const C = window.AudioContext || window.webkitAudioContext; if (!C) return null;
      try { ac = new C(); usc = ac.createGain(); usc.gain.value = .85; const co = ac.createDynamicsCompressor(); usc.connect(co); co.connect(ac.destination);
        bianco = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); const d = bianco.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } catch (e) { ac = null; } return ac; };
    /* il tasto laterale del silenzioso fa tacere anche questi suoni (sono «suoni d'ambiente» per l'iPhone). Chi vuole sentirli lo stesso lo sceglie in
       Impostazioni: dove l'iPhone lo permette (navigator.audioSession, iOS 16.4 e seguenti) la sessione diventa «playback». Spento di partenza. */
    const forte = () => { try { return localStorage.getItem("fm-suoni-forte") === "1"; } catch (e) { return false; } };
    const puoForte = () => { try { return !!(navigator.audioSession && "type" in navigator.audioSession); } catch (e) { return false; } };
    const sessione = () => { try { if (puoForte()) navigator.audioSession.type = acceso() && forte() ? "playback" : "auto"; } catch (e) {} };
    sessione();
    /* sull'iPhone l'audio si addormenta quando l'app va in secondo piano, arriva una chiamata o si blocca lo schermo: al ritorno può risultare
       «acceso» ma muto, e risvegliarlo non basta. Per questo al primo tocco dopo ogni ritorno (e ogni volta che lo stato non è buono) l'audio
       si rifà da capo: costa pochissimo. Un suono muto di un istante, dentro il tocco, lo sblocca del tutto. */
    let sospetto = false, sbloccato = null, rifatti = 0;
    const rifai = () => { const v = ac; if (v) rifatti++; ac = null; usc = null; bianco = null; sbloccato = null; lungo = null; try { if (v && v.close) { const r = v.close(); if (r && r.catch) r.catch(() => {}); } } catch (e) {} };
    const sveglia = () => { if (!acceso()) return; if (ac && (sospetto || ac.state === "interrupted" || ac.state === "closed")) rifai(); sospetto = false; const a = ctx(); if (!a) return; sessione();
      if (a.state !== "running") { try { a.resume().catch(() => {}); } catch (e) {} }
      if (sbloccato !== a) { try { const b = a.createBufferSource(); b.buffer = a.createBuffer(1, 1, a.sampleRate); b.connect(a.destination); b.start(0); sbloccato = a; } catch (e) {} } };
    /* quando l'app va in secondo piano o si blocca lo schermo l'audio si chiude: se restasse aperto l'iPhone lo tratterebbe come un lettore e
       mostrerebbe sulla schermata di blocco il riquadro con l'indirizzo del sito e il tasto pausa. Al primo tocco dopo il ritorno si rifà da capo. */
    const chiudi = () => { if (ac) rifai(); sospetto = true; };
    try { document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") sospetto = true; else chiudi(); }); window.addEventListener("pagehide", chiudi); window.addEventListener("pageshow", e => { if (e.persisted) sospetto = true; }); } catch (e) {}
    try { ["pointerdown", "touchend", "click", "keydown"].forEach(ev => window.addEventListener(ev, sveglia, { capture: true, passive: true })); } catch (e) {}
    const esci = (n, pan) => { if (pan && ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, pan)); n.connect(p); p.connect(usc); } else n.connect(usc); };
    const inv = (g, t, a, d, v) => { g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(.0002, v), t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); };
    /* una nota: f (e f2 se scivola), t quando, a attacco, d durata, v volume, tipo dell'onda, vib [quante volte al secondo, di quanto] */
    function tono(o) { const t = ac.currentTime + (o.t || 0), a = o.a || .004, os = ac.createOscillator(), g = ac.createGain(); os.type = o.tipo || "sine"; os.frequency.setValueAtTime(o.f, t); if (o.f2) os.frequency.exponentialRampToValueAtTime(o.f2, t + a + o.d);
      if (o.vib) { const l = ac.createOscillator(), lg = ac.createGain(); l.frequency.value = o.vib[0]; lg.gain.value = o.vib[1]; l.connect(lg); lg.connect(os.frequency); l.start(t); l.stop(t + a + o.d + .1); }
      inv(g, t, a, o.d, o.v || .2); os.connect(g); esci(g, o.pan); os.start(t); os.stop(t + a + o.d + .08); }
    /* un soffio di rumore passato in un filtro: f la frequenza del filtro (f2 se scivola), q quanto è stretto */
    function soffio(o) { const t = ac.currentTime + (o.t || 0), a = o.a || .002, s = ac.createBufferSource(), fi = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = bianco; s.loop = true; fi.type = o.tipo || "bandpass"; fi.frequency.setValueAtTime(o.f || 2000, t); if (o.f2) fi.frequency.exponentialRampToValueAtTime(o.f2, t + a + o.d); fi.Q.value = o.q || 1;
      inv(g, t, a, o.d, o.v || .2); s.connect(fi); fi.connect(g); esci(g, o.pan); s.start(t, Math.random() * .9); s.stop(t + a + o.d + .08); }
    /* un suono lungo (la canzoncina del compleanno) ha un canale suo: «resta» dice quanti millesimi mancano alla fine (0 se non sta suonando), «zitto» lo fa
       tacere sfumando, come la festa che si chiude. Se l'audio viene chiuso (app in secondo piano) tace insieme a tutto il resto */
    const resta = () => lungo && lungo.ac === ac && ac.state === "running" ? Math.max(0, Math.round((lungo.fino - ac.currentTime) * 1000)) : 0;
    const zitto = () => { const l = lungo; lungo = null; if (!l || l.ac !== ac) return;
      try { l.nodi.forEach(n => { n.gain.cancelScheduledValues(ac.currentTime); n.gain.setTargetAtTime(0, ac.currentTime, .09); }); setTimeout(() => l.nodi.forEach(n => { try { n.disconnect(); } catch (e) {} }), 700); } catch (e) {} };
    /* «Tanti auguri a te»: melodia tradizionale, di pubblico dominio. Note [altezza MIDI, durata in quarti] in sol, tre quarti, con la levata; il nome è tenuto un quarto in più.
       Sotto, gli accordi [nome, quarti] */
    const AUGURI = [[74, .75], [74, .25], [76, 1], [74, 1], [79, 1], [78, 2], [74, .75], [74, .25], [76, 1], [74, 1], [81, 1], [79, 2], [74, .75], [74, .25], [86, 1], [83, 1], [79, 1], [78, 1], [76, 2], [84, .75], [84, .25], [83, 1], [79, 1], [81, 1], [79, 3]],
      VALZER = [["G", 3], ["D", 3], ["D", 3], ["G", 3], ["G", 3], ["C", 4], ["G", 2], ["D", 1], ["G", 3]], ACCORDI = { G: [43, 55, 59, 62], D: [50, 57, 62, 66], C: [48, 55, 60, 64] };
    const fischio = (t, d, v) => { tono({ t, f: 2860, d, v: v * .5, tipo: "square", vib: [47, 70], a: .012 }); tono({ t, f: 2985, d, v: v * .4, tipo: "sine", vib: [47, 90], a: .012 }); soffio({ t, f: 3000, q: 3, d, v: v * .5, a: .012 }); };
    const campana = (t, f, v) => [[1, 1, 1.1], [2.76, .5, .7], [5.4, .22, .4], [8.9, .1, .25]].forEach(p => tono({ t, f: f * p[0], d: p[2], v: v * p[1], a: .002 }));
    const R = {
      /* Barzellette: il «ba-dum-tss» del batterista dopo la battuta */
      barzellette() { tono({ f: 190, f2: 120, d: .14, v: .5 }); soffio({ f: 1800, q: .8, d: .06, v: .25 }); tono({ t: .17, f: 140, f2: 85, d: .17, v: .55 }); soffio({ t: .17, f: 1200, q: .8, d: .06, v: .22 });
        soffio({ t: .4, tipo: "highpass", f: 6500, q: .7, d: .7, v: .3 }); tono({ t: .4, f: 5200, d: .5, v: .03, tipo: "square" }); tono({ t: .4, f: 7340, d: .4, v: .025, tipo: "square" }); },
      /* Muoviti: la campanella del tram, due tocchi, e un filo di rotaia */
      trasporti() { campana(0, 1245, .26); campana(.3, 1245, .3); soffio({ t: .05, tipo: "lowpass", f: 140, q: .7, d: .9, v: .2, a: .2 }); },
      /* Calcio: il fischio del calcio d'inizio e il tocco al pallone */
      calcio() { fischio(0, .55, .32); tono({ t: .72, f: 150, f2: 52, d: .13, v: .6 }); soffio({ t: .72, tipo: "lowpass", f: 900, q: .7, d: .05, v: .3 }); },
      /* gol della squadra del cuore: fischio lungo e il boato dello stadio */
      gol() { fischio(0, .95, .34); soffio({ t: .25, f: 850, q: .5, d: 2.2, v: .34, a: .5 }); soffio({ t: .3, f: 420, q: .6, d: 2.3, v: .26, a: .6 }); soffio({ t: .4, f: 1900, q: .8, d: 1.6, v: .12, a: .5 }); },
      /* fine partita: tre fischi */
      fine() { fischio(0, .28, .3); fischio(.4, .28, .3); fischio(.8, .7, .32); },
      /* Carte: le carte che si mescolano e un accordo che sale (motivo nostro) */
      carte() { for (let k = 0; k < 20; k++) soffio({ t: k * .021 + k * k * .0004, f: 2600 + Math.random() * 2200, q: 1.4, d: .014, v: .13 + Math.random() * .09, pan: (k % 2 ? .35 : -.35) }); soffio({ t: .5, f: 500, f2: 3400, q: 1.2, d: .5, v: .1, a: .15 });
        [293.66, 440, 587.33, 739.99, 880, 1174.66].forEach((f, k) => { tono({ t: .62 + k * .085, f, d: 1.5 - k * .12, v: .11, tipo: "triangle", a: .01 }); tono({ t: .62 + k * .085, f: f * 2.005, d: .9, v: .035, a: .01 }); }); tono({ t: .62, f: 73.42, d: 1.8, v: .16, a: .06 }); },
      /* si mescola e si dà carte: all'inizio di una partita */
      mescola() { for (let k = 0; k < 26; k++) soffio({ t: k * .019, f: 2400 + Math.random() * 2600, q: 1.4, d: .013, v: .12 + Math.random() * .1, pan: (k % 2 ? .4 : -.4) }); [.62, .74, .86].forEach((t, k) => { soffio({ t, f: 3200, q: .9, d: .03, v: .22, pan: [-.5, 0, .5][k] }); tono({ t, f: 180, f2: 90, d: .04, v: .2 }); }); },
      /* i dadi di vetro scossi nella mano (tanti ticchettii chiari) e poi lanciati */
      "dado-lancio"(o) { if (o.moneta) { tono({ f: 5200, d: .5, v: .1 }); tono({ f: 7900, d: .35, v: .06 }); soffio({ f: 6000, q: 3, d: .03, v: .2 }); soffio({ t: .02, f: 700, f2: 2400, q: .9, d: .22, v: .1, a: .08 }); return; }
        for (let k = 0; k < 12; k++) { const t = k * .023 + Math.random() * .012, f = 5200 + Math.random() * 4200, v = .05 + Math.random() * .06, pan = Math.random() - .5; soffio({ t, tipo: "highpass", f: 6000, q: .7, d: .005, v: v * 1.6, pan, a: .0008 }); tono({ t, f, d: .022 + Math.random() * .02, v, pan, a: .0008 }); tono({ t, f: f * 1.53, d: .016, v: v * .5, pan, a: .0008 }); }
        soffio({ t: .27, f: 900, f2: 2800, q: .8, d: .2, v: .07, a: .09 }); },
      /* un rimbalzo sul tavolo: forza da 0 a 1 (da quanto in alto cade), pan da −1 (sinistra) a 1 (destra).
         Vetro su legno: uno schiocco secco, poi parziali alte e non armoniche (suonano più a lungo se il colpo è forte) e un filo di legno sotto;
         i colpi forti battono due o tre volte in pochi centesimi di secondo, spigolo e poi faccia, come fa un dado vero. */
      "dado-urto"(o) { const f = Math.max(.06, Math.min(1, o.forza || .5)), pan = o.pan || 0, sv = 1 + (Math.random() - .5) * .14;
        if (o.moneta) { soffio({ f: 6200, q: 2.5, d: .02, v: .22 * f, pan }); [4180, 6120, 9050].forEach((x, k) => tono({ f: x * sv, d: .16 + .32 * f - k * .04, v: (.13 - k * .035) * f, pan })); tono({ f: 190, f2: 100, d: .05, v: .2 * f, pan }); return; }
        const colpo = (t, k) => { soffio({ t, tipo: "highpass", f: 5200, q: .7, d: .005 + .006 * k, v: .5 * k, pan, a: .0008 });
          [3150, 4870, 7240, 9810, 12400].forEach((x, q) => tono({ t, f: x * sv * (1 + (Math.random() - .5) * .03), d: (.03 + .17 * k) / (1 + q * .45), v: .13 * k / (1 + q * .6), pan, a: .0008 }));
          tono({ t, f: 230, f2: 130, d: .028 + .022 * k, v: .17 * k, pan, a: .001 }); };
        colpo(0, f); if (f > .42) colpo(.017 + Math.random() * .018, f * .42); if (f > .78) colpo(.05 + Math.random() * .02, f * .2); },
      /* il dado si ferma: un ultimo tocco di vetro (e uno scintillio se esce 20) */
      "dado-fermo"(o) { soffio({ tipo: "highpass", f: 5500, q: .7, d: .005, v: .12, a: .0008 }); tono({ f: 4300, d: .06, v: .05, a: .0008 }); tono({ f: 6900, d: .04, v: .03, a: .0008 }); if (o.venti) [1318.5, 1568, 2093, 2637].forEach((f, k) => tono({ t: .12 + k * .07, f, d: .5, v: .09, tipo: "triangle" })); },
      /* i mezzi: il tram (campanella e rotaia), il bus (le porte che soffiano e il «din-don» della fermata), la metro (tre note delle porte e il soffio in galleria) */
      tram() { campana(0, 1245, .26); campana(.3, 1245, .3); soffio({ t: .05, tipo: "lowpass", f: 140, q: .7, d: .9, v: .2, a: .2 }); soffio({ t: .5, f: 2600, q: 6, d: .5, v: .03, a: .2 }); },
      bus() { soffio({ tipo: "highpass", f: 3200, f2: 1400, q: .6, d: .42, v: .22, a: .03 }); tono({ t: .5, f: 659.3, d: .45, v: .16, tipo: "triangle", a: .01 }); tono({ t: .5, f: 1318.5, d: .3, v: .04 }); tono({ t: .82, f: 523.3, d: .6, v: .16, tipo: "triangle", a: .01 }); tono({ t: .82, f: 1046.5, d: .35, v: .04 }); tono({ t: .1, f: 78, f2: 62, d: 1.1, v: .12, tipo: "sawtooth", a: .2 }); },
      metro() { [[0, 880], [.2, 698.5], [.4, 587.3]].forEach(([t, f]) => { tono({ t, f, d: .34, v: .17, a: .008 }); tono({ t, f: f * 2, d: .2, v: .04, a: .008 }); }); soffio({ t: .55, f: 260, f2: 1100, q: .7, d: 1.1, v: .22, a: .5 }); soffio({ t: .7, tipo: "lowpass", f: 120, q: .8, d: 1, v: .18, a: .4 }); },
      prova() { campana(0, 1046.5, .22); campana(.22, 1318.5, .22); },
      /* compleanni: «Tanti auguri a te» tutta, nota per nota, col timbro da carillon della canzone della pagina di Natale: campanelle di onde pure a volume basso, un'eco leggera
         al posto del riverbero, niente compressore (ha un canale suo, dritto all'uscita). Sotto, un valzer leggero: il basso sul primo quarto, l'accordo sui due dopo.
         Una nota ribattuta smorza quella di prima alla stessa altezza (come un dito sulla campanella): due onde uguali, sfasate, si mangerebbero a vicenda. o.tra = fra quanti secondi parte */
      auguri(o) { zitto(); const u = .38, da = ac.currentTime + (o.tra || 0) + .05, can = ac.createGain(), eco = ac.createDelay(1), rit = ac.createGain(), fil = ac.createBiquadFilter(), bag = ac.createGain(), hz = m => 440 * Math.pow(2, (m - 69) / 12), viva = {};
        eco.delayTime.value = .31; rit.gain.value = .26; fil.type = "lowpass"; fil.frequency.value = 2400; bag.gain.value = .2; can.connect(ac.destination); can.connect(eco); eco.connect(fil); fil.connect(rit); rit.connect(eco); fil.connect(bag); bag.connect(ac.destination);
        const onda = (f, t, fine, g) => { const os = ac.createOscillator(); os.frequency.value = f; os.connect(g); os.start(t); os.stop(fine); };
        /* una campanella: attacca in 8 millesimi e si spegne da sola (in «coda» secondi scende a un terzo); l'ottava e la doppia ottava si spengono prima: parte brillante, si fa morbida */
        const campanella = (m, t, v, coda) => { const g = ac.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .008); g.gain.setTargetAtTime(0, t + .008, coda); g.connect(can);
          [[1, 1, 0], [2, .44, .35], [4, .11, .12]].forEach(([k, a, c]) => { const p = ac.createGain(); p.gain.setValueAtTime(a, t); if (c) p.gain.setTargetAtTime(0, t, c); p.connect(g); onda(hz(m) * k, t, t + coda * 6 + .1, p); });
          if (viva[m]) viva[m].gain.setTargetAtTime(0, t - .03, .008); viva[m] = g; };
        const morbida = (m, t, v, dur) => { const g = ac.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .03); g.gain.setTargetAtTime(0, t + Math.max(.05, dur * .6), .22); g.connect(can); onda(hz(m), t, t + dur + 1.6, g); };
        let t = da, b = da + u;
        AUGURI.forEach(([m, d]) => { campanella(m, t, .16, Math.min(1.1, .32 + d * u * .7)); t += d * u; });
        VALZER.forEach(([n, q]) => { const a = ACCORDI[n]; morbida(a[0], b, .1, q * u); for (let k = 1; k < Math.min(q, 3); k++) a.slice(1).forEach(m => morbida(m, b + k * u, .034, u)); b += q * u; });
        lungo = { ac, nodi: [can, bag], fino: t + 1 }; }
    };
    /* suona(nome, {…}): torna true se il suono è partito (o partirà appena l'audio si sveglia) */
    function suona(nome, o) { o = o || {}; reg.push(nome); if (reg.length > 80) reg.shift(); if (!acceso() || !R[nome]) return false; const a = ctx(); if (!a) return false;
      const ora = Date.now(); if (!o.sempre && ultimo[nome] && ora - ultimo[nome] < 1200) return false; ultimo[nome] = ora;
      const via = () => { try { R[nome](o); } catch (e) {} };
      if (a.state === "running") via(); else { try { a.resume().then(() => { if (Date.now() - ora < 450) via(); }).catch(() => {}); } catch (e) {} } return true; }
    /* la scheda «Suoni» delle Impostazioni (la stessa in Family e in Muoviti) e i suoi tasti: acceso/spento, prova con esito, «anche col silenzioso» */
    let esito = "";
    function scheda() { const on = acceso(), f = forte();
      return `<div class="card" id="impSuoni"><h3>🔊 Suoni</h3><p>${on ? "Accesi: un suono quando apri Muoviti, le Barzellette, il Calcio o le Carte, i dadi che rimbalzano, il fischio al gol, la canzoncina alla festa di compleanno." : "Spenti."}</p>
        <div style="display:flex;gap:8px"><button class="w alt" data-a="suoni" aria-pressed="${on}">${on ? "Spegni i suoni" : "Accendi i suoni"}</button>${on ? `<button class="w alt" data-a="suonoprova">Prova</button>` : ""}</div>
        ${on ? `<p class="mut" id="impSuoniEsito" role="status" style="margin-top:6px">${esc(esito || (f && puoForte() ? "Si sentono anche con il silenzioso." : "Se non senti niente: guarda il tasto laterale del silenzioso e il volume. Col silenzioso l'iPhone fa tacere questi suoni."))}</p>` : ""}
        ${on && puoForte() ? `<button class="w alt" data-a="suonoforte" aria-pressed="${f}" style="margin-top:6px">${f ? "🔔 Anche col silenzioso: sì" : "🔕 Anche col silenzioso: no"}</button><p class="mut" style="font-size:13px;margin-top:6px">Se lo accendi i suoni si sentono anche col tasto del silenzioso (e la musica di altre app si ferma quando suonano).</p>` : ""}</div>`; }
    function azione(a) { if (a === "suoni") { const v = !acceso(); try { localStorage.setItem("fm-suoni", v ? "1" : "0"); } catch (e) {} esito = ""; rifai(); sessione(); if (v) { sveglia(); suona("prova", { sempre: true }); } return true; } /* spegnere chiude l'audio; accendere lo rifà da capo */
      if (a === "suonoforte") { try { localStorage.setItem("fm-suoni-forte", forte() ? "0" : "1"); } catch (e) {} esito = ""; rifai(); sessione(); sveglia(); suona("prova", { sempre: true }); return true; }
      if (a === "suonoprova") { rifai(); sveglia(); const ok = suona("prova", { sempre: true }); esito = !ok ? "Questo telefono non riesce a far partire l'audio." : "Suono mandato…";
        setTimeout(() => { esito = ac && ac.state === "running" ? "Il suono è partito. Se non l'hai sentito: tasto del silenzioso o volume." : "L'audio non è ancora partito: tocca di nuovo «Prova»."; const p = document.getElementById("impSuoniEsito"); if (p) p.textContent = esito; }, 450); return true; }
      return false; }
    return { suona, resta, zitto, acceso, scheda, azione, forte, puoForte, imposta: v => { try { localStorage.setItem("fm-suoni", v ? "1" : "0"); } catch (e) {} if (!v) rifai(); sessione(); if (v) sveglia(); }, registro: () => reg.slice(), rifatti: () => rifatti, stato: () => ac ? ac.state : "", nomi: () => Object.keys(R),
      /* per le prove: esegue ogni ricetta e dice quali non riescono */
      collauda: () => { if (!ctx()) return ["niente audio"]; return Object.keys(R).map(n => { try { R[n]({ forza: .7, pan: .3 }); R[n]({ moneta: true, venti: true }); return ""; } catch (e) { return n + ": " + (e && e.message); } }).filter(Boolean); } }; })();

  /* ---------- colori leggibili dal colore scelto (11/12/2026) ----------
     Dal colore di una persona ne ricava tre, con il contrasto misurato (regola WCAG): «p» pieno, per i tasti con la scritta bianca (almeno 4,5);
     «t» per le scritte colorate su fondo chiaro (un po' di più, perché le schede sopra gli sfondi sono tinte); «ts» per le scritte al buio.
     Il colore scelto resta quello nella testata e nella barra; tasti e scritte prendono la versione che si legge. */
  function leggibili(hex) { const h = String(hex || "").trim().replace("#", ""), n = h.length === 3 ? h.split("").map(x => x + x).join("") : h; if (!/^[0-9a-f]{6}$/i.test(n)) return null;
    const c = [0, 2, 4].map(i => parseInt(n.slice(i, i + 2), 16)), lum = v => { const f = v.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; },
      con = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); }, es = v => "#" + v.map(x => x.toString(16).padStart(2, "0")).join(""),
      verso = (dest, contro, soglia) => { for (let k = 0; k <= 1.0001; k += .03) { const m = c.map((x, i) => Math.round(x * (1 - k) + dest[i] * k)); if (con(m, contro) >= soglia) return es(m); } return es(dest); };
    return { p: verso([0, 0, 0], [255, 255, 255], 4.55), t: verso([0, 0, 0], [255, 255, 255], 7), ts: verso([255, 255, 255], [28, 28, 30], 6.4) }; }
  /* li mette su un elemento (la radice, di solito); quali: "pt" tutti, "t" solo quelli per le scritte */
  function accento(el, hex, quali) { const L = leggibili(hex); if (!el || !L) return; if (quali !== "t") el.style.setProperty("--fm-acc-p", L.p); else el.style.removeProperty("--fm-acc-p"); el.style.setProperty("--fm-acc-t", L.t); el.style.setProperty("--fm-acc-ts", L.ts); }

  /* ---------- sfondi di pagina (11/12/2026): la città vista dall'alto per i trasporti, la carta da lettere per i messaggi ----------
     Poco invadenti, come il campo del Calcio: un velo fermo sotto il contenuto. Nell'app personale sta sotto tutta la pagina (classi sulla radice);
     nell'app di Marco, dove Family è un pannello che scorre, sta dentro il pannello (metti(tipo, pannello)); la città di Muoviti la disegna «citta()»
     dentro lo sfondo che c'è già. Chi ha scelto una sua foto come sfondo tiene la foto. I colori vengono da quelli della pagina: vale anche al buio. */
  const SFONDI = (() => {
    const CITTA = `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" aria-hidden="true"><defs>
<pattern id="sfIso" width="52" height="70" patternUnits="userSpaceOnUse" patternTransform="rotate(-24)"><rect class="sf-i" x="4" y="4" width="44" height="62" rx="3"/></pattern>
<pattern id="sfCorsi" width="208" height="280" patternUnits="userSpaceOnUse" patternTransform="rotate(-24)"><rect class="sf-t" x="0" y="0" width="8" height="280"/><rect class="sf-t" x="0" y="0" width="208" height="8"/><path class="sf-m" d="M4 0V280" fill="none" stroke-width="1.2" stroke-dasharray="7 7"/></pattern></defs>
<rect width="100%" height="100%" fill="url(#sfIso)"/><rect width="100%" height="100%" fill="url(#sfCorsi)"/>
<g transform="rotate(-24 200 430)"><rect class="sf-v" x="60" y="238" width="96" height="132" rx="10"/><rect class="sf-v" x="268" y="588" width="148" height="62" rx="10"/><circle class="sf-t" cx="212" cy="444" r="30"/><circle class="sf-v" cx="212" cy="444" r="13"/></g>
<path class="sf-f1" d="M430 -20C360 120 470 260 380 420S300 700 420 900" fill="none" stroke-width="46" stroke-linecap="round"/><path class="sf-f2" d="M430 -20C360 120 470 260 380 420S300 700 420 900" fill="none" stroke-width="30" stroke-linecap="round"/>
<g transform="rotate(-24 200 430)" fill="none" stroke-linecap="round" stroke-linejoin="round"><path class="sf-l" d="M-80 144H108V424H316V704H520" stroke-width="5"/>
<g class="sf-p" stroke-width="2.5"><circle cx="4" cy="144" r="5"/><circle cx="108" cy="144" r="5"/><circle cx="108" cy="284" r="5"/><circle cx="108" cy="424" r="5"/><circle cx="212" cy="424" r="5"/><circle cx="316" cy="424" r="5"/><circle cx="316" cy="564" r="5"/><circle cx="316" cy="704" r="5"/></g></g></svg>`;
    /* la pergamena (11/12/2026), per le Carte: un grande cerchio con le tacche (come il medaglione del tavolo), stelline e due carte coperte negli angoli. Disegno nostro, nessun simbolo ufficiale */
    const PERG = `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" aria-hidden="true"><svg width="100%" height="100%" viewBox="-200 -430 400 860" preserveAspectRatio="xMidYMid slice" overflow="visible" fill="none" stroke-linecap="round" stroke-linejoin="round">
<g class="sf-g"><circle r="158" stroke-width="1.4"/><circle r="146" stroke-width="7" stroke-dasharray="1.6 13.69"/><circle r="126" stroke-width="1"/><circle r="64" stroke-width="1" stroke-dasharray="3 7"/>
<path d="M0-126V-64M0 64V126M-126 0H-64M64 0H126M-89-89L-45-45M45 45L89 89M89-89L45-45M-45 45L-89 89" stroke-width="1"/>
<path d="M0-40L9-9 40 0 9 9 0 40-9 9-40 0-9-9Z" stroke-width="1.4"/></g>
<g class="sf-g" stroke-width="1.4"><g transform="translate(-128 -318) rotate(-16)"><rect x="-38" y="-53" width="76" height="106" rx="9"/><rect x="-30" y="-45" width="60" height="90" rx="5" stroke-width=".9"/><path d="M0-16L5-5 16 0 5 5 0 16-5 5-16 0-5-5Z" stroke-width="1"/></g>
<g transform="translate(132 322) rotate(14)"><rect x="-38" y="-53" width="76" height="106" rx="9"/><rect x="-30" y="-45" width="60" height="90" rx="5" stroke-width=".9"/><path d="M0-16L5-5 16 0 5 5 0 16-5 5-16 0-5-5Z" stroke-width="1"/></g></g>
<g class="sf-s"><path d="M120-300l3 8 8 3-8 3-3 8-3-8-8-3 8-3zM-150-150l2 6 6 2-6 2-2 6-2-6-6-2 6-2zM160 120l2 6 6 2-6 2-2 6-2-6-6-2 6-2zM-120 300l3 8 8 3-8 3-3 8-3-8-8-3 8-3zM40-380l2 5 5 2-5 2-2 5-2-5-5-2 5-2zM-30 380l2 5 5 2-5 2-2 5-2-5-5-2 5-2z"/>
<circle cx="-170" cy="40" r="1.8"/><circle cx="175" cy="-60" r="1.8"/><circle cx="60" cy="250" r="1.8"/><circle cx="-70" cy="-250" r="1.8"/><circle cx="150" cy="-200" r="1.4"/><circle cx="-160" cy="200" r="1.4"/></g></svg></svg>`;
    /* le varianti (11/12/2026, pomeriggio): ogni pagina ha due sfondi tra cui scegliere dalle Impostazioni, oppure nessuno */
    const BINARI = `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" aria-hidden="true"><defs><pattern id="sfTrav" width="44" height="24" patternUnits="userSpaceOnUse"><rect class="sf-tr" x="4" y="9" width="36" height="6" rx="1.5"/></pattern></defs>
<rect x="4" y="0" width="44" height="100%" fill="url(#sfTrav)"/><rect class="sf-ro" x="13" y="0" width="3" height="100%"/><rect class="sf-ro" x="36" y="0" width="3" height="100%"/>
<svg x="100%" overflow="visible"><g transform="translate(-48 0)"><rect x="0" y="0" width="44" height="3000" fill="url(#sfTrav)"/><rect class="sf-ro" x="9" y="0" width="3" height="3000"/><rect class="sf-ro" x="32" y="0" width="3" height="3000"/></g></svg>
<line class="sf-me" x1="50%" y1="0" x2="50%" y2="100%" stroke-width="3" stroke-dasharray="22 26"/></svg>`;
    const FUMETTI = `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" aria-hidden="true"><defs><pattern id="sfFum" width="168" height="168" patternUnits="userSpaceOnUse"><g class="sf-d" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
<path d="M14 20h40a7 7 0 0 1 7 7v18a7 7 0 0 1-7 7H32l-10 9v-9h-8a7 7 0 0 1-7-7V27a7 7 0 0 1 7-7z"/><path d="M20 31h28M20 40h18"/><path d="M118 36c0-9 12-11 14-2 2-9 14-7 14 2 0 10-14 18-14 18s-14-8-14-18z"/>
<rect x="88" y="98" width="50" height="34" rx="5"/><path d="M88 103l25 17 25-17"/><path d="M16 122l44-16-14 40-9-15-21-9z"/><path d="M37 131l23-25"/><path d="M150 140l4 4m0-4l-4 4M70 12l4 4m0-4l-4 4"/></g>
<g class="sf-dp"><circle cx="84" cy="70" r="2.4"/><circle cx="150" cy="84" r="2.4"/><circle cx="70" cy="152" r="2.4"/></g></pattern></defs><rect width="100%" height="100%" fill="url(#sfFum)"/></svg>`;
    const TAPPETO = `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" aria-hidden="true"><defs><pattern id="sfRombi" width="30" height="30" patternUnits="userSpaceOnUse"><path class="sf-q" d="M15 9l6 6-6 6-6-6z" fill="none" stroke-width="1"/></pattern></defs>
<rect width="100%" height="100%" fill="url(#sfRombi)"/><svg width="100%" height="100%" viewBox="-200 -430 400 860" preserveAspectRatio="xMidYMid slice" overflow="visible" fill="none"><g class="sf-q2"><rect x="-176" y="-360" width="352" height="720" rx="120" stroke-width="2"/><rect x="-164" y="-348" width="328" height="696" rx="108" stroke-width="1"/><ellipse rx="92" ry="128" stroke-width="1.4"/><path d="M0-30L10-10 30 0 10 10 0 30-10 10-30 0-10-10Z" stroke-width="1.4"/></g></svg></svg>`;
    const AREA = `<g class="sf-k" fill="none" stroke-width="2"><rect x="13.84" y="0" width="40.32" height="16.5" vector-effect="non-scaling-stroke"/><rect x="24.84" y="0" width="18.32" height="5.5" vector-effect="non-scaling-stroke"/><path d="M26.69 16.5A9.15 9.15 0 0 0 41.31 16.5" vector-effect="non-scaling-stroke"/><path d="M0 1.6A1.6 1.6 0 0 0 1.6 0M66.4 0A1.6 1.6 0 0 0 68 1.6" vector-effect="non-scaling-stroke"/></g><circle class="sf-kp" cx="34" cy="11" r=".55"/>`;
    const CAMPETTO = `<div class="sf-righe"><svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" aria-hidden="true"><rect class="sf-k" x="3%" y="0" width="94%" height="100%" fill="none" stroke-width="2"/><line class="sf-k" x1="3%" y1="50%" x2="97%" y2="50%" stroke-width="2"/>
<svg x="3%" y="0" width="94%" height="100%" viewBox="0 0 68 24" preserveAspectRatio="xMidYMin meet" overflow="visible">${AREA}</svg><svg x="3%" y="0" width="94%" height="100%" viewBox="0 0 68 24" preserveAspectRatio="xMidYMax meet" overflow="visible"><g transform="translate(0 24) scale(1 -1)">${AREA}</g></svg>
<svg x="3%" y="0" width="94%" height="100%" viewBox="0 0 68 20" preserveAspectRatio="xMidYMid meet" overflow="visible"><circle class="sf-k" cx="34" cy="10" r="9.15" fill="none" stroke-width="2" vector-effect="non-scaling-stroke"/><circle class="sf-kp" cx="34" cy="10" r=".7"/></svg></svg></div>`;
    function stile() { if (document.getElementById("fmSfStile")) return; const st = document.createElement("style"); st.id = "fmSfStile"; st.textContent = `
#fmSf{position:fixed;inset:0;z-index:-1;pointer-events:none}#fmSf.dentro{position:sticky;inset:auto;top:0;height:0}
.sf-c{position:absolute;inset:0;overflow:hidden;--sf-t:var(--fm-bg,var(--bg,#fff));--sf-n:var(--fm-ink,var(--ink,#1c1c1e));--sf-a:var(--c,var(--a,var(--or,#ff7a33)));background:var(--sf-t)}
#fmSf.dentro .sf-c{inset:0 0 auto;height:100vh}html.con-tinta #fmSf:not(.dentro) .sf-c,#mvSf .sf-c{background:none}
.sf-c svg{position:absolute;inset:0;display:block}.sf-c::after{content:"";position:absolute;inset:0;background:radial-gradient(130% 85% at 50% 45%,transparent 55%,color-mix(in srgb,var(--sf-n) 7%,transparent))}
/* la città */
.sf-c .sf-i{fill:color-mix(in srgb,#5b7a99 18%,var(--sf-t))}.sf-c .sf-t{fill:var(--sf-t)}.sf-c .sf-m{stroke:color-mix(in srgb,#c9a85a 40%,var(--sf-t))}.sf-c .sf-v{fill:color-mix(in srgb,#3aa655 20%,var(--sf-t))}
.sf-c .sf-f1{stroke:color-mix(in srgb,#3b8fd6 25%,var(--sf-t))}.sf-c .sf-f2{stroke:color-mix(in srgb,#3b8fd6 16%,var(--sf-t))}.sf-c .sf-l{stroke:var(--sf-a);stroke-opacity:.3}.sf-c .sf-p{fill:var(--sf-t);stroke:var(--sf-a);stroke-opacity:.5}
/* i binari */
.sf-c.binari::before{content:"";position:absolute;inset:0;background:color-mix(in srgb,#5b6570 9%,transparent)}.sf-c .sf-tr{fill:color-mix(in srgb,#8a6a3a 24%,var(--sf-t))}.sf-c .sf-ro{fill:color-mix(in srgb,#5b6570 42%,var(--sf-t))}.sf-c .sf-me{stroke:color-mix(in srgb,var(--sf-n) 9%,var(--sf-t))}
/* la carta da lettere, i fumetti */
.sf-c.carta::before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent 30px,rgba(214,82,82,.24) 30px,rgba(214,82,82,.24) 31.5px,transparent 31.5px),repeating-linear-gradient(180deg,transparent 0 33px,color-mix(in srgb,#4a78c0 22%,transparent) 33px 34px),color-mix(in srgb,#f1d7a0 20%,transparent)}
.sf-c.fumetti::before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,color-mix(in srgb,#f5c79a 16%,transparent),color-mix(in srgb,#f0a878 20%,transparent))}.sf-c .sf-d{stroke:color-mix(in srgb,#8a5a2b 26%,transparent)}.sf-c .sf-dp{fill:color-mix(in srgb,#8a5a2b 26%,transparent)}
/* la pergamena, il tappeto verde */
.sf-c.pergamena::before{content:"";position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 46%,transparent 46%,color-mix(in srgb,#8a5a2b 16%,transparent)),color-mix(in srgb,#e6cd97 30%,transparent)}
:root[data-tema=scuro] .sf-c.pergamena::before{background:radial-gradient(120% 80% at 50% 30%,color-mix(in srgb,#c99a4a 16%,transparent),transparent 62%),radial-gradient(120% 90% at 50% 50%,transparent 40%,rgba(0,0,0,.7)),#17120b}@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .sf-c.pergamena::before{background:radial-gradient(120% 80% at 50% 30%,color-mix(in srgb,#c99a4a 16%,transparent),transparent 62%),radial-gradient(120% 90% at 50% 50%,transparent 40%,rgba(0,0,0,.7)),#17120b}}
.sf-c .sf-g{stroke:color-mix(in srgb,#8a5a2b 60%,transparent)}.sf-c .sf-s{fill:color-mix(in srgb,#b8862f 62%,transparent)}
.sf-c.tappeto::before{content:"";position:absolute;inset:0;background:radial-gradient(110% 75% at 50% 46%,color-mix(in srgb,#2f8f5a 14%,transparent),color-mix(in srgb,#1f6b43 26%,transparent))}.sf-c .sf-q{stroke:color-mix(in srgb,#1f6b43 32%,transparent)}.sf-c .sf-q2{stroke:color-mix(in srgb,#b8923a 85%,transparent)}
/* il campo: solo le righe */
.sf-c.campetto::before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(180deg,color-mix(in srgb,#2f8f49 13%,transparent) 0 8.3334%,color-mix(in srgb,#2f8f49 8%,transparent) 8.3334% 16.6667%)}
.sf-c .sf-righe{position:absolute;left:0;right:0;top:calc(env(safe-area-inset-top,0px) + 64px);bottom:calc(env(safe-area-inset-bottom,0px) + 72px)}#fmSf.dentro .sf-righe{top:calc(env(safe-area-inset-top,0px) + 104px);bottom:calc(env(safe-area-inset-bottom,0px) + 86px)}
.sf-c .sf-k{stroke:color-mix(in srgb,#2f8f49 55%,var(--sf-t))}.sf-c .sf-kp{fill:color-mix(in srgb,#2f8f49 55%,var(--sf-t))}
/* la pagina sopra lo sfondo: schede «a vetro» (un po' trasparenti, con lo sfondo sfocato sotto: si vede il colore ma le scritte restano nitide),
   filo sottile di bordo, scritte grigie più scure. Le misure sono controllate da sorgenti/prove/sfondi_t.py (contrasto di ogni scritta) */
html.sf-su body{background:transparent!important}html.sf-su header{background:color-mix(in srgb,var(--fm-bg) 74%,transparent);-webkit-backdrop-filter:blur(16px) saturate(1.3);backdrop-filter:blur(16px) saturate(1.3)}
:is(html,#fmRegia).sf-su{--sf-v:82%;--sf-b:14px;--fm-mut:color-mix(in srgb,var(--fm-ink) 72%,transparent)}:is(html,#fmRegia):is(.sf-carta,.sf-fumetti){--sf-v:86%}
/* nelle Carte le schede sono molto più trasparenti e non sfocate (11/12/2026, sera): le pagine sono fitte di schede, altrimenti lo sfondo non si vede mai */
:is(html,#fmRegia):is(.sf-pergamena,.sf-tappeto){--sf-v:46%;--sf-b:0px;--fm-mut:color-mix(in srgb,var(--fm-ink) 82%,transparent)}
:is(html,#fmRegia).sf-su .fm .card,html.sf-su #main :is(.card,.tile,.oggi-tram,.vc-oggi){background:color-mix(in srgb,var(--fm-card) var(--sf-v),transparent);background-image:linear-gradient(122deg,var(--v-r) 0,var(--v-r2) 26%,transparent 26.4%),linear-gradient(180deg,var(--v-g),transparent 36%);-webkit-backdrop-filter:blur(var(--sf-b)) saturate(1.25);backdrop-filter:blur(var(--sf-b)) saturate(1.25);border-color:color-mix(in srgb,var(--fm-ink) 9%,transparent);box-shadow:inset 0 1px 0 var(--v-l),inset 0 -1px 0 var(--v-o),inset 0 -10px 14px -12px var(--v-o),0 0 0 1px var(--v-b),var(--v-d)}
:is(html,#fmRegia).sf-su .fm .back{background:color-mix(in srgb,var(--fm-card) 86%,transparent);margin:0 0 6px;padding:7px 14px 7px 11px;border-radius:999px;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--fm-ink) 9%,transparent)}
:is(html,#fmRegia).sf-su #fmDis{background:color-mix(in srgb,var(--fm-bg) 64%,transparent);-webkit-backdrop-filter:blur(12px) saturate(1.2);backdrop-filter:blur(12px) saturate(1.2);border-radius:var(--r-l,20px);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--fm-ink) 6%,transparent)}
:is(html,#fmRegia).sf-su .fm :is(.chat-t,.compose2){background:color-mix(in srgb,var(--fm-bg) 72%,transparent);-webkit-backdrop-filter:blur(14px) saturate(1.2);backdrop-filter:blur(14px) saturate(1.2);margin:4px -8px 0;padding:4px 8px 4px;border-radius:var(--r-l,20px);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--fm-ink) 7%,transparent)}:is(html,#fmRegia).sf-su .fm .chat-t{margin:0 -8px;padding:3px 8px;border-radius:0 0 var(--r-l,20px) var(--r-l,20px)}:is(html,#fmRegia).sf-su .fm .compose2{padding-bottom:24px}
:is(html,#fmRegia).sf-su .fm>.mut,:is(html,#fmRegia).sf-su #fmCorpo>p.mut,html.sf-su #main>.mut,html.sf-su #main>p{text-shadow:0 0 8px var(--fm-bg),0 0 3px var(--fm-bg)}
/* la scheda delle Impostazioni */
.fm .sf-riga{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:7px 0 0}.fm .sf-riga>b{flex:1 0 100%;font-size:14px}.fm .sf-riga button{flex:1 1 auto}.fm .sf-riga button[aria-pressed=true]{box-shadow:0 0 0 2px color-mix(in srgb,var(--a) 35%,transparent)}`; document.head.appendChild(st); }
    const DIS = { citta: CITTA, binari: BINARI, carta: "", fumetti: FUMETTI, pergamena: PERG, tappeto: TAPPETO, campetto: CAMPETTO };
    const CL = ["sf-su"].concat(Object.keys(DIS).map(k => "sf-" + k));
    /* le scelte: per ogni pagina due sfondi (il primo è quello che c'è se non si tocca niente) oppure «no». Restano su questo telefono */
    const SCELTE = { trasporti: ["🚋 Muoviti", ["citta", "🏙️ Città"], ["binari", "🛤️ Binari"]], messaggi: ["💬 Messaggi", ["carta", "📝 Carta da lettere"], ["fumetti", "💭 Fumetti"]],
      carte: ["🃏 Carte", ["pergamena", "📜 Pergamena"], ["tappeto", "🟢 Tappeto verde"]], calcio: ["⚽ Calcio", ["campo", "🏟️ Campo"], ["campetto", "📐 Solo le righe"]] };
    const leggi = () => { try { return JSON.parse(localStorage.getItem("fm-sfondi") || "{}") || {}; } catch (e) { return {}; } };
    function di(sez) { const S = SCELTE[sez]; if (!S) return null; const v = leggi()[sez]; if (v === "no") return null; return S.slice(1).some(x => x[0] === v) ? v : S[1][0]; }
    function scegli(sez, v) { if (!SCELTE[sez]) return; const d = leggi(); d[sez] = v; try { localStorage.setItem("fm-sfondi", JSON.stringify(d)); } catch (e) {} }
    /* la scheda «Sfondi delle pagine» delle Impostazioni (la stessa in Family e nell'app di Marco): solo le pagine che uno ha */
    function scheda(tutte) { stile(); let att = []; try { att = window.FM.moduliAttivi(window.FM.io()); } catch (e) {}
      const sez = Object.keys(SCELTE).filter(k => tutte || k === "trasporti" || (k === "messaggi" ? window.FM.chatAttiva() : att.includes(k)));
      return `<div class="card" id="sfScheda"><h3>Sfondi delle pagine</h3><p>Un disegno leggero dietro alcune pagine: scegli quale, oppure nessuno. Resta solo su questo telefono.</p>${sez.map(k => { const S = SCELTE[k], ora = di(k);
        return `<div class="sf-riga"><b>${S[0]}</b>${S.slice(1).concat([["no", "Nessuno"]]).map(x => { const on = (ora || "no") === x[0]; return `<button type="button" class="mini${on ? "" : " alt"}" data-a="sfondo" data-sf="${k}:${x[0]}" aria-pressed="${on}">${x[1]}</button>`; }).join("")}</div>`; }).join("")}</div>`; }
    function azione(b) { if (!b || !b.dataset || b.dataset.a !== "sfondo") return false; const p = String(b.dataset.sf || "").split(":"); scegli(p[0], p[1]); try { if (window.mvSfondo) window.mvSfondo(); } catch (e) {} return true; }
    function togli(R) { const c = document.getElementById("fmSf"); if (c) c.remove(); [document.documentElement, R, document.getElementById("fmRegia")].forEach(h => { if (h) h.classList.remove(...CL); }); }
    /* tipo: uno dei disegni, oppure niente; R: il pannello che scorre (app di Marco) oppure niente (app personale: sotto tutta la pagina) */
    function metti(tipo, R) { const H = R || document.documentElement, foto = !R && (document.documentElement.classList.contains("con-sfondo") || !document.getElementById("sfondo"));
      if (!tipo || !(tipo in DIS) || foto) return togli(R);
      stile(); let c = document.getElementById("fmSf"); if (c && (c.dataset.t !== tipo || c.parentNode !== (R || document.body))) { c.remove(); c = null; }
      if (!c) { c = document.createElement("div"); c.id = "fmSf"; c.dataset.t = tipo; c.setAttribute("aria-hidden", "true"); c.innerHTML = `<div class="sf-c ${tipo}">${DIS[tipo] || ""}</div>`;
        if (R) { c.className = "dentro"; R.insertBefore(c, R.firstChild); } else document.body.appendChild(c); }
      H.classList.remove(...CL); H.classList.add("sf-su", "sf-" + tipo); }
    /* un disegno dentro uno sfondo che c'è già (Muoviti nell'app di Marco): il tipo, oppure niente */
    function dentro(el, tipo) { if (!el) return; stile(); const c = el.querySelector(".sf-c"); if (c && (!tipo || !c.classList.contains(tipo))) c.remove(); else if (c) return; if (tipo && tipo in DIS) el.insertAdjacentHTML("beforeend", `<div class="sf-c ${tipo}">${DIS[tipo]}</div>`); }
    /* per un ampliamento: lo sfondo resta finché la sua pagina (el) è sullo schermo, poi va via da solo. Nell'app di Marco va nel pannello di Family */
    function perPagina(tipo, el) { if (typeof MutationObserver === "undefined" || !el) return; const R = document.getElementById("sfondo") ? null : document.getElementById("fmRegia");
      if (!R && !document.getElementById("sfondo")) return; metti(tipo, R); const c = document.getElementById("fmSf"); if (!c || c._per === el) return; c._per = el;
      const o = new MutationObserver(() => { if (el.isConnected) return; o.disconnect(); const x = document.getElementById("fmSf"); if (x && x._per === el) togli(R); }); o.observe(document.body, { childList: true, subtree: true }); }
    return { metti, togli, dentro, perPagina, di, scegli, scheda, azione, scelte: SCELTE };
  })();

  /* ---------- le vie (10/12/2026): cercare le fermate per via o corso. I dati vengono dalle descrizioni di GTT (fermate.json: «vie» è l'elenco
     [nome, comune], "" = Torino; ogni fermata ha in coda [via, numero civico, via che incrocia]). Serve a «Percorso» e a «Fermate vicine». ---------- */
  const VIE = (() => {
    const TIPI = { via: "via", v: "via", viale: "viale", vle: "viale", corso: "corso", cso: "corso", c: "corso", strada: "strada", str: "strada", piazza: "piazza", pza: "piazza", piazzale: "piazzale", ple: "piazzale",
      piazzetta: "piazzetta", largo: "largo", lgo: "largo", lungo: "lungo", lungodora: "lungo", lungopo: "lungo", lungostura: "lungo", rondo: "rondo", galleria: "galleria", ponte: "ponte", vicolo: "vicolo" };
    const PICCOLE = new Set("di del della delle dei degli da e in al alla alle ai a la il le lo per d dell".split(" "));
    const ROMANI = { 1: "i", 2: "ii", 3: "iii", 4: "iv", 5: "v", 6: "vi", 8: "viii", 9: "ix", 10: "x", 11: "xi", 18: "xviii", 20: "xx", 23: "xxiii", 24: "xxiv", 25: "xxv", 27: "xxvii", 30: "xxx" };
    const piano = x => String(x == null ? "" : x).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
    function prepara(d) { if (!d || !Array.isArray(d.vie) || !Array.isArray(d.fermate)) return []; if (d._vie) return d._vie;
      const V = d.vie.map((v, i) => { const p = piano(v[0]).split(" "); return { i, n: String(v[0] || ""), com: String(v[1] || ""), tipo: p[0] || "", par: p.slice(1).filter(w => !PICCOLE.has(w)), f: [], x: [] }; });
      d.fermate.forEach(f => { if (f[5] != null && V[f[5]]) V[f[5]].f.push(f); if (f[7] != null && f[7] >= 0 && V[f[7]]) V[f[7]].x.push(f); });
      Object.defineProperty(d, "_vie", { value: V, enumerable: false }); return V; }
    /* «corso francia 120» → il tipo (corso), le parole (francia), il numero civico (120) */
    function leggi(q) { let t = piano(String(q == null ? "" : q).toLowerCase().replace(/\bc\.?\s?so\b/g, "corso ").replace(/\bp\.?\s?z?za\b/g, "piazza ").replace(/\bv\.?\s?le\b/g, "viale ").replace(/\bl\.?\s?go\b/g, "largo ").replace(/\bp\.?\s?le\b/g, "piazzale ").replace(/\bstr\./g, "strada ")).split(" ").filter(Boolean), tipo = "", civ = 0;
      if (t.length > 1 && TIPI[t[0]]) tipo = TIPI[t.shift()];
      if (t.length > 1 && /^\d{1,4}[a-z]?$/.test(t[t.length - 1])) civ = parseInt(t.pop(), 10);
      else if (t.length > 2 && /^[a-z]$/.test(t[t.length - 1]) && /^\d{1,4}$/.test(t[t.length - 2])) { t.pop(); civ = parseInt(t.pop(), 10); }
      return { tipo, civ, par: t.filter(w => !PICCOLE.has(w)).map(w => ROMANI[w] && /^\d+$/.test(w) ? ROMANI[w] : w) }; }
    /* le vie che corrispondono: tutte le parole scritte devono esserci (l'ultima anche solo cominciata); se non ce n'è nessuna, quelle con la parola più lunga */
    function cerca(d, q, quante) { const V = prepara(d), Q = leggi(q); if (!V.length || !Q.par.length || Q.par.join("").length < 2) return [];
      const voto = v => { if (Q.tipo && v.tipo !== Q.tipo && !(Q.tipo === "via" && v.tipo === "viale") && !(Q.tipo === "piazza" && /^piazz/.test(v.tipo))) return 99; let pieno = true;
        for (let k = 0; k < Q.par.length; k++) { const w = Q.par[k], ult = k === Q.par.length - 1; if (v.par.includes(w)) continue; if (ult && w.length >= 3 && v.par.some(x => x.startsWith(w))) { pieno = false; continue; } return 99; }
        return (pieno && v.par.length === Q.par.length ? 0 : pieno ? 1 : v.par.length === Q.par.length ? 2 : 3) + (Q.tipo && v.tipo !== Q.tipo ? .5 : 0); };
      let R = V.map(v => ({ v, p: voto(v) })).filter(x => x.p < 99 && x.v.f.length + x.v.x.length > 0);
      if (!R.length && Q.par.length > 1) { /* «corso massimo d'azeglio» per GTT è «corso d'Azeglio»: basta la parola più in fondo che si trova */
        const lunghe = Q.par.map((w, k) => [w, k]).filter(x => x[0].length >= 4);
        R = V.map(v => { let p = 99; lunghe.forEach(([w, k]) => { if (v.par.includes(w)) p = Math.min(p, 5 + (Q.par.length - 1 - k)); }); return { v, p: (!Q.tipo || v.tipo === Q.tipo) && v.f.length + v.x.length > 0 ? p : 99 }; }).filter(x => x.p < 99); }
      return R.sort((a, b) => a.p - b.p || (a.v.com ? 1 : 0) - (b.v.com ? 1 : 0) || b.v.f.length - a.v.f.length || a.v.n.localeCompare(b.v.n)).slice(0, quante || 6).map(x => ({ via: x.v, civ: Q.civ })); }
    /* le fermate di una via, in ordine lungo la via (dalla parte dei numeri bassi, se si sanno): { f, civ, inc: nome della via che incrocia, su: true se la fermata sta sulla via che incrocia } */
    function lungo(d, v) { if (!v) return []; if (v._l) return v._l; const V = prepara(d);
      const tutte = v.f.map(f => ({ f, civ: f[6] || 0, inc: f[7] != null && f[7] >= 0 && V[f[7]] ? V[f[7]].n : "", su: false })).concat(v.x.map(f => ({ f, civ: 0, inc: V[f[5]] ? V[f[5]].n : "", su: true })));
      if (tutte.length > 1) { const k = Math.cos(45.07 * Math.PI / 180), P = tutte.map(x => [x.f[3] * k, x.f[2]]), mx = P.reduce((s, p) => s + p[0], 0) / P.length, my = P.reduce((s, p) => s + p[1], 0) / P.length;
        let sxx = 0, syy = 0, sxy = 0; P.forEach(p => { sxx += (p[0] - mx) ** 2; syy += (p[1] - my) ** 2; sxy += (p[0] - mx) * (p[1] - my); });
        const ang = .5 * Math.atan2(2 * sxy, sxx - syy), cx = Math.cos(ang), cy = Math.sin(ang); tutte.forEach((x, i) => { x.t = (P[i][0] - mx) * cx + (P[i][1] - my) * cy; });
        const num = tutte.filter(x => x.civ > 0); let verso = 1;
        if (num.length > 1) { const mt = num.reduce((s, x) => s + x.t, 0) / num.length, mc = num.reduce((s, x) => s + x.civ, 0) / num.length; if (num.reduce((s, x) => s + (x.t - mt) * (x.civ - mc), 0) < 0) verso = -1; }
        tutte.forEach(x => { x.t *= verso; }); tutte.sort((a, b) => a.t - b.t); }
      Object.defineProperty(v, "_l", { value: tutte, enumerable: false }); return tutte; }
    /* le due fermate col numero noto più vicino a quello chiesto: una prima e una dopo (o una sola, se il numero è oltre l'ultimo che si conosce) */
    function versoIlCivico(d, v, n) { const L = lungo(d, v).filter(x => x.civ > 0 && !x.su); if (!n || !L.length) return [];
      const giu = L.filter(x => x.civ <= n).sort((a, b) => b.civ - a.civ)[0], su = L.filter(x => x.civ > n).sort((a, b) => a.civ - b.civ)[0]; return [giu, su].filter(Boolean); }
    /* l'indirizzo di una fermata, in parole: «corso Potenza 102», «corso Francia, incrocio via Pianezza (Collegno)» */
    function indirizzo(d, f) { const V = prepara(d), v = f && f[5] != null ? V[f[5]] : null; if (!v) return "";
      return v.n + (f[6] ? " " + f[6] : "") + (f[7] != null && f[7] >= 0 && V[f[7]] ? ", incrocio " + V[f[7]].n : "") + (v.com ? " (" + v.com + ")" : ""); }
    return { prepara, leggi, cerca, lungo, versoIlCivico, indirizzo, piano, TIPI };
  })();

  window.FM = { verificaProva, linkProva, orari, orologio, vie: VIE, sfondi: SFONDI, leggibili, accento, demo: DEMO, CODICI, cfg, sync, stato: STATO, io, nome, nomi, esc, ora, mio: () => mio, tutti: () => tutti, suoni: SUONI, metroPassaggi: chiediMetro, festivo: festivoIT, orarioMetro,
    pallino, attivaPallino, schedaPallino, tastoPallino, badgeOk, puoPallino: () => "setAppBadge" in navigator,
    campanello: { collegato: () => !!campanello(), possibile: campanaPossibile, acceso: campanaAccesa, chi: chiSuona, collega: collegaCampana, scollega: scollegaCampana, prova: provaCampana, muti: campanaMuti, spegni: spegniCampana, indirizzo: () => OGG(datiRegia().campanello).u || "" },
    setVista: v => { VISTA = v === "marco" ? "marco" : "regia"; }, vista: () => VISTA,
    uso, osservaPieghe, impostaNome, viaggioHtml, id, iso, giornoLabel, MESI: MESI.slice(), MESI3, caricaModuli: ids => Promise.all((ids || []).map(caricaModulo)), registra, moduli: MODULI, moduliAttivi, assegnaModuli: (k, ids) => { if (io() !== "r" || !CODICI.includes(k) || k === "r") return; const gia = scelteRegia(k); ids = (ids || []).filter(id => gia[id] !== true); mio.moduli[k] = Object.assign({}, gia, Object.fromEntries(ids.map(id => [id, true]))); mio.moduliT[k] = Object.assign({}, mio.moduliT[k] || {}, Object.fromEntries(ids.map(id => [id, oraDopo(OGG(mio.moduliT[k])[id])]))); salvaMio(); presto(); }, setCatalogo, catalogo: () => CATALOGO, SEZIONI, nomeSezione, proprietario, idsSezione, partecipanti, setBaseModuli: b => { BASE_MODULI = b; }, sezioneAperta: () => sezAperta, /* aperture: quante volte un ampliamento è stato aperto (non ridisegnato): serve a chi vuole fare qualcosa solo all'apertura, come il libro delle barzellette che si rimescola */
    apriModulo: (mid, senzaContare) => { if (mid !== sezAperta) { aperture++; if (!senzaContare) uso(mid); } sezAperta = mid; }, aperture: () => aperture, chiudiSezione: () => { sezAperta = null; arrTutte = false; }, datiModulo, salvaModulo, datiModuloTutti, linkInstallazione, invitoRegia, esitoCollega, nomeRegia, compleanni, nascite, impostaCompleanno, avatar: av, colore: k => COLORI[k] || "", quadrata,
    invia, chiamaTutti, invitiAperti: () => invitiPer(io()), notaInviti, eliminaMsg, modificaMsg, modificabile, reagisci, reazioniDi, fissa, fissatoDi, messaggi, chatAttiva, proponi, sondaggio, vota, votiDi, decidi, decisoDi, daRispondere, inSospeso, promemoriaHtml, rispondiCena, richiesta, profilo, rispondi, collega, nonLetti, richieste, risposteNuove, cene, eventi, presenti, prossimaCena, prossimoEvento, eventiDelGiorno, turnoDel, turnoTesto, turnoCorto, inTurno, TURNO, nuovoEvento, modificaEvento, TIPI_CAL, titoloEv, quandoTxt, quandoBreve, fotoDi,
    ui: { arrivo: uiArrivo, statistiche: uiStatistiche, sezione: uiSezione, metro: uiMetro, ampliamenti: uiAmpliamenti, mieiModuli: uiMieiModuli, messaggi: uiMessaggi, calendario: uiCalendario, richieste: uiRichieste, bacheca: uiBacheca, richiesteRegia: uiRichiesteRegia, collegamenti: uiCollegamenti, stile },
    aggiornaOra, riapriTendine, azzeraIngresso, occupato, moduloDaRidisegnare, tieniCampi, svuotaCampi,
    chiudiChat: () => { if (lettiT) partonoLetti(); /* uscendo dalla chat il segno di quello che si è letto non aspetta */ chatAperta = msgTutti = chatGuida = false; daMid = nuoviDa = ""; azioniDi = rispostaA = inModifica = decidiDi = null; clearInterval(pollChat); pollChat = 0; fascia(); } };
})();

/* iPhone, app sulla schermata Home: dopo la tastiera (o tornando nell'app) iOS a volte lascia la pagina più bassa di 50–60 punti
   fino a quando si chiude l'app: la barra in basso resta sollevata con una fascia vuota sotto. Rimedio (bug di WebKit): quando non si
   sta scrivendo e l'altezza è più bassa del dovuto, si fa rimisurare la pagina a iOS nascondendola e rimostrandola nello stesso istante
   (non si vede nulla; gli scorrimenti tornano dov'erano) e si riassegna l'impostazione della pagina (viewport). Si controlla agli eventi
   (tastiera chiusa, ritorno nell'app, cambio di dimensione) e ogni 2 secondi; alla stessa altezza al massimo 3 tentativi. Solo nelle app installate. */
(function () {
  let sa = false; try { sa = navigator.standalone === true || matchMedia("(display-mode: standalone)").matches; } catch (e) {}
  if (!sa) return;
  const alte = {}, tent = {}; let ultimo = 0;
  const campo = () => { const a = document.activeElement; return !!a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) && a.type !== "file"; };
  const dovuta = () => { const w = innerWidth, k = String(w); alte[k] = Math.max(alte[k] || 0, innerHeight);
    return w === screen.width ? Math.max(alte[k], screen.height) : alte[k]; }; /* in verticale la pagina è alta quanto lo schermo */
  function cura(forza) {
    if (campo() || document.hidden) return;
    const h = innerHeight, d = dovuta(), off = (window.visualViewport && visualViewport.offsetTop) || 0; if (h >= d - 4 && off < 2) return;
    const chiave = innerWidth + "x" + h; if (!forza && ((tent[chiave] || 0) >= 3 || Date.now() - ultimo < 1500)) return;
    tent[chiave] = (tent[chiave] || 0) + 1; ultimo = Date.now();
    const sc = []; document.querySelectorAll("body, body *").forEach(e => { if (e.scrollTop || e.scrollLeft) sc.push([e, e.scrollTop, e.scrollLeft]); });
    const y = scrollY, b = document.body, prima = b.style.display, mv = document.querySelector('meta[name="viewport"]');
    /* un elemento alto quanto lo schermo, invisibile: farlo sparire e riapparire costringe iOS a rimisurare la finestra */
    let alto = document.getElementById("fmAlto"); if (!alto) { alto = document.createElement("div"); alto.id = "fmAlto"; alto.setAttribute("aria-hidden", "true");
      alto.style.cssText = "position:fixed;top:0;left:0;width:1px;height:100vh;pointer-events:none;visibility:hidden;z-index:-1"; document.documentElement.appendChild(alto); }
    alto.style.display = "none"; b.style.display = "none"; void b.offsetHeight; alto.style.display = ""; b.style.display = prima; void b.offsetHeight;
    if (mv) { const c = mv.getAttribute("content"); mv.setAttribute("content", c + " "); mv.setAttribute("content", c); }
    sc.forEach(([e, t, l]) => { e.scrollTop = t; e.scrollLeft = l; });
    scrollTo(0, y + 1); scrollTo(0, y); /* riallinea anche lo spostamento verticale rimasto dalla tastiera (iOS 26) */
  }
  const presto = () => { setTimeout(cura, 140); setTimeout(cura, 450); setTimeout(cura, 1000); };
  document.addEventListener("focusout", presto);
  addEventListener("resize", presto); addEventListener("pageshow", presto); addEventListener("orientationchange", presto);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) { Object.keys(tent).forEach(k => delete tent[k]); presto(); } });
  try { visualViewport.addEventListener("resize", presto); } catch (e) {}
  setInterval(() => cura(false), 2000);
  setTimeout(cura, 800);
})();
