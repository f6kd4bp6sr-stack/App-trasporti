/* Ampliamento «Spese di casa» (sezione Noi due): registro delle spese pagate dal fondo comune,
   con il totale del mese e per categoria. Niente saldo tra i due e niente bollette: si usa un fondo comune.
   Ognuno scrive le proprie voci; si vedono quelle di tutti i partecipanti. */
(function () {
  const ID = "spese", CAT = ["Spesa", "Casa", "Figli", "Auto", "Salute", "Svago", "Altro"];
  const MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  const eur = n => (Number(n) || 0).toLocaleString("it-IT", { style: "currency", currency: "EUR" });
  const num = v => { const n = parseFloat(String(v || "").replace(/[^\d,.-]/g, "").replace(",", ".")); return Number.isFinite(n) ? Math.round(n * 100) / 100 : 0; };
  const iso = d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  const it = d => String(d || "").split("-").reverse().join("/");
  const mie = () => Object.assign({ voci: [] }, FM.datiModulo(ID));
  function spese() {
    const amm = FM.partecipanti(ID), T = FM.datiModuloTutti(ID), v = [];
    for (const [chi, d] of Object.entries(T)) { if (!amm.includes(chi)) continue;
      (Array.isArray(d.voci) ? d.voci : []).forEach(x => { if (x && x.k === "spesa" && /^\d{4}-\d{2}-\d{2}$/.test(String(x.d))) v.push(Object.assign({ chi }, x)); }); }
    return v.sort((a, b) => a.d < b.d ? 1 : a.d > b.d ? -1 : b.t - a.t);
  }
  FM.registra({
    id: ID, nome: "Spese di casa", icona: "💶",
    pagina(el) {
      let mese = iso(new Date()).slice(0, 7);
      const disegna = () => {
        const tutte = spese(), delMese = tutte.filter(x => x.d.startsWith(mese)), tot = delMese.reduce((s, x) => s + num(x.i), 0);
        const perCat = {}; delMese.forEach(x => { perCat[x.c || "Altro"] = (perCat[x.c || "Altro"] || 0) + num(x.i); });
        const mesi = [...new Set(tutte.map(x => x.d.slice(0, 7)).concat([iso(new Date()).slice(0, 7)]))].sort().reverse();
        const nomeMese = m => MESI[+m.slice(5, 7) - 1] + " " + m.slice(0, 4);
        el.innerHTML = `<div class="card"><h3>💶 Fondo comune</h3><select id="spM" style="margin-top:6px">${mesi.map(m => `<option value="${m}" ${m === mese ? "selected" : ""}>${nomeMese(m)}</option>`).join("")}</select>
            <p style="color:inherit;font-size:19px;margin-top:10px">Speso: <b>${eur(tot)}</b></p>
            ${Object.keys(perCat).length ? `<div class="rsvp">${Object.entries(perCat).sort((a, b) => b[1] - a[1]).map(([c, n]) => `<span class="tag">${FM.esc(c)} ${eur(n)}</span>`).join("")}</div>` : ""}</div>
          <h2>Nuova spesa</h2><div class="card"><input id="spX" maxlength="80" placeholder="Cosa (es. spesa al supermercato)"><div style="display:flex;gap:8px;margin-top:8px"><input id="spI" inputmode="decimal" placeholder="Importo €" maxlength="10"><input id="spD" type="date" value="${iso(new Date())}"></div>
            <select id="spC" style="margin-top:8px">${CAT.map(c => `<option>${c}</option>`).join("")}</select><button class="w" data-a="spesa">Registra</button></div>
          <h2>Spese di ${nomeMese(mese)}</h2><div class="card">${delMese.map(x => `<div class="row"><div class="t"><b>${FM.esc(x.x)}</b><small>${FM.esc(it(x.d))} · ${FM.esc(x.c || "")} · ${FM.esc(FM.nome(x.chi))}</small></div><b>${eur(x.i)}</b>${x.chi === FM.io() ? `<button class="mini alt" data-del="${FM.esc(x.id)}">✕</button>` : ""}</div>`).join("") || `<p class="mut">Nessuna spesa in questo mese.</p>`}</div>`;
      };
      el.onchange = e => { if (e.target.id === "spM") { mese = e.target.value; disegna(); } };
      el.onclick = e => {
        const m = mie();
        if (e.target.closest('[data-a="spesa"]')) { const x = el.querySelector("#spX").value.trim(), i = num(el.querySelector("#spI").value), d = el.querySelector("#spD").value || iso(new Date()); if (!x || !i) return;
          m.voci = m.voci.filter(v => v && v.k === "spesa"); m.voci.push({ id: Math.random().toString(36).slice(2, 10), t: Date.now(), k: "spesa", x, i, d, c: el.querySelector("#spC").value }); m.voci = m.voci.slice(-800);
          FM.salvaModulo(ID, m); mese = d.slice(0, 7); disegna(); return; }
        const d = e.target.closest("[data-del]"); if (d) { if (!confirm("Togliere questa spesa?")) return; m.voci = m.voci.filter(v => v.id !== d.dataset.del); FM.salvaModulo(ID, m); disegna(); }
      };
      disegna();
    }
  });
})();
