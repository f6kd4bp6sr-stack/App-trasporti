/* Ampliamento «Note e promemoria» (sezione Noi due): bigliettini veloci, anche con una scadenza.
   Senza notifiche: le scadute e quelle di oggi stanno in cima, evidenziate. Spuntarle vale per tutti e due. */
(function () {
  const ID = "note";
  const mie = () => Object.assign({ voci: [], st: {} }, FM.datiModulo(ID));
  function tutte() {
    const amm = FM.partecipanti(ID), T = FM.datiModuloTutti(ID), v = [], st = {};
    for (const [chi, d] of Object.entries(T)) { if (!amm.includes(chi)) continue;
      (Array.isArray(d.voci) ? d.voci : []).filter(z => z && typeof z === "object").forEach(x => v.push(Object.assign({}, x, { chi })));
      Object.entries(d.st || {}).forEach(([k, s]) => { if (!s || typeof s !== "object") return; if (!st[k] || s.t > st[k].t) st[k] = s; }); }
    return v.map(x => Object.assign(x, { fatta: !!(st[x.id] && st[x.id].s) }));
  }
  const quando = s => { if (!s) return ""; const d = new Date(s); return d.toLocaleDateString("it-IT", { weekday: "short", day: "numeric", month: "short" }) + " " + d.toTimeString().slice(0, 5); };
  FM.registra({
    id: ID, nome: "Note e promemoria", icona: "📝",
    riassunto() { const fine = new Date(); fine.setHours(23, 59, 0, 0); const lim = new Date(fine.getTime() - fine.getTimezoneOffset() * 6e4).toISOString().slice(0, 16), n = tutte().filter(x => !x.fatta && x.q && x.q <= lim).length, aperte = tutte().filter(x => !x.fatta).length;
      return n ? n + (n === 1 ? " nota per oggi" : " note per oggi") : aperte ? aperte + " note aperte" : "nessuna nota"; },
    pagina(el) {
      const disegna = () => {
        const ora = new Date().toISOString().slice(0, 16), fine = new Date(); fine.setHours(23, 59, 0, 0); const fineOggi = new Date(fine.getTime() - fine.getTimezoneOffset() * 6e4).toISOString().slice(0, 16);
        const loc = d => new Date(new Date(d).getTime() - new Date(d).getTimezoneOffset() * 6e4).toISOString().slice(0, 16);
        const tv = tutte(), aperte = tv.filter(x => !x.fatta).sort((a, b) => (a.q || "9999") < (b.q || "9999") ? -1 : (a.q || "9999") > (b.q || "9999") ? 1 : b.t - a.t), fatte = tv.filter(x => x.fatta).sort((a, b) => b.t - a.t).slice(0, 10);
        const nowLoc = loc(Date.now());
        const riga = x => { const scad = x.q && x.q <= nowLoc, oggi = x.q && !scad && x.q <= fineOggi;
          return `<div class="row"><label style="display:flex;gap:10px;align-items:center;flex:1"><input type="checkbox" data-v="${FM.esc(x.id)}" ${x.fatta ? "checked" : ""} style="width:22px;height:22px"><span class="t" style="${x.fatta ? "text-decoration:line-through;opacity:.6" : ""}">${FM.esc(x.x)}<small>${x.q ? (scad ? "⚠️ " : oggi ? "⏰ oggi · " : "🗓️ ") + quando(x.q) + " · " : ""}${FM.esc(FM.nome(x.chi))}</small></span></label>${x.chi === FM.io() ? `<button class="mini alt" data-del="${FM.esc(x.id)}">✕</button>` : ""}</div>`; };
        const urgenti = aperte.filter(x => x.q && x.q <= fineOggi).length;
        const html = `<div class="card"><h3>📝 Note e promemoria</h3><p>${urgenti ? `<b>${urgenti}</b> da fare entro oggi` : "Niente in scadenza oggi"}.</p>
          <textarea id="ntX" maxlength="400" placeholder="Scrivi una nota (es. ricordati di chiamare il medico)" style="min-height:60px;margin-top:8px"></textarea>
          <label class="mut" style="display:block;margin-top:8px">Ricordamelo il (facoltativo)</label><input id="ntQ" type="datetime-local"><button class="w" data-a="add">Aggiungi</button></div>
          <h2>Da fare</h2><div class="card">${aperte.map(riga).join("") || `<p class="mut">Tutto fatto ✓</p>`}</div>` +
          (fatte.length ? `<h2>Fatte di recente</h2><div class="card">${fatte.map(riga).join("")}</div>` : ""); (FM.tieniCampi || ((e, f) => f()))(el, () => { el.innerHTML = html; });
      };
      el.onclick = e => {
        const m = mie();
        if (e.target.closest('[data-a="add"]')) { const x = el.querySelector("#ntX").value.trim(); if (!x) return; m.voci.push({ id: (FM.id ? FM.id() : Math.random().toString(36).slice(2, 10)), t: Date.now(), x, q: el.querySelector("#ntQ").value || "" }); (FM.svuotaCampi || (() => {}))(el); m.voci = m.voci.slice(-300); FM.salvaModulo(ID, m); disegna(); return; }
        const d = e.target.closest("[data-del]"); if (d) { m.voci = m.voci.filter(x => x.id !== d.dataset.del); FM.salvaModulo(ID, m); disegna(); }
      };
      el.onchange = e => { const c = e.target.closest("[data-v]"); if (!c) return; const m = mie(); m.st[c.dataset.v] = { s: c.checked, t: Date.now() }; FM.salvaModulo(ID, m); disegna(); };
      disegna();
    }
  });
})();
