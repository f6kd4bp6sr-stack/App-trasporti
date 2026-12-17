/* Ampliamento «Agenda di coppia» (sezione Noi due): appuntamenti, visite, accompagnamenti.
   Per ogni impegno si sceglie chi se ne occupa (lo può cambiare chiunque dei due, vale il più recente);
   gli impegni settimanali si ripetono da soli per le prossime 4 settimane. */
(function () {
  const ID = "agenda", GG = ["dom", "lun", "mar", "mer", "gio", "ven", "sab"], GGL = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"];
  const MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];
  const mie = () => Object.assign({ voci: [], chi: {} }, FM.datiModulo(ID));
  const iso = FM.iso || (d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"));
  function tutte() {
    const amm = FM.partecipanti(ID), T = FM.datiModuloTutti(ID), v = [], chi = {};
    for (const [k, d] of Object.entries(T)) { if (!amm.includes(k)) continue;
      (Array.isArray(d.voci) ? d.voci : []).filter(z => z && typeof z === "object").forEach(x => v.push(Object.assign({}, x, { aut: k })));
      Object.entries(d.chi || {}).forEach(([id, s]) => { if (!s || typeof s !== "object") return; if (!chi[id] || s.t > chi[id].t) chi[id] = s; }); }
    return { v, chi };
  }
  const scelto = (e, x) => e && e.c != null ? e.c : x.c; /* anche «da decidere» è una scelta: non si torna al valore di partenza */
  function occorrenze() { // impegni dei prossimi 30 giorni, settimanali compresi
    const { v, chi } = tutte(), out = [], da = new Date(); da.setHours(0, 0, 0, 0); const a = new Date(da); a.setDate(a.getDate() + 30);
    v.forEach(x => {
      const key = d => x.id + "@" + iso(d);
      if (x.sett) { const dal = /^\d{4}-\d{2}-\d{2}$/.test(x.d || "") ? new Date(x.d + "T00:00") : null; /* un corso che comincia più avanti non compare prima */
        for (let d = new Date(da); d <= a; d.setDate(d.getDate() + 1)) if (d.getDay() === x.g && (!dal || d >= dal)) { const dd = new Date(d); out.push({ x, d: iso(dd), h: x.h, k: key(dd), chi: scelto(chi[key(dd)] || chi[x.id], x) }); } }
      else { const d = new Date(x.d + "T00:00"); if (d >= da && d <= a) out.push({ x, d: x.d, h: x.h, k: x.id, chi: scelto(chi[x.id], x) }); }
    });
    return out.sort((p, q) => (p.d + p.h) < (q.d + q.h) ? -1 : 1);
  }
  const giorno = FM.giornoLabel || (s => { const d = new Date(s + "T00:00"), o = new Date(); o.setHours(0, 0, 0, 0); const n = Math.round((d - o) / 864e5); return (n === 0 ? "Oggi, " : n === 1 ? "Domani, " : "") + GGL[d.getDay()] + " " + d.getDate() + " " + MESI[d.getMonth()]; });
  FM.registra({
    id: ID, nome: "Agenda di coppia", icona: "📅",
    pagina(el) {
      const P2 = FM.partecipanti(ID), opz = [["", "da decidere"]].concat(P2.map(c => [c, FM.nome(c)])).concat([["*", "insieme"]]);
      const disegna = () => {
        const oc = occorrenze(), perG = {}, lim = new Date(); lim.setHours(0, 0, 0, 0); lim.setDate(lim.getDate() + 30);
        const TT = tutte(), avanti = TT.v.filter(x => !x.sett && /^\d{4}-\d{2}-\d{2}$/.test(x.d || "") && new Date(x.d + "T00:00") > lim).sort((p, q) => p.d < q.d ? -1 : 1); /* oltre i 30 giorni: in fondo, per non perderli di vista */ oc.forEach(o => (perG[o.d] = perG[o.d] || []).push(o));
        const html = `<div class="card"><h3>📅 Agenda di coppia</h3><p>Prossimi 30 giorni. Tocca il nome per cambiare chi se ne occupa.</p></div>` +
          (Object.keys(perG).length ? Object.keys(perG).map(d => `<h2>${giorno(d)}</h2><div class="card">${perG[d].map(o => `<div class="row"><div class="t"><b>${o.h ? FM.esc(o.h) + " · " : ""}${FM.esc(o.x.x)}</b><small style="white-space:normal;overflow:visible">${[o.x.w ? "📍 " + FM.esc(o.x.w) : "", o.x.sett ? "ogni " + GGL[o.x.g] : "", o.x.n ? FM.esc(o.x.n) : ""].filter(Boolean).join(" · ")}</small></div>
            <button class="mini ${o.chi ? "" : "alt"}" data-chi="${FM.esc(o.k)}" data-ser="${o.x.sett ? 1 : ""}">${FM.esc((opz.find(z => z[0] === (o.chi || "")) || opz[0])[1])}</button>${o.x.aut === FM.io() ? `<button class="mini alt" data-del="${FM.esc(o.x.id)}">✕</button>` : ""}</div>`).join("")}</div>`).join("")
            : `<div class="card"><p>Niente in agenda nei prossimi 30 giorni.</p></div>`) +
          (avanti.length ? `<h2>Più avanti</h2><div class="card">${avanti.map(x => `<div class="row"><div class="t"><b>${FM.esc(x.x)}</b><small style="white-space:normal;overflow:visible">${[giorno(x.d) + " " + x.d.slice(0, 4), x.h ? FM.esc(x.h) : "", x.w ? "📍 " + FM.esc(x.w) : "", x.n ? FM.esc(x.n) : ""].filter(Boolean).join(" · ")}</small></div><button class="mini ${scelto(TT.chi[x.id], x) ? "" : "alt"}" data-chi="${FM.esc(x.id)}">${FM.esc((opz.find(z => z[0] === (scelto(TT.chi[x.id], x) || "")) || opz[0])[1])}</button>${x.aut === FM.io() ? `<button class="mini alt" data-del="${FM.esc(x.id)}">✕</button>` : ""}</div>`).join("")}</div>` : "") +
          `<h2>Nuovo impegno</h2><div class="card"><input id="agX" maxlength="80" placeholder="Cosa (es. allenamento, visita, riunione)">
            <div style="display:flex;gap:8px;margin-top:8px"><input id="agD" type="date" value="${iso(new Date())}" style="flex:1 1 0;min-width:0"><input id="agH" type="time" value="18:00" style="flex:0 1 110px;min-width:0"></div>
            <input id="agW" maxlength="60" placeholder="Dove (facoltativo)" style="margin-top:8px">
            <div style="display:flex;gap:8px;margin-top:8px"><select id="agC">${opz.map(z => `<option value="${z[0]}">${z[0] ? (z[0] === "*" ? "Ci andiamo insieme" : "Se ne occupa " + FM.esc(z[1])) : "Chi? Da decidere"}</option>`).join("")}</select></div>
            <label class="mut" style="display:flex;gap:8px;align-items:center;margin-top:8px"><input type="checkbox" id="agS" style="width:auto"> ogni settimana, stesso giorno e ora</label>
            <input id="agN" maxlength="100" placeholder="Nota (facoltativa)" style="margin-top:8px"><button class="w" data-a="add">Aggiungi</button></div>`; (FM.tieniCampi || ((e, f) => f()))(el, () => { el.innerHTML = html; });
      };
      el.onclick = e => {
        const m = mie(), c = e.target.closest("[data-chi]");
        if (c) { const k = c.dataset.chi, T0 = tutte(), oc0 = occorrenze().find(o => o.k === k), v0 = T0.v.find(x => x.id === k), cur = (oc0 ? oc0.chi : v0 ? scelto(T0.chi[k], v0) : "") || "", i = opz.findIndex(z => z[0] === cur), nx = opz[(i + 1) % opz.length][0];
          m.chi[k] = { c: nx, t: Date.now() }; FM.salvaModulo(ID, m); disegna(); return; }
        const d = e.target.closest("[data-del]"); if (d) { if (!confirm("Togliere questo impegno (e le sue ripetizioni)?")) return; m.voci = m.voci.filter(x => x.id !== d.dataset.del); FM.salvaModulo(ID, m); disegna(); return; }
        if (e.target.closest('[data-a="add"]')) { const x = el.querySelector("#agX").value.trim(), dt = el.querySelector("#agD").value; if (!x || !dt) return; const sett0 = el.querySelector("#agS").checked; if (!sett0 && dt < iso(new Date())) { alert("Quel giorno è già passato: scegli una data da oggi in poi."); return; } const sett = el.querySelector("#agS").checked;
          m.voci.push({ id: (FM.id ? FM.id() : Math.random().toString(36).slice(2, 10)), t: Date.now(), x, d: dt, h: el.querySelector("#agH").value, w: el.querySelector("#agW").value.trim(), c: el.querySelector("#agC").value, n: el.querySelector("#agN").value.trim(), sett, g: new Date(dt + "T00:00").getDay() }); (FM.svuotaCampi || (() => {}))(el);
          m.voci = m.voci.slice(-300); FM.salvaModulo(ID, m); disegna(); }
      };
      disegna();
    }
  });
})();
