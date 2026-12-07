/* Ampliamento «Calendario e turni» (sezione 🗓️ Per me): calendario del mese con turni di lavoro, riposi, ferie
   e impegni; ore effettuate (fino a oggi) e programmate, giorni di riposo. I dati restano nel proprio file cifrato.
   Dopo qualche giorno di uso chiede se servono variazioni o aggiunte: la risposta arriva a Regia come richiesta. */
(function () {
  const ID = "turni", GIORNI_PRIMA_DOMANDA = 4;
  const TIPI = { lavoro: { n: "Lavoro", i: "💼" }, riposo: { n: "Riposo", i: "😴" }, ferie: { n: "Ferie", i: "🏖️" }, permesso: { n: "Permesso", i: "📝" }, malattia: { n: "Malattia", i: "🤒" } };
  const MODELLI = [{ n: "Mattina", da: "06:00", a: "14:00" }, { n: "Pomeriggio", da: "14:00", a: "22:00" }, { n: "Notte", da: "22:00", a: "06:00" }, { n: "Giornata", da: "09:00", a: "18:00", p: 60 }];
  const MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  const GG = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"], GGL = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"];
  const iso = FM.iso || (d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"));
  const min = h => { const m = /^(\d{1,2}):(\d{2})$/.exec(String(h || "")); return m ? +m[1] * 60 + +m[2] : null; };
  const durata = t => { if (!t || t.tipo !== "lavoro") return 0; const a = min(t.da), b = min(t.a); if (a == null || b == null) return 0; let d = b - a; if (d <= 0) d += 1440; return Math.max(0, d - (+t.p || 0)); };
  const hh = m => { const h = Math.floor(m / 60), r = Math.round(m % 60); return h + " h" + (r ? " " + String(r).padStart(2, "0") : ""); };
  /* Regia guarda (senza modificare) il calendario di chi ha il modulo; con «✏️ Prova tu» scrive nel proprio calendario di prova
     (resta nel file di Regia: nessun altro lo vede), per provare il modulo e decidere che cosa cambiare */
  const REGIA = () => FM.io() === "r"; let chi = null, sel = null, mese = null;
  const LEGGO = () => REGIA() && chi !== "r";
  const chiPuo = () => FM.partecipanti(ID).filter(c => c !== "r");
  const dati = () => { if (REGIA() && chi !== "r" && !chiPuo().includes(chi)) chi = chiPuo()[0] || "r"; const d = (LEGGO() ? (FM.datiModuloTutti(ID)[chi] || {}) : FM.datiModulo(ID)) || {}; return { turni: d.turni && typeof d.turni === "object" ? d.turni : {}, eventi: Array.isArray(d.eventi) ? d.eventi.filter(x => x && typeof x === "object" && typeof x.d === "string") : [], modelli: Array.isArray(d.modelli) && d.modelli.length ? d.modelli : MODELLI, primo: d.primo || 0, chiesto: d.chiesto || 0 }; };
  const salva = d => { if (!LEGGO()) FM.salvaModulo(ID, d); };
  FM.registra({
    id: ID, nome: "Calendario e turni", icona: "🗓️",
    pagina(el) {
      const oggi = new Date(); if (!mese) mese = new Date(oggi.getFullYear(), oggi.getMonth(), 1); if (!sel) sel = iso(oggi); /* restano anche quando la pagina si ridisegna */
      if (!LEGGO()) { const d = dati(); if (!d.primo) { d.primo = Date.now(); salva(d); } }
      const disegna = () => {
        const d = dati(), T = d.turni, y = mese.getFullYear(), m = mese.getMonth(), giorniMese = new Date(y, m + 1, 0).getDate(), inizio = (new Date(y, m, 1).getDay() + 6) % 7, oggiS = iso(oggi);
        let eff = 0, prog = 0, lav = 0, rip = 0, fer = 0;
        for (let g = 1; g <= giorniMese; g++) { const k = iso(new Date(y, m, g)), t = T[k]; if (!t) continue; const du = durata(t);
          if (t.tipo === "lavoro") { lav++; if (k <= oggiS) eff += du; else prog += du; } if (t.tipo === "riposo") rip++; if (t.tipo === "ferie") fer++; }
        const lun = new Date(oggi); lun.setDate(oggi.getDate() - (oggi.getDay() + 6) % 7); let sett = 0; for (let i = 0; i < 7; i++) { const x = new Date(lun); x.setDate(lun.getDate() + i); sett += durata(T[iso(x)]); }
        const domanda = !REGIA() && !d.chiesto && d.primo && Date.now() - d.primo > GIORNI_PRIMA_DOMANDA * 864e5;
        let celle = ""; for (let i = 0; i < inizio; i++) celle += `<div></div>`;
        const fam = k => LEGGO() || !FM.eventiDelGiorno ? [] : FM.eventiDelGiorno(k), emo = x => { const mm = /^(\p{Extended_Pictographic}(?:\uFE0F|\u200D\p{Extended_Pictographic})*)/u.exec(FM.titoloEv(x)); return mm ? mm[1] : String((FM.TIPI_CAL || {})[x.k] || "🍝 ").split(" ")[0]; };
        const oraEv = x => String(x.q || "").slice(11, 16), copre = (t, h) => { if (!t || t.tipo !== "lavoro") return false; const a = min(t.da), b = min(t.a), x = min(h); if (a == null || b == null || x == null) return false; return b > a ? x >= a && x < b : x >= a || x < b; };
        for (let g = 1; g <= giorniMese; g++) { const k = iso(new Date(y, m, g)), t = T[k], ev = d.eventi.filter(e => e.d === k).length, fe = fam(k);
          const col = t ? (t.tipo === "lavoro" ? "var(--a)" : t.tipo === "riposo" ? "#34c759" : t.tipo === "ferie" ? "#ff9f0a" : "#8e8e93") : "";
          celle += `<button type="button" data-g="${k}" style="padding:4px 0;min-height:52px;border-radius:10px;font-size:15px;display:flex;flex-direction:column;align-items:center;gap:1px;${k === sel ? "outline:2px solid var(--a);" : ""}${col ? `background:color-mix(in srgb,${col} 22%,transparent);color:inherit` : "background:var(--fm-card,#fff);color:inherit"};${k === oggiS ? "font-weight:800" : ""}"><span>${g}</span><small style="font-size:11px;opacity:.85">${t ? (t.tipo === "lavoro" ? FM.esc((t.da || "") + "") : TIPI[t.tipo] ? TIPI[t.tipo].i : "") : ""}</small><small style="font-size:${fe.length ? 11 : 9}px;line-height:1">${fe.length ? fe.slice(0, 2).map(emo).join("") : ""}${ev ? "•".repeat(Math.min(ev, 3)) : fe.length ? "" : "&nbsp;"}</small></button>`; }
        const t = T[sel] || null, evSel = d.eventi.filter(e => e.d === sel).sort((a, b) => (a.h || "") < (b.h || "") ? -1 : 1), dSel = new Date(sel + "T00:00");
        el.innerHTML = (domanda ? `<div class="card" style="border-color:var(--a)"><h3>💬 Come ti trovi?</h3><p>Usi il calendario da qualche giorno: vorresti cambiare qualcosa o aggiungere qualcosa? Cosa?</p><textarea id="tuQ" maxlength="1500" placeholder="Es. vorrei il turno spezzato, il totale delle ore della settimana…"></textarea><button class="w" data-a="manda">Invia</button><button class="w alt" data-a="vabene">Va bene così</button></div>` : "") +
          `<div class="card"><div class="row" style="border:0"><button class="mini alt" data-a="prima">‹</button><div class="t" style="text-align:center"><b style="font-size:18px">${MESI[m]} ${y}</b></div><button class="mini alt" data-a="dopo">›</button></div>
            <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px;text-align:center;font-size:12px;color:var(--fm-mut,#6e6e73)">${GG.map(x => `<div>${x}</div>`).join("")}</div>
            <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin-top:4px">${celle}</div></div>
          <div class="card"><h3>Il mese</h3><p style="color:inherit">Ore effettuate: <b>${hh(eff)}</b> · programmate: <b>${hh(prog)}</b></p><p>Giorni di lavoro ${lav} · riposo ${rip} · ferie ${fer} · questa settimana ${hh(sett)}</p></div>
          <h2>${GGL[dSel.getDay()]} ${dSel.getDate()} ${MESI[dSel.getMonth()]}</h2><div class="card">
            <div class="opz">${Object.keys(TIPI).map(k => `<button type="button" data-tipo="${k}" aria-pressed="${!!(t && t.tipo === k)}">${TIPI[k].i} ${TIPI[k].n}</button>`).join("")}<button type="button" data-tipo="" aria-pressed="false">✕ Niente</button></div>
            ${t && t.tipo === "lavoro" ? `<p class="q">Orario</p><div class="opz">${d.modelli.map((x, i) => `<button type="button" data-mod="${i}">${FM.esc(x.n)}</button>`).join("")}</div>
              <div style="display:flex;gap:8px;margin-top:8px"><input type="time" id="tuDa" value="${FM.esc(t.da || "")}"><input type="time" id="tuA" value="${FM.esc(t.a || "")}"></div>
              <div style="display:flex;gap:8px;margin-top:8px;align-items:center"><span class="mut">Pausa (min)</span><input id="tuP" inputmode="numeric" maxlength="3" value="${FM.esc(t.p || "")}" style="width:90px"><span class="mut">= ${hh(durata(t))}</span></div>` : ""}
            ${t ? `<input id="tuN" maxlength="100" placeholder="Nota (facoltativa)" value="${FM.esc(t.n || "")}" style="margin-top:8px">` : ""}
            ${fam(sel).length ? `<p class="q">In famiglia</p>` + fam(sel).map(x => `<div class="row"><div class="t"><b>${FM.esc(oraEv(x))} · ${FM.esc(FM.titoloEv(x))}</b>${copre(t, oraEv(x)) ? `<small style="color:#c2410c;font-weight:700">⚠️ sei di turno</small>` : ""}</div></div>`).join("") : ""}
            <p class="q">Impegni del giorno</p>${evSel.map(e => `<div class="row"><div class="t"><b>${e.h ? FM.esc(e.h) + " · " : ""}${FM.esc(e.x)}</b></div><button class="mini alt" data-delev="${FM.esc(e.id)}">✕</button></div>`).join("") || `<p class="mut">Nessuno</p>`}
            <div style="display:flex;gap:8px;margin-top:6px"><input type="time" id="evH" style="width:120px"><input id="evX" maxlength="80" placeholder="Impegno (es. dentista)"></div><button class="w alt" data-a="evento">Aggiungi l'impegno</button></div>
          <button class="w alt" data-a="ripeti">Copia questa settimana nella prossima</button>`;
        const scelta = REGIA() ? `<div class="card"><div class="rsvp" style="margin:0">${chiPuo().map(c => `<button class="mini ${c === chi ? "" : "alt"}" data-chi="${c}">${FM.esc(FM.nome(c))}</button>`).join("")}<button class="mini ${chi === "r" ? "" : "alt"}" data-chi="r">✏️ I miei turni</button></div>` +
          (chi === "r" ? `<p class="mut" style="margin:6px 0 0">I tuoi turni: restano nel tuo file, nessuno li vede; compaiono anche nel tuo Calendario, che avvisa se un appuntamento cade in un turno.</p>` : !chiPuo().length ? `<p class="mut" style="margin:6px 0 0">Nessuno usa ancora il calendario dei turni.</p>` : "") + `</div>` : "";
        if (REGIA()) el.insertAdjacentHTML("afterbegin", scelta);
        if (LEGGO()) { // sola lettura: chi guardo, e il giorno senza comandi
          const card = [...el.querySelectorAll("h2")].pop(), box = card && card.nextElementSibling, rip = el.querySelector('[data-a="ripeti"]'); if (rip) rip.remove();
          if (box) box.innerHTML = (t ? `<p style="color:inherit"><b>${TIPI[t.tipo] ? TIPI[t.tipo].i + " " + TIPI[t.tipo].n : ""}</b>${t.tipo === "lavoro" && t.da ? " · " + FM.esc(t.da) + "–" + FM.esc(t.a || "") + " · " + hh(durata(t)) : ""}</p>${t.n ? `<p>${FM.esc(t.n)}</p>` : ""}` : `<p class="mut">Niente segnato.</p>`) +
            (evSel.length ? `<p class="q">Impegni</p>` + evSel.map(e => `<div class="row"><div class="t">${e.h ? FM.esc(e.h) + " · " : ""}${FM.esc(e.x)}</div></div>`).join("") : "");
        }
      };
      const aggiorna = f => { const d = dati(); f(d); salva(d); disegna(); };
      el.onclick = e => {
        const ch = e.target.closest("[data-chi]"); if (ch) { chi = ch.dataset.chi; disegna(); return; }
        if (LEGGO() && !e.target.closest("[data-g],[data-a=prima],[data-a=dopo]")) return;
        const g = e.target.closest("[data-g]"); if (g) { sel = g.dataset.g; disegna(); return; }
        const tp = e.target.closest("[data-tipo]"); if (tp) { aggiorna(d => { if (!tp.dataset.tipo) delete d.turni[sel]; else { const old = d.turni[sel] || {}, mo = d.modelli[0]; d.turni[sel] = Object.assign({}, old, { tipo: tp.dataset.tipo }, tp.dataset.tipo === "lavoro" && !old.da ? { da: mo.da, a: mo.a, p: mo.p || 0 } : {}); } }); return; }
        const mo = e.target.closest("[data-mod]"); if (mo) { aggiorna(d => { const x = d.modelli[+mo.dataset.mod]; d.turni[sel] = Object.assign({}, d.turni[sel], { tipo: "lavoro", da: x.da, a: x.a, p: x.p || 0 }); }); return; }
        const de = e.target.closest("[data-delev]"); if (de) { aggiorna(d => { d.eventi = d.eventi.filter(x => x.id !== de.dataset.delev); }); return; }
        const a = e.target.closest("[data-a]"); if (!a) return;
        if (a.dataset.a === "prima") { mese = new Date(mese.getFullYear(), mese.getMonth() - 1, 1); disegna(); }
        if (a.dataset.a === "dopo") { mese = new Date(mese.getFullYear(), mese.getMonth() + 1, 1); disegna(); }
        if (a.dataset.a === "evento") { const x = el.querySelector("#evX").value.trim(); if (!x) return; aggiorna(d => { d.eventi.push({ id: (FM.id ? FM.id() : Math.random().toString(36).slice(2, 10)), d: sel, h: el.querySelector("#evH").value, x }); d.eventi = d.eventi.slice(-600); }); }
        if (a.dataset.a === "ripeti") { aggiorna(d => { const s = new Date(sel + "T00:00"), lun = new Date(s); lun.setDate(s.getDate() - (s.getDay() + 6) % 7);
          for (let i = 0; i < 7; i++) { const x = new Date(lun); x.setDate(lun.getDate() + i); const y = new Date(x); y.setDate(x.getDate() + 7); const t = d.turni[iso(x)]; if (t) d.turni[iso(y)] = Object.assign({}, t); } }); }
        if (a.dataset.a === "manda") { const x = el.querySelector("#tuQ").value.trim(); if (!x) return; FM.richiesta("[Calendario e turni] " + x); aggiorna(d => { d.chiesto = Date.now(); }); }
        if (a.dataset.a === "vabene") aggiorna(d => { d.chiesto = Date.now(); });
      };
      el.onchange = e => { if (LEGGO()) return; const id = e.target.id; if (!["tuDa", "tuA", "tuP", "tuN"].includes(id)) return;
        aggiorna(d => { const t = Object.assign({}, d.turni[sel]); if (id === "tuDa") t.da = e.target.value; if (id === "tuA") t.a = e.target.value; if (id === "tuP") t.p = Math.min(600, parseInt(e.target.value, 10) || 0); if (id === "tuN") t.n = e.target.value.trim(); d.turni[sel] = t; }); };
      disegna();
    }
  });
})();
