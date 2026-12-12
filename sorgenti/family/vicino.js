/* «📍 Vicine» di Muoviti e delle app di Family: fermate vicine e preferite, ricerca, mappa, avvisi, linee col percorso, agenzie, gestione.
   Elenco fermate da muoviti/fermate.json (GTFS GTT, licenza: «GTT S.p.A. – Gruppo Torinese Trasporti», gtt.to.it, uso non commerciale).
   La posizione del telefono resta in memoria su questo telefono: non viene salvata né inviata a nessuno (le distanze si calcolano qui).
   Uso: VICINO.ui(elemento, { dati: "url di fermate.json", avvisi: () => [...] (FM_AVVISI.attivi() o, in Muoviti, i suoi) }); VICINO.aggiorna() */
(function () {
  if (!window.FM) return;
  const FM = window.FM, esc = FM.esc, viaggioHtml = FM.viaggioHtml;
  const NS = String(window.FM_NS || "r").replace(/[^a-z0-9]/gi, ""), K = k => "fm-" + NS + "-" + k; // memoria di questa app
  const jget = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  const OGG = v => v && typeof v === "object" && !Array.isArray(v) ? v : {};
  const jset = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
  const conTempo = (pr, ms) => Promise.race([pr, new Promise((_, no) => setTimeout(() => no(new Error("timeout")), ms))]);
  const prendi = url => conTempo(fetch(url, { cache: "no-store" }).then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }), 7000);
  const hm2 = x => { const m = /^(\d{1,2}):(\d{2})/.exec(String(x || "")); return m && +m[1] < 30 && +m[2] < 60 ? +m[1] * 60 + +m[2] : null; };
  const adessoM = () => { const n = new Date(); return n.getHours() * 60 + n.getMinutes(); };
  const hhmm = m => { m = ((Math.round(m) % 1440) + 1440) % 1440; return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); };
  const VC_CSS = `
.fm .vc-seg button,.fm .vc-ico button,.fm .vc-adesso button{border:1px solid transparent;background:var(--fm-card);color:var(--fm-mut);border-radius:20px;padding:8px 12px;font:600 14px/1.1 system-ui,-apple-system,sans-serif;white-space:nowrap;cursor:pointer;min-height:40px}
.fm .vc-seg button.on,.fm .vc-ico button.on{background:var(--a);border-color:var(--a);color:#fff}
.fm .vc-bar{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px}
.fm .vc-seg{display:flex;gap:3px;flex-wrap:wrap;background:var(--fm-card);border:1px solid transparent;border-radius:22px;padding:3px}.fm .vc-seg button{border:0;min-height:36px}
.fm .vc-ico{display:flex;gap:4px}
.fm .vc-ico button{font-size:18px;padding:6px 12px;min-height:44px}
.fm .vc-adesso{display:flex;gap:6px;align-items:center;margin:0 0 10px}
.fm .vc-adesso>button:first-child{flex:1}.fm .vc-adesso .vc-pos{flex:none;font-weight:500;font-size:13px}
.fm .vc-adesso input{flex:1;width:auto;min-width:0;margin:0}
.fm .vc-card{background:var(--fm-card);border:1px solid transparent;border-radius:16px;margin:0 0 12px;overflow:hidden}
.fm .vc-card.sel{border-color:var(--a)}
.fm .vc-h{display:flex;align-items:center;gap:10px;padding:12px}
.fm .vc-cod{background:var(--a);color:#fff;font-weight:800;border-radius:10px;padding:6px 9px;font-size:17px;flex:none}
.fm .vc-t{flex:1;min-width:0}
.fm .vc-t b{display:block;font-size:17px;line-height:1.2}
.fm .vc-t small{color:var(--fm-mut);font-size:13px}
.fm .vc-star{background:none;border:0;color:var(--a);font-size:26px;padding:4px 6px;cursor:pointer;line-height:1}
.fm .vc-avv{display:flex;justify-content:space-between;width:100%;text-align:left;background:rgba(255,159,10,.14);color:var(--fm-ink);border:0;border-top:1px solid var(--fm-line);padding:11px 12px;font:15px system-ui,-apple-system,sans-serif;cursor:pointer}
.fm .vc-avvl{padding:4px 12px 8px;background:rgba(255,159,10,.08);font-size:14px}
.fm .vc-avvl p{margin:6px 0}
.fm .vc-avvl a{color:var(--a)}
.fm .vc-r{display:flex;align-items:center;gap:10px;padding:10px 12px;border-top:1px solid var(--fm-line);cursor:pointer}
.fm .vc-l{flex:none;width:46px;text-align:center;color:var(--a);font:800 22px/1 system-ui,-apple-system,sans-serif}
.fm .vc-l i{display:block;font-style:normal;font-size:16px;margin-top:3px}
.fm .vc-d{flex:1;min-width:0}
.fm .vc-d small{display:block;color:var(--fm-mut);font-size:13px;margin-top:1px}
.fm .vc-d b{display:block;font-size:15px;text-transform:uppercase;line-height:1.25}
.fm .vc-d span{display:flex;gap:14px;margin-top:3px}
.fm .vc-d em{font-style:normal;font-size:19px;color:var(--fm-mut)}
.fm .vc-d em.p{color:var(--fm-ink);font-weight:700}
.fm .vc-g{color:var(--fm-mut);font-size:20px}
.fm .vc-linee{display:flex;flex-wrap:wrap;gap:6px;padding:0 12px 4px}
.fm .vc-linee span{border:1px solid transparent;background:var(--fm-line);border-radius:8px;padding:3px 8px;font-size:14px;font-weight:700}
.fm .vc-f{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:8px 12px 12px}
.fm .vc-f .mut{font-size:12px}
.fm .vc-n{font-size:14px;margin:6px 4px 12px}
.fm .vc-mappa{display:block;width:100%;max-width:340px;margin:0 auto;background:var(--fm-card);border-radius:50%}
.fm .vc-lgr{display:flex;flex-wrap:wrap;gap:6px}
.fm .vc-lgr button{min-width:52px;min-height:44px;border-radius:10px;border:1px solid transparent;background:var(--fm-card);color:var(--fm-ink);font:700 16px system-ui,-apple-system,sans-serif;cursor:pointer}
.fm .vc-ag{padding:9px 12px 10px;background:var(--fm-card);border:1px solid transparent;border-radius:14px;margin:0 0 8px;color:var(--fm-ink)}
.fm .vc-ag>a{display:flex;align-items:center;gap:8px;color:var(--fm-ink);text-decoration:none;min-height:36px}.fm .vc-ag>a span{font-size:21px}.fm .vc-ag>a b{flex:1;font-size:15.5px}.fm .vc-ag>a i{font-style:normal;color:var(--a);font-size:21px;font-weight:800}
.fm .vc-ag p{margin:2px 0 0;font-size:13.5px;line-height:1.35;color:var(--fm-mut)}.fm .vc-ag em{font-style:normal;font-weight:800;color:var(--fm-ink)}
.fm .vc-ag2{display:inline-block;margin-top:6px;padding:5px 11px;border-radius:14px;border:1px solid transparent;background:color-mix(in srgb,var(--a) 17%,transparent);color:var(--a);font-size:13px;font-weight:700;text-decoration:none}
.fm .vc-via{margin:0 0 8px;padding:8px 11px;border-radius:12px;background:color-mix(in srgb,var(--a) 10%,transparent);font-size:14.5px;line-height:1.35}.fm .vc-via span{display:block;font-size:12.5px;color:var(--fm-mut)}
.fm .vc-oggi{background:var(--fm-card);border:1px solid transparent;border-radius:18px;padding:12px 14px;margin:0 0 12px}
.fm .vc-oh{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:4px}.fm .vc-oh b{font-size:17px}
.fm .vc-oh .vc-pos{border:1px solid transparent;background:var(--fm-bg);color:var(--fm-mut);border-radius:20px;padding:6px 10px;min-height:36px;font-size:13px;font-weight:500}
.fm .vc-or{display:flex;align-items:center;gap:10px;width:100%;background:none;border:0;border-top:1px solid var(--fm-line);border-radius:0;padding:10px 0;text-align:left;color:var(--fm-ink);font:inherit;cursor:pointer}
.fm .vc-or .vc-cod{min-width:46px;text-align:center;font-size:15px}.fm .vc-ot{flex:1;min-width:0}.fm .vc-ot b{display:block;font-size:16px;line-height:1.2}
.fm .vc-ot small{display:block;color:var(--fm-mut);font-size:13px}.fm .vc-otm{display:flex;flex-wrap:wrap;gap:4px 12px;margin-top:3px;font-size:15px}.fm .vc-otm b{display:inline;color:var(--a);font-size:15px}
.fm .vc-or i{font-style:normal;color:var(--fm-mut);font-size:20px}.fm .vc-oggi .mini{margin-top:6px}`;
  function stile() { FM.ui.stile(); if (document.getElementById("vc-css")) return; const s = document.createElement("style"); s.id = "vc-css"; s.textContent = VC_CSS; document.head.appendChild(s); }

  /* ---------- 📍 Vicine: fermate vicine, preferite, ricerca, mappa, linee, agenzie, gestione ----------
     Elenco fermate da fermate.json (GTFS GTT, preparato ogni settimana). La posizione resta solo su questo telefono.
     Gli orari si chiedono solo a richiesta (tasto, trascinamento in basso); dopo, ogni minuto per 10 minuti. */
  const VIC = { els: {}, modo: "vicine", pos: null, posTs: 0, posErr: "", cerca: "", dalle: "", linea: null, dir: 0, sal: "", dis: "", arr: {}, auto: {}, avvAperti: {}, mappa: false, cercaApri: false, sel: "", dati: null, avvisi: null, opz: {} };
  const vImp = () => Object.assign({ raggio: 500, n: 8 }, jget(K("vicino-imp"), {}));
  const vPref = () => { const p = jget(K("preferite"), []); return Array.isArray(p) ? p.filter(x => typeof x === "string").slice(0, 40) : []; };
  const distanza = (a, b) => { const R = 6371000, r = x => x * Math.PI / 180, dLa = r(b[0] - a[0]), dLo = r(b[1] - a[1]), h = Math.sin(dLa / 2) ** 2 + Math.cos(r(a[0])) * Math.cos(r(b[0])) * Math.sin(dLo / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(h)); };
  const metri = d => d < 1000 ? Math.round(d / 5) * 5 + " m" : (d / 1000).toFixed(1).replace(".", ",") + " km";
  const ICO = { tram: "🚋", bus: "🚌", metro: "🚇" };
  const nl = x => { x = String(x == null ? "" : x).trim().toUpperCase(); return x === "METRO" ? "M1" : x; }; // GTT in tempo reale chiama «METRO» la linea M1
  async function vDati() {
    if (VIC.dati) return VIC.dati;
    const r = await conTempo(fetch(VIC.opz.dati || "fermate.json", { cache: "no-cache" }), 15000); if (!r.ok) throw new Error("elenco delle fermate non ancora pronto");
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
  function posizione() {
    return new Promise((ok, no) => { if (!navigator.geolocation) return no(new Error("questo telefono non dà la posizione"));
      navigator.geolocation.getCurrentPosition(p => { VIC.pos = [p.coords.latitude, p.coords.longitude]; VIC.posTs = Date.now(); VIC.posErr = ""; ok(VIC.pos); },
        e => no(new Error(e && e.code === 1 ? "posizione non consentita: consentila quando il telefono la chiede, oppure in Impostazioni → Privacy e sicurezza → Localizzazione → Siti web di Safari" : "posizione non disponibile adesso: riprova")), { enableHighAccuracy: true, timeout: 15000, maximumAge: 30000 }); });
  }
  async function arriviDi(cod) {
    const ora = adessoM(), righe = {};
    const aggiungi = (lin, dir, t, rt) => { const k = lin + "|" + dir, r = righe[k] || (righe[k] = { lin, dir, t: [] }); let m = hm2(t); if (m == null) return; if (m < ora - 180) m += 1440; if (m >= ora - 1 && !r.t.some(x => x.m === m)) r.t.push({ m, rt }); };
    let src = "";
    try { const j = await prendi(`https://www.gtt.to.it/cms/index.php?option=com_gtt&task=palina.getTransitiOld&palina=${encodeURIComponent(cod)}&bacino=U&realtime=true&get_param=value`);
      if (Array.isArray(j)) j.forEach(x => { if (!x || !x.Linea) return; const rt = new Set((Array.isArray(x.PassaggiRT) ? x.PassaggiRT : []).map(String));
        String(x.Passaggi || "").split(";").map(z => z.trim()).filter(Boolean).forEach(z => aggiungi(String(x.Linea), String(x.Direzione || ""), z, rt.has(z))); rt.forEach(z => aggiungi(String(x.Linea), String(x.Direzione || ""), z, true)); });
      if (Object.keys(righe).length) src = "GTT"; } catch (e) {}
    if (!src) { try { const j = await prendi(`https://gpa.madbob.org/query.php?stop=${encodeURIComponent(cod)}`); if (!Array.isArray(j)) throw new Error("risposta non valida");
        j.forEach(x => x && x.line && aggiungi(String(x.line), "", x.hour, x.realtime === true || x.realtime === "true")); src = "GPA"; }
      catch (e) { VIC.arr[cod] = { ts: Date.now(), righe: [], err: "GTT non risponde: riprova tra poco" }; return; } }
    VIC.arr[cod] = { ts: Date.now(), src, righe: Object.values(righe).map(r => Object.assign(r, { t: r.t.sort((a, b) => a.m - b.m) })).sort((a, b) => (a.t[0] ? a.t[0].m : 9e9) - (b.t[0] ? b.t[0].m : 9e9)) };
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
      ${righe.length ? righe.map(r => `<div class="vc-r" data-lin="${esc(r.lin)}" data-cod="${esc(cod)}" data-gdir="${esc(r.dir || "")}"><span class="vc-l">${esc(r.lin)}<i>${ICO[tipoLinea(r.lin)] || "🚌"}</i></span><div class="vc-d">${(() => { const di = dirInfo(r.lin, cod, r.dir, r.t[0] ? r.t[0].m : null); return `<b>${esc(di.verso)}</b>${di.sotto ? `<small>${esc(di.sotto)}</small>` : ""}`; })()}<span>${r.t.slice(0, 2).map((x, k) => `<em class="${k ? "" : "p"}">${x.rt ? "● " : ""}${tmin(x)}</em>`).join("")}</span></div><span class="vc-g">›</span></div>`).join("")
        : `<div class="vc-linee">${lineeDi(f).map(l => `<span>${ICO[l[1]] || ""} ${esc(l[0])}</span>`).join("")}</div>${a ? `<p class="mut vc-n">${a.err ? esc(a.err) : VIC.dalle ? "Nessun passaggio dalle " + esc(VIC.dalle) + "." : "Nessun passaggio nelle prossime ore."}</p>` : ""}`}
      <div class="vc-f"><button class="mini ${a ? "alt" : ""}" data-agg="${esc(cod)}">🔄 Aggiorna orario</button><span class="mut">${a && !a.err ? "aggiornato " + ora2(a.ts) + (a.src ? " · " + a.src : "") + (fino > Date.now() ? " · ancora " + Math.ceil((fino - Date.now()) / 60000) + "′ automatico" : "") : ""}</span></div></div>`;
  }
  const ora2 = ts => { const d = new Date(ts); return hhmm(d.getHours() * 60 + d.getMinutes()); };
  function mappaHtml(lista, centro) {
    if (!centro || !lista.length) return "";
    const R0 = Math.max(150, ...lista.map(x => x.d || 0)) * 1.15, S = 160 / R0, k = Math.cos(centro[0] * Math.PI / 180);
    const xy = f => { const la = f[2] / 1e5, lo = f[3] / 1e5; return [170 + (lo - centro[1]) * 111320 * k * S, 170 - (la - centro[0]) * 110540 * S]; };
    let vie = ""; const st = VIC.strade;
    if (st) { const cx = (centro[1] - st.o[1]) * st.kx, cy = (centro[0] - st.o[0]) * st.ky, Rm = 165 / S;
      vie = st.T.filter(t => t.bb[2] >= cx - Rm && t.bb[0] <= cx + Rm && t.bb[3] >= cy - Rm && t.bb[1] <= cy + Rm).map(t => { let p = ""; for (let i = 0; i < t.P.length; i += 2) p += (i ? "L" : "M") + (170 + (t.P[i] - cx) * S).toFixed(1) + " " + (170 - (t.P[i + 1] - cy) * S).toFixed(1); return p; }).join(""); }
    return `<svg class="vc-mappa" viewBox="0 0 340 340" role="img" aria-label="Mappa delle fermate vicine"><defs><clipPath id="vcTondo"><circle cx="170" cy="170" r="162"/></clipPath></defs>${vie ? `<path d="${vie}" clip-path="url(#vcTondo)" fill="none" stroke="var(--fm-mut,#888)" stroke-opacity=".5" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>` : ""}<circle cx="170" cy="170" r="160" fill="none" stroke="var(--fm-line,#ccc)" stroke-dasharray="4 4"/><circle cx="170" cy="170" r="80" fill="none" stroke="var(--fm-line,#ccc)" stroke-dasharray="2 4"/>
      <text x="172" y="${170 - 82}" font-size="10" fill="var(--fm-mut,#888)">${metri(R0 / 2)}</text>${lista.map(x => { const [X, Y] = xy(x.f); return `<g data-mappa="${esc(x.f[0])}" style="cursor:pointer"><circle cx="${X.toFixed(1)}" cy="${Y.toFixed(1)}" r="11" fill="var(--a)"/><text x="${X.toFixed(1)}" y="${(Y + 3.5).toFixed(1)}" font-size="8.5" text-anchor="middle" fill="#fff" font-weight="700">${esc(String(x.f[0]).slice(0, 4))}</text></g>`; }).join("")}
      <circle cx="170" cy="170" r="7" fill="#0a84ff" stroke="#fff" stroke-width="2.5"/></svg><p class="mut" style="font-size:12px;text-align:center;margin:2px 0 8px">Tu sei al centro (punto blu)${st ? "; in grigio le vie dove passano bus e tram" : VIC.opz.strade && !VIC.stradeKo ? "; carico le vie…" : ""}. Tocca una fermata.</p>`;
  }
  function listaFermate() {
    const d = VIC.dati, imp = vImp();
    if (VIC.cercaApri && VIC.cerca.trim()) { const q = VIC.cerca.trim().toUpperCase(); /* prima il numero o il nome esatto, poi i nomi che cominciano così, poi le più vicine: la fermata giusta non finisce in fondo né fuori dalle prime 30 */
      const voto = f => { const n = f[1].toUpperCase(); return f[0] === q || n === q ? 0 : n.startsWith(q + " ") || f[0].startsWith(q) ? 1 : n.startsWith(q) ? 2 : new RegExp("(^|[^A-Z0-9])" + q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "([^A-Z0-9]|$)").test(n) ? 3 : 4; },
        lontano = f => VIC.pos ? distanza(VIC.pos, [f[2] / 1e5, f[3] / 1e5]) : 0, ordina = L => L.map(f => [voto(f), lontano(f), f]).sort((x, y) => x[0] - y[0] || x[1] - y[1]).map(x => x[2]);
      let ris = ordina(d.fermate.filter(f => f[0] === q || f[0].startsWith(q) || f[1].toUpperCase().includes(q))).slice(0, 30);
      /* per vie e corsi (FM.vie): «corso Francia», «via Nizza 230» → le fermate lungo la via, in ordine; con il numero, davanti quelle col numero più vicino */
      const A = window.FM && FM.vie && Array.isArray(d.vie) ? FM.vie : null, Q = A ? A.leggi(VIC.cerca) : null, vv = A ? A.cerca(d, VIC.cerca, 3) : []; VIC.vie = vv;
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
      ${VIC.cercaApri ? `<input id="vcQ" placeholder="Numero, nome della fermata, via o corso" value="${esc(VIC.cerca)}" autocomplete="off" style="margin-bottom:8px">` : ""}
      <div class="vc-adesso">${VIC.dalle ? `<input type="time" id="vcDalle" value="${esc(VIC.dalle)}" aria-label="Dalle"><button data-a="oraadesso">🕐 Adesso</button>` : `<button data-a="adesso" aria-label="Scegli un orario più avanti">🕐 Più tardi</button>`}${VIC.modo === "vicine" && !VIC.cercaApri && VIC.pos ? `<button class="vc-pos" data-a="trova" aria-label="Rileva di nuovo la posizione">📍 ${ora2(VIC.posTs)} · ${metri(vImp().raggio)} ↻</button>` : ""}</div>
      ${VIC.modo === "vicine" && !VIC.cercaApri && !VIC.pos ? `<button class="w" data-a="trova">📍 Trova le fermate vicine</button><p class="mut vc-n">${VIC.posErr ? esc(VIC.posErr) : "La posizione resta solo su questo telefono: serve per calcolare le distanze."}</p>` : ""}
      ${VIC.mappa ? mappaHtml(lista.filter(x => x.d != null), VIC.pos) || `<p class="mut vc-n">La mappa ha bisogno della posizione.</p>` : ""}
      ${VIC.cercaApri && VIC.cerca.trim() && (VIC.vie || []).length ? `<p class="vc-via">🛣️ ${VIC.vie.map(x => `<b>${esc(x.via.n)}</b>${x.via.com ? " (" + esc(x.via.com) + ")" : ""}`).join(" · ")}<span>le fermate lungo la via, in ordine${VIC.vie[0].civ ? "; davanti quelle col numero più vicino al " + VIC.vie[0].civ + ", dove GTT lo indica" : ""}</span></p>` : ""}
      ${lista.length ? lista.map(x => cartaFermata(x.f, x.d)).join("") : VIC.modo === "preferiti" && !VIC.cercaApri ? `<p class="mut vc-n">Nessuna fermata preferita: tocca ☆ su una fermata.</p>` : VIC.cercaApri && VIC.cerca.trim() ? `<p class="mut vc-n">Nessuna fermata e nessuna via trovata. Prova con il nome scritto sulla palina o con la via accanto.</p>` : VIC.pos ? `<p class="mut vc-n">Nessuna fermata entro ${metri(vImp().raggio)}: allarga il raggio in Gestione.</p>` : ""}`;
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
    if (!dir) return `<button class="back" data-a="linee">‹ Linee</button><p class="mut">Percorso non disponibile per la linea ${esc(l[0])}.</p>`;
    const seq = dir[1], iS = Math.max(0, seq.findIndex(s => s[0] === VIC.sal)), voglio = VIC.dis || vArrivi()[nl(l[0]) + "|" + seq[iS][0]] || "", iD = seq.findIndex((s, k) => k > iS && s[0] === voglio), fine = iD > iS ? iD : seq.length - 1;
    const nome = c => (d.perCod[c] || [c, c])[1], tratto = seq.slice(iS, fine + 1), a = VIC.arr[seq[iS][0]];
    const ora = adessoM(), riga = a && !a.err ? a.righe.find(r => nl(r.lin) === nl(l[0]) && (!r.dir || !dir[0] || r.dir.toUpperCase().includes(dir[0].toUpperCase().split(",")[0]))) || a.righe.find(r => nl(r.lin) === nl(l[0])) : null;
    const dep = riga && riga.t.find(x => x.m >= ora - 1) ? riga.t.find(x => x.m >= ora - 1).m : null;
    return `<button class="back" data-a="linee">‹ Linee</button><h3 style="margin:4px 0">${ICO[l[1]] || ""} Linea ${esc(l[0])} <span class="mut" style="font-weight:400;font-size:14px">${esc(l[2])}</span></h3>
      <div class="vc-seg" style="margin:8px 0">${dirs.map((x, k) => `<button data-dir="${k}" class="${k === VIC.dir ? "on" : ""}">verso ${esc(x[0] || nome(x[1][x[1].length - 1][0]))}</button>`).join("")}</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px"><label class="mut" style="font-size:13px">Salgo a<select id="vcSal">${seq.map((s, k) => k < seq.length - 1 ? `<option value="${esc(s[0])}" ${k === iS ? "selected" : ""}>${esc(nome(s[0]))}</option>` : "").join("")}</select></label>
        <label class="mut" style="font-size:13px">Scendo a<select id="vcDis">${seq.map((s, k) => k > iS ? `<option value="${esc(s[0])}" ${k === fine ? "selected" : ""}>${esc(nome(s[0]))} · ${Math.round(s[1] - seq[iS][1])}′</option>` : "").join("")}</select></label></div>
      <div class="vc-f" style="margin:8px 0"><button class="mini ${a ? "alt" : ""}" data-agg="${esc(seq[iS][0])}">🔄 Aggiorna orario a ${esc(nome(seq[iS][0]))}</button><span class="mut">${a && !a.err ? "aggiornato " + ora2(a.ts) : a && a.err ? esc(a.err) : ""}</span></div>
      <div class="card">${viaggioHtml({ ico: ICO[l[1]] || "🚌", nomi: tratto.map(s => nome(s[0])), off: tratto.map(s => Math.max(0, s[1] - seq[iS][1])), dep, verso: "verso " + (dir[0] || nome(seq[seq.length - 1][0])) })}${dep == null ? `<p class="mut" style="font-size:12px;margin:0">${a ? "Nessun passaggio di questa linea nelle prossime ore." : "Con «Aggiorna orario» compaiono partenza, arrivo e il mezzo che si muove."}</p>` : ""}</div>
      <p class="mut" style="font-size:12px">Minuti tra le fermate dall'orario GTT (corsa più completa della linea).</p>`;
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
    return `<div class="card"><h3>Fermate vicine</h3><p class="q" style="margin:8px 0 6px">Raggio</p><div class="vc-seg">${[300, 500, 800, 1200].map(r => `<button data-raggio="${r}" class="${imp.raggio === r ? "on" : ""}">${metri(r)}</button>`).join("")}</div>
      <p class="q" style="margin:10px 0 6px">Quante fermate</p><div class="vc-seg">${[5, 8, 12].map(n => `<button data-nf="${n}" class="${imp.n === n ? "on" : ""}">${n}</button>`).join("")}</div></div>
      <div class="card"><h3>Preferiti</h3><p>${vPref().length === 1 ? "1 fermata salvata" : vPref().length + " fermate salvate"}.</p>${vPref().length ? `<button class="w alt" data-a="svuota">Svuota i preferiti</button>` : ""}
        ${Object.keys(vArrivi()).length ? `<p style="margin-top:10px">${Object.keys(vArrivi()).length} fermate dove scendi, scelte in Linee.</p><button class="w alt" data-a="arrivi">Dimentica dove scendo</button>` : ""}</div>
      <div class="card"><h3>Posizione</h3><p>${VIC.pos ? "Ultima rilevata alle " + ora2(VIC.posTs) + ": resta solo in memoria su questo telefono, non viene salvata né inviata." : "Nessuna posizione in memoria."}</p>${VIC.pos ? `<button class="w alt" data-a="dimentica">Dimentica la posizione</button>` : ""}</div>
      <div class="card"><h3>Dati</h3><p>${d ? `${d.fermate.length} fermate e ${d.linee.length} linee · aggiornati il ${esc(d.v || "")}` : "Elenco non caricato."}</p><p class="mut" style="font-size:13px">Dati: <a href="https://www.gtt.to.it" style="color:var(--a)">GTT S.p.A. – Gruppo Torinese Trasporti</a> (GTFS), aggiornati ogni settimana. Orari in tempo reale dal sito GTT, ripiego GPA.</p></div>`;
  }
  /* ---------- riquadro di Oggi: le due fermate di bus e tram più vicine e la metro più vicina (entro 2 km); orari a richiesta ---------- */
  const isMetro = f => lineeDi(f).some(l => l[1] === "metro");
  const dirBreve = s => "→ " + String(s).replace(/^METRO\s*/i, "").toLowerCase().replace(/(^|\s)\S/g, c => c.toUpperCase());
  function vicineOggi() {
    const tutte = VIC.dati.fermate.map(f => ({ f, d: distanza(VIC.pos, [f[2] / 1e5, f[3] / 1e5]) })).sort((a, b) => a.d - b.d);
    const mt = tutte.find(x => isMetro(x.f) && x.d <= 2000); return tutte.filter(x => !isMetro(x.f)).slice(0, 2).concat(mt ? [mt] : []);
  }
  function sezOggi() {
    if (!VIC.pos) return `<div class="vc-oggi"><div class="vc-oh"><b>📍 Fermate vicine</b></div><button class="w" data-a="trova">📍 Trova bus, tram e metro qui vicino</button><p class="mut vc-n" style="margin-bottom:0">${VIC.posErr ? esc(VIC.posErr) : "La posizione resta solo su questo telefono."}</p></div>`;
    const righe = vicineOggi(), ora = adessoM();
    const riga = x => { const a = VIC.arr[x.f[0]], m = isMetro(x.f);
      const t = a && !a.err ? a.righe.filter(r => r.t[0]).slice(0, 3).map(r => `<span><b>${esc(nl(r.lin) === "M1" ? (r.dir ? dirBreve(r.dir) : "M1") : r.lin)}</b> ${Math.max(0, Math.round(r.t[0].m - ora)) || "ora"}${Math.round(r.t[0].m - ora) > 0 ? "′" : ""}</span>`).join("") || `<span class="mut">nessun passaggio nelle prossime ore</span>` : a && a.err ? `<span class="mut">${esc(a.err)}</span>` : "";
      return `<button type="button" class="vc-or" data-apri="${esc(x.f[0])}" data-metro="${m ? "1" : ""}"><span class="vc-cod">${m ? "Ⓜ️" : esc(x.f[0])}</span><span class="vc-ot"><b>${esc(x.f[1])}</b><small>${metri(x.d)} · ${lineeDi(x.f).map(l => esc(l[0])).slice(0, 7).join(" · ")}</small>${t ? `<span class="vc-otm">${t}</span>` : ""}</span><i>›</i></button>`; };
    return `<div class="vc-oggi"><div class="vc-oh"><b>📍 Fermate vicine</b><button class="vc-pos" data-a="trova" aria-label="Rileva di nuovo la posizione">📍 ${ora2(VIC.posTs)} ↻</button></div>${righe.map(riga).join("") || `<p class="mut vc-n">Nessuna fermata qui vicino.</p>`}
      ${righe.length ? `<button class="mini ${righe.some(x => VIC.arr[x.f[0]]) ? "alt" : ""}" data-aggtutte="${righe.map(x => esc(x.f[0])).join(",")}">🔄 Aggiorna orario</button>` : ""}</div>`;
  }
  /* se la posizione è già permessa, Oggi la rileva da solo (senza chiedere); altrimenti c'è il tasto */
  function posizioneSePermessa() {
    if (VIC.posAuto > Date.now() - 5 * 60000 || (VIC.pos && VIC.posTs > Date.now() - 5 * 60000)) return; VIC.posAuto = Date.now();
    try { navigator.permissions.query({ name: "geolocation" }).then(r => { if (r.state === "granted") posizione().then(rendiTutto).catch(() => {}); }).catch(() => {}); } catch (e) {}
  }

  /* ---------- pagine: ogni sezione è una pagina di Muoviti (le linguette sono quelle di Muoviti) ---------- */
  const SEZ = [["fermate", "📍", "Fermate vicine"], ["linee", "🚌", "Linee"], ["agenzie", "🏢", "Agenzie"], ["gestione", "⚙️", "Gestione"]];
  const CORPO = { fermate: () => sezFermate(), linee: () => sezLinee(), agenzie: () => sezAgenzie(), gestione: () => sezGestione(), oggi: () => sezOggi() };
  const vivo = sez => { const el = VIC.els[sez]; return el && el.isConnected ? el : null; };
  function rendi(sez) {
    const el = vivo(sez); if (!el) return;
    if (!VIC.dati && sez !== "agenzie") {
      el.innerHTML = `<p class="mut vc-n">Carico l'elenco delle fermate…</p>`;
      vDati().then(rendiTutto).catch(x => { const e2 = vivo(sez); if (e2) e2.innerHTML = `<div class="card"><p>${esc(x.message)}.</p><p class="mut">Si prepara ogni settimana dai dati GTT. Intanto funziona Agenzie.</p></div>`; });
      return;
    }
    if (sez === "oggi") posizioneSePermessa();
    el.innerHTML = CORPO[sez]();
    const q = el.querySelector("#vcQ"), lq = el.querySelector("#vcLq");
    legaCerca(el, sez);
    if (VIC.cercaApri && q && !q.value) q.focus({ preventScroll: true });
    if (sez === "fermate" && VIC.mappa && VIC.pos && !VIC.strade && !VIC.stradeKo && !VIC.stradeIn && VIC.opz.strade) vStrade().then(() => rendi("fermate")).catch(() => { VIC.stradeKo = true; rendi("fermate"); });
  }
  /* la ricerca: a ogni lettera si rifà la pagina intorno alla casella, ma la casella resta la stessa (su iPhone ricrearla chiude la tastiera) */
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
      legaCerca(e, sez); }; }); }
  function rendiTutto() { Object.keys(VIC.els).forEach(rendi); }
  /* una sezione nel suo elemento; opz: { dati, strade, avvisi | avvisiUrl, vai(sez) per passare a un'altra pagina, apri("fermate" | "metro") dal riquadro di Oggi } */
  function pagina(sez, el, opz) {
    if (!CORPO[sez] || !el) return; stile(); el.classList.add("fm"); if (opz) VIC.opz = Object.assign({}, VIC.opz, opz); VIC.els[sez] = el; rendi(sez);
  }
  const vai = sez => { if (typeof VIC.opz.vai === "function") try { VIC.opz.vai(sez); } catch (e) {} };
  async function vAggiorna(codici) {
    /* con gli orari anche gli avvisi GTT (scioperi, interruzioni): al massimo una richiesta ogni 10 minuti, la regola è in avvisi.js */
    if (window.FM_AVVISI) FM_AVVISI.aggiorna(true).then(() => rendiTutto()).catch(() => {});
    codici = [...new Set(codici)].slice(0, 6); codici.forEach(c => { VIC.auto[c] = Date.now() + 10 * 60000; });
    await Promise.all(codici.map(arriviDi)); rendiTutto();
  }
  setInterval(() => { if (document.hidden || !Object.keys(VIC.els).some(vivo)) return; const a = document.activeElement; if (a && /INPUT|SELECT/.test(a.tagName) && Object.values(VIC.els).some(el => el.contains(a))) return;
    const att = Object.keys(VIC.auto).filter(c => VIC.auto[c] > Date.now()); if (att.length) vAggiorna(att).catch(() => {}); }, 60000);
  const sezDi = t => Object.keys(VIC.els).find(k => vivo(k) && VIC.els[k].contains(t));
  document.addEventListener("click", async e => {
    const t = e.target, sez = sezDi(t); if (!sez) return;
    const b = x => t.closest(x); let n;
    if ((n = b("[data-modo]"))) { VIC.modo = n.dataset.modo; VIC.cercaApri = false; VIC.cerca = ""; rendi(sez); return; }
    if ((n = b("[data-star]"))) { const p = vPref(), c = n.dataset.star; jset(K("preferite"), p.includes(c) ? p.filter(x => x !== c) : p.concat([c])); rendiTutto(); return; }
    if ((n = b("[data-avv]"))) { VIC.avvAperti[n.dataset.avv] = !VIC.avvAperti[n.dataset.avv]; rendi(sez); return; }
    if ((n = b("[data-agg]"))) { n.textContent = "Chiedo a GTT…"; n.disabled = true; await vAggiorna([n.dataset.agg]); return; }
    if ((n = b("[data-aggtutte]"))) { n.textContent = "Chiedo a GTT…"; n.disabled = true; await vAggiorna(n.dataset.aggtutte.split(",")); return; }
    if ((n = b("[data-apri]"))) { const cod = n.dataset.apri;
      if (n.dataset.metro) { const st = OGG(jget(K("metro"), {})); st.da = cod; if (!st.a || st.a === cod) st.a = cod === "8224" ? "8221" : "8224"; st.sel = null; jset(K("metro"), st); }
      else { VIC.sel = cod; VIC.modo = "vicine"; VIC.cercaApri = false; VIC.cerca = ""; rendi("fermate"); }
      if (typeof VIC.opz.apri === "function") try { VIC.opz.apri(n.dataset.metro ? "metro" : "fermate", cod); } catch (x) {}
      if (!n.dataset.metro) setTimeout(() => { const e2 = vivo("fermate"), c = e2 && e2.querySelector(".vc-card.sel"); if (c) c.scrollIntoView({ block: "center" }); }, 450); return; }
    if ((n = b("[data-mappa]"))) { VIC.sel = n.dataset.mappa; rendi(sez); const c = vivo(sez) && vivo(sez).querySelector(`.vc-card[data-cod="${CSS.escape(VIC.sel)}"]`); if (c) c.scrollIntoView({ behavior: "smooth", block: "center" }); return; }
    if ((n = b("[data-linea]"))) { VIC.linea = +n.dataset.linea; VIC.dir = 0; VIC.sal = ""; VIC.dis = ""; VIC.cercaL = ""; rendi(sez); window.scrollTo(0, 0); return; }
    if ((n = b("[data-dir]"))) { VIC.dir = +n.dataset.dir; VIC.sal = ""; VIC.dis = ""; rendi(sez); return; }
    if ((n = b(".vc-r[data-lin]"))) { const d = VIC.dati, i = d.linee.findIndex(l => nl(l[0]) === nl(n.dataset.lin)); if (i < 0) return;
      const cod = n.dataset.cod, k = Math.max(0, dirInfo(n.dataset.lin, cod, n.dataset.gdir || "", null).k);
      VIC.linea = i; VIC.dir = k; VIC.sal = cod; VIC.dis = ""; if (vivo("linee")) VIC.cercaL = ""; rendi("linee"); vai("linee"); return; }
    if ((n = b("[data-raggio]"))) { jset(K("vicino-imp"), Object.assign(vImp(), { raggio: +n.dataset.raggio })); rendiTutto(); return; }
    if ((n = b("[data-nf]"))) { jset(K("vicino-imp"), Object.assign(vImp(), { n: +n.dataset.nf })); rendiTutto(); return; }
    if (!(n = b("[data-a]"))) return;
    const a = n.dataset.a;
    if (a === "trova") { n.textContent = "Cerco la posizione…"; try { await posizione(); VIC.modo = "vicine"; } catch (x) { VIC.posErr = x.message; } rendiTutto(); }
    if (a === "mappa") { VIC.mappa = !VIC.mappa; rendi(sez); }
    if (a === "cerca") { VIC.cercaApri = !VIC.cercaApri; VIC.cerca = ""; rendi(sez); }
    if (a === "adesso") { if (!VIC.dalle) { const d = new Date(Date.now() + 30 * 60000); VIC.dalle = hhmm(d.getHours() * 60 + d.getMinutes()); } rendi(sez); }
    if (a === "oraadesso") { VIC.dalle = ""; rendi(sez); }
    if (a === "linee") { VIC.linea = null; VIC.cercaL = ""; rendi(sez); }
    if (a === "svuota") { if (confirm("Svuotare le fermate preferite?")) { jset(K("preferite"), []); rendiTutto(); } }
    if (a === "arrivi") { jset(K("vicino-arrivi"), {}); rendiTutto(); }
    if (a === "dimentica") { VIC.pos = null; VIC.posTs = 0; VIC.auto = {}; rendiTutto(); } /* anche l'aggiornamento automatico delle fermate vicine si ferma */
  });
  document.addEventListener("change", e => { const t = e.target, sez = sezDi(t); if (!sez) return;
    if (t.id === "vcDalle") { VIC.dalle = t.value || ""; rendi(sez); }
    if (t.id === "vcSal") { VIC.sal = t.value; VIC.dis = ""; rendi(sez); }
    if (t.id === "vcDis") { VIC.dis = t.value; try { const d = VIC.dati, l = d.linee[VIC.linea], dirs = (d.percorsi || {})[String(VIC.linea)] || [], dir = dirs[VIC.dir] || dirs[0], seq = dir[1], sal = seq[Math.max(0, seq.findIndex(x => x[0] === VIC.sal))][0]; salvaArrivo(l[0], sal, t.value); } catch (x) {} rendiTutto(); }
  });
  /* trascina in basso sulla pagina «sez»: Fermate vicine → di nuovo la posizione e gli orari delle fermate mostrate (al massimo 6); Linee → l'orario della salita */
  async function aggiorna(sez) {
    sez = sez || "fermate";
    if (sez === "linee") { if (VIC.linea == null) return rendi(sez); const dirs = ((VIC.dati || {}).percorsi || {})[String(VIC.linea)] || [], dir = dirs[VIC.dir] || dirs[0]; if (dir) { const seq = dir[1], iS = Math.max(0, seq.findIndex(s => s[0] === VIC.sal)); await vAggiorna([seq[iS][0]]); } return; }
    if (sez !== "fermate") return rendi(sez);
    if (VIC.modo === "vicine" && !VIC.cercaApri) { try { await posizione(); } catch (x) { VIC.posErr = x.message; } }
    let cod = []; try { cod = VIC.dati ? listaFermate().map(x => x.f[0]) : []; } catch (e) {}
    if (cod.length) await vAggiorna(cod).catch(() => {}); else rendiTutto(); }
  window.VICINO = { pagina, aggiorna, SEZ, oggiCodici: () => VIC.pos && VIC.dati ? vicineOggi().map(x => x.f[0]) : [] };
})();
