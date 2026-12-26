/* Scheda «Novità» (25/12/2026), uguale per tutte le sezioni che la chiedono: data, titolo e fonte ufficiale di ogni notizia.
   Non è un ampliamento da accendere (nel catalogo è «nascosto»): lo caricano gli altri moduli con FM.caricaModuli(["novita"]).
   Legge muoviti/novita.json dal proprio sito, preparato più volte al giorno da sorgenti/novita/novita.py. Sul telefono resta l'ultima copia (fm-novita-v1). Nessun dato personale. */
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
  /* chi = sezione; nota = una riga fissa del modulo, facoltativa */
  function carta(chi, nota) { stile(); const esc = t => FM.esc(String(t)), V = M && M.voci[chi] ? M.voci[chi].filter(buona) : [], riga = v => { const n = fa(v.d); return `<div class="nv-v"><small>${n >= 0 && n <= 7 ? "<b>Nuova</b> · " : ""}${giorno(v.d)}</small><br><b>${esc(v.t.slice(0, 220))}</b>${v.x ? `<p>${esc(String(v.x).slice(0, 520))}</p>` : ""}<a target="_blank" rel="noopener" href="${esc(v.u)}">Fonte: ${esc(v.f.slice(0, 40))} ›</a></div>`; };
    const mute = (M && M.mute && Array.isArray(M.mute[chi]) ? M.mute[chi] : []).filter(m => m && typeof m.f === "string" && /^https:\/\//.test(m.u)).slice(0, 6)
      .map(m => `<div class="nv-v nv-m"><p>⚠️ <b>${esc(m.f.slice(0, 40))}</b>: ${/^\d{4}-\d\d-\d\d$/.test(m.da) ? "ultima lettura riuscita il " + giorno(m.da) : "non ancora letta"}. Qui possono mancare avvisi recenti.</p><a target="_blank" rel="noopener" href="${esc(m.u)}">Guarda sul sito ›</a></div>`).join("");
    const vecchia = M && fa(M.letto) > 2;
    return `<div class="card" id="nv-${chi}"><h3>🔔 Novità</h3>${nota ? `<p class="mut">${nota}</p>` : ""}${err ? `<p class="mut" role="status">⚠️ Non riesco a leggere le novità: forse manca la rete.${M ? " Queste sono le ultime lette." : ""}</p>` : !M ? `<p class="mut">Carico le novità…</p>` : ""}${mute}${V.slice(0, 3).map(riga).join("")}${M && !V.length ? `<p class="mut">Nessuna novità negli ultimi mesi.</p>` : ""}
      ${V.length > 3 ? `<details data-k="nv-${chi}"><summary>Altre novità (${V.length - 3})</summary>${V.slice(3).map(riga).join("")}</details>` : ""}${M ? `<p class="mut">${vecchia ? "⚠️ " : ""}Fonti controllate il ${giorno(M.letto)}${vecchia ? ": il controllo automatico è fermo, guarda i siti ufficiali" : ". Il controllo è automatico, ogni giorno"}.</p>` : ""}</div>`; }
  FM.registra({ id: ID, nome: "Novità", icona: "🔔", pagina() {}, usa: { aggiorna, carta } });
})();
