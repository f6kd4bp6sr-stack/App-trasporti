/* Ampliamento «La mia settimana» (sezione ⭐ angolo): a icone grandi cosa c'è oggi e nei prossimi giorni,
   con chi accompagna. Le attività fisse le può cambiare chiunque dei partecipanti (vale la modifica più recente);
   «chi accompagna» si prende dall'Agenda di coppia (impegno dello stesso giorno con la stessa attività nel testo),
   altrimenti da quello scritto nell'attività. */
(function () {
  const ID = "settimana", GGL = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"], GG = ["Dom", "Lun", "Mar", "Mer", "Gio", "Ven", "Sab"];
  const ICONE = ["🏫", "⛸️", "🤸", "🏊", "🎨", "🎵", "⚽", "🩰", "🩺", "🎂", "🍕", "👵", "🚌", "📚"];
  const BASE = [
    { id: "scuola", cosa: "Scuola", icona: "🏫", g: [1, 2, 3, 4, 5], h: "08:00", c: "" },
    { id: "pattinaggio", cosa: "Pattinaggio", icona: "⛸️", g: [], h: "", c: "" },
    { id: "aerea", cosa: "Ginnastica aerea", icona: "🤸", g: [], h: "", c: "" }
  ];
  const iso = FM.iso || (d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"));
  const mie = () => Object.assign({ att: {} }, FM.datiModulo(ID));
  function attivita() {
    const amm = FM.partecipanti(ID), T = FM.datiModuloTutti(ID), A = {};
    BASE.forEach(b => { A[b.id] = Object.assign({ t: 0 }, b); });
    for (const [chi, d] of Object.entries(T)) { if (!amm.includes(chi)) continue; Object.values(d.att || {}).forEach(a => { if (a && a.id && Array.isArray(a.g) && (!A[a.id] || a.t > A[a.id].t)) A[a.id] = a; }); }
    return Object.values(A).filter(a => !a.via).sort((x, y) => (x.h || "99") < (y.h || "99") ? -1 : 1);
  }
  function dallAgenda(data, cosa) { // chi accompagna, se nell'Agenda di coppia c'è lo stesso impegno quel giorno
    const T = FM.datiModuloTutti("agenda"), amm = FM.partecipanti("agenda"), chiMap = {}, parola = String(cosa).toLowerCase().split(" ")[0];
    let trovato = null;
    for (const [k, d] of Object.entries(T)) { if (!amm.includes(k)) continue; Object.entries(d.chi || {}).forEach(([id, s]) => { if (!chiMap[id] || s.t > chiMap[id].t) chiMap[id] = s; }); }
    for (const [k, d] of Object.entries(T)) { if (!amm.includes(k)) continue;
      (Array.isArray(d.voci) ? d.voci : []).filter(z => z && typeof z === "object").forEach(x => { if (!String(x.x || "").toLowerCase().includes(parola)) return;
        const g = new Date(data + "T00:00").getDay(), ok = x.sett ? x.g === g : x.d === data; if (!ok) return;
        const s = chiMap[x.id + "@" + data] || chiMap[x.id]; trovato = { c: (s && s.c) || x.c || "", h: x.h || "" }; }); }
    return trovato;
  }
  const chiTxt = c => !c ? "" : c === "*" ? "ci andate insieme" : (c === "r" ? "ti accompagna papà" : "ti accompagna " + FM.nome(c));
  FM.registra({
    id: ID, nome: "La mia settimana", icona: "🗓️",
    riassunto() { const g = new Date().getDay(), l = attivita().filter(a => a.g.includes(g)); return l.length ? "oggi: " + l.map(a => a.cosa).join(", ") : "oggi libera"; },
    pagina(el) {
      let modifica = null;
      const delGiorno = d => attivita().filter(a => a.g.includes(d.getDay())).map(a => { const ag = dallAgenda(iso(d), a.cosa); return Object.assign({}, a, { chi: ag && ag.c ? ag.c : a.c, h: a.h || (ag && ag.h) || "" }); });
      const riga = (a, grande) => `<div class="row"${grande ? ' style="padding:12px 0"' : ""}><div class="fm-av" style="background:var(--a);font-size:${grande ? 26 : 18}px;width:${grande ? 52 : 36}px;height:${grande ? 52 : 36}px">${FM.esc(a.icona)}</div><div class="t"><b style="font-size:${grande ? 21 : 17}px">${a.h ? FM.esc(a.h) + " · " : ""}${FM.esc(a.cosa)}</b><small style="font-size:${grande ? 15 : 13}px">${FM.esc(chiTxt(a.chi))}</small></div></div>`;
      const disegna = () => {
        if (modifica) { const a = attivita().find(x => x.id === modifica) || { id: "a" + (FM.id ? FM.id() : Math.random().toString(36).slice(2, 8)), cosa: "", icona: "🎨", g: [], h: "", c: "" };
          const chi = [["", "nessuno / non serve"]].concat(FM.partecipanti(ID).filter(c => c !== FM.proprietario("angolo")).map(c => [c, FM.nome(c)])).concat([["*", "insieme"]]);
          el.innerHTML = `<button class="back" data-a="fine">‹ La mia settimana</button><div class="card"><h3>${a.cosa ? "Cambia l'attività" : "Nuova attività"}</h3>
            <input id="sC" maxlength="30" placeholder="Cosa (es. Nuoto)" value="${FM.esc(a.cosa)}"><p class="q">Icona</p><div class="opz">${ICONE.map(i => `<button type="button" data-i="${i}" aria-pressed="${a.icona === i}">${i}</button>`).join("")}</div>
            <p class="q">Giorni</p><div class="opz">${[1, 2, 3, 4, 5, 6, 0].map(g => `<button type="button" data-g="${g}" aria-pressed="${a.g.includes(g)}">${GG[g]}</button>`).join("")}</div>
            <p class="q">Ora (facoltativa)</p><input id="sH" type="time" value="${FM.esc(a.h)}"><p class="q">Chi accompagna di solito</p><select id="sP">${chi.map(z => `<option value="${z[0]}" ${z[0] === (a.c || "") ? "selected" : ""}>${FM.esc(z[1])}</option>`).join("")}</select>
            <p class="mut">Se nell'Agenda di coppia c'è lo stesso impegno, vale chi è scritto lì.</p>
            <button class="w" data-a="salva" data-id="${FM.esc(a.id)}">Salva</button>${attivita().some(x => x.id === a.id) ? `<button class="w alt" data-a="togli" data-id="${FM.esc(a.id)}">Togli l'attività</button>` : ""}</div>`;
          return; }
        const oggi = new Date(), giorni = [...Array(7)].map((_, i) => { const d = new Date(); d.setDate(d.getDate() + i); return d; }), og = delGiorno(oggi);
        el.innerHTML = `<p class="big" style="margin-top:6px">🗓️ Oggi c'è…</p><div class="card">${og.length ? og.map(a => riga(a, true)).join("") : `<p style="font-size:19px">Giornata libera! 😊</p>`}</div>` +
          giorni.slice(1).map((d, i) => { const l = delGiorno(d); return `<h2>${i === 0 ? "Domani, " : ""}${GGL[d.getDay()]} ${d.getDate()}</h2><div class="card">${l.length ? l.map(a => riga(a, false)).join("") : `<p class="mut">Niente in programma</p>`}</div>`; }).join("") +
          `<h2>Le attività</h2><div class="card">${attivita().map(a => `<div class="row" data-mod="${FM.esc(a.id)}" style="cursor:pointer"><div class="t"><b>${FM.esc(a.icona)} ${FM.esc(a.cosa)}</b><small>${a.g.map(g => GG[g]).join(", ") || "nessun giorno"}${a.h ? " · " + FM.esc(a.h) : ""}</small></div><span class="mut">✏️</span></div>`).join("")}</div><button class="w alt" data-a="nuova">＋ Nuova attività</button>`;
      };
      el.onclick = e => {
        const ic = e.target.closest("[data-i]"); if (ic) { el.querySelectorAll("[data-i]").forEach(b => b.setAttribute("aria-pressed", b === ic)); return; }
        const g = e.target.closest("[data-g]"); if (g) { g.setAttribute("aria-pressed", g.getAttribute("aria-pressed") !== "true"); return; }
        const md = e.target.closest("[data-mod]"); if (md) { modifica = md.dataset.mod; disegna(); scrollTo(0, 0); return; }
        const a = e.target.closest("[data-a]"); if (!a) return; const m = mie();
        if (a.dataset.a === "nuova") { modifica = "__nuova"; disegna(); return; }
        if (a.dataset.a === "fine") { modifica = null; disegna(); return; }
        if (a.dataset.a === "salva") { const cosa = el.querySelector("#sC").value.trim(); if (!cosa) return; const ic2 = el.querySelector('[data-i][aria-pressed="true"]');
          m.att[a.dataset.id] = { id: a.dataset.id, t: Date.now(), cosa, icona: ic2 ? ic2.dataset.i : "🎨", g: [...el.querySelectorAll('[data-g][aria-pressed="true"]')].map(b => +b.dataset.g), h: el.querySelector("#sH").value, c: el.querySelector("#sP").value };
          FM.salvaModulo(ID, m); modifica = null; disegna(); return; }
        if (a.dataset.a === "togli") { if (!confirm("Togliere questa attività?")) return; const x = attivita().find(z => z.id === a.dataset.id); m.att[a.dataset.id] = Object.assign({}, x, { via: 1, t: Date.now() }); FM.salvaModulo(ID, m); modifica = null; disegna(); }
      };
      disegna();
    }
  });
})();
