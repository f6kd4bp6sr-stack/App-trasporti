/* Ampliamento «Spese di casa» (sezione Noi due): chi ha pagato cosa, scadenze e bollette, saldo tra i due.
   Il saldo divide a metà le spese registrate; «Pareggiamo» registra il pagamento che azzera il conto. */
(function () {
  const ID = "spese", CAT = ["Spesa", "Bollette", "Casa", "Figli", "Auto", "Salute", "Altro"];
  const eur = n => (Number(n) || 0).toLocaleString("it-IT", { style: "currency", currency: "EUR" });
  const num = v => { const n = parseFloat(String(v || "").replace(/[^\d,.-]/g, "").replace(",", ".")); return Number.isFinite(n) ? Math.round(n * 100) / 100 : 0; };
  const oggi = () => new Date().toISOString().slice(0, 10);
  const it = d => d ? d.split("-").reverse().join("/") : "";
  const mie = () => Object.assign({ voci: [], st: {} }, FM.datiModulo(ID));
  function tutte() {
    const amm = FM.partecipanti(ID), T = FM.datiModuloTutti(ID), v = [], st = {};
    for (const [chi, d] of Object.entries(T)) { if (!amm.includes(chi)) continue;
      (d.voci || []).forEach(x => v.push(Object.assign({ chi }, x)));
      Object.entries(d.st || {}).forEach(([k, s]) => { if (!st[k] || s.t > st[k].t) st[k] = s; }); }
    return v.map(x => Object.assign(x, { pagata: !!(st[x.id] && st[x.id].s) }));
  }
  FM.registra({
    id: ID, nome: "Spese di casa", icona: "💶",
    pagina(el) {
      const [p1, p2] = FM.partecipanti(ID);
      const disegna = () => {
        const tv = tutte(), spese = tv.filter(x => x.k === "spesa").sort((a, b) => b.d < a.d ? -1 : 1), scad = tv.filter(x => x.k === "scad").sort((a, b) => a.d < b.d ? -1 : 1);
        const pagato = { [p1]: 0, [p2]: 0 }; spese.forEach(x => { pagato[x.pg] = (pagato[x.pg] || 0) + num(x.i); });
        tv.filter(x => x.k === "pari").forEach(x => { pagato[x.pg] = (pagato[x.pg] || 0) + num(x.i); pagato[x.a] = (pagato[x.a] || 0) - num(x.i); });
        const diff = ((pagato[p1] || 0) - (pagato[p2] || 0)) / 2, deve = diff > 0 ? p2 : p1, a = diff > 0 ? p1 : p2, quanto = Math.abs(Math.round(diff * 100) / 100);
        const mese = oggi().slice(0, 7), totMese = spese.filter(x => (x.d || "").startsWith(mese)).reduce((s, x) => s + num(x.i), 0);
        el.innerHTML = `<div class="card"><h3>💶 Saldo</h3><p style="color:inherit;font-size:17px">${quanto < 0.01 ? "Siete pari ✓" : `<b>${FM.esc(FM.nome(deve))}</b> deve <b>${eur(quanto)}</b> a ${FM.esc(FM.nome(a))}`}</p><p>Spese di questo mese: ${eur(totMese)}</p>${quanto >= 0.01 ? `<button class="w alt" data-a="pari" data-deve="${deve}" data-a2="${a}" data-q="${quanto}">Pareggiamo (${eur(quanto)})</button>` : ""}</div>
          <h2>Scadenze e bollette</h2><div class="card">${scad.filter(x => !x.pagata).map(x => `<div class="row"><div class="t"><b>${FM.esc(x.x)}</b><small>${x.d < oggi() ? "⚠️ scaduta il " : "scade il "}${it(x.d)}${x.i ? " · " + eur(x.i) : ""}</small></div><button class="mini" data-paga="${FM.esc(x.id)}">Pagata</button>${x.chi === FM.io() ? `<button class="mini alt" data-del="${FM.esc(x.id)}">✕</button>` : ""}</div>`).join("") || `<p class="mut">Nessuna scadenza aperta.</p>`}
            <input id="scX" maxlength="80" placeholder="Bolletta o scadenza (es. luce, bollo)" style="margin-top:8px"><div style="display:flex;gap:8px;margin-top:8px"><input id="scD" type="date" value="${oggi()}"><input id="scI" inputmode="decimal" placeholder="€" maxlength="10"></div><button class="w alt" data-a="scad">Aggiungi la scadenza</button></div>
          <h2>Nuova spesa</h2><div class="card"><input id="spX" maxlength="80" placeholder="Cosa (es. spesa Esselunga)"><div style="display:flex;gap:8px;margin-top:8px"><input id="spI" inputmode="decimal" placeholder="Importo €" maxlength="10"><input id="spD" type="date" value="${oggi()}"></div>
            <div style="display:flex;gap:8px;margin-top:8px"><select id="spP">${[p1, p2].map(c => `<option value="${c}" ${c === FM.io() ? "selected" : ""}>Ha pagato ${FM.esc(FM.nome(c))}</option>`).join("")}</select><select id="spC">${CAT.map(c => `<option>${c}</option>`).join("")}</select></div><button class="w" data-a="spesa">Registra</button></div>
          <h2>Ultime spese</h2><div class="card">${spese.slice(0, 25).map(x => `<div class="row"><div class="t"><b>${FM.esc(x.x)}</b><small>${it(x.d)} · ${FM.esc(x.c || "")} · pagato da ${FM.esc(FM.nome(x.pg))}</small></div><b>${eur(x.i)}</b>${x.chi === FM.io() ? `<button class="mini alt" data-del="${FM.esc(x.id)}">✕</button>` : ""}</div>`).join("") || `<p class="mut">Ancora nessuna spesa.</p>`}</div>`;
      };
      const nuovo = o => { const m = mie(); m.voci.push(Object.assign({ id: Math.random().toString(36).slice(2, 10), t: Date.now() }, o)); m.voci = m.voci.slice(-600); FM.salvaModulo(ID, m); disegna(); };
      el.onclick = e => {
        const a = e.target.closest("[data-a]"), m = mie();
        if (a && a.dataset.a === "spesa") { const x = el.querySelector("#spX").value.trim(), i = num(el.querySelector("#spI").value); if (!x || !i) return; nuovo({ k: "spesa", x, i, d: el.querySelector("#spD").value || oggi(), pg: el.querySelector("#spP").value, c: el.querySelector("#spC").value }); return; }
        if (a && a.dataset.a === "scad") { const x = el.querySelector("#scX").value.trim(); if (!x) return; nuovo({ k: "scad", x, i: num(el.querySelector("#scI").value), d: el.querySelector("#scD").value || oggi() }); return; }
        if (a && a.dataset.a === "pari") { if (!confirm(`${FM.nome(a.dataset.deve)} dà ${eur(+a.dataset.q)} a ${FM.nome(a.dataset.a2)}: confermi?`)) return; nuovo({ k: "pari", x: "Pareggio", i: +a.dataset.q, d: oggi(), pg: a.dataset.deve, a: a.dataset.a2 }); return; }
        const p = e.target.closest("[data-paga]"); if (p) { m.st[p.dataset.paga] = { s: 1, t: Date.now() }; FM.salvaModulo(ID, m); disegna(); return; }
        const d = e.target.closest("[data-del]"); if (d) { if (!confirm("Togliere questa voce?")) return; m.voci = m.voci.filter(x => x.id !== d.dataset.del); FM.salvaModulo(ID, m); disegna(); }
      };
      disegna();
    }
  });
})();
