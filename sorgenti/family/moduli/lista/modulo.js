/* Ampliamento «Lista condivisa»: le liste della spesa (e di regali, cose da fare). Visibile solo a Marco e a chi ce l'ha accesa.
   Più liste, ognuna con un nome e la sua emoji (scelta, o proposta dal nome). Quando una lista è tutta spuntata si sceglie:
   tenerla per la prossima volta (messa da parte, si riprende con tutto da prendere), svuotarla, o toglierla.
   Ognuno scrive le proprie voci, spunte e modifiche alle liste nel suo file cifrato; si vede l'unione di tutti:
   per ogni voce vale la spunta più recente, per ogni lista la modifica più recente, di chiunque.
   Le voci di prima (senza lista) stanno nella lista «🛒 Spesa». */
(function () {
  const memoria = {}; /* scelte della pagina (quale lista) che sopravvivono a un ridisegno dopo la sincronizzazione */
  const ID = "lista", BASE = "spesa", esc = FM.esc;
  const EMO = ["🛒", "🥦", "🍎", "🥐", "🍝", "🍕", "🍖", "🍷", "🎄", "🎁", "🎂", "🎉", "🧹", "🧴", "💊", "🐾", "📚", "🏖️", "🔧", "🏠"];
  const AUTO = [[/natal|panettone|presepe|vigilia/i, "🎄"], [/regal/i, "🎁"], [/complean|torta/i, "🎂"], [/festa|party/i, "🎉"], [/cena|pranzo|pasta/i, "🍝"], [/pizza/i, "🍕"],
    [/grigliat|barbecue|brace|carne/i, "🍖"], [/vino|bevand|aperitiv/i, "🍷"], [/frutta|verdur|mercato/i, "🥦"], [/colazion|forno|pane/i, "🥐"], [/pulizi|detersiv/i, "🧹"],
    [/bagno|igiene|sapone|shampoo/i, "🧴"], [/farmac/i, "💊"], [/cane|gatto|animal/i, "🐾"], [/scuola|libri|cartoler/i, "📚"], [/mare|vacanz|spiaggia|valigi/i, "🏖️"],
    [/ferrament|attrezz|bricolage/i, "🔧"], [/casa/i, "🏠"]];
  const emoDi = n => (AUTO.find(([r]) => r.test(n || "")) || [0, "🛒"])[1];
  const okEmo = e => EMO.includes(e) ? e : "🛒";
  const OGG = v => v && typeof v === "object" && !Array.isArray(v) ? v : {};
  const mie = () => { const m = Object.assign({}, OGG(FM.datiModulo(ID))); m.voci = Array.isArray(m.voci) ? m.voci.slice() : []; m.spunte = Object.assign({}, OGG(m.spunte)); m.liste = Object.assign({}, OGG(m.liste)); m.tolte = Object.assign({}, OGG(m.tolte)); return m; };

  /* stato unito: liste (anche quelle tolte, per la modifica più recente) e voci con la loro spunta */
  function stato() {
    const tutti = FM.datiModuloTutti(ID), ammessi = FM.partecipanti(ID), M = {}, voci = [], spunte = {}, tolte = new Set();
    for (const [chi, d] of Object.entries(tutti)) if (ammessi.includes(chi)) Object.keys(OGG(d && d.tolte)).forEach(k => tolte.add(k));
    for (const [chi, d] of Object.entries(tutti)) {
      if (!ammessi.includes(chi)) continue;
      for (const [id, x] of Object.entries(OGG(d.liste))) {
        if (!x || typeof x !== "object" || typeof x.t !== "number" || id.length > 40) continue;
        if (!M[id] || x.t > M[id].t) M[id] = { id, n: String(x.n || "Lista").slice(0, 40), e: okEmo(x.e), arch: !!x.arch, via: !!x.via, vuota: typeof x.vuota === "number" ? x.vuota : 0, nata: typeof x.nata === "number" ? x.nata : x.t, t: x.t };
      }
      (Array.isArray(d.voci) ? d.voci : []).filter(z => z && typeof z === "object" && typeof z.id === "string" && !tolte.has(z.id)).forEach(v => voci.push(Object.assign({}, v, { chi, l: typeof v.l === "string" ? v.l : BASE, t: typeof v.t === "number" ? v.t : 0 })));
      Object.entries(OGG(d.spunte)).forEach(([vid, s]) => { if (s && typeof s.t === "number" && (!spunte[vid] || s.t > spunte[vid].t)) spunte[vid] = Object.assign({}, s, { chi }); });
    }
    if (!M[BASE]) M[BASE] = { id: BASE, n: "Spesa", e: "🛒", arch: false, via: false, vuota: 0, nata: 0, t: 0 };
    const V = voci.map(v => Object.assign(v, { fatto: !!(spunte[v.id] && spunte[v.id].s), da: spunte[v.id] ? spunte[v.id].chi : "" }));
    /* «latte» e «Latte» aggiunti insieme da due telefoni: una riga sola (la prima scritta), con tutti gli id dietro; la spunta è la più recente */
    const unisciDoppi = vv => { const g = {}, out = []; vv.slice().sort((a, b) => a.t - b.t).forEach(v => { const k = String(v.x || "").trim().toLowerCase(), r = g[k], s = spunte[v.id];
      if (!r) { g[k] = v; v.ids = [v.id]; v.st = s ? s.t : 0; out.push(v); return; } r.ids.push(v.id); if (s && s.t > r.st) { r.st = s.t; r.fatto = !!s.s; r.da = s.chi; } }); return out; };
    const liste = Object.values(M).filter(x => !x.via).map(x => Object.assign({}, x, { voci: unisciDoppi(V.filter(v => v.l === x.id && v.t > x.vuota)).sort((a, b) => a.fatto - b.fatto || b.t - a.t) })).sort((a, b) => a.nata - b.nata);
    return { M, liste };
  }
  /* modifica una lista: la sua versione più recente con i cambi, nel proprio file */
  function cambia(m, id, cambi) {
    const x = stato().M[id] || { n: "Lista", e: "🛒", nata: Date.now() };
    m.liste[id] = { n: x.n, e: x.e, nata: x.nata, vuota: x.vuota || 0, arch: !!x.arch, via: !!x.via, ...cambi, t: Date.now() };
    const via = Object.keys(m.liste).filter(k => m.liste[k].via); if (Object.keys(m.liste).length > 40) via.sort((a, b) => m.liste[a].t - m.liste[b].t).slice(0, Math.max(0, Object.keys(m.liste).length - 40)).forEach(k => delete m.liste[k]); /* si potano solo le liste tolte: mai una lista viva o messa da parte */
  }
  /* pulizia del proprio file: via le voci delle liste tolte o svuotate e le spunte e i «tolti» di voci che non ci sono più;
     le voci delle liste vive o messe da parte non si tagliano mai (il tetto vero, 3000, è solo una rete di sicurezza) */
  const salva = m => { const T = FM.datiModuloTutti(ID), M = stato().M, lst = id => { const a = m.liste[id], b = M[id]; return a && (!b || a.t >= b.t) ? a : b; };
    m.voci = m.voci.filter(v => { const L = lst(v.l || BASE); return !L || (!L.via && (v.t || 0) > (L.vuota || 0)); }); if (m.voci.length > 3000) m.voci = m.voci.slice(-3000);
    const vive = new Set(m.voci.map(v => v.id)); Object.entries(T).forEach(([chi, d]) => { if (chi !== FM.io()) (Array.isArray(d && d.voci) ? d.voci : []).forEach(v => v && vive.add(v.id)); });
    Object.keys(m.spunte).forEach(k => { if (!vive.has(k)) delete m.spunte[k]; }); Object.keys(m.tolte).forEach(k => { if (!vive.has(k)) delete m.tolte[k]; });
    FM.salvaModulo(ID, m); };
  /* niente doppioni indistinguibili: una lista con un nome già usato prende un numero («Spesa 2»); una voce già scritta non si ripete */
  const pari = (a, b) => String(a || "").trim().toLowerCase() === String(b || "").trim().toLowerCase();
  const nomeLibero = (n, liste) => { n = n.slice(0, 40); if (!liste.some(x => pari(x.n, n))) return n; for (let k = 2; k < 99; k++) { const c = n.slice(0, 37) + " " + k; if (!liste.some(x => pari(x.n, c))) return c; } return n; };
  const cose = n => n + (n === 1 ? " cosa" : " cose");

  FM.registra({
    id: ID, nome: "Lista condivisa", icona: "🛒",
    riassunto() {
      const at = stato().liste.filter(x => !x.arch), n = at.reduce((s, x) => s + x.voci.filter(v => !v.fatto).length, 0); const tot = at.reduce((s, x) => s + x.voci.length, 0), fatto = tot ? "tutto preso" : "lista vuota";
      if (!at.length) return "nessuna lista aperta";
      return at.length === 1 ? `${at[0].id === BASE ? "" : at[0].e + " " + at[0].n + ": "}${n ? cose(n) + " da prendere" : fatto}` : `${at.length} liste · ${n ? cose(n) + " da prendere" : fatto}`;
    },
    pagina(el) {
      const MEM = memoria;
      const idsDi = id => { const v = stato().liste.flatMap(l => l.voci).find(x => x.id === id); return v && v.ids ? v.ids : [id]; }; /* la riga e i suoi doppioni */
      let sel = MEM.sel || null, nuova = false, nome = "", emo = "", dice = ""; /* dice: una riga gentile dopo un doppione evitato; la lista scelta resta anche quando l'app ridisegna */
      const disegna = (fuoco) => {
        const { liste } = stato(), at = liste.filter(x => !x.arch), ar = liste.filter(x => x.arch), m = mie(), nasc = !!m.nascondi;
        if (!sel || !at.some(x => x.id === sel)) sel = at.length ? at[0].id : null; MEM.sel = sel;
        const cur = !nuova && at.find(x => x.id === sel), auto = emo || emoDi(nome);
        let h = `<style>.ls-ch{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.ls-ch button{border:1px solid transparent;background:var(--fm-card);color:var(--fm-ink);border-radius:18px;padding:7px 12px;font:600 14px -apple-system,system-ui,sans-serif;min-height:38px}.ls-ch button.on{background:var(--a);border-color:var(--a);color:#fff}.ls-ch b{font-weight:800;margin-left:2px}
          .ls-emo{display:grid;grid-template-columns:repeat(auto-fill,minmax(44px,1fr));gap:5px;margin:4px 0 8px}.ls-emo button{font-size:22px;min-height:44px;border-radius:12px;border:1px solid var(--fm-line);background:none;padding:0}.ls-emo button.on{border:2px solid var(--fm-acc,var(--a));background:color-mix(in srgb,var(--fm-acc,#ff7a33) 14%,transparent)}
          .ls-fine{border:2px solid #16a34a}.ls-ar .row{align-items:center;gap:6px}</style>`;
        h += `<div class="card"><h3>🛒 Le liste</h3><p>Spesa, regali, cose da fare: in Family le vede solo chi ha la lista. Ogni lista ha il suo nome e la sua emoji.</p>
          <div class="ls-ch">${at.map(x => { const n = x.voci.filter(v => !v.fatto).length; return `<button data-lista="${esc(x.id)}" class="${cur && x.id === cur.id ? "on" : ""}">${x.e} ${esc(x.n)}${n ? `<b>· ${n}</b>` : ""}</button>`; }).join("")}<button data-a="nuova" class="${nuova || !at.length ? "on" : ""}">＋ Nuova lista</button></div></div>`;
        if (!cur) {
          h += `<div class="card"><h3>${auto} Nuova lista</h3><input id="lsN" maxlength="40" placeholder="Nome, es. Spesa di Natale" value="${esc(nome)}" autocomplete="off">
            <p class="q" style="margin:6px 0 0">Emoji${emo ? "" : " (scelta dal nome: toccane un'altra se vuoi)"}</p><div class="ls-emo">${EMO.map(e => `<button data-emo="${e}" class="${e === auto ? "on" : ""}" aria-label="Emoji ${e}">${e}</button>`).join("")}</div>
            <button class="w" data-a="crea">Crea «${auto} ${esc(nome.trim() || "Spesa")}»</button>${at.length ? `<button class="w alt" data-a="annulla">Annulla</button>` : ""}</div>`;
        } else {
          const vis = nasc ? cur.voci.filter(v => !v.fatto) : cur.voci, tutto = cur.voci.length > 0 && cur.voci.every(v => v.fatto);
          h += `<div class="card"><h3>${cur.e} ${esc(cur.n)}</h3><div class="compose" style="position:static;background:none;padding:2px 0 0"><input id="lsX" maxlength="120" placeholder="Aggiungi (es. latte, panettone)" autocomplete="off"><button data-a="add" aria-label="Aggiungi">＋</button></div>${dice ? `<p class="mut ls-dice" role="status" style="margin:5px 2px 0;font-size:14px">${esc(dice)}</p>` : ""}</div>`;
          if (tutto) h += `<div class="card ls-fine"><h3>✅ Tutto preso!</h3><p>Vuoi tenere «${cur.e} ${esc(cur.n)}» per un'altra volta? La metti da parte e, quando serve, la riprendi con le stesse cose tutte da prendere.</p>
            <button class="w" data-a="parte">📦 Tienila per la prossima spesa</button><button class="w alt" data-a="svuota">🧹 Svuotala e ricomincia</button>${cur.id !== BASE ? `<button class="w alt" data-a="togli">🗑️ Non serve più</button>` : ""}</div>`;
          h += `<div class="card">${vis.length ? vis.map(v => `<div class="row"><label style="display:flex;gap:10px;align-items:center;flex:1"><input type="checkbox" data-v="${esc(v.id)}" ${v.fatto ? "checked" : ""} style="width:22px;height:22px"><span class="t" style="${v.fatto ? "text-decoration:line-through;opacity:.6" : ""}">${esc(String(v.x || ""))}<small>${esc(FM.nome(v.chi))} · ${FM.ora(v.t)}${v.fatto ? " · spuntato da " + esc(FM.nome(v.da)) : ""}</small></span></label>${v.chi === FM.io() ? `<button class="mini alt" data-del="${esc(v.id)}" aria-label="Togli">✕</button>` : ""}</div>`).join("") : `<p class="mut">${cur.voci.length ? "Tutto spuntato." : "La lista è vuota: scrivi sopra che cosa serve."}</p>`}</div>
            ${cur.voci.some(v => v.fatto) ? `<button class="w alt" data-a="nascondi">${nasc ? "Mostra anche gli spuntati" : "Nascondi gli spuntati"}</button>` : ""}
            ${cur.voci.length && !tutto ? `<button class="w alt" data-a="parte">📦 Metti da parte questa lista</button>` : ""}`;
        }
        if (ar.length) h += `<div class="card ls-ar"><h3>📦 Messe da parte</h3><p class="mut">Pronte per un'altra spesa: «Riprendi» la rimette fra le liste con tutto da prendere.</p>
          ${ar.map(x => `<div class="row"><span class="t" style="flex:1">${x.e} ${esc(x.n)}<small>${cose(x.voci.length)} · messa da parte ${FM.ora(x.t)}</small></span><button class="mini" data-ripr="${esc(x.id)}">↺ Riprendi</button>${x.id !== BASE ? `<button class="mini alt" data-togli="${esc(x.id)}" aria-label="Togli la lista">🗑️</button>` : ""}</div>`).join("")}</div>`;
        (FM.tieniCampi || ((e, f) => f()))(el, () => { el.innerHTML = h; }); dice = "";
        if (fuoco) { const i = el.querySelector("#" + fuoco); if (i) { i.focus({ preventScroll: true }); try { i.setSelectionRange(i.value.length, i.value.length); } catch (e) {} } }
      };
      el.onclick = e => {
        const t = e.target, b = x => t.closest(x); let n;
        if ((n = b("[data-lista]"))) { sel = n.dataset.lista; nuova = false; disegna(); return; }
        if ((n = b("[data-emo]"))) { const i = el.querySelector("#lsN"); if (i) nome = i.value; emo = n.dataset.emo; disegna(); return; }
        if ((n = b("[data-ripr]"))) { const m = mie(), id = n.dataset.ripr, L = stato().liste.find(x => x.id === id); cambia(m, id, { arch: false }); (L ? L.voci : []).flatMap(v => v.ids || [v.id]).forEach(vid => { m.spunte[vid] = { s: false, t: Date.now() }; }); salva(m); sel = id; nuova = false; disegna(); return; }
        if ((n = b("[data-togli]"))) { if (!confirm("Togliere questa lista? Non si potrà riprendere.")) return; const m = mie(), id = n.dataset.togli; if (id === BASE) return; cambia(m, id, { via: true }); m.voci = m.voci.filter(v => (v.l || BASE) !== id); salva(m); disegna(); return; }
        if ((n = b("[data-del]"))) { const m = mie(), ids = idsDi(n.dataset.del); m.voci = m.voci.filter(v => !ids.includes(v.id)); ids.forEach(vid => { m.tolte[vid] = Date.now(); }); salva(m); disegna(); return; } /* anche i doppioni scritti dagli altri: segnati come tolti, non risorgono */
        if (!(n = b("[data-a]"))) return;
        const a = n.dataset.a, m = mie();
        if (a === "nuova") { nuova = true; nome = ""; emo = ""; disegna("lsN"); }
        if (a === "annulla") { nuova = false; disegna(); }
        if (a === "crea") { const i = el.querySelector("#lsN"); nome = (i ? i.value : nome).trim() || "Spesa"; const voluto = nome.slice(0, 40); nome = nomeLibero(nome, stato().liste); if (nome !== voluto) dice = `C'era già una lista «${voluto}»: questa si chiama «${nome}».`; const id = FM.id ? FM.id() : Math.random().toString(36).slice(2, 10); m.liste[id] = { n: nome.slice(0, 40), e: okEmo(emo || emoDi(nome)), nata: Date.now(), vuota: 0, arch: false, via: false, t: Date.now() }; salva(m); sel = id; nuova = false; nome = ""; emo = ""; disegna("lsX"); }
        if (a === "add") { const i = el.querySelector("#lsX"), x = i ? i.value.trim() : ""; if (!x || !sel) return; i.value = "";
          { const L = stato().liste.find(l => l.id === sel), gia = L && L.voci.find(v => pari(v.x, x)); /* già nella lista: non si ripete (se era spuntata torna da prendere) */
            if (gia) { if (gia.fatto) { m.spunte[gia.id] = { s: false, t: Date.now() }; salva(m); dice = `«${gia.x}» c'era già, spuntato: l'ho rimesso tra le cose da prendere.`; } else dice = `«${gia.x}» c'è già in questa lista.`; disegna("lsX"); return; } }
          m.voci.push({ id: FM.id ? FM.id() : Math.random().toString(36).slice(2, 10), t: Date.now(), x: x.slice(0, 120), l: sel }); salva(m); disegna("lsX"); }
        if (a === "nascondi") { m.nascondi = !m.nascondi; salva(m); disegna(); }
        if (a === "parte" && sel) { cambia(m, sel, { arch: true }); salva(m); sel = null; disegna(); }
        if (a === "svuota" && sel) { cambia(m, sel, { vuota: Date.now() }); m.voci = m.voci.filter(v => (v.l || BASE) !== sel); salva(m); disegna("lsX"); }
        if (a === "togli" && sel) { if (!confirm("Togliere questa lista? Non si potrà riprendere.")) return; cambia(m, sel, { via: true }); m.voci = m.voci.filter(v => (v.l || BASE) !== sel); salva(m); sel = null; disegna(); }
      };
      el.onchange = e => { const c = e.target.closest("[data-v]"); if (!c) return; const m = mie(); idsDi(c.dataset.v).forEach(vid => { m.spunte[vid] = { s: c.checked, t: Date.now() }; }); salva(m); disegna(); };
      el.oninput = e => { if (e.target.id !== "lsN") return; nome = e.target.value; if (!emo) disegna("lsN"); else { const b = el.querySelector('[data-a="crea"]'); if (b) b.textContent = `Crea «${emo} ${nome.trim() || "Spesa"}»`; } };
      el.onkeydown = e => { if (e.key !== "Enter") return; if (e.target.id === "lsX") el.querySelector('[data-a="add"]').click(); if (e.target.id === "lsN") el.querySelector('[data-a="crea"]').click(); };
      disegna();
    }
  });
})();
