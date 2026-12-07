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
  const REGIA = () => FM.io() === "r"; let chi = null, sel = null, mese = null, impApri = false, impegniApri = false, focoDopo = null;
  /* impaginazione compatta della pagina dei turni (una volta sola) */
  const stileTurni = () => { if (document.getElementById("tuStile")) return; const st = document.createElement("style"); st.id = "tuStile"; st.textContent = `
.fm .tu .card{padding:10px 12px;margin-bottom:8px}.fm .tu .tu-box{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}
.fm .tu .tu-t{min-width:0;border-radius:10px;padding:4px 3px 5px;text-align:center;background:var(--fm-bg,#fff)}
.fm .tu .tu-t span,.fm .tu .tu-t small{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--fm-mut,#6e6e73)}
.fm .tu .tu-t span{font-size:11px;font-weight:600}.fm .tu .tu-t small{font-size:10px}.fm .tu .tu-t b{display:block;font-size:15px;line-height:1.25;white-space:nowrap}
.fm .tu .tu-t.forte{background:color-mix(in srgb,var(--a) 20%,transparent)}.fm .tu .tu-t.forte b{color:var(--a);font-size:16px}
.fm .tu details summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:6px;padding:6px 2px 2px;font-size:13px;color:var(--fm-mut,#6e6e73)}
.fm .tu details summary::-webkit-details-marker{display:none}.fm .tu details summary i{margin-left:auto;font-style:normal;transition:transform .2s}.fm .tu details[open] summary i{transform:rotate(180deg)}
.fm .tu .tu-imp summary b{color:var(--a)}.fm .tu .tu-imp2{margin-top:6px}.fm .tu .tu-imp2 summary{font-weight:700;color:inherit;font-size:14px}
.fm .tu .tu-riga{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-top:6px}
.fm .tu .tu-riga input{width:auto;min-height:36px;margin:0;padding:4px 8px;font-size:16px;border-radius:9px}.fm .tu .tu-riga input[type=time]{width:98px}
.fm .tu .tu-riga input.n{width:52px}.fm .tu .tu-riga input.n2{width:76px}.fm .tu .tu-riga .mut{font-size:13px}
.fm .tu .tu-nota{margin:6px 2px 0;font-size:12px;color:var(--fm-mut,#6e6e73)}.fm .tu .tu-nota-in{margin-top:6px;min-height:36px;padding:6px 10px}
.fm .tu .tu-chi{display:flex;gap:6px;flex-wrap:wrap}.fm .tu .opz{gap:4px}.fm .tu .opz button{min-height:32px;padding:4px 9px;font-size:14px;border-radius:10px}
.fm .tu .tu-gh{margin:0 0 6px;font-weight:800;font-size:15px;color:inherit}.fm .tu .tu-sez{margin:8px 0 0;font-weight:700;font-size:14px;color:inherit}
.fm .tu .tu-str{color:#c2410c;font-weight:700;font-size:13px}.fm .tu .tu-ok{color:var(--fm-mut,#6e6e73);font-size:13px}.fm .tu .tu-paga{margin-left:auto;font-weight:800;color:var(--a);font-size:14px}
.fm .tu .tu-paga small{font-weight:600;font-size:11px}.fm .tu .w{min-height:40px;padding:8px 12px;font-size:15px}.fm .tu .row{padding:5px 0}
.fm .tu input.err{border-color:#dc2626;box-shadow:0 0 0 2px rgba(220,38,38,.25)}.fm .tu .tu-err{margin:4px 2px 0;font-size:12px;font-weight:700;color:#dc2626}
.fm .tu .tu-riga input[data-k=ora]{width:70px;text-align:center}
.fm .tu .tu-mese{display:flex;align-items:center;gap:6px;margin-bottom:4px}.fm .tu .tu-mese b{flex:1;text-align:center;font-size:16px}.fm .tu .tu-mese button{min-width:34px;min-height:30px;padding:0}
.fm .tu details summary::after,.fm .tu details[open] summary::after{content:none;display:none}.fm .tu details>summary{border:0;background:none}`; document.head.appendChild(st); };
  const LEGGO = () => REGIA() && chi !== "r";
  const chiPuo = () => FM.partecipanti(ID).filter(c => c !== "r");
  const dati = () => { if (REGIA() && chi !== "r" && !chiPuo().includes(chi)) chi = chiPuo()[0] || "r"; const d = (LEGGO() ? (FM.datiModuloTutti(ID)[chi] || {}) : FM.datiModulo(ID)) || {}; return { turni: d.turni && typeof d.turni === "object" ? d.turni : {}, eventi: Array.isArray(d.eventi) ? d.eventi.filter(x => x && typeof x === "object" && typeof x.d === "string") : [], modelli: Array.isArray(d.modelli) && d.modelli.length ? d.modelli : MODELLI, primo: d.primo || 0, chiesto: d.chiesto || 0, imp: d.imp && typeof d.imp === "object" ? d.imp : {} }; };
  /* orario previsto (il default di ogni nuovo turno: le ore in più sono straordinario) e paga oraria */
  const euro = v => (Math.round(v * 100) / 100).toLocaleString("it-IT", { style: "currency", currency: "EUR" });
  const numIt = x => { const s = String(x == null ? "" : x).trim().replace(",", "."); const m = /^(\d{1,2}):(\d{2})$/.exec(s); if (m) return +m[1] + +m[2] / 60; const v = parseFloat(s); return isFinite(v) && v >= 0 ? v : null; };
  /* correttore dei campi (tastiera numerica, niente rotella): ore «8» «830» «8,30» «14.15» → 08:00 08:30 08:30 14:15; pausa in
     minuti; paga «12,5» → 12,50; ore previste «6» «6,5» «6:30». null = non valido (il campo diventa rosso e non si salva) */
  const CORR = {
    ora: v => { const s = String(v || "").trim(); if (!s) return ""; let h, m; const p = /^(\d{1,2})\s*[:.,h ]\s*(\d{0,2})$/.exec(s);
      if (p) { h = +p[1]; m = p[2] === "" ? 0 : p[2].length === 1 ? +p[2] * 10 : +p[2]; }
      else { const d = s.replace(/\D/g, ""); if (!d || d.length > 4 || /[^\d\s]/.test(s)) return null; if (d.length <= 2) { h = +d; m = 0; } else if (d.length === 3) { h = +d[0]; m = +d.slice(1); } else { h = +d.slice(0, 2); m = +d.slice(2); } }
      if (h > 24 || m > 59 || (h === 24 && m)) return null; return String(h % 24).padStart(2, "0") + ":" + String(m).padStart(2, "0"); },
    min: v => { const s = String(v || "").trim(); if (!s) return ""; if (!/^\d{1,3}$/.test(s) || +s > 600) return null; return String(+s); },
    euro: v => { const s = String(v || "").trim(); if (!s) return ""; const x = numIt(s); if (x == null || x > 1000 || !/^\d{1,4}([.,]\d{0,2})?$/.test(s)) return null; return x.toFixed(2).replace(".", ","); },
    ore: v => { const s = String(v || "").trim(); if (!s) return ""; const x = numIt(s); if (x == null || x > 24) return null; return String(Math.round(x * 100) / 100).replace(".", ","); }
  };
  const ESEMPI = { ora: "Ora non valida: scrivi 8, 830, 8,30 o 14:15", min: "Pausa in minuti, da 0 a 600", euro: "Paga oraria: per esempio 12,50", ore: "Ore previste: per esempio 6 o 6,5" };
  const oreIt = m => String(Math.round(m / 60 * 100) / 100).replace(".", ",");
  const durImp = imp => imp && imp.da && imp.a ? durata({ tipo: "lavoro", da: imp.da, a: imp.a, p: imp.p }) : null;
  const previste = (t, imp) => t && t.tipo === "lavoro" ? (typeof t.pr === "number" ? t.pr : durImp(imp)) : null;
  const straord = (t, imp) => { const p = previste(t, imp); return p == null ? 0 : Math.max(0, durata(t) - p); };
  const salva = d => { if (!LEGGO()) FM.salvaModulo(ID, d); };
  FM.registra({
    id: ID, nome: "Calendario e turni", icona: "🗓️",
    pagina(el) {
      const oggi = new Date(); if (!mese) mese = new Date(oggi.getFullYear(), oggi.getMonth(), 1); if (!sel) sel = iso(oggi); /* restano anche quando la pagina si ridisegna */
      if (!LEGGO()) { const d = dati(); if (!d.primo) { d.primo = Date.now(); salva(d); } }
      const disegna = () => {
        const d = dati(), T = d.turni, y = mese.getFullYear(), m = mese.getMonth(), giorniMese = new Date(y, m + 1, 0).getDate(), inizio = (new Date(y, m, 1).getDay() + 6) % 7, oggiS = iso(oggi);
        let eff = 0, prog = 0, lav = 0, rip = 0, fer = 0, str = 0; const imp = d.imp, paga = typeof imp.paga === "number" && imp.paga > 0 ? imp.paga : null, prevG = durImp(imp);
        for (let g = 1; g <= giorniMese; g++) { const k = iso(new Date(y, m, g)), t = T[k]; if (!t) continue; const du = durata(t);
          if (t.tipo === "lavoro") { lav++; str += straord(t, imp); if (k <= oggiS) eff += du; else prog += du; } if (t.tipo === "riposo") rip++; if (t.tipo === "ferie") fer++; }
        const lun = new Date(oggi); lun.setDate(oggi.getDate() - (oggi.getDay() + 6) % 7); let sett = 0; for (let i = 0; i < 7; i++) { const x = new Date(lun); x.setDate(lun.getDate() + i); sett += durata(T[iso(x)]); }
        const domanda = !REGIA() && !d.chiesto && d.primo && Date.now() - d.primo > GIORNI_PRIMA_DOMANDA * 864e5;
        let celle = ""; for (let i = 0; i < inizio; i++) celle += `<div></div>`;
        const fam = k => LEGGO() || !FM.eventiDelGiorno ? [] : FM.eventiDelGiorno(k), emo = x => { const mm = /^(\p{Extended_Pictographic}(?:\uFE0F|\u200D\p{Extended_Pictographic})*)/u.exec(FM.titoloEv(x)); return mm ? mm[1] : String((FM.TIPI_CAL || {})[x.k] || "🍝 ").split(" ")[0]; };
        const oraEv = x => String(x.q || "").slice(11, 16), copre = (t, h) => { if (!t || t.tipo !== "lavoro") return false; const a = min(t.da), b = min(t.a), x = min(h); if (a == null || b == null || x == null) return false; return b > a ? x >= a && x < b : x >= a || x < b; };
        for (let g = 1; g <= giorniMese; g++) { const k = iso(new Date(y, m, g)), t = T[k], ev = d.eventi.filter(e => e.d === k).length, fe = fam(k);
          const col = t ? (t.tipo === "lavoro" ? "var(--a)" : t.tipo === "riposo" ? "#34c759" : t.tipo === "ferie" ? "#ff9f0a" : "#8e8e93") : "";
          celle += `<button type="button" data-g="${k}" style="padding:3px 0;min-height:44px;border-radius:9px;font-size:14px;display:flex;flex-direction:column;align-items:center;gap:1px;${k === sel ? "outline:2px solid var(--a);" : ""}${col ? `background:color-mix(in srgb,${col} 22%,transparent);color:inherit` : "background:var(--fm-card,#fff);color:inherit"};${k === oggiS ? "font-weight:800" : ""}"><span>${g}</span><small style="font-size:10px;opacity:.85">${t ? (t.tipo === "lavoro" ? FM.esc((t.da || "") + "") : TIPI[t.tipo] ? TIPI[t.tipo].i : "") : ""}</small><small style="font-size:${fe.length ? 11 : 9}px;line-height:1">${straord(t, imp) ? `<b style="color:#c2410c;font-size:10px">+${Math.floor(straord(t, imp) / 60)}h${straord(t, imp) % 60 ? String(Math.round(straord(t, imp) % 60)).padStart(2, "0") : ""}</b>` : ""}${fe.length ? fe.slice(0, 2).map(emo).join("") : ""}${ev ? "•".repeat(Math.min(ev, 3)) : fe.length || straord(t, imp) ? "" : "&nbsp;"}</small></button>`; }
        const t = T[sel] || null, evSel = d.eventi.filter(e => e.d === sel).sort((a, b) => (a.h || "") < (b.h || "") ? -1 : 1), dSel = new Date(sel + "T00:00");
        stileTurni(); el.classList.add("tu");
        const tg = T[sel], dg = tg && tg.tipo === "lavoro" ? durata(tg) : 0, sg = straord(tg, imp), gS = GG[(dSel.getDay() + 6) % 7] + " " + dSel.getDate(), vedePaga = !LEGGO();
        const box = (lab, val, sotto, forte) => `<div class="tu-t${forte ? " forte" : ""}"><span>${lab}</span><b>${val}</b><small>${sotto}</small></div>`;
        const strNoto = prevG != null || Object.values(T).some(x => x && typeof x.pr === "number"), manca = prevG == null || !paga;
        /* in alto: le caselline del mese e, da aprire, i dati da inserire una volta (orario previsto e paga) */
        const caselle = `<div class="card"><div class="tu-box">` +
          box("⏱ Ore " + MESI[m].slice(0, 3), hh(eff + prog), "fatte " + hh(eff)) + box("➕ Straord.", strNoto ? hh(str) : "—", prevG == null ? "manca il previsto" : "oltre " + hh(prevG)) + box("📅 Giorni", lav, `😴 ${rip} · 🏖️ ${fer}`) +
          (vedePaga ? box("💶 Mese", paga ? euro((eff + prog) / 60 * paga) : "—", paga ? (str ? "straord. " + euro(str / 60 * paga) : "fatte " + euro(eff / 60 * paga)) : "manca la paga", true) +
            box("💶 " + gS, paga && dg ? euro(dg / 60 * paga) : "—", dg ? hh(dg) + (sg ? " · +" + hh(sg) : "") : "nessun turno", true) : "") +
          box("🗓 Settimana", hh(sett), "da lunedì") + `</div>` +
          (LEGGO() ? "" : `<details class="tu-imp"${impApri || manca ? " open" : ""}><summary>${manca ? "⚙️ <b>Inserisci orario previsto e paga oraria</b>" : `⚙️ Previsto ${FM.esc(imp.da)}–${FM.esc(imp.a)} (${hh(prevG)}) · ${euro(paga)}/ora`}<i>▾</i></summary>
            <div class="tu-riga"><input id="impDa" data-k="ora" data-dopo="impA" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="08:00" value="${FM.esc(imp.da || "")}" aria-label="Inizio previsto"><span class="mut">–</span><input id="impA" data-k="ora" data-dopo="impP" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="14:00" value="${FM.esc(imp.a || "")}" aria-label="Fine prevista"><span class="mut">pausa</span><input id="impP" class="n" data-k="min" inputmode="numeric" maxlength="3" autocomplete="off" placeholder="min" value="${FM.esc(imp.p || "")}" aria-label="Pausa in minuti"></div>
            <div class="tu-riga"><span class="mut">Paga oraria €</span><input id="impPaga" class="n2" data-k="euro" inputmode="decimal" maxlength="7" autocomplete="off" placeholder="12,50" value="${paga ? paga.toFixed(2).replace(".", ",") : ""}"><span class="mut">${prevG != null ? "previste " + hh(prevG) + " al giorno" : ""}</span></div>
            <p class="tu-nota">Vale per ogni nuovo turno; le ore oltre il previsto sono straordinario.</p></details>`) + `</div>`;
        const giornoTit = `${GGL[dSel.getDay()]} ${dSel.getDate()} ${MESI[dSel.getMonth()]}`;
        el.innerHTML = (domanda ? `<div class="card" style="border-color:var(--a)"><h3>💬 Come ti trovi?</h3><p>Usi il calendario da qualche giorno: vorresti cambiare qualcosa o aggiungere qualcosa? Cosa?</p><textarea id="tuQ" maxlength="1500" placeholder="Es. vorrei il turno spezzato, il totale delle ore della settimana…"></textarea><button class="w" data-a="manda">Invia</button><button class="w alt" data-a="vabene">Va bene così</button></div>` : "") + caselle +
          `<div class="card"><div class="tu-mese"><button class="mini alt" data-a="prima" aria-label="Mese prima">‹</button><b>${MESI[m]} ${y}</b><button class="mini alt" data-a="dopo" aria-label="Mese dopo">›</button></div>
            <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:3px;text-align:center;font-size:11px;color:var(--fm-mut,#6e6e73)">${GG.map(x => `<div>${x}</div>`).join("")}</div>
            <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:3px;margin-top:3px">${celle}</div></div>
          <div class="card tu-giorno"><p class="tu-gh">${giornoTit}</p>
            <div class="opz">${Object.keys(TIPI).map(k => `<button type="button" data-tipo="${k}" aria-pressed="${!!(t && t.tipo === k)}">${TIPI[k].i} ${TIPI[k].n}</button>`).join("")}<button type="button" data-tipo="" aria-pressed="false">✕</button></div>
            ${t && t.tipo === "lavoro" ? `<div class="opz" style="margin-top:6px">${d.modelli.map((x, i) => `<button type="button" data-mod="${i}">${FM.esc(x.n)}</button>`).join("")}</div>
              <div class="tu-riga"><input id="tuDa" data-k="ora" data-dopo="tuA" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="08:00" value="${FM.esc(t.da || "")}" aria-label="Inizio"><span class="mut">–</span><input id="tuA" data-k="ora" data-dopo="tuP" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="14:00" value="${FM.esc(t.a || "")}" aria-label="Fine"><span class="mut">pausa</span><input id="tuP" class="n" data-k="min" inputmode="numeric" maxlength="3" autocomplete="off" placeholder="min" value="${FM.esc(t.p || "")}" aria-label="Pausa in minuti"><span class="mut">= ${hh(durata(t))}</span></div>
              <div class="tu-riga"><span class="mut">Previste</span><input id="tuPr" class="n" data-k="ore" inputmode="decimal" maxlength="5" autocomplete="off" value="${previste(t, d.imp) != null ? oreIt(previste(t, d.imp)) : ""}" placeholder="6" aria-label="Ore previste"><span class="mut">h</span>
                <span class="${sg ? "tu-str" : "tu-ok"}">${sg ? "straord. " + hh(sg) : "niente straord."}</span>${paga ? `<span class="tu-paga">💶 ${euro(dg / 60 * paga)}${sg ? ` <small>(+${euro(sg / 60 * paga)})</small>` : ""}</span>` : ""}</div>` : ""}
            ${t ? `<input id="tuN" maxlength="100" placeholder="Nota (facoltativa)" value="${FM.esc(t.n || "")}" class="tu-nota-in">` : ""}
            ${fam(sel).length ? `<p class="tu-sez">In famiglia</p>` + fam(sel).map(x => `<div class="row"><div class="t"><b>${FM.esc(oraEv(x))} · ${FM.esc(FM.titoloEv(x))}</b>${copre(t, oraEv(x)) ? `<small style="color:#c2410c;font-weight:700">⚠️ sei di turno</small>` : ""}</div></div>`).join("") : ""}
            <details class="tu-imp2"${impegniApri || evSel.length ? " open" : ""}><summary>📌 Impegni del giorno${evSel.length ? " (" + evSel.length + ")" : ""}<i>▾</i></summary>
              ${evSel.map(e => `<div class="row"><div class="t"><b>${e.h ? FM.esc(e.h) + " · " : ""}${FM.esc(e.x)}</b></div><button class="mini alt" data-delev="${FM.esc(e.id)}" aria-label="Togli">✕</button></div>`).join("")}
              <div class="tu-riga"><input id="evH" class="n2" data-k="ora" data-dopo="evX" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="ora" aria-label="Ora"><input id="evX" maxlength="80" placeholder="Impegno (es. dentista)" style="flex:1;min-width:120px"><button class="mini" data-a="evento">＋</button></div></details></div>
          <button class="w alt" data-a="ripeti">Copia questa settimana nella prossima</button>`;
        const scelta = REGIA() ? `<div class="tu-chi">${chiPuo().map(c => `<button class="mini ${c === chi ? "" : "alt"}" data-chi="${c}">${FM.esc(FM.nome(c))}</button>`).join("")}<button class="mini ${chi === "r" ? "" : "alt"}" data-chi="r">✏️ I miei turni</button></div>` +
          `<p class="tu-nota" style="margin:4px 2px 8px">${chi === "r" ? "Solo tuoi: compaiono anche nel tuo Calendario." : !chiPuo().length ? "Nessuno usa ancora il calendario dei turni." : "Sola lettura."}</p>` : "";
        if (REGIA()) el.insertAdjacentHTML("afterbegin", scelta);
        if (LEGGO()) { // sola lettura: chi guardo, e il giorno senza comandi
          const box = el.querySelector(".tu-giorno"), rip = el.querySelector('[data-a="ripeti"]'); if (rip) rip.remove();
          if (box) box.innerHTML = `<p class="tu-gh">${giornoTit}</p>` + (t ? `<p style="color:inherit"><b>${TIPI[t.tipo] ? TIPI[t.tipo].i + " " + TIPI[t.tipo].n : ""}</b>${t.tipo === "lavoro" && t.da ? " · " + FM.esc(t.da) + "–" + FM.esc(t.a || "") + " · " + hh(durata(t)) : ""}</p>${t.n ? `<p>${FM.esc(t.n)}</p>` : ""}` : `<p class="mut">Niente segnato.</p>`) +
            (evSel.length ? `<p class="q">Impegni</p>` + evSel.map(e => `<div class="row"><div class="t">${e.h ? FM.esc(e.h) + " · " : ""}${FM.esc(e.x)}</div></div>`).join("") : "");
        }
      };
      /* dopo un salvataggio la pagina si ridisegna: il campo su cui si era passati resta attivo (si continua a scrivere) */
      if (!el.dataset.tuT) { el.dataset.tuT = "1"; el.addEventListener("toggle", e => { const x = e.target; if (!x.classList) return; if (x.classList.contains("tu-imp")) impApri = x.open; if (x.classList.contains("tu-imp2")) impegniApri = x.open; }, true); }
      /* campi: si salva subito, ma la pagina si ridisegna solo quando non si sta più scrivendo (passando da un campo all'altro la
         tastiera resta aperta e il campo toccato non viene sostituito) */
      let attesa = 0;
      const ridisegna = () => { clearTimeout(attesa); attesa = setTimeout(function giro() { const a = document.activeElement; if (a && el.isConnected && el.contains(a) && /^(INPUT|TEXTAREA)$/.test(a.tagName)) { attesa = setTimeout(giro, 400); return; } if (el.isConnected) disegna(); }, 60); };
      const aggiornaCampo = f => { const d = dati(); f(d); salva(d); try { if (window.FM_DIS_RINFRESCA) window.FM_DIS_RINFRESCA(); } catch (q) {} ridisegna(); };
      const aggiorna = f => { const d = dati(); f(d); salva(d); try { if (window.FM_DIS_RINFRESCA) window.FM_DIS_RINFRESCA(); } catch (q) {} const at = document.activeElement, idA = focoDopo || (at && el.contains(at) && at.id); focoDopo = null; disegna(); if (idA) { const n = el.querySelector("#" + idA); if (n) try { n.focus(); } catch (x) {} } };
      el.onclick = e => {
        const ch = e.target.closest("[data-chi]"); if (ch) { chi = ch.dataset.chi; disegna(); return; }
        if (LEGGO() && !e.target.closest("[data-g],[data-a=prima],[data-a=dopo]")) return;
        const g = e.target.closest("[data-g]"); if (g) { sel = g.dataset.g; disegna(); return; }
        const tp = e.target.closest("[data-tipo]"); if (tp) { aggiorna(d => { if (!tp.dataset.tipo) delete d.turni[sel]; else { const old = d.turni[sel] || {}, mo = d.imp.da && d.imp.a ? d.imp : d.modelli[0]; d.turni[sel] = Object.assign({}, old, { tipo: tp.dataset.tipo }, tp.dataset.tipo === "lavoro" && !old.da ? { da: mo.da, a: mo.a, p: +mo.p || 0 } : {}); } }); return; }
        const mo = e.target.closest("[data-mod]"); if (mo) { aggiorna(d => { const x = d.modelli[+mo.dataset.mod]; d.turni[sel] = Object.assign({}, d.turni[sel], { tipo: "lavoro", da: x.da, a: x.a, p: x.p || 0 }); }); return; }
        const de = e.target.closest("[data-delev]"); if (de) { aggiorna(d => { d.eventi = d.eventi.filter(x => x.id !== de.dataset.delev); }); return; }
        const a = e.target.closest("[data-a]"); if (!a) return;
        if (a.dataset.a === "imp") { impApri = true; disegna(); return; }
        if (a.dataset.a === "impok") { impApri = false; disegna(); return; }
        if (a.dataset.a === "prima") { mese = new Date(mese.getFullYear(), mese.getMonth() - 1, 1); disegna(); }
        if (a.dataset.a === "dopo") { mese = new Date(mese.getFullYear(), mese.getMonth() + 1, 1); disegna(); }
        if (a.dataset.a === "evento") { const x = el.querySelector("#evX").value.trim(); if (!x) return; aggiorna(d => { d.eventi.push({ id: (FM.id ? FM.id() : Math.random().toString(36).slice(2, 10)), d: sel, h: CORR.ora(el.querySelector("#evH").value) || "", x }); d.eventi = d.eventi.slice(-600); }); }
        if (a.dataset.a === "ripeti") { aggiorna(d => { const s = new Date(sel + "T00:00"), lun = new Date(s); lun.setDate(s.getDate() - (s.getDay() + 6) % 7);
          for (let i = 0; i < 7; i++) { const x = new Date(lun); x.setDate(lun.getDate() + i); const y = new Date(x); y.setDate(x.getDate() + 7); const t = d.turni[iso(x)]; if (t) d.turni[iso(y)] = Object.assign({}, t); } }); }
        if (a.dataset.a === "manda") { const x = el.querySelector("#tuQ").value.trim(); if (!x) return; FM.richiesta("[Calendario e turni] " + x); aggiorna(d => { d.chiesto = Date.now(); }); }
        if (a.dataset.a === "vabene") aggiorna(d => { d.chiesto = Date.now(); });
      };
      /* mentre si scrive: solo i caratteri che servono; 4 cifre di un'ora diventano HH:MM e si passa al campo dopo */
      el.oninput = e => { const x = e.target, k = x.dataset && x.dataset.k; if (!k) return; const v0 = x.value;
        let v = k === "min" ? v0.replace(/\D/g, "") : k === "euro" ? v0.replace(/[^\d.,]/g, "").replace(/([.,].*)[.,]/, "$1").replace(/([.,]\d{2})\d+$/, "$1") : v0.replace(/[^\d.,: h]/g, "");
        if (k === "ora" && /^\d{4}$/.test(v)) { const c = CORR.ora(v); if (c) { v = c; if (x.dataset.dopo) { const n = el.querySelector("#" + x.dataset.dopo); if (v !== v0) x.value = v; focoDopo = x.dataset.dopo; if (n) setTimeout(() => { const m = el.querySelector("#" + x.dataset.dopo); if (m && document.activeElement !== m) { m.focus(); try { m.select(); } catch (q) {} } }, 0); return; } } }
        if (v !== v0) x.value = v; x.classList.remove("err"); };
      if (!el.dataset.tuF) { el.dataset.tuF = "1"; el.addEventListener("focusin", e => { const x = e.target; if (x.dataset && x.dataset.k) setTimeout(() => { try { x.select(); } catch (q) {} }, 0); }); }
      const avvisa = (x, msg) => { const r = x.closest(".tu-riga") || x; let p = r.nextElementSibling; if (!p || !p.classList.contains("tu-err")) { p = document.createElement("p"); p.className = "tu-err"; r.after(p); } p.textContent = msg; p.hidden = !msg; };
      el.onchange = e => { if (LEGGO()) return; const id = e.target.id, k = e.target.dataset && e.target.dataset.k;
        if (k) { const c = CORR[k](e.target.value); if (c === null) { e.target.classList.add("err"); avvisa(e.target, ESEMPI[k]); return; } e.target.classList.remove("err"); avvisa(e.target, ""); e.target.value = c; if (id === "evH") return; }
        if (["impDa", "impA", "impP", "impPaga"].includes(id)) { impApri = true; aggiornaCampo(d => { const i = Object.assign({}, d.imp); if (id === "impDa") i.da = e.target.value; if (id === "impA") i.a = e.target.value;
          if (id === "impP") i.p = Math.min(600, parseInt(e.target.value, 10) || 0); if (id === "impPaga") { const v = numIt(e.target.value); if (v == null || v > 1000) delete i.paga; else i.paga = Math.round(v * 100) / 100; } d.imp = i; }); return; }
        if (id === "tuPr") { aggiornaCampo(d => { const t = Object.assign({}, d.turni[sel]), v = numIt(e.target.value); if (v == null || v > 24) delete t.pr; else t.pr = Math.round(v * 60); d.turni[sel] = t; }); return; }
        if (!["tuDa", "tuA", "tuP", "tuN"].includes(id)) return;
        aggiornaCampo(d => { const t = Object.assign({}, d.turni[sel]); if (id === "tuDa") t.da = e.target.value; if (id === "tuA") t.a = e.target.value; if (id === "tuP") t.p = Math.min(600, parseInt(e.target.value, 10) || 0); if (id === "tuN") t.n = e.target.value.trim(); d.turni[sel] = t; }); };
      disegna();
    }
  });
})();
