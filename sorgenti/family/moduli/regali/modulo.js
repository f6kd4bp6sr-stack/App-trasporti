/* Ampliamento «Regali» (sezione Noi due): chi regala cosa, a chi, per quale occasione, quanto costa, a che punto è.
   Solo Marco e chi ce l'ha accesa: i figli non lo vedono mai. Ognuno scrive le proprie idee; lo stato
   (idea → comprato → incartato) lo può cambiare chiunque dei due, vale il più recente. */
(function () {
  const memoria = {};
  const ID = "regali", STATI = { idea: "💡 idea", comprato: "🛍️ comprato", incartato: "🎁 incartato" };
  const num = v => { const n = parseFloat(String(v || "").replace(/[^\d,.-]/g, "").replace(",", ".")); return Number.isFinite(n) ? Math.round(n * 100) / 100 : 0; };
  const mie = () => Object.assign({ voci: [], st: {} }, FM.datiModulo(ID));
  function tutte() {
    const amm = FM.partecipanti(ID), T = FM.datiModuloTutti(ID), v = [], st = {};
    for (const [chi, d] of Object.entries(T)) { if (!amm.includes(chi)) continue;
      (Array.isArray(d.voci) ? d.voci : []).filter(z => z && typeof z === "object").forEach(x => v.push(Object.assign({}, x, { chi, o: typeof x.o === "string" && x.o.trim() ? x.o : "Senza occasione" })));
      Object.entries(d.st || {}).forEach(([k, s]) => { if (!s || typeof s !== "object") return; if (!st[k] || s.t > st[k].t) st[k] = s; }); }
    return v.map(x => Object.assign(x, { s: (st[x.id] && st[x.id].s) || "idea" }));
  }
  const destinatari = () => FM.CODICI.filter(c => !FM.partecipanti(ID).includes(c)).map(FM.nome).concat(["Altro"]);
  FM.registra({
    id: ID, nome: "Regali", icona: "🎁",
    riassunto() { const n = tutte().filter(x => x.s === "idea").length; return n ? "regali: " + n + " da comprare" : tutte().length ? "regali: tutto comprato" : "nessun regalo segnato"; },
    pagina(el) {
      let filtro = memoria.filtro || "Natale " + new Date().getFullYear(); /* l'occasione scelta resta anche quando l'app ridisegna */
      const disegna = () => { memoria.filtro = filtro;
        const tv = tutte(), occ = [...new Set(tv.map(x => x.o).concat([filtro]))].sort(), vis = tv.filter(x => x.o === filtro);
        const per = {}; vis.forEach(x => (per[x.per] = per[x.per] || []).push(x));
        const html = `<div class="card"><h3>🎁 Regali</h3><p>In Family lo vede solo chi lo condivide con te.</p>
          <select id="rgO" style="margin-top:8px">${occ.map(o => `<option ${o === filtro ? "selected" : ""}>${FM.esc(o)}</option>`).join("")}<option value="__nuova">＋ Nuova occasione…</option></select></div>` +
          (Object.keys(per).length ? Object.keys(per).sort().map(p => `<h2>${FM.esc(p)}</h2><div class="card">${per[p].map(x => `<div class="row"><div class="t"><b>${FM.esc(x.x)}</b><small>lo compra ${FM.esc(FM.nome(x.da || x.chi))}${x.n ? " · " + FM.esc(x.n) : ""}</small></div>
            <button class="mini ${x.s === "idea" ? "alt" : ""}" data-s="${FM.esc(x.id)}">${STATI[x.s]}</button>${x.chi === FM.io() ? `<button class="mini alt" data-del="${FM.esc(x.id)}">✕</button>` : ""}</div>`).join("")}</div>`).join("")
            : `<div class="card"><p>Nessun regalo per «${FM.esc(filtro)}».</p></div>`) +
          `<h2>Aggiungi un regalo</h2><div class="card"><select id="rgP">${destinatari().map(d => `<option>${FM.esc(d)}</option>`).join("")}</select>
            <input id="rgX" maxlength="100" placeholder="Cosa (es. pattini nuovi)" style="margin-top:8px">
            <select id="rgD" style="margin-top:8px">${FM.partecipanti(ID).map(c => `<option value="${c}" ${c === FM.io() ? "selected" : ""}>Lo compra ${FM.esc(FM.nome(c))}</option>`).join("")}</select>
            <input id="rgN" maxlength="100" placeholder="Nota (negozio, taglia, link…)" style="margin-top:8px"><button class="w" data-a="add">Aggiungi</button></div>`; (FM.tieniCampi || ((e, f) => f()))(el, () => { el.innerHTML = html; });
      };
      el.onchange = e => { if (e.target.id === "rgO") { if (e.target.value === "__nuova") { const n = prompt("Nome dell'occasione (es. Compleanno 2027):"); if (n && n.trim()) filtro = n.trim().slice(0, 40); } else filtro = e.target.value; disegna(); } };
      el.onclick = e => {
        const m = mie(), s = e.target.closest("[data-s]");
        if (s) { const att = tutte().find(x => x.id === s.dataset.s), ord = Object.keys(STATI), nx = ord[(ord.indexOf(att ? att.s : "idea") + 1) % ord.length]; m.st[s.dataset.s] = { s: nx, t: Date.now() }; FM.salvaModulo(ID, m); disegna(); return; }
        const d = e.target.closest("[data-del]"); if (d) { if (!confirm("Togliere questo regalo?")) return; m.voci = m.voci.filter(x => x.id !== d.dataset.del); FM.salvaModulo(ID, m); disegna(); return; }
        if (e.target.closest('[data-a="add"]')) { const x = el.querySelector("#rgX").value.trim(); if (!x) return;
          m.voci.push({ id: (FM.id ? FM.id() : Math.random().toString(36).slice(2, 10)), t: Date.now(), o: filtro, per: el.querySelector("#rgP").value, x, da: el.querySelector("#rgD").value, n: el.querySelector("#rgN").value.trim() }); (FM.svuotaCampi || (() => {}))(el);
          m.voci = m.voci.slice(-300); FM.salvaModulo(ID, m); disegna(); }
      };
      disegna();
    }
  });
})();
