/* Ampliamento «Lista condivisa»: spesa, regali, cose da fare. Visibile solo a Marco e a chi ce l'ha accesa.
   Ognuno scrive le proprie voci e le proprie spunte nel suo file cifrato; la lista mostrata unisce quelle di tutti
   (per ogni voce vale la spunta più recente, di chiunque). */
(function () {
  const ID = "lista";
  const unisci = () => {
    const tutti = FM.datiModuloTutti(ID), voci = [], spunte = {}, ammessi = FM.partecipanti(ID); // solo Marco e chi ha la lista accesa
    for (const [chi, d] of Object.entries(tutti)) { if (!ammessi.includes(chi)) continue;
      (Array.isArray(d.voci) ? d.voci : []).filter(z => z && typeof z === "object").forEach(v => voci.push(Object.assign({}, v, { chi })));
      Object.entries(d.spunte || {}).forEach(([vid, s]) => { if (!spunte[vid] || s.t > spunte[vid].t) spunte[vid] = Object.assign({}, s, { chi }); });
    }
    return voci.map(v => Object.assign(v, { fatto: !!(spunte[v.id] && spunte[v.id].s), da: spunte[v.id] ? spunte[v.id].chi : "" }))
      .sort((a, b) => a.fatto - b.fatto || b.t - a.t);
  };
  const mie = () => Object.assign({ voci: [], spunte: {} }, FM.datiModulo(ID));
  FM.registra({
    id: ID, nome: "Lista condivisa", icona: "🛒",
    riassunto() { const n = unisci().filter(v => !v.fatto).length; return n ? "spesa: " + n + (n === 1 ? " cosa da prendere" : " cose da prendere") : "spesa: tutto preso"; },
    pagina(el) {
      const disegna = () => {
        const l = unisci(), nasc = !!mie().nascondi, vis = nasc ? l.filter(v => !v.fatto) : l;
        el.innerHTML = `<div class="card"><h3>🛒 Lista condivisa</h3><p>Spesa, regali, cose da fare: in Family la vede solo chi ha la lista.</p>
          <div class="compose" style="position:static;background:none"><input id="lsX" maxlength="120" placeholder="Aggiungi (es. latte, panettone)"><button data-a="add">＋</button></div></div>
          <div class="card">${vis.length ? vis.map(v => `<div class="row"><label style="display:flex;gap:10px;align-items:center;flex:1"><input type="checkbox" data-v="${FM.esc(v.id)}" ${v.fatto ? "checked" : ""} style="width:22px;height:22px"><span class="t" style="${v.fatto ? "text-decoration:line-through;opacity:.6" : ""}">${FM.esc(v.x)}<small>${FM.esc(FM.nome(v.chi))} · ${FM.ora(v.t)}${v.fatto ? " · spuntato da " + FM.esc(FM.nome(v.da)) : ""}</small></span></label>${v.chi === FM.io() ? `<button class="mini alt" data-del="${FM.esc(v.id)}">✕</button>` : ""}</div>`).join("") : `<p class="mut">La lista è vuota.</p>`}</div>
          <button class="w alt" data-a="nascondi">${nasc ? "Mostra anche gli spuntati" : "Nascondi gli spuntati"}</button>`;
      };
      el.onclick = e => {
        const a = e.target.closest("[data-a]"), m = mie();
        if (a && a.dataset.a === "add") { const x = el.querySelector("#lsX").value.trim(); if (!x) return; m.voci.push({ id: (FM.id ? FM.id() : Math.random().toString(36).slice(2, 10)), t: Date.now(), x }); m.voci = m.voci.slice(-200); FM.salvaModulo(ID, m); disegna(); el.querySelector("#lsX").focus(); return; }
        if (a && a.dataset.a === "nascondi") { m.nascondi = !m.nascondi; FM.salvaModulo(ID, m); disegna(); return; }
        const d = e.target.closest("[data-del]"); if (d) { m.voci = m.voci.filter(v => v.id !== d.dataset.del); FM.salvaModulo(ID, m); disegna(); }
      };
      el.onchange = e => { const c = e.target.closest("[data-v]"); if (!c) return; const m = mie(); m.spunte[c.dataset.v] = { s: c.checked, t: Date.now() }; FM.salvaModulo(ID, m); disegna(); };
      el.onkeydown = e => { if (e.key === "Enter" && e.target.id === "lsX") el.querySelector('[data-a="add"]').click(); };
      disegna();
    }
  });
})();
