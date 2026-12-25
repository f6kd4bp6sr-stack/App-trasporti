/* Ampliamento «I miei viaggi» (sezione 🗓️ Per me, 25/12/2026): andata e ritorno scelti dalla persona, il prossimo mezzo, come continuare dentro Torino.
   Spento per tutti: lo accende Regia. Nel codice non c'è scritto a chi serve.
   Orari, bus a chiamata e link sono quelli del modulo «Caluso», caricato qui e mostrato sotto: una sola implementazione. Dentro Torino si usa la pagina «Percorso».
   I tragitti scelti restano su questo telefono (fm-viaggi-v1): non si sincronizzano e in Regia non compaiono. */
(function () {
  const ID = "viaggi", MEM = "fm-viaggi-v1", LUOGHI = { torino: "Torino", chivasso: "Chivasso", ivrea: "Ivrea" };
  const TRAG = Object.keys(LUOGHI).flatMap(d => [["da", d, "Da Caluso a " + LUOGHI[d]], ["a", d, "Da " + LUOGHI[d] + " a Caluso"]]);
  const valido = v => v && TRAG.some(t => t[0] === v.verso && t[1] === v.dove) && /^(\d\d:\d\d)?$/.test(v.ore);
  let M = { scelto: "andata", andata: { verso: "da", dove: "torino", ore: "" }, ritorno: { verso: "a", dove: "torino", ore: "" } };
  try { const v = JSON.parse(localStorage.getItem(MEM) || "null") || {}; ["andata", "ritorno"].forEach(k => { if (valido(v[k])) M[k] = { verso: v[k].verso, dove: v[k].dove, ore: v[k].ore }; }); if (v.scelto === "ritorno") M.scelto = "ritorno"; } catch (e) {}
  const salva = () => { try { localStorage.setItem(MEM, JSON.stringify(M)); } catch (e) {} };
  const cal = () => FM.moduli.caluso, pronto = FM.caricaModuli(["caluso"]).then(() => !!cal(), () => false);
  const nome = v => TRAG.find(t => t[0] === v.verso && t[1] === v.dove)[2];
  /* le prossime corse di un tragitto: da adesso (e non prima dell'ora scelta), cercando fino a una settimana avanti */
  function prossime(v, quante) { const c = cal(); if (!c) return []; const U = c.usa, dopo = v.ore ? +v.ore.slice(0, 2) * 60 + +v.ore.slice(3) : 0;
    for (let n = 0; n < 8; n++) { const g = U.piu(U.oggi(), n), x = U.corse(g, v.verso, v.dove).filter(y => y.p >= Math.max(dopo, n ? 0 : U.adesso())); if (x.length) return x.slice(0, quante).map(y => Object.assign({ g, n }, y)); } return []; }
  const giorno = x => x.n === 0 ? "oggi" : x.n === 1 ? "domani" : cal().usa.lungo(x.g);
  function stile() { if (document.getElementById("vgStile")) return; const st = document.createElement("style"); st.id = "vgStile"; st.textContent = `
.vg-p{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:4px 10px;margin:14px 0 6px;color:var(--fm-ink,#1c1c1e)}.vg-p b{font-size:34px;line-height:1.1;font-weight:800;font-variant-numeric:tabular-nums}.vg-p span{font-size:14px;overflow-wrap:anywhere}.vg-p>div:last-child{text-align:right}.vg-p>i{font-style:normal;font-size:24px}
.vg-tra{font-size:17px;font-weight:700;margin:0 0 4px;color:var(--fm-ink,#1c1c1e)}
.fm .vg-camb{margin:10px 0 0}.vg-camb label{display:block;font-size:14px;font-weight:600;margin:10px 0 4px}.fm .vg-camb select,.fm .vg-camb input{width:100%;min-height:46px;font-size:16px}
.fm .vg-to{display:block;width:100%;min-height:52px;margin:8px 0 0;text-align:left}.vg-to small{display:block;font-weight:500}`; document.head.appendChild(st); }
  let radice = null, timer = 0, aperto = false;
  function testa() { const el = radice && radice.querySelector("#vgTesta"); if (!el || !cal()) return; const esc = FM.esc, U = cal().usa, v = M[M.scelto], X = prossime(v, 3), x = X[0], altro = M.scelto === "andata" ? "ritorno" : "andata";
    const cb = x && x.cambio && x.altro !== "diretto" ? ` · cambio a Chivasso (${x.cambio[1] - x.cambio[0]} min)` : "";
    const corsa = x ? `<div class="vg-p"><div><b>${U.ore(x.p)}</b><br><span>${esc(x.da)}</span></div><i aria-hidden="true">→</i><div><b>${U.ore(x.a)}</b><br><span>${esc(x.al)}</span></div></div><p class="vg-tra" role="status">${x.n ? giorno(x) : U.tra(x.p - U.adesso())}</p><p class="mut">${x.t === "treno" ? "🚆 Regionale " + esc(x.num) : "🚌 GTT " + esc(x.num)}${cb}${X[1] ? "<br>Poi " + X.slice(1).map(y => U.ore(y.p)).join(" e ") : ""}</p>`
      : `<p class="mut">Nei prossimi giorni non trovo corse per questo tragitto${v.ore ? " dopo le " + v.ore : ""}.</p>`;
    /* dentro Torino: all'andata si riparte dalla stazione all'ora di arrivo; al ritorno la stazione è la meta */
    let to = ""; if (x && v.dove === "torino" && typeof window.FM_PERCORSO === "function") { const st = (v.verso === "da" ? x.poi : x.prima) || [];
      if (st.length) to = `<div class="card" id="vgTorino"><h3>🚋 Dentro Torino</h3><p class="mut">${v.verso === "da" ? "Arrivo in stazione: come continuo con tram, bus e metro." : `Come arrivo in stazione${x.n ? "" : ", partendo adesso,"} con tram, bus e metro.`}</p>${st.map(f => { const n = f[0].replace("Torino ", ""); return `<button type="button" class="alt vg-to" data-to="${esc(n)}" data-ore="${v.verso === "da" ? U.ore(f[1]) : ""}">${v.verso === "da" ? "Da " : "Verso "}${esc(n)}<small>${v.verso === "da" ? "arrivi alle " : "il treno parte alle "}${U.ore(f[1])}</small></button>`; }).join("")}</div>`; }
    const html = `<div class="card" id="vgCarta"><div class="cl-seg" role="group" aria-label="Quale viaggio">${["andata", "ritorno"].map(k => `<button type="button" data-v="${k}" class="${k === M.scelto ? "on" : ""}" aria-pressed="${k === M.scelto}">${k === "andata" ? "Andata" : "Ritorno"}</button>`).join("")}</div><h3>${nome(v)}${v.ore ? ", dalle " + v.ore : ""}</h3>${corsa}
      <button type="button" class="w alt" data-camb aria-expanded="${aperto}">${aperto ? "Fatto" : "Cambia questo tragitto"}</button>${aperto ? `<div class="vg-camb"><label for="vgTrag">Tragitto</label><select id="vgTrag">${TRAG.map((t, i) => `<option value="${i}"${t[0] === v.verso && t[1] === v.dove ? " selected" : ""}>${t[2]}</option>`).join("")}</select><label for="vgOre">Non prima delle (facoltativo)</label><input type="time" id="vgOre" value="${v.ore}">${v.ore ? `<button type="button" class="w alt" data-ore0>A qualsiasi ora</button>` : ""}<p class="mut">La scelta resta su questo telefono.</p></div>` : ""}</div>${to}`;
    if (el.contains(document.activeElement) && /SELECT|INPUT/.test(document.activeElement.tagName)) return; /* si sta scegliendo: non si ridisegna sotto le dita */
    if (el.dataset.h !== html) { el.dataset.h = html; el.innerHTML = html; } }
  function mostra(k) { if (k) M.scelto = k; salva(); if (cal()) cal().usa.cambia({ verso: M[M.scelto].verso, dove: M[M.scelto].dove }); testa(); }
  FM.registra({ id: ID, nome: "I miei viaggi", icona: "🧭",
    riassunto() { const x = prossime(M[M.scelto], 1)[0]; return x ? M.scelto + " " + (x.n ? giorno(x) + " " : "") + cal().usa.ore(x.p) + " → " + cal().usa.ore(x.a) : "andata e ritorno"; },
    aggiorna: forza => pronto.then(() => cal() && cal().aggiorna(forza)).then(testa), apertura() { pronto.then(() => cal() && cal().apertura()); },
    tasti() { const x = prossime(M[M.scelto], 1)[0], to = radice && radice.querySelector("#vgTorino"); return { lab: "I miei viaggi: tasti per il prossimo mezzo, andata e ritorno, Torino e il bus a chiamata", titolo: nome(M[M.scelto]),
      tes: [[x && x.t === "bus" ? "🚌" : "🚆", "prossimo", x ? cal().usa.ore(x.p) : "—", "su", "salta"], ["🔁", M.scelto === "andata" ? "ritorno" : "andata", "cambia", "inverti", "gira"], to ? ["🚋", "Torino", "continua", "torino", "scorre"] : ["📅", "domani", "orari", "domani", "batte"], ["📞", "Provibus", "a chiamata", "chiama", "dondola"]] }; },
    azione(a) { const vai = q => { const x = radice && radice.querySelector(q); if (x) x.scrollIntoView({ behavior: "smooth", block: "start" }); };
      if (a === "inverti") mostra(M.scelto === "andata" ? "ritorno" : "andata"); else if (a === "su") vai("#vgCarta"); else if (a === "torino") vai("#vgTorino"); else if (cal()) cal().azione(a); },
    prova: { prossime, memoria: () => M },
    pagina(el) { stile(); radice = el; aperto = false; clearInterval(timer); el.innerHTML = `<div id="vgTesta"><p class="mut" style="padding:8px 2px">Preparo gli orari…</p></div><div id="vgCaluso"></div>`;
      const mio = el.querySelector("#vgTesta"); /* se la pagina viene ridisegnata nell'attesa, vale solo l'ultima */
      pronto.then(() => { if (!mio.isConnected) return; if (!cal()) { mio.innerHTML = `<div class="card"><p>Gli orari non si sono caricati: forse manca la rete. Chiudi e riapri l'app.</p></div>`; return; }
        cal().pagina(el.querySelector("#vgCaluso")); mostra(); });
      el.onclick = e => { const b = e.target.closest("#vgTesta button"); if (!b) return; if (b.dataset.v) { aperto = false; mostra(b.dataset.v); } else if (b.hasAttribute("data-camb")) { aperto = !aperto; testa(); } else if (b.hasAttribute("data-ore0")) { M[M.scelto].ore = ""; mostra(); }
        else if (b.dataset.to) window.FM_PERCORSO(M[M.scelto].verso === "da" ? "da" : "a", b.dataset.to, b.dataset.ore); };
      el.onchange = e => { const v = M[M.scelto]; if (e.target.id === "vgTrag") { const t = TRAG[+e.target.value]; v.verso = t[0]; v.dove = t[1]; } else if (e.target.id === "vgOre") { if (!/^(\d\d:\d\d)?$/.test(e.target.value)) return; v.ore = e.target.value; } else return; e.target.blur(); mostra(); };
      timer = setInterval(() => { if (!el.isConnected || radice !== el) { clearInterval(timer); return; } if (!document.hidden) testa(); }, 20000); }
  });
})();
