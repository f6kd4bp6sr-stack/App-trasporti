/* Ampliamento «Zaino pronto» (sezione ⭐ angolo): il giorno giusto compare cosa portare, da spuntare con un tocco.
   Le liste (attività, giorni, cose) le può cambiare chiunque dei partecipanti: per ogni lista vale la modifica più recente.
   Le spunte valgono per il giorno; alla fine compare «Zaino pronto!». Si vede anche cosa serve domani, per prepararlo la sera prima. */
(function () {
  const ID = "zaino", GG = ["Dom", "Lun", "Mar", "Mer", "Gio", "Ven", "Sab"];
  const BASE = [
    { id: "scuola", nome: "Scuola", icona: "🎒", g: [1, 2, 3, 4, 5], voci: ["Diario", "Astuccio", "Quaderni di oggi", "Compiti fatti", "Merenda", "Borraccia"] },
    { id: "pattinaggio", nome: "Pattinaggio", icona: "⛸️", g: [], voci: ["Pattini", "Calze", "Guanti", "Giacca", "Borraccia", "Elastico per capelli"] },
    { id: "aerea", nome: "Ginnastica aerea", icona: "🤸", g: [], voci: ["Body", "Leggings", "Elastici per capelli", "Borraccia", "Asciugamano"] },
    { id: "nuoto", nome: "Nuoto", icona: "🏊", g: [], voci: ["Costume", "Cuffia", "Occhialini", "Accappatoio", "Ciabatte", "Shampoo", "Pettine"] }
  ];
  const iso = FM.iso || (d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"));
  const mie = () => Object.assign({ liste: {}, sp: {} }, FM.datiModulo(ID));
  function stato() { // liste e spunte di tutti i partecipanti: vince la modifica più recente
    const amm = FM.partecipanti(ID), T = FM.datiModuloTutti(ID), L = {}, S = {};
    BASE.forEach(b => { L[b.id] = Object.assign({ t: 0 }, b); });
    for (const [chi, d] of Object.entries(T)) { if (!amm.includes(chi)) continue;
      Object.values(d.liste || {}).forEach(l => { if (l && l.id && Array.isArray(l.g) && Array.isArray(l.voci) && (!L[l.id] || l.t > L[l.id].t)) L[l.id] = l; });
      Object.entries(d.sp || {}).forEach(([k, s]) => { if (!s || typeof s !== "object") return; if (!S[k] || s.t > S[k].t) S[k] = s; }); }
    return { liste: Object.values(L).filter(l => !l.via), sp: S };
  }
  const salvaLista = l => { const m = mie(); m.liste[l.id] = Object.assign({}, l, { t: Date.now() }); FM.salvaModulo(ID, m); };
  FM.registra({
    id: ID, nome: "Zaino pronto", icona: "🎒",
    riassunto() { const o = new Date(), k = iso(o), { liste, sp } = stato(), oggi = liste.filter(l => l.g.includes(o.getDay())); if (!oggi.length) return "oggi niente zaino";
      const tot = oggi.reduce((s, l) => s + l.voci.length, 0), ok = oggi.reduce((s, l) => s + l.voci.filter(v => sp[k + "|" + l.id + "|" + v] && sp[k + "|" + l.id + "|" + v].s).length, 0);
      return ok >= tot ? "zaino pronto ✓" : "zaino " + ok + "/" + tot; },
    pagina(el) {
      let modifica = null, aperta = null;
      const card = (l, data, titolo) => { const { sp } = stato(), k = v => data + "|" + l.id + "|" + v, fatti = l.voci.filter(v => sp[k(v)] && sp[k(v)].s).length, pronto = l.voci.length && fatti === l.voci.length;
        return `<div class="card"${pronto ? ' style="border-color:#34c759"' : ""}><div class="row" style="border:0"><div class="fm-av" style="background:var(--a);font-size:20px">${FM.esc(l.icona)}</div><div class="t"><b style="font-size:19px">${FM.esc(l.nome)}</b><small>${titolo} · ${fatti} di ${l.voci.length}</small></div><button class="mini alt" data-mod="${FM.esc(l.id)}">✏️</button></div>
          ${l.voci.map(v => { const s = sp[k(v)] && sp[k(v)].s; return `<label class="row" style="cursor:pointer;font-size:19px"><input type="checkbox" data-k="${FM.esc(k(v))}" ${s ? "checked" : ""} style="width:28px;height:28px"><span class="t" style="${s ? "text-decoration:line-through;opacity:.55" : ""}">${FM.esc(v)}</span></label>`; }).join("")}
          ${pronto ? `<p style="color:#2fb350;font-size:20px;font-weight:700;text-align:center;margin:10px 0 2px">Zaino pronto! ⭐</p>` : ""}</div>`; };
      const disegna = () => {
        const { liste } = stato(), oggi = new Date(), dom = new Date(); dom.setDate(dom.getDate() + 1);
        if (modifica) { const l = liste.find(x => x.id === modifica) || { id: "l" + (FM.id ? FM.id() : Math.random().toString(36).slice(2, 8)), nome: "", icona: "🎒", g: [], voci: [] };
          el.innerHTML = `<button class="back" data-a="fine">‹ Zaino pronto</button><div class="card"><h3>${l.nome ? "Cambia la lista" : "Nuova lista"}</h3>
            <input id="zN" maxlength="30" placeholder="Attività (es. Nuoto)" value="${FM.esc(l.nome)}"><input id="zI" maxlength="4" placeholder="Icona (emoji)" value="${FM.esc(l.icona)}" style="margin-top:8px">
            <p class="q">In quali giorni</p><div class="opz">${[1, 2, 3, 4, 5, 6, 0].map(g => `<button type="button" data-g="${g}" aria-pressed="${l.g.includes(g)}">${GG[g]}</button>`).join("")}</div>
            <p class="q">Cosa portare (una per riga)</p><textarea id="zV" style="min-height:140px">${FM.esc(l.voci.join("\n"))}</textarea>
            <button class="w" data-a="salva" data-id="${FM.esc(l.id)}">Salva</button>${liste.some(x => x.id === l.id) ? `<button class="w alt" data-a="togli" data-id="${FM.esc(l.id)}">Togli la lista</button>` : ""}</div>`;
          return; }
        if (aperta) { const l = liste.find(x => x.id === aperta); if (l) { el.innerHTML = card(l, iso(oggi), "oggi") + `<button class="w alt" data-a="chiudi">Torna allo zaino di oggi</button>`; return; } aperta = null; }
        const diOggi = liste.filter(l => l.g.includes(oggi.getDay())), diDomani = liste.filter(l => l.g.includes(dom.getDay()));
        el.innerHTML = `<p class="big" style="margin-top:6px">🎒 Oggi, ${["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"][oggi.getDay()]}</p>` +
          (diOggi.length ? diOggi.map(l => card(l, iso(oggi), "oggi")).join("") : `<div class="card"><p style="font-size:18px">Oggi niente da preparare 😊</p></div>`) +
          (diDomani.length ? `<h2>Domani: preparalo stasera</h2>` + diDomani.map(l => card(l, iso(dom), "domani")).join("") : "") +
          `<h2>Tutte le liste</h2><div class="card">${liste.map(l => `<div class="row" data-apri="${FM.esc(l.id)}" style="cursor:pointer"><div class="t"><b>${FM.esc(l.icona)} ${FM.esc(l.nome)}</b><small>${l.g.length ? l.g.map(g => GG[g]).join(", ") : "quando serve"}</small></div><span class="mut">›</span></div>`).join("")}</div>
          <button class="w alt" data-a="nuova">＋ Nuova lista</button>`;
      };
      el.onchange = e => { const c = e.target.closest("[data-k]"); if (!c) return; const m = mie(); m.sp[c.dataset.k] = { s: c.checked, t: Date.now() };
        const giorni = Object.keys(m.sp).map(k => k.slice(0, 10)).sort(); if (giorni.length > 400) giorni.slice(0, giorni.length - 400).forEach(g => Object.keys(m.sp).filter(k => k.startsWith(g)).forEach(k => delete m.sp[k]));
        FM.salvaModulo(ID, m); disegna(); };
      el.onclick = e => {
        const g = e.target.closest("[data-g]"); if (g) { g.setAttribute("aria-pressed", g.getAttribute("aria-pressed") !== "true"); return; }
        const md = e.target.closest("[data-mod]"); if (md) { modifica = md.dataset.mod; disegna(); scrollTo(0, 0); return; }
        const ap = e.target.closest("[data-apri]"); if (ap) { aperta = ap.dataset.apri; disegna(); return; }
        const a = e.target.closest("[data-a]"); if (!a) return;
        if (a.dataset.a === "nuova") { modifica = "__nuova"; disegna(); return; }
        if (a.dataset.a === "fine" || a.dataset.a === "chiudi") { modifica = null; aperta = null; disegna(); return; }
        if (a.dataset.a === "salva") { const nome = el.querySelector("#zN").value.trim(); if (!nome) return;
          salvaLista({ id: a.dataset.id, nome, icona: el.querySelector("#zI").value.trim() || "🎒", g: [...el.querySelectorAll('[data-g][aria-pressed="true"]')].map(b => +b.dataset.g), voci: el.querySelector("#zV").value.split("\n").map(v => v.trim()).filter(Boolean).slice(0, 30) });
          modifica = null; disegna(); return; }
        if (a.dataset.a === "togli") { if (!confirm("Togliere questa lista?")) return; const l = stato().liste.find(x => x.id === a.dataset.id); salvaLista(Object.assign({}, l, { via: 1 })); modifica = null; disegna(); }
      };
      disegna();
    }
  });
})();
