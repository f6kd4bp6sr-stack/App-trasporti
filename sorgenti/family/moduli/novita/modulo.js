/* Scheda «Novità» (25/12/2026), uguale per tutte le sezioni che la chiedono: data, titolo e fonte ufficiale di ogni notizia.
   Non è un ampliamento da accendere (nel catalogo è «nascosto»): lo caricano gli altri moduli con FM.caricaModuli(["novita"]).
   Legge muoviti/novita.json dal proprio sito, preparato più volte al giorno da sorgenti/novita/novita.py. Sul telefono restano l'ultima copia (fm-novita-v1) e quali novità sono già state guardate (fm-novita-viste): le conta «In arrivo» in Oggi. Nessun dato personale. */
(function () {
  const ID = "novita", MEM = "fm-novita-v1", QUI = (() => { try { return String(document.currentScript.src || "").replace(/[^/]*$/, ""); } catch (e) { return ""; } })();
  const buona = v => v && typeof v.t === "string" && typeof v.f === "string" && typeof v.u === "string" && /^https:\/\//.test(v.u) && /^\d{4}-\d\d-\d\d$/.test(v.d);
  const buono = j => j && typeof j.letto === "string" && /^\d{4}-\d\d-\d\dT/.test(j.letto) && j.voci && typeof j.voci === "object" && Object.values(j.voci).every(Array.isArray);
  let M = null, letto = 0, err = false, attesa = null;
  try { const v = JSON.parse(localStorage.getItem(MEM) || "null"); if (buono(v)) M = v; } catch (e) {}
  function aggiorna(forza) { if (!forza && Date.now() - letto < 3 * 36e5) return Promise.resolve(); if (attesa) return attesa; const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 10000);
    return attesa = fetch(QUI + "../../muoviti/novita.json", { cache: "no-store", signal: ctl.signal }).then(r => { if (!r.ok) throw new Error("risposta " + r.status); return r.json(); })
      .then(j => { if (!buono(j)) throw new Error("file non valido"); M = { letto: j.letto, voci: j.voci, mute: j.mute && typeof j.mute === "object" ? j.mute : {} }; letto = Date.now(); err = false; try { localStorage.setItem(MEM, JSON.stringify(M)); } catch (e) {} })
      .catch(() => { err = true; if (forza) throw new Error("novità non aggiornate: forse manca la rete"); }).finally(() => { clearTimeout(t); attesa = null; }); }
  function stile() { if (document.getElementById("nvStile")) return; const st = document.createElement("style"); st.id = "nvStile"; st.textContent = `
.nv-v{border-top:1px solid var(--fm-line,#e3e3e8);padding:6px 0;font-size:15px;color:var(--fm-ink,#1c1c1e);overflow-wrap:anywhere}.nv-v small{color:var(--fm-mut,#5a5a60);font-size:13px}.nv-v small b{color:var(--fm-ink,#1c1c1e)}.nv-v p{margin:2px 0 0;font-size:14.5px}.fm .nv-v a{color:inherit;font-weight:700;display:block;width:fit-content;min-height:44px;margin:-8px 0;line-height:44px;text-decoration:underline;text-underline-offset:3px}`; document.head.appendChild(st); }
  const giorno = s => { const [a, m, g] = s.slice(0, 10).split("-"); return +g + " " + FM.MESI[m - 1].toLowerCase() + " " + a; }, fa = s => Math.round((new Date().setHours(12, 0, 0, 0) - new Date(s.slice(0, 10) + "T12:00:00")) / 864e5);
  /* le novità degli ultimi 7 giorni non ancora guardate qui. Sono guardate quando la prima «Nuova» arriva davvero sullo schermo, almeno la data e il titolo sopra la
     barra in basso; si ricordano solo quelle ancora recenti, così la memoria non cresce */
  const VISTE = "fm-novita-viste", recente = v => { const n = fa(v.d); return n >= 0 && n <= 7; }, recenti = chi => (M && M.voci[chi] || []).filter(v => buona(v) && recente(v)).map(v => v.d + "|" + v.t);
  const viste = () => { try { const v = JSON.parse(localStorage.getItem(VISTE) || "{}"); return v && typeof v === "object" ? v : {}; } catch (e) { return {}; } };
  const nuove = chi => { const g = viste()[chi]; return recenti(chi).filter(k => !(Array.isArray(g) && g.includes(k))).length; };
  let occhio = null;
  function guarda(chi) { const x = nuove(chi) && document.querySelector("#nv-" + chi + " [data-nuova]"); if (!x) return; if (occhio) occhio.disconnect();
    occhio = new IntersectionObserver(E => { if (!E.some(e => e.isIntersecting)) return; occhio.disconnect(); try { localStorage.setItem(VISTE, JSON.stringify(Object.assign(viste(), { [chi]: recenti(chi) }))); } catch (e) {} }, { rootMargin: "0px 0px -140px 0px" }); occhio.observe(x); }
  /* chi = sezione; nota = una riga fissa del modulo, facoltativa */
  function carta(chi, nota) { stile(); const esc = t => FM.esc(String(t)), V = M && M.voci[chi] ? M.voci[chi].filter(buona) : [], riga = v => { const n = recente(v); return `<div class="nv-v"${n ? " data-nuova" : ""}><small>${n ? "<b>Nuova</b> · " : ""}${giorno(v.d)}</small><br><b>${esc(v.t.slice(0, 220))}</b>${v.x ? `<p>${esc(String(v.x).slice(0, 520))}</p>` : ""}<a target="_blank" rel="noopener" href="${esc(v.u)}">Fonte: ${esc(v.f.slice(0, 40))} ›</a></div>`; };
    const mute = (M && M.mute && Array.isArray(M.mute[chi]) ? M.mute[chi] : []).filter(m => m && typeof m.f === "string" && /^https:\/\//.test(m.u)).slice(0, 6)
      .map(m => `<div class="nv-v nv-m"><p>⚠️ <b>${esc(m.f.slice(0, 40))}</b>: ${/^\d{4}-\d\d-\d\d$/.test(m.da) ? "ultima lettura riuscita il " + giorno(m.da) : "non ancora letta"}. Qui possono mancare avvisi recenti.</p><a target="_blank" rel="noopener" href="${esc(m.u)}">Guarda sul sito ›</a></div>`).join("");
    const Q = Math.max(3, V.filter(recente).length), vecchia = M && fa(M.letto) > 2; /* aperte tutte le «Nuove», almeno tre */ setTimeout(() => guarda(chi)); /* quando chi la chiede l'ha messa nella pagina */
    return `<div class="card" id="nv-${chi}"><h3>🔔 Novità</h3>${nota ? `<p class="mut">${nota}</p>` : ""}${err ? `<p class="mut" role="status">⚠️ Non riesco a leggere le novità: forse manca la rete.${M ? " Queste sono le ultime lette." : ""}</p>` : !M ? `<p class="mut">Carico le novità…</p>` : ""}${mute}${V.slice(0, Q).map(riga).join("")}${M && !V.length ? `<p class="mut">Nessuna novità negli ultimi mesi.</p>` : ""}
      ${V.length > Q ? `<details data-k="nv-${chi}"><summary>Altre novità (${V.length - Q})</summary>${V.slice(Q).map(riga).join("")}</details>` : ""}${M ? `<p class="mut">${vecchia ? "⚠️ " : ""}Fonti controllate il ${giorno(M.letto)}${vecchia ? ": il controllo automatico è fermo, guarda i siti ufficiali" : ". Il controllo è automatico, ogni giorno"}.</p>` : ""}</div>`; }
  FM.registra({ id: ID, nome: "Novità", icona: "🔔", pagina() {}, usa: { aggiorna, carta, nuove } });
})();
