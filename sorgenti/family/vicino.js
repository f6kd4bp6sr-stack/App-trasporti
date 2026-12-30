/* «📍 Vicine» di Muoviti e delle app di Family: fermate vicine e preferite, ricerca, mappa, avvisi, linee col percorso, agenzie, gestione.
   Elenco fermate da muoviti/fermate.json (GTFS GTT, licenza: «GTT S.p.A. – Gruppo Torinese Trasporti», gtt.to.it, uso non commerciale).
   La posizione esatta del telefono resta in memoria: non viene salvata né inviata a nessuno; resta scritta solo su questo telefono la zona, arrotondata a circa 1 km, per riaprire la mappa lì (le distanze si calcolano qui).
   Uso: VICINO.pagina(sezione, elemento, { dati: "url di fermate.json", avvisi: () => [...] (FM_AVVISI.attivi() o, in Muoviti, i suoi) }); VICINO.aggiorna(sezione)
   Nelle app personali (opz.unica, opz.daSoli): una sola pagina «cerca» con la casella sempre in vista (fermate, vie e linee insieme) e gli orari
   che si chiedono da soli, con una riga di stato per fermata al posto del tasto «Aggiorna orario». In Muoviti restano le quattro pagine di prima. */
(function () {
  if (!window.FM) return;
  const FM = window.FM, esc = FM.esc, viaggioHtml = FM.viaggioHtml;
  const NS = String(window.FM_NS || "r").replace(/[^a-z0-9]/gi, ""), K = k => (window.FM_DEMO ? "fmd-" : "fm-") + NS + "-" + k; // memoria di questa app; nella dimostrazione quella a parte, come nel motore
  const jget = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  const OGG = v => v && typeof v === "object" && !Array.isArray(v) ? v : {};
  const jset = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
  const jdel = k => { try { localStorage.removeItem(k); } catch (e) {} };
  const conTempo = (pr, ms) => Promise.race([pr, new Promise((_, no) => setTimeout(() => no(new Error("timeout")), ms))]);
  const hm2 = x => { const m = /^(\d{1,2}):(\d{2})/.exec(String(x || "")); return m && +m[1] < 30 && +m[2] < 60 ? +m[1] * 60 + +m[2] : null; };
  const adessoM = () => { const n = new Date(); return n.getHours() * 60 + n.getMinutes(); };
  const hhmm = m => { m = ((Math.round(m) % 1440) + 1440) % 1440; return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); };
  const VC_CSS = `
.fm .vc-seg button,.fm .vc-ico button,.fm .vc-adesso button{border:1px solid transparent;background:var(--fm-card);color:var(--fm-mut);border-radius:var(--r-l,20px);padding:8px 12px;font:600 14px/1.1 system-ui,-apple-system,sans-serif;white-space:nowrap;cursor:pointer;min-height:40px}
.fm .vc-seg button.on,.fm .vc-ico button.on{background:var(--a);border-color:var(--a);color:#fff}
.fm .vc-bar{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px}
.fm .vc-seg{display:flex;gap:3px;flex-wrap:wrap;background:var(--fm-card);border:1px solid transparent;border-radius:var(--r-l,20px);padding:3px}.fm .vc-seg button{border:0;min-height:36px}
.fm .vc-ico{display:flex;gap:4px}
.fm .vc-ico button{font-size:18px;padding:6px 12px;min-height:44px}
.fm .vc-adesso{display:flex;gap:6px;align-items:center;margin:0 0 6px}
.fm .vc-adesso>button:first-child{flex:1}.fm .vc-adesso .vc-pos{flex:none;font-weight:500;font-size:13px}
.fm .vc-adesso input{flex:1;width:auto;min-width:0;margin:0}
.fm .vc-card{background:var(--fm-card);border:1px solid transparent;border-radius:var(--r-m,14px);margin:0 0 8px;overflow:hidden}
.fm .vc-card.sel{border-color:var(--a)}
.fm .vc-h{display:flex;align-items:center;gap:10px;padding:8px 12px}
.fm .vc-cod{background:var(--a);color:#fff;font-weight:800;border-radius:var(--r-s,10px);padding:6px 9px;font-size:17px;flex:none}
.fm .vc-t{flex:1;min-width:0}
.fm .vc-t b{display:block;font-size:17px;line-height:1.2}
.fm .vc-t small{color:var(--fm-mut);font-size:13px}
.fm .vc-star{background:none;border:0;color:var(--a);font-size:26px;padding:4px 6px;cursor:pointer;line-height:1}
.fm .vc-avv{display:flex;justify-content:space-between;width:100%;text-align:left;background:rgba(255,159,10,.14);color:var(--fm-ink);border:0;border-top:1px solid var(--fm-line);padding:11px 12px;font:15px system-ui,-apple-system,sans-serif;cursor:pointer}
.fm .vc-avvl{padding:2px 12px 6px;background:rgba(255,159,10,.08);font-size:14px}
.fm .vc-avvl p{margin:4px 0}
.fm .vc-avvl a{color:var(--a)}
.fm .vc-r{display:flex;align-items:center;gap:10px;padding:6px 12px;border-top:1px solid var(--fm-line);cursor:pointer}
.fm .vc-l{flex:none;width:46px;text-align:center;color:var(--at,var(--a));font:800 22px/1 system-ui,-apple-system,sans-serif}
.fm .vc-l i{display:block;font-style:normal;font-size:16px;margin-top:3px}
.fm .vc-d{flex:1;min-width:0}
.fm .vc-d small{display:block;color:var(--fm-mut);font-size:13px;margin-top:1px}
.fm .vc-d b{display:block;font-size:15px;text-transform:uppercase;line-height:1.25}
.fm .vc-d span{display:flex;gap:14px;margin-top:3px}
.fm .vc-d em{font-style:normal;font-size:19px;color:var(--fm-mut)}
.fm .vc-d em.p{color:var(--fm-ink);font-weight:700}
.fm .vc-g{color:var(--fm-mut);font-size:20px}
.fm .vc-linee{display:flex;flex-wrap:wrap;gap:6px;padding:0 12px 4px}
.fm .vc-linee span{border:1px solid transparent;background:var(--fm-line);border-radius:var(--r-s,10px);padding:3px 8px;font-size:14px;font-weight:700}
.fm .vc-f{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:4px 12px 6px}
.fm .vc-f .mut{font-size:13px}
.fm .vc-n{font-size:14px;margin:4px 4px 8px}
.fm .vc-mappa{display:block;width:100%;max-width:340px;margin:0 auto;background:var(--fm-card);border-radius:50%}
.fm .vc-lgr{display:flex;flex-wrap:wrap;gap:6px}
.fm .vc-lgr button{min-width:52px;min-height:44px;border-radius:var(--r-s,10px);border:1px solid transparent;background:var(--fm-card);color:var(--fm-ink);font:700 16px system-ui,-apple-system,sans-serif;cursor:pointer}
.fm .vc-ag{padding:5px 12px 8px;background:var(--fm-card);border:1px solid transparent;border-radius:var(--r-m,14px);margin:0 0 6px;color:var(--fm-ink)}
.fm .vc-ag>a{display:flex;align-items:center;gap:8px;color:var(--fm-ink);text-decoration:none;min-height:36px}.fm .vc-ag>a span{font-size:21px}.fm .vc-ag>a b{flex:1;font-size:16px}.fm .vc-ag>a i{font-style:normal;color:var(--a);font-size:21px;font-weight:800}
.fm .vc-ag p{margin:1px 0 0;font-size:14px;color:var(--fm-mut)}.fm .vc-ag em{font-style:normal;font-weight:800;color:var(--fm-ink)}
.fm .vc-ag2{display:inline-block;margin-top:6px;padding:5px 11px;border-radius:var(--r-m,14px);border:1px solid transparent;background:color-mix(in srgb,var(--a) 17%,transparent);color:var(--a);font-size:13px;font-weight:700;text-decoration:none}
.fm .vc-via{margin:0 0 6px;padding:6px 10px;border-radius:var(--r-m,14px);background:color-mix(in srgb,var(--a) 10%,transparent);font-size:15px}.fm .vc-via span{display:block;font-size:13px;color:var(--fm-mut)}
.fm .vc-mod{display:flex;align-items:center;gap:10px;width:100%;min-height:52px;margin:0 0 6px;padding:6px 10px;border:0;border-radius:var(--r-m,14px);background:color-mix(in srgb,var(--a) 10%,transparent);color:var(--fm-ink);font:inherit;font-size:15px;line-height:1.25;text-align:left;cursor:pointer}.fm .vc-mod>span:first-child{font-size:24px}.fm .vc-mod>span:nth-child(2){flex:1;min-width:0}.fm .vc-mod small{display:block;font-size:13px;color:var(--fm-mut)}.fm .vc-mod i{font-style:normal;color:var(--fm-mut);font-size:20px}
.fm .vc-oggi{background:var(--fm-card);border:1px solid transparent;border-radius:var(--r-l,20px);padding:4px 12px;margin:0 0 8px}.fm .vc-oggi .vc-n{margin:4px 0 6px}
.fm .vc-oh{display:flex;justify-content:space-between;align-items:center;gap:8px;min-height:44px}.fm .vc-oh b{font-size:17px}.fm .vc-oh .stato{width:auto;min-height:44px;margin-right:-8px;padding:4px 8px}
.fm .vc-or{display:flex;align-items:center;gap:10px;width:100%;min-height:52px;background:none;border:0;border-top:1px solid var(--fm-line);border-radius:0;padding:7px 0;text-align:left;color:var(--fm-ink);font:inherit;font-variant-numeric:tabular-nums;cursor:pointer}
.fm .vc-or .vc-cod{width:54px;padding:6px 0;text-align:center;font-size:15px}.fm .vc-ot{flex:1;min-width:0;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:1px 8px;align-items:baseline}.fm .vc-ot b{font-size:16px;line-height:1.2}
.fm .vc-ot small{color:var(--fm-mut);font-size:13px}.fm .vc-otm{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:0 12px;min-height:1.3em;overflow:hidden;font-size:15px;line-height:1.3;white-space:nowrap}.fm .vc-otm b{color:var(--at,var(--a));font-size:15px}
/* i passaggi si vedono sempre tutti: se non ci stanno (testo ingrandito, capolinea dal nome lungo) vanno a capo. «anche 4 · 10» non prende mai una riga sua: senza posto accanto, resta fuori */
.fm .vc-otm small{flex:1 1 60px;min-width:0;height:1.6em;margin-bottom:-1.6em;line-height:1.6;overflow:hidden;text-overflow:ellipsis}.fm .vc-or i{font-style:normal;color:var(--fm-mut);font-size:20px}
.fm .vc-f .stato{flex:1}
.fm .vc-top{display:flex;justify-content:space-between;align-items:center;gap:8px;margin:0 0 6px}
.fm .vc-ltro{align-items:center;margin:0 0 6px}.fm .vc-ltro>span{font-size:13px;color:var(--fm-mut);margin-right:2px}.fm .vc-ltro button{padding:0 10px}
.fm .vc-dove{display:block;width:100%;min-height:40px;margin:0 0 4px;padding:4px 2px;border:0;background:none;color:var(--fm-mut);font:500 13px/1.3 system-ui,-apple-system,sans-serif;text-align:left;cursor:pointer}
/* «Cerca» a tutta mappa (27/12/2026, chiesto da Marco). La casella sta nella testata, al posto del titolo (che resta per VoiceOver) */
.fm.vc-q{position:relative;flex:1;min-width:0}.fm.vc-q[hidden]{display:none}.vc-cerca>h1{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.fm.vc-q::before{content:"🔍";position:absolute;left:12px;top:0;font-size:15px;line-height:44px;pointer-events:none}
.fm.vc-q input{display:block;height:44px;margin:0;padding:0 42px 0 37px;border-radius:22px;background:var(--fm-card,#f5f5f7);text-overflow:ellipsis}.fm.vc-q input:placeholder-shown{padding-right:10px}.fm.vc-q input::placeholder{font-size:15px;color:var(--fm-mut);opacity:1}
.fm.vc-q button{position:absolute;right:0;top:0;width:44px;height:44px;margin:0;padding:0;border:0;background:none;color:var(--fm-mut);font:600 16px/1 system-ui,-apple-system,sans-serif;cursor:pointer}.fm.vc-q button[hidden]{display:none}
/* la mappa va dalla testata alla barra (--vc-h la misura misuraCampo); sopra stanno i tasti, da sotto esce il foglio con le fermate (--vc-su: quanto) */
.fm .vc-campo{position:relative;height:var(--vc-h,60dvh);overflow:clip}.fm .vc-campo .fm-mappa{position:absolute;inset:0;height:auto;margin:0;border-radius:0}
.fm .vc-campo .fm-mappa-f{left:calc(var(--vc-sx,0px) + 6px);bottom:calc(var(--vc-giu,0px) + 4px);max-width:calc(100% - var(--vc-sx,0px) - 48px - env(safe-area-inset-right,0px))}.fm .vc-campo .fm-mappa-t{right:calc(8px + env(safe-area-inset-right,0px))}.fm .vc-campo .fm-mappa-s{left:calc(var(--vc-sx,0px) + 6px);top:auto;bottom:calc(var(--vc-giu,0px) + 46px)}
.fm .vc-sopra{position:absolute;left:calc(8px + env(safe-area-inset-left,0px));top:8px;right:calc(60px + env(safe-area-inset-right,0px));display:flex;flex-wrap:wrap;align-items:flex-start;gap:6px;pointer-events:none}.fm .vc-sopra>*{pointer-events:auto;box-shadow:0 1px 4px rgba(0,0,0,.25);background:var(--bg,var(--fm-bg,#fff))}
.fm .vc-sopra .vc-seg{padding:0;border:0;gap:0}.fm .vc-sopra .vc-ico{gap:0;border-radius:var(--r-l,20px)}.fm .vc-sopra button:not(.w){min-height:44px;background:none}.fm .vc-sopra .vc-seg button.on,.fm .vc-sopra .vc-ico button.on{background:var(--a)}
.fm .vc-sopra .vc-adesso{margin:0;border-radius:var(--r-l,20px);padding:0 4px 0 6px}.fm .vc-sopra .vc-adesso input{height:36px;padding:2px 8px}
.fm .vc-trova{flex:0 1 330px;border-radius:var(--r-m,14px);padding:8px 10px}.fm .vc-trova .w{margin:0;min-height:44px}.fm .vc-trova p{margin:4px 2px 0;font-size:13px;line-height:1.3;color:var(--fm-mut)}.fm .vc-campo:not(.largo):not([data-foglio=chiuso]) .vc-spiega{display:none}
.fm .vc-foglio{position:absolute;left:0;right:0;top:0;height:100%;display:flex;flex-direction:column;border-radius:18px 18px 0 0;background:var(--bg,var(--fm-bg,#fff));box-shadow:0 -2px 14px rgba(0,0,0,.24);transform:translateY(calc(var(--vc-h) - var(--vc-su,48px)));transition:transform .28s cubic-bezier(.2,.8,.2,1)}
.fm .vc-campo.largo .vc-foglio{left:calc(12px + env(safe-area-inset-left,0px));right:auto;width:420px}.fm .vc-campo.mossa .vc-foglio{transition:none}
.fm .vc-striscia{position:relative;flex:none;display:flex;justify-content:space-between;gap:8px;height:48px;padding:4px 6px 0 12px;touch-action:pan-x}.fm .vc-striscia::before{content:"";position:absolute;left:50%;top:5px;width:36px;height:4px;margin-left:-18px;border-radius:2px;background:color-mix(in srgb,var(--fm-mut) 45%,transparent)}
.fm .vc-striscia button{min-height:44px;margin:0;padding:4px 4px 0;border:0;background:none;color:var(--fm-ink);font:700 16px/1.2 system-ui,-apple-system,sans-serif;text-align:left;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer}.fm .vc-striscia button:first-child{flex:1 1 auto;min-width:0}
.fm .vc-striscia .vc-vivo{flex:none;min-width:44px;font-weight:600;font-size:13px;color:var(--fm-mut);text-align:right;font-variant-numeric:tabular-nums}.fm .vc-vivo i{font-style:normal;color:#1f9d55}.fm .vc-vivo i.no{color:#d9822b}
.fm .vc-corpo{flex:1;min-height:0;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:4px max(3vw,12px) calc(var(--vc-h) - var(--vc-su,48px) + 12px)}.fm .vc-campo.largo .vc-corpo{padding-left:12px;padding-right:12px}
.fm .vc-campo[data-foglio=chiuso] .vc-corpo{visibility:hidden;transition:visibility 0s .28s}.fm .vc-campo.mossa .vc-corpo{visibility:visible}.fm .vc-corpo .vc-h{cursor:pointer}
@media (prefers-reduced-motion:reduce){.fm .vc-foglio{transition:none}}`;
  function stile() { FM.ui.stile(); if (document.getElementById("vc-css")) return; const s = document.createElement("style"); s.id = "vc-css"; s.textContent = VC_CSS; document.head.appendChild(s); }

  /* ---------- 📍 Vicine: fermate vicine, preferite, ricerca, mappa, linee, agenzie, gestione ----------
     Elenco fermate da fermate.json (GTFS GTT, preparato ogni settimana). La posizione resta solo su questo telefono.
     Gli orari si chiedono solo a richiesta (tasto, trascinamento in basso); dopo, ogni minuto per 10 minuti. */
  const VIC = { els: {}, modo: "vicine", pos: null, posTs: 0, posErr: "", cerca: "", dalle: "", linea: null, dir: 0, sal: "", dis: "", arr: {}, auto: {}, avvAperti: {}, mappa: false, cercaApri: false, sel: "", dati: null, avvisi: null, opz: {}, chiedo: {}, foglio: "chiuso", alta: 0, polso: null, dito: 0 };
  /* app personali: una pagina sola («cerca») e orari chiesti da soli; inCerca = si sta cercando (in Muoviti: la lente è aperta) */
  const uni = () => !!VIC.opz.unica, daSoli = () => !!VIC.opz.daSoli, inCerca = () => uni() ? !!VIC.cerca.trim() : VIC.cercaApri;
  const attiva = () => typeof VIC.opz.attiva !== "function" || !!VIC.opz.attiva();
  const sF = () => uni() ? "cerca" : "fermate", sL = () => uni() ? "cerca" : "linee";
  /* gli orari di queste fermate, a che punto sono: c = classe della riga di stato, ora = la lettura più vecchia, src = da dove arriva */
  const statoOrari = codici => { const A = codici.map(c => VIC.arr[c]), ko = A.find(a => a && a.err); if (codici.some(c => VIC.chiedo[c])) return { c: "att" }; if (ko) return { c: "ko", t: ko.errB || "GTT non risponde" };
    return A.length && A.every(Boolean) ? { c: "ok", ora: ora2(Math.min(...A.map(a => a.ts))), src: A[0].src || "" } : { c: "" }; };
  /* riga di stato degli orari (al posto del tasto): verde con l'ora, «aggiorno…», rossa se GTT non risponde o manca la rete; un tocco riprova */
  const rigaStato = (attr, codici, extra) => { const s = statoOrari(codici), t = s.c === "att" ? "aggiorno…" : s.c === "ko" ? s.t + " · tocca per riprovare" : s.c ? "● aggiornato alle " + s.ora + (s.src ? " · " + s.src : "") : "○ tocca per vedere gli orari";
    return `<button type="button" class="stato ${s.c}" ${attr}="${esc(codici.join(","))}">${esc(t)}${extra || ""}</button>`; };
  /* la stessa cosa, corta, in testa al riquadro di Oggi: «● 09:05 ↻»; un tocco rifà posizione e orari (il resto lo legge VoiceOver) */
  const tastoOggi = codici => { const s = statoOrari(codici), [t, dice] = s.c === "att" ? ["aggiorno…"] : s.c === "ko" ? [s.t + " ↻", s.t + ". Tocca per riprovare"] : s.c ? ["● " + s.ora + " ↻", "Orari aggiornati alle " + s.ora + (s.src ? ", fonte " + s.src : "") + ". Tocca per rifare posizione e orari"] : ["orari ↻", "Tocca per vedere gli orari"];
    return `<button type="button" class="stato ${s.c}" data-aggtutte="${esc(codici.join(","))}">${dice ? `<span role="img" aria-label="${esc(dice)}">${esc(t)}</span>` : t}</button>`; };
  /* (22/12/2026) Trasporti si apre sulla mappa: opz.mappaPrima. Finché non c'è la posizione si vede l'ultima zona (arrotondata a circa 1 km, scritta solo su questo telefono) o il centro di Torino; la posizione si chiede da sola
     all'apertura e tornando nell'app (non più di una volta ogni due minuti). Se è stata negata non si richiede più da sola, nemmeno dopo aver chiuso
     e riaperto l'app (lo ricorda «vicino-no»): resta il tasto, e la prima volta che il tasto riesce si torna a chiederla da soli.
     La posizione esatta non si salva e niente si invia. */
  const TORINO = [45.0703, 7.6869], mappaPrima = () => !!VIC.opz.mappaPrima;
  const negata = () => !!VIC.posNo || jget(K("vicino-no"), false) === true;
  const bloccata = () => document.documentElement.classList.contains("locked"); /* schermata di sblocco (Face ID) davanti all'app: si aspetta */
  /* una tendina o la rotella dell'ora aperta dentro queste pagine: ridisegnare la chiuderebbe */
  const scelta = () => { const a = document.activeElement; return !!(a && (a.tagName === "SELECT" || a.type === "time") && Object.values(VIC.els).some(x => x.contains(a))); };
  const zona = () => { const z = jget(K("vicino-zona"), null); return Array.isArray(z) && z.length === 2 && z.every(x => typeof x === "number" && isFinite(x)) ? z : null; };
  const vImp = () => Object.assign({ raggio: 500, n: 8 }, jget(K("vicino-imp"), {}));
  const vPref = () => { const p = jget(K("preferite"), []); return Array.isArray(p) ? p.filter(x => typeof x === "string").slice(0, 40) : []; };
  const distanza = (a, b) => { const R = 6371000, r = x => x * Math.PI / 180, dLa = r(b[0] - a[0]), dLo = r(b[1] - a[1]), h = Math.sin(dLa / 2) ** 2 + Math.cos(r(a[0])) * Math.cos(r(b[0])) * Math.sin(dLo / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(h)); };
  const metri = d => d < 1000 ? Math.round(d / 5) * 5 + " m" : (d / 1000).toFixed(1).replace(".", ",") + " km";
  const ICO = { tram: "🚋", bus: "🚌", metro: "🚇" };
  const nl = x => { x = String(x == null ? "" : x).trim().toUpperCase(); return x === "METRO" ? "M1" : x; }; // GTT in tempo reale chiama «METRO» la linea M1
  /* chi lo chiede mentre arriva aspetta la stessa richiesta: con la rete lenta non se ne accumulano */
  const vDati = () => VIC.dati ? Promise.resolve(VIC.dati) : VIC.arrivo || (VIC.arrivo = scaricaDati().finally(() => { VIC.arrivo = null; }));
  async function scaricaDati() {
    const r = await conTempo(fetch(VIC.opz.dati || "fermate.json", { cache: "no-cache" }), 15000).catch(() => { throw new Error("L'elenco delle fermate non arriva: controlla la rete"); }); if (!r.ok) throw new Error("elenco delle fermate non ancora pronto");
    const d = await r.json(); if (!d || !Array.isArray(d.fermate) || !Array.isArray(d.linee)) throw new Error("elenco delle fermate non valido");
    d.perCod = {}; d.fermate.forEach(f => { d.perCod[f[0]] = f; }); VIC.dati = d; return d;
  }
  /* strade.json: le vie dove passano bus e tram (dai tracciati GTT), per disegnare la mappa; si scarica solo aprendo la mappa */
  async function vStrade() {
    if (VIC.strade) return VIC.strade; if (VIC.stradeIn) return VIC.stradeIn;
    VIC.stradeIn = (async () => { const r = await conTempo(fetch(VIC.opz.strade, { cache: "no-cache" }), 15000); if (!r.ok) throw new Error("strade");
      const d = await r.json(); if (!d || !Array.isArray(d.s) || !Array.isArray(d.o)) throw new Error("strade");
      const U = +d.u || 2, T = d.s.filter(Array.isArray).map(s => { const P = []; let x = +s[0] * U, y = +s[1] * U, a = x, b = y, c = x, e = y; P.push(x, y);
        for (let i = 2; i + 1 < s.length; i += 2) { x += +s[i] * U; y += +s[i + 1] * U; P.push(x, y); if (x < a) a = x; if (x > c) c = x; if (y < b) b = y; if (y > e) e = y; } return { P, bb: [a, b, c, e] }; });
      VIC.strade = { o: [+d.o[0], +d.o[1]], kx: 111320 * Math.cos(+d.o[0] * Math.PI / 180), ky: 110540, T }; return VIC.strade; })();
    try { return await VIC.stradeIn; } finally { VIC.stradeIn = null; }
  }
  const lineeDi = f => (f[4] || []).map(i => VIC.dati.linee[i]).filter(Boolean);
  const avvisiDi = f => { const nomi = lineeDi(f).map(l => nl(l[0])); let L = []; try { L = typeof VIC.opz.avvisi === "function" ? VIC.opz.avvisi() || [] : []; } catch (e) {} return L.filter(a => a && Array.isArray(a.linee) && (a.linee.includes("*") || a.linee.some(l => nomi.includes(nl(l))))); };
  let posInCorso = null; /* una sola richiesta di posizione alla volta: dieci tocchi su «Trova» con il GPS lento ne facevano partire dieci */
  function posizione() { if (posInCorso) return posInCorso;
    return posInCorso = new Promise((ok, no) => { if (!navigator.geolocation) return no(new Error("questo telefono non dà la posizione"));
      navigator.geolocation.getCurrentPosition(p => { VIC.pos = [p.coords.latitude, p.coords.longitude]; VIC.posTs = Date.now(); VIC.posErr = ""; VIC.posNo = false; jdel(K("vicino-no")); if (mappaPrima()) jset(K("vicino-zona"), VIC.pos.map(x => Math.round(x * 100) / 100)); ok(VIC.pos); },
        e => { if (e && e.code === 1) { VIC.posNo = true; jset(K("vicino-no"), true); } no(new Error(e && e.code === 1 ? "posizione non consentita: consentila quando il telefono la chiede, oppure in Impostazioni → Privacy e sicurezza → Localizzazione → Siti web di Safari" : "posizione non disponibile adesso: riprova")); }, { enableHighAccuracy: true, timeout: 15000, maximumAge: 30000 }); }).finally(() => { posInCorso = null; });
  }
  function posizioneAllApertura() {
    if (!mappaPrima() || negata() || bloccata() || VIC.modo !== "vicine" || VIC.linea != null || VIC.cerca.trim() || document.hidden || (typeof VIC.opz.attiva === "function" && !VIC.opz.attiva())) return;
    const f = Date.now() - 2 * 60000; if (VIC.posCerco || VIC.posTs > f || VIC.posProva > f) return; VIC.posProva = Date.now(); VIC.posCerco = true;
    posizione().catch(x => { VIC.posErr = x.message; }).then(() => { VIC.posCerco = false; const a = document.activeElement; if (a && a.id === "vcQ" && VIC.cerca.trim()) return; if (scelta()) { VIC.daRifare = true; return; } rendiTutto(); }); }
  /* una tendina o la rotella dell'ora aperta ha fatto saltare il ridisegno: si rifà appena si chiude */
  document.addEventListener("focusout", () => { if (VIC.daRifare) setTimeout(() => { if (VIC.daRifare && !scelta()) { VIC.daRifare = false; rendiTutto(); } }, 0); });
  /* entrando in Trasporti da un'altra pagina si riparte dalla mappa con le fermate vicine: una ricerca, il percorso di una linea, la fermata toccata
     prima e l'orario «più tardi» non restano; la mappa torna su di sé anche se prima era stata trascinata (VIC.centra) */
  function daCapo() { inCima(); VIC.linea = null; VIC.cerca = ""; VIC.cercaApri = false; VIC.modo = "vicine"; VIC.extra = null; VIC.sel = ""; VIC.dalle = ""; VIC.centra = true; VIC.foglio = "chiuso"; VIC.mostra = ""; VIC.inquadra = false; VIC.mappaKo = false;
    const q = document.getElementById("vcQ"); if (q) { q.value = ""; try { q.blur(); } catch (e) {} } }
  /* da un'altra pagina (il modulo Caluso) a «Cerca» già aperta su quello che serve: come scriverlo e toccare «cerca» sulla tastiera */
  function cerca(t) { daCapo(); VIC.cerca = t; VIC.foglio = "mezzo"; VIC.inquadra = true; rendi("cerca"); }
  /* tornando nell'app (o dopo lo sblocco) con «Cerca» aperta, la posizione si controlla di nuovo */
  const riguarda = () => setTimeout(() => { if (!document.hidden && vivo("cerca")) posizioneAllApertura(); }, 0); /* dopo gli altri: l'app di Marco, tornando dopo più di cinque minuti, passa prima a Oggi */
  document.addEventListener("visibilitychange", riguarda);
  try { new MutationObserver(riguarda).observe(document.documentElement, { attributes: true, attributeFilter: ["class"] }); } catch (e) {}
  /* gli arrivi di una palina: li legge il lettore comune del motore (FM.orari: GTT poi GPA, una memoria per palina condivisa con le pagine delle linee
     e con Percorso); qui si raggruppano per linea e direzione. Senza «forza» si riusa quello che un'altra pagina ha appena letto (25 s). */
  async function arriviDi(cod, forza) {
    const o = await FM.orari(cod, { forza: !!forza });
    if (o.err) { VIC.arr[cod] = { ts: Date.now(), righe: [], errB: o.err, err: o.err.charAt(0).toUpperCase() + o.err.slice(1) + ": riprova tra poco" }; return; }
    const ora = adessoM(), righe = {};
    o.t.forEach(e => { if (e.m < ora - 1) return; const k = e.l + "|" + (e.d || ""), r = righe[k] || (righe[k] = { lin: e.l, dir: e.d || "", t: [] }); if (!r.t.some(x => x.m === e.m)) r.t.push({ m: e.m, rt: e.rt }); });
    VIC.arr[cod] = { ts: o.ts, src: o.src, righe: Object.values(righe).map(r => Object.assign(r, { t: r.t.sort((a, b) => a.m - b.m) })).sort((a, b) => (a.t[0] ? a.t[0].m : 9e9) - (b.t[0] ? b.t[0].m : 9e9)) };
  }
  const tipoLinea = nome => { const l = (VIC.dati ? VIC.dati.linee : []).find(x => nl(x[0]) === nl(nome)); return l ? l[1] : /^M/i.test(nome) ? "metro" : "bus"; };
  /* fermata scelta per scendere, per linea e fermata di salita (resta su questo telefono) */
  const vArrivi = () => { const a = jget(K("vicino-arrivi"), {}); return a && typeof a === "object" && !Array.isArray(a) ? a : {}; };
  function salvaArrivo(lin, sal, dis) { const a = vArrivi(), k = nl(lin) + "|" + sal; delete a[k]; if (dis) a[k] = dis; const ks = Object.keys(a); ks.slice(0, Math.max(0, ks.length - 40)).forEach(x => delete a[x]); jset(K("vicino-arrivi"), a); }
  /* da che parte va una linea da questa fermata: dal percorso GTT (GTFS), la fermata successiva o quella dove scendi.
     GPA non dà la direzione; GTT sì, e allora serve a scegliere tra le due direzioni quando la fermata le ha entrambe. */
  function dirInfo(lin, cod, gdir, dep) {
    const d = VIC.dati, i = d ? d.linee.findIndex(l => nl(l[0]) === nl(lin)) : -1, dirs = i < 0 ? [] : ((d.percorsi || {})[String(i)] || []);
    const nome = c => (d.perCod[c] || [c, c])[1], capo = x => x[0] || nome(x[1][x[1].length - 1][0]);
    let cand = dirs.map((x, k) => ({ x, k, j: x[1].findIndex((st, j) => st[0] === cod && j < x[1].length - 1) })).filter(c => c.j >= 0);
    if (gdir && cand.length > 1) { const g = gdir.toUpperCase(), m = cand.filter(c => { const h = capo(c.x).toUpperCase().split(",")[0].trim(); return h && g.includes(h); }); if (m.length) cand = m; }
    if (!cand.length) return { verso: gdir ? "verso " + gdir : "direzione non indicata", sotto: "", k: -1 };
    if (cand.length > 1) return { verso: "verso " + (gdir || cand.map(c => capo(c.x)).join(" o ")), sotto: gdir ? "" : "la fermata è sul percorso di entrambe le direzioni", k: cand[0].k };
    const c = cand[0], seq = c.x[1], arr = vArrivi()[nl(lin) + "|" + cod], iA = arr ? seq.findIndex((st, j) => j > c.j && st[0] === arr) : -1;
    const sotto = iA > 0 ? "scendi a " + nome(arr) + (dep != null ? " alle " + hhmm(dep + seq[iA][1] - seq[c.j][1]) : " · circa " + Math.max(1, Math.round(seq[iA][1] - seq[c.j][1])) + "′")
      : "prossima fermata: " + nome(seq[c.j + 1][0]);
    return { verso: "verso " + (gdir || capo(c.x)), sotto, k: c.k };
  }
  function cartaFermata(f, dist) {
    const cod = f[0], pref = vPref().includes(cod), a = VIC.arr[cod], av = avvisiDi(f), ora = adessoM(), da = VIC.dalle ? hm2(VIC.dalle) : null, fino = VIC.auto[cod] || 0;
    const righe = a && !a.err ? a.righe.map(r => Object.assign({}, r, { t: r.t.filter(x => da == null || x.m >= da || (da > ora + 180 && x.m + 1440 >= da)) })).filter(r => r.t.length) : [];
    const tmin = x => { const d = Math.round(x.m - ora); return d <= 0 ? "ora" : d < 60 ? d + " min" : hhmm(x.m); };
    return `<div class="vc-card${VIC.sel === cod ? " sel" : ""}" data-cod="${esc(cod)}">
      <div class="vc-h"><span class="vc-cod">${esc(cod)}</span><div class="vc-t"><b>Fermata ${esc(cod)} - ${esc(f[1])}</b>${(() => { const dove = window.FM && FM.vie && VIC.dati && Array.isArray(VIC.dati.vie) ? FM.vie.indirizzo(VIC.dati, f) : ""; return dist != null || dove ? `<small>${dist != null ? "➤ " + metri(dist) : "📍"}${dove ? (dist != null ? " · " : " ") + esc(dove) : ""}</small>` : ""; })()}</div><button class="vc-star" data-star="${esc(cod)}" aria-label="${pref ? "Togli dai preferiti" : "Aggiungi ai preferiti"}">${pref ? "★" : "☆"}</button></div>
      ${av.length ? `<button class="vc-avv" data-avv="${esc(cod)}">⚠️ Avvisi sulle linee della fermata <span>${VIC.avvAperti[cod] ? "▾" : "›"}</span></button>${VIC.avvAperti[cod] ? `<div class="vc-avvl">${av.map(x => `<p><b>Linea ${esc((x.linee || []).join(", "))}</b> · ${x.url ? `<a href="${esc(x.url)}">${esc(x.titolo || "avviso")} ↗</a>` : esc(x.titolo || "avviso")}</p>`).join("")}</div>` : ""}` : ""}
      ${righe.length ? righe.map(r => `<div class="vc-r" data-lin="${esc(r.lin)}" data-cod="${esc(cod)}" data-gdir="${esc(r.dir || "")}"><span class="vc-l"${String(r.lin).length > 3 ? ' style="font-size:13px"' : ""}>${esc(r.lin)}<i>${ICO[tipoLinea(r.lin)] || "🚌"}</i></span><div class="vc-d">${(() => { const di = dirInfo(r.lin, cod, r.dir, r.t[0] ? r.t[0].m : null); return `<b>${esc(di.verso)}</b>${di.sotto ? `<small>${esc(di.sotto)}</small>` : ""}`; })()}<span>${r.t.slice(0, 2).map((x, k) => `<em class="${k ? "" : "p"}">${x.rt ? "● " : ""}${tmin(x)}</em>`).join("")}</span></div><span class="vc-g">›</span></div>`).join("")
        : `<div class="vc-linee">${lineeDi(f).map(l => `<span>${ICO[l[1]] || ""} ${esc(l[0])}</span>`).join("")}</div>${a && !(a.err && daSoli()) ? `<p class="mut vc-n">${a.err ? esc(a.err) : VIC.dalle ? "Nessun passaggio dalle " + esc(VIC.dalle) + "." : "Nessun passaggio nelle prossime ore."}</p>` : ""}`}
      <div class="vc-f">${daSoli() ? rigaStato("data-agg", [cod]) : `<button class="mini ${a ? "alt" : ""}" data-agg="${esc(cod)}">🔄 Aggiorna orario</button><span class="mut">${a && !a.err ? "aggiornato " + ora2(a.ts) + (a.src ? " · " + a.src : "") + (fino > Date.now() ? " · ancora " + Math.ceil((fino - Date.now()) / 60000) + "′ automatico" : "") : ""}</span>`}</div></div>`;
  }
  const ora2 = ts => { const d = new Date(ts); return hhmm(d.getHours() * 60 + d.getMinutes()); };
  /* la mappa vera (mappa.js: tutte le vie con i nomi, a riquadri che si scaricano una volta sola): qui si lascia solo il posto, la mette montaMappa()
     dopo ogni disegno della pagina, sempre la stessa (così resta dove l'hai trascinata). Se i suoi dati non arrivano si torna alla mappa tonda di prima. */
  /* (23/12/2026) dove la mappa mostra anche i mezzi in movimento (opz.mezzi, mezzi.js) lo si dice in fondo all'elenco, con la fonte */
  const fonteMezzi = lista => VIC.opz.mezzi && window.FM_MEZZI ? ` <span class="vc-mezzi">🚍 Le targhette con la punta sono bus e tram in movimento (fonte: Muoversi a Torino).</span>` : "";
  function mappaHtml(lista, centro) {
    if (!centro || !lista.length) return "";
    if (window.FM_MAPPA && VIC.opz.mappa && !VIC.mappaKo) { VIC.mappaDati = { lista, centro };
      return `<div class="vc-mappa2"></div><p class="mut" style="font-size:11px;line-height:1.3;text-align:center;margin:2px 0 6px">Tu sei il punto blu. Trascina la mappa, allargala con due dita, tocca una fermata (anche lontana) per vederne gli orari.${fonteMezzi(lista)}</p>`; }
    const R0 = Math.max(150, ...lista.map(x => x.d || 0)) * 1.15, S = 160 / R0, k = Math.cos(centro[0] * Math.PI / 180);
    const xy = f => { const la = f[2] / 1e5, lo = f[3] / 1e5; return [170 + (lo - centro[1]) * 111320 * k * S, 170 - (la - centro[0]) * 110540 * S]; };
    let vie = ""; const st = VIC.strade;
    if (st) { const cx = (centro[1] - st.o[1]) * st.kx, cy = (centro[0] - st.o[0]) * st.ky, Rm = 165 / S;
      vie = st.T.filter(t => t.bb[2] >= cx - Rm && t.bb[0] <= cx + Rm && t.bb[3] >= cy - Rm && t.bb[1] <= cy + Rm).map(t => { let p = ""; for (let i = 0; i < t.P.length; i += 2) p += (i ? "L" : "M") + (170 + (t.P[i] - cx) * S).toFixed(1) + " " + (170 - (t.P[i + 1] - cy) * S).toFixed(1); return p; }).join(""); }
    return `<svg class="vc-mappa" viewBox="0 0 340 340" role="img" aria-label="Mappa delle fermate vicine"><defs><clipPath id="vcTondo"><circle cx="170" cy="170" r="162"/></clipPath></defs>${vie ? `<path d="${vie}" clip-path="url(#vcTondo)" fill="none" stroke="var(--fm-mut,#888)" stroke-opacity=".5" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>` : ""}<circle cx="170" cy="170" r="160" fill="none" stroke="var(--fm-line,#ccc)" stroke-dasharray="4 4"/><circle cx="170" cy="170" r="80" fill="none" stroke="var(--fm-line,#ccc)" stroke-dasharray="2 4"/>
      <text x="172" y="${170 - 82}" font-size="10" fill="var(--fm-mut,#888)">${metri(R0 / 2)}</text>${lista.map(x => { const [X, Y] = xy(x.f); return `<g data-mappa="${esc(x.f[0])}" style="cursor:pointer"><circle cx="${X.toFixed(1)}" cy="${Y.toFixed(1)}" r="11" fill="var(--a)"/><text x="${X.toFixed(1)}" y="${(Y + 3.5).toFixed(1)}" font-size="8.5" text-anchor="middle" fill="#fff" font-weight="700">${esc(String(x.f[0]).slice(0, 4))}</text></g>`; }).join("")}
      <circle cx="170" cy="170" r="7" fill="#0a84ff" stroke="#fff" stroke-width="2.5"/></svg><p class="mut" style="font-size:11px;line-height:1.3;text-align:center;margin:2px 0 6px">Tu sei al centro (punto blu)${st ? "; in grigio le vie dove passano bus e tram" : VIC.opz.strade && !VIC.stradeKo ? "; carico le vie…" : ""}. Tocca una fermata.</p>`;
  }
  /* due parole uguali a meno di una lettera (cambiata, in più o in meno) */
  function unaLettera(a, b) { if (a === b) return true; if (a.length < b.length) [a, b] = [b, a]; let i = 0; while (i < b.length && a[i] === b[i]) i++;
    return a.length === b.length ? a.slice(i + 1) === b.slice(i + 1) : a.slice(i + 1) === b.slice(i); }
  /* una fermata toccata sulla mappa che non è tra quelle in elenco: la sua carta va in cima */
  function listaFermate() { const L = listaFermate0(), d = VIC.dati, f = VIC.extra && VIC.mappa ? d.perCod[VIC.extra] : null;
    return f && !L.some(x => x.f[0] === f[0]) ? [{ f, d: VIC.pos ? distanza(VIC.pos, [f[2] / 1e5, f[3] / 1e5]) : null, extra: true }].concat(L) : L; }
  function listaFermate0() {
    const d = VIC.dati, imp = vImp();
    if (inCerca() && VIC.cerca.trim()) { const q = VIC.cerca.trim().toUpperCase(); /* prima il numero o il nome esatto, poi i nomi che cominciano così, poi le più vicine: la fermata giusta non finisce in fondo né fuori dalle prime 30 */
      const voto = f => { const n = f[1].toUpperCase(); return f[0] === q || n === q ? 0 : n.startsWith(q + " ") || f[0].startsWith(q) ? 1 : n.startsWith(q) ? 2 : new RegExp("(^|[^A-Z0-9])" + q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "([^A-Z0-9]|$)").test(n) ? 3 : 4; },
        lontano = f => VIC.pos ? distanza(VIC.pos, [f[2] / 1e5, f[3] / 1e5]) : 0, ordina = L => L.map(f => [voto(f), lontano(f), f]).sort((x, y) => x[0] - y[0] || x[1] - y[1]).map(x => x[2]);
      let ris = ordina(d.fermate.filter(f => f[0] === q || f[0].startsWith(q) || f[1].toUpperCase().includes(q))).slice(0, 30);
      /* un refuso leggero trova lo stesso («castelo» → CASTELLO): confronto senza doppie, o una lettera di differenza in una parola del nome; in coda ai risultati giusti */
      if (ris.length < 5 && q.length >= 4 && !/\d/.test(q)) { const sd = x => x.replace(/(.)\1+/g, "$1"), q1 = sd(q), gia0 = new Set(ris.map(f => f[0]));
        const simile = n => sd(n).includes(q1) || (!/\s/.test(q) && n.split(/[^A-Z0-9À-Ý']+/).some(w => Math.abs(w.length - q.length) <= 1 && unaLettera(w, q)));
        ris = ris.concat(ordina(d.fermate.filter(f => !gia0.has(f[0]) && simile(f[1].toUpperCase()))).slice(0, 30 - ris.length)); }
      /* per vie e corsi (FM.vie): «corso Francia», «via Nizza 230» → le fermate lungo la via, in ordine; con il numero, davanti quelle col numero più vicino */
      /* una fermata che si chiama proprio così (o un numero di palina): niente riquadro di vie che non c'entrano */
      const A = window.FM && FM.vie && Array.isArray(d.vie) ? FM.vie : null, Q = A ? A.leggi(VIC.cerca) : null, precisa = !(Q && (Q.tipo || Q.civ)) && (/^\d+$/.test(q) || ris.some(f => f[1].toUpperCase() === q)), vv = A && !precisa ? A.cerca(d, VIC.cerca, 3) : []; VIC.vie = vv;
      if (vv.length) { const lungo = [], gia = new Set(); vv.forEach(x => { const vic = new Set(A.versoIlCivico(d, x.via, x.civ).map(y => y.f[0])), L = A.lungo(d, x.via).map(y => y.f);
          L.filter(f => vic.has(f[0])).concat(L.filter(f => !vic.has(f[0]))).forEach(f => { if (!gia.has(f[0])) { gia.add(f[0]); lungo.push(f); } }); });
        const perVia = Q.tipo || Q.civ; if (perVia && Q.par.length) { const n = Q.par.join(" ").toUpperCase(); ris = d.fermate.filter(f => f[1].toUpperCase().includes(n)).sort((x, y) => (x[1].toUpperCase() === n ? 0 : 1) - (y[1].toUpperCase() === n ? 0 : 1)).slice(0, 12); }
        ris = (perVia ? lungo.concat(ris.filter(f => !gia.has(f[0]))) : ris.concat(lungo.filter(f => !ris.includes(f)))).slice(0, 45); }
      else if (Q && (Q.tipo || Q.civ) && Q.par.length && !ris.length) { const n = Q.par.join(" ").toUpperCase(); ris = d.fermate.filter(f => f[1].toUpperCase().includes(n)).sort((x, y) => (x[1].toUpperCase() === n ? 0 : 1) - (y[1].toUpperCase() === n ? 0 : 1)).slice(0, 30); } /* «via Po»: GTT non scrive la via, ma la fermata si chiama PO */
      return ris.map(f => ({ f, d: VIC.pos ? distanza(VIC.pos, [f[2] / 1e5, f[3] / 1e5]) : null })); }
    VIC.vie = [];
    if (VIC.modo === "preferiti") return vPref().map(c => d.perCod[c]).filter(Boolean).map(f => ({ f, d: VIC.pos ? distanza(VIC.pos, [f[2] / 1e5, f[3] / 1e5]) : null }));
    if (!VIC.pos) return [];
    return d.fermate.map(f => ({ f, d: distanza(VIC.pos, [f[2] / 1e5, f[3] / 1e5]) })).filter(x => x.d <= imp.raggio).sort((a, b) => a.d - b.d).slice(0, imp.n);
  }
  function sezFermate() {
    const lista = listaFermate();
    return `<div class="vc-bar"><div class="vc-seg"><button data-modo="vicine" class="${VIC.modo === "vicine" ? "on" : ""}">Vicine</button><button data-modo="preferiti" class="${VIC.modo === "preferiti" ? "on" : ""}">Preferiti</button></div>
        <div class="vc-ico"><button data-a="mappa" class="${VIC.mappa ? "on" : ""}" aria-label="Mappa">🗺️</button><button data-a="cerca" class="${VIC.cercaApri ? "on" : ""}" aria-label="Cerca">🔍</button></div></div>
      ${VIC.cercaApri ? `<input id="vcQ" placeholder="Numero, nome della fermata, via o corso" value="${esc(VIC.cerca)}" autocomplete="off" style="margin-bottom:6px">` : ""}
      <div class="vc-adesso">${VIC.dalle ? `<input type="time" id="vcDalle" value="${esc(VIC.dalle)}" aria-label="Dalle"><button data-a="oraadesso">🕐 Adesso</button>` : `<button data-a="adesso" aria-label="Scegli un orario più avanti">🕐 Più tardi</button>`}${VIC.modo === "vicine" && !VIC.cercaApri && VIC.pos ? `<button class="vc-pos" data-a="trova" aria-label="Rileva di nuovo la posizione">📍 ${ora2(VIC.posTs)} · ${metri(vImp().raggio)} ↻</button>` : ""}</div>
      ${VIC.modo === "vicine" && !VIC.cercaApri && !VIC.pos ? `<button class="w" data-a="trova">📍 Trova le fermate vicine</button><p class="mut vc-n">${VIC.posErr ? esc(VIC.posErr) : "La posizione resta solo su questo telefono: serve per calcolare le distanze."}</p>` : ""}
      ${VIC.mappa ? mappaHtml(VIC.pos ? lista.filter(x => x.d != null) : lista, VIC.pos) || `<p class="mut vc-n">La mappa ha bisogno della posizione.</p>` : ""}
      ${VIC.cercaApri && VIC.cerca.trim() && (VIC.vie || []).length ? `<p class="vc-via">🛣️ ${VIC.vie.map(x => `<b>${esc(x.via.n)}</b>${x.via.com ? " (" + esc(x.via.com) + ")" : ""}`).join(" · ")}<span>le fermate lungo la via, in ordine${VIC.vie[0].civ ? "; davanti quelle col numero più vicino al " + VIC.vie[0].civ + ", dove GTT lo indica" : ""}</span></p>` : ""}
      ${lista.length ? lista.map(x => cartaFermata(x.f, x.d)).join("") : VIC.modo === "preferiti" && !VIC.cercaApri ? `<p class="mut vc-n">Nessuna fermata preferita: tocca ☆ su una fermata.</p>` : VIC.cercaApri && VIC.cerca.trim() ? `<p class="mut vc-n">Nessuna fermata e nessuna via trovata. Prova con il nome scritto sulla palina o con la via accanto.</p>` : VIC.pos ? `<p class="mut vc-n">Nessuna fermata entro ${metri(vImp().raggio)}: allarga il raggio in Gestione.</p>` : ""}`;
  }
  /* le linee che corrispondono a quello che si cerca: il numero (esatto, poi che comincia così), il tipo (tram, bus, metro) o un capolinea */
  function lineeTrovate(q) { const Q = q.trim().toUpperCase().replace(/^LINEA\s+/, ""); if (!Q) return [];
    const voto = l => { const n = String(l[0]).toUpperCase(); return n === Q ? 0 : n.startsWith(Q) ? 1 : Q.length >= 3 && (String(l[1]).toUpperCase() === Q || String(l[2]).toUpperCase().includes(Q)) ? 2 : 9; };
    return VIC.dati.linee.map((l, i) => [voto(l), l, i]).filter(x => x[0] < 9).sort((a, b) => a[0] - b[0] || String(a[1][0]).localeCompare(String(b[1][0]), "it", { numeric: true })).slice(0, 10); }
  /* i moduli che si trovano anche da qui («cerca» nel catalogo: Caluso), per nome, da tre lettere in su e solo se chi cerca li ha: un tocco apre la loro pagina (FM_VAI, dell'app) */
  const moduliTrovati = q => q.length < 3 || !window.FM_VAI ? [] : FM.catalogo().filter(x => x.cerca && x.nome.toUpperCase().startsWith(q.toUpperCase()) && FM.idsSezione(x.sezione).includes(x.id));
  /* «🔍 Cerca»: una casella sola, nella testata (vedi testa), per palina, fermata, via o corso (anche col civico) e linea. Con del testo: prima i gettoni
     delle linee trovate (un tocco apre il percorso), poi le fermate; senza testo le fermate vicine (o le preferite). Con la mappa accesa la mappa
     riempie la pagina e l'elenco sta nel foglio; spenta, o se non arriva, resta l'elenco che scorre */
  const mappaGrande = () => VIC.mappa && window.FM_MAPPA && VIC.opz.mappa && !VIC.mappaKo;
  /* in diretta o no: si legge nella striscia del foglio, e un tocco riprova subito (mezzi.js dice la fase a ogni giro) */
  const vivoHtml = () => { const p = VIC.polso || {}, n = p.quanti || 0; return p.fase === "diretta" ? `<i aria-hidden="true">●</i> in diretta · ${n} ${n === 1 ? "mezzo" : "mezzi"}` : p.fase === "vuota" ? `<i class="no" aria-hidden="true">●</i> nessun mezzo ora` : p.fase === "rete" ? `<i class="no" aria-hidden="true">●</i> senza rete` : p.fase === "ricollego" ? `<i class="no" aria-hidden="true">●</i> mi ricollego…` : p.fase === "collego" ? "mi collego…" : ""; };
  function sezCerca() {
    const fonti = `<p class="mut" style="font-size:13px;margin:8px 0 0">Trascina in basso dalla testata per aggiornare. Fermate, linee e vie: GTT S.p.A. – Gruppo Torinese Trasporti (<a href="https://www.gtt.to.it" style="color:inherit">gtt.to.it</a>), dati aperti GTFS. La posizione resta su questo telefono.</p>`;
    if (VIC.linea != null) return sezLinee() + fonti;
    const q = VIC.cerca.trim(), lista = listaFermate(), LL = q ? lineeTrovate(q) : [], MO = moduliTrovati(q), vic = !q && VIC.modo === "vicine", grande = mappaGrande(), z = zona(), n = lista.filter(x => !x.extra).length; /* quella toccata sulla mappa non si conta */
    const scegli = q ? "" : `<div class="vc-seg"><button data-modo="vicine" class="${VIC.modo === "vicine" ? "on" : ""}">Vicine</button><button data-modo="preferiti" class="${VIC.modo === "preferiti" ? "on" : ""}">Preferiti</button></div>
        <div class="vc-ico">${VIC.dalle ? "" : `<button data-a="adesso" aria-label="Scegli un orario più avanti">🕐</button>`}<button data-a="mappa" class="${VIC.mappa ? "on" : ""}" aria-label="Mappa">🗺️</button></div>`,
      dalle = VIC.dalle ? `<div class="vc-adesso"><input type="time" id="vcDalle" value="${esc(VIC.dalle)}" aria-label="Dalle"><button data-a="oraadesso">🕐 Adesso</button></div>` : "",
      trova = !vic ? "" : !VIC.pos ? VIC.posCerco ? `<p class="mut vc-n" role="status">📍 Cerco la tua posizione…</p>` : `<button class="w" data-a="trova">📍 Trova le fermate vicine</button><p class="mut vc-n vc-spiega">${VIC.posErr ? esc(VIC.posErr) : "La posizione resta solo su questo telefono: serve per calcolare le distanze."}</p>` : VIC.posErr ? `<p class="mut vc-n" role="status">📍 ${esc(VIC.posErr)}</p>` : "",
      elenco = `${MO.map(x => `<button type="button" class="vc-mod" data-apre data-modulo="${esc(x.id)}"><span aria-hidden="true">${esc(x.icona)}</span><span><b>${esc(x.nome)}</b><small>${esc(x.descrizione)}</small></span><i aria-hidden="true">›</i></button>`).join("")}${LL.length ? `<div class="vc-lgr vc-ltro"><span>Linee</span>${LL.map(([, l, i]) => `<button data-linea="${i}" title="${esc(l[2])}" aria-label="Linea ${esc(l[0])}: ${esc(l[2])}">${ICO[l[1]] || ""} ${esc(l[0])}</button>`).join("")}</div>` : ""}
      ${q && (VIC.vie || []).length ? `<p class="vc-via">🛣️ ${VIC.vie.map(x => `<b>${esc(x.via.n)}</b>${x.via.com ? " (" + esc(x.via.com) + ")" : ""}`).join(" · ")}<span>le fermate lungo la via, in ordine${VIC.vie[0].civ ? "; davanti quelle col numero più vicino al " + VIC.vie[0].civ + ", dove GTT lo indica" : ""}</span></p>` : ""}
      ${lista.length ? lista.map(x => cartaFermata(x.f, x.d)).join("") : q ? (LL.length ? `<p class="mut vc-n">Nessuna fermata con questo nome: tocca la linea qui sopra per vedere dove passa.</p>` : `<p class="mut vc-n">Nessuna fermata e nessuna via trovata. Prova con il nome scritto sulla palina o con la via accanto.</p>`) : VIC.modo === "preferiti" ? `<p class="mut vc-n">Nessuna fermata preferita: tocca ☆ su una fermata.</p>` : VIC.pos ? `<p class="mut vc-n">Nessuna fermata entro ${metri(vImp().raggio)}: allarga il raggio in ⋯ → Gestione.</p>` : ""}
      ${vic && VIC.pos ? `<button type="button" class="vc-dove" data-a="trova" aria-label="Rileva di nuovo la posizione">📍 Posizione delle ${ora2(VIC.posTs)} · entro ${metri(vImp().raggio)} · tocca per rilevarla di nuovo ↻</button>` : ""}`;
    if (!grande) return `${scegli ? `<div class="vc-top">${scegli}</div>` : ""}${dalle}${trova}${!q && VIC.mappa ? mappaHtml(VIC.pos ? lista.filter(x => x.d != null) : lista, VIC.pos) || `<p class="mut vc-n">La mappa ha bisogno della posizione.</p>` : ""}${elenco}${fonti}`;
    VIC.mappaDati = { lista: VIC.pos ? lista.filter(x => x.d != null) : lista, centro: VIC.pos || z || TORINO, provvisoria: !VIC.pos, vicine: vic };
    const quante = q ? `🔍 ${n} ${n === 1 ? "fermata trovata" : "fermate trovate"}` : VIC.modo === "preferiti" ? `★ ${n} ${n === 1 ? "preferita" : "preferite"}` : VIC.pos ? `📍 ${n} ${n === 1 ? "fermata vicina" : "fermate vicine"}` : "📍 Fermate vicine";
    return `<div class="vc-campo" data-foglio="${VIC.foglio}"><div class="vc-mappa2"></div>
      <div class="vc-sopra">${scegli}${dalle}${trova ? `<div class="vc-trova">${trova}${VIC.pos ? "" : `<p class="vc-spiega">${z ? "L'ultima zona vista" : "Il centro di Torino"}: con la tua posizione la mappa si sposta dove sei.</p>`}</div>` : ""}</div>
      <section class="vc-foglio" aria-label="Fermate"><div class="vc-striscia"><button type="button" data-a="foglio" aria-controls="vcCorpo" aria-expanded="${VIC.foglio !== "chiuso"}">${quante} <span aria-hidden="true">${VIC.foglio === "chiuso" ? "▴" : "▾"}</span></button><button type="button" class="vc-vivo" data-a="vivo" title="Mezzi in diretta: tocca per ricollegarti">${vivoHtml()}</button></div>
      <div class="vc-corpo" id="vcCorpo">${elenco}<p class="mut vc-n">Tu sei il punto blu. Trascina la mappa e tocca una fermata, anche lontana, per vederne gli orari.${fonteMezzi(lista)}</p>${fonti}</div></section></div>`;
  }
  function sezLinee() {
    const d = VIC.dati;
    if (VIC.linea == null) { const q = (VIC.cercaL || "").trim().toUpperCase(), gr = { metro: [], tram: [], bus: [] };
      /* numero, tipo (tram, bus, metro), capolinea e, da tre lettere in su, anche una fermata dove la linea passa («statuto», «porta susa») */
      const nomiF = VIC._nomiF || (VIC._nomiF = Object.fromEntries(d.fermate.map(f => [f[0], String(f[1]).toUpperCase()])));
      const passa = i => q.length >= 3 && ((d.percorsi || {})[String(i)] || []).some(dr => String(dr[0]).toUpperCase().includes(q) || (dr[1] || []).some(st => (nomiF[st[0]] || "").includes(q)));
      d.linee.forEach((l, i) => { if (!q || String(l[0]).toUpperCase().includes(q) || String(l[2]).toUpperCase().includes(q) || String(l[1]).toUpperCase() === q || passa(i)) (gr[l[1]] || gr.bus).push([l, i]); });
      Object.values(gr).forEach(g => g.sort((a, b) => String(a[0][0]).localeCompare(String(b[0][0]), "it", { numeric: true })));
      return `<input id="vcLq" placeholder="Cerca una linea (numero o capolinea)" value="${esc(VIC.cercaL || "")}" autocomplete="off">` + ["metro", "tram", "bus"].filter(k => gr[k].length).map(k => `<p class="giorno-ev">${ICO[k]} ${k === "metro" ? "Metropolitana" : k === "tram" ? "Tram" : "Bus"}</p><div class="vc-lgr">${gr[k].map(([l, i]) => `<button data-linea="${i}" title="${esc(l[2])}">${esc(l[0])}</button>`).join("")}</div>`).join("") + (q && !Object.values(gr).some(g => g.length) ? `<p class="mut vc-n">Nessuna linea per «${esc(VIC.cercaL.trim())}». Prova con il numero, un capolinea o una fermata.</p>` : ""); }
    const l = d.linee[VIC.linea], dirs = (d.percorsi || {})[String(VIC.linea)] || [], dir = dirs[VIC.dir] || dirs[0];
    if (!dir) return `<button class="back" data-a="linee">‹ ${uni() ? "Cerca" : "Linee"}</button><p class="mut">Percorso non disponibile per la linea ${esc(l[0])}.</p>`;
    const seq = dir[1], iS = Math.max(0, seq.findIndex(s => s[0] === VIC.sal)), voglio = VIC.dis || vArrivi()[nl(l[0]) + "|" + seq[iS][0]] || "", iD = seq.findIndex((s, k) => k > iS && s[0] === voglio), fine = iD > iS ? iD : seq.length - 1;
    const nome = c => (d.perCod[c] || [c, c])[1], tratto = seq.slice(iS, fine + 1), a = VIC.arr[seq[iS][0]];
    const ora = adessoM(), riga = a && !a.err ? a.righe.find(r => nl(r.lin) === nl(l[0]) && (!r.dir || !dir[0] || r.dir.toUpperCase().includes(dir[0].toUpperCase().split(",")[0]))) || a.righe.find(r => nl(r.lin) === nl(l[0])) : null;
    const dep = riga && riga.t.find(x => x.m >= ora - 1) ? riga.t.find(x => x.m >= ora - 1).m : null;
    return `<button class="back" data-a="linee">‹ ${uni() ? "Cerca" : "Linee"}</button><h3 style="margin:4px 0">${ICO[l[1]] || ""} Linea ${esc(l[0])} <span class="mut" style="font-weight:400;font-size:14px">${esc(l[2])}</span></h3>
      <div class="vc-seg" style="margin:5px 0">${dirs.map((x, k) => `<button data-dir="${k}" class="${k === VIC.dir ? "on" : ""}">verso ${esc(x[0] || nome(x[1][x[1].length - 1][0]))}</button>`).join("")}</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px"><label class="mut" style="font-size:13px">Salgo a<select id="vcSal">${seq.map((s, k) => k < seq.length - 1 ? `<option value="${esc(s[0])}" ${k === iS ? "selected" : ""}>${esc(nome(s[0]))}</option>` : "").join("")}</select></label>
        <label class="mut" style="font-size:13px">Scendo a<select id="vcDis">${seq.map((s, k) => k > iS ? `<option value="${esc(s[0])}" ${k === fine ? "selected" : ""}>${esc(nome(s[0]))} · ${Math.round(s[1] - seq[iS][1])}′</option>` : "").join("")}</select></label></div>
      <div class="vc-f" style="margin:5px 0;padding:0">${daSoli() ? rigaStato("data-agg", [seq[iS][0]], " · " + esc(nome(seq[iS][0]))) : `<button class="mini ${a ? "alt" : ""}" data-agg="${esc(seq[iS][0])}">🔄 Aggiorna orario a ${esc(nome(seq[iS][0]))}</button><span class="mut">${a && !a.err ? "aggiornato " + ora2(a.ts) : a && a.err ? esc(a.err) : ""}</span>`}</div>
      <div class="card">${viaggioHtml({ ico: ICO[l[1]] || "🚌", nomi: tratto.map(s => nome(s[0])), off: tratto.map(s => Math.max(0, s[1] - seq[iS][1])), dep, verso: "verso " + (dir[0] || nome(seq[seq.length - 1][0])) })}${dep == null ? `<p class="mut" style="font-size:13px;margin:0">${a && a.err && daSoli() ? "Senza gli orari di GTT qui sopra ci sono solo le fermate e i minuti tra una e l'altra." : a ? "Nessun passaggio di questa linea nelle prossime ore." : daSoli() ? "Appena arrivano gli orari compaiono partenza, arrivo e il mezzo che si muove." : "Con «Aggiorna orario» compaiono partenza, arrivo e il mezzo che si muove."}</p>` : ""}</div>
      <p class="mut" style="font-size:13px">Minuti tra le fermate dall'orario GTT (corsa più completa della linea).</p>`;
  }
  function sezAgenzie() {
    /* le agenzie GTT che servono in famiglia (urbano ed extraurbano; indirizzi, tariffe e numero verde da agency.txt del GTFS), più gli avvisi; per ognuna a che cosa serve e che cosa trovi. Servizio Ferroviario e Servizi Turistici tolti l'8/12/2026: non servivano */
    const A = [
      ["🚍", "GTT Servizio Urbano", "https://www.gtt.to.it/cms/percorari/urbano", "Per muoverti a Torino e nei comuni intorno con bus, tram e metro.",
        "Tutte le linee urbane e suburbane, anche notturne, navette e funicolare: per ognuna percorso, orari e accessibilità. In giallo le linee con deviazioni in corso; poi le variazioni programmate e la mappa della ZTL.",
        ["Biglietti e carnet", "https://www.gtt.to.it/cms/biglietti-abbonamenti/biglietti/biglietti-carnet"]],
      ["🚌", "GTT Servizio Extraurbano", "https://www.gtt.to.it/cms/percorari/extraurbano", "Per andare nei paesi della città metropolitana e del Piemonte, fuori dalla cintura.",
        "Le linee extraurbane, ognuna con percorso e orari; le linee con variazioni sono segnalate. Dal menu del sito anche la ricerca per comune e gli arrivi in fermata.",
        ["Tariffe extraurbane", "https://www.gtt.to.it/cms/biglietti-abbonamenti/biglietti/tariffe-extraurbano"]],
      ["⚠️", "Avvisi e informazioni di servizio", "https://www.gtt.to.it/cms/avvisi-e-informazioni-di-servizio/torino-e-cintura", "Prima di partire, per sapere se oggi qualcosa è diverso dal solito.",
        "Deviazioni, lavori, cambi di percorso, orari della metro, giornate gratuite e sconti: dal più recente, con data e tipo (metro, bus, tram); tocchi un avviso per i dettagli.", null],
      ["📞", "Numero verde GTT · 800 019 152", "tel:800019152", "Per chiedere a una persona di GTT.",
        "Informazioni su linee, orari, biglietti e abbonamenti, quando sul sito non trovi la risposta.", null]];
    return A.map(x => `<div class="vc-ag"><a href="${x[2]}"><span>${x[0]}</span><b>${esc(x[1])}</b><i>›</i></a><p><em>Serve:</em> ${esc(x[3])}</p><p><em>Trovi:</em> ${esc(x[4])}</p>${x[5] ? `<a class="vc-ag2" href="${x[5][1]}">💶 ${esc(x[5][0])} ›</a>` : ""}</div>`).join("");
  }
  function sezGestione() {
    const d = VIC.dati, imp = vImp();
    return `<div class="card"><h3>Fermate vicine</h3><p class="q" style="margin:4px 0 3px">Raggio</p><div class="vc-seg">${[300, 500, 800, 1200].map(r => `<button data-raggio="${r}" class="${imp.raggio === r ? "on" : ""}">${metri(r)}</button>`).join("")}</div>
      <p class="q" style="margin:6px 0 3px">Quante fermate</p><div class="vc-seg">${[5, 8, 12].map(n => `<button data-nf="${n}" class="${imp.n === n ? "on" : ""}">${n}</button>`).join("")}</div></div>
      <div class="card"><h3>Preferiti</h3><p>${vPref().length === 1 ? "1 fermata salvata" : vPref().length + " fermate salvate"}.</p>${vPref().length ? `<button class="w alt" data-a="svuota">Svuota i preferiti</button>` : ""}
        ${Object.keys(vArrivi()).length ? `<p style="margin-top:7px">${Object.keys(vArrivi()).length} fermate dove scendi, scelte in Linee.</p><button class="w alt" data-a="arrivi">Dimentica dove scendo</button>` : ""}</div>
      <div class="card"><h3>Posizione</h3><p>${VIC.pos ? "Ultima rilevata alle " + ora2(VIC.posTs) + ": resta solo in memoria su questo telefono, non viene salvata né inviata." : "Nessuna posizione in memoria." + (mappaPrima() && negata() ? " L'app non la cerca da sola: quando vuoi, tocca «Trova le fermate vicine» in Cerca." : "")}${mappaPrima() && zona() ? " Per riaprire la mappa vicino a te resta scritta solo su questo telefono la zona, arrotondata a circa 1 km." : ""}${VIC.opz.mezzi && window.FM_MEZZI ? " Per i mezzi sulla mappa l'app, solo finché la mappa è sullo schermo, ascolta da Muoversi a Torino le posizioni di tutte le linee della città: a quel server non arrivano né la tua posizione né le linee o la zona che guardi (vede solo, come ogni sito, l'indirizzo internet del telefono). Consuma da 0,3 a 1 MB circa al minuto." : ""}</p>${VIC.pos || zona() ? `<button class="w alt" data-a="dimentica">Dimentica la posizione</button>` : ""}</div>
      <div class="card"><h3>Dati</h3><p>${d ? `${d.fermate.length} fermate e ${d.linee.length} linee · aggiornati il ${esc(d.v || "")}` : "Elenco non caricato."}</p><p class="mut" style="font-size:13px">Dati: <a href="https://www.gtt.to.it" style="color:var(--a)">GTT S.p.A. – Gruppo Torinese Trasporti</a> (GTFS), aggiornati ogni settimana. Orari in tempo reale dal sito GTT, ripiego GPA.${VIC.opz.mezzi && window.FM_MEZZI ? ` Posizioni dei mezzi sulla mappa: <a href="https://www.muoversiatorino.it" style="color:var(--a)">Muoversi a Torino</a> (5T), ascoltate solo mentre la mappa è sullo schermo.` : ""}</p>${window.FM_MAPPA && FM_MAPPA.fonte && FM_MAPPA.fonte() ? `<p class="mut" style="font-size:13px">Mappa: ${esc(FM_MAPPA.fonte())}. Il centro di Torino e i quartieri attorno si scaricano da soli la prima volta (poco più di 1 MB) e restano sul telefono; il resto della città e i comuni vicini si scaricano quando li guardi, fino ai numeri civici.</p>` : ""}</div>`;
  }
  /* ---------- riquadro di Oggi: le due fermate di bus e tram più vicine e la metro più vicina (entro 2 km), due righe l'una: nome e distanza; poi i minuti dei prossimi passaggi e le altre
     linee della fermata. Finché gli orari non ci sono al loro posto stanno le linee: così il riquadro non cambia altezza quando arrivano ---------- */
  const isMetro = f => lineeDi(f).some(l => l[1] === "metro");
  const dirBreve = s => "→ " + String(s).replace(/^METRO\s*/i, "").toLowerCase().replace(/(^|\s)\S/g, c => c.toUpperCase());
  function vicineOggi() {
    const tutte = VIC.dati.fermate.map(f => ({ f, d: distanza(VIC.pos, [f[2] / 1e5, f[3] / 1e5]) })).sort((a, b) => a.d - b.d);
    const mt = tutte.find(x => isMetro(x.f) && x.d <= 2000); return tutte.filter(x => !isMetro(x.f)).slice(0, 2).concat(mt ? [mt] : []);
  }
  function sezOggi() {
    if (!VIC.pos) return `<div class="vc-oggi"><div class="vc-oh"><b>📍 Fermate vicine</b></div><button class="w" data-a="trova">📍 Trova bus, tram e metro qui vicino</button><p class="mut vc-n">${VIC.posErr ? esc(VIC.posErr) : "La posizione resta solo su questo telefono."}</p></div>`;
    const righe = vicineOggi(), ora = adessoM(), min = r => { const d = Math.round(r.t[0].m - ora); return d > 0 ? d + "′" : "ora"; };
    const riga = x => { const a = VIC.arr[x.f[0]], m = isMetro(x.f), linee = lineeDi(x.f).map(l => l[0]), pass = a && !a.err ? a.righe.filter(r => r.t[0]).slice(0, 3) : [], altre = linee.filter(l => !pass.some(r => nl(r.lin) === nl(l)));
      const sotto = pass.map(r => `<span><b>${esc(nl(r.lin) === "M1" ? (r.dir ? dirBreve(r.dir) : "M1") : r.lin)}</b> ${min(r)}</span>`).join("") + (altre.length ? `<small>${pass.length ? "anche " : a && !a.err ? "nessun passaggio in arrivo · " : ""}${altre.map(esc).join(" · ")}</small>` : "");
      return `<button type="button" class="vc-or" data-apri="${esc(x.f[0])}" data-metro="${m ? "1" : ""}"><span class="vc-cod">${m ? "Ⓜ️" : esc(x.f[0])}</span><span class="vc-ot"><b>${esc(x.f[1])}</b><small>${metri(x.d)}</small><span class="vc-otm">${sotto}</span></span><i>›</i></button>`; };
    /* app rimasta aperta: se la posizione è di un bel po' fa lo dice, perché le fermate potrebbero non essere più quelle vicine */
    return `<div class="vc-oggi"><div class="vc-oh"><b>📍 Fermate vicine</b>${tastoOggi(righe.map(x => x.f[0]))}</div>${righe.map(riga).join("") || `<p class="mut vc-n">Nessuna fermata qui vicino.</p>`}${Date.now() - VIC.posTs > 10 * 60000 ? `<p class="mut vc-n">📍 Posizione delle ${ora2(VIC.posTs)}: tocca ↻ per rifarla.</p>` : ""}</div>`;
  }
  /* se la posizione è già permessa, Oggi la rileva da solo (senza chiedere); altrimenti c'è il tasto */
  function posizioneSePermessa() {
    if (negata()) return; /* «Dimentica la posizione»: non la si cerca più da soli finché non si tocca il tasto */
    if (VIC.posAuto > Date.now() - 5 * 60000 || (VIC.pos && VIC.posTs > Date.now() - 5 * 60000)) return; VIC.posAuto = Date.now();
    try { navigator.permissions.query({ name: "geolocation" }).then(r => { if (r.state === "granted") posizione().then(rendiTutto).catch(() => {}); }).catch(() => {}); } catch (e) {}
  }

  /* ---------- pagine: ogni sezione è una pagina di Muoviti (le linguette sono quelle di Muoviti) ---------- */
  const SEZ = [["fermate", "📍", "Fermate vicine"], ["linee", "🚌", "Linee"], ["agenzie", "🏢", "Agenzie"], ["gestione", "⚙️", "Gestione"]];
  const CORPO = { cerca: () => sezCerca(), fermate: () => sezFermate(), linee: () => sezLinee(), agenzie: () => sezAgenzie(), gestione: () => sezGestione(), oggi: () => sezOggi() };
  const vivo = sez => { const el = VIC.els[sez]; return el && el.isConnected ? el : null; };
  /* l'avviso sulla mappa: quali, tra le linee tenute d'occhio, in questo momento non hanno nessun mezzo che manda la posizione */
  function senzaPosizioni(m, p) { const a = m.el.querySelector("[data-mezzi-senza]"); if (!a) return;
    const manca = p.va ? (m._scelte || []).filter(n => !p.linee.has(n)) : [], t = !manca.length ? "" : manca.length === 1 ? "Nessun dato di posizione ora per la linea " + manca[0] : "Nessun dato di posizione ora per le linee " + manca.slice(0, 5).join(", ") + (manca.length > 5 ? " e altre " + (manca.length - 5) : "");
    if (a.textContent !== t) a.textContent = t; if (a.hidden !== !t) a.hidden = !t; }
  /* la casella di ricerca sta nella testata dell'app (opz.testa: il posto che l'app le lascia accanto al menu), solo quando «Cerca» è davanti: allora il
     titolo le lascia il posto. Nasce una volta sola e non si ridisegna mai: su iPhone ricrearla chiude la tastiera. Mentre si scrive i risultati
     riempiono la pagina; «cerca» sulla tastiera li porta sulla mappa; svuotata, si torna alle fermate vicine */
  function testa() { const p = typeof VIC.opz.testa === "function" ? VIC.opz.testa() : null; if (!p) return; const el = vivo("cerca"), su = !!el && attiva();
    if (su && !p.firstChild) { stile(); p.classList.add("fm", "vc-q"); p.innerHTML = `<input id="vcQ" inputmode="search" enterkeyhint="search" autocapitalize="off" autocorrect="off" autocomplete="off" placeholder="Fermata, via o corso, linea" aria-label="Cerca una fermata, un numero di palina, una via o corso, una linea"><button type="button" aria-label="Cancella la ricerca" hidden>✕</button>`;
      const i = p.firstChild, x = p.lastChild; i.oninput = () => { VIC.cerca = i.value; VIC.linea = VIC.extra = null; const c = !!i.value.trim(); if (!c) VIC.centra = true; VIC.inquadra = c && "dopo"; VIC.foglio = c ? "intero" : "chiuso"; if (!c) posizioneAllApertura(); /* chi arriva da «Mezzi a Porta Susa» può non averla ancora chiesta */ rendi("cerca"); if (c) inCima(); };
      i.onkeydown = e => { if (e.key !== "Enter") return; e.preventDefault(); i.blur(); if (!i.value.trim()) return; VIC.foglio = "mezzo"; VIC.inquadra = true; rendi("cerca"); inCima(); };
      i.onblur = () => misuraCampo();
      x.onpointerdown = e => e.preventDefault(); /* la tastiera resta com'è: su se si stava scrivendo, giù se no */
      x.onclick = () => { i.value = ""; i.oninput(); };
      if (window.ResizeObserver) { const o = new ResizeObserver(() => misuraCampo()); [p.closest("header"), VIC.opz.barra && VIC.opz.barra()].forEach(e => e && o.observe(e, { box: "border-box" })); } } /* girando il telefono i bordi di sicurezza cambiano anche dopo la finestra */
    const i = p.querySelector("input"); if (i) { if (i.value !== VIC.cerca) i.value = VIC.cerca; p.lastChild.hidden = !i.value; }
    p.hidden = !su; p.parentNode.classList.toggle("vc-cerca", su); document.documentElement.classList.toggle("vc-piena", su && !!el.querySelector(".vc-campo")); if (su) misuraCampo(); }
  const inCima = () => { const c = document.getElementById("vcCorpo"); if (c) c.scrollTop = 0; };
  /* quant'è alta la mappa: da dove comincia fino alla barra in basso (opz.barra). Con la tastiera aperta non si rimisura, e appena chiusa vale
     la più alta delle due misure: certe versioni di iOS dicono la finestra ancora bassa */
  function misuraCampo() { const el = vivo("cerca"), C = el && el.querySelector(".vc-campo"), a = document.activeElement; if (!C) return;
    if (!VIC.alta || !a || a.id !== "vcQ") { let y = 0; for (let e = C; e; e = e.offsetParent) y += e.offsetTop; const b = typeof VIC.opz.barra === "function" ? VIC.opz.barra() : null;
      VIC.alta = Math.max(150, Math.floor(Math.max(innerHeight, document.documentElement.clientHeight) - (b ? b.getBoundingClientRect().height : 0) - y)); document.documentElement.style.setProperty("--vc-h", VIC.alta + "px"); }
    dimensiona(C); }
  addEventListener("resize", () => misuraCampo());
  /* a tutta mappa niente intorno scorre in su: le pagine affiancate, più alte di lei, non si trascinano col dito, ma si spostavano se VoiceOver o un
     campo che prende il fuoco chiedeva di portare in vista un pezzo */
  document.addEventListener("scroll", e => { const t = e.target; if (t !== document && t.scrollTop && document.documentElement.classList.contains("vc-piena") && t.querySelector(".vc-campo")) t.scrollTop = 0; }, true);
  /* il foglio con le fermate: chiuso (resta la striscia), a metà (sopra si vede ancora la mappa), intero. Su iPad è un riquadro di lato e i tasti in alto
     restano sempre fuori. Col telefono girato la mappa è bassa: a metà il foglio lascia fuori solo i tasti in alto, intero prende tutto, così qualche
     fermata si legge. La mappa sa quanta parte è coperta e tiene lì il suo centro, ma non si sposta da sola */
  const esce = (come, h, largo) => come === "intero" ? (largo && h > 400 ? h - 68 : h) : come === "mezzo" ? Math.max(Math.round(h * 0.56), Math.min(h - 56, 200)) : 48;
  function dimensiona(C) { const h = VIC.alta, largo = C.clientWidth >= 700, su = esce(VIC.foglio, h, largo), giu = largo ? 0 : Math.min(su, esce("mezzo", h)), m = (VIC.mappe || {}).cerca, v = (n, x) => C.style.setProperty(n, x + "px");
    C.dataset.foglio = VIC.foglio; C.classList.toggle("largo", largo); const F = C.querySelector(".vc-foglio"), sx = largo ? F.offsetLeft + F.offsetWidth : 0; v("--vc-su", su); v("--vc-giu", giu); v("--vc-sx", sx);
    const b = C.querySelector(".vc-striscia [aria-expanded]"); if (b) { b.setAttribute("aria-expanded", VIC.foglio !== "chiuso"); b.querySelector("span").textContent = VIC.foglio === "chiuso" ? "▴" : "▾"; }
    if (m) { const S = C.querySelector(".vc-sopra"); m.margini(largo && VIC.foglio !== "chiuso" ? { sx } : { su: Math.max(56, S.offsetTop + S.offsetHeight + 4), giu: largo ? 48 : giu }); m.ridisegna(); } }
  function foglioA(come) { VIC.foglio = come; const el = vivo("cerca"), C = el && el.querySelector(".vc-campo"), m = (VIC.mappe || {}).cerca; if (!C) return; dimensiona(C);
    if (VIC.inquadra && come !== "intero") VIC.inquadra = true; /* scritto e poi abbassato il foglio, senza «cerca»: i risultati vanno in vista adesso */
    else if (m && m.spostata()) VIC.mostra = VIC.sel; else VIC.centra = true; /* se nessuno ha mosso la mappa si resta al centro della parte che si vede; se no si sposta solo per non coprire la fermata scelta */ montaMappa(el, "cerca"); if (come !== "chiuso") orariDaSoli("cerca"); }
  /* il foglio segue il dito: dalla striscia sempre, dall'elenco solo quando è in cima e si tira in giù (se no scorre l'elenco); di lato scorrono le pagine.
     Lasciandolo va alla misura successiva se il gesto è deciso, se no alla più vicina. Scorrendo i risultati la tastiera si chiude.
     Finché il dito è giù l'elenco non si riscrive (VIC.dito, vedi rendi): togliere dalla pagina quello che si sta toccando fa perdere il gesto, e il foglio
     resterebbe a mezza strada. La fine del tocco la si ascolta anche su ciò che si è toccato, che la riceve pure se non è più nella pagina.
     Conta solo il dito che ha cominciato (g.id): un secondo dito o il palmo appoggiati intanto non lo fermano */
  const colDito = () => Date.now() - VIC.dito < 3000;
  function gesti(C) { const F = C.querySelector(".vc-foglio"), L = C.querySelector(".vc-corpo"); let g = null;
    F.addEventListener("touchstart", e => { VIC.dito = Date.now(); if (e.touches.length > 1) return; ["touchend", "touchcancel"].forEach(k => e.target.addEventListener(k, fine)); const t = e.touches[0]; g = !e.target.closest("input,select") ? { id: t.identifier, x: t.clientX, y: t.clientY, da: esce(VIC.foglio, VIC.alta, C.classList.contains("largo")), lista: L.contains(e.target), yt: t.clientY, t: e.timeStamp, v: 0 } : null; }, { passive: true });
    F.addEventListener("touchmove", e => { VIC.dito = Date.now(); const t = g && [...e.touches].find(x => x.identifier === g.id); if (!t) return; const dx = t.clientX - g.x, dy = t.clientY - g.y;
      if (!g.va) { const giu = dy > 0 && dy > Math.abs(dx) && L.scrollTop <= 0; if (g.lista && giu && dy > 3) e.preventDefault(); /* appoggiandosi il dito scende di un paio di punti: su iPhone fermare quel primo movimento fermerebbe lo scorrimento dell'elenco */ if (Math.max(Math.abs(dx), Math.abs(dy)) < 7) return;
        if (Math.abs(dx) >= Math.abs(dy) || (g.lista && !giu)) { const a = document.activeElement; if (g.lista && a && a.id === "vcQ") a.blur(); g = null; return; } g.va = true; C.classList.add("mossa"); }
      e.preventDefault(); if (e.timeStamp > g.t) { g.v = (g.yt - t.clientY) / (e.timeStamp - g.t); g.yt = t.clientY; g.t = e.timeStamp; }
      g.su = Math.max(48, Math.min(esce("intero", VIC.alta, C.classList.contains("largo")), g.da - dy)); F.style.transform = `translateY(${VIC.alta - g.su}px)`; }, { passive: false });
    const fine = e => { if (g && ![...e.changedTouches].some(t => t.identifier === g.id)) return; VIC.dito = 0; if (VIC.dopo) { VIC.dopo = false; setTimeout(() => rendi("cerca"), 80); } const q = g; g = null; if (!q || !q.va) return; const P = ["chiuso", "mezzo", "intero"].map(k => [k, esce(k, VIC.alta, C.classList.contains("largo"))]), dopo = q.v > 0.3 ? P.find(x => x[1] > q.su) : q.v < -0.3 ? P.slice().reverse().find(x => x[1] < q.su) : null;
      const a = document.activeElement; if (a && a.id === "vcQ") a.blur(); C.classList.remove("mossa"); F.style.transform = ""; foglioA((dopo || P.slice().sort((x, y) => Math.abs(x[1] - q.su) - Math.abs(y[1] - q.su))[0])[0]); };
    F.addEventListener("touchend", fine); F.addEventListener("touchcancel", fine); }
  /* una fermata scelta (toccata sulla mappa, nell'elenco o in Oggi): la sua carta in cima al foglio, e lei in vista sulla mappa */
  function porta(sez, cod) { const el = vivo(sez), c = el && el.querySelector(`.vc-card[data-cod="${CSS.escape(String(cod))}"]`); if (!c) return; const L = c.closest(".vc-corpo");
    if (!L) { c.scrollIntoView({ behavior: "smooth", block: "center" }); return; } L.scrollTop += c.getBoundingClientRect().top - L.getBoundingClientRect().top - 4; }
  function scegli(sez, cod) { VIC.sel = VIC.mostra = String(cod); VIC.inquadra = false; if (VIC.foglio !== "mezzo") VIC.foglio = "mezzo"; rendi(sez); porta(sez, cod); }
  /* la mappa si vede davvero? Si guarda che cosa c'è sullo schermo in quattro punti della parte che cade dentro lo schermo (l'ultimo accanto al bordo,
     dove i riquadri in alto non arrivano mai): se lì sopra c'è altro (il foglio
     tutto aperto, il menu, la festa, la schermata di sblocco) o la mappa è scorsa via, no */
  function mappaInVista(sez) { const m = (VIC.mappe || {})[sez], e = vivo(sez); if (!(m && e && e.contains(m.el) && !bloccata() && attiva())) return false;
    const r = m.el.getBoundingClientRect(), D = document.documentElement, x0 = Math.max(r.left, 0), x1 = Math.min(r.right, D.clientWidth), y0 = Math.max(r.top, 0), y1 = Math.min(r.bottom, D.clientHeight);
    if (x1 - x0 < 2 || y1 - y0 < 2) return false;
    return [[0.5, 0.25], [0.5, 0.75], [0.8, 0.5], [0.95, 0.25]].some(([a, b]) => { const p = document.elementFromPoint(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b); return !!p && m.el.contains(p); }); }
  function montaMappa(el, sez) {
    const C = el.querySelector(".vc-campo"), ph = el.querySelector(".vc-mappa2"); if (!VIC.mappaDati || !window.FM_MAPPA || !(ph || C)) return;
    const M = VIC.mappe || (VIC.mappe = {}); let m = M[sez];
    if (!m) m = M[sez] = FM_MAPPA.crea({ base: VIC.opz.mappa, fonti: "GTT" + (VIC.opz.mezzi && window.FM_MEZZI ? " · Muoversi a Torino" : ""),
      tocco: cod => { VIC.extra = String(cod); scegli(sez, cod); },
      copre: () => { const e = vivo(sez); return e ? [...e.querySelectorAll(".vc-sopra>*,.vc-striscia")] : []; },
      /* ◎: la posizione di adesso, non quella di prima (l'ha chiesto chi tocca: si può) */
      qui: () => { posizione().then(() => { VIC.centra = true; }, x => { VIC.posErr = x.message; }).then(rendiTutto); },
      pronta: () => { if (VIC.inquadra === true && vivo(sez)) montaMappa(vivo(sez), sez); }, /* aperta già con una ricerca: ci va subito, senza aspettare gli orari */
      ko: () => { VIC.mappaKo = true; delete M[sez]; if (vivo(sez)) rendi(sez); } });
    if (ph) { ph.replaceWith(m.el); if (C) { gesti(C); misuraCampo(); } }
    const { lista, centro, provvisoria, vicine } = VIC.mappaDati;
    if (!(C && VIC.foglio === "intero" && m.dove && !C.classList.contains("largo"))) { /* coperta dal foglio intero non si ridisegna: lo si fa quando torna a vedersi */
    /* (23/12/2026, chiesto da Marco) la spia dei mezzi, solo nella sua app (opz.spia): un pallino sulla mappa, in basso a destra, verde se oggi le
       posizioni arrivano, rosso se no, grigio se nessuno le ha ancora chieste. Qui nasce col colore di adesso; poi lo tiene aggiornato mezzi.js.
       Sta sulla mappa e non nella riga sotto, che sul telefono finisce sotto la barra: una spia si deve vedere senza scorrere */
    if (sez === "cerca" && VIC.opz.spia && VIC.opz.mezzi && window.FM_MEZZI && FM_MEZZI.spia) { let p = m.el.querySelector("[data-mezzi-spia]");
      if (!p) { p = document.createElement("span"); p.dataset.mezziSpia = ""; p.setAttribute("role", "img"); p.style.cssText = "position:absolute;right:calc(10px + env(safe-area-inset-right,0px));bottom:calc(var(--vc-giu,0px) + 8px);font-size:13px;line-height:1;padding:4px;border-radius:50%;background:rgba(255,255,255,.88);box-shadow:0 1px 3px rgba(0,0,0,.25);pointer-events:none"; m.el.appendChild(p); }
      const sp = FM_MEZZI.spia(); p.dataset.c = sp.colore; p.textContent = sp.segno; p.title = sp.testo; p.setAttribute("aria-label", sp.testo); }
    /* con «mappaPrima» la mappa va sulla posizione appena arriva e quando la si rileva col tasto; poi segue uno spostamento di più di 150 m
       solo se nel frattempo nessuno l'ha trascinata o ingrandita (il tasto ◎ riporta sempre su di sé) */
    const segue = mappaPrima() && (!m.dove || (m.provv !== !!provvisoria && vicine !== false) /* la prima posizione arrivata a ricerca fatta non porta via la mappa dai risultati */ || VIC.centra || (distanza(m.dove, centro) > 150 && !(m.spostata && m.spostata())));
    if (segue) { m.dove = centro; m.provv = !!provvisoria; } VIC.centra = false;
    if (vicine !== false || !m.raggio) m.raggio = provvisoria ? 420 : Math.min(1500, Math.max(mappaPrima() ? 260 : 150, ...lista.filter(x => vicine !== false && !x.extra).map(x => x.d || 0)) * 1.15);
    m.vista(centro[0], centro[1], m.raggio, segue);
    if (VIC.dati && m.dati !== VIC.dati) { m.dati = VIC.dati; m.tutte(VIC.dati.fermate.map(f => ({ id: f[0], lat: f[2] / 1e5, lon: f[3] / 1e5 }))); }
    m.segni(lista.map(x => ({ id: x.f[0], lat: x.f[2] / 1e5, lon: x.f[3] / 1e5, testo: x.f[0], sel: VIC.sel === x.f[0] })), provvisoria ? null : centro);
    /* i risultati di una ricerca o le preferite: in vista il primo e quelli lì intorno (lo stesso nome può esserci in tutta la provincia); una fermata scelta: in vista lei */
    if (VIC.inquadra === true && m.stato().pronta) { VIC.inquadra = false; const P = lista.filter(x => !x.extra).slice(0, 12).map(x => [x.f[2] / 1e5, x.f[3] / 1e5]); if (P.length) m.inquadra(VIC.cerca.trim() ? P.filter(x => distanza(P[0], x) < 2500) : P); }
    if (VIC.mostra) { const f = VIC.dati.perCod[VIC.mostra]; VIC.mostra = ""; if (f) m.mostra(f[2] / 1e5, f[3] / 1e5); } }
    /* (23/12/2026) i mezzi in movimento sulle linee delle fermate in elenco (mezzi.js): arrivano da soli finché la mappa di «Cerca» è davvero
       davanti agli occhi (vedi mappaInVista). Al server non si dicono né le coordinate né le linee: mezzi.js le ascolta tutte e qui si sceglie
       quali disegnare. opz.mezzi li accende */
    if (sez === "cerca" && VIC.opz.mezzi && window.FM_MEZZI && FM_MEZZI.segui)
      FM_MEZZI.segui([...new Set(lista.flatMap(x => lineeDi(x.f)).filter(l => l[1] !== "metro").map(l => l[0]))], L => m.mezzi(L), () => mappaInVista(sez),
        /* tutte le linee che l'app conosce (sulla mappa si vedono anche i mezzi delle linee che non passano dalle fermate in elenco), e il polso per l'avviso qui sotto */
        { tutte: VIC.dati.linee.filter(l => l[1] !== "metro").map(l => l[0]), polso: p => { VIC.polso = p; senzaPosizioni(m, p); const b = vivo(sez) && vivo(sez).querySelector(".vc-vivo"), t = vivoHtml(); if (b && b._t !== t && !colDito()) { b._t = t; b.innerHTML = t; } } });
    /* (23/12/2026, chiesto da Marco: «segnala che non ci sono dati di posizione per la linea selezionata») scelta una fermata, si tengono d'occhio
       le sue linee: se il collegamento dà posizioni ma per una di queste non ne arriva nessuna, lo si dice sulla mappa (così non sembra un guasto
       dell'app: è il mezzo che non manda dove si trova). Senza una fermata scelta niente avviso; le notturne, le scolastiche e i sostitutivi non
       contano: quasi sempre non sono in giro, e l'avviso ci sarebbe a ogni ora */
    if (sez === "cerca" && VIC.opz.mezzi && window.FM_MEZZI) { const scelta = lista.find(x => String(x.f[0]) === String(VIC.sel));
      m._scelte = [...new Set((scelta ? lineeDi(scelta.f) : []).filter(l => l[1] !== "metro" && !/notturna|scolastico|speciale|sostitutivo/i.test(l[2] || "")).map(l => l[0]))];
      if (!m.el.querySelector("[data-mezzi-senza]")) { const a = document.createElement("span"); a.dataset.mezziSenza = ""; a.setAttribute("role", "status"); a.hidden = true;
        a.style.cssText = "position:absolute;left:calc(var(--vc-sx,0px) + 6px);bottom:calc(var(--vc-giu,0px) + 24px);max-width:calc(100% - var(--vc-sx,0px) - 64px);font-size:11px;line-height:1.25;padding:3px 7px;border-radius:9px;background:rgba(255,255,255,.92);color:#333;box-shadow:0 1px 3px rgba(0,0,0,.2);pointer-events:none"; m.el.appendChild(a); } }
  }
  function rendi(sez) {
    const el = vivo(sez); if (!el) return;
    if (!VIC.dati && sez !== "agenzie") {
      el.innerHTML = `<p class="mut vc-n" data-attesa>Carico l'elenco delle fermate…</p>`;
      vDati().then(() => { const e2 = vivo(sez); if (e2 && e2.querySelector("[data-attesa]")) rendi(sez); }).catch(x => { const e2 = vivo(sez); if (e2) e2.innerHTML = `<div class="card"><p>${esc(x.message)}.</p><p class="mut">Si prepara ogni settimana dai dati GTT. Intanto funziona Agenzie.</p><button type="button" class="w alt" data-a="rifai">Riprova</button></div>`; });
      return;
    }
    if (sez === "oggi") posizioneSePermessa();
    /* se si sta scrivendo nella ricerca la casella resta la stessa anche quando la pagina si rifà da sola (orari arrivati): su iPhone ricrearla chiude la tastiera */
    const html = CORPO[sez](), att = document.activeElement;
    /* «Cerca» a tutta mappa: cambiano i tasti, la striscia e l'elenco; la mappa, il foglio e il punto dove l'elenco era scorso restano */
    if (sez === "cerca") { const C = el.querySelector(".vc-campo"), t = document.createElement("div"); t.innerHTML = html;
      if (C && t.querySelector(".vc-campo")) { if (colDito()) { VIC.dopo = true; return; } /* c'è un dito sul foglio: subito dopo */
        [".vc-sopra", ".vc-striscia", ".vc-corpo"].forEach(x => { const a = C.querySelector(x), n = t.querySelector(x).innerHTML; if (a.innerHTML !== n) a.innerHTML = n; }); dimensiona(C); montaMappa(el, sez); }
      else { el.innerHTML = html; montaMappa(el, sez); }
      testa(); orariDaSoli(sez); return; }
    if (att && (att.id === "vcQ" || att.id === "vcLq") && el.contains(att)) { const t = document.createElement("div"); t.innerHTML = html; if (t.querySelector("#" + att.id) && trapianta(el, t, att, att.id)) { montaMappa(el, sez); legaCerca(el, sez); orariDaSoli(sez); return; } }
    el.innerHTML = html; montaMappa(el, sez);
    const q = el.querySelector("#vcQ");
    legaCerca(el, sez);
    if (VIC.cercaApri && !uni() && q && !q.value) q.focus({ preventScroll: true });
    orariDaSoli(sez);
    if (sez === "fermate" && VIC.mappa && VIC.pos && !(window.FM_MAPPA && VIC.opz.mappa && !VIC.mappaKo) && !VIC.strade && !VIC.stradeKo && !VIC.stradeIn && VIC.opz.strade) vStrade().then(() => rendi("fermate")).catch(() => { VIC.stradeKo = true; rendi("fermate"); });
  }
  /* app personali: gli orari si chiedono da soli, senza tasti. Aprendo «Cerca» quelli delle fermate in elenco (le prime 6 vicine o preferite; mentre si
     cerca le prime 3, a scrittura ferma), aprendo il percorso di una linea quelli della fermata dove si sale, in Oggi quelli delle fermate vicine.
     Si richiede solo se la lettura mostrata ha più di un minuto e mezzo (trenta secondi per la fermata scelta e col foglio aperto); poi li tiene vivi
     l'orologio */
  function codiciDi(sez) { try { if (!VIC.dati) return [];
      if (sez === "oggi") return VIC.pos ? vicineOggi().map(x => x.f[0]) : [];
      if (sez !== "cerca") return [];
      if (VIC.linea != null) { const dirs = (VIC.dati.percorsi || {})[String(VIC.linea)] || [], dir = dirs[VIC.dir] || dirs[0]; if (!dir) return []; const seq = dir[1]; return [seq[Math.max(0, seq.findIndex(x => x[0] === VIC.sal))][0]]; }
      const L = listaFermate().map(x => x.f[0]); return (L.includes(VIC.sel) ? [VIC.sel] : []).concat(L.filter(c => c !== VIC.sel)).slice(0, VIC.cerca.trim() ? 3 : 6); /* la fermata scelta c'è sempre */ } catch (e) { return []; } }
  function orariDaSoli(sez) { if (!daSoli() || (sez !== "cerca" && sez !== "oggi") || !VIC.dati) return;
    clearTimeout(VIC["t-" + sez]); VIC["t-" + sez] = setTimeout(() => { const el = vivo(sez); if (!el || document.hidden) return;
      if (sez === "cerca" && typeof VIC.opz.attiva === "function" && !VIC.opz.attiva()) return;
      const cod = codiciDi(sez).filter(c => { const a = VIC.arr[c]; return !VIC.chiedo[c] && (!a || Date.now() - a.ts > (c === VIC.sel || foglioAperto() ? 30000 : 90000)); }); if (!cod.length) return;
      cod.forEach(c => { VIC.chiedo[c] = 1; }); el.querySelectorAll("[data-agg],[data-aggtutte]").forEach(b => { if ((b.dataset.agg || b.dataset.aggtutte).split(",").some(c => VIC.chiedo[c])) { b.className = "stato att"; b.textContent = "aggiorno…"; } });
      vAggiorna(cod, false, scelta).catch(() => {}).then(() => { cod.forEach(c => { delete VIC.chiedo[c]; if (!VIC.arr[c]) VIC.arr[c] = { ts: Date.now(), righe: [], errB: "GTT non risponde", err: "GTT non risponde: riprova tra poco" }; }); if (!scelta()) rendiTutto(); }); }, sez === "cerca" && VIC.cerca.trim() && VIC.linea == null ? 700 : 60); }
  /* solo per le pagine a sé «Fermate vicine» e «Linee», che oggi nessuna app apre (in «Cerca» la casella sta nella testata): a ogni lettera si rifà la
     pagina intorno alla casella, ma la casella resta la stessa (su iPhone ricrearla chiude la tastiera) */
  function trapianta(L, N, keep, id) { if (L === keep) return true;
    const lc = [...L.childNodes].find(c => c.contains && c.contains(keep)), nc = [...N.childNodes].find(c => c.nodeType === 1 && (c.id === id || c.querySelector("#" + id)));
    if (!lc || !nc) return false; const prima = [], dopo = []; let x = nc.previousSibling; while (x) { prima.unshift(x); x = x.previousSibling; } x = nc.nextSibling; while (x) { dopo.push(x); x = x.nextSibling; }
    if (lc !== keep && (lc.tagName !== nc.tagName)) return false;
    while (L.firstChild && L.firstChild !== lc) L.removeChild(L.firstChild); while (lc.nextSibling) L.removeChild(lc.nextSibling);
    prima.forEach(n => L.insertBefore(n, lc)); dopo.forEach(n => L.appendChild(n));
    if (lc === keep) return true; if (nc.className !== lc.className) lc.className = nc.className; return trapianta(lc, nc, keep, id); }
  function legaCerca(el, sez) { ["#vcQ", "#vcLq"].forEach(s => { const i = el.querySelector(s); if (!i || i._vc) return; i._vc = 1;
    i.oninput = () => { if (i.id === "vcLq") VIC.cercaL = i.value; else VIC.cerca = i.value; /* le due ricerche (fermate e linee) non si mescolano */ const e = vivo(sez); if (!e || !e.contains(i)) { rendi(sez); return; }
      const t = document.createElement("div"); t.innerHTML = CORPO[sez](); const n = t.querySelector("#" + i.id); if (n) i.placeholder = n.placeholder;
      if (!n || !trapianta(e, t, i, i.id)) { const pos = i.selectionStart; rendi(sez); const m = vivo(sez) && vivo(sez).querySelector("#" + i.id); if (m) { m.focus({ preventScroll: true }); try { m.setSelectionRange(pos, pos); } catch (x) {} } return; }
      montaMappa(e, sez); legaCerca(e, sez); orariDaSoli(sez); }; }); } /* montaMappa: cancellato il testo, la mappa torna al suo posto */
  function rendiTutto() { Object.keys(VIC.els).forEach(rendi); }
  /* una sezione nel suo elemento; opz: { dati, strade, avvisi | avvisiUrl, vai(sez) per passare a un'altra pagina, apri("fermate" | "metro") dal riquadro di Oggi } */
  function pagina(sez, el, opz) {
    if (!CORPO[sez] || !el) return; stile(); el.classList.add("fm"); if (opz) VIC.opz = Object.assign({}, VIC.opz, opz); VIC.els[sez] = el;
    if (sez === "cerca" && mappaPrima()) { if (!VIC.mappaVista) { VIC.mappaVista = true; VIC.mappa = jget(K("vicino-mappa"), true) !== false; } posizioneAllApertura(); }
    rendi(sez);
  }
  const vai = sez => { if (typeof VIC.opz.vai === "function") try { VIC.opz.vai(sez); } catch (e) {} };
  /* tocco = l'ha chiesto la persona (tasto o trascinamento): si richiede a GTT anche se il dato è fresco, tranne quando in memoria c'è una lettura
     più nuova di quella mostrata qui (fatta da un'altra pagina): allora si usa quella, senza una seconda richiesta */
  async function vAggiorna(codici, tocco, fermo) {
    /* con gli orari anche gli avvisi GTT (scioperi, interruzioni): al massimo una richiesta ogni 10 minuti, la regola è in avvisi.js */
    if (window.FM_AVVISI) FM_AVVISI.aggiorna(true).then(() => { if (!(fermo && fermo())) rendiTutto(); }).catch(() => {});
    codici = [...new Set(codici)].slice(0, 6); codici.forEach(c => { VIC.auto[c] = Date.now() + 10 * 60000; });
    await Promise.all(codici.map(c => { const a = VIC.arr[c], n = FM.orari.nota(c); return arriviDi(c, !!(tocco && a && (a.err || !n || a.ts >= n.ts))); })); if (!(fermo && fermo())) rendiTutto();
  }
  /* con la mappa davanti e il foglio aperto gli orari si richiedono ogni mezzo minuto; se no, come prima, uno ogni minuto */
  const foglioAperto = () => VIC.foglio !== "chiuso" && VIC.linea == null && mappaInVista("cerca"); let giri = 0;
  FM.orologio("vicine", 30000, () => { giri++; if (giri % 2 && !foglioAperto()) return; if (document.hidden || !Object.keys(VIC.els).some(vivo)) return; const a = document.activeElement; if (a && /INPUT|SELECT/.test(a.tagName) && Object.values(VIC.els).some(el => el.contains(a))) return;
    /* solo le paline ancora in vista: dopo tante ricerche o spostamenti si rinfrescavano le 6 col numero più basso, non quelle mostrate */
    const viste = new Set(Object.keys(VIC.els).filter(vivo).flatMap(codiciDi));
    const att = Object.keys(VIC.auto).filter(c => VIC.auto[c] > Date.now() && (!viste.size || viste.has(c))); if (att.length) vAggiorna(att).catch(() => {}); });
  const sezDi = t => Object.keys(VIC.els).find(k => vivo(k) && VIC.els[k].contains(t));
  document.addEventListener("click", async e => {
    const t = e.target, sez = sezDi(t); if (!sez) return;
    const b = x => t.closest(x); let n;
    if ((n = b("[data-modo]"))) { VIC.modo = n.dataset.modo; VIC.extra = null; VIC.cercaApri = false; VIC.cerca = ""; if (VIC.modo === "preferiti") { VIC.foglio = "mezzo"; VIC.inquadra = true; } else VIC.centra = true; rendi(sez); return; }
    if ((n = b("[data-star]"))) { const p = vPref(), c = n.dataset.star; jset(K("preferite"), p.includes(c) ? p.filter(x => x !== c) : p.concat([c])); rendiTutto(); return; }
    if ((n = b("[data-avv]"))) { VIC.avvAperti[n.dataset.avv] = !VIC.avvAperti[n.dataset.avv]; rendi(sez); return; }
    if ((n = b("[data-agg]"))) { n.textContent = daSoli() ? "aggiorno…" : "Chiedo a GTT…"; if (daSoli()) n.className = "stato att"; n.disabled = true; await vAggiorna([n.dataset.agg], true); return; }
    /* Oggi: la posizione e, insieme, gli orari delle fermate mostrate; se il posto è cambiato quelli delle fermate nuove si chiedono da soli, se la posizione non arriva restano le fermate di prima */
    if ((n = b("[data-aggtutte]"))) { n.textContent = "aggiorno…"; n.className = "stato att"; n.disabled = true; const p = posizione().then(() => { VIC.modo = "vicine"; VIC.centra = true; }, () => {}); await vAggiorna(n.dataset.aggtutte.split(","), true); await p; rendiTutto(); return; }
    if ((n = b("[data-apri]"))) { const cod = n.dataset.apri;
      if (n.dataset.metro) { const st = OGG(jget(K("metro"), {})); st.da = cod; if (!st.a || st.a === cod) st.a = cod === "8224" ? "8221" : "8224"; st.sel = null; jset(K("metro"), st); }
      else { VIC.sel = cod; VIC.modo = "vicine"; VIC.cercaApri = false; VIC.cerca = ""; VIC.linea = uni() ? null : VIC.linea; rendi(sF()); }
      if (typeof VIC.opz.apri === "function") try { VIC.opz.apri(n.dataset.metro ? "metro" : "fermate", cod); } catch (x) {}
      if (!n.dataset.metro) setTimeout(() => { if (vivo(sF())) scegli(sF(), cod); }, 450); return; }
    if ((n = b("[data-modulo]"))) { FM_VAI.modulo(n.dataset.modulo); return; }
    if ((n = b("[data-mappa]"))) { scegli(sez, n.dataset.mappa); return; }
    if ((n = b(".vc-corpo .vc-h"))) { scegli(sez, n.parentNode.dataset.cod); return; } /* il nome di una fermata in elenco: la si vede sulla mappa */
    if ((n = b("[data-linea]"))) { VIC.linea = +n.dataset.linea; VIC.dir = 0; VIC.sal = ""; VIC.dis = ""; VIC.cercaL = ""; rendi(sez); window.scrollTo(0, 0); return; }
    if ((n = b("[data-dir]"))) { VIC.dir = +n.dataset.dir; VIC.sal = ""; VIC.dis = ""; rendi(sez); return; }
    if ((n = b(".vc-r[data-lin]"))) { const d = VIC.dati, i = d.linee.findIndex(l => nl(l[0]) === nl(n.dataset.lin)); if (i < 0) return;
      const cod = n.dataset.cod, k = Math.max(0, dirInfo(n.dataset.lin, cod, n.dataset.gdir || "", null).k);
      VIC.linea = i; VIC.dir = k; VIC.sal = cod; VIC.dis = ""; if (vivo("linee")) VIC.cercaL = ""; rendi(sL()); vai(sL()); if (uni()) window.scrollTo(0, 0); return; }
    if ((n = b("[data-raggio]"))) { jset(K("vicino-imp"), Object.assign(vImp(), { raggio: +n.dataset.raggio })); rendiTutto(); return; }
    if ((n = b("[data-nf]"))) { jset(K("vicino-imp"), Object.assign(vImp(), { n: +n.dataset.nf })); rendiTutto(); return; }
    if (!(n = b("[data-a]"))) return;
    const a = n.dataset.a;
    if (a === "trova") { const C = n.closest(".vc-campo"); n.textContent = "Cerco la posizione…"; try { await posizione(); VIC.modo = "vicine"; VIC.centra = true; } catch (x) { VIC.posErr = x.message; if (C && !C.classList.contains("largo")) VIC.foglio = "chiuso"; /* il perché si legge sopra la mappa */ } rendiTutto(); }
    if (a === "foglio") { foglioA(VIC.foglio === "mezzo" ? "chiuso" : "mezzo"); return; }
    if (a === "rifai") { rendi(sez); return; }
    if (a === "vivo") { if (window.FM_MEZZI && FM_MEZZI.riprova) FM_MEZZI.riprova(); return; }
    if (a === "mappa") { VIC.mappa = !VIC.mappa; VIC.foglio = "chiuso"; if (mappaPrima()) jset(K("vicino-mappa"), VIC.mappa); rendi(sez); }
    if (a === "cerca" && !uni()) { VIC.cercaApri = !VIC.cercaApri; VIC.cerca = ""; rendi(sez); }
    if (a === "adesso") { if (!VIC.dalle) { const d = new Date(Date.now() + 30 * 60000); VIC.dalle = hhmm(d.getHours() * 60 + d.getMinutes()); } rendi(sez); }
    if (a === "oraadesso") { VIC.dalle = ""; rendi(sez); }
    if (a === "linee") { VIC.linea = null; VIC.cercaL = ""; rendi(sez); }
    if (a === "svuota") { if (confirm("Svuotare le fermate preferite?")) { jset(K("preferite"), []); rendiTutto(); } }
    if (a === "arrivi") { jset(K("vicino-arrivi"), {}); rendiTutto(); }
    if (a === "dimentica") { VIC.pos = null; VIC.posTs = 0; jdel(K("vicino-zona")); VIC.auto = {}; if (mappaPrima()) { VIC.posNo = true; VIC.posErr = ""; jset(K("vicino-no"), true); } rendiTutto(); } /* anche l'aggiornamento automatico delle fermate vicine si ferma, e la posizione non si cerca più da sola finché non si tocca «Trova le fermate vicine» */
  });
  document.addEventListener("change", e => { const t = e.target, sez = sezDi(t); if (!sez) return;
    if (t.id === "vcDalle") { VIC.dalle = t.value || ""; rendi(sez); }
    if (t.id === "vcSal") { VIC.sal = t.value; VIC.dis = ""; rendi(sez); }
    if (t.id === "vcDis") { VIC.dis = t.value; try { const d = VIC.dati, l = d.linee[VIC.linea], dirs = (d.percorsi || {})[String(VIC.linea)] || [], dir = dirs[VIC.dir] || dirs[0], seq = dir[1], sal = seq[Math.max(0, seq.findIndex(x => x[0] === VIC.sal))][0]; salvaArrivo(l[0], sal, t.value); } catch (x) {} rendiTutto(); }
  });
  /* trascina in basso sulla pagina «sez»: Fermate vicine → di nuovo la posizione e gli orari delle fermate mostrate (al massimo 6); Linee → l'orario della salita */
  async function aggiorna(sez) {
    sez = sez || "fermate";
    if (sez === "linee" || (sez === "cerca" && VIC.linea != null)) { if (VIC.linea == null) return rendi(sez); const dirs = ((VIC.dati || {}).percorsi || {})[String(VIC.linea)] || [], dir = dirs[VIC.dir] || dirs[0]; if (dir) { const seq = dir[1], iS = Math.max(0, seq.findIndex(s => s[0] === VIC.sal)); await vAggiorna([seq[iS][0]], true); } return; }
    if (sez !== "fermate" && sez !== "cerca") return rendi(sez);
    if (VIC.modo === "vicine" && !inCerca()) { try { await posizione(); } catch (x) { VIC.posErr = x.message; } }
    let cod = []; try { cod = VIC.dati ? listaFermate().map(x => x.f[0]) : []; } catch (e) {}
    if (cod.length) await vAggiorna(cod, true).catch(() => {}); else rendiTutto();
    if (daSoli()) { const ko = cod.map(c => VIC.arr[c]).find(a => a && a.err); if (ko) throw new Error(ko.errB || "GTT non risponde"); } } /* chi ha trascinato in basso lo legge nel fumetto */
  /* per le pagine delle linee delle app personali: le fermate dove passa una linea, divise per direzione (null finché l'elenco non è caricato:
     VICINO.carica(opz) lo scarica), e il nome di una palina */
  function carica(opz) { if (opz) VIC.opz = Object.assign({}, VIC.opz, opz); return vDati(); }
  function fermateDi(lin) { const d = VIC.dati; if (!d) return null; const i = d.linee.findIndex(l => nl(l[0]) === nl(lin)); if (i < 0) return [];
    const nome = c => (d.perCod[c] || [c, c])[1]; return ((d.percorsi || {})[String(i)] || []).map(x => ({ verso: x[0] || nome(x[1][x[1].length - 1][0]), fermate: x[1].slice(0, -1).map(st => [st[0], nome(st[0])]) })); }
  const nomeFermata = cod => { const f = VIC.dati && VIC.dati.perCod[String(cod)]; return f ? f[1] : ""; };
  addEventListener("online", () => { if (VIC.mappaKo) { VIC.mappaKo = false; rendi("cerca"); } }); /* la mappa non era arrivata: torna la rete, si riprova */
  window.VICINO = { pagina, aggiorna, carica, daCapo, cerca, testa, fermateDi, nomeFermata, SEZ, oggiCodici: () => VIC.pos && VIC.dati ? vicineOggi().map(x => x.f[0]) : [] };
})();
